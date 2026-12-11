# Standpoint 2026-12-11 — unbiased read of `529c5856a..a9ba1b3a6` (23 commits)

Read on the worktree `pp-land` at `a9ba1b3a6`. Static read plus git plumbing; no test, gate or paid call was run.
Paths are under `promptpotter/` unless they start with `docs/`, `tests/` or `scripts/`. "steps.py" is
`application/maintenance/steps.py`.

## Findings, most severe first

### 1. window-c renames and adds potter knobs but its step never touches a manifest shadow — the landing refuses
- **Commit:** `8a8925e17` (step `b8dc6f35 → 973c27ee`, `_window_c`).
- **Where:** steps.py:1329-1342 (`_races_name_their_statistic` walks `campaign.json`, `commands.jsonl`, drafts and
  `cycle_events.jsonl` only). The knob models: `application/optimizers/race.py:652` (`stops_on`, a `Field` with no
  default, replaces `epsilon_stop`), `application/optimizers/potter/knobs.py:218` (`pool_parent`, no default, new).
  Unknown keys are forbidden (`domain/strict_model.py:11`). Shipped manifest diff:
  `assets/optimizers/potter/pipeline.yaml` `-epsilon_stop: true`, `+stops_on: p_best`, `+pool_parent: false`.
- **Defect:** an install's shadow `optimizers/potter/pipeline.yaml` is a SURVIVOR row
  (`infrastructure/data_root.py:152`, `OPTIMIZER_SHADOW`) and has existed since before tonight
  (`optimizer_manifest.py:718` at `529c5856a`). Every potter shadow the leaving key wrote holds `epsilon_stop` (now
  a forbidden key) and lacks the two required knobs. The step translates neither.
- **Scenario:** a home holding a potter shadow (the operator's edited copy of potter's manifest) lands from
  `b8dc6f35` or older. The walk passes; the proof reads the shadow through its own reader
  (`landing.py:478` `_shadow_why` → `check_treatment`), finds it unloadable, and an unloadable survivor refuses the
  landing (`landing.py:274`, `:294`). The hint says "run the release that wrote it", which does not help.
  The desk dry run could not see this: the desk home has no `optimizers/` directory.
- **Why it is a sibling of tonight's known failure:** `5b17b7b98` was written for exactly this class ("a required knob
  added to a shipped member stranded an install's manifest shadow") and `10ea7c5f6` translates shadows for `bar` /
  `thresholds` one step later. window-c, one step earlier, was not revisited.
- **Root fix:** `_window_c` carries each `optimizers/*/pipeline.yaml` by line: `epsilon_stop: true|false` becomes
  `stops_on: p_best|off` in place, and `pool_parent: false` is inserted under `paired_election`'s `config`.

### 2. key-window-2 is three moves in one step, and two of them cannot be walked twice
- **Commit:** `10ea7c5f6`. **Where:** steps.py:1434-1457, 1512-1523, 1526-1531; stamping at `landing.py:654-658`
  (one stamp per step, after it).
- **Defect:** a walk on the root that is killed inside the step re-runs it whole. On the second run
  `_rows_name_their_member` inserts a second `member:` line under every row, and a second `member_data` block
  under the two rewrites. The YAML loader keeps the last of two equal keys (`infrastructure/store/io.py:745`; no
  duplicate check anywhere under `infrastructure/store`), so the equality guard at line 1452 passes and the doubled
  file is written and counted as carried, silently. `_fork_edges_are_the_mints` refuses every fork mint already
  carried as "names no arm it branches from" (line 1518). The gate translator alone repeats cleanly.
- **Scenario:** the box is killed (OOM, a restart) after the proof and during the root walk of this step, with a
  shadow and two forked cycles on disk: the shadow gains doubled lines, and the next entry refuses the landing on
  the first carried fork with a wrong reason and no way forward but a hand edit. The window-c and box-lines
  translators are safe to repeat; this one is not.
- **Root fix:** each translator passes a file already in the shape it enters (a row holding `member`, a mint holding
  `from_candidate`). Older steps share the weakness (`_stall_is_the_elections`, line 1264); the wider root is a
  stamp per file or a walk that swaps the clone in.

### 3. The gate step refuses manifest shapes the leaving key read
- **Commit:** `10ea7c5f6`. **Where:** steps.py:1462 (`_GATE_CONFIG` matches only `config: {}` with nothing after it),
  1496-1504; `domain/pipeline_manifest.py:57` (`config` defaults to an empty call, so a row may omit it).
- **Defect:** a gepa shadow whose `minibatch_gate` row omits `config`, or writes `config: {}  # note`, loaded under
  `973c27ee` and is refused here. The test comment (`tests/edges/test_landing_steps.py:352`) covers only a block,
  "which the key it leaves could not have read"; these two it could.
