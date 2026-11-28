"""An install's `block_packs/*/pack.json` as v0.8.21 wrote it: each cited snippet sheds what no
reader read (`domain/prompt_block.py::Cited`), its locator, verbatim and evolved pair, and its
reported task family, benchmark, models and baseline. The operator wrote the pack; only those go."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path

from promptpotter.config.paths import BLOCK_PACKS_DIR
from promptpotter.config.prompt_blocks import PACK_FILE
from promptpotter.infrastructure.store.data_root import Staged, read_as_staged

CITED_FIELDS = ("locator", "verbatim", "evolved_or_authored", "evolved_on_model")
REPORTED_FIELDS = ("task_family", "benchmark", "evaluated_on_models", "baseline")


def staged(projects_root: Path, before: Mapping[Path, bytes]) -> list[Staged]:
    moved: list[Staged] = []
    for path in sorted((projects_root.parent / BLOCK_PACKS_DIR).glob(f"*/{PACK_FILE}")):
        pack = json.loads(read_as_staged(path, before) or b"{}")
        shed = 0
        for snippet in pack.get("snippets", []):
            if (cited := snippet.get("provenance", {})).get("kind") != "cited":
                continue
            for held, fields in (
                (cited, CITED_FIELDS),
                (cited.get("reported", {}), REPORTED_FIELDS),
            ):
                gone = [field for field in fields if field in held]
                shed += len(gone)
                for field in gone:
                    del held[field]
        if shed:
            data = json.dumps(pack, indent=2, ensure_ascii=False).encode("utf-8")
            moved.append(
                Staged(path, data, f"block pack {path.parent.name} sheds {shed} citation field(s)")
            )
    return moved
