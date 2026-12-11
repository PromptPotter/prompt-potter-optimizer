"""An upload's start (`application/datasets/draft_campaign.py`): the scorer it drafts, its pipelines, what lands
before its plan, and the origin it sends."""

import asyncio
import contextlib
from collections.abc import Callable

import pytest
from factories import PROMPT_INFO, pipeline_schema, prompted, samples
from offline_world import LLM_ONLY_NODE, Router, prompt_node

from promptpotter.application.bench.task_context import CheckinOutput
from promptpotter.application.commands import launching
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import dispatch_launch
from promptpotter.application.datasets import ingest, origin_resolve
from promptpotter.application.datasets.authored import read_dataset_definition
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.origin_resolve import build_origin_consultation
from promptpotter.application.datasets.prompts import declared_origin_prompts
from promptpotter.application.initialization import mint as init_mint
from promptpotter.application.initialization.mint import resolve_cycle_plan
from promptpotter.application.initialization.stages import Inline
from promptpotter.application.initialization.wiring import laid_session
from promptpotter.application.pipeline_resolve import (
    basis_source,
    draft_pipeline,
    draft_source,
    laid_reply_form,
    source_served,
)
from promptpotter.application.scoring.formula.compiler import scoring_matcher
from promptpotter.application.scoring.formula.matchers import reply_form
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank
from promptpotter.domain.bench import DatasetSplit, partition_bank
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.checkin_draft import DraftFile, UploadBasis
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import StartCheckinPayload
from promptpotter.domain.connector import ConnectorName
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.pipeline_schema import REPLY_FORM_FIELD, NodeKind, PipelineNode
from promptpotter.domain.search_point import JobSearchPoint, TaskDecomposition
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PayloadInvalidError, SlugTakenError


@pytest.mark.usefixtures("offline")
def test_an_upload_drafts_the_scorer_its_gold_fits_and_enumerates_labels_for_a_label_reader_alone(
    built_stores: Stores,
) -> None:
    # A gold of JSON objects graded by `label_match` laid its objects in the reply form as labels.
    gold = ('"{""tag"": [""billing""]}"', '"{""tag"": [""refund"", ""billing""]}"')
    rows = "".join(f"query {i},{gold[i % 2]}\n" for i in range(12)).encode()
    landed = asyncio.run(ingest.ingest_draft(stores=built_stores, blob=b"q,a\n" + rows, filename="obj.csv"))
    upload = owned_draft(built_stores, landed.draft_id)
    columns = EditDraftPatch.model_validate({"column_query": "q", "column_ground_truth": "a"})
    columned, served = asyncio.run(patched_draft(built_stores, upload, columns))
    laid = draft_pipeline(built_stores, columned, served)
    assert scoring_matcher(laid.cycle.config) == "fields_match", "an object gold drafted a scorer it does not fit"
    assert laid.labels is None, "a scorer reading no label set had the bank's objects enumerated as labels"
    relabelled = draft_pipeline(built_stores, columned.patch(config={"scoring": {"matcher": "label_match"}}), served)
    assert relabelled.labels is not None, "a label reader's closed set went unenumerated"


def test_a_mode_pick_switches_an_upload_between_its_connectors_pipelines(built_stores: Stores, offline: Router) -> None:
    # TermNorm serves a `default` beyond the upload chain (`llm_only`): a pick runs it, and the
    # definition its Start writes walks it.
    offline.backend.nodes = {
        "web_search": prompt_node("web_search", {"instruction": "Search it."}),
        "llm_only": LLM_ONLY_NODE,
    }
    landed = asyncio.run(ingest.ingest_draft(stores=built_stores, blob=b"q,a\nx,1\ny,2\n", filename="up.csv"))
    upload = owned_draft(built_stores, landed.draft_id)
    assert list(
        draft_pipeline(
            built_stores, upload, asyncio.run(source_served(built_stores, draft_source(built_stores, upload)))
        ).chain.active_steps
    ) == ["llm_only"]
    picked, served = asyncio.run(
        patched_draft(built_stores, upload, EditDraftPatch.model_validate({"mode": "default"}))
    )
    laid = draft_pipeline(built_stores, picked, served)
    assert list(laid.chain.active_steps) == ["web_search", "llm_only"], (
        "a check-in's mode pick left the upload on its connector's upload chain"
    )
    assert draft_source(built_stores, picked).local["pipelines"] == {"default": ["web_search", "llm_only"]}, (
        "the definition an upload's Start writes walks another chain than was picked"
    )


