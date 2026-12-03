# x21-landbc: land six finished x21 chains on release/next

This is a LANDING. The chains are finished and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own),
  and common.md's ledger limit (the ledger is yours here).
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`, push
  `wip/x21-landbc` after every commit) and the trailer.

**Base:** `79451ecd1568c2094eeb56d2ee748eb466fdae89`, which is `release/next` carrying x21 group A (STATE + STOREIO).

**Inputs, all on origin:**
- each chain's commits, listed below;
- its report, `git show origin/out/x21-<id>-report:report.md`. Read each one whole before you cherry-pick its chain.

Each report's Rows closed, Rows to file, Stale citations, CHANGELOG and Decided in-run sections are your landing list.

| Group | Chains and their commits, in this order |
|---|---|
| B | draft `bdfaba96a` · manifest `6c837ec60` · potterview `d950318ec` |
| C | payloads `1814d367e` `56103b2b6` · printer `b8cbc6233` `fa5dde737` · evidence `d9ab505a8` `f5d63d00d` `04f43ea2c` |

**Per group, on `arc/x21-landbc`, B first:**
1. `git cherry-pick -n` each commit in the order above. Resolve a conflict by keeping both chains' intent (each report
   says what its edit is for).
   - **Group C's known conflict:** payloads deletes `domain/terminal_grammar.py`, moving its `Arg`, `ReadVerb` and
     `READ_VERBS` to `presentation/cli/main.py`. Evidence edits the deleted file. Apply evidence's edit to the moved code.
2. Regenerate, never hand-edit. Name every key and contract move old → new.
   - `python scripts/build_specs.py`, then `python scripts/gate.py --only ts-types` (it writes `types.generated.ts`
     and `served_contract.py`).
   - `python scripts/gate.py --only offline-run`. It writes `behaviour_keys.json` where a key moved (potter moves in
     B), and a red that is only that write is green on the rerun. Where it names `build_ts_types.py --served`, run that.
3. The ledger, `docs/specs/code-debt-cleanup.md`. Rows filed by the group A landing at your base show the form.
   - Delete each row a report closes whole, and cut a half-closed row to its open half.
   - Fix each stale citation the reports list.
   - File each "Rows to file" row in full at the end of the section its report names.
4. `CHANGELOG.md` [Unreleased]: add each report's CHANGELOG line, in a user's words, with nothing internal.
5. `python scripts/complexity_ledger.py`: set its `BASELINE` to the measured values. Name each raise with its reason in
   the commit body. Group C's expected raises:
   - `p_served` 96→129 and `p_unread_fields` 0→17 (evidence). The generic printer walks the model, so the 17 fields
     the bespoke tables read by name count as unread until the final-shape UI reads them. They stay served by operator
     decision.
   - `model_copy_updates` 138→142 (printer): the deep facts are copied in at the subtree and the lens.
6. `python scripts/gate.py --changed` green. Then make one commit per group, and push wip.
   - Subjects: `refactor(x21): land draft, manifest, potterview` and `refactor(x21): land payloads, printer, evidence`.
   - Body: each chain's −`promptpotter/` lines, key and contract moves old → new, wipes (none expected), and the
     baseline raises with their reasons.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why.

**Push:** push `HEAD:refs/heads/arc/x21-landbc` (the two commits on the base, nothing else). Never push `release/next`:
the orchestrator moves it after reading your report.

**Report** (`out/x21-landbc-report`, at most 300 words), per group:
- the commit and its +/− in `promptpotter/`;
- each conflict and how it was resolved;
- each key and contract move, and each baseline raise;
- the gate's result;
- anything a report asked of the landing that you did not do, and why.
