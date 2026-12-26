"""The host coupon (`domain/money_admit.py`, `store/user_store.py`): a remote backend's cells on the
box's keys."""

import asyncio
import dataclasses
from collections.abc import Callable, Coroutine
from contextlib import AbstractAsyncContextManager
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import defaulted_config, fact_root
from offline_world import Router
from pydantic import SecretStr
from rules.spend_values import _CELLS

from edges.factories import booked, sent_call, spend_book
from edges.spend_world import (
    _BENCH,
    _OWN_ONLY,
    _UNPRICED_CELLS,
    _WEB,
    _account_stores,
    _admitted,
    _at,
    _bill,
    _charges,
    _FreeFence,
    _launch_admitted,
    _minted,
    _other,
)
from promptpotter import connectors
from promptpotter.application import free_tier
from promptpotter.application.account import account_of, set_coupon
from promptpotter.application.commands.measuring import grade_line_bench
from promptpotter.application.jobs.launcher.admission import account_wallet, paid_call, paid_pass, sends_on
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.read_params import coupon_status
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.job import CampaignLaunch, LaunchMove
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.money_admit import AllowanceState, CallAsk, ProviderSend, Send, sends_draw_coupon
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.records.money import Bill, CallPrice, Hold
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import CallLabel, SendBound
from promptpotter.infrastructure.llm.wallet import keyed_client, paying_key, provider_send
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    ErrorCategory,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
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


def _call(stores: Stores, provider: str, most: Budget) -> AbstractAsyncContextManager[None]:
    return paid_call(stores, CallAsk(provider_send(stores.api_keys.load(), provider), most))


async def _turn(stores: Stores, _net: Router, provider: str = "openrouter") -> None:
    async with _call(stores, provider, Budget(usd=0.01)):
        keyed_client(provider)


async def _beside_a_turn(stores: Stores, net: Router) -> None:
    """A turn beside a check-in no rate bounds, so it holds what the coupon has left."""
    async with _call(stores, "openrouter", Budget()):
        await _turn(stores, net)


async def _on_a_key_gone(stores: Stores, _net: Router) -> None:
    """A check-in admitted on the account's own key, removed before it sends."""
    stores.api_keys.put("openrouter", SecretStr("sk-own"))
    async with _call(stores, "openrouter", Budget(usd=0.01)):
        stores.api_keys.remove("openrouter")
        keyed_client("openrouter")


async def _bench(stores: Stores, net: Router) -> None:
    hop = (await asyncio.to_thread(_minted, stores, net)).hop
    await grade_line_bench(stores=stores, at=_at(stores, hop), acting="bench")


async def _beside_a_scoring_pass(stores: Stores, _net: Router) -> None:
    """A launch beside a scoring pass that declared nothing, so holds what the coupon has left."""
    held = paid_pass(stores=stores, pass_kind=MeasurementRole.VERIFY, at=None, declared=Budget(), sends=_CELLS)
    async with held as pass_book:
        assert pass_book.reserve.usd, "guard: the pass held none of the coupon"
        payer = await asyncio.to_thread(account_of, stores)
        slots = JobRegistry.attach(stores.jobs_dir)
        await asyncio.to_thread(_launch_admitted, stores, slots, payer, "job-a", Budget())


_SPENT_THE_COUPON = {
    "model": "openai/gpt-4o",
    "input_tokens": 1_000,
    "output_tokens": 500,
    "cost_usd": _FACE.usd_amount,
}


_UNPRICEABLE = {"model": "openai/gpt-oss-20b:nitro", "input_tokens": 400_000, "output_tokens": 100_000}


_UNBOUNDED = (None, None)


class _Coupon(NamedTuple):
    """The coupon the host sets over what the account was charged (`set_coupon`), and a bill landing after it."""

    face: Budget
    afresh: bool
    late_usd: float = 0.0