@pytest.mark.usefixtures("offline")
def test_the_check_in_model_reads_no_held_out_row_and_inits_on_the_pipeline_checked(built_stores: Stores) -> None:
    checkin_bank = samples(40, "TRUE", query="claim ")
    built_stores.tenant_datasets.put_bank(heldout := Bank.of(checkin_bank))
    built_stores.tenant_datasets.relabel("heldout", heldout.dataset_hash)
    dataset_dir = built_stores.tenant_datasets.dataset_dir("heldout")
    dataset_dir.mkdir(parents=True)
    (dataset_dir / DEFINITION_FILE).write_text(
        "pipeline:\n  connector: termnorm\ncampaign:\n  scoring: label_match(predicted, ground_truth)\n"
        "  dataset_split:\n    bench: 30\n  optimization:\n    degradation_threshold: 0.4\n",
        encoding="utf-8",
    )

    cut = asyncio.run(ingest.draft_from_dataset(stores=built_stores, dataset_name="heldout"))
    draft = owned_draft(built_stores, cut.draft_id)
    served = asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))
    content = build_origin_consultation(draft, draft_pipeline(built_stores, draft, served)).user_content
    bench_rows = partition_bank(checkin_bank, DatasetSplit(bench=30, demo=0, tolerance=0), seed=0).bench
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
def test_an_uploads_start_asks_the_mints_refusals_before_its_dataset_lands(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    # A refused Start takes no slug and its retry is refused the same way, never as a collision;
    # the draft each Start refuses is the one the next Start renames.
    landed = asyncio.run(ingest.ingest_draft(stores=built_stores, blob=b"q,a\nx,1\ny,2\nz,1\n", filename="tiny.csv"))
    uploaded = owned_draft(built_stores, landed.draft_id)
    starved = {"l1_generate": {"config": {"model": "deepseek/deepseek-v4-flash", "max_tokens": 64}}}
    built_stores.drafts.write_draft(
        uploaded.patch(
            column_query="q",
            column_ground_truth="a",
            raw_task_description="Tag each row.",
            config={"optimization": {"optimizer": "potter", "nodes": starved}},
        )
    )
    monkeypatch.setattr(launching, "assert_origin_ready", lambda _draft, _pipeline: None)
    for attempt in ("first", "retry"):
        with pytest.raises(PayloadInvalidError):
            asyncio.run(
                dispatch_launch(
                    CommandDispatcher(built_stores, inline=Inline()),
                    CommandCall(StartCheckinPayload(draft_id=uploaded.draft_id), attempt, door=Door.HOST),
                )
            )
        assert not built_stores.tenant_datasets.dataset_dir(uploaded.slug).exists(), (
            f"the {attempt} refused Start committed its dataset"
        )
    # A name the install gained since the draft claimed it is refused at Start, leaving nothing
    # behind: no cut, no bank, no definition.
    write_yaml(
        built_stores.install_datasets_root / "email-tagging" / DEFINITION_FILE, {"pipeline": {"connector": "termnorm"}}
    )
    built_stores.drafts.write_draft(owned_draft(built_stores, uploaded.draft_id).patch(slug="email-tagging"))
    banks = built_stores.account_dir / "banks"
    held_before = sorted((p.name, p.read_bytes()) for p in banks.glob("*") if p.is_file())
    with pytest.raises(SlugTakenError):
        asyncio.run(
            dispatch_launch(
                CommandDispatcher(built_stores, inline=Inline()),
                CommandCall(StartCheckinPayload(draft_id=uploaded.draft_id), "onto-install", door=Door.HOST),
            )
        )
    assert not built_stores.tenant_datasets.dataset_dir("email-tagging").exists(), (
        "a Start landed an account's definition over the install's"
    )
    assert sorted((p.name, p.read_bytes()) for p in banks.glob("*") if p.is_file()) == held_before, (
        "a refused Start recorded a cut"
    )


@pytest.mark.usefixtures("offline")
def test_an_uploads_start_lands_nothing_before_its_first_plan(built_stores: Stores) -> None:
    rows = "".join(f"query {i},{i % 3}\n" for i in range(40)).encode()
    landed = asyncio.run(ingest.ingest_draft(stores=built_stores, blob=b"q,a\n" + rows, filename="rows.csv"))
    draft = owned_draft(built_stores, landed.draft_id).patch(
        column_query="q", column_ground_truth="a", raw_task_description="Tag each row."
    )
    built_stores.drafts.write_draft(draft)
    served = asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))

    async def first_plan() -> None:
        with built_stores.drafts.hold(draft.draft_id) as claim:
            async with init_mint.open_source(built_stores, None, None, claim=claim, served=served) as opened:
                session, config = laid_session(opened.session, opened.layers)
                resolve_cycle_plan(session, config, Optimize(), session.bank.samples)

    asyncio.run(first_plan())
    assert not built_stores.tenant_datasets.dataset_dir(draft.slug).exists(), (
        "a Start landed its definition before its plan passed"
    )


