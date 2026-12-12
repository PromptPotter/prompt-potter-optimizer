"""A check-in's draft through its doors (`domain/checkin_draft.py`, `application/datasets/draft_campaign.py`): the
chain it reaches the mint on, the space it freezes, and the turns it buys."""

import asyncio
import contextlib
import json
import sys
import time
from collections.abc import Callable
from typing import Any, NamedTuple

import pytest
from offline_world import Router
from pydantic import SecretStr, ValidationError
from rules.identity_values import _chain_schema, _connector_config
from world import World

from promptpotter.application.bench.task_context import CheckinOutput, OriginFinding
from promptpotter.application.commands import campaign_acts
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.datasets import ingest, origin_resolve
from promptpotter.application.datasets.authored import draft_definition, runnable_definition
from promptpotter.application.datasets.draft_build import draft_wire, reopen_draft
from promptpotter.application.datasets.draft_campaign import DraftCriterion, draft_criterion, new_draft, owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.origin_resolve import raised_commands
from promptpotter.application.head_to_head_price import price_head_to_head
from promptpotter.application.initialization.mint import upload_documents
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    draft_pipeline,
    draft_source,
    source_config,
    source_served,
)
from promptpotter.application.pipeline_responses import node_rows
from promptpotter.application.scoring.formula.compiler import campaign_terms
from promptpotter.config.settings import settings
from promptpotter.connectors import upload_connector
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import ResolveOriginPayload
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.failures import OptimizerPromptParseError
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.pipeline_schema import NodeOutputSchema, NodeSearchNarrowing, running_only
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.scoring import ScoringFormulaError
from promptpotter.infrastructure.llm import pricing
from promptpotter.infrastructure.llm.capabilities import snapshot_path
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_FILE,
    campaign_defaults,
    resolve_dataset,
    write_own_definition,
)
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import ConflictError, PayloadInvalidError, PotterError

_PINNED = {
    "per_sample": "label_match(predicted, ground_truth)",
    "per_cell": "fitness * (0.92 + 0.08 * 120.0 / max(120.0, tokens))",
}


_DECLARED_NODE = {
    "type": "llm",
    "config": {"model": "m", "reasoning_effort": "low", "temperature": 0.2},
    "optimizer": {
        "param_keys": ["reasoning_effort", "temperature"],
        "param_allowed_values": {"reasoning_effort": ["low", "mid", "high"]},
    },
}


_ROWS = [
    {"key": "reasoning_effort", "open": True, "allowed": ["low", "high"]},
    {"key": "temperature", "open": False, "allowed": []},
]


@pytest.fixture
def ds_draft(built_stores: Stores) -> DraftFile:
    # A reused dataset whose definition pins its criterion.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("ds") / DEFINITION_FILE,
        {
            "pipeline": {"connector": upload_connector().name, "pipelines": dict(_chain_schema().pipelines)},
            "campaign": {"optimization": dict(campaign_defaults()["optimization"]), "scoring": _PINNED},
        },
    )
    return new_draft(slug="ds", basis=DatasetBasis(dataset="ds"), n_samples=1, sample_preview=[], headers=[]).patch(
        config={"optimization": {"optimizer": "capo"}}
    )


@pytest.fixture
def planned(built_stores: Stores, offline: Router) -> Callable[..., CampaignConfig]:  # noqa: ARG001 -- its edit reads the backend
    def planned(on: DraftFile, **patch: Any) -> CampaignConfig:
        edited, _ = asyncio.run(patched_draft(built_stores, on, EditDraftPatch.model_validate(patch)))
        return source_config(built_stores, draft_source(built_stores, edited))

    return planned


