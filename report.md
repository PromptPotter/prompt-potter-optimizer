# sc6: places 42 to 47, checked each as it stands

Series `f0790afc8` over `60157bdea`. Laid on `arc/sc6` (`9609bd700`); its tree at 47 equals the series' byte for byte. **One fault, at 44; it stands through 46.** 42, 43 and 47 are clean. "By reading" = not reproduced.

## Faults (`faults.json`)

| place | what | cause | change of the plan |
|---|---|---|---|
| 44 `417d491a4` | mypy, `scripts/offline_run.py:1331`: `SkipSearchpointPayload` lacks `candidate_id` | 44 makes the field required; its one caller in the world is mended at 47 | move from 47 to 44, all in `scripts/offline_run.py`: `def _skipped`, its call in `skipping()`, `Measuring` in the `domain.arms` import. **Tried on 44's laid tree: mypy green, ruff check clean** |
| 45 `43be3f136`, 46 `8452b2da2` | the same line | follows from 44 | none of its own |

The skip leg cannot run at 44 to 46 either: the payload is refused for the missing field (by reading).

## Tests at 47

`gate.py --only pytest`: green (48.9 s). `--only vitest`: green (3.8 s). No red test. The offline legs and journeys were not asked for and not run.

## Passing states

- **Script: none with ten lines.** Two lines at 42 (`offline-run.md`'s `rebased/` row, `stable-api.md`'s "Addressable namespace") stand nowhere at 47: long lines edited again at 47 and 46. 43 to 47: zero lines.
- **44 mends 42**: untouched ticks, `permitted` against `options`, a draft widening past a narrowing. 42's CHANGELOG already claims "a steer you did not touch narrows nothing". Move to 42: `pipeline_schema.py` (`_axis`, `_with_axis`, `narrowing_of`), `pipeline_responses.py` (`declared=`), `draft_patch.py`, `launching.py::_narrows`, `node-config.ts::configRows`, `NodeConfigEditor.tsx`, `NodeSurface.tsx`, and their four ledger rows.
- **42 takes out what the series itself laid**: `ReadParams.read_address` (laid at 19, no caller at 41: leave it out of 19); `useCellBindings` (laid at 7, last caller gone at 9: delete at 9); `acked`/`ackedOn` (only set, never read, by 41: delete at 21).
- **42 mends 9**: cycle reads graded by the root cycle's evaluator become the cycle's own (`cycle_reads.py`). Better in 9.
- **44 mends 38**: what `campaign_store.py::filed_nothing` counts, and `money_fold.py::_hold`. Better in 38.
- **46 mends 9**: `teleprompter.py` lays `"scoring"`, a key 9 replaced by `evaluator`. That line belongs in 9.
- **46 mends comments 42 leaves**: `NodePane.tsx` (`liveBlock`), `VerifyAction.tsx` (`verify.py::derive_verify_samples`).

## Another commit's subject

- **46 is typed `docs:` and changes the product**: `embedded_run.py::_filed`, `authored.py::documents_definition`, `sample_measurement.py::node_figures`, `teleprompter.py`, `dspy_module.py`, and `*.patch` in the wheel's package data. Split off `fix(dspy)` (wording below); the package data is a third subject.
- 42: `measuring.py`, `PassStop.said`, `render_pass_graded` → 41. `test_send_hold.py`'s `Principal("system", "system")` → 43, which drops the constant. `state/poll.tsx` → `dashboard.tsx` (about 25 import edits) and code dead since before the series: a refactor of their own. Refusing a read of a deleted campaign: name it in the body.
- 43: `release_notice.py` (the stdio MCP door learns its release) is unsaid, and its ledger row goes only at 47: delete the row at 43.
- 44: `dispatcher.py::filer_outlived` → 8. Job ids without a dash: a commit of its own.
- 45: of its six ledger rows, `EscalationKnobs.couplings` was closed at 16 and `column.unit` at 9: delete them there.
- 47: 33 new ledger rows, the CHANGELOG's opening paragraph and a roadmap line are not the gate's: a `docs:` commit, or named in the body.
- CHANGELOG lines too late: at 43, "a deleted campaign's page says it is gone, and a run started beside…" → 42; at 45, "names each root that was refused or waits" → 23; at 44, "no known price" → 14.
- 43's coupon has no CHANGELOG line of its own, though it is the subject.

## Messages to mend

- 42, body line 2 is false as an absolute: `earned_blocks.py::mine_earned_blocks` averages lifts across campaigns, whatever their formula. → "A scoring lens promises the rounds its fork keeps, and a run's ladder and log never join the grades of two formulas."
- 44, the subject is narrower than the diff. → "fix(runs): a stop, a skip and a limit reach what they name, a run's own fork too"
- 45, the body leaves out half. → add "An operator's arm is read against its parent's own cells, and a lift is served over the subject that grades the read."
- 46 → "docs: every printed example runs as the page shows it" for the pages, and "fix(dspy): a compile lands its program as an evaluator, and says why one ended early" for the code.
- 47, "exact from this commit on" tells of a state before. → "The behaviour keys and the estimator corpus are this tree's."
- 43: true as it stands.

## Faults of the end state

- **`CHANGELOG.md` says "494 commits since `v0.9.2`; the commits carry the detail"** (laid at 47). `git rev-list --count v0.9.2..f0790afc8` is 48. Drop the count, or write the series' own.
- **Two ledger rows went while their own re-test fails**: `read_payload_file` (deleted at 45; it still stands in `commands/cycle_acts.py`) and "Host's refusal imports Accounts' and Control's words" (deleted at 44; `job.py`, `box.py`, `holders.py` still import it). Put them back or say the ruling.
- By reading: `DatasetPickList.tsx` shows the welcome and no mark where an account's only campaign is unreadable and no dataset is listed, against 42's body.
- By reading: `mask/load.py::load_lineage_spine` keeps forks whose ladders restart at different feet, so `select_branch_round` scales over levels that do not compare.
- By reading: `dispatcher.py::filer_outlived` can swallow its caller's cancel; the row "A Ctrl+C can be lost" names it.
- Lost spaces, laid at 42: `states.tsx:117` (`slash:the`), `SubjectFlips.tsx:81` (`FLIP_COLUMNS:readonly`).

Read by: 43, 45 and 46 whole, very long lines cut; 42 and 44 by sub-agents, their main claims re-checked; 47's gate, docs and edge tests read, its larger leg code (`offline_run.py`, `served_leg.py`) by the script only.
