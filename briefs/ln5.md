# ln5: a landing chain joins the two landing lines and lands lv1's last two links

You are chain **ln5**. You build almost nothing new: you merge proven chains onto the landing tip and prove the merge. Read
`common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), then the reports, each with
`git show origin/out/<id>-report:report.md`: ln3, ln4, lv1b. This stub wins over all.

- **Model: Opus. BASE: `origin/arc/ln3`.** Start with `git checkout -B arc/ln5 origin/arc/ln3` and print its sha.
- **Four commits, in this order:**
  1. **e2b**, as ln4 merged it: `git diff --binary 0ac7a0245 41bd2eb56` (`origin/arc/ln4~1`).
  2. **l1c**, as ln4 merged it: `git diff --binary 41bd2eb56 a382413e1` (`origin/arc/ln4`).
  3. **lv1b** (`git diff --binary 0ac7a0245 b2bb0de6d`), whole, its docstring hunks included: every seat is still unbought.
  4. **lv1's link 3, values only**, in `promptpotter/assets/optimizers/potter/pipeline.yaml`: under `paired_election`,
     `optimizer: {param_keys: [next_parent]}`; under `pobb`, `optimizer: {param_keys: [epsilon, stops_on]}`. Print each lever's served
     schema and default on this tree. `crown` is **no** lever: file a row under the lever root, "a row's menu does not narrow a knob: it is
     neither served nor enforced"; re-test: an off-menu value laid on the row is refused. If a lever fails to load, stop there, named.
- **Where the lines meet** (a dry merge conflicts in nine files): the ledger, `steps.py`, `complexity_ledger.py`,
  `served_contract.py`, and generated files. ln2 and ln3 changed what a search costs and where it is filed; e2b changed what elects and
  stops. **Read the clean merges too**: any def both lines edited, print it and say in one line why both intents stand. Two intents that
  contradict: stop and report, never choose.
- **Steps:** ln3's steps, then e2b's one `e2:` step re-keyed from ln3's tail, no other new one. Regenerate `landing_key.json` per commit;
  run every step home through the whole chain to the tip. If link 3 or lv1b moves the landing key, stop: neither may.
- **One question from ln4, answered in commit 1:** `scoring/formula/compiler.py::proven_text` returns early for a bare knob, so
  `elects_on` may name a text part (a rubric), which grades nothing. Run it. If it is accepted, refuse it there as any other unfit text
  is, with no new helper; if it is refused elsewhere, name where.
- **Generated files:** never keep a side. Regenerate `behaviour_keys.json` (`gate.py --only offline-run`), the served contract,
  `types.generated.ts`, `served-values.generated.ts`. `estimator_corpus.json` is no generated file until you have read how it is made: say
  how you merged it. A moved fingerprint you cannot name the author of is a stop.
- **Known, and not yours:** on Windows CI the `journeys` check runs over its memory cap with every fact green; r30l has it. Never raise a cap.
- Set moved `BASELINE` rows to their measured values, the reasons in the commit bodies. Closed rows struck, headers recounted.
- **Proof:** the full gate, `scripts/gate.py --py --web --against origin/arc/ln3`, at commit 1 and at the tip; `--changed` between. Red
  allowed: `equals-main`, exactly as ln4's and lv1b's reports name. The waiting-send fact is green at your base and stays green.
- **Deliver** `arc/ln5` and `out/ln5-report`, under 70 lines: the keys and `--digests` at base and tip, each conflict and its resolution,
  the defs both lines edited, the moved entries by leg with their author, and the gate's last lines. fm1, r19f and w97 land after you.
