"""The hold tree, the one money door: the account's wallet and what a launch may hold of it, the
admission of every run, pass and paid call (its job's hold on the account, its claim of its cycle
at its share of the campaign's ceiling, each a line of the account's book, as
`money_admit.py::admit` decides it off one read of the account's money), and what a fork's rebase
and a set-limits move, beside the spend book that reads them, and the cycle's standing budget a
launch stands. Counts and rates are `quota.py`'s."""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cmp_to_key, reduce
from typing import get_args

from pydantic import Field

from promptpotter.application.account import AccountKey, account_of, account_or_opening
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import (
    cycle_config,
    draft_source,
    source_config,
)
from promptpotter.config.settings import settings
from promptpotter.connectors import CONNECTORS
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign import Campaign, CampaignCycle, ceiling_meter
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.checkin_draft import DraftFile
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.dashboard_rows import RunLimits
from promptpotter.domain.fork import ForkRemainder
from promptpotter.domain.job import (
    CampaignLaunch,
    EmbeddedRun,
    InnerRun,
    Job,
    LaunchMove,
)
from promptpotter.domain.money_admit import (
    ALLOWANCE_STATE_INFO,
    AccountWallet,
    BackendCells,
    CampaignShare,
    Landed,
    Launching,
    MoneyAsk,
    Send,
    Spawned,
    admit,
    admitting_before,
    clamped,
    held_wallet,
    job_hold,
    launch_contended,
    launch_refusal,
    reshare,
    sends_draw_coupon,
)
from promptpotter.domain.money_fold import Money, still_held
from promptpotter.domain.money_text import LifetimeSpend, budget_text
from promptpotter.domain.phases import RunState
from promptpotter.domain.records.money import (
    StandingBudgetRecord,
)
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.run_standing import closed_after_origin
from promptpotter.domain.said import Said
from promptpotter.domain.spend import (
    CYCLE_AXES,
    MONEY_AXES,
    NOTHING_METERED,
    ZERO_SPEND,
    Budget,
    CeilingMeter,
    HeldBudget,
    KeySource,
    MoneyAxis,
    SpendCount,
    UserSpend,
    draws_coupon,
)
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.llm.registry import providers
from promptpotter.infrastructure.llm.spend_book import SpendBook, draws_on
from promptpotter.infrastructure.llm.wallet import (
    cells_paid_by,
    paying_key,
    provider_send,
    read_coupon,
)
from promptpotter.infrastructure.run_scope import held
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    SendRefusedError,
)


def campaign_share(stores: Stores, campaign: Campaign, running: Sequence[Job]) -> CampaignShare:
    """*campaign*'s ceiling as an admission shares it: what the campaign and each cycle a job of
    *running* landed on metered."""
    meter = ceiling_meter(campaign.declaration.purpose)
    return CampaignShare(
        ceiling=stores.campaigns.ceiling_of(campaign.campaign_id),
        meter=meter,
        spent=stores.campaigns.metered_spend(campaign.campaign_id, meter),
        landed=tuple(
            _landed(stores, job, on, meter)
            for job in running
            if (on := job.landed_on(stores.campaigns.workspace, campaign.campaign_id)) is not None
        ),
    )


def _landed(stores: Stores, job: Job, hop: CycleHop, meter: CeilingMeter | None) -> Landed:
    campaigns = stores.campaigns
    metered = NOTHING_METERED if meter is None else campaigns.cycle_metered(hop, meter)
    return Landed(job, hop, stores.charges.held_on(campaigns.ledger(hop)), metered)


def move_campaign_money(
    money: Budget, *, asked: Budget, stores: Stores, job_registry: JobRegistry, campaign: Campaign
) -> None:
    """A fresh mint's ceiling, stored once its campaign exists, under the admission gate."""
    with job_registry.admission_gate():
        running = job_registry.list_holding_spend(user_id=str(stores.identity.user_id))
        share = campaign_share(stores, campaign, running)
        stores.charges.file(*reshare(stores.charges.money(), share, money, asked=asked))


