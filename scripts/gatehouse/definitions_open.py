"""`definitions-open`: every shipped and research definition, opened the way run init opens it, up to
its first row read, in the engine host. A definition that cannot open ships green today and is found
by a paid `new`; one whose graph is not offline is printed at the depth it reached, never called opened."""

from processes import Outcome

from gatehouse.engine_probes import Hosted

# Read from each name's own tier, so no tier shadows another; the host's home is the gate's empty one.
# The stop line is the first row read: no bank, no panel resolve (`dataset_experiment`), no backend.
_PROBE = """
import asyncio, sys
from promptpotter.application.datasets.authored import ConfigLayers, runnable_definition
from promptpotter.application.maintenance.landing import entry_root
from promptpotter.application.pipeline_resolve import merge_outside_run, served_pipeline
from promptpotter.config.paths import install_datasets_root, research_datasets_root
from promptpotter.infrastructure.store.dataset_access import ResolvedDataset, definition_names
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.identity import default_identity
stores = build_stores(default_identity(), root=entry_root())
def opened(name, definition):
    connector, layers = definition.owner, ConfigLayers.of(definition, None)
    layers.config(stores.root)
    if connector.serves_pipeline:
        return f"short   {name}: config; its graph is its backend's, unknown offline"
    if connector.owns_panel and connector.pipeline_declaration is not None:
        return f"short   {name}: config; its graph derives from its panel, which no row read here holds"
    served = asyncio.run(served_pipeline(stores, connector, endpoint=definition.endpoint, experiment=None))
    res = merge_outside_run(stores, definition.pipeline, layers, served, bank=None)
    res.refuse_unrunnable(dataset=name, ships_prompts=bool(definition.origin))
    return f"opened  {name}: whole, less its bank"
for tier, root in (("install", install_datasets_root()), ("research", research_datasets_root())):
    for name in definition_names(root):
        try:
            line = opened(name, runnable_definition(ResolvedDataset(name, root / name, tier, root)))
        except Exception as exc:
            print(f"refused {name}: {type(exc).__name__}: {exc}")
        else:
            print(line)
if "datasets" in sys.modules:
    print("refused (the check): it imported `datasets`, past the first row read")
"""


def _refused(out: str) -> Outcome:
    if any(line.startswith("refused") for line in out.splitlines()):
        return 1, "a shipped definition does not open:\n" + out
    return 0, out


definitions_open = Hosted(_PROBE, _refused)
