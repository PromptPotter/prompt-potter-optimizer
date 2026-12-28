"""What the next change costs, counted — and the ceiling that holds each row where it stands.

    python scripts/complexity_ledger.py            # print the ledger
    python scripts/complexity_ledger.py --check    # the gate's `surface-ledger` check
    python scripts/complexity_ledger.py --rebaseline   # each ceiling to its count: the lander's, at a landing

A row fails only where it rose above its count at the merge-base with the line the branch was cut
from (``processes.py::branch_base``, as ``gate.py --changed`` reads it), counted by
that commit's own script over its own tree, so a fall edits nothing and slack a cut left can't be
refilled. A raise edits its ``BASELINE`` row, the ceiling it may reach, with a written reason in the
COMMIT BODY (root ``CLAUDE.md`` § Working).

A script and not a module of the package: it counts every layer, the suite and the generated
contract beside them, none of which an installed wheel carries.

Every row is a fold over each counted file's facts, and a file is read once per content: its facts
are kept in the clone's cache by its path and git blob id (`Facts`), so a file any tree held before
is never read again, and a kept fact folds as a fresh one does.
"""

import ast
import collections
import contextlib
import functools
import hashlib
import importlib
import inspect
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import typing
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any

from gatehouse.layering import Walked, ladder, ladder_knots, piece_pairs, pieces, plugin_files, without_code
from gatehouse.surface_ledger import SURFACE_LEDGER_READS
from processes import REPO, SURFACE_LEDGER, branch_base, clone_cache, clone_root, exclusive, git, replace_changed, run

from promptpotter.shared.import_walk import import_statements, package_modules, resolved

# The ceiling each row's last raise declared; a row that never rose past it in this branch ignores it.
BASELINE = {
    # Lines of the package's own Python: a change removes more than it adds (operator, 2026-11-13),
    # judged, not counted (2026-11-14): a raise names the substance its lines carry.
    "package_lines": 110208,
    # `model_copy(update=…)` calls: each a copy `StrictModel.model_copy` revalidates, keys no rename sees.
    "model_copy_updates": 123,
    # The `__init__.py` files that re-export names instead of staying empty.
    "reexport_shims": 0,
    # Campaign-config knobs, plus the node knobs each optimizer member declares.
    "config_leaf_fields": 108,
    # `Settings` fields — what the environment can set.
    "settings_env": 37,
    # Parameters annotated `Any`.
    "any_params": 29,
    # `dict[str, Any]` maps declared in `domain/`.
    "domain_any_maps": 51,
    # Models that opt out of `StrictModel`'s `extra="forbid"`.
    "models_lax": 12,
    # Injections the optimizers' members price — each a block an optimizer prompt can carry.
    "injections": 22,
    # Escalation rules, priced the same way: every cause a layer above L1 fires on.
    "escalation_rules": 6,
    # Function-local imports of the package's own modules. The bare invocation's first-run check
    # is an application read, and `--help` loads no use case, so it is named as a string in `main()`,
    # as is the account the terminal door opens and hands each verb (`args.stores`), and the release
    # line the welcome, `new` and `resume` say on entry (`_say_release`).
    "deferred_imports": 9,
    # `TYPE_CHECKING` imports on a file-level import cycle: a knot hidden, not cut (`_type_cycles`).
    "type_cycles": 0,
    # Imports against the import ladder (`gatehouse/layering.py::_LADDER`), a member's past its fence among them;
    # `--edges` prints each under the knot that holds it.
    "ladder_edges": 7,
    # Imports against the seven pieces' order (`gatehouse/layering.py::_PIECES`), counted since 2026-12-09; it only
    # falls. `--edges` prints each under its pieces' pair.
    "piece_edges": 358,
    # Files naming three or more `CycleRecord` arms, each a site the next arm must reach.
    "p_record": 14,
    # The arms each file naming most of them leaves out: a mirror rotting raises it.
    "p_record_drift": 0,
    # Properties of the schemas a client is served (`_served`, never a request body) that no site
    # outside the declaring module reads by name, nor the config map by path (`_served_unread`).
    "p_served": 3,
    # Fields of a served or recorded model written and never read (`_unread_fields`); it only falls, to 0.
    # 1: when a coupon was granted, in `grant.json`: a survivor keeps its shape, and the book's line is what is read.
    "p_unread_fields": 1,
    # Files naming three or more `CommandKind` rows, each a site the next row must reach.
    "p_command": 13,
    # The rows each file naming most of them leaves out.
    "p_command_drift": 0,
    # What every optimizer member is handed: `NodeContext`'s public members, inherited ones included,
    # and the public members of each object one of its properties exposes.
    "p_member": 13,
    # What a member may declare beyond it: each `CycleRead` kind counted as `p_member` is.
    "p_reads": 280,
    # `tests/**/test_*.py` — `tests/CLAUDE.md` names each tier and what a file in it owns.
    "test_files": 84,
    # Every line of test code (the suite with its helpers, and vitest) and every fact it states:
    # the default is no test (`tests/CLAUDE.md` § When a test exists), so a raise names its admitted loss.
    "test_lines": 16738,
    "test_facts": 234,
    # Test functions over 150 lines across them: each holds one fact (`tests/CLAUDE.md`).
    "test_functions_over_150": 0,
    # Top-level class names the package defines twice, private ones included: one name, two things.
    "class_names_twice": 0,
}

_PACKAGE = "promptpotter/"
_DOMAIN = f"{_PACKAGE}domain/"

# ``assets/`` is install DATA the package reads, never code it imports — the optimizer
# manifest, the exported dashboard, the benchmark dataset definitions.
_ASSETS = f"{_PACKAGE}assets/"

# The suite's shape (`tests/CLAUDE.md`): prose alone let four files land in one arc against it.
_TESTS = "tests/"
# A vitest fact: `it(`, `test(`, or a table's `it.each`.
_TS_FACT = re.compile(r"^\s*(?:it|test)(?:\.each)?[(`]", re.MULTILINE)

# What the browser is OFFERED — every property of every schema in the generated contract, so the
# roster is the app's own answer and not a hand-kept list.
CONTRACT = "docs/specs/openapi.generated.json"

# The view builders that render only the terminal's lines: the model one hands the printer that walks
# any model whole (`primitives.py::served_lines`) is read field by field (`_walked_fields`).
_TERMINAL_VIEWS = tuple(f"{_PACKAGE}application/views/render/{name}.py" for name in ("answers", "maintenance"))


