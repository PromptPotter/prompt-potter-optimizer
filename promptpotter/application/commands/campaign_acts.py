"""The acts on a campaign's data: its lifecycle and label, its check-in draft's doors and turns, the archive."""

import asyncio
import enum
from collections.abc import Awaitable, Callable
from typing import Any, Final, Self, get_args

from promptpotter.application import library
from promptpotter.application.commands.dispatcher import Applier, Dispatched, DispatchedToDraft, Replaying
from promptpotter.application.datasets.draft_build import DraftCampaignWire, kept_draft_wire, read_draft_wire
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.ingest import draft_from_dataset, draft_from_origin, ingest_draft
from promptpotter.application.datasets.origin_resolve import resolve_origin_turn
from promptpotter.application.jobs.launcher.opening import destroying
from promptpotter.application.maintenance.archive_maintenance import (
    ArchiveReport,
    compact_measurement_archive,
    purge_cold_store,
    reclaim_dataset,
    restore_measurement_archive,
)
from promptpotter.application.pipeline_resolve import draft_pipeline, draft_source, source_served, unrunnable_refusal
from promptpotter.domain.checkin_draft import OriginResolution
from promptpotter.domain.command_effects import DraftOpenedEffect
from promptpotter.domain.command_payloads import (
    ArchiveCampaignPayload,
    ArchiveMode,
    CompactArchivePayload,
    DiscardDraftPayload,
    EditDraftCampaignPayload,
    IngestUploadPayload,
    LifecyclePayload,
    OpenDatasetDraftPayload,
    OpenOriginDraftPayload,
    ResolveOriginPayload,
    SetCampaignLabelPayload,
    UnarchiveCampaignPayload,
)
from promptpotter.domain.failures import OptimizerPromptParseError
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.data_root import strip_to_keepsake
from promptpotter.shared.errors import (
    ConflictError,
    OperatorInputError,
    OptimizerTimeoutError,
    PotterError,
    UnavailableError,
)


async def campaign_lifecycle(dispatched: Dispatched[LifecyclePayload]) -> Applier[object]:
    dispatcher, payload = dispatched.dispatcher, dispatched.payload
    stores, campaign_id = dispatcher.stores, payload.campaign_id

    def _apply() -> None:
        if isinstance(payload, UnarchiveCampaignPayload):
            # It destroys nothing, so it takes no destroyer's guard.
            stores.campaigns.unarchive_campaign(campaign_id)
            return
        with destroying(stores, dispatcher.job_registry, campaign_id):
            if isinstance(payload, ArchiveCampaignPayload):
                stores.campaigns.archive_campaign(campaign_id)
                return
            stores.campaigns.delete_campaign(campaign_id, keep_results=payload.keep_results)
            if payload.keep_results:
                strip_to_keepsake(stores.campaigns.campaign_root_dir(campaign_id))

    return Applier.blocking(_apply)


async def set_campaign_label(dispatched: Dispatched[SetCampaignLabelPayload]) -> Applier[object]:
    """Identity-neutral: ``label`` is not in ``root_content_hash``, so a rename voids no banked origin."""
    campaigns = dispatched.dispatcher.stores.campaigns
    campaign_id, label = dispatched.payload.campaign_id, dispatched.payload.label
    return Applier.blocking(lambda: campaigns.update_campaign(campaign_id, label=label))


def _opening(run: Callable[[], Awaitable[DraftCampaignWire]]) -> Applier[DraftCampaignWire]:
    """The three doors a check-in draft opens by (`reopened`)."""
    return Applier(run, effect_fn=lambda wire: DraftOpenedEffect(draft_id=wire.draft_id))


async def reopened(replaying: Replaying[Any]) -> DraftCampaignWire:
    """A retry under the first act's key answers the draft it opened, as that draft reads now."""
    effect, stores = replaying.end.effect, replaying.stores
    if not isinstance(effect, DraftOpenedEffect):
        raise replaying.misread(f"a draft-open's ack names no draft, its effect is {effect.kind!r}")
    return await read_draft_wire(stores, owned_draft(stores, effect.draft_id))


def upload_payload(blob: bytes, filename: str, slug: str | None) -> IngestUploadPayload:
    """A file as every door sends it, refused as every door refuses it."""
    return OperatorInputError.validating(IngestUploadPayload, {"blob": blob, "filename": filename, "slug": slug})


