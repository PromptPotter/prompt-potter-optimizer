"""The engine probes, each a child's answer judged: `help-imports` in a fresh interpreter, whose pristine
import state is its fact; `handler-tables`, `schema-builds`, `refusal-words` and the engine's
regenerators (`regenerators.py`) in the engine host, which imports the engine once for all of them."""

import contextlib
import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass

from processes import REPO, Outcome, spawned

from gatehouse.kit import probe


@dataclass(frozen=True)
class Hosted:
    """A probe the engine host answers (`EngineHost`): a script's path or code, and the judge of what it
    printed, as `kit.py::probe` judges a child's."""

    source: str
    judge: Callable[[str], Outcome]


# One interpreter answering each probe it is sent, a JSON line each way. A probe's stdout, stderr, wall
# and CPU-s are its own; a script runs as `python <script>` runs it, its `SystemExit` its exit code.
_HOST = """
import contextlib, io, json, runpy, sys, time, traceback
sys.path.insert(0, "scripts")
answers = sys.stdout
for line in sys.stdin:
    source = json.loads(line)
    out, err = io.StringIO(), io.StringIO()
    wall, cpu, rc = time.monotonic(), time.process_time(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            if source.endswith(".py"):
                sys.argv = [source]
                runpy.run_path(source, run_name="__main__")
            else:
                exec(compile(source, "<probe>", "exec"), {"__name__": "__main__"})
        except SystemExit as exc:
            if exc.code is None or isinstance(exc.code, int):
                rc = exc.code or 0
            else:
                print(exc.code, file=sys.stderr)
                rc = 1
        except BaseException:
            traceback.print_exc()
            rc = 1
    said = {"rc": rc, "out": out.getvalue(), "err": err.getvalue()}
    said |= {"wall": time.monotonic() - wall, "cpu": time.process_time() - cpu}
    answers.write(json.dumps(said) + "\\n")
    answers.flush()
"""


class EngineHost:
    """The engine host as one schedule asks it: started on the first probe asked, in the asking thread's
    metered group (`processes.py::spawned`), and ended with the schedule's use of it. A host that died
    answers its probe red and the next probe starts a fresh one, as one does after `end`."""

    def __init__(self) -> None:
        self._child: subprocess.Popen[str] | None = None
        self._opened = contextlib.ExitStack()
        # Each answered probe's CPU-s, read in the host: its own, never a share of the host's.
        self.cpu: dict[Hosted, float] = {}

    def __enter__(self) -> EngineHost:
        return self

    def __exit__(self, *_: object) -> None:
        self.end()

    def ask(self, asked: Hosted) -> Outcome:
        if self._child is None:
            self._child = self._opened.enter_context(
                spawned([sys.executable, "-X", "utf8", "-c", _HOST], REPO, fed=True, apart=True)
            )
        child = self._child
        assert child.stdin is not None and child.stdout is not None and child.stderr is not None
        try:
            child.stdin.write(json.dumps(asked.source) + "\n")
            child.stdin.flush()
            line = child.stdout.readline()
        except BrokenPipeError:
            line = ""
        if not line:
            said = child.stderr.read().strip()
            self.end()
            return 1, f"the engine host ended before answering (exit {child.returncode}):\n{said}"
        said = json.loads(line)
        self.cpu[asked] = said["cpu"]
        if said["rc"]:
            return said["rc"], (said["out"] + said["err"]).strip()
        return asked.judge(said["out"].strip())

    def end(self) -> None:
        """The host ends at the end of its input: no later probe reads a module it imported."""
        if self._child is not None and self._child.stdin is not None:
            with contextlib.suppress(BrokenPipeError):
                self._child.stdin.close()
            self._child.wait()
        self._child = None
        self._opened.close()


# Verbs name their handlers as strings (`main.py::COMMANDS`) so the parser loads no use case.
_LOADED = "loaded: "
_HELP_PROBE = f"""
import runpy, sys
sys.argv = ["promptpotter", "--help"]
try:
    runpy.run_module("promptpotter", run_name="__main__")
except SystemExit:
    pass
for name in sorted(sys.modules):
    if name.startswith("promptpotter.application"):
        print({_LOADED!r} + name)
"""


def _loaded_use_cases(out: str) -> Outcome:
    loaded = [line[len(_LOADED) :] for line in out.splitlines() if line.startswith(_LOADED)]
    if loaded:
        return 1, "`python -m promptpotter --help` imports the use-case layer:\n" + "\n".join(
            f"  {name}" for name in loaded
        )
    return 0, ""


# A handler named as a string is imported only on dispatch, so a dangling row parses and type-checks.
_HANDLER_PROBE = """
import importlib
from promptpotter.application.commands import dispatcher
from promptpotter.domain.command_payloads import PAYLOAD_MODELS
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.presentation.cli import main as cli_main
for table, package, rows in (
    ("COMMANDS", cli_main.VERB_PACKAGE, cli_main.COMMANDS),
    ("CommandKind", dispatcher._HANDLER_PACKAGE, {k.value: k.handler for k in CommandKind}),
):
    for key, target in rows.items():
        module, _, name = target.partition(":")
        try:
            resolved = callable(getattr(importlib.import_module(f"{package}.{module}"), name))
        except (ImportError, AttributeError) as exc:
            print(f"  {table}[{key!r}] -> {target}: {exc}")
        else:
            if not resolved:
                print(f"  {table}[{key!r}] -> {target}: not callable")
"""


