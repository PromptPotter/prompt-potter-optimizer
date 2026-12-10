"""The `doc-claims` check: every `path::symbol`, `§ Heading`, link and probe a doc states, against the tree."""

import ast
import fnmatch
import json
import os
import posixpath
import re
import tomllib
import urllib.parse
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from typing import Any

import yaml
from processes import REPO, Outcome, git, metered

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
_PROBE = re.compile(r'<!--\s*probe:\s*(git grep -cE "([^"]+)" -- (\S+) (==|<=|>=) (\d+))\s*-->')
# Git's ERE runs in bounded time except through a back-reference.
_BACKREFERENCE = re.compile(r"\\[1-9]")
_TRACKER = "docs/specs/code-debt-cleanup.md"
# Past four counts at once the probes finish no sooner and the job's peak doubles.
_PROBE_WIDTH = 4
# An invariant a doc states as the target while its sentence says what holds today, keyed to the
# phrase the tracker's URGENT section files it under; once true, the sentence is the invariant.
_KNOWN_FALSE: dict[str, str] = {}


@cache
def _defined(path: Path) -> frozenset[str]:
    """Dotted names a module binds: its defs, classes and assignments, a class's own `self.x`.

    A class also binds what its in-file bases bind, and a union alias what its members bind.
    """
    names: set[str] = set()
    heirs: dict[str, set[str]] = {}  # an in-file class or union alias → the names it inherits from

    def scope(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
                names.add(prefix + node.name)
                if isinstance(node, ast.ClassDef):
                    heirs[prefix + node.name] = {b.id for b in node.bases if isinstance(b, ast.Name)}
                    scope(node.body, f"{prefix}{node.name}.")
                    names.update(
                        f"{prefix}{node.name}.{sub.attr}"
                        for sub in ast.walk(node)
                        if isinstance(sub, ast.Attribute)
                        and isinstance(sub.ctx, ast.Store)
                        and isinstance(sub.value, ast.Name)
                        and sub.value.id == "self"
                    )
            elif isinstance(node, ast.Assign | ast.AnnAssign | ast.TypeAlias):
                targets = (
                    node.targets
                    if isinstance(node, ast.Assign)
                    else [node.target if isinstance(node, ast.AnnAssign) else node.name]
                )
                names.update(prefix + n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name))
                if not prefix and isinstance(node.value, ast.BinOp) and len(targets) == 1:
                    members = {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)}
                    heirs.update((n.id, members) for n in ast.walk(targets[0]) if isinstance(n, ast.Name))
            elif isinstance(node, ast.If | ast.Try):
                scope(node.body, prefix)

    scope(ast.parse(path.read_text(encoding="utf-8")).body, "")
    grew = True
    while grew:
        inherited = {
            f"{heir}.{name.partition('.')[2]}"
            for heir, bases in heirs.items()
            for name in names
            if name.partition(".")[0] in bases and "." in name
        }
        grew = not inherited <= names
        names |= inherited
    return frozenset(names)


def _key_path(node: object, keys: Sequence[str]) -> bool:
    for key in keys:
        if not isinstance(node, dict) or key not in node:
            return False
        node = node[key]
    return True


def _schema_admits(node: dict[str, Any], keys: Sequence[str], schemas: dict[str, Any]) -> bool:
    """An open mapping, or a value of no declared type, admits every path below it."""
    if "$ref" in node:
        return _schema_admits(schemas[node["$ref"].rpartition("/")[2]], keys, schemas)
    if "anyOf" in node:
        return any(_schema_admits(branch, keys, schemas) for branch in node["anyOf"])
    if not keys or not node:
        return True
    if keys[0] in node.get("properties", {}):
        return _schema_admits(node["properties"][keys[0]], keys[1:], schemas)
    extra = node.get("additionalProperties", False)
    return extra is True or (isinstance(extra, dict) and _schema_admits(extra, keys[1:], schemas))


@cache
def _dataset_shape() -> tuple[Any, dict[str, Any]]:
    defaults = yaml.safe_load((REPO / "promptpotter/assets/datasets/defaults.yaml").read_text(encoding="utf-8"))
    spec = json.loads((REPO / "docs/specs/openapi.generated.json").read_text(encoding="utf-8"))
    return defaults, spec["components"]["schemas"]


def _in_any_dataset(symbol: str) -> bool:
    """The `pipeline` section, a key the definition every `dataset.yaml` is laid over holds, or
    `campaign`'s model declares; a node template is its connector's, not this file's."""
    keys = symbol.split(".")
    defaults, schemas = _dataset_shape()
    return (
        keys == ["pipeline"]
        or _key_path(defaults, keys)
        or (keys[0] == "campaign" and _schema_admits(schemas["CampaignConfig"], keys[1:], schemas))
    )


