"""The `playwright` check: the browser tiers against the walk world, each red spec named."""

import json
import os
import sys
from pathlib import Path

from processes import Outcome, run

from gatehouse.kit import WEBAPP, node
from gatehouse.offline_legs import walk_world_of
from gatehouse.selection import Selection

# The read-only walk's workers: half the box's cores, as Playwright's own default, at most four,
# as every worker asks the one walk server. Measured to two (147 s -> 120 s on 4-core Linux).
PLAYWRIGHT_WIDTH = max(1, min(4, (os.cpu_count() or 2) // 2))
# The check's peak at that width: one measured line per platform, through its peaks at one worker and
# at four, never one platform's base on another's slope. Windows meters its job's commit charge (the
# desk, 16 cores: 1,344 MB at one worker, 2,076-2,103 at four over 4 runs, g4 and the verdict, 12-10);
# off Windows the scheduler reads the tree's resident set (`processes.py::held_mb`), measured on
# 4-core Linux at 1,785-1,790 / 2,375-2,386 / 3,819-3,820 MB at widths 1 / 2 / 4 (g5, 12-10).
_ONE_WORKER_MB, _WORKER_MB = (1344, 253) if sys.platform == "win32" else (1790, 677)
PLAYWRIGHT_PEAK_MB = _ONE_WORKER_MB + (PLAYWRIGHT_WIDTH - 1) * _WORKER_MB


def playwright(_: Selection) -> Outcome:
    # Through the walk's one door (`e2e/start.mjs`), which starts the servers and waits out their
    # health; `walk` serves a copy of the walk world in the worktree's own home. `spend` costs real money.
    projects = ("cold", "walk", "touch", "touch-writes")
    tiers = node("node", "e2e/start.mjs", *(f"--project={p}" for p in projects), f"--workers={PLAYWRIGHT_WIDTH}")
    rc, out = run(tiers, WEBAPP, PP_E2E_WALK_WORLD=str(walk_world_of()))
    red = _red_specs(WEBAPP / "test-results" / "durations.json") if rc else []
    named = "".join(f"\n  node e2e/start.mjs {spec}" for spec in red)
    return rc, f"{out}\nred, each rerun alone from webapp/ by:{named}" if red else out


def _red_specs(report: Path) -> list[str]:
    """Each spec its run left red, as the command that reruns it alone, off the JSON report every
    run writes (`playwright.config.ts`): the summary names it, never only a count."""
    if not report.is_file():
        return []
    red, suites = [], json.loads(report.read_text(encoding="utf-8"))["suites"]
    while suites:
        suite = suites.pop()
        suites.extend(suite.get("suites", ()))
        red += [
            f"e2e/{spec['file']}:{spec['line']} --project={test['projectName']}"
            for spec in suite.get("specs", ())
            for test in spec["tests"]
            if test["status"] == "unexpected"
        ]
    return sorted(red)
