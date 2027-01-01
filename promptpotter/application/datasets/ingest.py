import asyncio
from typing import Any

from promptpotter.application.account_holdings import record_upload
from promptpotter.application.datasets.draft_build import DraftCampaignWire, kept_draft_wire
from promptpotter.application.datasets.draft_campaign import default_slug_from_filename, new_draft, owned_drafts
from promptpotter.application.datasets.draft_patch import drafted_split, patched_draft
from promptpotter.application.datasets.prompts import origin_prompts, starting_point
from promptpotter.application.datasets.startability import checkin_bank, offered_dataset
from promptpotter.application.datasets.tabular_ingest import IngestError, file_extension, parse_table
from promptpotter.application.origin_listing import canonical_origin_campaign
from promptpotter.application.pipeline_resolve import (
    cycle_config,
    declared_config,
    draft_pipeline,
    draft_source,
    source_served,
)
from promptpotter.connectors import uploading
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.change import taken_over
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile, UploadBasis
from promptpotter.domain.command_payloads import IngestUploadPayload
from promptpotter.domain.connector import ConnectorName
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.opt_search_point import Author
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.infrastructure.llm.capabilities import refresh_model_capabilities
from promptpotter.infrastructure.store.dataset_access import claim_own_definition, shipped_defaults
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.identity import CAMPAIGN_CREATE_CAP, require_capability


async def _open_checkin(stores: Stores) -> None:
    """Every check-in ingress starts here: the gate is asked before anything is kept or fetched."""
    require_capability(stores.identity, CAMPAIGN_CREATE_CAP, subject="check-in mint")
    await refresh_model_capabilities(stores.root.home)


def _first_blank_rows(headers: list[str], rows: list[dict[str, str]]) -> dict[str, int]:
    blank: dict[str, int] = {}
    for ordinal, row in enumerate(rows, start=1):
        for header in headers:
            if header not in blank and not row.get(header, ""):
                blank[header] = ordinal
    return blank


async def ingest_draft(stores: Stores, sent: IngestUploadPayload, press: str) -> DraftCampaignWire:
    await _open_checkin(stores)
    blob, filename = sent.blob, sent.filename
    table = await asyncio.to_thread(parse_table, blob, filename)
    base_slug = sent.slug or default_slug_from_filename(filename or "upload")
    try:
        validate_dataset_name(base_slug)
    except ValueError as exc:
        raise IngestError(reason="bad_slug", message=str(exc)) from None
    # Raised before the upload or the draft is kept, so a refused one leaves nothing.
    claim_own_definition(stores.dataset_roots, base_slug, new=True)
    kept = stores.tenant_datasets.keep_upload(blob, file_extension(filename))
    record_upload(stores, filename=filename, kept=kept)

    connector = uploading(shipped_defaults(stores.root, "pipeline")["connector"]).name
    draft = new_draft(
        slug=base_slug,
        basis=UploadBasis(connector=ConnectorName(connector), kept=kept.name),
        n_samples=len(table.rows),
        sample_preview=list(table.rows),
        headers=list(table.headers),
        first_blank_row=_first_blank_rows(list(table.headers), list(table.rows)),
    )
    draft = draft.patch(sheet=table.sheet)
    draft, served = await patched_draft(stores, draft, EditDraftPatch(files=sent.files or None), press)
    return await kept_draft_wire(stores, await asyncio.to_thread(drafted_split, stores, draft, served), served)


async def draft_from_dataset(
    *, stores: Stores, dataset_name: str, origin_campaign: Campaign | None = None
) -> DraftCampaignWire:
    await _open_checkin(stores)
    dataset = offered_dataset(stores, dataset_name)
    if origin_campaign is None and (reopened := _open_checkin_of(stores, dataset_name)):
        served = await source_served(stores, draft_source(stores, reopened))
        return await kept_draft_wire(stores, await asyncio.to_thread(drafted_split, stores, reopened, served), served)
    task = dataset.framing.description or None
    # The dataset's block is the draft's basis: the draft sets only what the origin's declaration laid on its nodes.
    config: dict[str, Any] = {}
    if origin_campaign is not None:
        declared = declared_config(stores, origin_campaign).config
        config = declared.model_dump(
            mode="json", exclude_unset=True, include={"pipeline_overlay", "optimizer_narrowing"}
        )
    checkin_bank(stores, dataset)
    draft = new_draft(
        slug=dataset_name.lower(),
        basis=DatasetBasis(
            dataset=dataset_name, opened_from_origin=None if origin_campaign is None else origin_campaign.origin_id
        ),
        n_samples=0,
        sample_preview=[],
        headers=["query", "ground_truth"],
    )
    served = await source_served(stores, draft_source(stores, draft))
    chain = draft_pipeline(stores, opened := draft, served).chain
    prompts = origin_prompts(dataset, chain.running)
    if origin_campaign is not None and (ran := cycle_config(stores, origin_campaign.root_cycle)).origin is not None:
        stood = starting_point(dataset, chain.prompt_nodes(), ran)
        prompts = stood.prompts
        draft = draft.patch(written=taken_over(origin_campaign.campaign_id, "C0", stood.lineage.variations))
    draft = draft.patch(
        {} if task is None else {"task_description": Provenance.CONFIRMED},
        raw_task_description=task,
        config=config,
        origin_prompts={node: dict(prompt.fields) for node, prompt in prompts.items()},
        answer_terms=dataset.answer_terms,
    )
    if not draft.written:
        draft = draft.credited(Author(kind="dataset", name=dataset_name), opened, chain)
    return await kept_draft_wire(stores, await asyncio.to_thread(drafted_split, stores, draft, served), served)


def _open_checkin_of(stores: Stores, dataset_name: str) -> DraftFile | None:
    """The newest check-in of *dataset_name*: a second pick reopens it, never a twin no row tells apart."""
    return max(
        (
            draft
            for draft in owned_drafts(stores)
            if isinstance(b := draft.basis, DatasetBasis) and (b.dataset, b.opened_from_origin) == (dataset_name, None)
        ),
        key=lambda draft: draft.created_at,
        default=None,
    )


async def draft_from_origin(*, stores: Stores, origin_id: str) -> DraftCampaignWire:
    campaign = canonical_origin_campaign(stores, origin_id)
    if campaign is None:
        raise NotFoundError(f"Origin '{origin_id}' not found", code="command_target_not_found")
    return await draft_from_dataset(stores=stores, dataset_name=campaign.dataset_name, origin_campaign=campaign)
