"""Who may admit: an OS file lock over the jobs dir."""

import contextlib
import math
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import ClassVar

from promptpotter.config.paths import ADMISSION_LOCK
from promptpotter.config.settings import CODE_REVISION, LOCK_TIMEOUT
from promptpotter.domain.records.box import Box
from promptpotter.infrastructure.store.io import refuse_on_event_loop, take_lock
from promptpotter.shared.errors import UnavailableError


def landing_of(box: Box) -> str | None:
    """The code a landing admits alone, while THIS process runs other code; ``None`` admits. Never reopened: the
    restarted API runs that code."""
    target = box.landing
    return target if target and target != CODE_REVISION else None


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
        """A *launching* ask refuses past `LOCK_TIMEOUT`; work already admitted waits its turn."""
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
