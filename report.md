# x25-rows report

Base `93006d946` (origin/main last 2026-12-03 16:18 +0100). Arc `arc/x25-rows` @ `43c8494df`; `promptpotter/` +133/−122 (+11, baseline raised with its reason).

1. `d9c362285` done: gate.py at ruff py313 (`per-file-target-version`); below `requires-python` its first act is one line: the floor and `uv run --frozen --inexact python scripts/gate.py`. 0/0 pkg.
2. `8d63399e8` declined: `line_launches` has three callers and names a step; observability.md cites it. Row closed.
3. `0058b6dd1` done: `_post_once` returns `_Answered | _Resend | _Unreachable`; `_wait_out_outage(outage, sends)`. +87/−64.
4. `2983b3c1c` done: `Worded(rows, covers=Enum)`; "missing rows" 5 → 0. Served: generated TS gains PRODUCER_STATE_INFO and DELTA_STATE_LABEL. +37/−52.
5. `ec0a97221` done: workaround deleted. The real cause is StrictModel's `defer_build`, not a forward name: pydantic 2.13 fills `return_type` at schema build, so `model_rebuild()` defines it. TS byte-identical.
6. `43c8494df` done: `lacks_api_key` moved down to the application. +9/−6.

**Bootstrap fact:** `python3.13` `ast.parse(scripts/gate.py)` passes; `python3.13 scripts/gate.py` prints the floor line, exit 1.

**Gate:** full gate green, 31 checks. Equals-main: 59/59 legs UNMOVED (decisions, requests, derived). Digests unmoved. No wipe.

**Rows to file:** none.

**Symptoms:** `scripts/{last_green,complexity_ledger,offline_run,offline_world}.py` use PEP 758 excepts. They are fine because gate.py now refuses before it imports them.
