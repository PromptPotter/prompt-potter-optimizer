"""What a run meets at its edges: the rates it prices by, and the offline world's own faults."""

import asyncio
import re
import subprocess
import sys
import threading
from datetime import date
from pathlib import Path
from typing import Any, NoReturn

import pytest
from factories import opened_round, prompted, samples, spend_book
from offline_world import PolicyFault, Router
from pydantic import SecretStr, ValidationError
from world import Shared, World, shared_run

from promptpotter.application import served_dashboard as dashboard_module
from promptpotter.application import worker
from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_reads import cycle_event_frames
from promptpotter.application.datasets.ingest import ingest_draft
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.initialization.stages import Launched
from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.reaper import RATES_STEP, ROUTE_ANSWERS_STEP, periodic_sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.library import LibraryAuthored, LibrarySnippet, library
from promptpotter.application.maintenance.landing import entry_root
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.pipeline_responses import resolve_pipeline_at
from promptpotter.application.read_params import CycleEventsParams
from promptpotter.application.runner import loop
from promptpotter.application.runner.round import RoundWalked, execute_round
from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.application.views.render.primitives import said_text
from promptpotter.config.settings import settings
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import EditDraftCampaignPayload, ForkStart, StartRunPayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.draft_edit import EditDraftPatch, NodeOutputEdit, SnippetVersion
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.opt_search_point import IndividualLineage, Variation, VariationMode
from promptpotter.domain.phases import STOP_REASON_INFO, PauseCause, StopCategory, StopOutcome, StopReason, stop_mark
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import (
    ModelCapability,
    NodeConfigParam,
    NodeKind,
    NodeRole,
    ObservationMapping,
    PipelineGraph,
    PipelineNode,
    PipelineSchema,
)
from promptpotter.domain.prompt_block import Authored, PromptPart, Snippet
from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.domain.records.run_phase import ErrorRecord, RunPhaseRecord
from promptpotter.domain.round_audit import build_node_block
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.scoring import MeasuredCell, PipelineData
from promptpotter.domain.spend import Budget, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import pricing
from promptpotter.infrastructure.llm.base import ProviderKey
from promptpotter.infrastructure.llm.pricing import RatesFile, cache_path
from promptpotter.infrastructure.llm.registry import get_llm_client
from promptpotter.infrastructure.outbound import filed_notices, notify_operator
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.account_packs import bank_into_account_pack
from promptpotter.infrastructure.store.io import write_text
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.visit_records import VisitRecord, visit_record_store
from promptpotter.shared.errors import OperatorInputError, PotterError
from promptpotter.shared.identity import default_identity

# 1. Every process that prices refreshes the rates before it sends, and no refresh outlives it


async def test_a_launch_prices_off_what_upstream_lists_and_leaves_no_refresh_running(
    built_stores: Stores, offline: Router
) -> None:
    name, body = next(iter(offline.rates.items()))
    offline.rates[name] = body | {"input_cost_per_token": body["input_cost_per_token"] * 2}
    before = set(threading.enumerate())
    async with opened_round(built_stores, offline, samples(1, "TRUE")):
        pass
    # The loop's own executor pool aside, which the loop joins at its close.
    outliving = {t for t in set(threading.enumerate()) - before if not t.name.startswith("asyncio_")}
    assert not outliving, f"a thread outlived the launch that started it: {outliving}"
    fetched = RatesFile.model_validate_json(cache_path().read_bytes()).models[name]
    assert fetched.input_cost_per_token == body["input_cost_per_token"] * 2


def _a_day_on() -> None:
    """The home's list as a day later finds it: its fetch and its failed try a day older."""
    held = RatesFile.model_validate_json(cache_path().read_bytes())
    back = pricing._TTL_SECONDS + 1
    assert held.tried_at is not None, "the sweep tried no fetch"
    fetched_at = None if held.fetched_at is None else held.fetched_at - back
    aged = held.model_copy(update={"tried_at": held.tried_at - back, "fetched_at": fetched_at})
    write_text(cache_path(), aged.model_dump_json())


