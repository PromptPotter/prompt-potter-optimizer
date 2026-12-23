import json
import re
import subprocess
import sys
from collections.abc import Callable, Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any, cast

import yaml
from processes import replace_changed
from pydantic import BaseModel, TypeAdapter
from pydantic.json_schema import GenerateJsonSchema, NoDefault
from pydantic_core import core_schema

# ruff: noqa: E402 -- we import from promptpotter after adjusting sys.path
_REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_REPO))

from function_verdicts import function_verdicts

from promptpotter import connectors
from promptpotter.application.commands.dispatcher import kept_answer_shape
from promptpotter.application.cycle_reads import StampedEnvelope
from promptpotter.application.maintenance.landing import shipped_members
from promptpotter.application.optimizer_contract import NodeMember
from promptpotter.application.scoring.formula.compiler import part_closures
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.command_events import recorded_shape
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.kinds import KindTable
from promptpotter.domain.scoring import GradedParts
from promptpotter.infrastructure.data_root import KINDS
from promptpotter.infrastructure.landed import SHIPPED_KEY
from promptpotter.infrastructure.store.file_kinds import Fate, Kind, Opaque, Shape
from promptpotter.main import app
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.plugin_registry import BUILT_IN

_SPECS = _REPO / "docs" / "specs"
_OPENAPI_PATH = _SPECS / "openapi.generated.json"
_ASYNCAPI_PATH = _SPECS / "events-asyncapi.generated.json"
_DATA_ROOT_PATH = _SPECS / "data-root.generated.json"
_FUNCTION_VERDICTS_PATH = _SPECS / "function-verdicts.generated.json"

_REGENERATE = "GENERATED — do not edit. Regenerate with `python scripts/build_specs.py`."

_OPENAPI_DESCRIPTION = f"""\
{_REGENERATE}

Every operation the running app serves, derived from the FastAPI routers and the
payload and response models they declare: a command kind is its payload model, so
this document IS the command contract.
"""

_ASYNCAPI_DESCRIPTION = f"""\
{_REGENERATE}

The outbound Server-Sent Events channel: every frame is a `StampedEnvelope`; the leading
`stream_snapshot` frame's `payload` is the served dashboard, a record frame's is null. The
subscription contract (snapshot first, then the live tail; gap recovery; no replay)
is `docs/developer/stable-api.md` § The event stream.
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
    schema: dict[str, Any] = json.loads(json.dumps(app.openapi()))
    # Pinned: `APP_VERSION` tracks `pyproject.toml`, so every release bump would read as an API diff.
    schema["info"]["version"] = "generated"
    schema["info"]["description"] = _OPENAPI_DESCRIPTION
    return schema


def asyncapi(paths: dict[str, Any]) -> dict[str, Any]:
    roots, defs = TypeAdapter.json_schemas(
        [("frame", "serialization", TypeAdapter(StampedEnvelope))], ref_template="#/components/schemas/{model}"
    )
    schemas: dict[str, Any] = defs["$defs"]
    return {
        "asyncapi": "3.0.0",
        "info": {"title": "Cycle event stream", "version": "generated", "description": _ASYNCAPI_DESCRIPTION},
        "channels": {
            "cycleEvents": {
                "address": next(path for path in paths if path.endswith("/events:subscribe")),
                "messages": {"projectionFrame": {"$ref": "#/components/messages/ProjectionFrame"}},
            }
        },
        "operations": {
            "subscribeCycleEvents": {
                "action": "receive",
                "channel": {"$ref": "#/channels/cycleEvents"},
                "messages": [{"$ref": "#/channels/cycleEvents/messages/projectionFrame"}],
            }
        },
        "components": {
            "messages": {
                "ProjectionFrame": {"contentType": "application/json", "payload": roots[("frame", "serialization")]}
            },
            "schemas": schemas,
        },
    }


def function_verdicts_document() -> dict[str, Any]:
    """The functions' verdicts as read now, beside each shipped map's closure ids (`map_freeze`); a function whose
    digest moved under its filed revision refuses."""
    read = function_verdicts()
    held = json.loads(_FUNCTION_VERDICTS_PATH.read_text("utf-8")) if _FUNCTION_VERDICTS_PATH.exists() else {}
    filed = held.get("functions", {})
    for name, now in read.items():
        before = filed.get(name)
        if before is not None and before["revision"] == now["revision"] and before["digest"] != now["digest"]:
            raise SystemExit(
                f"function {name} reads otherwise under revision {now['revision']}: raise Function.revision"
            )
    return {"description": _REGENERATE, "functions": read, "maps": map_freeze(held.get("maps", {}))}


# The offline legs' maps as the holdout spells them, each laid over justlogic's (`offline_run.py::CRITERION_DIALS`,
# `CRITERION_HALVED`, `served_leg.py::NESTED_LENSES`, a graded leg's `fitness`).
_KEEP_TOKENS = "keep(tokens, 0.5, median(tokens, rows=origin))"
_KEPT = "keep(tokens, 0.5, median(tokens, rows=origin)) * keep(latency, 0.25, median(latency, rows=origin))"
_HALVED = "clamp(clamp(fitness / 2) + 0.2 * (clamp(1.0 / 2) - clamp(fitness / 2)))"
_GRADERS = yaml.safe_load((_REPO / "promptpotter/assets/checkin/graders.yaml").read_text("utf-8"))


def _grader_parts(grader: str, part: str) -> dict[str, str]:
    """A shipped *grader*'s two parts named for *part*, at the legs' reply cap (`offline_run.py::grader_parts`)."""
    asked = _GRADERS[grader][grader].replace(f"{grader}_rubric", f"{part}_rubric")
    return {
        f"{part}_rubric": _GRADERS[grader][f"{grader}_rubric"],
        part: re.sub(r"max_tokens=\w+", "max_tokens=16", asked),
    }


_LEG_MAPS = {
    "leg criterion": {
        "fitness": "clamp(1 - label_match(predicted, ground_truth))",
        "objective": f"clamp(clamp(fitness * {_KEEP_TOKENS}) + 0.2 * (clamp(1.0 * {_KEEP_TOKENS})"
        f" - clamp(fitness * {_KEEP_TOKENS})))",
    },
    "leg criterion halved": {"fitness": "clamp(label_match(predicted, ground_truth))", "objective": _HALVED},
    "leg lens halved": {"objective": _HALVED},
    "leg lens kept": {
        "objective": f"clamp(clamp(fitness * {_KEPT}) + 0.2 * (clamp(1.0 * {_KEPT}) - clamp(fitness * {_KEPT})))"
    },
    "leg graded": {**_grader_parts("simpleqa", "graded"), "fitness": "clamp(graded)"},
}


def _maps_in(node: object, at: tuple[str, ...]) -> Iterator[tuple[tuple[str, ...], dict[str, str]]]:
    """Every `evaluator` map a definition spells, by its key path."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "evaluator" and isinstance(value, dict):
                yield (*at, key), {str(k): str(v) for k, v in value.items()}
            else:
                yield from _maps_in(value, (*at, str(key)))


