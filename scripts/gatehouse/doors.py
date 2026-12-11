"""The hooks' doors: the commit subject, `--staged`'s checkout of the index, and `--push`'s word from CI."""

import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Sequence
from pathlib import Path

from last_green import digest
from processes import REPO, alive, clone_root, git, run

# The one remote ref a push proves.
_PROVEN_REF = "refs/heads/main"
# What a checkout (a commit's index) borrows from the clone's main tree, as it reads
# that tree's venv and greens: the web checks' packages, which a side worktree has none of.
_BORROWED = ("webapp/node_modules",)
# The temp dir is the machine's: the clone's tag keeps one clone's sweep off another's checkouts.
_CHECKOUT = f"pp-tree-{digest(str(clone_root()).encode()).hex()[:8]}-"
_CHECKOUT_NAME = re.compile(rf"{_CHECKOUT}[0-9a-f]+-(\d+)")


def _link(link: Path, target: Path) -> None:
    if sys.platform == "win32":  # a junction: a directory symlink needs a privilege
        code, out = run(["cmd", "/c", "mklink", "/J", str(link), str(target)], REPO)
        if code:
            raise RuntimeError(f"mklink /J {link}: {out}")
    else:
        link.symlink_to(target, target_is_directory=True)


def _unlink_borrowed(tree: Path) -> None:
    # Each link goes before the tree, so no delete walks into what it points at.
    for link in (tree / rel for rel in _BORROWED):
        if link.is_symlink() or link.is_junction():
            os.unlink(link)


def _sweep_checkouts() -> None:
    """A checkout whose gate is gone was hard-killed before its own cleanup."""
    for tree in Path(tempfile.gettempdir()).glob(f"{_CHECKOUT}*"):
        if (named := _CHECKOUT_NAME.fullmatch(tree.name)) and not alive(int(named[1])):
            _unlink_borrowed(tree)
            shutil.rmtree(tree)
    code, out = git("worktree", "prune")
    if code:
        raise RuntimeError(f"git worktree prune: {out}")


@contextlib.contextmanager
def _checkout(commit: str, *, files: str | None = None) -> Iterator[Path]:
    """*commit* in a throwaway worktree; with *files* (a tree object), its index and files are
    that tree's, so `git diff --cached` there is the same change as here."""
    tree = Path(tempfile.gettempdir()) / f"{_CHECKOUT}{commit[:12]}-{os.getpid()}"
    lazy = ("--no-checkout",) if files else ()
    code, out = git("worktree", "add", "--detach", *lazy, str(tree), commit)
    if code:
        raise RuntimeError(f"git worktree add {commit}: {out}")
    lent = [rel for rel in _BORROWED if (clone_root() / rel).is_dir()]
    try:
        if files and (laid := run(["git", "read-tree", "--reset", "-u", files], tree))[0]:
            raise RuntimeError(f"git read-tree {files}: {laid[1]}")
        for rel in lent:
            _link(tree / rel, (clone_root() / rel).resolve())
        yield tree
    finally:
        _unlink_borrowed(tree)
        code, out = git("worktree", "remove", "-f", "-f", str(tree))
        if code:
            raise RuntimeError(f"git worktree remove {tree}: {out}")


def _proven_in(commit: str, asked: Sequence[str], *, files: str | None = None) -> int:
    """The tree a mode proves: the gate re-run on *asked* in *commit*'s own checkout (*files*, the
    index's tree laid over it), its cwd and PYTHONPATH that tree's, so every check reads that tree
    whether this gate re-execs into the pinned venv or borrows it (`environment.py::_REEXEC` inherited)."""
    # A hook inherits the repo git located for it: in a linked worktree `GIT_DIR`, and a commit's
    # `GIT_INDEX_FILE`, would aim every git call in the checkout at the committing worktree's own
    # index. Git's own list of them, dropped: the checkout's `.git` names its repo.
    code, local = git("rev-parse", "--local-env-vars")
    if code:
        raise RuntimeError(f"git rev-parse --local-env-vars: {local}")
    for var in local.split():
        os.environ.pop(var, None)
    _sweep_checkouts()
    with _checkout(commit, files=files) as tree:
        argv = [sys.executable, "scripts/gate.py", *asked]
        env = {**os.environ, "PYTHONPATH": str(tree)}
        return subprocess.run(argv, cwd=tree, env=env, stdin=subprocess.DEVNULL).returncode


def tree_is_index() -> bool:
    """Every file here is the index's: no unstaged edit or delete, and no untracked file."""
    unstaged, _ = git("diff", "--quiet")
    code, untracked = git("ls-files", "--others", "--exclude-standard")
    return unstaged == 0 and code == 0 and not untracked.strip()


def prove_index() -> int:
    """`--staged` where this tree holds what the commit leaves out: the same gate, in a checkout
    of the index alone, so no check reads a file the commit does not carry."""
    # The commit's index is read once, into a tree; past it no git call reads or writes it.
    code, files = git("write-tree")
    if code:
        raise RuntimeError(f"git write-tree: {files}")
    _, head = git("rev-parse", "HEAD")
    print("gate[staged]: the tree holds unstaged work, so the index is checked in its own checkout")
    return _proven_in(head.strip(), sys.argv[1:], files=files.strip())


def _ci_of(commit: str) -> str | None:
    """CI's word on *commit*: `None` where the CI workflow's newest run on it concluded `success`,
    which covers every job in it, Linux's and Windows'; else why a push of it is refused."""
    line = '.[] | "\\(.status) \\(.conclusion) \\(.url)"'
    listed = ["gh", "run", "list", "--workflow", "CI", "--commit", commit, "--limit", "1"]
    try:
        rc, out = run([*listed, "--json", "status,conclusion,url", "-q", line], REPO, apart=True)
    except FileNotFoundError:
        return "`gh` is not on PATH"
    if rc:
        return f"GitHub is unread: {out or 'gh could not list its runs'}"
    status, _, rest = out.partition(" ")
    if not status:
        return "CI has no run on it"
    conclusion, _, url = rest.partition(" ")
    if status != "completed":
        return f"CI's run is {status}, {url}"
    return None if conclusion == "success" else f"CI's run concluded {conclusion}, {url}"


def prove_tips(refs: str) -> int:
    # *refs* is git's pre-push stdin: `<local ref> <local sha> <remote ref> <remote sha>` a line.
    # Only main is proven: a branch is work in flight, proven when it lands. An all-zero local
    # sha is a deletion: no tip to prove. A tip is proven by CI's word on it: nothing runs here.
    pushed = [line.split() for line in refs.splitlines()]
    tips = sorted({sha for _, sha, ref, _ in pushed if ref == _PROVEN_REF and set(sha) != {"0"}})
    refused = [(tip, why) for tip in tips if (why := _ci_of(tip)) is not None]
    for tip, why in refused:
        print(f"gate[push]: refused {tip}: {why}; read it with `gh pr checks`")
    return 1 if refused else 0


def prove_subject(message: Path) -> int:
    """The commit-msg hook: a subject opening on ASCII."""
    subject = message.read_bytes().split(b"\n", 1)[0]
    if not subject[:1].isascii():
        # A BOM (`EF BB BF`, PowerShell's `Out-File`) hides in front of the type `git log` greps.
        print(f"gate: the commit subject opens on a non-ASCII byte: {subject!r}")
        return 1
    return 0
