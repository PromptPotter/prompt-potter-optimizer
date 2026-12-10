"""The `undiffable` check: no control character in a tracked text file."""

import re
from collections.abc import Sequence
from pathlib import Path

from processes import REPO, Outcome

from gatehouse.kit import WEBAPP, sources
from gatehouse.selection import Selection


def _scan(files: Sequence[Path], needle: re.Pattern[str]) -> list[str]:
    hits = []
    for path in files:
        rel = path.relative_to(REPO).as_posix()
        # Not `splitlines()`: it breaks on five of the characters `_CONTROL_CHAR` hunts.
        for num, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if needle.search(line):
                hits.append(f"{rel}:{num}: {line.strip()}")
    return hits


# CR is absent deliberately: `read_text` translates line endings.
_CONTROL_CHAR = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def undiffable(_: Selection) -> Outcome:
    files = [
        *sources(REPO / "promptpotter", "*.py"),
        *sources(REPO / "scripts", "*.py"),
        *sources(REPO / "tests", "*.py"),
        *(p for root in ("components", "lib", "app") for p in sources(WEBAPP / root, "*.ts", "*.tsx", "*.css")),
    ]
    hits = _scan(files, _CONTROL_CHAR)
    return (
        (1, "control character — git renders these binary, so no diff is read:\n" + "\n".join(hits))
        if hits
        else (0, "")
    )
