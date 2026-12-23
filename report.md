# ln10: the freeze tree. All five commits built and proven; one ruling to make

`arc/ln10` = `470f3ca17`, base `6dfaeed14`. `wip/ln10` holds the same tree (its history is the working one). Nothing here was run on Windows.

**The base is proven.** Full gate at `6dfaeed14 --against 5fd8ff3ed`: 32 of 33 green. `equals-main` moves five legs only (`nested/potter/l4`, `potter/l4-authored`,
`l4-forked-in-walk`, `l4-forked-resumed`, `l4-renamed-rows`); the diffs I sampled all start at a ruler or θ read. No fault to fix.

## Commits

| # | commit | what | `promptpotter/` | tests | `test_lines` | `test_facts` |
|---|---|---|---|---|---|---|
| 1 | `b2a9e5eb5` | nm1 | +112/-8,098 | +139/-28,939 | 17,524 → 16,719 | 239 → 226 |
| 2 | `c6ee763c7` | sp1, and its row | +164/-295 | +20/-62 | → 16,677 | 226 |
| 3 | `4405938ea` | the landing reads the files | +33/-29 | +2/-3 | → 16,676 | 226 |
| 4 | `564a38efb` | one verb, one cursor | +52/-223 | +17/-52 | → 16,641 | → 225 |
| 5 | `470f3ca17` | ledger, roadmap, CHANGELOG | 0 | 0 | 16,641 | 225 |

Whole, `promptpotter tests webapp`: 259 files, +523/-37,717. LEAN: every link but 3 (+4 lines, transitional, gone in 4) deletes more than it adds. No fact added.

**Gates.** Commit 2, full: green but `equals-main`, which moves exactly the four derived files sp1 names, every decision and request `UNMOVED`.
Commits 1, 3 and 4, `--changed`: green. Tip, full: 32 checks, 31 green, 18 of them unchanged since a green run;
`equals-main` moves the same four files and nothing else.

**One rebuild.** Commit 3's first build failed `layering`: the CLI imported `infrastructure/landed.py`. The check moved into `landing.py`; it lives for that one commit, and
commit 4 deletes it with `reset`. The tip's tree did not change.

## Holdout hunks, all ordered by the stub

- `served_leg.py`: `FiledSends.unknown` and both branches of `arm_bills_as_filed` that read it (2); `a_cursor_of_another_landing_is_answered_a_snapshot` whole, and in
  `a_resume_is_the_lines_past_its_cursor` the `landing` check and the clause that a cursor with no landing is refused (4). That is **three** assertions, not two: the refusal has no input left.
- `offline_run.py::run_resumed_tail`: the two asks those read. `graph.py`, `python_tools.py`: the `step-homes` check, as nm1 delivered it.

## By hand at the tip, on roots v0.9.2 wrote

The tag's own code signed a user in and ran an offline potter campaign; its root was then handed to the tip.
1. Entry refuses, nothing written: "a run's file does not load (`…/commands.jsonl`, `…/campaign.json`, `…/cycle_events.jsonl`, and 2 more): pause or stop a live run first; else
   `land-data --reset` wipes run data on your word".
2. `land-data --reset` lands it. `user.json` is byte-equal; on a second v0.9.2 root, taken through the CLI, so is `money_book.jsonl`.
3. The same user signs in to the same tenant (`/auth/me` 200), and a new potter campaign runs to `rounds_budget`. The provider, the model and the backend were the suite's stand-ins; no browser was used.

## What a file that loads but means something else would do

It lands, silently, and is read under today's meaning. Nothing catches it: the shape is the only check left. A field that keeps its name and type but changes its unit, a word reused for another
ending, a default that moved: each would be served as measured. The rule that follows: **a change of meaning must change the shape** (rename the field), so old files fail to load.

## For you to rule on

