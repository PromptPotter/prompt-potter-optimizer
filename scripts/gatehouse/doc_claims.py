"""The `doc-claims` check: every `path::symbol`, `§ Heading`, link and probe a doc states, against the tree."""

import ast
import os
import posixpath
import re
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from typing import Any

import yaml
from processes import REPO, Outcome, git, replace_changed

from gatehouse.prose import BACKTICKED, FENCE, working_files
from gatehouse.selection import Selection

# A paper, a peer's write-up or released history cites code that is not ours to keep.
_CLAIM_DOCS = ("*.md", ":!paper/", ":!docs/research/", ":!CHANGELOG.md")
# A source or spec file: `index.json::rounds` names a runtime artifact no clone holds. A template
# other than `{dataset}/dataset.yaml` (`optimizers/{name}/pipeline.yaml::nodes`) names no one file.
_DATASET_TEMPLATE = "{dataset}/dataset.yaml"
_SYMBOL_CLAIM = re.compile(
    r"(?<![\w./{}-])(\{dataset\}/dataset\.yaml|[\w./-]+\.(?:py|tsx?|ya?ml|md|toml|css))"
    r"::((?:--)?[A-Za-z_][\w.*-]*[\w*])(?![\w.*-]*\{)"
)
_PROBE_OPENS = re.compile(r"<!--\s*probe:")
_PROBE = re.compile(r'<!--\s*probe:\s*(git grep -cE "([^"]+)" -- (\S+) (==|<=) (\d+))\s*-->')
# Git's ERE runs in bounded time except through a back-reference.
_BACKREFERENCE = re.compile(r"\\[1-9]")
# Past four counts at once the probes finish no sooner and the job's peak doubles.
_PROBE_WIDTH = 4


@cache
def _defined(path: Path) -> frozenset[str]:
    """Dotted names a module binds: its defs, classes and assignments."""
    names: set[str] = set()

    def scope(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
                names.add(prefix + node.name)
                if isinstance(node, ast.ClassDef):
                    scope(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, ast.Assign | ast.AnnAssign | ast.TypeAlias):
                targets = (
                    node.targets
                    if isinstance(node, ast.Assign)
                    else [node.target if isinstance(node, ast.AnnAssign) else node.name]
                )
                names.update(prefix + n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name))
            elif isinstance(node, ast.If | ast.Try):
                scope(node.body, prefix)

    scope(ast.parse(path.read_text(encoding="utf-8")).body, "")
    return frozenset(names)


def _key_path(node: object, keys: Sequence[str]) -> bool:
    for key in keys:
        if not isinstance(node, dict) or key not in node:
            return False
        node = node[key]
    return True


def _in_any_dataset(symbol: str) -> bool:
    """The `pipeline` section, or a key the definition every `dataset.yaml` is laid over holds."""
    defaults = _document(REPO / "promptpotter/assets/datasets/defaults.yaml")
    return symbol == "pipeline" or _key_path(defaults, symbol.split("."))


_TS_DECLARES = (
    r"(?m)^[ \t]*(?:(?:export|default|declare|abstract|async)[ \t]+)*"
    r"(?:function\*?|const|let|class|interface|type|enum)[ \t]+"
)


