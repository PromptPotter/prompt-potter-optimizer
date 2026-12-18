# evd: a dataset split holds a validation set no optimizer draws from, beside the bench and the demo pool; it ships at 0

**ROOT:** the evaluator root (`briefs/evaluator-root-plan.md` § 6; its ledger number is the lander's, no ledger section
exists yet): "A campaign's evaluator is one map of expressions over the run's record: no kind, no reader with a formula
of its own, and every key reads the closures its reader reads." This is its parallel lane D: the row set the plan's
`rows=validation` names. The split cuts a third held-out side, the partition record files it, and no draw an
optimizer makes can hold one of its rows. Nothing reads the rows yet: link E's validation gate (issue #94) does.

**FILE SET** (every file this chain edits; § File set names each def and holder):
- `promptpotter/domain/bench.py`: `DatasetSplit`, `BankPartition`, `partition_bank`
- `promptpotter/domain/records/partition.py`: `PartitionRecord` (its field, `of`, `restored`, `bank_ids`)
- `promptpotter/domain/campaign_config.py` (`dataset_split`'s description, `:375-377`, which names three sides; no
  other line)
- `promptpotter/assets/datasets/defaults.yaml` (line 14, one key)
- `promptpotter/application/maintenance/steps.py` (one translator, one tail `Step`)
- `promptpotter/assets/datasets/CLAUDE.md` (line 15), `docs/concepts/scoring-and-memory.md` (`:41-43`, the
  sentence listing the bank's sides)
- Test setup rewires and one fact's rows: `tests/rules/test_bench.py`, `tests/rules/identity_values.py`,
  `tests/edges/test_draft_campaign.py`
- **Not yours, and it lands with you:** `briefs/evd-holdout.patch`, one hunk in `scripts/offline_run.py` (its split
  literal gains `"validation": 0`). The lander applies it in the same landing. You apply it in your working tree to
  run the legs and never stage it (house rule 4).
- Generated, by their scripts: `promptpotter/infrastructure/landing_key.json`, `docs/specs/data-root.generated.json`,
  `docs/specs/openapi.generated.json`, `webapp/lib/api/types.generated.ts`,
  `promptpotter/presentation/api/served_contract.py`, `scripts/complexity_ledger.py::BASELINE`

**ROWS IT DISSOLVES:** none whole. It is the precondition of one clause of issue #94 (the validation gate of the
"shared acceptance gate", closed at link E). It files no row and spawns none.

## House rules
**Model: Opus.** One link: the split's third side, its record, its landing step.

**BASE: `<BASE>`** = `origin/release/next` at claim; record its sha after a fresh fetch and use it everywhere. Every
`file:line` below was read at `906c28cbb` (v0.9.2). At publish, release/next = main = `60157bdea` (box and deploy
files only over `906c28cbb`), and r21c's links 1 to 3 are landing on it as one commit, so your base holds them.
**Cite defs; recount every line and count at your base.** `briefs/common.md` binds you; where this brief differs,
this brief wins. **It differs:**
1. **No new test function, no judge hunk.** The judge is the legs as they stand. The link proves itself by its
   probes, one printed throwaway (never committed), `gate.py --changed`, and at the tip `--against <BASE>` and
   `--digests`. Expected under `--against`: every leg's decisions, requests and derived files read UNMOVED (every
   leg runs at validation 0).
   - **The one fact that grows:** `tests/rules/test_bench.py::test_no_held_out_row_sits_on_the_search_side_or_in_a_shot`
     (`:14`) reads a split with a validation count and holds its rows off the search side and out of every shot. No
     new function. The loss it is admitted for: a validation row an optimizer drew silently biases every reading
     link E takes on that set, and no leg declares one. It reads its bank through
     `identity_values.py::_split_bank` (`:34`), whose one reader it is (`test_bench.py:11`, `:16`), so that split
     takes the count in place:
     - `identity_values.py:36` reads `DatasetSplit(bench=12, demo=6, validation=6, tolerance=0)`;
     - `test_bench.py:18`'s counts read `(12, 6, 6, 36)`;
     - `held` (`:17`) adds `*part.validation`, so the index replay below it (`:50-62`) covers validation rows;
     - the leak loop (`:24`) adds `part.validation[0].id`.
   - Setup rewires: the two other `DatasetSplit(...)` literals gain `validation=0` (`tests/rules/test_bench.py:69`,
     `tests/edges/test_draft_campaign.py:37`). Named in the commit body. A split stated as a dict or YAML and laid
     over the defaults (`identity_values.py:21`, `tests/edges/factories.py:340`, `test_draft_campaign.py:29`) takes
     no hunk.