def _word(segment: str) -> str:
    stem = re.escape(segment.rstrip("*"))
    return rf"(?P<name>{stem}[\w-]*)" if segment.endswith("*") else rf"(?P<name>{stem})(?![\w-])"


_TS_MODIFIERS = r"(?m)^[ \t]*(?:(?:export|default|declare|abstract|async)[ \t]+)*"
_TS_DECLARES = _TS_MODIFIERS + r"(?:function\*?|const|let|class|interface|type|enum)[ \t]+"
_TS_TYPES = re.compile(_TS_MODIFIERS + r"(?:class|interface)[ \t]+\w+")
_TS_MEMBER = (
    r"(?m)^[ \t]*(?:(?:public|private|protected|readonly|static|abstract|override|async|get|set)"
    r"[ \t]+)*{}[ \t]*[?!]?[ \t]*(?:[:(<=,;]|$)"
)


def _ts_block(text: str, at: int, stops: str) -> tuple[int, int] | None:
    """The brace block opening past *at* before any of *stops*, as the span inside its braces."""
    opened = re.compile(rf"[^{{{stops}]*\{{").match(text, at)
    if opened is None:
        return None
    depth = 1
    for end in range(opened.end(), len(text)):
        depth += {"{": 1, "}": -1}.get(text[end], 0)
        if depth == 0:
            return opened.end(), end
    return None


def _ts_members(text: str, block: tuple[int, int] | None, word: str) -> list[int]:
    if block is None:
        return []
    start, end = block
    inside = text[start:end]
    return [
        start + m.end("name")
        for m in re.finditer(_TS_MEMBER.format(word), inside)
        if inside.count("{", 0, m.start()) == inside.count("}", 0, m.start())
    ]


def _ts_holds(text: str, symbol: str) -> bool:
    """A declaration, an `import { x as name }` alias or a class or interface member; each further
    segment of a dotted symbol a member of the block the one before it opens."""
    head, *rest = (_word(segment) for segment in symbol.split("."))
    held = [m.end("name") for m in re.finditer(_TS_DECLARES + head, text)]
    if not rest:
        types = (_ts_block(text, m.end(), ";") for m in _TS_TYPES.finditer(text))
        return bool(
            held
            or re.search(rf"\bimport[ \t]+(?:type[ \t]+)?\{{[^}}]*\bas\s+{head}", text)
            or any(_ts_members(text, block, head) for block in types)
        )
    stops = ";"
    for word in rest:
        blocks = [_ts_block(text, opened, stops) for opened in held]
        held = [at for block in blocks for at in _ts_members(text, block, word)]
        stops = ";,\n"
    return bool(held)


@cache
def _document(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    return tomllib.loads(text) if path.suffix == ".toml" else yaml.safe_load(text)


def _symbol_in(path: Path, symbol: str) -> bool:
    """Python: a name the module binds, a method also bare (`ledger.py::iter`). YAML and TOML: a key
    path from the document root. Markdown: a heading. CSS: a selector or a custom property.
    """
    if path.suffix == ".py":
        names = _defined(path)
        tails = {name.rpartition(".")[2] for name in names}
        return any(fnmatch.fnmatchcase(n, symbol) for n in names) or symbol in tails
    if path.suffix in (".yaml", ".yml", ".toml"):
        return _key_path(_document(path), symbol.split("."))
    word = _word(symbol)
    if path.suffix == ".md":
        return bool(re.search(rf"(?m)^#{{1,6}}[ \t].*(?<![\w-]){word}", _unfenced(path)))
    text = path.read_text(encoding="utf-8")
    if path.suffix in (".ts", ".tsx"):
        return _ts_holds(text, symbol)
    rules = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    if symbol.startswith("--"):
        return bool(re.search(rf"(?<![\w-]){word}[ \t]*:", rules))
    return bool(re.search(rf"(?<![\w-])[.#]?{word}[^{{;}}]*\{{", rules))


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
    cited = urllib.parse.unquote(target.partition("#")[0].partition("?")[0])
    if cited.startswith("/"):
        return posixpath.normpath(cited.lstrip("/") or ".")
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
    """GitHub's heading ids: lower-cased, punctuation dropped, spaces dashed, a repeat suffixed `-N`.
    Not modelled: emphasis or inline HTML inside a heading, setext headings, a `-N` id colliding."""
    anchors = set(re.findall(r"<a\s+(?:id|name)=\"([^\"]+)\"", _unfenced(path)))
    seen: dict[str, int] = {}
    for heading in _headings(path):
        words = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).lower()
        slug = re.sub(r"[^\w\- ]", "", words).replace(" ", "-")
        anchors.add(f"{slug}-{seen[slug]}" if slug in seen else slug)
        seen[slug] = seen.get(slug, 0) + 1
    return frozenset(anchors)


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


