import dataclasses
import enum
import hashlib
import inspect
import json
import re
import sys
import textwrap
import types
import typing
from annotationlib import Format, get_annotations
from collections.abc import Sequence
from pathlib import Path

from fastapi import UploadFile
from fastapi.routing import APIRoute
from processes import replace_changed
from pydantic import BaseModel, SecretStr
from pydantic.fields import ComputedFieldInfo, FieldInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from promptpotter.application.cycle_reads import FEED_SUBJECT_HEADER, FEED_VERSIONS_HEADER
from promptpotter.application.maintenance.landing import check_every_treatment, entry_root
from promptpotter.application.read_params import PARAMS_FOR_READ
from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.domain.bank import SAMPLE_TAG_DIGITS
from promptpotter.domain.campaign import LifecycleFilter
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import PAYLOAD_MODELS
from promptpotter.domain.cycle_paths import HOP_SEP, ID_COMPONENT_PATTERN, UNIT_SEP
from promptpotter.domain.dashboard_rows import ARM_BILL_UNKNOWN
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.phases import ProducerState, RunPhase
from promptpotter.domain.pipeline_schema import SCHEMA_DESCRIPTION_PREFIX
from promptpotter.domain.records.llm_calls import REPLY_KINDS, FiledReply
from promptpotter.domain.refusal import FAILURE_KINDS, FailureKind
from promptpotter.domain.said import TONES
from promptpotter.domain.spend import LiftWord
from promptpotter.infrastructure.heartbeat import HEARTBEAT_INTERVAL_S
from promptpotter.infrastructure.run_state import RECENT_STEP_S
from promptpotter.main import API_ROUTERS, app
from promptpotter.presentation.api.routers.commands import commands_router
from promptpotter.shared.named_rows import returned
from promptpotter.shared.worded import Worded, registered


def _served_roots() -> list[typing.Any]:
    roots: list[typing.Any] = [app.router.responses["default"]["model"]]
    for mount in API_ROUTERS:
        for route in mount.routes:
            # FastAPI sets `response_model` on the instance outside `APIRoute`'s declared attributes.
            if answer := vars(route)["response_model"]:
                roots.append(answer)
    return roots


REPO = PACKAGE_ROOT.parent
_OUT_PATH = REPO / "webapp" / "lib" / "api" / "types.generated.ts"

# Each named type the roots reach, in the order first reached, held as its interface.
_EXPORTED: dict[type, str] = {}


def _export(owner: type) -> str:
    if owner not in _EXPORTED:
        _EXPORTED[owner] = ""  # held before its fields are walked: a type may reach itself
        _EXPORTED[owner] = _emit_interface(owner)
    return str(owner.__name__)


def _emit_filed_reply() -> str:
    """One arm per registered reply kind, tagged by its literal `kind`, as `FiledReply`'s JSON Schema states it."""
    if FiledReply not in _EXPORTED:
        _EXPORTED[FiledReply] = ""
        arms = [
            f"{{ kind: {json.dumps(kind)}; offered: string[]; said: {_export(shape)} }}"
            for kind, shape in REPLY_KINDS.registered().items()
        ]
        _EXPORTED[FiledReply] = f"{_doc_block(FiledReply)}export type FiledReply =\n  | " + "\n  | ".join(arms) + ";"
    return FiledReply.__name__


def _array_of(member: typing.Any) -> str:
    rendered = _emit_type(member)
    return f"({rendered})[]" if " | " in rendered else f"{rendered}[]"


# Each type that crosses as one TS type, matched by identity (an upload's file is a form's `Blob`).
_SCALARS: tuple[tuple[typing.Any, str], ...] = (
    (typing.Any, "unknown"),
    (str, "string"),
    (SecretStr, "string"),
    (UploadFile, "Blob"),
    (int, "number"),
    (float, "number"),
    (bool, "boolean"),
    (type(None), "null"),
)


