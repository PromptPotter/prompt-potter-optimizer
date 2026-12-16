#!/bin/bash
# {server}'s own `verify()` grades the answer artifact through `gym eval reverify` (no model). Any
# failure writes no reward, so the cell is unscoreable, never a 0. Echoes: `connectors/harbor.py`
# tails this into the optimizer's view.
set -eu
mkdir -p /logs/verifier
cd /opt/gym
.venv/bin/python /tests/rollout write
.venv/bin/gym eval reverify --config /tests/server.yaml \
  --inputs /tmp/ng/rollouts_materialized_inputs.jsonl --rollouts /tmp/ng/rollouts.jsonl \
  --output /tmp/ng/reverified.jsonl --disable-aggregation ++skip_venv_if_present=true ++force={reverify_force}
.venv/bin/python /tests/rollout read
