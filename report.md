# e2 report: STOPPED at link 1 (a request moves)

**Base** `928d7871d` (`origin/release/next` at claim); `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100.
**Pushed:** `wip/e2` @ `0dc849bbe` (link 1 built, unproven). No `arc/e2`: there is no green prefix.

## Why it stopped
Link 1's proof, `gate.py --only equals-main --against 928d7871d`, read by rule 3:
- **`potter/crossed-l2`: MOVED requests (1 of 11), `L2ContextOutput_1.json` @8643.** The RECOMBINATION POOL
  (`dispatch/injections/catalogues.py::_pool_items`, ordered by `Lineage.lift_levels`, "highest level first") lists
  `d258b97e` first where base lists `3eb40069`; both read `level +0.500`. The tie is broken by the levels' last bit, and
  that bit moves because decision 4 recentres `statistics.py::paired_mean_t` on the difference of means (the served
  `estimate.value` every level sums). No trace moved on any leg.
- Decision 4 accepts a served lift's last bit and a *crown* near-tie; rule 3 says "No request moves on any leg, at any
  link", and a tie's break is a choice. Neither exception covers the pool's order, so this is a stop. A second build
  cannot avoid it inside the file set: the order is read by `catalogues.py` / `facade.py`, not E2's, and keeping base's
  centre breaks decision 4.
- **Lead's call:** accept "an order read off summed lifts that moves by a lift's last bit" as decision 4's print (and
  the potter behaviour key with it), or move the recentring out of link 1.

## Prints
- Guards at base: NOT LANDED 1; `outscored_p` 3; `PartText` 1; `PartReading` 1; `Parts` 1; race 1; `DisplayMetric`
  nothing; statistic rows nothing; tail `179664342033453f -> c23a15ce771c9bbd` (e1) = `landing_key.json` key. All true.
- Digests base → tip: estimator `0eaf045f5b3b9f0f` unchanged; capo `d43ea258…→d12e65f3…`, capo-pobb
  `9e17a845…→601709c3…`, gepa `5d35a45e…→45089e58…`, potter `dc4eec04…→7fb07875…` (all by `race.py`'s source:
  `field_p_best` moved out); levi unchanged.
- Behaviour keys: capo, capo-pobb, gepa, potter re-keyed (the same file); potter's is NOT accepted (its request moved).
- equals-main otherwise: every leg UNMOVED but `capo/unhealed` derived `readout.log`/`served.json`
  "+1.2 → +1.3 pts per candidate" (a served lift's last bit across a rounding edge: decision 4, accepted).
- Probes: `def field_p_best` 1 → 0; `holm_adjusted|discordance_e_value` in `crowning_bar.py` 3 → 0.
- Throwaway (scratch, uncommitted): 1200 random count families at admissions 0.75/0.85/0.95, `CrowningBar.clears` vs
  the base body, **0 unequal**; every row over fields of 0, 1, 3 members and a member with no shared cell (absent);
  `turned`, `counted`; field text through `read` refused; `over=rival` on a field row and `over=rivals` on a pair row
  refused at compile; a confidence row with no admission absent; a zero-spread pair's point inside its band.
- Census 1–5: not run (the stop came first).

## Link 1 as built (`wip/e2`)
`promptpotter/` +348 / −71; tests +9 / −6. `gate.py --changed`: mypy and ruff clean after fixes; red on
`surface-ledger` (`package_lines` 114002 → 114273, `p_reads` 282 → 283, `test_lines` 17618 → 17621; BASELINE not
edited) and `doc-claims` (`docs/specs/roadmap.md` cites `race.py::field_p_best`; roadmap is never edited by a chain:
the lander's hunk).
- `RowSelection.scope` (`rows|pair|field`) replaces `written`; `adopted`, `rivals`, `racing`, `entrants` join.
- `wins`, `losses` (`PAIR_ROWS`); `sign_test`, `e_process`, `p_best` in **`FIELD_SCOPE_ROWS`**: `FIELD_ROWS` is
  `matchers.py::_FIELD_ROWS`' word (answer-field matchers in the same registry line), so another name was chosen.
- `statistics.py::{mean_difference, sign_test_clears, e_process_clears}`; `rasch.py::p_best_shares`.
- **Decided in-run:** `read_field` sits on `CompiledExpression` beside e1's landed `read` (e1 landed `read` there, not
  on `Evaluator`); `Parts.read_field` in `node_context.py`. `p_best` fits the members alone: the race's `entrants`
  holds the adopted as a prior, so a leader may be the parent as at base.

## Rows closed
None.

## Rows to file
None beyond the brief's (unbuilt).

## Symptoms
- `catalogues.py::_pool_items` / `Lineage.lift_levels`: an order over summed float lifts breaks ties by the last bit;
  root: a level tie is a tie (round, or break on a named key).
