# sc2: commits 15 to 21, each as it will stand

Series `f0790afc8` over `60157bdea`; laid again as `arc/sc2` (`b87d01982`), generated files fresh. `origin/main` is of 2026-12-18.
**Two causes make every fault.** The largest finding is no checker fault: commit 20 lays 307 lines that commit 23 takes out.

## Faults (`faults.json` holds them whole)

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 15 `d258e6a82` | mypy: `lineage_queries.py:44` calls `campaign_cycles()` without its `campaign_id` | 15 makes the argument required in `campaign_store.py::campaign_cycles`; the caller without one is rewritten only in 42 `6cf5570` | the `campaign_store.py` hunk of 15 (3 lines) goes to 42 |
| 16 to 21 | the same mypy error, the only one in each | follows from 15 | none of its own |
| 20 `343a8d5e5` | ruff moved `head_to_head_price.py`: two `from typing import` lines | the plan joined two states of one import | 20 lays `from typing import Literal, NamedTuple` |
| 21 `31f508707` | the same file moved | follows from 20 | none of its own |

- The mypy fault is a crash, not only a type: `_Reads().cycles(...)` raises `TypeError` on `arc/sc2`, so a walk of a cycle's family
  (`cycle_reads.py:429`, `read_params.py:732`) fails. By the history it lasts from 15 up to 42, so later ranges will show it too.
- The cure is tried in a scratch tree, not pushed: with that hunk taken back, mypy is green at 15 and at 21.
- Import of the app, page types, the hook, the build scripts and every subject check: no fault in the range.

## Tests at commit 21 (`b87d01982`)

`gate.py --only pytest` green, `--only vitest` green. No red test. Neither suite notices the crash above.

## Passing states

Lines added in the range (over 25 characters, generated files out, matched by text) that stand nowhere in commit 47: 15: 94, 16: 64, 17: 25,
18: 64, 19: 65, 20: 344, 21: 4. Twelve hunks have ten or more, counted with three lines of context.

**Laid only to be replaced:**
1. **20, taken out by 23 `2a7be15`** (307 of the 344 lines; nine of the twelve hunks: `launching.py` three, `embedded_run.py`, `head_to_head.py`,
   `head_to_head_price.py`, `mint.py`, `cli/commands/launch.py`, `HeadToHeadVerdict.tsx`). 20 brings the start with several roots and keeps the
   head-to-head plan beside it, with adapters between (`_head_to_head_roots`, `_together`, `_mint_ask`, `_mint_layers`, `_named_preview`,
   `_run_each`: absent in 19, gone in 23). Two ways to start one comparison stand for three commits.
   **Plan:** fold 23 into 20. In 21 and 22 it shares 5 and 12 files, mostly small hunks; `campaign_store.py` and `io.py` in 22 need care. Not tried.
   Some lines in these hunks go later instead: `head_to_head_price.py` nine in 39, `HeadToHeadVerdict.tsx` five in 41; those are growth.
2. **19 `ReadParams.read_address`** (`read_params.py`, 10 lines), taken out by 42. Nothing calls it at 19; `application/CLAUDE.md` names it as the printer
   of every address. **Plan:** 19 lays neither the method nor that half-sentence; the docstring of `read_at` drops its name.
3. **19, the host's first sign-in** (`accounts.py::claim_default`, 8 lines), rewritten by 43. See "Another subject".

**Growth, fine:** 15 `workspace.tsx` (42 rewrites the followed run) and 16 `functions.py` (29 extends the field rows). In smaller hunks: 17 by 29 and 35,
18 by 38 and 44.

**A comment or doc a later commit corrects:** 17 adds a probe comment to potter's `CLAUDE.md` that 26 drops, so 17 should not lay it. The export line
in `stable-api.md` that 15 writes gets its missing `?tier=` in 46, so 15 should write it so. No test in the range is laid only to be corrected.

## Belongs to another commit's subject

- **15, ledger:** the five deleted rows on Harbor attempts, unread sends and web-search bills are closed by code in **14** `0ab97f1`. Delete them there.
- **16, changelog:** "The formula language takes more names": `field` and `average` come in 4, `median` in 9, `lift` in 11, `model` and `render` in **12**. Put it in 12.
- **17, changelog:** "What an optimizer elects and stops on": the CAPO, GEPA and LEVI half looks like **11** (LEVI's form changes there; GEPA not checked),
  potter's `crown`, `elects_on`, `cuts_on`, `bound_on` are **16**. Only `earlier_runs` → `transcript_rounds` is 17's.
- **19, changelog:** "`export.json` is version 11" is **6** `dd2edbc` (10 → 11 there). The `trail --json` half stays.
- **19, code:** the reworked lock around the host's first sign-in (`browser_sign_in.py::claim_box`, `claim_default`, `arrive`'s *claiming*) reads as **43** `0a02a2d`. Not tried.
- **20, ledger:** section and row R36 say DONE with a probe of 0; `CLAIM_CAP|_steer` counts 5 until **26** `1ab79aa`. Put them in 26.
  R35 says the head-to-head command, payloads and plan are gone: true from **23**. The fold cures it; else that half goes to 23.

## Messages to mend

- **15**, body: campaign acts still take `campaign_id`. → "Every route, page and command about a cycle takes `<campaign>::<cycle>`, `evidence` and `verify` too."
- **20**, after the fold, body's second line: "The name they share is `campaign_name`; a start with two or more roots is the comparison, and the head-to-head plan, its command and its price route are gone."
- **21**, body: `read` does not serve the page. → "`show-run` serves the page to a host that can draw it, `read` answers what the page asks, and every browser read goes through one door."
- 16, 17, 18, 19: subject and body fit the diff; I found nothing false in them.

## The end state

One small slip, laid by 15 and still in 47: `domain/read_inputs.py:80` serves "a `~`.Matched on", a space missing after the full stop.
