# rt-series: the series laid once more, the end tree byte for byte the same

Base: `origin/base/roots83`; the range is `25fa3438bc..origin/base/roots83`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`. Work on `arc/rt-series`, begun at **25fa3438bc** (main), not at the base. This is a rewrite of history only: no line of code is improved on the way.

**What it is for.** The operator reads the series before it goes to `main`: "a clean series of commits, no transitionary states, no fixes of fixes", easy to follow, every message true of its diff. Commits 1 to 44 were laid once already and stand; 45 on were landed after them and mend or replace parts of them.

**Numbers** are positions in `git log --reverse --format=%h 25fa3438bc..origin/base/roots83`, 1 to 56 (and what the table names past 56). Rows in this order; a commit no row names keeps its place and stands alone.

| Row | Members | What the row is about |
|---|---|---|
| fork | 12, 43 | a steered fork is a draft like any setup; what a steer may pick is read off its campaign |
| calls out | 13, 50 | a call out counts until billed; a run stops before its limit (50 may have to stand at its own place, see below) |
| setup | 15, 34, 51 | a setup says what a setting takes, its bounds in their fields, and what a run should cost |
| account | 18, 48 | sign-in stands alone; `/health` says how many accounts are open |
| goal | 5, 24, 52, 54 | what a run is for is one config field, one rule says which prompt wins, as right and cheaper wins |
| files | 30, 45 | a file is read as it plainly says, and says what it was read as |
| authors | 31, 49 | every line says who wrote it, as one small icon |
| start | 35, 46 | one value holds what a run begins with, so a fork and a copy keep their prompts and limits |
| calls | 39, 47 | a press alone sets how many calls are out; the default host |
| the round | 40, 56 | a round is one request, the whole instruction comes back (nothing of 40 that 56 replaces is ever set) |
| doors | 42, 44 | a word, file or setting is used or refused; the page says what holds on your own machine |

55 (what a writer reads is a side no race asks) stands right before the round's row. 53 (the second formula goes) stands where it is; nothing before it may gain a use of the second formula.

**Check the table first** against the diffs. The links between the commits (lines a later one takes out of an earlier): 52 of 24 (169) and 5 (63) · 46 of 35 (68), 31 (39), 12 (34) · 56 of 37 (79), 40 (60), 25 (30) · 49 of 31 (38) · 51 of 9 (36), 15 (13), 13 (13) · 53 of 24 (41), 37 (20) · 50 of 8 (14), 13 (10), 35 (10) · 44 of 42 (25) · 45 of 29 (16), 38 (9), 30 (6) · 54 of 24 (17) · 43 of 26 (12). A row stands at the place where it clashes least, usually its last or its largest member's. If a pairing costs a wrong middle state or bridge code, leave the two apart and say so; up to 46 commits is fine.

**How.**
- Take each member with `git cherry-pick -n <sha>` followed by `git cherry-pick --quit`, then one commit with a message file. Never skip a hook.
- `promptpotter/infrastructure/landing_key.json`, `promptpotter/assets/behaviour_keys.json` and every other generated file are never merged: on a clash take either side and write them anew with their own tool in every commit (`python scripts/gate.py --only landing-key` says how; the offline run prints the behaviour key).
- A clash is solved towards the state the END tree has for those lines, as early as the lines exist. When all rows stand, `git diff origin/base/roots83 HEAD` must print nothing at all. If something is left over, it belongs into the commit it came from (rebuild from there), never into a commit "remaining".
- **Every commit stands on its own:** `gate.py --only landing-key,ts-types,ruff-check,ruff-format,layering,mypy,tsc` is green on it and `pytest tests/rules -q -x` passes. The whole gate runs once, on the last. A middle commit that cannot be made green is joined with its neighbour.
- **Messages.** `briefs/rt-series-messages.md` holds a corrected message for each commit of 1 to 47 whose own did not fit; a commit it does not name keeps its message. A row of several members gets one message made of theirs. Each message: a title of at most 72 characters, in conventional form, that a reader who does not know the code understands; two to five bullets of what holds AFTER it, at most 900 characters together; nothing of what a member got wrong, no "now", no "again". `!` stands only where something of v0.9.3 breaks, and then one line `BREAKING CHANGE: …` says what. Keep every `Box:` line. A count that rises at that commit is stated as `Size: <name> +<n>, because …` at the start of a line (`scripts/complexity_ledger.py` says which). No word of a plan, a chain, a next version, or of how a live server is set up. End with
  `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>` and
  `Claude-Session: https://claude.ai/code/session_018y7yTQmKMfT43iSaiKgc2T`.
- After writing it, read each message once against `git show --stat -p` of its own commit: every name in it stands in that diff, and the largest change of the diff is in the message.
- Push `wip/rt-series` after every five commits.

**Report** (`out/rt-series-report`, at most 90 lines): the final list, number, short sha, title, members, lines + and −; where you left the table and why; the empty end diff, word for word; the last gate's tail; which middle commits were joined; anything in the range that still reads as a fix of a fix; every message whose claim you could not confirm in its diff.
