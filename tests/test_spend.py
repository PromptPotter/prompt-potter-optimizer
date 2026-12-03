"""Money — what is billed, and what a ceiling holds.

Owns `infrastructure/llm/` (pricing, the spend book, wire cost), `application/jobs/quota.py`,
`account_spend.py`, the runner's budget gate and judge billing. Spend that reads $0, a cell billed
twice, a ceiling nothing enforces, a delete that hands the money back.
"""

from __future__ import annotations

import asyncio
import collections
import contextlib
import dataclasses
import inspect
import json
import os
import random
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Callable, Coroutine, Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any, NamedTuple, NoReturn, cast, get_args

import httpx
import offline_world
import pytest
from factories import (
    L4_PANEL,
    LAUNCHED_DATASET,
    SANDBOX_CAMPAIGN,
    archive_row,
    arm_state,
    arm_walk,
    backend_client,
    bill_of,
    booked,
    claimed,
    cycle_result,
    declaration_of,
    defaulted_config,
    fact_root,
    fake_connector,
    filed,
    filed_under,
    inner_cells,
    inner_sandbox,
    jumping_clock,
    l4_panel,
    laid_ledger,
    launched_bank,
    ledger_records,
    measurement,
    on_jumping_clock,
    pipeline_schema,
    priced,
    replayed_call,
    run_holding,
    run_wiring,
    samples,
    seat_definitions,
    sent_call,
    spend_book,
    workspace,
)
from fastapi import Response
from offline_run import campaign_config
from offline_world import (
    NOT_A_KEY,
    PROVIDER_KEYS,
    FakeBackend,
    Hang,
    Router,
    Said,
    completion,
)
from pydantic import BaseModel, Field, SecretStr, ValidationError
from world import Shared, World, mint_now, minted_now, minted_plans, shared_run

from promptpotter import connectors
from promptpotter.application import free_tier
from promptpotter.application.account import account_of, local_stores, set_coupon
from promptpotter.application.account_activity import account_activity
from promptpotter.application.bench.fork import cut_operator_fork, stand_held_budget
from promptpotter.application.bench.line import cycle_bench, live_cycle_run
from promptpotter.application.commands.dispatcher import (
    Applier,
    CommandCall,
    CommandDispatcher,
    DispatchedToCycle,
)
from promptpotter.application.commands.limits_and_queue import change_run_limits
from promptpotter.application.commands.measuring import grade_line_bench
from promptpotter.application.datasets import ingest
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    dataset_campaign_block,
    effective_config,
    runnable_definition,
)
from promptpotter.application.datasets.draft_build import draft_wire
from promptpotter.application.datasets.draft_campaign import new_draft, owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.startability import campaign_dataset, offered_dataset
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.head_to_head_price import (
    _search_bought,
    arm_treatment,
    optimizer_round_price,
    priced_head_to_head,
)
from promptpotter.application.hierarchy_listing import list_hierarchy
from promptpotter.application.initialization import mint, open_cycle, stages
from promptpotter.application.initialization.stages import (
    ForkAsk,
    HeldLaunch,
    Inline,
    LaunchRequest,
    admit,
    admit_and_hold,
)
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.application.inner import spawn
from promptpotter.application.inner.tasks import enter_inner_cell
from promptpotter.application.jobs import interlock
from promptpotter.application.jobs import registry as registry_mod
from promptpotter.application.jobs.launcher import admission
from promptpotter.application.jobs.launcher.admission import (
    account_wallet,
    admit_arms,
    admit_money,
    change_budget,
    declare_round_allowance,
    declare_run_budget,
    paid_call,
    paid_pass,
    read_account_wallet,
    request_jobs,
    sends_on,
)
from promptpotter.application.jobs.launcher.held import JobSpec
from promptpotter.application.jobs.launcher.opening import (
    Opening,
    open_spend_book,
    release_run,
    slotless_opening,
)
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.reaper import reclaim_orphan_sandboxes, sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.archive_maintenance import purge_cold_store
from promptpotter.application.maintenance.landing import complete_registries
from promptpotter.application.maintenance.reset import apply_reset, plan_reset
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import cycle_config, laid_config, resolved
from promptpotter.application.read_params import coupon_status
from promptpotter.application.run_stop import budget_stop, panel_gate_tripped, run_end
from promptpotter.application.runner import entry as run_entry
from promptpotter.application.runner import loop
from promptpotter.application.runner import round as round_walk
from promptpotter.application.runner.loop import round_bounds
from promptpotter.application.scoring.cell_envelope import CellEnvelope
from promptpotter.application.scoring.judges import call as judge_call
from promptpotter.application.scoring.judges.registry import build_evaluators
from promptpotter.application.scoring.sample_measurement import (
    cell_billing,
    cell_budget_s,
    emit_replayed_step_tokens,
    measure_sample,
    measured_cell_price,
)
from promptpotter.application.served_dashboard import (
    ServedDashboard,
    current_caps,
    served_dashboard,
)
from promptpotter.application.session import InnerSpawnContext, Launch, Session
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.connectors.termnorm import TermNormSession
from promptpotter.domain.arms import CutKind, Measuring
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import PassRefusal
from promptpotter.domain.campaign import CampaignCycle, Optimize, RunDeclaration, ceiling_meter
from promptpotter.domain.campaign_config import (
    CAMPAIGN_RULE,
    CampaignConfig,
)
from promptpotter.domain.checkin_draft import DatasetBasis
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_events import CommandRecord
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    MAX_SPEED,
    ArmRequest,
    CancelQueuedRunPayload,
    ChangeRunLimitsPayload,
    DiscardDraftPayload,
    EditDraftCampaignPayload,
    ForkCyclePayload,
    HeadToHeadRequest,
    MintHeadToHeadPayload,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
)
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_paths import CycleDir, CycleHop, WorkspaceDir
from promptpotter.domain.cycle_state import (
    CYCLE_REPLAYS_METERED,
    LEDGER_SPEND,
    STANDING_ROUNDS,
    StandingRounds,
    spans_spend,
)
from promptpotter.domain.dashboard_rows import ArmedCaps
from promptpotter.domain.draft_edit import EditDraftPatch, OptimizationOverrides
from promptpotter.domain.fitness_fold import cell_channels_of
from promptpotter.domain.fork import ConfigOverrides, ForkRemainder, ForkTrigger, RebaseRequest
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.hierarchy import HierarchyCampaign
from promptpotter.domain.job import (
    CampaignLaunch,
    EmbeddedRun,
    Job,
    LaunchMove,
    PaidCall,
)
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.l4.cells import InnerCells, PinnedCell
from promptpotter.domain.l4.proxies import (
    OuterSampleProxies,
    inner_cell_facts,
    inner_cell_report,
)
from promptpotter.domain.layer_fold import UNBOUNDED, Layer, fold_layers
from promptpotter.domain.money_admit import (
    AllowanceState,
    BackendCells,
    ProviderSend,
    Send,
    job_hold,
    launch_admitted,
    sends_draw_coupon,
)
from promptpotter.domain.money_fold import Money, MoneyFold
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phases import (
    STOP_REASON_INFO,
    CampaignPhase,
    PauseCause,
    StopOutcome,
    StopReason,
    worst_exit,
)
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode, PipelineSchema
from promptpotter.domain.records.lineage import CycleMintedRecord, CycleStart
from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.records.money import (
    BankedSpend,
    Bill,
    CallPrice,
    Hold,
    PricedKeyRecord,
    PriceRead,
    Release,
    RootFiling,
    SentPart,
    StandingBudgetRecord,
    TokenUsageRecord,
    claim_id,
)
from promptpotter.domain.records.passes import Draw
from promptpotter.domain.records.rounds import (
    ArmRecord,
    RoundClosedRecord,
    RoundEnteredRecord,
    RoundWarningRecord,
)
from promptpotter.domain.records.run_phase import PhaseRecord, RunPhaseRecord
from promptpotter.domain.records.workspace import TombstoneRecord
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.scoring import MeasuredCell, PipelineData
from promptpotter.domain.spend import (
    CYCLE_AXES,
    MONEY_AXES,
    Budget,
    CeilingMeter,
    CellPrice,
    HeldBudget,
    KeySource,
    Remainder,
    SpendCount,
    StepUsage,
    TokenAccount,
    TokenUsageKind,
)
from promptpotter.domain.spend_rollup import Part, SpendRollup
from promptpotter.domain.stop import CycleResult, StopLoop
from promptpotter.infrastructure import docker_host, holders
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog, append_record
from promptpotter.infrastructure.llm import base, pricing, telemetry
from promptpotter.infrastructure.llm.base import ChatMessage, ChatRequest
from promptpotter.infrastructure.llm.capabilities import (
    ensure_model_capabilities,
    resolve_model_capabilities,
    resolve_schema_menu,
    sent_llm_bound,
    snapshot_path,
)
from promptpotter.infrastructure.llm.model_catalogue import host_catalogue
from promptpotter.infrastructure.llm.openai_compat import ChatReply, ReportedUsage
from promptpotter.infrastructure.llm.pricing import (
    PriceTier,
    Rate,
    RateCeiling,
)
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.llm.send_failure import FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import (
    SEND_ATTEMPTS,
    Backpressure,
    SendBudget,
    report_throttle_stall,
)
from promptpotter.infrastructure.llm.spend_book import (
    Admission,
    Billed,
    CallLabel,
    SendBound,
    SpendBook,
    admitted,
    booked_sum,
    replied,
    reserved,
    spend_counts,
)
from promptpotter.infrastructure.llm.wallet import (
    account_stores,
    keyed_client,
    paying_key,
    provider_send,
)
from promptpotter.infrastructure.producer_lock import hold_cycle, release_cycle, this_producer
from promptpotter.infrastructure.run_scope import (
    rescope,
    scoped,
)
from promptpotter.infrastructure.store import campaign_store as campaign_store_module
from promptpotter.infrastructure.store import io
from promptpotter.infrastructure.store.account_spend import (
    account_bill,
    campaign_spend,
    spent_under,
    workspace_bank,
)
from promptpotter.infrastructure.store.account_trail import bank_before_removal
from promptpotter.infrastructure.store.command_log import CommandBook, CommandLog
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import (
    read_lines,
    rmtree_robust,
    take_lock,
    write_jsonl,
    write_yaml,
)
from promptpotter.infrastructure.store.layout import (
    CampaignLayout,
    CycleLayout,
    campaign_cycles_dir,
    dataset_id_prefix,
    draft_dirs,
)
from promptpotter.infrastructure.store.log import Log
from promptpotter.infrastructure.store.read_model import (
    LedgerIndex,
    Projection,
    ledger_log,
    money_on,
    read_line,
)
from promptpotter.infrastructure.store.stores import Stores, build_stores, sandbox_store
from promptpotter.infrastructure.store.user_store import User
from promptpotter.infrastructure.store.wallet_store import CHARGES_FILE, ChargeBook
from promptpotter.presentation.api.routers import commands as commands_api
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    CellHaltedError,
    CellInfrastructureError,
    CellSendRefusedError,
    CellUnscoreableError,
    ConflictError,
    CycleBusyError,
    ErrorCategory,
    FileUnreadableError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    MachineBusyError,
    NoApiKeyError,
    NotFoundError,
    OperatorInputError,
    PayloadInvalidError,
    QuotaExceededError,
    RateLimitedError,
    SendRefusedError,
    ServiceUnavailableError,
)
from promptpotter.shared.identity import (
    SYSTEM_PRINCIPAL,
    IdentityContext,
    TenantId,
    UserId,
    acting_principal,
    default_identity,
)
from promptpotter.shared.measurement_context import MeasurementRole


@pytest.fixture
def run_bound(tmp_path: Path) -> Iterator[None]:
    with scoped(ledger=CycleEventLog(tmp_path / "bound.jsonl")), scoped(round=1):
        yield


def _admitted(stores: Stores, registry: JobRegistry, job_id: str, reserve: Budget) -> None:
    """Admitted as `admit_money` admits it: its hold on the account, then the stamp."""
    stores.charges.file(job_hold(job_id, reserve, None))
    registry.move(job_id, LaunchMove.ADMIT)


def _reserve_of(stores: Stores, job_id: str) -> Budget:
    return money_on(stores.charges.path).holds[job_id].bound


def _held(
    stores: Stores,
    registry: JobRegistry,
    admitted: Budget,
    *,
    reserve: Budget | None = None,
    standing: Budget | None = None,
    step_rounds: int | None = None,
) -> HeldBudget:
    """Admitted alone, on a job of its own: the cycle's share is the whole of its money axes."""
    job = registry.create(
        user_id=str(stores.identity.user_id),
        principal_id=acting_principal(stores.identity).id,
        workspace=stores.campaigns.workspace,
        hop=None,
        holder=EmbeddedRun("ds1"),
    )
    _admitted(stores, registry, job.job_id, Budget() if reserve is None else reserve)
    return HeldBudget(
        admitted=admitted,
        standing=Budget() if standing is None else standing,
        job_id=job.job_id,
        share=admitted.only(MONEY_AXES),
        step_rounds=step_rounds,
    )


def _room(book: SpendBook) -> Remainder:
    """What *book* still admits, as its account's money stands now."""
    return book.money_left(book.charges.money())


def _share_of(stores: Stores, job: Job) -> Budget:
    """*job*'s claim of the cycle it landed on, at its latest bound."""
    claim = None if job.hop is None else stores.campaigns.claim(job.hop, job.job_id)
    assert claim is not None, f"job {job.job_id} claimed no cycle"
    return claim.bound


def _armed(stores: Stores, hop: CycleHop | None, held: HeldBudget) -> SpendBook:
    """A run's book, live on its job and its cycle's records where it has one; its share lands
    there first, as admission lands it, unless one already stands."""
    if hop is not None and stores.campaigns.holds(hop).holder is None:
        claimed(stores, hop, held.job_id, held.share)
    return open_spend_book(
        held,
        stores=stores,
        hop=hop,
        meters="bill",
        opened=time.monotonic(),
        live=hop is not None,
    )


def _budgeted(budget: Budget) -> CampaignConfig:
    config = defaulted_config({"optimization": {"degradation_threshold": 0.05}})
    optimization = config.optimization.model_copy(update={"budget": budget})
    return config.model_copy(update={"optimization": optimization})


def _change_run_limits(
    dispatcher: CommandDispatcher, hop: CycleHop, budget: Budget, *, overshoot: bool | None = None
) -> Budget:
    """The ceiling the change armed: the campaign's money and the cycle's own axes."""
    payload = ChangeRunLimitsPayload(
        campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, budget=budget, overshoot=overshoot
    )
    at = _at(dispatcher.stores, hop)
    dispatched = DispatchedToCycle(dispatcher, payload, "limits", at, door=Door.HOST)

    async def apply() -> Applier[ArmedCaps]:
        applier = await change_run_limits(dispatched)
        await applier.run()
        return applier

    asyncio.run(apply())
    return dispatcher.stores.campaigns.armed_budget(at)


def _at(stores: Stores, hop: CycleHop) -> CampaignCycle:
    """*hop* with its campaign as a launch's door loads it."""
    return stores.campaigns.campaign_cycle(hop)


def _opened(stores: Stores, net: Router) -> tuple[Launch, CampaignConfig]:
    """*stores*' account's `LAUNCHED_DATASET` opened as every door opens it, its config laid."""
    launched_bank(stores, net, samples(90, "TRUE"))

    async def opening() -> tuple[Launch, CampaignConfig]:
        async with init_services(
            runnable_definition(resolve_dataset(stores, LAUNCHED_DATASET)),
            stores=stores,
        ) as session:
            assert session.dataset is not None, "a dataset session resolved its dataset"
            return laid_session(session, ConfigLayers.of(session.dataset, None))

    return asyncio.run(opening())


def _minted(stores: Stores, net: Router, layer: dict[str, Any] | None = None) -> Session:
    """A campaign of *stores*' account minted through the real door, nothing run: the opened
    session, *layer* laid over its config, the plan resolved and minted. The session is bound to
    its root cycle."""
    session, config = _opened(stores, net)
    if layer is not None:
        config = config.overlaid(Layer("campaign", layer))
    plan = mint.resolve_cycle_plan(session, config, Optimize(), session.bank.samples)
    return mint_now([plan], campaign_id=mint.fresh_campaign_id(session))[0]


async def _acted_at_terminal(stores: Stores, payload: Any) -> None:
    await CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.TERMINAL))


def _max_speed(hop: CycleHop) -> SetSampleLookaheadPayload:
    """Max speed standing across launches, so it is pressed before its run opens."""
    pressed = MAX_SPEED.model_copy(update={"auto": True}).model_dump()
    return SetSampleLookaheadPayload(**hop.model_dump(), **pressed)


def _answered_late(patched: pytest.MonkeyPatch, turns: Callable[[int], int]) -> None:
    """The world's backend answers its *n*th cell *turns(n)* loop turns late."""
    respond = FakeBackend.respond

    def late(self: FakeBackend, request: httpx.Request, body: bytes) -> Any:
        answer, n = respond(self, request, body), len(self.sent)
        if not inspect.isawaitable(answer):
            return answer

        async def landed() -> httpx.Response:
            for _ in range(turns(n)):
                await asyncio.sleep(0)
            return await answer

        return landed()

    patched.setattr(FakeBackend, "respond", late)


def _line(world: World, forks: int, ran: Shared | None = None) -> list[CycleHop]:
    """A campaign the world ran (*ran*'s copy, else its origin alone: another account mints its
    own), then *forks* cut off its origin by the operator's fork door."""
    if ran is None:
        root = asyncio.run(world.campaign(rounds=0, rows=24)).hop
    else:
        root, world = ran.made, world.adopt(ran)
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id)
    cut = (cut_operator_fork(world.stores, asked, CycleStart()) for _ in range(forks))
    return [root, *(root.model_copy(update={"cycle_id": c.take(world.stores)}) for c in cut)]


# 1. What a call costs


async def _grade_twice(
    tmp_path: Path, offline: Router, *, reply: str, query: str = "who?"
) -> tuple[int, list[_Sent], Any]:
    # A provider reporting no `cached_tokens` cannot catch the metering dropping the discount.
    usage = {
        "prompt_tokens": 11,
        "completion_tokens": 1,
        "total_tokens": 12,
        "prompt_tokens_details": {"cached_tokens": 8},
    }
    offline.llm.says = lambda body: completion(reply, model=body["model"], usage=usage)
    offline.llm.sent.clear()
    judge = JudgeStage(role="grade", temperature=0.0, model="grader-1", provider="openai")
    (ev,) = build_evaluators({"answer": JudgeSpec(name="sealqa", stages=[judge])}, beside=())
    graded = CycleEventLog(tmp_path / "graded.jsonl")
    # The grader's replies are the bound account's `judge_reuse`.
    with _billing_on(graded, spend_book()):
        for _ in range(2):
            row = MeasuredCell(sample_key="k0", query=query, predicted="Ada", ground_truth="Ada")
            computed = ev.compute(result=row, schema=None)
            assert inspect.isawaitable(computed)
            last = await computed
    return len(offline.llm.sent), _token_bills(graded), last


class _Reply(BaseModel):
    answer: str = Field(description="The answer.")


_MESSAGES: list[ChatMessage] = [{"role": "user", "content": "q"}]
_MAX_PRICE = {"max_price": {"prompt": 500000.0, "completion": 250000.0}}
_EVERY_FIELD: dict[str, Any] = {
    "temperature": 0.3,
    "max_tokens": 64,
    "response_model": _Reply,
    "reasoning_effort": "low",
    "top_p": 0.9,
    "seed": 7,
    "route_order": ["Alibaba"],
}


def _listed(input_usd: float, output_usd: float, lister: str, **tiers: float) -> dict[str, Any]:
    return {
        "input_cost_per_token": input_usd,
        "output_cost_per_token": output_usd,
        "litellm_provider": lister,
        **tiers,
    }


# Upstream's rows, as its fetch strips them.
_LISTED_RATES: dict[str, dict[str, Any]] = {
    # DeepSeek's first-party key, character-for-character OpenRouter's model id.
    "deepseek/deepseek-v4-flash": _listed(0.00000014, 0.00000028, "deepseek"),
    "openrouter/openai/gpt-oss-20b": _listed(0.00000004, 0.00000015, "openrouter"),
    "groq/openai/gpt-oss-120b": _listed(0.00000015, 0.0000006, "groq"),
    "gpt-4o": _listed(
        0.0000025,
        0.00001,
        "openai",
        cache_creation_input_token_cost=0.000003125,
        cache_read_input_token_cost=0.00000025,
    ),
    # A bare id whose own colon is part of the model, not a route selector.
    "anthropic.claude-haiku-4-5-v1:0": _listed(0.000001, 0.000005, "bedrock"),
    "openrouter/openrouter/auto": _listed(0.000002, 0.000004, "openrouter"),
    "orphan-model": {"input_cost_per_token": 0.000001},
    "openai/half-listed": {"input_cost_per_token": 0.000001},
}


@pytest.fixture
def listed_rates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, offline: Router
) -> Iterator[None]:
    """The world's price list, fetched over an empty floor."""
    offline.rates = dict(_LISTED_RATES)
    (tmp_path / "floor.json").write_text('{"models": {}}', encoding="utf-8")
    with monkeypatch.context() as patched:
        patched.setattr(pricing, "BUNDLED_PATH", tmp_path / "floor.json")
        assert pricing.refresh_rates(force=True).fault is None, (
            "the world's price list was not fetched"
        )
        yield


@pytest.mark.usefixtures("run_bound", "listed_rates")
def test_a_rate_belongs_to_its_provider_model_pair_never_the_model_alone() -> None:
    for model, provider, rate in (
        ("deepseek-v4-flash", "deepseek", Rate(0.00000014, 0.00000028)),
        ("deepseek/deepseek-v4-flash", "openrouter", None),
        ("deepseek-v4-flash", None, None),
        # A routing suffix selects another upstream host with its own rate.
        ("openai/gpt-oss-20b:nitro", "openrouter", None),
        ("openai/gpt-oss-20b", "openrouter", Rate(0.00000004, 0.00000015)),
        ("openai/gpt-oss-120b", "groq", Rate(0.00000015, 0.0000006)),
        ("gpt-4o", "openai", Rate(0.0000025, 0.00001, 0.000003125, 0.00000025)),
        # A row listing one side is unpriced, never zero on the other.
        ("half-listed", "openai", None),
    ):
        assert pricing.lookup_rate(model, provider) == rate, (
            f"{provider}/{model}: a rate belongs to the provider-model pair, not the model alone"
        )


@pytest.mark.usefixtures("run_bound", "listed_rates")
def test_a_key_prices_on_the_route_it_names_inline_and_a_call_no_row_prices_stays_unpriced() -> (
    None
):
    usd = pricing.compute_usd
    for key, expected in (
        ("anthropic.claude-haiku-4-5-v1:0", 10 * 0.000001 + 10 * 0.000005),
        ("openrouter/openrouter/auto", 10 * 0.000002 + 10 * 0.000004),
        ("deepseek/deepseek-v4-flash", 10 * 0.00000014 + 10 * 0.00000028),
        ("gpt-4o", 10 * 0.0000025 + 10 * 0.00001),
    ):
        routed = pricing.priced_pair(key, None, names_provider=True)
        assert usd(routed[0], 10, 10, provider=routed[1]) == pytest.approx(expected), (
            f"{key}: a key prices on the route it names inline"
        )
    assert pricing.priced_pair("orphan-model", None, names_provider=True) == (
        "orphan-model",
        None,
    ), "a row naming no lister invented a provider"
    assert usd("deepseek/deepseek-v4-flash", 10, 10, provider="openrouter") is None, (
        "a call no row prices read as priced"
    )


@pytest.mark.usefixtures("run_bound", "listed_rates")
def test_a_cache_read_reprices_inside_input_and_a_row_with_no_cache_tier_bills_it_at_input() -> (
    None
):
    usd = pricing.compute_usd
    cold = usd("gpt-4o", 1000, 0, provider="openai")
    hit = usd("gpt-4o", 1000, 0, provider="openai", cache_read_tokens=800)
    assert (cold, hit) == pytest.approx((1000 * 0.0000025, 200 * 0.0000025 + 800 * 0.00000025)), (
        "a cache read is a SUBSET of the input count: re-priced out of it, never added on top"
    )
    assert usd(
        "openai/gpt-oss-20b", 1000, 0, provider="openrouter", cache_read_tokens=800
    ) == pytest.approx(usd("openai/gpt-oss-20b", 1000, 0, provider="openrouter")), (
        "no cache tier on the row: the read bills at the INPUT price, never a rate nobody sourced"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_wire_cost_reaches_the_reply_and_a_bill_sums_the_parts_that_named_one() -> None:
    # OpenRouter's real shape: `cost` rides as an EXTRA on the usage object.
    def wired(usage: dict[str, Any] | None, usd: float | None = None) -> ChatReply:
        return ChatReply.model_validate(completion("{}", model="m", usage=usage, usd=usd))

    assert wired(None, usd=7.938e-05).cost == 7.938e-05, (
        "wire cost never reached the response, so nothing prices the optimizer"
    )
    for usage in ({"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}, None):
        assert wired(usage).cost is None, (
            f"{usage}: None, not 0.0 — 0.0 is a measurement, and satisfies the cap that should "
            "escalate to the table"
        )
    for reported, billed in (
        ((1e-05, 2e-05), 3e-05),
        ((None, 2e-05), 2e-05),
        ((1e-05, None), 1e-05),
        ((None, None), None),
    ):
        assert booked_sum(*reported) == (None if billed is None else pytest.approx(billed)), (
            f"{reported}: a bill is the sum of the parts that named one, absent only when none did"
        )


@pytest.mark.usefixtures("run_bound")
async def test_a_send_carries_only_what_its_client_sends_under_the_gateways_price_cap(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    async def ceiling(*_: Any, **__: Any) -> RateCeiling:
        return RateCeiling(tiers=(PriceTier(0, 0.5, 0.25),))

    async def send(host: str, asked: dict[str, Any]) -> None:
        with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=1)):
            await keyed_client(host).chat(
                ChatRequest(_MESSAGES, "m", **asked), label=CallLabel("l1", "optimizer")
            )

    offline.llm.says = lambda _body: '{"answer": "a"}'
    with monkeypatch.context() as patched:
        patched.setattr(base, "rate_ceiling", ceiling)
        for host, asked, sent in (
            ("groq", {"route_order": ["Alibaba"]}, False),
            ("openrouter", {}, True),
            ("openrouter", _EVERY_FIELD, True),
        ):
            offline.llm.sent.clear()
            sending = asyncio.create_task(send(host, asked))
            if sent:
                await sending
            else:
                with pytest.raises(ValueError):
                    await sending
            assert [body["provider"]["max_price"] for body in offline.llm.sent] == (
                [_MAX_PRICE["max_price"]] if sent else []
            ), (
                f"{host} {sorted(asked)}: a field its client cannot send reached the provider, "
                "or the gateway sent no price ceiling"
            )


@pytest.mark.usefixtures("run_bound")
async def test_a_truncated_attempt_keeps_its_token_split_past_the_reask_that_heals_it(
    offline: Router,
) -> None:
    # The healed answer is all the call returns: only the attempt's entry tells reasoning that
    # spent `max_tokens` from a runaway answer, and that evidence was paid for.
    spent = {"prompt_tokens": 9, "completion_tokens": 16000, "total_tokens": 16009}
    cut = completion('{"plan": "so the', model="m", usage=spent)
    cut["usage"]["completion_tokens_details"] = {"reasoning_tokens": 15000}
    cut["choices"][0]["finish_reason"] = "length"
    replies: Iterator[Said] = iter([cut, '{"answer": "a"}'])
    offline.llm.says = lambda _body: next(replies)
    with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)):
        response = await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_model=_Reply), label=CallLabel("l1", "optimizer")
        )
    assert [
        (a.finish_reason, a.usage and (a.usage.output, a.usage.reasoning), a.chars)
        for a in response.schema_repair_errors
    ] == [("length", (16000, 15000), 16)], "a truncated attempt's split was lost to its re-ask"


class _Plan(BaseModel):
    plan: str
    decision: str = ""


@pytest.mark.usefixtures("run_bound")
async def test_a_reply_cut_at_its_ceiling_is_reasked_though_its_repair_would_validate(
    offline: Router,
) -> None:
    # Repaired, the prefix validates with `decision` defaulted: acted on, the line forks on an
    # empty decision the model never wrote.
    cut = completion('{"plan": "abc', model="m")
    cut["choices"][0]["finish_reason"] = "length"
    replies: Iterator[Said] = iter([cut, '{"plan": "abc", "decision": "keep"}'])
    offline.llm.says = lambda _body: next(replies)
    with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)):
        response = await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_model=_Plan), label=CallLabel("l1", "optimizer")
        )
    assert (
        _Plan.model_validate(response.parsed).decision,
        [a.finish_reason for a in response.schema_repair_errors],
    ) == ("keep", ["length"]), "a reply cut at max_tokens was repaired and acted on"


@pytest.mark.usefixtures("run_bound")
async def test_an_ungraded_cell_bills_what_it_spent_and_a_replay_states_its_rows_price(
    tmp_path: Path, world: World
) -> None:
    async def ran_ungraded(*_args: Any) -> dict[str, Any]:
        spent = {"agent": {"input": 1200, "output": 300, "estimated": False, "cost_usd": 0.0076}}
        raise CellUnscoreableError("verifier timed out", spent=spent)

    cells = CycleEventLog(tmp_path / "cells.jsonl")
    unbounded = spend_book()
    in_process = fake_connector(
        "ungraded",
        execution="in_process",
        in_process_run=ran_ungraded,
        endpoint=None,
        pipeline_declaration=world.net.backend.declared,
    )
    async with world.opened(connector=in_process) as session:
        with scoped(ledger=cells), scoped(book=unbounded):
            row_ = await measure_sample(
                Sample(id=0, query="10452", ground_truth=None), session, PipelineParams()
            )
        with scoped(ledger=cells):
            emit_replayed_step_tokens(
                {"agent": StepUsage(TokenAccount(input=1200, output=300), rate_priced_usd=0.25)},
                {},
            )
    *ran, replayed = _token_bills(cells)
    assert row_.error_category == ErrorCategory.UNSCOREABLE, "an ungraded cell read as graded"
    assert [(r.price.cost_usd, r.input_tokens, r.replay) for r in ran] == [(0.0076, 1200, False)], (
        "a cell that ran without a grade billed nothing of what it spent"
    )
    assert (replayed.price.cost_usd, replayed.price.rate_priced_usd, replayed.replay) == (
        None,
        0.25,
        True,
    ), (
        "a replay states the price its row recorded: re-priced, incurred cost moves with each refresh"
    )


@pytest.mark.usefixtures("run_bound")
async def test_a_replayed_grading_is_metered_uncharged_and_an_empty_reply_never_cached(
    tmp_path: Path, offline: Router
) -> None:
    calls, metered, score = await _grade_twice(tmp_path / "judge", offline, reply="A")
    # Its own question, so the account's cache holds no reply for it.
    blank_calls, _, blank = await _grade_twice(
        tmp_path / "blank", offline, reply="   ", query="why?"
    )
    assert score.score == 1.0, "the replayed reply must grade identically, not merely cheaply"
    assert calls == 1, f"an identical comparison re-billed the provider: {calls}x"
    assert [m.replay for m in metered] == [False, True], "a served grading went unmetered"
    assert {m.price.kind for m in metered} == {"judge"}, "grading spend landed outside its bucket"
    # No charge: OUR cache served the reply. `cache_read`: the PROVIDER discounted a sent call.
    assert (metered[0].cache_read_tokens, metered[0].input_tokens) == (8, 11), (
        "cache_read is a SUBSET of input, never a deduction from it"
    )
    assert blank.score is None, "an unreadable grading is an absent verdict, never a zero"
    assert blank_calls == 2, "an empty reply was cached and replayed as if it were a verdict"


# 2. What a run is billed


def test_budget_equality_is_over_the_axes_each_names() -> None:
    # A lift is no bound, and an omitted axis no lift.
    for one, other, same in (
        (Budget(usd=1.0), Budget(usd=1.0), True),
        (Budget(usd=UNBOUNDED), Budget(), False),
        (Budget(usd=1.0, tokens=UNBOUNDED), Budget(usd=1.0), False),
        (Budget(usd=1.0), Budget(usd=2.0), False),
    ):
        assert (one == other) is same and (hash(one) == hash(other)) is same, (
            f"{one!r} and {other!r} read {'apart' if same else 'as one'}: equality saw another "
            "set of axes than the ones each names"
        )
    assert Budget(usd=1.0).only(MONEY_AXES).named == {"usd"}, "only() named an axis self did not"


@pytest.mark.usefixtures("run_bound")
def test_a_spawned_run_arms_the_book_its_launch_held_on_its_own_tenants_key(
    offline: Router,
) -> None:
    # A spawned run is its launch's identity, never one rebuilt from the tenant alone: that is the host's.
    signup = IdentityContext(
        user_id=UserId("sub-9"),
        tenant_id=TenantId("sub-9"),
        email="a@example.com",
        capabilities=frozenset({"campaign.run"}),
    )
    stores = workspace(signup)
    spawned = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    held = _held(
        stores,
        spawned,
        Budget(usd=0.25, tokens=40_000, rounds=UNBOUNDED, wall_clock_s=900.0),
        reserve=Budget(usd=0.5, tokens=80_000),
        # The operator named the USD axis and LIFTED the rounds cap: a lift stands as a lift.
        standing=Budget(usd=0.25, rounds=UNBOUNDED),
        step_rounds=2,
    )
    mode = RunMode(from_round=2)
    held_job = spawned.get(held.job_id)
    assert held_job is not None
    at = _minted(stores, offline).at
    launched = HeldLaunch(
        request=LaunchRequest(None, Budget(), at, mode=mode),
        opening=Opening(stores, spawned, held_job, held=held),
        hop=at.hop,
        closing=contextlib.AsyncExitStack(),
        session=None,
    )
    spec = launched.job_spec()
    book = _armed(stores, None, spec.budget)
    assert (book.budget, book.allotment, book.reserve) == (
        held.admitted.only(CYCLE_AXES),
        Budget(usd=0.25, tokens=40_000),
        Budget(usd=0.5, tokens=80_000),
    ), "the book the spawned run armed is not the budget its launch held"
    rebuilt = build_stores(
        spec.identity,
        root=fact_root(),
        projects_root=spec.projects_root,
        install_datasets_root=spec.install_datasets_root,
    )
    assert rebuilt.identity.host is stores.identity.host is False, (
        "a signup's run, rebuilt in its own process, spent the host's own key"
    )
    assert rebuilt.base_dir == stores.base_dir, "the spawned run billed another tenant's tree"


