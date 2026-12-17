"""Rules of a connector's settings (`connectors/harbor.py`): the files a panel row fills."""

import json

from promptpotter.connectors import harbor


def test_a_gym_row_fills_each_file_of_the_nemo_gym_layer() -> None:
    # A field no file receives is silent: an oracle with no gold, or a verifier with no row, scores
    # every cell unscoreable or wrong, and the panel still builds.
    messages = [{"role": "user", "content": "Say {x}."}]
    row = {
        "responses_create_params": {"input": messages},
        "question": "Say {x}.",
        "answer": "x}",
        "metadata": {"source_dataset": "echo"},
    }
    prompt = harbor._field_text(messages)
    fields = {"question": "Say {x}.", "prompt": prompt, "gold": "x}", "row": json.dumps(row)}
    values = {"server": "echo_gym", "domain": "knowledge", "gym_rev": "abc123", "reverify_force": "true"}
    laid = harbor._laid_task(harbor._template(["nemo-gym/native"]), fields | values, [])
    for rel, holds in (
        ("instruction.md", "Say {x}.\n"),
        ("solution/solve.sh", "\nx}\nPROMPTPOTTER_GOLD"),
        ("tests/row.json", json.dumps(row)),
        ("tests/server.yaml", "echo_gym:\n  resources_servers:\n    echo_gym:"),
        ("tests/server.yaml", "domain: knowledge"),
        ("tests/Dockerfile", "checkout --detach abc123"),
        ("tests/test.sh", "# echo_gym's own"),
        ("tests/test.sh", "++force=true"),
        ("tests/rollout", 'KEYS = {"_ng_task_index": 0, "_ng_rollout_index": 0'),
    ):
        assert holds in laid[rel], f"{rel} lacks {holds!r}"
    assert json.loads(laid["tests/row.json"]) == row, "the verifier's row is not the source row"
