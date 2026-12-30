import asyncio

from promptpotter.application.account_holdings import record_upload
from promptpotter.application.bench.fork import carried
from promptpotter.application.cycle_addressing import resolve_subject
from promptpotter.application.datasets.draft_build import DraftCampaignWire, kept_draft_wire
from promptpotter.application.datasets.draft_campaign import default_slug_from_filename, new_draft, owned_drafts
from promptpotter.application.datasets.draft_patch import drafted_split, patched_draft
from promptpotter.application.datasets.loaders import opened_bank
from promptpotter.application.datasets.prompts import starting_point
from promptpotter.application.datasets.startability import checkin_bank, labelled_rows, offered_dataset
from promptpotter.application.datasets.tabular_ingest import IngestError, file_extension, read_tabular
from promptpotter.application.initialization.roots import bare_name, campaign_asked, root_name, spelled
from promptpotter.application.pipeline_resolve import copied_start, draft_pipeline, draft_source, source_served
from promptpotter.connectors import uploading
from promptpotter.domain.checkin_draft import DatasetBasis, UploadBasis
from promptpotter.domain.command_payloads import IngestUploadPayload, OpenDatasetDraftPayload
from promptpotter.domain.connector import ConnectorName
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.draft_edit import EditDraftPatch, RootStart, StartAsked
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.infrastructure.llm.capabilities import refresh_model_capabilities
from promptpotter.infrastructure.store.dataset_access import claim_own_definition, shipped_defaults
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError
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
    table = await read_tabular(blob, filename)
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
    draft, served = await patched_draft(stores, draft, EditDraftPatch(files=sent.files or None), press)
    return await kept_draft_wire(stores, await asyncio.to_thread(drafted_split, stores, draft, served), served)


async def draft_from_dataset(stores: Stores, asked: OpenDatasetDraftPayload, command_id: str) -> DraftCampaignWire:
    """The dataset's start as a draft, or its named campaign's own, whose root joins that one's campaign."""
    await _open_checkin(stores)
    dataset_name, campaign_id, source = asked.dataset_name, asked.campaign_id, None
    dataset = offered_dataset(stores, dataset_name)
    if campaign_id is not None:
        campaign_id = resolve_subject(stores, Subject(campaign_id)).campaign_id
        source = stores.campaigns.campaign(campaign_id)
        if source.dataset_name != dataset_name:
            raise OperatorInputError(f"{campaign_id} measured {source.dataset_name}, not {dataset_name}")
    basis = DatasetBasis(dataset=dataset_name, campaign_id=campaign_id)
    # A second pick reopens the newest, never a twin no row tells apart.
    held = [draft for draft in owned_drafts(stores) if draft.basis == basis]
    if reopened := max(held, key=lambda draft: draft.created_at, default=None):
        return await kept_draft_wire(stores, reopened, await source_served(stores, draft_source(stores, reopened)))
    # A campaign's own start ran on its rows already, labelled or not.
    n_samples = len(
        labelled_rows(checkin_bank(stores, dataset).samples) if source is None else opened_bank(stores, dataset).samples
    )
    draft = new_draft(
        slug=dataset_name.lower(),
        basis=basis,
        n_samples=n_samples,
        sample_preview=[],
        headers=["query", "ground_truth"],
    )
    served = await source_served(stores, draft_source(stores, draft))
    if source is None:
        opened = draft_pipeline(stores, draft, served)
        stood = starting_point(dataset, opened.chain.prompt_nodes(), opened.cycle)
        prompts, written = stood.prompts, stood.lineage.variations
    else:
        copied = copied_start(stores, draft, dataset)
        assert copied is not None, "its basis names the campaign it copies"
        prompts, written = copied.origin_prompts, copied.written
        label = f"{(spelled(root_name(stores, source)) or spelled(bare_name(source)))[:62]}-2"
        into = campaign_asked(stores, None, command_id, source)
        budget = carried(stores, source.root_hop, copied=True)
        asks = StartAsked(roots=[RootStart(label=label)], into=into, budget=budget)
        draft = draft.patch(start=asks, resolver_ran=True)
    task = dataset.framing.description or None
    draft = draft.patch(
        {} if task is None else {"task_description": Provenance.CONFIRMED},
        raw_task_description=task,
        origin_prompts={node: dict(prompt.fields) for node, prompt in prompts.items()},
        written=written,
        answer_terms=dataset.answer_terms,
    )
    return await kept_draft_wire(stores, await asyncio.to_thread(drafted_split, stores, draft, served), served)
