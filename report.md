# hh1: an offered pass grades as its roots did; roots weighed at their origins get a verdict

Base `e6aa9a9d`, branch `arc/hh1`, two commits, no paid call. Both findings reproduced at the base.

## Finding 2: `9b644600` fix(compare): roots weighed at their own origins get a verdict
- Red: `needs_rows | short and long were graded by different evaluators`, 2 offers.
- Green: `verdict | long over short +0.0 pts [-30.8, +30.8] on 10 held-out rows ... Controlled. | offers 0`.
- Root taken instead of the proposed one: start and read both compare the evaluator **as declared** (`Resolution.grading_id`), not the fitness part's id. The fitness id alone would admit the root `root-refused-alike` must refuse (same fitness, other objective) and call two searches on different objectives controlled.
- The weighted objective: `evidence` under a metric reading it serves the second root no value, lists it in `unread_subjects` and says why; the head-to-head stands.
- A fitness that itself reads its origin's rows is refused at the start (`root_off_bench_set`), before money.

## Finding 1: `deb6db2b` fix(compare): an offered pass grades by its roots' own criterion
- Red: press 0 and 1 carry no `campaign_config`; the pass ran `label_match`, its roots `em_match`.
- Green: `evaluator equal: True graded_parts equal: True` for both roots; also with `graded_parts` moved.
- One rule, `mint.py::act_declares`: all a campaign block declares, less what each root brings and what the act sends beside it. Sent only where the dataset's own differs; a campaign equal to its dataset gets the same command as before.
- Covers matcher, parts, split tolerance, stopping, clamps, `panel_gate`, origin budget. Models already travel with each root. `fixed_answers` belongs to the dataset, so no start can send it.

## Gate
- `--changed` green at each commit. Full `--py --web --against e6aa9a9d`: 32 checks, 31 green, `equals-main` red on one named move.
- The move: `potter/joined-needs-rows`, its two carried stand-ins. Its roots declare `sp_budget_origin: 14`, the dataset 40; the offered pass now measures 14 origin cells, as its roots did. Every other leg UNMOVED; `journeys` green.
- `--digests`: all equal the base's. No file of the holdout touched.
- `test_lines`, `test_facts` unchanged. No test added: the shared rule and that leg hold it.
- `package_lines` ceiling 113164 -> 113224 (base counts 113167): both growths are the fixes' substance.

## Decided in the run
- `BenchSet.evaluator_id` keeps its name though it now holds the grading id: a rename regenerates `webapp/` types, which `sl2` holds.
- Roots that differ among themselves are offered the oldest standing root's declaration.
- No CHANGELOG line: comparisons are new in this release.

## For the lander
- A terminal prints `--config FILE` and says what FILE holds, but no verb writes that file; the press (web app, API, host) carries it whole. One row, if wanted: a verb that writes a campaign's declared block.
