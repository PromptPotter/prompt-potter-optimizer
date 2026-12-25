# ln30: six chains joined on sl1, and the readers' findings mended

Base `11e2129c3` (`arc/sl1`), tip `74877d51f` (`arc/ln30`), 85 commits, no merge.
**`release/next` had not moved (`2f30c5239`) when this was pushed, so the gate is against sl1 and the replay over fx10 and fx11 is still owed.** Both arcs now stand; a trial merge conflicts in hand-written code at:
- fx10: `mint.py`, `sample_measurement.py`, `cell_bindings.py`, `fitness_fold.py`.
- fx11: `dispatcher.py`, `head_to_head.py`, `evidence/read.py`, `evidence/CLAUDE.md`, `reaper.py`, `measurement_log.py`.
- Both: the ledger, landing key, served contract, `complexity_ledger.py`, generated types. fx11 also: changelog, OpenAPI, behaviour keys.

## Joined
ln28, ms1, kc1, se1, ln29, fx9, in that order; nothing left out. ms1's two tidying commits are folded into its second.

## Mends, each reproduced first
| finding | commit | before -> after |
|---|---|---|
| rv4 2, 3 | `0af8b3019` | relaunch admits 6 cells, a fork 10 -> 6 and 6; $0.40 left of the reserve -> $2.20. `past_drawn` is gone |
| rv4 5 | `eae24310b` | one grader on your key, one on the host's, reserve $0.005: refused -> held $0.011 on yours, $0.00014 on the host's |
| rv5 1 | `e86b507c3` | gain, `gain` part, error reduction, log ratio over the origin: refused -> run. `float(predicted)`, alone, over the origin, after a gain or in a branch: refused |
| rv5 4 | `76516aad4` | `lable` on 24 of 24 rows, `label` missing on 8 of 24: ran -> refused, naming rows |
- rv5 1: an unmeasured origin is read twice, with values far apart and in opposite order; a start is refused only where both readings raise. A formula that raises at both for the origin's sake alone would still be refused. The error reduction and log ratio need `clamp(...)`, asked by an older check.
- rv5 4: a grader called behind a condition is not checked for a missing field, since the condition may pick the field the row holds.

## Across the parts
One DSPy door; `price_capped_on` and the old judge patch are gone; a scan of names and style classes finds nothing the join left unread.

## Moved legs (`equals-main`, the gate's one red check; 31 of 32 are green)
Measured in stages, each against the one before:
- **ln28 + ms1** (24 of 122): 10 `capo`, `controlled/arm-capo`, `controlled/lone`, `controlled-bare/arm-capo`, `gepa/worse-arm`, `potter/every-judge`, `potter/graded-fitness-resumed`; 4 new, 4 gone. The new `potter/graders-capped` pair holds ms1's move, which its own report shows.
- **kc1**: all 118. Cell keys move, and with them seeded draws, some orders and elections.
- **se1, ln29, fx9**: `potter/web-priced` alone, se1's. **My mends**: none, 118 of 118 unmoved.

## Keys
- Behaviour: capo `6ba7b8f7a75a1b71`, capo-pobb `b7d912ee05e10107`, gepa `526ad53a81a618ea`, levi `77288ac85a394b57`, potter `0db5bfc42b642c01`; estimator `e1edb4adf45371c2`.
- Treatment: capo `bfe1638b8fb920d0`, capo-pobb `43a7cf3b9e2c3277`, gepa `4df2dfc1888f9a77`, levi `65a9712bb330e6ab`, potter `a7ab97766f5bbf80`.
- The landing key moves (record table `0d8b87f4b7d24a05`): run data needs the operator's reset. No migration written.

## Pictures
18, base and tip, each tree over runs it laid itself: 3 equal, 15 differ. I looked at 6 of the 15 (answer, compare, steer-start and scoring at 1440; compare and steer-start at 390): same layout; ids, clocks, scroll by a pixel or more, and figures from the newly laid runs differ (`behavior_pass_rate` 0.89 / 0.83, spend $0.0224 / $0.0227). The other 9 I know by pixel count alone.

## Hunks to look at
- `webapp/components/ingest/IngestConversation.tsx`: sl1's proposals and ln29's hooks, merged by hand.
- `datasets/draft_build.py`: ln28's per-field proposal with sl1's `field`.
- `spend_book.py`: `_room`, `_past_cells`, `holds` take sends with their payers.
- Holdout: only the chains' own hunks, none of mine.
- `test_host_coupon.py`: its setup now bills the earlier send under the job's hold. One fact deleted, with the mechanism it pinned.

## Lines against the base, generated files apart
- `promptpotter/` +1375 -907, `webapp/` +1099 -2211, `tests/` +72 -84, `scripts/` +239 -67.
- `package_lines` 112859 -> 113327 (mends +8); `test_lines` 16915 -> 16892; `test_facts` 232 -> 232. Ceilings raised: `package_lines`, `p_reads` 282.

## Rows
**Filed:** R16 two (ms1), R29 one (se1), R24 one (Steer & fork's first press; cause by reading). **Closed:** R30, a leg's kill on Windows. **Not filed**, fx9's: `--set config.optimization.budget.usd=null` is accepted and changes nothing.