def test_the_drafts_chain_reaches_the_mint_on_a_reused_dataset(built_stores: Stores, ds_draft: DraftFile) -> None:
    pinned, schema, draft = _PINNED, _chain_schema(), ds_draft
    picked = draft.patch(config={**draft.config, "exclude_nodes": ["rerank", "web_search"]})
    chosen = source_config(built_stores, draft_source(built_stores, picked))
    assert running_only(schema, exclude=chosen.exclude_nodes).running == ("llm_only",), (
        "the excluded complement runs another chain than was picked"
    )
    assert chosen.optimization.optimizer == "capo", "the draft's optimizer did not reach the mint"
    assert chosen.scoring == pinned, "a pinned criterion lost its anchors under another edit"
    assert source_config(built_stores, draft_source(built_stores, draft)).exclude_nodes == [], (
        "an untouched chain excluded a node"
    )


def test_a_check_in_picks_the_criterion_as_the_server_reads_it(
    built_stores: Stores, ds_draft: DraftFile, planned: Callable[..., CampaignConfig]
) -> None:
    # Sent back, a pinned formula's own dials move nothing, and a matcher pick keeps the composite.
    pinned, draft = _PINNED, ds_draft
    chosen = source_config(built_stores, draft_source(built_stores, draft))
    assert draft_criterion(chosen.scoring, campaign_terms(upload_connector())) == DraftCriterion(
        matcher="label_match", dials="tokens=0.08"
    ), "the served criterion is not the pinned formula's"
    assert planned(draft, config={"scoring": {"dials": "tokens=0.08"}}).scoring == pinned, (
        "a pinned formula's anchors did not survive a round trip"
    )
    picked = planned(draft, config={"scoring": {"matcher": "em_match"}}).scoring
    assert picked == {**{k: v for k, v in pinned.items() if k != "per_sample"}, "matcher": "em_match"}
    assert draft_criterion(picked, campaign_terms(upload_connector())).matcher == "em_match", (
        "a matcher pick dropped the composite"
    )
    dials = {"per_sample": pinned["per_sample"], "dials": "cost=0.1"}
    assert planned(draft, config={"scoring": {"dials": "cost=0.1"}}).scoring == dials, (
        "dials froze another criterion than they spell"
    )


def test_a_switch_drops_the_knobs_the_old_optimizer_was_edited_on(
    built_stores: Stores, planned: Callable[..., CampaignConfig]
) -> None:
    # A knob edit on the basis's optimizer, then a switch: the knob addressed the old one.
    pinned, schema = _PINNED, _chain_schema()
    optimization = campaign_defaults()["optimization"]
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("cap") / DEFINITION_FILE,
        {
            "pipeline": {"connector": upload_connector().name, "pipelines": dict(schema.pipelines)},
            "campaign": {"optimization": {**optimization, "optimizer": "capo"}, "scoring": pinned},
        },
    )
    on_capo = new_draft(slug="cap", basis=DatasetBasis(dataset="cap"), n_samples=1, sample_preview=[], headers=[])
    capo_knob = EditDraftPatch.model_validate(
        {"config": {"optimization": {"nodes": {"blocks": {"config": {"block_size": 20}}}}}}
    )
    knobbed, _ = asyncio.run(patched_draft(built_stores, on_capo, capo_knob))
    switched = planned(knobbed, config={"optimization": {"optimizer": "potter"}}).optimization
    assert switched.optimizer == "potter" and "blocks" not in switched.nodes, "a switch kept the old optimizer's knobs"


@pytest.fixture
def frozen(built_stores: Stores, offline: Router) -> Callable[..., Any]:  # noqa: ARG001 -- its edit reads the backend
    # A REUSED dataset: its file is not the check-in's to write, so the overlay rides the config.
    reused = built_stores.tenant_datasets.dataset_dir("d")
    write_yaml(
        reused / DEFINITION_FILE,
        {
            "pipeline": {"connector": "termnorm", "nodes": {"llm_only": _DECLARED_NODE}},
            "campaign": _connector_config().model_dump(mode="json"),
        },
    )
    edited = new_draft(slug="d", basis=DatasetBasis(dataset="d"), n_samples=1, sample_preview=[], headers=[])

    def frozen(**patch: Any) -> Any:
        patched, served = asyncio.run(patched_draft(built_stores, edited, EditDraftPatch.model_validate(patch)))
        return draft_pipeline(built_stores, patched, served).cycle.config

    return frozen


