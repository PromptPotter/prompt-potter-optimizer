# nemo-gym-reasoning-gym

NeMo Gym's `reasoning_gym` environment (`NVIDIA-NeMo/Gym@8b431d9a`,
`environments/reasoning_gym/manifest.yaml`) as a Harbor panel: each row is one task directory laid
from `assets/panels/nemo-gym/native/`, and its own resources server grades the answer through
`gym eval reverify` in a separate verifier container (`assets/panels/nemo-gym/README.md`).

- **Licence and availability:** the rows are `nvidia/Nemotron-RL-ReasoningGym-v1@83f1d4a1`,
  CC-BY-4.0, ungated, 15,000 rows over 104 task families; the example rows are upstream's
  `environments/reasoning_gym/data/example.jsonl@8b431d9a`. The verifier, `reasoning_gym`'s
  `get_score_answer_fn`, is pure Python: no judge, no network.
- **Cuts:** `examples/` is upstream's five rows under the `oracle` (`examples/nop/` under `nop`), a
  screen with `budget: {rounds: 0}`. `train/` is two rows of each family (`metadata.source_dataset`)
  under `terminus-2`; `train/held/` the next row of each family's same draw.
- **Departures from upstream:** a shell episode stands in for `simple_agent`'s one Responses call, and
  `answer.txt` is verified as one assistant message. The row's model settings are dropped. Upstream
  scores a scorer exception 0.0 (`resources_servers/reasoning_gym/app.py:79`), and so does this
  verifier, since it runs upstream's `verify()`; a verifier that writes no reward leaves the cell
  unscoreable. The holdout is cut from train. The server keeps upstream's unreviewed default
  `reverify_mode` (UNKNOWN), which `gym eval reverify` refuses unless forced. Its `verify()` is a pure function
  of the row and the response (`checkpoint_mode = "stateless"`, `app.py:52`), so the verifier forces it and
  reads upstream's `unsafe_`-prefixed output.
- **No Nemotron solver:** Nemotron 3 trained on selected rows of this dataset.
