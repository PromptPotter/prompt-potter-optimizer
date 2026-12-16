# A: the model refuses what the roster refused (an undeclared key; an `inner` missing a fact; a floored row with a lift).
import json
import sys
from pathlib import Path

from promptpotter.application.maintenance import landing  # noqa: F401
from promptpotter.infrastructure.store.measurement_archive import answer_of

raw = next(
    line
    for p in sorted(Path(sys.argv[1]).rglob("measurements/**/cells/*.jsonl"))
    for line in p.read_bytes().splitlines()
    if b'"inner"' in line
)
row = json.loads(raw)


def where(d):
    if isinstance(d, dict):
        if "cell_report" in d and "inner" in d["cell_report"]:
            return d["cell_report"]
        for v in d.values():
            if (f := where(v)) is not None:
                return f
    return None


for name, mutate in (
    ("undeclared key", lambda r: r.__setitem__("sneaky", 1)),
    ("inner lacks nodes_called", lambda r: r["inner"].pop("nodes_called")),
    ("floored with a lift", lambda r: r.update(floored=1)),
    ("rounds absent", lambda r: r.pop("rounds")),
):
    copy = json.loads(raw)
    mutate(where(copy))
    try:
        answer_of(json.dumps(copy))
        print(name, "-> READ (not refused)")
    except Exception as e:  # noqa: BLE001
        print(name, "-> refused:", type(e).__name__, str(e).splitlines()[0][:100])
answer_of(raw)
print("unmutated -> read")
