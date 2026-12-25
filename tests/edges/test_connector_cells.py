"""A built-in connector's cell (`connectors/`): its backend's quirks and its host's state, every
send billed."""

import json
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root, ledger_records, pipeline_schema, workspace
from pydantic import SecretStr

from edges.factories import jumping_clock, spend_book
from promptpotter.application.account import put_account_key
from promptpotter.application.scoring.sample_measurement import cell_billing
from promptpotter.connectors import dbllmbench, n8n
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.records.money import SentPart, TokenUsageRecord
from promptpotter.infrastructure import docker_host
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.registry import host_key, providers
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import CellInfrastructureError, HostAllowanceExhaustedError

# 1. A connector's cell survives its backend's quirks and its host's state, and bills every send.


@pytest.fixture
def dspy_paid(dspy_child: dict[str, Any]) -> dict[str, Any]:
    """`dspy_cells`, as `conftest.py::dspy_child` ran it."""
    paid: dict[str, Any] = dspy_child["connectors"]
    return paid


def test_an_llm_judge_metrics_send_is_the_cells_billed_beside_the_programs(dspy_paid: dict[str, Any]) -> None:
    judged = dspy_paid["judged"]
    assert judged["score"] == 1.0, "the judge's verdict is not the cell's score"
    assert judged["bills"] == 2, "the judge's send went unbilled"
    # A resent call bills once, its reasoning kept; a cache the provider never reported reads unreported.
    resent = dspy_paid["resent"]
    served = resent["served"]
    read = (resent["reasoning"], served.get("reasoning"), served.get("cache_read", "unreported"))
    assert read == ([2, 2], 4, "unreported"), (
        f"a resent call's bills {resent['reasoning']} or the cell's step usage {served} dropped the reasoning, "
        "or read an unreported cache as 0"
    )


# A charge is banked and replayed for good: a program's own tool that is down is never the prompt's zero.
def test_a_dspy_programs_raise_is_charged_for_the_reply_alone(dspy_paid: dict[str, Any]) -> None:
    assert dspy_paid["raised"] == {"locked": "UNSCOREABLE", "wrapped": "UNSCOREABLE", "unread": "REPLY_UNPARSED"}


# The host's state is read per cell.
def test_a_dbllmbench_image_rebuilt_under_its_tag_fails_the_cell(monkeypatch: pytest.MonkeyPatch) -> None:
    built = ["abc1234"]

    async def inspected(*_args: str, **_kw: Any) -> tuple[int, str]:
        return 0, built[0]

    monkeypatch.setattr(dbllmbench, "docker", inspected)
    image = "pp-dbllmbench:abc1234-search"
    jumping_clock(dbllmbench._check_image(image))
    built[0] = "f00d000"
    with pytest.raises(CellInfrastructureError):
        jumping_clock(dbllmbench._check_image(image))


# Each dataset names its endpoint; adding one is no `.env` edit of another's.
def test_a_second_n8n_endpoint_rekeys_no_cell_of_the_first(monkeypatch: pytest.MonkeyPatch) -> None:
    stores = workspace()
    harness = n8n.CONNECTOR.identity_config
    assert harness is not None
    first, second = "https://n8n.example/webhook/classify", "https://n8n.example/webhook/route"
    monkeypatch.setattr(n8n.env_block, "ENDPOINTS", {"classify": first})
    alone = harness(stores, None, n8n.CONNECTOR.base_url(None))
    monkeypatch.setattr(n8n.env_block, "ENDPOINTS", {"classify": first, "route": second})
    keyed = {name: harness(stores, None, n8n.CONNECTOR.base_url(name)) for name in ("classify", "route")}
    assert keyed["classify"] == alone, "a second endpoint re-keyed the first's banked cells"
    assert keyed["route"] != alone, "two workflows' cells share a key"
    refused = n8n.CONNECTOR.unconfigured(None)
    assert refused is not None, "a dataset naming no endpoint ran on one of two"


# 2. A dbllmbench cell is paid by the key that sends it, and filed as that payer's


