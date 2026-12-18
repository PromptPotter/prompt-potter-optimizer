"""A launch's refusals (`jobs/launcher/admission.py`): a served row, each static fact that dooms
it, the model a schema is sent with."""

import asyncio
import json
import sys
from collections.abc import Iterator
from typing import Any

import pytest
from factories import fact_root
from fastapi.testclient import TestClient
from offline_run import DATASET, campaign_config, stand_in_fetch, stated, synthetic_rows, text_templates
from offline_world import Router, Said, completion
from pydantic import SecretStr
from world import Shared, World

from edges.factories import revise_matcher, spend_book
from edges.security_world import _promoted, _sent
from edges.spend_world import _MESSAGES, _FreeFence, _Plan
from promptpotter.application import free_tier, worker
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands import launching
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_preview
from promptpotter.application.datasets import ingest
from promptpotter.application.datasets.draft_build import draft_wire
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.startability import dataset_reading
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.jobs.launcher.admission import admitted, request_jobs
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import HierarchyParams
from promptpotter.application.scoring.formula.matchers import MATCHERS
from promptpotter.application.views.render import answers
from promptpotter.config import paths
from promptpotter.config.settings import settings
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import ForkCyclePayload, StartCheckinPayload, StartRunPayload
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.identity.accounts import build_identity_bundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.capabilities import snapshot_path
from promptpotter.infrastructure.llm.send_pacing import SendBudget
from promptpotter.infrastructure.llm.spend_book import CallLabel
from promptpotter.infrastructure.llm.wallet import keyed_client
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.main import app
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import NoApiKeyError, PayloadInvalidError, PotterError

# ---------------------------------------------------------------------------
# A refusal is a served row
# ---------------------------------------------------------------------------


@pytest.mark.usefixtures("run_bound")
def test_a_free_tier_refusal_says_a_sentence_per_pick_and_serves_its_doors_as_acts(free_fence: _FreeFence) -> None:
    tier = free_fence.boxed.tier
    picks = ["the task model a/b", "reasoning_effort none on the task model c/d"]
    refused = free_tier.outside_free_tier_refusal(picks, tier)
    assert refused is not None
    assert refused.message.startswith("The task model a/b is not part of the free tier yet. "), refused.message
    assert "\n" not in refused.message and "http" not in refused.message, refused.message
    doors = [a.reads for a in refused.next_acts]
    assert doors == [f"{settings.BRAND_DOCS_URL}/issues", tier.ask.linkedin], doors


# ---------------------------------------------------------------------------
# Admission asks every static fact that dooms a launch
# ---------------------------------------------------------------------------


async def _minted_code(world: World, config: CampaignConfig, rows: int = 40) -> str | None:
    try:
        await world.minted(rows, config=config)
    except PayloadInvalidError as exc:
        return exc.code
    return None


async def test_a_model_measured_to_refuse_a_rung_is_refused_it_at_the_mint(world: World) -> None:
    # A rung the catalogue files as refused fails every call: the mint refuses it before the
    # origin is paid, and a node pinning nothing sends the provider's own rung, never a guess.
    for pinned, refused in (({}, None), ({"reasoning_effort": "none"}, "reasoning_effort_refused")):
        glm = {"capo_mutate": {"model": "z-ai/glm-5.3-flash", **pinned}}
        config = campaign_config("capo", 0, bench_trigger="at_end", knobs=glm)
        code = await _minted_code(world, config)
        assert code == refused, f"capo on glm-5.3-flash pinned {pinned} minted as {code}"


async def test_a_walk_above_what_one_pass_scores_is_refused_at_the_mint(world: World) -> None:
    # The walk could only refuse after the origin is paid: capo's paper panel (30 x 10) on a
    # 300-row search split, and a bench over the cap, are refused before anything is written.
    paper = campaign_config("capo", 0, bench_trigger="at_end", knobs={"blocks": {"block_size": 30, "max_blocks": 10}})
    half = campaign_config("capo", 0, bench_trigger="at_end", knobs={"blocks": {"block_size": 30, "max_blocks": 5}})
    wide_bench = half.model_copy(update={"dataset_split": half.dataset_split.model_copy(update={"bench": 151})})
    for config, rows, refused in (
        (paper, 320, "pass_too_large"),
        (half, 320, None),
        (wide_bench, 471, "pass_too_large"),
    ):
        code = await _minted_code(world, config, rows)
        assert code == refused, f"a walk of {rows} rows minted as {code}"


