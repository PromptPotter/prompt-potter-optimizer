"""What the spend edge files share: a provider that bills, a priced wire, a ledger's charges, a line of
forks."""

import asyncio
import contextlib
import dataclasses
import random
import ssl
import time
import uuid
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, NamedTuple

import httpx
from factories import LAUNCHED_DATASET, defaulted_config, ledger_records, pipeline_schema, samples, workspace
from offline_world import Router, Said, completion
from pydantic import BaseModel, SecretStr
from rules.spend_values import _CELLS, _OPENED
from world import Shared, World, mint_now

from edges import identity_world
from edges.factories import backend_client, booked, claimed, launched_bank, seat_definitions, sent_call, spend_book
from promptpotter.application import free_tier
from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.commands.cycle_acts import change_run_limits
from promptpotter.application.commands.dispatcher import Applier, CommandCall, CommandDispatcher, DispatchedToCycle
from promptpotter.application.commands.launching import cut_read
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.initialization import mint
from promptpotter.application.jobs.launcher.opening import open_spend_book
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.run_stop import budget_stop
from promptpotter.application.scoring.sample_measurement import CellEnvelope, cell_billing
from promptpotter.application.session import InnerSpawnContext, Launch, Session
from promptpotter.connectors.termnorm import TermNormSession
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle, Optimize
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    ArmRequest,
    ChangeRunLimitsPayload,
    ForkCyclePayload,
    HeadToHeadRequest,
    MintHeadToHeadPayload,
)
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.dashboard_rows import ArmedCaps
from promptpotter.domain.draft_edit import OptimizationOverrides
from promptpotter.domain.job import CampaignLaunch, Job, LaunchMove, PaidCall
from promptpotter.domain.l4.cells import InnerCells, PinnedCell
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.money_admit import BackendCells, ProviderSend, Send, job_hold, launch_admitted, wallet_on
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.records.money import Bill, CallPrice, Hold, PriceRead, RootFiling, TokenUsageRecord
from promptpotter.domain.spend import MONEY_AXES, Amount, Budget, HeldBudget, KeySource, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import pricing
from promptpotter.infrastructure.llm.base import ChatMessage, ChatRequest
from promptpotter.infrastructure.llm.pricing import Rate
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget
from promptpotter.infrastructure.llm.spend_book import (
    Billed,
    CallLabel,
    ReportedSpend,
    SendBound,
    SendOutcome,
    SpendBook,
    admitted,
)
from promptpotter.infrastructure.llm.wallet import account_stores, coupon_terms, keyed_client
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.identity import IdentityContext, TenantId, UserId, acting_principal


def _admitted(stores: Stores, registry: JobRegistry, job_id: str, reserve: Budget) -> None:
    """Admitted as `admit_job` admits it: its hold on the account, then the stamp."""
    stores.charges.file(job_hold(job_id, reserve, None))
    registry.move(job_id, LaunchMove.ADMIT)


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
        holder=CampaignLaunch("ds1", slot="host"),
    )
    _admitted(stores, registry, job.job_id, Budget() if reserve is None else reserve)
    return HeldBudget(
        admitted=admitted,
        standing=Budget() if standing is None else standing,
        job_id=job.job_id,
        share=admitted.only(MONEY_AXES),
        step_rounds=step_rounds,
    )


def _room(book: SpendBook) -> Amount:
    """What *book* still admits, as its account's money stands now."""
    return book.left(book.charges.money())


def _share_of(stores: Stores, job: Job) -> Budget:
    """*job*'s claim of the cycle it landed on, at its latest bound."""
    claim = None if job.hop is None else stores.campaigns.claim(job.hop, job.job_id)
    assert claim is not None, f"job {job.job_id} claimed no cycle"
    return claim.bound