2. **No designed red:** every check is green at `<BASE>`. Any red at base stops you, named.
3. **You file no ledger row and edit no lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim. `common.md`'s SPEC line does not apply: your spec is
   this brief and `briefs/evaluator-root-plan.md` § 2 (row sets) and § 6 (lane D); no ledger section is yours.
4. **The holdout is not yours:** never edit `tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/leg_store.py`, `scripts/gatehouse/` or `scripts/gate.py`. One of them states a whole split and validates
   it directly: `scripts/offline_run.py:588` (`BENCH`, `{"bench": 10, "demo": 10, "tolerance": 0}`), laid by
   `raw.update(BENCH, ...)` and read by `CampaignConfig.model_validate(raw)` in `campaign_config` (`:633-672`),
   with no defaults under it. Under D1 that literal no longer validates, so every leg refuses until it states the
   key, **and so does pytest**: `offline_run.py::campaign_config` is called from `tests/world.py:150`, `:218` (every
   `world.campaign`), `tests/edges/test_launch_refusals.py:23`, `test_measurement_log.py:24` and
   `test_queued_grants.py:122`. Those callers are the holdout's door, not a second one: none takes a hunk.
   **That one hunk is written for you and is the lander's:** `briefs/evd-holdout.patch`.
   - Apply it in your working tree before any leg, pytest or gate run:
     `git show origin/brief/wave-5:briefs/evd-holdout.patch | git apply`.
   - Never stage or commit it. Before every commit, `git diff --cached --stat -- scripts/offline_run.py` prints
     nothing. At the tip, `git diff --stat <BASE> arc/evd -- scripts/offline_run.py` prints nothing.
   - So `arc/evd` alone is red on pytest (through `tests/world.py`) and on the legs, by this one refusal, and green
     with the patch applied. Say so in the report; it is the one designed exception to house rule 2, and the lander
     closes it in the same landing. (The commit hook runs commit-tier checks in an index checkout and CI runs on
     main and PRs only, so neither meets the red on `wip/evd` or `arc/evd`.)
   - If the patch does not apply at your base, or another holdout line builds a split
     (`git grep -n "tolerance\|dataset_split" <BASE> -- scripts tests/journeys`: `offline_run.py:588` alone at
     `906c28cbb`; `:3062` is a money field), stop and name the line. Do not write the hunk yourself.
5. **Entry-point parity:** the split is one config knob (`campaign_config.py:374`), read by one cut
   (`bench.py::partition_bank`). All five entry points reach it on that channel. No adapter takes a hunk.
6. The co-author line names the model you run as.
7. **`--against <REV>` builds the base's legs itself:** no `/tmp/base` worktree and no `/tmp/hb` run, whatever
   `common.md` § Proof says.
8. **Data (operator, 2026-12-17): "its fine if any data is gone. we want a clean beautiful codebase."** The step here
   translates every file it meets (the reshape is one key with one true value), so it drops nothing.

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop):

| Check | Prints at `906c28cbb` |
|---|---|
| `git grep -c "validation" origin/release/next -- promptpotter/domain/bench.py promptpotter/domain/records/partition.py` | nothing |
| `git grep -c "validation" origin/release/next -- promptpotter/assets/datasets/defaults.yaml` | nothing |

**A FRESH BUILD:**
- Run `git fetch origin && git checkout -B arc/evd <BASE>`. If `origin/wip/evd` exists, continue from it (read
  `git log` and `git show` on it first).
- ENV as `common.md`. Push only `wip/evd`, `arc/evd` and `out/evd-report`.
- Commit as soon as your first edit compiles. Push `wip/evd` after every commit, and make a `wip:` commit at least
  every ~20 minutes.
- No xdist, no WSL gate, no paid call.

