# b8-doors-2: continue b8-doors from its two doors (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/arc/b8-doors` at `45e48a822`, whose own base is `2e7c212c8`. Continue that chain and keep its commit.
Push your arc as `arc/b8-doors-2`.

**The brief is `briefs/b8-doors.md`.** Its links, owners and done-when stand. Read its report first,
`origin/out/b8-doors-report:report.md`. It built `World.walking(until=RUNNING|GATE)` and `World.campaign(budget=)` in
`tests/test_world_doors.py`, and stopped there.

**What the report found, and what it changes:**
- Each of the 16 lines hand-drives a command inbox, a hold or a budget book on a seated cycle (`test_spend.py:1393`, for
  example, arms a `SpendBook` on a hand-held job). Each is a rewrite of its fact on a real run, not a swap.
  - Do the rewrites in the order of recon8-out § D's tables, one commit per file.
  - A fact whose state no door reaches gets its door, or is named in the report with the reason. A hand seat that
    stays needs that reason.
- `execute_round` keeps its package reader (`runner/loop.py:39`). Only the tests' 7 calls go.
- Check `campaign(budget=)` against `:4502` and `:4616`: does a declared budget cut at the same cell?
- Then `World.vanished()`, then links 3 and 4 of `b8-doors.md`.

**Environment.** The venv needs `uv sync --frozen` with every pinned extra (`dev api harbor dspy excel mcp
benchmarks`, as `scripts/gate.py::_PINNED_EXTRAS` lists them) before the gate runs.

**Done when:** `b8-doors.md`'s done-when holds, the full gate is green, every leg reads UNMOVED, and the digests are
equal at base and tip.
