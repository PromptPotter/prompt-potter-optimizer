import threading
from collections import OrderedDict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple, cast

from promptpotter.config import paths
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.spend import KeySource
from promptpotter.infrastructure.store import io

# Bounded: under open signup each account's own key is one more account paced.
_ACCOUNTS_PACED = 256


class SendPacings:
    """What one process's sends share per provider ACCOUNT, `(provider, key digest, payer)`: the
    digest only keys what is held, so no secret outlives a send. ``rate_limits`` are the box's
    provider accounts' caps, `[rpm, tpm]` per provider, as the install declares them."""

    def __init__(self, rate_limits: Mapping[str, Sequence[int | None]]) -> None:
        self.rate_limits = rate_limits
        self._held: OrderedDict[tuple[str, str, KeySource], object] = OrderedDict()
        self._lock = threading.Lock()

    def of[P](self, account: tuple[str, str, KeySource], build: Callable[[], P]) -> P:
        with self._lock:
            if (held := self._held.get(account)) is None:
                held = self._held[account] = build()
                if len(self._held) > _ACCOUNTS_PACED:
                    self._held.popitem(last=False)
            self._held.move_to_end(account)
            return cast(P, held)


class DatasetRoots(NamedTuple):
    """Each dataset tier's directory, in reading order (`dataset_access.py::resolve_dataset`)."""

    own: Path
    install: Path
    research: Path | None


@dataclass(frozen=True)
class Root:
    """The home an install lives in, in its long form, the paths derived from it and the pacing its
    sends share, and the install's dataset tiers: read from the environment once, at a process door
    (`from_env`), and handed down. ``research_datasets_root`` is ``None`` where this deployment holds none."""

    home: Path
    pacings: SendPacings = field(compare=False, repr=False)
    install_datasets_root: Path
    research_datasets_root: Path | None

    def __post_init__(self) -> None:
        # Opened in this process, so a write under it is placed in it (`io.py::open_home`).
        io.open_home(self.home)

    @classmethod
    def from_env(cls) -> Root:
        return cls(
            paths.home_from_env(),
            SendPacings(settings.RATE_LIMITS),
            paths.install_datasets_root(),
            paths.research_datasets_root(),
        )

    @property
    def projects_root(self) -> Path:
        return self.home / PROJECTS_DIR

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
