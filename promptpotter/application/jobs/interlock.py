"""Who may admit: an OS file lock over the jobs dir, closed while a deploy is in flight or the root has landed other
code than this process's."""

import contextlib
import math
import threading
from collections.abc import Iterator
from enum import StrEnum
from pathlib import Path
from typing import ClassVar

from promptpotter.config.paths import ADMISSION_LOCK, DEPLOY_LOCK
from promptpotter.config.settings import LOCK_TIMEOUT
from promptpotter.infrastructure.landed import landed_as_stamped, landing_key
from promptpotter.infrastructure.store.io import probe_lock, refuse_on_event_loop, stamp, take_lock
from promptpotter.shared.errors import UnavailableError


class AdmissionClosed(StrEnum):
    """Why admission is closed. DEPLOY: `deploy-linux/update.sh` holds the deploy lock, so a job that starts its own
    process from the tree (a `machine` slot's) waits; one a live run makes inside its own process is admitted.
    OTHER_KEY: the root landed under another key than this code's, so this process admits nothing."""

    DEPLOY = "deploy"
    OTHER_KEY = "other_key"


# Each answer's (title, words): a refused ask's and the machine's notice. Served to every account: no server path.
ADMISSION_CLOSED_WORDS: dict[AdmissionClosed, tuple[str, str]] = {
    AdmissionClosed.DEPLOY: ("Deploying new code", "a deploy is in flight; launches resume when it ends"),
    AdmissionClosed.OTHER_KEY: (
        "Landing new code",
        "this server's code and the data root's landing differ; launches resume once it restarts on the landed code",
    ),
}
assert ADMISSION_CLOSED_WORDS.keys() == set(AdmissionClosed)


def deploy_lock(jobs_dir: Path) -> Path:
    """The lock `deploy-linux/update.sh` holds by `flock(1)`, which `probe_lock`'s shared `flock` reads as held."""
    return jobs_dir / DEPLOY_LOCK


def admission_closed(jobs_dir: Path) -> AdmissionClosed | None:
    """Why admission over *jobs_dir* is closed, or ``None``. A stamp naming no key, and no stamp, close nothing. The
    stamp is read first: a process the root has moved past admits nothing, a deploy in flight or not."""
    landed = landed_as_stamped(jobs_dir)
    if landed is not None and landed.key not in (None, landing_key()):
        return AdmissionClosed.OTHER_KEY
    return AdmissionClosed.DEPLOY if deploying(jobs_dir) else None


def deploying(jobs_dir: Path) -> bool:
    """Whether a deploy holds the lock over *jobs_dir*: the probe alone, never the landed key."""
    with probe_lock(deploy_lock(jobs_dir)) as held:
        return held


def stamp_deploy_hold(jobs_dir: Path) -> None:
    """The running release's answer to a deploy under its lock: the hold closes admission, a move of the machine's
    version (`hierarchy_listing.py::machine_version`), so it is stamped where its waiters hear it; a free lock
    stamps nothing."""
    if deploying(jobs_dir):
        stamp(jobs_dir)


class AdmissionGate:
    """ONE per jobs dir per process (`over`), reentrant in its holding thread whichever registry asks: an admission
    nests through `request_slot`, and a job's exit through another registry on the same dir."""

    _gates: ClassVar[dict[Path, AdmissionGate]] = {}
    _made: ClassVar[threading.Lock] = threading.Lock()

    @classmethod
    def over(cls, jobs_dir: Path) -> AdmissionGate:
        """The gate of *jobs_dir*, named by where its lock file is."""
        path = (jobs_dir / ADMISSION_LOCK).absolute()
        with cls._made:
            if (gate := cls._gates.get(path)) is None:
                gate = cls._gates[path] = cls(path)
            return gate

    def __init__(self, path: Path) -> None:
        self._path = path
        self._nest = threading.RLock()
        self._depth = 0

    @contextlib.contextmanager
    def held(self, *, launching: bool) -> Iterator[None]:
        """A *launching* ask, and an account's opening or deletion, refuses past `LOCK_TIMEOUT`; work already admitted
        waits its turn."""
        refuse_on_event_loop("the admission gate")
        stuck = UnavailableError(
            "The machine's admission gate is held by another process that has not "
            "released it. Nothing was started; retry shortly.",
            code="admission_gate_stuck",
        )
        # Another thread of this process holds it as another process would.
        if not self._nest.acquire(timeout=LOCK_TIMEOUT if launching else -1):
            raise stuck
        try:
            lock = None
            wait_s = LOCK_TIMEOUT if launching else math.inf
            if self._depth == 0 and (lock := take_lock(self._path, wait_s=wait_s)) is None:
                raise stuck
            self._depth += 1
            try:
                yield
            finally:
                self._depth -= 1
                if lock is not None:
                    lock.release()
        finally:
            self._nest.release()