def _listed(root: Path) -> dict[str, list[str]]:
    """What the ledger counts in the tree at *root*, by what it reads each one for, each list in its
    glob's order: a model's bases fold last-writer-wins across files (`_source_counts`)."""
    package, assets, webapp = root / _PACKAGE, root / _ASSETS, root / "webapp"
    stowaways = sorted(assets.rglob("*.py")) if assets.is_dir() else []
    assert not stowaways, (
        f"Python files under {assets.name}/ are excluded from every ledger count, so "
        f"these are uncounted surface: {[str(p.relative_to(package)) for p in stowaways]}. "
        "assets/ is install DATA — move code into the package proper, or out of the dataset "
        "that staged it."
    )

    def named(paths: Iterable[Path]) -> list[str]:
        return [p.relative_to(root).as_posix() for p in paths]

    return {
        "package": named(p for p in package.rglob("*.py") if assets not in p.parents),
        "scripts": named((root / "scripts").glob("*.py")),
        # With the package and the scripts, where a change lands by hand: the webapp's production
        # source. A test, a prose doc and a generated file are no such site.
        "browser": named(
            p
            for counted in SURFACE_LEDGER_READS
            if counted.startswith("webapp/")
            for p in (root / counted).rglob("*")
            if p.suffix in (".ts", ".tsx")
            and ".generated." not in p.name
            and not any("test" in part for part in p.relative_to(webapp).parts)
        ),
        "tests": named(sorted((root / _TESTS).rglob("test_*.py"))),
        # Every line a test costs, its helpers included: the suite's own files and the webapp's vitest.
        "test_code": named(
            sorted(
                [
                    *(root / _TESTS).rglob("*.py"),
                    *(p for counted in ("lib", "components", "app") for p in (webapp / counted).rglob("*.test.ts*")),
                ]
            )
        ),
        "contract": [CONTRACT],
    }


def _blob_id(data: bytes) -> str:
    """Git's id for *data*: a file's own where no index holds it, so a `git archive` copy's ids are
    its commit's."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def _blob_ids(root: Path) -> dict[str, str]:
    """Each counted file the index at *root* holds as the work tree does, to its blob id, read off
    the index and never off the file; none where git holds no tree at *root*."""
    code, held = git("ls-files", "-s", "-z", "--", *SURFACE_LEDGER_READS, cwd=root)
    code, moved = (code, "") if code else git("diff-files", "--name-only", "-z", cwd=root)
    if code:
        return {}
    changed = set(moved.split("\0"))
    ids: dict[str, str] = {}
    for entry in filter(None, held.split("\0")):
        meta, _, rel = entry.partition("\t")
        if rel not in changed:
            ids[rel] = meta.split()[1]
    return ids


def _counting() -> str:
    """This file less `BASELINE`: a ceiling moves no fact, and each landing rewrites them."""
    head, _, rest = Path(__file__).read_text(encoding="utf-8").partition("\nBASELINE = {\n")
    return head + rest.partition("\n}\n")[2]


def _kept_facts(store: Path) -> dict[str, Any]:
    try:
        return dict(json.loads(store.read_text(encoding="utf-8")))
    except OSError, ValueError:  # none kept yet, or a sibling's write the read met on Windows
        return {}


# Where a clone keeps them, under its cache, and the trees' worth it keeps: enough for main, a few
# worktrees and a pushed tip.
_FACTS = Path(SURFACE_LEDGER, "files.json")
_KEPT_TREES = 4
# Beside them, each merge-base's counts (`_counted_at`), the same trees' worth.
_COUNTS = Path(SURFACE_LEDGER, "counts.json")


class Facts:
    """The facts of the tree at *root*, each file read once per content: kept in *store* by the
    file's path and git blob id, under the counting code's own id, so a file any tree held before is
    never read again. A fact that reads more than its file (the module table, a roster, the files
    the ladder reads) names those in its key."""

    def __init__(self, root: Path, store: Path) -> None:
        self.root = root.resolve()
        self.listed = _listed(self.root)
        # The files this count read: a fact no kept tree held.
        self.read: set[str] = set()
        self._store = store
        self._blobs = _blob_ids(self.root)
        self._kept = _kept_facts(store)
        self._used: set[str] = set()
        self._fresh = False
        self._rels: dict[Path, str] = {}
        code = "\0".join([_counting(), self.blob(self.rel(Path(inspect.getfile(import_statements)))), sys.version])
        self._code = hashlib.sha256(code.encode()).hexdigest()[:16]

    def rel(self, path: Path) -> str:
        """*path* as the tree names it; whole, where it lies outside."""
        if path not in self._rels:
            whole = path.resolve().as_posix()
            self._rels[path] = whole.removeprefix(f"{self.root.as_posix()}/")
        return self._rels[path]

    def blob(self, rel: str) -> str:
        if rel not in self._blobs:
            self._blobs[rel] = _blob_id((self.root / rel).read_bytes())
        return self._blobs[rel]

    def kept(self, key: str, make: Callable[[], Any]) -> Any:
        """*make*'s answer, kept per *key*, which names everything it reads."""
        key = f"{self._code}\0{key}"
        if key not in self._kept:
            # Kept as JSON and read back from it, so a fresh fact folds as a kept one does.
            self._kept[key] = json.loads(json.dumps(make()))
            self._fresh = True
        self._used.add(key)
        return self._kept[key]

    def of(self, kind: str, rel: str, read: Callable[[Path], Any], context: str = "") -> Any:
        """*read*'s *kind* of fact about the file at *rel*, kept per its content and *context*."""

        def made() -> Any:
            self.read.add(rel)
            return read(self.root / rel)

        return self.kept("\0".join((kind, rel, self.blob(rel), context)), made)

    def keep(self) -> None:
        """This count's facts filed as the newest, beside the newest others', `_KEPT_TREES` trees'
        worth in all; a count that read nothing writes nothing."""
        if not self._fresh:
            return
        self._store.parent.mkdir(parents=True, exist_ok=True)
        with exclusive(self._store.with_name(f"{self._store.name}.lock")):
            held = {k: v for k, v in _kept_facts(self._store).items() if k not in self._used}
            held.update((key, self._kept[key]) for key in self._used)
            newest = list(held.items())[-_KEPT_TREES * len(self._used) :]
            replace_changed(self._store, json.dumps(dict(newest)))


def _facts(rel: str, path: Path) -> dict[str, Any]:
    """What one counted file holds, read in one parse and one walk: the contract's schemas, or the
    names a site reads and, in the package, a module's counts besides."""
    text = path.read_text(encoding="utf-8")
    if rel == CONTRACT:
        contract = json.loads(text)
        schemas = contract["components"]["schemas"]
        return {
            "schemas": {name: list(s.get("properties", {})) for name, s in schemas.items()},
            "served": _served(contract),
        }
    if not rel.endswith(".py"):
        return _browser_reads(rel, text)
    nodes = list(_nodes(tree := ast.parse(text)))
    facts: dict[str, Any] = _python_reads(node for node, _ in nodes)
    return facts | _source_facts(rel, text, tree, nodes) if rel.startswith(_PACKAGE) else facts


