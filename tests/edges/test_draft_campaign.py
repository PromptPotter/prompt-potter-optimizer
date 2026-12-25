"""An upload's check-in (`application/datasets/draft_campaign.py`): the rows its model reads and the
pipeline its run inits on."""

import asyncio

import pytest
from factories import samples

from promptpotter.application.datasets import ingest
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.origin_resolve import build_origin_consultation
from promptpotter.application.initialization import mint as init_mint
from promptpotter.application.pipeline_resolve import draft_pipeline, draft_source, source_served
from promptpotter.domain.bank import Bank
from promptpotter.domain.bench import DatasetSplit, partition_bank
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.stores import Stores


@pytest.mark.usefixtures("offline")
def test_the_check_in_model_reads_no_held_out_row_and_inits_on_the_pipeline_checked(built_stores: Stores) -> None:
    checkin_bank = samples(40, "TRUE", query="claim ")
    built_stores.tenant_datasets.put_bank(heldout := Bank.of(checkin_bank))
    built_stores.tenant_datasets.relabel("heldout", heldout.dataset_hash)
    dataset_dir = built_stores.tenant_datasets.dataset_dir("heldout")
    dataset_dir.mkdir(parents=True)
    (dataset_dir / DEFINITION_FILE).write_text(
        "pipeline:\n  connector: termnorm\ncampaign:\n  evaluator:\n    fitness: clamp(label_match(predicted, ground_truth))\n"
        "  dataset_split:\n    bench: 30\n  optimization:\n    degradation_threshold: 0.4\n",
        encoding="utf-8",
    )

    cut = asyncio.run(ingest.draft_from_dataset(stores=built_stores, dataset_name="heldout"))
    draft = owned_draft(built_stores, cut.draft_id)
    served = asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))
    content = build_origin_consultation(draft, draft_pipeline(built_stores, draft, served)).user_content
    bench_rows = partition_bank(checkin_bank, DatasetSplit(bench=30, demo=0, validation=0, tolerance=0), seed=0).bench
    assert not [s.id for s in bench_rows if f'"{s.query}"' in content], "a bench row reached the resolver"

    async def opened_schema() -> object:
        with built_stores.drafts.hold(draft.draft_id) as claim:
            async with init_mint.open_source(built_stores, None, None, claim=claim, served=served) as opened:
                return opened.session.pipeline_read.declared_schema()

    checked = draft_pipeline(built_stores, draft, served).read.declared_schema()
    assert asyncio.run(opened_schema()) == checked, (
        "the run inits on another pipeline than the one its Start was checked against"
    )


@pytest.mark.usefixtures("offline")
def test_the_check_in_model_reads_no_row_an_upload_keeps_back(built_stores: Stores) -> None:
    table = "query,ground_truth\n" + "".join(f"claim {i},{i % 2 == 0}\n" for i in range(150))
    cut = asyncio.run(ingest.ingest_draft(stores=built_stores, blob=table.encode(), filename="claims.csv"))
    draft = owned_draft(built_stores, cut.draft_id)
    pipeline = draft_pipeline(
        built_stores, draft, asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))
    )
    assert pipeline.bank is not None
    config = pipeline.cycle.config
    bench_rows = partition_bank(pipeline.bank.samples, config.dataset_split, seed=config.run_seed).bench
    assert len(bench_rows) == 30, "an upload keeps a fifth of its rows back"
    content = build_origin_consultation(draft, pipeline).user_content
    assert not [s.id for s in bench_rows if f'"{s.query}"' in content], "a kept-back row reached the resolver"
