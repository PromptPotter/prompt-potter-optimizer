"""A crown reads the adopted on rows no line member held, on a run the world walked
(`application/optimizers/potter/dispatch/facade.py::line_reads`)."""

from world import World

from promptpotter.application.optimizers.potter.dispatch.facade import line_reads
from promptpotter.application.scoring import closed_rounds
from promptpotter.domain.origin_panel import RoundEnding


async def test_a_crown_reads_the_adopted_on_rows_no_line_member_held(world: World) -> None:
    # The line's journey: each round reads its arms against the adopted, on rows the line never read,
    # sized as the pin is: the origin's 14 rows and two draws of 6 fit the search split's 26.
    ran = await world.campaign(rounds=2, rows=46, knobs={"adaptive_queue": {"sp_budget_round": 6}})
    rounds = closed_rounds.closed_rounds(world.stores, ran.hop, ran.session.scoring.scorer, moment=None)
    crowns = 0
    for n, rr in enumerate(rounds):
        election = rr.election
        if not rr.round or election is None or election.ending is not RoundEnding.CROWNED:
            continue
        crowns += 1
        crown, read = election.leading, line_reads(rounds[:n])
        assert crown is not None and not [c.key for c in rr.rows(crown) if c.key in read], (
            f"round {rr.round}'s crown was read on a row its line held"
        )
        assert election.deciding_pair == election.vs_reference[crown], "the crown decided off another pairing"
    assert crowns, "vacuous: no round crowned"
