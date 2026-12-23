# op1: an L4 cell shows the optimizer's run

**Done, four links, `arc/op1` = `a5964f59`.** Base `470f3ca17`, now on `release/next`. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

| link | commit | `promptpotter/` | tests | `test_lines` · `test_facts` |
|---|---|---|---|---|
| 1 transcript, `_ran_where` | `d30da7f` | +174 −61 | 0 | 16,641 · 225, unmoved |
| 2 `task.md` | `d521f5c` | 0 | 0 | same |
| 3 member `mixed`, l4.md § Invariants | `6634b0a` | 0 | 0 | same |
| 4 l4.md § Depth, dispatch-hub, ledger R36 | `a5964f5` | 0 | 0 | same |

**LEAN:** not met, +113 lines, all link 1: an arm's loci against its own parent, the rebase line, the account. `BASELINE` `package_lines` 107,727 → 107,840, reason in the commit body.
**Facts added, tests deleted, wipes:** none. No holdout file touched.

**Gate** (`--py --web --against 470f3ca17`, at the tip): 31 of 32 green. `equals-main` is red as briefed: seven L4 legs move, every other leg is UNMOVED.
In each, the moved requests are as many as those carrying the outer's task text (4, 4, 4, 4, 8, 8, 2), so no inner request moved. No decision moved.
What follows: dashboard, readout, served and round files, one being potter's `context_object` check on the scripted reply, which reads the new task text.
**Digests:** estimator and all five treatments equal the base's. `behaviour_keys.json` and `estimator_corpus.json` unchanged.

**Re-test:** `CLAIM_CAP|_steer` in `transcript.py`: present → 0. A rebased seat's fork and discarded round: absent → printed (below).
**`mixed` split:** `overrun_split` passes all three datasets at their declared row counts (hotpotqa: 600 draws, 650-row split), so no fallback to `trec-coarse-8b`. Computed offline; the banks were not fetched and `mixed` has never been run.

**Decided in-run**
- The root is filed R36: the ln11 brief already names an R35.
- `mixed` has four search seats and `elimination_n_min: 4`, as the two screens do. l4.md § Invariants asks for ≥ 6 cells a round and more than `elimination_n_min`; the brief fixed the seats, so I left both.
- The run's account counts every spent round, discarded ones included, and says how many were discarded.
- `CLAIM_CAP`, `_steer` and `_elected` are gone; `MECHANISM_CAP` 160 → 100.

**Shared defs touched:** none outside `inner/transcript.py` and `spawn.py::_ran_where`, plus the one `BASELINE` row.

## Rows closed
R36, filed and closed here.

## Rows to file
- **The critique's fix axis is parsed twice** (`application/inner/transcript.py::_critique_line`, potter's `dispatch/injections/layer_state.py::format_l1_critique_for_prompt`): the axis is the text before the first colon of `priority_fix`. Root: the critique files its axis as a field. Moves potter's key. **Re-test:** `git grep -n "priority_fix" -- promptpotter` shows no reader splitting on a colon.

## Symptoms
- `transcript.py::_critique_line` prints "1 clusters". Wording only.

## One seat whose inner run rebased twice (offline, scratch driver; the outer is scripted)

