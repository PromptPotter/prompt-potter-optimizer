"""A job's own process (`worker.py`): started with its job id alone, and taken as started only once it says it
holds its job; its spawner waits for that word, so a queued job is offered to one process at a time, and a spawner
killed first leaves a queued job queued and one that took its slot to the sweep, never one held twice."""

import os
import subprocess
import sys
import threading
from collections.abc import Callable
from pathlib import Path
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
# By its own release's folder, never the `current` link an upgrade turns under a run that imports lazily; the
# interpreter's own link stays, since it leads out of the venv.
_PYTHON = str(Path(sys.executable).parent.resolve() / Path(sys.executable).name)


def command(job_id: str) -> list[str]:
    return [_PYTHON, "-X", "utf8", "-m", WORKER, job_id]


def start(job_id: str, log: IO[bytes]) -> subprocess.Popen[bytes]:
    """The worker run on *job_id*; stdout is `adopted`'s, stderr *log*."""
    return subprocess.Popen(command(job_id), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log, **_DETACHED)


def answer(child: subprocess.Popen[bytes]) -> int | None:
    """``None`` once *child* says it took its job; else its exit code, ``0`` where it found the job not its to take.
    Blocks until it says so or exits."""
    assert child.stdout is not None
    with child.stdout:
        if any(line == _ADOPTED for line in child.stdout):
            return None
    return child.wait()


def tell_spawner() -> None:
    """The child's half of `answer`; stdout then joins its log, which closes the pipe."""
    sys.stdout.flush()
    sys.stdout.buffer.write(_ADOPTED)
    sys.stdout.buffer.flush()
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())


def say_into(log: IO[bytes]) -> None:
    """The child's words from here on, its stderr and the stdout that joined it (`tell_spawner`), written to *log*."""
    sys.stderr.flush()
    os.dup2(log.fileno(), sys.stderr.fileno())
    os.dup2(log.fileno(), sys.stdout.fileno())


def on_answer(child: subprocess.Popen[bytes], job_id: str, then: Callable[[int | None], object]) -> None:
    """*then* told `answer`'s on a thread this process waits for at its exit: the job is offered in its name
    (`JobRegistry.promote`) until *child* answers."""
    threading.Thread(target=lambda: then(answer(child)), name=f"job-{job_id}-answer").start()