def _test_cost(path: Path) -> dict[str, int]:
    """What one test file costs: its lines, the facts it states (`tests/CLAUDE.md` § When a test exists), and
    how many of them pass 150 lines."""
    text = path.read_text(encoding="utf-8")
    lines = len(text.splitlines())
    if path.suffix != ".py":
        return {"lines": lines, "facts": len(_TS_FACT.findall(text)), "over_150": 0}
    facts = [n for n in ast.walk(ast.parse(text)) if isinstance(n, _Function) and n.name.startswith("test_")]
    long = sum(n.end_lineno is not None and n.end_lineno - n.lineno >= 150 for n in facts)
    return {"lines": lines, "facts": len(facts), "over_150": long}


class _Spelling(typing.NamedTuple):
    """A roster entry by NAME, then as a quoted string."""

    names: tuple[str, ...]
    literal: str
    named: re.Pattern[str]
    quoted: re.Pattern[str]


def _spelled(literal: str, *identifiers: str) -> _Spelling:
    named = re.compile("|".join(rf"\b{re.escape(name)}\b" for name in identifiers))
    return _Spelling(identifiers, literal, named, re.compile(rf"[\"']{re.escape(literal)}[\"']"))


# Three entries named make a file a site the roster's next entry must reach.
_ENUMERATES = 3


# A projection's `_handle_*` table and a fold's declared kinds (`records: ClassVar[RecordClasses]`)
# each read their own subset, which `read_model.py::LedgerIndex.check_every_arm_read` holds whole:
# a file dispatching by kind enumerates the roster, never mirrors it.
_DISPATCHES = re.compile(r"def _handle_\w+\(|^\s+records: ClassVar\[RecordClasses\]", re.MULTILINE)


def _enumerated(text: str, roster: list[_Spelling]) -> list[int]:
    """Whether *text* enumerates *roster*, and the entries it leaves out. A file naming more than
    half the roster mirrors it; one naming fewer, or dispatching by kind (`_DISPATCHES`), reads its
    subset, so leaves out nothing. A quoted value is often a common word, so it counts only inside
    a file that already enumerates by name. A pattern matches only where its plain spelling stands,
    which `in` finds far faster than the pattern's scan."""
    named = [any(n in text for n in s.names) and bool(s.named.search(text)) for s in roster]
    if sum(named) < _ENUMERATES:
        return [0, 0]
    if 2 * sum(named) <= len(roster) or _DISPATCHES.search(text):
        return [1, 0]
    return [
        1,
        sum(not (hit or (s.literal in text and s.quoted.search(text))) for hit, s in zip(named, roster, strict=True)),
    ]


def _enumerations(files: Facts, sites: list[str], roster: list[_Spelling]) -> tuple[int, int]:
    """The files among *sites* enumerating *roster*, and the entries each mirror leaves out: each a
    file's fact, kept per the roster it was read against."""
    spelled = json.dumps([[s.names, s.literal] for s in roster])
    against = hashlib.sha256(spelled.encode()).hexdigest()[:16]

    def read(path: Path) -> list[int]:
        return _enumerated(path.read_text(encoding="utf-8"), roster)

    counted = [files.of("enumerated", rel, read, against) for rel in sites]
    return sum(e for e, _ in counted), sum(left for _, left in counted)


def _members_bound(cls: ast.ClassDef) -> set[str]:
    members: set[str] = set()
    for stmt in cls.body:
        if isinstance(stmt, _Function | ast.ClassDef):
            members.add(stmt.name)
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            members.add(stmt.target.id)
        elif isinstance(stmt, ast.Assign):
            members.update(t.id for t in stmt.targets if isinstance(t, ast.Name))
    members.update(
        node.attr
        for node in ast.walk(cls)
        if isinstance(node, ast.Attribute)
        and isinstance(node.ctx, ast.Store)
        and isinstance(node.value, ast.Name)
        and node.value.id == "self"
    )
    return {member for member in members if not member.startswith("_")}


def _exposed(cls: ast.ClassDef) -> list[list[Any]]:
    """Each public property and annotated attribute of *cls*, with the names its type spells."""
    exposed: list[list[Any]] = []
    for stmt in cls.body:
        if isinstance(stmt, _Function) and any(
            isinstance(d, ast.Name) and d.id == "property" for d in stmt.decorator_list
        ):
            attr, annotation = stmt.name, stmt.returns
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            attr, annotation = stmt.target.id, stmt.annotation
        else:
            continue
        if not attr.startswith("_") and annotation is not None:
            spelled = [ref.id for ref in ast.walk(annotation) if isinstance(ref, ast.Name)]
            exposed.append([attr, spelled])
    return exposed


def _classes(path: Path) -> dict[str, Any]:
    """A module's classes by qualified name, the first of a name at each depth as an import binds
    it, each with its public members and what it exposes; and the package names the module imports,
    for typing alone included, as (bound, module, name)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    classes: dict[str, list[Any]] = {}
    todo: list[tuple[str, list[ast.stmt]]] = [("", tree.body)]
    while todo:
        outer, body = todo.pop()
        for node in body:
            if isinstance(node, ast.ClassDef) and (name := outer + node.name) not in classes:
                classes[name] = [sorted(_members_bound(node)), _exposed(node)]
                todo.append((f"{name}.", node.body))
    imported = [
        [alias.asname or alias.name, node.module, alias.name]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module and not node.level
        for alias in node.names
        if node.module.startswith("promptpotter")
    ]
    return {"classes": classes, "imported": imported}


def _module_classes(files: Facts, cls: type) -> dict[str, Any]:
    held: dict[str, Any] = files.of("classes", files.rel(Path(inspect.getfile(cls))), _classes)
    return held


def _public_surface(files: Facts, cls: type) -> set[str]:
    """The public names *cls* answers to: its own and every package class's it inherits, less
    pydantic's own API, which a package override (`StrictModel.model_copy`) only re-types."""
    from pydantic import BaseModel

    return {
        member
        for klass in cls.__mro__
        if klass.__module__.startswith("promptpotter")
        for member in _module_classes(files, klass)["classes"][klass.__qualname__][0]
        if member not in vars(BaseModel)
    }