Before:
```
inner run justlogic.d234-held__6bad1aa0d4b4: stopped nothing_kept; its held-out rows from 0.000 to 0.000; 3 rounds closed past its origin
R1 θ withheld: θ is plain fitness here; elected nothing; calls l1_critique, l1_generate
  critique's priority: llm_only.instruction: track every negation explicitly (critique df433655.0)
  C1.1 measured fitness 50% lift +25.0 pts [-13.7, +63.7] spans (gained 2, lost 0) — Rewrite the instruction (generation 0, variant 0).
  C1.2 measured fitness 75% lift +50.0 pts [+5.3, +94.7] spans (gained 4, lost 0) — Rewrite the instruction (generation 0, variant 1).
  C1.3 measured fitness 38% lift +12.5 pts [-17.1, +42.1] spans (gained 1, lost 0) — Rewrite the instruction (generation 0, variant 2).
R2 θ withheld: θ is plain fitness here; elected nothing; calls l1_critique, l1_generate
  critique's priority: llm_only.instruction: track every negation explicitly (critique 1e18df5a.2)
  cluster negation tracking 1e18df5a.2.0 (2 rows): critique 1e18df5a.2: the chain breaks at a negation; said and truth differ
  C2.4 measured fitness 25% lift -37.5 pts [-80.8, +5.8] spans (gained 0, lost 3) — Rewrite the instruction (generation 1, variant 0).
  C2.5 measured fitness 62% lift +0.0 pts [-44.7, +44.7] spans (gained 1, lost 1) — Rewrite the instruction (generation 1, variant 1).
  C2.6 measured fitness 38% lift -25.0 pts [-99.1, +49.1] spans (gained 2, lost 4) — Rewrite the instruction (generation 1, variant 2).
R3 θ withheld: θ is plain fitness here; elected nothing; calls l1_critique, l3_plan, l1_generate
  critique's priority: llm_only.instruction: track every negation explicitly (critique 1e18df5a.3)
  cluster negation tracking 1e18df5a.3.0 (2 rows): critique 1e18df5a.3: the chain breaks at a negation; said and truth differ
  C3.1 measured fitness 50% lift +12.5 pts [-17.1, +42.1] spans (gained 1, lost 0) — Rewrite the instruction (generation 2, variant 0).
  C3.2 measured fitness 25% lift -12.5 pts [-66.1, +41.1] spans (gained 1, lost 2) — Rewrite the instruction (generation 2, variant 1).
  C3.3 measured fitness 12% lift -25.0 pts [-63.7, +13.7] spans (gained 0, lost 2) — Rewrite the instruction (generation 2, variant 2).
```
After:
```
inner run justlogic.d234-held__6bad1aa0d4b4: stopped nothing_kept; its held-out rows from 0.000 to 0.000
R1 θ withheld: θ is plain fitness here; moved to C1.2, uncrowned; stall 1; calls l1_critique, l1_generate
  critique: its fix names llm_only.instruction; 0 clusters
  C1.1 llm_only.instruction +142 chars; read whole; fitness 50% lift +25.0 pts [-13.7, +63.7] spans (gained 2, lost 0); of its task model: "Rewrite the instruction (generation 0, variant 0)."
  C1.2 llm_only.instruction +163 chars; read whole; fitness 75% lift +50.0 pts [+5.3, +94.7] spans (gained 4, lost 0); of its task model: "Rewrite the instruction (generation 0, variant 1)."
  C1.3 llm_only.instruction +153 chars; read whole; fitness 38% lift +12.5 pts [-17.1, +42.1] spans (gained 1, lost 0); of its task model: "Rewrite the instruction (generation 0, variant 2)."
REBASED: the line stands on C1.2 from R2 on; discarded no round
R2 θ withheld: θ is plain fitness so far; moved to C2.1, uncrowned; stall 2; calls l1_critique, l1_generate
  critique: its fix names llm_only.instruction; 1 clusters
  C2.1 llm_only.instruction -21 chars; read whole; fitness 100% lift +37.5 pts [-5.8, +80.8] spans (gained 3, lost 0); of its task model: "Rewrite the instruction (generation 0, variant 0)."
  C2.2 changed nothing; refused (no_op_variant); of its task model: "Rewrite the instruction (generation 0, variant 1)."
  C2.3 llm_only.instruction -10 chars; read whole; fitness 50% lift -12.5 pts [-82.3, +57.3] spans (gained 2, lost 3); of its task model: "Rewrite the instruction (generation 0, variant 2)."
REBASED: the line stands on C1.2 from R2 on; discarded R2
R2 θ withheld: θ is plain fitness here; moved to C2.5, uncrowned; stall 2; calls l1_critique, l1_generate
  critique: its fix names llm_only.instruction; 1 clusters
  C2.4 llm_only.instruction -8 chars; read whole; fitness 25% lift -37.5 pts [-80.8, +5.8] spans (gained 0, lost 3); of its task model: "Rewrite the instruction (generation 1, variant 0)."
  C2.5 llm_only.instruction +6 chars; read whole; fitness 62% lift +0.0 pts [-44.7, +44.7] spans (gained 1, lost 1); of its task model: "Rewrite the instruction (generation 1, variant 1)."
  C2.6 llm_only.instruction -7 chars; read whole; fitness 38% lift -25.0 pts [-99.1, +49.1] spans (gained 2, lost 4); of its task model: "Rewrite the instruction (generation 1, variant 2)."
R3 θ withheld: θ is plain fitness here; moved to C3.1, uncrowned; stall 3; calls l1_critique, l3_plan, l1_generate
  critique: its fix names llm_only.instruction; 1 clusters
  C3.1 llm_only.instruction -16 chars; read whole; fitness 50% lift +12.5 pts [-17.1, +42.1] spans (gained 1, lost 0); of its task model: "Rewrite the instruction (generation 2, variant 0)."
  C3.2 llm_only.instruction -17 chars; read whole; fitness 25% lift -12.5 pts [-66.1, +41.1] spans (gained 1, lost 2); of its task model: "Rewrite the instruction (generation 2, variant 1)."
  C3.3 llm_only.instruction -14 chars; read whole; fitness 12% lift -25.0 pts [-63.7, +13.7] spans (gained 0, lost 2); of its task model: "Rewrite the instruction (generation 2, variant 2)."
THE OPTIMIZER'S RUN: 4 rounds spent (1 discarded by a rebase), 0 crowned; 12 proposals, 11 read whole, 1 refused (no_op_variant); 11 of 11 edits in llm_only.instruction, 4 of 11 text edits longer than what they replaced (-21 to +163 chars)
```