def _coupon_set(stores: Stores, user: User, coupon: _Coupon) -> None:
    set_coupon(fact_root().projects_root, user.user_id, coupon.face, afresh=coupon.afresh)
    # Read before the late bill and after it, before the launch reads: a window resumed past it would draw it twice.
    coupon_status(stores)
    if coupon.late_usd:
        late = Hold(
            hold_id="late",
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=coupon.late_usd, tokens=0),
            resource="backend",
            node="cell",
            ledger="late.jsonl",
        )
        booked(stores.charges, late, _bill("late", coupon.late_usd))
        coupon_status(stores)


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
    coupon: _Coupon | None = None


def _doors() -> tuple[_Door, ...]:
    """The coupon bounds only what the box's keys pay."""
    full = Budget(usd=_FACE.usd, tokens=_FACE.tokens)
    hand_set = Budget(usd=50.0, tokens=50_000)
    unadmitted = {"admitted": False, "reserve": Budget()}
    face_usd = _FACE.usd_amount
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
        # The account's one grace: a live launch holding it whole leaves the next none.
        _Door(HostAllowanceExhaustedError, issuer=_WEB, face=full, spent=_UNPRICEABLE, running={"admitted": True, "reserve": Budget(usd=settings.UNPRICED_GRACE_USD)}),
        _Door(_UNBOUNDED, _UNBOUNDED),
        _Door((10.0, None), (20.0, None), _WEB, hand_set, declared=10.0),
        _Door(HostAllowanceExhaustedError, issuer=_WEB, spent=_SPENT_THE_COUPON),
        _Door(_UNBOUNDED, (0, 0), _WEB, sends=_OWN_ONLY, spent=_SPENT_THE_COUPON),
        # A coupon the host sets over a bill draws it; one set afresh draws from now, a bill after it once.
        _Door(_UNBOUNDED, (face_usd, None), _WEB, spent=_SPENT_THE_COUPON, coupon=_Coupon(Budget(usd=2 * face_usd), afresh=False)),
        _Door(_UNBOUNDED, (face_usd, None), _WEB, spent=_SPENT_THE_COUPON, coupon=_Coupon(Budget(usd=face_usd), afresh=True)),
        _Door(_UNBOUNDED, (0.75 * face_usd, None), _WEB, spent=_SPENT_THE_COUPON, coupon=_Coupon(Budget(usd=face_usd), afresh=True, late_usd=face_usd / 4)),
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
        *(_Door(HostAllowanceExhaustedError, issuer=_WEB, paid=paid) for paid in (_beside_a_turn, _on_a_key_gone)),
        # A scoring pass holds its reservation against a launch beside it.
        _Door(HostAllowanceExhaustedError, issuer=_WEB, face=Budget(usd=1.0), paid=_beside_a_scoring_pass),
    )  # fmt: skip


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
            user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01T00:00:00Z")
            stores = _account_stores(issuer=door.issuer, user=user, spent=door.spent, face=door.face)
            registry = JobRegistry(stores.jobs_dir, capacity=1)
            if door.coupon is not None:
                _coupon_set(stores, user, door.coupon)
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
    # A compare arm's bench sends its meter leaves uncounted still draw the coupon's reserve; an
    # unpriced one never goes out.
    send = SendBound(input_tokens=1, output_tokens=1, usd=0.04)
    compared = CycleEventLog(tmp_path / "compared.jsonl")
    graded = spend_book(None, usd_reserve=0.05, meters="search_incurred", metered_on=compared.path)
    compared.append(sent_call(_charges(), compared.path, 0.03, kind="bench", parent=graded.hold_id))
    with pytest.raises(HostAllowanceExhaustedError):
        graded.hold(send, _BENCH, what="b", paid_by="host", ledger="b")
    unpriced_send = SendBound(input_tokens=1, output_tokens=1, usd=None)
    with pytest.raises(SendRefusedError) as unpriced:
        graded.hold(unpriced_send, CallLabel("d", "diagnostic"), what="d", paid_by="host", ledger="d")
    assert unpriced.value.category is ErrorCategory.NO_RATE, "an unpriced bench send went out"


