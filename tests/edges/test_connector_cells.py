"""A built-in connector's cell (`connectors/`): its backend's quirks and its host's state, every
send billed."""

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from factories import PROMPT_INFO, ledger_records, pipeline_schema, samples, workspace
from offline_world import Router
from pydantic import SecretStr

from edges.factories import backend_client, jumping_clock, spend_book
from promptpotter.application.account import put_account_key
from promptpotter.application.bench.children import SKILL_BODY_MAX_LINES, skill_body_failures
from promptpotter.application.datasets.authored import read_dataset_definition
from promptpotter.application.scoring.sample_measurement import CellEnvelope, cell_billing
from promptpotter.connectors import dbllmbench, harbor, n8n
from promptpotter.connectors.termnorm import TermNormSession
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.opt_search_point import NodePrompt, OptSearchPoint
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import PipelineNode
from promptpotter.domain.records.money import SentPart, TokenUsageRecord
from promptpotter.domain.value_tree import Delivery
from promptpotter.infrastructure import docker_host
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.registry import host_key, providers
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import install_dataset
from promptpotter.shared.errors import CellInfrastructureError, HostAllowanceExhaustedError

# 1. A connector's cell survives its backend's quirks and its host's state, and bills every send.


def test_a_termnorm_reload_under_sixteen_cells_resends_the_terms_once_and_fails_no_cell(
    offline: Router, tmp_path: Path
) -> None:
    client = backend_client(tmp_path, session_factory=TermNormSession, max_cells_in_flight=16)
    rows = samples(16)
    offline.backend.truth = {s.query: s.ground_truth for s in rows}
    jumping_clock(client.init_session(rows, ["b"]))
    reloaded = httpx.Response(400, json={"code": "no_session", "message": "no session"})
    offline.backend.faults = {"/matches": [reloaded] * len(rows)}
    offline.backend.asked.clear()
    params = PipelineParams().with_nodes({"llm_only": {"prompt": "p", "model": "m"}})
    bound = SendBound(input_tokens=1_000, output_tokens=1_000, usd=0.01)

    async def cell(sample: Sample) -> Any:
        async with CellEnvelope(600.0, attempts=client.connector.cell_attempts, label="q"):
            return await client.run_query(
                sample, params, bound=bound, pairs={}, billed=cell_billing(pipeline_schema([]), {})
            )

    async def in_flight() -> list[Any]:
        return await asyncio.gather(*map(cell, rows), return_exceptions=True)

    with scoped(ledger=CycleEventLog(tmp_path / "cells.jsonl")), scoped(book=spend_book()):
        ended = jumping_clock(in_flight())
    failed = [e for e in ended if isinstance(e, BaseException)]
    assert not failed, f"{len(failed)} cells failed a reload the session recovers: {failed[:1]}"
    assert offline.backend.asked.count("/sessions") == 1, "one reload re-sent the terms per cell"
    assert offline.backend.asked.count("/matches") == 2 * len(rows), "a recovered cell resent twice"


@pytest.fixture
def dspy_paid(dspy_child: dict[str, Any]) -> dict[str, Any]:
    """`dspy_cells`, as `conftest.py::dspy_child` ran it."""
    paid: dict[str, Any] = dspy_child["connectors"]
    return paid


def test_a_resent_dspy_call_spends_one_of_its_programs_max_calls(dspy_paid: dict[str, Any]) -> None:
    resent = dspy_paid["resent"]
    assert resent["score"] == 1.0, "a 5xx spent the call its resend answered"
    assert resent["sends"] == 3, f"{resent['sends']} sends: two calls, one resent once"
    assert resent["reasoning"] == [2, 2], (
        "an answered call's bill dropped its reasoning tokens, or the call left no bill"
    )
    served = resent["served"]
    assert (served.get("reasoning"), served.get("cache_read", "unreported")) == (4, "unreported"), (
        f"the cell's step usage {served} dropped the reasoning, or read an unreported cache as 0"
    )


def test_an_llm_judge_metrics_send_is_the_cells_billed_beside_the_programs(dspy_paid: dict[str, Any]) -> None:
    judged = dspy_paid["judged"]
    assert judged["score"] == 1.0, "the judge's verdict is not the cell's score"
    assert judged["bills"] == 2, "the judge's send went unbilled"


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


