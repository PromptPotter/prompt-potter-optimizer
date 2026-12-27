"""The acts on a campaign's data: its lifecycle and label, its check-in draft's doors and turns, the archive."""

import asyncio
import enum
from collections.abc import Callable, Sequence
from typing import Any, Final, Self, get_args

from promptpotter.application import library
from promptpotter.application.commands.dispatcher import Dispatched, DispatchedToDraft, Handled, Replaying
from promptpotter.application.datasets.checkin_files import rows_first
from promptpotter.application.datasets.draft_build import (
    DraftCampaignWire,
    kept_draft_wire,
    read_draft_wire,
    turn_refusal,
)
from promptpotter.application.datasets.draft_campaign import owned_draft, owned_drafts
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.ingest import draft_from_dataset, draft_from_origin, ingest_draft
from promptpotter.application.datasets.origin_resolve import resolve_origin_turn
from promptpotter.application.initialization.mint import file_root, refuse_root_named
from promptpotter.application.initialization.roots import bare_name
from promptpotter.application.jobs.launcher.opening import destroying, refuse_taken_campaign
from promptpotter.application.maintenance.archive_maintenance import (
    ArchiveReport,
    compact_measurement_archive,
    purge_cold_store,
    reclaim_dataset,
    restore_measurement_archive,
)
from promptpotter.application.pipeline_resolve import draft_pipeline, draft_source, source_served
from promptpotter.application.views.readout import checkin_readout
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.checkin_draft import DatasetBasis, OriginResolution
from promptpotter.domain.command_effects import DraftOpenedEffect
from promptpotter.domain.command_payloads import (
    ArchiveCampaignPayload,
    ArchiveMode,
    CompactArchivePayload,
    DeleteDatasetPayload,
    DiscardDraftPayload,
    EditCampaignPayload,
    EditDraftCampaignPayload,
    IngestUploadPayload,
    LifecyclePayload,
    OpenDatasetDraftPayload,
    OpenOriginDraftPayload,
    ResolveOriginPayload,
    UnarchiveCampaignPayload,
)
from promptpotter.domain.draft_edit import UploadedFile
from promptpotter.domain.failures import OptimizerPromptParseError
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.data_root import strip_to_keepsake
from promptpotter.infrastructure.store.dataset_access import delete_own_definition
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    ConflictError,
    OperatorInputError,
    OptimizerTimeoutError,
    PotterError,
    UnavailableError,
)


def campaign_lifecycle(dispatched: Dispatched[LifecyclePayload]) -> None:
    dispatcher, payload = dispatched.dispatcher, dispatched.payload
    stores, campaign_id = dispatcher.stores, payload.campaign_id
    if isinstance(payload, UnarchiveCampaignPayload):
        # It destroys nothing, so it takes no destroyer's guard.
        stores.campaigns.move_lifecycle(campaign_id, "active")
        return
    with destroying(stores, dispatcher.job_registry, campaign_id):
        if isinstance(payload, ArchiveCampaignPayload):
            stores.campaigns.move_lifecycle(campaign_id, "archived")
            return
        stores.campaigns.delete_campaign(campaign_id, keep_results=payload.keep_results)
        if payload.keep_results:
            strip_to_keepsake(stores.campaigns.campaign_root_dir(campaign_id))


def edit_campaign(dispatched: Dispatched[EditCampaignPayload]) -> None:
    """Its write is the membership lines and the label alone, every refusal first: neither is in ``root_content_hash``,
    so an edit voids no banked origin."""
    stores, sent = dispatched.dispatcher.stores, dispatched.payload
    root = stores.campaigns.kept_campaign(sent.campaign_id)
    if stores.campaigns.inner:
        raise ConflictError(
            f"{root.campaign_id} is an inner run's: it belongs to the run that spawned it", code="inner"
        )
    with dispatched.dispatcher.job_registry.admission_gate():
        held = stores.campaigns.standing(root)
        stood = None if held is None else (held.campaign_name, held.name)
        campaign_name = sent.into if "into" in sent.model_fields_set else stood and stood[0]
        own = root.label if sent.label is None else sent.label
        name = held.name if held is not None and sent.label is None else own or bare_name(root)
        stands = None if campaign_name is None else (campaign_name, name)
        if stands is not None and stands != stood:
            _refuse_membership(stores, root, *stands)
        if stood is not None and (stands is None or stands[0] != stood[0]):
            file_root(stores, root, *stood, command_id=dispatched.command_id, state="left")
        if stands is not None and stands != stood:
            file_root(stores, root, *stands, command_id=dispatched.command_id)
        if sent.label is not None:
            stores.campaigns.update_campaign(root.campaign_id, label=sent.label)


