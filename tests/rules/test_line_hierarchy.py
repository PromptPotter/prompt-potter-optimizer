"""Rules of a line's hierarchy (`domain/hierarchy.py`, `application/hierarchy_subtree.py`): what a
line stands on, owns and retires, and what its views serve."""

from collections.abc import Mapping

import pytest
from factories import arm_key, arm_state, round_result

from promptpotter.application.hierarchy_listing import candidate_lines
from promptpotter.application.hierarchy_subtree import (
    Reach,
    Walked,
    inner_host,
    line_through,
    main_line,
    measured_before,
    retired_by,
    unplaced_reason,
)
from promptpotter.domain.arms import ARM_END_INFO, ArmPosition
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_index import CycleIndex, LineOwners, line_owners, supersede_walk
from promptpotter.domain.fork import ForkSpec, ForkTrigger
from promptpotter.domain.hierarchy import CandidateStanding, MainLineStep
from promptpotter.domain.narration import Narration
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.lineage import SpawnedBy
from promptpotter.domain.records.llm_calls import LLMCallProgressRecord
from promptpotter.domain.records.passes import CellBeatRecord
from promptpotter.domain.round import Round
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.run_standing import walked_position
from promptpotter.shared.errors import OperatorInputError, PayloadInvalidError
from promptpotter.shared.identity import SYSTEM_PRINCIPAL
from promptpotter.shared.measurement_context import MeasurementRole


# A ten-minute wait beats 60 times; its line is said at its start and again only as its detail moves.
def test_a_wait_is_said_once_and_again_only_where_what_it_says_moves() -> None:
    narration = Narration()
    for row, details, said in ((1, [None] * 60, 1), (2, ["inner round 1"] * 30 + ["inner round 2"] * 30, 2)):
        beats = [
            CellBeatRecord(round=1, arm=None, position=row, elapsed_s=10.0 * n, detail=detail)
            for n, detail in enumerate(details, 1)
        ]
        lines = [narration.read(n, beat, {}, 1, None) for n, beat in enumerate(beats)]
        assert sum(line is not None for line in lines) == said, f"row {row}: a beat said its wait again"
    call = [LLMCallProgressRecord(call_id="c", node="l1", elapsed_s=10.0 * n) for n in range(1, 61)]
    assert sum(narration.read(n, beat, {}, 1, None) is not None for n, beat in enumerate(call)) == 1


# A cell's wait is placed under its arm's bar: the step names the arm its words name, a call's none.
def test_a_cell_beat_step_names_its_arm() -> None:
    narration = Narration()
    for beat, arm in (
        (CellBeatRecord(round=1, arm=ArmKey("a1"), position=3, elapsed_s=5.0, detail=None), "a1"),
        (CellBeatRecord(round=1, arm=None, position=4, elapsed_s=5.0, detail=None), None),
        (LLMCallProgressRecord(call_id="c", node="l1", elapsed_s=5.0), None),
    ):
        said = narration.read(0, beat, {}, 1, None)
        assert said is not None and said.arm == arm, f"{type(beat).__name__}: served {said and said.arm}, not {arm}"


def test_a_rewind_fork_asked_to_rewind_its_parent_too_refuses() -> None:
    # `resume --rewind 2 --from 1`, as the terminal lays it: no run of its would rewind its parent.
    with pytest.raises(PayloadInvalidError):
        OperatorInputError.validating(
            ForkCyclePayload,
            {"campaign_id": "c", "cycle_id": "cycle_c", "round": 2, "keep_rounds": True, "mode": RunMode(from_round=1)},
        )


def test_a_reread_stamps_the_latest_walk_of_its_individual() -> None:
    def walk(rnd: int, role: MeasurementRole = MeasurementRole.PANEL) -> Round:
        at = ArmPosition(round=rnd, idx=0, total=1)
        return round_result(rnd, arms=[arm_state("a", position=at, role=role)])

    re_read = MeasurementRole.ADOPTED
    for line, stamped in (([walk(1), walk(2)], 2), ([walk(1), walk(2, re_read)], 1)):
        walked = walked_position(line, arm_key("a"))
        assert walked is not None and walked.round == stamped, (
            f"a re-read stamps a walk other than its latest: {walked} for round {stamped}"
        )
    assert walked_position([walk(1, re_read)], arm_key("a")) is None, "a re-read walked nothing"


