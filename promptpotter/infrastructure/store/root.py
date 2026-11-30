from __future__ import annotations

import atexit
from dataclasses import dataclass
from pathlib import Path

from promptpotter.config import paths
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.store import io


@dataclass(frozen=True)
class Root:
    """The home an install lives in, in its long form, and the paths derived from it: read from the
    environment once, at a process door (`from_env`), and handed down from there."""

    home: Path

    def __post_init__(self) -> None:
        # Opened in this process, so a write under it is placed in it (`io.py::open_home`).
        io.open_home(self.home)

    def close(self) -> None:
        """This home closed in this process: its producer token retires."""
        producer_lock.retire_producer(self.jobs_dir)

    @classmethod
    def from_env(cls) -> Root:
        return cls(paths.home_from_env())

    @classmethod
    def at(cls, home: Path) -> Root:
        return cls(Path(paths.long_form(home.expanduser().resolve())))

    @property
    def projects_root(self) -> Path:
        return self.home / paths.PROJECTS_DIR

    @property
    def jobs_dir(self) -> Path:
        return self.home / paths.JOBS_DIR

    @property
    def block_packs(self) -> Path:
        return self.home / paths.BLOCK_PACKS_DIR

    def shadow(self, relative: Path, shipped: Path) -> Path:
        """The install's own copy of a shipped FILE, where its operator edits it, else the shipped
        one; never its directory: the generated schema registry beside a manifest is ours."""
        override = self.home / relative
        return override if override.is_file() else shipped


@atexit.register
def _close_every() -> None:
    """A clean exit closes every home this process opened."""
    for home in io.opened_homes():
        Root(home).close()
