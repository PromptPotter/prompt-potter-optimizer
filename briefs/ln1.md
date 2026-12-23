# ln1: a landing chain merges lv1's first link onto the landing tip

You are chain **ln1**. You build nothing new: you merge a proven link onto the landing tip and prove the merge. Read
`common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), then `git show origin/out/lv1-report:report.md`
whole. This stub wins over all three.

- **Model: Opus. BASE: `c276e84c6`** (`origin/land/r19d`: release/next `c3f35f463`, plus r19d). Start with
  `git checkout -B arc/ln1 c276e84c6`.
- **Merge:** `git diff --binary 2a7ecf5d0 03face623 | git apply --3way --index`. Resolve each conflict def by def: both
  sides' intent stands. Never keep a side of a generated file: regenerate it. A conflict where the two sides disagree on
  meaning is a stop.
- **Then:**
  1. `Step`s: lv1's goes from the base's tail key; regenerate `landing_key.json` and re-point the step's to-key.
  2. Regenerate `behaviour_keys.json` with `gate.py --only offline-run` on the merged tree. r19d changed how a key is
     computed and lv1 changed potter's code, so potter's value is in neither parent; the other four should equal the
     base's. One that does not is a finding: say which code moved it.
  3. Regenerate every other generated file; set each `BASELINE` row that moved to its measured value.
  4. Apply lv1's own lander hunks: `roadmap.md`'s two `LlmNode.outer_levers` cites, its CHANGELOG lines and its ledger rows.
- **Proof:** the full gate, `scripts/gate.py --py --web --against c276e84c6`. The only red allowed is
  `test_served_leg.py::test_a_waiting_send_names_holds_that_were_open`. Every leg reads UNMOVED but what lv1's report names.
- **Deliver one commit** on `arc/ln1`, lv1's own subject and body with the raise reasons added, pushed with
  `out/ln1-report`: the four steps above as a table, the five keys at base and tip, each conflict and how it was resolved,
  and the gate's last lines. Under 60 lines.
