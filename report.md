# pv1: what the next release changes on the screen

Old: tag `v0.9.2` (`906c28cbb`). New: `2f30c5239`. The page is `pictures.html` (4.1 MB, no outside files). No code changed.
Sample data only, no paid call. Old and new runs were made separately, so scores and prices differ by chance.

| Place | Verdict |
|---|---|
| Chat: spend-cap warning; hard-sample counts; figures at the top; Skip button | pair (4) |
| Leader (desktop and phone); Candidates; campaign list; campaign menu | pair (4) |
| Start form; scoring; refused limit; several runs to compare | pair (4) |
| Tested service down; round waiting for drafts; comparison result; other criterion | pair (4) |
| Duplicate; results inside an assistant's chat | pair, new side only (2) |
| Log out; step settings; pause text; run-limits window; message after a move; chat hint | sentence only (6) |
| Timeline note while a round waits | left out: v0.9.2 shows it too |
| Empty start page, spend, optimizer, files, account usage, target step, steer and fork, verify, cells | left out: no difference worth a pair |

**Worse or harder, first to look at**
- Scoring (start form and Candidates): sliders and pick list are gone, a formula has to be typed.
- Several runs: "Add root" sits below the whole Optimizer step; there is no step of its own any more.
- Round waiting for drafts: "Measure the drafts" is pushed out of view at 1440x900.
- Start form: Data stands open, so Start is further down.

**Looks broken on the new page**
- `broken-duplicate.png`: after Duplicate of a run that stood in no campaign, both runs get a machine-made heading ("campaign-721b17cf…") and the source run's own name in the list turns into its id. Suspect: `promptpotter/application/hierarchy_listing.py`, about line 91, takes the campaign's name for the run before its label.
- `broken-overlap.png`: inside an assistant's chat, long subject ids run over the next columns of the leader's table. Seen while the table still read "not read"; not checked after its values arrive.
- Several runs with too small a limit: the same long refusal is printed twice (pictures.html, 13).
- The scoring field and the "Score it as…" example are cut off (pictures.html, 11 and 17).
- "behaviour check evidence_grounding_present ✓ 0/5 variants cite nothing" is a pass that reads like a failure (pictures.html, 18).

**Not photographed**
- Self-optimization: the sample would not lay on v0.9.2 (it asks for `scoring` in the panel's `inner_campaign`), so there is no pair; compare by hand if it matters.
- Signed-out panes and the return from sign-in; an unreadable campaign row; the sidebar's empty states.
- A fork opening after its launch; Verify refusing a bad count.
