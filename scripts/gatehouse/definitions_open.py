"""`definitions-open`: every shipped and research definition, opened the way run init opens it, up to
its first row read, in the engine host. A definition that cannot open ships green today and is found
by a paid `new`; one whose graph is not offline is printed at the depth it reached, never called opened.
First the small tasks' sets are remade from their `rows.py`: red where a file moved."""

from processes import Outcome

from gatehouse.engine_probes import Hosted
from gatehouse.kit import rewrote

# Read from each name's own tier, so no tier shadows another; the host's home is the gate's empty one.
# The stop line is the first row read: no bank, no backend; an L4 panel resolves its cells, reading no row.
_PROBE = """
import asyncio, runpy, sys
runpy.run_path("research/datasets/unwritten-rules/generate.py", run_name="__main__")
from promptpotter.application.datasets.authored import ConfigLayers, runnable_definition
from promptpotter.application.maintenance.landing import entry_root
from promptpotter.application.pipeline_resolve import experiment_outside_run, merge_outside_run, served_pipeline
from promptpotter.infrastructure.store.dataset_access import ResolvedDataset, definition_names
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.identity import default_identity
stores = build_stores(default_identity(), root=entry_root())
def opened(name, definition):
    connector, layers = definition.owner, ConfigLayers.of(stores.root, definition, None)
    layers.config(stores.root)
    if connector.serves_pipeline:
        return f"short   {name}: config; its graph is its backend's, unknown offline"
    experiment = experiment_outside_run(stores, definition)
    served = asyncio.run(served_pipeline(stores, connector, endpoint=definition.endpoint, experiment=experiment))
    res = merge_outside_run(stores, definition.pipeline, layers, served, bank=None)
    res.refuse_unrunnable(dataset=name, ships_prompts=bool(definition.origin))
    return f"opened  {name}: whole, less its bank"
for tier, root in (("install", stores.root.install_datasets_root), ("research", stores.root.research_datasets_root)):
    for name in definition_names(root):
        try:
            line = opened(name, runnable_definition(ResolvedDataset(name, root / name, tier, root, stores.root.install_datasets_root)))
        except Exception as exc:
            print(f"refused {name}: {type(exc).__name__}: {exc}")
        else:
            print(line)
if "datasets" in sys.modules:
    print("refused (the check): it imported `datasets`, past the first row read")
"""


def _remade_and_opened(out: str) -> Outcome:
    rc, said = rewrote(out)
    if rc:
        return rc, said
    opened = "\n".join(line for line in out.splitlines() if not line.startswith("unchanged "))
    if any(line.startswith("refused") for line in opened.splitlines()):
        return 1, "a shipped definition does not open:\n" + opened
    return 0, opened


definitions_open = Hosted(_PROBE, _remade_and_opened)
