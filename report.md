# bc1: an L4 seat may grade on 400 unseen rows

**Done, one link.** Base `81e7d346c`; `origin/main` last moved Fri Dec 18 12:00:05 2026 +0100. No file of this chain had moved on `release/next` when this was written.

| commit | `promptpotter/` | tests | `test_lines` | `test_facts` | `package_lines` |
|---|---|---|---|---|---|
| `41e5c8770` | +51 / -52 | 0 / 0 | 16912 → 16912 | 231 → 231 | 110908 → 110907 |

- **The rule:** `MAX_SEAT_BENCH_ROWS = 400` stands beside `MAX_PASS_ROWS`. `session.py::Launch.max_pass_rows(kind)` answers 400 for a seat's BENCH pass and 150 for everything else. The seat is laid on the session at its one door (`inner/spawn.py::_laid_seat`); no caller passes a flag.
- **Readers:** the refusal before a cell is sent (`preflight.py::refuse_pass_too_large`) and the assert at the walk (`scoring/turns.py`) both ask it.
- **Pricing:** no edit needed; preview and ceiling already count the bench rows drawn. `tasks.py::overrun_split` is untouched and still checked.
- **LEAN:** the added lines were paid for by a redundant empty-bank check in `spawn.py` and two folded helpers in `preflight.py`.
- **Facts added:** none.

**Probes** (offline world, throwaway file, not committed)

| ask | result |
|---|---|
| plain campaign, bench 150 / 151 / 400 / 401 | loads / refused / refused / refused |
| L4 member, seat bench 150 / 400 / 401 | loads and prices / loads and prices / refused |
| offline inner runs, bench 400 | graded 400 cells; verify kept its 4 |

The seat's archive key moves with its bench size, so a 150-row seat is never reused for a 400-row one. The preview's figure was the member's dollar cap ($0.05), so the probe does not show the price rising with rows.

**Gate:** `--py --web --against 81e7d346c`: 32 checks green in 770 s; `equals-main` UNMOVED on every leg.
**Digests:** estimator and the five treatments (capo, capo-pobb, gepa, levi, potter) are identical at base and tip. Decisions and requests: unmoved for each.
**Wipes:** none; no generated file moved.

**Decided in-run:** the static 150 bounds in `campaign_config.py`, `command_payloads.py` and `potter/knobs.py`, and the verify clamp in `bench/held_out.py`, stay on the constant. None bounds a bench pass, and routing them through the function deletes no spelling.

## Rows closed
None. R33 stays open on its other rows.

## Rows to file
None.

## Symptoms
- `promptpotter/assets/datasets/justlogic/d234-held/README.md:10` and `dataset.yaml:7` call 150 rows the ceiling "for any pass". True for that dataset in a plain campaign, no longer for a seat over it. Left as is; suspected root: a dataset restating § 0010 instead of linking it.
