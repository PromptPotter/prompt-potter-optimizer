# NeMo Gym task templates

The layer a `harbor_tasks` source lays to run one NeMo Gym environment whose resources server is
native to NeMo Gym (`connectors/harbor.py::_harbor_tasks`). It reads only upstream's stable parts:
the environment's `manifest.yaml` (its `resources_server`), the row (`responses_create_params` plus
the server's verifier fields), `/verify` (the row plus a `response`), `gym eval reverify` and each
server's `uv.lock`. One layer serves every native server: the definition names the server, its
`domain`, the NeMo Gym commit and `reverify_force` (`true` only for a stateless server that keeps
upstream's unreviewed `reverify_mode`, stated in the definition) in `values:`, and maps `question`, `prompt` (the row's Responses
message list) and `gold` in `fields:`. Templates are `str.format`, so a literal brace is doubled.
This README sits above the layer and is never laid.

- **The verifier runs in a `separate` container** built from `tests/`: NeMo Gym at the pinned commit
  with its environment and the server's synced from their locks (`gym env prefetch`), then the row.
  The row and its gold never reach the agent's container, where a server able to generate and score
  its own tasks would hand the agent the answer.
- **`tests/test.sh`** turns `{row}` and `/logs/artifacts/answer.txt` into one rollout and its
  materialized input, joined on `_ng_task_index, _ng_rollout_index`, runs `gym eval reverify` with a
  config naming only the server, and writes `reward.json`. A failure writes no reward, so the cell is
  unscoreable, never a 0; an absent answer is graded as an empty reply.
- **`solution/solve.sh` is the oracle**: the gold as the answer. Harbor uploads `solution/` for the
  oracle agent alone.
- **`environment/Dockerfile` installs no package of the task's**, and `task.toml` sets no
  `network_mode` (see `assets/panels/longseal/README.md`).
