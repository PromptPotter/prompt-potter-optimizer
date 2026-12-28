import json
import sys
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, cast

from processes import replace_changed
from pydantic import BaseModel, TypeAdapter
from pydantic.json_schema import GenerateJsonSchema, NoDefault
from pydantic_core import core_schema

# ruff: noqa: E402 -- we import from promptpotter after adjusting sys.path
_REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_REPO))

from promptpotter import connectors
from promptpotter.application.commands.dispatcher import kept_answer_shape
from promptpotter.application.cycle_reads import StampedEnvelope, StampedFeedFrame
from promptpotter.application.maintenance.landing import shipped_members
from promptpotter.application.optimizer_contract import NodeMember
from promptpotter.domain.command_events import recorded_shape
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.kinds import KindTable
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.infrastructure.data_root import KINDS
from promptpotter.infrastructure.landed import SHIPPED_KEY
from promptpotter.infrastructure.store.file_kinds import Fate, Kind, Opaque, Shape
from promptpotter.main import app, request_bodies
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.plugin_registry import BUILT_IN

_SPECS = _REPO / "docs" / "specs"
_OPENAPI_PATH = _SPECS / "openapi.generated.json"
_ASYNCAPI_PATH = _SPECS / "events-asyncapi.generated.json"
_DATA_ROOT_PATH = _SPECS / "data-root.generated.json"

_REGENERATE = "GENERATED — do not edit. Regenerate with `python scripts/build_specs.py`."

_OPENAPI_DESCRIPTION = f"""\
{_REGENERATE}

Every operation the running app serves, derived from the FastAPI routers and the
payload and response models they declare: a command kind is its payload model, so
this document IS the command contract.
"""

_ASYNCAPI_DESCRIPTION = f"""\
{_REGENERATE}

The outbound Server-Sent Events channel: a frame is a move (`StampedFeedFrame`) or a line of
the cycle asked for (`StampedEnvelope`); the leading `stream_snapshot` line's `payload` is the
served dashboard, a record's is null. The subscription contract (snapshot first, then the live
tail; gap recovery; no replay) is `docs/developer/stable-api.md` § The event stream.
"""


_DATA_ROOT_DESCRIPTION = f"""\
{_REGENERATE}

Every SURVIVOR and CACHE row of `promptpotter/infrastructure/data_root.py`, by its patterns
under the data root: a SURVIVOR that stops loading refuses the landing; a CACHE file that stops
loading is dropped by the landing, which says so. Beside them, each shipped member's knob model
(and a row-built one's data model), which a manifest shadow's row holds as open dicts, the
report each shipped connector holds its rows to, which a cell row holds as an open dict, and
every kind table's shapes, which a row reads by kind.
"""


def _schema(shape: Shape) -> object:
    if isinstance(shape, Opaque):
        return None
    model = shape if isinstance(shape, TypeAdapter) else shape.model
    return _hashed(model if isinstance(model, TypeAdapter | KindTable) else TypeAdapter(model))


def row_schema(kind: Kind) -> dict[str, Any]:
    return {"fate": kind.fate.value, "patterns": list(kind.patterns), "shape": _schema(kind.shape)}


def data_root() -> dict[str, Any]:
    """The shapes a release must keep loading, or name a hand edit for."""
    pinned = {k.name: row_schema(k) for k in KINDS if k.fate in (Fate.SURVIVOR, Fate.CACHE)}
    return {
        "description": _DATA_ROOT_DESCRIPTION,
        "kinds": pinned,
        "members": member_models(shipped_members()),
        "reports": report_models(),
        "panels": panel_models(),
        "tables": kind_tables(rowless=True),
    }


def kind_tables(*, rowless: bool = False) -> dict[str, Any]:
    """Every kind table's shapes, by its name (`KindTable.every`): a load dispatches by kind through these alone,
    a reply's or an optimizer state's as much as a ledger line's. *rowless*: only those no row's shape is."""
    rows = {id(shape.model) for kind in KINDS if not isinstance(shape := kind.shape, TypeAdapter | Opaque)}
    return {table._what: _hashed(table) for table in KindTable.every if not (rowless and id(table) in rows)}


