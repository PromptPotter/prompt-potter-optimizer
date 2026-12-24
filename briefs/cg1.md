# cg1: the changelog says what changed since v0.9.2, to somebody who runs v0.9.2

You are chain **cg1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`release/next`): `git checkout -B arc/cg1 276af8cebe3b9085ba8b02f44db3146748dc2a4d`.
- **The one file is `CHANGELOG.md`, its `## [Unreleased]` section**, written by some forty chains, each stating its own diff against the tree it met. The reader runs **v0.9.2** (tag, `906c28cbb`) and reads this once, before upgrading. Everything in it is read against that tag's tree and this base:
  `git show v0.9.2:<path>` on one side, the file here on the other. Never trust a line because a chain wrote it.

1. **Every claim is checked at both trees.** A fault v0.9.2 never had (brought and mended since) is no line. A capability v0.9.2 already had is no news. A name, a default or a number said to change is quoted from both trees. Keep a table of it in your report's folder, not in the file: line, v0.9.2 says, here says, kept / cut / corrected.
2. **What was never said is added:** walk `git log --format='%h %s' v0.9.2..HEAD` and `git diff --stat v0.9.2 HEAD` by folder, and ask of each user-visible change (a verb, a flag, an option, a page, a dataset field, an API field, a file of a run, a stop, a price) whether a line covers it.
3. **The length and the form of the sections of v0.9.2 and v0.9.1 in the same file:** an opening quote of two to four sentences, then Added, Changed, Removed, Fixed; one sentence a line, the thing in bold first, then what it means for the reader; about a quarter of today's length. One line holds one subject: ten repairs of the same screen are one line.
   No sha at a line's end: they are filled in when the release's commits stand. No word of our own workshop (a chain's id, a checkpoint, a ruler, an arm, a seat) where a user's word exists. No test, no internal rename, no document unless a reader followed it to a wrong result.
4. **`### Upgrading` is complete and in the order somebody does it.** Try each step on a data root written by v0.9.2 itself (a folder of your own: a fresh venv of the tag, one offline campaign, one own dataset, one uploaded one) and quote what the command prints. Known, each to be verified and said:
   - upgrading resets run data; accounts, sign-ins, keys, grants, money and own datasets stay; cached and banked paid answers go too, and the dry run counts them in dollars;
   - a desk install gets no copy before `land-data`: make one first. It is also the only way to keep the old campaigns and answers. A copy of a bill book has to stand OUTSIDE the data root, one beside the original refuses the landing again;
   - a dataset that still says `scoring:` is refused where it is read, and the line that replaces it (`evaluator: {fitness: "…"}`) is given; a hand-written `judges:` block under `campaign:` the same;
   - an own optimizer manifest of v0.9.2 (`<data root>/optimizers/<name>/pipeline.yaml`) refuses the upgrade, `--reset` too: name the file, say what to do with it;
   - what a wrong answer scores: v0.9.2 gave one a fraction of what the row would score if right, now it scores 0, so a length or cost dial (`dials: tokens=0.08`) carried over scores differently; `fitness * keep(tokens, 0.08, median(tokens, rows=origin))` measures its anchor instead of guessing it;
   - what an answer that names some of its fields scores now, and that the optimizer sees which fields were missed only where the evaluator also states the part that says so.
   - an installed connector package that sets `cell_hop`, `cell_terms`, `overlay_refusals` or `reported_keys` stops every start, the upgrade's too, and one whose `sent_spend_bound` takes four arguments stops each launch: say in the plugin section what replaced each
     (`cell_bindings` rows, `arm_refusals` with its new signature, the data root handed to `sent_spend_bound`), beside matchers, judges and selectors; and that a served pair now puts the `graded_by` subject first, where v0.9.2 put the older one, so a lift read by position changes its sign;
   - `export.json` moves to artifact version 11: a file of v0.9.2 is refused by the reader, its prompts still stand in it under `prompts`.
5. **A weakness is never described as one.** Where a change closes something that could be misused, the line states the new behaviour only ("a deleted key ends its sessions at once"), never what was possible before, how, or since when. In doubt leave the line out and name it in your last message, not in the report.
6. **The other sections of the file stay byte for byte.** `docs/` and the README are not yours; a sentence there that contradicts what you verified goes to your report with its place.

- **Proof:** `python scripts/gate.py --changed`. **Push** `wip/cg1` after every commit, `arc/cg1`, `out/cg1-report` (under 50 lines: lines before and after, how many claims were false, already in v0.9.2 or brought since; what you added; what you could not verify). No pull request. Trailer:
  `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