- **An entry can land a root under a run still writing old code.** nm1 refused any root on another key, so this opens with commit 3. If every file loads, the root is stamped at once and later
  entries skip the check, so a line the old run then writes in a shape this code refuses is met at a read, not at a landing. `deploy-wait` covers the box; a desk upgraded under a live run is
  not covered. I left it, since the stub says "all load: it stamps the root and goes on". Fix: on another key, the landing also refuses while a job holds spend.
- **"No landing rewrites a ledger" is read off the code, not held by a test:** a landing edits line caches alone (`drop_unloadable_rows`). The bare `since` cursor rests on it.

## Decided in-run

- `land-data --reset` stays and `reset` goes, since a deploy needs the landing. **Lost with it:** resetting one tenant alone, the y/N prompt, sizes in the dry run. Kept: the count per kind of file.
- `reset` also dropped files no row names; `land-data --reset` refuses on them. `update.sh`'s header claimed the first, and is corrected.
- Roadmap: the fork-mint wipe is marked superseded by 12-23, and two "older rows are rebuilt or marked" clauses go, since their steps are deleted.

**Rows closed:** nm1's seven; sp1's `target_prompt_chars`; the three that nm1 and sp1 asked to file (`RoundRemainder`, two reset verbs, the `landing` cursor), never filed; the nit on
`tests/edges/test_reset.py`, whose file is gone. **Rows to file:** none, unless you rule the first item above a row (R18). **Re-tests:** `git grep -n landing_of -- promptpotter` prints nothing.

## Freeze sheet

| | capo | capo-pobb | gepa | levi | potter |
|---|---|---|---|---|---|
| treatment | `d81a038ff6f2f406` | `9865efced1bcd04e` | `85efc2bdc747dc8c` | `e2fce6bc6ac7aa8d` | `e6e1fea6b28eb56d` |
| sp1's | same | same | same | same | `9b2317ec` |
| behaviour key | `d626a8e9a46aa2c8` | `09fb67f3691cb78d` | `cf837ba2aa42cc7c` | `13e96fe625e87fe7` | `b31f54f48d783c70` |

Potter differs from sp1's because lv1c, in ln8, had already moved it (`fbd22e38` → `dda4b8b0`); sp1 was built before that. The four other behaviour keys equal sp1's too.
Estimator `00484e8f5b619349`, unmoved from the base. Landing key `643a9f958f18e707` (base `f0095fdc3984810e`, nm1 `f76a5d3b179fb5c1`). `SERVED_CONTRACT` `d45cd0bd379f9ec6`. `--digests` twice at the tip: equal.

**Open rows that can move a potter or L4 key** (ln8's list, re-read against this ledger; where a row states no key, my reading):
- **R15:** all 3. **R16:** episode hold, a wait knows its own, stall branch, campaign share, bench set-aside, sg2's three (seat's lines, saturation verify, replayed grade).
- **R22:** origin panel after C0. **R27:** a fork is not a whole reply. **R34:** both.
- **R29** (`WORLD`): reply names its asker, replayed turn, wording hashed, sibling order, crossed draw, L1-refused arm, L4 cell cut in flight, stale comment, hand-seated facts.
- **R32:** C1, C2, one fit per look, L4 item 5's terms, `rows_fold`, one level reader, connector `on_error`, halted seed cell, reserved names, non-finite measurand, closed set guessed.
- **R33:** spend knobs, the key's two halves, omittable knob, menu row, structure with no lever, L2's steer (w97c), gold overlap (ov1), two windows.
- **Roadmap:** Window B's items; #94, #95, #96, #97; the `{bench: 100}` cut; prompt-field order; the pin's noise knobs and outer clip; L4 closure items 5, 6, 8, 9. Taken from ln8, not re-derived.
- Landing key only: R01, R07, R08, R24's launch `hop`.

**`git diff --shortstat origin/main HEAD`:** 600 files, +17,606/-39,383.

| package | webapp | tests | scripts | docs | generated | rest (datasets, paper, skills, deploy) |
|---|---|---|---|---|---|---|
| +9,134/-12,194 | +1,060/-1,597 | +790/-10,658 | +953/-383 | +759/-488 | +3,363/-13,841 | +1,547/-222 |