def change_budget(
    requested: Budget,
    *,
    overshoot: bool | None = None,
    stores: Stores,
    job_registry: JobRegistry,
    at: CampaignCycle,
    sends: tuple[Send, ...],
) -> bool:
    """Set-limits is an admission of the changed ceiling: the wallet read, the clamp, the reserve
    and the hold run under the one gate a launch admits under, so no admission between them goes
    unseen. Money moves the CAMPAIGN's ceiling, every live cycle's claim of it and its run's
    reserve, in one write on the account's book, before the cycle's own axes land. Whether the
    ceiling *at*'s cycle runs under, or its overshoot, moved: a change restating them moves
    nothing."""
    campaigns, campaign, hop = stores.campaigns, at.campaign, at.hop
    armed = campaigns.armed_budget(at)
    change = requested
    with job_registry.admission_gate():
        job = None if (held := campaigns.holder(hop)) is None else held.run
        # Rounds and a clock are no money: a change naming neither money axis reads no wallet.
        if requested.named & MONEY_AXES:
            money = stores.charges.money()
            running = job_registry.list_holding_spend(user_id=account_of(stores).user_id)
            wallet = read_account_wallet(
                stores=stores,
                money=money,
                running=running,
                excluding_job_id=None if job is None else job.job_id,
                excluding_campaign=hop.campaign_id,
            )
            change, reserve = clamped(requested, wallet, sends, tier=tier_ceiling(stores))
            reserved = money.job_holds(() if job is None else (job.job_id,))
            moved = [hold.restated(hold.bound.over(reserve)) for hold in reserved]
            share = campaign_share(stores, campaign, running)
            stores.charges.file(*moved, *reshare(money, share, change, asked=requested))
    cycle = change.only(CYCLE_AXES)
    if overshoot == campaigns.read_standing_budget(hop).overshoot:
        overshoot = None
    if overshoot is not None:
        campaigns.append(hop, StandingBudgetRecord(budget=cycle, overshoot=overshoot))
    elif cycle.named:
        campaigns.append(hop, StandingBudgetRecord(budget=cycle))
    return overshoot is not None or campaigns.armed_budget(at) != armed


@dataclass(frozen=True, slots=True)
class LaunchAsk:
    """What a launch asks its money admission, as data its request states
    (`LaunchRequest.ask`) in the process its run holds in, a queued one's
    past its wait, so the budget admitted is the one the run starts under. *at* is none where its
    open mints the cycle: nothing to claim, and no seed or standing ceiling to read."""

    holder: CampaignLaunch | EmbeddedRun | InnerRun
    at: CampaignCycle | None
    campaign: Campaign | None
    declared: Budget
    armed: Budget
    requested: Budget
    step_rounds: int | None
    sends: tuple[Send, ...]
    # An inner run's spawner, whose book's room its ceiling is of and whose hold it draws on.
    spawner: Spawner | None = None

    def admit(self, *, stores: Stores, job_registry: JobRegistry, job: Job) -> HeldBudget:
        """Its claim held, under the admission gate its caller holds."""
        declared, asked = declare_run_budget(
            self.declared, armed=self.armed, requested=self.requested
        )
        return admit_money(
            declared,
            asked,
            stores=stores,
            job_registry=job_registry,
            job=job,
            campaign=self.campaign,
            hop=None if self.at is None else self.at.hop,
            step_rounds=self.step_rounds,
            sends=self.sends,
            spawner=self.spawner,
        )