def test_a_harbor_roster_repinned_under_a_live_server_resolves_as_pinned(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(harbor, "_ROSTER_DIR", tmp_path)
    resolve = harbor.CONNECTOR.resolve_experiment
    assert resolve is not None
    stores = workspace()
    panel = {
        "harbor_dataset": "bench",
        "harbor_dataset_version": "1.0",
        "agent": {"name": "oracle", "environment": "docker"},
    }
    for pinned in (["t1"], ["t2", "t3"]):
        tasks = [{"id": t, "path": t} for t in pinned]
        (tmp_path / "harbor-roster.bench@1.0.json").write_text(json.dumps({"tasks": tasks}), encoding="utf-8")
        resolved = [t["id"] for t in resolve(stores, panel).model_dump()["tasks"]]
        assert resolved == pinned, f"a live server resolved {resolved} off a re-pinned roster"


# An n8n cell is keyed on the URL the wire posts to.
def test_a_trailing_slash_on_the_n8n_harness_url_rekeys_no_cell(monkeypatch: pytest.MonkeyPatch) -> None:
    stores = workspace()
    harness = n8n.CONNECTOR.identity_config
    assert harness is not None
    keys = []
    for url in ("https://n8n.example/webhook/eval", "https://n8n.example/webhook/eval/"):
        monkeypatch.setattr(n8n.env_block, "ENDPOINTS", {"eval": url})
        keys.append(harness(stores, None, n8n.CONNECTOR.base_url(None)))
    assert keys[0] == keys[1], "a trailing slash re-keyed every banked n8n cell"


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


# 2. A dataset's declared panel folds family→member by its connector's rule.


def test_a_panel_member_laying_another_model_or_optimizer_keeps_no_family_call(tmp_path: Path) -> None:
    """A kept ``route_order`` or ``nodes`` runs an inner campaign its member does not read as."""
    family = {"nodes": {"l1_generate": {"config": {"model": "a/m", "route_order": ["a"]}}}}
    member_model = {"nodes": {"l1_generate": {"config": {"model": "b/m"}}}}
    for name, member in (("model", member_model), ("optimizer", {"optimizer": "gepa"})):
        (tmp_path / name / "member").mkdir(parents=True)
        (tmp_path / name / "family.yaml").write_text(
            json.dumps({"panel": {"inner_campaign": {"optimization": family}}})
        )
        (tmp_path / name / "member" / "dataset.yaml").write_text(
            json.dumps(
                {"pipeline": {"connector": "promptpotter"}, "panel": {"inner_campaign": {"optimization": member}}}
            )
        )
        definition = read_dataset_definition(install_dataset(tmp_path, f"{name}/member"))
        assert definition is not None and definition.panel is not None, "guard"
        assert definition.panel["inner_campaign"]["optimization"] == member, (
            f"a member laying another {name} kept the family's call under its panel"
        )


# 3. A skill body over the spec's 500-line file is refused at admission.


def test_a_skill_body_at_the_limit_writes_a_500_line_file_and_one_line_more_is_refused(tmp_path: Path) -> None:
    node = PipelineNode(name="agent", tunes_llm=False, prompt_info=PROMPT_INFO)
    schema = pipeline_schema(nodes=[node])

    def child(lines: int) -> OptSearchPoint:
        body = "\n".join(f"step {i}" for i in range(lines))
        return OptSearchPoint(prompts={"agent": NodePrompt(fields={"instruction": body})})

    at_limit = child(SKILL_BODY_MAX_LINES)
    root = harbor._write_skill(tmp_path, at_limit.render(node))
    skill = root / harbor._SKILL_NAME / harbor.SKILL_FILENAME
    assert len(skill.read_text(encoding="utf-8").splitlines()) == 500, (
        "the body limit and the frontmatter _write_skill writes do not sum to the spec's file"
    )
    cases: tuple[tuple[int, Delivery, bool], ...] = (
        (SKILL_BODY_MAX_LINES, "artifact_body", False),
        (SKILL_BODY_MAX_LINES + 1, "artifact_body", True),
        (900, "request", False),
    )
    for lines, delivery, refused in cases:
        reasons = [f.reason for f in skill_body_failures(child(lines), schema, delivery)]
        assert reasons == ([ValidationReason.OVER_CEILING] if refused else []), (
            f"a {lines}-line body delivered as {delivery}: {reasons}"
        )


# 4. A dbllmbench cell is paid by the key that sends it, and filed as that payer's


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
    client = BackendClient(
        dbllmbench.CONNECTOR,
        endpoint=None,
        workload=InProcessWorkload(experiment=panel, experiment_dir=None, program=None),
        jobs_dir=ledger.parent,
    )
    config = {"model": "m", "provider": provider, "max_tokens": 8, "runner_image": "i"}
    config |= {"template": "t", "schema": "s", "db": "postgres", "examples": 0}
    config |= {"retry_levels": [0], "repetitions": 1}
    pairs = {dbllmbench.WRITER_NODE: client.connector.priced_as(NodeCall.model_validate(config))}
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
