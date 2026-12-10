"""The regenerators' checks: each build script run, red where an output it names moved."""

from gatehouse.kit import probe, rewrote

ts_types = probe("scripts/build_ts_types.py", rewrote)
vendor_marks = probe("scripts/build_vendor_marks.py", rewrote)
optimizer_schemas = probe("scripts/build_optimizer_schemas.py", rewrote)
specs = probe("scripts/build_specs.py", rewrote)
