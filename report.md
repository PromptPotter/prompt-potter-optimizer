# sl1: the scoring sliders and the pick list come back, and six places read as well as in v0.9.2

Branch `arc/sl1`, six commits on `2f30c5239`, all seven rows fixed. Sample data only, no paid call. Before and after: `pictures.html` beside this file.

| Row | Commit | What it does now |
|---|---|---|
| 1 scoring step, 2 other criterion on a run and a pin | `c37aa11b` | sliders and pick list as in v0.9.2, writing the one `evaluator:` map through served templates |
| 3 duplicate | `afa4b5c9` | the run keeps its name; the heading is the first run's name (letters, digits, `-` and `_` only; if taken, the act's hash follows it) |
| 4 round waiting for drafts | `2b4e2962` | "Measure the drafts" stands above the list and stays in view; edits in the Leader's words |
| 5 limit too small | `27505faa` | said once, above Start |
| 6 Data step | `8084cc7e` | closed where a proposal answers it, open where a question of its own has none |
| 7 Leader subject | `11e2129c` | label at once (C0, C4.2); a long name is cut inside its column |

**Before landing**
- The landing key moves `86077977bc698602` → `ebb12f06ada32bf4` (`resolve-origin` and `draft`, row 6: a raised question names its field). A data root holding a filed origin answer or an open draft written before does not load and needs `land-data --reset`. v0.9.2's key (`32e6e59479390a39`) already differed from the base's.
- Differs from v0.9.2 on purpose: an unmoved slider stands at 0 with "0" (was the middle, blank), because no factor in the text is weight 0. The typed example stands below its field.
- Not touched: one or several new runs started without a campaign name still get `campaign-<hash>`.

**Proof**
- Full gate `--py --web --against 2f30c5239` at the tip: **31 of 32 checks green, `equals-main` red.** In every leg that files a trace, decisions and requests are unmoved. One derived file moves, `readout.log`: its line "(edits llm_only.instruction, …)" now reads "(edits Instructions, …)".
- Why: row 4's words are made in `domain/opt_search_point.py::edits_text`, which the terminal reads too; keeping the old terminal words would take a second wording function. All 2,126 changed lines of the 302 moved files are that line; no other derived file moves.
- `offline_run.py --digests`: the same at base and tip.
- Kit, light and dark, against the base: only the start form (`ask*`) and the compare table (`compare`) change. All else differs no more than the base does from a second run of itself (moving dots, live runs, half a pixel in `steer-start`).
- Every place looked at before and after, 1440 and 390 px, light and dark.

**Net lines by kind** (added/removed): package +171/-51 · web hand-written +631/-89 (27 of them the one vitest) · web generated +77/-52 · docs and CHANGELOG +4/-4 · `openapi.generated.json` +130 · scripts +3/-3. Surface ledger ceilings raised with the reason in each commit body.

**For `ln29`, web files touched** (`webapp/`)
- `CLAUDE.md`; `app/styles/domains/`: `chat.css`, `scoring.css`, `searchpoint.css`
- `components/`: `candidates/{CandidatesPane,CandidatesToolbar,FitnessRankSummary}`, `chat/LiveSegment`, `criterion/Criterion` (rewritten), `ingest/{IngestConversation,RootsEditor,SchemaFields,SetupStep}`, `ingest/ScoringSection` (new), `searchpoint/{LeaderRoster,PinMask}`, `shell/masthead/RunMasthead`, `ui/icons`
- `lib/`: `api/types.generated.ts`, `derivations/{index,setup-step}`, `derivations/criterion-text` (new, with its test), `hooks/{useConnector,useLeaderEvidence}`, `state/scoring-mask`, `terms`
- Symbols new: `LensEditor`, `ScoringSection`, `scoringAnswer`, `Weighable`, `Weights`, `weighables`, `writeWeights`, `readWeights`, `useWeighables`, `partText`, `RosterEntry.label`, seven icons (`IconWarning` to `IconCirclePlus`). `CriterionLine` and `Criterion` take other props. No web symbol moved; in Python `root_name` moved from `application/hierarchy_listing.py` to `application/initialization/roots.py`.
