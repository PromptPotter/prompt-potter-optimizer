# n100-nemo-gym: a NeMo Gym environment is a Harbor panel, graded by its own verifier

**BASE:** `65f69db7e` (release/next, with the orchestrator's NeMo paragraph in `docs/operations/datasets.md` committed
first). `common.md` binds you; where it differs, this brief wins.
**SPEC:** issue #100 and this brief. No ledger section is yours; report rows to file.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why
A NeMo Gym environment has four parts, and each already exists here under another name:
- rows → `source:` plus a recipe, giving a `Bank` and `Sample.source_pin`;
- harness → the `agent` node (terminus-2, oracle, nop), with `NodeCall` standing in for the model server;
- verifier → `env_reward` on a labelless bank (`domain/scoring.py::is_verifier_graded`);
- per-task state → the Harbor trial; a rollout → a cell.

So a gym is a verifier-graded connector, and Harbor is its only member. What is missing is NeMo Gym's native
resources servers (`custom-gym-verifier`, 14 of 50 manifests at `8b431d9a`). Of the 27 `custom-gym-agent-loop`
manifests, 19 reuse `math_with_judge` or `reasoning_gym`. Upstream `gym dataset publish --harbor` converts task folders
only. It also refuses a verifier that reads `response`, and every native `verify()` read so far does.

## Decided
1. **Harbor only; no per-environment code.** `_harbor_tasks` reads any row, one layer `assets/panels/nemo-gym/` serves
   every native server, and a definition names the server and its rows. It reads only upstream's stable parts:
   - `environments/<env>/manifest.yaml` (`nemo_gym/environment/manifest.py::EnvironmentManifest`: SPDX `licensing`,
     `requirements.network`, `reward.range`, `resources_server`);
   - the row (`responses_create_params` plus verifier fields, `resources_servers/<s>/task_data.py::TaskData`);
   - `/verify` (`BaseVerifyRequest` = row + `response`);
   - `gym eval reverify` (no model; `checkpoint_verify = "replay"`);
   - each server's `uv.lock`.

   **Lines, estimated by def:** about +36 new `promptpotter/*.py` lines, 21 moved, 6 deleted, plus about 150 lines of
   template and definition data. The endpoint route (a served `/verify` graded like a judge) is about +125, plus an
   operator-run NeMo Gym server and an in-process `llm_only`, which does not exist. It is also a second grading door,
   which external-constraints.md and #100 refuse.
2. **First environment: `reasoning_gym`.**
   - Data: `nvidia/Nemotron-RL-ReasoningGym-v1@83f1d4a1`, CC-BY-4.0, ungated, 15,000 rows over 104 families (the
     strata).
   - Verifier: `reasoning_gym.get_score_answer_fn`, pure Python, no judge, no network.
   - Not `instruction_following`: IFEval is rejected in datasets.md, and its server downloads nltk data at start.
   - Not `mcqa` or `string_match`: a matcher grades them, so they enter as ordinary definitions.
3. **The verifier runs in a separate Harbor container** (`VerifierConfig.environment_mode = "separate"`), because
   reasoning_gym can generate and score its own tasks.
   - Its image is NeMo Gym `8b431d9a` plus `uv sync --locked` of the server.
   - `tests/test.sh` turns `{row}` and the answer artifact into `rollouts.jsonl` and
     `rollouts_materialized_inputs.jsonl`, joined on `_ng_task_index, _ng_rollout_index`.
   - It runs `gym eval reverify` with a config naming only the server, and writes `reward.json`.
   - If no reward is written, `_reward` makes the cell unscoreable, never 0.

   **Cost:** an oracle cell is $0 (`step_tokens` empty). Its wall clock is `step_phases`, and `step_phases.verifier`
   is the overhead every paid cell carries; each server also costs one image build. Paid cost is what the desk run's
   `step_tokens` measures, against the 14–48× anchor in datasets.md; it is never predicted.
4. **The definition's `README.md` states licence, availability and departures** (assets/datasets/CLAUDE.md).
   - **Family:** `research/datasets/nemo-gym-reasoning-gym/`. `family.yaml` sets connector harbor and the agent node
     as in `git show ace8d8b19^:datasets/sealqa-longseal-12/pipeline.yaml`, scoring
     `max(0.0, min(1.0, env_reward))`.
   - **Cut `examples/`:** GitHub `environments/reasoning_gym/data/example.jsonl@8b431d9a`, agents `oracle` and `nop`,
     `budget: {rounds: 0}`.
   - **Cut `train/`:** the HF rows under `terminus-2`, cut per `metadata.source_dataset`.
   - **No `answer` in the panel:** the gold reaches only `{row}` and `solution/`. Check that `solution/` never reaches
     terminus-2's container.
   - **Departures:** a shell episode stands in for `simple_agent`'s one Responses call, and `answer.txt` is verified
     as one assistant message. The row's model settings are dropped. Upstream scores a scorer exception 0.0
     (`app.py:79`). The holdout is cut from train. Nemotron 3 trained on selected rows, so seat no Nemotron solver.

