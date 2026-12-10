"""Rules of the offline run: what a member's behaviour key reads, what moves a derived file, an id cut from a
held key (`scripts/offline_run.py::cut_from_keys`), and where the trace's canon places a short id
(`scripts/offline_run.py::Canon`)."""

import ast
import dataclasses
from typing import Any

import offline_run
import pytest
from gatehouse.offline_legs import derived_moved, trace_moved
from offline_run import BehaviourTrace, Canon, _prose, _unvouched, cut_from_keys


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
