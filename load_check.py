import collections, pathlib, sys, yaml
from promptpotter.application.datasets.loaders import cut_bank
from promptpotter.application.maintenance import landing  # completes the registries
root = pathlib.Path("research/datasets/public-tasks")
for name in sys.argv[1:]:
    shared, own = (yaml.safe_load(f.read_text("utf-8"))["source"] for f in (root / "family.yaml", root / name / "dataset.yaml"))
    rows = cut_bank(None, shared | own)
    gold = collections.Counter(r.ground_truth for r in rows)
    twins = len(gold) - len({"".join(c for c in g.lower() if c.isalnum()) for g in gold})
    print(name, "rows", len(rows), "answers", len(gold), "commonest", round(max(gold.values()) / len(rows), 3),
          "longest", max(len(r.query) for r in rows), "spelled twice", twins, "OK" if len(rows) >= 630 else "TOO FEW")