def _dangling_handlers(out: str) -> Outcome:
    return (1, "a handler table names what does not resolve:\n" + out) if out.strip() else (0, "")


# `StrictModel` builds on first use, so a schema that cannot build raises mid-run, on the first
# record of its kind; this builds every one the package defines.
_SCHEMA_PROBE = """
import importlib, pkgutil
import promptpotter
from promptpotter.domain.strict_model import StrictModel
for info in pkgutil.walk_packages(promptpotter.__path__, "promptpotter."):
    importlib.import_module(info.name)
models, todo = set(), [StrictModel]
while todo:
    fresh = set(todo.pop().__subclasses__()) - models
    models |= fresh
    todo.extend(fresh)
for model in sorted(models, key=lambda m: f"{m.__module__}.{m.__qualname__}"):
    try:
        model.model_rebuild(force=True)
    except Exception as exc:
        print(f"  {model.__module__}.{model.__qualname__}: {exc}")
"""


def _unbuilt_schemas(out: str) -> Outcome:
    return (1, "a model's schema does not build:\n" + out) if out.strip() else (0, "")


# A refusal's sentence names no terminal verb or flag, as a stop's `next_step` does not: each
# door spells the refusal's `next_acts` (`command_kinds.py::NextAct`). The CLI's own words are its.
# Each act a stop or a refusal spells is one a door takes: its kind's payload has the field it fills,
# and validates what it sends (a stop's act is built below the payload models, so it is checked here).
_REFUSAL_PROBE = """
import ast, json, re
from pathlib import Path
from pydantic import BaseModel, TypeAdapter, ValidationError
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import PAYLOAD_MODELS
from promptpotter.presentation.cli.main import VERBS
from promptpotter.shared.errors import FileKind
def fills(model, dotted):
    for name in dotted.split("."):
        if not (isinstance(model, type) and issubclass(model, BaseModel)):
            return False
        if (held := model.model_fields.get(name)) is None:
            return False
        model = held.annotation
    return True
def takes(act):
    if act.kind is None:
        return True
    model = PAYLOAD_MODELS[act.kind]
    if act.field and not fills(model, act.field):
        return False
    try:
        for head, sent in act.payload.items():
            TypeAdapter(model.model_fields[head].annotation).validate_json(json.dumps(sent))
    except ValidationError:
        return False
    return True
words = {k.value for k in CommandKind} | {v.name for v in VERBS}
ticked, flag = re.compile(r"`+([^`]+)`+"), re.compile(r"(?<![\\w-])--[a-z]")
def names_one(text):
    if flag.search(text) or "python -m promptpotter" in text:
        return True
    return any(t.split()[0] in words for t in ticked.findall(text) if t.split())
paths = sorted(Path("promptpotter").rglob("*.py"))
def tree_of(path):
    return ast.parse(path.read_text(encoding="utf-8"))
# Two walks holding one tree at a time: the refusal classes first, then each module against them.
bases = {
    c.name: {getattr(b, "id", getattr(b, "attr", "")) for b in c.bases}
    for path in paths for c in ast.walk(tree_of(path)) if isinstance(c, ast.ClassDef)
}
refusals, grown = {"PotterError"}, True
while grown:
    fresh = {name for name, of in bases.items() if of & refusals} - refusals
    refusals |= fresh
    grown = bool(fresh)
for path in paths:
    if path.as_posix().startswith("promptpotter/presentation/cli/"):
        continue
    tree = tree_of(path)
    for owner in ast.walk(tree):
        inside = isinstance(owner, ast.ClassDef) and owner.name in refusals
        for call in ast.walk(owner) if inside or owner is tree else ():
            if not isinstance(call, ast.Call):
                continue
            name = getattr(call.func, "id", None) or getattr(call.func, "attr", "")
            if name in refusals or name == "add_note" or (inside and name == "__init__"):
                text = "".join(
                    n.value for arg in (*call.args, *(k.value for k in call.keywords))
                    for n in ast.walk(arg) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                )
                if names_one(text):
                    print(f"  {path.as_posix()}:{call.lineno}: {text[:90]!r}")
    for call in ast.walk(tree):
        if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "NextAct":
            kw = {k.arg: k.value for k in call.keywords}
            if isinstance(named := kw.get("kind"), ast.Attribute):
                kw["kind"] = ast.Constant(CommandKind[named.attr])
            # A value the call computes is left out; a constant one is checked as it is sent.
            if all(isinstance(v, ast.Constant) for a, v in kw.items() if a != "value"):
                fixed = {a: v.value for a, v in kw.items() if isinstance(v, ast.Constant)}
                try:
                    taken = takes(NextAct(**fixed))
                except ValidationError:
                    taken = False
                if not taken:
                    print(f"  {path.as_posix()}:{call.lineno}: an act no door takes")
# A file kind's remedy is a refusal's sentence too, worded once beside its acts.
for kind in FileKind:
    if names_one(kind.remedy):
        print(f"  shared/errors.py::FileKind.{kind.name}: {kind.remedy[:90]!r}")
"""


def _worded_refusals(out: str) -> Outcome:
    said = "a refusal names a verb or a flag, or offers an act no door takes:\n"
    return (1, said + out) if out.strip() else (0, "")


help_imports = probe(_HELP_PROBE, _loaded_use_cases)
handler_tables = Hosted(_HANDLER_PROBE, _dangling_handlers)
schema_builds = Hosted(_SCHEMA_PROBE, _unbuilt_schemas)
refusal_words = Hosted(_REFUSAL_PROBE, _worded_refusals)
