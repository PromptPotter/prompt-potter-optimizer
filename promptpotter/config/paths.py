import os
import sys
import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Literal

PACKAGE_ROOT = Path(__file__).resolve().parent.parent

# Must match `pyproject.toml::[project].name`.
_PROJECT_NAME = "promptpotter"

_ENV_HOME = "PROMPTPOTTER_HOME"
_ENV_FILE = "PROMPTPOTTER_ENV_FILE"


@lru_cache(maxsize=1)
def source_checkout_root() -> Path | None:
    """The marker is verified by NAME: anyone may drop a `pyproject.toml` into `site-packages`."""
    candidate = PACKAGE_ROOT.parent
    pyproject = candidate / "pyproject.toml"
    if not pyproject.is_file():
        return None
    try:
        with pyproject.open("rb") as fh:
            name = tomllib.load(fh).get("project", {}).get("name")
    except OSError, tomllib.TOMLDecodeError:
        return None
    return candidate if name == _PROJECT_NAME else None


class NoUserDirectoryError(RuntimeError):
    """No variable names the OS's per-user directory and no home holds it: a unit names its own instead."""


def os_user_dir(purpose: Literal["data", "config"]) -> Path:
    """The OS's per-user directory for *purpose*, read off the environment: only `config/` asks, at
    a door (`home_from_env`, `settings.py::desk_key_file`), so no read past a door sees it move."""
    data = purpose == "data"
    try:
        if sys.platform == "win32":
            named = os.environ.get("LOCALAPPDATA" if data else "APPDATA")
            base = Path(named) if named else Path.home() / "AppData" / ("Local" if data else "Roaming")
            return base / "PromptPotter"
        elif sys.platform == "darwin":
            return Path.home() / "Library" / ("Application Support" if data else "Preferences") / "PromptPotter"
        else:
            named = os.environ.get("XDG_DATA_HOME" if data else "XDG_CONFIG_HOME")
            return (Path(named) if named else Path.home() / (".local/share" if data else ".config")) / "promptpotter"
    except RuntimeError as none:  # `Path.home` where no HOME is set and the user holds no home directory
        raise NoUserDirectoryError(
            f"no per-user {purpose} directory: {none} Set PROMPTPOTTER_HOME, BOX_KEY_FILE"
        ) from none


def long_form(p: str | Path) -> str:
    """Windows' long-path prefix bypasses `MAX_PATH=260`, which nested inner tree dirs exceed."""
    s = str(p)
    if sys.platform == "win32" and not s.startswith("\\\\.\\"):
        return "\\\\?\\" + short_form(s)  # The prefix turns off normalizing: `..` stays literal.
    return s


def short_form(p: str | Path) -> str:
    """What two paths are related in: a syscall takes `long_form`, but a path from off the root
    (an argument, a test's dir) carries no prefix, and Windows relates no two spellings."""
    return os.path.abspath(str(p).removeprefix("\\\\?\\"))


def home_from_env() -> Path:
    """The home `PROMPTPOTTER_HOME` names, else the checkout's, else the OS's: resolved and in its
    long form, so every path derived from it reads past `MAX_PATH`. Read by `store/root.py::Root.from_env`,
    the process's door, and `env_file_path`, read before any door, alone."""
    override, checkout = os.environ.get(_ENV_HOME), source_checkout_root()
    if override:
        root = Path(override).expanduser()
    elif checkout is not None:
        root = checkout / ".promptpotter"
    else:
        root = os_user_dir("data")
    return Path(long_form(root.resolve()))


_entered: Path | None = None


def enter_home(home: Path) -> None:
    """The install's home, one per process, set at its entry (`landing.py::entry_root`, a fact's
    `factories.py::fact_root`): the install-level files (rates, capabilities, the model catalogue)
    read it, so an environment changed after the entry moves none of them."""
    global _entered
    _entered = home


def entered_home() -> Path:
    if _entered is None:
        raise RuntimeError("the install's home is read before this process's entry set it (`landing.py::entry_root`)")
    return _entered


INSTALL_CACHE_DIR = ".cache"
# From the data root: one checkpoint per ledger or line file, its folds at an offset and at each round close it keeps,
# each value written once (`read_model.py::_Frames`).
FOLD_CHECKPOINTS_DIR = f"{INSTALL_CACHE_DIR}/fold-checkpoints"

# From the data root: names the newest terminal launch's `readout.log`.
READOUT_POINTER = "logs/latest-readout-path.txt"


# Under the projects root: held while an account opens.
ACCOUNTS_LOCK = ".accounts.lock"

JOBS_DIR = "jobs"
# Under the jobs dir: the box's one log of launches (`records/box.py`), and the locks that prove a process alive.
BOX_LOG_FILE = "box.jsonl"
ADMISSION_LOCK = ".admission.lock"
# Held by `deploy-linux/update.sh` (`flock(1)`) while a deploy is in flight: admission closes to a machine launch.
DEPLOY_LOCK = ".deploy.lock"
# The key of the record schema the data root last landed under (`infrastructure/landed.py`).
LANDED_SCHEMA_FILE = ".landed-schema"
PRODUCERS_DIR = "producers"
MACHINE_DIR = "machine"


def jobs_dir(projects_root: Path) -> Path:
    return projects_root.parent / JOBS_DIR


def optimizers_root() -> Path:
    return PACKAGE_ROOT / "assets" / "optimizers"


def checkin_assets_root() -> Path:
    return PACKAGE_ROOT / "assets" / "checkin"


# The install's packs, read-only to every account: a directory placed or linked here, since none ships.
BLOCK_PACKS_DIR = "block_packs"


def env_file_path() -> Path:
    """The install's, never the CWD's: under a wheel that scatters one `.env` per working directory."""
    override = os.environ.get(_ENV_FILE)
    if override:
        return Path(override).expanduser().resolve()
    checkout = source_checkout_root()
    return (checkout if checkout is not None else home_from_env()) / ".env"


def install_datasets_root() -> Path:
    return PACKAGE_ROOT / "assets" / "datasets"


def research_datasets_root() -> Path | None:
    """A checkout's `research/datasets/`: definitions no wheel ships, so an install has none."""
    checkout = source_checkout_root()
    return None if checkout is None else checkout / "research" / "datasets"


def webapp_static_root() -> Path:
    """May not exist (`--no-webapp`): the mount guards on existence."""
    checkout = source_checkout_root()
    return checkout / "webapp" / "out" if checkout is not None else PACKAGE_ROOT / "assets" / "webapp"


MEASUREMENTS_DIR = "measurements"
OPTIMIZER_REUSE_DIR = "optimizer_reuse"
JUDGE_REUSE_DIR = "judge_reuse"

SHARED_CACHE_DIRS: tuple[str, ...] = (MEASUREMENTS_DIR, OPTIMIZER_REUSE_DIR, JUDGE_REUSE_DIR)
