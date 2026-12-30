# rt-regroup: 76 commits laid again as 40, the end tree byte for byte the same

Base: `origin/base/roots78`; the range is `25fa3438bc..origin/base/roots78` (76 commits). Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`. Work on `arc/rt-regroup`, begun at **25fa3438bc** (main), not at the base. This is a rewrite of history only: no line of code is improved on the way.

**What it is for.** The operator reads the series before it goes to `main`: "a clean series of commits, no transitionary states, no fixes of fixes", and easy to follow. So a commit that mends another of the range is folded into it, and what one commit sets and a later one sets back is never set at all.

**Numbers** are positions in `git log --reverse --format=%h 25fa3438bc..origin/base/roots78`, 1 to 76. In this order:

| # | Title | Members |
|---|---|---|
| 1 | refactor: made files leave git, and upkeep says each thing once | 1 |
| 2 | fix(runs): a run shows what is its own, a start says what its held-out rows take | 2 less its default for the final test (20 sets it back: it is never moved), 3 |
| 3 | refactor(landing)!: a run this release cannot read stays, marked as old | 4 |
| 4 | refactor(checkin)!: a draft holds the roots and limits of its Start | 5 |
| 5 | feat(checkin): a start says what it wants, and a wish is proposed as a formula | 7 |
| 6 | feat(prompt)!: a plain prompt is sent by PromptPotter, a finished one is a file and a request | 8 |
| 7 | feat(money)!: a run spends out of one purse, and one ring of keys says which pays | 9 |
| 8 | feat(webapp)!: a pressed step opens what happened, the page stays at now | 10 |
| 9 | refactor(settings)!: every value one can change is one row | 11 |
| 10 | refactor(reads)!: acts and changes are served once, each drawn by one part | 6, 12, 15 |
| 11 | refactor(launch)!: one door says whether a call can be sent | 13 |
| 12 | refactor(fork)!: a steered fork is a draft like any setup | 14 |
| 13 | feat(money)!: a call out counts until billed, and a run files who pays it | 16 |
| 14 | fix(setup)!: a setup says what a setting takes, and its start has one budget | 18 |
| 15 | fix(webapp)!: an open page says what holds now, and asks again only for what moved | 19 |
| 16 | feat(bench)!: a limit covers the final test, which waits for a yes at its price | 20 |
| 17 | refactor(account): sign-in, users and tokens stand on nothing of a campaign | 21 |
| 18 | perf(reads)!: a log's folds are kept on disk, a write reads its own run alone | 17, 22, 23 |
| 19 | refactor!: what nobody uses goes | 24, 28 |
| 20 | feat(webapp)!: storage in one place, activity with its time | 25 |
| 21 | feat(checkin)!: Duplicate opens the filled setup, and the Origins list goes | 26 |
| 22 | refactor(cli)!: one address names a run, one path a setting | 27, 37 |
| 23 | feat(rounds)!: one rule says which prompt wins | 29, 47, 55 |
| 24 | feat(l4)!: L4 picks the optimizer's model, a seat scores the lift its run ended on | 30, 32 |
| 25 | feat(runs)!: a run lists what was done to it by hand, and by whom | 31, 46, 73 |
| 26 | perf(store): in a campaign of a hundred runs a written line remakes one row | 36, 48, 49 |
| 27 | feat(blocks)!: a set of prompt blocks is a file handed in, a round is laid out of it | 33, 44 |
| 28 | feat(prompts)!: a prompt in use starts the run word for word and names what a question brings | 34, 39, 51, 53 |
| 29 | fix(ingest,scoring)!: a file and an answer are read as they plainly say | 35, 50, 66 |
| 30 | feat(authors)!: every line says who wrote it, the start's too | 38, 42, 45 |
| 31 | refactor(domain)!: seven facts written twice have one home | 41, 72 |
| 32 | feat(run)!: a new user is told what a run should cost, and the page says what holds | 43, 56 |
| 33 | fix(runs): a fork, a copy and a run that goes on keep their prompts and limits | 52, 57 |
| 34 | feat(gate)!: a proposed candidate can be changed before it is measured | 54 |
| 35 | feat(runs)!: the final test alone reads the lift; nothing is asked for a round that will not come | 59, 60 |
| 36 | feat(datasets)!: added questions make a new version, in the set the person says | 61, 70, 71 |
| 37 | perf(llm)!: a press alone sets how many calls are out, and no reply is bought twice | 62, 63, 64, 67 |
| 38 | feat(potter)!: one thorough, short candidate a round, told its cause and its lengths | 40, 58, 65, 68 |
| 39 | build(deps): newer pyarrow and minimatch in the locks | 69 |
| 40 | fix(doors): a word, file or setting is used or refused, and a door that stops says what to type | 74, 75, 76 |

**Check the table first** against the subjects and diffs of the range: a member whose subject plainly does not fit its row is moved to where it belongs, and the report says so. The table was simulated: about 95 file clashes, 37 of them in the two generated files. Where they come: 30 (`pool.py`, `origin.py`, `origin_resolve.py`, `checkin_draft.py` and nine more) · 28 and 27 (`members.py`, `block_pool.py`, `search_point.py` and more) · 18 (`read_model.py`, `campaign_store.py`, `line.py`, `reaper.py`). If a pairing costs more than it gives, leave the two apart and say so: up to 44 commits is fine, a wrong middle state is not.

**How.**
- Take each member with `git cherry-pick -n <sha>` followed by `git cherry-pick --quit`, then one commit with a message file. Never skip a hook.
- `promptpotter/infrastructure/landing_key.json`, `promptpotter/assets/behaviour_keys.json` and every other generated file are never merged: on a clash take either side and write them anew with their own tool in every commit (`python scripts/gate.py --only landing-key` says how; the offline run prints the behaviour key).
- A clash is solved towards the state the END tree has for those lines, as early as the lines exist. When all 40 stand, `git diff origin/base/roots78 HEAD` must print nothing at all. If something is left over, it belongs into the commit it came from (rebuild from there), never into a commit "remaining".
- **Every commit stands on its own:** `gate.py --only landing-key,ts-types,ruff-check,ruff-format,layering,mypy,tsc` is green on it and `pytest tests/rules -q -x` passes. The whole gate runs once, on the last. A middle commit that cannot be made green is joined with its neighbour.
- **Messages:** the title from the table (mend it if the diff says otherwise, conventional form, at most 100 characters), then two to five bullets of what holds AFTER it, in plain words, made out of the members' bodies: nothing of what a member got wrong, no "now", no "again". Keep every `Box:` line. A count that rises at that commit is stated as `Size: <name> +<n>, because …` at the start of a line (`scripts/complexity_ledger.py`). No word of a plan, a chain, a next version, or of how a live server is set up. End with
  `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
- Push `wip/rt-regroup` after every five commits.

**Report** (`out/rt-regroup-report`, at most 90 lines): the final list, number, short sha, title, members, lines + and −; where you left the table and why; the empty end diff, word for word; the last gate's tail; which middle commits were joined; anything in the range that still reads as a fix of a fix.
