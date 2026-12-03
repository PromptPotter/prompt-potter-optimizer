# x23-land3: land MERGE on the group-2 landing

This is a LANDING. The chain is finished, and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (the chain's report has its own), and
  common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x23-land3` after every commit) and the trailer.

**Base:** `f2e33680e6fd1a7abe96422071675a351086caf8` = `origin/arc/x23-land2`, the group-2 landing. MERGE was built on `bcaeb988e` (group 1), so group 2
is the only drift. Read its commit body first.

**Input:** `a44369df4` on `arc/x23-merge` ("eleven act modules become four, grouped by subject", package −89) and its
report (`git show origin/out/x23-merge-report:report.md`). Read the report whole.

**On `arc/x23-land3`:** `git cherry-pick -n a44369df4`.
- Group 2 edited some of the eleven modules MERGE folded: ROWS touched the doors and the dispatcher, and INITWORDS
  touched init refusals. Carry each such edit into the merged module (`cycle_acts.py`, `campaign_acts.py`,
  `account_acts.py`), by grep on each deleted module's name.
- `domain/command_kinds.py` keeps MERGE's `module:handler` strings for every kind group 2 kept.

Then:
1. Regenerate whatever the gate names stale. MERGE moved no served shape and no key, so any move is a finding: name it
   with its leg.
2. **The ledger, `docs/specs/code-debt-cleanup.md`:**
   - Re-point the `operator_acts` citation to `account_acts`, and any other citation of the eleven deleted module names.
   - File the row the group-1 landing left open: `command_events.py::KeptRefusal`'s `http_status` is still served and
     `raised()` has no caller. Write it with its root and its re-test (`git grep -n "def raised" -- promptpotter`
     names no caller).
   - File MERGE's two Symptoms as one-line rows, each with its grep: `read_payload_file` among the acts, and
     `Applier.silent` as `Applier(run)`.
3. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. Any raise is a finding.
4. `python scripts/gate.py --changed` green, then ONE commit: `refactor(x23): land merge`. Body: MERGE's gist with its
   −`promptpotter/` lines, `package_lines` old → new, and the ledger moves.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x23-land3`. Never push `release/next`.

**Report** (`out/x23-land3-report`, at most 150 words):
- the commit and its +/−;
- each conflict and its resolution;
- the baseline;
- the gate's result;
- anything not done, and why.
