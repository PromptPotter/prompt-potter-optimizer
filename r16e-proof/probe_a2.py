# A proof 2: every warm archive cell line under the given roots reads through answer_of; count outer rows.
import sys
from pathlib import Path

from promptpotter.application.maintenance import landing  # noqa: F401  (completes the registries)
from promptpotter.infrastructure.store.measurement_archive import answer_of

for root in sys.argv[1:]:
    lines = outer = 0
    refused: list[str] = []
    for path in sorted(Path(root).rglob("measurements/**/cells/*.jsonl")):
        for raw in path.read_bytes().splitlines():
            if not raw.strip():
                continue
            lines += 1
            try:
                answer = answer_of(raw)
            except Exception as e:  # noqa: BLE001
                refused.append(f"{path}: {type(e).__name__}: {str(e)[:200]}")
                continue
            outer += "inner" in answer.cell.pipeline.cell_report
    print(root, "cell lines", lines, "outer rows", outer, "refused", len(refused))
    for r in refused[:5]:
        print("  ", r)
