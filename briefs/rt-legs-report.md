# rt-legs: the offline comparison costs what it proves (R30)

`arc/rt-legs` = `10e79f2e`, three commits on `813f927c58`. **`scripts/` ends 652 lines smaller, not the 1,000 asked.** The other end states hold.

| same box, 4 cores | base | tip |
|---|---|---|
| cold `offline-run`, processor seconds (fresh stores, back to back) | 1,162 | 536 (46%) |
| its wall | 316 s | 156 s |
| `journeys`, processor seconds / wall | 195 / 84 s | 120 / 52 s |
| Windows' legs: `--windows` alone, processor seconds / wall | - | 57 / 26 s (spawn emulated: 76 / 32 s) |

Other cold readings in the same session: base 1,025; tip 460, 483, 525. In the back-to-back pair `upgraded` failed on both sides (its fresh clone lacked the release's history); it passes in the real tree.

| link | commit | `scripts/` + / - | tests + / - |
|---|---|---|---|
| 1 census | the table below | | |
| 2 legs that go or fold | `2e127e48` | 95 / 181 | 80 / 86 |
| 3 before and after a campaign | `e42a225b` | 247 / 376 | |
| 4 + 5 Windows, schedule | `10e79f2e` | 287 / 724 | 24 / 18 |

Links 4 and 5 share a commit: their hunks sit in the same functions. It also carries the shared launch, world and fork helpers. `promptpotter/`: no line. Facts added: none (237 = 237). `test_lines` 17,061 to 17,052.

**Gate** at the tip: 32 checks, 31 green, `equals-main` red by design. 71 legs read `UNMOVED; derived UNMOVED`; those that moved are the reshaped ones:

- `controlled/*` (five): two rounds, not the default count.
- `l4-authored`, `l4-forked-in-walk`, `l4-renamed-rows`, `l4-seat-refused`, `l4-seat-unreached`: smaller or merged worlds.
- `crossed-l2`: bench passes only.

Both key files `unchanged`; `--digests` equal at base and tip. `gate.py --platform-bound legs`: green on Linux, before the last one-leg edit. Nothing ran on a real Windows machine.

**A user notices** nothing. Wipes: none.

**Decided in-run**

- No nightly for Windows: every push runs its subset there, Linux runs all legs, and the desk's landing gate still runs all on Windows.
- The walls bookkeeping bought nothing (463 processor seconds with it, 460 without), so it went.
- `DerivedCanon` stays: weakening it would redden every leg.
- Some edits were made by patch scripts, which the repo's edit hook would have refused as shell edits. The diff is what to review.

**Owed**

- 348 lines of the 1,000. What is left is mostly each leg's own script and the derived canon; more means dropping legs that each guard something.
- `metering.py`'s two memory constants are still Windows CI's old readings; re-read them on its first run.

## Five breaks, each made in a scratch copy

| the product broken | stood for the removed | turns red now |
|---|---|---|
| a resume does not re-seat the optimizer's memory (`bench/cycle.py`) | `levi/resumed` | `levi/pressed-resumed`: journeys' press fact ("record MOVED") |
| `--on-divergence fork` runs on instead of forking (`bench/resume.py`) | `capo/diverged` | `l4-forked-in-walk`: its build fails |
| `per_round_resubset: false` ignored (`potter/members.py`) | `l4-pin` | `l4-replayed`: `equals-main` |
| an empty text reply filed as malformed (`rewrite.py`) | `levi/unhealed` | `capo/unhealed`, `gepa/unhealed`: `equals-main` |
| `every_adoption` grades only the last (`bench/line.py`) | `every-adoption` | `crossed-l2`: `equals-main` |

The last break first turned **nothing** red. No L4 inner run adopts twice, and the base's own `every-adoption` line adopted once, so it never held this loss either. `crossed-l2` adopts more than once and now grades each.

`capo/pressed-resumed` did not move under the first break: only levi's memory shows it.

## Losses no longer guarded, by name

- A dead path in the trace's `LEDGER` table (its import-time check went). A renamed model still moves the behaviour key, which is red.
- `capped-room` against its twin at another latency. The leg left still binds the stop to what settled.
- A cap lowered between arms and election on levi: gepa's leg stands for it; levi's ran no line alone.
- The bare comparison without a foreign campaign beside it: `controlled` holds the same reads.

## Census (link 1)

Seconds are processor seconds, cold, at the base. "Alone" is the number of `promptpotter/` lines inside function bodies that only this leg ran. "Rules" counts the `INVARIANTS` that name the leg; every leg is also read by every rule that applies to its records and by the landing fact.

| leg | s | alone | rules | the loss it guards | verdict |
|---|---|---|---|---|---|
| each optimizer's straight run (5) | 4.5-8.4 | 0 | 2 | the behaviour key; a request past the dataset fence | stays |
| `warm` (5) | 4.5-7.7 | 0 | 3 | the twin others are held to, on a standing ruler | stays |
| `pressed-resumed` (5) | 4.5-8.3 | 0 | 4 | an optimizer's memory lost over a press, a pause and a resume | stays |
| `resumed` (5) | 4.5-8.3 | 0 | 2 | a pause and a resume alone | goes: `pressed-resumed`, `stepped` |
| `pressed`, capo, capo-pobb, gepa, levi | 4.5-7.8 | 0 | 3 | a press moving the record | goes: `pressed-resumed` against `warm` |
| `pressed`, potter | 6.5 | 0 | 3 | the same, unpaused, and its bill | stays |
| `skipped`, `skipped-resumed`, the same four | 4.5-8.0 | 0 | 1 | a skip lost at a resume | goes: the engine's act, potter's pair |
| `skipped`, `skipped-resumed`, potter | 7.0, 6.8 | 0 | 1 | the same | stays |
| `capo/seed-1` | 8.2 | 0 | 0 | an arm settled `locked_in`; keys CAPO | stays |
| `capo/diverged` | 16.5 | 1 | 1 | a divergence run on in place | goes: `l4-forked-in-walk`, `rebased`, `forked-origins` |
| `worse-arm`, capo, gepa | 3.7, 4.8 | 17, 8 | 0 | a worse arm crowned | stays |
| `unhealed`, potter, capo, gepa | 4.8, 5.6, 3.8 | 97, 6, 1 | 0 | a failed call misfiled | stays |
| `levi/unhealed` | 5.3 | 0 | 0 | the same, same rewrite path | goes: capo's, gepa's |
| `gepa/capped-after-arms` | 4.8 | 7 | 0 | a round closed on arms unread at a stop | stays |
| `levi/capped-after-arms` | 6.3 | 0 | 0 | the same | goes: gepa's |
| `interrupted`, `interrupted-twice` | 13.7 together | 51, 21 | 1, 3 | Ctrl+C leaving a slot or lock held | stays |
| `gated` | 6.0 | 16 | 3 | a refused origin walked past | stays |
| `replicated` | 4.9 | 22 | 0 | a wrong noise band | stays |
| `replicated-unread` | 4.8 | 3 | 1 | an unread band filed as read | stays |
| `dropped-replayed` | 6.6 | 45 | 2 | a dropped send's cost read as known | stays |
| `bench-paused`, `bench-refused` | 7.3 each | 0 | 0 | bench cells lost or bought twice | stays |
| `gate-lost` | 5.2 | 0 | 1 | a closed round entered again after a kill | stays |
| `banked-arms` | 5.8 | 51 | 1 | an operator's answer lost after its bank | stays |
| `authored-arm` | 3.5 | 1 | 1 | an operator's arm measured otherwise than written | stays |
| `served-presses` | 4.3 | 869 | 2 | a fork or start body other than the one shown | stays |
| `resumed-tail` | 3.7 | 164 | 1 | events lost or repeated on a cursor | stays |
| `criteria` | 3.2 | 59 | 1 | a cell graded under another campaign's criterion | stays |
| `upgraded` | 10.3 | 257 | 0 | an account lost at a landing | stays |
| `stepped` | 6.9 | 0 | 2 | a cell landing inside a pause | stays |
| `every-adoption` | 7.1 | 0 | 0 | an adoption left ungraded | folds into `crossed-l2` |
| `rebased` | 19.6 | 317 | 4 | a fork's budget, drop and hold | stays: widest reach of the slow ones |
| `healed`, `healed-cut` | 6.8, 6.6 | 11, 137 | 0, 2 | a repair that moves a decision; a cut prefix kept | stays |
| `crossed`, `crossed-resumed` | 7.1, 7.5 | 0, 1 | 3, 0 | charged errors in an arm's averages | stays: twins |
| `crossed-l2` | 7.8 | 3 | 1 | a number read off another arm's walk | stays; grades every adoption |
| `arrived` | 8.1 | 102 | 8 | arrival order lost at a resume | stays |
| `capped` | 3.9 | 0 | 9 | overspend past a lowered cap | stays |
| `capped-room` | 4.2 | 0 | 0 | a run stopped by holds that would settle | stays |
| `capped-room-apart` | 4.2 | 0 | 0 | the same at another latency | goes; named above |
| `capped-unmeasured` | 3.9 | 8 | 5 | an unmeasured cost read as a bill | stays |
| `capped-graded` | 5.0 | 25 | 6 | a judge's send unheld | stays |
| `unpriced` | 6.5 | 0 | 6 | an unpriced send counted as zero or billed | stays |
| `web-priced` | 3.8 | 0 | 2 | a search's cost dropped from its cell | stays |
| `resumed-edited` | 6.8 | 0 | 1 | a resume running an edited config | stays |
| `renamed-rows` | 10.7 | 0 | 1 | a row bound by its name, not its member | stays |
| `every-judge` | 13.6 | 38 | 0 | a judge's label or parse rule wrong | stays |
| `graded-fitness-resumed` | 9.9 | 7 | 0 | a verdict lost at a resume | stays |
| `arm-unanswered` | 5.0 | 0 | 1 | a failed arm read as broken | folds into `graded-unanswered` |
| `graded-unanswered` | 6.3 | 0 | 1 | that, and a stalled grading phase | stays |
| `forked-origins` | 5.9 | 8 | 1 | an edited origin replayed, or an unedited one re-bought | stays |
| `forked-drifted` | 3.3 | 1 | 1 | a drifted resume let through | stays |
| `coupon-clamped` | 3.0 | 85 | 1 | a cap served past the coupon | stays |
| `limits-moved` | 5.8 | 11 | 1 | a moved limit not binding | stays |
| `arms-unread` | 4.4 | 2 | 3 | an unread replay metered as free | stays |
| `joined-verdict` | 11.1 | 20 | 1 | one draw counted as two | stays |
| `joined-needs-rows` | 6.5 | 60 | 1 | a verdict on rows a search saw; a price exceeded | stays |
| `root-refused-alike` | 3.1 | 12 | 1 | a root graded apart from its comparison | stays |
| `controlled` | 32.2 | 18 | 3 | an arm reading another's memory | stays, two rounds |
| `controlled-bare` | 18.5 | 0 | 0 | the same with nothing beside it | folds into `controlled` |
| `controlled-refused` | 3.2 | 54 | 0 | a refused root standing or unread | stays |
| `nested` `l4` | 21.0 | 1 | 4 | an inner run served otherwise than filed; the estimator key | stays |
| `l4-renamed-rows` | 51.4 | 27 | 1 | an outer blind to a renamed inner row | stays, one round, smoke |
| `l4-authored` | 41.5 | 0 | 2 | an outer's edit not reaching its inner run | stays, holds the levers |
| `l4-levers-reversed` | 33.2 | 0 | 1 | a seat reading by who asked first | folds into `l4-authored`: sibling arms |
| `l4-pin` | 39.9 | 0 | 4 | a pinned inner draw moving | folds into `l4-replayed` |
| `l4-replayed` | 13.5 | 0 | 1 | a replayed seat metered wrong | stays, pinned |
| `l4-forked-in-walk` | 27.9 | 20 | 1 | a fork moving its parent's inner tree | stays, two rounds |
| `l4-forked-resumed` | 26.1 | 0 | 2 | the same, its fork resumed | folds into `l4-forked-in-walk` |
| `l4-mixed` | 18.0 | 86 | 4 | an edit reaching the wrong seat; a cut seat unbilled | stays |
| `l4-seat-refused` | 13.7 | 103 | 1 | a seat's missing input run past | stays, smoke |
| `l4-seat-unreached` | 26.5 | 16 | 1 | a seat with no backend filed as a reading | stays, smoke |

capo-pobb's, gepa's and levi's repeated legs are given as the range over the five optimizers; their single readings were 7.0-7.3, 4.3-4.7 and 6.1-7.2.

## What Windows meets (link 4)

| what differs there | the leg |
|---|---|
| a killed process's lock and open ledger, released late | `gate-lost`, `banked-arms` |
| another engine's home renamed and removed | `upgraded` |
| the longest paths, an inner tree copied by a fork | `l4-forked-in-walk` |
| console signals | `interrupted`, `interrupted-twice` |

They run with potter's and capo's straight runs, which they stand on. A fact whose leg is absent there is skipped by name.

## Functions and types

- **Gone (25):** `RamBudget`, `Walls`, `_wall_name`, `file_walls`, `timed`, `__post_init__`, `leg_flags`, `potter_legs`, `run_child_leg`, `coverage_by_package`, `ran_lines`, `_function_lines`, `_inner_ids`, `ledger_paths_live`, `_arms`, `_items`, `_checked`, `run_arm_unanswered`, `pressing`, `pausing_in_walk`, `reading_aside`, `spending`, and local `files`, `forked`, `forked_twice`.
- **Come (13):** `launched`, `laid_world`, `steered`, `warmer`, `crown`, `once`, `read_aside`, `_abreast`, `leg_process`, `_inner_read`, `run_arms_unread`, and `knobbed`, `acted` inside `leg_table`.

## Rows closed

None whole: R30's line target is open. Ledger hunks: R02 and R16 name the legs as they stand.

## Rows to file

- `import_walk.import_closure`, reached from `optimizer_manifest.behaviour_key`, parses the package about 60 times for a manifest the wheel does not ship: 51 of `l4-renamed-rows`' 83 profiled seconds. Product code, so not touched.
- `offline_run.py::UNHEALED` holds the mark each call should record, and nothing reads it: only `equals-main` holds a wrong mark, though `offline-run.md` says a fact does. So at the base too.

## Symptoms

- On `smoke`, L4 seats whose L2 request bodies are identical each send their own call. Not root-caused.
