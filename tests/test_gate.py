"""What the gate refuses: a push to main without CI's word on the pushed tip (`scripts/gate.py::_prove_tips`),
and an offline leg serving a number its records do not file (`scripts/offline_run.py::INVARIANTS`)."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
from collections.abc import Callable, Sequence
from pathlib import Path

import gate
import offline_run
import pytest
from offline_world import NOT_A_KEY, PROVIDER_KEYS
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
