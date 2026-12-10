"""Rules of a connector's settings (`connectors/`): an endpoint's env block, the harness a provider
may send through, and the files a panel row fills."""

import json

import pytest
from factories import fake_connector
from pydantic import Field

from promptpotter.config.settings import EnvBlock
from promptpotter.connectors import dspy_module, harbor
from promptpotter.connectors.protocol import Endpoint
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.infrastructure.llm.registry import providers
from promptpotter.shared.errors import CellUnscoreableError, OperatorInputError

# 1. An endpoint's setting is its env block's.


class _UnsetEnv(EnvBlock, env_prefix="X_"):
    ENDPOINTS: dict[str, str] = Field(default_factory=dict)


def test_an_unset_endpoint_names_the_key_its_env_block_reads() -> None:
    # A spelled setting drifted from the block's prefix: the refusal sent the operator to a key
    # nothing reads, and the backend stayed unreachable.
    refused = fake_connector(endpoint=Endpoint(_UnsetEnv())).unconfigured(None)
    assert refused is not None and refused.startswith("X_ENDPOINTS "), refused


# 2. A provider reaches only the harness that sends it.


def test_a_dspy_or_harbor_node_naming_anthropic_is_refused_where_its_sends_are_admitted() -> None:
    # `anthropic` is a provider an account holds a key for, but only dbllmbench's harness sends it.
    assert "anthropic" in providers(), "an account may hold no anthropic key"
    call = NodeCall(model="claude-x", provider="anthropic", max_tokens=8)
    panel = harbor.HarborPanel(tasks=[], agent={"name": "terminus-2", "environment": "docker"})
    with pytest.raises(OperatorInputError, match="'anthropic'"):
        harbor._sent_spend_bound(harbor.AGENT_NODE, call, ("claude-x", "anthropic"), panel)
    with pytest.raises(CellUnscoreableError, match="'anthropic'"):
        dspy_module._ProgramCalls(0, None, ("claude-x", "anthropic"))


# 3. A panel row fills each file of its template layer.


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


def test_a_responses_message_list_reads_as_its_messages_text() -> None:
    for value, text in (
        ([{"role": "user", "content": " Hi. "}], "Hi."),
        (
            [{"role": "system", "content": "Be terse."}, {"role": "user", "content": "Hi."}],
            "[system]\nBe terse.\n\nHi.",
        ),
        (
            [{"role": "user", "content": [{"type": "input_text", "text": "a"}, {"type": "input_text", "text": "b"}]}],
            "ab",
        ),
        (" plain ", "plain"),
        ({"k": 1}, '{"k": 1}'),
    ):
        assert harbor._field_text(value) == text, value
