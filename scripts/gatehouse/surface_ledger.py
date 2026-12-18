"""The `surface-ledger` check: `scripts/complexity_ledger.py --check`, and what it counts."""

import sys

from processes import REPO, Outcome, run

from gatehouse.kit import EXAMPLE_PLUGIN_DIR
from gatehouse.selection import Selection

# What `scripts/complexity_ledger.py` counts, and so what its row reruns on; the ledger archives
# these to count a base. The example plugin is a member: the ladder counts its edges.
SURFACE_LEDGER_READS = (
    "promptpotter/",
    "scripts/",
    "tests/",
    "docs/specs/",
    *(f"webapp/{root}/" for root in ("app", "components", "lib", "e2e")),
    f"{EXAMPLE_PLUGIN_DIR}/",
    "pyproject.toml",
)


def surface_ledger(_: Selection) -> Outcome:
    return run([sys.executable, "scripts/complexity_ledger.py", "--check"], REPO)