def _emit_type(annotation: typing.Any) -> str:
    for scalar, rendered in _SCALARS:
        if annotation is scalar:
            return rendered
    if isinstance(annotation, typing.TypeAliasType):
        return _emit_type(annotation.__value__)
    if isinstance(annotation, typing.NewType):
        return _emit_type(annotation.__supertype__)

    if isinstance(annotation, type) and issubclass(annotation, enum.Enum):
        return " | ".join(repr(m.value) if isinstance(m.value, str) else str(m.value) for m in annotation)

    if typing.is_typeddict(annotation):
        return _export(annotation)

    origin = typing.get_origin(annotation)
    args = typing.get_args(annotation)

    if origin is typing.Annotated:
        # A budget axis's lift crosses as the word, beside the number its type names.
        lifted = any(isinstance(m, LiftWord) for m in annotation.__metadata__)
        return _emit_type(args[0]) + (f" | {UNBOUNDED!r}" if lifted else "")
    if origin in (typing.Required, typing.NotRequired):
        return _emit_type(args[0])

    if origin in (typing.Union, types.UnionType):
        has_none = type(None) in args
        non_none = [a for a in args if a is not type(None)]
        # Each TS type once: Python's `int` and `float` are both `number`.
        rendered = " | ".join(dict.fromkeys(_emit_type(a) for a in non_none))
        return f"{rendered} | null" if has_none else rendered

    if origin is typing.Literal:
        values = [a.value if isinstance(a, enum.Enum) else a for a in args]
        # `json.dumps` for a non-string: a Python `True` is not a TypeScript literal.
        return " | ".join(repr(v) if isinstance(v, str) else json.dumps(v) for v in values)

    if origin in (list, set, frozenset, Sequence):
        (inner,) = args
        return _array_of(inner)

    if origin is tuple:
        if len(args) == 2 and args[1] is Ellipsis:
            return _array_of(args[0])
        rendered = ", ".join(_emit_type(a) for a in args)
        return f"[{rendered}]"

    if origin is dict:
        # Pydantic JSON keys are always strings on the wire even when typed as int.
        _k, v_type = args
        return f"Record<string, {_emit_type(v_type)}>"

    if annotation is FiledReply:
        return _emit_filed_reply()
    # Before the model branch: a hooked model emits the schema it declares, unless that is its own.
    if _hooked(annotation):
        hooked: typing.Any = annotation
        own = vars(hooked).get("__pydantic_core_schema__")
        declared = hooked.__get_pydantic_json_schema__(own, lambda schema: schema)
        if declared["type"] == "list":
            return _array_of(declared["items_schema"]["cls"])
        if declared["type"] == "dict":
            return f"Record<string, {_emit_type(typing.Any)}>"

    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return _export(annotation) if annotation.model_fields else "Record<string, unknown>"

    if isinstance(annotation, type) and dataclasses.is_dataclass(annotation):
        return _export(annotation)

    return "unknown"


def _jsdoc(text: str | None, indent: str = "  ") -> str:
    if not text:
        return ""
    return f"{indent}/** {textwrap.fill(text, width=78, subsequent_indent=f'{indent} * ')} */\n"


def _emit_field(name: str, info: FieldInfo, annotation: typing.Any, *, omittable: bool) -> str:
    # Pydantic serializes defaults on the wire ⇒ no `?` in TS, unless a serializer drops the field.
    ts_type = _emit_type(annotation)
    return f"{_jsdoc(info.description)}  {info.alias or name}{'?' if omittable else ''}: {ts_type};"


def _wire_fields(model: type[BaseModel]) -> list[tuple[str, FieldInfo]]:
    """An excluded field never crosses as JSON (an upload's bytes ride the form)."""
    return [(name, info) for name, info in model.model_fields.items() if not info.exclude]


def _omitted_unset(model: type[BaseModel]) -> frozenset[str]:
    """The fields a model's own serializer leaves off the wire when nobody set them."""
    if any(info.is_required() for info in model.model_fields.values()):
        return frozenset()
    dumped = model.model_construct().model_dump(mode="json")
    return frozenset(name for name in model.model_fields if name not in dumped)


def _computed_fields(model: type[BaseModel]) -> dict[str, ComputedFieldInfo]:
    """Each computed field with its `return_type`, which pydantic (2.13) fills only as the model's
    schema builds: a `defer_build` model (`StrictModel`) is built here, else the type reads undefined."""
    if model.model_computed_fields:
        model.model_rebuild()
    return model.model_computed_fields


def _emit_computed_field(name: str, info: ComputedFieldInfo) -> str:
    ts_type = _emit_type(info.return_type)
    return f"{_jsdoc((info.description or '').strip())}  {name}: {ts_type};"


def _emit_enum_union(enum_cls: type[enum.Enum], note: str) -> str:
    members = " | ".join(repr(m.value) for m in enum_cls)
    return f"// {note}\nexport type {enum_cls.__name__} = {members};"


def _emit_lifecycle_filter() -> str:
    members = " | ".join(repr(m) for m in typing.get_args(LifecycleFilter.__value__))
    note = "`GET /hierarchy?lifecycle=` (domain/campaign.py::LifecycleFilter); absent = 'active'."
    return f"// {note}\nexport type LifecycleFilter = {members};"


def _emit_read_queries() -> str:
    """Each GET read's query: its model's fields the route does not fill (a POST's ride the body)."""
    rows = []
    for kind, model in sorted(PARAMS_FOR_READ.items(), key=lambda kv: kv[0].value):
        if model.method != "GET":
            continue
        slots = set(re.findall(r"\{(\w+)", model.route))
        hints = typing.get_type_hints(model, include_extras=True)
        fields = [
            _emit_field(name, info, hints.get(name, info.annotation), omittable=not info.is_required())
            for name, info in _wire_fields(model)
            if name not in slots
        ]
        if fields:
            body = textwrap.indent("\n".join(fields), "  ")
            rows.append(f"  {json.dumps(kind.value)}: {{\n{body}\n  }};")
    return (
        "// Each GET read's query (application/read_params.py::ReadParams): its fields the route "
        "does not fill.\n"
        "export interface ReadQueries {\n" + "\n".join(rows) + "\n}"
    )


