# cb1 · what a cell cost is what its sends booked

Base `572ef9c7`, tip `arc/cb1` = `3dc5ba55`. All four rows closed, plus one more that the first commit dissolved. Ledger R16: 11 rows to 6.

| Commit | Row | Re-test, base -> tip | `promptpotter/` |
|---|---|---|---|
| `04962608` | A billed 5xx resend | row $0.002, book $0.012 -> both $0.012; same for a stall inside the process; a billed 503 then a refusal: none -> $0.03 | +100/-101 |
| `04962608` | The stalled dbllmbench cell (fx1) | a cell cut by its clock states no cost | (same) |
| `bf087c70` | A 422's estimate | two-node 422 at the first: cost unknown, book $0.01 -> $0.01; a 422 that names no node stays unknown | +13/-12 |
| `13a89573` | The closing pass at zero | a held-out row that never sent: $0 -> unknown, as one never measured | +5/-5 |
| `3dc5ba55` | A relaunch reserves too little | $1 coupon, $0.30 drawn, relaunched at $0.90: reserves $0.70, can send $0.40 -> $1.00 and $0.70 | +18/-20 |

**Net:** `promptpotter/` +129/-131, tests +13/-13. `package_lines` 112723 -> 112721; `test_lines` 16911 and `test_facts` 231 level. No fact added: each re-test is a scratch script, red at base and green at tip.
**Proof:** `gate.py --changed` green per commit (its six optimizer and controlled legs left to the tip). Tip, `--py --web --against 572ef9c7...`: 32 checks green, 24 unchanged since green. All 118 leg comparisons UNMOVED; all six digests equal base. So no offline leg exercises these four cases: the scratch scripts are their only proof.

**To know before landing**
- Commit 3 differs from the row's old re-test, which asked for the sent seat's price. The set-aside is now unknown, so under a dollar ceiling the next send can be refused `NO_RATE`, as a seat of unknown count already is.
- Commit 4 holds that much more of the coupon against sibling launches, as a raise already did.
- Outside the file list: `llm/send_failure.py` and `shared/errors.py` lose the `paid` field nothing reads now; four `tests/edges/` files are re-pointed (`dspy_child`, `spend_world`, `test_connector_cells`, `test_send_bound`).
- For hd1: `domain/spend.py::StepUsage.__add__` is the shared sum; `connectors/harbor.py:892` `_sum_spend` can use it.
- No CHANGELOG line written, no paid call, no stored row changed.

**Rows closed:** the four above and the stalled dbllmbench cell. **Rows to file:** none.
**Symptoms:** `paper/bbeh-comparison/bbeh_potter_runner.py:28,157,181` imports `cell_billing`, now gone; its calls already did not match at base. Suspected root: no check imports `paper/`.