def admit_money(
    declared: Budget,
    asked: Budget,
    *,
    stores: Stores,
    job_registry: JobRegistry,
    job: Job,
    campaign: Campaign | None,
    hop: CycleHop | None,
    step_rounds: int | None,
    sends: tuple[Send, ...],
    spawner: Spawner | None = None,
) -> HeldBudget:
    """THE door of every run's and pass's admission, under the admission gate its caller holds:
    the account's money read once, with what `money_admit.py::admit` decides on beside it, and its
    lines filed in one write. *campaign* is what it spends on, *hop* the cycle it claims, a run
    its *spawner*'s book spawned admitted against what that book has left."""
    money = stores.charges.money()
    running = job_registry.list_holding_spend(user_id=job.user_id)
    share = None if campaign is None else campaign_share(stores, campaign, running)
    meter = None if share is None else share.meter
    on = None if hop is None else _landed(stores, job, hop, meter)
    drawn: Launching | Spawned
    if spawner is None:
        # A launch charges its account, opened first where none is; a spawn, its spawner's.
        account_of(stores)
        wallet = read_account_wallet(
            stores=stores,
            money=money,
            running=running,
            excluding_job_id=job.job_id,
            excluding_campaign=None if campaign is None else campaign.campaign_id,
        )
        drawn = Launching(wallet, tier_ceiling(stores))
    else:
        drawn = spawned_of(stores, spawner, money)
    ask = MoneyAsk(job, declared, asked, sends, step_rounds, share, on, drawn)
    lines, held_budget = admit(money, ask)
    stores.charges.file(*lines)
    job_registry.move(job.job_id, LaunchMove.ADMIT)
    return held_budget


def spawned_of(stores: Stores, spawner: Spawner, money: Money) -> Spawned:
    """*spawner* as a run it spawns is admitted under it, as *money* stands: its hold draws on the
    hold the spawner's book draws on (`draws_on`)."""
    book = held(spawner.book, SpendBook)
    ledger = stores.charges.held_on(spawner.ledger)
    return Spawned(draws_on(book, money), book.money_left(money), spawner.kind, ledger)


def admit_pass(
    declared: Budget,
    *,
    stores: Stores,
    job_registry: JobRegistry,
    job: Job,
    at: CampaignCycle | None,
    sends: tuple[Send, ...],
) -> HeldBudget:
    """A scoring pass's admission: on a cycle under the ceiling its next launch would run under."""
    if at is not None:
        config = cycle_config(stores, at).config
        declared = next_launch_budget(config, stores=stores, at=at).only(MONEY_AXES).over(declared)
    with job_registry.admission_gate():
        return admit_money(
            declared,
            Budget(),
            stores=stores,
            job_registry=job_registry,
            job=job,
            campaign=None if at is None else at.campaign,
            hop=None if at is None else at.hop,
            step_rounds=None,
            sends=sends,
        )


def admit_arms_money(
    asks: Sequence[tuple[Job, Budget, tuple[Send, ...]]],
    *,
    stores: Stores,
    job_registry: JobRegistry,
) -> list[HeldBudget]:
    """Each arm's admission, in *asks*' order, under the gate its caller holds. Admitted in the
    order a wallet read ranks its siblings (`money_admit.py::admitting_before`): an arm admitted
    before an earlier-ranked one still asked would read it contending."""
    held: dict[str, HeldBudget] = {}
    for job, budget, sends in sorted(asks, key=cmp_to_key(_ranked)):
        held[job.job_id] = admit_money(
            budget,
            Budget(),
            stores=stores,
            job_registry=job_registry,
            job=job,
            campaign=None,
            hop=None,
            step_rounds=None,
            sends=sends,
        )
    return [held[job.job_id] for job, _, _ in asks]


def _ranked(arm: tuple[Job, object, object], other: tuple[Job, object, object]) -> int:
    return admitting_before(other[0], arm[0]) - admitting_before(arm[0], other[0])


def release_run(stores: Stores, hold_id: str) -> None:
    """The job's hold closes once, at its line's end or its job's release, as the job files its own
    end; a job that dies first holds nothing all the same (`ChargeBook.money`)."""
    if hold_id in stores.charges.money().open:
        stores.charges.release(hold_id)


def stand_held_budget(stores: Stores, hop: CycleHop, held: HeldBudget) -> None:
    """This cycle's own axes; its money is the campaign's (``move_campaign_money``), its hold the job's."""
    cycle = held.standing.only(CYCLE_AXES)
    if stores.campaigns.read_standing_budget(hop).budget != cycle:
        stores.campaigns.append(hop, StandingBudgetRecord(budget=cycle))