def _armed(stores: Stores, hop: CycleHop | None, held: HeldBudget) -> SpendBook:
    """A run's book, live on its job and its cycle's records where it has one; its share lands
    there first, as admission lands it, unless one already stands."""
    if hop is not None and stores.campaigns.claimer(hop) is None:
        claimed(stores, hop, held.job_id, held.share)
    return open_spend_book(held, stores=stores, hop=hop, meters="bill", opened=time.monotonic(), live=hop is not None)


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
    dispatched = DispatchedToCycle(dispatcher, CommandCall(payload, command_id="limits", door=Door.HOST), at)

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
    return identity_world._opened(stores, LAUNCHED_DATASET)


def _minted(stores: Stores, net: Router, layer: dict[str, Any] | None = None) -> Session:
    """A campaign of *stores*' account minted through the real door, nothing run: the opened
    session, *layer* laid over its config, the plan resolved and minted. The session is bound to
    its root cycle."""
    session, config = _opened(stores, net)
    if layer is not None:
        config = config.overlaid(Layer("campaign", layer))
    plan = mint.resolve_cycle_plan(session, config, Optimize(), session.bank.samples)
    return mint_now([plan], campaign_id=mint.fresh_campaign_id(session))[0]


def _line(world: World, forks: int, ran: Shared | None = None) -> list[CycleHop]:
    """A campaign the world ran (*ran*'s copy, else its origin alone: another account mints its
    own), then *forks* cut off its origin by the operator's fork door."""
    if ran is None:
        root = asyncio.run(world.campaign(rounds=0, rows=24)).hop
    else:
        root, world = ran.made, world.adopt(ran)
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id)
    read = cut_read(world.stores, world.stores.campaigns.campaign_cycle(root), asked)
    # Offshoots: each mint is its whole fork.
    return [root, *(cut_operator_fork(world.stores, asked, read) for _ in range(forks))]


_MESSAGES: list[ChatMessage] = [{"role": "user", "content": "q"}]


def _priced(rate: Rate | None) -> tuple[float | None, ...] | None:
    if rate is None:
        return None
    return (
        rate.input_cost_per_token,
        rate.output_cost_per_token,
        rate.cache_creation_input_token_cost,
        rate.cache_read_input_token_cost,
    )


def _billed(*parts: Billed) -> SendOutcome:
    return SendOutcome(sent=True, may_have_billed=True, reported=ReportedSpend(parts))


class _Plan(BaseModel):
    plan: str
    decision: str = ""


def _inner_seat(stores: Stores, seats: InnerCells, *, opens: bool = True) -> tuple[InProcessWorkload, Sample]:
    """An outer cycle's one seat on the workload its spawn lays, and the cell that asks it; one
    that never *opens* its session reads no seat definition."""
    stores.campaigns.mint_cycle(owner := CycleHop(campaign_id="ppself__aaaaaa", cycle_id="cycle_deadbeef0000"))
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


def _sent_on(stores: Stores, ledger: CycleEventLog, cost_usd: float | None, **fields: Any) -> None:
    """One call billed onto *ledger*, its hold and bill on *stores*' account's book."""
    ledger.append(sent_call(stores.charges, ledger.path, cost_usd, **fields))


# 1. A campaign's ceiling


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
    """A ledger's send or replay at the price the account's book files it."""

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
            booked = book.booked(r.money)
            assert booked is not None, f"{r.node}: its book files no price"
            filed = (r.node, r.input_tokens, r.output_tokens, r.cache_read_tokens, r.root_filing)
            sends.append(_Sent(*filed, booked.price, r.sent is None))
    return sends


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


def _stopped_on(book: SpendBook) -> StopReason | None:
    return None if (stop := budget_stop(book)) is None else stop.reason


class _SharedCeiling(NamedTuple):
    shared: JobRegistry
    launch: Callable[[CycleHop, float | None], tuple[Any, HeldBudget]]
    share: Callable[[HeldBudget], float | None]
    bill: Callable[[CycleHop, float], None]


_CELL_USD = 0.01


_WHOLE_CELL = SendBound(input_tokens=100, output_tokens=50, usd=_CELL_USD)