def _emit_read_routes() -> str:
    rows = sorted((kind.value, model.route) for kind, model in PARAMS_FOR_READ.items())
    body = "\n".join(f"  {json.dumps(kind)}: {json.dumps(route)}," for kind, route in rows)
    return (
        "// Each read's route (application/read_params.py::ReadParams.route): a URL fills it, never "
        "spells it.\n"
        f"export const READ_ROUTES = {{\n{body}\n}} as const;\n"
        "export type ReadKind = keyof typeof READ_ROUTES;\n"
        "// The feed subject a read names, and the versions its answer stood on\n"
        "// (application/cycle_reads.py::FEED_SUBJECT_HEADER, ::FEED_VERSIONS_HEADER).\n"
        f"export const FEED_SUBJECT_HEADER = {json.dumps(FEED_SUBJECT_HEADER)};\n"
        f"export const FEED_VERSIONS_HEADER = {json.dumps(FEED_VERSIONS_HEADER)};\n"
        "// The API shape this bundle is built against, which every answer names\n"
        "// (presentation/api/served_contract.py::SERVED_CONTRACT).\n"
        f"export const SERVED_CONTRACT = {json.dumps(_served_contract())};"
    )


def _emit_read_answers() -> str:
    """Each JSON read's answer by its kind, and the reads an ETag revalidates; a stream's frames
    and a file's bytes are no JSON answer. Exports what it names, so it runs before the blocks
    are collected."""
    rows = sorted(PARAMS_FOR_READ.items(), key=lambda kv: kv[0].value)
    answers = [
        f"  {json.dumps(kind.value)}: {_emit_type(returned(model.answer))};"
        for kind, model in rows
        if model.frame is None and model.framing != "file"
    ]
    validated = [json.dumps(kind.value) for kind, model in rows if model.validates()]
    return (
        "// Each JSON read's answer (application/read_params.py::ReadParams.answer), by its kind.\n"
        "export interface ReadAnswers {\n" + "\n".join(answers) + "\n}\n"
        "// The reads an ETag revalidates (`ReadParams.validated`, or a `hashed` framing): a client\n"
        "// keeps the tag of these alone.\n"
        "export const VALIDATED_READS: ReadonlySet<ReadKind> = new Set<ReadKind>([\n"
        + "".join(f"  {kind},\n" for kind in validated)
        + "]);"
    )


def _served_contract() -> str:
    """The API's shape, settled with the code: the server names it from the module this writes
    beside the bundle's, so no process builds the OpenAPI document to answer a request."""
    shape = [app.openapi()[part] for part in ("paths", "components")]
    return hashlib.sha256(json.dumps(shape, sort_keys=True).encode()).hexdigest()[:16]


def _emit_command_contract() -> str:
    """Exports what it names, so it runs before the exported blocks are collected."""
    routes = {
        route.path.removeprefix("/commands/"): route for route in commands_router.routes if isinstance(route, APIRoute)
    }
    sent, formed, answered, bodies = [], [], [], []
    for kind in sorted(CommandKind):
        model = PAYLOAD_MODELS[kind]
        route = vars(routes[kind.value])
        answered.append(f"  {json.dumps(kind.value)}: {_emit_type(route['response_model'])};")
        params = route["dependant"].body_params
        posted = "json" if any(p.field_info.annotation is model for p in params) else "form"
        if kind.browser:
            bodies.append(f"  {json.dumps(kind.value)}: {json.dumps(posted)},")
        if posted == "form":
            # A form's fields are its route's body params: a file is a `Blob`, a defaulted one omittable.
            fields = [
                _emit_field(p.name, p.field_info, p.field_info.annotation, omittable=not p.field_info.is_required())
                for p in params
            ]
            formed.append(f"  {json.dumps(kind.value)}: {{\n" + textwrap.indent("\n".join(fields), "  ") + "\n  };")
            continue
        required = [name for name, info in _wire_fields(model) if info.is_required()]
        keys = " | ".join(json.dumps(name) for name in required) or "never"
        sent.append(f"  {json.dumps(kind.value)}: CommandSent<{_export(model)}, {keys}>;")
    return (
        "// How each kind whose `Press` claims the browser door "
        "(domain/command_kinds.py::CommandKind.browser) posts its body:\n"
        "// read off its mounted route, so the browser folds its senders from this and types no kind.\n"
        "export const BROWSER_BODIES = {\n" + "\n".join(bodies) + "\n} as const;\n"
        "export type BrowserKind = keyof typeof BROWSER_BODIES;\n\n"
        "type DeepPartial<T> = T extends object ? { [P in keyof T]?: DeepPartial<T[P]> } : T;\n"
        "// A body as sent: its required keys, every other one omittable at any depth.\n"
        "export type CommandSent<T, K extends keyof T> = { [P in K]: DeepPartial<T[P]> } & {\n"
        "  [P in Exclude<keyof T, K>]?: DeepPartial<T[P]>;\n"
        "};\n\n"
        "// Each JSON-posted kind's body IS its payload model "
        "(domain/command_payloads.py::PAYLOAD_MODELS).\n"
        "export interface CommandPayloads {\n" + "\n".join(sent) + "\n}\n\n"
        "// Each form-posted kind's fields: its mounted route's body params "
        "(presentation/api/routers/commands.py).\n"
        "export interface CommandForms {\n" + "\n".join(formed) + "\n}\n\n"
        "// What each kind answers: its route's `response_model` "
        "(presentation/api/routers/commands.py).\n"
        "export interface CommandResponses {\n" + "\n".join(answered) + "\n}"
    )


