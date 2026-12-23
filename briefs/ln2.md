# ln2: a landing chain merges r16f, p2 and r16m onto ln1's tip

You are chain **ln2**. You build nothing new: you merge three proven chains onto the landing tip and prove the merge. Read
`common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), then the three reports, `git show origin/out/r16f-report:report.md`,
`git show origin/out/r16m-report:report.md` and `git show origin/out/p2-report:report.md`. This stub wins over all.

- **Model: Opus. BASE: `origin/arc/ln1`** (release/next `c276e84c6` + lv1's first link). Start with
  `git checkout -B arc/ln2 origin/arc/ln1` and print its sha.
- **Three commits, in this order:**
  1. **r16f** (`git diff --binary 2a7ecf5d0 5962a397e`), its four links as one commit, with the holdout patch printed in its report
     (§ "The red fact", the fenced diff; never run on its tip, so prove it here):
     `test_a_waiting_send_names_holds_that_were_open` is GREEN from here on. Its `Step` goes from ln1's tail key; re-key its
     step home. File its symptoms as rows under R16, one row per root, the prompt's "spend X of cap" line first (it leaves out
     holds the cap counts, so a prompt states a smaller spend than the run stops on). Its three rulings are accepted.
  2. **p2** (`git diff --binary 2a7ecf5d0 b4aacea98`), its two links as one commit. No key moves by it. Its equals-main red is
     designed: 106 of 107 outputs move in content hashes alone, 0 entries outside the rule. Reprint that count over this base.
  3. **r16m** (`git diff --binary 2a7ecf5d0 51c308d1d`) with `r16m-holdout-recut.patch` from its report branch.
- **The lead's ruling on r16m:** the patch is accepted. Sibling seats that reach one byte-identical request share its banked
  reply: an identical call replays, paid runs included, and no key gains the seat. The moved decision leaf
  `harness.llm_calls.L1CritiqueOutput` 28 → 27 on `l4-authored` and that leg's moved requests are accepted.
  File one ledger row under R16: **a replayed inner call lowers its seat's token count, and the outer's prompt shows it**, so
  which of two sibling seats reads fewer tokens follows the scheduling. Root: the outer reads what a seat was billed where
  it means what the seat's run read and wrote. Re-test: two sibling seats sharing a request show the outer one token count.
- **Conflicts:** def by def, both intents stand. Never keep a side of a generated file: regenerate it
  (`behaviour_keys.json` with `gate.py --only offline-run`; the estimator moves by r16m, and by nothing else). A moved
  fingerprint you cannot name the author of is a stop.
- Set moved `BASELINE` rows to their measured values. Apply each chain's lander hunks: CHANGELOG, closed rows.
- **Proof:** the full gate, `scripts/gate.py --py --web --against origin/arc/ln1`. Red allowed: `equals-main`, exactly as the three
  reports name. Nothing else, the waiting-send fact included.
- **Deliver** `arc/ln2` and `out/ln2-report`, under 60 lines: the keys at base and tip, each conflict and its resolution, the
  moved entries by leg with their author, and the gate's last lines.
