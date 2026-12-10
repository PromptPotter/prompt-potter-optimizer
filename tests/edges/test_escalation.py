"""Escalation on a run: the stall clock's reads, a loop command, a layer forking on an unelected arm
(`application/optimizers/potter/escalation.py::rebase_request`)."""

from collections.abc import Callable
from typing import Any, NamedTuple

import pytest
from factories import (
    PARENT,
    arm_key,
    arm_state,
    election,
    measurements,
    optimizer_state,
    round_result,
    sheet,
    workspace,
)
from offline_world import Router
from pydantic import ValidationError
from rules.scoring_values import _C0_PANEL, _CLEAN_PANEL, _PAIRS, _TIED_PANEL, _line_read
from world import World

from edges.factories import on_jumping_clock, set_cycle
from edges.scoring_world import _peer_round
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Lineage
from promptpotter.application.optimizers.potter.dispatch.facade import PotterView
from promptpotter.application.optimizers.potter.dispatch.schemas import fork_proposal_model
from promptpotter.application.optimizers.potter.escalation import bank_round, rebase_request
from promptpotter.application.optimizers.potter.records import Ladder
from promptpotter.application.runner.round import close_round, round_context
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.command_events import CommandAckRecord
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import PauseCyclePayload, SkipSearchpointPayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fork import Declined, ForkDecline, RebaseRequest
from promptpotter.domain.origin_panel import (
    NotSeparatedStall,
    Reelection,
    RoundAdvance,
    RoundEnding,
    StallEffect,
    line_by_individual,
)
from promptpotter.domain.paired_reading import CellSetName, ReadingState, ReadPair, RoundArm, UnreadPair
from promptpotter.domain.phases import PauseCause, RunPhase
from promptpotter.domain.round import Round
from promptpotter.domain.run_standing import round_clocks, rounds_without_advance, stalls_left
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import ConflictError
from promptpotter.shared.identity import Principal


class _StallReads(NamedTuple):
    close: Callable[..., Round]
    observed: Callable[[list[StallEffect]], Ladder]


@pytest.fixture
def stall_reads() -> _StallReads:
    """A round closed by whether it improved, and the L1 stall a ladder banks over the stamps."""

    def close(rnd: int, *, improved: bool, electable: int = 2) -> Round:
        return round_result(
            rnd, improved=improved, voted={"electable": [arm_key(f"c{i}") for i in range(electable)]}, cells={}
        )

    def observed(stalls: list[StallEffect]) -> Ladder:
        ladder = Ladder()
        for stall in stalls:
            ladder = bank_round(ladder, stall)
        return ladder

    return _StallReads(close, observed)


def test_the_l1_stall_and_the_lives_bank_read_the_same_rounds(stall_reads: _StallReads) -> None:
    close, observed = stall_reads
    sequence = [(True, 2), (True, 2), (True, 2), (True, 2), (False, 0), (False, 2), (False, 2)]
    closes = [close(i, improved=up, electable=n) for i, (up, n) in enumerate(sequence, start=1)]
    assert observed([c.election.stall for c in closes if c.election]).l1_stall_count == 3, (
        "three trailing non-improving rounds, one uncompared — all three advance the stall"
    )
    origin_close = close(0, improved=False, electable=0)
    stated = [origin_close, origin_close, *closes]
    assert [stalls_left(stated[: 2 + n], (2, 4)) for n in range(8)] == [2, 3, 4, 4, 4, 4, 3, 2], (
        "the origin closes TWICE and moves no bank; a round nothing reached costs no life"
    )
    drained = [close(i, improved=False) for i in (8, 9)]
    assert stalls_left([*stated, *drained], (2, 4)) == 0
    lines = [
        _line_read(True, ("C1.1", _CLEAN_PANEL), c0=_C0_PANEL),
        _line_read(True, ("C2.1", _TIED_PANEL), c0=_C0_PANEL),
        _line_read(True, ("C3.1", _TIED_PANEL), c0=_C0_PANEL),
    ]
    assert [line.election.advance for line in lines] == [
        RoundAdvance.ADVANCED,
        RoundAdvance.NOT_SEPARATED,
        RoundAdvance.NOT_SEPARATED,
    ]
    watched = _line_read(True, ("C2.1", _TIED_PANEL), c0=_C0_PANEL, triggered=[("C2.2", _CLEAN_PANEL)])
    assert watched.election.advance is RoundAdvance.NOT_SEPARATED, "a triggered arm is read, never adopted"
    assert line_by_individual(watched.panel)["c2.2"].rate == 1.0, "and served beside the line"
    held = election().stall
    switch: tuple[tuple[NotSeparatedStall, int], ...] = (("counts", 3), ("resets", 1), ("skips", 2))
    for not_separated, stalled in switch:
        tied = _line_read(True, ("C3.1", _TIED_PANEL), c0=_C0_PANEL, not_separated=not_separated)
        assert observed([lines[0].election.stall, held, tied.election.stall, held]).l1_stall_count == stalled, (
            f"a crown inside the noise did not pace the ladder as `{not_separated}` says"
        )
    moved = election(moved_to="c9")
    assert (moved.advance, moved.stall) == (RoundAdvance.MOVED_UNCROWNED, StallEffect.COUNTS), (
        "a step onto an uncrowned leader read as an advance"
    )