- **Scenario:** an operator trimmed the empty `config: {}` line from a gepa shadow: the landing refuses, named.
- **Root fix:** where the row holds no `config` key, append the block after the row's last line; match a trailing
  comment. Same for `_naming_members` when `type:` is the file's last line with no newline (`_ROW_KEY`, line 1404,
  demands an end of line).

### 4. `_window_c` has no fact of its own
- **Commit:** `8a8925e17`. **Where:** `tests/edges/test_landing_steps.py` — `_WINDOW` (line 298) is key-window-2 and
  `_BOX_LINES` (line 387) is box-lines; nothing names `b8dc6f35`. The only cover is the v0.9.1 whole walk
  (line 83), a `rounds=0` campaign: no `round_winner` decision, no `epsilon_stop` overlay, no `vs_previous_pick`.
  No script under `scripts/` lands a leg home through pending steps (grep for `land(`, `steps_from`, `land-data`).
- **Defect:** the three translators of window-c (`_CrownedOn` past round 0 and across a fork, `_stops_on`, the
  previous-pick drop) rest on the desk dry run, over a home whose run data was wiped on 12-09.
- **Root fix:** one fact per move, built as the leaving key wrote it (a two-round potter ledger with a fork; an
  overlay holding `epsilon_stop: false` in a campaign, a command, a draft and a mint stamp; a potter shadow).

