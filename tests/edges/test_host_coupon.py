"""The host coupon (`domain/money_admit.py`, `store/user_store.py`): a remote backend's cells on the
box's keys."""

import asyncio
import dataclasses
import json
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import defaulted_config, fact_root, workspace
from offline_world import Router
from pydantic import SecretStr
from rules.spend_values import _CELLS, _OPENED

from edges.factories import booked, run_holding, sent_call, spend_book
from edges.spend_world import (
    _BENCH,
    _OPTIMIZER,
    _OWN_ONLY,
    _UNPRICED_CELLS,
    _WEB,
    _account_stores,
    _admitted,
    _at,
    _bill,
    _charges,
    _drawn,
    _FreeFence,
    _launch_admitted,
    _minted,
    _other,
    _web_account,
)
from promptpotter import connectors
from promptpotter.application import free_tier
from promptpotter.application.account import account_of, set_coupon
from promptpotter.application.bench.line import live_cycle_run
from promptpotter.application.commands.measuring import grade_line_bench
from promptpotter.application.jobs.launcher.admission import account_wallet, paid_call, paid_pass, sends_on
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.read_params import coupon_status
from promptpotter.application.run_stop import run_end
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.job import CampaignLaunch, LaunchMove
from promptpotter.domain.layer_fold import Layer, fold_layers
from promptpotter.domain.money_admit import AllowanceState, ProviderSend, Send, sends_draw_coupon
from promptpotter.domain.phases import CampaignPhase, PauseCause, StopReason
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.records.money import Bill, CallPrice, Hold
from promptpotter.domain.records.run_phase import PhaseRecord, RunPhaseRecord
from promptpotter.domain.spend import Budget, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog, append_record
from promptpotter.infrastructure.llm import pricing, telemetry
from promptpotter.infrastructure.llm.spend_book import CallLabel, SendBound
from promptpotter.infrastructure.llm.wallet import keyed_client, paying_key, provider_send
from promptpotter.infrastructure.store.account_spend import spent_under
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    CycleBusyError,
    ErrorCategory,
    FileUnreadableError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
    NotFoundError,
    PayloadInvalidError,
    RateLimitedError,
    SendRefusedError,
)
from promptpotter.shared.identity import acting_principal
from promptpotter.shared.measurement_context import MeasurementRole

_FACE = Budget.amount(settings.HOST_COUPON.usd or 0.0, settings.HOST_COUPON.tokens or 0)


