# rt-live: an open page never says what is no longer so

Base: `4df87b587a` on `origin/base/roots46`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `docs/developer/offline-run.md`. Work on `arc/rt-live`.

**The root.** The page keeps some states of its own beside what the server says (a press in flight, a position under the cursor, a feed it believes in, a refusal it once got), and nothing ends them when the server's answer moves on. After this chain a state of the page is either read off the served answer or ends with it.

**Symptoms, from a walk through the built page on the offline world; reproduce each first and again after** (pictures: `git show origin/out/rt-walk4-report:pictures/<n>`):
1. **The server is gone and the page says "Running · just now"**, in two of three windows after 40 s. "API unreachable" appears only if some read happens to fail; a lost feed is retried in silence (`live-stream.ts:68`, `state/dashboard.tsx:42`). A feed that is lost says so on the banner there already is.
2. **Delete does not say which run.** `Delete "justlogic/d234"?`: every run of a dataset has that name, and the list moves as runs start; the walk deleted a neighbour. Rename and Move show the campaign's id, this one does not (`ActMenu.tsx:254-256`).
3. Delete on a running campaign: the refusal takes the row's place, its name, state and spend are gone behind ten lines of red (`ActMenu.tsx:128`).
4. Verify, then a reload or a second window: "Verifying…" without its Stop (`ActMenu.tsx:178`): the act in flight is served (`Act.doing`, `running`, `stops`), so every window reads it there.
5. Timeline: a round's step pressed twice lets go of the step but leaves the page on that round (`TimeLane.tsx:55-66`): the second press goes back to now, as it does for every other step.
6. Timeline by keyboard during a run: the cursor is a position, so new steps move it to another step; Enter then picks the wrong one (`Plot.tsx:432,464`). It is a step's address.
7. The dock's "Last launch refused: …" stays for good, on a phone over a sixth of the screen, and after a killed run it is untrue: nothing was refused (`domain/hierarchy.py:116`; that file is held by another chain, touch only what words it).
8. Somebody who may only look opens the heatmap: "0 samples. No measured cells here yet." for a run with 498 graded cells; the Leader's comparison table is refused too (`read_params.py:1051`, held by another chain: only the lookup; `MeasurementsPane.tsx:335`). The read finds the run's own store as every other read of such a page does, and a refusal is never drawn as an empty table. Give a reader no more than the page already shows them.
9. A run started from another campaign's candidate says nowhere where it came from, though it is filed (`start.came_from`): one line, where the page already says what a start is.
10. The count badge "3 RUNS" of an L4 family's heading is cut off at the edge at 1600 wide (`ForestRows.tsx:273`). A double press on Save in Rename lands its second press on what lies under the dialog.

**Not yours:** the fork's panel and setup (`searchpoint/SteerFork*`, `LimitReconcile.tsx`), keys, budgets.

**The look stays as it is.** No new control, no moved one. Words may change; list each. Pictures before and after of 1, 2, 3, 7 and 9, desk and phone.

**Size:** more goes than comes. No new test unless a loss would be silent and beyond undoing.

**Report** (`out/rt-live-report`, at most 70 lines): per symptom before and after, what went, lines + and −, what stays open.
