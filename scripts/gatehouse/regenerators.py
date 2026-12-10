"""The regenerators' checks: each build script run, red where an output it names moved; the engine's
three in the engine host (`engine_probes.py::EngineHost`), `vendor-marks`, which runs no engine, alone."""

from gatehouse.engine_probes import Hosted
from gatehouse.kit import probe, rewrote

ts_types = Hosted("scripts/build_ts_types.py", rewrote)
vendor_marks = probe("scripts/build_vendor_marks.py", rewrote)
optimizer_schemas = Hosted("scripts/build_optimizer_schemas.py", rewrote)
specs = Hosted("scripts/build_specs.py", rewrote)
