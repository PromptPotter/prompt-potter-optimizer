"""What each check is handed: the paths that moved and what the run asked. `gate.py::selected` reads
it off the tree, so no check's code reads git through it."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Selection:
    # What moved: the index's paths under `--staged`, the tree's under `--changed`; both sides of a
    # rename, a delete included, as either selects checks. `None` is the whole tree.
    changed: tuple[str, ...] | None = None
    # ``None`` is the whole check.
    narrowed: tuple[str, ...] | None = None
    # Every check is commit-tier, so this gate runs beside a sibling's rather than queuing.
    unqueued: bool = False
    # The base revision whose leg store entries `equals-main` reads the offline run against (`--against`).
    against: str | None = None
    # The legs CI's `windows (legs)` job runs alone (`offline_run.py::WINDOWS_LEGS`).
    windows: bool = False
    # Of a builder pulled in for its readers, the products they read (`Check.builds`); `None`, every
    # one, where it was asked itself.
    products: tuple[str, ...] | None = None
    # What reading the tree decided, said once the run is in its locked env (the re-exec reads it again).
    note: str = ""