# The link check's own proof, run with it: a link red (True) or green beside the root CLAUDE.md.
_LINK_PROOF = {
    "[deleted](gone.md)": True,
    "[web](../promptpotter-web/BRAND.md)": False,
    "[one ../ too many](../../promptpotter-web/BRAND.md)": True,
    "[no heading](#no-such-heading)": True,
    "[defined]: gone.md": True,
    "[out by this repo's name](../prompt-potter-optimizer/CLAUDE.md)": True,
    "[backslash](docs\\architecture.md)": True,
    "[root-relative](/CLAUDE.md)": False,
    "[root-relative, gone](/gone.md)": True,
    "[^1]: a footnote, never a link": False,
    "[query](CLAUDE.md?plain=1#no-such-heading)": True,
    "[parent](..)": True,
    "[disk](file:///C:/CLAUDE.md)": True,
}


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
    failures: list[str] = [
        f"  the link check calls `{link}` {'green' if red else 'red'}"
        for link, red in _LINK_PROOF.items()
        if bool(_link_claims("CLAUDE.md", link, linkable)) != red
    ]
    for rel in claim_docs:
        # A cited path is relative to the doc, or the tail of ONE tracked path: `runner/round.py`.
        here = (REPO / rel).parent
        prose = _unfenced(REPO / rel)
        for span in BACKTICKED.findall(prose):
            for cited, symbol in _SYMBOL_CLAIM.findall(span):
                claim = f"  {rel}: `{cited}::{symbol}`"
                if cited == _DATASET_TEMPLATE:
                    if not _in_any_dataset(symbol):
                        failures.append(f"{claim} names neither a defaults.yaml nor a model key")
                    continue
                beside = Path(os.path.normpath(here / cited))
                found = [beside] if beside.is_file() else tails.get(cited.lstrip("/"), [])
                if not found:
                    failures.append(f"{claim} names no file")
                    continue
                if len(found) > 1:
                    failures.append(f"{claim} names {len(found)} files; qualify the path")
                    continue
                try:
                    defined = _symbol_in(found[0], symbol)
                except (yaml.YAMLError, tomllib.TOMLDecodeError) as exc:
                    failures.append(f"{claim}: unparsable: {' '.join(str(exc).split())}")
                    continue
                if not defined:
                    failures.append(f"{claim} names nothing defined there")
    failures += _code_section_claims(listed, tails)
    tracker = (REPO / _TRACKER).read_text(encoding="utf-8")
    urgent = " ".join(tracker.partition("\n## URGENT")[2].partition("\n## ")[0].split())
    failures += [
        f"  `_KNOWN_FALSE` files `{probe}` under {phrase!r}, which {_TRACKER} § URGENT lacks"
        for probe, phrase in _KNOWN_FALSE.items()
        if phrase not in urgent
    ]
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
    probed = {probe for _, probe, *_ in probes}
    # Each count waits on two git processes, so the counts are asked side by side, in this job.
    joined = ("group", metered.group)
    with ThreadPoolExecutor(_PROBE_WIDTH, initializer=metered.__setattr__, initargs=joined) as pool:
        counts = list(pool.map(lambda p: _probe_count(p[2], p[3]), probes))
    for (rel, probe, _pattern, _where, op, bound), count in zip(probes, counts, strict=True):
        if isinstance(count, str):
            failures.append(f"  {rel}: `{probe}` cannot run: {count}")
            continue
        limit = int(bound)
        holds = {"==": count == limit, "<=": count <= limit, ">=": count >= limit}[op]
        tracked = _KNOWN_FALSE.get(probe)
        if holds and tracked:
            failures.append(
                f"  {rel}: `{probe}` now holds, so {tracked!r} is done: the sentence states "
                "the invariant again and the entry leaves `_KNOWN_FALSE` and the tracker"
            )
        elif not holds and not tracked:
            failures.append(f"  {rel}: `{probe}` counts {count}, so the sentence beside it is false")
    failures += [f"  `_KNOWN_FALSE` names a probe no doc carries: `{p}`" for p in _KNOWN_FALSE.keys() - probed]
    if failures:
        return 1, "a doc claim the tree does not keep:\n" + "\n".join(failures)
    return 0, ""