async def test_a_dead_price_list_stands_in_machine_status_and_is_tried_once_a_day(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    name, body = next(iter(offline.rates.items()))
    offline.rates[name] = body | {"input_cost_per_token": body["input_cost_per_token"] * 2}
    offline.upstream_dead = True
    # Each rates pass is held once recorded, so the world moves between two ticks alone.
    passed, go, left = threading.Semaphore(0), threading.Semaphore(0), threading.Semaphore(0)
    record_pass = JobRegistry.record_pass

    def held(registry: JobRegistry, step: str, faults: Any) -> None:
        record_pass(registry, step, faults)
        if step == RATES_STEP:
            passed.release()
            go.acquire()
            left.release()

    monkeypatch.setattr(JobRegistry, "record_pass", held)
    jobs = JobRegistry.attach(built_stores.jobs_dir)
    holding = [False]

    async def tick() -> list[str]:
        """The rates step's standing after its next pass, as `machine-status` serves it."""
        if holding[0]:
            go.release()
            await asyncio.to_thread(left.acquire)
        await asyncio.to_thread(passed.acquire)
        holding[0] = True
        served = machine_status(jobs, identity=default_identity()).unswept
        return [line for line in served if line.startswith(f"{RATES_STEP}: ")]

    sweeping = asyncio.create_task(periodic_sweep(built_stores.root, interval_s=0))
    try:
        for _ in range(3):
            assert len(await tick()) == 1, "a dead price list stood nowhere in machine-status"
        assert offline.rate_fetches == 1, "a dead upstream was tried again within its day"
        _a_day_on()
        offline.upstream_dead = False
        assert await tick() == [], "a fetch that succeeded left the fault standing"
        assert offline.rate_fetches == 2, "a day-old try was not tried again"
        fetched = RatesFile.model_validate_json(cache_path().read_bytes()).models[name]
        assert fetched.input_cost_per_token == body["input_cost_per_token"] * 2
        offline.upstream_dead = True
        _a_day_on()
        for _ in range(2):
            assert len(await tick()) == 1, "a day-old list gone dead stood nowhere"
        assert offline.rate_fetches == 3, "a dead upstream costs one try a day"
    finally:
        sweeping.cancel()
        if holding[0]:
            go.release()
            await asyncio.to_thread(left.acquire)


async def _route_answers_after_a_boot_pass(root: Root, jobs: JobRegistry) -> list[str]:
    """The route-answers step's standing after the sweep's boot pass, as `machine-status` serves it."""
    recorded, record_pass = threading.Event(), JobRegistry.record_pass

    def held(registry: JobRegistry, step: str, faults: Any) -> None:
        record_pass(registry, step, faults)
        if step == ROUTE_ANSWERS_STEP:
            recorded.set()

    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(JobRegistry, "record_pass", held)
        sweeping = asyncio.create_task(periodic_sweep(root, interval_s=3600))
        try:
            await asyncio.to_thread(recorded.wait)
        finally:
            sweeping.cancel()
    served = machine_status(jobs, identity=default_identity()).unswept
    return [line for line in served if line.startswith(f"{ROUTE_ANSWERS_STEP}: ")]


async def test_a_route_answer_the_sweep_cannot_refresh_stands_in_machine_status(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # One unpriced answer, then the sweep's passes over it: each pass's world is the last one's.
    unhosted, jobs = "vendor/unhosted-model", JobRegistry.attach(built_stores.jobs_dir)
    offline.hosts[unhosted] = {"data": {"endpoints": []}}
    assert pricing.route_priced(unhosted, "openrouter") is False
    monkeypatch.setattr(pricing, "_OUTAGE_MEMO_S", 0.0)
    offline.openrouter_dead = True
    (said,) = await _route_answers_after_a_boot_pass(built_stores.root, jobs)
    assert unhosted in said, f"the standing fault named another route: {said}"
    offline.openrouter_dead = False
    with monkeypatch.context() as stuck:
        # A day-old answer whose drop the disk refuses.
        stuck.setattr(pricing, "_TTL_SECONDS", 0.0)
        stuck.setattr(pricing, "unlink_robust", _refused)
        (said,) = await _route_answers_after_a_boot_pass(built_stores.root, jobs)
        assert unhosted in said, f"a refused drop stood for another route: {said}"
    assert await _route_answers_after_a_boot_pass(built_stores.root, jobs) == [], (
        "a pass that refreshed every route answer left a fault standing"
    )


def _refused(path: Path) -> NoReturn:
    raise PermissionError(f"refused: {path.name}")


# 2. A fault in the world's own policy raises out of the call, never reads as a refused one


async def test_a_fault_in_the_worlds_policy_raises_past_the_call_it_answers(offline: Router, tmp_path: Path) -> None:
    def stale(_body: dict[str, Any]) -> NoReturn:
        raise KeyError("a key the policy no longer finds")

    offline.llm.says = stale
    spec = JudgeSpec(
        name="answer_grounding", stages=[JudgeStage(role="grade", temperature=0.0, model="gpt-4o", provider="openai")]
    )
    cell = MeasuredCell(sample_key="k0", predicted="1891", pipeline=PipelineData(reasoning_trace="read the docs"))
    ledger = tmp_path / "ledger.jsonl"
    with scoped(ledger=CycleEventLog(ledger)), scoped(book=spend_book()), pytest.raises(PolicyFault) as raised:
        await ANSWER_GROUNDING.grade(spec, cell)
    assert isinstance(raised.value.__cause__, KeyError), "the policy's own fault, as it raised"
    filed = ledger.read_text(encoding="utf-8") if ledger.exists() else ""
    assert "KeyError" not in filed, "the harness's fault was filed as the call's answer"


# 3. A stop's words are built from the stop's own record, never a sentence written for one case


def _served_stop(world: World, hop: CycleHop) -> str:
    dash = served_dashboard(world.stores, hop)
    said = dash.said if isinstance(dash, ServedDashboard) else None
    assert said is not None and said.key == "run_stop", f"no stop pinned: {said}"
    return f"{said.label} {said.detail}"


async def _refused_in_round_two(
    world: World, monkeypatch: pytest.MonkeyPatch, mode: VariationMode
) -> tuple[StopReason, str]:
    """A round-2 individual *mode* wrote, setting a field its node takes from no one, refused as
    its render refuses it (`OptSearchPoint.fields_of`): the stop and the served stop's words."""
    node = PipelineNode(
        name="rank",
        kind=NodeKind.LLM,
        role=NodeRole.RANKER,
        observation_mappings=[ObservationMapping(pipeline_key="ranking")],
        current_config=NodeCall(model="m"),
        tunes_llm=False,
    )
    wrote = Variation(node="operator" if mode == "operator" else "potter:l1_generate", mode=mode)
    point = prompted("rank", stray="text")
    point = point.model_copy(update={"lineage": IndividualLineage(variations=[wrote])})
    walked = execute_round

    async def refusing(cycle: Cycle, round_num: int) -> RoundWalked:
        if round_num == 2:
            point.fields_of(node)
        return await walked(cycle, round_num)

    monkeypatch.setattr(loop, "execute_round", refusing)
    ran = await world.campaign(rounds=2)
    said = _served_stop(world, ran.hop)
    assert "stray" in said, f"the stop dropped the raiser's words: {said}"
    assert "run init" not in said and "nothing was searched" not in said, said
    return ran.result.end.reason, said


async def test_an_optimizers_refused_output_stops_in_the_optimizers_words(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    reason, said = await _refused_in_round_two(world, monkeypatch, "llm")
    info = STOP_REASON_INFO[reason]
    assert "optimizer" in said.lower(), f"the served stop reads as no optimizer's: {said}"
    assert "an optimizer wrote" in info.next_step and "operator's input stands" in info.next_step
    assert all(act.kind is not CommandKind.START_RUN for act in info.next_acts), (
        "an optimizer's output was sent back to a resume that meets it again"
    )


async def test_an_operators_refused_input_stops_in_the_operators_words(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    reason, said = await _refused_in_round_two(world, monkeypatch, "operator")
    info = STOP_REASON_INFO[reason]
    assert "optimizer" not in said.lower(), f"the operator's refusal reads as an optimizer's: {said}"
    assert "the operator wrote" in info.next_step and "optimizer" not in info.next_step
    assert all(act.field != "budget.usd" for act in info.next_acts), "a refused input was sent to the cap"


async def _stops_on_its_count(world: World, axis: str, budget: Budget, cell_usd: float) -> None:
    """A ceiling stop names what it counted on the axis it stopped on, and no raise: the hold a
    resumed round's first send opens with is filed nowhere. A cap left at that count sends nothing."""
    ran = await world.campaign(rounds=3, cell_usd=cell_usd, panel_gate="off", budget=budget)
    assert STOP_REASON_INFO[ran.result.end.reason].category is StopCategory.BUDGET, ran.result.end
    spend = next(
        r.spend for r in reversed(world.records(ran.hop)) if isinstance(r, RunPhaseRecord) and r.spend is not None
    )
    said = _served_stop(world, ran.hop)
    named = re.search(r"\$([0-9.]+) billed" if axis == "usd" else r"([0-9,]+) tokens billed", said)
    assert named and "raise" not in said, f"the stop's count on {axis}: {said}"
    filed = getattr(spend.cycle.billed, axis)
    assert float(named[1].replace(",", "")) == round(filed, 2), f"served {said}, filed {filed}"
    before = world.net.backend.cells
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        await run_campaign(
            ran.hop,
            stores=world.stores,
            readout_sink=lambda _line: None,
            budget=Budget(**{axis: getattr(spend.campaign.counted, axis)}),
            mode=RunMode(),
        )
    assert world.net.backend.cells == before, "a resume capped at the stop's count sent a cell"


async def test_a_spend_stop_names_its_count_and_a_cap_at_it_sends_nothing(world: World) -> None:
    # The origin's 24 cells, 52 more and the bench's set-aside, less half a cell.
    await _stops_on_its_count(world, "usd", Budget(usd=75.5), cell_usd=1.0)


async def test_a_token_stop_names_its_count_and_a_cap_at_it_sends_nothing(world: World) -> None:
    await _stops_on_its_count(world, "tokens", Budget(tokens=60_000), cell_usd=0.0)


async def test_a_raise_in_round_two_files_and_says_round_two(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    walked = execute_round

    async def refusing(cycle: Cycle, round_num: int) -> RoundWalked:
        if round_num == 2:
            raise OperatorInputError("an arm's params name a node no pipeline declares")
        return await walked(cycle, round_num)

    monkeypatch.setattr(loop, "execute_round", refusing)
    ran = await world.campaign(rounds=3)
    filed = [r.round for r in world.records(ran.hop) if isinstance(r, ErrorRecord)]
    assert filed == [2], f"the raise in round 2 filed rounds {filed}"
    said = _served_stop(world, ran.hop)
    assert set(re.findall(r"round (\d+)", said)) <= {"2"}, f"the stop words another round: {said}"


async def test_a_paused_run_pins_its_stop_in_its_causes_words(world: World) -> None:
    ran = await world.campaign(rounds=2, step_rounds=1)
    assert ran.result.end.reason is StopReason.PAUSED, ran.result.end
    assert PauseCause.STEP.value in _served_stop(world, ran.hop), "the pause was pinned nowhere"


# 4. A bar's overlap rides its line row, read on the sample set the dashboard read pins


@pytest.fixture(scope="module")
def panel_line(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """Potter's one round on 32 rows, run once for the module (~1.5 s): its facts read in place,
    and § 7's fork adopts its own copy (~25 ms)."""

    async def act(world: World) -> CycleHop:
        return (await world.campaign(rounds=1, rows=32)).hop

    return shared_run(tmp_path_factory, act)


def _line(stores: Stores, hop: CycleHop, samples: frozenset[int] | None, series: str | None = None) -> ServedDashboard:
    dash = served_dashboard(stores, hop, samples=samples, series=series)
    assert isinstance(dash, ServedDashboard), dash
    return dash


def _halves(dash: ServedDashboard) -> tuple[frozenset[int], frozenset[int]]:
    assert dash.overlap_line is not None, "guard: no arm read on the origin panel"
    panel = sorted(dash.overlap_line.positions)
    return frozenset(panel[: len(panel) // 2]), frozenset(panel[len(panel) // 2 :])


def test_a_dashboard_serves_an_arm_a_rate_only_on_a_set_it_answered_whole(panel_line: Shared) -> None:
    hop = panel_line.made
    with panel_line.reading() as stores:
        dash = _line(stores, hop, None)
        assert all(a.overlap == a.reading.on_origin_panel for a in dash.line), "unpinned"
        unmeasured = _line(stores, hop, frozenset({10_000})).line
        assert all(a.overlap is None for a in unmeasured), "an unmeasured set served a rate"


def test_a_pinned_poll_that_holds_its_series_folds_no_mask(panel_line: Shared, monkeypatch: pytest.MonkeyPatch) -> None:
    hop = panel_line.made
    folds: list[frozenset[int]] = []

    def counted(stores: Stores, campaign_id: str, samples: frozenset[int], **kw: Any) -> Any:
        folds.append(samples)
        return load_mask_record(stores, campaign_id, samples, **kw)

    monkeypatch.setattr(dashboard_module, "load_mask_record", counted)
    with panel_line.reading() as stores:
        pinned, other = _halves(_line(stores, hop, None))
        sent = _line(stores, hop, pinned)
        assert folds == [pinned], "the line sent read its subset once"
        assert any(a.overlap is not None and a.overlap.n == len(pinned) for a in sent.line)
        held = _line(stores, hop, pinned, sent.series_version)
        assert held.series_held and folds == [pinned], "a held series folded the mask"
        moved = _line(stores, hop, other, sent.series_version)
        assert moved.series_version != sent.series_version, "another set kept the version"
        assert not moved.series_held and folds == [pinned, other]


# 5. A launch's readout opens with what it runs on, at every door (x14-term)


def test_a_launched_cycles_readout_opens_with_what_it_runs_on(ran_24: Shared) -> None:
    hop = ran_24.made
    with ran_24.reading() as stores:
        readout = CycleLayout(stores.campaigns.cycle_dir(hop)).readout
        said = "\n".join(readout.read_text(encoding="utf-8").splitlines()[:5])
    assert "(24 queries)" in said and hop.campaign_id in said, (
        f"the readout opened without the launch's dataset and campaign: {said}"
    )


# 6. The node surface renders what `/pipeline?at=` and the audit read serve (x15-nodeui)


def test_an_axis_flags_each_value_against_its_nodes_served_model() -> None:
    # the ladder the model answers (None: unknown) -> (value, inert, user_added) in drawn order
    effort = NodeConfigParam(
        key="reasoning_effort",
        value="low",
        kind="enum",
        role="effort",
        pickable="any",
        options=["low", "medium"],
        permitted=["low", "added"],
    )
    model = NodeConfigParam(key="model", value="m", kind="model", options=["m"], pickable="any")
    table: list[tuple[list[str] | None, list[tuple[str, int, int]]]] = [
        (["low", "high"], [("low", 0, 0), ("high", 0, 0), ("added", 1, 1), ("medium", 1, 0)]),
        (None, [("low", 0, 0), ("medium", 0, 0), ("added", 0, 1)]),
    ]
    for ladder, drawn in table:
        caps = ModelCapability(model="m", provider="", reasoning_efforts=ladder, reasoning_note="", source="t")
        rows = PipelineGraph.of(PipelineSchema(), {"n": [model, effort]}, {"": {"m": caps}}).node_config_schema["n"]
        assert [(a.value, a.inert, a.user_added) for a in rows[1].axis] == drawn, ladder


def test_an_authored_contract_is_closed_by_the_server_and_an_open_one_refused() -> None:
    leaf = {"type": "string", "description": ""}
    nested = {"type": "object", "properties": {"a": leaf}}
    sent = {"type": "object", "properties": {"r": leaf, "n": {"type": "array", "items": nested}}}
    held = NodeOutputEdit(node="n", output_schema=sent).output_schema
    inner = held["properties"]["n"]["items"]
    for obj in (held, inner):
        assert obj["required"] == list(obj["properties"]) and obj["additionalProperties"] is False
    for refused in (
        {**nested, "additionalProperties": True},
        {"type": "object", "properties": {"x": {"type": "integer"}}},
        {"type": "object", "properties": {"x": {"description": "untyped"}}},
    ):
        with pytest.raises(ValidationError):
            NodeOutputEdit(node="n", output_schema=refused)


def test_an_audit_block_serves_the_asked_model_and_a_total_only_where_usage_was_reported() -> None:
    # (config, echo, usage) -> (asked_model, tokens_total)
    said = TokenAccount(input=7, output=5)
    table: list[tuple[dict[str, Any], str | None, TokenAccount | None, str, int | None]] = [
        ({"model": "m:nitro"}, "m", said, "m:nitro", 12),
        ({}, "m", said, "m", 12),
        ({"model": "m"}, None, None, "m", None),
        ({}, None, None, "", None),
    ]
    for config, echo, usage, asked, total in table:
        payload = {"config": config, "model": echo}
        block = build_node_block(LLMCallRecord(node="l1", usage=usage, payload=payload))
        assert (block.asked_model, block.tokens_total) == (asked, total), config


async def test_a_campaigns_rows_serve_each_axis_and_its_nodes_lock(world: World) -> None:
    hop = await world.minted()
    served = resolve_pipeline_at(world.stores, hop.campaign_id, "")
    for node, rows in served.node_config_schema.items():
        for row in rows:
            if row.kind in ("model", "enum"):
                assert row.axis and row.axis[0].value == str(row.value), (node, row.key)
        lockable = [r for r in rows if r.lockable and r.kind != "description"]
        reach = served.reach[node]
        assert reach.lockable == len(lockable), node
        assert reach.params_locked == (bool(lockable) and not any(r.movable_by for r in lockable))


# 7. A prompt edit banks the snippet versions it supersedes, at each door that sets one


def _seeded(stores: Stores) -> LibrarySnippet:
    """A snippet of the account's own pack, as its library serves it."""
    made = Authored(
        kind="authored", author="t", date=date(2026, 1, 1), experiment="t", version=1, supersedes=None, notes=None
    )
    seed = Snippet(text="Be brief.", suits=frozenset({PromptPart.PERSONA}), tags=(), provenance=made)
    bank_into_account_pack(stores.block_packs, seed)
    return next(s for s in library(stores.block_packs).snippets if s.text == seed.text)


def _versions_of(stores: Stores, parent: LibrarySnippet) -> list[str]:
    return [
        s.text
        for s in library(stores.block_packs).snippets
        if isinstance(s.provenance, LibraryAuthored) and s.provenance.supersedes == parent.id
    ]


@pytest.mark.usefixtures("offline")
async def test_a_draft_prompt_edit_banks_the_version_it_supersedes(built_stores: Stores) -> None:
    # One act: the edited prompt lands on the draft and its snippet's next version in the library.
    landed = await ingest_draft(stores=built_stores, blob=b"q,a\nx,1\n", filename="up.csv")
    parent = _seeded(built_stores)
    text = parent.text + " Edited."
    patch = EditDraftPatch(
        origin_prompts={"llm_only": {"persona": f"Lead. {text}"}},
        snippet_versions=[SnippetVersion(supersedes=parent.id, text=text)],
    )
    edit = EditDraftCampaignPayload(draft_id=landed.draft_id, patch=patch)
    await CommandDispatcher(built_stores).dispatch(CommandCall(edit, door=Door.HOST))
    assert _versions_of(built_stores, parent) == [text], "the edit banked no version of its snippet"
    with pytest.raises(ValidationError):
        EditDraftPatch(snippet_versions=[SnippetVersion(supersedes=parent.id, text="unsent")])


async def test_a_steer_forks_prompt_edit_banks_the_version_it_supersedes(world: World, panel_line: Shared) -> None:
    # The fork's start carries its edit's versions as a draft's patch does, under the same check.
    adopted, hop = world.adopt(panel_line), panel_line.made
    parent = _seeded(adopted.stores)
    text = parent.text + " Edited."
    stood = adopted.stores.campaigns.standing_rounds(hop, moment=None).arms
    key = next(k for (r, k) in stood if r == 1)
    [(node, prompt)] = list(stood[(1, key)].state.individual.prompts.items())[:1]
    field, was = next(iter(prompt.fields.items()))
    edited = {node: prompt.model_copy(update={"fields": {**prompt.fields, field: f"{was} {text}"}})}
    versions = [SnippetVersion(supersedes=parent.id, text=text)]
    start = ForkStart(origin_prompts=edited, snippet_versions=versions)
    await adopted.fork(hop, 1, candidate_id=str(key), start=start, budget=Budget(rounds=0))
    banked = _versions_of(adopted.stores, parent)
    assert banked == [text], "the fork banked no version of its snippet"
    with pytest.raises(ValidationError):
        ForkStart(snippet_versions=versions)


# 8. A process's env is read at its door, into the `Root` it hands down


def test_a_roots_pacing_binds_its_own_sends_alone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # one key, two clients on one Root: one limiter, the door's cap; another Root paces apart
    monkeypatch.setenv("PROMPTPOTTER_HOME", str(tmp_path / "a"))
    monkeypatch.setattr(settings, "RATE_LIMITS", {"openai": [5, None]})
    door, other = Root.from_env(), Root.at(tmp_path / "b")
    key = ProviderKey(SecretStr("k"), "host")
    one, two = (get_llm_client("openai", key, door.pacings)._rate_limiter for _ in range(2))
    apart = get_llm_client("openai", key, other.pacings)._rate_limiter
    assert one is two and one is not None and one.rpm == 5
    assert apart is not one and apart is not None and apart.rpm is None


def test_a_roots_readers_read_its_home_whatever_the_env_says(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # the env names another home than the Root's: its notice log and its visits stay under it
    root = Root.at(tmp_path / "a")
    monkeypatch.setenv("PROMPTPOTTER_HOME", str(tmp_path / "b"))
    notify_operator("told", ring=False, root=root)
    visit_record_store(root).keep("requests", VisitRecord(at="2030-01-01T00:00:00Z", row={}))
    assert [n.text for n in filed_notices(root)] == ["told"]
    assert len(visit_record_store(root).kept("requests")) == 1
    assert not (tmp_path / "b").exists(), "a reader wrote under the env's home, not its Root's"


@pytest.mark.usefixtures("offline")
def test_a_process_prices_off_the_home_it_entered_whatever_the_env_says_after(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the env names another home after the entry: the rates it fetches land in the entered one
    entered = entry_root().home
    monkeypatch.setenv("PROMPTPOTTER_HOME", str(tmp_path / "moved"))
    assert pricing.refresh_rates(force=True).fault is None, "the world's price list was not fetched"
    assert cache_path().is_relative_to(entered)
    assert not (tmp_path / "moved").exists(), "pricing read the env's home, not the one its process entered"


# 9. A cycle stream's snapshot carries the served dashboard, and a record frame no body


async def test_a_cycle_streams_snapshot_serves_the_dashboard_and_a_record_frame_none(world: World) -> None:
    # the snapshot parks the tail past its fold, so the record appended after it is the next frame
    hop = await world.minted()
    caller = Caller(world.stores)
    params = CycleEventsParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
    frames = cycle_event_frames(caller, params.viewed(caller))
    try:
        snapshot = await anext(frames)
        world.stores.campaigns.append(hop, PricedKeyRecord(priced_key="after"))
        record = await anext(frames)
    finally:
        await frames.aclose()
    assert snapshot.kind == "stream_snapshot" and isinstance(snapshot.payload, ServedDashboard)
    assert record.kind == "priced_key" and record.payload is None, record
    assert record.sequence == snapshot.sequence, "the frame the snapshot parked on"


# 10. A run that concluded keeping nothing is filed and drawn as what happened


async def test_a_campaign_whose_rounds_elect_no_child_ends_on_nothing_kept(world: World) -> None:
    # GEPA on the synthetic bank holds both rounds on C0: the run read `Rounds budget reached` (✓).
    ran = await world.campaign(optimizer="gepa", rounds=2, rows=48)
    assert ran.result.end.reason is StopReason.NOTHING_KEPT, ran.result.end
    stop = world.stores.campaigns.run_state(ran.hop).stop
    assert stop is not None and stop.stop_reason is StopReason.NOTHING_KEPT
    assert "none elected" in stop.said, f"the filed stop counts no rounds: {stop.said}"
    assert _served_stop(world, ran.hop).startswith(stop.said), "the dashboard words another stop"
    assert stop_mark(StopReason.NOTHING_KEPT)[1] == "warn"


# 11. A server-launched run's readout ends on the stop's bench status and error kind, which no box carries there


async def test_an_embedded_runs_readout_stop_block_names_its_bench_and_error_kind(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    walked = execute_round

    async def refusing(cycle: Cycle, round_num: int) -> RoundWalked:
        if round_num == 2:
            raise OperatorInputError("an arm's params name a node no pipeline declares")
        return await walked(cycle, round_num)

    monkeypatch.setattr(loop, "execute_round", refusing)
    ran = await world.campaign(rounds=2)
    text = CycleLayout(world.stores.campaigns.cycle_dir(ran.hop)).readout.read_text(encoding="utf-8")
    block = text[text.rindex("■") :]
    assert ran.result.end.error is not None, "guard: the raise filed no error"
    assert ran.result.end.error.kind in block, f"the stop block names no error kind: {block}"
    assert said_text(ran.result.bench.said) in block, f"the stop block names no bench status: {block}"


# 12. A job's own process needs its job id alone, its launch held past admission or promoted off the queue (x26-worker)


def _started(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each job id a process is started on, that process taking its job at once: the worker runs here (`work`)."""
    started: list[str] = []

    def start(job_id: str, **_log: object) -> subprocess.Popen[bytes]:
        started.append(job_id)
        said = f"import sys; sys.stdout.buffer.write({spawning._ADOPTED!r})"
        return subprocess.Popen([sys.executable, "-c", said], stdout=subprocess.PIPE)

    monkeypatch.setattr(spawning, "start", start)
    monkeypatch.setattr(worker, "tell_spawner", lambda: None)
    return started


async def test_a_job_id_alone_runs_its_launch_held_past_admission_or_promoted_off_the_queue(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The last pass's campaign is archived past its handoff: its job ends refused, released, never crashed.
    hop = (await world.campaign(rounds=0)).hop
    started, stores = _started(monkeypatch), world.stores
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    step = StartRunPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, step_rounds=1)
    for queued, archived in ((False, False), (True, False), (False, True)):
        taken = None if not queued else await asyncio.to_thread(
            machine.request_slot, user_id="ada-id", principal_id="ada-id",
            workspace=stores.campaigns.workspace, holder=CampaignLaunch("ds1"),
        )  # fmt: skip
        launch = await CommandDispatcher(stores, job_registry=machine).dispatch(CommandCall(step, door=Door.HOST))
        assert isinstance(launch.result, Launched)
        (asked,) = launch.result.launches
        if taken is not None:
            assert asked.job_id not in started, "guard: the launch did not queue"
            await asyncio.to_thread(machine.release, taken.job_id)
        assert started[-1] == asked.job_id, f"queued={queued}: its process was started on another job"
        if archived:
            await asyncio.to_thread(stores.campaigns.archive_campaign, hop.campaign_id)
        ran = await worker.work(started[-1])
        job = machine.get(asked.job_id)
        assert job is not None and job.released, f"queued={queued}, archived={archived}: its job was never released"
        if archived:
            assert ran is StopOutcome.FAILED and machine.refusal(asked.job_id) is not None, "ran past its refusal"
            continue
        assert machine.refusal(asked.job_id) is None, f"queued={queued}: refused {machine.refusal(asked.job_id)}"
        assert job.started_at is not None and ran is not StopOutcome.FAILED, f"queued={queued}: it never ran"