def member_models(registered: Iterable[tuple[str, object]]) -> dict[str, Any]:
    """Each member's models, of a set as `landing.py::shipped_members` registers it: what an
    `OPTIMIZER_SHADOW` row holds for it in its `config` (the knobs) and, row-built, its `member_data`,
    both of which that row's own schema leaves open dicts."""
    members = [cast(NodeMember, member) for _, member in registered]
    return {
        member.name: {"config": _hashed(member.knobs)}
        | ({"member_data": _hashed(member.made_of)} if member.made_of is not None else {})
        for member in members
    }


def report_models() -> dict[str, Any]:
    """The report each shipped connector holds its rows to (`Connector.cell_report_model`), which a row's own
    schema leaves an open dict (`PipelineData.cell_report`)."""
    return {
        name: _hashed(connector.cell_report_model)
        for name, connector in connectors.CONNECTORS.table.items()
        if connector.cell_report_model is not None and connectors.CONNECTORS.origins[name].startswith(BUILT_IN)
    }


class _FactoryDefaults(GenerateJsonSchema):
    """Every hashed part's one generator (`_hashed`): a default a factory makes is stated by its value, so a
    moved factory moves the key. The clock (`utcnow_iso`, by identity) states none, as pydantic's own generator
    states no factory: its value is "now", which differs between two builds, while a field moving to or from it
    still moves the key by the constant stated on the other side. Residual: a model factory nesting a clock field
    would state "now", and two builds' keys would differ."""

    def get_default_value(self, schema: core_schema.WithDefaultSchema) -> Any:
        if "default_factory" in schema and not schema.get("default_factory_takes_data"):
            if schema["default_factory"] is utcnow_iso:
                return NoDefault
            return cast(Callable[[], Any], schema["default_factory"])()
        return super().get_default_value(schema)


def _hashed(shape: TypeAdapter[Any] | type[BaseModel] | KindTable[Any]) -> object:
    """A hashed part's schema, every default stated (`_FactoryDefaults`); a kind table's is each kind's."""
    if isinstance(shape, KindTable):
        return {kind: _hashed(model) for kind, model in shape.registered().items()}
    if isinstance(shape, TypeAdapter):
        return shape.json_schema(schema_generator=_FactoryDefaults)
    return shape.model_json_schema(schema_generator=_FactoryDefaults)


def panel_models() -> dict[str, Any]:
    """The panel each shipped connector files a roster in (`Connector.experiment_model`), which a roster's own
    record leaves an open dict (`ResolvedRunRecord.experiment`): a moved default on it moves the landing key."""
    return {
        name: _hashed(connector.experiment_model)
        for name, connector in connectors.CONNECTORS.table.items()
        if connector.experiment_model is not None and connectors.CONNECTORS.origins[name].startswith(BUILT_IN)
    }


def command_models() -> dict[str, Any]:
    """Each command kind's payload as its record keeps it and its answer as its end keeps it (`null`
    where it keeps none): a row of the command log loads in these shapes, whichever kind it is."""
    return {
        kind.value: {
            "payload": _hashed(recorded_shape(kind)),
            "answer": _hashed(shape) if (shape := kept_answer_shape(kind)) else None,
        }
        for kind in CommandKind
    }


def _wordless(node: object) -> object:
    """A schema less its descriptions: no stored byte reads differently for a reworded field."""
    if isinstance(node, dict):
        worded = {k for k, v in node.items() if k == "description" and isinstance(v, str)}
        return {k: _wordless(v) for k, v in node.items() if k not in worded}
    if isinstance(node, list):
        return [_wordless(v) for v in node]
    return node


