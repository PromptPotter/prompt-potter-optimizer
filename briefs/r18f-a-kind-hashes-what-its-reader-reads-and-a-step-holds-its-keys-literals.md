# r18f: a kind hashes what its reader reads, and a step holds its key's literals

**ROOT: R18** (`docs/specs/code-debt-cleanup.md` § R18, its two standing rows; its spec is that section at your
base): "Every landing-key part is its file's reader's shape, and every step is its key's literals." A kind hashes
exactly the shape its one reader parses at the landing: the cold row its four keys, a definition its five sections,
an origin its prompts as text. A step reads its tree by the spellings the key it leaves held, asks no live process,
and imports nothing of today's but `maintenance/migration.py`'s closure and the file primitives.

**FILE SET** (every file this chain edits; § File set names each def):
- `promptpotter/application/maintenance/steps.py`:
  - the module docstring and the import block;
  - the module tables `_INNER_PATH` and `_SPELLINGS_READ`;
  - the bodies of 12 defs of older steps, plus `_s2_holders` (branch A);
  - one tail `Step` (link 2)
- `promptpotter/infrastructure/data_root.py`: `_DEFINITION`, `_ORIGIN`
- `promptpotter/infrastructure/store/dataset_access.py`: `_SECTIONS` (deleted), `definition_layer`, `DatasetCard`,
  `_card`, `dataset_card` (renamed `listing_card`) and its one caller, `origin_layer`, `read_dataset_origin`,
  `DefinitionDocuments.origin`, and the new `DefinitionLayer` beside them
- `promptpotter/infrastructure/store/measurement_archive.py`: `COLD_ROW`, `decode_cold`
- `promptpotter/application/datasets/prompts.py`: `_authored_fields` (deleted) and its `OperatorInputError` import,
  `origin_prompts`
- `promptpotter/application/datasets/authored.py`: the two `origin` annotations (`DatasetDefinition.origin`, the
  parameter of the def that builds one from documents) and the `dataset_card` docstring mention; no other line
- `promptpotter/application/CLAUDE.md`, `promptpotter/infrastructure/store/CLAUDE.md`: one rule sentence and its
  probes each
- Generated, by their scripts: `promptpotter/infrastructure/landing_key.json`, `docs/specs/data-root.generated.json`,
  `scripts/complexity_ledger.py::BASELINE`

**ROWS IT DISSOLVES:** both standing rows of § R18.
- **Two kinds hash a shape other than the one they store** (link 2).
- **A step reads today's path constants and a live process** (link 1).