@cache
def _document(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _symbol_in(path: Path, symbol: str) -> bool:
    """Python: a name the module binds. YAML: a key path from the document root. TypeScript: a declaration.
    A file of another kind holds no symbol a doc may name."""
    if path.suffix == ".py":
        return symbol in _defined(path)
    if path.suffix == ".yaml":
        return _key_path(_document(path), symbol.split("."))
    if path.suffix in (".ts", ".tsx"):
        declared = rf"{_TS_DECLARES}{re.escape(symbol)}(?![\w-])"
        return re.search(declared, path.read_text(encoding="utf-8")) is not None
    return False


def _probe_count(pattern: str, where: str) -> int | str:
    """The lines *pattern* matches in the tracked files under *where*, or why it cannot be run."""
    if os.path.isabs(where) or where.startswith(("/", "\\")) or ".." in Path(where).parts:
        return f"`{where}` is outside the tree"
    if _BACKREFERENCE.search(pattern):
        return "a back-reference has no time bound"
    code, listed = git("ls-files", "--", where)
    if code or not listed:
        return f"`{where}` names no tracked file"
    # One thread: the pool runs the counts side by side, and git's own per-core threads made the
    # job's peak scale with the box's cores (73 MB a count on 16, 33 MB on one).
    code, out = git("grep", "--threads=1", "-cE", "-e", pattern, "--", where)
    if code not in (0, 1):  # 1 is "no line matched"
        return out
    return sum(int(line.rpartition(":")[2]) for line in out.splitlines())


# A link, then `§ Name`: the name runs to the first punctuation (`0.5` keeps its dot) and may
# wrap a line; the prose it runs into is cut by the longest-prefix match below.
_SECTION_CLAIM = re.compile(r"\]\(([^)\s]+)\)\s*§[ \t]*((?:[^.,;()\[\]|·*<\s]|\.(?=\w))(?:[^.,;()\[\]|·*<]|\.(?=\w))*)")
_HEADING = re.compile(r"(?m)^#{1,6}[ \t]+(.+?)[ \t#]*$")


@cache
def _unfenced(path: Path) -> str:
    return FENCE.sub("", path.read_text("utf-8"))


@cache
def _headings(path: Path) -> tuple[str, ...]:
    return tuple(h.replace("`", "") for h in _HEADING.findall(_unfenced(path)))


def _link_target(rel: str, target: str) -> str:
    """Where *target*, a link written in the doc *rel*, lands: a repo-relative POSIX path, or
    `../…` when it leaves the repo. No filesystem is read, so a checkout's name and OS never vote."""
    cited = target.partition("#")[0]
    return posixpath.normpath(posixpath.join(posixpath.dirname(rel), cited)) if cited else rel


def _heading_claim(claim: str, path: Path, name: str) -> str | None:
    """*name* names exactly one heading of *path*: the longest prefix of the name ending on a word
    boundary that matches any heading must match only one."""
    headings = _headings(path)
    words = " ".join(name.replace("`", "").split())
    for cut in reversed([m.start() for m in re.finditer(r"(?<=\w)(?!\w)", words)]):
        hit = re.compile(rf"(?<![\w-]){re.escape(words[:cut])}(?![\w-]|\.\w)")
        if matched := [h for h in headings if hit.search(h)]:
            return f"{claim}: matches {len(matched)} headings: {matched}" if len(matched) > 1 else None
    return f"{claim}: matches no heading"


def _section_claims(rel: str, prose: str, tree: frozenset[str]) -> list[str]:
    """Each section a doc's link names is exactly one heading of the linked doc."""
    failures = []
    for target, name in _SECTION_CLAIM.findall(prose):
        at = _link_target(rel, target)
        if not at.endswith(".md") or at.startswith("../") or at not in tree:
            continue  # a sibling checkout's page, a section of no markdown file, or `_link_claims`'s
        claim = f"  {rel}: `{target}` § {' '.join(name.split())}"
        if failure := _heading_claim(claim, REPO / at, name):
            failures.append(failure)
    return failures


# Code cites a doc by the tail of its path, backticked, linked or bare: `dispatch-hub.md` § Mechanics.
_CODE_SECTION_CLAIM = re.compile(
    r"([\w./-]+\.md)`?\)?[ \t]*§[ \t]*((?:[^.,;()\[\]|·*<\s`]|\.(?=\w))(?:[^.,;()\[\]|·*<`\n]|\.(?=\w))*)"
)


def _code_section_claims(listed: Sequence[str], tails: Mapping[str, list[Path]]) -> list[str]:
    """Each doc section a source file cites names one doc, by a tail of its path, and one heading
    there: a docstring's pointer drifts like a doc's."""
    failures = []
    for rel in (p for p in listed if p.endswith(".py")):
        text = (REPO / rel).read_text(encoding="utf-8")
        for cited, name in _CODE_SECTION_CLAIM.findall(text) if "§" in text else ():
            claim = f"  {rel}: `{cited}` § {' '.join(name.split())}"
            found = tails.get("/".join(p for p in cited.split("/") if p not in ("", ".", "..")), [])
            if len(found) != 1:
                failures.append(f"{claim} names {len(found)} docs; qualify the path")
            elif failure := _heading_claim(claim, found[0], name):
                failures.append(failure)
    return failures


# A link's target: `[text](target "title")`, or a `[label]: target` definition.
_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)|^ {0,3}\[(?!\^)[^\]\n]+\]:[ \t]*<?([^\s>]+)", re.MULTILINE)
_SCHEME = re.compile(r"[A-Za-z][\w+.-]*://|mailto:")
# The checkouts beside this one a link may enter; no clone can vouch for their pages.
_SIBLING_CHECKOUTS = ("promptpotter-web", "TermNorm-excel")


@cache
def _anchors(path: Path) -> frozenset[str]:
    """GitHub's heading ids: lower-cased, punctuation dropped, spaces dashed.
    Not modelled: a link, emphasis or inline HTML inside a heading, setext headings, a repeated heading's `-N`."""
    return frozenset(re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in _headings(path))


def _link_claims(rel: str, prose: str, tree: frozenset[str]) -> list[str]:
    """Each relative link names a path in *tree* (the files git would commit, and their directories),
    and its `#anchor` a heading when it is a doc; one leaving the repo enters a sibling checkout or
    fails. Resolved repo-relative in POSIX space, so a worktree, CI and any OS agree."""
    failures = []
    for inline, defined in _LINK.findall(prose):
        target = inline or defined
        claim = f"  {rel}: `{target}`"
        if target.startswith("file:"):
            failures.append(f"{claim}: a `file:` link names one machine's disk")
            continue
        if _SCHEME.match(target):
            continue
        anchor = target.partition("#")[2]
        at = _link_target(rel, target)
        if "\\" in at:
            failures.append(f"{claim}: spells its path with `\\`, where a link takes `/`")
            continue
        if (leaves := at.split("/"))[0] == "..":
            if len(leaves) < 2 or leaves[1] not in _SIBLING_CHECKOUTS:
                failures.append(f"{claim} leaves the repo for no sibling checkout")
            continue
        if at != "." and at not in tree:
            failures.append(f"{claim} names no tracked path")
        elif anchor and at.endswith(".md") and anchor not in _anchors(REPO / at):
            failures.append(f"{claim}: no heading has the id `{anchor}`")
    return failures