def test_an_inner_run_hangs_on_the_arm_its_spawn_record_names_or_says_why_none_holds_it() -> None:
    a = ArmKey("a")
    # The asker's arms by round: round 2's is the re-read of round 1's candidate.
    ran = {(1, a): "a@1", (2, a): "a@1"}

    def spawned(role: MeasurementRole | None, rnd: int = 1) -> SpawnedBy:
        return SpawnedBy(round=rnd, individual_id="a", role=role, cycle_id="c", task="t")

    asked = Mapping[tuple[int, ArmKey], str] | None
    rows: list[tuple[SpawnedBy | None, asked, str | None, str]] = [
        (spawned(MeasurementRole.PANEL), ran, "a@1", ""),
        (spawned(MeasurementRole.ADOPTED, 2), ran, "a@1", ""),
        (spawned(MeasurementRole.PANEL, 3), ran, None, "the panel arm its record names is not on"),
        (spawned(MeasurementRole.PANEL), None, None, "is not among this campaign's cycles"),
        (None, ran, None, "it carries no spawn record"),
        (spawned(None), ran, None, "spawned by an origin pass"),
        (spawned(MeasurementRole.OVERLAP), ran, None, "(overlap) is not one of a round's arms"),
    ]
    for record, asker, host, why in rows:
        assert inner_host(record, asker) == host, f"{record} hangs on another candidate"
        said = unplaced_reason(record, asker_listed=asker is not None)
        assert host is not None or why in said, f"{record} hangs unplaced as {said!r}"


def test_a_line_owns_each_round_off_the_read_that_ran_it_and_its_election_off_the_one_that_stated_it() -> None:
    t, k, g = "trunk", "kid", "grand"

    def both(owned: dict[int, str]) -> LineOwners[str]:
        return LineOwners(owned, owned)

    trunk = both(dict.fromkeys(range(4), t))
    kid = both({0: t, 1: t, 2: k, 3: k})
    # A rebase cut at 2 restates round 1 electing the arm its layer named: it ran none of it.
    rebased = LineOwners({0: t, 1: t, 2: k, 3: k}, {0: t, 1: k, 2: k, 3: k})
    rows: list[tuple[list[int], int, int, LineOwners[str] | None, str, LineOwners[str]]] = [
        ([0, 1, 2, 3], 0, 0, None, t, trunk),
        # A rewind fork cut at 2 lifts what its parent ran below the cut.
        ([2, 3], 2, 2, trunk, k, kid),
        # A fork of a fork lifts through: round 2 stays the kid's, 0 and 1 the trunk's.
        ([3, 4], 3, 3, kid, g, both({0: t, 1: t, 2: k, 3: g, 4: g})),
        # A steer lifts no round: it runs its own line from its origin.
        ([0, 1], 0, 0, trunk, k, both({0: k, 1: k})),
        # A round re-run in place below the cut is the fork's own.
        ([1, 2], 1, 2, trunk, k, both({0: t, 1: k, 2: k})),
        # A fork that has run nothing yet stands on its parent's prefix.
        ([], 2, 2, trunk, k, both({0: t, 1: t})),
        # A re-elected round names its parent's candidates, and its election lifts through a fork.
        ([1, 2, 3], 2, 2, trunk, k, rebased),
        ([3], 3, 3, rebased, g, LineOwners({0: t, 1: t, 2: k, 3: g}, {0: t, 1: k, 2: k, 3: g})),
    ]
    for stated, entered, cut, below, me, owned in rows:
        assert line_owners(stated, entered, cut, below, me) == owned, (
            f"{me} stating {stated} from {entered} cut at {cut} owns rounds off the wrong read"
        )


def test_a_candidates_line_runs_its_hang_then_each_crown_up_to_the_first_after_it() -> None:
    def steps(*pairs: tuple[int, list[str]]) -> list[MainLineStep]:
        return [MainLineStep(round=r, candidates=c) for r, c in pairs]

    hung = steps((0, ["o"]), (1, ["a"]))
    rows: list[tuple[int, dict[int, str | None], list[MainLineStep], list[MainLineStep]]] = [
        (0, {0: "o", 1: "a"}, [], steps((0, ["x"]))),
        (2, {0: "o", 1: "a", 2: "b", 3: "c"}, [], steps((0, ["o"]), (1, ["a"]), (2, ["x"]))),
        # An election that crowned none is a step with none; one past it does not end the line.
        (1, {0: "o", 1: "a", 2: None, 3: "c"}, [], steps((0, ["o"]), (1, ["x"]), (2, []))),
        # A round no election closed is no step.
        (3, {0: "o", 2: "b"}, [], steps((0, ["o"]), (2, ["b"]), (3, ["x"]))),
        # A cycle hung from a candidate continues that candidate's line.
        (3, {2: "k"}, hung, [*hung, *steps((2, ["k"]), (3, ["x"]))]),
    ]
    for rnd, crowns, through, expected in rows:
        assert main_line(rnd, "x", crowns, through) == expected, (
            f"round {rnd}'s candidate under {crowns} reads the wrong line"
        )
    line = steps((0, ["o"]), (1, ["a"]), (2, ["x"]))
    assert line_through(line, "a") == line[:2], "a hung line runs past its candidate"


