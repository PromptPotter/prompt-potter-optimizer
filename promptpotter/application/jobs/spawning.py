"""A job's own process (`worker.py`): started with its job id alone, and taken as started only once it says it
holds its job, so a spawner gone before then leaves a job the sweep releases, never one held twice."""

import os
import subprocess
import sys
import threading
from collections.abc import Callable
from typing import IO, Any

# Out of the spawner's process group, so its Ctrl+C or a service stop signal is the spawner's alone.
_DETACHED: dict[str, Any]
if sys.platform == "win32":
    _DETACHED = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
else:
    _DETACHED = {"start_new_session": True}

# The one line a job's process says on its stdout: it holds the job.
_ADOPTED = b"adopted\n"
# The module every job's process runs: a name, never an import, since the worker sits above its launch.
WORKER = "promptpotter.application.worker"


def command(job_id: str) -> list[str]:
    return [sys.executable, "-X", "utf8", "-m", WORKER, job_id]


def start(job_id: str, log: IO[bytes]) -> subprocess.Popen[bytes]:
    """The worker run on *job_id*; stdout is `adopted`'s, stderr *log*."""
    return subprocess.Popen(command(job_id), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log, **_DETACHED)


def adopted(child: subprocess.Popen[bytes]) -> bool:
    """Whether *child* took its job; ``False`` once it exits without saying so. Blocks until then."""
    assert child.stdout is not None
    with child.stdout:
        return any(line == _ADOPTED for line in child.stdout)


def tell_spawner() -> None:
    """The child's half of `adopted`; stdout then joins its log, which closes the pipe."""
    sys.stdout.flush()
    sys.stdout.buffer.write(_ADOPTED)
    sys.stdout.buffer.flush()
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())


def say_into(log: IO[bytes]) -> None:
    """The child's words from here on, its stderr and the stdout that joined it (`tell_spawner`), written to *log*."""
    sys.stderr.flush()
    os.dup2(log.fileno(), sys.stderr.fileno())
    os.dup2(log.fileno(), sys.stdout.fileno())


def on_adoption(child: subprocess.Popen[bytes], job_id: str, then: Callable[[bool], object]) -> None:
    """*then* told `adopted`'s answer on a daemon thread: an executor's holds the server's exit."""
    threading.Thread(target=lambda: then(adopted(child)), name=f"job-{job_id}-adopt", daemon=True).start()