def _labelled_upload(stores: Stores, **origin: str) -> DraftFile:
    """An upload whose truth is one of two labels, its check-in confirmed."""
    rows = "".join(f"query {i},{('TRUE', 'FALSE')[i % 2]}\n" for i in range(40)).encode()
    landed = asyncio.run(ingest.ingest_draft(stores=stores, blob=b"q,a\n" + rows, filename="tf.csv"))
    draft = owned_draft(stores, landed.draft_id).patch(
        column_query="q",
        column_ground_truth="a",
        raw_task_description="Tag each row.",
        origin_prompts={"llm_only": origin} if origin else {},
    )
    stores.drafts.write_draft(draft)
    return draft


def _sent_origin(stores: Stores, draft: DraftFile) -> tuple[OptSearchPoint, JobSearchPoint]:
    """*draft*'s Start's origin, and what its first walk sends."""
    served = asyncio.run(source_served(stores, draft_source(stores, draft)))

    async def first_plan() -> tuple[OptSearchPoint, JobSearchPoint]:
        with stores.drafts.hold(draft.draft_id) as claim:
            async with init_mint.open_source(stores, None, None, claim=claim, served=served) as op:
                session, config = laid_session(op.session, op.layers)
                plan = resolve_cycle_plan(session, config, Optimize(), session.bank.samples)
                points = PointContext(plan.schema, plan.framing, plan.partition.demo)
                return plan.origin, points.job(plan.origin)

    return asyncio.run(first_plan())


@pytest.mark.usefixtures("offline")
def test_a_closed_label_origin_holds_no_reply_form_and_sends_its_scorers(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    # A check-in once authored a bolded JSON object over a TRUE/FALSE truth: `label_match` read
    # the whole object, so every reply scored 0 (`origin_none_right`).
    draft = _labelled_upload(built_stores)
    asked = CheckinOutput(task_intent="Tag the row.", answer_format='Reply **{"label": "TRUE"}**.')

    async def answered(**_: object) -> tuple[CheckinOutput, int]:
        return asked, 0

    monkeypatch.setattr(origin_resolve, "run_checkin", answered)
    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    served = asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))
    pipeline = draft_pipeline(built_stores, draft, served)
    turn = asyncio.run(origin_resolve.resolve_origin_turn(stores=built_stores, draft=draft, pipeline=pipeline))
    built_stores.drafts.write_draft(turn)
    origin, sent = _sent_origin(built_stores, turn)
    assert REPLY_FORM_FIELD not in origin.prompt("llm_only").fields, "the individual holds a form"
    form = reply_form("label_match", ("FALSE", "TRUE"))
    assert form is not None, "guard: label_match declares a form"
    tail = list(sent.prompt_fields["llm_only"].values())[-1]
    wanted = f"{form.text}\nChoose exactly one of these labels: FALSE | TRUE"
    assert tail == wanted, f"the origin sends {tail!r}, not the form its matcher reads"


@pytest.mark.usefixtures("offline")
def test_a_reply_form_authored_where_the_scorer_declares_one_is_refused_by_one_def(built_stores: Stores) -> None:
    authored = {REPLY_FORM_FIELD: "Say **yes**."}
    dataset_dir = built_stores.tenant_datasets.dataset_dir("formed")
    dataset_dir.mkdir(parents=True)
    (dataset_dir / DEFINITION_FILE).write_text("pipeline:\n  connector: termnorm\n", "utf-8")
    (dataset_dir / "origin.yaml").write_text(f"llm_only:\n  {REPLY_FORM_FIELD}: x\n", "utf-8")
    formed = read_dataset_definition(resolve_dataset(built_stores, "formed"))
    assert formed is not None, "guard: the dataset reads"
    chain = laid_reply_form(
        pipeline_schema([PipelineNode(name="llm_only", kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True)]),
        reply_form("label_match", None),
    )
    points = PointContext(schema=chain, framing=TaskDecomposition(), demo=[])
    doors: dict[str, Callable[[], object]] = {
        "origin.yaml": lambda: declared_origin_prompts(formed, chain.prompt_nodes()),
        "a check-in's Start": lambda: _sent_origin(built_stores, _labelled_upload(built_stores, **authored)),
        "an individual's render": lambda: points.job(prompted("llm_only", **authored)),
    }
    for door, act in doors.items():
        with pytest.raises(PayloadInvalidError) as refused:
            act()
        assert refused.traceback[-1].name == "refuse_scorers_field", f"{door} refused it by its own code"


# ---------------------------------------------------------------------------
# A draft names its connector once, validated
# ---------------------------------------------------------------------------


def test_an_upload_on_a_connector_serving_no_uploads_is_refused_where_it_resolves(built_stores: Stores) -> None:
    # A `draft.json` naming any registered connector resolved, past the edit's own check.
    on_n8n = UploadBasis(connector=ConnectorName("n8n"), kept="x")
    with pytest.raises(PayloadInvalidError):
        basis_source(built_stores, on_n8n, {})