def declare_round_allowance(
    stores: Stores, hop: CycleHop, *, resumed_from_round: int, step_rounds: int | None
) -> None:
    """A launch with no allowance clears the last launch's."""
    campaigns = stores.campaigns
    pause_at_round = None if step_rounds is None else max(resumed_from_round - 1, 0) + step_rounds
    if campaigns.read_standing_budget(hop).pause_at_round != pause_at_round:
        campaigns.append(hop, StandingBudgetRecord(pause_at_round=pause_at_round))


def binding_run_limits(
    stores: Stores, at: CampaignCycle, config: CampaignConfig | None, run: RunState
) -> RunLimits | None:
    """``None`` on a cycle that has declared no wiring yet."""
    limits = stores.campaigns.run_limits(at)
    return None if limits is None else next_launch_limits(stores, at, config, run, limits)


def next_launch_limits(
    stores: Stores,
    at: CampaignCycle,
    config: CampaignConfig | None,
    run: RunState,
    limits: RunLimits,
) -> RunLimits:
    """A next launch keeps the run's optimizer limits under the budget it would be admitted at."""
    if config is not None and not run.producer.appending:
        return limits.model_copy(
            update={"budget": next_launch_budget(config, stores=stores, at=at)}
        )
    return limits


def spend_counts(
    stores: Stores, hop: CycleHop, meter: CeilingMeter
) -> tuple[SpendCount, SpendCount]:
    """This cycle's count, under the job holding it, and the count the caps bind on: the
    campaign's bills (a deleted cycle's banked), each priceless bill its cycles count, and each
    claimed job's set-aside and calls out, once however many of its cycles a rebase claimed."""
    books = {
        cycle: SpendBook(
            charges=stores.charges,
            hold_id=holder.hold_id if (holder := stores.campaigns.holds(cycle).holder) else "",
            metered_on=stores.campaigns.ledger(cycle),
            meters=meter,
        )
        for cycle in {hop, *stores.campaigns.campaign_cycle_hops(hop.campaign_id)}
    }
    counts = {cycle: book.count() for cycle, book in books.items()}
    parts = reduce(SpendCount.plus, {books[c].hold_id: n for c, n in counts.items()}.values())
    money = stores.charges.money()
    unpriced = {h.hold_id: h for book in books.values() for h in book.unpriced(money, host=False)}
    billed = stores.campaigns.metered_spend(hop.campaign_id, meter)
    return counts[hop], SpendCount(
        billed=billed,
        unreported=Budget(usd=still_held(unpriced.values()).total.unreported_usd, tokens=0),
        set_aside=parts.set_aside,
        out=parts.out,
    )


def rounds_remainder(stores: Stores, hop: CycleHop, limits: RunLimits | None) -> ForkRemainder:
    return ForkRemainder.of(
        rounds_closed=closed_after_origin(
            list(stores.campaigns.standing_rounds(hop, moment=None).rounds)
        ),
        rounds=None if limits is None else limits.budget.rounds,
    )


def fork_remainder(stores: Stores, hop: CycleHop) -> ForkRemainder:
    at = stores.campaigns.campaign_cycle(hop)
    config = cycle_config(stores, at).config
    return rounds_remainder(
        stores, hop, binding_run_limits(stores, at, config, stores.campaigns.run_state(hop))
    )


def overrun(face: Budget, spent: UserSpend) -> Budget:
    """The OPERATOR's number: ``/auth/coupon`` never serves it."""
    return Budget.amount(
        0.0 if face.usd is None else max(0.0, spent.sent_usd - face.usd),
        0 if face.tokens is None else max(0, spent.used_tokens - face.tokens),
    )


