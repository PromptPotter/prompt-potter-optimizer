# ar2: what the release left behind in the web app, scripts, tests and deploy

Base `76013c8b8`, tip `53df6607c`: 53 files, +82 / −321 (net −239). `promptpotter/` untouched.
The base is no ancestor of `origin/release/next`, as wave-9 allows for its own base.

| Commit | Residue taken out | Traces to | + / − |
|---|---|---|---|
| `16bbca704` | nine selectors no element carries, a gap on an undefined token | not traced | 1 / 19 |
| `ca07a77d2` | seven helpers and seven icons nothing imports | `c06dc15fa`, `cd194af15` for part | 1 / 117 |
| `98d6ae73d` | props and fields nobody passes or reads | `f5aa73625` for `acked` | 12 / 55 |
| `f80158c45` | test-helper parameters no fact passes; no assertion or case changed | not traced | 34 / 67 |
| `8105f8da2` | docs called `DATA_DIR` optional; the scripts refuse it unset | not traced | 5 / 7 |
| `c052d4299` | comments naming symbols that are gone | several renames | 10 / 11 |
| `60c4e9c77` | comments that tell history | several | 13 / 35 |
| `55670b390` | `OIDC_CALLBACK_PATH`, which nothing reads | before the shallow history | 0 / 4 |
| `53df6607c` | six comments on a page that polls | the feed, `5e5075793` nearest | 6 / 6 |

Net by place: webapp −177, tests −33, deploy −21, root settings, one script and one skill −8. Two comment lines moved in holdout
files (`offline_world.py`, `served_leg.py`); no assertion, leg or knob. No test added, no fact lost.

**Proof.** `gate.py --changed` ran on two batches (after the web commits, then at `60c4e9c77`), not once a commit:
green both times. At the tip `--py --web --against` the base: 32 checks green, every leg unmoved. `test_lines` reads
16,808 under a ceiling of 16,841; the ceiling is left for the join.

**Read.** Every subject. The bodies of the 147 commits whose message says removed, renamed, moved or replaced were
read (long lines cut), and the names they retired were searched for in my half. The other ~200 were judged by subject,
a few by body. `served field nothing draws` rests on the gate's `_READ_UNSEEN` and one reading, not a full census.

## Holds, for a judgment
- `lib/state/poll.tsx` (`DashboardPoll`) no longer polls. The rename touches about 24 importers, some in `jw1`/`wk1` files.
- `update.sh` `close_admission` / `reopen_admission`, a README sentence and `potter-release/SKILL.md` ~109 serve a
  running 0.9.1, while the README sends 0.9.1 to v0.9.2 first. Removing them changes a deploy; not tried here.
- `useIngestFlow.ts:433` cites `commands.ts::acked`, which is gone (repair chain's file).
- `dashboard-pipeline.css:114` names `maxCols`, found in no code (repair chain's file).
- `application/optimizers/race.py:342` names `p_better`, defined nowhere (`ar1`'s half).
- `CampaignPipelineResponse.cell_bindings` has no web reader now; `cell_effect_sd` and `subject_effect_sd` in
  `evidence/comparison.py` had none in the files searched (`f993fa2ee` files a row on such fields).
- `RowGroup.open` (DataTable) and `rows` of `tests/world.py::vanished` are never passed; left in place.
