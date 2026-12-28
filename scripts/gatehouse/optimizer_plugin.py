"""The `optimizer-plugin` check: the example installed as its own distribution, run offline."""

import shutil
import sys
import sysconfig
import tempfile
from pathlib import Path

from processes import REPO, Outcome, run

from gatehouse.kit import EXAMPLE_PLUGIN_DIR
from gatehouse.selection import Selection

# The journeys that judge the legs a check hands them (`--legs`, `tests/journeys/conftest.py`).
_JUDGES = "tests/journeys/test_served_leg.py"


def optimizer_plugin(_: Selection) -> Outcome:
    """The example installed as a distribution of its own, into a scratch venv layered on this
    one, then run offline and judged by the journeys it is handed to: the plug point holds
    only if its straight run serves what it filed (`served_leg.py::INVARIANTS`)."""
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
        legs = Path(scratch) / "legs"
        argv = [str(python), "scripts/offline_run.py", "--optimizer", "example", "--straight", f"--into={legs}"]
        code, out = run(argv, REPO, PROMPTPOTTER_HOME=str(home))
        if code:
            return code, out
        # Judged as every built-in's leg is, by the venv that can load what its ledger names.
        judge = [str(python), "-m", "pytest", _JUDGES, f"--legs={legs}"]
        code, judged = run(judge, REPO, PROMPTPOTTER_HOME=str(home))
        if code:
            return code, f"{judged}\n{out}"
    return 0, out