def _refuse_membership(stores: Stores, root: Campaign, campaign_name: str, name: str) -> None:
    refuse_root_named(stores, campaign_name)
    roots = stores.campaigns.roots(campaign_name)
    if any(other.dataset_name != root.dataset_name for other in roots.held.values()):
        raise ConflictError(
            f"{root.campaign_id} cannot join {campaign_name}: these measured different datasets; nothing in them reads "
            "side by side",
            code="root_off_bench_set",
        )
    if (holder_id := roots.ids.get(name, root.campaign_id)) != root.campaign_id:
        raise ConflictError(
            f"{name} of {campaign_name} is root {holder_id} already; nothing was changed: send a "
            "`label` no root there holds",
            code="root_label_taken",
        )
    # An act minting under the name read its roots before this one asks (`CampaignStore.hold_campaign`).
    if (holder := stores.charges.claimer_of(campaign_name)) is not None:
        money = stores.charges.money()
        hold = money.of_subject("campaign_name", campaign_name, holder)
        if hold is not None and hold.hold_id in money.open:
            raise ConflictError(
                f"another act is minting roots of {campaign_name}; nothing was changed, so retry once it ends",
                code="campaign_busy",
                details={"job_id": holder},
            )


def _opening(wire: DraftCampaignWire) -> Handled[DraftCampaignWire]:
    """The three doors a check-in draft opens by (`reopened`)."""
    return Handled(wire, effect=DraftOpenedEffect(draft_id=wire.draft_id))


async def reopened(replaying: Replaying[Any]) -> DraftCampaignWire:
    """A retry under the first act's key answers the draft it opened, as that draft reads now."""
    effect, stores = replaying.end.effect, replaying.stores
    if not isinstance(effect, DraftOpenedEffect):
        raise replaying.misread(f"a draft-open's ack names no draft, its effect is {effect.kind!r}")
    return await read_draft_wire(stores, owned_draft(stores, effect.draft_id))


def upload_payload(files: Sequence[tuple[str, bytes]], slug: str | None) -> IngestUploadPayload:
    """The files one drop holds, by name, as every door sends them and refused as every door refuses them."""
    sent = [OperatorInputError.validating(UploadedFile, {"filename": name, "blob": blob}) for name, blob in files]
    rows, *others = rows_first(sent)
    stated = {"blob": rows.blob, "filename": rows.filename, "slug": slug, "files": others}
    return OperatorInputError.validating(IngestUploadPayload, stated)


async def ingest_upload(dispatched: Dispatched[IngestUploadPayload]) -> Handled[DraftCampaignWire]:
    stores, sent = dispatched.dispatcher.stores, dispatched.payload
    return _opening(
        await ingest_draft(stores=stores, blob=sent.blob, filename=sent.filename, slug=sent.slug, files=sent.files)
    )


async def open_dataset_draft(dispatched: Dispatched[OpenDatasetDraftPayload]) -> Handled[DraftCampaignWire]:
    stores, name = dispatched.dispatcher.stores, dispatched.payload.dataset_name
    return _opening(await draft_from_dataset(stores=stores, dataset_name=name))


async def open_origin_draft(dispatched: Dispatched[OpenOriginDraftPayload]) -> Handled[DraftCampaignWire]:
    stores, origin_id = dispatched.dispatcher.stores, dispatched.payload.origin_id
    return _opening(await draft_from_origin(stores=stores, origin_id=origin_id))


async def edit_draft_campaign(dispatched: DispatchedToDraft[EditDraftCampaignPayload]) -> DraftCampaignWire:
    stores = dispatched.dispatcher.stores
    draft_id = dispatched.payload.draft_id
    patch = dispatched.payload.patch
    draft, served = await patched_draft(stores, owned_draft(stores, draft_id), patch)
    await asyncio.to_thread(library.bank_versions, stores, patch, experiment=draft_id)
    return await kept_draft_wire(stores, draft, served)


async def edited(replaying: Replaying[EditDraftCampaignPayload]) -> DraftCampaignWire:
    """The draft as it reads now: its key names this patch, so the first act applied it."""
    return await read_draft_wire(replaying.stores, owned_draft(replaying.stores, replaying.payload.draft_id))


def discard_draft(dispatched: Dispatched[DiscardDraftPayload]) -> None:
    """Its draft is owned: the dispatcher refused another's before the filing."""
    drafts = dispatched.dispatcher.stores.drafts
    drafts.discard(drafts.hold(dispatched.payload.draft_id))