class _Declared(typing.NamedTuple):
    module: str
    name: str
    table: Worded[typing.Any, typing.Any]
    key_type: typing.Any
    row_type: typing.Any


def _key_members(key_type: object) -> set[object]:
    """Every member a key type admits, through aliases, unions and literals of enum members."""
    if isinstance(key_type, type) and issubclass(key_type, enum.Enum):
        return set(key_type)
    args = typing.get_args(getattr(key_type, "__value__", key_type))
    if typing.get_origin(key_type) is typing.Literal:
        return set(args)
    return {m for arg in args for m in _key_members(arg)}


def _word_tables() -> list[_Declared]:
    """Every registered `Worded`, under the annotated module binding that declares it.

    The app is imported and its registries completed as its boot completes them, so the registry
    holds what it serves; a re-export binds without an annotation and is no owner. A table no
    declaration owns, or two own, is refused.
    """
    check_every_treatment(entry_root())
    owners: dict[int, list[tuple[str, str, object]]] = {}
    for module, loaded in list(sys.modules.items()):
        if not module.startswith("promptpotter."):
            continue
        # FORWARDREF: a module's TYPE_CHECKING-only names stay unread.
        for name, annotation in get_annotations(loaded, format=Format.FORWARDREF).items():
            if isinstance(value := vars(loaded).get(name), Worded):
                owners.setdefault(id(value), []).append((module, name, annotation))
    declared: list[_Declared] = []
    for table in registered():
        found = owners.get(id(table), [])
        if len(found) != 1:
            where = [f"{module}::{name}" for module, name, _ in found] or "no annotated binding"
            raise SystemExit(f"word table keyed {list(table)[:3]} is declared by {where}")
        ((module, name, annotation),) = found
        key_type, row_type = typing.get_args(annotation)
        declared.append(_Declared(module, name, table, key_type, row_type))
    if len({d.name for d in declared}) != len(declared):
        raise SystemExit("two word tables share an exported name")
    return sorted(declared, key=lambda d: (d.module, d.name))


def _wire(value: object) -> object:
    return value.value if isinstance(value, enum.Enum) else value


def _emit_word_tables(emitted: set[str]) -> str:
    """Each closed set's words, whole and under its Python name, so no surface holds a table of its
    own. A row's columns are its NamedTuple's; a named key or column type is exported once."""
    unions: dict[str, str] = {}

    def named(kind: typing.Any) -> str | None:
        if isinstance(kind, type) and issubclass(kind, enum.Enum):
            body = _emit_enum_union(kind, f"{kind.__module__}::{kind.__name__}")
        elif isinstance(kind, typing.TypeAliasType):
            body = f"// {kind.__module__}::{kind.__name__}\nexport type {kind.__name__} = {_emit_type(kind)};"
        else:
            return None
        if kind.__name__ not in emitted:
            unions.setdefault(kind.__name__, body)
        return str(kind.__name__)

    def is_row(kind: typing.Any) -> bool:
        return isinstance(kind, type) and issubclass(kind, tuple) and hasattr(kind, "_fields")

    def row_of(kind: type) -> str:
        """A NamedTuple, a table's row or a model one of its columns holds, as its interface."""
        if kind.__name__ not in rows_seen:
            rows_seen[kind.__name__] = ""  # held before its columns are walked
            rows_seen[kind.__name__] = (
                f"export interface {kind.__name__} {{\n"
                + "".join(f"  {col}: {column(hint)};\n" for col, hint in typing.get_type_hints(kind).items())
                + "}"
            )
        return kind.__name__

    def column(hint: typing.Any) -> str:
        if is_row(hint):
            return row_of(hint)
        args = typing.get_args(hint)
        if typing.get_origin(hint) is tuple and args[1:] == (Ellipsis,) and is_row(args[0]):
            return f"{row_of(args[0])}[]"
        members = [hint] if named(hint) else [a for a in args if named(a)]
        if not members:
            return _emit_type(hint)
        nullable = ["null"] if type(None) in args else []
        return " | ".join([str(named(m)) for m in members] + nullable)

    def literal(value: object) -> str:
        if isinstance(value, BaseModel):
            dumped = value.model_dump(mode="json").items()
            return "{ " + ", ".join(f"{c}: {json.dumps(v, ensure_ascii=False)}" for c, v in dumped) + " }"
        if isinstance(value, tuple) and hasattr(value, "_asdict"):
            return "{ " + ", ".join(f"{c}: {literal(v)}" for c, v in value._asdict().items()) + " }"
        if isinstance(value, tuple):
            return "[" + ", ".join(literal(v) for v in value) + "]"
        return json.dumps(_wire(value), ensure_ascii=False)

    tables: list[str] = []
    orders: list[str] = []
    rows_seen: dict[str, str] = {}
    for module, name, table, key_type, row_type in _word_tables():
        orders.append(f"  [{name}, {json.dumps([str(_wire(k)) for k in table])}],")
        keys = named(key_type) or _emit_type(key_type)
        row = column(row_type)
        body = "\n".join(f"  {json.dumps(str(_wire(k)))}: {literal(v)}," for k, v in table.items())
        owner = module.removeprefix("promptpotter.").replace(".", "/")
        # A table over a subset of its key set is partial: a reader handles the member it lacks.
        domain = len(_key_members(key_type)) or len(table)
        record = f"Record<{keys}, {row}>"
        tables.append(
            f"// Mirror of {owner}.py::{name}, in display order.\nexport const {name}: "
            f"{record if len(table) == domain else f'Partial<{record}>'} = {{\n{body}\n}};"
        )
    # A row interface named like an exported model would MERGE with it, silently.
    if clash := emitted & set(rows_seen):
        raise SystemExit(f"word-table rows share a name with an exported type: {sorted(clash)}")
    # An object's own key order puts integer-like keys first, so the display order rides beside it.
    order = (
        "// Each table's keys in display order (lib/api/words.ts walks a table by it).\n"
        "export const WORD_ORDER: ReadonlyMap<object, readonly string[]> = new Map<object, "
        "readonly string[]>([\n" + "\n".join(orders) + "\n]);"
    )
    return "\n\n".join([*unions.values(), *rows_seen.values(), *tables, order])