def test_a_supersede_retires_exactly_what_is_off_its_line_within_its_reach() -> None:
    def cycle(cycle_id: str, parent: str | None = None, by: str | None = None, taken: str = "") -> CycleIndex:
        trigger = ForkTrigger.OPERATOR_STEERED if cycle_id == "steer" else ForkTrigger.OPTIMIZER_REBASE
        return CycleIndex(
            cycle_id=cycle_id,
            created_at=cycle_id,
            updated_at="",
            superseded_by=by,
            taken_forks=taken.split(),
            parent=parent and f"../{parent}",
            fork=ForkSpec(trigger=trigger, reason="", issued_by=SYSTEM_PRINCIPAL) if parent else None,
        )

    # Each cycle as its index reads: its parent, the fork holding its line, every fork that took it.
    kids, steer = cycle("kid1", "a"), cycle("steer", "a")
    lines: list[tuple[list[CycleIndex], str, tuple[list[str], list[str], list[str]]]] = [
        (
            [cycle("a", by="kid1", taken="kid1"), cycle("kid1", "a", "z", "z"), cycle("z", "kid1")],
            "a",
            ([], ["kid1", "z"], ["kid1", "z"]),
        ),
        ([cycle("a", by="kid2", taken="kid1 kid2"), kids, cycle("kid2", "a")], "a", ([], ["kid2"], ["kid2", "kid1"])),
        (
            [cycle("a", by="kid1", taken="kid1"), cycle("kid1", "a", "z", "z"), cycle("z", "kid1")],
            "z",
            (["a", "kid1"], [], []),
        ),
        # A launch took the line back: the fork that took it stands named, and the line runs through none.
        ([cycle("a", taken="kid1"), kids], "kid1", ([], [], [])),
        ([cycle("a", taken="kid1"), kids], "a", ([], [], [])),
        # A steer is an offshoot: it leaves no parent behind.
        ([cycle("a", by="steer"), steer], "steer", ([], [], [])),
    ]
    for cycles, of, (behind, ahead, through) in lines:
        walk = supersede_walk(of, {c.cycle_id: c for c in cycles}.get)
        assert (walk.behind, walk.ahead, walk.through) == (behind, ahead, through), (
            f"the supersede line of {of} misses or misorders a link"
        )
        assert walk.live == ([of, *ahead])[-1], "the line is held by another cycle than its last link"
    rows: list[tuple[int, list[Reach[str]], str | None]] = [
        (2, [], None),
        (2, [Reach("k", 2, 3, False)], "k"),
        (1, [Reach("k", 2, 3, True)], None),
        # A fork that died before the round retires nothing there.
        (3, [Reach("k", 2, 2, False)], None),
        (3, [Reach("g", 3, 4, False), Reach("k", 2, 4, False)], "k"),
        # Tied rival cuts: the first on the line, the nearest link and then the newest.
        (2, [Reach("k2", 2, 3, False), Reach("k", 2, 3, False)], "k2"),
        # A supersede of a supersede: the grand holds what the kid lifted, the kid retires it.
        (3, [Reach("k", 2, 4, False), Reach("g", 3, 4, True)], "k"),
    ]
    for rnd, reaches, by in rows:
        assert retired_by(rnd, reaches) == by, f"round {rnd} under {reaches} retired by the wrong fork"


def test_a_child_descends_from_its_parents_newest_measurement_never_a_copy_that_measured_none() -> None:
    def walked(of: str, rnd: int, *, invalid: bool = False, on: bool = True, own: bool = True) -> Walked[str]:
        return Walked(of, of.split("@")[0], rnd, invalid, on, own)

    rows: list[tuple[list[Walked[str]], dict[str, str]]] = [
        # Round 1 re-proposed the origin verbatim, refused before a cell.
        ([walked("o@0", 0), walked("o@1", 1, invalid=True)], {"o": "o@0"}),
        ([walked("o@0", 0), walked("o@1", 1)], {"o": "o@1"}),
        # The reader's own round and later measure nothing earlier.
        ([walked("o@2", 2), walked("o@3", 3)], {}),
        # On the reader's line over a later round off it; its own cycle over another at a tie.
        ([walked("o@0", 0), walked("o@1", 1, on=False)], {"o": "o@0"}),
        ([walked("o@1", 1), walked("o@1'", 1, own=False)], {"o": "o@1"}),
    ]
    for measured, newest in rows:
        assert measured_before([2], measured) == {2: newest}, f"{measured} descends from the wrong walk"


def test_a_candidate_that_ended_short_serves_how_it_ended() -> None:
    # A refused arm read "proposed and measured", and the tree titled it "eliminated".
    for end in [None, *ARM_END_INFO]:
        lines = candidate_lines(CandidateStanding.PROPOSED, end)
        ended = [(s.label, s.tone, s.detail) for s in lines if s.key == "end"]
        info = None if end is None else ARM_END_INFO[end]
        assert ended == ([] if info is None else [info]), f"{end}: {ended}"
        assert all("measured" not in s.label for s in lines), f"{end}: {lines}"
