"""What the prose checks read alike: the tree's files, a fence, a backticked span."""

import re

from processes import REPO, git

FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.DOTALL | re.MULTILINE)
BACKTICKED = re.compile(r"`([^`\n]+)`")


def working_files(*pathspec: str) -> tuple[int, list[str]]:
    """The working tree's files: tracked ones still present, and new ones git does not ignore."""
    code, out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *pathspec)
    if code:
        return code, [out]
    return 0, sorted({p for p in out.split("\0") if p and (REPO / p).is_file()})