def shipped_maps() -> dict[str, dict[str, Any]]:
    """Each tracked definition's map laid as its chain lays it: a `campaign` map over the defaults' and its families'
    (root-down), any other (an L4 seat's inner) over the defaults' alone (`tasks.py::_laid`); and the legs' maps."""
    tracked = subprocess.run(
        ["git", "ls-files", "--", "promptpotter/assets/datasets", "research/datasets"],
        cwd=_REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    docs = {path: yaml.safe_load((_REPO / path).read_text("utf-8")) for path in tracked if path.endswith(".yaml")}
    defaults = docs["promptpotter/assets/datasets/defaults.yaml"]["campaign"]
    knob = defaults["graded_parts"]
    out: dict[str, tuple[dict[str, str], str | None]] = {"defaults.yaml": (dict(defaults["evaluator"]), None)}
    for path, doc in sorted(docs.items()):
        for at, own in _maps_in(doc, ()):
            if path.endswith("defaults.yaml"):
                continue
            laid, connector = dict(defaults["evaluator"]), None
            if at == ("campaign", "evaluator"):
                for layer in [*(docs.get(str(p / "family.yaml")) for p in reversed(Path(path).parents)), doc]:
                    if isinstance(layer, dict):
                        connector = (layer.get("pipeline") or {}).get("connector") or connector
                        if layer is not doc:
                            laid |= (layer.get("campaign") or {}).get("evaluator") or {}
            out[f"{path}::{'.'.join(at)}"] = (laid | own, connector)
    justlogic, connector = out["promptpotter/assets/datasets/justlogic/family.yaml::campaign.evaluator"]
    out |= {label: (justlogic | parts, connector) for label, parts in _LEG_MAPS.items()}
    return {
        label: {"graded_parts": knob, "evaluator": laid, "connector": connector}
        for label, (laid, connector) in out.items()
    }


def map_freeze(filed: Mapping[str, Any]) -> dict[str, Any]:
    """Each shipped map's parts by closure id, compiled over its connector's bindings as a run compiles it, beside
    everything the id hashes; a part whose id moved while all of that stands refuses: its id was computed otherwise."""
    read: dict[str, Any] = {}
    for label, spec in shipped_maps().items():
        held = () if spec["connector"] is None else CONNECTORS.get(spec["connector"]).cell_bindings
        read[label] = part_closures(spec["evaluator"], GradedParts(**spec["graded_parts"]), held)
        for name, now in read[label].items():
            before = (filed.get(label) or {}).get(name)
            if before is not None and before["id"] != now["id"] and {**before, "id": None} == {**now, "id": None}:
                raise SystemExit(
                    f"{label} part {name!r}: its closure id moved {before['id']} -> {now['id']} while all it hashes "
                    "stands: an id computed otherwise re-reads every one filed"
                )
    return read


def main() -> int:
    contract = openapi()
    for path, document in (
        (_OPENAPI_PATH, contract),
        (_ASYNCAPI_PATH, asyncapi(contract["paths"])),
        (_DATA_ROOT_PATH, data_root()),
        # Shipped, so an entry reads the key its code lands under, never derives it.
        (SHIPPED_KEY, {"description": _REGENERATE, **landing_key_table(shipped_members())}),
        (_FUNCTION_VERDICTS_PATH, function_verdicts_document()),
    ):
        # `sort_keys` so a registration reorder is not a diff.
        content = json.dumps(document, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
        verb = "wrote" if replace_changed(path, content) else "unchanged"
        print(f"{verb} {path.relative_to(_REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
