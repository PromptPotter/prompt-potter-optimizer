"""The `optimizer-plugin` check: the example installed as its own distribution, run offline."""

import shutil
import sys
import sysconfig
import tempfile
from pathlib import Path

from processes import REPO, Outcome, run

from gatehouse.kit import EXAMPLE_PLUGIN_DIR
from gatehouse.offline_legs import stored
from gatehouse.selection import Selection

# What the plug point must stamp on an arm the example's proposing node made.
_PLUGIN_SOURCE = "example:propose"


# Each proposed arm's source, over every round the run closed, read off its ledger; it enters
# as every process that reads a ledger does.
_PLUGIN_SOURCES_PROBE = """
from promptpotter.application.maintenance.landing import land_at_entry
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.identity import default_identity
campaigns = build_stores(default_identity(), root=land_at_entry(every_treatment=False)).campaigns
for campaign_id in campaigns.list_campaign_ids():
    hop = campaigns.load_campaign(campaign_id).root_hop
    for stood in campaigns.standing_rounds(hop, moment=None).rounds.values():
        for arm in stood.proposed.values():
            print(arm.individual.lineage.source)
"""


def optimizer_plugin(_: Selection) -> Outcome:
    """The example installed as a distribution of its own, into a scratch venv layered on this
    one, then run offline: the plug point holds only if its arms carry the example's source."""
    uv = shutil.which("uv")
    if not uv:
        return 1, "`uv` is not on PATH, so the example plugin cannot be installed"
    with tempfile.TemporaryDirectory(prefix="pp-plugin-") as scratch:
        venv = Path(scratch) / "venv"
        code, out = run([sys.executable, "-m", "venv", "--without-pip", str(venv)], REPO)
        if code:
            return code, out
        where = {"base": str(venv), "platbase": str(venv)}
        site = Path(sysconfig.get_path("purelib", "venv", where))
        layered = f"import site; site.addsitedir({sysconfig.get_path('purelib')!r})\n"
        (site / "_layered.pth").write_text(layered, encoding="utf-8")
        python = Path(sysconfig.get_path("scripts", "venv", where)) / Path(sys.executable).name
        # A copy: setuptools builds inside the directory it installs from.
        plugin = shutil.copytree(REPO / EXAMPLE_PLUGIN_DIR, Path(scratch) / "plugin")
        install = [uv, "pip", "install", "--python", str(python), "--no-deps", str(plugin)]
        code, out = run(install, REPO)
        if code:
            return code, out
        # Its manifest a folder in the install's home, as an operator lays it.
        home = Path(scratch) / "home"
        shutil.copytree(REPO / EXAMPLE_PLUGIN_DIR / "example", home / "optimizers" / "example")
        # The example's straight leg, out of the leg store, keyed on this interpreter's installs too.
        argv = [str(python), "scripts/offline_run.py", "--optimizer", "example", "--straight"]
        code, out = run(argv, REPO, PROMPTPOTTER_HOME=str(home))
        if code:
            return code, out
        # An entry holds each optimizer's run under its own name, its data root inside; read off a
        # copy, as an entry lands it and the store's entry is every reader's.
        data = shutil.copytree(stored(out)["example"] / "example" / "data", Path(scratch) / "data")
        probe = [str(python), "-c", _PLUGIN_SOURCES_PROBE]
        code, read = run(probe, REPO, PROMPTPOTTER_HOME=str(data))
        if code:
            return code, read
        if _PLUGIN_SOURCE not in (sources := set(read.split())):
            return (1, f"no arm carries source {_PLUGIN_SOURCE!r}; arms carry {sorted(sources)}\n{out}")
    return 0, out
