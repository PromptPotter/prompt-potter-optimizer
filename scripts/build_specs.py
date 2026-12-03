from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from processes import replace_changed
from pydantic import TypeAdapter

# ruff: noqa: E402 -- we import from promptpotter after adjusting sys.path
_REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_REPO))

from promptpotter.application.cycle_reads import StampedEnvelope
from promptpotter.application.maintenance.landing_key import SHIPPED_KEY
from promptpotter.infrastructure.data_root import KINDS, pinned_schemas, row_schema
from promptpotter.main import app
from promptpotter.shared.hashing import stable_hash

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

The outbound Server-Sent Events channel: every frame is a `StampedEnvelope`; the leading
`stream_snapshot` frame's `payload` is the served dashboard, a record frame's is null. The
subscription contract (snapshot first, then the live tail; gap recovery; no replay)
is `docs/developer/stable-api.md` § The event stream.
"""


_DATA_ROOT_DESCRIPTION = f"""\
{_REGENERATE}

Every SURVIVOR and CACHE row of `promptpotter/infrastructure/data_root.py`, by its patterns
under the data root: a SURVIVOR that stops loading refuses the landing; a CACHE file that stops
loading is dropped by the landing, which says so.
"""


def data_root() -> dict[str, Any]:
    return {"description": _DATA_ROOT_DESCRIPTION, "kinds": pinned_schemas()}


def derived_landing_key() -> str:
    """Every row's patterns, fate and shape, a ledger's every record kind's: a move in any is what a
    landing has to land."""
    return stable_hash({kind.name: row_schema(kind) for kind in KINDS}, length=16)


def openapi() -> dict[str, Any]:
    schema: dict[str, Any] = json.loads(json.dumps(app.openapi()))
    # Pinned: `APP_VERSION` tracks `pyproject.toml`, so every release bump would read as an API diff.
    schema["info"]["version"] = "generated"
    schema["info"]["description"] = _OPENAPI_DESCRIPTION
    return schema


def asyncapi(paths: dict[str, Any]) -> dict[str, Any]:
    roots, defs = TypeAdapter.json_schemas(
        [("frame", "serialization", TypeAdapter(StampedEnvelope))],
        ref_template="#/components/schemas/{model}",
    )
    schemas: dict[str, Any] = defs["$defs"]
    return {
        "asyncapi": "3.0.0",
        "info": {
            "title": "Cycle event stream",
            "version": "generated",
            "description": _ASYNCAPI_DESCRIPTION,
        },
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
                "ProjectionFrame": {
                    "contentType": "application/json",
                    "payload": roots[("frame", "serialization")],
                }
            },
            "schemas": schemas,
        },
    }


def main() -> int:
    contract = openapi()
    for path, document in (
        (_OPENAPI_PATH, contract),
        (_ASYNCAPI_PATH, asyncapi(contract["paths"])),
        (_DATA_ROOT_PATH, data_root()),
        # Shipped, so an entry reads the key its code lands under, never derives it.
        (SHIPPED_KEY, {"description": _REGENERATE, "key": derived_landing_key()}),
    ):
        # `sort_keys` so a registration reorder is not a diff.
        content = json.dumps(document, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
        verb = "wrote" if replace_changed(path, content) else "unchanged"
        print(f"{verb} {path.relative_to(_REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
