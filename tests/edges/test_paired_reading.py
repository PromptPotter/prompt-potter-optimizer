"""Paired readings a run stands on: a cell's content, a run's standing, a head-to-head's arms
(`domain/run_standing.py::RunStanding`, `application/evidence/head_to_head.py::pair_guard`)."""

import asyncio
from collections.abc import Callable
from typing import Any, NamedTuple

import pytest
from factories import arm_state, filed, filed_under, measurement, prompted, round_result
from rules.scoring_values import _C0_PANEL, _CLEAN_PANEL, _TIED_PANEL, LineRead, _line_read
from world import World

from edges.factories import arm_walk
from promptpotter.application.initialization import mint
from promptpotter.application.session import Session
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import COST_ABSENCE_WORDS, CostAbsence
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.origin_panel import OverlapReading, RoundAdvance
from promptpotter.domain.paired_reading import ReadingState, UnreadPair
from promptpotter.domain.pass_kinds import IndividualWalk, individual_cells
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records.run_phase import Ended, RunPhaseRecord
from promptpotter.domain.round import Round
from promptpotter.domain.run_standing import LineOutlay, RunStanding
from promptpotter.domain.scoring import WalkedCell
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.read_model import line_walks
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.measurement_context import RoleScope


def test_a_cell_is_its_samples_content_whatever_query_it_shares_or_slot_it_holds(built_stores: Stores) -> None:
    asks_one_thing = [
        Sample(id=0, query="is it so?", ground_truth="yes"),
        Sample(id=1, query="is it so?", ground_truth="no"),
    ]

    def filed_cycle(cycle_id: str, slots: dict[int, Sample]) -> list[IndividualWalk[WalkedCell]]:
        cycle_hop = CycleHop(campaign_id="keyed", cycle_id=cycle_id)
        built_stores.campaigns.mint_cycle(cycle_hop)
        rows = [measurement(slot, None, query=s.query, sample_key=s.key) for slot, s in slots.items()]
        arm_walk(
            CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(cycle_hop))),
            zip(
                slots,
                filed(
                    built_stores.archive,
                    [row.facts for row in rows],
                    filed_under(
                        [("", NodeCall.model_validate({"individual": f"keyed_{cycle_id}"}))],
                        prompt_fields_id=f"keyed_{cycle_id}",
                    ),
                ),
                strict=True,
            ),
        )
        return line_walks(built_stores.campaigns.cycle_dir(cycle_hop), moment=None)["c0"]

    first = filed_cycle("cycle_a", dict(enumerate(asks_one_thing)))
    assert len(individual_cells(first, RoleScope.REPORT)) == 2, "one query, two cells"
    second = filed_cycle("cycle_b", {7: asks_one_thing[1], 9: asks_one_thing[0]})
    folded = individual_cells([*first, *second], RoleScope.REPORT)
    later = individual_cells(second, RoleScope.REPORT)
    assert {key: answer for key, answer, _ in folded} == {key: answer for key, answer, _ in later}, (
        "the same two samples at other slots are still two cells, at the later read"
    )
    assert len(later) == 2


class _StandingRun(NamedTuple):
    run: list[Round]
    closed: Callable[..., Round]
    stands: Callable[[list[Any]], RunStanding]
    first_line: LineRead
    newest: LineRead
    reread: LineRead
    second_pick: OptSearchPoint
    third_pick: OptSearchPoint