def _count_handed(files: Facts, cls: type) -> int:
    """*cls*'s public surface, and the public surface of each package class a public property or
    annotated attribute exposes — a member reaches through one as it reaches the context itself."""
    module = _module_classes(files, cls)
    names = {bound: getattr(importlib.import_module(source), name) for bound, source, name in module["imported"]}
    handed = set(_public_surface(files, cls))
    for attr, spelled in module["classes"][cls.__qualname__][1]:
        for ref in spelled:
            sub = names.get(ref)
            if isinstance(sub, type) and sub.__module__.startswith("promptpotter"):
                handed |= {f"{attr}.{member}" for member in _public_surface(files, sub)}
    return len(handed)


# A `type` / `interface` declaration's keys declare a shape and read nothing. Its body opens on
# `=`, `<`, `{` or `extends`: an import's `type X,` specifier is no declaration, and read as one
# it swallows the code after it up to the next `;` at depth zero.
_TYPE_DECLARATION = re.compile(
    r"^[ \t]*(?:export\s+)?(?:declare\s+)?(interface|type)\s+\w+(?=\s*(?:[=<{]|extends\b))", re.MULTILINE
)
# A quoted string, kept, so a `//` inside one opens no comment; else a comment.
_COMMENT = re.compile(r"(\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|//[^\n]*|/\*.*?\*/", re.DOTALL)
# A property read, never one assigned; then destructured: a binding's pattern, or a parameter's.
_READ = re.compile(r"\.(\w+)\b(?!\s*=(?![=>]))|\[[\"'](\w+)[\"']\](?!\s*=(?![=>]))")
_DESTRUCTURED = re.compile(
    r"\b(?:const|let|var)\s*\{([^{}]*)\}\s*(?::[^=;]*)?=(?![=>])"
    r"|\(\s*\{([^{}]*)\}\s*(?::[^(){};]*)?\)\s*(?:=>|\{|:)"
)


def _without_types(text: str) -> str:
    kept: list[str] = []
    end = 0
    for match in _TYPE_DECLARATION.finditer(text):
        if match.start() < end:
            continue
        kept.append(text[end : match.start()])
        depth, end = 0, match.end()
        while end < len(text):
            char = text[end]
            end += 1
            if char in "{([":
                depth += 1
            elif char in "})]":
                depth -= 1
                if not depth and match[1] == "interface":
                    break
            elif char == ";" and not depth:
                break
    kept.append(text[end:])
    return "".join(kept)


def _browser_reads(rel: str, text: str) -> dict[str, list[str]]:
    """The names a browser site reads: as a property (`.name`, `["name"]`) or destructured; prose (a
    comment, a sentence) and a type declaration's keys read nothing."""
    code = _COMMENT.sub(lambda m: m[1] or " ", text)
    code = _without_types(code) if rel.endswith((".ts", ".tsx")) else code
    destructured = (e for groups in _DESTRUCTURED.findall(code) for e in "".join(groups).split(","))
    return {
        "reads": sorted({name for match in _READ.findall(code) for name in match if name}),
        "destructured": sorted({m[1] for e in destructured if (m := re.match(r"\s*(\w+)", e))}),
        "keywords": [],
    }


def _python_reads(nodes: Iterable[ast.AST]) -> dict[str, list[str]]:
    """The names a Python site reads: as a property, a string key, or a class pattern's keyword."""
    reads: set[str] = set()
    keywords: set[str] = set()
    for node in nodes:
        match node:
            case ast.Attribute(attr=name, ctx=ast.Load()):
                reads.add(name)
            case ast.Subscript(slice=ast.Constant(value=str(name)), ctx=ast.Load()):
                reads.add(name)
            case ast.MatchClass(kwd_attrs=names):
                keywords.update(names)
    return {"reads": sorted(reads), "destructured": [], "keywords": sorted(keywords)}


_WAYS = ("reads", "destructured", "keywords")


def _readers(sites: dict[str, dict[str, Any]]) -> dict[str, set[str]]:
    """Each name, by the sites that read it (`.name`, `["name"]`, a destructured binding, a class
    pattern's keyword); a whole-object dump (`JSON.stringify`, a copy button) reads nothing here."""
    readers: collections.defaultdict[str, set[str]] = collections.defaultdict(set)
    for rel, facts in sites.items():
        for name in (name for way in _WAYS for name in facts[way]):
            readers[name].add(rel)
    return readers


def _served_unread(readers: dict[str, set[str]], package: dict[str, dict[str, Any]], contract: dict[str, Any]) -> int:
    """A served schema's properties no site outside its declaring module reads, by NAME, not by
    schema (a name read on any type counts on every schema declaring it), nor the config map by path
    (`_knob_names`), nor a `_READ_UNSEEN` door; a property whose word `<prop>_text` on the same schema
    is read outside is read through it."""
    declaring: collections.defaultdict[str, set[str]] = collections.defaultdict(set)
    for rel, facts in package.items():
        for name in facts["classes"]:
            declaring[name].add(rel)
    knobs = _knob_names()
    schemas = contract["schemas"]

    def read(name: str, prop: str) -> bool:
        return bool(readers.get(prop, set()) - declaring[name])

    return sum(
        prop not in knobs
        and (name, prop) not in _READ_UNSEEN
        and not read(name, prop)
        and not (f"{prop}_text" in schemas[name] and read(name, f"{prop}_text"))
        for name in contract["served"]
        for prop in schemas[name]
    )


_SCHEMA_REF = "#/components/schemas/"


def _served(contract: dict[str, Any]) -> list[str]:
    """The schemas a client is SERVED: each an operation answers with (any part of it but its
    request body) or no `$ref` names (a stream frame), and every schema those reach."""
    schemas = contract["components"]["schemas"]

    def refs(node: object) -> Iterator[str]:
        if isinstance(node, dict):
            if isinstance(ref := node.get("$ref"), str) and ref.startswith(_SCHEMA_REF):
                yield ref.removeprefix(_SCHEMA_REF)
            for value in node.values():
                yield from refs(value)
        elif isinstance(node, list):
            for value in node:
                yield from refs(value)

    answers = [
        {part: v for part, v in op.items() if part != "requestBody"}
        for item in contract.get("paths", {}).values()
        for op in item.values()
        if isinstance(op, dict)
    ]
    todo = [*refs(answers), *(set(schemas) - set(refs(contract)))]
    served: set[str] = set()
    while todo:
        if (name := todo.pop()) in schemas and name not in served:
            served.add(name)
            todo.extend(refs(schemas[name]))
    return sorted(served)


def _knob_names() -> set[str]:
    """What the config map reads by PATH, never by name: each knob path's names, and every field of
    a model a knob holds whole."""
    from promptpotter.application.config_map import KNOBS

    names = {name for path in KNOBS for name in path}
    held = [decl.annotation for decl in KNOBS.values()]
    return names | {name for model in _models_within(held) for name in model.model_fields}