def _emit_served_words() -> str:
    return (
        "// domain/pipeline_schema.py::SCHEMA_DESCRIPTION_PREFIX.\n"
        f"export const SCHEMA_DESCRIPTION_PREFIX = {json.dumps(SCHEMA_DESCRIPTION_PREFIX)};\n"
        "// How wide a row's slot is printed (domain/bank.py::sample_tag).\n"
        f"export const SAMPLE_TAG_DIGITS = {SAMPLE_TAG_DIGITS};\n"
        "// An arm's bill no call names, where it may have paid (domain/dashboard_rows.py::ARM_BILL_UNKNOWN).\n"
        f"export const ARM_BILL_UNKNOWN = {json.dumps(ARM_BILL_UNKNOWN)};"
    )


def _emit_tones() -> str:
    return (
        "// Every tone, quietest first (domain/said.py::Tone); only `warn` and `danger` pin.\n"
        f"export const TONES = {json.dumps(list(TONES))} as const;\n"
        "export type Tone = (typeof TONES)[number];"
    )


def _emit_command_kinds() -> str:
    return (
        "// Every command kind, in its table's order (domain/command_kinds.py::CommandKind).\n"
        f"export const COMMAND_KINDS = {json.dumps([k.value for k in CommandKind])} as const;"
    )


def _emit_failure_kinds() -> str:
    kinds = " | ".join(json.dumps(kind) for kind in typing.get_args(FailureKind.__value__))
    rows = "".join(f"  {json.dumps(code)}: {json.dumps(kind)},\n" for code, kind in sorted(FAILURE_KINDS.items()))
    return (
        "// What a reader does with a refusal, by its filed code (domain/refusal.py::FAILURE_KINDS).\n"
        f"export type FailureKind = {kinds};\n"
        "export const FAILURE_KINDS: Readonly<Record<string, FailureKind>> = {\n" + rows + "};"
    )


def _emit_live_windows() -> str:
    return (
        "// How often an open call beats (infrastructure/heartbeat.py::HEARTBEAT_INTERVAL_S).\n"
        f"export const HEARTBEAT_INTERVAL_S = {HEARTBEAT_INTERVAL_S:g};\n"
        "// The shortest silence between two ray steps worth marking. Mirror of\n"
        "// infrastructure/run_state.py::RECENT_STEP_S, the window a producer reads `live` in.\n"
        f"export const RECENT_STEP_S = {RECENT_STEP_S:g};"
    )


def _emit_cycle_path_grammar() -> str:
    if "/" in ID_COMPONENT_PATTERN:
        raise ValueError(
            f"cycle-path pattern {ID_COMPONENT_PATTERN!r} contains '/', which cannot ride a TS "
            "regex literal unescaped. Escape it here deliberately rather than emitting a regex "
            "that differs from the Python one."
        )

    return (
        "// The cycle-address grammar. Mirror of domain/cycle_paths.py, which owns it and\n"
        "// asserts at import that no separator matches the id charset — the precondition that\n"
        "// makes encode/decode round-trip. Don't hand-declare these.\n"
        "//\n"
        "// Two deliberate asymmetries with the Python side, both correct, neither drift:\n"
        "//  - decodeCyclePath('') is null here and () there. A CyclePath is non-empty by\n"
        "//    construction in the browser; in Python () is a real value meaning depth 1.\n"
        "//  - This decoder validates the charset inline; the Python one defers to\n"
        "//    inner_tree, which must validate anyway because it also receives hops the\n"
        "//    codec never produced. The browser has no such downstream boundary.\n"
        # `json.dumps`, not `!r`: a Python repr picks single quotes, which the file's style forbids.
        f"export const CYCLE_PATH_HOP_SEP = {json.dumps(HOP_SEP)};\n"
        f"export const CYCLE_PATH_UNIT_SEP = {json.dumps(UNIT_SEP)};\n"
        # Anchored and case-folded here, as Python's `fullmatch` under `re.IGNORECASE` reads it.
        f"export const ID_COMPONENT_RE = /^(?:{ID_COMPONENT_PATTERN})$/i;"
    )


