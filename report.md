# dp1: three sizes of L4 pilot

Base `81e7d346c`; `origin/main` dated Fri Dec 18 12:00:05 2026 +0100. Tip `arc/dp1` `b3cbc43`, all five links.

| commit | link |
|---|---|
| `d603701` | `debug`, plus the shared geometry in `family.yaml` |
| `058e9d8` | `screen` |
| `6981ba8` | `confirm` |
| `b3cbc43` | thirteen old members deleted, with docs, skill, one test |

**Proof at the tip's tree:** gate `--py --web --against 81e7d346c` green (32 checks, 21 more unchanged since green). `equals-main`: no decision, request or served value moved, any optimizer. Digests identical. Only the tip was gated, not each commit.

**Size:** `promptpotter/` 0; tests +4/-16 (`test_lines` 16912 -> 16900, `test_facts` 231 -> 231); whole diff +145/-524. No fact added.

**Preview** (`new promptpotter-self/<member> --preview`): debug **$0.250**, screen **$2.50**, confirm **$5.00**, each "at most".
- The preview prints the member's `budget.usd`, never a forecast from its geometry.
- It ran in the repo's offline world on stand-in rows: this session reaches neither Hugging Face, OpenRouter nor a TermNorm. The real banks were never opened; their READMEs give 1,083 rows or more, and a seat needs 630.
- Rough worst case at the pilots' $7.30 / 135 inner runs, scaled by rows: about $0.13, $2.5, $4.4. `screen` sits at its cap, so a round where no arm is cut may stop on it.

**Decided in-run**
- Outer rounds, which the brief leaves open: `screen` 2, `confirm` 1. The family's four would overrun $5 on 24 seats. Raise `budget` in the member to change it.
- Order of families: listing seats in order does nothing, since run init ranks them by a hash. `strata: dataset` (family) and `pobb.row_choice: random` (`screen`, `confirm`) do it: 0 of 200 shuffled draws read a family twice early.
- `origin_panel_cells: 0` and `row_choice` are stated per member, not once in the family. In the family they moved what the offline L4 legs check or report.
- `confirm` holds nothing out, as briefed: its crown gets no outer held-out reading.
- `debug` runs 2 cells a round, under `l4.md`'s floor of 6: it is a machinery check only.

**Open: `smoke` is not deleted.** `scripts/offline_run.py` and `tests/edges/factories.py` run it by name; replacing it changes a frozen scenario. `debug` replaces it for paid use. `pin` stays for the same reason.

**Holdout hunks:** none. `scripts/smoke_wheel.py` names `debug` where it named `run`.

**Not touched:** `roadmap.md:338` and `benchmarks.md` still name old members, as records of past runs.

## Rows closed
None.

## Rows to file
- **Research datasets no member seats.** After dp1 no `promptpotter-self` member names `wanli-8b`, `sharc-8b`, `spartqa-8b`, `trec-fine-8b`, `bbh-word-sorting-8b`, `bbh-multistep-arithmetic-8b`, `hotpotqa-distractor` or `legalbench-fods`. Decide which stay as definitions. `bigbench-multistep-arithmetic-two` holds the generator `d22x4` names. Root R33.

## Symptoms
- `application/commands/launching.py::start_preview`: the preview of an L4 start answers its cap at any geometry ($100000 when the cap is lifted), so it cannot price a panel. Suspected root: `head_to_head_price.py::start_cost`.
