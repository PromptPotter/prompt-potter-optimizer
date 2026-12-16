import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from processes import REPO, replace_changed
from pydantic import BaseModel

from promptpotter.application.bench.task_context import CheckinOutput
from promptpotter.application.maintenance.landing import complete_registries
from promptpotter.application.optimizer_contract import LlmNode
from promptpotter.application.optimizer_manifest import authored_manifest, row_members
from promptpotter.config.paths import checkin_assets_root, optimizers_root
from promptpotter.domain.pipeline_manifest import ManifestSwitch
from promptpotter.infrastructure.store.io import read_yaml


def _manifests() -> dict[Path, Mapping[str, type[BaseModel]]]:
    """Each shipped folder's: an install's own folder binds only what these register."""
    out: dict[Path, Mapping[str, type[BaseModel]]] = {checkin_assets_root(): {"checkin": CheckinOutput}}
    for directory in sorted(d for d in optimizers_root().iterdir() if (d / "pipeline.yaml").is_file()):
        authored = authored_manifest(directory / "pipeline.yaml")
        # A switch writes none: its schemas are those of the manifests it reads its nodes from.
        if isinstance(authored, ManifestSwitch):
            continue
        # Manifest order: the file's key order is the committed artifact's.
        out[directory] = {
            node: model
            for node, member in row_members(directory.name, authored.nodes).items()
            if isinstance(member, LlmNode) and (model := member.response_model) is not None
        }
    return out


def _entry(node: str, model: type[BaseModel]) -> dict[str, Any]:
    schema = model.model_json_schema()
    return {
        # DECLARATION order, never sorted: field order is generation order (`NodeOutputSchema`).
        "fields": list(schema.get("properties", {})),
        "json_schema": {
            "name": node,
            # The wire ships `strict: True` (`openai_compat.py`), so the manifest says so too.
            "strict": True,
            "schema": schema,
        },
    }


def main() -> int:
    complete_registries()
    # One line per file it writes, `wrote` where the content moved: the gate's probe reads them.
    for directory, models in sorted(_manifests().items()):
        declared = read_yaml(directory / "pipeline.yaml").get("nodes") or {}
        if orphans := sorted(set(models) - set(declared)):
            raise SystemExit(f"{directory}: response models its manifest declares no node for: {orphans}")
        resolved = {f"{node}/1": _entry(node, model) for node, model in models.items()}
        out_path = directory / "resolved_schemas.json"
        # `ensure_ascii=False`: escaped prose cannot reproduce the committed output byte for byte.
        content = json.dumps(resolved, indent=2, ensure_ascii=False) + "\n"
        verb = "wrote" if replace_changed(out_path, content) else "unchanged"
        print(f"{verb} {out_path.resolve().relative_to(REPO).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
