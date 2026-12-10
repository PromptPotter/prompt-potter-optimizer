"""A run's stop as its doors serve it (`application/run_stop.py`, `served_dashboard.py`): one world run
per stop kind; a stop's words for each writer and reason are `rules/test_run_stop.py`'s table."""

import re

import pytest
from factories import ledger_records, refused_by
from world import Shared, World, shared_run

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.runner import loop
from promptpotter.application.runner.round import RoundWalked, execute_round
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.application.views.render.primitives import said_text
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.phases import STOP_REASON_INFO, PauseCause, StopCategory, StopReason, stop_mark, stop_said
from promptpotter.domain.records.run_phase import ErrorRecord, RunPhaseRecord
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError, PotterError

# 1. A stop's words are built from the stop's own record, never a sentence written for one case


def _served_stop(stores: Stores, hop: CycleHop) -> str:
    dash = served_dashboard(stores, hop)
    said = dash.said if isinstance(dash, ServedDashboard) else None
    assert said is not None and said.key == "run_stop", f"no stop pinned: {said}"
    return f"{said.label} {said.detail}"


async def test_a_refused_values_served_stop_is_its_raises_words(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    # A round-2 individual an optimizer wrote, refused as its render refuses it (`OptSearchPoint.fields_of`).
    walked = execute_round

    async def refusing(cycle: Cycle, round_num: int) -> RoundWalked:
        if round_num == 2:
            refused_by("llm")
        return await walked(cycle, round_num)

    monkeypatch.setattr(loop, "execute_round", refusing)
    ran = await world.campaign(rounds=2)
    end = ran.result.end
    said = _served_stop(world.stores, ran.hop)
    worded = f"{stop_said(end.reason, cause=None, detail=end.detail)} {STOP_REASON_INFO[end.reason].next_step}"
    assert said == worded, f"the served stop is not its raise's words: {said}"


async def _stops_on_its_count(world: World, axis: str, budget: Budget, cell_usd: float) -> None:
    """A ceiling stop names what it counted on the axis it stopped on, and no raise: the hold a
    resumed round's first send opens with is filed nowhere. A cap left at that count sends nothing."""
    ran = await world.campaign(rounds=3, cell_usd=cell_usd, panel_gate="off", budget=budget)
    assert STOP_REASON_INFO[ran.result.end.reason].category is StopCategory.BUDGET, ran.result.end
    spend = next(
        r.spend for r in reversed(world.records(ran.hop)) if isinstance(r, RunPhaseRecord) and r.spend is not None
    )
    said = _served_stop(world.stores, ran.hop)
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


@pytest.fixture(scope="module")
def raised_in_round_two(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """Three rounds asked, a raise in round 2, run once for the module (~1.2 s): its facts read in
    place. Its hop, its end's error kind and its bench's words."""

    async def act(world: World) -> tuple[CycleHop, str | None, str]:
        walked = execute_round

        async def refusing(cycle: Cycle, round_num: int) -> RoundWalked:
            if round_num == 2:
                raise OperatorInputError("an arm's params name a node no pipeline declares")
            return await walked(cycle, round_num)

        with pytest.MonkeyPatch.context() as patched:
            patched.setattr(loop, "execute_round", refusing)
            ran = await world.campaign(rounds=3)
        error = ran.result.end.error
        return ran.hop, None if error is None else error.kind, said_text(ran.result.bench.said)

    return shared_run(tmp_path_factory, act)


def test_a_raise_in_round_two_files_and_says_round_two(raised_in_round_two: Shared) -> None:
    hop, _, _ = raised_in_round_two.made
    with raised_in_round_two.reading() as stores:
        records = ledger_records(CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop))))
        filed = [r.round for r in records if isinstance(r, ErrorRecord)]
        said = _served_stop(stores, hop)
    assert filed == [2], f"the raise in round 2 filed rounds {filed}"
    assert set(re.findall(r"round (\d+)", said)) <= {"2"}, f"the stop words another round: {said}"


async def test_a_paused_run_pins_its_stop_in_its_causes_words(world: World) -> None:
    ran = await world.campaign(rounds=2, step_rounds=1)
    assert ran.result.end.reason is StopReason.PAUSED, ran.result.end
    assert PauseCause.STEP.value in _served_stop(world.stores, ran.hop), "the pause was pinned nowhere"


# 2. A run that concluded keeping nothing is filed and drawn as what happened


async def test_a_campaign_whose_rounds_elect_no_child_ends_on_nothing_kept(world: World) -> None:
    # GEPA on the synthetic bank holds both rounds on C0: the run read `Rounds budget reached` (✓).
    ran = await world.campaign(optimizer="gepa", rounds=2, rows=48)
    assert ran.result.end.reason is StopReason.NOTHING_KEPT, ran.result.end
    stop = world.stores.campaigns.run_state(ran.hop).stop
    assert stop is not None and stop.stop_reason is StopReason.NOTHING_KEPT
    assert "none elected" in stop.said, f"the filed stop counts no rounds: {stop.said}"
    assert _served_stop(world.stores, ran.hop).startswith(stop.said), "the dashboard words another stop"
    assert stop_mark(StopReason.NOTHING_KEPT)[1] == "warn"


# 3. A server-launched run's readout ends on the stop's bench status and error kind, which no box carries there


def test_an_embedded_runs_readout_stop_block_names_its_bench_and_error_kind(raised_in_round_two: Shared) -> None:
    hop, error_kind, bench_said = raised_in_round_two.made
    with raised_in_round_two.reading() as stores:
        text = CycleLayout(stores.campaigns.cycle_dir(hop)).readout.read_text(encoding="utf-8")
    block = text[text.rindex("■") :]
    assert error_kind is not None, "guard: the raise filed no error"
    assert error_kind in block, f"the stop block names no error kind: {block}"
    assert bench_said in block, f"the stop block names no bench status: {block}"
