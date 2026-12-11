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
    # `equals-main` judges the derived files' verdict too (`--derived`), not decisions alone.
    derived: bool = False
    # A builder's products the run reads (`Check.builds`): those its other checks read, or the walk
    # world alone under `gate.py --walk-world`; `None`, every one, as where it was asked alone.
    products: tuple[str, ...] | None = None
    # What reading the tree decided, said once the run is in its locked env (the re-exec reads it again).
    note: str = ""
