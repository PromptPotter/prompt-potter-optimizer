# se1: four small ends

Base `2fbe1c6063ec541464b80ab5124d3d401b28f974`; origin/main Fri Dec 18 12:00:05 2026 +0100. Tip: `arc/se1` `939585fb`, four commits. `wip/se1` holds the same work, less `behaviour_keys.json`.

| Row | Closed by | Probe at base | Probe at tip |
|---|---|---|---|
| R32 filed cell | `0753a4ce`: `EvaluatorFacts` files what the campaign's table says of a cell, and `cell_record` reads that | an errored cell's connector term `{}`, a silent answer `{}` | `{'k': 3.0}`, `{'k': 0.0}`, as live |
| R32 gold shapes | `e43fbaef`: `gold_shape` = JSON type, keys with their value types, element types one level deep | words second, other element kind second: not refused | both refused, naming the row; 5,000 rows of one shape: 3 reads, 15 ms |
| R29 `max_price` | `7cc6541f`: `potter/web-priced` lays it and checks each cell's hold | `price_capped_on` empty: leg exits 0 | exits 1, "held at $0.02928…, its laid price at $0.019642"; as shipped exits 0 |
| R30 generator | `939585fb`: `definitions-open` remakes the 118 files | one gold edited by hand: check green | red, "stale"; generator 1.8 s → 1.3 s, no byte moved |

- **Same shape, also closed:** a connector's or an observation's unit was read off the core table in the fold's levels (row 1).
- **Which check:** `schema-builds` remakes no file. `definitions-open` already reads `research/datasets/`, so it is the one; it takes 3.6 s here, 2.5 s at base.
- **`WORLD` is not bumped:** no answer of an edge moves, and its own comment asks a bump only for that.
- **Holdout hunks:** the `web-priced` row, the knob `max_price` and its check (`scripts/offline_run.py`); `definitions_open.py`; that check's `reads`/`writes` in `graph.py`.
- **Lines:** `promptpotter/` +93 -75 (net +18 with the generated keys; row 1 -1, row 2 +19). `tests/` and `webapp/` 0. `package_lines` 113,046 → 113,064, baseline raised for `gold_shape`. `test_lines` 16,907 and `test_facts` 232, both unmoved.
- **Landing key moves** `f4712b7e651f7d08` → `823b44a971183243`: the fold basis on the ledgers has a new shape, so run data needs a reset on the operator's word. No migration written.

## Proof
- Full gate at the final tip, `--py --web`: 31 checks green, 13 of them kept from an earlier green on the same sources. No CHANGELOG line: v0.9.2 has no such probe of a reply.
- `--against` the base, run on the same tree less `behaviour_keys.json`: `offline-run` was red only for rewriting that file, now committed. `equals-main` is red on three legs:
  - `potter/web-priced`: intended, its cells are keyed with the price.
  - `potter/graders-capped` and its `-reversed` twin: not this chain's, see Symptoms.
  - every other leg: decisions, requests and derived files UNMOVED.
- Digests and behaviour keys moved for capo, capo-pobb, gepa and potter; levi's stand. Their straight runs' decisions and requests are UNMOVED, so I read it as the keyed sources moving; I did not trace it to one def.

## Symptoms
- `scripts/offline_run.py::GRADERS_CAPPED`: `backend_cells` varies by run. 12 runs a tree, four at once: base 155 ×8, 156 ×3, 157 ×1; tip 155 ×7, 156 ×3, 157 ×2. Grader calls are 95 and 94 every time. Suspected root: how many cells land once the cap has stopped the run follows the loop's timing.
- `tests/edges/test_reaper.py::test_the_reaper_takes_a_producer_only_once_it_no_longer_holds_its_cycle` failed once, in `tests/edges/factories.py::run_holding`; it passed alone and in every later run. Not reproduced.

## Rows closed
**A filed cell is read back over the core's table alone** · **A gold shape absent from the bank's first row is not proven** · **No leg lays a `max_price`** · **The small tasks' generator is tied to no check**

## Rows to file
- R29: **A capped leg's cell count follows the machine** (se1, 12-25): `potter/graders-capped` and its twin file 155 to 157 backend cells on one tree, so `equals-main` can be red with nothing moved. Root: the world owns the order cells land in, past a stop too. **Re-test:** twelve runs of the leg, four at once, file one count.
