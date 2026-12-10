"""The engine probes (`help-imports`, `handler-tables`, `schema-builds`, `refusal-words`): a child process asked, its answer judged."""

from processes import Outcome

from gatehouse.kit import probe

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
handler_tables = probe(_HANDLER_PROBE, _dangling_handlers)
schema_builds = probe(_SCHEMA_PROBE, _unbuilt_schemas)
refusal_words = probe(_REFUSAL_PROBE, _worded_refusals)
