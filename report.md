# ln27: eight chains joined, `arc/ln27` at 572ef9c7 on base 276af8ce

**Gate** `--py --web --against 276af8cebe3b9085ba8b02f44db3146748dc2a4d`: 32 checks, 31 green, `equals-main` red by the moves below. The full run was on 39c8f0ca; the tip adds one CHANGELOG line and was gated again (27 checks reused as unchanged since green). No paid call.

**Joined**, by cherry-pick in the brief's order: r35 (7 commits), lc1 (4), io1 (4), cg1 (1), fx1 (4), fx2 (2), fx3 (4), fx4 (4), fx5 (4). Nine commits are mine. **Left:** no code. fx3's changelog line on `new --set` is dropped: v0.9.2 already took bare text.

## Moved legs (118 compared)
| What moved | Where | Chain |
|---|---|---|
| Decisions | the 11 L4 legs: `nested/potter/l4`, `potter/l4-*` (authored, forked-in-walk, forked-resumed, levers-reversed, mixed, pin, renamed-rows, replayed, seat-refused, seat-unreached) | lc1's first commit: their origin is potter's prompt |
| Requests, and the prompt text, hashes and citations in the served files | potter's legs, `controlled*`, `potter/arms-unread` | lc1's first commit |
| `readout.log`: "evaluated: 0 candidates" is gone from an origin-only round | nearly every leg | mine (close 1) |
| `readout.log`: the bench line of an origin alone, or of a selected origin; three pass-stop lines | nearly every leg | fx4 |
| `readout.log`: the `next:` and `cli:` lines of a budget stop | ten capped legs | fx5 |

r35, io1, fx1, fx2 and fx3 move nothing. The tree before fx3 to fx5 against the tip moves `readout.log` alone, in 116 legs: those three move no decision or request.

**Keys**, base to tip: `treatment:potter` d8263a12460ffb26 to 78f6539aba225928; `estimator` 62b2e7a861cce7bc to 2309a121f68d2d37; potter's behaviour key 4fa2fb8831371d76 to 648390b6c020f513. The other optimizers' behaviour keys stand. Landing key ec10791cf9cfc7ab to 5056638f62497ff8 (r35: edit-campaign and the command log; fx4: draft edit, resolve-origin, draft).

## Hunks to look at
- `campaign_store.py::roots`: r35's `campaign_name` and fx4's removal of the deleted-campaign filter, both kept.
- `CHANGELOG.md`: cg1's form; the facts of fx2, fx3 and fx5 folded in by subject.
- `complexity_ledger.py`: `package_lines` 112723 (base 112773), `test_lines` 16911, `test_facts` 231. The rises are fx1's DSPy fact and fx5's law on dividing a ceiling.
- Holdout files, changed by the chains alone: `offline_run.py` (r35: names; fx4: `spread_reads_the_selection` deleted, 41 lines), `served_leg.py` (r35: `campaign_name` twice). `test_paired_reading.py` is r35's too.

## Across the chains
1. No second filter for a deleted campaign; three checks of one named campaign remain (`spawn.py`, `admission.py`, `read_params.py`).
2. A start's price and a cell's hold read the same capped bound; fx5's division reads claims, no price.
3. No "parent" for the last crowned candidate in the evidence, the verdicts or the launch texts. Potter's keyed texts still say it: filed under R27.
4. A fork cut reads io1's claim and usage both or neither. By reading the code, not by a test.
5. Dead: `money_on`'s `until` only; removed.

**Closed:** the five items of the brief. R08 is done, and R15 lost its `StopOutcome.SUCCESS` row.

## Net lines
| | package | webapp | tests | scripts | docs | research | generated | other | all |
|---|---|---|---|---|---|---|---|---|---|
| base | -55 | +14 | +127 | -41 | +35 | +3963 | -38 | -128 | +3877 |
| `origin/main` | +1960 | +270 | -9597 | +1339 | -54 | +5688 | -9557 | +600 | -9351 |

"other" holds the CHANGELOG.

## Rows filed
- R16: a dbllmbench cell sent again after a stall files its last send's bill alone (fx1); an outer cell whose inner sends went unread files 0 unread sends (fx5).
- R27: keyed texts say "parent" for the candidate last crowned (fx1).
- R29: no leg lays a `max_price` (lc1), so lc1's cap on a hold has no offline leg behind it.
- R30: the small tasks' generator is tied to no check (lc1).

## Not filed, to know
- fx3: `--draft` with a `--config` that states nodes and no optimizer, beside a `--set` naming a non-default one, loses the file's nodes (`launch.py::_checkin`).
- fx4: `is_proposal` counts the origin, so the Candidates figure holds C0.
- Three subjects are over 72 characters (ba2989ff, 7e20e276, 7b721555); already pushed, so left.
- The release sets the changelog's version, date and commit count.
