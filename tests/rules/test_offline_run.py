"""Rules of the offline run: what a member's behaviour key reads, what moves a derived file, an id cut from a
held key (`scripts/offline_run.py::cut_from_keys`), where the trace's canon places a short id
(`scripts/offline_run.py::Canon`), and its place in the gate: the interpreter a `--web` run builds it under
(`scripts/gatehouse/graph.py::query`), the files its build writes (`scripts/last_green.py::LEG_OUTPUTS`), and
the entries a journey is handed by path (`tests/journeys/conftest.py::legs_over`)."""

import ast
import dataclasses
from typing import Any

import offline_run
import pytest
from gatehouse.graph import NAMED, _with_builders
from gatehouse.offline_legs import derived_moved, trace_moved
from journeys.conftest import legs_over
from last_green import LEG_OUTPUTS, STRAIGHT
from offline_run import SEEDED, BehaviourTrace, Canon, _prose, _unvouched, cut_from_keys, draws_material, straight_draws
from processes import REPO

from promptpotter.application.optimizer_contract import BEHAVIOUR_KEYS_FILE


def test_a_members_import_keys_the_names_it_binds_never_its_module_path() -> None:
    # A key that moved on a module rename would void every built-in's banked origins.
    def key(source: str, ran: set[int]) -> list[str]:
        return _unvouched(ast.parse(source).body, ran, "", inside=False)

    base = "from a.b import x as y, z\nimport p.q\nimport r.s as t\ndef f():\n    from m import n\n"
    for edits, ran, same in [
        ({"a.b": "c.d", "p.q": "p.w", "r.s": "u.v", " m ": " k "}, set(), True),  # paths re-pointed
        ({"a.b": ".b", "p.q": "p"}, set(), True),  # level and the dotted tail
        ({"from a.b": "import p.q\nfrom z", "\nimport p.q\n": "\n"}, set(), True),  # re-sorted
        ({", z\n": "\nfrom a.c import z\n"}, set(), True),  # one import split in two
        ({"x as y": "x"}, set(), False),  # a bound name
        ({"import n": "import o"}, set(), False),  # in a body the run never reached
        ({"import n": "import o"}, {5}, True),  # in a body the run reached: its trace keys it
    ]:
        source = base
        for old, new in edits.items():
            source = source.replace(old, new)
        assert (key(source, ran) == key(base, ran)) is same, source


def test_a_members_key_reads_every_straight_draw_of_it() -> None:
    # Keyed on its first draw alone, CAPO's settled race (its second seed's) moved under an unmoved
    # key, so no banked origin was voided by the move.
    def draw(decisions: dict[str, Any]) -> BehaviourTrace:
        return BehaviourTrace(world="w", decisions=decisions, requests={"l1_generate-0": "sent"}, cycle="c")

    first, settled, moved = draw({"round": 1}), draw({"settled": 4}), draw({"settled": 3})
    # One draw hashes as before a second was read: no other member's key moves.
    assert draws_material([first], {}) == [first.decisions, first.requests, {}]
    assert draws_material([first, settled], {}) != draws_material([first, moved], {})
    assert [straight_draws(name) for name in ("capo", "potter")] == [("", SEEDED), ("",)]