def landing_key_table(members: Iterable[tuple[str, object]]) -> dict[str, Any]:
    """The landing key beside a digest of each part it hashes: every row's patterns, fate and shape, a
    ledger's every record kind's, each shipped member's models, each command kind's recorded payload and
    kept answer and each shipped connector's cell report and panel. A move in any is what a landing has
    to land, an added knob with a default as much as a required one, and two revisions' tables name the
    rows that moved between their keys. Every part runs through one generator (`_hashed`), so a moved
    factory default moves the key wherever it sits, a clock's excepted (`_FactoryDefaults`). Words are not
    shape, so a reworded description moves neither."""
    rows = {kind.name: row_schema(kind) for kind in KINDS}
    parts = {"kinds": rows, "members": member_models(members), "commands": command_models(), "tables": kind_tables()}
    hashed = cast(
        dict[str, dict[str, object]], _wordless(parts | {"reports": report_models(), "panels": panel_models()})
    )
    digests = {part: {name: stable_hash(one, length=16) for name, one in of.items()} for part, of in hashed.items()}
    return {"key": stable_hash(hashed, length=16), **digests}


def openapi() -> dict[str, Any]:
    # A misspelled knob an open request object keeps runs as its default; a call's other keys are its backend's.
    schemas = [body.model_json_schema() for body in request_bodies()]
    nodes = [node for schema in schemas for node in (schema, *schema.get("$defs", {}).values())]
    opened = {n["title"] for n in nodes if "properties" in n and n.get("additionalProperties") is not False}
    assert opened <= {NodeCall.__name__}, f"request bodies keep unknown keys: {opened}"
    schema: dict[str, Any] = json.loads(json.dumps(app.openapi()))
    # Pinned: `APP_VERSION` tracks `pyproject.toml`, so every release bump would read as an API diff.
    schema["info"]["version"] = "generated"
    schema["info"]["description"] = _OPENAPI_DESCRIPTION
    return schema


def asyncapi(paths: dict[str, Any]) -> dict[str, Any]:
    roots, defs = TypeAdapter.json_schemas(
        [("frame", "serialization", TypeAdapter(StampedFeedFrame | StampedEnvelope))],
        ref_template="#/components/schemas/{model}",
    )
    schemas: dict[str, Any] = defs["$defs"]
    return {
        "asyncapi": "3.0.0",
        "info": {"title": "Feed", "version": "generated", "description": _ASYNCAPI_DESCRIPTION},
        "channels": {
            "feed": {
                "address": next(path for path in paths if path.endswith("/feed")),
                "messages": {"feedFrame": {"$ref": "#/components/messages/FeedFrame"}},
            }
        },
        "operations": {
            "followFeed": {
                "action": "receive",
                "channel": {"$ref": "#/channels/feed"},
                "messages": [{"$ref": "#/channels/feed/messages/feedFrame"}],
            }
        },
        "components": {
            "messages": {
                "FeedFrame": {"contentType": "application/json", "payload": roots[("frame", "serialization")]}
            },
            "schemas": schemas,
        },
    }


def _dumped(document: object, *, indent: int | None = None) -> str:
    return json.dumps(document, indent=indent, ensure_ascii=False, sort_keys=True) + ("\n" if indent else "")


def _by_row(document: dict[str, Any]) -> str:
    """The data root at one line a row, so a diff of it names each row whose shape moved and nothing else."""
    parts = [
        f"  {json.dumps(part)}: "
        + (
            "{\n"
            + ",\n".join(f"    {json.dumps(name)}: {_dumped(one)}" for name, one in sorted(rows.items()))
            + "\n  }"
            if isinstance(rows, dict)
            else _dumped(rows)
        )
        for part, rows in sorted(document.items())
    ]
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main() -> int:
    contract = openapi()
    for path, document in (
        (_OPENAPI_PATH, contract),
        (_ASYNCAPI_PATH, asyncapi(contract["paths"])),
        (_DATA_ROOT_PATH, data_root()),
        # Shipped, so an entry reads the key its code lands under, never derives it.
        (SHIPPED_KEY, {"description": _REGENERATE, **landing_key_table(shipped_members())}),
    ):
        # `sort_keys` so a registration reorder is not a diff.
        content = _by_row(document) if path is _DATA_ROOT_PATH else _dumped(document, indent=2)
        verb = "wrote" if replace_changed(path, content) else "unchanged"
        print(f"{verb} {path.relative_to(_REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
