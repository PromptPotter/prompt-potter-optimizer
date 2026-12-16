"""The Ctrl+C contract, run in a real CLI (`offline_run.py::interrupted`): `new` under one and two
SIGINTs, then `resume`, each verb's exit code and what it left filed beside the leg."""

import json

from offline_run import CLI_HOST, INTERRUPTED

from journeys.conftest import Legs
from promptpotter.domain.phases import RunPhase, StopOutcome


def test_new_under_sigint_pauses_released_and_resume_runs_it_to_its_end(legs: Legs) -> None:
    for interrupts, leg in INTERRUPTED.items():
        at = legs(CLI_HOST, leg)
        exits = {verb: int((at / f"{verb}.exit").read_text(encoding="utf-8")) for verb in ("new", "resume")}
        left = {verb: json.loads((at / f"{verb}.json").read_text(encoding="utf-8")) for verb in ("new", "resume")}
        stopped, ended = left["new"], left["resume"]
        assert exits["new"] == StopOutcome.PAUSED.exit_code, (
            f"`new` under {interrupts} SIGINT exited {exits['new']}, not as a pause does"
        )
        assert not stopped["held"], f"`new` exited 130 still holding its cycle or its slot ({stopped['state']})"
        if interrupts == 1:
            assert stopped["phase"] == RunPhase.PAUSED, f"one SIGINT left the cycle {stopped['phase']}, not paused"
        assert stopped["minted_config"], "the mint-campaign record carries no config"
        assert not exits["resume"], f"`resume` after {interrupts} SIGINT exited {exits['resume']}"
        assert ended["phase"] == RunPhase.TERMINAL and ended["started"] == 1, (
            f"`resume` left the cycle {ended['phase']} on {ended['started']} start-run"
        )
