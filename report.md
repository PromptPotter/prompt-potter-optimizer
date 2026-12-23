# r16n: a step's cost is read once

Base `0459a2799`. Tip `wip/r16n` = `4aad77d4f`. **STOPPED: all three links are built, none lands without your ruling.
No prefix is green, so `arc/r16n` is not pushed.** `origin/main` is dated `Fri Dec 18 12:00:05 2026 +0100`.

**Two named stops fired. Neither can be built away:**
1. **Potter's behaviour key moves**: `8787437d78b4d73b` → `61352cb39d9ad721` at link 1 → `ef7fcfcae44c8c9c` at links 2
   and 3. No leg's behaviour moves it at link 1: the key hashes the text of definitions potter's unrun code reads.
   Link 1 must edit `ReadPair` (its validator refuses a lift over fewer cells than the headline). Link 2 must edit
   `TokenAccount.from_step_tokens` (it reads `reported_no_count`, which goes).
2. **`potter/capped-unmeasured`'s requests move** (4 of 4) from link 2: `spend $0.559` → `$0.563` in round 1, `$2.46` →
   `$2.47` in round 2. The bills are equal. `bench/line.py::reserve_selection_pass` averages the rows' `cost`, so
   `-0.5` rows held the set-aside down; now it averages known costs. No decision moves.

**To land:** accept both moves, let the gate write `behaviour_keys.json` (uncommitted here), and take `wip/r16n`.

| link | commit | package +/− | tests +/− | `package_lines` |
|---|---|---|---|---|
| 1 | `4a0a8e338` | 16/20 | 0 | 115290 → 115286 |
| 2 | `fca387d38` | 70/68 | 10/0 (the step home) | → 115288 |
| 3 | `4aad77d4f` | 1/4 | 0 | → 115285 |

`test_lines` 17512, `test_facts` 239 throughout. LEAN: −5 lines. No fact added. No wipe.

**Re-tests, base → tip**
- Link 1, five cells, one of unknown tokens: raises → headline n 5, composite n 4.
- Link 2: `-0.5` with tokens: row `cost` `-0.5` → unknown, count 15 kept. The `git grep` prints nothing.
- Link 3: NaN search: no step, `cost` 0.002 → step filed (`said: nan`), `cost` unknown, replay metered at the web bound.

**Gate at the tip** (`--py --web --against 0459a2799`): 33 checks, 2 red: `offline-run` (the key above) and
`equals-main` (the requests above). Derived files also move on `capped-unmeasured` and `arms-unread/arm-potter`, as
briefed. Link 1 alone: 1 red, the key; every leg UNMOVED. `--digests` equal.

**Data:** L `c7c4c49dd6093142` → `0e72e5ec6cabcdeb`, once. `land-data --dry-run`: 4 steps on its home; 64 archive and
64 ledger steps on the base's whole `capped-unmeasured` root.

**Decided in-run**
- A step that said an impossible cost files no rate's price, though the book still prices that call at our rate.
- `telemetry.py::rate_priced_usd` is deleted (outside the file set): only harbor called it, and `cell_billing`
  overwrote its figure.
- Decision 5: `dbllmbench.py`'s `spent=` stays at 8. It is the only channel for a failed cell's token count.

## Lander's lines
- Strike the three rows below. The `dbllmbench` nit stays open, unless you retire it on decision 5.
- R16's header and sequence row recounted with `r16n, <date>: a step's cost is read once`.
- CHANGELOG: "A run no longer stops when one answer came back without a token count; that answer is left out of the
  measures that need it."
- CHANGELOG: "A provider reply stating an impossible cost now reads as unknown everywhere, never as a negative cost."

## Rows closed (deleted in their links' commits)
- **A cell with no `composite` crashes its run**
- **A said cost below zero is read as the cell's `cost`**
- **A search whose cost is not finite leaves its row without its part**

## Rows to file
- **The composite block's reference is always absent** (r16n): `application/views/readout.py` asks
  `pair.reference_level("objective")`, but a measurand's key is its role (`fitness`, `composite`, `hit`), so it reads
  `None`. Root: a measurand is named by its role alone. **Re-test:** `git grep -n 'reference_level("objective")' --
  promptpotter` prints nothing.

## Symptoms (read in code, not reproduced)
- `connectors/harbor.py::_sum_spend`: trials' costs are summed before any is read, so one said below zero beside a
  larger positive one reads as a reported bill. Suspected root: a cost is read at the sum, not at the send.
- `domain/wire_record.py::real`: an LLM step (not a search) stating a NaN cost is refused as its reply is parsed.
  Suspected root: a reply's step is read by the filed row's reader.
- The brief's "no leg reaches any of the three states" does not hold: `capped-unmeasured` says `-0.5` and NaN.
- `common.md`'s base check fails: `0459a2799` is not under `origin/release/next`. It is under `origin/arc/r16k`, as
  the brief names.

## Shared defs touched
`StepUsage` (`said`, `closed_unread`, `counted`, `usd`), `TokenAccount.from_step_tokens`, `ReadPair`
(`reference_level`, its validator), `Coverage.scored`'s description, `steps.py::STEPS`' tail.