def read_account_wallet(
    *,
    stores: Stores,
    money: Money,
    running: Sequence[Job],
    excluding_job_id: str | None = None,
    excluding_campaign: str | None = None,
) -> AccountWallet:
    """The account's wallet as *money* stands, beside *running*, the jobs in flight on it
    (`money_admit.py::held_wallet`): its coupon, and the excluded campaign's own spend."""
    history = (
        ZERO_SPEND
        if excluding_campaign is None
        else campaign_spend(stores.base_dir, stores.charges, excluding_campaign).host
    )
    return held_wallet(
        money,
        read_coupon(stores),
        running,
        excluding=excluding_job_id,
        history=history,
        grace_usd=settings.UNPRICED_GRACE_USD,
    )


def account_wallet(stores: Stores) -> AccountWallet:
    """The wallet a fresh launch on this account is admitted against: what a check-in offers and
    ``/auth/coupon`` serves, so neither can say other than `money_admit.py::admit`."""
    running = JobRegistry.attach(stores.jobs_dir).list_holding_spend(
        user_id=account_or_opening(stores).user_id
    )
    return read_account_wallet(stores=stores, money=stores.charges.money(), running=running)


def sends_on(stores: Stores, config: CampaignConfig, connector: Connector) -> tuple[Send, ...]:
    """What a run declaring *config* on *connector* sends, and who pays each: its cells on the
    providers its overlay lays (`cells_paid_by`), then each provider its
    `ManifestSelection.model_calls` name."""
    keys = stores.api_keys.load()
    calls = select_optimizer(config.optimization, stores.root).model_calls(config.judges)
    cells = (connector.priced_as(cfg)[1] for cfg in config.pipeline_overlay.values())
    return (
        BackendCells(
            connector.name, cells_paid_by(stores, connector, cells), connector.cells_priced
        ),
        *(
            provider_send(keys, provider)
            for provider in dict.fromkeys(call.answered_by()[0] for _, call in calls)
        ),
    )


def launch_bound(wallet: AccountWallet, sends: tuple[Send, ...]) -> Budget:
    """The most a launch sending *sends* may declare before `money_admit.py::launch_admitted`
    refuses it whole."""
    if wallet.contended or not sends_draw_coupon(sends):
        return Budget()
    return wallet.headroom


def admit_call(
    stores: Stores, provider: str, *, job_registry: JobRegistry, hold_id: str
) -> SpendBook:
    """A paid call's admission: its book, its sends held under *hold_id*, the job's unbounded hold, which holds
    what its calls out hold (`Money.held_back`) and closes with its job; read under the admission
    gate. Nothing is refused up front: `keyed_client` refuses a send no key pays or one past a
    used-up coupon, and the book one past its headroom."""
    reserve = Budget()
    key = paying_key(stores.api_keys.load(), provider)
    if key is not None and draws_coupon(key.paid_by):
        wallet = read_account_wallet(
            stores=stores,
            money=stores.charges.money(),
            running=job_registry.list_holding_spend(user_id=account_of(stores).user_id),
            excluding_job_id=hold_id,
        )
        if wallet.contended:
            raise launch_contended("what this account has left")
        if not wallet.coupon.unmetered:
            reserve = wallet.headroom
    book = SpendBook(
        declared=Budget(),
        share=Budget(),
        charges=stores.charges,
        hold_id=hold_id,
        headroom=reserve,
        metered_on=None,
        meters="bill",
        opened=time.monotonic(),
    )
    stores.charges.file(job_hold(hold_id, Budget(), None))
    job_registry.move(hold_id, LaunchMove.ADMIT)
    return book


def declare_run_budget(
    declared: Budget, *, armed: Budget, requested: Budget
) -> tuple[Budget, Budget]:
    """*declared* is the cycle's, its seed laid (`CycleConfig`), so composed BEFORE admission;
    second, the axes an operator named (*armed*: its campaign's and its cycle's, then
    *requested*)."""
    asked = armed.over(requested)
    return declared.over(asked), asked


def next_launch_budget(config: CampaignConfig, *, stores: Stores, at: CampaignCycle) -> Budget:
    declared, _ = declare_run_budget(
        config.optimization.budget, armed=stores.campaigns.armed_budget(at), requested=Budget()
    )
    return declared


