# fx8: grades of two evaluators join in no number; one rule lists, counts and names a campaign

Base `572ef9c7` (origin/main: Dec 18). Tip `c4fb2e99`, `arc/fx8`, five commits. Every finding was reproduced at the base first.

| Finding | Fixed in | What holds now |
|---|---|---|
| fx8 4, lift nobody measured | `431568a6` | `lift_levels` starts anew where the fitness part's closure id moves; earlier picks read unread |
| fx8 5, kept rounds' cells regraded | `431568a6` | a cell is graded by the evaluator its round closed on, its column names that cycle; no level pools two |
| fx8 11, a part no score reads parts the line | `431568a6` | a break is a moved closure id of a part a role reads (`StandingRounds.regraded`) |
| fx8 7, one campaign empties the list | `cdceaaef` | an evaluator that does not compile is a row that says so |
| fx8 8, a broken ledger empties the picker, crashes a bench pass | `cdceaaef` | `CampaignWalk.read` is the one catch; three loops gone |
| rv2 2, `--round` counts the page | `97e42f85` | totals and mean are of all that was asked for, the page is cut last |
| rv2 4, deleted reads "unreadable" | `6aaf1a9a` | `CampaignStore.campaign` refuses "campaign X is deleted" for every reader; lists still show it |
| rv2 5, one root, two names | `6aaf1a9a` | `hierarchy_listing.py::root_name`; an unlabelled inner run's label gains its id suffix |
| rv2 Seen, five small counts | `c4fb2e99` | Candidates without the origin; box prints its own cycle's rounds; `next: resume`; no empty `()`; the verdict says a root never searched |

Not run: the `()` of a self-optimization run (fixed by construction) and `new --root n:from=<deleted>` (the script stopped earlier, at an unset key).

**Lines.** `promptpotter/` +476/-476, net 0 (part of that is comments and descriptions shortened). `tests/` +28/-49; `test_lines` 16911 -> 16890, `test_facts` 231 -> 231. `webapp/` +31/-24, generated types included. No fact added.
**Tests changed.** The ladder facts follow the new signature; `test_exhibit.py` reads a cycle's files instead of its dashboard, as the inner cycle it lays has no manifest.
**Gate** `--py --web --against 572ef9c7`: 32 checks green. equals-main: every leg UNMOVED, so no decision moved in any leg.

**Digests.** Moved: `behaviour_keys.json` potter `648390b6c020f513` -> `70cea9ca062e3e49`, and through it `treatment:potter` `78f6539aba225928` -> `39f2c165d6a92b46`, both in `431568a6`. Its decisions and requests hash as before; what moved is the code its straight run does not walk (a rebase's read of the ladder, the closed round's record). The first full gate was red on this key; it was regenerated and folded into that commit. Estimator, capo, capo-pobb, gepa and levi are unmoved. No prompt text moved.

**Decided in-run.** `resolve_cycle_id` shares the one ambiguity refusal, so its next-act hint is gone. A lineage view leaves out cycles whose ladder reads another fitness part. `is_proposal` still includes the origin: fork, held-out and readout rely on it.

## Rows closed
None whole. `code-debt-cleanup.md`, "A comparison reads a fork through its root's evaluator": citation re-pointed (`_Located.graded`), still open.

## Rows to file
- `potter/dispatch/injections/catalogues.py` says levels are "summed from the origin down its reads"; past a break they start at the break. Left, as no prompt text may move here.
- `admission.py::refuse_campaign`'s own words for a deleted campaign are now reached only past `campaign()`'s refusal (fx6's file).
- `docs/specs/roadmap.md` line 48 says "next: start"; the terminal now prints `next: resume`.

## Symptoms
None beyond rv2's own unassigned "Seen" lines.