### 5. A past round crowned on `sign_test` changes its reported advance after the landing
- **Commit:** `8a8925e17`.
- **Where:** steps.py:1286-1297 (`_CrownedOn.mended` fills `election.crowned_on` from the round's `bar.statistic`);
  `domain/round_ending.py:133` (`crowned_on in CONFIDENCE_CROWNS → ADVANCED`); `domain/round.py:88` (the `stall` is
  filed at the close, from the advance as it was then).
- **Defect:** `advance` is derived at read, `stall` is filed. Before tonight a round crowned on `sign_test` whose
  crown interval did not clear read NOT_SEPARATED and counted a stall. The step stamps `crowned_on: sign_test` on that
  old close, so today's rule reads it ADVANCED while its filed `stall` still counts it as not separated.
- **Reach:** shipped potter crowns on `paired_point` (`assets/optimizers/potter/pipeline.yaml:133`), so only a
  campaign whose overlay set `crown: sign_test` is touched. For that campaign `run_standing.py:138`
  (`rounds_to_separable`) and `:347` (`advanced`) report a number its run never declared, and the optimizer prompt's
  panel line (`potter/dispatch/injections/panels.py:194`) disagrees with the stall beside it: a relabel of history,
  against architecture §0.
- **Root fix:** file the advance on the close (the step writes the advance the old rule gave; new closes write
  theirs), so a rule change never re-reads a paid round.

### 6. Small ones in `_window_c`
- steps.py:1296 and 1324 index without a guard (`line["election"]["crowned_on"]`, `_STOPS_ON[value]`); a miss is a
  traceback naming no file, since `walk_steps` catches `StepRefusedError` alone (`landing.py:659`). I found no
  writer of a null election or a non-bool switch, so this is form, not a known failure.
- steps.py:1334 and 258 re-dump `campaign.json` and drafts with `json.dumps(doc, indent=2)`; the store writes
  `ensure_ascii=False` (`infrastructure/store/io.py:643`). Non-ASCII text comes back `\u`-escaped: same JSON, other
  bytes, under a docstring that says "as its store writes it". Root: `StepTree` writes JSON through the store's writer.

### 7. Fix-of-fix and transition code inside the night
- `72e782851` adds the `ManifestSelection.couplings` binder over `member.couplings`; `8a8925e17` deletes
  `NodeMember.couplings` and rewrites that binder (about half of `72e782851`'s added lines are gone at HEAD).
- `8614abcca` adds `Opening.current` and `opening.owns(hop)`; `520f064d6` removes both. `8614abcca` re-signs
  `run_optimization` with a `clock`; `751c519a8` deletes the function. `7eed933f2` rewrites the `_start` that
  `8614abcca` wrote, and `751c519a8` rewrites it again.
- `c2f96586d` adds `Resolution.refuse_unrunnable` beside the existing `mint.py::refuse_unrunnable` (two defs, one
  name, for three commits); `591bd90c4` renames the older one to `runnable_partition`.
- `de5a67f49` → `a9ba1b3a6`: known (the `~` pattern, two key-only steps).
- `8614abcca` says outright that `LaunchRequest` and `Launched` are kept "until the operator decides": transition
  code, filed (`Launched.exits` has one reader; the carry past a launch's ack is spelled at four doors).

### 8. Names and docs
- `docs/specs/code-debt-cleanup.md:1088` still names `CampaignStore.line_to`; `4b0b7c78a` made it
  `cycle_index.py::line_ending_at`.
- `paper/notes/peer-round-cost.md:40,68,106` name `paper_templates.py`, now `optimizers/rewrite.py` (`c6b5d59a6`).
  These are the operator's notes; say so and leave them to him.
- steps.py:1454: the refusal says "with `type` first", which the code does not require.
- The ledger has no duplicate row title. I did not re-run the re-test of each of the roughly 40 rows closed tonight.

### 9. Clean, or already filed
- **Entry-point parity:** clean as far as read. `591bd90c4` puts the run-init refusal behind one def at the draft
  wire, the origin resolve, head-to-head pricing and Start; `reset_refusal` is CLI-only (`presentation/cli/commands/
  writes.py:91`), the carve-out. `HomeWorkspace` is filed at one site (`application/jobs/registry.py:132`).
- **Honest traces, new code:** the two swallowed errors I found are documented and local (`runner/entry.py`
  readout pointer; `infrastructure/store/io.py::drop_checkpoints` lock unlink). The unreadable checkpoint cut goes to
  a log (`read_model.py`, "folding below it"); its row is filed.
- **Unification:** the two I would raise are filed tonight (workspace forms in three files; two line walkers over a
  manifest's rows). One more: `HomeWorkspace`'s last segment re-spells `domain/cycle_paths.py::ID_COMPONENT_PATTERN`
  in the same layer, so it can be built from it today.
- **box-lines step (final form):** repeatable, names file and line, leaves other lines byte for byte. Clean.

## Regroup

Target: no commit adds what a later one removes, and each landing-key move has one step.

1. **Fold `a9ba1b3a6` into `de5a67f49`** (known). The step `d4c45290 → 9ab50512` goes and the two key-only steps
   become one. The tip's tree keeps its shapes, so the final key stays `9ab50512`; the keys between are re-cut.
   No step will leave the pushed `d4c45290`: the gate's e2e home stamped with it has to be dropped.
2. **Move the one-start ledger row** ("A test helper named for a production act it does not do") out of
   `32ca67513` into `7eed933f2`, the commit that made `Opening.start` the one START (known).
3. **Fold `72e782851` into the couplings half of `8a8925e17`.** Better: split `8a8925e17` in two — couplings on the
   knob model (with `72e782851`, no key move) and election / race / window-c (the key move and its step). The fix
   for finding 1 and the facts of finding 4 go into the second.
4. **Fold the jobs chain to two commits:** `8614abcca` + `520f064d6` (one opener, the exit by job id; `current` and
   `owns` never appear) and `7eed933f2` + `751c519a8` (START is the exit's act, inside the run; `_start` is written
   once). `10ea7c5f6` touches `runner/entry.py` by four lines between them: expect one small conflict.
5. **Fold `591bd90c4`'s rename of `mint.py::refuse_unrunnable` into `c2f96586d`**, so the name stands for one def at
   every commit. The rest of `591bd90c4` stays.
6. **Put the fixes for findings 2 and 3 into `10ea7c5f6`** before it reaches main: its step is still unwalked on any
   long-lived home.
7. **Order worth weighing, not urged:** `5b17b7b98` (the key hashes knob models) is the rule `8a8925e17` and
   `10ea7c5f6` should have landed under. Moving it first re-cuts every key from `b8dc6f35` on. Do it only if the
   fixes above already force that re-cut; otherwise leave it.
8. **Leave alone:** `6ce966797` / `a66969725` (three lines of overlap), `eb40b1b33` (fixes a landing already on
   main), the store pair `c36aa08f1` / `4b0b7c78a`, `aea1aa00c`, `25082f2ae`, `0989acc91`, `b3dc65bf3`.

## Not verified

- Whether the live box holds a potter or gepa shadow. That decides how soon findings 1 and 3 bite; I did not read
  the box.
- Finding 1's refusal was read from code (`_shadow_why`, the strict knob model, the two `Field`s without a default),
  not run. One fact settles it: a potter manifest from `8a8925e17^` under `optimizers/potter/`, stamped `b8dc6f35`,
  then `land`.
- Whether every potter round past the origin files a `round_winner` before its close on every path (a resume's
  replay, a rewind fork whose parent ledger is gone). `_CrownedOn` refuses the second case (line 1294); I could not
  show a ledger that hits it.
- Whether any home still holds a run that set `crown: sign_test` (finding 5 needs one).
- The archive: a config file under `measurements/` naming `epsilon_stop` is left as it was. I assumed the moved
  potter behaviour key retires those rows, and did not check a reader that validates them.
- The webapp diff (`0989acc91`), the gate scripts (`6ce966797`, `a66969725`) and the test-only commit
  (`b3dc65bf3`) were read by message and stat only.
- `8a8925e17` (89 files) and `10ea7c5f6` (64 files) were read at the step, the knob and record models, and the
  election; the rest of their diffs by stat. A defect in `race.py`'s bound stop or `l1_wire_schema.py` would not
  have been seen here.