def test_a_reading_that_failed_moves_the_stall_clock_neither_way(stall_reads: _StallReads) -> None:
    close, observed = stall_reads
    won = _line_read(True, ("C1.1", _CLEAN_PANEL), c0=_C0_PANEL)
    origin_close = close(0, improved=False, electable=0)
    lead = won.panel.lead
    unread = UnreadPair(
        state=ReadingState.PASS_STOPPED,
        a=lead.a,
        b=lead.b,
        cell_set=lead.cell_set,
        scope=lead.scope,
        spec=lead.spec,
        instrument_id=lead.instrument_id,
    )
    pick = won.election.leading
    assert pick is not None
    stopped = election(pick, vs_reference={pick: unread}, electable=[arm_key("c0"), arm_key("c1")])
    assert stopped.advance is RoundAdvance.UNREAD
    rounds = [
        round_result(0, improved=False),
        round_result(1, improved=True, election=won.election),
        round_result(2, improved=False),
        round_result(3, improved=True, election=stopped),
    ]
    assert [rounds_without_advance(rounds[:n]) for n in (2, 3, 4)] == [0, 1, 1], (
        "the unread round neither clears the held round nor adds to it"
    )
    assert rounds_without_advance([*rounds, round_result(4, improved=False)]) == 2
    assert observed([rr.election.stall for rr in rounds[1:] if rr.election]).l1_stall_count == 1, (
        "the live stall reads what the standing reads"
    )
    unread_close = round_result(3, improved=True, election=stopped)
    assert stalls_left([origin_close, unread_close], (2, 4)) == 2, (
        "the life bank reads the stall column: an unread pick banks no life"
    )


def _human_intervened(space: Any, hop: Any) -> bool:
    index = space.campaigns.load(hop, moment=None)
    assert index is not None
    return bool(index.human_intervened)


# Each press reads the inbox and the phase the run before it left.
async def test_a_loop_command_is_acted_on_by_the_loop_it_reached_or_refused_never_dropped(world: World) -> None:
    commanded = world.stores

    async def press(hop: CycleHop, payload: type[SkipSearchpointPayload | PauseCyclePayload], key: str) -> str:
        address = payload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
        call = CommandCall(address, key, door=Door.HOST)
        outcome = await CommandDispatcher(commanded).dispatch(call)
        return outcome.accepted.command_id

    def acks(hop: CycleHop, command_id: str) -> list[str]:
        return [
            record.status
            for record in commanded.commands.book().subject_events(commanded.campaigns.subject(hop))
            if isinstance(record, CommandAckRecord) and record.command_id == command_id
        ]

    async with world.walking(RunPhase.GATE) as held:
        # No walk is there to spend it: accepted, the next launch would drop it.
        with pytest.raises(ConflictError, check=lambda e: e.code == "command_rejected"):
            await press(held, SkipSearchpointPayload, "skip-1")
    assert not _human_intervened(commanded, held), "a refused press marked it babysat"
    async with world.walking() as hop:
        taken = await press(hop, SkipSearchpointPayload, "skip-2")
        paused = await press(hop, PauseCyclePayload, "pause-1")
        waiting = commanded.campaigns.run_state(hop).stop
        assert waiting is not None and waiting.stop_reason is None, (
            "a pause the loop has not reached read as a run already stopped"
        )
    assert (acks(hop, taken), acks(hop, paused)) == (["accepted", "applied"],) * 2
    assert _human_intervened(commanded, hop), "a searchpoint the skip cut was not marked babysat"
    stopped = commanded.campaigns.run_state(hop)
    assert stopped.run_phase is RunPhase.PAUSED
    assert stopped.stop is not None and stopped.stop.cause is PauseCause.COMMAND
    for late, key in ((SkipSearchpointPayload, "skip-3"), (PauseCyclePayload, "pause-2")):
        with pytest.raises(ConflictError):
            await press(hop, late, key)
    inbox = commanded.commands.book().controls(commanded.campaigns.subject(hop))
    assert (inbox.skips, inbox.pauses) == ((), ()), "a press with no run to take it was left standing"