@pytest.mark.usefixtures("run_bound")
def test_a_ceiling_refuses_the_send_its_calls_out_would_carry_past_it() -> None:
    # A walk plans no more than the ceiling fits; a send past a wrong plan is refused at its hold.
    dollar = SendBound(input_tokens=0, output_tokens=0, usd=1.0)
    book = spend_book(5.0)

    def cell() -> Any:
        label = CallLabel("cell", "backend")
        return admitted(label, dollar, model=None, provider=None, paid_by="host")

    with scoped(book=book), contextlib.ExitStack() as out:
        held = [out.enter_context(cell()) for _ in range(5)]
        with pytest.raises(SendRefusedError) as refused:
            out.enter_context(cell())
        for bill in held:
            bill.settle(Billed(TokenAccount(), 1.0))
    assert (refused.value.category, book.spent.sent_usd) == (ErrorCategory.SPEND_CEILING, 5.0), (
        "a spend ceiling binds BEFORE a call: every cell out is counted at its bound"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_search_ceiling_meters_its_search_and_prices_a_reread_once_per_campaign(
    tmp_path: Path,
) -> None:
    # The bench grades past the search's ceiling; a launch's re-read of a cell its campaign priced is free.
    metered: tuple[tuple[CeilingMeter, TokenUsageKind, bool], ...] = (
        ("search_incurred", "optimizer", True),
        ("search_incurred", "bench", False),
        ("bill", "bench", True),
    )
    for meters, kind, binds in metered:
        assert spend_book(1.0, meters=meters).binds(kind) is binds, f"{meters} binds {kind}"
    campaign = tmp_path / "campaign"
    laid_ledger(campaign_cycles_dir(campaign) / "stopped").append(PricedKeyRecord(priced_key="k"))
    rescope(priced=campaign)
    reread: tuple[tuple[CeilingMeter, str, bool], ...] = (
        ("search_incurred", "k", True),
        ("search_incurred", "j", False),
        ("bill", "j", True),
    )
    for meters, key, free in reread:
        assert spend_book(1.0, meters=meters).replays_free(key) is free, (
            f"under {meters}, a re-read of {key} is {'billed' if free else 'free'}"
        )


@pytest.mark.usefixtures("run_bound")
def test_a_skip_stands_on_the_walk_its_opener_filed_past_a_replayed_earlier_walk(
    tmp_path: Path,
) -> None:
    skips = CycleEventLog(CycleLayout(tmp_path / "skips").ledger)

    def walk(cid: str, ordinal: int, n: int, cut: CutKind | None) -> None:
        cells = [(i, (f"k{i}", "a", False)) for i in range(n)]
        arm_walk(skips, cells, rnd=2, individual=cid, role=MeasurementRole.PANEL, walk=ordinal)
        state = arm_state(cid, cut=cut, total=n, walk=ordinal)
        skips.append(ArmRecord(round=2, arm=ArmKey(cid), state=state))

    def standing() -> StandingRounds:
        return read_line(CycleLayout.of_ledger(skips.path).cycle_dir, STANDING_ROUNDS)

    # gepa's parent: measured on its first walk, skipped 3 cells into its second.
    walks: tuple[tuple[str, int, int, CutKind | None], ...] = (
        *(("a", 0, 3, "skipped"), ("b", 0, 2, "skipped"), ("b", 1, 8, None)),
        *(("p", 0, 5, None), ("p", 1, 3, "skipped")),
    )
    with scoped(round=2):
        for cid, ordinal, n, cut in walks:
            walk(cid, ordinal, n, cut)
    filed = {(2, "a", 0): 3, (2, "b", 0): 2, (2, "p", 1): 3}
    assert standing().skipped == filed, "a later walk's end took an earlier walk's skip"
    skips.append(RoundEnteredRecord(round=2))
    assert standing().skipped == filed, "a resume re-entering lost a skip"
    assert [standing().walk(2, ArmKey(c)) for c in "abp"] == [0, 0, 0], "a resume walks anew"
    with scoped(round=2):
        walk("p", 0, 5, None)
    assert standing().skip_at(2, ArmKey("p"), standing().walk(2, ArmKey("p"))) == 3, (
        "a replayed earlier walk erased the skip its arm's next walk stops at"
    )
    skips.append(RoundEnteredRecord(round=2, rewound=True))
    assert standing().skipped == {}, "a regenerated round inherited a displaced skip"


@pytest.mark.usefixtures("run_bound")
def test_an_arms_walk_read_past_a_resume_is_what_its_lines_file(tmp_path: Path) -> None:
    lines = CycleEventLog(CycleLayout(tmp_path / "walked").ledger)

    def walk(ordinal: int, ids: list[int], draw: Draw) -> None:
        cells = [(i, (f"k{i}", f"a{i}", False)) for i in ids]
        arm_walk(
            lines,
            cells,
            rnd=2,
            individual="p",
            role=MeasurementRole.PARENT,
            walk=ordinal,
            draw=draw,
        )
        if draw == "catch_up":
            return
        ended = arm_state("p", total=len(ids), walk=ordinal)
        opened = {k: v for k, v in ended.model_dump().items() if k in Measuring.model_fields}
        opened |= {"state": "measuring", "sample_order": ids}
        lines.append(ArmRecord(round=2, arm=ArmKey("p"), state=Measuring.model_validate(opened)))
        lines.append(ArmRecord(round=2, arm=ArmKey("p"), state=ended))

    def walked() -> tuple[tuple[int, ...], list[str], tuple[str, ...]]:
        cycle = CycleLayout.of_ledger(lines.path).cycle_dir
        arm = read_line(cycle, STANDING_ROUNDS).arms[2, ArmKey("p")]
        return arm.asked, [cell.key for cell in arm.rows], arm.caught

    # The parent's first read, its race's catch-up on k7, then its election read re-reading k1.
    walks: tuple[tuple[int, list[int], Draw], ...] = (
        (0, [3, 1, 2], "own"),
        (0, [7], "catch_up"),
        (1, [4, 1], "own"),
    )
    with scoped(round=2):
        for ordinal, ids, draw in walks:
            walk(ordinal, ids, draw)
    filed = ((3, 1, 2, 4), ["k3", "k1", "k2", "k4", "k7"], ("k7",))
    assert walked() == filed, "the arm's walk is not what its lines file"
    lines.append(RoundEnteredRecord(round=2))
    with scoped(round=2):
        for ordinal, ids, draw in walks:
            walk(ordinal, ids, draw)
    assert walked() == filed, "a resumed walk reads otherwise than its lines file"


def _inner_seat(
    stores: Stores, seats: InnerCells, *, opens: bool = True
) -> tuple[InProcessWorkload, Sample]:
    """An outer cycle's one seat on the workload its spawn lays, and the cell that asks it; one
    that never *opens* its session reads no seat definition."""
    owner = CycleHop(campaign_id="ppself__aaaaaa", cycle_id="cycle_deadbeef0000")
    spawning = InnerSpawnContext(
        stores=stores,
        inside=(owner,),
        enclosing=(),
        acting=(),
        cells=seats,
        definitions=seat_definitions(stores, seats) if opens else {},
        purpose=Optimize(),
        ruler=0,
    )
    (seat,) = seats.cells
    pin = PinnedCell(cell=seat, instrument="i").pin()
    workload = InProcessWorkload(experiment=None, experiment_dir=None, program=None, spawn=spawning)
    return workload, Sample(id=0, query=seat.id, ground_truth=None, source_pin=pin)


@pytest.mark.usefixtures("run_bound")
async def test_an_inner_runs_stop_reaches_its_outer_cell_off_the_cycle_it_ended_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Any
) -> None:
    # A journey: the backend's hole is re-asked, and the re-ask rebases before the provider refuses.
    launched_bank(built_stores, offline, samples(40, "TRUE"))
    laid = defaulted_config({"optimization": {"optimizer": "potter", "degradation_threshold": 0.0}})
    workload, cell = _inner_seat(
        built_stores, inner_cells("potter", dataset=LAUNCHED_DATASET, campaign=laid)
    )
    rounds: list[str] = []
    walked = round_walk.execute_round

    async def _round(cycle: Any, round_num: int, **_final: bool) -> Any:
        """Ask 1's round holed by the backend's 504; ask 2's rebases; its fork's, refused."""
        if not round_num:
            return await walked(cycle, round_num)
        rounds.append(cycle.session.hop.cycle_id)
        if len(rounds) == 1:
            hole = measurement(0, None, error="504: no reply in 164s", error_category="SERVER")
            stop = panel_gate_tripped([hole], None, "strict")
            assert stop is not None
            raise stop
        if len(rounds) == 2:
            raise StopLoop(
                StopReason.REBASED,
                fork=RebaseRequest(
                    fork_from_round=round_num,
                    trigger=ForkTrigger.OPTIMIZER_REBASE,
                    reason="rebased",
                    issued_by=SYSTEM_PRINCIPAL,
                ),
            )
        raise SendRefusedError("Insufficient credits", category=ErrorCategory.PROVIDER_CREDIT)

    monkeypatch.setattr(loop, "execute_round", _round)
    with (
        scoped(account=built_stores),
        scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
        scoped(book=spend_book(1000.0), round=0),
        pytest.raises(CellSendRefusedError) as refused,
    ):
        await spawn.run_inner_cycle(workload, cell, {})
    assert len(rounds) == 3 and rounds[1] != rounds[2], (
        f"no fork re-asked: {rounds}, {refused.value}"
    )
    assert "Insufficient credits" in str(refused.value), (
        "the outer cell read the stop off the cycle its run rebased from, not the one it ended on"
    )


@pytest.mark.usefixtures("run_bound")
async def test_a_seat_its_admission_refuses_mints_no_campaign_and_opens_no_observer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Any
) -> None:
    launched_bank(built_stores, offline, samples(40, "TRUE"))
    laid = defaulted_config({"optimization": {"optimizer": "potter", "degradation_threshold": 0.0}})
    seats = inner_cells("potter", dataset=LAUNCHED_DATASET, campaign=laid)
    workload, cell = _inner_seat(built_stores, seats)
    opened: list[object] = []
    monkeypatch.setattr(run_entry, "enter_cycle", lambda *a, **_kw: opened.append(a))

    def _refused(*_a: object, **_kw: object) -> NoReturn:
        raise MachineBusyError(holding="", holder_user="", started_at=None)

    monkeypatch.setattr(spawn, "admit", _refused)
    with (
        scoped(account=built_stores),
        scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
        scoped(book=spend_book(1000.0), round=0),
        pytest.raises(MachineBusyError),
    ):
        await spawn.run_inner_cycle(workload, cell, {})
    asked = spawn.inner_campaign_id(LAUNCHED_DATASET, seats.cells[0], {})
    assert (
        sandbox_store(built_stores, workload.spawn.inside[-1]).campaigns.load_campaign(asked)
        is None
    ), "a seat refused at its admission left its minted campaign"
    assert not opened, "a seat refused at its admission opened its observers"


@pytest.mark.usefixtures("run_bound")
@on_jumping_clock
async def test_an_outer_cell_outlasts_its_inner_runs_holds_and_the_launch_clock_cuts_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    held_s, ran = 24 * 3600.0, {"out": False, "cancelled": False}

    async def _inner(_cell: Any, _minted: list[Any], _spawned_by: dict[str, Any]) -> Any:
        """Held a day by a throttled provider; SWALLOWS a cancel, which a re-raising stub cannot catch."""
        try:
            await asyncio.sleep(held_s)
            ran["out"] = True
        except asyncio.CancelledError:
            ran["cancelled"] = True
        return cycle_result([], 0.0, []), [], "its rounds ran out"

    monkeypatch.setattr(spawn, "_run_inner_campaign", _inner)
    workload, cell = _inner_seat(built_stores, inner_cells("potter"), opens=False)
    for launch_clock_s, cut in ((None, False), (30.0, True)):
        ran.update(out=False, cancelled=False)
        with (
            scoped(account=built_stores),
            scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
            scoped(book=spend_book(None, usd_reserve=None, wall_clock_s=launch_clock_s), round=0),
            pytest.raises(CellUnscoreableError) as raised,
        ):
            # As `_send_cell` lays it: the connector's own seconds, under the launch's wall clock.
            own_s = spawn.CONNECTOR.cell_envelope_s(workload, cell, PipelineParams())
            budget_s = cell_budget_s(own_s, cell)
            async with CellEnvelope(budget_s, attempts=1, label=cell.query):
                await spawn.run_inner_cycle(workload, cell, {})
        assert isinstance(raised.value, CellHaltedError) is cut, (launch_clock_s, raised.value)
        assert ran == {"out": not cut, "cancelled": cut}, (launch_clock_s, ran)


@pytest.fixture
def ledger_index(tmp_path: Path) -> CycleEventLog:
    return laid_ledger(tmp_path / "index")


def _sent_on(stores: Stores, ledger: CycleEventLog, cost_usd: float | None, **fields: Any) -> None:
    """One call billed onto *ledger*, its hold and bill on *stores*' account's book."""
    ledger.append(sent_call(stores.charges, ledger.path, cost_usd, **fields))


def _bill_calls(
    log: CycleEventLog, n: int, round: int | None = None, *, stores: Stores | None = None
) -> None:
    """*stores*: the account a thread's sends bill to, which no run scope lends it."""
    for _ in range(n):
        _sent_on(
            stores or account_stores("a ledger's calls"),
            log,
            1.0,
            kind="backend",
            node="llm_only",
            model="openai/gpt-oss-20b",
            provider="openrouter",
            output_tokens=1,
            duration_s=1.0,
            round=round,
        )


def _seed(log: CycleEventLog, model: str) -> None:
    overlay = {"llm_only": NodeCall(model=model)}
    log.append(CycleMintedRecord(start=CycleStart(pipeline_overlay=overlay)))


def _tailed(
    log: CycleEventLog, stores: Stores | None = None
) -> tuple[float, int, CycleStart | None]:
    cycle_dir = CycleLayout.of_ledger(log.path).cycle_dir
    # The ledger before the book: a send's bill is booked before its line lands.
    spans = read_line(cycle_dir, LEDGER_SPEND)
    spent = spans_spend(
        spans, money_on((stores or account_stores("a ledger's calls")).charges.path)
    )
    seeded = read_line(cycle_dir, last(CycleMintedRecord, CYCLE))
    return spent.spend.total_used_usd, spent.calls, None if seeded is None else seeded.start


def _cold(log: CycleEventLog) -> tuple[float, int, CycleStart | None]:
    rows = [json.loads(line) for line in read_lines(log.path)]
    book = account_stores("a ledger's calls").charges.path
    bills = [json.loads(line) for line in read_lines(book)]
    price_of = {(b["hold_id"], b["part"]): b["price"] for b in bills if b["record_type"] == "bill"}
    sent = [row["money"] for row in rows if row["record_type"] == "token_usage"]
    prices = [price_of[part["hold_id"], part["part"]] for part in sent]
    billed = sum(price["usd"] for price in prices if price["read"] == "reported")
    seeds = [row["start"] for row in rows if row["record_type"] == "cycle_minted"]
    seeded = CycleStart.model_validate(seeds[-1]) if seeds else None
    return billed, len(prices), seeded


# The compaction cuts the file the grown index has already read.
@pytest.mark.usefixtures("run_bound")
def test_a_ledger_index_serves_the_file_as_it_stands_grown_then_compacted(
    ledger_index: CycleEventLog,
) -> None:
    index = ledger_index
    _bill_calls(index, 3)
    _seed(index, "first")
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 3, (
        "the index served another bill than the file"
    )
    _bill_calls(index, 2, round=2)
    _seed(index, "second")
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 3 + 2, (
        "the index missed rows appended past its tail"
    )
    spans = read_line(CycleLayout.of_ledger(index.path).cycle_dir, LEDGER_SPEND)
    by_round = spans_spend(
        spans, money_on(account_stores("a ledger's calls").charges.path)
    ).by_round
    assert {r: spent.total_used_usd for r, spent in by_round.items()} == {0: 3.0, 2: 2.0}, (
        "the per-round split is the same bill: a call that carries no round banks at the origin's"
    )
    write_jsonl(index.path, [json.loads(line) for line in read_lines(index.path)[:2]])
    assert _tailed(index) == _cold(index) == (2.0, 2, None), (
        "a compaction swaps the file for a shorter one; the index kept its old rows"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_ledger_index_read_in_a_race_with_its_writer_sees_no_torn_bill(
    ledger_index: CycleEventLog,
) -> None:
    index = ledger_index
    _bill_calls(index, 2)
    seen: list[tuple[float, int]] = []
    written, stores = threading.Event(), account_stores("a ledger's calls")

    def read() -> None:
        racing = True
        while racing:
            racing = not written.is_set()
            seen.append(_tailed(index, stores)[:2])

    # A spinning reader holds the GIL a whole switch interval each time the writer's I/O lets it
    # go, so the writer waits ~5 ms per syscall (3 s on Windows): it takes the GIL back at once.
    switch = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        reader = threading.Thread(target=read)
        reader.start()
        _bill_calls(index, 10)
        _seed(index, "third")
        written.set()
        reader.join()
    finally:
        sys.setswitchinterval(switch)
    assert all(usd == calls for usd, calls in seen), (
        f"a reader racing the writer saw a torn bill: {[s for s in seen if s[0] != s[1]][:3]}"
    )
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 2 + 10, (
        "the index lost a row written under a race"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_ledger_file_shared_by_two_writers_loses_no_bill_to_the_index(
    ledger_index: CycleEventLog,
) -> None:
    index = ledger_index
    _bill_calls(index, 2 + 10)
    assert _tailed(index) == _cold(index), "the index served another bill than the file"
    start, stores = threading.Barrier(2), account_stores("a ledger's calls")

    def flood() -> None:
        own = CycleEventLog(index.path)
        start.wait()
        _bill_calls(own, 10, stores=stores)

    writers = [threading.Thread(target=flood) for _ in range(2)]
    for writer in writers:
        writer.start()
    for writer in writers:
        writer.join()
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 2 + 10 + 2 * 10, (
        "writers sharing one file — the server's command beside the run's records — lost a bill"
    )


# The refused purge reads the cell the named home carried.
@pytest.mark.usefixtures("run_bound")
def test_a_cell_one_account_paid_replays_free_to_another_only_from_a_named_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def account(sub: str) -> Stores:
        signed_in = IdentityContext(user_id=UserId(sub), tenant_id=TenantId(sub))
        return workspace(signed_in)

    cell_entry = filed_under([("llm_only", NodeCall(model="m"))])
    paid = MeasuredCell.from_wire(
        {
            "sample_key": "k",
            "pipeline_data": {"step_tokens": {"llm_only": {"input": 900, "rate_priced_usd": 0.3}}},
        }
    )

    def replayed_by_bob() -> list[str]:
        return [
            answer.cell.sample_key for answer in account("bob-id").archive.population(cell_entry)
        ]

    def bank_and_replay(shared: str) -> tuple[list[str], float]:
        monkeypatch.setattr(settings, "SHARED_ARCHIVE", shared)
        filed(account("ada-id").archive, [paid], cell_entry, created_at=shared)
        ledger = CycleEventLog(tmp_path / f"bob-{shared}.jsonl")
        book = spend_book(1.0, meters="bill", metered_on=ledger.path)
        with _billing_on(ledger, book):
            for answer in account("bob-id").archive.population(cell_entry):
                emit_replayed_step_tokens(answer.cell.pipeline.step_tokens, {})
        return replayed_by_bob(), book.spent.sent_usd

    assert bank_and_replay("") == ([], 0), "one account replayed a cell another paid for"
    assert bank_and_replay("lab") == (["k"], 0), (
        "a named home did not carry one account's cell to another, or its replay billed him"
    )
    # Only the host purges the home every account's cells live in.
    with pytest.raises(PayloadInvalidError):
        purge_cold_store(account("ada-id"), apply=True)
    assert replayed_by_bob() == ["k"], "an account's refused purge still took the shared home"
    purge_cold_store(workspace(default_identity()), apply=True)


# 3. A campaign's ceiling


@dataclasses.dataclass
class _Provider:
    """What the world's provider does as the journey flips it: an unpriced reply, at a random
    lag, sometimes timed out, hung, cut by a TLS fault once, unbilled, or down."""

    rng: random.Random = dataclasses.field(default_factory=lambda: random.Random(7))
    flaky: bool = False
    hang: bool = False
    broken_once: bool = False
    unbilled: bool = False
    down: bool = False

    async def __call__(self, body: dict[str, Any]) -> Said:
        if self.down:
            return httpx.Response(500, json={"error": "down"})
        if self.broken_once:
            self.broken_once = False
            raise ssl.SSLError("bad record mac")
        await asyncio.sleep(self.rng.random() * 0.02)
        if self.flaky and self.rng.random() < 0.2:
            raise httpx.ReadTimeout("late")
        if self.hang:
            await asyncio.Event().wait()
        prompt = self.rng.randint(1, len(body["messages"][0]["content"]))
        said = self.rng.randint(0, body["max_completion_tokens"])
        usage = {"prompt_tokens": prompt, "completion_tokens": said, "total_tokens": prompt + said}
        return completion("ok", model="gpt-x", usage=None if self.unbilled else usage)


# A cut of 600 input and 1500 output tokens at `_priced_wire`'s rates.
_HOLD_USD = 600 * 1e-6 + 1500 * 2e-6


def _priced_wire(offline: Router) -> _Provider:
    offline.rates = {"openai/gpt-x": {"input_cost_per_token": 1e-6, "output_cost_per_token": 2e-6}}
    assert pricing.refresh_rates(force=True).fault is None, "the world's price list was not fetched"
    offline.llm.says = provider = _Provider()
    return provider


async def _owned_chat(node: str, content: str = "x", *, max_tokens: int = 10) -> Any:
    """One optimizer send through the registry's client, owned as an entry owns it."""
    with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
        return await keyed_client("openai").chat(
            ChatRequest([{"role": "user", "content": content}], "gpt-x", max_tokens=max_tokens),
            label=CallLabel(node, "optimizer"),
        )


@contextlib.contextmanager
def _billing_on(ledger: CycleEventLog, book: Any) -> Iterator[None]:
    with scoped(ledger=ledger), scoped(book=book):
        yield


class _Sent(NamedTuple):
    """A ledger's send at the price the account's book billed it; a replay at its own."""

    node: str
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int | None
    root_filing: RootFiling | None
    price: CallPrice
    replay: bool


def _token_bills(ledger: CycleEventLog, charges: ChargeBook | None = None) -> list[_Sent]:
    book = money_on((charges or _charges()).path)
    sends = []
    for r in ledger_records(ledger):
        if isinstance(r, TokenUsageRecord):
            price = r.money if isinstance(r.money, CallPrice) else _billed_as(book, r.money)
            filed = (r.node, r.input_tokens, r.output_tokens, r.cache_read_tokens, r.root_filing)
            sends.append(_Sent(*filed, price, r.sent is None))
    return sends


def _billed_as(book: Money, sent: SentPart) -> CallPrice:
    return book.parts[sent.hold_id, sent.part].bill.price


def _charges() -> ChargeBook:
    return account_stores("the test").charges


def _live_job(stores: Stores) -> str:
    """A job in flight in this process, for a hold filed by hand under its id: a hold no live
    job names holds nothing (`ChargeBook.money`)."""
    return (
        JobRegistry.attach(stores.jobs_dir)
        .create(
            user_id=str(stores.identity.user_id),
            principal_id=str(stores.identity.user_id),
            workspace=stores.campaigns.workspace,
            hop=None,
            holder=PaidCall("turn"),
        )
        .job_id
    )


_CELL = CallLabel("cell", "backend")
_BENCH = CallLabel("b", "bench")
_OPTIMIZER = CallLabel("o", "optimizer")


def _bill(hold_id: str, usd: float | None, *, key_source: KeySource = "host") -> Bill:
    """``None``: a bill in tokens alone, naming no price."""
    read: PriceRead = "unread" if usd is None else "reported"
    price = CallPrice(kind="backend", model=None, provider=None, read=read, usd=usd)
    return Bill(hold_id=hold_id, part=0, key_source=key_source, price=price, tokens=0)


def _drawn(book: SpendBook, usd: float, *, key_source: KeySource = "host", priced: bool) -> None:
    """A call under *book*'s job held at *usd* that billed it, or billed no price."""
    call = Hold(
        hold_id=uuid.uuid4().hex,
        on="account",
        parent=book.hold_id,
        key_source=key_source,
        bound=Budget(usd=usd, tokens=0),
        resource="backend",
        node="cell",
        ledger="drawn.jsonl",
    )
    booked(book.charges, call, _bill(call.hold_id, usd if priced else None, key_source=key_source))


def _unpriced_sends(ledger: CycleEventLog) -> int:
    """The account's sends on *ledger* billed with no price, which hold their bound."""
    charges = _charges()
    on = charges.held_on(ledger.path)
    return sum(hold.ledger == on for hold in money_on(charges.path).unpriced)


def test_a_raise_ends_a_run_on_one_reading_of_its_stop_its_fault_and_its_owed_cancel() -> None:
    cancel, abort = (
        asyncio.CancelledError(),
        StopLoop(StopReason.OPTIMIZER_ABORT, detail="l2: gone"),
    )
    crash = RuntimeError("boom")
    # raise → its stop, a fault filed, its pause's cause, the cancel owed its asker
    for exc, reason, faulted, cause, owed in (
        (crash, StopReason.CRASHED, True, PauseCause.INTERRUPT, None),
        (cancel, StopReason.PAUSED, False, PauseCause.CANCELLED, cancel),
        (KeyboardInterrupt(), StopReason.PAUSED, False, PauseCause.INTERRUPT, None),
        (abort, StopReason.OPTIMIZER_ABORT, False, PauseCause.INTERRUPT, None),
    ):
        end = run_end(exc)
        said = (end.reason, end.error is not None, end.cause, end.owed)
        assert said == (reason, faulted, cause, owed), f"{exc!r} ended its run as {said}"
    assert run_end(abort).detail == abort.detail, "a layer's stop lost its own words"


async def test_a_ctrl_c_at_the_launchs_first_await_pauses_it_on_the_wiring_it_declared(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The close declares its stop on the run's wiring, so the wiring stands before anything awaits.
    def interrupted(*_args: object, **_kwargs: object) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(open_cycle, "refresh_rates", interrupted)
    ran = await world.campaign(rounds=0)
    assert ran.result.end.reason is StopReason.PAUSED, (
        f"a Ctrl+C before the launch priced its cells ended it {ran.result.end.reason}"
    )


def _admissions(monkeypatch: pytest.MonkeyPatch) -> list[collections.Counter[str]]:
    """Each admission's appends, by the file each lands on (the account's book or a ledger), and
    its reads of the account's money."""
    admissions: list[collections.Counter[str]] = []
    admit, append, read, live = admission.admit_money, Log.append, ChargeBook.money, [False]

    def admitting(*args: Any, **kwargs: Any) -> Any:
        admissions.append(collections.Counter())
        live[0] = True
        try:
            return admit(*args, **kwargs)
        finally:
            live[0] = False

    def appending(log: Log[Any], *rows: Any, **kwargs: Any) -> Any:
        if live[0]:
            admissions[-1]["book" if log.path.name == CHARGES_FILE else log.path.name] += 1
        return append(log, *rows, **kwargs)

    def reading(charges: ChargeBook) -> Any:
        if live[0]:
            admissions[-1]["money"] += 1
        return read(charges)

    monkeypatch.setattr(admission, "admit_money", admitting)
    # And this module's own import of it, which `shared_ceiling`'s launch admits through.
    monkeypatch.setitem(globals(), "admit_money", admitting)
    monkeypatch.setattr(Log, "append", appending)
    monkeypatch.setattr(ChargeBook, "money", reading)
    return admissions


async def test_an_admission_on_a_cycle_is_one_book_write_and_no_ledger_line(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A resume's launch and a scoring pass each admit on a cycle its opener already holds.
    ran = await world.campaign(rounds=0)
    admissions = _admissions(monkeypatch)
    await world.resume(ran.hop)
    async with paid_pass(
        stores=world.stores,
        pass_kind=MeasurementRole.BENCH,
        at=world.stores.campaigns.campaign_cycle(ran.hop),
        declared=Budget(),
        sends=(),
    ):
        pass
    assert [dict(counted) for counted in admissions] == [{"book": 1, "money": 1}] * 2, (
        f"an admission wrote {admissions}, not one book write and no ledger line on one money read"
    )
    # Its control: a line on the cycle's ledger lands through the `Log.append` the spy counts.
    ledger = ledger_log(world.stores.campaigns.ledger(ran.hop))
    assert type(ledger) is Log, "vacuous: a ledger line lands past the spy"


def test_a_launch_moving_its_campaigns_ceiling_reshares_it_in_its_one_book_write(
    built_stores: Stores,
    world: World,
    ran_24: Shared,
    shared_ceiling: _SharedCeiling,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Fork b's $1.00 raises the ceiling fork a's $0.50 set, re-sharing it over the live cycles.
    _, launch, _, _ = shared_ceiling
    _, fork_a, fork_b, _ = _line(world, 3, ran_24)
    launch(fork_a, 0.5)
    admissions = _admissions(monkeypatch)
    launch(fork_b, 1.0)
    ceiling = built_stores.campaigns.read_ceiling(_at(built_stores, fork_b).campaign.campaign_id)
    assert ceiling is not None and ceiling.bound.usd == 1.0, "vacuous: the launch moved no ceiling"
    # Its live sibling's claim is read off the one money read, never a read of its own.
    assert [dict(counted) for counted in admissions] == [{"book": 1, "money": 1}], (
        f"a launch re-sharing its ceiling wrote {admissions}, not one book write on one money read"
    )


async def test_a_launch_sweeps_no_ceiling_its_cycle_declared(world: World) -> None:
    # The declared ceiling lives on the ledger alone, so a relaunch's flag sweep cannot take it.
    paused = await world.campaign(rounds=3, rows=24, step_rounds=1)
    hop = paused.hop
    capped = ChangeRunLimitsPayload(
        campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, budget=Budget(rounds=1)
    )
    await CommandDispatcher(world.stores).dispatch(CommandCall(capped, door=Door.HOST))
    resumed = await world.resume(hop)
    # 24 rows elect no child: the run ends on its round cap, keeping nothing.
    assert resumed.result.end.reason is StopReason.NOTHING_KEPT
    assert world.stores.campaigns.standing_rounds(hop, moment=None).last_closed == 1, (
        "a launch swept the ceiling: its run went on past the declared round cap"
    )


async def test_a_launch_admitted_below_its_declared_cap_reads_one_budget(world: World) -> None:
    # The admitted cap is run state on the span: the wiring, the loop's stop and the close read it.
    ran = await world.campaign(rounds=3, rows=24, budget=Budget(rounds=1))
    stores, at = world.stores, ran.session.at
    limits = stores.campaigns.run_limits(at)
    assert limits is not None
    read = (limits.budget.rounds, ran.result.final.round_budget, ran.result.end.reason)
    assert read == (1, 1, StopReason.NOTHING_KEPT), f"a launch admitted at 1 round read {read}"
    assert stores.campaigns.standing_rounds(ran.hop, moment=None).last_closed == 1
    assert cycle_config(stores, at).config.optimization.budget.rounds == 3, (
        "the run's admitted cap was written onto the config, which keeps the one it declared"
    )


def _stopped_on(book: SpendBook) -> StopReason | None:
    return None if (stop := budget_stop(book)) is None else stop.reason


def test_a_mid_run_ceiling_reaches_the_running_book_and_the_loop(
    built_stores: Stores, offline: Router
) -> None:
    # The declared ceiling lives on the ledger alone, so a launch's flag sweep cannot take it.
    campaigns = built_stores.campaigns
    session = _minted(built_stores, offline)
    hop = session.hop
    cycle_dir = campaigns.cycle_dir(hop)
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    declared = _held(built_stores, jobs, Budget())

    def declare(budget: Budget) -> None:
        # Money binds on the cycle's share, the rest on its own axes: both records, both live.
        campaigns.append(hop, StandingBudgetRecord(budget=budget.only(CYCLE_AXES)))
        claimed(built_stores, hop, declared.job_id, budget.only(MONEY_AXES))

    _sent_on(built_stores, CycleEventLog.open(CycleDir(cycle_dir)), 1.0, input_tokens=9_000)
    book = _armed(built_stores, hop, declared)
    assert budget_stop(book) is None, (
        "a run that declared NOTHING still holds a book, which stays silent until a ceiling exists"
    )
    declare(Budget(usd=0.50))
    assert _stopped_on(book) is StopReason.SPEND_BUDGET, "a mid-run ceiling reached no book"
    declare(Budget(tokens=5_000))
    assert _stopped_on(book) is StopReason.TOKEN_BUDGET, "a token ceiling bound nothing"
    session.span.held = declared.model_copy(update={"admitted": Budget(usd=0.025, rounds=50)})
    declare(Budget(rounds=3))
    pause_at = round_bounds(session)
    assert (session.span.run_budget().rounds, pause_at) == (3, None), (
        "a mid-run round cap reached no loop"
    )
    assert budget_stop(book) is None, "a lifted ceiling still governed the run"
    # Another PROCESS's reshare lands on the account's book, behind this process's own write of it.
    on = built_stores.charges.held_on(campaigns.ledger(hop))
    ChargeBook(built_stores.charges.account_dir).file(
        Hold.claim(declared.job_id, on, Budget(usd=0.50))
    )
    assert _stopped_on(book) is StopReason.SPEND_BUDGET, (
        "a share another process moved was hidden from the running book"
    )
    declare(Budget(rounds=UNBOUNDED))
    round_bounds(session)
    assert session.span.run_budget().rounds is None, (
        "a LIFT of the round cap reads as no cap, never a fall back to the config's"
    )


def test_moving_one_ceiling_leaves_the_other_at_its_launch_cap(
    built_stores: Stores, offline: Router
) -> None:
    moved = _minted(built_stores, offline).hop
    moved_on = CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(moved)))
    _sent_on(built_stores, moved_on, 0.10, input_tokens=210_000)
    registry = JobRegistry(built_stores.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="default",
        principal_id="default",
        workspace=built_stores.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=moved,
    )
    _admitted(built_stores, registry, job.job_id, Budget(usd=0.30, tokens=5_000_000))
    caps = HeldBudget(
        admitted=Budget(usd=0.30, tokens=210_000),
        standing=Budget(),
        job_id=job.job_id,
        share=Budget(usd=0.30, tokens=210_000),
        step_rounds=None,
    )
    moved_book = _armed(built_stores, moved, caps)
    assert _stopped_on(moved_book) is StopReason.TOKEN_BUDGET, "the token ceiling bound nothing"
    dispatcher = CommandDispatcher(built_stores, registry)
    armed = _change_run_limits(dispatcher, moved, Budget(usd=0.50))
    assert armed.usd == pytest.approx(0.50), (
        "the change armed no ceiling a replay could stop the run at"
    )
    assert _stopped_on(moved_book) is StopReason.TOKEN_BUDGET, (
        "a USD raise lifted the token ceiling"
    )
    assert moved_book.allotment.usd == pytest.approx(0.50), (
        "$0.50 ceiling, $0.10 of it this cycle's own: the running book binds another share"
    )
    _change_run_limits(dispatcher, moved, Budget(usd=UNBOUNDED))
    assert moved_book.allotment.usd is None, "a lifted ceiling still bounds the running share"


def test_an_offshoot_takes_the_rounds_its_parent_left_and_names_no_money_of_its_own() -> None:
    # A cap the fork's seed names is the operator's.
    left = ForkRemainder.of(rounds_closed=3, rounds=5)
    for overrides, expected in (
        (ConfigOverrides(), Budget(rounds=2)),
        (
            ConfigOverrides(budget=Budget(rounds=9, wall_clock_s=60.0)),
            Budget(rounds=9, wall_clock_s=60.0),
        ),
        (ConfigOverrides(budget=Budget(rounds=UNBOUNDED)), Budget(rounds=UNBOUNDED)),
    ):
        assert left.under(overrides).budget == expected, (
            f"{overrides}: an offshoot ran past the rounds its parent left, or over its operator's"
        )
    # A fork's money is its campaign's share, so no entry point's seed may name its own.
    for money in (Budget(usd=1.0), Budget(tokens=1_000)):
        with pytest.raises(ValidationError):
            ConfigOverrides(budget=money)
    for remainder, rounds_left in (
        (ForkRemainder.of(rounds_closed=7, rounds=5), 1),
        (ForkRemainder.of(rounds_closed=1, rounds=None), None),
    ):
        assert remainder.rounds == rounds_left, (
            "a parent run past its cap left its offshoot no round, or an uncapped one invented a cap"
        )


class _SharedCeiling(NamedTuple):
    shared: JobRegistry
    launch: Callable[[CycleHop, float | None], tuple[Any, HeldBudget]]
    share: Callable[[HeldBudget], float | None]
    bill: Callable[[CycleHop, float], None]


@pytest.fixture
def shared_ceiling(built_stores: Stores) -> _SharedCeiling:
    """The jobs dir every reader attaches to, with room for every fork, and launches on it."""
    shared = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 4)
    payer = account_of(built_stores)

    def bill(at: CycleHop, usd: float) -> None:
        _sent_on(
            built_stores, CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(at))), usd
        )

    def launch(fork: CycleHop, usd: float | None) -> tuple[Any, HeldBudget]:
        job = shared.request_slot(
            user_id=payer.user_id,
            principal_id=payer.user_id,
            workspace=built_stores.campaigns.workspace,
            holder=CampaignLaunch("ds1"),
            hop=fork,
        )
        # Its cycle held as its opener holds it (`admission.py::request_jobs`).
        built_stores.campaigns.file_holder(fork, job.job_id)
        try:
            with shared.admission_gate():
                held = admit_money(
                    Budget(usd=usd),
                    Budget(usd=usd),
                    stores=built_stores,
                    job_registry=shared,
                    job=job,
                    campaign=_at(built_stores, fork).campaign,
                    hop=fork,
                    step_rounds=None,
                    sends=_CELLS,
                )
        except QuotaExceededError as exc:
            shared.release(job.job_id, exc)
            raise
        return job, held

    def share(held: HeldBudget) -> float | None:
        job = shared.get(held.job_id)
        assert job is not None
        return _share_of(built_stores, job).usd

    return _SharedCeiling(shared, launch, share, bill)