def test_a_draft_edit_sent_as_rows_freezes_the_space_the_overlay_spells(frozen: Callable[..., Any]) -> None:
    spelled = {"param_keys": ["reasoning_effort"], "param_allowed_values": {"reasoning_effort": ["low", "high"]}}
    as_rows = frozen(node_narrowing={"llm_only": _ROWS}).optimizer_narrowing
    assert as_rows == {"llm_only": NodeSearchNarrowing.model_validate(spelled)}, "rows froze another space"
    as_overlay = frozen(config={"optimizer_narrowing": {"llm_only": spelled}})
    assert as_rows == as_overlay.optimizer_narrowing, "rows and the overlay froze two spaces"


def test_an_unnamed_answer_slot_is_the_last_field(frozen: Callable[..., Any]) -> None:
    # No field named `answer`, none named by the operator: the slot is the LAST, reasoning first.
    answer_schema = {"type": "object", "properties": {"reasoning": {"type": "string"}, "code": {"type": "string"}}}
    authored = frozen(node_output={"node": "llm_only", "output_schema": answer_schema}).pipeline_overlay
    contract = {
        # An authored contract freezes as the wire holds it: every field said, the object closed.
        "output_schema": NodeOutputSchema.authored(answer_schema),
        "answer_fields": ["code"],
        "response_format": "json",
    }
    assert authored == frozen(config={"pipeline_overlay": {"llm_only": contract}}).pipeline_overlay, (
        "an authored output froze another contract than the overlay spells"
    )
    assert authored["llm_only"].laid_keys()["answer_fields"] == ["code"], "the answer slot is not the last field"


@pytest.mark.usefixtures("offline")
def test_a_reused_datasets_own_contract_reopens_no_axis(built_stores: Stores) -> None:
    # It is authored already.
    answer_schema = {"type": "object", "properties": {"reasoning": {"type": "string"}, "code": {"type": "string"}}}
    contracted = {"model": "m", "output_schema": answer_schema, "answer_fields": ["reasoning"]}
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("dj") / DEFINITION_FILE,
        {
            "pipeline": {"connector": "termnorm", "nodes": {"llm_only": {**_DECLARED_NODE, "config": contracted}}},
            "campaign": _connector_config().model_dump(mode="json"),
        },
    )
    reused_contract = new_draft(slug="dj", basis=DatasetBasis(dataset="dj"), n_samples=1, sample_preview=[], headers=[])
    contract_edit = EditDraftPatch.model_validate({"node_output": {"node": "llm_only", "output_schema": answer_schema}})
    edited_node = asyncio.run(patched_draft(built_stores, reused_contract, contract_edit))[0].config[
        "pipeline_overlay"
    ]["llm_only"]
    assert "response_format" not in edited_node and edited_node["answer_fields"] == ["reasoning"], (
        "a reused dataset's declared contract read as unauthored"
    )


def test_a_check_in_names_only_a_connector_that_runs_its_upload(frozen: Callable[..., Any]) -> None:
    # A container one is never chosen there.
    for foreign in ("dbllmbench", "harbor", "dspy", "no-such"):
        with pytest.raises(PayloadInvalidError):
            frozen(connector=foreign)


class _KnobbedUpload(NamedTuple):
    draft_id: str
    served: ServedPipeline
    knobbed: DraftFile
    upload_laid: Resolution


@pytest.fixture
def knobbed_upload(built_stores: Stores, offline: Router) -> _KnobbedUpload:  # noqa: ARG001 -- its draft reads the backend
    landed = asyncio.run(ingest.ingest_draft(stores=built_stores, blob=b"q,a\nx,1\ny,2\nz,1\n", filename="up.csv"))
    upload = owned_draft(built_stores, landed.draft_id).patch(
        raw_task_description="Map q to a.", column_query="q", column_ground_truth="a"
    )
    # The node edit is the definition's half; the halt edit is the campaign's, which a later
    # campaign on the uploaded dataset starts from, as a shipped dataset's `campaign` block.
    upload_knob = {
        "config": {"pipeline_overlay": {"llm_only": {"temperature": 0.3}}, "optimization": {"halt_at_fitness": 0.9}}
    }
    knobbed, served = asyncio.run(patched_draft(built_stores, upload, EditDraftPatch.model_validate(upload_knob)))
    upload_laid = draft_pipeline(built_stores, knobbed, served)
    return _KnobbedUpload(landed.draft_id, served, knobbed, upload_laid)