def _doc_block(owner: type) -> str:
    paragraph = " ".join(inspect.cleandoc(owner.__doc__ or "").split("\n\n")[0].split())
    # A dataclass declared with no docstring is handed its signature as one.
    return "" if paragraph.startswith(f"{owner.__name__}(") else _jsdoc(paragraph, indent="")


def _emit_record(record: type) -> str:
    # A dataclass serializes every field, so none is optional on the wire.
    is_dataclass = dataclasses.is_dataclass(record)
    hints = typing.get_type_hints(record, include_extras=not is_dataclass)
    if is_dataclass:
        hints = {f.name: hints[f.name] for f in dataclasses.fields(record)}
    optional = set(vars(record).get("__optional_keys__", ()))
    body_lines = [
        f"  {name}{'?' if name in optional else ''}: {_emit_type(hint)};"
        for name, hint in sorted(hints.items(), key=lambda item: item[0] in optional)
    ]
    if getattr(record, "__pydantic_config__", {}).get("extra") == "allow":
        body_lines.append("  [key: string]: unknown;")
    return f"{_doc_block(record)}export interface {record.__name__} {{\n" + "\n".join(body_lines) + "\n}"


def _emit_interface(model: type) -> str:
    if not issubclass(model, BaseModel):
        return _emit_record(model)
    # Not `model_fields[...].annotation`: it can hold a bare `ForwardRef`, which emits `unknown`.
    hints = typing.get_type_hints(model, include_extras=True)
    omitted = _omitted_unset(model)
    body_lines = [
        _emit_field(name, info, hints.get(name, info.annotation), omittable=name in omitted)
        for name, info in _wire_fields(model)
    ]
    body_lines += [_emit_computed_field(name, info) for name, info in _computed_fields(model).items()]
    if model.model_config.get("extra") == "allow":
        body_lines.append("  [key: string]: unknown;")
    if not body_lines:
        # An empty interface admits any non-nullish value; a model of no field admits `{}` alone.
        return f"{_doc_block(model)}export type {model.__name__} = Record<string, never>;"
    return f"{_doc_block(model)}export interface {model.__name__} {{\n" + "\n".join(body_lines) + "\n}"


_HEADER = """\
// AUTOGENERATED by scripts/build_ts_types.py — do not hand-edit.
// Run `python scripts/build_ts_types.py` to regenerate from the Pydantic
// models in `promptpotter/` and commit the diff alongside any schema change.

"""


_SERVED_PATH = PACKAGE_ROOT / "presentation" / "api" / "served_contract.py"
_SERVED_HEADER = '''"""AUTOGENERATED by scripts/build_ts_types.py — do not hand-edit: the API shape every answer
names (`x-served-contract`, each stream frame), as `webapp/lib/api/types.generated.ts` holds it."""

'''
_VALUES_PATH = REPO / "webapp" / "lib" / "served-values.generated.ts"
# The types a webapp test's fixture stands on (`lib/test-fixtures.ts::fixture`): each one's value is
# the first the offline world's served run answers, so none is hand-written.
_SERVED_TYPES = (
    *("ArmReading", "ArmedCaps", "CampaignDeep", "CapReading", "CouponStatus", "CurrentRound", "CycleDeep"),
    *("DashboardCandidate", "DeleteAct", "Estimate", "HierarchyCampaign", "HierarchyCandidate", "HierarchyCycle"),
    *("HierarchyRound", "HierarchyState", "HierarchyStep", "HierarchyTag", "InnerCampaignOutline"),
    *("InnerCycleOutline", "LifetimeSpend"),
    *("LiveCandidate", "MeteredSpend", "NodeConfigParam", "OverlapReading", "OwnLevel"),
    *("ProducerReading", "ProviderRoute", "ReadPair", "RoundHealth", "RoundView", "RunStanding"),
    *("ServedArm", "ServedDashboard", "ServedRound", "VerificationMark"),
)
# A wall clock's readings, which no two runs share: each held at one value, so the file moves only
# where the served shape or the world's decisions did.
_CLOCKED = frozenset({"worked_s", "duration_s", "gap_before_s"})
# The same readings spelled in a served sentence (`clock.py::duration_words`, a climb's time rate).
_SPELLED_CLOCK = re.compile(r"(?<![\w.])\d+(?:\.\d+)?[smh](?!\w)")
_STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)?")
# A campaign's random suffix (`dataset__cf2bac`) and every id or hash of 12+ hex.
_MINTED = re.compile(r"(?<=__)[0-9a-f]{6}\b|(?<![0-9a-zA-Z.])[0-9a-f]{12,}(?![0-9a-zA-Z])")
_SHORT = re.compile(r"(?<![0-9a-zA-Z.])[0-9a-f]{6,11}(?![0-9a-zA-Z])")


def _named(annotation: typing.Any) -> bool:
    return isinstance(annotation, type) and (
        typing.is_typeddict(annotation)
        or dataclasses.is_dataclass(annotation)
        or (issubclass(annotation, BaseModel) and bool(annotation.model_fields))
    )