**The link ends** with its probes read, `python scripts/gate.py --changed` green, one commit whose body names `evd`,
and `git push origin HEAD:refs/heads/wip/evd`.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print | At `906c28cbb` |
|---|---|---|---|
| the split's shape stands | `git grep -c "class DatasetSplit(StrictModel)" <BASE> -- promptpotter/domain/bench.py` | 1 | 1 |
| the cut stands, and is the one derivation of the search side | `git grep -c "s.key not in bench_keys and s.key not in demo_keys" <BASE> -- promptpotter/domain/bench.py` | 1 | 1 |
| the search side is the one admitted set | `git grep -c "frozenset(s.key for s in self.search)" <BASE> -- promptpotter/domain/bench.py` | 1 | 1 |
| the record stands | `git grep -c "demo_ids: list\[int\]" <BASE> -- promptpotter/domain/records/partition.py` | 1 | 1 |
| a run's address is its patch over the defaults | `git grep -c "patch_between(CAMPAIGN_RULE, _unbudgeted(defaults), _unbudgeted(config))" <BASE> -- promptpotter/application/datasets/authored.py` | 1 | 1 |
| the split lays key by key (no `Lay` on its field) | `git grep -c "dataset_split: Annotated\[DatasetSplit, Knob(Estimand.SELECTION)\]" <BASE> -- promptpotter/domain/campaign_config.py` | 1 | 1 |
| the defaults state every side | `git grep -c "dataset_split: {bench: 0, demo: 0, tolerance: 0}" <BASE> -- promptpotter/assets/datasets/defaults.yaml` | 1 | 1 |
| the holdout's split is as the patch expects | `git grep -c '"dataset_split": {"bench": 10, "demo": 10, "tolerance": 0}' <BASE> -- scripts/offline_run.py` | 1 | 1 |
| the patch applies | `git show origin/brief/wave-5:briefs/evd-holdout.patch \| git apply --check` | nothing, exit 0 | applies |

- **BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **Print, never assume, the keys you leave:**
  - `landing_key.json`'s `key` (`906c28cbb`: `32e6e59479390a39`);
  - the to-key of `steps.py::STEPS`' last `Step` (`906c28cbb`: `32e6e59479390a39`; unequal to the key: stop);
  - `served_contract.py::SERVED_CONTRACT` (`906c28cbb`: `8a857057c18b0b79`);
  - `--digests`.
- **Where the landed tree contradicts a decision below, stop the link on the green prefix and name the def and the
  contradiction; never redesign it.**

**RUNS BESIDE: r21d and eva.** Against every chain beside you, a generated file (`landing_key.json`,
`data-root.generated.json`, `openapi.generated.json`, `types.generated.ts`, `served_contract.py`, `BASELINE`) is
regenerated by the lander and never merged.
- **r21c's links 1 to 3 are in your base** (`briefs/r21c-a-seat-judges-its-arm-once-as-its-author-and-a-call-key-meets-its-models-range.md`):
  `OptimizerChoice`'s fold in `domain/campaign_config.py` is landed text. They move no key and append no step.
- **eva** (`briefs/eva-a-formula-calls-one-table-of-functions-and-reads-lists-and-fields.md`): no shared
  source file (its set is `scoring/formula/`, `scoring/evaluators.py`, `datasets/draft_build.py`,
  `shared/composite.py`, two lines of `pipeline_resolve.py`, one injection file, one comment line each in
  `domain/cell_terms.py` and `domain/scoring.py`, four test files that are none of yours). It moves no key and no
  served line; both may raise `BASELINE`.
- **r21d** (being planned: r21c's links 4 and 5, re-rooted on "the catalogue read is keyed by the selection's root,
  not the process-global `entered_home()`"). Its file set is `infrastructure/llm/model_catalogue.py`,
  `domain/campaign.py`, `domain/pipeline_params.py`, `application/optimizer_manifest.py`, the bench node files,
  `pipeline_resolve.py::Resolution.refuse_unrunnable`, and the tail of `maintenance/steps.py`.
  **Not disjoint: both chains move the landing key and append a tail `Step` in `maintenance/steps.py`**, and both
  move the served contract. By def:
  - `maintenance/steps.py`: you own `_splits_hold_validation` and your one `Step`; r21d owns its own `Step`. The
    tail of `STEPS` is the one shared line.
  - `domain/campaign.py`: r21d's (`DeterminismClamp`). You read `BenchSet` there and take no hunk.
  - No other file: it touches neither `domain/bench.py`, `domain/records/partition.py`,
    `domain/campaign_config.py`'s `dataset_split` field nor `defaults.yaml:14`.
  - Your step leaves the key **your base** is at and enters the key your tip is at. Print both.
  - If your base already holds r21d's step (the to-key of `STEPS`' last `Step` at `<BASE>` is not
    `32e6e59479390a39`, the key at `60157bdea`), your step simply follows it.
  - If it does not, the lander re-chains: whichever of the two lands second has its step's from-key set to the
    first's to-key and its to-key regenerated. The two are independent (r21d's is `translate=None` as r21c's
    link 4 wrote it; yours reads partition lines and kept answers it never touches), so the order is free. Do not
    wait for r21d.
- **r16j**, if it is still out: it rewords `steps.py::_wipe_campaigns`' docstring and appends no step. Same file,
  disjoint defs.
