"""What the gate refuses: a push to main without CI's word on the pushed tip (`scripts/gatehouse/doors.py::prove_tips`),
and an offline leg serving a number its records do not file (`tests/journeys/served_leg.py::INVARIANTS`); and
what the surface ledger's kept facts count (`scripts/complexity_ledger.py::Facts`); and which tests `--changed`
selects for a moved helper (`scripts/gatehouse/python_tools.py::moved_tests`); which walls it files
(`scripts/gatehouse/graph.py::file_walls`); where a peak past its cap is red (`scripts/gatehouse/graph.py::over_cap`); and where CI restates the
gate (`scripts/gatehouse/declared_extras.py::ci_restated`)."""

import asyncio
import shutil
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import complexity_ledger
import pytest
import yaml
from gate_upkeep import Walls
from gatehouse import declared_extras, doors
from gatehouse.graph import NAMED, Result, file_walls, over_cap, owed_readings
from gatehouse.kit import PLATFORM_JOBS
from gatehouse.python_tools import moved_tests
from journeys.served_leg import ServedLeg, counted_as_drawn
from processes import REPO, run
from world import Shared

from promptpotter.domain.arm_reading import ArmSamples
from promptpotter.domain.arms import ArmState
from promptpotter.domain.cell_fold import ScoreSummary

_URL = "https://github.com/PromptPotter/prompt-potter-optimizer/actions/runs/1"


_TIP = "a" * 40


_REFS = f"refs/heads/main {_TIP} refs/heads/main {'b' * 40}\n"


