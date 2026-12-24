# jm1: a job has one end, a stop always lands, a raised limit reaches its cycle

Base `76013c8`, tip `arc/jm1` = `df225fc`. Six findings, six commits, two for the generated files and the line ceiling.

| finding | commit | red | green |
|---|---|---|---|
| 1 refused steered/rewound fork | `4cf9bec` | `CancelledError`, told as a pause, while the job's END line held `model_below_reasoning_floor` | that refusal, no fork left; a cancel in the backend wait is still `command_cancelled`. Not run through the terminal verb |
| 2 stop while the campaign is written | `273cc5c` | press refused `campaign not found`, the run walked to its rounds budget | press taken, run ends `paused`. The gate holds the whole write, 21-24 ms (was 6-10); binding the resolution now runs before it |
| 3 raised ceiling | `9935372` | $7 cycle with $6.90 spent, beside one at $13, raised to $23: 7.16 / 15.84. Down to $5 and back to $13: 9.95 / 3.05 | 12.38 / 10.62; 7 / 6 exactly. 20,000 random cases hold |
| 4 stopped cycle beside a live one | `18fe9e4` | refusal says raise the ceiling, whose raise goes to the live one | names the start that is admitted: `resume --max-usd` |
| 5 held-out seat fails as it opens | `5c3539c` | set-aside unknown, every later send refused, on the resume too | set-aside 0, run and resume close their round. Disk full at the workspace, the mint and the spawn line alike; a seat whose inner run had sent stays unknown |
| 6 "It costs at most" | `e3d5084` | capo + capo-pobb, 20 rounds: $41.17 | $16.48; potter + capo $28.71 (potter may fork each round); 1 round unchanged, $11.47 |

**How 5 decides:** a seat sent nothing where the account's book files nothing under the campaign its door laid. That covers the brief's unminted seat and one minted but not yet run. A claim written before 3 has no `part` and reads as its bound.

**Defs touched outside Yours:** `bench/fork.py::cut_run_fork` · `wallet_store.py::ChargeBook.file_claim` · `records/money.py::Hold` (`part`, `restated`, its validator) · `money_admit.py::_share`, `_divided`, `forked` · `command_payloads.py::ChangeRunLimitsPayload` (docstring) · `held_out.py::verify_due` (new), `verify_on_saturation` · `head_to_head_price.py::_Passes.of` · `sample_measurement.py::measure_sample`, `_send_cell`, `_failed_row`, `CellLine.unsent` (new) · `campaign_store.py::filed_nothing` (new) · `inner/spawn.py::_resolve_inner_cell`.

**Lines:** `promptpotter/` +61 net, over the aim of zero: 3 is +38, 5 +15, 6 +9, 4 +4, 2 +1, 1 -6. `BASELINE["package_lines"]` 112112 -> 112173. `test_lines` 16841 and `test_facts` 230 unmoved; no test added.

**Generated:** `landing_key.json`, `data-root`, `openapi`, `types.generated.ts`, `served_contract.py`. CHANGELOG: two lines (3, 6).

**Gate `--changed`:** commits 1 and 2 green, 31 checks each. Commits 3, 4 and 5 (`9935372`, `18fe9e4`, `e3d5084`) are each red alone on `surface-ledger` (the line ceiling), and `18fe9e4` on `ts-types` too: I had not regenerated the served types. `5d6f7d8` and `df225fc` close both. `5c3539c` was gated only as part of the tip.
**Tip, `--py --web --against 76013c8`:** 32 checks green in 912.9 s; `equals-main` finds no leg moved: no decision and no request. No holdout file touched.
**Digests:** estimator and all five treatment digests equal the base's.

## Rows to file

- **The closing pass is set aside at zero for a held-out row that never went out.** `bench/line.py::_to_send_again` prices each row at what it recorded, so a row with no send (a refused connection, and since `5c3539c` a seat that failed as it opened) counts $0, while the end's pass sends it for real. The set-aside is then short by that row; the campaign ceiling still holds. **Re-test:** one held-out seat, its mint failing once: `reserve_usd` reads 0.0 where the sent seat's price is owed.
