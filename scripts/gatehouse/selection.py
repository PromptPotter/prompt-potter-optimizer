"""What a gate run reads off the tree: the paths that moved, and what each check is handed."""

from dataclasses import dataclass
from typing import Self

from processes import branch_base, git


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

    @classmethod
    def build(cls, staged: bool, changed: bool) -> Self:
        if changed:
            _, untracked = git("ls-files", "-o", "--exclude-standard")
            moved = [path for row in _name_status("HEAD") for path in row[1:]]
            fresh = [*filter(None, untracked.split("\n"))]
            note = ""
            if not moved and not fresh:
                # A clean tree changed nothing since HEAD, so a committed link is read against
                # where its branch left the line it was cut from.
                ref, base = branch_base()
                note = f"gate --changed: tree clean, reading against merge-base {base[:9]} with {ref}"
                moved = [path for row in _name_status(base) for path in row[1:]]
            return cls((*moved, *fresh), note=note)
        if not staged:
            return cls()
        return cls(tuple(path for row in _name_status("--cached") for path in row[1:]))


def _name_status(against: str) -> list[list[str]]:
    """``[status, path]``, or ``[status, old, new]`` for a rename: both sides moved."""
    _, out = git("diff", against, "--name-status", "--diff-filter=ACMRD")
    return [line.split("\t") for line in out.splitlines() if line]