def test_an_uploads_draft_splits_once_between_definition_and_campaign(
    built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    # Its node edit is the definition's, which its Start writes, so the campaign it mints declares
    # none, as one named off that definition does not.
    _, _, knobbed, upload_laid = knobbed_upload
    assert "pipeline_overlay" not in upload_laid.cycle.config.model_dump(exclude_defaults=True), (
        "an upload's check-in declares its definition's half into the campaign"
    )
    temperature = next(r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "temperature")
    assert (temperature.value, temperature.source) == (0.3, "dataset"), (
        "an upload's node edit reads as another layer than the definition its Start writes"
    )
    documents = upload_documents(built_stores, knobbed, upload_laid)
    assert documents is not None
    planned_on = draft_definition(built_stores, knobbed, documents)
    write_own_definition(built_stores, documents)
    assert planned_on == runnable_definition(resolve_dataset(built_stores, knobbed.slug)), (
        "a check-in plans on another definition than its landing writes"
    )
    named = asyncio.run(ingest.draft_from_dataset(stores=built_stores, dataset_name=knobbed.slug))
    by_name = owned_draft(built_stores, named.draft_id)
    again = draft_pipeline(
        built_stores, by_name, asyncio.run(source_served(built_stores, draft_source(built_stores, by_name)))
    )
    assert (again.cycle.config, again.params) == (upload_laid.cycle.config, upload_laid.params), (
        "a dataset named off an upload's Start declares or runs another config than its check-in"
    )


def test_a_resolvers_model_proposal_is_one_edit_its_turn_raises_and_never_applies(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    # The proposal is the one edit at its node's config path, applied as any edit.
    _, _, knobbed, upload_laid = knobbed_upload
    menu = next(r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "model").options
    model_found = OriginFinding(
        field="node.llm_only.model", proposed_value=menu[-1], confidence="high", evidence="row 1"
    )
    (proposal,), _ = raised_commands(
        knobbed, CheckinOutput(task_intent="map", answer_format="a label", findings=[model_found])
    )
    proposed, served = asyncio.run(patched_draft(built_stores, knobbed, proposal.patch))
    assert draft_pipeline(built_stores, proposed, served).params.nodes["llm_only"].model == menu[-1], (
        "a resolver's model proposal was dropped"
    )
    # ...and only as that edit: a node's model moves spend, so the turn raises it and applies none.
    answer = CheckinOutput(task_intent="map", answer_format="a label", findings=[model_found])

    async def answered(**_: object) -> tuple[CheckinOutput, int]:
        return answer, 0

    monkeypatch.setattr(origin_resolve, "run_checkin", answered)
    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    turn = asyncio.run(origin_resolve.resolve_origin_turn(stores=built_stores, draft=knobbed, pipeline=upload_laid))
    assert turn.config == knobbed.config, "a resolver turn applied a node's model unpriced"
    assert [c.payload.patch for c in turn.resolution.raised] == [proposal.patch], (
        "a resolver turn dropped the model edit it may not apply"
    )


def test_a_menu_offers_no_model_its_start_refuses_until_a_host_prices_it(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Router, knobbed_upload: _KnobbedUpload
) -> None:
    # The API's sweep re-asks an unpriced route, whichever process answered it.
    _, served, knobbed, upload_laid = knobbed_upload
    menu = next(r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "model").options

    def menu_now() -> list[str]:
        laid = draft_pipeline(built_stores, knobbed, served)
        return next(r for r in node_rows(built_stores, laid)["llm_only"] if r.key == "model").options

    unhosted = menu[-1]
    with monkeypatch.context() as aged:
        # Every answer reads as past its time, so each read is the sweep's next tick.
        aged.setattr(pricing, "_TTL_SECONDS", 0.0)
        aged.setattr(pricing, "_OUTAGE_MEMO_S", 0.0)
        pricing.refresh_route_answers()
        offline.hosts[unhosted] = {"data": {"endpoints": []}}
        assert pricing.route_priced(unhosted, "openrouter") is False
        assert unhosted not in menu_now(), "a menu offered a model its Start refuses"
        del offline.hosts[unhosted]
        pricing.refresh_route_answers()
        assert unhosted in menu_now(), "a model a host prices again stayed off every menu"


def test_a_route_no_host_ever_prices_is_reasked_for_one_day_of_its_answer(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    # A misspelt model, never for good: a re-fetch answering the same keeps when it first answered.
    misspelt = "vendor/misspelt-model"
    offline.hosts[misspelt] = {"data": {"endpoints": []}}
    clock = [time.time()]
    with monkeypatch.context() as days:
        days.setattr(time, "time", lambda: clock[0])
        assert pricing.route_priced(misspelt, "openrouter") is False
        for _ in range(2):
            clock[0] += pricing._TTL_SECONDS / 2
            pricing.refresh_route_answers()
        assert pricing.remembered_priced(misspelt, "openrouter") is None, (
            "the sweep kept re-asking a route no host prices past a day of its answer"
        )


def test_an_empty_answer_buys_a_turn_only_where_one_is_owed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    built_stores: Stores,
    knobbed_upload: _KnobbedUpload,
) -> None:
    # Decided by the server at every door: a draft holding no task and authored prompts buys none
    # from the browser's empty Send or from a `new <file>` naming no task, and only the operator's
    # re-run buys one over it.
    draft_id, _, _, upload_laid = knobbed_upload
    menu = next(r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "model").options
    model_found = OriginFinding(
        field="node.llm_only.model", proposed_value=menu[-1], confidence="high", evidence="row 1"
    )
    answer = CheckinOutput(task_intent="map", answer_format="a label", findings=[model_found])
    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    turns: list[object] = []

    async def counted(**_: object) -> tuple[CheckinOutput, int]:
        turns.append(None)
        return answer, 0

    monkeypatch.setattr(origin_resolve, "run_checkin", counted)
    authored = owned_draft(built_stores, draft_id).patch(
        column_query="q", column_ground_truth="a", origin_prompts={"llm_only": {"persona": "Map."}}
    )
    built_stores.drafts.write_draft(authored)
    with pytest.raises(ConflictError) as unowed:
        asyncio.run(
            CommandDispatcher(built_stores).dispatch(
                CommandCall(ResolveOriginPayload(draft_id=authored.draft_id), door=Door.HOST)
            )
        )
    assert unowed.value.code == campaign_acts.RESOLVER_NOT_OWED
    with monkeypatch.context() as cli:
        cli.setattr(sys, "argv", ["promptpotter", "--json", "new", "--draft", authored.draft_id])
        capsys.readouterr()
        with pytest.raises(SystemExit):
            cli_main.main()
    notes = json.loads(capsys.readouterr().out)["notes"]
    assert any(note.startswith("Open fields:") for note in notes), notes
    assert sum("is kept" in note for note in notes) == 1, "the refusal said its kept check-in twice"
    assert not turns, "an empty answer bought a turn the draft does not owe"
    asyncio.run(
        CommandDispatcher(built_stores).dispatch(
            CommandCall(ResolveOriginPayload(draft_id=authored.draft_id, rerun=True), door=Door.HOST)
        )
    )
    assert len(turns) == 1, "the operator's re-run bought no turn"


def test_a_drafts_read_says_whether_a_turn_is_owed(built_stores: Stores, offline: Router) -> None:  # noqa: ARG001 -- its read reads the backend
    # Every door reads this before sending a turn, so none files a `resolve-origin` to ask.
    landed = asyncio.run(ingest.ingest_draft(stores=built_stores, blob=b"q,a\nx,1\ny,2\n", filename="up.csv"))
    fresh = owned_draft(built_stores, landed.draft_id)
    assert fresh.raw_task_description is None
    cases = {
        "no task, no turn": (fresh, True),
        "a turn set it up": (fresh.patch(resolver_ran=True), False),
        "its prompts authored": (fresh.patch(origin_prompts={"llm_only": {"persona": "Map."}}), False),
    }
    for case, (draft, owed) in cases.items():
        built_stores.drafts.write_draft(draft)
        assert asyncio.run(reopen_draft(built_stores, draft.draft_id)).turn_owed is owed, case


async def test_a_draft_refused_only_for_its_route_serves_no_turn_refusal_beside_its_launch_refusal(
    world: World,
) -> None:
    # Propose and Re-run read the turn's own refusal: a turn may set the model that clears a route.
    world.net.catalogue = [{"id": "minimax/minimax-m3.1-flash"}]
    snapshot_path().unlink(missing_ok=True)
    landed = await ingest.ingest_draft(stores=world.stores, blob=b"q,a\nx,1\n", filename="u.csv")
    typo = {"config": {"pipeline_overlay": {"llm_only": {"model": "minimax/minimax-m3.1-flsh"}}}}
    patched, _ = await patched_draft(
        world.stores, owned_draft(world.stores, landed.draft_id), EditDraftPatch.model_validate(typo)
    )
    world.stores.drafts.write_draft(patched)
    reopened = await reopen_draft(world.stores, patched.draft_id)
    launch = reopened.draft.launch_refusal
    assert launch is not None and launch.code == "model_unlisted", launch
    assert reopened.turn_refusal is None, f"a route bars its turn: {reopened.turn_refusal}"


def test_a_keyless_check_in_serves_its_turns_refusal_and_its_turn_meets_it_before_any_job(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.setattr(settings, key, SecretStr(""))
    served = asyncio.run(reopen_draft(built_stores, knobbed_upload.draft_id)).turn_refusal
    assert served is not None and served.code == "no_api_key", served
    known = JobRegistry.attach(built_stores.jobs_dir).list_all()
    rerun = ResolveOriginPayload(draft_id=knobbed_upload.draft_id, rerun=True)
    with pytest.raises(PotterError) as refused:
        asyncio.run(CommandDispatcher(built_stores).dispatch(CommandCall(rerun, door=Door.HOST)))
    kept = Refusal.of(refused.value)
    assert (kept.code, kept.message) == (served.code, served.message), f"its turn met {kept}, its read served {served}"
    assert JobRegistry.attach(built_stores.jobs_dir).list_all() == known, "a turn no key pays asked a job"


def test_a_new_draft_a_turn_set_up_files_no_turn(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    # The terminal reads the draft's read first, so it never files a `resolve-origin` to ask: its Start alone is filed.
    built_stores.drafts.write_draft(owned_draft(built_stores, knobbed_upload.draft_id).patch(resolver_ran=True))
    monkeypatch.setattr(sys, "argv", ["promptpotter", "--json", "new", "--draft", knobbed_upload.draft_id])
    with contextlib.suppress(SystemExit):
        cli_main.main()
    kinds = [record.kind for _, record in built_stores.commands.book().lines()]
    assert kinds == [CommandKind.START_CHECKIN], kinds


def test_an_edit_lays_over_the_drafts_config_depth_first(built_stores: Stores, knobbed_upload: _KnobbedUpload) -> None:
    # Keeping the node's other knobs; a scoring edit names only what one takes, and its criterion
    # compiles before it is kept.
    knobbed = knobbed_upload.knobbed
    capped, _ = asyncio.run(
        patched_draft(
            built_stores,
            knobbed,
            EditDraftPatch.model_validate({"config": {"pipeline_overlay": {"llm_only": {"max_tokens": 64}}}}),
        )
    )
    assert capped.config["pipeline_overlay"]["llm_only"] == {"temperature": 0.3, "max_tokens": 64}, (
        "an edit to one knob clobbered the node's other"
    )
    # A term no cell of the campaign carries is refused with the edit, never at every cell.
    malformations = ({"weights": "tokens=1"}, {"per_cell": "correct +"}, {"per_cell": "fitness - typo"})
    for malformed in malformations:
        with pytest.raises((PayloadInvalidError, ScoringFormulaError)):
            asyncio.run(
                patched_draft(built_stores, knobbed, EditDraftPatch.model_validate({"config": {"scoring": malformed}}))
            )


# ---------------------------------------------------------------------------
# A refusal is a served row
# ---------------------------------------------------------------------------


def test_a_check_in_turn_its_model_answered_out_of_form_serves_a_typed_cause_not_the_parser(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    try:
        CheckinOutput.model_validate({})
    except ValidationError as unparsed:
        out_of_form = OptimizerPromptParseError("{}", unparsed)

    async def answered(**_: object) -> tuple[CheckinOutput, int]:
        raise out_of_form

    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    monkeypatch.setattr(origin_resolve, "run_checkin", answered)
    rerun = ResolveOriginPayload(draft_id=knobbed_upload.draft_id, rerun=True)
    with pytest.raises(PotterError) as failed:
        asyncio.run(CommandDispatcher(built_stores).dispatch(CommandCall(rerun, door=Door.HOST)))
    served = Refusal.of(failed.value)
    assert (served.code, served.details["cause"]) == ("resolver_failed", "reply_unparsed")
    assert "Pydantic" not in served.message, served.message


@pytest.mark.usefixtures("offline")
def test_a_draft_run_init_refuses_buys_no_turn_and_no_price_and_serves_the_refusal_patchable(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    # A harbor dataset naming no `skill_delivery` resolved as a draft and was refused only at its
    # Start, after a paid turn was bought on it (`pipeline_resolve.py::unrunnable_refusal`).
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("hb") / DEFINITION_FILE,
        {
            "pipeline": {
                "connector": "harbor",
                "nodes": {
                    "agent": {"type": "agent", "config": {"model": "m"}, "prompt_info": {"fields": ["instruction"]}}
                },
            },
            "panel": {
                "harbor_dataset": "terminal-bench-sample",
                "harbor_dataset_version": "2.0",
                "tasks_include": ["regex-log"],
                "agent": {"name": "terminus-2", "environment": "docker"},
            },
        },
    )
    draft = new_draft(slug="hb", basis=DatasetBasis(dataset="hb"), n_samples=1, sample_preview=[], headers=[])
    built_stores.drafts.write_draft(draft.patch(raw_task_description="fix the log"))
    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    turns: list[object] = []

    async def counted(**_: object) -> None:
        turns.append(None)

    monkeypatch.setattr(origin_resolve, "run_checkin", counted)
    turn = ResolveOriginPayload(draft_id=draft.draft_id)
    with pytest.raises(PotterError, match="skill_delivery") as refused:
        asyncio.run(CommandDispatcher(built_stores).dispatch(CommandCall(turn, door=Door.HOST)))
    assert not turns, "a turn was bought on a draft run init refuses"
    kept, owed = Refusal.of(refused.value), asyncio.run(reopen_draft(built_stores, draft.draft_id)).turn_refusal
    assert owed is not None and (owed.code, owed.message) == (kept.code, kept.message), owed
    edit = EditDraftPatch.model_validate({"config": {"optimization": {"optimizer": "capo"}}})
    patched, served = asyncio.run(patched_draft(built_stores, owned_draft(built_stores, draft.draft_id), edit))
    refusal = draft_wire(built_stores, patched, served).launch_refusal
    assert refusal is not None and "skill_delivery" in refusal.message, f"the draft served {refusal}"
    arms = {"a": {"optimizer": "capo"}, "b": {"optimizer": "potter"}}
    plan = HeadToHeadPlan.model_validate(
        {"head_to_head_id": "h", "dataset_name": "hb", "arms": arms, "budgets": {"p": {"usd": 1.0}}}
    )
    with pytest.raises(PotterError, match="skill_delivery"):
        asyncio.run(price_head_to_head(built_stores, plan))