def campaign_sends(stores: Stores, at: CampaignCycle) -> tuple[Send, ...]:
    """What a run or pass on *at* sends, under its resolved config and connector."""
    return sends_on(stores, cycle_config(stores, at).config, CONNECTORS.get(at.campaign.connector))


def launch_money_refusal(
    stores: Stores, declared: Budget, sends: tuple[Send, ...]
) -> SendRefusedError | None:
    """THE preflight a cycle's Start and a fork's preview ask, with no slot: what
    `money_admit.py::launch_admitted` raises for a launch declaring *declared* and sending
    *sends*."""
    wallet = account_wallet(stores)
    return launch_refusal(wallet, declared, sends, tier=tier_ceiling(stores), refusing=None)


def draft_sends(stores: Stores, draft: DraftFile) -> tuple[Send, ...]:
    """What a Start sends, and who pays each."""
    source = draft_source(stores, draft)
    return sends_on(stores, source_config(stores, source), source.connector)


class ProviderRoute(StrictModel):
    """Who pays this account's sends on one provider."""

    provider: str
    payer: KeySource | None = Field(
        description="`user` where the account holds a key for it, else `host` where the box "
        "does, under the allowance; null where neither does, so a send on it is refused."
    )
    key: AccountKey | None = Field(description="The account's own key for it, if it holds one.")


class CouponStatus(StrictModel):
    """The host's allowance for this account, and who pays a send on each provider."""

    headline: Said = Field(
        description="The allowance in one line: its state's label, what the box's keys drew of "
        "the face on the unit drawn nearest it (else the state's word), and the providers the "
        "account's own keys pay."
    )
    used_share: float | None = Field(
        description="What is drawn over the face on the unit drawn nearest it, at most 1; null "
        "where no unit is bounded."
    )
    host_key_spend: LifetimeSpend = Field(description="What the box's keys paid for this account.")
    own_key_spend: LifetimeSpend = Field(description="What this account's own keys paid.")
    routes: list[ProviderRoute] = Field(description="Every provider a node may name.")


def _routes(stores: Stores) -> list[ProviderRoute]:
    keys = stores.api_keys.load()
    return [
        ProviderRoute(
            provider=provider,
            payer=None if (paying := paying_key(keys, provider)) is None else paying.paid_by,
            key=None
            if (held := keys.get(provider)) is None
            else AccountKey(provider=provider, last4=held.last4, added_at=held.added_at),
        )
        for provider in sorted(providers())
    ]


def _drawn_of_face(drawn: Budget, face: Budget, binding: MoneyAxis) -> str:
    on = Budget.model_validate({binding: getattr(face, binding)})
    return f"{budget_text(drawn, on=on)} of {budget_text(on)}"


def coupon_status(stores: Stores) -> CouponStatus:
    paid = account_bill(stores.charges)
    wallet = account_wallet(stores)
    drawn, face = wallet.coupon.drawn, wallet.coupon.face
    shares: dict[MoneyAxis, float] = {
        axis: min(1.0, getattr(drawn, axis) / bound) if bound > 0 else 1.0
        for axis in get_args(MoneyAxis)
        if (bound := getattr(face, axis)) is not None
    }
    binding = max(shares, key=shares.__getitem__, default=None)
    routes = _routes(stores)
    words = ALLOWANCE_STATE_INFO[wallet.state]
    own = [route.provider for route in routes if route.payer == "user"]
    return CouponStatus(
        headline=Said(
            key=f"allowance:{wallet.state}",
            tone=words.tone,
            label=words.label,
            value=words.left_word if binding is None else _drawn_of_face(drawn, face, binding),
            sub=f"your own key pays {', '.join(own)}" if own else None,
            detail=words.lede,
        ),
        used_share=None if binding is None else shares[binding],
        host_key_spend=LifetimeSpend.of(paid.host),
        own_key_spend=LifetimeSpend.of(paid.user),
        routes=routes,
    )