@pytest.mark.usefixtures("optimizing_memory")
@on_jumping_clock
async def test_a_layer_forking_on_an_arm_its_round_left_unelected_re_elects_it(offline: Router) -> None:
    # The round the fork hangs from is restated electing that arm, so the line continues from it.
    offline.llm.says = lambda _body: "ok"
    async with _peer_round(workspace(), offline, "potter", {}, lambda _p, _s: True) as ctx:
        cycle = ctx.cycle
        origin_arm = arm_state("C0", position=ArmPosition(round=0, idx=0, total=1), individual=cycle.parent)
        # Walked on no cell this cycle's bank draws, so no panel renders a row the bank lacks.
        c0, c1, c2 = keys = [arm_key(f"c{i}") for i in range(3)]
        unwalked = dict.fromkeys(keys, sheet(()))
        line = [
            round_result(0, arms=[origin_arm], cells={}),
            round_result(1, candidates_scored=3, optimizer_state=optimizer_state(), cells=unwalked),
        ]
        forking = BenchContext(round_context(cycle, 2), NODE_MEMBERS.get("l2_context"))
        set_cycle(cycle, line=line)
        assert PotterView(forking, Ladder()).reelect_offer == {}, (
            "an improving line, which builds on its parent, was offered a fork"
        )
        # Each closed as the runner closes a round: the fork reads the round it hangs from off disk.
        session = cycle.session
        line[1] = await close_round(cycle, line[1], 1, session)
        stall = round_result(
            2, improved=False, candidates_scored=1, optimizer_state=optimizer_state(), cells={c0: sheet(())}
        )
        set_cycle(cycle, line=[*line, stall])
        with scoped(round=2):
            await close_round(cycle, stall, 2, session)
        forking = BenchContext(round_context(cycle, 3), NODE_MEMBERS.get("l2_context"))
        stalled = PotterView(forking, Ladder())
        offer = stalled.reelect_offer
        # c0 sits on both rounds' panels: one entry, its first listing.
        assert {label: s.at for label, s in offer.items()} == {
            "C1.1": RoundArm(round=1, arm=c0),
            "C1.2": RoundArm(round=1, arm=c1),
            "C1.3": RoundArm(round=1, arm=c2),
        }, "a stalled layer may stand a fork on another arm than the picks and those they outranked"
        assert any("STAND ON" in item.text for item in stalled.rendered("rebase_capability")[0]), (
            "an arm two rounds list kept the layer's prompt from composing"
        )
        standing = fork_proposal_model(tuple(offer))
        refork = rebase_request(forking, "l2_context", standing(reason="r", stand_on="C1.2"), offer)
        assert isinstance(refork, Declined) and refork.why is ForkDecline.UNPAIRED, (
            "a re-election onto an arm no cell pairs with the arm stood on went unread"
        )
        # Its round's selector held on its parent: a re-election there promotes nothing.
        held = next(k for k, a in stall.arms.items() if a.position is not None)
        by = Reelection(by=Principal("l2_context/round_2", "l2_context"), reason="r", displaced=RoundEnding.HELD)
        rows = sheet(measurements([1.0] * 3 + [0.0], range(4)))
        reading = _PAIRS.read(
            _PAIRS.member(PARENT, rows, name=None, role=None, cut=False),
            _PAIRS.member(held, rows, name=None, role=None, cut=False),
            cell_set=CellSetName.MEASURED_BY_BOTH,
            cells=None,
            measurands=_PAIRS.measurands[:1],
        )
        assert isinstance(reading, ReadPair)
        hangs_from = forking.read(Lineage).reelected(RoundArm(round=2, arm=held), by, reading)
        assert hangs_from.election is not None
        assert (hangs_from.election.selected, hangs_from.election.deciding_pair) == (held, reading), (
            "the restated round elects another arm, or not on the reading it stood on"
        )
        assert hangs_from.election.reelection == by, "a re-election is told from its selector's"
        assert (
            round_clocks([line[0], hangs_from]).rounds_to_improved == round_clocks([line[0], stall]).rounds_to_improved
        ), "a re-election moved rounds_to_improved off where its selector put it"
        stood_on_pick = rebase_request(forking, "l2_context", standing(reason="r", stand_on="C1.1"), offer)
        assert isinstance(stood_on_pick, RebaseRequest) and stood_on_pick.hangs_from is None, (
            "a fork on the round's own pick restated an election it already holds"
        )
        with pytest.raises(ValidationError):
            standing.model_validate({"reason": "r", "stand_on": "C9.9"})
