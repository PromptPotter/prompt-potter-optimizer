# hb1: a hold is what the send can cost, and a full cap waits for its own calls

**Done, 3 of 3 links.** Root R16. Base `81e7d346c`; `origin/main` Fri Dec 18 12:00:05 2026 +0100; tip `4b1ec6d` on `arc/hb1`. No paid call.

| link | commit | `promptpotter/` | tests |
|---|---|---|---|
| 1 hold is the send's size | `82b1bce` | +83 −19 | 0 |
| 2 wait for calls out | `6db99e0` | +42 −30 | +4 −4 |
| 3 preview prices a panel | `4b1ec6d` | +118 −32 | 0 |

`test_lines` 16912 → 16912, `test_facts` 231 → 231. No fact added; one row re-pointed (it pinned the instant reserve refusal). **LEAN: not met.** `package_lines` 110965 → 111070, all substance: sizing, the closing rule, the panel's geometry.

**Bound rested on.** TermNorm enforces `input_bytes` and `max_tokens` before any provider call, and a token is never shorter than a byte. A backend adding text past the cap refuses the cell, so the hold never under-counts.

**Holds before → after** (offline, 8,192 max_tokens × 3 attempts)
- Text cell: $0.0193 / 119,112 tokens → about $0.0105 / 31,266–31,644.
- JSON cell: unchanged. A repair quotes the failed reply, so its text is not ours whole.
- Optimizer call: `l1_generate` $0.0097–0.0112, unchanged; only a pinned `route_order` lowers it.
- L4 seat: no bound of its own, before and after.

**The paid run, offline:** two seats, cap $0.20, 20-row rounds, 36 attempts a cell so that one cell's hold fills the cap. Base stops `spend_budget` at $0.0002 billed; the tip finishes at $0.0195, all 11 inner runs on their rounds. A spent cap still stops: $0.0240 billed of $0.0240, named in the stop.

**Preview, cap $0.20:** fresh home "at most $20.84"; after that run "about $0.0432", from the archive's outer rows. It assumes whole rounds and counts replays, so it reads above the bill. The outer's own optimizer calls are never in it.

**Gate** `--py --web --against 81e7d346c`: 32 green. equals-main: every leg UNMOVED. Digests: six of six same. Landing and behaviour keys unmoved. No wipe. No judge file touched.

**Decided in-run**
- A sibling's bench set-aside is not waited on: that run may wait on the asker.
- The archive's empty model predicate now matches chains naming no model. It matched nothing, so an L4 outer's price was unreadable; preflight and named roots read it too.
- The estimate rides the served `costs` sentence, so every surface shows it with no new field.
- Commits carry the brief's trailer.

## Census
Owns: `spend_book.py`, `wallet.py`, `openai_compat.py`, `scoring/{sample_measurement,turns}.py`, `connectors/{protocol,termnorm}.py`, `head_to_head_price.py`, `launching.py`, `inner/spawn.py`, `initialization/{mint,open_cycle}.py`, `preflight.py`, `domain/{connector,pipeline_schema}.py`, `measurement_archive.py`.
Shared defs touched: `_ScoringPhase.wait`, `run_walks`, `_send_cell`, `_attempt_bound`, `start_preview`, `panel_rows`. TermNorm read at `7e1ac42`.

## Rows closed
None whole; R16's status and R16β's text are rewritten.

## Rows to file
None.

## Symptoms
- `scoring/turns.py::affordable`: it seems to subtract its own calls twice at enclosing levels (`fits` counts them, then `− out()`), so an L4 seat sends fewer abreast than its cap allows. Slows, never stops. Read, not measured. Root R16.
- `head_to_head_price.py::start_cost`: an open-round bound still uses the unsized `cell_bound`, so it can read high.
