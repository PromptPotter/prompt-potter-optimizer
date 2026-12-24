"""The regenerators' checks: each build script run in the engine host (`engine_probes.py::EngineHost`), red where an
output it names moved."""

from gatehouse.engine_probes import Hosted
from gatehouse.kit import rewrote

ts_types = Hosted("scripts/build_ts_types.py", rewrote)
optimizer_schemas = Hosted("scripts/build_optimizer_schemas.py", rewrote)
specs = Hosted("scripts/build_specs.py", rewrote)