async def test_a_model_id_no_list_holds_is_refused_at_the_mint_where_a_list_was_fetched(world: World) -> None:
    # A token-bounded run passes the dollar check, so a mistyped id was minted and failed every
    # send; with no fetched list on the host the id is unobserved, never refused.
    for listed, model, refused in (
        (False, "minimax/minimax-m3.1-flsh", None),
        (True, "minimax/minimax-m3.1-flash", None),
        (True, "minimax/minimax-m3.1-flsh", "model_unlisted"),
    ):
        ids = ["openai/gpt-oss-20b", "minimax/minimax-m3.1-flash"] if listed else []
        world.net.catalogue = [{"id": i} for i in ids]
        snapshot_path().unlink(missing_ok=True)
        config = campaign_config("capo", 0, bench_trigger="at_end", knobs={"capo_mutate": {"model": model}})
        tokens = config.optimization.budget.model_copy(update={"usd": None, "tokens": 10**6})
        config = config.model_copy(update={"optimization": config.optimization.model_copy(update={"budget": tokens})})
        code = await _minted_code(world, config)
        assert code == refused, f"capo on {model} (a list fetched: {listed}) minted as {code}"


# ---------------------------------------------------------------------------
# A schema is only ever sent with the model that validates its reply
# ---------------------------------------------------------------------------

_PLAN_WIRE = {
    "type": "object",
    "properties": {"plan": {"type": "string"}},
    "required": ["plan"],
    "additionalProperties": False,
}


@pytest.mark.usefixtures("run_bound")
async def test_a_schema_with_no_model_to_validate_its_reply_is_refused_before_any_send(offline: Router) -> None:
    # Nothing checks a bare schema's reply: a cut one was repaired into `parsed` and acted on.
    cut = completion('{"plan": "abc', model="m")
    cut["choices"][0]["finish_reason"] = "length"
    replies: Iterator[Said] = iter([cut, '{"plan": "abc"}'])
    offline.llm.says = lambda _body: next(replies)
    with (
        scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)),
        pytest.raises(ValueError, match="response_model"),
    ):
        await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_schema=_PLAN_WIRE), label=CallLabel("l1", "optimizer")
        )
    assert offline.llm.sent == [], "a schema no model validates reached the provider"


@pytest.mark.usefixtures("run_bound")
async def test_a_narrowed_schema_rides_the_wire_under_its_models_name(offline: Router) -> None:
    offline.llm.says = lambda _body: '{"plan": "abc"}'
    with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=1)):
        response = await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_model=_Plan, response_schema=_PLAN_WIRE),
            label=CallLabel("l1", "optimizer"),
        )
    [body] = offline.llm.sent
    assert (body["response_format"]["json_schema"], response.parsed) == (
        {"name": "_Plan", "schema": _PLAN_WIRE, "strict": True},
        _Plan(plan="abc"),
    ), "the narrowed schema left the wire, or its reply went unvalidated by the model"


# ---------------------------------------------------------------------------
# A draft serves the model id no list holds, as its mint refuses it
# ---------------------------------------------------------------------------