**Branch A** (expected; link 1's probe 0 decides it): both rows close and **R18 closes DONE**. **Branch B**: the
first row and the path-constant half of the second close, and R18 stays PARTLY with one row reworded (§ Link 1). It
spawns no new row. No holdout patch: no file under `tests/journeys/` or `scripts/` names a def this chain moves.

## House rules
**Model: Opus.** Two links, in order: link 1 (a step's literals, and no step asks a live process; no key moves),
then link 2 (three kinds hash their reader's shape; the landing key moves by one empty step).

**BASE: `<BASE>`** = `origin/release/next` at claim (WAITS-ON: eva and evd landed). Record its sha after a fresh
fetch and use it everywhere. Every `file:line`, count, key and guard below was read at `b3c08fa44` (evd landed;
release/next at publish), except where marked `064d685f3`. In the tables, `\|` is markdown
escaping: run it as `|`.
**Cite defs; recount every line and count at your base.** `briefs/common.md` binds you; where this brief differs,
this brief wins. **It differs:**
1. **No new test function.** A link proves itself by its probes, its printed throwaway (never committed),
   `gate.py --changed`, and at the tip `--against <BASE>` and `--digests`. The two rules this chain makes true are
   held by `gate.py --only doc-claims` probes in the layer `CLAUDE.md` where each rule is authored (links 1 and 2).
2. **No designed red:** every check is green at `<BASE>`. Any red at base stops you, named.
3. **You file no ledger row and edit no lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim: § R18 closes DONE in branch A, with its table row
   reading DONE; in branch B it keeps the reworded row.
4. **The holdout is not yours:** never edit `tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/leg_store.py`, `scripts/gatehouse/` or `scripts/gate.py`. None names a def you move
   (`git grep -nE "COLD_ROW|decode_cold|definition_layer|origin_layer|_authored_fields|producer_alive" <BASE> -- scripts tests/journeys`
   prints nothing at `b3c08fa44`; a hit is a stop, named).
5. **Entry-point parity:** a landing is one mechanism (`maintenance/landing.py::land`) that every door runs, and a
   definition and an origin have one reader each. No adapter takes a hunk.
6. The co-author line names the model you run as.
7. **`--against <REV>` builds the base's legs itself:** no `/tmp/hb` run for the legs, whatever `common.md`
   § Proof says. **The throwaways' base reads are separate:** `git worktree add <scratch> <BASE>` is allowed for
   them, and `python -c` or `build_specs.py` run there read base's code. Remove the worktree at the end.
8. **Data (operator, 2026-12-17): "its fine if any data is gone. we want a clean beautiful codebase."** Link 2's
   step is empty: every file a release wrote already holds the shape the three kinds now hash (§ Census 5 and 6).
   A hand-edited file that does not is refused, named, by the desk and box dry runs (§ Lander's checks).

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop):

| Check | Prints at `b3c08fa44` |
|---|---|
| `git grep -cE "^(from\|import) promptpotter\." origin/release/next -- promptpotter/application/maintenance/steps.py` | 9 |
| `git grep -cE "Parsed\([a-z_]+, dict\[str, (dict\[str, )?Any\]" origin/release/next -- promptpotter/infrastructure/data_root.py` | 2 |
| `git grep -c "Required\[PIPELINE_ROW\]" origin/release/next -- promptpotter/infrastructure/store/measurement_archive.py` | 1 |

**A FRESH BUILD:**
- Run `git fetch origin && git checkout -B arc/r18f <BASE>`. If `origin/wip/r18f` exists, continue from it (read
  `git log` and `git show` on it first).
- ENV as `common.md`. Push only `wip/r18f`, `arc/r18f` and `out/r18f-report`.
- Commit as soon as your first edit compiles. Push `wip/r18f` after every commit, and make a `wip:` commit at least
  every ~20 minutes.
- No xdist, no WSL gate, no paid call.

**Each link ends** with its probes read, `python scripts/gate.py --changed` green, one commit whose body names
`r18f` and the link, and `git push origin HEAD:refs/heads/wip/r18f`.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print | At `b3c08fa44` |
|---|---|---|---|
| eva has landed | `git grep -c "^class Function" <BASE> -- promptpotter/application/scoring/formula/functions.py` | 1 | 1 |
| evd has landed | `git grep -c "def _splits_hold_validation" <BASE> -- promptpotter/application/maintenance/steps.py` | 1 | 1 |
| a landing refuses a live writer before any step walks | `git grep -c "if writes and live is not None:" <BASE> -- promptpotter/application/maintenance/landing.py` | 1 | 1 |
| the proof's clone holds its own locks | `git grep -c "def _own_locks" <BASE> -- promptpotter/application/maintenance/landing.py` | 1 | 1 |
| a producer's lock is a held kind | `git grep -c '"producer lock"' <BASE> -- promptpotter/infrastructure/data_root.py` | 1 | 1 |
| the cold keys are four | `git grep -c 'frozenset({"reasoning_trace", "total_time", "turns", "step_phases"})' <BASE> -- promptpotter/domain/scoring.py` | 1 | 1 |
| a compaction moves only those four | `git grep -c "for f in sorted(UNREAD_PIPELINE_KEYS) if (value := getattr(pipeline, f)) is not None" <BASE> -- promptpotter/application/maintenance/archive_maintenance.py` | 1 | 1 |
| a definition's campaign is read as `CampaignLayer` | `git grep -c "CampaignLayer.model_validate(data.get(\"campaign\") or {})" <BASE> -- promptpotter/infrastructure/store/dataset_access.py` | 1 | 1 |
| an in-memory origin is typed text | `git grep -c "def committed_prompts(self, chain: PipelineSchema) -> dict\[str, dict\[str, str\]\]" <BASE> -- promptpotter/domain/checkin_draft.py` | 1 | 1 |

- **BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **Print, never assume, the keys you leave:**
  - `landing_key.json`'s `key` (`b3c08fa44`: `bab7c413be88e943`) and its three parts `archive cold`
    (`b61e2ab6a37a7f8a`), `dataset definition` (`61eea9011e98b5de`), `dataset origin` (`84d51f10f290f871`);
  - the to-key of `steps.py::STEPS`' last `Step` (`b3c08fa44`: `bab7c413be88e943`, evd's; unequal to the key:
    stop);
  - `served_contract.py::SERVED_CONTRACT` (`b3c08fa44`: `56190b21bbe010b6`);
  - `--digests`.
- **Where the landed tree contradicts a decision below, stop the link on the green prefix and name the def and the
  contradiction; never redesign it.**

**RUNS BESIDE.** Against every chain beside you, a generated file (`landing_key.json`, `data-root.generated.json`,
`BASELINE`) is regenerated by the lander and never merged.
- **evd** has landed (WAITS-ON). Its `_splits_hold_validation` names none of what link 1 freezes (census 1 at
  `b3c08fa44` equals `064d685f3`'s).
- **r21d2** (`briefs/r21d2-the-catalogue-is-read-by-its-root-and-a-call-key-meets-its-models-range.md`, resuming
  r21d's links on `wip/r21d`; running).
  - **No shared source def.** Its files (`config/paths.py`, `maintenance/landing.py::entry_root`, the bench node
    files, `domain/campaign.py`, `infrastructure/llm/reuse_cache.py`, `store/stores.py`, `docker_host.py`,
    `domain/run_handles.py`, `harbor.py`, `dspy_module.py`, `openai_compat.py`) are none of yours. Your link 1 only
    drops `steps.py`'s import of `config/paths.py`.
  - **Shared:** the tail of `STEPS` (one `Step` each, both `translate=None`) and the landing key.
  - **One shared key part:** r21d2's link 2 drops `DeterminismClamp.temperature`'s `le=2.0`. The clamp sits under
    `CampaignConfig.determinism` (`campaign_config.py:266`), inside `CampaignLayer`, so after your link 2 it also
    moves `dataset definition`. If you land first, r21d2's re-chained key delta moves five parts (its four plus
    `dataset definition`); this is expected, not its stop. If r21d2 lands
    first, your base holds its step and yours follows it. Otherwise the lander re-chains whichever lands second
    (from-key = the first's to-key, to-key regenerated). Do not wait for r21d2.
- **B1 of the evaluator root** (`briefs/evaluator-root-plan.md` § 4). **Shared, by def:**
  - `steps.py`: B1's translator and `Step` at the tail; yours are the head, the named old defs and one tail `Step`;
  - `datasets/prompts.py`: B1 edits `held_form`; you delete `_authored_fields` and edit `origin_prompts`.

  Not ordered: whichever lands second rebases its hunk. **What r18f changes for B1:** B1 adds
  `CampaignConfig.evaluator` and reshapes `scoring`. After your link 2 the `dataset definition` part hashes
  `CampaignLayer`, so B1's key print names that part. The key itself moves either way (the `mint-campaign` command
  part already hashes `Sent[CampaignLayer]`). An account `dataset.yaml` whose `campaign` states a knob B1 reshapes
  already refuses the landing until B1's step translates it (`definition_layer` validates `CampaignLayer` there
  today).
- **B2** lands after you (the plan's one edge on r18f): it removes `PipelineData.judge_readings`, which after link 2
  moves `archive cells` and no longer `archive cold`. You own `COLD_ROW` and `decode_cold` in
  `measurement_archive.py`; B2 owns the rest of that file.
- **r16h** (`briefs/r16h-a-cells-parts-are-read-once.md`, briefed). **Shared:**
  - `steps.py`'s import block (its tail step reads `OPTIMIZER_REUSE_DIR`, `JUDGE_REUSE_DIR` and `Scope`, as
    `_reuse_caches_cleared` does);
  - the `STEPS` tail and the landing key.

  r16h builds after B2 (or before B1), and B2 renames the judge reuse cache's directory. So at r16h's key the
  archive roots are `_ARCHIVE_ROOTS` and the judge cache has B2's name (or `judge_reuse`, before B1).
  - If r16h lands first, census 1 finds its step, and you freeze it with D2's names and the values at its key.
  - If you land first, the lead amends r16h's two passages (its `:247-249` and `:542-543`) to spell
    `_ARCHIVE_ROOTS` and the two caches at its key, and D4's probes hold it there.
- Any other chain beside r18f: the lead checks the file sets first.

## What this lane decides (final)
- **D1. A step imports only `migration.py`'s closure.** After link 1, `steps.py`'s `promptpotter` imports are four
  lines, each already inside `migration.py`'s static closure:
  - `application.maintenance.migration`;
  - `infrastructure.store.io`, the file primitives `parse_yaml`, `yaml_text`, `prune_empty_dirs`, `remove_bare_dir`
    and `rmtree_robust` (plus `probe_lock` in branch B);
  - `shared.clock` (`epoch_seconds`);
  - `shared.hashing` (`stable_hash`).

  Gone: `config.paths`, `infrastructure.data_root`, `infrastructure.holders`, `infrastructure.store.file_kinds`,
  `infrastructure.store.measurement_archive`, and `io`'s three constants (`CAMPAIGNS_DIR`, `CYCLES_DIR`,
  `STAMP_FILE`). `ruff format` wraps the `io` line as it likes: D4's probes count the `from` line either way.
- **D2. A frozen literal is the value at its step's key, and its name never contains a live name**, so the zero
  probes stay exact. At `064d685f3`:
  - every value below last changed before v0.9.1. These are the patterns run:
    - `git log -1 -G"^<NAME> = " <BASE> -- promptpotter` for each module constant: each on or before 2026-11-27;
    - `-G'COLD = \(|CELLS = \(|CONFIG = \(|INDEX = \('` on `measurement_archive.py`: `ArchiveFile`'s rows,
      2026-10-28;
    - `-G"ARCHIVE_HOME = |ACCOUNT = \("` on `file_kinds.py` and `data_root.py`: `Scope`'s rows.

    **Three hits after v0.9.1 are pre-cleared, values unchanged:**
    - `05bac7201` (2026-12-03, after the tag) moved `Scope`'s rows with equal text;
    - `e8d20dad5` (2026-12-11) moved `PROJECTS_DIR = "projects"` between files with equal text. It expands inside
      `Scope.ARCHIVE_HOME.prefixes` and `CHARGES.patterns`;
    - `archive_glob` is a def first written on 2026-12-09 (`395de03df`). It composes `MEASUREMENTS_DIR` and
      `ArchiveFile`'s rows, both unchanged since October;
  - every step a frozen site serves sits after v0.9.1's key in `STEPS`. v0.9.1's key is the to-key of the
    `6af47ef7f9288c63` step (`test_landing_steps.py::_PRE_BOOK_KEY`). The first site is `x25 boxlog`'s
    `_job_lines`, and `_mend_pipelines` serves `_outer_rows_carry_their_inner_bill` and
    `_cell_rows_count_their_unread_sends`, both later;
  - so each value at its step's key is today's, except the charges book, which moved twice after v0.9.1
    (`charges.jsonl` → `charge_book.jsonl` → `money_book.jsonl`, 2026-12-04). Its one site, `_place_spellings`, is
    called by `_campaigns_lie_with_their_asker`, whose `Step` sits after `x26 limits2: every limit on the book`.
    So its key's book is `projects/*/money_book.jsonl`, as several steps already spell it.

  **The names are final** (r16h and later steps read them). Recount each value at your base and print it (§ Link 1's
  throwaway):

  | Today's expression | Value | Frozen as |
  |---|---|---|
  | `Scope.ARCHIVE_HOME.prefixes` | `("projects/*", ".archives/*")` | `_ARCHIVE_ROOTS` |
  | `archive_glob(ArchiveFile.CELLS)`, `.COLD`, `.CONFIG`, `.INDEX` | `measurements/cells/*.jsonl`, `measurements/cold/*.jsonl.gz`, `measurements/configs/*.json`, `measurements/index.jsonl` | `_CELL_FILES`, `_COLD_FILES`, `_CONFIG_FILES`, `_INDEX_FILE`, each read through one helper `_archived(tree, glob)` = `tree.files(*(f"{root}/{glob}" for root in _ARCHIVE_ROOTS))`, which the six generator expressions share |
  | `ArchiveFile.CONFIG.folder`, `.suffix`, `.key_of(name)` | `configs`, `.json`, the stem where it is a 32-hex address | the literal path, and `_config_key_of(name)` over `_CONTENT_ADDRESS = re.compile(r"[0-9a-f]{32}")` |
  | `MEASUREMENTS_DIR` (in `_archive_locks_are_one_file`) | `measurements` | `f"{root}/measurements/**/*.lock"` over `_ARCHIVE_ROOTS` |
  | `CAMPAIGNS_DIR`, `CYCLES_DIR`, `STAMP_FILE` | `campaigns`, `cycles`, `.stamp` | inline literals, no new name, as the steps at `steps.py:1993`, `:2419` and `:3572` already spell `"campaigns"` and `"cycles"` |
  | `READOUT_POINTER` (in `_SPELLINGS_READ`) | `logs/latest-readout-path.txt` | the literal in the table, which already states 818388667's kinds |
  | `CHARGES.patterns` | `("projects/*/money_book.jsonl",)` | the literal |
  | `(OPTIMIZER_REUSE_DIR, JUDGE_REUSE_DIR)` | `("optimizer_reuse", "judge_reuse")` | `_REUSE_CACHES`; each `tree.did` message reads byte-equal |

  None of the new names (`_ARCHIVE_ROOTS`, `_CELL_FILES`, `_COLD_FILES`, `_CONFIG_FILES`, `_INDEX_FILE`, `_archived`,
  `_config_key_of`, `_CONTENT_ADDRESS`, `_REUSE_CACHES`; D6's `DefinitionLayer` and `listing_card`) is taken under
  `promptpotter`, `scripts` or `tests` at `b3c08fa44` (`git grep -nw`). No literal `steps.py` already holds has their
  values: `_WORKSPACES` (`:42`) is `("projects/*", ".inner/*/*")`, not the archive roots.

  **A name is the value at the key of the steps that read it.** `_REUSE_CACHES` is the pair at
  `_reuse_caches_cleared`'s key. B2 renames the judge reuse cache's directory, so a step whose key follows B2's
  spells that cache under B2's name, beside `_REUSE_CACHES` and never through it.
- **D3. No step asks a live process.** `land` is the one door that refuses a live writer:
  - on the root it walks no step while any other producer's lock (`jobs/producers/*.lock`, the `producer lock`
    kind) is held (`if writes and live is not None`);
  - on a dry run it proves on the clone and names that writer (`held_by`).

  A step's own probe is a second door onto that refusal.
  - **`_job_lines`: its `producer_alive` probe goes, and its job ends at its last stamp.** On the clone, `_own_locks`
    replaces every `producer lock` file with its own empty, unheld one. A producer id is a pid plus random bytes
    (`producer_lock.py::this_producer`), so no job file the step translates names the lander's own token. Only
    `land` and tests walk steps (`translated`), and no test pins the refusal
    (`git grep -n "a live job: pause" <BASE> -- tests` prints nothing at `b3c08fa44`).
  - **`_s2_holders`: its `probe_lock` goes in branch A, and the lock files are removed and counted as today.** The
    cycle `producer.lock` and `pass.lock` it probes have no row in today's `KINDS`, so `_own_locks` leaves them as
    hard links. The clone's probe then reads the root's OS lock, and a dry run past a live pre-s2 writer refuses on
    the clone where `land` says it proves past one and names it (`landing.py`'s comment on that refusal).
    Branch A holds if every process that took those locks also held a producer token, which `land` then refuses
    on. Link 1's probe 0 checks that at the two releases that wrote them, and `probe_lock` leaves `steps.py` with it.
    In branch B the hunk is not built.
- **D4. The rule is written where steps are authored, and held by probes.** `steps.py`'s module docstring names the
  four modules a step may import and says a step asks no live process. `promptpotter/application/CLAUDE.md` gains
  one sentence after its landing paragraph (`:33` at `b3c08fa44`, "A registry whose members import back up the
  stack completes in `maintenance/landing.py::complete_registries`"), with three probes:
  - `<!-- probe: git grep -cE "^(from|import) promptpotter\." -- promptpotter/application/maintenance/steps.py == 4 -->`;
  - `<!-- probe: git grep -cE "^from promptpotter\.(application\.maintenance\.migration|infrastructure\.store\.io|shared\.clock|shared\.hashing) import" -- promptpotter/application/maintenance/steps.py == 4 -->`;
  - and, since those four modules also export or re-export today's place constants (`io.py` re-exports
    `MEASUREMENTS_DIR`, `JOBS_DIR`, `FOLD_CHECKPOINTS_DIR`, `PROJECTS_DIR` and `INNER_TREES_DIR`):
    `<!-- probe: git grep -cE "\b(STAMP_FILE|STAMP_EPOCH_FILE|CAMPAIGNS_DIR|CYCLES_DIR|DRAFTS_DIR|ARCHIVE_HOMES_DIR|WORKSPACE_STATE_DIR|WORKSPACE_SHAPES|ARCHIVE_LOCKS_FILE|PROJECTS_DIR|INNER_TREES_DIR|MEASUREMENTS_DIR|JOBS_DIR|FOLD_CHECKPOINTS_DIR|ADDRESS_HEX|ID_HEX)\b" -- promptpotter/application/maintenance/steps.py == 0 -->`
    (14 at `b3c08fa44`).

  The first two admit exactly those four modules and the third admits none of their place constants, so a later
  step that imports today's names turns `doc-claims` red at its own commit.

  In `infrastructure/store/CLAUDE.md`, "Every archive path is built from `measurement_archive.py::ArchiveFile`"
  gains "but a step's, which spells its key's (`application/maintenance/steps.py`)". Its probe
  (`MEASUREMENTS_DIR\s*/` 0) is unchanged.
- **D5. The cold row hashes the four keys it stores.** `COLD_ROW`'s `pd` is a record of exactly
  `UNREAD_PIPELINE_KEYS`, each optional, any other key ignored (`typed_record(open=False)` is `extra="ignore"`,
  which is right here). Its hints are taken from `PIPELINE_ROW`'s over `sorted(UNREAD_PIPELINE_KEYS)`: one
  declaration, never retyped, in a stable order.
  **The reader's mechanism is fixed:** `decode_cold` keeps a line's `pd` keys that are among the four, then calls
  `PipelineData.from_wire` on them, the reader it uses today. It never validates through a pydantic adapter, which
  could refuse a `turns` shape `from_wire` takes and so drop a CACHE file silently. A `pd` key outside the four is
  not read. This matches `rejoined`, which never read them back, and no file is refused. A later rewrite of that
  file (`rewrite_cell_file`, `whole`) drops such a key: report it.
  - Each key is optional because a compaction files only the non-`None` ones (`archive_maintenance.py`) and
    `PipelineData.wire` writes no default.
  - The set has only grown: two keys, then three, then four, since 2026-09-02. Between 2026-09-01 and 2026-09-02 it
    held `result_ranking` and `final_ranking`, which a cold file from that day may still hold and nothing reads.
  - `_encode_cold` already writes only the four.
- **D6. A definition layer is one `StrictModel` its reader validates through**, `DefinitionLayer` in
  `dataset_access.py` (`domain/strict_model.py`, `extra="forbid"`, unlike the cold record; the name is free at
  `b3c08fa44`). It has five optional fields, each `None` where the YAML leaves it out or states it `null`;
  callers still read a section as `data.get(key) or {}`. Its fields are the sections, so `_SECTIONS` (`dataset_access.py:109`, read only by
  `definition_layer`) goes.
  - `campaign: CampaignLayer`;
  - `card: DatasetCard`. `DatasetCard` (`dataset_access.py:152`, today a frozen dataclass, never served: the listing
    copies its two strings) becomes that `StrictModel`, frozen, of `title` and `summary`, each non-blank text. A card
    then has one type, never a model beside the dataclass;
  - `pipeline`, `source`, `panel`: `dict[str, Any]`.

  **Why three sections stay open here:** a layer is partial, and these three are typed only once the layers are
  folded. Their typed readers run on the fold, never on one file: `domain/dataset_source.py::Source.of` for
  `source`, and the connector's `experiment_model` for `panel` (hashed in the landing key's `panels` part). A
  `pipeline` section folds node by node. So the landing reads them as mappings, as today, and the record hashes
  them so. Whether a layer's `pipeline` is owed its own typed per-node model is not this lane's; the lead decides.
  - `definition_layer` validates through one `TypeAdapter` of that model and returns the YAML mapping untouched,
    as today: callers fold raw sections, and a validated `campaign` would be a model instance in the fold.
  - A `ValidationError` becomes the `ValueError` its file read names, worded through
    `shared/errors.py::validation_reason`, as the campaign refusal is today.
  - `_DEFINITION` hashes that model. `_card` keeps only the listing's normalization (title stripped, summary on one
    line).
  - **`dataset_access.py::dataset_card` is renamed `listing_card`.** `views/render/export.py::dataset_card` is
    another def of that name (an export's README). The rename touches the def, its one caller
    (`dataset_access.py:440`) and the docstring mention at `authored.py:322`; `listing_card` is free at
    `b3c08fa44`.

  **Three refusals are new:**
  - a sixth top-level key: no reader reads one, and no file a release wrote holds one (§ Census 5, 6);
  - `card: {}`: a stated card holds both keys, and an absent or `null` card is no card;
  - a section stated as an empty non-mapping (`pipeline: []`, `campaign: ""`): base passed it through `or {}`. A
    section is a mapping, `null` or absent.

  A card with a third key, or a blank or non-text title or summary, is refused, as base already refuses it.
  **Non-blank** is base's `text.strip()`: a whitespace-only string is refused. `StringConstraints(min_length=1)`
  (`domain/prompt_block.py:115`) admits one, so it is not enough alone; you pick the spelling, and it lands in the
  hashed schema. `_card`'s positional `DatasetCard(title, summary)` becomes keyword.
- **D7. An origin is one model, `{node: {field: text}}`, read once.** `origin_layer` validates through one
  `TypeAdapter(dict[str, dict[str, str]])`, and `_ORIGIN` hashes it. `read_dataset_origin`,
  `DefinitionDocuments.origin` and `DatasetDefinition.origin` are typed `dict[str, dict[str, str]]`.
  - **`prompts.py::_authored_fields` is deleted,** with its `OperatorInputError` import (`InputAuthor` stays). It
    spelled the same rule a second time, after the read. A file's origin is now refused at its read.
  - An in-memory origin is typed text where it is built: `mint.py` takes `CheckinDraft.committed_prompts`, and
    `teleprompter.py` passes `{}`.
  - `origin_prompts` builds `NodePrompt(fields=dict(origin[node]))`.
  - **The refusal that is new:** a non-text field under a node no resolved graph runs. Before, only a node on the
    graph was checked, and only at Start. No file a release wrote holds one (§ Census 5, 6).
- **D8. One empty step.** The three parts move and no file on disk changes shape: one tail
  `Step(<from>, <to>, "kinds: a definition, an origin and a cold row hash what their reader reads; no file's shape")`
  with `translate=None`, from the key your base is at to your tip's. It needs no home (`tests/CLAUDE.md`
  § Step homes).