- **Link B** (not yet briefed) rewrites `defaults.yaml`'s `scoring:` line (`:11`); yours is `:14`. One shared file,
  disjoint lines, so neither waits for the other. `initialization/mint.py` reads `partition.search` and takes no
  hunk here (§ Census 3).
- Any other chain beside evd: the lead checks the file sets first.

## What this lane decides (final)
- **D1 (the lead's, root over patch). `DatasetSplit.validation: int`, `ge=0`, required like its three siblings, its
  value stated once, in `defaults.yaml`** (`dataset_split: {bench: 0, demo: 0, validation: 0, tolerance: 0}`). One
  home for a split's defaults; no default on the model. The field sits after `demo` and before `tolerance`, in the
  class as in the YAML. The one door that validates a split with no defaults under it is the holdout's, and
  `briefs/evd-holdout.patch` states the key there (house rule 4).
  **Why no id moves at 0 (read at `906c28cbb`):** a run's address is the patch `authored.py::declare_run` (`:107`)
  takes between the defaults' config and the run's, both dumped whole (`_unbudgeted`, `:164`), and
  `dataset_split` is a model field with no `Lay`, so `layer_fold.py::_rule` lays it key by key (`Lay.KEYS`) and
  `patch_between` (`:184`) keeps only the leaves that differ. `validation` is 0 on both sides, so it enters no patch,
  no `RunSpec.loop` and no root cycle id. The defaults pin (`bench_defaults_pin`) does move, as any edit of
  `defaults.yaml` moves it; `config_map.py::measured_address` (`:105`) excludes it from the address.
- **D2. The cut takes validation after the bench and the demo pool, in the same rank order.** With
  `held = bench + demo`, the validation keys are `keys[held : held + validation]`. So declaring a validation set
  moves no bench row and no demo row of the same bank and seed; it takes its rows from the search side alone. At 0
  the partition is byte-equal to base.
- **D3. A validation row is admitted nowhere an optimizer draws.** The search side is derived at one site
  (`bench.py:116`), which now excludes the validation keys too, so `admitted_ids` and `admitted_keys` (the δ scale's
  and every race's row ground) never hold one. `optimizers/row_policy.py` takes no hunk (this brief overrides the
  plan's § 6 file list there): it draws from the ground it is handed. The type holds the rule; the fact of house
  rule 1 holds the cut.
- **D4. A row the bank declares `held_out` stays bench-only**, as today. Validation rows are ranked, never declared.
- **D5. The refusal counts all three held sides.** `partition_bank`'s "leaves the search none to draw"
  (`bench.py:99-104`) counts and names validation beside bench and demo.
- **D6. The record files the side.** `PartitionRecord.validation_ids: list[int]`, required as its three siblings
  are; `of`, `restored` and `bank_ids` carry it; `BankPartition.validation` (a tuple, as `demo`) and
  `BankPartition.bank` include it.
- **D8. The step translates, keyed by model and field, never by the look of a dict.** Two filed shapes hold a
  whole split, and the step's set is exactly these:
  - **(a) each `bank_partition` line** (`PartitionRecord`): `split.validation` 0 and `validation_ids` [];
  - **(b) each kept `resolve-origin` answer**, the one filed whole `CampaignConfig`. That command's row answers
    `"task"` (`command_kinds.py:348-350`), so `dispatcher.py:291-298` keeps its answer and `:545` files it on the
    ack. The answer is `ResolveOriginResponse.draft` (`campaign_acts.py:159-163`), whose `DraftCampaignWire.config`
    is a whole `CampaignConfig` (`draft_build.py:70`), validated when read back (`dispatcher.py::kept_answer`,
    `:301-302`, on a retry; `host_surface.py:509`, the host's task read). `CommandAckRecord.answer` is a `dict`,
    so the landing's load passes an old answer and the read after it refuses. The step sets
    `answer.draft.config.dataset_split.validation = 0` on each ack whose command's kind is `resolve-origin`,
    matched by kind as `steps.py::_lift_absences_name_search_parts` (`:4046-4073`) matches its commands. The other
    draft kinds answer `"inline"` and keep nothing.

  **Left as written:** a filed patch or layer is laid over the defaults at read, whatever keys it states, and
  adding the key there would state what its author did not: `RunSpec.loop`, the `mint-campaign` payload
  (`Sent[CampaignLayer]`, `command_payloads.py:655`), `inner_panel.inner_campaign` (a dict
  `LaidAs(CampaignConfig)`, `inner/tasks.py:58`), a definition's `campaign` block. **Served or in memory, never
  filed:** `BenchSet.split` (`campaign.py:28`, built at `head_to_head.py:490`), `GuardMember`,
  `DraftReopenResponse`, `CycleConfig.config`, `InnerCell.campaign` (`l4/cells.py:111`). Both written values are
  what the old code did: it cut no validation row.
  - **How it walks:** `_mend_lines(tree, _LEDGER, …)` over `cycle_events.jsonl` (`steps.py:1920`; the
    `.inner/*/*` trees through `_WORKSPACES`, `:42`), as `_bench_rows_name_their_bank` (`:1766-1776`) does for (a);
    (b)'s acks come through each workspace's `commands.jsonl`.
- **D7. No pass, no price and no served count for it yet.** Nothing measures a validation row until link E, so
  `preflight.py`, `head_to_head_price.py` and `initialization/open_cycle.py` take no hunk: the search count they
  read is the search side less the validation rows, which is true. What the system can report of the state it can
  now enter: the partition record's ids and split, on disk, and the served split.

## Census (no commit; its output opens the report; recount each at your base)
A hit outside § File set is a cut: one line under "Rows to file". Three cuts stop the chain.

1. **Every builder of a split or a partition.**
   - `git grep -n "DatasetSplit(" <BASE> -- promptpotter scripts tests`: 4 lines / 4 files (the class and three test
     literals).
   - Split dict literals: `git grep -n '"dataset_split"' <BASE> -- scripts tests ':!tests/edges/step_homes'`:
     `scripts/offline_run.py:588` (the holdout's), `tests/rules/identity_values.py:21`, `tests/edges/factories.py:340`,
     `tests/edges/test_draft_campaign.py:29` (YAML text). The holdout's is the patch's; the other three are laid
     over the defaults and take no hunk. Confirm each of the three reaches a fold before it is validated.
   - `git grep -n "BankPartition(" <BASE> -- promptpotter scripts tests`: built in `bench.py::partition_bank`
     (`:114`) and `records/partition.py::PartitionRecord.restored` (`:58`) alone.
   - `git grep -n "partition_bank(" <BASE> -- promptpotter`: `bench.py:82` (the def), `datasets/ingest.py:97`,
     `head_to_head_price.py:221`, `initialization/mint.py:106`, `pipeline_responses.py:382`. Each reads `.search`,
     `.bench` or `.demo` of the result and takes no hunk.
   - `git grep -n "\.restored(" <BASE> -- promptpotter`: `bench/export.py:70`, `pipeline_responses.py:391`,
     `session.py:129`. No hunk.
2. **Every reader of the record's sides.**
   `git grep -nE "search_ids|bench_ids|demo_ids|bank_ids" <BASE> -- promptpotter`:
   - `records/partition.py` (`:26-30`, `:50-53`, `:60-62`, `:66-67`): yours.
   - `bench/line.py:387` (`bench_ids`), `views/measurement_log.py:451` (`bank_ids`, which now holds the validation
     ids: say what that view does with a row no pass measures), `potter/l1.py:145` and
     `potter/validators.py:123-132` (`demo_ids`, a shot's pool): no hunk.
   - `maintenance/steps.py:640`: an older step's own read of the shape it left. A step is never re-pointed.
3. **Every reader of the split's fields and the search count.**
   `git grep -nE "\.split\.(bench|demo|tolerance)|dataset_split\.(bench|demo)" <BASE> -- promptpotter`:
   `bench/line.py:504`, `:718` (`tolerance`), `inner/tasks.py:245`, `optimizer_contract.py:149`,
   `campaign_config.py:387` (a description). None reads a count validation changes.
   `initialization/mint.py:107`, `:427` and `inner/spawn.py:240` read `len(partition.search)`: already right.
4. **Every place a split is compared or hashed whole.**
   - `domain/campaign.py::BenchSet.split` (`:28`): built by `bench_set_of` at one site
     (`evidence/head_to_head.py:490`) and compared field by field (`:201`), never hashed.
   - `PINNED_LOOP_KEYS` (`:181`) reads `RunSpec.loop`, the patch of D1.
   - Confirm no other `model_dump` of a `DatasetSplit` feeds a hash or a filed key
     (`git grep -n "\.split\b" <BASE> -- promptpotter`, read each hit that is not one of census 2's or 3's). A whole
     dump now holds `validation: 0`; one that feeds a key is the first stop-if.
     **Cleared, a signature and not a key:** `pipeline_responses.py:577` (`_root_key`,
     `stable_hash(cycle.config.model_dump(...))`) signs the in-process `derived` cache (`read_model.py:1609`),
     which recomputes once.
   - **What the step translates (D8):** recount D8's type grep at your base: every field typed `DatasetSplit`,
     `CampaignConfig`, `BenchSet` or `CycleConfig` across `promptpotter/`, each sorted "filed whole" ((a) and (b)
     alone at `906c28cbb`), "a patch or layer" or "served or in memory". In the fixture homes,
     `git grep -l '"tolerance"' <BASE> -- tests/edges/step_homes` finds 11 files (10 `cycle_events.jsonl`, 1
     `commands.jsonl`), and 8 files hold a `"bank_partition"` line; `git grep -ohE '"dataset_split": ?\{[^}]*\}'`
     there shows three-key splits in command and event lines: the `mint-campaign` payload and
     `inner_panel.inner_campaign`, both layers, left. No home holds a kept `resolve-origin` answer, so the throwaway
     proves branch (b). A hit you cannot sort by its model is a stop.
5. **The served shape.** `git grep -c "dataset_split" <BASE> -- webapp/lib/api/types.generated.ts`: 8. No webapp
   source reads the split's fields (`git grep -c "dataset_split" <BASE> -- webapp/app webapp/components webapp/lib/state webapp/lib/hooks`
   prints nothing): no webapp hunk.
6. **The docs that state the split.** Three at `906c28cbb`, all in § FILE SET:
   `promptpotter/assets/datasets/CLAUDE.md:15`; `domain/campaign_config.py:375-377` (the field's description,
   served at `openapi.generated.json:2126`, `:2455`); `docs/concepts/scoring-and-memory.md:41-43` ("splits into a
   search split, a held-out bench set and a demo pool"). Grep `docs/` and `promptpotter/**/CLAUDE.md` for another
   sentence listing the split's sides; one outside the three is a cut, named.

## File set (every def changed and every holder; any other file is a cut)
- `domain/bench.py`: `DatasetSplit.validation` with its description (what it is for, that no optimizer node ever
  reads one, that nothing reads it until a gate names it); `BankPartition.validation` and `.bank`; `partition_bank`
  (D2, D3, D5).
- `domain/records/partition.py`: D6.
- `domain/campaign_config.py:375-377`: the `dataset_split` description names four sides. No other line.
- `assets/datasets/defaults.yaml:14`: D1.
- `maintenance/steps.py`: `_splits_hold_validation` (D8, both shapes) and one `Step` at `STEPS`' tail.
- `assets/datasets/CLAUDE.md:15`, `docs/concepts/scoring-and-memory.md:41-43`: the split's sides.
- The test hunks of house rule 1.

**Read, never edited:** `application/optimizers/row_policy.py`,
`initialization/mint.py`, `initialization/open_cycle.py`, `preflight.py`, `head_to_head_price.py`,
`datasets/ingest.py`, `datasets/draft_build.py`, `datasets/draft_edit.py`, `pipeline_responses.py`,
`bench/line.py`, `bench/export.py`, `session.py`, `domain/campaign.py`, `optimizer_contract.py`, `inner/tasks.py`,
`inner/spawn.py`, `commands/` (the dispatcher and its kinds), `evidence/head_to_head.py`, `tests/world.py`,
`tests/edges/step_homes/`, and every holdout file.

## Symptoms at `906c28cbb`
1. **A campaign can hold rows out for a headline and for shots, and for nothing else.** A gate that must not read
   the rows its optimizer tuned on has no row set to name (issue #94). Fixed here as far as the cut; read at link E.
2. **For link E; report it.** `presentation/teleprompter.py:81` takes a DSPy `valset` "for contract parity only".
   Once a validation side exists that word has a second meaning nearby. No hunk.

## The link [L, served contract]. The split cuts a validation side; the record files it; the step carries old files
**Probes** (print before and after; legs and gate with the holdout patch applied in the working tree, unstaged):

| Probe | At `906c28cbb` | Target |
|---|---|---|
| `git grep -c "validation" -- promptpotter/domain/bench.py promptpotter/domain/records/partition.py` | nothing | a count in each |
| `git grep -c "validation: 0" -- promptpotter/assets/datasets/defaults.yaml` | nothing | 1 |
| `git grep -c "default=0" -- promptpotter/domain/bench.py` | print it | unchanged: the new field takes no default |
| `git diff --stat <BASE> HEAD -- promptpotter/application ':!promptpotter/application/maintenance/steps.py'` | - | empty |
| `git diff --stat <BASE> HEAD -- scripts ':!scripts/complexity_ledger.py'` | - | empty (the patch is never committed) |
| `python -X utf8 -m pytest tests/edges/test_step_homes.py -q` | green | green, your translator counting on the older homes |

**The printed throwaway** (the rule check is vacuous at 0, so it runs above 0), on `identity_values.py::_split_bank`'s
bank, cut once at its `validation=6` and once at `validation=0`:
- the bench key set and the demo key set at 6 equal those at 0, same seed;
- the validation keys, the search keys, the bench keys and the demo keys are pairwise disjoint, and their union is
  the bank;
- `admitted_keys` holds no validation key and no bench key;
- `PartitionRecord.of(...).restored(bank)` equals the partition it was built from, validation side included;
- a `bank_partition` line dumped at `<BASE>` (no `validation_ids`, a three-key `split`) is refused as written and,
  once your translator has passed over it, loads and restores to base's partition;
- **branch (b), which no home holds:** a `commands.jsonl` you type, holding a `resolve-origin` command and its ack
  with a kept answer dumped at `<BASE>` (a three-key `dataset_split` in `answer.draft.config`), and beside it a
  `mint-campaign` command whose payload states a three-key split. Before your translator, `kept_answer` refuses the
  answer; after it, the answer validates with `validation` 0, the `mint-campaign` payload is byte-equal, and a
  second pass moves nothing;
- at `validation=0`, the partition equals base's (`search`, `bench`, `demo` ids, element for element);
- `declare_run`'s `RunSpec.loop` for a campaign that states a three-key split holds no `validation` key, and its
  root cycle id (`mint.py::root_cycle_id_of`) equals base's for the same config;
- a split holding out every ranked sample across the three sides refuses with D5's text.

**The step.** One translator, pure, from the shapes the key you leave wrote: D8's two shapes, walked as D8 says. A
file it cannot read refuses the landing, named. It bites on the older homes under `tests/edges/step_homes/` that
hold a partition line (`b0e83590be3fab42`'s lines pass the eight later steps, none of which wipes), so no new home
is owed (`tests/CLAUDE.md` § Step homes). A second walk counts nothing and moves no byte.

**Stop-ifs:**
- **Any id moves at validation 0.** `--digests` unequal to base, or `--against <BASE>` reading a moved root cycle
  id, treatment digest, cell address or bench-set identity on any leg: D1's reading is wrong at your base, or
  something dumps the split whole into a key (census 4). Stop; name the def. Do not edit the address: a T move is
  not this lane's, and the lead decides.
- **A leg is red with the holdout patch applied**, or the patch does not apply: stop, name the line. Do not edit the
  holdout.
- **A door other than the holdout's validates a split with no defaults under it** (a test helper, a script, an
  adapter): stop, name it. The fix is that door laying its split over the defaults, and it is the lead's to brief.
  A test that reaches `offline_run.py::campaign_config` (house rule 4's callers) is the holdout's door, not this.
- **A resume of a campaign declared before this landing refuses on defaults drift** (the pin moved): stop, name the
  refusal. Expected instead, and printed: one drift note naming `dataset_split.validation` and no other leaf (the
  campaign's filed `default_laid` lacks it, `authored.py:146-161`). `default_laid` stays as filed: it records what
  the defaults stated then, and the step does not touch it.
- **A served part or a landing-key part moves whose schema reaches neither `DatasetSplit` nor
  `_DatasetSplitFields`:** stop, name it. (`_DatasetSplitFields` is the generated partial, `draft_edit.py:17-28`,
  inside `ConfigEdit` and `CampaignLayer`; it gains an optional `validation`, so § Keys' four command parts move
  with it. `PartitionRecord` is the one filed model that changes shape.)
- **The step-homes walk says your translator bites on no home:** stop; a home is owed and it is not this brief's.
- A webapp source file needs a hunk for `tsc` to pass: stop, name the read (census 5 says none exists).

## Keys (the ledger's letters; the served contract named apart)
- **L (the landing key): moves, by one translating step at `STEPS`' tail.** **The rule: a part may move only if its
  schema reaches `DatasetSplit` or `_DatasetSplitFields`.** Expected, each printed old → new: the `bank_partition`
  record kind, and the parts of `mint-campaign`, `head-to-head`, `edit-draft-campaign` and the `resolve-origin`
  answer. Any other part: the stop-if. From-key and to-key as § RUNS BESIDE states.
- **The served contract** (`906c28cbb`: `8a857057c18b0b79`): moves, under the same rule. `openapi.generated.json`
  and `types.generated.ts` gain `validation` on `DatasetSplit` (required) and on `_DatasetSplitFields`
  (optional, `types.generated.ts:3528`), and the reworded `dataset_split` description (`openapi:2126`, `:2455`);
  the hash moves in `served_contract.py`. A line outside those: the stop-if.
- **P, B (behaviour keys): none.** No member package's code changes and no leg declares a validation set. `--digests`
  at base and tip, line-equal. The defaults pin (`bench_defaults_pin`) moves with `defaults.yaml`'s one key (D1);
  print it old → new, and whatever a digest says of it.
- **T (treatment digests, cell addresses, root cycle ids, bank cuts): none.** A move is the first stop-if.
- **What moves beside, named for the operator:**
  1. `dataset_split` takes a fourth key, `validation`: that many distinct samples are held out of the search, beside
     the bench set and the demo pool. The shipped default is 0, where nothing changes. A campaign that states only
     some of the split's keys keeps working: the rest come from the defaults.
  2. Above 0, those rows are taken from the search side only: the bench set and the demo pool of the same bank and
     seed do not move. **Until a gate that reads them ships (link E), a campaign that sets it gives up those search
     rows and nothing reads them.** The partition record says which rows.
  3. Two bench sets compare only where their splits agree whole (`domain/campaign.py::BenchSet`), so two campaigns
     that differ only in `validation` do not compare on the bench, though their bench rows are the same.
  4. **A head-to-head opened before this landing takes no new arm after it.** Adding an arm checks that the new
     run was specified exactly as the comparison's first runs were, and the pin of the shipped defaults is part of
     that; the defaults file changed, so the pin did (`mint.py::_refuse_off_record`, `:349-363`, refuses
     `arm_off_bench_set`; `head_to_head.py::pair_guard`, `:205`, reads a pair straddling the landing as differing
     on defaults). Its finished arms still read as they did. To compare further, open a new head-to-head.
  5. **A campaign declared before this landing notes a defaults drift on its next launch**, for
     `dataset_split.validation`: the defaults it was declared under did not state that key. It is a note, never a
     refusal, and the campaign runs as before. Its filed record of those defaults is left as it was written.

## Lander's checks
1. `git diff --stat <BASE> arc/evd` names only § FILE SET. Nothing changes under `tests/journeys`,
   `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse` or
   `scripts/gate.py`, nor under `promptpotter/application` but `maintenance/steps.py`.
   **`briefs/evd-holdout.patch` is applied in the same landing commit** (`scripts/offline_run.py:588`, +4 / −1); the
   full gate runs on the two together, never on `arc/evd` alone.
2. The step sits at the tail of `STEPS`, re-chained against r21d's step if r21d landed first (from-key = r21d's
   to-key; to-key and the generated files regenerated, never merged). `land-data --dry-run` on the desk counts the
   partition lines and kept answers it translated.
3. Link E's brief names `rows=validation` against `BankPartition.validation`.
4. `CHANGELOG.md` takes the report's lines. The ledger: nothing closed, nothing filed, unless the report names a cut.
5. "What moves beside" item 3 is put to the operator only if he wants bench sets to compare across a differing
   validation count: that would be `BenchSet.split` narrowed, a decision, not this lane's. Items 4 and 5 are told
   to him as they stand (his word, 2026-12-17: data may go).

## Report (`report.md` on `out/evd-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON; whether the base holds r21d's step; the census (six classes, counts, new hits);
- the six probes; the throwaway's nine lines; the holdout patch applied, unstaged, and absent from every commit;
- the step: its two shapes, its count on each older home, branch (b) on the typed file, the second walk's zero,
  from → to;
- the tip: `--against` (legs UNMOVED, count); `--digests` at base and tip; the landing key from → to with each part
  that moved; the served contract's lines; the defaults pin old → new and the drift note as printed; the tip's diff
  by file.

**Then:** the commit, with +added / −deleted under `promptpotter/` and in test code; `test_lines` and `test_facts`
before → after; `package_lines`, and any `BASELINE` raise with its reason (this lane adds a side: growth that is the
fix's own substance, named); what was decided in-run.

**Appendices:**
- **CHANGELOG lines** (a user's view): items 1, 2, 4 and 5 of "What moves beside", reworded for a reader who has
  never seen the code; item 3 only if the lander keeps it.
- **Rows closed:** none. **Rows to file:** none, unless a cut.
- **Symptoms:** `file:line`, symptom, suspected root.
- **For link E:** the def a gate reads the validation rows through, and every place that would need a pass, a price
  and a served count once something measures them (D7's three files).
