"""r19b link A throwaway: three capo twins through InnerCells.owners, and the shipped lever comparisons."""
import dataclasses, itertools
import promptpotter.application.maintenance.landing  # completes the registries
from types import SimpleNamespace
from promptpotter.infrastructure.store.root import Root
from promptpotter.config.paths import enter_home
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.inner.tasks import cell_optimizer
from promptpotter.domain.l4.cells import InnerCell, InnerCells
from promptpotter.domain.pipeline_manifest import ManifestNode

enter_home((root := Root.from_env()).home)
sel = {n: select_optimizer(bench_choice(root, n), root) for n in ("potter", "capo", "capo-pobb", "gepa", "levi")}
opt = {n: cell_optimizer(s, "scoring") for n, s in sel.items()}

def owners(a, b):
    cells = InnerCells(cells=(SimpleNamespace(id="s1"), SimpleNamespace(id="s2")),
                       by_dataset={"a": InnerCell(None, a), "b": InnerCell(None, b)},
                       datasets={"s1": "a", "s2": "b"}, estimator="")
    try:
        cells.owners
        return "one lever"
    except ValueError as exc:
        return f"refuses: {exc}"

def twin(node, row):
    s = sel["capo"]
    man = s.manifest.model_copy(update={"nodes": {**s.manifest.nodes, node: row}})
    return dataclasses.replace(cell_optimizer(dataclasses.replace(s, manifest=man), "scoring"), name="capo-twin")

capo = sel["capo"].manifest
node = "survival"
row = capo.nodes[node]
unset = [f for f in ManifestNode.model_fields if f not in row.model_fields_set and f != "config"]
stated = ManifestNode.model_validate({**row.model_dump(exclude_unset=True), **{f: getattr(row, f) for f in unset}})
print("survival unset fields stated:", unset, "| rows equal as models:", stated == row)
print("twin 1 (defaults stated):     ", owners(opt["capo"], twin(node, stated)))
print("twin 2 (member_data differs): ", owners(opt["capo"], twin(node, row.model_copy(update={"member_data": {"probe": 1}}))))
print("twin 3 (description differs):", owners(opt["capo"], twin(node, row.model_copy(update={"description": "in other words"}))))
pairs = [(n, a, b) for a, b in itertools.combinations(opt, 2) for n in opt[a].levers if n in opt[b].levers]
eq = sum(opt[a].levers[n] == opt[b].levers[n] for n, a, b in pairs)
print(f"shipped comparisons: {len(pairs)}, equal {eq}")
for n, a, b in pairs:
    print(f"  {n:22s} {a}~{b}: {'equal' if opt[a].levers[n] == opt[b].levers[n] else 'UNEQUAL'}")