# Each fork is admitted what the forks launched before it left of the one ceiling.
def test_forks_launched_side_by_side_hold_one_ceiling_between_them(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    _, launch, share, bill = shared_ceiling
    root, fork_a, fork_b, _ = _line(world, 3, ran_24)
    bill(root, 0.25)
    _, held_a = launch(fork_a, 0.5)
    # The $0.25 and what the world billed the root's own run.
    spent = built_stores.campaigns.spend(root, LEDGER_SPEND).spend.total_used_usd
    assert share(held_a) == pytest.approx(0.5 - spent), (
        "fork a was not admitted its ceiling less the spent"
    )
    bill(fork_a, 0.125)
    _, held_b = launch(fork_b, 1.0)
    assert share(held_b) == pytest.approx(0.5), (
        "$1.00 ceiling, $0.375 spent, fork a holding $0.125 more: fork b may reach $0.50 — no "
        "more, and its own spend counted once"
    )
    assert share(held_a) == pytest.approx(0.5 - spent), (
        "fork b's launch raised the campaign's ceiling and handed fork a fork b's money"
    )
    beside = _armed(built_stores, fork_b, held_b)
    eighth = SendBound(input_tokens=0, output_tokens=0, usd=0.125)
    assert beside.fits(eighth, paid_by="host") == 4, (
        "fork b's book spends what fork a still holds: two forks, two ceilings"
    )


def _forks_a_and_b_admitted(
    world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> tuple[CycleHop, CycleHop, Any, HeldBudget]:
    """Fork a admitted $0.50 beside the root's $0.25, fork b $1.00 beside both: (b, c, b's job, b's hold)."""
    _, launch, _, bill = shared_ceiling
    root, fork_a, fork_b, fork_c = _line(world, 3, ran_24)
    bill(root, 0.25)
    launch(fork_a, 0.5)
    bill(fork_a, 0.125)
    job_b, held_b = launch(fork_b, 1.0)
    return fork_b, fork_c, job_b, held_b


def test_a_third_fork_is_refused_while_its_siblings_hold_the_ceiling_whole(
    world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    _, fork_c, _, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)
    with pytest.raises(QuotaExceededError):
        shared_ceiling.launch(fork_c, 1.0)


# The window the operator forks in: the line ended, and its job has not exited yet.
def test_a_sibling_whose_line_ended_holds_none_of_the_ceiling_while_its_job_exits(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    fork_b, fork_c, job_b, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)
    release_run(built_stores, job_b.job_id)
    built_stores.campaigns.declare_stop(fork_b, RunPhaseRecord.stop(StopReason.ROUNDS_BUDGET))
    still = shared_ceiling.shared.get(job_b.job_id)
    assert still is not None and still.holds_spend, "fork b's job exited before the window opened"
    _, held_c = shared_ceiling.launch(fork_c, 1.0)
    assert shared_ceiling.share(held_c) == pytest.approx(0.5), (
        "$1.00 ceiling, $0.375 spent, fork a holding $0.125 more: fork b's recorded end left fork c "
        "$0.50, and its exiting job held it back"
    )


def test_an_admitted_fork_holds_its_share_against_a_sibling_admitted_before_its_run_opens(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    shared, launch, share, bill = shared_ceiling
    root, fork_a = _line(world, 1, ran_24)
    bill(root, 0.25)
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id)
    at = _at(built_stores, root)
    dataset = campaign_dataset(built_stores, at.campaign)
    fork = ForkAsk(at, asked, CycleStart())
    request = LaunchRequest(dataset, Budget(usd=0.5), fork, inline=Inline())
    forking = admit(request, stores=built_stores, job_registry=shared)
    (opening,) = forking.openings
    asyncio.run(admit_and_hold(request, opening))
    held = opening.granted
    _, sibling = launch(fork_a, 1.0)
    spent = built_stores.campaigns.spend(root, LEDGER_SPEND).spend.total_used_usd
    assert share(sibling) == pytest.approx(1.0 - spent - held.share.usd_amount), (
        "a sibling admitted after a fork's admission spends the fork's share: two cycles, two ceilings"
    )


def test_a_fork_arms_its_campaigns_ceiling_which_the_launch_that_moved_it_wrote_on_the_root(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    fork_b, _, _, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)
    dispatcher = CommandDispatcher(built_stores, shared_ceiling.shared)
    armed = _change_run_limits(dispatcher, fork_b, Budget(rounds=4))
    assert armed.usd == pytest.approx(1.0), (
        "a fork armed its own ledger's ceiling, not the campaign's"
    )


# An embedded run holds a share through the same admission, and never a machine slot.
def test_an_embedded_run_holds_a_share_at_admission_and_gives_it_back_at_its_exit(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    shared = shared_ceiling.shared
    _, fork_c, job_b, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)

    async def held_embedded(held: HeldBudget) -> tuple[None, CycleResult]:
        assert held.admitted.usd == pytest.approx(1.0)
        holder = built_stores.campaigns.holder(fork_c)
        run = None if holder is None else holder.run
        assert run is not None and _share_of(built_stores, run).usd == pytest.approx(0.5), (
            "an embedded run held no share, or another one"
        )
        assert fork_c not in {j.hop for j in shared.list_running()}, (
            "an embedded run took a machine slot to carry its share"
        )
        return None, cycle_result([], None, [])

    def admit_embedded(opening: Opening) -> HeldBudget:
        at = _at(built_stores, fork_c)
        declared, asked = declare_run_budget(
            _budgeted(Budget(usd=1.0)).optimization.budget,
            armed=built_stores.campaigns.armed_budget(at),
            requested=Budget(),
        )
        return admit_money(
            declared,
            asked,
            stores=built_stores,
            job_registry=opening.job_registry,
            job=opening.job,
            campaign=at.campaign,
            hop=at.hop,
            step_rounds=None,
            sends=_CELLS,
        )

    async def embedded() -> None:
        opening = await asyncio.to_thread(
            slotless_opening, built_stores, shared, EmbeddedRun("ds1"), fork_c
        )
        async with contextlib.AsyncExitStack() as closing:
            closing.push_async_exit(opening)
            held = await asyncio.to_thread(admit_embedded, opening)
            await held_embedded(held)

    with pytest.raises(QuotaExceededError):
        asyncio.run(embedded())
    shared.release(job_b.job_id)
    asyncio.run(embedded())
    assert built_stores.campaigns.holder(fork_c) is None, (
        "an embedded run kept its share past its exit"
    )


# The money-axis refusals read the pair's cycles while they live.
def test_a_raised_ceiling_is_reshared_over_every_live_cycle_never_handed_whole_to_one(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    shared, launch, share, _ = shared_ceiling
    # A runs at $1, B is admitted at $3 beside it ($2), and the raise to $3 leaves A its $1.
    usd = 0.125
    eighth = SendBound(input_tokens=0, output_tokens=0, usd=usd)
    *pair, pair_c, unminted = _line(world, 3, ran_24)
    job_a, held_a = launch(pair[0], 1.0)
    book_a = _armed(built_stores, pair[0], held_a)
    job_b6, held_b6 = launch(pair[1], 3.0)
    assert (share(held_a), share(held_b6)) == pytest.approx((1.0, 2.0)), (
        "two live cycles were admitted more than their campaign's ceiling between them"
    )
    _change_run_limits(CommandDispatcher(built_stores, shared), pair[0], Budget(usd=3.0))
    assert (book_a.allotment.usd, share(held_a), share(held_b6)) == pytest.approx(
        (1.0, 1.0, 2.0)
    ), "a raised ceiling handed one cycle what its sibling holds: the two may spend past it"
    # A's $1 less what its cycle already counts.
    count = book_a.count()
    room = 1.0 - count.counted.usd_amount - count.out.usd_amount
    assert book_a.fits(eighth, paid_by="host") == int(room // usd), (
        f"A's live book binds on another share than it holds: {count}"
    )
    # One campaign's money axis binds every live cycle or none, whichever arrived first.
    with pytest.raises(QuotaExceededError):
        launch(unminted, None)
    for job in (job_a, job_b6):
        shared.release(job.job_id)
    open_c, _ = launch(pair_c, None)
    with pytest.raises(QuotaExceededError):
        launch(unminted, 1.0)
    shared.release(open_c.job_id)


def _raise_ceiling(stores: Stores, registry: JobRegistry, at: CycleHop, usd: float) -> None:
    change_budget(
        Budget(usd=usd), stores=stores, job_registry=registry, at=_at(stores, at), sends=()
    )


def _campaign_jobs(stores: Stores, registry: JobRegistry, campaign_id: str) -> list[Any]:
    return [
        job
        for job in registry.list_holding_spend()
        if job.landed_on(stores.campaigns.workspace, campaign_id) is not None
    ]


def test_a_launch_landing_mid_reshare_waits_it_out(
    monkeypatch: pytest.MonkeyPatch,
    built_stores: Stores,
    world: World,
    ran_24: Shared,
    shared_ceiling: _SharedCeiling,
) -> None:
    shared, launch, _, _ = shared_ceiling
    # A holds $1 of $1 while a raise to $3 re-shares; B, launching at $3 meanwhile, is admitted
    # on the shares as moved, never on a torn split.
    race = _line(world, 1, ran_24)
    camp = race[0].campaign_id
    launch(race[0], 1.0)
    resharing, b_at_gate, go = threading.Event(), threading.Event(), threading.Event()
    metered_spend, gate = built_stores.campaigns.metered_spend, shared.admission_gate
    landed: list[object] = []

    def paused_metered(campaign_id: str, meter: Any) -> Budget:
        if threading.current_thread() is raiser and not resharing.is_set():
            resharing.set()
            go.wait(timeout=60)
        return metered_spend(campaign_id, meter)

    def watched_gate() -> Any:
        if threading.current_thread() is launcher:
            b_at_gate.set()
        return gate()

    def launch_b() -> None:
        try:
            landed.append(launch(race[1], 3.0))
        except QuotaExceededError as exc:
            landed.append(exc)

    raiser = threading.Thread(target=_raise_ceiling, args=(built_stores, shared, race[0], 3.0))
    launcher = threading.Thread(target=launch_b)
    with monkeypatch.context() as patched:
        patched.setattr(built_stores.campaigns, "metered_spend", paused_metered)
        patched.setattr(shared, "admission_gate", watched_gate)
        raiser.start()
        assert resharing.wait(timeout=60), "the raise never reached its re-share"
        launcher.start()
        assert b_at_gate.wait(timeout=60), "the launch never reached the admission gate"
        go.set()
        raiser.join(timeout=60)
        launcher.join(timeout=60)
    racing = [
        _share_of(built_stores, job).usd or 0.0
        for job in _campaign_jobs(built_stores, shared, camp)
    ]
    assert landed and sum(racing) <= 3.0 + 1e-9, (
        f"shares {racing} of a $3 ceiling: a launch admitted mid-reshare overcommitted it"
    )
    for job in _campaign_jobs(built_stores, shared, camp):
        shared.release(job.job_id)


def test_a_ceiling_its_campaign_has_spent_admits_nothing(
    world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    _, launch, _, bill = shared_ceiling
    race = _line(world, 1, ran_24)
    bill(race[0], 3.0)
    with pytest.raises(QuotaExceededError):
        launch(race[1], 3.0)


def test_a_job_retargeted_mid_stamp_is_never_overwritten_by_the_runs_stale_copy(
    monkeypatch: pytest.MonkeyPatch,
    built_stores: Stores,
    shared_ceiling: _SharedCeiling,
) -> None:
    # A job file has one writer at a time (bl5.B2).
    shared, _, _, _ = shared_ceiling
    race = [CycleHop(campaign_id="camp-8", cycle_id=f"cycle_race000{n}") for n in (1, 2)]
    stamped = shared.create(
        user_id="u-stamp",
        principal_id="u-stamp",
        workspace=built_stores.campaigns.workspace,
        hop=race[1],
        holder=CampaignLaunch("ds1"),
    )
    shared.move(stamped.job_id, LaunchMove.ADMIT)
    api = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 4)
    read_job = shared.get
    retarget = threading.Thread(
        target=api.move, args=(stamped.job_id, LaunchMove.LAND), kwargs={"hop": race[0]}
    )

    def read_then_moved(job_id: str) -> Any:
        job = read_job(job_id)
        # Another process's stamp, asked mid-stamp: it waits on the gate, never refused.
        retarget.start()
        return job

    with monkeypatch.context() as patched:
        patched.setattr(shared, "get", read_then_moved)
        shared.move(stamped.job_id, LaunchMove.START)
    retarget.join()
    after = shared.get(stamped.job_id)
    assert after is not None and after.hop == race[0], (
        "a job retargeted mid-stamp was overwritten by the run's stale job file"
    )
    assert after.started_at is not None
    shared.release(stamped.job_id)


def test_a_busy_admission_gate_refuses_a_launch_and_never_a_running_jobs_stamp(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    # A paid cell 11 minutes in died on a gate four launches had made busy (gate-hold).
    jobs = tmp_path / "jobs"
    payer = account_of(built_stores)
    running = JobRegistry(jobs, capacity=lambda _live: 4).create(
        user_id=payer.user_id,
        principal_id=payer.user_id,
        workspace=built_stores.campaigns.workspace,
        hop=None,
        holder=EmbeddedRun("ds1"),
    )
    JobRegistry(jobs, capacity=lambda _live: 4).move(running.job_id, LaunchMove.ADMIT)
    waiting = threading.Event()
    raised: list[BaseException] = []

    def asked_then_taken(path: Path, *, wait_s: float) -> Any:
        # The holder lets go only once the stamp has asked the held gate: refused, or waiting.
        lock = take_lock(path, wait_s=0.0)
        waiting.set()
        return take_lock(path, wait_s=wait_s) if lock is None and wait_s > 0.0 else lock

    def started() -> None:
        try:
            JobRegistry(jobs, capacity=lambda _live: 4).move(running.job_id, LaunchMove.START)
        except BaseException as exc:  # noqa: BLE001
            raised.append(exc)

    monkeypatch.setattr(interlock, "LOCK_TIMEOUT", 0.0)
    with JobRegistry(jobs, capacity=lambda _live: 4).admission_gate():
        with pytest.raises(ServiceUnavailableError) as refused:
            request_jobs(
                stores=built_stores,
                job_registry=JobRegistry(jobs, capacity=lambda _live: 4),
                holder=CampaignLaunch("ds1"),
            )
        assert refused.value.code == "admission_gate_stuck"
        monkeypatch.setattr(interlock, "take_lock", asked_then_taken)
        stamp = threading.Thread(target=started)
        stamp.start()
        waiting.wait()
    stamp.join()
    after = JobRegistry(jobs, capacity=lambda _live: 4).get(running.job_id)
    assert not raised and after is not None and after.started_at is not None, (
        f"a running job's stamp was refused by a busy gate: {raised}"
    )


def test_sharing_divides_the_campaigns_ceiling_never_what_the_account_admits(
    tmp_path: Path, offline: Router, shared_ceiling: _SharedCeiling
) -> None:
    # A $10 campaign that has spent $3 shares the $7 left; its account binds through the reserve.
    shared, _, _, _ = shared_ceiling
    delegate = workspace(
        IdentityContext(
            user_id=UserId("sub-d"),
            tenant_id=TenantId("sub-d"),
            capabilities=frozenset({"campaign.create", "campaign.run"}),
        ),
    )
    spender, claimed = _line(World(delegate, offline, tmp_path / "delegate"), 1)
    delegate.grant.set(Budget(usd=50.0, tokens=50_000), afresh=False, opened_at=_OPENED)
    _sent_on(delegate, CycleEventLog.open(CycleDir(delegate.campaigns.cycle_dir(spender))), 3.0)
    claim = shared.request_slot(
        user_id="sub-d",
        principal_id="sub-d",
        workspace=delegate.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=claimed,
    )
    admit_money(
        Budget(usd=10.0),
        Budget(usd=10.0),
        stores=delegate,
        job_registry=shared,
        job=claim,
        campaign=_at(delegate, claimed).campaign,
        hop=claimed,
        step_rounds=None,
        sends=_CELLS,
    )
    claim_held = shared.get(claim.job_id)
    assert claim_held is not None and _share_of(delegate, claim_held).usd == pytest.approx(7.0), (
        "a share was cut from its account's claim, not the campaign's $7 left"
    )
    shared.release(claim.job_id)


def _archived_cell(stores: Stores, bank: Any) -> Any:
    """X's cells archived at $0.001 and $0.003 beside Y's at $1.00: the price of X's pipeline."""
    for model, usd, seconds, rows in (
        ("X", 0.001, 1.0, slice(0, 3)),
        ("X", 0.003, 3.0, slice(3, 6)),
        ("Y", 1.0, 99.0, slice(0, 3)),
    ):
        steps = {"step_tokens": {"llm_only": {"input": 1, "output": 1, "cost_usd": usd}}}
        filed(
            stores.archive,
            [
                archive_row(s.query, pipeline_data={**steps, "step_timings": {"llm_only": seconds}})
                for s in bank.bank.samples[rows]
            ],
            filed_under([("llm_only", NodeCall(model=model))], bank.bank.dataset_hash),
        )
    on = [("llm_only", {"model": "X"})]
    return measured_cell_price(
        bank.store, bank.bank.dataset_hash, PipelineParams().with_nodes(dict(on))
    )


def _billed_optimizer(stores: Stores, hop: CycleHop) -> Any:
    """The origin's init at $0.50, two rounds at $0.02 and $0.04, one that called it for free."""
    for usd, at in ((0.5, None), (0.02, 1), (0.04, 2), (0.0, 3)):
        _sent_on(
            stores, CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop))), usd, round=at
        )
    return optimizer_round_price(
        stores, stores.campaigns.campaign(hop.campaign_id).treatment.digest
    )


def _planned_arms(stores: Stores) -> tuple[HeadToHeadPlan, list[Any], list[Any]]:
    """The plan's heads, each arm's laid config, and the budget point each was minted on."""
    write_yaml(
        stores.tenant_datasets.dataset_dir("ds1") / DEFINITION_FILE,
        {
            "pipeline": {"connector": "termnorm"},
            "campaign": {"sp_budget_origin": 20, "optimization": {"degradation_threshold": 0.4}},
        },
    )
    plan = HeadToHeadPlan.model_validate(
        {
            "head_to_head_id": "plan",
            "dataset_name": "ds1",
            "arms": {"potter": {"optimizer": "potter"}, "capo": {"optimizer": "capo"}},
            "replicates": 2,
            "budgets": {"under": {"usd": 0.05}, "over": {"usd": 1.2, "rounds": 2}},
        }
    )
    on_disk = ConfigLayers.of(offered_dataset(stores, "ds1"), None)
    configs = [
        laid_config(
            stores,
            on_disk.over(head.head_to_head.declared_optimization(arm)),
            connector=connectors.CONNECTORS.get("termnorm"),
            schema=None,
        )[0]
        for head in plan.heads()
        for arm in head.head_to_head.arms
    ]
    return plan, configs, [point for point in plan.budgets.values() for _ in range(4)]


def test_a_cell_is_priced_at_its_archived_rows_of_its_own_model(
    built_stores: Stores, offline: Router
) -> None:
    cell = _archived_cell(built_stores, _minted(built_stores, offline))
    assert cell is not None and (cell.usd, cell.seconds, cell.cells) == pytest.approx(
        (0.002, 2.0, 6)
    ), "a cell was priced off another model's rows, or off fewer than the archive holds"


def test_an_optimizers_round_is_priced_at_the_rounds_that_billed_it(
    built_stores: Stores, offline: Router
) -> None:
    held = _billed_optimizer(built_stores, _minted(built_stores, offline).hop)
    assert held is not None and (held.usd, held.rounds) == pytest.approx((0.03, 2)), (
        "a round's optimizer price counted the origin's init, or a round that called it for free"
    )


def test_a_planned_head_to_heads_arms_are_minted_on_their_budget_points(
    built_stores: Stores,
) -> None:
    _, configs, points = _planned_arms(built_stores)
    assert all(
        c.optimization.budget.only(point.named) == point
        for c, point in zip(configs, points, strict=True)
    ), "an arm was minted on another budget than its point's"


# 4. What a send is held at


def test_a_hold_and_a_refund_are_fsynced_and_a_settle_is_flushed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A hold lost to a crash bills less than was spent; a settle lost leaves its hold out.
    book, bound = ChargeBook(tmp_path), Budget(usd=0.2, tokens=0)
    spent = BankedSpend(used_usd=0.1, rate_priced_usd=0.0, used_tokens=5, unpriced_tokens=0)
    price = CallPrice(kind="backend", model=None, provider=None, read="reported", usd=0.1)
    fsyncs, real_fsync = list[int](), os.fsync

    def spied(fd: int, *args: Any, **kwargs: Any) -> None:
        fsyncs.append(fd)
        real_fsync(fd, *args, **kwargs)

    acts: list[tuple[str, Callable[[], object], int]] = [
        ("hold", lambda: book.file(Hold.account("h1", bound, parent=None)), 1),
        ("settle", lambda: book.settle("h1", "host", [(price, 5)]), 0),
        ("release", lambda: book.release("h1"), 0),
        ("refund", lambda: book.refund(tmp_path / "unit", spent), 1),
    ]
    for verb, act, synced in acts:
        fsyncs.clear()
        with monkeypatch.context() as spy:
            spy.setattr(os, "fsync", spied)
            act()
        assert len(fsyncs) == synced, f"{verb} fsynced {fsyncs}"


@pytest.mark.usefixtures("account_bound")
def test_a_settle_lands_its_bills_and_its_close_in_one_locked_write(
    built_stores: Stores, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Two writes would let a crash or another writer land between one part's bill and the next.
    locked, real_lock = list[Path](), io.write_lock

    def spied_lock(path: Path) -> contextlib.AbstractContextManager[None]:
        locked.append(path)
        return real_lock(path)

    with (
        scoped(ledger=CycleEventLog(tmp_path / "ledger.jsonl")),
        scoped(book=spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
        monkeypatch.context() as spy,
    ):
        before = len(read_lines(built_stores.charges.path))
        spy.setattr(io, "write_lock", spied_lock)
        parts.settle(
            Billed(TokenAccount(input=10, output=5), 0.02),
            Billed(TokenAccount(input=10, output=5), 0.03),
        )
    landed = [json.loads(row)["record_type"] for row in read_lines(built_stores.charges.path)]
    assert landed[before:] == ["bill", "bill"], "a settle left a bill off"
    assert locked.count(built_stores.charges.path) == 1, "a settle took the book's lock twice"


def test_a_duplicate_key_refuses_inside_the_write_under_two_writers(tmp_path: Path) -> None:
    # A key matched before the lock lets two writers both file it, and both act.
    jobs = tmp_path / "jobs"
    first, second = (CommandLog(WorkspaceDir(tmp_path), jobs) for _ in range(2))
    inside, go, answers = threading.Event(), threading.Event(), list[str]()
    real_book = first.book

    def stalled() -> CommandBook:
        inside.set()
        go.wait()
        return real_book()

    filer = this_producer(jobs)
    asked = {
        command_id: CommandRecord(
            command_id=command_id,
            kind=CommandKind.CANCEL_QUEUED,
            payload=CancelQueuedRunPayload(job_id="j1"),
            idempotency_key="k1",
            act_digest="d1",
            issued_by=SYSTEM_PRINCIPAL,
            subject="campaign:c1",
            filer=filer,
        )
        for command_id in ("c1", "c2")
    }

    def filing(log: CommandLog, command_id: str) -> None:
        try:
            log.file(asked[command_id])
            answers.append("filed")
        except ConflictError as refused:
            answers.append(refused.code)
        finally:
            inside.set()

    first.book = stalled  # type: ignore[method-assign]
    threads = [threading.Thread(target=filing, args=(first, "c1"))]
    threads[0].start()
    inside.wait()
    threads.append(threading.Thread(target=filing, args=(second, "c2")))
    threads[1].start()
    go.set()
    for thread in threads:
        thread.join()
    assert sorted(answers) == ["filed", "idempotency_key_acting"], f"two writers answered {answers}"


@pytest.mark.usefixtures("run_bound")
def test_a_remote_cell_open_at_the_runs_wall_clock_is_cut_on_it(world: World) -> None:
    clock = spend_book(None, usd_reserve=None, wall_clock_s=30.0)

    async def cut_cell() -> tuple[MeasuredCell, float]:
        loop = asyncio.get_running_loop()
        async with world.opened() as session:
            world.net.backend.faults = {"/matches": [Hang()]}
            began = loop.time()
            with scoped(book=clock):
                row = await measure_sample(
                    session.bank.samples[0], session, session.pipeline_params
                )
        return row, loop.time() - began

    row, waited = jumping_clock(cut_cell())
    assert row.error_category == ErrorCategory.HALTED, (
        "a cell open at the wall clock's edge ended as anything but a HALTED cut"
    )
    assert waited == pytest.approx(30.0, abs=1.0), (
        f"the cell ran {waited:.0f}s: its envelope, not the run's clock, bounded it"
    )
    clock.opened -= 31.0
    assert _stopped_on(clock) is StopReason.WALL_CLOCK, (
        "a run past its wall clock was not stopped on it"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_cell_row_carries_the_category_its_sends_close_decided(world: World) -> None:
    async def downed_cell() -> MeasuredCell:
        async with world.opened() as session:
            down = httpx.Response(503, json={"detail": "down"})
            world.net.backend.faults = {"/matches": [down] * 12}
            with scoped(book=spend_book(None, usd_reserve=None)):
                return await measure_sample(
                    session.bank.samples[0], session, session.pipeline_params
                )

    row = jumping_clock(downed_cell())
    assert row.error_category == ErrorCategory.SERVER, (
        f"a 5xx past its resends reached the row as {row.error_category}, not the close's SERVER"
    )


def test_a_credit_refusal_is_the_providers_on_any_4xx() -> None:
    # Anthropic refuses for credit with a 400, OpenRouter with a 402 or 403, OpenAI with a 429: never
    # the prompt's, and never a throttle a backoff ends.
    request = httpx.Request("POST", "https://provider.invalid/v1/chat/completions")
    for status, said in (
        (400, "Your credit balance is too low"),
        (402, "This request requires more credits"),
        (403, "Key limit exceeded"),
        (429, '{"error": {"code": "insufficient_quota"}}'),
    ):
        reply = httpx.Response(status, text=said, request=request)
        refused = httpx.HTTPStatusError(str(status), request=request, response=reply)
        assert failed_send(refused).failure is ErrorCategory.PROVIDER_CREDIT, (
            f"a {status} credit refusal was charged to the prompt"
        )
    # Gemini's per-minute limit says "quota" too, and a backoff ends it: a throttle, never a stop.
    limited = httpx.Response(
        429,
        text="You exceeded your current quota. Retry in 20s. RESOURCE_EXHAUSTED",
        request=request,
    )
    throttled = httpx.HTTPStatusError("429", request=request, response=limited)
    assert failed_send(throttled).failure is ErrorCategory.PROVIDER_THROTTLED, (
        "a rate limit worded as quota stopped the run as a credit refusal"
    )


@pytest.mark.usefixtures("run_bound")
def test_every_level_holds_a_sends_whole_bound_whatever_such_sends_billed_before() -> None:
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.125)
    for reserve in (0.5, None, 1.0):
        own = spend_book(0.5, usd_reserve=reserve)
        assert own.fits(worst, paid_by="host") == 4, f"reserve {reserve}: the bound holds"
        held = [
            own.hold(worst, _CELL, what="cell", paid_by="host", ledger="cells.jsonl")
            for _ in range(4)
        ]
        with pytest.raises(SendRefusedError):
            own.hold(worst, _CELL, what="cell", paid_by="host", ledger="cells.jsonl")
        for hold in held:
            booked(own.charges, _bill(hold, worst.usd or 0.0))
        assert own.exhausted() is ErrorCategory.SPEND_CEILING, f"reserve {reserve}: billed, no stop"


# Each call's hold is read after the bills before it: the mean moves with every one.
@pytest.mark.usefixtures("run_bound")
def test_with_overshoot_on_a_call_holds_its_nodes_mean_bill_in_the_run_after_the_first(
    tmp_path: Path, built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    book = _armed(built_stores, hop, _held(built_stores, jobs, Budget(usd=1.0)))
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.10)

    def held(node: str, billed: float, on: SpendBook = book) -> Budget:
        """What a call of *node* is held at, which then bills *billed* on 100 tokens."""
        with _billing_on(CycleEventLog(tmp_path / "calls.jsonl"), on):
            call = Admission(
                on, CallLabel(node, "optimizer"), worst, model=None, provider=None, paid_by="host"
            )
            bound = list(money_on(built_stores.charges.path).holds.values())[-1].bound
            call.settle(Billed(TokenAccount(input=60, output=40), billed))
        return bound

    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    assert held("judge", 0.02) == worst.budget, "a node's first call held less than its worst case"
    assert held("judge", 0.04) == Budget(usd=0.02, tokens=100), (
        "a node's second call held another figure than its first call's bill"
    )
    assert held("judge", 0.05).usd == pytest.approx(0.03), "the hold is not the node's mean bill"
    assert held("other", 0.01) == worst.budget, "another node's bills sized a node's first call"
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=False)
    assert held("judge", 0.01) == worst.budget, "overshoot off still held a call below its worst"
    # An inner run arms no cycle of its own: its root's switch sizes its calls (decision 23).
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    book.ledger = CycleEventLog(tmp_path / "calls.jsonl")
    inner = spend_book(5.0, spawner=book)
    held("judge", 0.02, inner)
    assert held("judge", 0.04, inner) == Budget(usd=0.02, tokens=100), (
        "an inner run held a call at its worst case under its root's overshoot switch"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_bill_past_its_overshoot_hold_draws_on_the_run_and_the_dashboard_serves_it(
    built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    ledger = CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(hop)))
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    book = _armed(built_stores, hop, _held(built_stores, jobs, Budget(usd=1.0)))
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.10)
    with _billing_on(ledger, book):
        for billed in (0.02, 0.05):
            Admission(
                book,
                CallLabel("judge", "optimizer"),
                worst,
                model=None,
                provider=None,
                paid_by="host",
            ).settle(Billed(TokenAccount(input=60, output=40), billed))
    money = money_on(built_stores.charges.path)
    assert money.drawn[book.hold_id].total.sent_usd == pytest.approx(0.07), (
        "a bill past its hold drew less than its whole bill on the run's hold"
    )
    assert _room(book).usd == pytest.approx(0.93), "the share counted only what was held"
    dash = served_dashboard(built_stores, hop)
    assert isinstance(dash, ServedDashboard) and dash.overshot is not None
    assert dash.overshot.calls == 1 and dash.overshot.usd == pytest.approx(0.03), (
        "the dashboard served another overshoot than the one call billed past its mean"
    )
    assert dash.run_limits.overshoot, "the dashboard served the switch off"


def test_an_overshoot_switched_on_before_the_launch_wires_its_cycle_is_served_on(
    built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    built_stores.campaigns.append(hop, run_wiring())
    limits = built_stores.campaigns.run_limits(_at(built_stores, hop))
    assert limits is not None and limits.overshoot, (
        "a standing switch landing before the wiring was dropped from the served limits"
    )


def test_a_launch_standing_its_held_budget_keeps_the_pause_its_allowance_declared(
    built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    # A launch stepping four rounds from round 1 declares its pause at 4.
    declare_round_allowance(built_stores, hop, resumed_from_round=1, step_rounds=4)
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    held = _held(built_stores, jobs, Budget(usd=1.0), standing=Budget(rounds=2))
    stand_held_budget(built_stores, hop, held)
    standing = built_stores.campaigns.read_standing_budget(hop)
    assert standing.budget.rounds == 2 and standing.pause_at_round == 4, (
        "standing the held budget dropped the pause the launch's allowance declared"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_sends_room_is_the_ceiling_less_bills_unpriced_sends_and_the_set_aside() -> None:
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.125)
    owed = spend_book(0.5)
    _drawn(owed, 0.125, priced=False)
    assert owed.fits(worst, paid_by="host") == 3, "a send no bill priced left its room open"
    owed.set_aside(0.25, 0, paid_by="host")
    assert owed.fits(worst, paid_by="host") == 1, (
        "the search could spend what the bench was set aside"
    )
    assert owed.exhausted() is None, "a set-aside read as spent"
    _drawn(owed, 0.125, priced=True)
    assert owed.fits(worst, paid_by="host") == 0 and owed.exhausted() is not None, (
        "a send's room is the ceiling less EVERYTHING owed: bills, unpriced sends, the set-aside"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_free_send_fits_at_exactly_nothing_left_and_never_once_overdrawn() -> None:
    free = SendBound(input_tokens=0, output_tokens=0, usd=0.0)
    book = spend_book(0.25)
    _drawn(book, 0.25, priced=True)
    assert book.fits(free, paid_by="host") > 0, "a send costing nothing was refused at nothing left"
    _drawn(book, 0.125, priced=True)
    assert (_room(book).usd, book.coupon_left().usd) == pytest.approx((-0.125, -0.125)), (
        "the remainder lost the overdraft a bill past its bound drew"
    )
    assert book.fits(free, paid_by="host") == 0, "an overdrawn book admitted a free send"


_ASK_INSIDE_AN_OUTAGE = """
import sys
from promptpotter.infrastructure.llm import pricing
world.upstream_dead = True
try:
    pricing.route_ceiling(sys.argv[1], "openrouter")
except pricing.PriceListUnreachableError:
    sys.exit(f"{world.rate_fetches} fetches" if world.rate_fetches else 0)
sys.exit("no outage")
"""


@pytest.mark.usefixtures("run_bound")
def test_a_price_list_that_could_not_be_fetched_is_an_outage_never_an_unpriced_call(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fetches: list[str] = []

    def down(url: str, **_kw: Any) -> Any:
        fetches.append(url)
        raise urllib.error.URLError("no route to host")

    async def held_twice() -> BaseException:
        with scoped(book=spend_book(1.0, usd_reserve=None)):
            for _ in range(2):
                with pytest.raises(pricing.PriceListUnreachableError) as outage:
                    await base.hold_ceiling("vendor/model-x", "openrouter")
        with scoped(book=spend_book()):
            assert await base.hold_ceiling("vendor/model-x", "openrouter") is None, (
                "an unbounded book refused a send over a list it never needs"
            )
        return outage.value

    with monkeypatch.context() as patched:
        patched.setattr(urllib.request, "urlopen", down)
        outage = asyncio.run(held_twice())
    assert len(fetches) == 1, f"{len(fetches)} fetches — one per send, each a full timeout"
    assert run_end(outage).reason is StopReason.PRICE_LIST_UNREACHABLE, "an outage read as no rate"
    held_back = subprocess.run(
        offline_world.child(_ASK_INSIDE_AN_OUTAGE, "vendor/model-x"),
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        check=False,
    )
    assert held_back.returncode == 0, f"a second process re-fetched inside the outage: {held_back}"


def _replay(usd: float) -> TokenUsageRecord:
    return replayed_call(usd, kind="backend", node="n", input_tokens=10, output_tokens=5)


@pytest.mark.usefixtures("run_bound")
def test_a_controlled_arms_ceiling_is_its_searchs_incurred_cost_a_replay_spends_no_bill(
    tmp_path: Path,
) -> None:
    metered: dict[CeilingMeter, CycleEventLog] = {}
    for meter in get_args(CeilingMeter):
        metered[meter] = CycleEventLog(tmp_path / meter / "ledger.jsonl")
        metered[meter].append(_replay(0.06))
        metered[meter].append(_replay(0.05))
    arm = spend_book(0.10, meters="search_incurred", metered_on=metered["search_incurred"].path)
    ordinary = spend_book(0.10, metered_on=metered["bill"].path)
    assert ordinary.exhausted() is None, "a replay billed nothing, so it spends no bill"
    assert arm.exhausted() == ErrorCategory.SPEND_CEILING, (
        "arms replay each other's cells: a ceiling on the BILL hands the second arm a bigger search"
    )


# The replays that spend the share read on from the bench pass's bill.
@pytest.mark.usefixtures("run_bound")
def test_a_bench_pass_eats_none_of_an_arms_search_budget_and_replays_spend_it(
    tmp_path: Path,
) -> None:
    searched = CycleEventLog(tmp_path / "fresh.jsonl")
    fresh = spend_book(0.10, meters="search_incurred", metered_on=searched.path)
    searched.append(_replay(0.09))
    pass_bound = SendBound(input_tokens=100, output_tokens=100, usd=5.0)
    # On the account's own key: one on the box's would meet the reserve (B2).
    benched = fresh.hold(pass_bound, _BENCH, what="bench pass", paid_by="user", ledger="b")
    booked(fresh.charges, Release(hold_id=benched))
    searched.append(
        sent_call(
            fresh.charges,
            searched.path,
            5.0,
            kind="bench",
            key_source="user",
            node="b",
            output_tokens=1,
        )
    )
    assert fresh.exhausted() is None, "the bench pass ate into the arm's search budget"
    # The pass's cells are backend cells filed as bench: admitted in the bucket they bill to.
    with (
        scoped(book=fresh),
        scoped(filed_as="bench"),
        reserved(CallLabel("cell", "backend"), pass_bound, paid_by="user"),
    ):
        pass
    # A replay draws no coupon: the search's share refuses once replays spend it.
    searched.append(_replay(0.02))
    small = SendBound(input_tokens=1, output_tokens=1, usd=0.02)
    with pytest.raises(SendRefusedError):
        fresh.hold(small, _OPTIMIZER, what="o", paid_by="host", ledger="o")


@pytest.mark.usefixtures("run_bound")
def test_the_stop_reads_settled_spend_never_what_a_call_out_holds() -> None:
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.125)
    book = spend_book(0.10, usd_reserve=1.0)
    for billed, stops in ((0.06, None), (0.03, None), (0.02, StopReason.SPEND_BUDGET)):
        assert _stopped_on(book) is None, "a run halted with its settled spend inside its cap"
        out = book.hold(worst, _CELL, what="cell", paid_by="host", ledger="cells.jsonl")
        assert _stopped_on(book) is None, "a run halted on a hold above the bill it settled at"
        with pytest.raises(SendRefusedError):
            book.hold(worst, _CELL, what="beside it", paid_by="host", ledger="cells.jsonl")
        booked(book.charges, _bill(out, billed))
        assert _stopped_on(book) is stops, f"${billed} billed"


# The cap's last cell, more than Max speed sends before the first lands; each is held at $0.0193.
_CUT_AT_CELL, _CUT_CELL_USD = 20, 0.001


async def _cut_walk(world: World) -> tuple[StopReason, list[str]]:
    """One walk at a time at Max speed, the cap lowered under what the calls out hold as the first
    lands: how it ended, and each cell sent."""
    hop, backend = await world.minted(), world.net.backend
    backend.cell_usd = _CUT_CELL_USD
    usd = (_CUT_AT_CELL - 0.5) * _CUT_CELL_USD
    caps = [ChangeRunLimitsPayload(**hop.model_dump(), budget=Budget(usd=usd))]

    async def lower() -> None:
        while caps:
            await _acted_at_terminal(world.stores, caps.pop())

    await _acted_at_terminal(world.stores, _max_speed(hop))
    backend.before_answer = lower
    ran = await world.resume(hop)
    return ran.result.end.reason, sorted(query for _, query, _ in backend.sent)


# Two runs, differing in nothing but the order their calls land in.
def test_a_capped_walk_ends_at_the_same_cell_whatever_order_its_calls_land_in(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    ends = []
    orders: tuple[Callable[[int], int], ...] = (lambda n: 40 * n, lambda n: 40 * (16 - n % 16))
    for order in orders:
        with monkeypatch.context() as patched:
            _answered_late(patched, order)
            ends.append(shared_run(tmp_path_factory, _cut_walk).made)
    reason, sent = ends[0]
    assert reason is StopReason.SPEND_BUDGET and len(sent) == _CUT_AT_CELL, (
        f"{reason}: {len(sent)} cells sent, with room on settled spend for {_CUT_AT_CELL}"
    )
    assert ends[1] == ends[0], f"another latency cut the walk at {len(ends[1][1])} cells"


_BURST_CEILING_USD = 0.05


def _burst(tmp_path: Path, offline: Router) -> tuple[CycleEventLog, SpendBook, list[Any]]:
    """Forty sends over a flaky wire under a $0.05 ceiling, every fifth cancelled mid-flight."""
    wire = _priced_wire(offline)
    wire.flaky = True
    rng = wire.rng
    burst_ledger = CycleEventLog(tmp_path / "burst.jsonl")
    book = spend_book(_BURST_CEILING_USD)

    async def burst() -> list[Any]:
        async def one(i: int) -> Any:
            return await _owned_chat(f"n{i}", "x" * rng.randint(10, 400), max_tokens=1500)

        tasks = [asyncio.ensure_future(one(i)) for i in range(40)]
        await asyncio.sleep(0.005)
        for task in tasks[::5]:
            task.cancel()
        return await asyncio.gather(*tasks, return_exceptions=True)

    with _billing_on(burst_ledger, book):
        outcomes = jumping_clock(burst())
    wire.flaky = False
    return burst_ledger, book, outcomes


@pytest.mark.usefixtures("run_bound")
def test_no_burst_of_sends_records_spend_past_its_ceiling(tmp_path: Path, offline: Router) -> None:
    burst_ledger, book, outcomes = _burst(tmp_path, offline)
    ceiling_usd = _BURST_CEILING_USD
    records = _token_bills(burst_ledger)
    assert all(r.price.cost_usd is None for r in records), (
        "a reply that reported no cost read as one"
    )
    recorded = sum(r.price.rate_priced_usd or 0.0 for r in records)
    assert recorded <= ceiling_usd + 1e-12, (
        f"recorded ${recorded:.6f} past a ${ceiling_usd} ceiling"
    )
    assert recorded == pytest.approx(book.spent.sent_usd), (
        "no reply reported a cost: each record is priced at our rate, and the ceiling binds on that"
    )
    assert any(isinstance(o, SendRefusedError) for o in outcomes), "the ceiling never bound"
    # A send the cancel cut mid-flight closes at unknown, held at its bound; a timeout at nothing.
    unread = [r for r in records if r.price.read == "unread"]
    assert unread and book.spent.unreported_usd > 0.0, "a send cut mid-flight closed at nothing"
    assert len(unread) <= sum(isinstance(o, asyncio.CancelledError) for o in outcomes)
    assert len(records) - len(unread) == sum(not isinstance(o, BaseException) for o in outcomes), (
        "a reply left no bill, or a failed send left one"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_killed_hold_is_out_while_its_job_holds_and_costs_nothing_after(
    tmp_path: Path, offline: Router
) -> None:
    burst_ledger, _, _ = _burst(tmp_path, offline)
    recorded = sum(r.price.rate_priced_usd or 0.0 for r in _token_bills(burst_ledger))
    charges = (stores := account_stores("the test")).charges
    # The burst's own sends cut mid-flight, held at their bound whatever befalls the killed one.
    cut_unread = spent_under(charges, burst_ledger.path).host.unreported_usd
    reaped = _live_job(stores)
    # A hard exit runs no `finally`: the hold written ahead of the call is held while its job
    # holds, and ends with no bill once the job's hold closes.
    killed = Hold(
        hold_id="killed",
        on="account",
        parent=reaped,
        key_source="host",
        bound=Budget(usd=_HOLD_USD, tokens=2_100),
        resource="optimizer",
        node="o",
        ledger=charges.held_on(burst_ledger.path),
    )
    own = {"hold_id": reaped, "parent": None, "resource": None, "node": None, "ledger": None}
    booked(charges, killed.model_copy(update=own), killed)
    job = SpendBook(charges=charges, hold_id=reaped, metered_on=None, meters="bill")
    assert job.count().out.usd_amount == pytest.approx(_HOLD_USD), (
        "a send out under a live job was not held"
    )
    booked(charges, Release(hold_id=reaped))
    account = spent_under(charges, burst_ledger.path).host
    assert account.used_usd == 0.0, "a price off our rate table was read as spent"
    assert account.rate_priced_usd == pytest.approx(recorded), "the rate-priced sum moved"
    assert account.unreported_usd == pytest.approx(cut_unread), (
        "the killed send still cost something"
    )
    assert job.count().out.usd_amount == 0.0, "a killed send whose job closed was still held"


@pytest.mark.usefixtures("run_bound")
def test_a_bill_naming_no_price_closes_its_hold_in_tokens_and_keeps_its_money_held(
    tmp_path: Path,
) -> None:
    charges = _charges()
    bare = CycleEventLog(tmp_path / "bare" / "ledger.jsonl")
    on_bare = charges.held_on(bare.path)
    booked(
        charges,
        Hold(
            hold_id="bare",
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=_HOLD_USD, tokens=2_100),
            resource="optimizer",
            node="o",
            ledger=on_bare,
        ),
    )
    booked(charges, bill_of("bare", tokens=49))
    assert spent_under(charges, bare.path).host.unreported_usd == pytest.approx(_HOLD_USD), (
        "a priceless bill freed its hold"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_settled_call_leaves_the_money_fold_at_the_next_line(tmp_path: Path) -> None:
    book = spend_book(1.0)
    bound = SendBound(input_tokens=0, output_tokens=100, usd=0.01)
    with _billing_on(CycleEventLog(tmp_path / "ledger.jsonl"), book):
        sends = [
            Admission(book, _OPTIMIZER, bound, model=None, provider=None, paid_by="host")
            for _ in range(3)
        ]
        for send in sends:
            send.settle(Billed(TokenAccount(input=10, output=5), 0.001))
        Admission(book, _OPTIMIZER, bound, model=None, provider=None, paid_by="host")
    money = money_on(book.charges.path)
    assert set(money.holds) == set(money.open) and len(money.open) == 2, (
        "a settled call stayed in the fold past its settle"
    )
    assert money.drawn[book.hold_id].total.sent_usd == pytest.approx(0.003), (
        "a call that left the fold took its bill off the job's hold"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_nested_runs_replay_is_metered_on_its_roots_ledger(built_stores: Stores) -> None:
    outer = CycleHop(campaign_id="outer__000001", cycle_id="c0")
    root = CycleEventLog(built_stores.campaigns.ledger(outer))
    inner_sandbox(built_stores, outer.campaign_id, outer.cycle_id)
    inner_ledgers = sandbox_store(built_stores, outer).campaigns
    hops = [
        CycleHop(campaign_id="innerds__20260101-000000", cycle_id=f"inner-cycle-{n}")
        for n in (0, 1)
    ]
    inner_ledgers.mint_cycle(hops[1])
    nested, benched = (CycleEventLog.open(CycleDir(inner_ledgers.cycle_dir(h))) for h in hops)
    book = spend_book(0.05, meters="search_incurred", metered_on=root.path)
    book.ledger = root
    inner = spend_book(5.0, spawner=book)
    price = telemetry.call_price(
        "optimizer",
        TokenAccount(input=10, output=5),
        model=None,
        provider=None,
        served_by=None,
        cost_usd=0.01,
        recorded=None,
    )
    with _billing_on(nested, inner):
        telemetry.emit_replay_usage(
            node="cell",
            usage=TokenAccount(input=10, output=5),
            duration_s=0.0,
            price=price,
            served_by=None,
        )
    metered = built_stores.campaigns.cycle_metered(outer, "search_incurred").usd_amount
    assert metered == pytest.approx(0.01) == book.spent.sent_usd, (
        "a nested run's replay reached its root's search-incurred meter at another price"
    )
    # Spawned by the root's bench pass: the bench's price on the root, the call's own kind inside.
    with scoped(filed_as="bench"), scoped(book=book):
        _, spawner = enter_inner_cell(
            _inner_seat(built_stores, inner_cells("potter"), opens=False)[0].spawn,
            built_stores.campaigns,
            "c",
        )
        with _billing_on(benched, spend_book(5.0, spawner=book, kind=spawner.kind)):
            telemetry.emit_replay_usage(
                node="cell",
                usage=TokenAccount(input=10, output=5),
                duration_s=0.0,
                price=telemetry.call_price(
                    "optimizer",
                    TokenAccount(input=10, output=5),
                    model=None,
                    provider=None,
                    served_by=None,
                    cost_usd=0.01,
                    recorded=None,
                ),
                served_by=None,
            )
    assert [r.price.kind for r in _token_bills(benched)] == ["optimizer"], (
        "an inner run filed its own call as the bench pass that spawned it"
    )
    by_kind = built_stores.campaigns.spend(outer, LEDGER_SPEND).spend.by_kind
    metered = built_stores.campaigns.cycle_metered(outer, "search_incurred").usd_amount
    assert metered == pytest.approx(0.01), (
        "a nested run a bench pass spawned was metered as the search's spend"
    )
    assert by_kind["bench"].incurred_usd == pytest.approx(0.01), (
        "a nested run a bench pass spawned did not read under the bench's kind"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_key_two_cycles_of_one_campaign_read_is_priced_once(tmp_path: Path) -> None:
    campaign = tmp_path / "campaign"
    rescope(priced=campaign)
    claims = []
    for cycle in ("a", "b"):
        with scoped(ledger=laid_ledger(campaign_cycles_dir(campaign) / cycle)):
            claims.append(telemetry.claim_campaign_price("cell"))
    assert claims == [True, False], "a second cycle of the campaign priced a key again"


def test_a_malformed_host_catalogue_row_is_refused_never_read_past() -> None:
    _host_catalogue("models:\n  gpt-x:\n    accepts: {reasoning_effort: [low]}\n")
    with pytest.raises(FileUnreadableError):
        resolve_model_capabilities("gpt-x", "openai")


def _host_catalogue(text: str) -> None:
    host_catalogue().parent.mkdir(parents=True, exist_ok=True)
    host_catalogue().write_text(text, encoding="utf-8")


def test_a_host_catalogue_row_lies_over_the_shipped_row_and_adds_a_model() -> None:
    # A host section replaces the shipped one whole; the sections it names no other stay shipped.
    _host_catalogue(
        "models:\n"
        "  openai/gpt-oss-20b:\n    profile: {min_max_tokens: 4000, default_route: [Fireworks]}\n"
        "  org/model-c:\n"
        "    profile: {refuses_efforts: [none], default_route: [Together]}\n"
        "    accepts: {reasoning_efforts: [none, low, high], context_length: 200000}\n"
        "    rate: {openrouter: {input_usd_per_mtok: 0.2, output_usd_per_mtok: 0.8}}\n"
    )
    routes = default_routes()["openrouter"]
    assert (routes["openai/gpt-oss-20b"], routes["openai/gpt-oss-120b"]) == (
        ["Fireworks"],
        ["Cerebras"],
    ), "a host row did not move its route, or moved a row it does not name"
    overridden = resolve_model_capabilities("openai/gpt-oss-20b", "openrouter")
    assert overridden.refused_efforts == [], "the shipped profile outlived the host's"
    added = resolve_model_capabilities("org/model-c", "openrouter")
    assert (added.reasoning_efforts, added.context_length) == (["low", "high"], 200000), (
        f"{added}: a host-only model is not offered as its row claims, measured narrowing"
    )
    assert (added.input_usd_per_mtok, added.output_usd_per_mtok) == (0.2, 0.8), (
        "a host-typed rate does not price a model no list holds"
    )
    assert sent_llm_bound("node", ("org/model-c", "openrouter"), 100, attempts=1).input_tokens == (
        200000
    ), "a host-only model's sends have no bound"


def test_a_schema_serves_each_model_once_per_provider_its_nodes_send_on() -> None:
    # An optimizer's pool or election node names no provider: it sends on none.
    sends, pools = (
        PipelineNode(
            name=name,
            kind=kind,
            current_config=NodeCall(model=model, provider=provider),
            tunes_llm=False,
        )
        for name, kind, model, provider in (
            ("generate", NodeKind.LLM, "gpt-x", "openrouter"),
            ("pool", NodeKind.TOOL, None, None),
        )
    )
    menu = resolve_schema_menu(pipeline_schema([sends, pools]))
    assert {p: sorted(models) for p, models in menu.items()} == {"openrouter": ["gpt-x"]}, (
        f"{sorted(menu)}: a model is served under a provider no node sends on"
    )


async def test_a_fresh_installs_first_catalogue_fetch_lands_its_snapshot(offline: Router) -> None:
    offline.catalogue = [{"id": "openai/gpt-x"}]
    assert await ensure_model_capabilities() == 1, "a fetched catalogue wrote no snapshot"
    assert await ensure_model_capabilities() == 0, (
        "a fresh install's snapshot never landed, so every run refetches the catalogue"
    )


def test_a_rates_file_rewritten_under_a_live_reader_reprices_its_next_lookup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rates = tmp_path / "rates.json"
    monkeypatch.setattr(pricing, "BUNDLED_PATH", rates)
    for usd in (0.000001, 0.0000025):
        row = {"input_cost_per_token": usd, "output_cost_per_token": usd}
        listed = {"models": {"gpt-x": row | {"lister": "openai"}}}
        rates.write_text(json.dumps(listed), encoding="utf-8")
        assert pricing.lookup_rate("gpt-x", "openai") == Rate(usd, usd), (
            "a rewritten rates file left the reader on the rates it read before"
        )


def test_a_book_v0_8_21_wrote_with_a_nested_runs_holds_bills_and_files_the_same(
    built_stores: Stores,
) -> None:
    # As v0.8.21 filed them: a nested run's job hold named no kind; a job's hold is the one with
    # no node, so a call's node files under the nested job, the set-aside stays no job's.
    def hold(
        hold_id: str, parent: str | None, resource: TokenUsageKind | None, node: str | None
    ) -> Hold:
        return Hold(
            hold_id=hold_id, on="account", parent=parent, key_source="host", bound=Budget(usd=1.0),
            resource=resource, node=node, ledger="l" if node == "l1_generate" else None,
        )  # fmt: skip

    book = built_stores.charges
    call = bill_of("call", 0.1)
    booked(book, hold("outer", None, None, None), hold("aside", "outer", "bench", None))
    booked(
        book, hold("cell", "outer", "backend", "backend_cell"), hold("inner", "cell", None, None)
    )
    booked(book, hold("call", "inner", "optimizer", "l1_generate"), call, Release(hold_id="aside"))
    money = money_on(book.path)
    assert account_bill(book).host.used_usd == pytest.approx(0.1), "a base book billed otherwise"
    assert set(money.by_node) == {("inner", "l1_generate")}, (
        "a call of a base book's nested run filed its node under another job"
    )
    assert money.drawn["outer"].host.used_usd == pytest.approx(0.1), "a bill skipped its job"


@pytest.mark.usefixtures("run_bound")
def test_a_nested_runs_send_is_admitted_by_both_books_and_billed_on_its_roots_ledger(
    tmp_path: Path, offline: Router
) -> None:
    _priced_wire(offline)
    root = CycleEventLog(tmp_path / "root.jsonl")
    book = spend_book(0.05)
    book.ledger = root
    nested = CycleEventLog(tmp_path / "nested.jsonl")
    inner = spend_book(5.0, spawner=book)
    inner.ledger = nested
    with _billing_on(nested, inner):
        jumping_clock(_owned_chat("inner", "nested"))
    assert _token_bills(root) == [], "a nested send was copied onto its root's ledger"
    assert [(r.node, r.root_filing) for r in _token_bills(nested)] == [
        ("inner", RootFiling(round=None, kind=None))
    ], "a nested send was not filed once, on its own ledger, in its root's round, kindless"
    assert _unpriced_sends(nested) == 0, "a billed nested send stayed held"
    metered_usd = book.spent.sent_usd
    assert (
        0.0 < metered_usd == pytest.approx(spent_under(book.charges, root.path).total.sent_usd)
    ), "the root's book read another bill than the account's book files on its ledger"
    assert inner.spent.sent_usd == pytest.approx(metered_usd), (
        "the nested book counted another bill than its root's"
    )
    room = (_room(inner), _room(book))
    past_root = SendBound(input_tokens=0, output_tokens=0, usd=0.06)
    with pytest.raises(SendRefusedError):
        inner.hold(past_root, _OPTIMIZER, what="past the root", paid_by="host", ledger="r")
    assert (_room(inner), _room(book)) == room, (
        "a nested send past its ROOT's ceiling was admitted on its own book's room, or held "
        "half-way"
    )
    held = SendBound(input_tokens=600, output_tokens=1500, usd=_HOLD_USD)
    with _billing_on(nested, inner):
        Admission(
            inner,
            CallLabel("priceless", "optimizer"),
            held,
            model="m:nitro",
            provider="openrouter",
            paid_by="host",
        ).settle(Billed(TokenAccount(input=600, output=100), None))
    assert _unpriced_sends(nested) == 1, "a nested priceless send was held off its own ledger"
    assert book.spent.unreported_usd == pytest.approx(_HOLD_USD), (
        "a nested priceless send stayed held on its own book and freed its root's"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_run_spawned_under_a_cell_the_book_let_go_is_decided_by_its_spawners_job(
    tmp_path: Path,
) -> None:
    # A cell the book let go is none of its spawner's, so the spawner's job decides: ended, a run
    # spawned in the cell or past it is refused and holds nothing; live, it draws on that job.
    stores = account_stores("the test")
    registry = JobRegistry.attach(stores.jobs_dir)
    for cell, in_scope, ended in (
        ("past", None, True),
        ("in", "in", True),
        ("live", "live", False),
    ):
        book = spend_book(0.05)
        book.ledger = CycleEventLog(tmp_path / f"{cell}.jsonl")
        stores.charges.file(Hold.account(cell, Budget(usd=0.01), parent=book.hold_id))
        stores.charges.release(cell)
        if ended:
            release_run(stores, book.hold_id)
        job = registry.get(_live_job(stores))
        assert job is not None
        refused = None
        try:
            with scoped(reservation=in_scope):
                admit_money(
                    Budget(),
                    Budget(),
                    stores=stores,
                    job_registry=registry,
                    job=job,
                    campaign=None,
                    hop=None,
                    step_rounds=None,
                    sends=(),
                    spawner=Spawner(book, "bench", None, book.ledger.path),
                )
        except QuotaExceededError as error:
            refused = error.code
        filed = money_on(stores.charges.path).holds.get(job.job_id)
        drew = None if filed is None else filed.parent
        assert (refused, drew) == (("spawner_ended", None) if ended else (None, book.hold_id)), (
            f"{cell}: the spawn was refused {refused} and drew on {drew}"
        )


# One journey: the delete meets the bills the inner run filed before it.
@pytest.mark.usefixtures("run_bound")
def test_an_l4_campaign_bills_its_inner_runs_sends_at_their_spawners_kind_through_its_delete(
    built_stores: Stores, offline: Router
) -> None:
    _priced_wire(offline)
    stores, outer = built_stores, CycleHop(campaign_id="outer__000001", cycle_id="c0")
    stores.campaigns.mint_cycle(outer)
    sandbox = inner_sandbox(stores, outer.campaign_id, outer.cycle_id)
    inner = CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0")
    nested = CycleEventLog.open(CycleDir(sandbox_store(stores, outer).campaigns.cycle_dir(inner)))
    root = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(outer)))
    book = spend_book(1.0, meters="search_incurred", metered_on=root.path)
    book.ledger = root
    with _billing_on(root, book):
        jumping_clock(_owned_chat("own"))
    own = account_bill(stores.charges).total.sent_usd
    # Spawned by the root's bench pass: the root files its send as bench, which search skips.
    with _billing_on(nested, spend_book(5.0, spawner=book, kind="bench")):
        jumping_clock(_owned_chat("inner", "nested"))
    billed = account_bill(stores.charges).total.sent_usd

    def campaign() -> tuple[float, float, float]:
        return (
            campaign_spend(stores.base_dir, stores.charges, outer.campaign_id).total.sent_usd,
            stores.campaigns.metered_spend(outer.campaign_id, "bill").usd_amount,
            stores.campaigns.metered_spend(outer.campaign_id, "search_incurred").usd_amount,
        )

    assert 0.0 < own < billed and campaign() == pytest.approx((billed, billed, own)), (
        "an L4 campaign left out its inner run's send, or metered a bench pass's as its search"
    )
    assert stores.campaigns.delete_campaign(
        outer.campaign_id, keep_results=False, inner_sandbox_root=sandbox.parent
    )
    assert not sandbox.exists(), "the delete left the campaign's inner sandbox"
    assert campaign() == pytest.approx((billed, billed, own)), (
        "a delete took an L4 campaign's bill, or its inner run's, or banked it twice"
    )


@pytest.mark.usefixtures("run_bound")
async def test_a_nested_runs_provider_hold_is_filed_once_on_its_own_ledger(tmp_path: Path) -> None:
    root, nested = (CycleEventLog(tmp_path / f"{name}.jsonl") for name in ("root", "nested"))
    book = spend_book(0.05)
    book.ledger = root
    pacing = Backpressure("openai")
    with _billing_on(nested, spend_book(5.0, spawner=book)):
        pacing.throttled(0, headers=None, body="slow down")
        pacing.throttled(0, headers=None, body="slow down")
        pacing.eased(1)
    kinds = [type(r).__name__ for r in ledger_records(nested)]
    assert kinds == ["ProviderHoldRecord", "ProviderEasedRecord"], (
        "a nested run's hold was not filed once, with its end, on the ledger whose send heard it"
    )
    assert ledger_records(root) == [], "a nested run's provider hold was copied onto its root's"


@pytest.mark.usefixtures("run_bound")
def test_an_outer_whose_inner_sends_pass_its_ceiling_halts_at_it(
    tmp_path: Path, offline: Router
) -> None:
    _priced_wire(offline)
    book = spend_book(0.001, usd_reserve=1.0)
    book.ledger = CycleEventLog(tmp_path / "root.jsonl")
    nested = CycleEventLog(tmp_path / "nested.jsonl")
    inner = spend_book(5.0, spawner=book)
    inner.ledger = nested
    refused = None
    with _billing_on(nested, inner):
        for _ in range(100):
            try:
                jumping_clock(_owned_chat("inner", "nested"))
            except SendRefusedError as stop:
                refused = stop
                break
    assert refused is not None and refused.category is ErrorCategory.SPEND_CEILING, (
        "an outer's ceiling never stopped the sends its inner run filed on its own ledger"
    )
    # A bill may pass its hold (overshoot), never by a send's worst case ($0.000585 here).
    assert 0.0009 < book.count().counted.usd_amount < 0.0015, "the outer halted off its ceiling"
    assert not _room(inner).run_out, "the inner's own ceiling, not the outer's, halted it"


async def test_an_outers_ceiling_binding_on_two_inner_runs_at_once_ends_its_run(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores, backend, outs = world.stores, world.net.backend, set[int]()
    launched_bank(stores, world.net, samples(8, "TRUE"))
    l4_panel(stores, world.net, world.scratch)
    # Two cells out hold $0.0386, and each inner run's own share is the outer's whole room.
    outer = runnable_definition(resolve_dataset(stores, L4_PANEL))
    raw = dict(dataset_campaign_block(outer))
    raw["optimization"] = raw["optimization"] | {"budget": {"usd": 0.03}}
    raw |= {"dataset_split": {"bench": 0, "demo": 0}, "task_framing": "off"}
    async with init_services(outer, stores=stores) as session:
        layers = ConfigLayers.over_defaults(raw)
        (running,) = await minted_now(*laid_session(session, layers))
    await _acted_at_terminal(stores, _max_speed(running.hop))
    backend.cell_usd = 0.002

    async def inner_runs_open() -> None:
        held = money_on(stores.charges.path).open.values()
        outs.add(sum(hold.node is None and hold.resource == "backend" for hold in held))

    backend.before_answer = inner_runs_open
    _answered_late(monkeypatch, lambda _n: 200)
    async with asyncio.timeout(60):
        ran = await world.resume(running.hop)
    assert max(outs) == 2, "vacuous: the ceiling never bound two inner runs at once"
    assert ran.result.end.reason is StopReason.SPEND_BUDGET, ran.result.end


# A priceless bill's bound is held on the charge book, not a ledger: the cycle's row reads it.
async def test_a_cycles_row_says_the_bound_its_priceless_bills_hold_never_a_bare_bill(
    world: World,
) -> None:
    hop = await world.minted()
    charges = world.stores.charges
    priceless = Hold(
        hold_id="priceless",
        on="account",
        parent=None,
        key_source="host",
        bound=Budget(usd=_HOLD_USD, tokens=0),
        resource="optimizer",
        node="o",
        ledger=charges.held_on(world.stores.campaigns.ledger(hop)),
    )
    booked(charges, priceless, _bill("priceless", None))
    [entry] = list_hierarchy(
        world.stores,
        inside=(),
        dataset=None,
        lifecycle="all",
        campaign_id=None,
        attached_only=False,
        depth=1,
    ).entries
    assert isinstance(entry, HierarchyCampaign), "a minted campaign listed as an open check-in"
    spend = [f.sub for cycle in entry.children for f in cycle.figures if f.key == "spend"]
    assert spend == [f"up to {usd_text(_HOLD_USD)} more unreported"], (
        "a cycle's row read a priceless bill as nothing spent"
    )


@pytest.mark.usefixtures("run_bound")
def test_an_inner_campaign_whose_provider_reports_no_bill_is_not_a_free_cell() -> None:
    silent = SpendRollup()
    sent = Part("n", None, 10, 5, None, None, None)
    silent.bank(sent, "optimizer", priced(rate_priced_usd=0.02), billed=True)
    facts = inner_cell_facts(replace(cycle_result([0.4], 0.3, []), spend=silent))
    assert silent.total_used_usd == 0.0, "an unbilled inner cell vanished"
    inner_row = MeasuredCell(
        sample_key="k0",
        query="q",
        predicted="",
        ground_truth="",
        pipeline=PipelineData(
            cell_report=inner_cell_report(
                facts, OuterSampleProxies(floored=0, held_out_lift=0.0, held_out_lift_se=0.02)
            )
        ),
    )
    assert cell_channels_of(inner_row, None)["cost"] == pytest.approx(0.02), (
        "an inner campaign whose provider reported no bill read as a free cell"
    )


# Each send's count reads on from the sends held before it.
@pytest.mark.usefixtures("run_bound")
def test_a_send_that_named_no_price_stays_held_at_its_bound_and_one_with_no_bill_costs_nothing(
    tmp_path: Path, offline: Router
) -> None:
    wire = _priced_wire(offline)
    cut = SendBound(input_tokens=600, output_tokens=1500, usd=_HOLD_USD)
    charges = _charges()
    held_ledger = CycleEventLog(tmp_path / "held.jsonl")
    book = spend_book(0.05)
    wire.broken_once = True
    with _billing_on(held_ledger, book):
        jumping_clock(_owned_chat("tls"))
    wire.unbilled = True
    bills, spent_usd = len(_token_bills(held_ledger)), book.spent.sent_usd
    with _billing_on(held_ledger, book):
        jumping_clock(_owned_chat("unbilled"))
    assert book.spent.at_most_usd == spent_usd, (
        "a TLS-broken send, or a reply reporting no usage, ended with no bill and cost something"
    )
    assert len(_token_bills(held_ledger)) == bills, "a reply with no usage wrote a bill"
    wire.unbilled = False
    nitro = CallLabel("nitro", "optimizer")
    sends_before, before, held_usd, spent_usd = (
        _unpriced_sends(held_ledger),
        spent_under(charges, held_ledger.path).host,
        book.spent.unreported_usd,
        book.spent.sent_usd,
    )
    with _billing_on(held_ledger, book):
        Admission(
            book,
            nitro,
            cut,
            model="m:nitro",
            provider="openrouter",
            paid_by="host",
        ).settle(Billed(TokenAccount(input=600, output=100), None))
    assert book.spent.sent_usd == spent_usd, "a bill naming tokens and no price read as free"
    assert book.spent.unreported_usd == pytest.approx(held_usd + _HOLD_USD), (
        "it was not held at its bound"
    )
    after = spent_under(charges, held_ledger.path).host
    assert _unpriced_sends(held_ledger) == sends_before + 1, "a priceless bill's hold went unread"
    assert after.unreported_usd == pytest.approx(before.unreported_usd + _HOLD_USD), (
        "a priceless hold left its bound"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_cycles_book_holds_an_unpriced_send_of_its_job_or_its_cycle_alone(tmp_path: Path) -> None:
    # A send its kept holds trace to no job of the book's is the cycle's only where it billed there.
    cycle, elsewhere = tmp_path / "cycle.jsonl", tmp_path / "elsewhere.jsonl"
    book = spend_book(1.0, metered_on=cycle)

    def unpriced(parent: str | None, ledger: Path) -> str:
        call = Hold(
            hold_id=uuid.uuid4().hex,
            on="account",
            parent=parent,
            key_source="host",
            bound=Budget(usd=0.01, tokens=0),
            resource="backend",
            node="cell",
            ledger=book.charges.held_on(ledger),
        )
        booked(book.charges, call, _bill(call.hold_id, None))
        return call.hold_id

    held = {unpriced(book.hold_id, elsewhere), unpriced(None, cycle)}
    # Another job's, and one under a hold the book let go, each billed elsewhere.
    unpriced(None, elsewhere)
    unpriced(uuid.uuid4().hex, elsewhere)
    read = {hold.hold_id for hold in book.unpriced(money_on(book.charges.path), host=False)}
    assert read == held, "a cycle's book held an unpriced send of no job of its own or its cycle"


async def _routed(model: str) -> Any:
    """One optimizer send through OpenRouter's client, owned as an entry owns it."""
    with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
        return await keyed_client("openrouter").chat(
            ChatRequest([{"role": "user", "content": "x"}], model, max_tokens=10),
            label=CallLabel("routed", "optimizer"),
        )


# OpenRouter answers with its host and its tokens and no cost, as on an account it does not meter;
# a reply naming a model no listing was read for stays at its bound.
@pytest.mark.usefixtures("run_bound")
def test_an_openrouter_send_that_reports_no_cost_counts_at_its_hosts_listed_price_not_its_bound(
    tmp_path: Path, offline: Router
) -> None:
    offline.llm.openrouter_reports, offline.llm.says = False, lambda _body: "ok"
    ledger, book = CycleEventLog(tmp_path / "routed.jsonl"), spend_book(1.0)
    with _billing_on(ledger, book):
        jumping_clock(_routed("vendor/model-x"))
    (price,) = [record.price for record in _token_bills(ledger)]
    per_in, per_out = offline_world.OPENROUTER_RATE
    usage = offline_world.USAGE
    listed = usage["prompt_tokens"] * per_in + usage["completion_tokens"] * per_out
    spent = book.spent
    assert (spent.used_usd, spent.unreported_usd) == (0.0, 0.0), (
        "an OpenRouter send that reported no cost was read as billed, or counted at its bound"
    )
    assert spent.rate_priced_usd == pytest.approx(listed), "it was not counted at its host's row"
    assert "offlinehost" in str(price.priced_by), "its price named no host's listing row"
    offline.llm.says = lambda _body: completion("ok", model="vendor/unlisted")
    with _billing_on(ledger, book):
        jumping_clock(_routed("vendor/model-x"))
    assert book.spent.unreported_usd > 0 and book.spent.rate_priced_usd == pytest.approx(listed), (
        "a send whose reply named a model no listing was read for was priced off another's"
    )


# A run capped below one send's rate price, its reply naming a cost no bill can be.
@pytest.mark.usefixtures("run_bound")
def test_a_reported_cost_that_is_not_a_finite_number_at_or_above_zero_reads_as_unreported(
    tmp_path: Path, offline: Router
) -> None:
    _priced_wire(offline)
    told = iter((-0.5, float("nan"), float("inf")))
    offline.llm.says = lambda _body: completion("ok", model="gpt-x", usd=next(told))
    books, costs, said = [], [], []
    for at in range(3):
        book, ledger = spend_book(0.001), CycleEventLog(tmp_path / f"send-{at}.jsonl")
        with _billing_on(ledger, book):
            costs.append(jumping_clock(_owned_chat("garbled")).cost_usd)
        books.append(book)
        said += [(r.price.read, r.price.said) for r in _token_bills(ledger)]
    # `USAGE` at `_priced_wire`'s rates: the price of a reply that named no cost.
    rated = 1000 * 1e-6 + 200 * 2e-6
    spent = [book.spent.at_most_usd for book in books]
    assert costs == [None] * 3 and spent == pytest.approx([rated] * 3), (
        "a reported cost that is no measurement was filed as the call's bill"
    )
    assert said == [("rate_priced", s) for s in ("-0.5", "nan", "inf")], (
        "a reported cost no reading took was not kept as said beside our rate's price"
    )
    assert [_stopped_on(book) for book in books] == [StopReason.SPEND_BUDGET] * 3, (
        "a run past its cap on a send whose reported cost was no measurement did not stop"
    )


# A preview run capped at $0.15 halted at $0.115 billed: each 5xx lapsed at its whole bound.
@pytest.mark.usefixtures("run_bound")
def test_a_capped_call_resent_past_a_5xx_costs_its_bill_alone_and_admits_the_next(
    tmp_path: Path, offline: Router
) -> None:
    _priced_wire(offline)
    sent: list[int] = []

    def blip_then_answer(_body: dict[str, Any]) -> Said:
        sent.append(1)
        if len(sent) == 1:
            return httpx.Response(503, json={"error": "blip"})
        return completion("ok", model="gpt-x", usd=0.0042)

    offline.llm.says = blip_then_answer
    # A share with room for the bill and less than one send's bound past it.
    book = spend_book(0.0042 + 0.0001, usd_reserve=1.0)
    with _billing_on(CycleEventLog(tmp_path / "resent.jsonl"), book):
        reply = jumping_clock(_owned_chat("resent"))
        count = book.count()
        assert len(sent) == 2, "the 5xx was not resent"
        assert reply.cost_usd == count.counted.usd_amount == pytest.approx(0.0042), (
            "a resent call's cost or its book's count read past its one bill"
        )
        jumping_clock(_owned_chat("next"))
    assert len(sent) == 3, "a send that ended with no bill used up the room of the next"


@pytest.mark.usefixtures("run_bound")
def test_the_offline_worlds_llm_resend_waits_no_wall_time(offline: Router) -> None:
    _priced_wire(offline)
    answered: list[float] = []

    def says(_body: dict[str, Any]) -> dict[str, Any] | httpx.Response:
        answered.append(time.monotonic())
        if offline.llm.sent[1:]:
            return completion("ok", model="gpt-x", usd=0.001)
        return httpx.Response(500, json={"error": "blip"})

    offline.llm.says = says
    # The loop's own clock, never a jumping one: what the offline run's legs run on.
    with scoped(book=spend_book()):
        asyncio.run(_owned_chat("resent"))
    # Timed from the refusal to its resend: a first client's TLS context costs a second cold.
    assert len(answered) == 2 and (waited := answered[1] - answered[0]) < 0.5, (
        f"{waited:.2f}s between a refusal and its resend: the world slept the resend's wait"
    )


@pytest.mark.usefixtures("run_bound")
def test_one_unit_of_work_resends_from_one_budget_whichever_loop_asks(offline: Router) -> None:
    wire = _priced_wire(offline)

    async def two_rungs() -> None:
        with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
            for _rung in range(2):
                with pytest.raises(FailedSendError):
                    await keyed_client("openai").chat(
                        ChatRequest([{"role": "user", "content": "x"}], "gpt-x", max_tokens=10),
                        label=CallLabel("down", "optimizer"),
                    )

    wire.down = True
    with scoped(book=spend_book()):
        offline.llm.sent.clear()
        jumping_clock(two_rungs())
        attempts = len(offline.llm.sent)
        assert attempts == SEND_ATTEMPTS + 1, f"{attempts} attempts in one unit of work"
        offline.llm.sent.clear()
        _reply_text, error = jumping_clock(
            judge_call.ask(
                JudgeStage(role="grade", temperature=0.0, model="gpt-x", provider="openai"),
                "grade",
                judge="j",
            )
        )
    attempts = len(offline.llm.sent)
    assert error and attempts == SEND_ATTEMPTS, (
        f"{attempts} attempts on one grading: a grading opens its own budget, and spends that"
    )
    wire.down = False


_CELL_USD = 0.01
_WHOLE_CELL = SendBound(input_tokens=100, output_tokens=50, usd=_CELL_USD)


def _restarting_backend_faults() -> dict[str, list[Any]]:
    """A restart, a refusal, a 500 that billed a step, a read timeout, and a 504 deadline."""
    billed_step = {
        "step_tokens": {
            "n": {
                "attempts": 3,
                "unreported_attempts": 2,
                "input": 10,
                "output": 5,
                "cost_usd": 0.001,
            }
        }
    }
    deadline = {
        "detail": {"error_code": "llm_timeout", "retryable": False, "message": "no reply in 164s"},
        "data": {"step_tokens": None},
    }
    return {
        "/status": [httpx.ConnectError("still restarting")],
        "/matches": [
            httpx.ConnectError("refused"),
            httpx.Response(500, json={"detail": "upstream", "data": billed_step}),
            httpx.ReadTimeout("slow"),
            httpx.Response(504, json=deadline),
        ],
    }


async def _remote_cell(jobs: Path) -> Any:
    remote = backend_client(jobs, session_factory=TermNormSession)
    async with (
        contextlib.aclosing(remote),
        CellEnvelope(600.0, attempts=remote.connector.cell_attempts, label="q"),
    ):
        return await remote.run_query(
            Sample(id=0, query="q", ground_truth=None),
            PipelineParams(),
            bound=_WHOLE_CELL,
            pairs={},
            billed=cell_billing(pipeline_schema([]), {}),
        )


@pytest.mark.usefixtures("run_bound")
def test_a_backend_cell_is_never_sent_again_while_it_may_still_bill(
    tmp_path: Path, offline: Router
) -> None:
    cell_ledger = CycleEventLog(tmp_path / "termnorm.jsonl")
    offline.backend.faults = _restarting_backend_faults()
    offline.backend.asked.clear()
    wallet = spend_book()
    for ends in (FailedSendError, CellSendRefusedError):
        with _billing_on(cell_ledger, wallet), pytest.raises(ends) as ended:
            jumping_clock(_remote_cell(tmp_path / "jobs"))
        if isinstance(ended.value, FailedSendError):
            assert ended.value.outcome.failure is ErrorCategory.CONNECTION, (
                f"the read timeout ended the cell as {ended.value.outcome.failure}"
            )
    posts = offline.backend.asked.count("/matches")
    assert posts == 4, (
        f"{posts} POSTs — a read timeout is NEVER resent: the backend still works it, and a "
        "second POST bills twice"
    )
    # The 500's reported step, and its two attempts that left and reported nothing: unknown, held
    # at the cell's bound.
    assert [r.price.cost_usd for r in _token_bills(cell_ledger)] == [0.001, None], (
        "a step's unreported attempts closed at nothing, or its reported step went unbilled"
    )
    assert wallet.spent.at_most_usd == pytest.approx(0.001 + _CELL_USD), (
        "a cell whose attempts went unreported was counted at nothing"
    )


# A cell cancelled while its send is out (a pause, a closed tab): no close ever reads its bill.
@pytest.mark.usefixtures("run_bound")
def test_an_admission_a_raise_leaves_unclosed_closes_at_unknown(tmp_path: Path) -> None:
    cell_ledger = CycleEventLog(tmp_path / "cell.jsonl")
    wallet = spend_book()
    label = CallLabel("cell", "backend")
    with (
        _billing_on(cell_ledger, wallet),
        contextlib.suppress(asyncio.CancelledError),
        admitted(label, _WHOLE_CELL, model=None, provider=None, paid_by="host"),
    ):
        raise asyncio.CancelledError
    assert [r.price.read for r in _token_bills(cell_ledger)] == ["unread"], (
        "a send cut off mid-flight closed at nothing"
    )
    assert wallet.spent.at_most_usd == pytest.approx(_CELL_USD), "its hold kept less than its bound"


# A run capped at one cell's bound, its backend naming a step's or a web search's cost as no bill
# can be: with no rate on the cell's models, that part is unread and the cell's bound stays held.
@pytest.mark.usefixtures("run_bound")
def test_a_backend_cost_that_is_not_a_finite_number_at_or_above_zero_keeps_the_cells_bound(
    tmp_path: Path, offline: Router
) -> None:
    books, spent = [], []
    # Each row: the step's said cost, the web search's, and what of the two is a measurement. No
    # step says NaN: the wire's reader refuses it before any price reads it (`wire_record.py::real`).
    rows = (
        ({"cost_usd": -0.5}, None, 0.0),
        ({"rate_priced_usd": -0.5}, None, 0.0),
        ({"input": 0, "output": 0, "cost_usd": -0.5}, None, 0.0),
        ({"cost_usd": 0.001}, -0.5, 0.001),
        ({"cost_usd": 0.001}, float("nan"), 0.001),
    )
    for at, (said, web_usd, _billed) in enumerate(rows):
        step = {"input": 10, "output": 5, **said}
        data = {"terminal_node": "n", "step_tokens": {"n": step}, "web_cost": {"usd": web_usd}}
        body = json.dumps({"status": "success", "data": data}).encode()
        offline.backend.faults = {"/matches": [httpx.Response(200, content=body)]}
        book = spend_book(_CELL_USD)
        with _billing_on(CycleEventLog(tmp_path / f"cell-{at}.jsonl"), book):
            jumping_clock(_remote_cell(tmp_path / "jobs"))
        books.append(book)
        spent.append(book.spent.at_most_usd)
    assert spent == pytest.approx([billed + _CELL_USD for *_, billed in rows]), (
        "a backend's cost that is no measurement was filed as its part's bill"
    )
    assert [_stopped_on(book) for book in books] == [StopReason.SPEND_BUDGET] * len(rows), (
        "a run past its cap on a cell whose reported cost was no measurement did not stop"
    )


def test_a_reply_names_its_category_the_parameter_it_refused_and_whether_it_may_have_billed() -> (
    None
):
    # The relay's 422 on an answer that failed validation is a generation: it may have billed.
    refused_effort = '{"error": "reasoning_effort: unsupported value"}'
    for status, said, answered_on, read in (
        (422, "", frozenset({422}), (True, None)),
        (422, "", frozenset(), (False, None)),
        (
            400,
            refused_effort,
            frozenset(),
            (False, (ErrorCategory.PARAMETER_REFUSED, "reasoning_effort")),
        ),
        (400, "bad request", frozenset(), (False, (ErrorCategory.CLIENT, None))),
    ):
        outcome = replied(status, headers=None, said=said, answered_on=answered_on)
        billed, named = read
        assert outcome.may_have_billed is billed, f"{status} {said!r}: read as billed, or not"
        if named is not None:
            assert (outcome.failure, outcome.refused_parameter) == named, (
                f"{said!r}: a refusal lost its category or the parameter it names"
            )


@pytest.mark.usefixtures("run_bound")
def test_a_container_trial_reruns_on_the_budget_its_connector_sized(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from promptpotter.connectors import harbor  # extras: harbor

    trials: list[int] = []

    async def registry_down(_episode: Any) -> Any:
        trials.append(1)
        raise CellInfrastructureError("no such host", spent={})

    monkeypatch.setattr(harbor, "_attempt", registry_down)
    run_trial = harbor.CONNECTOR.in_process_run
    assert run_trial is not None

    async def container_cell() -> Any:
        async with CellEnvelope(600.0, attempts=harbor.CONNECTOR.cell_attempts, label="task"):
            return await run_trial(
                InProcessWorkload(
                    experiment=harbor.HarborPanel(
                        tasks=[], agent={"name": "terminus-2", "environment": "docker"}
                    ),
                    experiment_dir=tmp_path,
                    program=None,
                ),
                Sample(id=0, query="task", ground_truth=None, source_pin={}),
                {"config": {harbor.SKILL_DELIVERY_KEY: "agent_skill"}},
                {},
            )

    with pytest.raises(CellInfrastructureError):
        jumping_clock(container_cell())
    assert len(trials) == harbor.CONNECTOR.cell_attempts, (
        f"{len(trials)} trials: a container cell reran past the budget its connector sized"
    )


@pytest.mark.usefixtures("run_bound")
async def test_a_machine_held_cell_in_a_process_with_no_producer_yet_is_measured(
    world: World,
) -> None:
    async def ran(_workload: InProcessWorkload, *_args: Any) -> dict[str, Any]:
        return {
            "data": {
                "answer": docker_host.machine_producer(docker_host.cell_jobs_dir()),
                "terminal_node": "agent",
            }
        }

    held = fake_connector(
        "held",
        execution="in_process",
        in_process_run=ran,
        endpoint=None,
        cells_hold_the_machine=True,
        pipeline_declaration=world.net.backend.declared,
    )
    async with world.opened(connector=held) as session:
        with scoped(book=spend_book()):
            row_ = await measure_sample(
                Sample(id=0, query="10452", ground_truth=None), session, PipelineParams()
            )
    assert row_.error_category is None, f"a machine-held cell was refused: {row_!r}"


@pytest.mark.usefixtures("run_bound")
def test_harbors_own_docker_fault_out_of_a_trial_ends_the_cell_on_the_machine_retried(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harbor.trial.trial import Trial  # extras: harbor

    from promptpotter.connectors import harbor  # extras: harbor

    created: list[int] = []

    async def compose_down(*_args: Any, **_kw: Any) -> Any:
        created.append(1)
        # Harbor's own words (`DockerEnvironment._run_docker_compose_command`).
        raise RuntimeError("Docker compose command failed for environment task. Return code: 1.")

    monkeypatch.setattr(Trial, "create", compose_down)
    # The machine claimed off the loop, as a session's opening claims it, and the producer its trials are
    # labelled with: restored after.
    monkeypatch.setenv(harbor._PRODUCER_ENV, "")
    docker_host.claim_machine(docker_host.cell_jobs_dir())
    client = BackendClient(
        harbor.CONNECTOR,
        endpoint=None,
        workload=InProcessWorkload(
            # Harbor's own agent, so no model of ours is bound before the trial is.
            experiment=harbor.HarborPanel(
                tasks=[], agent={"name": "oracle", "environment": "docker"}
            ),
            experiment_dir=tmp_path,
            program=None,
        ),
        jobs_dir=tmp_path / "jobs",
    )

    async def container_cell() -> Any:
        async with CellEnvelope(600.0, attempts=harbor.CONNECTOR.cell_attempts, label="task"):
            return await client.run_query(
                Sample(id=0, query="task", ground_truth=None, source_pin={"path": "task"}),
                PipelineParams().with_nodes(
                    {harbor.AGENT_NODE: {harbor.SKILL_DELIVERY_KEY: "agent_skill"}}
                ),
                bound=None,
                pairs={},
                billed=cell_billing(pipeline_schema([]), {}),
            )

    with pytest.raises(CellInfrastructureError) as ended:
        jumping_clock(container_cell())
    assert (ended.value.category, len(created)) == (
        ErrorCategory.CONNECTION,
        harbor.CONNECTOR.cell_attempts,
    ), "Harbor's docker fault reached the cell raw, charged as the prompt's, or went unretried"


def test_a_machine_held_connector_arms_on_its_pool_never_the_process_count(tmp_path: Path) -> None:
    class Phase:
        def __init__(self, out: int) -> None:
            self.calls = out

        def out(self) -> int:
            return self.calls

    # held -> the room a phase with 1 out has, while another client's phase holds 2 on its machine.
    for held, room in ((False, 1), (True, 3)):
        mine, other = (
            backend_client(tmp_path, max_cells_in_flight=4, cells_hold_the_machine=held)
            for _ in range(2)
        )
        phase = Phase(1)
        with other.sending(Phase(2)), mine.sending(phase):
            assert mine.room(phase) == room, (
                f"cells_hold_the_machine={held}: room {mine.room(phase)}, so the machine's "
                "ceiling is counted twice or not shared"
            )


async def test_a_phase_held_on_the_machines_room_wakes_on_the_landing_that_frees_it(
    tmp_path: Path,
) -> None:
    class Phase:
        def __init__(self, out: int) -> None:
            self.calls = out

        def out(self) -> int:
            return self.calls

    mine, other = (backend_client(tmp_path, max_cells_in_flight=2) for _ in range(2))
    held, landing = Phase(0), Phase(2)

    async def room() -> None:
        while mine.room(held) <= 0:
            await mine.freed.wait()

    with mine.sending(held):
        for leaves in (False, True):
            with other.sending(landing):
                landing.calls = 2
                waiting = asyncio.ensure_future(room())
                await asyncio.sleep(0)
                other.freed.ring()
                await asyncio.sleep(0)
                assert not waiting.done(), "a ring that freed no room let the held phase send"
                if not leaves:
                    landing.calls = 1
                    other.freed.ring()
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            assert waiting.done(), f"leaves={leaves}: the room freed and the held phase slept on"


def dspy_billed(net: Router, out: Path) -> dict[str, Any]:
    """The dspy cells, run where dspy is imported: a child process in the offline world, never the
    suite's (its `extras` import costs the suite's process tens of MB it never returns). What each
    paid."""
    import dspy  # extras: dspy
    from dspy import lm15

    from promptpotter.connectors import dspy_module  # extras: dspy

    complete_registries()
    fact_root()  # Opened as every process door opens its home, before its first write.
    _priced_wire(net)
    jobs = out / "jobs"
    sends: list[int] = []
    script: list[Exception] = []
    keys: list[str | None] = []

    class _Engine:
        def complete(self, _request: Any) -> Any:
            sends.append(1)
            if script:
                raise script.pop(0)
            said = lm15.TextPart("[[ ## answer ## ]]\n4\n\n[[ ## completed ## ]]")
            return lm15.Response(
                id=None,
                model="gpt-x",
                message=lm15.Message.assistant([said]),
                finish_reason="stop",
                usage=lm15.Usage(input_tokens=11, output_tokens=3),
            )

    class _Calls(dspy.Module):  # type: ignore[misc]
        def __init__(self, calls: int) -> None:
            super().__init__()
            self.steps = [dspy.Predict("question -> answer") for _ in range(calls)]
            for step in self.steps:
                step.lm = dspy.LM("openai/gpt-x", engine=_Engine(), cache=False)
            # Never called: DSPy connects it, so the cell hands it the wallet's key.
            self.connected = dspy.Predict("question -> answer")
            self.connected.lm = dspy.LM("openai/gpt-x", cache=False)

        def forward(self, question: str) -> Any:
            keys.append(self.connected.lm.kwargs.get("api_key"))
            for step in self.steps:
                answer = step(question=question)
            return answer

    dspy_ledger = CycleEventLog(out / "dspy.jsonl")
    example = dspy.Example(question="2+2?", answer="4").with_inputs("question")
    rows: list[PipelineData] = []

    def dspy_cell(calls: int, *fails: Exception) -> dict[str, Any]:
        sends.clear()
        script[:] = fails
        program = dspy_module.DspyProgram(
            student=_Calls(calls),
            metric=lambda ex, pred: pred.answer == ex.answer,
            examples=[example],
        )
        client = BackendClient(
            dspy_module.CONNECTOR,
            endpoint=None,
            workload=InProcessWorkload(experiment=None, experiment_dir=None, program=program),
            jobs_dir=jobs,
        )
        config = {"prompt": "Answer.", "model": "openai/gpt-x", "max_calls": 2, "max_tokens": 50}
        pairs = {
            dspy_module.PROGRAM_NODE: client.connector.priced_as(NodeCall.model_validate(config))
        }

        async def one_cell() -> Any:
            async with CellEnvelope(600.0, attempts=client.connector.cell_attempts, label="q"):
                return await client.run_query(
                    Sample(id=0, query="q", ground_truth="4"),
                    PipelineParams().with_nodes({dspy_module.PROGRAM_NODE: config}),
                    bound=SendBound(input_tokens=20_000, output_tokens=2_000, usd=0.5),
                    pairs=pairs,
                    billed=cell_billing(pipeline_schema([]), pairs),
                )

        # A real clock: the student runs in a worker thread, which a jumping clock outruns.
        with _billing_on(dspy_ledger, purse):
            data, spent = asyncio.run(one_cell())
        rows.append(spent)
        return cast("dict[str, Any]", data)

    def lm_bills() -> list[tuple[int, int, float | None, float | None]]:
        return [
            (r.input_tokens, r.output_tokens, r.price.cost_usd, r.price.rate_priced_usd)
            for r in _token_bills(dspy_ledger)
            if r.input_tokens
        ]

    def ended(calls: int, *fails: Exception) -> list[Any]:
        """How the cell ended: answered, halted, a hole and its category, or the send's close."""
        try:
            dspy_cell(calls, *fails)
        except CellHaltedError:
            return ["halted", None, None]
        except CellSendRefusedError as refusal:
            return ["refused", refusal.category, None]
        except CellInfrastructureError as hole:
            return ["infrastructure", hole.category, None]
        except FailedSendError as refused:
            return ["closed", refused.outcome.failure, refused.outcome.status]
        return ["answered", None, None]

    account = workspace()
    with (
        scoped(account=account),
        scoped(ledger=CycleEventLog(out / "bound.jsonl")),
        scoped(round=1),
    ):
        # The one purse every cell bills, laid once the account it draws on is bound.
        purse = spend_book(1.0)
        answered = dspy_cell(2)
        replays = CycleEventLog(out / "replays.jsonl")
        replay_arm = spend_book(1.0, meters="search_incurred", metered_on=replays.path)
        with _billing_on(replays, replay_arm):
            emit_replayed_step_tokens(rows[-1].step_tokens, {})
        step = rows[-1].step_tokens[dspy_module.PROGRAM_NODE]
        paid = {
            "score": answered[dspy_module.SCORE_KEY],
            "row_input": answered["step_tokens"][dspy_module.PROGRAM_NODE]["input"],
            "bills": lm_bills(),
            "sent_usd": purse.spent.sent_usd,
            "row_route": [step.model, step.provider],
            "row_usd": step.rate_priced_usd,
            "replay_usd": replay_arm.spent.sent_usd,
        }
        paid["halted"] = [ended(3)[0], len(sends), len(lm_bills())]
        paid["holes"] = [
            ended(1, fail)
            for fail in (
                lm15.TransportError("refused"),
                lm15.BillingError("Insufficient credits", status=402),
                lm15.InvalidRequestError("Your credit balance is too low", status=400),
                lm15.InvalidRequestError("unknown field", status=400),
                lm15.StreamAssemblyError("the reply broke off"),
            )
        ]
        account.api_keys.put("openai", SecretStr("sk-own"))
        dspy_cell(1)
        paid["keys"] = [keys[0], keys[-1]]
    return paid


@pytest.fixture
def dspy_paid(dspy_child: dict[str, Any]) -> dict[str, Any]:
    """`dspy_billed`, as `conftest.py::dspy_child` ran it."""
    paid: dict[str, Any] = dspy_child["spend"]
    return paid


def test_a_dspy_cell_bills_each_lm_call_and_its_row_states_the_price_a_replay_reads(
    dspy_paid: dict[str, Any],
) -> None:
    call_usd = 11 * 1e-6 + 3 * 2e-6
    assert dspy_paid["score"] == 1.0, "a DSPy cell that answered scored another"
    assert dspy_paid["row_input"] == 2 * 11, "a DSPy cell's row lost a call's tokens"
    bills = dspy_paid["bills"][:2]
    assert [(i, o, cost) for i, o, cost, _ in bills] == [(11, 3, None)] * 2, (
        "a student's call left no bill of its own, or one at a cost the engine never reported"
    )
    assert [rated for *_, rated in bills] == pytest.approx([call_usd] * 2), (
        "the engine reports tokens and no cost: each call is priced at our rate"
    )
    assert dspy_paid["sent_usd"] == pytest.approx(2 * call_usd), "the ceiling bound another price"
    assert dspy_paid["row_route"] == ["gpt-x", "openai"], (
        "the ROW names no route its price could be read on"
    )
    assert dspy_paid["row_usd"] == pytest.approx(2 * call_usd), (
        "the ROW states another price: the fitness cost term and a replay's ceiling read it"
    )
    assert dspy_paid["replay_usd"] == pytest.approx(2 * call_usd), (
        "a replayed DSPy cell read as free"
    )


def test_a_dspy_cells_lm_sends_on_the_wallets_key_the_accounts_own_first(
    dspy_paid: dict[str, Any],
) -> None:
    assert dspy_paid["keys"] == [NOT_A_KEY, "sk-own"], (
        "a DSPy LM read the process environment's key, or the box's paid past the account's own"
    )


def test_a_dspy_cell_past_its_bound_halts_and_bills_the_calls_it_made(
    dspy_paid: dict[str, Any],
) -> None:
    # An answered cell first, whose two bills the halted cell's two join.
    halted, sends, bills = dspy_paid["halted"]
    assert halted == "halted", "a cell asking past its bound was not halted"
    assert sends == 2, f"{sends} calls sent under a bound sized on two"
    assert bills == 4, "the calls a halted cell had made went unbilled"


def test_a_dspy_cell_reads_a_providers_failure_as_a_hole_and_ends_on_its_sends_close(
    dspy_paid: dict[str, Any],
) -> None:
    # Refused, out of credit (402, and a 400 saying so), a 400 the close reads as ours, then a
    # status-less failure, which leaves the program typed as its close, never raw.
    assert dspy_paid["holes"] == [
        ["infrastructure", ErrorCategory.CONNECTION, None],
        ["refused", ErrorCategory.PROVIDER_CREDIT, None],
        ["refused", ErrorCategory.PROVIDER_CREDIT, None],
        ["closed", ErrorCategory.CLIENT, 400],
        ["closed", ErrorCategory.UNKNOWN, None],
    ], "a provider's failure scored a cell, or the cell re-read the raw error past its close"


class _AgentCells(NamedTuple):
    agent_cell: Callable[[int], Coroutine[Any, Any, Any]]
    seams: list[Any]
    cut_short: list[bool]
    three_answered: asyncio.Event
    whole: SendBound


@pytest.fixture
def agent_cells(tmp_path: Path, offline: Router) -> _AgentCells:
    """A cell billed send by send through the agent's model seam; its fourth turn hangs while
    `cut_short` holds."""
    from promptpotter.connectors import harbor  # extras: harbor

    wire = _priced_wire(offline)
    jobs = tmp_path / "jobs"
    turns: list[Any] = []
    seams: list[Any] = []
    cut_short = [True]
    three_answered = asyncio.Event()

    async def episode_run(*_args: Any) -> dict[str, Any]:
        seams.append(
            seam := harbor._AgentModel(
                NodeCall(model="gpt-x", provider="openai", max_tokens=100), 1000
            )
        )
        for n in range(4):
            wire.hang = cut_short[0] and n == 3
            turns.append(await seam.call(f"turn {n}"))
            if len(turns) == 3:
                three_answered.set()
        return {"data": {"terminal_node": "agent"}}

    agent = backend_client(
        jobs, execution="in_process", in_process_run=episode_run, holds_own_sends=True
    )
    whole = SendBound(input_tokens=100_000, output_tokens=50_000, usd=0.5)

    async def agent_cell(sample_id: int) -> Any:
        async with CellEnvelope(600.0, attempts=agent.connector.cell_attempts, label="q"):
            return await agent.run_query(
                Sample(id=sample_id, query="q", ground_truth=None),
                PipelineParams(),
                bound=whole,
                pairs={},
                billed=lambda _data: (None, None),
            )

    return _AgentCells(agent_cell, seams, cut_short, three_answered, whole)


@pytest.mark.usefixtures("run_bound")
def test_a_cell_cancelled_mid_episode_reserves_its_bound_and_holds_only_what_is_out(
    tmp_path: Path, agent_cells: _AgentCells
) -> None:
    agent_cell, _, _, three_answered, whole = agent_cells
    turns_ledger = CycleEventLog(tmp_path / "turns.jsonl")
    purse = spend_book(1.0)

    async def cancel_mid_episode() -> None:
        running = asyncio.ensure_future(agent_cell(0))
        await three_answered.wait()
        await asyncio.sleep(0.05)
        running.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await running

    with _billing_on(turns_ledger, purse):
        jumping_clock(cancel_mid_episode())
    cut_bills = _token_bills(turns_ledger)
    assert [(r.node, r.price.read == "unread") for r in cut_bills] == [("agent", False)] * 3 + [
        ("agent", True)
    ], "a turn that answered left no bill, or the one the cancel cut closed at nothing"
    cut_usd = sum(r.price.usd or 0.0 for r in cut_bills)
    assert purse.spent.sent_usd == pytest.approx(cut_usd), (
        "the book read another bill than the turns wrote"
    )
    assert purse.spent.unreported_usd > 0.0, "the turn the cancel cut was counted at nothing"
    assert purse.fits(whole, paid_by="host") == 1, "a cell's bound was not reserved whole"


@pytest.mark.usefixtures("run_bound")
def test_an_episodes_row_counts_the_tokens_its_sends_billed_and_no_reported_price(
    tmp_path: Path, agent_cells: _AgentCells
) -> None:
    agent_cell, seams, cut_short, _, _ = agent_cells
    turns_ledger = CycleEventLog(tmp_path / "turns.jsonl")
    purse = spend_book(1.0)
    cut_short[0] = False
    with _billing_on(turns_ledger, purse):
        jumping_clock(agent_cell(1))
    episode_bills = _token_bills(turns_ledger)
    assert seams[-1].spent.input == sum(r.input_tokens for r in episode_bills), (
        "the cell's row counts other tokens than its sends billed"
    )
    assert seams[-1].cost_usd is None, (
        "sends that reported no cost summed to a REPORTED price: unknown, never a smaller one"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_resume_counts_each_prior_bill_as_its_send_did(tmp_path: Path) -> None:
    # An own key's off the coupon, a kind its meter skips on the box's key.
    prior = CycleEventLog(tmp_path / "prior.jsonl")
    prior_bills: tuple[tuple[TokenUsageKind, KeySource], ...] = (
        ("optimizer", "user"),
        ("bench", "host"),
    )
    for kind, paid_by in prior_bills:
        prior.append(
            sent_call(_charges(), prior.path, 0.02, kind=kind, key_source=paid_by, node=kind)
        )
    resumed = spend_book(1.0, meters="search_incurred", metered_on=prior.path)
    assert (resumed.spent.sent_usd, resumed.coupon_left().usd) == pytest.approx((0.02, 0.98)), (
        "a resume read an own key's bill as the box's, or lost a bill its meter skips"
    )


@pytest.mark.usefixtures("run_bound")
def test_an_agent_whose_sends_died_on_a_5xx_never_measured_the_prompt(offline: Router) -> None:
    from promptpotter.connectors import harbor  # extras: harbor

    wire = _priced_wire(offline)
    wire.down = True

    async def downed_turn() -> Any:
        seam = harbor._AgentModel(NodeCall(model="gpt-x", provider="openai", max_tokens=100), 1000)
        with (
            scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)),
            pytest.raises(FailedSendError),
        ):
            await seam.call("turn")
        return seam

    with scoped(book=spend_book()):
        downed = jumping_clock(downed_turn())
    wire.down = False
    # Read before the trial's result: a send's fault decides alone.
    ended = downed.failure(cast("Any", None))
    assert ended is not None and ended[1] is ErrorCategory.SERVER, (
        f"an episode the provider's 5xx ended scored as the prompt's failure: {ended!r}"
    )


@pytest.mark.usefixtures("run_bound")
def test_an_agents_own_retries_resend_nothing_past_the_one_send_budget(offline: Router) -> None:
    from promptpotter.connectors import harbor  # extras: harbor

    wire = _priced_wire(offline)
    wire.down = True

    async def retried_turn() -> None:
        seam = harbor._AgentModel(NodeCall(model="gpt-x", provider="openai", max_tokens=100), 1000)
        with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
            # terminus-2's `_query_llm` tries a failed query three times.
            for _try in range(3):
                with pytest.raises(FailedSendError):
                    await seam.call("turn")

    with scoped(book=spend_book()):
        offline.llm.sent.clear()
        jumping_clock(retried_turn())
    wire.down = False
    assert len(offline.llm.sent) == SEND_ATTEMPTS, (
        f"{len(offline.llm.sent)} sends: the agent's retries resent past the one budget's "
        f"{SEND_ATTEMPTS}"
    )


def test_a_throttle_stall_gives_back_only_to_the_unit_of_work_that_waited() -> None:
    async def stalled() -> tuple[float, float, float]:
        cell = SendBudget(60.0, attempts=SEND_ATTEMPTS)
        call = SendBudget(60.0, attempts=SEND_ATTEMPTS)
        unbounded = SendBudget(None, attempts=SEND_ATTEMPTS)
        async with cell.clock, call.clock, unbounded.clock:
            with scoped(send_budget=cell):
                with scoped(send_budget=call):
                    report_throttle_stall(5.0)
                report_throttle_stall(2.0)
            with scoped(send_budget=unbounded):
                report_throttle_stall(3.0)
        return cell.given_back, call.given_back, unbounded.given_back

    # A stall extends the clock it held, once; one with no deadline has nothing to extend.
    assert asyncio.run(stalled()) == (2.0, 5.0, 0.0)


# 5. The host coupon


_WEB = "https://accounts.google.com"
_FACE = Budget.amount(settings.HOST_COUPON.usd or 0.0, settings.HOST_COUPON.tokens or 0)
# A remote backend's cells, which go out on the box's keys.
_CELLS = (BackendCells("termnorm", "host", priced=True),)
# Cells no rate bounds: a dollar ceiling on them is refused at the mint.
_UNPRICED_CELLS = (BackendCells("n8n", "host", priced=False),)
_OWN_ONLY = (ProviderSend("openrouter", "user", "OPENROUTER_API_KEY"),)
# A grant set on an account opened before any charge: its coupon draws on the whole bill.
_OPENED = "2000-01-01T00:00:00Z"


def _other(user: User, tenant: str) -> User:
    """*user* as an account of its own in the fact's home."""
    return user.model_copy(update={"user_id": tenant, "tenant_id": tenant})


def _account_stores(
    *,
    issuer: str | None,
    user: User,
    spent: dict[str, Any] | None,
    face: Budget | None = None,
    own_key: str | None = None,
) -> Stores:
    """`issuer` set makes this a WEB identity; the box operator has none and is unmetered. Its
    charges hold what the box's keys *spent* for it."""
    stores = workspace(
        IdentityContext(
            user_id=UserId(user.user_id),
            tenant_id=TenantId(user.tenant_id),
            email="",
            host=issuer is None,
        ),
    )
    stores.users.save(user)
    if face is not None:
        stores.grant.set(face, afresh=False, opened_at=_OPENED)
    if own_key is not None:
        stores.api_keys.put(own_key, SecretStr("sk-own"))
    if spent is not None:
        booked(
            stores.charges,
            Bill(
                hold_id="spent",
                part=0,
                key_source="host",
                price=CallPrice(
                    kind="optimizer",
                    model="gpt-x",
                    provider="openai",
                    read="unread" if spent.get("cost_usd") is None else "reported",
                    usd=spent.get("cost_usd"),
                ),
                tokens=spent["input_tokens"] + spent["output_tokens"],
            ),
        )
    return stores


def _running(stores: Stores, registry: JobRegistry, *, admitted: bool, reserve: Budget) -> None:
    """Another run of the account holding *reserve*, admitted or still at its gate."""
    held = registry.create(
        user_id=str(stores.identity.user_id),
        principal_id=acting_principal(stores.identity).id,
        workspace=stores.campaigns.workspace,
        hop=None,
        holder=CampaignLaunch(dataset_name="d"),
    )
    if admitted:
        _admitted(stores, registry, held.job_id, reserve)
        registry.move(held.job_id, LaunchMove.START)


async def _turn(stores: Stores, _net: Router) -> None:
    async with paid_call(stores=stores, bucket="turn", provider="openrouter"):
        keyed_client("openrouter")


async def _bench(stores: Stores, net: Router) -> None:
    hop = (await asyncio.to_thread(_minted, stores, net)).hop
    await grade_line_bench(stores=stores, at=_at(stores, hop), acting="bench")


_SPENT_THE_COUPON = {
    "model": "openai/gpt-4o",
    "input_tokens": 1_000,
    "output_tokens": 500,
    "cost_usd": _FACE.usd_amount,
}
_UNPRICEABLE = {
    "model": "openai/gpt-oss-20b:nitro",
    "input_tokens": 400_000,
    "output_tokens": 100_000,
}
_UNBOUNDED = (None, None)


@pytest.mark.usefixtures("run_bound")
def test_a_price_off_our_rate_table_is_recorded_beside_spend_never_as_spend(
    tmp_path: Path, offline: Router
) -> None:
    """TWO units, because a price needs a rate on file and a token count never does (decisions.md § 0003)."""
    offline.rates = {
        "openrouter/openai/gpt-4o": {"input_cost_per_token": 1e-6, "output_cost_per_token": 2e-6}
    }
    assert pricing.refresh_rates(force=True).fault is None, "the world's price list was not fetched"
    usage = TokenAccount(input=400_000, output=100_000)
    price = telemetry.call_price(
        "optimizer",
        usage,
        model="openai/gpt-4o",
        provider="openrouter",
        served_by=None,
        cost_usd=None,
        recorded=None,
    )
    bound = tmp_path / "bound.jsonl"
    append_record(
        sent_call(
            _charges(),
            bound,
            price.cost_usd,
            rate_priced_usd=price.rate_priced_usd,
            input_tokens=usage.input,
            output_tokens=usage.output,
        )
    )
    spent = spent_under(_charges(), bound).host
    assert (spent.used_usd, spent.unpriced_tokens) == (0.0, 0), (
        "a price off our rate table was recorded as spend, or its tokens as unpriced"
    )
    assert spent.rate_priced_usd == pytest.approx(400_000 * 1e-6 + 100_000 * 2e-6), (
        "a price off our rate table was not recorded beside spend"
    )


class _Door(NamedTuple):
    """One paid door's admission on one account: what it admits (or the refusal it raises) and the
    coupon's reserve for it."""

    admits: tuple[float | None, int | None] | type[Exception]
    reserves: tuple[float | None, float | None] | None = None
    issuer: Any = None
    face: Budget | None = None
    # `None`: a backend's cells.
    sends: tuple[Send, ...] | None = None
    declared: float | None = None
    running: dict[str, Any] | None = None
    spent: dict[str, Any] | None = None
    # `None`: a launch.
    paid: Callable[[Stores, Router], Coroutine[Any, Any, None]] | None = None


def _doors() -> tuple[_Door, ...]:
    """The coupon bounds only what the box's keys pay."""
    full = Budget(usd=_FACE.usd, tokens=_FACE.tokens)
    hand_set = Budget(usd=50.0, tokens=50_000)
    unadmitted = {"admitted": False, "reserve": Budget()}
    return (
        # A hand-set grant of the default face: off the free tier, whose ceiling binds below.
        _Door(_UNBOUNDED, (0.30, _FACE.tokens), _WEB, full),
        # A USD ceiling holds no tokens: every send under it is priced, so the dollars bound it.
        _Door((0.15, None), (0.30, None), _WEB, full, declared=0.15),
        _Door(HostAllowanceExhaustedError, issuer=_WEB, face=full, declared=10.0),
        # The free tier's ceiling bounds what a launch holds, a lift's included (bl2.B5).
        _Door((0.03, None), (0.06, None), _WEB),
        # A run none of whose sends the box's keys pay is refused nothing and reserves nothing.
        _Door((10.0, None), (0.0, 0), _WEB, sends=_OWN_ONLY, declared=10.0),
        _Door(_UNBOUNDED, (0.0, 0), _WEB, sends=_OWN_ONLY, running=unadmitted),
        _Door(
            HostAllowanceExhaustedError,
            issuer=_WEB,
            running={"admitted": True, "reserve": full},
        ),
        _Door(QuotaExceededError, issuer=_WEB, running=unadmitted),
        _Door(
            _UNBOUNDED,
            (settings.UNPRICED_GRACE_USD, _FACE.token_amount - 500_000),
            _WEB,
            full,
            spent=_UNPRICEABLE,
        ),
        _Door(_UNBOUNDED, _UNBOUNDED),
        _Door((10.0, None), (20.0, None), _WEB, hand_set, declared=10.0),
        _Door(HostAllowanceExhaustedError, issuer=_WEB, spent=_SPENT_THE_COUPON),
        _Door(_UNBOUNDED, (0, 0), _WEB, sends=_OWN_ONLY, spent=_SPENT_THE_COUPON),
        # A provider no key pays is refused first, on any account, before anything is held.
        _Door(NoApiKeyError, sends=(*_CELLS, ProviderSend("groq", None, "GROQ_API_KEY"))),
        # Cells no rate bounds: refused under the run's dollar cap or the coupon's, never in tokens.
        _Door(BudgetUnenforceableError, sends=_UNPRICED_CELLS, declared=10.0),
        _Door(BudgetUnenforceableError, issuer=_WEB, sends=_UNPRICED_CELLS),
        _Door(_UNBOUNDED, _UNBOUNDED, sends=_UNPRICED_CELLS),
        # An own key frees its provider's sends, never a backend's cells.
        _Door(
            HostAllowanceExhaustedError,
            issuer=_WEB,
            sends=(*_CELLS, *_OWN_ONLY),
            spent=_SPENT_THE_COUPON,
        ),
        *(
            _Door(HostAllowanceExhaustedError, issuer=_WEB, spent=_SPENT_THE_COUPON, paid=paid)
            for paid in (_turn, _bench)
        ),
    )


def _launch(
    door: _Door, user: User, stores: Stores, registry: JobRegistry
) -> tuple[Budget, Budget]:
    declared = Budget() if door.declared is None else Budget(usd=door.declared)
    sends = _CELLS if door.sends is None else door.sends
    return _launch_admitted(stores, registry, user, "job-a", declared, sends=sends)


def _launch_admitted(
    stores: Stores,
    registry: JobRegistry,
    user: User,
    job_id: str,
    declared: Budget,
    *,
    campaign_id: str | None = None,
    sends: tuple[Send, ...] = _CELLS,
) -> tuple[Budget, Budget]:
    """*job_id*'s launch admitted against its account's wallet, as `admit` admits it: the budget,
    then what the coupon reserves for it."""
    wallet = read_account_wallet(
        stores=stores,
        money=stores.charges.money(),
        running=registry.list_holding_spend(user_id=user.user_id),
        excluding_job_id=job_id,
        excluding_campaign=campaign_id,
    )
    refusing = registry.get(job_id)
    return launch_admitted(wallet, declared, sends, tier=tier_ceiling(stores), refusing=refusing)


@pytest.mark.usefixtures("run_bound")
def test_every_paid_door_admits_its_declared_ceiling_and_holds_what_the_coupon_has_left(
    tmp_path: Path, offline: Router
) -> None:
    for n, door in enumerate(_doors()):
        # A home per door, as an install is, so no door reads another's jobs or spend.
        with pytest.MonkeyPatch.context() as home:
            home.setenv("PROMPTPOTTER_HOME", str(tmp_path / f"door-{n}"))
            user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
            stores = _account_stores(
                issuer=door.issuer, user=user, spent=door.spent, face=door.face
            )
            registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
            if door.running is not None:
                _running(stores, registry, **door.running)

            if isinstance(door.admits, type):
                with pytest.raises(door.admits) as refused:
                    if door.paid is None:
                        _launch(door, user, stores, registry)
                    else:
                        asyncio.run(door.paid(stores, offline))
                # The refusal names the ceiling that binds: only the run's own is the run's to drop.
                if isinstance(refused.value, BudgetUnenforceableError):
                    binds = refused.value.details["binds"]
                    assert binds == ("allowance" if door.issuer else "run"), (
                        f"door {n}: names {binds}"
                    )
                continue
            knocked, reserve = _launch(door, user, stores, registry)
            assert (knocked.usd, knocked.tokens) == door.admits, (
                f"door {n}: a launch was admitted under another ceiling than its campaign declared"
            )
            assert (reserve.usd, reserve.tokens) == pytest.approx(door.reserves), (
                f"door {n}: the coupon held back another amount than it has left for the run"
            )


@pytest.mark.usefixtures("run_bound")
def test_a_cycle_retaken_after_a_killed_bench_pass_closes_its_dead_bracket(
    offline: Router,
) -> None:
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
    killed = _account_stores(issuer=_WEB, user=user, spent=None)
    held = _minted(killed, offline).hop
    CycleEventLog.open(CycleDir(killed.campaigns.cycle_dir(held))).append(
        PhaseRecord(phase=CampaignPhase.BENCH, step="enter")
    )

    async def _retaken() -> bool:
        async with paid_pass(
            stores=killed,
            pass_kind=MeasurementRole.BENCH,
            at=_at(killed, held),
            declared=Budget(),
            sends=_CELLS,
        ):
            return live_cycle_run(killed, held).pass_open

    assert not asyncio.run(_retaken()), (
        "a cycle retaken after a killed bench pass read the dead bracket as a pass in flight"
    )


@pytest.mark.usefixtures("run_bound")
def test_an_accounts_own_key_wins_and_the_boxs_key_sends_only_on_a_live_coupon(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    # Per provider; the box's refusal names the provider an own key would free.
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
    spent_out = _account_stores(
        issuer=_WEB, user=user, spent=_SPENT_THE_COUPON, own_key="openrouter"
    )
    own = paying_key(spent_out.api_keys.load(), "openrouter")
    assert own is not None and (own.paid_by, own.secret.get_secret_value()) == ("user", "sk-own"), (
        "an account's own key lost to the box's"
    )
    asyncio.run(_turn(spent_out, offline))

    async def _box_paid() -> None:
        async with paid_call(stores=spent_out, bucket="turn", provider="openai"):
            keyed_client("openai")

    with pytest.raises(HostAllowanceExhaustedError) as box_paid:
        asyncio.run(_box_paid())
    assert (box_paid.value.details["reason"], box_paid.value.details["provider"]) == (
        LaunchRefusalReason.USED_UP,
        "openai",
    ), "a send past the coupon was refused for another cause, or named no provider to key"
    booked(
        spent_out.charges,
        Bill(
            hold_id="own",
            part=0,
            key_source="user",
            price=CallPrice(
                kind="optimizer", model="gpt-x", provider="openrouter", read="reported", usd=5.0
            ),
            tokens=9_000_000,
        ),
    )
    wallet = account_wallet(spent_out)
    assert (wallet.headroom.usd, wallet.state) == (0.0, AllowanceState.USED_UP), (
        "the coupon read another remainder than the box's keys left it"
    )
    status = coupon_status(spent_out)
    assert status.own_key_spend.bill == "$5.00", "the own key's spend went unread"
    payers = {route.provider: route.payer for route in status.routes}
    assert (payers["openrouter"], payers["openai"]) == ("user", "host"), (
        "the served payer of a provider is not the one its sends go out on"
    )
    fresh = _account_stores(issuer=_WEB, user=_other(user, "fresh"), spent=None)
    with monkeypatch.context() as patched:
        patched.setattr(settings, "GROQ_API_KEY", SecretStr(""))
        assert provider_send(fresh.api_keys.load(), "groq").payer is None, (
            "a provider no key holds read as paid"
        )


def test_a_cell_keying_its_own_sends_is_paid_as_its_providers_keys_pay() -> None:
    # A spent coupon and an own openrouter key: a library's cells on it reserve no coupon.
    user = User(user_id="sub-7", tenant_id="sub-7", created_at="2026-01-01")
    stores = _account_stores(issuer=_WEB, user=user, spent=_SPENT_THE_COUPON, own_key="openrouter")
    remote = connectors.CONNECTORS.get("termnorm")
    library = dataclasses.replace(remote, holds_own_sends=True, model_names_provider=True)
    table: list[tuple[Connector, list[str | None], str]] = [
        (library, ["openrouter/x"], "user"),
        (library, ["openrouter/x", "openai/y"], "host"),
        (library, [None], "host"),
        (library, [], "host"),
        (remote, ["openrouter/x"], "host"),
    ]
    for connector, models, payer in table:
        config = defaulted_config(
            {"pipeline_overlay": {f"n{i}": {"model": m} for i, m in enumerate(models)}}
        )
        cells, *_ = sends_on(stores, config, connector)
        assert (cells.payer, sends_draw_coupon((cells,))) == (payer, payer == "host"), (
            f"{models} on a {'library' if connector.holds_own_sends else 'remote'} backend "
            f"was planned as paid by {cells.payer}"
        )


# One bill, read by each coupon the host sets over it in turn.
def test_a_coupon_the_host_sets_is_served_and_afresh_draws_from_now_leaving_the_bill_whole() -> (
    None
):
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01T00:00:00Z")
    stores = _account_stores(issuer=_WEB, user=user, spent=_SPENT_THE_COUPON)
    projects = fact_root().projects_root
    bill = stores.charges.path.read_bytes()
    lifetime = coupon_status(stores).host_key_spend
    assert coupon_status(stores).used_share == 1.0, "the box's default coupon was not drawn whole"
    set_coupon(projects, "sub-9", Budget(usd=2 * _FACE.usd_amount), afresh=False)
    assert coupon_status(stores).used_share == pytest.approx(0.5), (
        "a coupon set over the bill read another draw than the bill since the account opened"
    )
    set_coupon(projects, "sub-9", Budget(usd=_FACE.usd_amount), afresh=True)
    fresh = coupon_status(stores)
    assert (fresh.used_share, account_wallet(stores).state) == (0.0, AllowanceState.OPEN), (
        "a coupon started afresh still drew what was charged before it"
    )
    assert (fresh.host_key_spend, stores.charges.path.read_bytes()) == (lifetime, bill), (
        "a start afresh moved the bill or the account's lifetime spend"
    )
    set_coupon(projects, "sub-9", Budget(usd=_FACE.usd_amount / 2), afresh=False)
    assert coupon_status(stores).used_share == 0.0, "a new face undid the start afresh"
    with pytest.raises(NotFoundError):
        set_coupon(projects, "sub-0", Budget(usd=1.0), afresh=False)


# A coupon's window sums on from its last read (`account_spend.py::_Bills.billed_since`).
def test_a_bill_landing_between_two_coupon_reads_is_drawn_once() -> None:
    user = User(user_id="sub-8", tenant_id="sub-8", created_at="2026-01-01T00:00:00Z")
    stores = _account_stores(issuer=_WEB, user=user, spent=_SPENT_THE_COUPON)
    set_coupon(fact_root().projects_root, "sub-8", Budget(usd=_FACE.usd_amount), afresh=True)
    assert coupon_status(stores).used_share == 0.0, "a coupon started afresh drew the old bill"
    quarter = Budget(usd=_FACE.usd_amount / 4, tokens=0)
    late = Hold(
        hold_id="late",
        on="account",
        parent=None,
        key_source="host",
        bound=quarter,
        resource="backend",
        node="cell",
        ledger="late.jsonl",
    )
    booked(stores.charges, late, _bill("late", quarter.usd_amount))
    for read in ("first", "second"):
        assert coupon_status(stores).used_share == pytest.approx(0.25), (
            f"the {read} read after a bill landed drew it other than once"
        )


def test_a_grant_file_without_its_start_does_not_load() -> None:
    # Read as granted this instant, it would never age: the coupon would draw nothing it was charged.
    stores = workspace()
    stores.grant.path.parent.mkdir(parents=True, exist_ok=True)
    stores.grant.path.write_text(json.dumps({"face": {"usd": 1.0}}), encoding="utf-8")
    with pytest.raises(FileUnreadableError):
        stores.grant.load()


@pytest.mark.usefixtures("run_bound")
def test_a_reserve_its_ceiling_sized_halts_the_run_on_that_ceiling_never_the_allowance() -> None:
    # `money_admit.py::_reserve` holds twice a $0.03 ceiling: sends its meter skips drew it, not
    # the face.
    send = SendBound(input_tokens=1, output_tokens=1, usd=0.04)
    for reserve, stop in ((0.06, StopReason.SPEND_BUDGET), (0.05, StopReason.HOST_ALLOWANCE)):
        book = spend_book(0.03, usd_reserve=reserve, meters="search_incurred")
        book.hold(send, _BENCH, what="b", paid_by="host", ledger="b")
        with pytest.raises(SendRefusedError) as past:
            book.hold(send, _BENCH, what="b", paid_by="host", ledger="b")
        assert run_end(past.value).reason is stop, (
            f"a run past a ${reserve} reserve of a $0.03 ceiling halted as another stop"
        )


@pytest.mark.usefixtures("run_bound")
def test_in_flight_the_reserve_binds_only_a_send_on_the_boxs_key() -> None:
    book = spend_book(None, usd_reserve=0.05)
    send = SendBound(input_tokens=1, output_tokens=1, usd=0.04)
    _drawn(book, 1.0, key_source="user", priced=True)
    assert book.exhausted() is None, "a run spending its own key stopped at the host's coupon"
    book.hold(send, _OPTIMIZER, what="o", paid_by="host", ledger="o")
    with pytest.raises(HostAllowanceExhaustedError) as past:
        book.hold(send, _OPTIMIZER, what="o", paid_by="host", ledger="o")
    assert run_end(past.value).reason is StopReason.HOST_ALLOWANCE, (
        "a run stopped past the coupon read as another stop"
    )
    book.hold(send, _OPTIMIZER, what="o", paid_by="user", ledger="o")


@pytest.mark.usefixtures("run_bound")
def test_a_compare_arms_uncounted_bench_sends_still_draw_the_coupons_reserve(
    tmp_path: Path,
) -> None:
    send = SendBound(input_tokens=1, output_tokens=1, usd=0.04)
    compared = CycleEventLog(tmp_path / "compared.jsonl")
    compared.append(sent_call(_charges(), compared.path, 0.03, kind="bench"))
    graded = spend_book(None, usd_reserve=0.05, meters="search_incurred", metered_on=compared.path)
    with pytest.raises(HostAllowanceExhaustedError):
        graded.hold(send, _BENCH, what="b", paid_by="host", ledger="b")
    with pytest.raises(SendRefusedError) as unpriced:
        graded.hold(
            SendBound(input_tokens=1, output_tokens=1, usd=None),
            CallLabel("d", "diagnostic"),
            what="d",
            paid_by="host",
            ledger="d",
        )
    assert unpriced.value.category is ErrorCategory.NO_RATE, "an unpriced bench send went out"


@pytest.mark.usefixtures("run_bound")
def test_the_free_tier_holds_an_ungranted_web_account_and_no_other() -> None:
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
    hand_set = Budget(usd=50.0, tokens=50_000)
    for n, (issuer, face, on_tier) in enumerate(
        ((_WEB, None, True), (None, None, False), (_WEB, hand_set, False))
    ):
        stores = _account_stores(
            issuer=issuer, user=_other(user, f"tier-{n}"), spent=None, face=face
        )
        assert free_tier.on_free_tier(stores) is on_tier, (
            f"account {n} sits on the wrong side of the tier"
        )


class _FreeFence(NamedTuple):
    boxed: free_tier.FreeFence
    keyed: free_tier.FreeFence
    oss: str
    config: CampaignConfig
    schema: PipelineSchema
    layered: CampaignConfig


@pytest.fixture
def free_fence() -> _FreeFence:
    """A web account's fence on the box's keys and on its own key, and a check-in laid under it."""
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
    boxed = free_tier.free_fence(
        _account_stores(issuer=_WEB, user=_other(user, "boxed"), spent=None),
        connectors.CONNECTORS.get("termnorm"),
    )
    keyed = free_tier.free_fence(
        _account_stores(issuer=_WEB, user=_other(user, "keyed"), spent=None, own_key="openrouter"),
        connectors.CONNECTORS.get("termnorm"),
    )
    assert boxed is not None and keyed is not None and boxed.task and keyed.task, (
        "a backend's cells, paid by the box whatever the account holds, left the tier's fence"
    )
    oss = "openai/gpt-oss-20b:nitro"
    config = _budgeted(Budget(usd=UNBOUNDED))
    schema = parse_pipeline_response(
        {
            "nodes": {
                "llm_only": {
                    "config": {"model": oss},
                    "optimizer": {
                        "param_keys": ["reasoning_effort"],
                        "observation_mappings": [{"pipeline_key": "answer", "is_llm": True}],
                    },
                }
            },
            "pipelines": {"default": ["llm_only"]},
        }
    )
    layered = config.overlaid(*free_tier.free_tier_layers(schema, boxed))
    return _FreeFence(boxed, keyed, oss, config, schema, layered)


@pytest.mark.usefixtures("run_bound", "offline")
def test_the_tier_fences_a_provider_only_where_the_boxs_key_pays_it(
    free_fence: _FreeFence,
) -> None:
    boxed, keyed, _, _, _, _ = free_fence
    assert "openrouter" in boxed.providers and "openrouter" not in keyed.providers, (
        "the tier fenced a provider the account's own key pays, or freed one the box pays"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_dollar_ceiling_admits_only_a_route_a_rate_prices(offline: Router) -> None:
    offline.rates = {"openai/dear": {"input_cost_per_token": 5e-8, "output_cost_per_token": 6e-7}}
    assert pricing.refresh_rates(force=True).fault is None, "the world's price list was not fetched"
    assert (pricing.route_priced("x", "openai"), pricing.route_priced("dear", "openai")) == (
        False,
        True,
    ), "a dollar ceiling would admit a route no rate prices"


@pytest.mark.usefixtures("run_bound")
def test_a_free_check_in_measures_on_twenty_cells_at_its_models_lowest_rung(
    free_fence: _FreeFence,
) -> None:
    boxed, _, _, _, schema, layered = free_fence
    assert (
        layered.sp_budget_origin,
        layered.optimization.nodes["adaptive_queue"].config["sp_budget_round"],
        free_tier.free_tier_overlay(layered, schema, boxed),
    ) == (20, 20, {"llm_only": {"reasoning_effort": "low"}}), (
        "a free check-in measured on more cells, or launched above its model's lowest rung"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_searched_model_axis_offers_and_starts_the_tiers_models_alone(
    free_fence: _FreeFence,
) -> None:
    boxed, _, oss, config, _, _ = free_fence
    searched = parse_pipeline_response(
        {
            "nodes": {
                "llm_only": {
                    "config": {"model": oss},
                    "optimizer": {
                        "param_keys": ["model", "reasoning_effort"],
                        "observation_mappings": [{"pipeline_key": "answer", "is_llm": True}],
                    },
                }
            },
            "pipelines": {"default": ["llm_only"]},
            "available_models": ["openai/dear", *free_tier.free_tier(fact_root()).task_models],
        }
    )
    tiered = config.overlaid(*free_tier.free_tier_layers(searched, boxed))
    offered = searched.narrow(tiered.optimizer_narrowing)
    llm_only = offered.get_node("llm_only")
    assert llm_only is not None and offered.model_options(llm_only) == list(
        free_tier.free_tier(fact_root()).task_models
    ), "a free check-in offers a model the tier does not list"
    launched = PipelineParams.model_validate({"steps": ["llm_only"], "llm_only": {"model": oss}})
    refused_models = [
        what
        for run in (config, tiered)
        for what in free_tier.outside_free_tier(
            select_optimizer(run.optimization, fact_root()).model_calls(run.judges),
            launched,
            searched.narrow(run.optimizer_narrowing),
            boxed,
        )
        if what.startswith("the task model")
    ]
    assert refused_models == ["the task model openai/dear"], (
        "Start refused a model the free check-in offered, or ran one the tier does not list"
    )


@pytest.mark.usefixtures("run_bound", "offline")
def test_start_refuses_on_the_free_tier_what_its_fence_leaves_outside(
    free_fence: _FreeFence,
) -> None:
    boxed, keyed, oss, config, schema, layered = free_fence

    def optimizer_on(effort: str) -> CampaignConfig:
        luna = {"model": "openai/gpt-6-luna", "reasoning_effort": effort}
        overlay = {"optimization": {"nodes": {"l1_generate": {"config": luna}}}}
        return layered.overlaid(Layer("campaign", overlay))

    for run, effort, steps, fence, outside in (
        (layered, "low", ["llm_only"], boxed, 0),
        (layered, "none", ["llm_only"], boxed, 1),
        # The axis left open: the optimizer could search any rung, so Start refuses it.
        (config, "low", ["llm_only"], boxed, 1),
        (layered, "low", ["web_search", "llm_only"], boxed, 1),
        (optimizer_on("medium"), "low", ["llm_only"], boxed, 0),
        (optimizer_on("high"), "low", ["llm_only"], boxed, 1),
        (optimizer_on("high"), "low", ["llm_only"], keyed, 0),
        (layered, "none", ["llm_only"], keyed, 1),
    ):
        params = {"steps": steps, "llm_only": {"model": oss, "reasoning_effort": effort}}
        off = free_tier.outside_free_tier(
            select_optimizer(run.optimization, fact_root()).model_calls(run.judges),
            PipelineParams.model_validate(params),
            schema.narrow(run.optimizer_narrowing),
            fence,
        )
        assert len(off) == outside, f"Start ran {off or params} on the free tier, or refused it"
    assert isinstance(free_tier.outside_free_tier_refusal(off, fence.tier), PayloadInvalidError)


@pytest.mark.usefixtures("run_bound")
def test_a_later_layer_naming_another_model_drops_the_earlier_layers_route() -> None:
    routed: dict[str, object] = {
        "pipeline_overlay": {"llm_only": {"model": "a/x", "route_order": ["Groq"]}}
    }
    later = {"pipeline_overlay": {"llm_only": {"model": "b/y"}}}
    moved = fold_layers(CAMPAIGN_RULE, [Layer("dataset", routed), Layer("campaign", later)])
    assert moved.document["pipeline_overlay"] == {"llm_only": {"model": "b/y"}}, (
        "a campaign layer moved the model under a route naming the old model's hosts"
    )


@pytest.mark.usefixtures("run_bound", "offline")
def test_the_fence_walks_every_call_a_run_sends_a_judges_model_included(
    free_fence: _FreeFence,
) -> None:
    boxed, _, oss, _, schema, layered = free_fence
    judge = {
        "name": "j",
        "stages": [
            {"role": "grade", "model": "openai/dear", "provider": "openrouter", "temperature": 0.0}
        ],
    }
    judged = layered.overlaid(Layer("campaign", {"judges": {"j": judge}}))
    tiered_params = PipelineParams.model_validate(
        {"steps": ["llm_only"], "llm_only": {"model": oss, "reasoning_effort": "low"}}
    )
    calls = select_optimizer(judged.optimization, fact_root()).model_calls(judged.judges)
    space = schema.narrow(judged.optimizer_narrowing)
    assert free_tier.outside_free_tier(calls, tiered_params, space, boxed) == [
        "the judge model openai/dear"
    ], "a judge on a model the tier does not list ran free"


@pytest.mark.usefixtures("run_bound")
def test_a_paid_verb_never_bills_a_cycle_its_producer_still_holds(offline: Router) -> None:
    operator = User(user_id="op", tenant_id="op", created_at="")
    held_stores = _account_stores(issuer=None, user=operator, spent=None)
    held = _minted(held_stores, offline).hop
    cycle_dir = held_stores.campaigns.cycle_dir(held)
    hold_cycle(cycle_dir)

    async def bill_held() -> None:
        async with paid_pass(
            stores=held_stores,
            pass_kind=MeasurementRole.BENCH,
            at=_at(held_stores, held),
            declared=Budget(),
            sends=_CELLS,
        ):
            pass

    with pytest.raises(CycleBusyError):
        asyncio.run(bill_held())
    CycleEventLog.open(CycleDir(cycle_dir)).append(
        RunPhaseRecord.stop(StopReason.PAUSED, cause=PauseCause.INTERRUPT)
    )
    with pytest.raises(CycleBusyError):
        asyncio.run(bill_held())
    release_cycle(cycle_dir)
    asyncio.run(bill_held())


def _web_account(sub: str) -> Stores:
    return workspace(
        IdentityContext(
            user_id=UserId(sub),
            tenant_id=TenantId(sub),
            claims={},
            capabilities=frozenset({"campaign.create"}),
        ),
    )


@pytest.mark.usefixtures("run_bound")
def test_a_scoring_pass_holds_a_slot_and_its_reservation_against_a_launch_beside_it() -> None:
    passing = _web_account("sub-8")
    passing.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    payer = account_of(passing)
    slots = JobRegistry.attach(passing.jobs_dir)

    def launch_beside() -> Budget:
        launch = slots.request_slot(
            user_id="sub-8",
            principal_id="sub-8",
            workspace=passing.campaigns.workspace,
            holder=CampaignLaunch("ds1"),
        )
        try:
            return _launch_admitted(passing, slots, payer, launch.job_id, Budget())[1]
        finally:
            slots.release(launch.job_id)

    async def pass_beside() -> None:
        async with paid_pass(
            stores=passing,
            pass_kind=MeasurementRole.VERIFY,
            at=None,
            declared=Budget(),
            sends=_CELLS,
        ) as pass_book:
            assert pass_book.reserve.usd == pytest.approx(1.0), (
                "a pass declared nothing and did not hold the coupon's headroom"
            )
            assert pass_book.allotment.usd is None, "a pass that declared nothing took a ceiling"
            assert (
                len(machine_status(slots, identity=passing.identity, account_limit=1).running) == 1
            ), "a paid pass ran beside the machine's slot count"
            with pytest.raises(HostAllowanceExhaustedError):
                await asyncio.to_thread(launch_beside)

    asyncio.run(pass_beside())
    assert not machine_status(slots, identity=passing.identity, account_limit=1).running, (
        "a pass kept its slot past its exit"
    )
    assert launch_beside().usd == pytest.approx(1.0), "the pass kept its reservation past its exit"


# The uncap arms over the round cap and token ceiling the changes before it moved.
@pytest.mark.usefixtures("run_bound")
def test_a_budget_change_leaves_the_axis_it_did_not_touch_alone(offline: Router) -> None:
    metered = _web_account("sub-9")
    minted = _minted(metered, offline)
    hop, campaign = minted.hop, minted.campaign
    assert campaign is not None, "a minted session names its campaign"
    registry = JobRegistry(metered.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="sub-9",
        principal_id="sub-9",
        workspace=metered.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=hop,
    )
    assert job.holds_slot, "an empty box must hand out a slot, not a place in line"
    _admitted(metered, registry, job.job_id, Budget(usd=0.30, tokens=5_000_000))
    claimed(metered, hop, job.job_id, Budget(usd=0.15, tokens=2_500_000))
    dispatcher = CommandDispatcher(metered, registry)
    _change_run_limits(dispatcher, hop, Budget(rounds=3))
    _change_run_limits(dispatcher, hop, Budget(tokens=1_000))
    held = registry.get(job.job_id)
    assert held is not None and _reserve_of(metered, job.job_id) == Budget(
        usd=0.30, tokens=2_000
    ), (
        "the untouched USD reservation was released, or the token one did not move with its "
        "ceiling: as much again for the calls out"
    )
    assert _share_of(metered, held) == Budget(usd=0.15, tokens=1_000), (
        "the moved token ceiling was not re-shared, or the untouched USD share moved with it"
    )
    standing = metered.campaigns.read_standing_budget(hop)
    assert standing.budget == Budget(rounds=3), (
        "the standing record is written WHOLE: a spend move must carry the round cap it did not touch"
    )
    assert metered.campaigns.read_campaign_ceiling(campaign) == Budget(tokens=1_000), (
        "a money ceiling landed on one cycle, not the campaign every cycle shares"
    )
    # An UNCAP lifts the campaign's ceiling; the account still binds it through the reservation.
    armed = _change_run_limits(dispatcher, hop, Budget(usd=UNBOUNDED))
    assert armed == Budget(usd=UNBOUNDED, tokens=1_000, rounds=3), (
        "the armed ceiling is not what a stop fires at: the campaign's money and the cycle's own"
    )
    lifted, held = (
        metered.campaigns.read_campaign_ceiling(campaign),
        registry.get(job.job_id),
    )
    assert lifted == Budget(usd=UNBOUNDED, tokens=1_000), (
        "an uncapped campaign ceiling was stored as the account's headroom"
    )
    assert held is not None and _share_of(metered, held).usd is None, (
        "an uncap became a bounded share"
    )
    assert _reserve_of(metered, job.job_id).usd is not None, (
        "an uncap left the account nothing held back for the run"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_set_limits_moves_its_ceiling_claims_and_reserve_in_one_book_write_and_no_ledger(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    stores = _web_account("sub-9")
    stores.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    hop = _minted(stores, offline).hop
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="sub-9",
        principal_id="sub-9",
        workspace=stores.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=hop,
    )
    _admitted(stores, registry, job.job_id, Budget(usd=0.30))
    claimed(stores, hop, job.job_id, Budget(usd=0.30))
    appended, append = [], Log.append

    def counted(log: Log[Any], *rows: Any, **kwargs: Any) -> Any:
        appended.append((log.path, len(rows)))
        return append(log, *rows, **kwargs)

    with monkeypatch.context() as spying:
        spying.setattr(Log, "append", counted)
        change_budget(
            Budget(usd=0.5), stores=stores, job_registry=registry, at=_at(stores, hop), sends=_CELLS
        )
    assert appended == [(stores.charges.path, 3)], (
        f"a set-limits wrote {appended}: its ceiling, its claim and its reserve, one write apart"
    )
    assert _share_of(stores, job).usd == pytest.approx(0.5), "vacuous: the claim never moved"


@pytest.mark.usefixtures("run_bound")
def test_arms_asked_in_one_tick_are_admitted_whatever_order_their_ids_draw(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # One tick ranks its jobs by their random ids; an arm admitted before an earlier-ranked
    # sibling still asked reads it contending, and refuses the whole act.
    host = _web_account("sub-arms")
    host.grant.set(Budget(usd=10.0), afresh=False, opened_at=_OPENED)
    monkeypatch.setattr(registry_mod, "utcnow_iso", lambda: _OPENED)
    admitted = admit_arms(
        [(Budget(usd=0.1), _CELLS)] * 6,
        stores=host,
        job_registry=JobRegistry.attach(host.jobs_dir),
        holder=EmbeddedRun("ds1"),
    )
    assert all(arm.granted.admitted.usd == pytest.approx(0.1) for arm in admitted), (
        "an arm was admitted at another arm's budget"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_moved_ceiling_counts_every_cycles_spend_against_the_campaign_once(
    tmp_path: Path, offline: Router
) -> None:
    # A fork's walked prefix not twice, and what the parent billed past the cut counts too.
    forker = _web_account("sub-7")
    root, fork = _line(World(forker, offline, tmp_path / "forker"), 1)

    def bill(at: CycleHop, usd: float) -> None:
        with scoped(account=forker):
            ledger = CycleEventLog.open(CycleDir(forker.campaigns.cycle_dir(at)))
            _pay(ledger, usd, input_tokens=1_000, output_tokens=0)

    bill(root, 0.2)
    bill(fork, 0.3)
    registry = JobRegistry(forker.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="sub-7",
        principal_id="sub-7",
        workspace=forker.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=fork,
    )
    _admitted(forker, registry, job.job_id, Budget(usd=0.8))
    claimed(forker, fork, job.job_id, Budget(usd=0.8))
    forker.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    allowance = account_of(forker)
    # A changed ceiling is admitted as a launch is: dollars its cells cannot be held to refuse.
    with pytest.raises(BudgetUnenforceableError):
        change_budget(
            Budget(usd=5.0),
            stores=forker,
            job_registry=registry,
            at=_at(forker, fork),
            sends=_UNPRICED_CELLS,
        )
    at = _at(forker, fork)
    change_budget(Budget(usd=5.0), stores=forker, job_registry=registry, at=at, sends=_CELLS)
    caps = forker.campaigns.read_campaign_ceiling(at.campaign)
    _, relaunched = _launch_admitted(
        forker, registry, allowance, job.job_id, Budget(), campaign_id=fork.campaign_id
    )
    assert caps.usd == pytest.approx(1.0), (
        "$1.00 allowance, $0.50 of it the campaign's own: its ceiling is the whole $1.00, which "
        "already counts that $0.50 — not $1.10 off a fork prefix counted twice"
    )
    assert relaunched.usd == _reserve_of(forker, job.job_id).usd == pytest.approx(0.5), (
        "the reservation held past the $0.50 the coupon has left"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_clamped_spend_cap_reads_asked_armed_and_the_campaigns_own_spend(
    tmp_path: Path, offline: Router
) -> None:
    # A cap read against another book than its own, or a clamp nobody hears of, misleads a spend.
    clamped = _web_account("sub-6")
    root, sibling = _line(World(clamped, offline, tmp_path / "clamped"), 1)
    for at, usd in ((root, 0.2), (sibling, 0.3)):
        with scoped(account=clamped):
            ledger = CycleEventLog.open(CycleDir(clamped.campaigns.cycle_dir(at)))
            _pay(ledger, usd, input_tokens=1_000, output_tokens=0)
    registry = JobRegistry(clamped.jobs_dir, capacity=lambda _live: 1)
    clamped.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    dispatcher = CommandDispatcher(clamped, registry)
    armed = _change_run_limits(dispatcher, sibling, Budget(usd=5.0))
    assert armed.usd == pytest.approx(1.0), "a $5 ask past the $1 allowance was not clamped"
    spend = next(cap for cap in current_caps(clamped, sibling).caps if cap.axis == "usd")
    assert spend.asked == pytest.approx(5.0) and spend.clamped_by == "allowance", (
        "the clamp of a $5 ask to the $1 allowance went unsaid"
    )
    assert spend.used == pytest.approx(0.5) and spend.fill == pytest.approx(0.5), (
        "the campaign's cap was read against one cycle's spend, not the campaign's $0.50"
    )


@pytest.mark.usefixtures("run_bound")
def test_the_served_spend_cap_reads_the_count_its_books_stop_reads(offline: Router) -> None:
    # A cap served short of its book's count halts a run on money no door showed.
    stores = _web_account("sub-9")
    hop = _minted(stores, offline).hop
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    with scoped(account=stores):
        _pay(ledger, 0.2, input_tokens=1_000, output_tokens=0)
    # A cell under its run's job billed with no price: its bound stays held.
    job, cell, bound = uuid.uuid4().hex, uuid.uuid4().hex, Budget(usd=0.3, tokens=0)
    for record in (
        Hold(
            hold_id=job,
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=1.0, tokens=0),
            resource=None,
            node=None,
            ledger=None,
        ),
        Hold(
            hold_id=cell,
            on="account",
            parent=job,
            key_source="host",
            bound=bound,
            resource="backend",
            node="cell",
            ledger=stores.charges.held_on(ledger.path),
        ),
        _bill(cell, None),
        Release(hold_id=job),
    ):
        booked(stores.charges, record)
    book = SpendBook(
        declared=Budget(),
        share=Budget(usd=0.5),
        charges=stores.charges,
        hold_id=job,
        headroom=Budget(),
        metered_on=ledger.path,
        meters=ceiling_meter(_at(stores, hop).campaign.declaration.purpose),
        opened=0.0,
    )
    assert book.exhausted() is ErrorCategory.SPEND_CEILING, (
        "vacuous — the held bound never tipped it"
    )
    spend = next(cap for cap in current_caps(stores, hop).caps if cap.axis == "usd")
    counted = book.count().counted.usd_amount
    assert counted > 0.2 and spend.used == pytest.approx(counted), (
        "the served cap read the bills alone, short of the priceless cell its book's stop counts"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_door_reads_a_live_runs_bench_set_aside_as_its_book_stops_on_it(offline: Router) -> None:
    # Billed, a priceless cell and the bench's set-aside tip the cap together.
    stores = _web_account("sub-9")
    hop = _minted(stores, offline).hop
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    with scoped(account=stores):
        _pay(ledger, 0.2, input_tokens=1_000, output_tokens=0)
    job, cell, bound = run_holding(stores, hop), uuid.uuid4().hex, Budget(usd=0.2, tokens=0)
    for record in (
        job_hold(job, Budget(usd=1.0, tokens=0), None),
        Hold(
            hold_id=cell,
            on="account",
            parent=job,
            key_source="host",
            bound=bound,
            resource="backend",
            node="cell",
            ledger=stores.charges.held_on(ledger.path),
        ),
        _bill(cell, None),
    ):
        booked(stores.charges, record)
    meters = ceiling_meter(_at(stores, hop).campaign.declaration.purpose)
    book = SpendBook(
        declared=Budget(),
        share=Budget(usd=0.5),
        charges=stores.charges,
        hold_id=job,
        headroom=Budget(),
        metered_on=ledger.path,
        meters=meters,
        opened=0.0,
    )
    assert book.exhausted() is None, "vacuous — the cap tipped before the set-aside"
    book.set_aside(0.1, 0, paid_by="host")
    assert book.exhausted() is ErrorCategory.SPEND_CEILING, "the set-aside never tipped the cap"

    def served() -> SpendCount:
        count = next(cap for cap in current_caps(stores, hop).caps if cap.axis == "usd").count
        assert count is not None, "a door served a live run's money cap with no count"
        return count

    for part in ("billed", "unreported", "set_aside", "out"):
        assert getattr(served(), part).usd_amount == pytest.approx(
            getattr(book.count(), part).usd_amount
        ), f"a door served the {part} short of the count the book stopped on"
    book.release_aside()
    assert served().set_aside.usd_amount == 0 and book.exhausted() is None, (
        "a released set-aside still binds"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_campaigns_count_reads_each_part_of_a_job_two_of_its_cycles_claim_once(
    offline: Router,
) -> None:
    # A rebase inside one job leaves its root and its fork both claiming the job's hold.
    stores = _web_account("sub-9")
    hop = _minted(stores, offline).hop
    fork = CycleHop(campaign_id=hop.campaign_id, cycle_id="cycle_rebased")
    stores.campaigns.mint_cycle(fork)
    job = _live_job(stores)
    for at in (hop, fork):
        stores.campaigns.file_holder(at, job)
    on_fork = stores.charges.held_on(stores.campaigns.ledger(fork))
    booked(
        stores.charges,
        job_hold(job, Budget(usd=1.0, tokens=0), None),
        _open_send("out", job, 0.1, on_fork),
        _open_send("priceless", job, 0.2, on_fork),
        _bill("priceless", None),
    )
    meter = ceiling_meter(_at(stores, hop).campaign.declaration.purpose)
    SpendBook(charges=stores.charges, hold_id=job, metered_on=None, meters=meter).set_aside(
        0.05, 0, paid_by="host"
    )
    cycle, campaign = spend_counts(stores.campaigns, stores.charges, fork, meter)
    parts = ("out", "set_aside", "unreported")
    assert all(getattr(cycle, part).usd_amount for part in parts), "vacuous — a part held nothing"
    assert [getattr(campaign, p) for p in parts] == [getattr(cycle, p) for p in parts], (
        "the campaign counted a job's call out, set-aside or priceless bill once per cycle claiming it"
    )


def _two_admitted_runs(
    tmp_path: Path, offline: Router
) -> tuple[Stores, JobRegistry, list[CycleHop]]:
    """Two runs admitted at $0 reserve on one $0.30 coupon: the account, its registry, their hops."""
    racer = _web_account("sub-8")
    racer.grant.set(Budget(usd=0.30), afresh=False, opened_at=_OPENED)
    racing = JobRegistry(tmp_path / "8" / "jobs", capacity=lambda _live: 2)
    raced = [_minted(racer, offline).hop for _ in range(2)]
    for racing_hop in raced:
        held_job = racing.request_slot(
            user_id="sub-8",
            principal_id="sub-8",
            workspace=racer.campaigns.workspace,
            holder=CampaignLaunch("ds1"),
            hop=racing_hop,
        )
        _admitted(racer, racing, held_job.job_id, Budget(usd=0.0))
        claimed(racer, racing_hop, held_job.job_id, Budget(usd=0.0))
    return racer, racing, raced


@pytest.mark.usefixtures("run_bound")
def test_of_two_set_limits_raises_the_second_reads_the_wallet_after_the_firsts_reserve(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    # Set-limits is an admission, so the reserves stand within the face.
    racer, racing, raced = _two_admitted_runs(tmp_path, offline)
    first_read, second_at_gate, go = threading.Event(), threading.Event(), threading.Event()
    wallet_of, gate_of = admission.read_account_wallet, racing.admission_gate

    def paused_wallet(**kwargs: Any) -> Any:
        read = wallet_of(**kwargs)
        if threading.current_thread() is first and not first_read.is_set():
            first_read.set()
            go.wait(timeout=60)
        return read

    def watched_racing_gate() -> Any:
        if threading.current_thread() is second:
            second_at_gate.set()
        return gate_of()

    def raise_on(at: CycleHop) -> None:
        with contextlib.suppress(QuotaExceededError):
            change_budget(
                Budget(usd=0.20),
                stores=racer,
                job_registry=racing,
                at=_at(racer, at),
                sends=_CELLS,
            )

    first = threading.Thread(target=raise_on, args=(raced[0],))
    second = threading.Thread(target=raise_on, args=(raced[1],))
    with monkeypatch.context() as patched:
        patched.setattr(admission, "read_account_wallet", paused_wallet)
        patched.setattr(racing, "admission_gate", watched_racing_gate)
        first.start()
        assert first_read.wait(timeout=60), "the first raise never read the wallet"
        second.start()
        assert second_at_gate.wait(timeout=60), "the second raise never reached the gate"
        go.set()
        first.join(timeout=60)
        second.join(timeout=60)
    reserved = sum(
        _reserve_of(racer, job.job_id).usd or 0.0
        for job in racing.list_holding_spend(user_id="sub-8")
    )
    assert reserved <= 0.30 + 1e-9, (
        f"two set-limits reserved ${reserved:.2f} on a $0.30 coupon: the second read the wallet "
        "before the first's reserve landed"
    )


def test_a_set_limits_raced_by_a_delete_answers_not_found_and_leaves_no_campaign_dir(
    tmp_path: Path, offline: Router
) -> None:
    # Its door loaded the campaign; the delete lands before its append. At the data root io reads.
    stores = _web_account("sub-g")
    hop = _minted(stores, offline).hop
    at = _at(stores, hop)
    stores.campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    registry = JobRegistry(tmp_path / "g" / "jobs", capacity=lambda _live: 1)
    with pytest.raises(NotFoundError):
        change_budget(Budget(usd=0.2), stores=stores, job_registry=registry, at=at, sends=_CELLS)
    assert not stores.campaigns.campaign_root_dir(hop.campaign_id).exists(), (
        "an append after the delete re-created a campaign no manifest names"
    )


@pytest.mark.usefixtures("run_bound")
def test_set_limits_inside_a_launchs_admission_window_answers_its_limits_or_a_typed_refusal(
    offline: Router,
) -> None:
    # The cycle's holder is a launch whose hold is not written yet: money waits, rounds land.
    starter = _web_account("sub-6")
    starter.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(starter.jobs_dir, capacity=lambda _live: 1)
    at = _minted(starter, offline).hop
    job = registry.request_slot(
        user_id="sub-6",
        principal_id="sub-6",
        workspace=starter.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=at,
    )
    starter.campaigns.file_holder(at, job.job_id)
    assert job.holds_spend and not job.admitted, "the launch is not inside its admission window"
    with pytest.raises(RateLimitedError) as waiting:
        change_budget(
            Budget(usd=0.5),
            stores=starter,
            job_registry=registry,
            at=_at(starter, at),
            sends=_CELLS,
        )
    assert waiting.value.code == "launch_contended", "a raise in the window read another refusal"
    assert change_budget(
        Budget(rounds=3), stores=starter, job_registry=registry, at=_at(starter, at), sends=_CELLS
    )
    assert starter.campaigns.read_standing_budget(at).budget.rounds == 3, "the rounds did not land"


@pytest.mark.usefixtures("run_bound")
def test_a_run_its_own_key_pays_holds_none_of_the_coupon(offline: Router) -> None:
    own = _web_account("sub-5")
    own.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(own.jobs_dir, capacity=lambda _live: 1)
    at = _minted(own, offline).hop
    job = registry.request_slot(
        user_id="sub-5",
        principal_id="sub-5",
        workspace=own.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=at,
    )
    _admitted(own, registry, job.job_id, Budget(usd=0.0))
    claimed(own, at, job.job_id, Budget(usd=0.0))
    change_budget(
        Budget(usd=0.5), stores=own, job_registry=registry, at=_at(own, at), sends=_OWN_ONLY
    )
    assert _reserve_of(own, job.job_id).usd == 0.0, (
        "a raise on a run no send of which draws the coupon reserved the coupon for it"
    )
    assert account_wallet(own).state is AllowanceState.OPEN, "the account's next launch read held"
    room = account_wallet(own).headroom.usd
    book = SpendBook(
        declared=Budget(),
        share=Budget(),
        charges=own.charges,
        hold_id=job.job_id,
        headroom=Budget(),
        metered_on=None,
        meters="bill",
        opened=0.0,
    )
    book.set_aside(0.25, 0, paid_by="user")
    assert book.count().set_aside.usd_amount == 0.25, "vacuous — the share never saw the set-aside"
    assert account_wallet(own).headroom.usd == room, (
        "the bench's set-aside on the account's own keys held back the coupon from other launches"
    )


# The window between a sibling's line end, which releases its hold, and its job's exit.
def test_a_launch_admitted_after_a_siblings_line_ended_is_held_back_none_of_its_coupon(
    offline: Router,
) -> None:
    own = _web_account("sub-6")
    own.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(own.jobs_dir, capacity=lambda _live: 2)
    at = _minted(own, offline).hop
    job = registry.request_slot(
        user_id="sub-6",
        principal_id="sub-6",
        workspace=own.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=at,
    )
    _admitted(own, registry, job.job_id, Budget(usd=0.5))
    assert account_wallet(own).headroom.usd == pytest.approx(0.5), "vacuous: it held no coupon"
    release_run(own, job.job_id)
    exiting = registry.get(job.job_id)
    assert exiting is not None and exiting.holds_spend, "its job exited before the window opened"
    assert account_wallet(own).headroom.usd == pytest.approx(1.0), (
        "a sibling whose line ended held the coupon back until its job exited"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_resume_reserves_at_most_what_the_coupon_has_left_past_its_campaigns_spend(
    offline: Router,
) -> None:
    # The campaign's past spend widens its ceiling's room, never the coupon's.
    resumer = _web_account("sub-4")
    resumer.grant.set(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    at = _minted(resumer, offline).hop
    with scoped(account=resumer):
        ledger = CycleEventLog.open(CycleDir(resumer.campaigns.cycle_dir(at)))
        _pay(ledger, 0.6, input_tokens=1_000, output_tokens=0)
    registry = JobRegistry(resumer.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="sub-4",
        principal_id="sub-4",
        workspace=resumer.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=at,
    )
    resumer.campaigns.file_holder(at, job.job_id)
    _, reserve = _launch_admitted(
        resumer, registry, account_of(resumer), job.job_id, Budget(), campaign_id=at.campaign_id
    )
    assert reserve.usd == pytest.approx(0.4), (
        "a resume reserved the coupon past what it has left, by its campaign's past spend"
    )


def _slot(registry: JobRegistry, stores: Stores, user: str, hop: CycleHop) -> Any:
    return registry.request_slot(
        user_id=user,
        principal_id=user,
        workspace=stores.campaigns.workspace,
        holder=CampaignLaunch("ds1"),
        hop=hop,
    )


def _open_send(hold_id: str, parent: str, usd: float, ledger: str) -> Hold:
    return Hold(
        hold_id=hold_id,
        on="account",
        parent=parent,
        key_source="host",
        bound=Budget(usd=usd),
        resource="optimizer",
        node="o",
        ledger=ledger,
    )


def _live_run(offline: Router) -> tuple[Stores, JobRegistry, Any, CycleHop, SpendBook]:
    """A run holding a $0.20 reserve on a $0.30 coupon: account, registry, job, hop, its book."""
    biller = _web_account("sub-6")
    biller.grant.set(Budget(usd=0.30), afresh=False, opened_at=_OPENED)
    billed_hop = _minted(biller, offline).hop
    billing = JobRegistry(biller.jobs_dir, capacity=lambda _live: 2)
    live = _slot(billing, biller, "sub-6", billed_hop)
    _admitted(biller, billing, live.job_id, Budget(usd=0.20))
    live_book = SpendBook(
        declared=Budget(),
        share=Budget(),
        charges=biller.charges,
        hold_id=live.job_id,
        headroom=Budget(),
        metered_on=None,
        meters="bill",
        opened=time.monotonic(),
    )
    return biller, billing, live, billed_hop, live_book


# Each headroom reads the holds and bills the steps before it left on the account.
@pytest.mark.usefixtures("run_bound")
def test_a_live_run_holds_its_reserve_less_what_it_billed_until_its_hold_closes(
    offline: Router,
) -> None:
    # Its spend counts once, so a launch beside it is quoted what the coupon can still pay.
    biller, billing, live, billed_hop, live_book = _live_run(offline)
    with scoped(account=biller):
        billed_ledger = CycleEventLog.open(CycleDir(biller.campaigns.cycle_dir(billed_hop)))
        _pay(billed_ledger, 0.08, input_tokens=1_000, output_tokens=0, book=live_book)
    # A fork rebases the run onto another cycle: its bills draw its hold by the hold tree, never by
    # the ledger they landed on.
    forked_ledger = "campaigns/camp-6b/cycles/cycle_forked01/events.jsonl"
    booked(biller.charges, _open_send("forked", live.job_id, 0.02, forked_ledger))
    booked(
        biller.charges,
        Bill(
            hold_id="forked",
            part=0,
            key_source="host",
            price=CallPrice(
                kind="optimizer", model="gpt-x", provider="openai", read="reported", usd=0.02
            ),
            tokens=10,
        ),
    )
    assert account_wallet(biller).headroom.usd == pytest.approx(0.10), (
        "a live run's billed $0.10 was held twice: once billed, once inside its $0.20 reserve"
    )
    # Liveness is the book's: the run's end closes its hold, and a send it left open then ended
    # with no bill.
    booked(biller.charges, _open_send("left", live.job_id, 0.05, forked_ledger))
    assert account_wallet(biller).headroom.usd == pytest.approx(0.10), (
        "a send open under a live run's reserve was held twice"
    )
    stamped = billing.get(live.job_id)
    assert stamped is not None
    with pytest.raises(RuntimeError), Opening(biller, billing, stamped):
        raise RuntimeError("the run raised")
    assert account_wallet(biller).headroom.usd == pytest.approx(0.20), (
        "an ended run kept its reserve, or the send it left open cost something"
    )


# The sweep closes the dead chat turn's job beside the crashed run's: its open send costs nothing.
@pytest.mark.usefixtures("run_bound")
def test_a_call_on_no_run_holds_the_coupon_under_its_own_job_and_the_sweep_closes_it(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    biller = _web_account("sub-6")
    biller.grant.set(Budget(usd=0.15), afresh=False, opened_at=_OPENED)
    billed_hop = _minted(biller, offline).hop
    billing = JobRegistry(biller.jobs_dir, capacity=lambda _live: 2)
    # A call on no run is held under its own job, which holds what its calls out hold.
    chat = billing.create(
        user_id="sub-6",
        principal_id="sub-6",
        workspace=biller.campaigns.workspace,
        hop=None,
        holder=PaidCall("turn"),
    )
    _admitted(biller, billing, chat.job_id, Budget())
    booked(biller.charges, _open_send("turn", chat.job_id, 0.04, "chat/events.jsonl"))
    assert account_wallet(biller).headroom.usd == pytest.approx(0.11), (
        "a call on no run held nothing of the coupon"
    )
    # A dead producer's hold holds nothing from its death on, and its sweep brings none back.
    crashed = _slot(billing, biller, "sub-6", billed_hop)
    _admitted(biller, billing, crashed.job_id, Budget(usd=0.05))
    assert account_wallet(biller).headroom.usd == pytest.approx(0.06)
    with monkeypatch.context() as dead:
        dead.setattr(holders, "producer_alive", lambda *_: False)
        assert account_wallet(biller).headroom.usd == pytest.approx(0.15), (
            "a crashed run, or a dead chat turn's open send, held the coupon past its death"
        )
        sweep(biller.projects_root)
    assert chat.job_id not in biller.charges.money().open, "the sweep brought the chat back"


# A read frees a hold only where it knows the job dead: its hold stands until the sweep closes it.
@pytest.mark.usefixtures("run_bound")
def test_a_dead_runs_reserve_frees_the_coupon_at_once_and_an_unreadable_runs_never(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    killed = _web_account("sub-7")
    killed.grant.set(Budget(usd=0.30), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(killed.jobs_dir, capacity=lambda _live: 1)
    job = _slot(registry, killed, "sub-7", _minted(killed, offline).hop)
    _admitted(killed, registry, job.job_id, Budget(usd=0.30))
    booked(killed.charges, _open_send("cell", job.job_id, 0.05, "cell/events.jsonl"))
    assert account_wallet(killed).headroom.usd == 0.0, "vacuous: the run held no coupon"
    with monkeypatch.context() as dead:
        dead.setattr(holders, "producer_alive", lambda *_: False)
        assert account_wallet(killed).headroom.usd == pytest.approx(0.30), (
            "a killed run's reserve held the coupon until a sweep"
        )
        holders.job_path(killed.jobs_dir, job.job_id).write_text("{", encoding="utf-8")
        assert account_wallet(killed).headroom.usd == 0.0, (
            "a run whose job file does not load was read as dead, and its reserve freed"
        )


class _Duel(NamedTuple):
    stores: Stores
    definition: Path
    pipeline: dict[str, Any]
    detached: list[JobSpec]
    # The stop each next arm's process files, in launch order; past them, its round cap.
    ends: list[StopReason]


_DUEL_CAMPAIGN: dict[str, Any] = {"optimization": {"degradation_threshold": 0.4}}


@pytest.fixture
def duel(monkeypatch: pytest.MonkeyPatch) -> _Duel:
    """The host's `duel` dataset on a 60-row bank with no bench split; each arm's process exits at once."""
    monkeypatch.setenv(PROVIDER_KEYS[0], NOT_A_KEY)
    stores = local_stores(fact_root(), tenant=None)
    definition = stores.tenant_datasets.dataset_dir("duel") / DEFINITION_FILE
    pipeline = {
        "connector": "termnorm",
        "nodes": {"llm_only": {"config": {"provider": "groq", "model": "openai/gpt-oss-120b"}}},
    }
    write_yaml(definition, {"pipeline": pipeline, "campaign": _DUEL_CAMPAIGN})
    bank = Bank.of(samples(60, "TRUE"))
    stores.tenant_datasets.put_bank(bank)
    stores.tenant_datasets.relabel("duel", bank.dataset_hash)
    detached: list[JobSpec] = []
    ends: list[StopReason] = []

    async def ran_elsewhere(opening: Opening, spec: JobSpec) -> asyncio.Task[None]:
        """The arm's own process, run and exited: its stop filed, its slot handed back."""
        detached.append(spec)
        stop = RunPhaseRecord.stop(ends.pop(0) if ends else StopReason.ROUNDS_BUDGET)
        await asyncio.to_thread(stores.campaigns.declare_stop, spec.hop, stop)
        await asyncio.to_thread(opening.job_registry.release, spec.job_id)
        opening.hand_off()
        return asyncio.create_task(asyncio.sleep(0))

    monkeypatch.setattr(stages, "spawn_job", ran_elsewhere)
    return _Duel(stores, definition, pipeline, detached, ends)


def _split_bench(duel: _Duel) -> None:
    campaign = {**_DUEL_CAMPAIGN, "dataset_split": {"bench": 10}}
    write_yaml(duel.definition, {"pipeline": duel.pipeline, "campaign": campaign})


def _campaigns(stores: Stores) -> list[str]:
    return sorted(c.campaign_id for c in stores.campaigns.list_campaigns(lifecycle="all"))


def _asked(h2h: str, arms: dict[str, str], budget: Budget) -> MintHeadToHeadPayload:
    return MintHeadToHeadPayload(
        dataset_name="duel",
        head_to_head=HeadToHeadRequest(
            head_to_head_id=h2h,
            arms=[
                ArmRequest(arm_key=key, optimization=OptimizationOverrides(optimizer=opt))
                for key, opt in arms.items()
            ],
            budget=budget,
        ),
    )


def _dispatched(stores: Stores, asked: MintHeadToHeadPayload) -> None:
    asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(asked, door=Door.HOST)))


@pytest.mark.usefixtures("run_bound", "offline")
def test_a_head_to_head_priced_below_its_round_or_on_an_unsplit_bank_mints_no_arm(
    duel: _Duel,
) -> None:
    stores = duel.stores
    # A dollar cap is priced before any arm takes a key, on the cell's bound where no run has
    # billed one yet: a cap one round outspends mints nothing.
    pair = {"a": "capo", "b": "potter"}
    with pytest.raises(PayloadInvalidError) as short:
        _dispatched(stores, _asked("duel-2", pair, Budget(usd=0.0001, rounds=1)))
    assert short.value.code == "spend_cap_below_round", "guard: refused for its round"
    assert not _campaigns(stores), "an arm whose round outspends its cap took a key"

    # An arm is judged on its bench: a funded act on a bank holding no rows out mints nothing.
    with pytest.raises(PayloadInvalidError) as blind:
        _dispatched(stores, _asked("duel-2", pair, Budget(usd=50.0, rounds=1)))
    assert blind.value.code == "arm_bench_unsplit", "guard: refused for its split"
    assert not _campaigns(stores), "an arm with no bench rows took a key"


# The terminal's verb: one optimizer twice, apart by a knob, each arm bound by the one budget.
@pytest.mark.usefixtures("run_bound", "offline")
def test_the_terminals_head_to_head_mints_each_arm_on_one_origin_and_the_one_budget(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], duel: _Duel
) -> None:
    stores = duel.stores
    _split_bench(duel)
    argv = ["promptpotter", "--json", "head-to-head", "duel", "--head-to-head", "duel-1"]
    argv += ["--arm", "capo=capo", "--arm", "capo-b3=capo,nodes.blocks.config.max_blocks=3"]
    monkeypatch.setattr(sys, "argv", [*argv, "--max-usd", "50", "--max-rounds", "1"])
    cli_main.main()
    answered = LaunchAnswer.model_validate_json(capsys.readouterr().out).launches
    arms = mint.standing_arms(stores, "duel-1")
    assert [launch.hop for launch in answered] == [arms[k].root_hop for k in ("capo", "capo-b3")], (
        "the terminal answered other arms than the head-to-head records"
    )
    assert [spec.hop for spec in duel.detached] == [launch.hop for launch in answered], (
        "an arm ran in no process of its own, or in another arm's cycle"
    )
    assert len({c.root_content_hash for c in arms.values()}) == 1, (
        "two arms of one head-to-head searched from different origins"
    )
    ran = {k: cycle_config(stores, c.root_cycle).config.optimization for k, c in arms.items()}
    assert {k: (o.budget.usd, o.budget.rounds) for k, o in ran.items()} == {
        "capo": (50.0, 1),
        "capo-b3": (50.0, 1),
    }, "an arm ran another budget than the one every arm declared"
    blocks = {k: o.nodes["blocks"].config for k, o in ran.items() if "blocks" in o.nodes}
    assert blocks == {"capo-b3": {"max_blocks": 3}}, (
        "an arm's knob reached its sibling, or never its own arm"
    )


@pytest.mark.usefixtures("run_bound", "offline")
def test_a_head_to_head_past_the_accounts_concurrent_ceiling_mints_none_of_its_arms(
    duel: _Duel,
) -> None:
    stores = duel.stores
    _split_bench(duel)
    minted = _campaigns(stores)
    trio = _asked("duel-3", {"a": "capo", "b": "capo", "c": "capo"}, Budget(usd=50.0, rounds=1))
    with pytest.raises(QuotaExceededError):
        _dispatched(stores, trio)
    assert _campaigns(stores) == minted, "an arm past the account's ceiling minted a campaign"
    assert not JobRegistry.attach(stores.jobs_dir).list_running(), "a refused arm kept its slot"


# A retry under the act's key, at the REST door, answers the arms its act minted.
@pytest.mark.usefixtures("run_bound", "offline")
def test_a_retry_under_the_acts_key_at_the_rest_door_answers_the_arms_it_minted(
    duel: _Duel,
) -> None:
    stores = duel.stores
    _split_bench(duel)
    minted = _campaigns(stores)
    registry = JobRegistry.attach(stores.jobs_dir)
    funded = _asked("duel-2", {"a": "capo", "b": "potter"}, Budget(usd=50.0, rounds=1))
    route = next(r for r in commands_api.commands_router.routes if r.name == "head-to-head")  # type: ignore[attr-defined]
    answers = [
        asyncio.run(
            route.endpoint(  # type: ignore[attr-defined]
                response=Response(),
                job_registry=registry,
                stores=stores,
                payload=funded,
                key="duel-2-once",
            )
        )
        for _ in range(2)
    ]
    assert answers[0] == answers[1], "a retry under the act's key answered other arms"
    assert len(_campaigns(stores)) == len(minted) + 2 and len(duel.detached) == 2, (
        "a retry under the act's key minted or launched its arms again"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_hold_on_the_accounts_own_key_holds_back_what_its_host_paid_children_keep() -> None:
    charges = _charges()
    holds: tuple[tuple[str, str | None, KeySource, float], ...] = (
        ("own", None, "user", 1.0),
        ("host", "own", "host", 0.3),
    )
    for hold_id, parent, key_source, usd in holds:
        booked(
            charges,
            Hold(
                hold_id=hold_id,
                on="account",
                parent=parent,
                key_source=key_source,
                bound=Budget(usd=usd),
                resource="optimizer",
                node="o",
                ledger=None,
            ),
        )
    assert money_on(charges.path).held_back(()).usd == pytest.approx(0.3), (
        "a host-paid send under an own-key hold held none of the coupon, or the own key's bound did"
    )


def test_a_dead_jobs_claim_holds_nothing_in_the_read_that_drops_its_money_and_a_ceiling_stands() -> (
    None
):
    # Liveness is asked of a job's hold alone; its claims follow it, a ceiling never ends.
    fold, ledger = MoneyFold(), "c/cycles/a/ledger.jsonl"
    for hold in (
        job_hold("live", Budget(usd=1.0), None),
        job_hold("dead", Budget(usd=1.0), None),
        Hold.claim("live", ledger, Budget(usd=0.4)),
        Hold.claim("dead", ledger, Budget(usd=0.6)),
        Hold.ceiling("c", Budget(usd=1.0), Budget(usd=2.0)),
    ):
        fold.feed(hold)
    asked: list[str] = []

    def ended(job: str) -> bool:
        asked.append(job)
        return job == "dead"

    money = fold.value().leased(ended)
    assert sorted(asked) == ["dead", "live"], f"liveness was asked of {asked}, not the jobs alone"
    assert sorted(money.open) == sorted(["c", "live", claim_id("live", ledger)]), (
        "a dead job's claim held its share, or a ceiling or live claim read ended"
    )
    assert money.held_back(()).usd == pytest.approx(1.0), "a ceiling or a claim held the coupon"
    fold.feed(Release(hold_id="live"))
    closed = fold.value()
    assert claim_id("live", ledger) not in closed.open, "a released job's claim stayed open"
    assert closed.holds[claim_id("live", ledger)].bound.usd == 0.4, "a stop lost what it claimed"


def test_a_spawned_jobs_claim_holds_while_its_job_does_and_an_orphan_claim_holds_nothing() -> None:
    # A spawned run's job hold draws on its spawner's, which this book may no longer keep; a
    # claim restated after its job's release names a job no hold is open for.
    fold, ledger = MoneyFold(), "c/cycles/a/ledger.jsonl"
    spawned = job_hold("inner", Budget(usd=0.5), None).model_copy(update={"parent": "outer"})
    for hold in (
        spawned,
        Hold.claim("inner", ledger, Budget(usd=0.2)),
        Hold.claim("released", ledger, Budget(usd=0.3)),
    ):
        fold.feed(hold)
    money = fold.value().leased(lambda _job: False)
    assert sorted(money.open) == sorted(["inner", claim_id("inner", ledger)]), (
        "a spawned job's claim read unheld, or an orphan claim held its share"
    )


def test_a_hold_under_a_parent_the_book_let_go_reads_beside_an_ended_job_and_its_restated_job_keeps_it() -> (
    None
):
    # A spawn names its spawner's hold, which the book may have let go; a set-limits raced by a
    # job's end restates its released hold above a call opened from a read before the release.
    def under(hold_id: str, parent: str) -> Hold:
        return job_hold(hold_id, Budget(usd=0.1), None).model_copy(
            update={"parent": parent, "resource": "optimizer", "node": "o"}
        )

    job = job_hold("job", Budget(usd=1.0), None)
    restate = (job, Release(hold_id="job"), under("c1", "job"), job.restated(Budget(usd=2.0)))
    released = (under("c2", "job"), Release(hold_id="c1"), Release(hold_id="job"))
    fold = MoneyFold()
    for lines, still in (((under("inner", "outer"),), ["inner"]), ((*restate, *released), ["c2"])):
        fold = MoneyFold()
        for line in (*lines, job_hold("dead", Budget(usd=1.0), None)):
            fold.feed(line)
        assert sorted(fold.value().leased(lambda job_id: job_id == "dead").open) == still, (
            "a hold under a parent the book let go raised beside an ended job, or read ended"
        )
    fold.feed(bill_of("c2", 0.05))
    assert fold.value().drawn["job"].total.at_most_usd == pytest.approx(0.05), (
        "a restated job let go of the call it held above, and drew none of its bill"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_host_paid_send_in_an_own_key_cell_asks_the_reserve_its_whole_bound() -> None:
    book = spend_book(None, usd_reserve=0.4)
    booked(
        book.charges,
        Hold(
            hold_id="own-cell",
            on="account",
            parent=book.hold_id,
            key_source="user",
            bound=Budget(usd=0.9),
            resource="backend",
            node="cell",
            ledger=None,
        ),
    )
    send = SendBound(input_tokens=0, output_tokens=100, usd=0.5)
    with scoped(reservation="own-cell"), pytest.raises(HostAllowanceExhaustedError):
        book.hold(send, _OPTIMIZER, what="a send", paid_by="host", ledger=None)


# 6. Spend outlives what spent it


def _pay(
    ledger: CycleEventLog,
    cost_usd: float,
    *,
    input_tokens: int,
    output_tokens: int,
    book: SpendBook | None = None,
) -> None:
    """One send through the one admission every paid call takes, on *ledger*, under *book*."""
    bound_send = SendBound(input_tokens=input_tokens, output_tokens=output_tokens, usd=cost_usd)
    with (
        scoped(ledger=ledger),
        scoped(book=spend_book() if book is None else book),
        admitted(
            CallLabel("backend", "backend"),
            bound_send,
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as send,
    ):
        send.settle(Billed(TokenAccount(input=input_tokens, output=output_tokens), cost_usd))


@pytest.fixture
def account_bound(built_stores: Stores) -> Iterator[None]:
    with scoped(account=built_stores):
        yield


def _spent(stores: Stores, hop: CycleHop, cost_usd: float) -> Path:
    """*hop*'s ledger, one send of *cost_usd* on the box's key billed on it."""
    cycle_dir = stores.campaigns.cycle_dir(hop)
    _pay(CycleEventLog.open(CycleDir(cycle_dir)), cost_usd, input_tokens=2_000, output_tokens=800)
    return CycleLayout(cycle_dir).ledger


class _SpentCampaign(NamedTuple):
    root: CycleHop
    stub: CycleHop
    retried: CycleHop
    stub_ledger: Path
    retried_ledger: Path
    account_usd: Callable[[], float]
    cleanup: Callable[[CycleHop], bool]
    ceiling_counts_now: Callable[[], tuple[float, int]]
    tombstones: Callable[[], list[TombstoneRecord]]


@pytest.fixture
def spent_campaign(built_stores: Stores, world: World, ran_24: Shared) -> _SpentCampaign:
    """A campaign the world ran and two forks off it, each then spent on the box's key, and
    readers of that spend."""
    stores = built_stores
    root, stub, retried = _line(world, 2, ran_24)
    _spent(stores, root, 0.07)
    stub_ledger, retried_ledger = _spent(stores, stub, 0.11), _spent(stores, retried, 0.05)

    def account_usd() -> float:
        return account_bill(stores.charges).host.used_usd

    def cleanup(hop: CycleHop) -> bool:
        return stores.campaigns.cleanup_stub_fork_if_empty(hop)[0]

    def tombstones() -> list[TombstoneRecord]:
        workspace = CycleEventLog(CycleEventLog.workspace_path(stores.campaigns.workspace))
        return [r for r in ledger_records(workspace) if isinstance(r, TombstoneRecord)]

    def ceiling_counts_now() -> tuple[float, int]:
        counted = stores.campaigns.metered_spend(root.campaign_id, "bill")
        return counted.usd_amount, counted.token_amount

    return _SpentCampaign(
        root,
        stub,
        retried,
        stub_ledger,
        retried_ledger,
        account_usd,
        cleanup,
        ceiling_counts_now,
        tombstones,
    )


@pytest.mark.usefixtures("account_bound")
def test_the_account_and_the_campaigns_ceiling_read_what_its_run_billed(ran_24: Shared) -> None:
    hop = ran_24.made
    with ran_24.reading() as stores:
        billed = [
            r
            for r in ledger_records(stores.campaigns.layout(hop).ledger)
            if isinstance(r, TokenUsageRecord) and r.sent is not None
        ]
        ceiling = stores.campaigns.metered_spend(hop.campaign_id, "bill")
        used = account_bill(stores.charges).host.used_usd
    assert billed, "vacuous: the run billed no send"
    assert ceiling.token_amount == sum(r.input_tokens + r.output_tokens for r in billed), (
        "the campaign's ceiling read other tokens than its ledger billed"
    )
    assert used == pytest.approx(ceiling.usd_amount), (
        "the account read another sum than the campaign's ceiling"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_runs_ledger_carries_no_bill_and_names_each_sends_on_the_account(ran_24: Shared) -> None:
    with ran_24.reading() as stores:
        ledger = stores.campaigns.layout(ran_24.made).ledger
        rows = [json.loads(line) for line in read_lines(ledger)]
        money = [row["money"] for row in rows if row["record_type"] == "token_usage"]
        assert money and not [m for m in money if m.get("record_type") == "bill"], (
            "a run's ledger carries a copy of a bill the account's book files, or no send"
        )
        parts = money_on(stores.charges.path).parts
    named = [(m["hold_id"], m["part"]) for m in money if m.get("record_type") == "sent"]
    assert named and all(part in parts for part in named), (
        "a run's ledger names a part of a bill the account's book never filed"
    )


# The line's end releases its job's hold before its stop, which counts what the open hold counted.
@pytest.mark.usefixtures("account_bound")
def test_a_lines_end_releases_its_jobs_hold_once_and_its_stop_counts_what_the_run_spent(
    ran_24: Shared,
) -> None:
    hop = ran_24.made
    with ran_24.reading() as stores:
        (stopped,) = [
            r
            for r in ledger_records(stores.campaigns.layout(hop).ledger)
            if isinstance(r, RunPhaseRecord) and r.stop_reading is not None
        ]
        stop, holder = stopped.spend, stores.campaigns.holds(hop).holder
        assert stop is not None and holder is not None, "vacuous: the run stopped on no holder"
        released = [
            row
            for row in map(json.loads, read_lines(stores.charges.path))
            if row["record_type"] == "release" and row["hold_id"] == holder.hold_id
        ]
        counted, _ = spend_counts(stores.campaigns, stores.charges, hop, stop.meter)
    assert stop.cycle.billed.token_amount > 0, "vacuous: the run billed nothing"
    assert len(released) == 1, "a job's hold was released twice, or never"
    assert released[0]["timestamp"] <= stopped.timestamp, "its hold outlived its recorded stop"
    assert stop.cycle == counted, "the released hold counted other spend than the stop read"


@pytest.mark.usefixtures("account_bound")
def test_an_admission_whose_hold_cannot_be_written_frees_its_room_and_charges_nothing(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, account_usd, cleanup, _, _ = spent_campaign
    before = account_usd()

    def unwritable_line(*_: object, **__: object) -> None:
        raise OSError("the account's disk is full")

    bill, book = account_bill(stores.charges), spend_book(1.0)
    room = _room(book)
    with (
        scoped(ledger=CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(root_hop)))),
        monkeypatch.context() as patched,
        scoped(book=book),
        pytest.raises(OSError),
    ):
        patched.setattr(ChargeBook, "file", unwritable_line)
        with admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ):
            pass
    assert account_bill(stores.charges) == bill, "a send never made left its hold on the bill"
    assert _room(book) == room, "a send never made kept its room held"
    assert not cleanup(root_hop) and account_usd() == pytest.approx(before), (
        "a cycle the delete REFUSES must not be banked: it keeps its rows, the same money twice"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_ledger_refusing_a_sends_first_part_keeps_its_later_parts_on_the_account(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, account_usd, _, _, _ = spent_campaign
    before = account_usd()

    def unappendable(*_: object, **__: object) -> None:
        raise OSError("the ledger's disk is full")

    with (
        scoped(ledger=CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(root_hop)))),
        monkeypatch.context() as patched,
        scoped(book=spend_book(1.0)),
        pytest.raises(OSError),
    ):
        patched.setattr("promptpotter.infrastructure.ledger.CycleEventLog.append", unappendable)
        with admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts:
            parts.settle(
                Billed(TokenAccount(input=10, output=5), 0.02),
                Billed(TokenAccount(input=10, output=5), 0.03),
            )
    before += 0.05
    assert account_usd() == pytest.approx(before), (
        "a ledger that refused a send's first part left its later parts off the account"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_sends_parts_are_each_read_at_the_bill_its_ledger_line_names(tmp_path: Path) -> None:
    ledger = CycleEventLog(tmp_path / "parts.jsonl")
    with (
        _billing_on(ledger, spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
    ):
        parts.settle(
            Billed(TokenAccount(input=10, output=5), 0.02),
            Billed(TokenAccount(input=30, output=5), 0.03),
        )
    rows = [json.loads(line) for line in read_lines(ledger.path)]
    named = [row["money"]["part"] for row in rows if row["record_type"] == "token_usage"]
    assert named == [0, 1], "a part's ledger line named no part of its call's bill"
    assert [(r.input_tokens, r.price.usd) for r in _token_bills(ledger)] == [
        (10, 0.02),
        (30, 0.03),
    ], "a part was read at another part's bill"


@pytest.mark.usefixtures("account_bound")
def test_deleting_a_spent_stub_fork_keeps_its_money_on_the_account_and_the_ceiling(
    spent_campaign: _SpentCampaign,
) -> None:
    _, stub, _, stub_ledger, _, account_usd, cleanup, ceiling_counts_now, _ = spent_campaign
    before, ceiling_counts = account_usd(), ceiling_counts_now()
    assert cleanup(stub) and not stub_ledger.exists(), "a spent stub fork survived its delete"
    assert account_usd() == pytest.approx(before), "deleting a spent stub fork un-spent it"
    assert ceiling_counts_now() == pytest.approx(ceiling_counts), (
        "deleting a spent stub fork handed its money back to the campaign's ceiling"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_crash_retried_between_bank_and_delete_counts_the_fork_once(
    built_stores: Stores, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    _, _, retried_hop, _, retried_ledger, account_usd, cleanup, ceiling_counts_now, _ = (
        spent_campaign
    )
    before, ceiling_counts = account_usd(), ceiling_counts_now()
    for _crashed_attempt in range(2):
        bank_before_removal(
            workspace=stores.campaigns.workspace,
            ledgers={retried_hop: stores.campaigns.ledger(retried_hop)},
            subject=stores.campaigns.subject(retried_hop),
            replays_metered=stores.campaigns.read(retried_hop, CYCLE_REPLAYS_METERED),
        )
    assert cleanup(retried_hop) and not retried_ledger.exists(), "a banked fork survived its delete"
    assert account_usd() == pytest.approx(before), (
        "banking precedes the delete: a retry after a crash in between must find the tombstone"
    )
    assert ceiling_counts_now() == pytest.approx(ceiling_counts), (
        "a crash retried between bank and delete counted the cycle's metered spend twice, or none"
    )


def _tear_delete(
    stores: Stores, monkeypatch: pytest.MonkeyPatch, root_hop: CycleHop
) -> tuple[Path, Path]:
    """Delete the campaign, killed while removing its tree: (its dir, the inner sandbox it owned)."""
    camp = root_hop.campaign_id
    camp_dir = stores.campaigns.campaign_root_dir(camp)
    owned_sandbox = inner_sandbox(stores, camp, root_hop.cycle_id)
    with monkeypatch.context() as patched:

        def torn(path: Path) -> None:
            if path == camp_dir:
                raise OSError(f"killed while removing {path}")
            rmtree_robust(path)

        patched.setattr(campaign_store_module, "rmtree_robust", torn)
        with pytest.raises(OSError):
            stores.campaigns.delete_campaign(
                camp,
                keep_results=False,
                inner_sandbox_root=owned_sandbox.parent,
            )
    return camp_dir, owned_sandbox


# The pass and the manifest-less delete meet the campaign the torn delete left.
@pytest.mark.usefixtures("account_bound")
def test_a_delete_torn_at_its_tree_commits_at_its_tombstone(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, _, _, ceiling_counts_now, _ = spent_campaign
    camp = root_hop.campaign_id
    ceiling_counts = ceiling_counts_now()
    spent_before = campaign_spend(stores.base_dir, stores.charges, camp)
    camp_dir, owned_sandbox = _tear_delete(stores, monkeypatch, root_hop)
    assert camp_dir.is_dir() and not owned_sandbox.exists(), (
        "a delete torn at its tree stranded the campaign's inner sandbox, which no retry reaches"
    )
    assert campaign_spend(stores.base_dir, stores.charges, camp) == spent_before, (
        "a torn delete's rows counted beside its tombstone: the campaign's spend read twice"
    )
    torn_read = stores.campaigns.load_campaign(camp)
    assert torn_read is not None and torn_read.lifecycle_status == "deleted", (
        "a torn delete's detail read the manifest's own status past its tombstone"
    )
    assert ceiling_counts_now() == pytest.approx(ceiling_counts), (
        "a torn delete's rows metered beside its tombstone: the ceiling refuses at half its room"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_campaign_a_delete_tore_admits_no_pass_and_serves_its_bench_as_not_active(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop = spent_campaign.root
    _tear_delete(stores, monkeypatch, root_hop)

    # The slot door refuses a run or a pass on it: nothing it would spend past its tombstone
    # reaches a sum, and no job of it holds a slot.
    async def bench_pass() -> None:
        async with paid_pass(
            stores=stores,
            pass_kind=MeasurementRole.BENCH,
            at=_at(stores, root_hop),
            declared=Budget(usd=1.0),
            sends=(),
        ):
            raise AssertionError("a pass on a deleted campaign was admitted")

    with pytest.raises(ConflictError) as retired:
        asyncio.run(bench_pass())
    assert retired.value.code == "campaign_not_active", "a deleted campaign admitted a pass"
    assert not JobRegistry.attach(stores.jobs_dir).list_running(), (
        "a refused pass left its job holding a slot"
    )
    graded_under = _budgeted(Budget()).model_copy(
        update={"scoring": {"per_sample": "label_match(predicted, ground_truth)"}}
    )
    torn_read = stores.campaigns.load_campaign(root_hop.campaign_id)
    assert torn_read is not None
    served = cycle_bench(
        stores,
        CampaignCycle(torn_read, root_hop.cycle_id),
        dataclasses.replace(
            resolved(stores, CampaignCycle(torn_read, root_hop.cycle_id)).configured_as(
                graded_under
            ),
            verifier_graded=False,
        ),
    ).status
    assert (served.can_run, served.refusal) == (False, PassRefusal.NOT_ACTIVE), (
        "the served bench offers a grade the pass's admission refuses"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_campaign_whose_manifest_a_torn_delete_left_gone_still_deletes_and_banks(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, account_usd, _, _, _ = spent_campaign
    before = account_usd()
    camp_dir, _ = _tear_delete(stores, monkeypatch, root_hop)
    # A campaign whose manifest is gone still deletes, and banks: nothing reads its rows as one.
    CampaignLayout(camp_dir).manifest.unlink()
    assert stores.campaigns.delete_campaign(root_hop.campaign_id, keep_results=True)
    assert not camp_dir.exists(), "a manifest-less campaign kept rows nothing marks deleted"
    assert account_usd() == pytest.approx(before), (
        "banked by the destroyer itself, under BOTH `keep_results` arms, so no caller can skip it"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_reclaimed_orphan_sandbox_banks_its_inner_cycles_spend_once(
    built_stores: Stores, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    tombstones = spent_campaign.tombstones
    # An inner sandbox is a SIBLING of the tenant tree, so no account-wide walk reaches it.
    sandbox = inner_sandbox(stores, SANDBOX_CAMPAIGN, "orphaned-outer-cycle")
    inner_hop = CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0")
    inner_ledger = CycleEventLog.open(
        CycleDir(
            sandbox_store(
                stores, CycleHop(campaign_id=SANDBOX_CAMPAIGN, cycle_id="orphaned-outer-cycle")
            ).campaigns.cycle_dir(inner_hop)
        )
    )
    # Two calls the inner cycle filed: the account's book keeps their bills, which no delete reaches.
    for input_tokens, cost_usd in ((400, 0.10), (600, 0.15)):
        sent = {"input_tokens": input_tokens, "output_tokens": 100, "duration_s": 1.0}
        _sent_on(stores, inner_ledger, cost_usd, kind="backend", node="llm_only", **sent)
    banked_before, billed = len(tombstones()), spent_campaign.account_usd()
    reclaim_orphan_sandboxes(stores.projects_root)
    assert not sandbox.exists(), "a reclaimed sandbox survived"
    assert len(tombstones()) == banked_before + 1, (
        "a reclaimed inner cycle was banked twice, or not at all"
    )
    assert spent_campaign.account_usd() == pytest.approx(billed), (
        "a reclaimed inner cycle's bills left the account's"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_drafts_sends_are_charged_and_a_starts_claim_holds_off_a_discard(
    built_stores: Stores, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    account_usd = spent_campaign.account_usd

    def spent_draft(draft_id: str, cost_usd: float) -> Path:
        draft_dir = stores.drafts.draft_dir(draft_id)
        _pay(CycleEventLog.open(CycleDir(draft_dir)), cost_usd, input_tokens=300, output_tokens=100)
        return draft_dir

    draft = new_draft(
        slug="drafted",
        basis=DatasetBasis(dataset="drafted"),
        n_samples=1,
        sample_preview=[],
        headers=[],
    )
    stores.drafts.write_draft(draft)
    undrafted = account_usd()
    draft_dir = spent_draft(draft.draft_id, 0.04)
    with_draft = account_usd()
    assert with_draft == pytest.approx(undrafted + 0.04), "a draft's check-in calls went unbilled"

    def command(
        payload: DiscardDraftPayload | StartCheckinPayload | EditDraftCampaignPayload,
    ) -> object:
        return asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.HOST)))

    # An edit racing a Start's mint is refused while the claim holds, and finds nothing once the
    # draft closed: it never lands inside the mint nor writes the closed draft's dir back.
    edit = EditDraftCampaignPayload(
        draft_id=draft.draft_id, patch=EditDraftPatch(raw_task_description="raced")
    )
    held_ledger, held_draft = stores.drafts.ledger(draft.draft_id), draft_dir / "draft.json"
    ledger_before, draft_before = held_ledger.read_bytes(), held_draft.read_bytes()
    claim = stores.drafts.claim(draft.draft_id)
    for refused in (
        DiscardDraftPayload(draft_id=draft.draft_id),
        StartCheckinPayload(draft_id=draft.draft_id),
        edit,
    ):
        with pytest.raises(ConflictError):
            command(refused)
    assert draft_dir.is_dir(), "a discard refused under a Start's claim still took the draft"
    assert held_ledger.read_bytes() == ledger_before, "an edit under a Start's claim was recorded"
    assert held_draft.read_bytes() == draft_before, "an edit landed on a draft a Start holds"
    claim.release()
    command(DiscardDraftPayload(draft_id=draft.draft_id))
    assert not draft_dir.exists(), "a discard left the draft's dir, or wrote it back"
    with pytest.raises(NotFoundError):
        command(edit)
    assert not draft_dir.exists(), "an edit on a closed draft wrote its dir back"
    assert account_usd() == pytest.approx(with_draft), "discarding a spent draft un-spent it"
    with pytest.raises(NotFoundError):
        command(StartCheckinPayload(draft_id=draft.draft_id))
    with pytest.raises(NotFoundError):
        stores.drafts.claim(draft.draft_id)
    assert not draft_dir.exists(), "a Start on a discarded draft wrote its dir back"


class _Framing(NamedTuple):
    framing: Launch
    declared: RunDeclaration
    rows: list[Sample]


@pytest.fixture
def unframed_session(built_stores: Stores, offline: Router) -> _Framing:
    """A session opened by the real door, declared with no task framing."""
    framing, config = _opened(built_stores, offline)
    declared = declaration_of(framing, config, Optimize())
    return _Framing(framing, declared, list(framing.bank.samples))


@pytest.mark.usefixtures("account_bound")
def test_a_framing_paid_before_its_cycle_exists_stays_billed_past_its_refused_mint(
    built_stores: Stores,
    monkeypatch: pytest.MonkeyPatch,
    spent_campaign: _SpentCampaign,
    unframed_session: _Framing,
) -> None:
    stores = built_stores
    account_usd = spent_campaign.account_usd
    framing, declared, rows = unframed_session
    # The account before the framing bills.
    with_draft = account_usd()

    async def framed(*_: object, **__: object) -> None:
        _pay(telemetry.billing_ledger("framing"), 0.03, input_tokens=500, output_tokens=200)
        raise OperatorInputError("refused after the framing", code="campaign_config_invalid")

    monkeypatch.setattr(mint, "commit_task_framing", framed)
    with pytest.raises(PayloadInvalidError):
        asyncio.run(
            minted_plans(
                [
                    mint.resolve_cycle_plan(
                        framing, effective_config(declared.spec), Optimize(), rows
                    )
                ],
                task_text="frame this",
            )
        )
    assert not draft_dirs(stores.campaigns.workspace), "an unminted framing left its ledger"
    assert account_usd() == pytest.approx(with_draft + 0.03), "a refused mint un-spent its framing"


@pytest.mark.usefixtures("account_bound")
def test_a_mint_that_dies_before_its_commit_leaves_no_campaign_to_list_run_or_bill(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, unframed_session: _Framing
) -> None:
    stores = built_stores
    framing, declared, rows = unframed_session

    def _dies(*_: object) -> None:
        raise OSError("torn")

    torn_plan = mint.resolve_cycle_plan(
        framing, effective_config(declared.spec), declared.purpose, rows
    )
    with monkeypatch.context() as tearing, pytest.raises(OSError, match="torn"):
        tearing.setattr(type(stores.campaigns), "mint_cycle", _dies)
        mint_now([torn_plan], campaign_id="torn__000001")
    assert stores.campaigns.load_campaign("torn__000001") is None, (
        "a mint that died before its cycle left a campaign with none"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_reset_over_a_reshaped_ledger_drops_it_and_the_accounts_charges_with_it(
    built_stores: Stores, offline: Router, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root, account_usd = spent_campaign.root, spent_campaign.account_usd
    root_ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(root)))
    tokens_before = account_activity(stores, window="1d", group_by="model").total_tokens
    # The sends the Activity pane sums beside the cycles': a two-part send, a draft's, a framing's.
    with (
        scoped(ledger=root_ledger),
        scoped(book=spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
    ):
        parts.settle(
            Billed(TokenAccount(input=10, output=5), 0.02),
            Billed(TokenAccount(input=10, output=5), 0.03),
        )
    _pay(root_ledger, 0.04, input_tokens=300, output_tokens=100)
    _pay(root_ledger, 0.03, input_tokens=500, output_tokens=200)
    framed_total = account_usd()
    reshaped = _spent(stores, _minted(stores, offline).hop, 0.13)
    lines = [json.loads(line) for line in reshaped.read_text(encoding="utf-8").splitlines()]
    for line in lines:
        line.pop("money", None)
    write_jsonl(reshaped, lines)
    with pytest.raises(FileUnreadableError):
        read_line(CycleLayout.of_ledger(reshaped).cycle_dir, LEDGER_SPEND)
    activity = account_activity(stores, window="1d", group_by="model")
    billed = sum(sum(b.series_spend.values()) for b in activity.buckets)
    assert billed == pytest.approx(framed_total + 0.13), (
        "the Activity pane read another bill than the account's charges"
    )
    assert activity.total_tokens == tokens_before + 2_800 + 400 + 700 + 2 * 15, (
        "the Activity pane lost the sends of what was deleted or never minted"
    )
    # Each call's job ends with it, so no live job is in the reset's reach.
    calls = JobRegistry.attach(stores.jobs_dir)
    for job in calls.list_all():
        calls.release(job.job_id)
    apply_reset(plan_reset(stores.projects_root, tenant_id=None))
    assert not stores.campaigns.iter_campaign_dirs(), "a reset kept a campaign it cannot read"
    # The account's charges are run data until the operator is no longer a solo developer (§0011).
    assert account_usd() == 0.0, "a reset kept the account's charges"


@pytest.mark.usefixtures("account_bound")
def test_a_settle_whose_ledger_write_fails_still_closes_its_book_whole(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores = built_stores

    # Its part billed and the attempts that reported nothing free, never its bound held on top.
    def unwritable(*_: object, **__: object) -> None:
        raise OSError("the ledger's disk is full")

    after_reset = _minted(stores, offline).hop
    book = spend_book(1.0)
    with (
        scoped(ledger=CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(after_reset)))),
        monkeypatch.context() as patched,
        scoped(book=book),
        pytest.raises(OSError),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as send,
    ):
        patched.setattr("promptpotter.infrastructure.ledger.CycleEventLog.append", unwritable)
        send.settle(Billed(TokenAccount(input=2_000, output=400), 0.2))
    assert _room(book).usd == pytest.approx(1.0 - 0.2), (
        "a settle that raised left its book holding another sum than it billed"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_projection_raising_on_a_landed_bill_is_its_ledgers_one_warning(
    built_stores: Stores, offline: Router
) -> None:
    stores = built_stores

    # The part counts once, and the next bill lands with no second warning.
    class _Unwritable(Projection):
        derives = "unwritable.json"

        def _handle_token_usage(self, record: TokenUsageRecord) -> None:  # noqa: ARG002 -- routed by its annotation
            raise OSError("the readout's disk is full")

    faulted = _minted(stores, offline).hop
    faulted_ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(faulted)))
    book = spend_book(1.0)
    with (
        LedgerIndex.of(faulted_ledger.path).projecting() as held,
        scoped(ledger=faulted_ledger),
        scoped(book=book),
    ):
        held.add(_Unwritable())
        for _ in range(2):
            with admitted(
                CallLabel("backend", "backend"),
                SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
                model="openai/gpt-4o",
                provider="openrouter",
                paid_by="host",
            ) as send:
                send.settle(Billed(TokenAccount(input=2_000, output=400), 0.2))
    warned = [r.kind for r in ledger_records(faulted_ledger) if isinstance(r, RoundWarningRecord)]
    assert _room(book).usd == pytest.approx(1.0 - 2 * 0.2), (
        "a projection's raise on a landed bill counted its part twice, or unwound the next send"
    )
    assert warned == ["derived_file_stale"], "a projection's fault went unreported, or stormed"


@pytest.mark.usefixtures("account_bound")
def test_a_campaign_id_is_drawn_again_over_a_live_dir_a_tombstone_and_a_charged_id(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A charged id: one a landing wiped whose charges still name its ledger.
    campaigns = built_stores.campaigns
    prefix = dataset_id_prefix("ds1")
    live = campaigns.campaign_root_dir(f"{prefix}__aaaaaa") / "cycles"
    live.mkdir(parents=True)
    (live / "mark").write_text("live", encoding="utf-8")
    gone = CycleHop(campaign_id=f"{prefix}__bbbbbb", cycle_id="cycle-0")
    _sent_on(built_stores, laid_ledger(campaigns.cycle_dir(gone)), 0.1)
    assert campaigns.delete_campaign(f"{prefix}__bbbbbb", keep_results=True)
    wiped = CycleHop(campaign_id=f"{prefix}__dddddd", cycle_id="cycle-0")
    booked(
        built_stores.charges,
        Hold(
            hold_id="wiped",
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=0.1),
            resource="backend",
            node="cell",
            ledger=built_stores.charges.held_on(campaigns.ledger(wiped)),
        ),
    )
    drawn = iter(["aaaaaa", "bbbbbb", "dddddd", "cccccc"])
    monkeypatch.setattr("secrets.token_hex", lambda _n: next(drawn))
    assert campaigns.claim_campaign_id("ds1") == f"{prefix}__cccccc", (
        "a draw took a live campaign's, a deleted one's or a charged one's id"
    )
    assert [p.name for p in live.iterdir()] == ["mark"], "the draw wrote into a live campaign"
    assert (live / "mark").read_text(encoding="utf-8") == "live"


def test_a_delete_that_spent_nothing_commits_at_its_tombstone_and_its_id_is_never_drawn_again(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaigns = built_stores.campaigns
    prefix = dataset_id_prefix("ds1")
    hop = CycleHop(campaign_id=f"{prefix}__aaaaaa", cycle_id="cycle-0")
    campaigns.mint_cycle(hop)
    camp_dir = campaigns.campaign_root_dir(hop.campaign_id)
    with monkeypatch.context() as patched:

        def torn(path: Path) -> None:
            if path == camp_dir:
                raise OSError(f"killed while removing {path}")
            rmtree_robust(path)

        patched.setattr(campaign_store_module, "rmtree_robust", torn)
        with pytest.raises(OSError):
            campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    assert workspace_bank(campaigns.workspace).deleted(hop.campaign_id), (
        "a zero-spend delete torn at its tree read as live: it wrote no tombstone"
    )
    assert campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    drawn = iter(["aaaaaa", "cccccc"])
    monkeypatch.setattr("secrets.token_hex", lambda _n: next(drawn))
    assert campaigns.claim_campaign_id("ds1") == f"{prefix}__cccccc", (
        "a zero-spend delete's id was minted again"
    )


def test_a_reported_zero_of_reasoning_reaches_a_step_as_zero_and_none_as_unreported() -> None:
    said = {"prompt_tokens": 9, "completion_tokens": 4}
    zero = ReportedUsage.model_validate(
        {
            **said,
            "completion_tokens_details": {"reasoning_tokens": 0},
            "prompt_tokens_details": {"cache_write_tokens": 0},
        }
    ).tokens
    silent = ReportedUsage.model_validate(said).tokens
    wrote = ReportedUsage.model_validate(
        {**said, "prompt_tokens_details": {"cache_write_tokens": 5}}
    ).tokens
    assert zero.reasoning == 0, "a reported zero read as unreported"
    assert silent.reasoning is None, "an unreported part read as 0"
    # A row's step entry rides the wire, and the fold reads its account off it.
    folds = {
        name: TokenAccount.from_step_tokens({"n": StepUsage.from_wire(StepUsage(tokens).wire())})
        for name, tokens in (("wrote", wrote), ("zero", zero), ("silent", silent))
    }
    assert [(f.cache_write, f.reasoning) for f in folds.values() if f is not None] == [
        (5, None),
        (0, 0),
        (None, None),
    ], "a step's usage dropped a reported part, or reported one never sent"
    assert (silent + silent).reasoning is None and (silent + zero).reasoning == 0, (
        "a sum turned an unreported part into a count, or a reported one into nothing"
    )
    # Banked `llm_call` and `token_usage` lines, written when the parts were ints, still load.
    banked = {"node": "n", "usage": {"input": 9, "output": 4, "reasoning": 0, "cache_write": 0}}
    usage = LLMCallRecord.model_validate(banked).usage
    assert usage is not None and (usage.reasoning, usage.cache_write) == (0, 0)
    price = CallPrice(kind="backend", model=None, provider=None, read="unread", usd=None)
    parts = {"reasoning_tokens": 0, "cache_read_tokens": 0, "cache_write_tokens": 0}
    line = TokenUsageRecord.model_validate(
        {"node": "n", "input_tokens": 9, "output_tokens": 4, "money": price.model_dump(), **parts}
    )
    assert (line.reasoning_tokens, line.cache_write_tokens) == (0, 0)


# ---------------------------------------------------------------------------
# A refusal is a served row
# ---------------------------------------------------------------------------


@pytest.mark.usefixtures("run_bound")
def test_a_free_tier_refusal_says_a_sentence_per_pick_and_serves_its_doors_as_acts(
    free_fence: _FreeFence,
) -> None:
    tier = free_fence.boxed.tier
    picks = ["the task model a/b", "reasoning_effort none on the task model c/d"]
    refused = free_tier.outside_free_tier_refusal(picks, tier)
    assert refused is not None
    assert refused.message.startswith("The task model a/b is not part of the free tier yet. "), (
        refused.message
    )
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
    paper = campaign_config(
        "capo", 0, bench_trigger="at_end", knobs={"blocks": {"block_size": 30, "max_blocks": 10}}
    )
    half = campaign_config(
        "capo", 0, bench_trigger="at_end", knobs={"blocks": {"block_size": 30, "max_blocks": 5}}
    )
    wide_bench = half.model_copy(
        update={"dataset_split": half.dataset_split.model_copy(update={"bench": 151})}
    )
    for config, rows, refused in (
        (paper, 320, "pass_too_large"),
        (half, 320, None),
        (wide_bench, 471, "pass_too_large"),
    ):
        code = await _minted_code(world, config, rows)
        assert code == refused, f"a walk of {rows} rows minted as {code}"


async def test_a_model_id_no_list_holds_is_refused_at_the_mint_where_a_list_was_fetched(
    world: World,
) -> None:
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
        config = campaign_config(
            "capo", 0, bench_trigger="at_end", knobs={"capo_mutate": {"model": model}}
        )
        tokens = config.optimization.budget.model_copy(update={"usd": None, "tokens": 10**6})
        config = config.model_copy(
            update={"optimization": config.optimization.model_copy(update={"budget": tokens})}
        )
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
async def test_a_schema_with_no_model_to_validate_its_reply_is_refused_before_any_send(
    offline: Router,
) -> None:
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
            ChatRequest(_MESSAGES, "m", response_schema=_PLAN_WIRE),
            label=CallLabel("l1", "optimizer"),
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


async def test_a_draft_naming_a_model_no_list_holds_serves_the_mints_refusal(
    world: World,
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


# ---------------------------------------------------------------------------
# A head-to-head round is priced on its arm's own treatment, at the cells it bought
# ---------------------------------------------------------------------------


def _laddered(rung: str) -> dict[str, Any]:
    """The potter ablation arm *rung*, laid as an operator's node config lays it."""
    return {"optimization": {"nodes": {"escalation": {"config": {"escalation_ladder": rung}}}}}


# Two ladders of one optimizer billed $0.02 and $0.06 a round; a third ran no campaign.
def test_a_round_is_priced_on_its_arms_own_treatment_never_a_sibling_of_its_optimizer(
    built_stores: Stores, offline: Router
) -> None:
    ran = {
        usd: _minted(built_stores, offline, _laddered(r))
        for r, usd in (("full", 0.02), ("l1", 0.06))
    }
    digests = set()
    for usd, session in ran.items():
        log = CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(session.hop)))
        log.append(sent_call(built_stores.charges, log.path, usd, round=1))
        digest = arm_treatment(built_stores, session.bound_resolution).digest
        assert (
            digest == built_stores.campaigns.campaign(session.hop.campaign_id).treatment.digest
        ), "the price read a treatment the mint never hashed"
        held = optimizer_round_price(built_stores, digest)
        assert held is not None and (held.usd, held.campaigns) == pytest.approx((usd, 1)), (
            "a ladder's round was priced off its sibling's rounds"
        )
        digests.add(digest)
    assert len(digests) == 2, "vacuous: the ladders hashed one treatment"
    bound = ran[0.02].bound_resolution
    unrun = bound.configured_as(bound.cycle.config.overlaid(Layer("campaign", _laddered("l1_l2"))))
    assert optimizer_round_price(built_stores, arm_treatment(built_stores, unrun).digest) is None, (
        "a treatment no campaign ran was priced off a near one"
    )


# A CAPO line's two rounds, then two arms on its resolution: its own treatment, and one never run.
def test_a_round_is_priced_at_the_cells_its_treatment_bought_where_one_closed(world: World) -> None:
    ran = asyncio.run(world.campaign(optimizer="capo", rounds=2, rows=28))
    closes = [r for r in world.records(ran.hop) if isinstance(r, RoundClosedRecord) and r.round]
    bought = [
        sum(not replayed for walk in walks for _, _, replayed in walk)
        for walks in ((*c.cells.values(), *c.panel_cells.values()) for c in closes)
    ]
    res = ran.session.bound_resolution
    digest = arm_treatment(world.stores, res).digest
    held = optimizer_round_price(world.stores, digest)
    assert held is not None and held.cells is not None
    assert held.cells == pytest.approx(sum(bought) / 2), (
        "a round's cells were read off another count than the cells its closes bought"
    )
    plan = HeadToHeadPlan.model_validate(
        {
            "head_to_head_id": "plan",
            "dataset_name": "ds",
            "arms": {"ran": {"optimizer": "capo"}, "unrun": {"optimizer": "capo"}},
            "budgets": {"two": {"rounds": 2}},
        }
    )
    price = priced_head_to_head(
        plan.heads(),
        [(res, digest), (res, "unrun")],
        dataset_hash="bank",
        search=30,
        bench=10,
        cell=CellPrice(usd=0.001, seconds=None, cells=1),
        optimizers={digest: held, "unrun": None},
        cells_in_flight=1,
    )
    origin = min(res.cycle.config.sp_budget_origin, 30)
    assert [(arm.rounds_basis, arm.search_cells) for arm in price.arms] == [
        ("measured", origin + 2 * round(held.cells)),
        ("unmeasured", None),
    ], "an unmeasured round was priced at a bound, or a measured one off its cells"


# A provider's `error` stop, cut or whole, is a prefix as `length`'s is: a cut one was JSON-repaired
# into an answer with its defaults filled, and banked as said.
@pytest.mark.usefixtures("run_bound")
async def test_an_errored_reply_is_re_asked_never_repaired_into_an_answer(
    offline: Router,
) -> None:
    said = [completion(first, model="m") for first in ('{"plan": "abc', '{"plan": "abc"}')]
    whole = '{"plan": "abc", "decision": "keep"}'
    for errored in said:
        errored["choices"][0]["finish_reason"] = "error"
    # Each errored reply, then the re-ask's whole one.
    replies: Iterator[Said] = iter([said[0], whole, said[1], whole])
    offline.llm.says = lambda _body: next(replies)
    banked = []
    for _ in said:
        with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)):
            response = await keyed_client("groq").chat(
                ChatRequest(_MESSAGES, "m", response_model=_Plan),
                label=CallLabel("l1", "optimizer"),
            )
        banked.append(
            (
                _Plan.model_validate(response.parsed).decision,
                [a.finish_reason for a in response.schema_repair_errors],
                response.finish_reason,
            )
        )
    assert banked == [("keep", ["error"], "stop")] * 2, (
        "an errored reply was banked as an answer, or its re-ask lost the errored attempt"
    )


# 7. A head-to-head ends on its arms' ends


def test_several_runs_exit_on_their_worst_end() -> None:
    ok, paused, halted, failed = (
        StopOutcome.SUCCESS,
        StopOutcome.PAUSED,
        StopOutcome.HALTED,
        StopOutcome.FAILED,
    )
    for ends, code, why in (
        ([failed, ok], 1, "a failed arm fails the act"),
        ([ok, paused], 130, "a paused arm is no completion"),
        ([ok, None], 130, "an arm with no end filed is unobserved, never a success"),
        ([ok, halted], 0, "a halt concluded"),
        ([], 0, "nothing ran, nothing failed"),
    ):
        assert worst_exit(ends) == code, why


@pytest.mark.usefixtures("run_bound", "offline")
def test_the_terminals_head_to_head_exits_on_a_crashed_arm_naming_it(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], duel: _Duel
) -> None:
    # It printed each arm's phase word, `terminal`, whatever its stop, and exited 0.
    _split_bench(duel)

    def ended_on(*stops: StopReason) -> int:
        duel.ends[:] = stops
        h2h = f"duel-{len(duel.detached)}"
        argv = ["promptpotter", "head-to-head", "duel", "--head-to-head", h2h, "--arm", "a=capo"]
        argv += ["--arm", "b=capo,nodes.blocks.config.max_blocks=3", "--max-usd", "50"]
        monkeypatch.setattr(sys, "argv", [*argv, "--max-rounds", "1"])
        try:
            cli_main.main()
        except SystemExit as exc:
            return int(exc.code or 0)
        return 0

    assert ended_on(StopReason.ROUNDS_BUDGET, StopReason.CRASHED) == 1, "a crashed arm exited 0"
    said = capsys.readouterr().out
    crashed = STOP_REASON_INFO[StopReason.CRASHED].label
    assert any(line.strip().startswith("b:") and crashed in line for line in said.splitlines()), (
        said
    )
    assert ended_on(StopReason.ROUNDS_BUDGET, StopReason.ROUNDS_BUDGET) == 0


# 8. A price is what was measured


def test_a_search_buys_what_its_point_funds_at_a_measured_round_and_nothing_where_unmeasured() -> (
    None
):
    # Origin 2 cells; a measured round 4 cells at $0.25 and $1 of optimizer calls: $2 a round.
    rows: list[tuple[Budget, int | None, tuple[int, int, int] | None]] = [
        (Budget(usd=10.0), 4, (4, 5, 20)),  # the fifth round opens and is cut 2 cells in
        (Budget(rounds=3), 4, (3, 3, 14)),
        (Budget(usd=10.0, rounds=2), 4, (2, 2, 10)),
        (Budget(usd=0.25), 4, (0, 0, 1)),  # the origin is cut where the usd runs out
        (Budget(usd=9.0), 4, (4, 4, 18)),  # $0.50 left opens no round its call would overrun
        (Budget(rounds=3), None, None),
        (Budget(usd=10.0), None, None),
    ]
    for point, per_round, bought in rows:
        assert (
            _search_bought(point, origin=2, per_round=per_round, cell_usd=0.25, optimizer_usd=1.0)
            == bought
        ), f"{point} at {per_round} cells a round"
    with pytest.raises(OperatorInputError) as refused:
        _search_bought(Budget(), origin=2, per_round=None, cell_usd=0.25, optimizer_usd=1.0)
    assert refused.value.code == "budget_unbounded", "an unmeasured arm escaped its point's refusal"
