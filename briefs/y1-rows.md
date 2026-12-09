# y1-rows: potter reads one row order, tells its generator what was tried, and L4's inner campaign is pinned for a readable seat

**BASE:** `7849a0063` = release/next. `common.md` binds you; where it differs, this brief wins.
**SPEC differs from `common.md`:** your spec is this brief, not a ledger section. Run data may be wiped, never
migrated (operator, 2026-12-09): a filed shape that moves ships no step; name the wipe in the commit body.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why (measured 2026-12-09 on the two banked L4 runs, 18 inner lineages, 71 elections)

- Under the L4 pin (`per_round_resubset: false`, a 40-row draw) candidates were read on 41–61 rows: in one run 490
  of 1,084 round-1 reads were pool rows outside the cells the election pairs on. The race and the vote read
  different rows.
- `rasch.py::build_round_order` changes neither the draw nor any survivor's election cells (18 of 18 lineages); it
  only reorders what cut arms read. It is a second row order beside `most_informative`.
- The inner crown `paired_point` crowned 14 times; 13 have Holm p ≥ 0.18, and the 11 first crowns read −3.5 ± 2.2
  points held out (20 rows each). `sign_test` at admission 0.85 keeps 1 of the 14 and keeps the one banked real
  winner (+28.0 ± 5.7 on 100 held-out rows). A 20-row bench cannot resolve an inner crown: one row is 5 points.
- ALREADY TRIED prints 90-character diff stubs, never the mechanism, and drops refused arms; the citation refusal
  names five panel names and not the line the quote missed.

## Links, in this order (one commit each)

### 1. An L4 leg at the inner geometry
The only offline L4 leg (`scripts/offline_run.py::run_l4`, `L4_DATASET = "promptpotter-self/e2e"`) runs a 2-row,
1-variant inner, so nothing below is proven at the pin. Add a research dataset definition beside `e2e/` (do not
widen `e2e`: the paid browser walk is sized for it) whose inner lays
`inner_nodes.potter.adaptive_queue.{sp_budget_round, per_round_resubset: false}` with at least 3 variants and
enough rows for a race, and a leg that runs it. Take ONE `WORLD` bump for the whole chain if an answer edge
changes, here. **Probe:** `offline_run.py --straight` on that leg prints an inner campaign count above 0.

### 2. Row order is one mechanism
Delete: `optimizer_contract.py::RoundSamples.pool`, `.read_on`, `DrawSize.pool` (`.walked` becomes the order);
`descriptors.py::round_samples`'s `pool` argument; `rasch.py::theta_cells`; the `theta_cells` gate in
`race.py::PoBBCheck.check` (it reads every answered cell); the lead in `potter/members.py::AdaptiveQueue.draw`
(the pick is shuffle plus `covered_prefix`); `rasch.py::build_round_order` whole, with its tests, its spellings in
`pipeline.yaml`, `domain/campaign_config.py`, `domain/cell_rows.py`, `offline_run.py` and the two method docs.
`row_choice: informative` (`most_informative`) is the one order, over the draw only.
Make `rasch.py::theta_on_ruler` total: it indexes `ruler.delta[key]` for every fitted key and raises `KeyError`
once off-ruler cells are in the fit; restrict the shift to keys the ruler carries, and with no ruler key return
the fit's own scale (today's cold branch).
`capo` and `gepa` override `Selector.parent_cells` / `parent_read`: the protocol methods stay.
`potter/couplings.py::informative_rows_without_overlap` loses its premise: read it and delete or restate it.
**Probe:** `git grep -cE "theta_cells|build_round_order|read_on\(" -- promptpotter` reads 0;
`git grep -c "pool" -- promptpotter/application/optimizers/descriptors.py` reads 0; a new offline check beside
`held_to_its_records`: no candidate cell lies outside its round's draw, on every potter leg and on link 1's leg.

### 3. The generator is told what was tried
In `dispatch/injections/panels.py`: `_r_mutation_memory` states each tried arm's mechanism (the individual's
`changes_description`, which is L1's `mechanism`) in place of the diff stub, and lists refused arms with the
refusal's reason (`_edits` filters to `Cut | Measured`; a refused arm is `Concluded`). One window
(`MEMORY_ROUND_CAP`), refused arms inside it.
In `dispatch/validators.py::l1_evidence_grounding`: a `citation_not_in_panel` failure names the nearest panel line
and the word that differs; a header quoted with `row` set that misses the row's own text is searched in the
rendered panel. `ValidationFailure` keeps its shape. Do NOT add a wire enum for the mechanism axis (it comes with
the declared wire, later).
**Probe:** an offline potter leg's round-3 `l1_generate` request holds a refused arm's line under ALREADY TRIED
and a mechanism sentence per tried arm; the refusal's `allowed` holds one line.

### 4. An attempt files its reasoning length
`domain/round_audit.py::RepairAttempt` gains `reasoning_chars: int | None` (`None` = not observed), filled at its
one constructor (`infrastructure/llm/openai_compat.py::_retried`); `_failure_diagnostics` already computes it.
The landing key moves: no step (run data is wiped), say so. Delete the ledger row "A repair attempt files no
trace of where its tokens went" if its re-test passes.

### 5. The inner campaign's pin
In `research/datasets/promptpotter-self/family.yaml`: `panel.inner_campaign.dataset_split.bench: 100` (set
`tolerance` to the same share it was); a new `panel.inner_nodes.potter.paired_election: {config: {crown:
sign_test}}` (admission stays 0.85, `next_parent` stays `not_lost`; the crown can only sit under `inner_nodes`,
`inner/tasks.py::InnerTasks._nodes_ride_their_optimizer` refuses the other place); `adaptive_queue` unchanged.
Rewrite the comments that describe crowning seats and "refills from row 41". Delete the now-redundant
`dataset_split: {bench: 100}` in `multistep-bench100/dataset.yaml` and `multistep-wide/dataset.yaml` (and the
member itself if nothing else distinguishes it).

## Owns
`promptpotter/application/optimizers/potter/`, `optimizers/descriptors.py`, `optimizers/race.py` (`PoBBCheck`
only), `optimizer_contract.py` (`RoundSamples`, `DrawSize`, `Selector`), `intelligence/rasch.py`,
`dispatch/injections/panels.py`, `dispatch/validators.py`, `domain/round_audit.py`,
`infrastructure/llm/openai_compat.py::_retried`, `research/datasets/promptpotter-self/`, the offline scripts'
L4 leg and checks, their tests, `docs/methods/candidate-elimination.md`, `docs/methods/verdict-resolution.md`.
Never touch `application/inner/spawn.py`, `infrastructure/store/`, `application/jobs/`, `maintenance/steps.py`.

## Proof
- Each link's probe. `gate.py --changed` per link; the full gate once at the tip.
- `offline_run.py --against` BASE's home: potter MOVES (walks and requests), capo, gepa, capo-pobb and levi move by
  un-run AST through `race.py` and `descriptors.py`; name each move and nothing else moves. Regenerate
  `assets/behaviour_keys.json` and the estimator corpus once, at the tip, by their scripts.
- Print, for the L4 leg, each seat's `source_pin.instrument` at the tip (the orchestrator compares later landings
  against it).

**Push:** `arc/y1-rows`. **Report** (`out/y1-rows-report`, at most 300 words): links as +/−; each probe before and
after; every fingerprint and digest move; the seat instrument print; gate; Rows to file; Symptoms.
