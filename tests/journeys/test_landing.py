"""What every leg wrote, as a landing plans it."""

import json
import subprocess
import sys

from processes import REPO, long_path

from journeys.conftest import Legs

# A landing's own process, which imports only the landing: a state kind only an optimizer's import
# registers is refused here, as the box's landing refuses it.
_PLANNED = """
import json, sys
sys.path.insert(0, sys.argv[1])
from dataclasses import replace
from pathlib import Path
from promptpotter.application.maintenance.landing import plan_landing
from promptpotter.infrastructure.store.root import Root
for root in sys.argv[2:]:
    landing = plan_landing(replace(Root.from_env(), home=Path(root)), reset=False)
    refused = [f"{u.path}: {u.why}" for u in (*landing.unloadable, *landing.caches, *landing.torn)]
    refused += [one.said for one in landing.rows]
    if landing.unknown or refused:
        print(json.dumps([root, list(map(str, landing.unknown)), refused]))
"""


def test_a_landing_plans_every_file_each_leg_wrote_and_drops_none(legs: Legs) -> None:
    """Every file named by a row, loading as it shapes, nothing for the landing to drop: every data
    root a leg ran in, planned in one process of the landing's own, its import paid once (~12 s once)."""
    roots = [long_path(root) for root in legs.roots()]
    planned = subprocess.run([sys.executable, "-c", _PLANNED, str(REPO), *roots], capture_output=True, text=True)
    assert not planned.returncode, f"the landing's own process failed: {planned.stderr.strip()}"
    refused = [json.loads(line) for line in planned.stdout.splitlines()]
    assert not refused, "\n".join(
        f"a landing refuses {root}: it wrote what no data-root row names {unknown}, or what its row's reader refuses {said}"
        for root, unknown, said in refused
    )