def _bare(annotation: typing.Any) -> typing.Any:
    while True:
        if isinstance(annotation, typing.TypeAliasType):
            annotation = annotation.__value__
        elif isinstance(annotation, typing.NewType):
            annotation = annotation.__supertype__
        elif typing.get_origin(annotation) in (typing.Annotated, typing.Required, typing.NotRequired):
            annotation = typing.get_args(annotation)[0]
        else:
            return annotation


def _wire_hints(owner: type) -> dict[str, typing.Any]:
    """A named type's keys on the wire, each with its annotation, as `_emit_interface` emits them."""
    if issubclass(owner, BaseModel):
        hints = typing.get_type_hints(owner, include_extras=True)
        keys = {info.alias or n: hints.get(n, info.annotation) for n, info in _wire_fields(owner)}
        return keys | {n: info.return_type for n, info in _computed_fields(owner).items()}
    hints = typing.get_type_hints(owner)
    if dataclasses.is_dataclass(owner):
        return {f.name: hints[f.name] for f in dataclasses.fields(owner)}
    return hints


def _fits(annotation: typing.Any, value: object) -> bool:
    """Whether *value* reads as *annotation* on the wire: a union's member is told by its keys."""
    annotation = _bare(annotation)
    origin, args = typing.get_origin(annotation), typing.get_args(annotation)
    if annotation is typing.Any:
        return True
    if origin in (typing.Union, types.UnionType):
        return any(_fits(a, value) for a in args)
    if annotation is type(None) or value is None:
        return annotation is type(None) and value is None
    if annotation is bool or isinstance(value, bool):
        return annotation is bool and isinstance(value, bool)
    if annotation in (str, SecretStr):
        return isinstance(value, str)
    if annotation in (int, float):
        return isinstance(value, int | float)
    if origin is typing.Literal:
        return value in [a.value if isinstance(a, enum.Enum) else a for a in args]
    if isinstance(annotation, type) and issubclass(annotation, enum.Enum):
        return value in [m.value for m in annotation]
    if origin in (list, set, frozenset, tuple, Sequence):
        return isinstance(value, list)
    if origin is dict:
        return isinstance(value, dict)
    if _named(annotation):
        keys = _wire_hints(annotation)
        return isinstance(value, dict) and all(
            k in keys and (_named(_bare(keys[k])) or _fits(keys[k], v)) for k, v in value.items()
        )
    return True


def _hooked(annotation: object) -> bool:
    """A model declaring its own JSON schema, itself or through a base of ours (never pydantic's)."""
    return isinstance(annotation, type) and any(
        "__get_pydantic_json_schema__" in vars(c) for c in annotation.__mro__ if c.__module__.startswith("promptpotter")
    )


def _first_values(annotation: typing.Any, value: object, into: dict[str, object]) -> None:
    """Each named type *value* holds, under *annotation*, filed by name with the first one met."""
    annotation = _bare(annotation)
    origin, args = typing.get_origin(annotation), typing.get_args(annotation)
    if value is None:
        return
    if origin in (typing.Union, types.UnionType):
        members = [a for a in args if a is not type(None) and _fits(a, value)]
        if members:
            _first_values(members[0], value, into)
        return
    if annotation is FiledReply:
        filed = typing.cast("dict[str, typing.Any]", value)
        _first_values(REPLY_KINDS.registered()[filed["kind"]], filed["said"], into)
        return
    if _hooked(annotation):
        hooked: typing.Any = annotation
        declared = hooked.__get_pydantic_json_schema__(
            vars(hooked).get("__pydantic_core_schema__"), lambda schema: schema
        )
        if declared["type"] == "list":
            origin, args = list, (declared["items_schema"]["cls"],)
    if origin in (list, set, frozenset, Sequence) or (origin is tuple and args[1:] == (...,)):
        for item in typing.cast("list[object]", value):
            _first_values(args[0], item, into)
    elif origin is tuple:
        for member, item in zip(args, typing.cast("list[object]", value), strict=False):
            _first_values(member, item, into)
    elif origin is dict:
        for item in typing.cast("dict[str, object]", value).values():
            _first_values(args[1], item, into)
    elif _named(annotation):
        into.setdefault(annotation.__name__, value)
        keys = _wire_hints(annotation)
        for key, item in typing.cast("dict[str, object]", value).items():
            _first_values(keys[key], item, into)