async def _remote_cell(jobs: Path) -> Any:
    remote = backend_client(jobs, session_factory=TermNormSession)
    async with contextlib.aclosing(remote), CellEnvelope(600.0, attempts=remote.connector.cell_attempts, label="q"):
        return await remote.run_query(
            Sample(id=0, query="q", ground_truth=None),
            PipelineParams(),
            bound=_WHOLE_CELL,
            pairs={},
            billed=cell_billing(pipeline_schema([]), {}),
        )


# 2. The host coupon


_WEB = "https://accounts.google.com"


# Cells no rate bounds: a dollar ceiling on them is refused at the mint.
_UNPRICED_CELLS = (BackendCells("n8n", "host", priced=False),)


_OWN_ONLY = (ProviderSend("openrouter", "user", "OPENROUTER_API_KEY"),)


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
        IdentityContext(user_id=UserId(user.user_id), tenant_id=TenantId(user.tenant_id), email="", host=issuer is None)
    )
    stores.users.save(user)
    if face is not None:
        stores.charges.grant(face, afresh=False, opened_at=_OPENED)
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
    wallet = wallet_on(
        stores.charges.money(),
        coupon_terms(host=stores.identity.host),
        registry.list_holding_spend(user_id=user.user_id),
        excluding=job_id,
        campaign=None
        if campaign_id is None
        else stores.charges.held_on(stores.campaigns.campaign_root_dir(campaign_id)),
    )
    refusing = registry.get(job_id)
    return launch_admitted(wallet, declared, sends, tier=tier_ceiling(stores), refusing=refusing)


class _FreeFence(NamedTuple):
    boxed: free_tier.FreeFence
    keyed: free_tier.FreeFence
    oss: str
    config: CampaignConfig
    schema: PipelineSchema
    layered: CampaignConfig


def _web_account(sub: str) -> Stores:
    return workspace(
        IdentityContext(
            user_id=UserId(sub), tenant_id=TenantId(sub), claims={}, capabilities=frozenset({"campaign.create"})
        )
    )


class _Duel(NamedTuple):
    stores: Stores
    definition: Path
    pipeline: dict[str, Any]
    detached: list[CycleHop]
    # The stop each next arm's process files, in launch order; past them, its round cap.
    ends: list[StopReason]


_DUEL_CAMPAIGN: dict[str, Any] = {"optimization": {"degradation_threshold": 0.4}}


def _campaigns(stores: Stores) -> list[str]:
    return sorted(c.campaign_id for c in stores.campaigns.list_campaigns(lifecycle="all"))


def _asked(h2h: str, arms: dict[str, str], budget: Budget) -> MintHeadToHeadPayload:
    return MintHeadToHeadPayload(
        dataset_name="duel",
        head_to_head=HeadToHeadRequest(
            head_to_head_id=h2h,
            arms=[
                ArmRequest(arm_key=key, optimization=OptimizationOverrides(optimizer=opt)) for key, opt in arms.items()
            ],
            budget=budget,
        ),
    )


def _dispatched(stores: Stores, asked: MintHeadToHeadPayload) -> None:
    asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(asked, door=Door.HOST)))


# 3. Spend outlives what spent it


def _pay(
    ledger: CycleEventLog, cost_usd: float, *, input_tokens: int, output_tokens: int, book: SpendBook | None = None
) -> None:
    """One send through the one admission every paid call takes, on *ledger*, under *book*."""
    bound_send = SendBound(input_tokens=input_tokens, output_tokens=output_tokens, usd=cost_usd)
    with (
        scoped(ledger=ledger),
        scoped(book=spend_book() if book is None else book),
        admitted(
            CallLabel("backend", "backend"), bound_send, model="openai/gpt-4o", provider="openrouter", paid_by="host"
        ) as send,
    ):
        send.close(_billed(Billed(TokenAccount(input=input_tokens, output=output_tokens), cost_usd)))
