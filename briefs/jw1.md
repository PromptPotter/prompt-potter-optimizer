# jw1: what the second look at the joined web app found

You are chain **jw1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `8e6cc094a`** (`origin/arc/ev4`: checkpoint 13 plus four commits on the web app's labels): `git fetch origin arc/ev4`, `git checkout -B arc/jw1 8e6cc094a`.
- The release candidate was read again after its review fixes were joined. These are the places where a fix stopped short or broke something. Each was shown by running the real components in node on a fake server; rebuild the
  smallest such script, see it red, close it at its root, see it green. One finding one commit. Another chain (`wk1`) walks the app in a browser and fixes what it meets: keep each commit small, in the files its finding names.

1. **REGRESSION, first: a chosen run whose line a fork takes can leave the view on the cycle it left, for good.** `webapp/lib/state/workspace` · `followPointer` sets `pointer = active` before it asks `lineMovedTo(root)`, and returns the
   unchanged screen while the listing's row still says the old line; when the listing lands a moment later, `active === pointer` returns early and nothing judges again. Shown for a run's own rebase, a resume's divergence and
   "Apply from round N", with the listing 20 ms or more behind the followed run, which is the ordinary order. In the chat host's box the same late listing stays on the left run. Root: the line is judged when the listing row's
   `line_live` moves, or the pointer stays unspent until the listing is newer than the followed run. Keep what the fix before it brought: Steer & fork (the parent keeps its line) and another cycle resumed leave the view and the box alone.
2. **Under a refused lens the lineage tree freed below the bars still draws the last good criterion's marks** (`FreedForest.tsx`, `Forest.tsx`, `lineage-tree.ts`): the `answered` test of `CandidatesPane.tsx` is not applied there. One
   place decides whether a lens has an answer, for every surface that draws one.
3. **A cleared "Halt at fitness" does not hold where the dataset declares one.** With 0.4 in the dataset's own campaign block (an upload's Start writes its draft there, so the second check-in of a dataset meets this by itself),
   clearing the field posts null, the server still resolves 0.4, and the field stands blank beside "blank never stops on fitness". A start with several roots refuses any halt, so such a dataset can start no comparison from the
   check-in. Root: a stated "none" is a value of the layer that states it, as a lifted budget axis is, and the field shows what the server resolves. Look at every other clearable field of the form for the same shape.
4. **The answer that offers a start counts a set as started at its first job.** When the second root is then refused, the line still reads "Started a, b" and nothing tells of the refusal; "Started grading on held-out rows" appears
   only once the whole pass is over; mounted afresh on the same answer, the button offers the start again. Close what one state on the served side answers; what would need a second truth in the page is a row.
5. **A pin's sample list with a repeated id** ("3,3,7") is asked as typed while the server keys its row as `3,7`, so the row is never found and reads "not read" with no reason. One canonical form, made once.
6. `webapp/lib/api/commands.ts:68`: the comment says a reopened check-in must not show a budget nobody re-entered; the form is held per draft now. Delete it.

- **Proof:** `python scripts/gate.py --changed` a commit; at the tip `--py --web --against 8e6cc094a` once. **Push** `wip/jw1` after every commit, `arc/jw1`, `out/jw1-report` (under 40 lines: a line a finding with red and green; rows to file).
  No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