def _models_within(held: Iterable[object]) -> list[Any]:
    """Every model in *held* (models or annotations) and every model nested in their fields."""
    import pydantic

    seen: dict[type, None] = {}
    stack = list(held)
    while stack:
        item = stack.pop()
        if isinstance(item, type) and issubclass(item, pydantic.BaseModel):
            if item not in seen:
                seen[item] = None
                stack.extend(info.annotation for info in item.model_fields.values())
        else:
            stack.extend(typing.get_args(getattr(item, "__value__", item)))
    return list(seen)


# A stamp says when a line or a file landed: read by a person off the file, never by code.
_STAMPS = frozenset({"timestamp", "at", "created_at", "updated_at"})


def _declared_fields(schemas: dict[str, list[str]], recorded: list[object]) -> set[tuple[str, str]]:
    """Every field of a served model (a contract schema) or a recorded one (a ledger arm and
    every model nested in it), as (model, field)."""
    declared = {(name, prop) for name, props in schemas.items() for prop in props}
    return declared | {(m.__name__, name) for m in _models_within(recorded) for name in m.model_fields}


def _recorded_models() -> list[object]:
    """What lands on disk: every data-root row's model, a ledger's arms among them."""
    from pydantic import TypeAdapter

    from promptpotter.domain.kinds import KindTable
    from promptpotter.infrastructure.data_root import KINDS
    from promptpotter.infrastructure.store.file_kinds import FoldedLines, Parsed

    models: list[object] = []
    for kind in KINDS:
        match kind.shape:
            case TypeAdapter():
                models.append(kind.shape._type)
            case Parsed(model=KindTable() as table) | FoldedLines(model=KindTable() as table):
                models.extend(table.registered().values())
            case Parsed(model=model) | FoldedLines(model=model):
                models.append(model)
    return models


# Read by a door no name match sees, each named: a mark is a reader, never an exemption.
_READ_UNSEEN: dict[tuple[str, str], str] = {
    ("VerifySaturated", "already_measured"): "its sentence, `command_effects.py::VERIFY_WORDS`",
    ("ErrorRecord", "traceback"): "the operator, reading the ledger line",
    ("MemberAddress", "pass_role"): "`scoring/paired.py::RoundPairs.read`'s address equality",
    ("Coverage", "shared"): "`paired_reading.py::ReadPair`'s refusal of a pair past its set",
    ("CycleFinal", "result_prompt_fields"): "`offline_run.py::INDEX`, by its dotted path",
    ("Evidence", "power"): "its sentences, `evidence/read.py::_said`",
    ("UnreadPair", "ranked_by"): "its sentence, `paired_reading.py::UnreadPair.decided_text`",
    ("SpendRow", "incurred_unpriced_parts"): "its sentence, `spend_rows.py::SpendRow.incurred_usd_text`",
    ("MeteredSpend", "counted_usd"): "its sentence, `spend_rows.py::MeteredSpend.buckets_line`",
    ("PromptExport", "artifact_version"): "`export.py::parse_prompt_export`, by `raw.get`",
    ("LineageEntity", "was_derived_from"): "a reader of `export.json`, as PROV-O's `wasDerivedFrom`",
    ("LineageEntity", "was_generated_by"): "a reader of `export.json`, as PROV-O's `wasGeneratedBy`",
    ("PipelineViewEdge", "from_"): "the browser, as its alias `from` (`PipelineFlow.tsx`)",
    **{
        ("OptimizerPromptTemplate", f): "`optimizer_template.py::prompt_fields`, by its roster"
        for f in ("persona", "task_intent", "thinking_style")
    },
}


def _walked_fields(sites: dict[str, dict[str, Any]]) -> set[tuple[str, str]]:
    """Every field of each model a terminal view walks whole (`served_lines`), and of every model
    nested in it, as (model, field): the model such a view function takes is read field by field."""
    from pydantic import BaseModel

    taken: list[object] = []
    for rel in _TERMINAL_VIEWS:
        if rel in sites:
            module = importlib.import_module(rel.removesuffix(".py").replace("/", "."))
            for fn in vars(module).values():
                if inspect.isfunction(fn) and "served_lines" in fn.__code__.co_names:
                    hints = typing.get_type_hints(fn)
                    taken += [t for t in hints.values() if isinstance(t, type) and issubclass(t, BaseModel)]
    return {(m.__name__, name) for m in _models_within(taken) for name in m.model_fields}


def _unread_fields(
    sites: dict[str, dict[str, Any]], schemas: dict[str, list[str]], recorded: list[object]
) -> list[tuple[str, str]]:
    """A declared field no production code reads by name (`.field`, `["field"]`, a destructured
    binding, a class pattern's keyword) nor a terminal view walks whole (`_walked_fields`), no stamp
    and no `_READ_UNSEEN` door: written and never read."""
    read = {name for facts in sites.values() for way in _WAYS for name in facts[way]}
    walked = _walked_fields(sites)
    return sorted(
        (model, name)
        for model, name in _declared_fields(schemas, recorded)
        if name not in read and name not in _STAMPS and (model, name) not in walked.union(_READ_UNSEEN)
    )


_Function = ast.FunctionDef | ast.AsyncFunctionDef


def _nodes(tree: ast.AST) -> Iterator[tuple[ast.AST, int]]:
    """Every node of *tree* with the number of functions enclosing it, in ``ast.walk``'s order."""
    todo: list[tuple[ast.AST, int]] = [(tree, 0)]
    for node, depth in todo:
        yield node, depth
        inside = depth + isinstance(node, _Function)
        todo.extend((child, inside) for child in ast.iter_child_nodes(node))


def _is_bare_any(annotation: ast.expr) -> bool:
    """``Any`` or ``Any | None``. Not a mypy flag: ``disallow_any_explicit`` rejects an honest
    ``dict[str, Any]`` just as hard, and ``warn_return_any`` cannot see a param at all — an
    ``Any`` IS a complete annotation."""
    if isinstance(annotation, ast.BinOp) and isinstance(annotation.op, ast.BitOr):
        right = annotation.right
        if not (isinstance(right, ast.Constant) and right.value is None):
            return False
        annotation = annotation.left
    return isinstance(annotation, ast.Name) and annotation.id == "Any"


_ANY_MAPS = ("dict[str, Any]", "Mapping[str, Any]")