- **Not this lane, said once:** the step-homes gate key does not narrow. `scripts/gatehouse/graph.py` keys the walk
  on `ENGINE_RUNTIME` plus `STEP_HOMES_READS`, and the walk runs `plan_landing`, which reads the engine whatever
  `steps.py` imports. The row's re-test is the import closure, and that is what closes.

## Census (no commit; its output opens the report; recount each at your base)
A hit outside § File set is a cut: one line under "Rows to file". Three cuts stop the chain.

1. **Every use of a name link 1 freezes.**
   `git grep -nE "\b(CAMPAIGNS_DIR|CYCLES_DIR|STAMP_FILE|MEASUREMENTS_DIR|JUDGE_REUSE_DIR|OPTIMIZER_REUSE_DIR|READOUT_POINTER|CHARGES|archive_glob|ArchiveFile|Scope|producer_alive)\b" <BASE> -- promptpotter/application/maintenance/steps.py`:
   34 lines at `b3c08fa44`. 8 are in the import block, and 26 are use lines in 12 defs and 2 module tables
   (§ File set).
   - A use in a def not listed there is frozen too, under D2's names, and named in the report. That is a step
     landed after `b3c08fa44`: r16h's (`OPTIMIZER_REUSE_DIR`, `JUDGE_REUSE_DIR`, `Scope`), r21d2's or B1's.
   - `git grep -n "probe_lock" <BASE> -- promptpotter/application/maintenance/steps.py`: the import and
     `_s2_holders` alone.