## Links, in this order (one commit each)
### 1. One row reader for banks and panels
- `loaders.py::_github_raw` moves to `infrastructure/dataset_hub.py` as `source_rows(src)`. It reads a split, or a
  raw file at `rev` from the hub (`hf_hub_download`) or GitHub.
- `_stratified` moves into `domain/dataset_source.py` as a pure cut with a dotted `stratum` and its seed.
- `_columns` and `_harbor_tasks` both call it, and `_harbor_tasks` drops `from_hub`.
- Why raw: a gym row's verifier fields are heterogeneous JSON, which upstream's `prepare.py` copies raw because of
  apache/arrow#51305.

**Probe:** at BASE, `load_dataset` on the pinned file fails or coerces (print which); bank digests stay unmoved.
### 2. `_harbor_tasks` reads any row
- `source.fields` maps each template field to a dotted row path, and one helper renders a Responses message list.
- `{row}` is the whole row; `documents` and `answer` are optional.
- LongSeal's layer formats byte-identically from a fixture row.
- **Re-test first:** edit one template byte. If `Sample.key` does not move, `_task_pin` gains the task directory's
  digest; name the re-key of banked Harbor cells.

**Probe:** two builds are byte-equal.
### 3. The nemo-gym layer and the reasoning_gym family
Templates are `str.format`, so literal braces are doubled. Add one Rules table in `tests/rules/test_connector_settings.py`: a row
fills each file.

**Probe (cloud):** the panels build with LF; Harbor's loader accepts each task directory, run in a child process,
never pytest; `_extract_experiment` yields labelless rows.

**Docs:** the NeMo bullet in external-constraints.md § TOOL and interop names the manifest and this route; also
datasets.md's paragraph, the `harbor_tasks` line in assets/datasets/CLAUDE.md, and the longseal README.

## Owns
- `infrastructure/dataset_hub.py::from_hub`, with its holders `loaders.py`, `harbor.py` and `tests/test_identity.py`
  (shared with s1 and s0b: the moved fact only).
- `loaders.py::_github_raw`, `::_stratified`, `::_columns`; `domain/dataset_source.py::Source`.
- `connectors/harbor.py::_harbor_tasks`, `_write_task`, `_doc`, `_template`, `_panel_yaml`, `_task_pin`,
  `_reuse_task_image`.
- `assets/panels/longseal/README.md`.
- New: `assets/panels/nemo-gym/`, `research/datasets/nemo-gym-reasoning-gym/`.
- `tests/rules/test_connector_settings.py` and `tests/edges/test_connector_cells.py` (T1 landed: `test_connectors.py`
  is filed by tier now).
- The docs above.

**Never touch:** `scripts/offline_run.py`, `offline_world.py`, `gatehouse/`, `optimizers/potter/`, the `domain/`
election files, `runner/`, `inner/`, `research/datasets/promptpotter-self/`, `jobs/`, other new seats,
`docs/specs/roadmap.md`, `docs/research/benchmarks.md`.

## Symptoms (root-fix inside Owns, or report as a row)
- No definition in the checkout reads `_harbor_tasks` or `assets/panels/longseal/`, yet `benchmarks.md:72` says
  "wired".
- `_reuse_task_image` skips the verifier's image. Extend it if `step_phases.verifier` shows a rebuild per cell.
- An oracle cell has no trajectory, so `skill_opened` is absent. Confirm the row is still scoreable.
- **UI (a row to file).**
  - **Already gym-general:** `candidates/`, `compare/`, `dashboard/`, `criterion/`, and `searchpoint/` apart from the
    two below.
  - **Prompt-bound:** `node-surface/`, `pipeline/NodeKnobsPanel`, `SubjectDiff`, `SteerForkPanel`, and the body of
    `OpenedCell`.
  - **The seam:** `domain/value_tree.py::ValueLeaf.kind` (prose | config | schema | program). It is declared but only
    written to `optimized.txt`, and `git grep -c LeafKind -- webapp` = 0. `SubjectDiff.tsx:58` infers it from the key's
    spelling instead. Re-read `prompt-fields.ts::promptFieldLabel` and its four callers.
  - **Size:** one served field on `CampaignPipelineResponse` and one `kind → view` map. A contributor's domain view
    is then one `LeafKind` member and one map row.

## Proof
- **Cloud (no Docker, no installs; the verifier cannot run):** each probe; `--changed` per link; the full gate plus
  equals-main once, with decisions, requests and digests unmoved.
- **Desk (the orchestrator, $0, Docker):** `python -X utf8 -m promptpotter new nemo-gym-reasoning-gym/examples`.
  - All 5 `oracle` cells score 1.0; `nop` cells score the verifier's grade of an empty answer.
  - **Parity:** replay upstream's 5 `example_rollouts.jsonl` responses through the same `tests/test.sh` and expect
    1,1,0,0,0. The rollouts drop `question`, `answer` and `metadata`, so join them by question to rows 3,1,4,2,0, in a
    proof command, not package code.
  - Report `step_phases` and the image-build wall.
- The orchestrator then runs the paid `train/` run.

**Push:** `arc/n100-nemo-gym`. **Report** (`out/n100-nemo-gym-report`, ≤400 words): links +/−; probes before and
after; the re-key; gate; Rows to file; Symptoms.