def _declared_extra(model: ast.ClassDef) -> str | None:
    extra: str | None = None
    for stmt in model.body:
        if not isinstance(stmt, ast.Assign) or not any(
            isinstance(t, ast.Name) and t.id == "model_config" for t in stmt.targets
        ):
            continue
        value = stmt.value
        keys: dict[object, ast.expr] = {}
        if isinstance(value, ast.Call):
            keys = {kw.arg: kw.value for kw in value.keywords if kw.arg}
        elif isinstance(value, ast.Dict):
            keys = {k.value: v for k, v in zip(value.keys, value.values, strict=True) if isinstance(k, ast.Constant)}
        node_extra = keys.get("extra")
        if isinstance(node_extra, ast.Constant):
            extra = str(node_extra.value)
    return extra


def _count_lax_models(bases: dict[str, list[str]], declared: dict[str, str | None]) -> int:
    """Models that do NOT end up ``extra="forbid"`` — Pydantic's default returns a valid-looking
    instance from a misspelled keyword. AST, not import: eager package init makes import order a
    hazard."""

    def is_model(name: str, seen: frozenset[str] = frozenset()) -> bool:
        if name == "BaseModel":
            return True
        if name in seen or name not in bases:
            return False
        return any(is_model(b, seen | {name}) for b in bases[name])

    def effective_extra(name: str, seen: frozenset[str] = frozenset()) -> str | None:
        if name in seen or name not in bases:
            return None
        if declared.get(name):
            return declared[name]
        for base in bases[name]:
            found = effective_extra(base, seen | {name})
            if found:
                return found
        return None

    return sum(1 for name in bases if name != "BaseModel" and is_model(name) and effective_extra(name) != "forbid")


# A function-local import of our OWN package, `importlib.import_module` included unless its
# argument is a literal naming another package. Sanctioned for one reason, which the import must
# declare: it gates an optional extra, so hoisting it would make the core un-importable without
# that extra (docs/decisions.md § 0006). Mark those `# extras: <name>` on the import line or the one above; the
# rest are debt and count here. Why startup and cycles do not excuse one:
# `docs/developer/conventions.md` § Code shape.
_EXTRAS_MARKER = "# extras:"


def _imports_own_package(node: ast.AST) -> typing.TypeGuard[ast.stmt | ast.expr]:
    if isinstance(node, ast.ImportFrom):
        return (node.module or "").startswith("promptpotter")
    if isinstance(node, ast.Import):
        return any(a.name.startswith("promptpotter") for a in node.names)
    if not (isinstance(node, ast.Call) and node.args):
        return False
    func = node.func
    name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
    if name != "import_module":
        return False
    target = node.args[0]
    return not (isinstance(target, ast.Constant) and isinstance(target.value, str)) or (
        target.value.startswith("promptpotter")
    )


def _is_copy_update(call: ast.Call) -> bool:
    func = call.func
    named = isinstance(func, ast.Attribute) and func.attr == "model_copy"
    return named and any(kw.arg == "update" for kw in call.keywords)


def _source_facts(rel: str, text: str, tree: ast.Module, nodes: list[tuple[ast.AST, int]]) -> dict[str, Any]:
    """A module's counts, off its one walk (`_nodes`).

    A deferred import counts once per function enclosing it, so a closure's import is charged to
    the closure and to the function that holds it. ``domain_any_maps`` is scoped to ``domain/``
    because package-wide the shape is mostly the backend's own runtime-keyed overlay, and a count
    that flags what nobody may fix gets muted."""
    in_domain = rel.startswith(_DOMAIN)
    lines = text.splitlines()
    any_params = any_maps = deferred = copies = 0
    models: list[list[Any]] = []
    for node, depth in nodes:
        if isinstance(node, _Function):
            args = node.args
            annotations = [a.annotation for a in args.posonlyargs + args.args + args.kwonlyargs]
            any_params += sum(ann is not None and _is_bare_any(ann) for ann in annotations)
            if in_domain:
                any_maps += sum(
                    ann is not None and any(s in ast.unparse(ann) for s in _ANY_MAPS)
                    for ann in (*annotations, node.returns)
                )
        elif isinstance(node, ast.Call):
            copies += _is_copy_update(node)
        elif isinstance(node, ast.ClassDef):
            if names := [b.id for b in node.bases if isinstance(b, ast.Name)]:
                models.append([node.name, names, _declared_extra(node)])
        if depth and _imports_own_package(node):
            context = lines[max(0, node.lineno - 2) : node.end_lineno or node.lineno]
            deferred += depth * (not any(_EXTRAS_MARKER in line for line in context))
    return {
        "lines": len(lines),
        "copies": copies,
        "any_params": any_params,
        "any_maps": any_maps,
        "deferred": deferred,
        "models": models,
        "classes": [s.name for s in tree.body if isinstance(s, ast.ClassDef)],
        "unread_imports": _unread_imports(tree) if rel.endswith("/__init__.py") else [],
    }


def _source_counts(root: Path, modules: dict[str, dict[str, Any]]) -> dict[str, int]:
    """The counts read off the package's source, folded over its modules' facts."""
    bases: dict[str, list[str]] = {}
    declared: dict[str, str | None] = {}
    classes: collections.Counter[str] = collections.Counter()
    for facts in modules.values():
        for name, named_bases, extra in facts["models"]:
            bases[name], declared[name] = named_bases, extra
        classes.update(facts["classes"])

    def total(count: str) -> int:
        return sum(facts[count] for facts in modules.values())

    return {
        "package_lines": total("lines"),
        "model_copy_updates": total("copies"),
        "reexport_shims": sum(
            _is_reexport_shim(root, root / rel, facts["unread_imports"])
            for rel, facts in modules.items()
            if rel.endswith("/__init__.py")
        ),
        "any_params": total("any_params"),
        "domain_any_maps": total("any_maps"),
        "models_lax": _count_lax_models(bases, declared),
        "deferred_imports": total("deferred"),
        "class_names_twice": sum(n > 1 for n in classes.values()),
    }


def _imports(files: Facts) -> dict[str, list[list[Any]]]:
    """Each package module's import statements, as the files each names and whether it sits under
    ``TYPE_CHECKING``: each file's raw statements kept by its blob alone, resolved here over the module
    table, so an added file re-reads no other file's imports."""
    modules = package_modules(files.root)
    return {rel: _resolved(files, rel, modules) for rel in files.listed["package"]}


def _resolved(files: Facts, rel: str, modules: dict[str, str]) -> list[list[Any]]:
    """*rel*'s import statements as the package files each names, off its raw ones kept by blob."""

    def read(path: Path) -> list[list[Any]]:
        return [[named, typed] for named, typed in import_statements(path)]

    return [[sorted(named), typed] for named, typed in resolved(files.of("imports", rel, read), modules)]


