# wb1-electionb: the election chain, continued, with θ's overlap decided and the seats at 600+ rows

**BASE:** `a15038b00` (release/next: G2's leg store, T1's test tiers and the two 600+ row seat definitions landed).
**Continue from `wip/wb1-election`** (`f2895191e`, links 1–2 and link 3 unproven, plus the race fix): read
`briefs/wb1-election.md` (it binds, except where this brief decides), then its report (`out/wb1-election-report`),
then rebase the wip links onto BASE. `common.md` binds you; where it differs, this brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

## Decided since the stop

1. **θ's overlap comes from the round's own readers, at no new spend.** `bench/difficulty.py::judging_ruler`
   reads the tenant ruler at the version its round OPENED on, less the judged line, and `frontier` keeps only cells
   whose row has a δ there: an unseen draw's rows never do, so every round reads `flat_ruler` and `rebased` finds no θ.
   The judging ruler is fit at the round's CLOSE, its reach taking the round's own draw cells, still less the judged
   line: a fresh row's δ comes from the round's other readers (each draw is read by the adopted and every arm).
   No cell is bought. Re-state the rule where it is owned (`candidate-elimination.md` § The θ rule, and `l4.md` if
   it states the inner rule) in the same commit. Probe: the `rebased` leg is green and its forks rank by θ.
2. **Link 3 is re-specified for the 600+ row seats** (operator 2026-12-09: about 4× the rows a cell reads).
   `family.yaml` `inner_campaign`: `sp_budget_origin: 120`, `adaptive_queue.sp_budget_round: 120`, bench 100:
   origin and four rounds read disjoint draws of 600 search rows. Two new members:
   - `promptpotter-self/multistep-gen/` on `bigbench-multistep-arithmetic-two/8b` (1,200 rows);
   - `promptpotter-self/trec/` on `trec-coarse-8b` (1,083 rows);
   each twelve search seats and one held out, `elimination_n_min: 12` and the outer
   `adaptive_queue.sp_budget_round: 12` (as `multistep-wide/` lays them). Every older member whose seats cannot hold
   five 120-row draws plus the bench is refused by resolve, named in its `dataset.yaml` description, never resized
   below the pin. `inner/tasks.py::_overrun_split` reads `held_bank` only, so a bank not yet cut passes unchecked:
   the refusal reads the bank the seat will cut (it is this link's mechanism).
3. **Accepted moves, named in the report:** capo-pobb's cuts (the `race.py::PBestTest` fix: the field reads the
   adopted where the round banks it), and every peer's dropped origin-panel cells and the monitors they fed. Peers'
   elections and crowns are otherwise unmoved.
4. **G2 landed:** `scripts/offline_run.py` is yours where the renames reach it; take the blocked renames
   (`Election.parent` → the adopted, `MeasurementRole.PARENT`). Check whether `--against` now reads a wiped base's
   L4 trees through the filed digests; if not, keep that row in the report.
5. **T1 landed:** the `RoundWinner` fact lives at its tier path now (`git grep -l RoundWinner tests/`).
6. Delete `Test.top_up` / `PBestTest.tops_up` (dead once the panel top-up went). Regenerate `behaviour_keys.json`,
   the estimator corpus and the generated files at the tip from a green run.

## Beside it
- **S2** (`s2-holders`) runs now from the same base and shares `scripts/offline_run.py::forked_at_init` alone: do
  not edit that function; WB1b lands first.
- `n100-nemo-gym` runs now and touches `loaders.py`, `connectors/harbor.py`, `dataset_hub.py`: never edit those.

## Proof
As `wb1-election.md` § Proof, plus: each new member's seat print at the tip; resolve refusing each older member,
named; one offline `--l4=pin` leg at the new geometry.

**Push:** `arc/wb1-electionb`. **Report** (`out/wb1-electionb-report`, ≤400 words): links as +/−; probes; θ's
overlap probe; fingerprint and digest moves; the seat prints; the refused members; the landing key; gate; Rows;
Symptoms.