# 1. A push to main passes on CI's success on that very tip, and on nothing else.
def test_a_push_to_main_passes_on_ci_success_alone(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    listed: list[list[str]] = []

    def answers(said: tuple[int, str] | None) -> Callable[..., tuple[int, str]]:
        def gh(argv: Sequence[str], *_: object, **__: object) -> tuple[int, str]:
            listed.append(list(argv))
            if said is None:
                raise FileNotFoundError(argv[0])
            return said

        return gh

    for said, passes in (
        ((0, f"completed success {_URL}"), True),
        ((0, f"completed failure {_URL}"), False),
        ((0, f"completed cancelled {_URL}"), False),
        ((0, f"in_progress  {_URL}"), False),
        ((0, f"queued  {_URL}"), False),
        ((0, ""), False),
        ((1, "error connecting to api.github.com"), False),
        (None, False),
    ):
        monkeypatch.setattr(doors, "run", answers(said))
        assert doors.prove_tips(_REFS) == (0 if passes else 1), said
        refusal = capsys.readouterr().out
        assert (refusal == "") is passes, said
        if not passes:
            assert _TIP in refusal and "gh pr checks" in refusal, said
        if said and _URL in said[1] and not passes:
            assert _URL in refusal, said
    # The tip is what CI is asked about, never the main it lands on.
    assert {argv[argv.index("--commit") + 1] for argv in listed} == {_TIP}


# 2. A leg whose stores serve a number its records do not file fails its journey fact.
def test_a_leg_serving_otherwise_than_filed_fails(ran_24: Shared, monkeypatch: pytest.MonkeyPatch) -> None:
    def said() -> list[str]:
        with ran_24.reading() as stores:
            return list(counted_as_drawn(asyncio.run(ServedLeg.read(stores))))

    assert said() == []
    own = ArmSamples.of

    def of_another(arm: ArmState, fold: ScoreSummary | None, caught: int) -> ArmSamples:
        return own(arm, fold, caught).model_copy(update={"own": 99})

    monkeypatch.setattr(ArmSamples, "of", of_another)
    assert said()


# 4. The surface ledger's kept facts count as a fresh read does: a miscount moves a row with every
# check green. On a copy of `shared/` and the contract, so a fresh read stays cheap.
def test_the_ledgers_kept_facts_count_as_a_fresh_read(tmp_path: Path) -> None:
    tree, shared = tmp_path / "tree", "promptpotter/shared/"
    for rel in (
        "promptpotter/__init__.py",
        complexity_ledger.CONTRACT,
        *(shared + p.name for p in (REPO / shared).glob("*.py")),
    ):
        (tree / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / rel, tree / rel)

    def counted(store: str) -> dict[str, int]:
        files = complexity_ledger.Facts(tree, tmp_path / store / "files.json")
        ledger = complexity_ledger.compute_ledger(files)
        files.keep()
        return ledger

    ledger = counted("kept")
    clock = f"{shared}clock.py"
    for edit, moved in (
        ("# a line added\n", {"package_lines": 1}),
        # `Principal` is `shared/identity.py`'s.
        ("class Principal:\n    pass\n", {"package_lines": 2, "class_names_twice": 1}),
    ):
        with (tree / clock).open("a", encoding="utf-8") as text:
            text.write(edit)
        before, ledger = ledger, counted("kept")
        assert ledger == counted(f"fresh-{len(edit)}")
        assert {k: n - before[k] for k, n in ledger.items() if n != before[k]} == moved
    # The same content under `domain/` is a domain module: a fact is kept per path, not content alone.
    (tree / "promptpotter/domain").mkdir()
    shutil.copyfile(tree / shared / "hashing.py", tree / "promptpotter/domain/hashing.py")
    before, ledger = ledger, counted("kept")
    assert ledger == counted("fresh-copy")
    assert ledger["domain_any_maps"] > before["domain_any_maps"]


# 5. A helper a conftest builds its fixtures from reaches every test under that conftest, though no
# test imports a conftest: a skip there leaves a red fact unrun.
def test_a_moved_helper_selects_every_test_its_conftest_reaches() -> None:
    for helper, conftest in (
        ("tests/factories.py", "tests/conftest.py"),
        ("tests/edges/security_world.py", "tests/edges/conftest.py"),
        ("tests/rules/spend_values.py", "tests/edges/conftest.py"),
    ):
        reach = moved_tests([conftest])
        assert reach and set(reach) <= set(moved_tests([helper]) or ()), helper


# 6. The schedule ranks the cold critical path by the walls filed: a red run's or a store hit's few
# seconds would rank a cold build as short.
def test_a_red_run_and_a_store_hit_file_no_wall(tmp_path: Path) -> None:
    path = tmp_path / "walls.json"
    red, hit = Result(NAMED["pytest"], 1, "", 0.4, None), Result(NAMED["offline-run"], 0, "", 2.0, None)
    file_walls([red, hit], Walls(path, {}))
    assert Walls.read(path).secs == {}
    file_walls([Result(NAMED["pytest"], 0, "", 120.0, None)], Walls(path, {}))
    assert Walls.read(path).secs == {"pytest": 120.0}


# 7. A cap read on one platform's meter is no verdict on another's: a Linux resident set read as a
# Windows commit charge reds a green check, and the reading owed goes unnamed.
def test_a_cap_is_a_verdict_only_on_the_platform_it_was_read_on() -> None:
    for check in (NAMED["journeys"], NAMED["pytest"]):
        assert over_cap(check, check.mb + 1) == (sys.platform in check.read_on), check.name
        owed = owed_readings([(check, check.mb + 1)])
        assert bool(owed) == (sys.platform not in check.read_on), owed


# 8. CI runs the Windows jobs its matrix names: a job added to the gate's alone never runs there.
def test_a_platform_job_ci_does_not_run_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    ci = yaml.safe_load((REPO / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
    assert declared_extras.ci_restated(ci) == []
    monkeypatch.setattr(declared_extras, "PLATFORM_JOBS", (*PLATFORM_JOBS, "e2e"))
    assert declared_extras.ci_restated(ci)


# 9. A red check's output is its child's, read whole: a stderr filed after the stdout it explains
# reads the cause after its effect.
def test_a_child_says_its_lines_in_the_order_it_said_them() -> None:
    said = "import sys\nfor s, w in ((sys.stdout, 'out1'), (sys.stderr, 'err'), (sys.stdout, 'out2')):\n"
    said += "    print(w, file=s, flush=True)\nsys.exit(1)"
    assert run([sys.executable, "-c", said], REPO) == (1, "out1\nerr\nout2")