@pytest.fixture
def standing_run() -> _StandingRun:
    """A line promoted twice off C0 and held once between, and the standing read after any prefix."""
    origin, first_pick, second_pick, third_pick = (
        prompted(instruction=text) for text in ("origin", "one", "three", "five")
    )
    named = {"C0": origin, "C1.1": first_pick, "C3.2": second_pick, "C5.1": third_pick}
    ids = {label: sp.id for label, sp in named.items()}

    def closed(
        rnd: int,
        on: OptSearchPoint,
        *arms: str,
        selected: str = "",
        line: OverlapReading | None = None,
        crown: Any = None,
    ) -> Any:
        """A held round ends on its parent *on*, re-read as the reference arm; a crowned one on its *crown*."""
        proposed = [
            arm_state(
                label,
                position=ArmPosition(round=rnd, idx=idx, total=len(arms)),
                individual=named.get(label) or prompted(instruction=label),
            )
            for idx, label in enumerate(arms)
        ]
        rr = round_result(
            rnd,
            arms=[arm_state("parent", individual=on), *proposed],
            improved=bool(selected),
            selected=ids[selected] if selected else None,
            voted={"vs_reference": {ids[selected]: crown}} if crown else {} if selected else {"adopted": on.id},
            cells={},
        )
        return rr if line is None else rr.model_copy(update={"origin_panel": line})

    def stands(run: list[Any]) -> RunStanding:
        return RunStanding.after(run, outlay=LineOutlay(search_usd=None, worked_s=None))

    # C0 is re-read between the lines: the panel cell it took in round 1 it misses by round 3.
    first_line = _line_read(True, ("C1.1", _TIED_PANEL), c0=_C0_PANEL, ids=ids)
    newest = _line_read(True, ("C1.1", _TIED_PANEL), ("C3.2", _CLEAN_PANEL), c0=[0.0] * 9, ids=ids)
    reread = _line_read(False, ("C3.2", _CLEAN_PANEL), c0=_C0_PANEL, ids=ids)

    def crowned(rnd: int, on: OptSearchPoint, *arms: str, read: LineRead) -> Any:
        pick = read.election.leading
        assert pick is not None
        label = next(label for label, sp_id in ids.items() if sp_id == pick)
        return closed(rnd, on, *arms, selected=label, line=read.panel, crown=read.election.vs_reference[pick])

    run = [
        closed(0, origin, "C0", selected="C0"),
        crowned(1, first_pick, "C1.1", "C1.2", read=first_line),
        closed(2, first_pick, "C2.1"),  # held: nobody promoted, no line re-read
        crowned(3, second_pick, "C3.1", "C3.2", read=newest),
    ]
    return _StandingRun(run, closed, stands, first_line, newest, reread, second_pick, third_pick)


def test_a_run_stands_on_its_selection_read_against_the_origin_it_was_promoted_from(standing_run: _StandingRun) -> None:
    run, closed, stands, first_line, newest, reread, second_pick, third_pick = standing_run
    assert (first_line.election.advance, newest.election.advance) == (RoundAdvance.NOT_SEPARATED, RoundAdvance.ADVANCED)
    at_c0 = stands(run[:1])
    assert at_c0.selection is not None
    assert at_c0.selection.label == "C0"
    assert at_c0.vs_origin == UnreadPair(state=ReadingState.SAME_INDIVIDUAL)
    held = stands(run[:3])
    assert held.selection is not None
    assert held.selection.label == "C1.1", "a held round keeps the selection before it"
    assert held.vs_origin == first_line.panel.lead
    standing_now = stands(run)
    assert standing_now.selection is not None
    assert standing_now.selection.model_dump() == {"key": second_pick.id, "round": 3, "label": "C3.2"}
    assert (standing_now.rounds_closed, standing_now.improved, standing_now.advanced) == (3, 2, 1), (
        "promotions and separations are counted apart: a promotion is a point estimate"
    )
    assert (at_c0.candidates_tested, standing_now.candidates_tested) == (0, 5), (
        "the climb's per-candidate divisor counts the arms rounds after the origin proposed, "
        "never the parent each re-read"
    )
    vs_c0 = standing_now.vs_origin
    assert vs_c0.state is ReadingState.READ
    assert (vs_c0.coverage.scored, vs_c0.headline.rate_a, vs_c0.headline.rate_b) == (9, 0.0, 1.0), (
        "C0 on the reading its selection sat beside: rates differenced must have sat one exam"
    )
    held_on = stands([*run, closed(4, second_pick, "C4.1", line=reread.panel)])
    assert held_on.selection == standing_now.selection
    assert held_on.vs_origin.state is ReadingState.READ
    assert held_on.vs_origin.headline.rate_a == pytest.approx(1 / 9), (
        "a later round that holds re-reads the line, and the standing follows the NEWEST reading"
    )
    stopped = UnreadPair(state=ReadingState.PASS_STOPPED)
    unread = stands(
        [
            *run,
            closed(5, third_pick, "C5.1", selected="C5.1", line=OverlapReading.unpaired(stopped.state), crown=stopped),
        ]
    )
    assert unread.selection is not None
    assert unread.selection.label == "C5.1"
    assert unread.vs_origin.state is ReadingState.PASS_STOPPED, (
        "a pick nobody has read against C0 yet says so — never the pick before it under its name"
    )
    assert (standing_now.rounds_without_advance, unread.rounds_without_advance) == (0, 0), (
        "round 3 advanced, and an unread pick is no stall"
    )
    assert held_on.rounds_without_advance == 1


