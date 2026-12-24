# hd1 · R14 closed whole (4 rows); the R16 row stands, its fix built and attached (over the 25-line stop)

Base `572ef9c7`, tip `arc/hd1` = `ca3190a7`. `promptpotter/` lines per commit; no test line or fact added or removed.

1. **`aforward` through `dspy.Parallel`**: closed, `58dc4086` (+44/-61). Program and metric run in a worker thread, an async one on its own loop; `send`/`asend` are one. Base: `NEVER RETURNED`, tip: score 1.0, 3 sent, 3 bills. A cancelled cell sends nothing further; the call already out is billed.
2. **A judge set by the metric's own `dspy.context`**: STANDS. Built as briefed (an adapter around the one in force) it costs +41 (67/26), past your 25, so it is not on the arc: `judge-metering.patch` beside this file applies on `58dc4086`. Its probe: judge 2 sent, 1 bill -> 2 bills; in `dspy.Parallel` 3 sent, 1 bill -> 3 bills, each at the judge's own rate. It was not gated. mypy and ruff passed.
   - Still open with it: a metric calling `lm(...)` directly, and one setting its own adapter in the same context (both probed: 2 sent, 1 bill); by reading, DSPy's decision-request clients. The only door I see for these is patching DSPy's `BaseLM.__call__` in the host's process; not tried.
   - With it, a judge on a provider we hold no key for ends the cell or run, as the student's does.
3. **Harbor's moved layout**: closed, `5d7c9d09` (+6/-6). Base: `PIPELINE`, tip: `BackendAnswerError` naming Harbor 0.22.0 and the series read.
4. **A rejected key hidden by an agent that sends itself**: closed, `9d93005a` (+38/-25). `_agent_failure` maps Harbor's type to our category. Base: 401, "Not logged in", rate limit, usage limit, overload all `None`; tip: `KEY_REJECTED` x2, `PROVIDER_THROTTLED`, `PROVIDER_CREDIT`, `SERVER`. Harbor has no type for "API Error: 401", so that one is read from its words. Vibe's own price/turn/token limits, which Harbor also calls a usage limit, stay as they were.
   - Know: a rate-limited episode is now run again inside its cell's clock, as terminus-2's already was; each rerun is paid.
   - The 401 was proven to its category, not through a whole run: `scoring/walk.py` maps `KEY_REJECTED` to the stop, by reading.
5. **A long output just before the summary step**: closed, `ca3190a7` (+7/-4). Harbor's real `_query_llm`, limit 12000: base `HALTED`, tip refused unsent, summarized, next turn answered. No history, or `enable_summarize: false`: halts as before.

Net `promptpotter/`: -1 (95/96), not the -20 expected: commit 1 gave -17, the Harbor rows cost +16, mostly row 4's table. Two one-caller helpers in `harbor.py` were inlined to stay under the `package_lines` ceiling.
`wip/hd1` holds the same tree, with row 4's trim as its own `wip:` commit; `arc/hd1` has it folded in.
Digests: all six equal the base's. No key, generated file, default or model text moved.
Docs moved: `code-debt-cleanup.md`, `dspy-optimizer.md`, `backend-integration.md`, `datasets.md`. CHANGELOG untouched.
Gate: `--changed` green on commits 3 and 4; commit 1's one red was `ruff-format`, fixed before it was committed; the tip's full `--py --web --against` is green, 32 checks, `equals-main` with nothing moved.

**Row to file (R16, cb1's file; only if the patch lands):** a step the pipeline does not declare has no provider in `sample_measurement.py::_reported_usage`, so a judged cell's row reads its cost unknown (bounded by `at_most_usd`). Fix: `provider=pairs[node_name][1] if node_name in pairs else usage.provider`.