def _type_cycles(statements: dict[str, list[list[Any]]]) -> int:
    """``TYPE_CHECKING`` imports lying on a file-level import cycle: each a knot the type-only
    block hides rather than cuts, so the layering it crosses is fictional at runtime."""
    edges = {rel: {t for files, _ in found for t in files} for rel, found in statements.items()}

    @functools.cache
    def reached(start: str) -> frozenset[str]:
        """Every file *start* reaches through one import or more."""
        seen: set[str] = set()
        todo = [start]
        while todo:
            for nxt in edges.get(todo.pop(), ()):
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
        return frozenset(seen)

    return sum(
        any(rel in reached(t) for t in files if t != rel)
        for rel, found in statements.items()
        for files, typed in found
        if typed
    )


def _walked(files: Facts, statements: dict[str, list[list[Any]]]) -> Walked:
    """What `gatehouse/layering.py` reads, off the kept facts: the package's imports, its `__init__.py`
    files holding no code, and the example plugin's imports."""

    def named(found: list[list[Any]]) -> set[str]:
        return {t.removeprefix(_PACKAGE) for f, _ in found for t in f}

    modules = package_modules(files.root)
    inits = (rel for rel in statements if rel.endswith("/__init__.py"))
    return Walked(
        {rel.removeprefix(_PACKAGE): named(found) for rel, found in statements.items()},
        frozenset(rel.removeprefix(_PACKAGE) for rel in inits if files.of("bare", rel, without_code)),
        {rel: named(_resolved(files, rel, modules)) for rel in sorted(map(files.rel, plugin_files(files.root)))},
    )


def _edges_against(files: Facts, walk: Walked, order: Callable[[Walked], tuple[Any, ...]]) -> int:
    """The edges *order* (`gatehouse/layering.py::ladder` or `::pieces`) counts against it, its last
    answer, kept per what it reads (*walk*) and the gate's own code."""
    gate = files.blob(files.rel(Path(inspect.getfile(order))))
    held = json.dumps([sorted((k, sorted(v)) for k, v in d.items()) for d in (walk.imports, walk.plugin)])
    key = hashlib.sha256("\0".join([held, *sorted(walk.bare), gate]).encode()).hexdigest()
    return int(files.kept(f"{order.__name__}\0{key}", lambda: len(order(walk)[-1])))


def _unread_imports(tree: ast.Module) -> list[list[Any]]:
    """Each module-level ``from … import`` binding the body never reads, as its level, module and
    name: imported to be imported from HERE, unless it is a module (`_is_reexport_shim`)."""
    read = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    return [
        [stmt.level, stmt.module or "", alias.name]
        for stmt in tree.body
        if isinstance(stmt, ast.ImportFrom)
        for alias in stmt.names
        if (alias.asname or alias.name) not in read
    ]


def _is_reexport_shim(root: Path, init_file: Path, unread: list[list[Any]]) -> bool:
    """A binding the body never reads that is no module is there to be imported from HERE. A
    submodule imported for its registration is not."""
    for level, module, name in unread:
        # `from . import x` is relative to the package this `__init__.py` is.
        base = init_file.parents[level - 1] if level else root
        home = base.joinpath(*module.split("."))
        if not ((home / f"{name}.py").is_file() or (home / name).is_dir()):
            return True
    return False


def member_knob_count() -> int:
    """Every registered member's knob leaves — what the config-leaf row adds to ``KNOBS``."""
    from promptpotter.application.config_map import knob_decls
    from promptpotter.application.optimizer_contract import NODE_MEMBERS

    return sum(len(knob_decls(m.knobs)) for m in NODE_MEMBERS.table.values())


def compute_ledger(files: Facts) -> dict[str, int]:
    from promptpotter.application.config_map import KNOBS
    from promptpotter.application.maintenance.landing import complete_registries
    from promptpotter.application.optimizer_contract import NODE_MEMBERS, CycleRead, NodeContext
    from promptpotter.config.settings import Settings
    from promptpotter.domain.command_payloads import PAYLOAD_MODELS
    from promptpotter.domain.record_kinds import RECORDS

    complete_registries()
    root, listed = files.root, files.listed

    def facts(rel: str) -> dict[str, Any]:
        held: dict[str, Any] = files.of("facts", rel, functools.partial(_facts, rel))
        return held

    package = {rel: facts(rel) for rel in listed["package"]}
    sites = {**package, **{rel: facts(rel) for rel in (*listed["scripts"], *listed["browser"])}}
    source = _source_counts(root, package)
    (contract,) = (facts(rel) for rel in listed["contract"])
    schemas = contract["schemas"]
    arms = RECORDS.registered()
    # A module declaring arms is the roster itself, never a site the next arm must reach.
    declaring = {files.rel(Path(sys.modules[arm.__module__].__file__ or "")) for arm in arms.values()}
    records, records_left_out = _enumerations(
        files,
        [rel for rel in sites if rel not in declaring],
        [_spelled(kind, arm.__name__) for kind, arm in arms.items()],
    )
    commands, commands_left_out = _enumerations(
        files, list(sites), [_spelled(k.value, f"CommandKind.{k.name}", m.__name__) for k, m in PAYLOAD_MODELS.items()]
    )
    priced: collections.Counter[str] = collections.Counter()
    for member in NODE_MEMBERS.table.values():
        priced.update(member.priced_surface)
    imports = _imports(files)
    walk = _walked(files, imports)
    test_costs = [files.of("test_cost", rel, _test_cost) for rel in listed["test_code"]]

    return {
        "package_lines": source["package_lines"],
        "model_copy_updates": source["model_copy_updates"],
        "reexport_shims": source["reexport_shims"],
        # The overlay leaf stands for the node knobs each member declares, counted instead.
        "config_leaf_fields": len(KNOBS) - 1 + member_knob_count(),
        "settings_env": len(Settings.model_fields),
        "any_params": source["any_params"],
        "domain_any_maps": source["domain_any_maps"],
        "models_lax": source["models_lax"],
        **priced,
        "deferred_imports": source["deferred_imports"],
        "type_cycles": _type_cycles(imports),
        "ladder_edges": _edges_against(files, walk, ladder),
        "piece_edges": _edges_against(files, walk, pieces),
        "p_record": records,
        "p_record_drift": records_left_out,
        "p_served": _served_unread(_readers(sites), package, contract),
        "p_unread_fields": len(_unread_fields(sites, schemas, _recorded_models())),
        "p_command": commands,
        "p_command_drift": commands_left_out,
        "p_member": _count_handed(files, NodeContext),
        "p_reads": sum(_count_handed(files, kind) for kind in CycleRead.__subclasses__()),
        "test_files": len(listed["tests"]),
        "test_lines": sum(cost["lines"] for cost in test_costs),
        "test_facts": sum(cost["facts"] for cost in test_costs),
        "test_functions_over_150": sum(cost["over_150"] for cost in test_costs),
        "class_names_twice": source["class_names_twice"],
    }