async def ingest_upload(dispatched: Dispatched[IngestUploadPayload]) -> Applier[DraftCampaignWire]:
    stores, sent = dispatched.dispatcher.stores, dispatched.payload
    return _opening(lambda: ingest_draft(stores=stores, blob=sent.blob, filename=sent.filename, slug=sent.slug))


async def open_dataset_draft(dispatched: Dispatched[OpenDatasetDraftPayload]) -> Applier[DraftCampaignWire]:
    stores, name = dispatched.dispatcher.stores, dispatched.payload.dataset_name
    return _opening(lambda: draft_from_dataset(stores=stores, dataset_name=name))


async def open_origin_draft(dispatched: Dispatched[OpenOriginDraftPayload]) -> Applier[DraftCampaignWire]:
    stores, origin_id = dispatched.dispatcher.stores, dispatched.payload.origin_id
    return _opening(lambda: draft_from_origin(stores=stores, origin_id=origin_id))


async def edit_draft_campaign(dispatched: DispatchedToDraft[EditDraftCampaignPayload]) -> Applier[DraftCampaignWire]:
    stores = dispatched.dispatcher.stores
    draft_id = dispatched.payload.draft_id
    patch = dispatched.payload.patch
    draft, served = await patched_draft(stores, owned_draft(stores, draft_id), patch)

    async def _apply() -> DraftCampaignWire:
        await asyncio.to_thread(library.bank_versions, stores, patch, experiment=draft_id)
        return await kept_draft_wire(stores, draft, served)

    return Applier(_apply)


async def edited(replaying: Replaying[EditDraftCampaignPayload]) -> DraftCampaignWire:
    """The draft as it reads now: its key names this patch, so the first act applied it."""
    return await read_draft_wire(replaying.stores, owned_draft(replaying.stores, replaying.payload.draft_id))


async def discard_draft(dispatched: Dispatched[DiscardDraftPayload]) -> Applier[object]:
    stores = dispatched.dispatcher.stores
    draft_id = owned_draft(stores, dispatched.payload.draft_id).draft_id

    async def _apply() -> None:
        stores.drafts.discard(stores.drafts.hold(draft_id))

    return Applier(_apply)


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


async def resolve_origin(dispatched: DispatchedToDraft[ResolveOriginPayload]) -> Applier[ResolveOriginResponse]:
    stores = dispatched.dispatcher.stores
    draft_id = dispatched.payload.draft_id
    draft = owned_draft(stores, draft_id)
    # Decided here for every door, before anything is filed: only the operator's re-run buys a
    # turn the draft does not owe.
    if not (dispatched.payload.rerun or draft.resolver_owed()):
        raise ConflictError(
            "No check-in turn is owed: a turn already set this draft up, or its prompts are "
            "authored. Re-run the check-in to buy one.",
            code=RESOLVER_NOT_OWED,
        )
    # Before the paid call: the turn's prompt slots are the chain's declared prompt fields, and no turn
    # is bought on what run init refuses (the routes stand: a turn may set the model that clears one).
    source = draft_source(stores, draft)
    served = await source_served(stores, source)
    pipeline = draft_pipeline(stores, draft, served)
    if (refused := unrunnable_refusal(pipeline, draft.dataset_name, source.dataset)) is not None:
        raise refused

    async def _apply() -> ResolveOriginResponse:
        try:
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

    # Its end keeps the turn's answer: a deduped retry re-spends no LLM call, after a mint too.
    return Applier(_apply)


#: Each mode's pass, every one called alike: the stores, the dataset it is scoped to, and `apply`.
_PASS: dict[ArchiveMode, Callable[..., ArchiveReport]] = {
    "compact": compact_measurement_archive,
    "restore": restore_measurement_archive,
    "purge-cold": purge_cold_store,
    "reclaim": reclaim_dataset,
}
assert set(_PASS) == set(get_args(ArchiveMode.__value__)), "an archive mode runs no pass"


async def compact_archive(dispatched: Dispatched[CompactArchivePayload]) -> Applier[ArchiveReport]:
    """`inventory` has no arm on purpose: this highway records a `CommandRecord` per call, which would bill a read."""
    stores, payload = dispatched.dispatcher.stores, dispatched.payload

    async def _apply() -> ArchiveReport:
        return _PASS[payload.mode](stores, dataset=payload.dataset, apply=payload.apply)

    return Applier(_apply)


async def compacted_once(_: Replaying[Any]) -> ArchiveReport:
    # A deduped retry replays an EMPTY report: re-running `purge-cold` would report gone bytes deleted twice.
    return ArchiveReport()