def _moved(cited: str, symbol: str, listed: Sequence[str], tails: Mapping[str, list[Path]]) -> str | None:
    """The one source file that binds *symbol* now, by a tail as long as *cited* or longer that names it alone;
    none where several do."""
    kinds = {".py": (".py",), ".ts": (".ts", ".tsx"), ".tsx": (".ts", ".tsx")}.get(Path(cited).suffix, ())
    held = [p for p in listed if p.endswith(kinds) and _symbol_in(REPO / p, symbol)]
    if len(held) != 1:
        return None
    parts = held[0].split("/")
    spelled = ("/".join(parts[i:]) for i in range(max(0, len(parts) - 1 - cited.count("/")), -1, -1))
    return next(tail for tail in spelled if len(tails[tail]) == 1)


def doc_claims(_: Selection) -> Outcome:
    code, claim_docs = working_files(*_CLAIM_DOCS)
    if code:
        return code, claim_docs[0]
    code, every_doc = working_files("*.md")
    if code:
        return code, every_doc[0]
    code, listed = working_files()
    if code:
        return code, listed[0]
    tails: dict[str, list[Path]] = {}
    tree = set(listed)
    for path in listed:
        parts = path.split("/")
        for i in range(len(parts)):
            tails.setdefault("/".join(parts[i:]), []).append(REPO / path)
        tree.update("/".join(parts[:i]) for i in range(1, len(parts)))
    linkable = frozenset(tree)
    failures: list[str] = []
    for rel in claim_docs:
        # A cited path is relative to the doc, or the tail of ONE tracked path: `runner/round.py`.
        here = (REPO / rel).parent
        prose = _unfenced(REPO / rel)
        for span in BACKTICKED.findall(prose):
            for cited, symbol in _SYMBOL_CLAIM.findall(span):
                claim = f"  {rel}: `{cited}::{symbol}`"
                if cited == _DATASET_TEMPLATE:
                    if not _in_any_dataset(symbol):
                        failures.append(f"{claim} names no defaults.yaml key")
                    continue
                beside = Path(os.path.normpath(here / cited))
                found = [beside] if beside.is_file() else tails.get(cited.lstrip("/"), [])
                if len(found) > 1:
                    failures.append(f"{claim} names {len(found)} files; qualify the path")
                    continue
                try:
                    if found and _symbol_in(found[0], symbol):
                        continue
                except yaml.YAMLError as exc:
                    failures.append(f"{claim}: unparsable: {' '.join(str(exc).split())}")
                    continue
                if moved := _moved(cited, symbol, listed, tails):
                    pointer = rf"(?<![\w./{{}}-]){re.escape(f'{cited}::{symbol}')}(?![\w*-]|\.\w)"
                    text = (REPO / rel).read_text(encoding="utf-8")
                    replace_changed(REPO / rel, re.sub(pointer, f"{moved}::{symbol}", text))
                    failures.append(f"{claim} moved to `{moved}`: rewritten; re-run to confirm")
                else:
                    failures.append(f"{claim} names {'nothing defined there' if found else 'no file'}")
    failures += _code_section_claims(listed, tails)
    probes: list[tuple[str, ...]] = []
    for rel in every_doc:
        unfenced = _unfenced(REPO / rel)
        failures += _section_claims(rel, unfenced, linkable)
        # A probe or link quoted in code is an example, never one to run.
        prose = BACKTICKED.sub("", unfenced)
        failures += _link_claims(rel, prose, linkable)
        for opened in _PROBE_OPENS.finditer(prose):
            if not (parsed := _PROBE.match(prose, opened.start())):
                line = prose[opened.start() :].partition("\n")[0]
                failures.append(f"  {rel}: a probe that does not parse: {line}")
                continue
            probes.append((rel, *parsed.groups()))
    # Each count waits on two git processes, so the counts are asked side by side, in this job.
    with ThreadPoolExecutor(_PROBE_WIDTH) as pool:
        counts = list(pool.map(lambda p: _probe_count(p[2], p[3]), probes))
    for (rel, probe, _pattern, _where, op, bound), count in zip(probes, counts, strict=True):
        if isinstance(count, str):
            failures.append(f"  {rel}: `{probe}` cannot run: {count}")
            continue
        limit = int(bound)
        if count > limit or (op == "==" and count < limit):
            failures.append(f"  {rel}: `{probe}` counts {count}, so the sentence beside it is false")
    if failures:
        return 1, "a doc claim the tree does not keep:\n" + "\n".join(failures)
    return 0, ""