def delete_dataset(dispatched: Dispatched[DeleteDatasetPayload]) -> None:
    stores, name = dispatched.dispatcher.stores, dispatched.payload.dataset_name
    with dispatched.dispatcher.job_registry.admission_gate():
        if any(isinstance(d.basis, DatasetBasis) and d.basis.dataset == name for d in owned_drafts(stores)):
            raise ConflictError(f"An open check-in uses {name}. Start it or discard it first.", code="draft_held")
        for campaign in stores.campaigns.list_campaigns(name, lifecycle="all"):
            refuse_taken_campaign(stores, campaign.campaign_id)
        delete_own_definition(stores.dataset_roots, name)


# The refusal of a turn no draft owes; no door sends one to ask: the draft's read serves `turn_owed`.
RESOLVER_NOT_OWED: Final = "resolver_not_owed"


class TurnFailure(enum.StrEnum):
    """Why a paid check-in turn set nothing up, served as `resolver_failed`'s `details.cause` with
    its sentence: the exception's own text rides as its chained cause, never the operator's."""

    said: str

    def __new__(cls, cause: str, said: str) -> Self:
        failure = str.__new__(cls, cause)
        failure._value_ = cause
        failure.said = said
        return failure

    UNPARSED = "reply_unparsed", "The check-in's model answered out of its form twice."
    TIMED_OUT = "timed_out", "The check-in's model did not answer in time."
    FAILED = "failed", "The check-in turn failed before it answered."

    @classmethod
    def of(cls, exc: Exception) -> TurnFailure:
        if isinstance(exc, OptimizerPromptParseError):
            return cls.UNPARSED
        return cls.TIMED_OUT if isinstance(exc, OptimizerTimeoutError) else cls.FAILED


class ResolveOriginResponse(StrictModel):
    """One resolver turn's outcome: the checklist state it left and the post-apply draft."""

    resolution: OriginResolution
    draft: DraftCampaignWire


async def resolve_origin(dispatched: DispatchedToDraft[ResolveOriginPayload]) -> ResolveOriginResponse:
    """Its end keeps the turn's answer: a deduped retry re-spends no LLM call, after a mint too."""
    stores = dispatched.dispatcher.stores
    draft = owned_draft(stores, dispatched.payload.draft_id)
    # Decided here for every door: only the operator's re-run buys a turn the draft does not owe.
    if not (dispatched.payload.rerun or draft.resolver_owed()):
        raise ConflictError(
            "No check-in turn is owed: a turn already set this draft up, or its prompts are "
            "authored. Re-run the check-in to buy one.",
            code=RESOLVER_NOT_OWED,
        )
    source = draft_source(stores, draft)
    served = await source_served(stores, source)
    pipeline = draft_pipeline(stores, draft, served)
    if (refused := await asyncio.to_thread(turn_refusal, stores, draft, pipeline, source.dataset)) is not None:
        raise refused
    try:
        with checkin_readout(stores, draft.draft_id):
            turned = await resolve_origin_turn(stores=stores, draft=draft, pipeline=pipeline)
    except PotterError:
        raise
    except Exception as exc:
        cause = TurnFailure.of(exc)
        raise UnavailableError(
            f"{cause.said} It set nothing up; re-run the check-in to buy another turn.",
            code="resolver_failed",
            details={"cause": cause},
        ) from exc
    # A turn writes no field the pipeline reads, so the declaration read before it holds.
    wire = await kept_draft_wire(stores, turned, served)
    return ResolveOriginResponse(resolution=turned.resolution, draft=wire)


#: Each mode's pass, every one called alike: the stores, the dataset it is scoped to, and `apply`.
_PASS: dict[ArchiveMode, Callable[..., ArchiveReport]] = {
    "compact": compact_measurement_archive,
    "restore": restore_measurement_archive,
    "purge-cold": purge_cold_store,
    "reclaim": reclaim_dataset,
}
assert set(_PASS) == set(get_args(ArchiveMode.__value__)), "an archive mode runs no pass"


def compact_archive(dispatched: Dispatched[CompactArchivePayload]) -> ArchiveReport:
    stores, payload = dispatched.dispatcher.stores, dispatched.payload
    return _PASS[payload.mode](stores, dataset=payload.dataset, apply=payload.apply)


async def compacted_once(_: Replaying[Any]) -> ArchiveReport:
    # A deduped retry replays an EMPTY report: re-running `purge-cold` would report gone bytes deleted twice.
    return ArchiveReport()