class _Held:
    """The run's clock and minted ids, each held at one spelling of its own shape: an id in the order first
    met, keeping its length and its short form (`root ·4b32c6`); a stamp by the first root a value holding
    it was read off (*rooted*), then by its time, so one entry's build time never ranks another's stamps."""

    def __init__(self, picked: dict[str, object], rooted: dict[str, int]) -> None:
        text = json.dumps(picked, ensure_ascii=False)
        root_of: dict[str, int] = {}
        for name, value in picked.items():
            for stamp in _STAMP.findall(json.dumps(value, ensure_ascii=False)):
                root_of[stamp] = min(root_of.get(stamp, rooted[name]), rooted[name])
        stamps = sorted(root_of, key=lambda s: (root_of[s], s))
        self.stamps = {s: f"2026-01-01T00:{i // 60:02d}:{i % 60:02d}Z" for i, s in enumerate(stamps)}
        minted = dict.fromkeys(_MINTED.findall(text))
        self.ids = {m: f"{i + 1:0{len(m)}x}" for i, m in enumerate(minted)}
        self.short = {m[:n]: held[:n] for m, held in self.ids.items() for n in range(6, 12)}

    def text(self, text: str) -> str:
        text = _STAMP.sub(lambda m: self.stamps[m.group(0)], text)
        text = _MINTED.sub(lambda m: self.ids[m.group(0)], text)
        text = _SHORT.sub(lambda m: self.short.get(m.group(0), m.group(0)), text)
        return _SPELLED_CLOCK.sub("0s", text)

    def __call__(self, o: object, key: str = "") -> object:
        if isinstance(o, dict):
            return {self.text(k): self(v, k) for k, v in typing.cast("dict[str, object]", o).items()}
        if isinstance(o, list):
            # One of each: a fixture is a shape's example, never the run's whole tree.
            return [self(v) for v in typing.cast("list[object]", o)[:1]]
        if isinstance(o, str):
            return self.text(o)
        if isinstance(o, float):
            return 0.0 if key in _CLOCKED else round(o, 6)
        return o


def served_values(roots: list[Path]) -> int:
    """`webapp/lib/served-values.generated.ts`: one value per `_SERVED_TYPES` row, read off the
    runs in data roots *roots*, in order, as the app serves them (`offline_world.py::served_reads`):
    the straight run's, then the L4 leg's, which alone hangs an inner run's outline."""
    from offline_world import served_reads

    answer = {kind.value: returned(model.answer) for kind, model in PARAMS_FOR_READ.items()}
    found: dict[str, object] = {}
    # The root each value was first read off, which ranks its stamps (`_Held`).
    rooted: dict[str, int] = {}
    for at, root in enumerate(roots):
        for kind, answers in served_reads(root).items():
            for value in answers:
                _first_values(answer[kind], value, found)
        rooted |= {name: at for name in found if name not in rooted}
    if missing := [name for name in _SERVED_TYPES if name not in found]:
        raise SystemExit(f"the offline world's served run holds no {missing}")
    picked = {name: found[name] for name in _SERVED_TYPES}
    held = _Held(picked, rooted)
    values = typing.cast("dict[str, object]", held(picked))
    rows = "".join(f"  {name}: {name};\n" for name in _SERVED_TYPES)
    body = ",\n".join(
        f"  {name}: {json.dumps(v, indent=1, ensure_ascii=False)}".replace("\n", "\n  ") for name, v in values.items()
    )
    text = (
        "// AUTOGENERATED by `scripts/build_ts_types.py --served <data root>` off the offline world's\n"
        "// served run, which the gate's `served-values` check regenerates — do not hand-edit.\n"
        f'import type {{ {", ".join(_SERVED_TYPES)} }} from "@/lib/api/types";\n\n'
        f"export interface ServedValues {{\n{rows}}}\n\n"
        f"export const SERVED: ServedValues = {{\n{body},\n}};\n"
    )
    verb = "wrote" if replace_changed(_VALUES_PATH, text) else "unchanged"
    print(f"{verb} {_VALUES_PATH.relative_to(REPO).as_posix()}")
    return 0


def main() -> int:
    if sys.argv[1:2] == ["--served"]:
        return served_values([Path(root) for root in sys.argv[2:]])
    for root in _served_roots():
        _emit_type(root)
    command_contract = _emit_command_contract()
    read_answers = _emit_read_answers()
    emitted = {owner.__name__ for owner in _EXPORTED} | {"RunPhase", "ProducerState", "Tone"}
    # Before the blocks are collected: a model only a table's column reaches is exported too.
    word_tables = _emit_word_tables(emitted)
    # Two types of one name would MERGE into one TypeScript interface, silently.
    if clashes := len(_EXPORTED) - len({owner.__name__ for owner in _EXPORTED}):
        raise SystemExit(f"{clashes} exported type name(s) are shared by two types")
    blocks = list(_EXPORTED.values())
    blocks.append(_emit_enum_union(RunPhase, "The coarse run-state axis (domain/phases.py::RunPhase)."))
    blocks.append(
        _emit_enum_union(ProducerState, "What a cycle's producer is doing now (domain/phases.py::ProducerState).")
    )
    blocks.append(_emit_lifecycle_filter())
    blocks.append(_emit_tones())
    blocks.append(_emit_command_kinds())
    blocks.append(command_contract)
    blocks.append(_emit_read_routes())
    blocks.append(_emit_read_queries())
    blocks.append(read_answers)
    blocks.append(word_tables)
    blocks.append(_emit_served_words())
    blocks.append(_emit_failure_kinds())
    blocks.append(_emit_live_windows())
    blocks.append(_emit_cycle_path_grammar())
    content = _HEADER + "\n\n".join(blocks) + "\n"
    served = f'{_SERVED_HEADER}SERVED_CONTRACT = "{_served_contract()}"\n'
    for path, text in ((_OUT_PATH, content), (_SERVED_PATH, served)):
        verb = "wrote" if replace_changed(path, text) else "unchanged"
        print(f"{verb} {path.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