@pytest.mark.usefixtures("run_bound")
def test_an_accounts_own_key_wins_and_the_boxs_key_sends_only_on_a_live_coupon(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    # Per provider; the box's refusal names the provider an own key would free. An account no door above rated.
    user = User(user_id="sub-8", tenant_id="sub-8", created_at="2026-01-01")
    spent_out = _account_stores(issuer=_WEB, user=user, spent=_SPENT_THE_COUPON, own_key="openrouter")
    own = paying_key(spent_out.api_keys.load(), "openrouter")
    assert own is not None and (own.paid_by, own.secret.get_secret_value()) == ("user", "sk-own"), (
        "an account's own key lost to the box's"
    )
    asyncio.run(_turn(spent_out, offline))

    with pytest.raises(HostAllowanceExhaustedError) as box_paid:
        asyncio.run(_turn(spent_out, offline, "openai"))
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


@pytest.mark.usefixtures("run_bound", "offline")
def test_start_refuses_on_the_free_tier_what_its_fence_leaves_outside(free_fence: _FreeFence) -> None:
    boxed, keyed, oss, config, schema, layered = free_fence

    def optimizer_on(effort: str) -> CampaignConfig:
        luna = {"model": "openai/gpt-6-luna", "reasoning_effort": effort}
        overlay = {"optimization": {"nodes": {"l1_generate": {"config": luna}}}}
        return layered.overlaid(Layer("campaign", overlay))

    sent = 'model("openai/dear", render(j_rubric), provider="openrouter", temperature=0.0, max_tokens=16)'
    grader = {"j_rubric": repr("Grade."), "j": f'score_of({sent}, {{"A": 1.0}}, pick="first")'}
    judged = layered.overlaid(Layer("campaign", {"evaluator": grader}))
    user = User(user_id="nodes-keyed", tenant_id="nodes-keyed", created_at="2026-01-01")
    own = _account_stores(issuer=_WEB, user=user, spent=None, own_key="openrouter")

    def task_on(calls: list[NodeCall] | None) -> free_tier.FreeFence:
        """A task keying its own sends, fenced by the providers its nodes name (`free_fence`)."""
        fence = free_tier.free_fence(own, connectors.CONNECTORS.get("dspy"), calls)
        assert fence is not None, f"guard: a task on {calls} left no fence"
        return fence

    own_keyed, box_keyed = NodeCall(model="m", provider="openrouter"), NodeCall(model="m", provider="anthropic")
    for run, effort, steps, fence, outside in (
        (layered, "low", ["llm_only"], boxed, 0),
        (layered, "none", ["llm_only"], boxed, 1),
        # The axis left open: the optimizer could search any rung of either model, so Start refuses it.
        (config, "low", ["llm_only"], boxed, 2),
        (layered, "low", ["web_search", "llm_only"], boxed, 1),
        (optimizer_on("medium"), "low", ["llm_only"], boxed, 0),
        (optimizer_on("high"), "low", ["llm_only"], boxed, 1),
        (optimizer_on("high"), "low", ["llm_only"], keyed, 0),
        # The fence walks every call a run sends, a grader's model included.
        (judged, "low", ["llm_only"], boxed, 1),
        # An own key frees a task whose every node it keys; one node on the box's key, or none
        # bound, fences it.
        (layered, "none", ["llm_only"], task_on([own_keyed]), 0),
        (layered, "none", ["llm_only"], task_on([own_keyed, box_keyed]), 1),
        (layered, "none", ["llm_only"], task_on(None), 1),
        (layered, "none", ["llm_only"], keyed, 1),
    ):
        params = {"steps": steps, "llm_only": {"model": oss, "reasoning_effort": effort}}
        off = free_tier.outside_free_tier(
            select_optimizer(run.optimization, fact_root()).model_calls(run.evaluator),
            PipelineParams.model_validate(params),
            schema.narrow(run.optimizer_narrowing),
            fence,
        )
        assert len(off) == outside, f"Start ran {off or params} on the free tier, or refused it"
    assert isinstance(free_tier.outside_free_tier_refusal(off, fence.tier), PayloadInvalidError)
