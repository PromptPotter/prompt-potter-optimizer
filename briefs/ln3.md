# ln3: a landing chain merges r16h, l4w1b and r24g onto ln2's tip

You are chain **ln3**. You build nothing new: you merge three proven chains onto the landing tip and prove the merge. Read
`common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), then the four reports, each with
`git show origin/out/<id>-report:report.md`: ln2, r16h, l4w1b, r24g. This stub wins over all.

- **Model: Opus. BASE: `origin/arc/ln2`.** Start with `git checkout -B arc/ln3 origin/arc/ln2` and print its sha.
- **Three commits, in this order:**
  1. **r16h** (`git diff --binary 2a7ecf5d0 d2937d973`), its four links as one commit, with `r16h-holdout-recut.patch` from its
     report branch in the same commit: without it three legs bill a search nobody declared. File its three rows under R16.
  2. **l4w1b** (`git diff --binary c3f35f463 0b45cbc2f`), its two links as one commit.
  3. **r24g** (`git diff --binary 2a7ecf5d0 4e13fb290`), its five links as one commit. File its three rows under R24.
- **The lead's rulings on r16h, all three accepted:** the extra hunk (`StepUsage.reported_no_count`, `fitness_fold.py::_step_cost`);
  a search cost that is not finite is booked unread and files no step; the re-cut patch. The decisions of
  `potter/capped-unmeasured` and `potter/web-priced` move by that patch alone.
- **Three landing steps meet here.** Each chain wrote one from `b4a64a69a794c846`; the base's tail is later. Chain them in the
  commit order above, each from the key before it, regenerate `landing_key.json` per commit, and re-key each step home to the key
  it now starts from. A step reads the shapes its predecessor leaves: run each home through the whole chain to the tip.
- **Where they meet:** r16f, r16m and r16h share `domain/spend.py` and `sample_measurement.py`; l4w1b and r24g share
  `scripts/offline_run.py`; lv1 and l4w1b share the outer row's cell. r24g renames each cycle read's and command's address: every
  call site the base or the other two added takes `address`, none keeps `campaign_id` beside `cycle_id`. Def by def, both
  intents stand. Two intents that contradict: stop and report, never choose.
- **Generated files:** never keep a side. Regenerate `behaviour_keys.json` (`gate.py --only offline-run`), the served contract and
  `types.generated.ts`. A moved fingerprint you cannot name the author of is a stop.
- **Ledger, in the last commit:** each chain's closed rows struck, R16's, R19's and R24's headers and sequence rows recounted; one
  row under R19: **`application/optimizer_contract.py` is keyed whole by every built-in** (ln1's finding), root: its members read
  it as a module object, so any edit re-keys all five; re-test: an edit to a statement one built-in alone reads moves one key.
  Set moved `BASELINE` rows to their measured values. CHANGELOG lines as each report gives them.
- **Proof:** the full gate, `scripts/gate.py --py --web --against origin/arc/ln2`. Red allowed: `equals-main`, exactly as the three
  reports name. Nothing else.
- **Deliver** `arc/ln3` and `out/ln3-report`, under 60 lines: the keys at base and tip, each conflict and its resolution, the
  moved entries by leg with their author, and the gate's last lines.