def _format(ledger: dict[str, int], files: Facts) -> str:
    width = max(len(k) for k in ledger)
    rows = [f"  {k.ljust(width)}  {v:>6}  / {BASELINE.get(k, '-')}" for k, v in ledger.items()]
    listed = sum(map(len, files.listed.values()))
    read = f"{len(files.read)} files read of {listed} counted"
    return f"complexity ledger (count / ceiling), {read}\n" + "\n".join(rows)


# A `_format` row, which every commit's script prints.
_ROW = re.compile(r"^  (\w+)\s+(\d+)\s+/", re.MULTILINE)


def _git(*args: str) -> str:
    code, out = git(*args)
    if code:
        raise SystemExit(f"surface-ledger: git {' '.join(args)}: {out}")
    return out


def _counted_at(sha: str) -> dict[str, int]:
    """The ledger *sha*'s own script prints over *sha*'s tree, kept per sha and per counted paths in
    the clone's cache (a count over fewer paths is no count of this ledger's rows), the `_KEPT_TREES`
    newest counted or read."""
    paths = hashlib.sha256("\0".join(SURFACE_LEDGER_READS).encode()).hexdigest()[:12]
    key, store = f"{sha}-{paths}", clone_cache() / _COUNTS
    if (counts := _kept_facts(store).get(key)) is None:
        counts = _count_at(sha)
    store.parent.mkdir(parents=True, exist_ok=True)
    with exclusive(store.with_name(f"{store.name}.lock")):
        held = {k: v for k, v in _kept_facts(store).items() if k != key}
        replace_changed(store, json.dumps(dict([*held.items(), (key, counts)][-_KEPT_TREES:])))
    return dict(counts)


def _count_at(sha: str) -> dict[str, int]:
    archive = subprocess.run(
        ["git", "archive", sha, "--", *SURFACE_LEDGER_READS], cwd=REPO, capture_output=True, check=True
    )
    with tempfile.TemporaryDirectory(prefix="pp-ledger-", ignore_cleanup_errors=True) as tree:
        with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
            tar.extractall(tree, filter="data")
        # A copy in no clone keeps its own cache (`processes.py::clone_root`): handed this clone's
        # facts, *sha*'s script reads only what no tree here has counted. Without them (none kept
        # yet, or a sibling's write the copy met on Windows) it reads its whole tree.
        seeded = Path(tree, clone_cache().relative_to(clone_root()), _FACTS)
        seeded.parent.mkdir(parents=True)
        with contextlib.suppress(FileNotFoundError, PermissionError):
            shutil.copyfile(clone_cache() / _FACTS, seeded)
        code, out = run([sys.executable, "scripts/complexity_ledger.py"], Path(tree), PYTHONPATH=tree)
    if code:
        raise SystemExit(f"surface-ledger: the ledger at {sha[:12]} did not count:\n{out}")
    return {name: int(n) for name, n in _ROW.findall(out)}


def _baseline_at(sha: str) -> dict[str, int]:
    tree = ast.parse(_git("show", f"{sha}:scripts/complexity_ledger.py"))
    (value,) = (
        stmt.value
        for stmt in tree.body
        if isinstance(stmt, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BASELINE" for t in stmt.targets)
    )
    ceilings: dict[str, int] = ast.literal_eval(value)
    return ceilings


def _rebaseline(counted: dict[str, int]) -> None:
    """Each `BASELINE` ceiling rewritten to its count: the lander's, at each landing."""
    text = Path(__file__).read_text(encoding="utf-8")
    for row, count in counted.items():
        text, n = re.subn(rf'^(    "{row}": )\d+,$', rf"\g<1>{count},", text, count=1, flags=re.MULTILINE)
        assert n == 1, f"BASELINE spells no {row!r} row"
    replace_changed(Path(__file__), text)
    print(f"BASELINE rewritten to the counts of {len(counted)} rows")


def check(ledger: dict[str, int], base: dict[str, int], ceilings: dict[str, int]) -> list[str]:
    """Each row that rose above *base*, the merge-base's counts, past a ceiling this branch did not
    raise above the merge-base's *ceilings* to hold it; a row new here rose from nothing. A ceiling
    above its count is never red: each equals its count at a landing (`--rebaseline`), so a branch
    edits `BASELINE` only to raise."""
    if set(ledger) != set(BASELINE):
        moved = sorted(set(ledger) ^ set(BASELINE))
        return [f"complexity-ledger dimensions changed ({moved}); update BASELINE in this commit"]
    risen = {
        k: (v, base.get(k))
        for k, v in ledger.items()
        if (k not in base or v > base[k]) and (BASELINE[k] <= ceilings.get(k, -1) or v > BASELINE[k])
    }
    if not risen:
        return []
    return [
        "the cost of the next change grew (dimension: here vs the merge-base with the branch's line): "
        f"{risen}. Subtract instead, or raise its ceiling with a reason in the commit body."
    ]


if __name__ == "__main__":
    if "--edges" in sys.argv[1:]:
        for knot, edges in ladder_knots(ladder()[2]).items():
            print(f"{knot} ({len(edges)})", *(f"  {edge}" for edge in edges), sep="\n")
        for pair, edges in piece_pairs(pieces()[1]).items():
            print(f"{pair} ({len(edges)})", *(f"  {edge}" for edge in edges), sep="\n")
        raise SystemExit(0)
    files = Facts(REPO, clone_cache() / _FACTS)
    counted = compute_ledger(files)
    files.keep()
    if "--rebaseline" in sys.argv[1:]:
        _rebaseline(counted)
        raise SystemExit(0)
    if "--check" not in sys.argv[1:]:
        print(_format(counted, files))
        raise SystemExit(0)
    line, merge_base = branch_base()
    risen = check(counted, _counted_at(merge_base), _baseline_at(merge_base))
    if risen:
        print(
            "\n".join(risen)
            + f"\nMeasured against {line}, merge-base {merge_base[:12]}; BASELINE lives in scripts/complexity_ledger.py."
        )
        # A stale ref reads red only, for growth its line itself made: so a red, never a green, asks origin.
        tip, held = (_git("rev-parse", line), _git("ls-remote", "origin", line.removeprefix("origin/")))
        if held and held.split()[0] != tip:
            raise SystemExit(f"surface-ledger: {line} is stale, origin holds {held[:12]}: fetch.")
    raise SystemExit(bool(risen))
