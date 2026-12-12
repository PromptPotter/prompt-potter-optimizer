"""`domain/arms.py::gene_sources`: where a child's moved loci may have come from, matched once at its proposal;
`domain/arm_reading.py::sent_nothing` and `arm_bill`: whether an arm sent nothing, and what it billed in its round."""

from factories import arm_state, priced, prompted, replayed_call, score_summary

from promptpotter.domain.arm_reading import ArmSamples, arm_bill, sent_nothing
from promptpotter.domain.arms import ArmPosition, gene_sources
from promptpotter.domain.bench import BenchReading, OwnLevel
from promptpotter.domain.opt_search_point import IndividualLineage, OptSearchPoint
from promptpotter.domain.paired_reading import ArmKey, ArmName, ReadingState, RoundArm, UnreadPair
from promptpotter.domain.round import Round
from promptpotter.domain.spend import NESTED_NODE_PREFIX
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.domain.verification import VerifyReading
from promptpotter.shared.measurement_context import MeasurementRole


def test_a_moved_locus_names_the_earlier_candidate_closer_to_it_than_its_parent_the_later_at_a_tie() -> None:
    # A source named for a candidate no closer than the parent draws a descent the child never had.
    parent = prompted(task="sort the list ascending", tone="plain")
    near = prompted(task="rank every answer by its evidence", tone="plain")
    far = prompted(task="zzzz", tone="plain")
    moved = prompted(task="rank each answer by its evidence", tone="plain")
    child = moved.model_copy(update={"lineage": IndividualLineage(parent_ids=[parent.id])})
    at = {p.id: (RoundArm(round=n, arm=ArmKey(p.id)), p) for n, p in enumerate([parent, far, near])}
    again = {**at, "twin": (RoundArm(round=9, arm=ArmKey("twin")), near)}
    table: list[tuple[str, dict[str, tuple[RoundArm, OptSearchPoint]], OptSearchPoint, list[tuple[str, int]]]] = [
        ("the closest earlier candidate past the parent", at, child, [("solve.task", 2)]),
        ("of two as close, the later round's", again, child, [("solve.task", 9)]),
        ("none where the parent is the closest", {parent.id: at[parent.id], far.id: at[far.id]}, child, []),
        ("none for a child whose parent no round before it holds", {near.id: at[near.id]}, child, []),
        ("none for an origin", at, moved, []),
    ]
    for case, earlier, individual, expected in table:
        got = gene_sources(individual, earlier)
        assert [(m.locus, m.source.round) for m in got] == expected, case
    [match] = gene_sources(child, at)
    assert 0.5 < match.similarity < 1.0, "the similarity filed is the matched one, rounded"


def test_an_arm_sent_nothing_only_on_its_whole_known_walk_every_cell_replayed_and_no_pass_graded_on_it() -> None:
    # A $0 where a send may have filed nothing is a false zero; each row turns red with the clause it names dropped.
    name = ArmName(key=ArmKey("a"), round=1, label="C1")
    level = OwnLevel(fitness=None, composite=None, n=0)
    verify = VerifyReading(
        label="v", scorer_id="s", strategy="random", fresh=level, recorded=level, fitness_difference=None,
        composite_difference=None, vs_origin=UnreadPair(state=ReadingState.NOT_HELD), held=None,
    )  # fmt: skip
    bench = BenchReading.read(level, arm=name, reelection=None, sp_hash="a", headline="fitness")

    def walk(scored: int | None, cached: int | None, own: int | None, expected: int | None = 2) -> ArmSamples:
        caught = None if scored is None or own is None else scored - own
        return ArmSamples(scored=scored, expected=expected, cached=cached, cached_share=None, own=own, caught=caught)

    whole = walk(2, 2, 2)
    # (case: the clause it guards, samples, its launch lines not answered replayed, verify, bench, sent nothing)
    table: list[tuple[str, ArmSamples, int | None, VerifyReading | None, BenchReading | None, bool]] = [
        ("whole, every cell replayed", whole, 0, None, None, True),
        ("never measured: own known", walk(None, None, None), 0, None, None, False),
        ("walk length unknown: expected known", walk(2, 2, 2, expected=None), 0, None, None, False),
        ("a stop ended it short: own >= expected", walk(1, 1, 1), 0, None, None, False),
        ("asked none, holds none: a cell held", walk(0, 0, 0, expected=0), 0, None, None, False),
        ("one fresh cell: cached == scored", walk(2, 1, 2), 0, None, None, False),
        ("a fresh caught-up cell: cached == scored", walk(3, 2, 2), 0, None, None, False),
        ("a launch line its resume re-read: unreplayed 0", whole, 1, None, None, False),
        ("a pass's launch line unanswered: unreplayed 0", whole, 3, None, None, False),
        ("its launch lines unread: unreplayed 0, never null", whole, None, None, None, False),
        ("a verify pass graded it: verify None", whole, 0, verify, None, False),
        ("a bench pass graded it: bench None", whole, 0, None, bench, False),
    ]
    for case, samples, unreplayed, verified, benched, expected in table:
        assert sent_nothing(samples, unreplayed, verify=verified, bench=benched) == expected, case

    fold = score_summary(total=2).model_copy(update={"cached": 2})
    state = arm_state("a", position=ArmPosition(round=1, idx=0, total=2), total=2)
    unread = Round.read_arm(1, ArmKey(state.individual.id), state, fold=fold, caught=0, election=None)
    read = unread.launches(0)
    assert read.served(None, None).spend is not None, "served: a whole replayed walk bills the empty bill"
    assert read.served(verify, None).spend is None, "served: the verify reading it is handed may have sent"
    assert read.launches(1).served(None, None).spend is None, (
        "served: a launch line not answered replayed may have sent"
    )
    assert unread.served(None, None).spend is None, "served: a reading off the dashboard never read its lines"


def test_an_arm_bills_its_filed_calls_the_empty_bill_where_it_sent_nothing_and_unknown_where_it_may_have() -> None:
    # A null where the lines say $0 reads as unknown; a $0 where a send may have filed nothing is a false zero.
    arm = ArmKey("a")

    def calls(node: str, on: ArmKey | None, usd: float | None) -> SpendRollup:
        spent = SpendRollup()
        part = replayed_call(node=node, arm=on, role=None if on is None else MeasurementRole.PANEL, input_tokens=10)
        spent.bank(part, "optimizer", priced(usd), billed=True)
        return spent

    # (case, the round's calls, whether it sent nothing, (its bill, a floor) or null)
    table: list[tuple[str, SpendRollup | None, bool, tuple[float, bool] | None]] = [
        ("sent nothing, no call", None, True, (0.0, False)),
        ("sent nothing, another arm's call", calls("n", ArmKey("b"), 0.01), True, (0.0, False)),
        ("may have sent, no call", None, False, None),
        ("its own call", calls("n", arm, 0.01), False, (0.01, False)),
        ("its own unread part", calls("n", arm, None), True, (0.0, True)),
        ("which arm paid is unknown", calls(f"{NESTED_NODE_PREFIX}n", None, 0.01), True, None),
    ]
    for case, spent, nothing, expected in table:
        bill = arm_bill(arm, spent, sent_nothing=nothing)
        got = None if bill is None else (round(sum(bill.billed_usd), 6), bill.reading.startswith("≥"))
        assert got == expected, f"{case}: {None if bill is None else bill.reading}"