def _running(stores: Stores, registry: JobRegistry, *, admitted: bool, reserve: Budget) -> None:
    """Another run of the account holding *reserve*, admitted or still at its gate."""
    held = registry.create(
        user_id=str(stores.identity.user_id),
        principal_id=acting_principal(stores.identity).id,
        workspace=stores.campaigns.workspace,
        hop=None,
        holder=CampaignLaunch(dataset_name="d", slot="machine"),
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


_UNPRICEABLE = {"model": "openai/gpt-oss-20b:nitro", "input_tokens": 400_000, "output_tokens": 100_000}


_UNBOUNDED = (None, None)


@pytest.mark.usefixtures("run_bound")
def test_a_price_off_our_rate_table_is_recorded_beside_spend_never_as_spend(tmp_path: Path, offline: Router) -> None:
    """TWO units, because a price needs a rate on file and a token count never does (decisions.md § 0003)."""
    offline.rates = {"openrouter/openai/gpt-4o": {"input_cost_per_token": 1e-6, "output_cost_per_token": 2e-6}}
    assert pricing.refresh_rates(force=True).fault is None, "the world's price list was not fetched"
    usage = TokenAccount(input=400_000, output=100_000)
    price = telemetry.call_price(
        "optimizer", usage, model="openai/gpt-4o", provider="openrouter", served_by=None, cost_usd=None, recorded=None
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
        _Door(HostAllowanceExhaustedError, issuer=_WEB, running={"admitted": True, "reserve": full}),
        _Door(RateLimitedError, issuer=_WEB, running=unadmitted),
        _Door(_UNBOUNDED, (settings.UNPRICED_GRACE_USD, _FACE.token_amount - 500_000), _WEB, full, spent=_UNPRICEABLE),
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
        _Door(HostAllowanceExhaustedError, issuer=_WEB, sends=(*_CELLS, *_OWN_ONLY), spent=_SPENT_THE_COUPON),
        *(
            _Door(HostAllowanceExhaustedError, issuer=_WEB, spent=_SPENT_THE_COUPON, paid=paid)
            for paid in (_turn, _bench)
        ),
    )


def _launch(door: _Door, user: User, stores: Stores, registry: JobRegistry) -> tuple[Budget, Budget]:
    declared = Budget() if door.declared is None else Budget(usd=door.declared)
    sends = _CELLS if door.sends is None else door.sends
    return _launch_admitted(stores, registry, user, "job-a", declared, sends=sends)


@pytest.mark.usefixtures("run_bound")
def test_every_paid_door_admits_its_declared_ceiling_and_holds_what_the_coupon_has_left(
    tmp_path: Path, offline: Router
) -> None:
    for n, door in enumerate(_doors()):
        # A home per door, as an install is, so no door reads another's jobs or spend.
        with pytest.MonkeyPatch.context() as home:
            home.setenv("PROMPTPOTTER_HOME", str(tmp_path / f"door-{n}"))
            user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
            stores = _account_stores(issuer=door.issuer, user=user, spent=door.spent, face=door.face)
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
                    assert binds == ("allowance" if door.issuer else "run"), f"door {n}: names {binds}"
                continue
            knocked, reserve = _launch(door, user, stores, registry)
            assert (knocked.usd, knocked.tokens) == door.admits, (
                f"door {n}: a launch was admitted under another ceiling than its campaign declared"
            )
            assert (reserve.usd, reserve.tokens) == pytest.approx(door.reserves), (
                f"door {n}: the coupon held back another amount than it has left for the run"
            )


@pytest.mark.usefixtures("run_bound")
def test_a_cycle_retaken_after_a_killed_bench_pass_closes_its_dead_bracket(offline: Router) -> None:
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
    killed = _account_stores(issuer=_WEB, user=user, spent=None)
    held = _minted(killed, offline).hop
    CycleEventLog.open(CycleDir(killed.campaigns.cycle_dir(held))).append(
        PhaseRecord(phase=CampaignPhase.BENCH, step="enter")
    )

    async def _retaken() -> bool:
        async with paid_pass(
            stores=killed, pass_kind=MeasurementRole.BENCH, at=_at(killed, held), declared=Budget(), sends=_CELLS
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
    spent_out = _account_stores(issuer=_WEB, user=user, spent=_SPENT_THE_COUPON, own_key="openrouter")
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
            price=CallPrice(kind="optimizer", model="gpt-x", provider="openrouter", read="reported", usd=5.0),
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
        assert provider_send(fresh.api_keys.load(), "groq").payer is None, "a provider no key holds read as paid"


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
        config = defaulted_config({"pipeline_overlay": {f"n{i}": {"model": m} for i, m in enumerate(models)}})
        cells, *_ = sends_on(stores, config, connector)
        assert (cells.payer, sends_draw_coupon((cells,))) == (payer, payer == "host"), (
            f"{models} on a {'library' if connector.holds_own_sends else 'remote'} backend "
            f"was planned as paid by {cells.payer}"
        )


# One bill, read by each coupon the host sets over it in turn.
def test_a_coupon_the_host_sets_is_served_and_afresh_draws_from_now_leaving_the_bill_whole() -> None:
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
    assert (fresh.host_key_spend, stores.charges.path.read_bytes()[: len(bill)]) == (lifetime, bill), (
        "a start afresh moved the bill or the account's lifetime spend"
    )
    set_coupon(projects, "sub-9", Budget(usd=_FACE.usd_amount / 2), afresh=False)
    assert coupon_status(stores).used_share == 0.0, "a new face undid the start afresh"
    with pytest.raises(NotFoundError):
        set_coupon(projects, "sub-0", Budget(usd=1.0), afresh=False)


# A coupon's window sums on from its grant (`Money.coupon_spent`).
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
    assert run_end(past.value).reason is StopReason.HOST_ALLOWANCE, "a run stopped past the coupon read as another stop"
    book.hold(send, _OPTIMIZER, what="o", paid_by="user", ledger="o")


@pytest.mark.usefixtures("run_bound")
def test_a_compare_arms_uncounted_bench_sends_still_draw_the_coupons_reserve(tmp_path: Path) -> None:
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
    for n, (issuer, face, on_tier) in enumerate(((_WEB, None, True), (None, None, False), (_WEB, hand_set, False))):
        stores = _account_stores(issuer=issuer, user=_other(user, f"tier-{n}"), spent=None, face=face)
        assert free_tier.on_free_tier(stores) is on_tier, f"account {n} sits on the wrong side of the tier"


@pytest.mark.usefixtures("run_bound", "offline")
def test_the_tier_fences_a_provider_only_where_the_boxs_key_pays_it(free_fence: _FreeFence) -> None:
    boxed, keyed, _, _, _, _ = free_fence
    assert "openrouter" in boxed.providers and "openrouter" not in keyed.providers, (
        "the tier fenced a provider the account's own key pays, or freed one the box pays"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_dollar_ceiling_admits_only_a_route_a_rate_prices(offline: Router) -> None:
    offline.rates = {"openai/dear": {"input_cost_per_token": 5e-8, "output_cost_per_token": 6e-7}}
    assert pricing.refresh_rates(force=True).fault is None, "the world's price list was not fetched"
    assert (pricing.route_priced("x", "openai"), pricing.route_priced("dear", "openai")) == (False, True), (
        "a dollar ceiling would admit a route no rate prices"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_task_keying_its_own_sends_is_fenced_by_the_providers_its_nodes_name() -> None:
    """`application/free_tier.py::free_fence`: an account's own key frees the task its nodes send on it."""
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
    stores = _account_stores(issuer=_WEB, user=_other(user, "keyed"), spent=None, own_key="openrouter")
    dspy = connectors.CONNECTORS.get("dspy")
    for calls, fenced in (
        ([NodeCall(model="m", provider="openrouter")], False),
        ([NodeCall(model="m", provider="openrouter"), NodeCall(model="m", provider="anthropic")], True),
        # Bound to no node, any provider may be sent on.
        (None, True),
    ):
        fence = free_tier.free_fence(stores, dspy, calls)
        assert fence is not None and fence.task is fenced, f"the fence read {calls} as fenced={not fenced}"


def test_a_free_check_in_measures_on_twenty_cells_at_its_models_lowest_rung(free_fence: _FreeFence) -> None:
    boxed, _, _, _, schema, layered = free_fence
    assert (
        layered.sp_budget_origin,
        layered.optimization.nodes["adaptive_queue"].config["sp_budget_round"],
        free_tier.free_tier_overlay(layered, schema, boxed),
    ) == (20, 20, {"llm_only": {"reasoning_effort": "low"}}), (
        "a free check-in measured on more cells, or launched above its model's lowest rung"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_searched_model_axis_offers_and_starts_the_tiers_models_alone(free_fence: _FreeFence) -> None:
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
def test_start_refuses_on_the_free_tier_what_its_fence_leaves_outside(free_fence: _FreeFence) -> None:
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
    routed: dict[str, object] = {"pipeline_overlay": {"llm_only": {"model": "a/x", "route_order": ["Groq"]}}}
    later = {"pipeline_overlay": {"llm_only": {"model": "b/y"}}}
    moved = fold_layers(CAMPAIGN_RULE, [Layer("dataset", routed), Layer("campaign", later)])
    assert moved.document["pipeline_overlay"] == {"llm_only": {"model": "b/y"}}, (
        "a campaign layer moved the model under a route naming the old model's hosts"
    )


@pytest.mark.usefixtures("run_bound", "offline")
def test_the_fence_walks_every_call_a_run_sends_a_judges_model_included(free_fence: _FreeFence) -> None:
    boxed, _, oss, _, schema, layered = free_fence
    judge = {
        "name": "j",
        "stages": [{"role": "grade", "model": "openai/dear", "provider": "openrouter", "temperature": 0.0}],
    }
    judged = layered.overlaid(Layer("campaign", {"judges": {"j": judge}}))
    tiered_params = PipelineParams.model_validate(
        {"steps": ["llm_only"], "llm_only": {"model": oss, "reasoning_effort": "low"}}
    )
    calls = select_optimizer(judged.optimization, fact_root()).model_calls(judged.judges)
    space = schema.narrow(judged.optimizer_narrowing)
    assert free_tier.outside_free_tier(calls, tiered_params, space, boxed) == ["the judge model openai/dear"], (
        "a judge on a model the tier does not list ran free"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_paid_verb_never_bills_a_cycle_its_producer_still_holds(offline: Router) -> None:
    operator = User(user_id="op", tenant_id="op", created_at="")
    held_stores = _account_stores(issuer=None, user=operator, spent=None)
    held = _minted(held_stores, offline).hop
    cycle_dir = held_stores.campaigns.cycle_dir(held)
    producer = run_holding(held_stores, held)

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
    CycleEventLog.open(CycleDir(cycle_dir)).append(RunPhaseRecord.stop(StopReason.PAUSED, cause=PauseCause.INTERRUPT))
    with pytest.raises(CycleBusyError):
        asyncio.run(bill_held())
    JobRegistry.attach(held_stores.jobs_dir).release(producer)
    asyncio.run(bill_held())


@pytest.mark.usefixtures("run_bound")
def test_a_scoring_pass_holds_a_slot_and_its_reservation_against_a_launch_beside_it() -> None:
    passing = _web_account("sub-8")
    passing.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    payer = account_of(passing)
    slots = JobRegistry.attach(passing.jobs_dir)

    def launch_beside() -> Budget:
        launch = slots.request_slot(
            user_id="sub-8",
            principal_id="sub-8",
            workspace=passing.campaigns.workspace,
            holder=CampaignLaunch("ds1", slot="machine"),
        )
        try:
            return _launch_admitted(passing, slots, payer, launch.job_id, Budget())[1]
        finally:
            slots.release(launch.job_id)

    async def pass_beside() -> None:
        async with paid_pass(
            stores=passing, pass_kind=MeasurementRole.VERIFY, at=None, declared=Budget(), sends=_CELLS
        ) as pass_book:
            assert pass_book.reserve.usd == pytest.approx(1.0), (
                "a pass declared nothing and did not hold the coupon's headroom"
            )
            assert pass_book.allotment.usd is None, "a pass that declared nothing took a ceiling"
            assert len(machine_status(slots, identity=passing.identity).running) == 1, (
                "a paid pass ran beside the machine's slot count"
            )
            with pytest.raises(HostAllowanceExhaustedError):
                await asyncio.to_thread(launch_beside)

    asyncio.run(pass_beside())
    assert not machine_status(slots, identity=passing.identity).running, "a pass kept its slot past its exit"
    assert launch_beside().usd == pytest.approx(1.0), "the pass kept its reservation past its exit"
