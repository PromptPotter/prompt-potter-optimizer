# x22-land1: land two finished x22 chains on release/next

This is a LANDING. The chains are finished and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own),
  and common.md's ledger limit (the ledger is yours here).
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`, push
  `wip/x22-land1` after every commit) and the trailer.

**Base:** `456d6985cd3d5bab997af5b6017cd11b984ff3c1`, release/next after its regroup. The chains were built on `6894f5a55`, whose tree equals the base's
but for four CSS lines in `webapp/app/styles/domains/masthead.css`, so each cherry-pick applies as built.

**Inputs, all on origin:** each chain's commit below, and its report (`git show origin/out/x22-<id>-report:report.md`).
Read each report whole before you cherry-pick. Each report's Rows closed, Rows to file, stale citations, CHANGELOG and
Decided in-run sections are your landing list.

| Chain | Commit | Report's claim |
|---|---|---|
| peers | `213fab7c8` | package −54; five behaviour keys move (AST of moved lines); decisions UNMOVED |
| rasch | `36b5fcbd2` | package −193; every fit bit-exact; no key moves |

**On `arc/x22-land1`:**
1. `git cherry-pick -n` peers, then rasch. They touch disjoint files.
2. Regenerate, never hand-edit. Name every key and contract move old → new.
   - `python scripts/gate.py --only offline-run`. It writes `behaviour_keys.json` (peers' report lists the five moves:
     check each matches). A red that is only that write is green on the rerun. No served shape moves; if it names
     `build_ts_types.py --served`, run that and say why.
3. The ledger, `docs/specs/code-debt-cleanup.md`: delete each row a report closes whole (peers closes § PEERS's row);
   fix each stale citation; file nothing new unless a report asks.
4. `CHANGELOG.md`: neither report has a line; add none.
5. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values (each row only falls; a raise needs its
   reason in the body).
6. `python scripts/gate.py --changed` green, then ONE commit: `refactor(x22): land peers, rasch`. Body: each chain's
   gist in one clause and its −`promptpotter/` lines, the key moves old → new, `package_lines` old → new, no wipes.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why (known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`).

**Push:** `HEAD:refs/heads/arc/x22-land1` (one commit on the base). Never push `release/next`: the orchestrator moves it.

**Report** (`out/x22-land1-report`, at most 200 words): the commit and its +/− by area; each key move; the baseline
change; the gate's result; anything a report asked of the landing that you did not do, and why. Both reports' Symptoms
sections stay with the orchestrator: do not act on them.
