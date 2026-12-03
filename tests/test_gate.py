"""What the gate refuses: a push to main without CI's word on the pushed tip (`scripts/gate.py::_prove_tips`),
and an offline leg serving a number its records do not file (`scripts/offline_run.py::INVARIANTS`); and
what the surface ledger's kept facts count (`scripts/complexity_ledger.py::_Facts`)."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import shutil
from collections.abc import Callable, Sequence
from pathlib import Path

import complexity_ledger
import gate
import offline_run
import pytest
from offline_world import NOT_A_KEY, PROVIDER_KEYS
from processes import REPO
from world import Shared, World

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
        monkeypatch.setattr(gate, "run", answers(said))
        assert gate._prove_tips(_REFS) == (0 if passes else 1), said
        refusal = capsys.readouterr().out
        assert (refusal == "") is passes, said
        if not passes:
            assert _TIP in refusal and "gh pr checks" in refusal, said
        if said and _URL in said[1] and not passes:
            assert _URL in refusal, said
    # The tip is what CI is asked about, never the main it lands on.
    assert {argv[argv.index("--commit") + 1] for argv in listed} == {_TIP}


# 2. An offline leg that serves a number its records do not file fails its check.
def test_a_leg_serving_otherwise_than_filed_fails(
    world: World, ran_24: Shared, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    world.adopt(ran_24)
    for key in PROVIDER_KEYS:
        monkeypatch.setenv(key, NOT_A_KEY)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(offline_run, "run_rebasing", lambda *_, **__: asyncio.sleep(0))
    monkeypatch.setattr(offline_run, "traced", contextlib.nullcontext)
    leg = argparse.Namespace(child="potter", terminal=None, rebase=True, rounds=0, rows=40)
    offline_run.run_child_leg(leg)

    own = ArmSamples.of

    def of_another(arm: ArmState, fold: ScoreSummary | None, caught: int) -> ArmSamples:
        return own(arm, fold, caught).model_copy(update={"own": 99})

    monkeypatch.setattr(ArmSamples, "of", of_another)
    with pytest.raises(SystemExit, match=offline_run.counted_as_drawn.__name__):
        offline_run.run_child_leg(leg)


# 3. A red playwright run names each spec it left red, as the command that reruns it alone.
def test_a_red_playwright_run_names_each_red_spec(tmp_path: Path) -> None:
    def suite(file: str, line: int, *tests: tuple[str, str]) -> dict[str, object]:
        ran = [{"projectName": project, "status": status} for project, status in tests]
        return {"specs": [{"file": file, "line": line, "tests": ran}]}

    nested = {"specs": [], "suites": [suite("walk/a.spec.ts", 49, ("touch", "unexpected"))]}
    report = tmp_path / "durations.json"
    for suites, red in (
        ([], []),
        ([suite("walk/a.spec.ts", 3, ("walk", "expected"), ("touch", "skipped"))], []),
        (
            [nested, suite("cold/b.spec.ts", 9, ("cold", "expected"))],
            ["e2e/walk/a.spec.ts:49 --project=touch"],
        ),
    ):
        report.write_text(json.dumps({"suites": suites}), encoding="utf-8")
        assert gate._red_specs(report) == red, suites
    assert gate._red_specs(tmp_path / "absent.json") == []


# 4. The trace's canon places a short id by the id the run minted, never by its shape.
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


# 5. The surface ledger reads again only the file that changed, and its kept facts count as a fresh
# read does. On a copy of `shared/` and the contract, so a fresh read stays cheap.
def test_the_ledger_rereads_only_a_changed_file_and_counts_as_a_fresh_read(tmp_path: Path) -> None:
    tree, shared = tmp_path / "tree", "promptpotter/shared/"
    for rel in (
        "promptpotter/__init__.py",
        complexity_ledger._CONTRACT,
        *(shared + p.name for p in (REPO / shared).glob("*.py")),
    ):
        (tree / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / rel, tree / rel)

    def counted(store: str) -> tuple[dict[str, int], set[str]]:
        files = complexity_ledger._Facts(tree, tmp_path / store / "files.json")
        ledger = complexity_ledger.compute_ledger(files)
        files.keep()
        return ledger, files.read

    ledger, _ = counted("kept")
    assert counted("kept") == (ledger, set())
    clock = f"{shared}clock.py"
    for edit, moved in (
        ("# a line added\n", {"package_lines": 1}),
        # `Principal` is `shared/identity.py`'s.
        ("class Principal:\n    pass\n", {"package_lines": 2, "class_names_twice": 1}),
    ):
        with (tree / clock).open("a", encoding="utf-8") as text:
            text.write(edit)
        before, (ledger, read) = ledger, counted("kept")
        assert read == {clock}
        assert ledger == counted(f"fresh-{len(edit)}")[0]
        assert {k: n - before[k] for k, n in ledger.items() if n != before[k]} == moved
    # The same content under `domain/` is a domain module: a fact is kept per path, not content alone.
    (tree / "promptpotter/domain").mkdir()
    shutil.copyfile(tree / shared / "hashing.py", tree / "promptpotter/domain/hashing.py")
    before, (ledger, read) = ledger, counted("kept")
    assert "promptpotter/domain/hashing.py" in read and ledger == counted("fresh-copy")[0]
    assert ledger["domain_any_maps"] > before["domain_any_maps"]
