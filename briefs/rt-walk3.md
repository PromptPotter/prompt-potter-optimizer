# rt-walk3: a walk through what is new, before `main` · the road to a start

Base: `3b26bc6a86` on `origin/base/roots45`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/offline-run.md`, and the commit messages of `git log 25fa3438bc..3b26bc6a86`, which say what is new. You build nothing: you look, and you say what is wrong. Your output is a report with pictures.

Two walks before found 16 and 25 faults that every builder's own checks had missed. Since the last one a goal line stands in the empty chat, keys became a ring, every setting became one row of one shape, a plain prompt runs with no backend beside it, a comparison's starts live on the draft, and a finished prompt is printed as curl. Nobody has used them together. Do that on the offline world (`scripts/offline_world.py`; fake models, no spend), in the built webapp and at the terminal, on a data folder that begins empty. Another chain walks everything after the start; you walk the road to it.

**Walk, desk (1600 wide) and phone (390 wide); light throughout, dark once over each screen:**
1. **Nothing to first run,** as somebody who has never seen it: no key, no terminal, no backend; a small table of rows; then the same with two files of context, with a folder, with a file it cannot read.
2. **The goal line.** Untouched; a share under 100; an answer time; both; nonsense; changed again after the check-in; what the run then says it aims for and what it picks by; the same goal from the terminal.
3. **Keys.** Two keys for one provider, one the default; a key per campaign, per part of a campaign, per step; the default changed while a run goes and while one waits; a key deleted that a campaign names; a wrong key; somebody on the host's key with a cap; what "Paid by" says at each step and in the bill.
4. **Every setting in the setup, one by one:** type, leave, come back, clear, reset, a wrong value, a locked one opened; does the row say what will run, and does the run then run it (read `campaign.json` and one stored request).
5. **Comparing:** two starts, two optimizers, a start from another campaign; add, name, remove, limits each; reload in the middle; the price against what is billed.
6. **A start that waits or is refused,** and each sentence it then says: could the person act on it?
7. **The same roads at the terminal:** `new` with each kind of input, `--set`, `--config FILE`, `set-api-key`, `export --tier curl` and `--tier preset`; `--help` of each. Send the printed curl to the fake model and see that it answers as the run did.
8. The browser's console and the server's log throughout: any error is a finding.

**What counts,** worst first: it loses or bills something it should not; it does the wrong thing or shows a wrong number; it hangs or leaves a state no button ends; two places tell one thing differently; a control that does nothing or does not say why; something drawn over or cut off something else. For each: where, how to get there again, a picture, the place in the code (file and line, read, not guessed), and whether tag `v0.9.3` does the same ("old").

**No findings of taste.** The app keeps the look it has. Money that is counted wrong between runs of one campaign is being mended elsewhere: report it only where a page shows two different numbers.

**Rules.** The repository is public. A weakness somebody could use that `v0.9.3` also has is written nowhere: say only "one finding held back, ask me", with the file's name. No commit to any file; push nothing but the report branch.

**Report:** at most 120 lines: findings in a table (rank, where, what, new or old, picture), then by number what you walked and found right, and what you did not reach; at most 30 pictures.