def _dbllmbench_cell(provider: str, ledger: Path, monkeypatch: pytest.MonkeyPatch, handed: list[Any]) -> None:
    """One cell through the backend's door, its container answering one accurate run on 7+3
    tokens; *handed* gets the env each container was handed."""

    async def container(_name: str, *args: str, env: Any, **_kw: Any) -> tuple[int, str]:
        handed.append(dict(env))
        work = Path(args[args.index("-v") + 1].rsplit(f":{dbllmbench._WORK}", 1)[0])
        run = {"maxRetries": 0, "accurate": True, "tokens": {"input": 7, "output": 3}}
        dbs = {"postgres": {"results": [run | {"attempts": [{"query": "SELECT 1"}]}]}}
        (work / "out.json").write_text(json.dumps({"questions": [{"dbs": dbs}]}), encoding="utf-8")
        return 0, ""

    async def built(_image: str) -> None:
        return None

    monkeypatch.setattr(dbllmbench, "run_cell_container", container)
    monkeypatch.setattr(dbllmbench, "_check_image", built)
    docker_host.claim_machine(docker_host.cell_jobs_dir())
    panel = dbllmbench.DbllmbenchPanel(questions=[{"question": "q"}])
    home = fact_root().home
    client = BackendClient(
        dbllmbench.CONNECTOR,
        endpoint=None,
        workload=InProcessWorkload(experiment=panel, experiment_dir=None, program=None),
        jobs_dir=ledger.parent,
        home=home,
    )
    config = {"model": "m", "provider": provider, "max_tokens": 8, "runner_image": "i"}
    config |= {"template": "t", "schema": "s", "db": "postgres", "examples": 0}
    config |= {"retry_levels": [0], "repetitions": 1}
    pairs = {dbllmbench.WRITER_NODE: client.connector.priced_as(NodeCall.model_validate(config), home)}
    jumping_clock(
        client.run_query(
            Sample(id=0, query="q", ground_truth=None),
            PipelineParams().with_nodes({dbllmbench.WRITER_NODE: config}),
            bound=SendBound(input_tokens=100, output_tokens=100, usd=0.5),
            pairs=pairs,
            billed=cell_billing(pipeline_schema([]), pairs),
        )
    )


@pytest.mark.usefixtures("offline")
def test_a_dbllmbench_cell_sends_on_the_paying_key_and_files_its_bill_as_that_payers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores = workspace()
    box = host_key("groq")
    assert box is not None, "the box holds no groq key"
    assert "anthropic" in providers(), "an account may hold no anthropic key"
    own = {p: f"sk-{p}-own-0123456789" for p in ("openai", "anthropic")}
    for provider, key in own.items():
        put_account_key(stores, provider, SecretStr(key))
    # provider -> the env the harness reads its key off, the key it sends, who pays it
    cases = (
        ("openai", "DBLLMBENCH_API_KEY", own["openai"], "user"),
        ("anthropic", "ANTHROPIC_API_KEY", own["anthropic"], "user"),
        ("groq", "DBLLMBENCH_API_KEY", box.secret.get_secret_value(), "host"),
    )
    for provider, env, key, payer in cases:
        ledger = tmp_path / provider / "cell.jsonl"
        ledger.parent.mkdir()
        handed: list[Any] = []
        book = spend_book(1.0)
        before = book.charges.money().spent
        with scoped(ledger=CycleEventLog(ledger)), scoped(book=book):
            _dbllmbench_cell(provider, ledger, monkeypatch, handed)
        assert handed == [{env: key}], f"{provider}: the container was handed another key"
        # Each sent part's bill is the account's book's, drawn on who paid it.
        spent = book.charges.money().spent
        filed = [
            (r.input_tokens, r.output_tokens)
            for r in ledger_records(ledger)
            if isinstance(r, TokenUsageRecord) and isinstance(r.money, SentPart)
        ]
        drawn = {
            side: getattr(spent, side).used_tokens - getattr(before, side).used_tokens for side in ("host", "user")
        }
        assert filed == [(7, 3)] and drawn[payer] == 10 == sum(drawn.values()), f"{provider}: {filed} {drawn}"
    # The box's key past the coupon: refused before any container is handed it.
    ledger = tmp_path / "refused" / "cell.jsonl"
    ledger.parent.mkdir()
    handed = []
    with (
        scoped(ledger=CycleEventLog(ledger)),
        scoped(book=spend_book(None, usd_reserve=0.0)),
        pytest.raises(HostAllowanceExhaustedError),
    ):
        _dbllmbench_cell("groq", ledger, monkeypatch, handed)
    assert handed == [], "a container was handed the box's key past the coupon"