2. **Every importer of `steps.py`, and every patch of a name it imports.**
   `git grep -nE "maintenance\.steps import|steps\.(producer_alive|probe_lock|CHARGES|archive_glob|Scope|ArchiveFile|MEASUREMENTS_DIR|CAMPAIGNS_DIR)" <BASE> -- promptpotter scripts tests`:
   `landing.py`, `tests/edges/test_fork_mint_step.py`, `test_landing.py`, `test_landing_steps.py`,
   `test_step_homes.py`, each importing `STEPS` alone. No hunk.
3. **Every holder of the three kinds' readers.**
   `git grep -nE "\b(COLD_ROW|decode_cold|_encode_cold|definition_layers?|origin_layer|_DEFINITION|_ORIGIN|DATASET_ORIGIN|_authored_fields|_card|dataset_card|DatasetCard|_SECTIONS)\b" <BASE> -- promptpotter scripts tests`:
   - `data_root.py`: the imports and the three rows;
   - `dataset_access.py`;
   - `measurement_archive.py`: `decode_cold` is read at the cell rewrite and at `read_cold`;
   - `landing.py`: `DATASET_ORIGIN`, read only, no hunk;
   - `prompts.py`;
   - `authored.py`: `definition_layers`, read only, and the `dataset_card` docstring mention (D6's rename).

   Skip `config/settings.py::_ORIGIN` (a URL pattern) and `views/render/export.py::dataset_card` (the export's
   README, which D6's rename leaves alone).
4. **Every builder of an in-memory origin.** `git grep -nE "DefinitionDocuments\(|origin: dict\[" <BASE> -- promptpotter`:
   `mint.py` (built from `committed_prompts`, typed text), `teleprompter.py` (`origin={}`), `authored.py` (the two
   annotations), `dataset_access.py`. Any other builder is a stop: D7's deletion assumes every in-memory origin is
   typed text.
5. **What the tree holds, read by the new readers** (link 2's throwaway prints it):
   - Every tracked definition (29 files at `b3c08fa44`):
     `git ls-tree -r --name-only <BASE> | grep -E "(^|/)(dataset|family|defaults)\.yaml$"`. Their top-level keys
     are `campaign` 20, `pipeline` 21, `source` 15, `panel` 12, `card` 5, and nothing else. Each section is a
     mapping, and each card is full.
   - Every tracked origin, `... | grep -E "(^|/)origin\.yaml$"`: 9 files (3 shipped, 6 research). Every value is
     `{node: {field: text}}`.
   - The step homes hold no `dataset.yaml` and no `origin.yaml`, and one cold file
     (`tests/edges/step_homes/3249cfc19458a92d/projects/default/measurements/cold/4a75f48091ae98fa367206fe60fadd05.jsonl.gz`:
     20 lines, `pd` keys `total_time` and `reasoning_trace`).
   - Test-built definitions and origins
     (`git grep -nE "origin\.yaml|ORIGIN_FILE|write_own_definition" <BASE> -- tests ':!tests/edges/step_homes'`):
     - `test_landing.py`'s wipe fact writes the sections `source`, `pipeline` and `campaign`, and no origin;
     - `test_landing_steps.py::_uploaded_as_v09x` and the reply-form step's fact write origins whose fields are all
       text;
     - `tests/world.py` only unlinks one.

     No test pins `_authored_fields`' refusal (`git grep -n "pipeline_config_invalid\|starting prompt" <BASE> -- tests`
     prints nothing).
6. **What every release wrote** (in place of the desk read, which a cloud runner has not):
   - At `v0.9.0`, `v0.9.1`, `v0.9.2` and `<BASE>`,
     `git grep -nE 'write_yaml\(staged / (ORIGIN|DEFINITION)_FILE|return \{"source"|def committed_prompts|origin=\{\}' <rev> -- promptpotter`
     prints the one writer at each, `dataset_access.py::write_own_definition`:
     - a definition of the three sections `source`, `pipeline` and `campaign`, never a `card`;
     - an origin from `committed_prompts -> dict[str, dict[str, str]]`, or `{}`.
   - `git grep -nE "write[a-z_]*\(.*(DEFINITION_FILE|ORIGIN_FILE|dataset\.yaml|origin\.yaml)" <rev> -- promptpotter ':!promptpotter/application/maintenance/steps.py'`
     prints that writer alone. The one step that writes an origin, `_origins_leave_the_form_to_the_scorer`, writes
     back what it read, moving one text field into another, and refuses a non-text field on the node it edits.
   - `git grep -nE "copytree|copyfile" <rev> -- promptpotter` names no copy into a `datasets/` tier. At
     `b3c08fa44` it prints two: the webapp bundle's index (`webapp_bundle.py`; `health.py` at v0.9.0) and
     `io.py::link_tree`, the proof's clone of the root's own files.
   - So no shape a key from v0.9.0 on wrote meets D6's or D7's new refusals, and the step is rightly empty. A
     hand-edited file refuses, named, in the desk and box dry runs.

## File set (every def changed and every holder; any other file is a cut)
- `maintenance/steps.py`, link 1:
  - the module docstring (D4) and the import block (D1);
  - the module tables `_INNER_PATH` and `_SPELLINGS_READ`, and D2's new names and its two helpers;
  - the defs `_job_lines` (D3), `_adopted_reads_named`, `_cells_state_how_their_reply_was_asked`, `_asked_slot`,
    `_archive_locks_are_one_file`, `_params_are_one_map`, `_spawns_name_no_cycle`, `_borrowed`,
    `_campaigns_lie_with_their_asker`, `_place_spellings`, `_mend_pipelines` and `_reuse_caches_cleared`, each
    only where it names a frozen name;
  - `_s2_holders` (D3, branch A);
  - census 1's later hits.

  Link 2: one tail `Step` (D8).
- `data_root.py`: `_DEFINITION`, `_ORIGIN`, and their imports (D6, D7). `COLD_ROW`'s row changes by its import alone.
- `dataset_access.py`: D6 and D7, by the defs in § FILE SET.
- `measurement_archive.py`: `COLD_ROW`, `decode_cold` (D5). No other def.
- `datasets/prompts.py`: `_authored_fields` and its `OperatorInputError` import deleted, `origin_prompts` (D7). Not
  `held_form`.
- `datasets/authored.py`: the two `origin` annotations (D7) and the docstring mention at `:322` (D6's rename).
- `application/CLAUDE.md`, `infrastructure/store/CLAUDE.md`: D4.
  - The second also gains, on its `KINDS` line ("its shape its reader's own model"), the clause "a definition's
    `pipeline`, `source` and `panel` sections are open at the landing read, typed on the fold" and the probe
    `<!-- probe: git grep -cE "Parsed\([a-z_]+, dict\[str, (dict\[str, )?Any\]" -- promptpotter/infrastructure/data_root.py == 0 -->`
    (2 at `b3c08fa44`).
  - The probe checks a kind's top-level shape alone: no kind's row is an open `Any` dict. It says nothing of the
    three open sections inside the definition model, and the rule sentence says no more than that.

**Read, never edited:** `maintenance/landing.py`, `maintenance/migration.py`, `maintenance/archive_maintenance.py`,
`infrastructure/holders.py`, `infrastructure/producer_lock.py`, `store/file_kinds.py`, `store/io.py`,
`domain/scoring.py`, `domain/draft_edit.py`, `domain/checkin_draft.py`, `domain/dataset_source.py`,
`initialization/mint.py`, `presentation/teleprompter.py`, `scripts/build_specs.py`, `scripts/gatehouse/`,
`tests/edges/step_homes/`, and every holdout file.

## Symptoms at `b3c08fa44`
1. **A `CampaignConfig` knob's retirement moves no part that names account definitions.** `definition_layer`
   validates `CampaignLayer` at the landing's read, so an account `dataset.yaml` stating a retired knob refuses the
   landing. Yet the key part a chain prints for it is the `mint-campaign` command's, never `dataset definition`.
   Fixed by link 2.
2. **`steps.py`'s docstring states the rule its imports break** (it imports `ArchiveFile`, `CHARGES`, `archive_glob`
   and `Scope`, today's tables). Fixed by link 1.
3. **Two steps ask a live process `land` already refused** (D3). Fixed by link 1 (branch A).
4. **Steps read the disk past `StepTree`.** `StepTree` lists the root once and keeps that listing by the steps'
   own writes and removes (`migration.py::StepTree._listed`). Twelve lines read the disk directly instead:
   `git grep -nE "\.is_file\(|\.glob\(|\.iterdir\(|\.exists\(" <BASE> -- promptpotter/application/maintenance/steps.py`
   prints 12 at `b3c08fa44` (`:1183`, `:1282`, `:1302`, `:2267` among them). That is a second door into one state,
   outside R18's rows. Report only; no hunk.
5. **Not R18's; for R13 ("a fact is filed once; state is its fold"). Report only; no hunk.** A cell's standing
   answer is folded by two rules in `measurement_archive.py`:
   - `standing` (read by `archive_queries.py::load_population`) keeps per sample key the last live answer, and an
     errored or deprecated one only where nothing live is filed;
   - `ReplayFeed.advance` (a walk's replay) serves a live answer first, then the higher provenance grade, then the
     oldest, and never a hole or an answer under `REUSABLE_MIN_GRADE`.

   One configuration's cell can so read one answer in its population and another in a run's replay. The grade
   floor is the replay's admission; the order is the fold, and should be one.

## Link 1 [no key]. A step holds its key's literals and asks no live process
**Probe 0, first (it picks the branch).** At `05bac7201^` (before x24) and at `2c1eebe15^` (before the s2 step),
print:
1. `git grep -nE "ProducerHold\(" <rev> -- promptpotter`: two callers,
   `initialization/open_cycle.py::enter_cycle` and `jobs/launcher/admission.py::_open_pass`.
2. `git grep -nwE "hold_cycle|hold_pass" <rev> -- promptpotter`: taken only in `producer_lock.py` and
   `run_phase_control.py::ProducerHold.__init__`.
3. `git grep -nE "enter_cycle\b" <rev> -- promptpotter/application`: called from `runner/entry.py::run_held` (after
   the job's `LaunchMove.START`) and from `open_cycle.py::_rebased` (inside a held run).
4. Every `run_held` process holds a producer token:
   - its job was made by `jobs/launcher/opening.py`'s `job_registry.create`, or claimed (`LaunchMove.CLAIM`), in
     the same process;
   - a job handed to a spawned process (`jobs/spawning.py::start`) is adopted there before it runs:
     `job_registry.adopt` then `tell_spawner` (`runner/entry.py::run_job` and `queued_launch.py` at `05bac7201^`,
     `worker.py::work` at `2c1eebe15^`). Print `git grep -nE "job_registry\.adopt|tell_spawner\(" <rev> -- promptpotter`;
   - `create`, `CLAIM` and `adopt` each stamp `jobs/registry.py::_producer()`, which mints `this_producer` in the
     process that stamps;
   - `_open_pass` calls `request_jobs` before its `ProducerHold`.
5. The token lies where `land` looks today: `producer_lock.py` names `jobs_dir / PRODUCERS_DIR / f"{producer_id}.lock"`,
   and `config/paths.py::jobs_dir` is `projects_root.parent / JOBS_DIR` with `JOBS_DIR = "jobs"`,
   `PRODUCERS_DIR = "producers"`, at both revisions and at `<BASE>`.

**All five hold at publish → branch A:** `_s2_holders` loses its `probe_lock` (D3) and R18 closes DONE.
**Any one fails → branch B:**
- `_s2_holders` is left as it stands and `probe_lock` stays in D1's list.
- Name the caller that held no token. R18 stays PARTLY, and its second row is reworded for the report:
  "**`_s2_holders` asks a live process** (r18f, 12-18): `maintenance/steps.py::_s2_holders` probes each cycle
  `producer.lock` and `pass.lock` with `probe_lock`, because `<the caller>` took them with no producer token for
  `land` to refuse on; and the clone's hard link reads the root's lock, so a dry run past that writer refuses on the
  clone. Root: every holder is a producer `land` refuses on. **Re-test:**
  `git grep -c "probe_lock" -- promptpotter/application/maintenance/steps.py` 2 → 0."

**Probes** (print before and after):

| Probe | At `b3c08fa44` | Target |
|---|---|---|
| census 1's grep, `-c` | 34 | 0 |
| `git grep -cE "^(from\|import) promptpotter\." -- promptpotter/application/maintenance/steps.py` | 9 | 4 |
| the D4 allow-list probe | 4 | 4 |
| the D4 place-constant probe | 14 | 0 |
| `git grep -c "producer_alive" -- promptpotter/application/maintenance/steps.py` | 2 | 0 |
| `git grep -c "probe_lock" -- promptpotter/application/maintenance/steps.py` | 2 | 0 (branch A), 2 (branch B) |
| **the row's re-test**, run as printed: `python -c "import sys, promptpotter.application.maintenance.migration; a={m for m in sys.modules if m.startswith('promptpotter')}; import promptpotter.application.maintenance.steps; print(sorted({m for m in sys.modules if m.startswith('promptpotter')} - a))"` | 69 modules (measured on main, `60157bdea`; print yours) | `['promptpotter.application.maintenance.steps']` |
| `python scripts/gate.py --only doc-claims` | green | green, with D4's probes |
| `git diff --stat <BASE> HEAD -- promptpotter ':!promptpotter/application/maintenance/steps.py' ':!promptpotter/application/CLAUDE.md' ':!promptpotter/infrastructure/store/CLAUDE.md'` | - | empty |
| `python -X utf8 -m pytest tests/edges/test_step_homes.py tests/edges/test_landing_steps.py tests/edges/test_landing.py tests/edges/test_fork_mint_step.py -q` | green | green |

The ledger's "176 of 439" was r30k's static count. The runtime set above is the re-test this link closes: a module
`steps.py` loads beyond `migration.py`'s is a module outside that closure.

**The printed throwaway** (never committed). For each row of D2's table, it prints today's expression evaluated at
`<BASE>` (`python -c` in the base worktree, house rule 7) beside the literal at your tip, equal. It also prints D2's
two orderings:
- each constant's last move (`git log -1 --format=%ad -G"^<NAME> = " <BASE> -- promptpotter`) against v0.9.1's tag
  date, with D2's three pre-cleared hits printed as moves of equal text;
- each frozen site's `Step` row index after the `6af47ef7f9288c63` row.

Never type a value: print it. `git log -S` on a step def finds the 2026-12-17 regroup, never its first commit, so
order by `STEPS` rows.

**Stop-ifs:**
- A constant moved after a step that reads it, beyond D2's three pre-cleared hits (D2's orderings fail at your
  base): stop, name the constant and the step. That step spells its own key's value, and that one site is the
  brief's to decide.
- A step-home count moves (`test_step_homes.py` prints a `tree.did` message or count that differs from base): stop,
  name the step.
- A test asserts `_job_lines`' or `_s2_holders`' refusal: name it. If it builds its live holder through
  `translated` alone, never through `land`, delete it in this commit as a fact pinning the mechanism D3 removes,
  and name it in the body.

## Link 2 [L]. A definition, an origin and a cold row hash what their reader reads
**Probes** (print before and after):

| Probe | At `b3c08fa44` | Target |
|---|---|---|
| `git grep -cE "Parsed\([a-z_]+, dict\[str, (dict\[str, )?Any\]" -- promptpotter/infrastructure/data_root.py` | 2 | 0 |
| `git grep -c "Required\[PIPELINE_ROW\]" -- promptpotter/infrastructure/store/measurement_archive.py` | 1 | 0 |
| `git grep -c "def _authored_fields" -- promptpotter/application/datasets/prompts.py` | 1 | 0 |
| `git grep -c "_card(data.get" -- promptpotter/infrastructure/store/dataset_access.py` | 1 | 0 |
| `landing_key.json` parts moved, old → new | - | exactly `archive cold`, `dataset definition`, `dataset origin`, and `key` |
| `SERVED_CONTRACT` | print | unchanged |
| `python scripts/gate.py --only doc-claims` | green | green, with the store probe |

**The printed throwaway** (never committed). Items 1 to 6 run before link 2's commit. Items 7 and 8 run after it:
restore each with `git checkout HEAD -- <the file you edited> <the generated files>`, never `git checkout -- .`.
Base reads run in the base worktree (house rule 7).
1. Every tracked definition (census 5, 29 files) read by base's `definition_layer` and by yours: each loads at both,
   returning equal mappings.
2. Every tracked origin (9) the same, through `origin_layer`.
3. The step-home cold file decoded at base and at tip: equal `MovedFields`, line for line. That file holds two of
   the four keys, so also: one `MovedFields` holding all four (a `turns` tuple and a `step_phases` map included)
   encoded and decoded at tip equals itself, and equals base's decode of the same bytes.
4. A typed cold line whose `pd` adds `result_ranking` (as a file compacted on 2026-09-01 may hold): it loads at
   both. At tip the pipeline holds only the four keys, and `rejoined` on it returns the same answer as at base.
5. A typed origin `{node: {field: 3}}` refused at tip, naming the file and the field; admitted at base.
6. Four typed definitions: one with a sixth top-level key, one with `card: {}`, one with `pipeline: []`, and one
   whose card holds a third key. At tip all four are refused. At base the first three are admitted and the fourth is
   refused.
7. **The first re-test:** a throwaway edit adds one optional field to the card model. `python scripts/build_specs.py`
   then moves `dataset definition` and no other part. Print the parts, then restore.
8. **The second re-test:** a throwaway edit adds `probe: str | None = None` to `PipelineData`, and
   `build_specs.py` runs at your tip and in the base worktree. At tip `archive cold` is unmoved; at base it moves.
   `archive cells` moves at both. Print both, then restore each tree.

**The step.** D8: empty, at `STEPS`' tail, from the key your base is at to your tip's. The lander re-chains it
against r21d2's, r16h's or B1's step if one lands first.

**Stop-ifs:**
- A part moves beyond the three named, or `SERVED_CONTRACT` moves: stop, name the part and the schema that reached
  it.
- A tracked definition or origin, or a step home, fails a new reader (throwaway 1, 2 or `test_step_homes.py`): the
  step would have to translate. Stop, name the file and the field. A translator needs a home that bites, which is
  not this brief's.
- A moved part does not hash deterministically: two `build_specs.py` runs print different digests for
  `archive cold`, `dataset definition` or `dataset origin`. Stop, name the part and the field.
- Census 4 finds an in-memory origin typed other than text: stop. D7's deletion of `_authored_fields` rests on it.

## Keys (the ledger's letters; the served contract named apart)
- **L (the landing key): moves once, in link 2, by one empty step at `STEPS`' tail.** The parts are `archive cold`,
  `dataset definition` and `dataset origin`; any other is the stop-if. Link 1 moves no part (`steps.py` is no part
  of the key): print the key unchanged at link 1's commit.
- **The served contract: unmoved.** Neither `DatasetCard`, `COLD_ROW` nor `DefinitionDocuments` is served, and
  `CampaignLayer` keeps its shape.
- **P, B (behaviour keys): none.** No member package changes. `--digests` at base and tip, line-equal.
- **T (treatment digests, cell addresses, root cycle ids, bank cuts): none.** `ReplayFeed.cell_key` and every cold
  `k` are untouched.
- **What moves beside, named for the operator:**
  1. A dataset's `origin.yaml` must state every starting prompt as text, on every node, including one the pipeline
     does not run. Before, only a node the run used was checked, and only at Start.
  2. A `dataset.yaml` states only its five sections (`pipeline`, `campaign`, `source`, `panel`, `card`), each a
     mapping or left out, and a `card` states both a title and a summary. An empty `card: {}` or `pipeline: []` is
     refused; leave it out instead.
  3. A landing stops before migrating while another process of the install is writing (as it did); no step asks it
     a second time, and a dry run past that process proves and names it instead of refusing (branch A).
  4. A future reshape of a dataset's `campaign` section, its card or its origin moves the landing key, so the
     landing migrates account datasets instead of refusing them.

## Lander's checks
1. `git diff --stat <BASE> arc/r18f` names only § FILE SET. Nothing changes under `tests/journeys`, `scripts/` but
   `complexity_ledger.py`'s `BASELINE`, nor under `promptpotter/application` but `maintenance/steps.py`,
   `datasets/prompts.py`, `datasets/authored.py` and `CLAUDE.md`.
2. **`python -m promptpotter land-data --dry-run` on the desk home** reads every account definition and origin
   through the new readers. A refusal naming a `dataset.yaml` or `origin.yaml` is D6's or D7's new refusal on a
   hand-edited file (census 6 rules out a written one). Fix the file by hand on the operator's word, or return the
   link to the brief; never open the shape. Before the box's next update, the operator runs the same dry run there.
   **The tiers no landing reads:** the install tier (`promptpotter/assets/datasets/`) and the checkout's
   `research/datasets/` are read at use, never by `KINDS`. Census 5 covers their tracked files. On the desk, list
   the untracked ones too (`git ls-files --others -- 'promptpotter/assets/datasets/**/*.yaml' 'research/datasets/**/*.yaml'`)
   and read each `dataset.yaml`, `family.yaml`, `defaults.yaml` or `origin.yaml` among them through the new readers.
3. The step sits at the tail of `STEPS`, re-chained against r21d2's, r16h's and B1's if any landed first; generated
   files regenerated, never merged. If r18f lands before r16h, amend r16h's brief to spell `_ARCHIVE_ROOTS` and
   the two reuse caches at its own key, the judge cache under B2's name once B2 has landed (D2).
4. The ledger:
   - **Branch A:** § R18 closes DONE with its two rows. The section's one paragraph keeps "Unobserved: `update.sh`'s
     `flock -w` riding out a probe's shared lock" (a box observation, not a row). The B-5 table row reads DONE.
   - **Branch B:** the first row goes, and the second is replaced by the report's reworded row.
5. `CHANGELOG.md` takes the report's lines.

## Report (`report.md` on `out/r18f-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON; the census (six classes, counts, new hits, each later step census 1 found);
- link 1:
  - probe 0's five items and the branch taken;
  - its ten probes;
  - the throwaway's D2 rows and orderings;
  - the runtime re-test's list;
  - D3's deletions and any test they took;
- link 2: its seven probes; the throwaway's eight items; the step from → to;
- the tip:
  - `--against <BASE>` (legs UNMOVED, count);
  - `--digests` at base and tip;
  - the landing key from → to with each part that moved;
  - `SERVED_CONTRACT` unchanged;
  - the tip's diff by file.

**Then:** each commit with +added / −deleted under `promptpotter/` and in test code; `test_lines` and `test_facts`
before → after; `package_lines` and any `BASELINE` raise with its reason; what was decided in-run.

**Appendices:**
- **CHANGELOG lines** (a user's view): "What moves beside" items 1, 2 and 4, reworded for a reader who has never
  seen the code.
- **Rows closed:** branch A, **Two kinds hash a shape other than the one they store** and **A step reads today's
  path constants and a live process**, R18 DONE. Branch B, the first, with the second reworded in full.
- **Rows to file:** none, unless a cut.
- **Symptoms:** `file:line`, symptom, suspected root (Symptoms 4 and 5 above among them).