async def test_a_draft_naming_a_model_no_list_holds_serves_the_mints_refusal_and_its_start_raises_it(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The draft stored an unlisted id and only the Start refused it, after the operator pressed.
    world.net.catalogue = [{"id": "minimax/minimax-m3.1-flash"}]
    snapshot_path().unlink(missing_ok=True)
    landed = await ingest.ingest_draft(stores=world.stores, blob=b"q,a\nx,1\n", filename="u.csv")
    draft = owned_draft(world.stores, landed.draft_id)
    typo = {"config": {"pipeline_overlay": {"llm_only": {"model": "minimax/minimax-m3.1-flsh"}}}}
    patched, served = await patched_draft(world.stores, draft, EditDraftPatch.model_validate(typo))
    wire = draft_wire(world.stores, patched, served)
    code = wire.launch_refusal and wire.launch_refusal.code
    assert code == "model_unlisted", f"a draft on an unlisted id served {code}"
    # Its Start is refused at its ask with the refusal the draft serves, and asks no job; its origin gate aside.
    monkeypatch.setattr(launching, "assert_origin_ready", lambda _draft, _pipeline: None)
    world.stores.drafts.write_draft(patched)
    machine = JobRegistry(world.stores.jobs_dir, capacity=lambda _live: 2)
    known = machine.list_all()
    start = CommandCall(StartCheckinPayload(draft_id=patched.draft_id), door=Door.HOST)
    pressed = await CommandDispatcher(world.stores, job_registry=machine).open(start)
    with pytest.raises(PotterError):
        await pressed.act
    end = world.stores.commands.book().end(pressed.accepted.command_id)
    assert wire.launch_refusal is not None and end is not None and end.refusal is not None, end
    kept, offered = end.refusal, wire.launch_refusal
    assert (kept.code, kept.details, kept.next_acts) == (offered.code, offered.details, offered.next_acts), kept
    assert machine.list_all() == known, "a Start its draft refuses asked a job"


# ---------------------------------------------------------------------------
# A gold outside its matcher's contract is refused where the run is bound
# ---------------------------------------------------------------------------

_EM = "em_match(predicted, ground_truth)"


@pytest.mark.usefixtures("served_home")
def test_a_gold_outside_its_matchers_contract_is_one_refusal_at_every_door_before_any_send(
    world: World, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # `em_match` hit a gold whose normal form is empty on every reply that normalized to nothing.
    rows = synthetic_rows(96)  # the family's split holds out 80
    with world.family() as held:
        held["campaign"]["scoring"]["per_sample"] = _EM
    # The terminal and the server read the install's tier, which is this home's here.
    monkeypatch.setattr(paths, "install_datasets_root", lambda: world.stores.install_datasets_root)
    stand_in_fetch(world.stores, [*rows[:7], rows[7].model_copy(update={"ground_truth": "A"}), *rows[8:]])
    with pytest.raises(PayloadInvalidError) as raised:
        asyncio.run(run_campaign(DATASET, stores=world.stores, budget=Budget(), mode=RunMode()))
    value = Refusal.of(raised.value).model_dump(mode="json")
    assert (value["code"], value["details"]["rows"]) == ("gold_outside_contract", [7]), value
    monkeypatch.setattr(sys, "argv", ["promptpotter", "--json", "new", DATASET])
    with pytest.raises(SystemExit):
        cli_main.main()
    # Its run's header is said before its session binds; the refusal is the line after it.
    said = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert said == value, "the terminal's `new` served it another way"
    # The server's launch answers its job; the worker that takes it meets the bind as it plans, before any mint,
    # and its job ends on the refusal.
    monkeypatch.setattr(settings, "PROMPTPOTTER_AUTH", "off")
    machine = JobRegistry(fact_root().jobs_dir, capacity=lambda _: 1)
    monkeypatch.setattr(app.state, "job_registry", machine, raising=False)
    signed_in = build_identity_bundle(IdentityPaths(fact_root().projects_root))
    monkeypatch.setattr(app.state, "identity_bundle", signed_in, raising=False)
    asks = _promoted(monkeypatch)
    posted = _sent(TestClient(app), CommandKind.MINT_CAMPAIGN, {"dataset_name": DATASET})
    assert posted.status_code == 200, posted.text
    asyncio.run(worker.work(asks[0]))
    filed = machine.refusal(asks[0])
    assert filed is not None and filed.model_dump(mode="json") == value, f"the REST launch's job ended on {filed}"
    assert machine.known(asks[0]).hop is None, "a bank refused at the plan minted a cycle"
    # Its job's END line files the refusal, which every door past the ask reads by its command.
    [standing] = read_command(world.stores, machine, posted.json()["command_id"]).standings
    served = standing.refusal
    assert served is not None and served.model_dump(mode="json") == value, f"its command's read served {served}"
    listed = dataset_reading(world.stores, DATASET).refused
    assert listed is not None and listed.code == value["code"], f"the listing reads it startable: {listed}"
    assert (world.net.backend.sent, world.net.llm.sent) == ([], []), "a refused bank was sent"


async def test_a_refused_bank_is_never_graded_and_the_same_bank_less_that_row_is(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = campaign_config("potter", 0, bench_trigger="at_end")
    em = stated(config.model_copy(update={"scoring": {"per_sample": _EM}}))
    score, graded = MATCHERS.table["em_match"].score, []

    def spied(*said: Any) -> float:
        graded.append(said)
        return score(*said)

    revise_matcher(monkeypatch, "em_match", score=spied)
    rows = synthetic_rows(24)
    world.net.scripted(world.scratch / "requests", text_templates(config), rows)
    outside = rows[7].model_copy(update={"ground_truth": "A"})
    for bank, refused in (([*rows[:7], outside, *rows[8:]], "gold_outside_contract"), ([*rows[:7], *rows[8:]], None)):
        stand_in_fetch(world.stores, bank)
        code = None
        try:
            await run_campaign(DATASET, em, stores=world.stores, budget=Budget(), mode=RunMode())
        except PayloadInvalidError as exc:
            code = exc.code
        assert (code, bool(graded)) == (refused, refused is None), f"{len(bank)} rows: {code}, {len(graded)} graded"


_KEYS = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY")


async def test_a_start_and_a_fork_no_key_pays_are_refused_at_their_ask_as_their_offer_serves(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The handler raises the def its offer serves, run dry: no job is asked of the box.
    stores, (hop, _) = world.adopt(line).stores, line.made
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 2)
    known = machine.list_all()
    for key in _KEYS:
        monkeypatch.setattr(settings, key, SecretStr(""))
    at = stores.campaigns.campaign_cycle(hop)
    offers = {
        CommandKind.START_RUN: admitted(stores, at, stores.campaigns.run_state(hop)).refusal,
        CommandKind.FORK_CYCLE: fork_preview(stores, hop, {}).refusal,
    }
    asks = [StartRunPayload(**dict(hop)), ForkCyclePayload(**dict(hop), start=CycleStart(pipeline_overlay={}))]
    for payload in asks:
        served = offers[payload.kind]
        assert served is not None and served.code == "no_api_key", f"{payload.kind}: its offer served {served}"
        pressed = await CommandDispatcher(stores, job_registry=machine).open(CommandCall(payload, door=Door.HOST))
        with pytest.raises(PotterError):
            await pressed.act
        end = stores.commands.book().end(pressed.accepted.command_id)
        assert end is not None and end.status == "rejected" and end.refusal is not None, f"{payload.kind}: {end}"
        kept = (end.refusal.code, end.refusal.details, end.refusal.next_acts)
        assert kept == (served.code, served.details, served.next_acts), f"{payload.kind}: {end.refusal} vs {served}"
        assert machine.list_all() == known, f"{payload.kind}: a launch its offer refuses asked a job"


async def test_a_cycles_last_launch_refused_is_worded_as_history_beside_the_start_it_offers(world: World) -> None:
    hop = await world.minted()
    stores = world.stores
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 2)
    holder = CampaignLaunch(stores.campaigns.campaign(hop.campaign_id).dataset_name, slot="machine")

    def listed() -> list[str]:
        (job,) = request_jobs(stores=stores, job_registry=registry, holder=holder, hop=hop).jobs
        refusal = NoApiKeyError(provider="openai", key="K")
        Opening.of(stores, job.job_id).__exit__(type(refusal), refusal, None)
        caller, params = Caller(stores), HierarchyParams()
        said = answers.cycles(params, params.answer(caller), caller).human
        assert said is not None
        return said.splitlines()

    said = await asyncio.to_thread(listed)
    [head] = [s for s in said if s.startswith(Subject.of((hop,)).address)]
    assert "next: start" in head, f"a last launch's refusal withheld the offer: {said}"
    assert any(s.strip().startswith("Last launch refused: ") for s in said), f"the last refusal read as a bar: {said}"


async def test_a_last_launch_refused_as_its_offer_still_is_is_said_once_by_the_offer(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Read through the terminal's listing: the domain drops the history its offer says, so every door says it once.
    hop = await world.minted()
    stores = world.stores
    for key in _KEYS:
        monkeypatch.setattr(settings, key, SecretStr(""))
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 2)
    holder = CampaignLaunch(stores.campaigns.campaign(hop.campaign_id).dataset_name, slot="machine")
    offer = admitted(stores, stores.campaigns.campaign_cycle(hop), stores.campaigns.run_state(hop)).refusal
    assert offer is not None and offer.code == "no_api_key", f"no key left the Start offered: {offer}"
    provider, key = offer.details["provider"], offer.details["key"]

    def listed(refusal: PotterError) -> list[str]:
        (job,) = request_jobs(stores=stores, job_registry=registry, holder=holder, hop=hop).jobs
        Opening.of(stores, job.job_id).__exit__(type(refusal), refusal, None)
        caller, params = Caller(stores), HierarchyParams()
        said = answers.cycles(params, params.answer(caller), caller).human
        assert said is not None
        return said.splitlines()

    other = NoApiKeyError(provider=f"not-{provider}", key="ANOTHER_KEY")
    said = await asyncio.to_thread(listed, other)
    assert [s for s in said if other.message in s], f"a last launch refused otherwise went unsaid: {said}"
    same = NoApiKeyError(provider=provider, key=key)
    said = await asyncio.to_thread(listed, same)
    assert len([s for s in said if same.message in s]) == 1, f"one refusal said twice: {said}"
