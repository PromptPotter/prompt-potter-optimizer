# ln4: a landing chain merges e2b and l1c onto release/next

You are chain **ln4**. You build nothing new: you merge two proven chains onto the landing tip and prove the merge. Read
`common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), then the reports, each with
`git show origin/out/<id>-report:report.md`: e2b, l1c, ln1. This stub wins over all.

- **Model: Opus. BASE: `0ac7a0245`** (`origin/release/next`). Start with `git checkout -B arc/ln4 0ac7a0245`. ln2 and ln3 merge other
  chains beside you on another line; a later chain joins the two. Do not rebase onto them.
- **Two commits, in this order:**
  1. **e2b**, its three links as one commit: `git diff --binary 928d7871d e58005b6d` (`origin/wip/e2b`). It was built BEFORE B2
     (`2a7ecf5d0`: a cell's grading, its judges and their holds), r19d and lv1's link 1 landed, so read
     `git log --oneline 928d7871d..0ac7a0245` first: where B2 or lv1 moved a def e2b edits, carry e2b's change to the def's new home.
  2. **l1c** (`git diff --binary c276e84c6 a82217885`).
- **The lead's rulings:**
  - e2b: **yes**, the L4 legs' requests and scripted inner choices may move, because `family.yaml` spells its crown as a text and
    the offline world names an inner campaign by a hash of its config. Prove it again on this base, as e2b did: a throwaway
    build that hashes the new text as the old word moves no L4 request. Never commit it.
  - l1c: capo's and gepa's arms inside `controlled/` and `controlled-bare/` may move in `level_series` and the derived files
    alone, on the ruler they share with potter's arm; their rounds and requests may not.
- **One landing step for e2b's three links,** from `0ac7a0245`'s tail key; regenerate `landing_key.json`, re-key its step home and run
  every older home through the chain to the tip. l1c has no step.
- **Conflicts:** def by def, both intents stand. Two intents that contradict: stop and report, never choose. Never keep a side of a
  generated file: regenerate `behaviour_keys.json` (`gate.py --only offline-run`), the served contract, `types.generated.ts`.
  A moved fingerprint you cannot name the author of is a stop.
- Apply both chains' lander hunks: roadmap cites, closed ledger rows, CHANGELOG. l1c's ledger root and rows are in its report.
  Set moved `BASELINE` rows to their measured values, the reasons in the commit bodies.
- **Proof:** the full gate, `scripts/gate.py --py --web --against 0ac7a0245`, after each commit. Red allowed:
  `test_a_waiting_send_names_holds_that_were_open` (repaired on ln2's line), and `equals-main` exactly as the two reports and the
  rulings above name. Nothing else.
- **Deliver** `arc/ln4` and `out/ln4-report`, under 70 lines: the keys at base and tip, each conflict and its resolution, the
  moved entries by leg with their author, the throwaway's result, and the gate's last lines.