def test_the_climb_prices_c0s_lift_by_what_the_line_paid_and_an_absent_denominator_says_why(
    standing_run: _StandingRun,
) -> None:
    # C0's lift is +100 points.
    run, _, stands, *_ = standing_run
    at_c0, held, standing_now = stands(run[:1]), stands(run[:3]), stands(run)

    def climb(usd: float | None, worked: float | None) -> dict[str, tuple[str | None, str]]:
        paid = RunStanding.after(run, outlay=LineOutlay(search_usd=usd, worked_s=worked))
        assert paid.climb is not None
        return {rate.key: (rate.value, rate.sub) for rate in paid.climb.rates}

    unpriced, unspent = climb(None, None), climb(0.0, 50.0)
    assert unpriced["lift_per_usd"] == (None, COST_ABSENCE_WORDS[CostAbsence.UNPRICED_TOKENS])
    assert unspent["lift_per_usd"] == (None, COST_ABSENCE_WORDS[CostAbsence.ZERO_SPEND])
    assert unpriced["time_per_lift"] == (None, "no launch's clock parsed"), (
        "no clock is an absent time, never an instant climb"
    )
    priced = climb(2.0, 50.0)
    assert [value for value, _ in priced.values()] == ["+50.0\xa0pts", "+20.0\xa0pts", "0.5s"], (
        "a rate's lift is priced in points per dollar, per candidate tested and in worked seconds per point"
    )
    # Both legs come off one round reading: over C0 at round 1 they are one number.
    assert at_c0.vs_previous_pick is None
    assert held.vs_previous_pick == held.vs_origin and held.climb is not None
    assert held.climb.vs_previous_pick == held.climb.lift, "one pair read on two sheets at round 1"
    assert standing_now.vs_previous_pick is not None
    assert standing_now.vs_previous_pick == run[-1].origin_panel.vs_previous_pick


def test_a_head_to_head_mint_raising_at_its_second_arm_leaves_the_first_refused(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    drawn = mint.fresh_campaign_id
    calls: list[str] = []

    def second_raises(session: Session) -> str:
        if calls:
            raise RuntimeError("the second arm's mint died")
        calls.append(drawn(session))
        return calls[0]

    monkeypatch.setattr(mint, "fresh_campaign_id", second_raises)
    with pytest.raises(RuntimeError, match="second arm"):
        asyncio.run(world.head_to_head({"p": "potter", "c": "capo"}, "torn", rows=60))
    (first,) = world.stores.campaigns.list_campaigns(lifecycle="all")
    hop = CycleHop(campaign_id=first.campaign_id, cycle_id=first.root_cycle_id)
    # Never admitted to a run, so its job's refused file is its one home, read as its last claim.
    stops = [r for r in world.records(hop) if isinstance(r, RunPhaseRecord)]
    assert not any(isinstance(r.state, Ended) for r in stops), "a refusal stamped its cycle"
    assert world.stores.campaigns.run_state(hop).refused_with is not None, (
        "an arm minted before its sibling's raise read as never claimed"
    )
