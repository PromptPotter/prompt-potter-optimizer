# rt-walk: one careful walk through the whole app at the tip

Base: `4f4716856c` on `origin/base/roots17`. Read `briefs/common.md`, `briefs/roots_common.md`, `CHANGELOG.md` § Unreleased, `docs/developer/offline-run.md`. You build nothing: you look, and you say what is wrong. Your output is a report with pictures.

Some fifty commits have landed since the last release, by a dozen builders who each looked at their own corner. Nobody has yet used the whole of it as a person would. Do that, on the offline world (`scripts/offline_world.py`; fake models, no spend), in the built webapp and at the terminal.

**Walk, light and dark, desk (1600 wide) and phone (390 wide):**
1. Sign-in page to first run: drop a file of rows with a few files of context, answer the check-in, read what it proposes, change a setting, unlock a model, see the price, start.
2. Watch a running campaign: chat, dashboard, records; a round closing; the second layer stepping in; pause, resume; a pick of rounds 1, 2 and 3 in the chart.
3. A finished campaign: why a candidate won or lost, the held-out reading, verify, fork at a named candidate, rewind, export.
4. A comparison of three optimizers from one origin; the evidence table; a campaign of campaigns (L4) in the sidebar.
5. The refusals: a start without a key, a full machine, a deleted dataset, a model the account may not use, a cleared setting.
6. The same at the terminal: `new`, `resume`, `fork`, `verify`, `evidence`, `--help` of each verb it names.
7. The browser's console and the server's log throughout: any error is a finding.

**What counts as a finding**, worst first: it does the wrong thing or shows a wrong number; two places on the page tell the same thing differently; a sentence a newcomer cannot read; something drawn over or cut off something else; a control that does nothing or does not say why; the same thing twice. For each: where, how to get there again, a picture, and the place in the code you suspect (file and line). For each also: does tag `v0.9.3` do the same? If so say "old", since an old flaw is no fault of this wave.

**No findings of taste.** The operator has said the app keeps the look it has: no proposal for another layout, colour or wording that is merely nicer.

**Rules.** The repository is public. A weakness somebody could use that `v0.9.3` also has is not written anywhere: say in the report only "one finding held back, ask me", with the file's name. No commit to any file; push nothing but the report branch.

**Report:** at most 150 lines, findings in a table (rank, where, what, new or old, picture), then what you walked and found right, by number of the list above; at most 30 pictures.
