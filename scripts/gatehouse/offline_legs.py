"""The run that builds the offline legs (`scripts/offline_run.py`). `tests/journeys/` judges them (the `journeys`
check)."""

import sys

from processes import REPO, Outcome, run

from gatehouse.selection import Selection


def offline_run(sel: Selection) -> Outcome:
    """Every leg; the Windows legs alone in CI's job of them."""
    return run([sys.executable, "scripts/offline_run.py", *["--windows"] * sel.windows], REPO)
