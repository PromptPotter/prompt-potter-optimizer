"""A crown reads the adopted on rows no line member held, on a run the world walked
(`application/optimizers/potter/dispatch/facade.py::line_reads`)."""

from world import World

from promptpotter.application.bench.resume import replay_all_mismatches
from promptpotter.application.optimizers.potter.dispatch.facade import line_reads
from promptpotter.application.scoring import closed_rounds
from promptpotter.domain.records.decision import DecisionRecord
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.shared.measurement_context import MeasurementRole


async def test_a_crown_reads_the_adopted_on_rows_no_line_member_held(world: World) -> None:
    # The line's journey: each round reads its arms against the adopted, on rows the line never read,
    # sized as the pin is: the origin's 14 rows and two draws of 6 fit the search split's 26.
    ran = await world.campaign(rounds=2, rows=46, knobs={"adaptive_queue": {"sp_budget_round": 6}})
    rounds = closed_rounds.closed_rounds(world.stores, ran.hop, ran.session.scoring.scorer, moment=None)
    crowns = 0
    for n, rr in enumerate(rounds):
        election = rr.election
        if not rr.round or election.ending is not RoundEnding.CROWNED:
            continue
        crowns += 1
        crown, read = election.leading, line_reads(rounds[:n])
        assert crown is not None and not [c.key for c in rr.rows(crown) if c.key in read], (
            f"round {rr.round}'s crown was read on a row its line held"
        )
        assert election.deciding_pair == election.vs_reference[crown], "the crown decided off another pairing"
    assert crowns, "vacuous: no round crowned"


async def test_a_round_entered_on_an_uncrowned_parent_re_reads_it_beside_the_adopted(world: World) -> None:
    # An e-process crowns nothing on six-cell draws, so round 1's leader moves the line and round 2 pools it.
    pooling = {"crown": "e_process", "pool_parent": True}
    ran = await world.campaign(
        rounds=2, rows=46, knobs={"adaptive_queue": {"sp_budget_round": 6}, "paired_election": pooling}
    )
    _, moved, pooled = closed_rounds.closed_rounds(world.stores, ran.hop, ran.session.scoring.scorer, moment=None)
    parent = moved.election.leading
    assert moved.election.ending is RoundEnding.MOVED and parent is not None, "guard: round 1 moved the line"
    assert pooled.arms[parent].role is MeasurementRole.PROPOSER, "the parent was not re-read as a reference"
    adopted = pooled.election.adopted
    assert adopted is not None and {c.key for c in pooled.rows(parent)} == {c.key for c in pooled.rows(adopted.arm)}, (
        "the parent was read on other cells than the adopted's"
    )
    assert (against := pooled.election.vs_reference[parent].a) is not None, "the parent's pairing names no adopted"
    assert against.address.individual_id == adopted.arm
    assert parent not in pooled.election.electable and parent not in pooled.proposed, "a reference read as an arm"
    winners = [r for r in world.records(ran.hop) if isinstance(r, DecisionRecord) and r.kind == "round_winner"]
    assert winners[-1].round == 2 and replay_all_mismatches(pooled, [winners[-1]]) == [], "its replay pooled otherwise"