def test_a_derived_file_moves_on_what_it_says_never_on_a_clock() -> None:
    # A served shape moved unseen would land as "unmoved"; one moved by a clock would never prove.
    canon = Canon({}, {})
    wall = "elapsed 1.2 min · measure 0.4 min · bench 3 s  lat=0.389 fit=0.500"
    rule = "├─ ROUND 1 SUMMARY — 6s ──────────┤"
    for base, line, same in [
        (wall, "elapsed 1.1 min · measure 0.5 min · bench 2 s  lat=0.453 fit=0.500", True),
        (wall, "elapsed 1.2 min · bench 3 s · measure 0.4 min  fit=0.500 lat=0.389", True),
        (wall, "elapsed 1.2 min · measure 0.4 min · bench 3 s  lat=0.389 fit=0.600", False),
        (rule, "├─ ROUND 1 SUMMARY — 1m 3s ───────┤", True),  # a rule pads a duration to its width
        (rule, "├─ ROUND 2 SUMMARY — 6s ──────────┤", False),
    ]:
        assert (_prose(line, canon) == _prose(base, canon)) is same, line

    then = {"<cycle>": {"index.json": "a", "dashboard.json": "b"}}
    for now, moved in [
        ({"<cycle>": {"index.json": "a", "dashboard.json": "b"}}, []),
        ({"<cycle>": {"index.json": "a", "dashboard.json": "c"}}, ["dashboard.json"]),
        ({"<cycle>": {"index.json": "a"}}, ["dashboard.json"]),
        ({**then, "<cycle>/R1": {"index.json": "a"}}, ["<cycle>/R1"]),
    ]:
        assert derived_moved(now, then) == moved, now

    def trace(cycle: str) -> dict[str, Any]:
        return dataclasses.asdict(BehaviourTrace(world="w", decisions={}, requests={}, cycle=cycle))

    assert trace_moved(trace("a"), trace("b")) == [], "the cycle a trace ran moved the decisions' verdict"


def test_a_key_hashing_an_id_cut_from_a_held_key_is_refused_as_no_fixpoint() -> None:
    # Hashed raw, an id cut from the key file re-keys every run under the key it wrote (b118 → 816e).
    held = "16cd91d85d2b8b50"
    canon = Canon({}, {})
    for hashed, cut in [
        ({"note": f"instrument {held[:12]} read"}, [held[:12]]),  # a planted cut
        ([[f"cell {held}{'0' * 16}"]], [f"{held}{'0' * 16}"]),  # the whole key, embedded
        ({"note": f"a {held[:5]} prefix"}, []),  # under an id's width
        ({"id": "e9e3ca1d", "n": 16}, []),  # an id no key cut
        # Any dataset's campaign id is placed, a fourth benchmark's as the first's.
        ({"run": canon(f"inner run newbench.x__{held[:12]}: stopped")}, []),
    ]:
        assert cut_from_keys(hashed, [held]) == cut, hashed


# The trace's canon places a short id by the id the run minted, never by its shape.
def test_the_canon_refuses_an_id_the_run_did_not_mint() -> None:
    canon = offline_run.Canon({"0a1b2c3d" + "0" * 24: "R1#0"}, {})
    for line, placed in (
        ("parent 0a1b2c3d", "parent R1#0"),
        ("Variant capo_init.164716606.0.1:", "Variant capo_init.164716606.0.1:"),
        ("parent 0a1b2cff", None),
    ):
        if placed is None:
            with pytest.raises(SystemExit, match="0a1b2cff"):
                canon.s(line)
        else:
            assert canon.s(line) == placed


def test_a_web_gate_pulls_in_a_check_that_runs_in_the_pinned_venv() -> None:
    # A `--web` gate asks no `py` check, yet playwright reads the walk world `offline-run` builds:
    # with no pinned check among what it pulls in, the run re-execs nowhere and builds on any interpreter.
    assert any(check.pinned for check in _with_builders([NAMED["playwright"]]))


def test_the_legs_build_writes_only_the_files_no_leg_is_keyed_on() -> None:
    # A file the build writes outside `LEG_OUTPUTS` is a source of the legs that wrote it: each build
    # would move its own key and build again.
    wrote = (BEHAVIOUR_KEYS_FILE, BEHAVIOUR_KEYS_FILE.parent / offline_run.ESTIMATOR_CORPUS)
    assert {path.relative_to(REPO).as_posix() for path in wrote} == set(LEG_OUTPUTS)


def test_a_journey_handed_its_entries_judges_those_alone() -> None:
    # A check judging the one entry it built would else be judged on, or fail for, the default plan's.
    for handed, names in ((["x=/a/home"], ["x"]), (["x=/a/home", "y=/b/home"], ["x", "y"])):
        legs = legs_over(handed)
        assert (list(legs.homes), legs.names(STRAIGHT)) == ([STRAIGHT], names), handed
