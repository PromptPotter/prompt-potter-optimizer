"""The hold tree, the one money door: the account's wallet and what a launch may hold of it, the
admission of every run, pass and paid call (its job's hold on the account, its share of the
campaign's ceiling, `_share`'s, filed on the tree through `hold_on`), and what a fork's rebase and a set-limits move,
beside the spend book that reads them, and the cycle's standing budget a launch stands. Counts
and rates are `quota.py`'s."""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cmp_to_key, reduce
from pathlib import Path
from typing import get_args

from pydantic import Field

from promptpotter.application.account import AccountKey, account_of, account_or_opening
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.jobs.quota import (
    QuotaExceededError,
    admitting_before,
    launch_contended,
)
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
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.dashboard_rows import RunLimits
from promptpotter.domain.fork import ForkRemainder
from promptpotter.domain.job import (
    CampaignLaunch,
    EmbeddedRun,
    InnerRun,
    Job,
    LaunchMove,
)
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.money_fold import still_held
from promptpotter.domain.money_text import CEILING_METER_LABELS, LifetimeSpend, budget_text
from promptpotter.domain.phases import RunState
from promptpotter.domain.records.money import (
    Hold,
    StandingBudgetRecord,
)
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.run_standing import closed_after_origin
from promptpotter.domain.said import Said
from promptpotter.domain.spend import (
    CYCLE_AXES,
    MONEY_AXES,
    NOTHING_METERED,
    RESERVE_PER_CEILING,
    ZERO_SPEND,
    Budget,
    CeilingMeter,
    HeldBudget,
    KeySource,
    MoneyAxis,
    SpendCount,
    UserSpend,
    bill_is_floor,
    draws_coupon,
)
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.llm.registry import providers
from promptpotter.infrastructure.llm.spend_book import SpendBook, draws_on
from promptpotter.infrastructure.llm.wallet import (
    ALLOWANCE_STATE_INFO,
    AccountWallet,
    BackendCells,
    ProviderSend,
    Send,
    cells_paid_by,
    paying_key,
    provider_send,
    read_coupon,
    sends_draw_coupon,
    unpaid,
)
from promptpotter.infrastructure.run_scope import held
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.infrastructure.store.stores import Stores, tenant_stores
from promptpotter.infrastructure.store.user_store import User
from promptpotter.shared.errors import BudgetUnenforceableError, SendRefusedError


def cycle_share(stores: Stores, job: Job) -> Budget:
    """A live job's share, its claim's bound on its cycle: admission lands it there before the
    job is on the campaign."""
    claim = None if job.hop is None else stores.campaigns.holds(job.hop).claim
    if claim is None or claim.hold_id != job.job_id:
        raise RuntimeError(f"job {job.job_id} holds spend on {job.hop} with no share landed there")
    return claim.bound


def hold_on(stores: Stores, hop: CycleHop, hold_id: str, bound: Budget) -> None:
    """THE hold on a campaign's ledgers, filed or restated: on its root, *hold_id* the campaign's,
    its ceiling, drawing on nothing; on a cycle, a job's claim of it at its share of that ceiling,
    which its running book reads live, until its run declares itself or the job dies
    (`infrastructure/holders.py`)."""
    holds, ceiling = stores.campaigns.holds(hop), hold_id == hop.campaign_id
    held = holds.ceiling if ceiling else holds.claim
    if held is None or held.hold_id != hold_id:
        parent = None if ceiling else hop.campaign_id
        stores.campaigns.append(hop, Hold.unspent(hold_id, bound, parent=parent))
    elif held.bound != bound:
        stores.campaigns.append(hop, held.restated(bound))


def _live_on(
    stores: Stores, job_registry: JobRegistry, campaign_id: str
) -> list[tuple[Job, CycleHop]]:
    """Launches, embedded and inner runs and scoring passes alike, each with the cycle it landed
    on, until its line ends: each spends on the campaign."""
    return [
        (job, hop)
        for job in job_registry.list_holding_spend(user_id=str(stores.identity.user_id))
        if (hop := job.landed_on(stores.campaigns.workspace, campaign_id)) is not None
        and job.admitted
        and money_on(stores.charges.path).job_holds((job.job_id,))
    ]


def _held(share: Budget, own: Budget) -> Budget:
    """A sibling's share less what its cycle has metered, which the campaign's spend counts."""
    left = share.less(own)
    return Budget.amount(max(0.0, left.usd or 0.0), max(0, left.tokens or 0))


def _share(
    ceiling: Budget,
    *,
    stores: Stores,
    job_registry: JobRegistry,
    job: Job,
    campaign: Campaign,
    hop: CycleHop | None,
) -> Budget:
    """THE share of *campaign*'s ceiling a claim of *hop* is admitted at, read off the hold tree:
    the ceiling less the campaign's metered spend and what each other live cycle's claim still
    holds (a fork's parent holds its share until its line ends), past this cycle's own
    metered spend. A fork not cut yet (*hop* ``None``) is shared beside every live cycle, and an
    axis binds every live cycle or none."""
    meter = ceiling_meter(campaign.declaration.purpose)
    beside = NOTHING_METERED
    for other in job_registry.list_holding_spend(user_id=job.user_id):
        on = other.landed_on(stores.campaigns.workspace, campaign.campaign_id)
        if other.job_id == job.job_id or on is None or on == hop:
            continue
        if admitting_before(other, job):
            raise launch_contended("this campaign's ceiling")
        if not other.admitted or not money_on(stores.charges.path).job_holds((other.job_id,)):
            continue
        held = cycle_share(stores, other)
        for axis in sorted(MONEY_AXES):
            ours, theirs = getattr(ceiling, axis), getattr(held, axis)
            if (ours is None) != (theirs is None):
                unbounded = f"cycle {on.cycle_id}" if theirs is None else "this launch"
                raise QuotaExceededError(
                    code="campaign_ceiling_unshared",
                    message=(
                        f"Only one of this launch and cycle {on.cycle_id} holds a {axis} "
                        f"ceiling ({unbounded} runs with none), and a campaign's {axis} ceiling "
                        "binds every live cycle or none. Pause the other one, or move the "
                        "campaign's ceiling."
                    ),
                    next_acts=(NextAct(kind=CommandKind.SET_LIMITS, field=f"budget.{axis}"),),
                )
        beside = beside.plus(_held(held, stores.campaigns.cycle_metered(on, meter)))
    spent = stores.campaigns.metered_spend(campaign.campaign_id, meter)
    left = ceiling.less(spent, beside)
    if left.run_out:
        held_beside = (
            f" and {budget_text(beside, on=ceiling)} held by its other live cycles. Pause one, "
            "or raise"
            if beside != NOTHING_METERED
            else ". Raise"
        )
        raise QuotaExceededError(
            code="campaign_ceiling_held",
            message=(
                f"This campaign's ceiling ({budget_text(ceiling)}) is used up: "
                f"{budget_text(spent, on=ceiling)} {CEILING_METER_LABELS[meter]}{held_beside} the "
                "campaign's ceiling."
            ),
            next_acts=(NextAct(kind=CommandKind.SET_LIMITS),),
        )
    return left.bound_over(
        NOTHING_METERED if hop is None else stores.campaigns.cycle_metered(hop, meter)
    )


def move_campaign_money(
    money: Budget, *, asked: Budget, stores: Stores, job_registry: JobRegistry, campaign: Campaign
) -> None:
    """A fresh mint's ceiling, stored once its campaign exists, under the admission gate."""
    with job_registry.admission_gate():
        _move_campaign_money(
            money, asked=asked, stores=stores, job_registry=job_registry, campaign=campaign
        )


def _move_campaign_money(
    money: Budget, *, asked: Budget, stores: Stores, job_registry: JobRegistry, campaign: Campaign
) -> None:
    """THE move of a campaign's ceiling, under the gate its caller holds: its root's hold restated
    as armed (``None`` lifts), what was *asked* of the axes it moves standing beside it on the
    root, then re-shared oldest first, each live cycle from what the rest held going in; a reshare
    never refuses, a share running short."""
    money = money.only(MONEY_AXES)
    if not money.named:
        return
    campaigns, root = stores.campaigns, campaign.root_hop
    prior = campaigns.read_campaign_ceiling(campaign)
    was_asked = campaigns.read_standing_budget(root).asked
    ceiling, now_asked = prior.over(money), was_asked.over(asked.only(money.named))
    if (ceiling, now_asked) == (prior, was_asked):
        return
    if ceiling != prior:
        hold_on(stores, root, campaign.campaign_id, ceiling)
    if now_asked != was_asked:
        campaigns.append(root, StandingBudgetRecord(asked=asked.only(money.named)))
    meter = ceiling_meter(campaign.declaration.purpose)
    spent = campaigns.metered_spend(campaign.campaign_id, meter)
    jobs = _live_on(stores, job_registry, campaign.campaign_id)
    # Read before any moves.
    held = {
        job.job_id: (cycle_share(stores, job), campaigns.cycle_metered(on, meter))
        for job, on in jobs
    }
    for job, on in jobs:
        beside = reduce(
            Budget.plus, (_held(*held[o.job_id]) for o, _ in jobs if o is not job), NOTHING_METERED
        )
        share, own = held[job.job_id]
        hold_on(
            stores,
            on,
            job.job_id,
            share.over(money.less(spent, beside).bound_over(own).only(money.named)),
        )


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
    unseen. Money moves the CAMPAIGN's ceiling and every live cycle's claim of it; holds land
    first. Whether the ceiling *at*'s cycle runs under, or its overshoot, moved: a change
    restating them moves nothing."""
    campaigns, campaign, hop = stores.campaigns, at.campaign, at.hop
    armed = campaigns.armed_budget(at)
    change = requested
    with job_registry.admission_gate():
        job = None if (held := campaigns.holder(hop)) is None else held.run
        # Rounds and a clock are no money: a change naming neither money axis reads no wallet.
        if requested.named & MONEY_AXES:
            change, reserve = clamped_change(
                requested, stores=stores, job_registry=job_registry, job=job, hop=hop, sends=sends
            )
            running = () if job is None else (job.job_id,)
            for hold in money_on(stores.charges.path).job_holds(running):
                stores.charges.restate(hold, hold.bound.over(reserve))
        _move_campaign_money(
            change, asked=requested, stores=stores, job_registry=job_registry, campaign=campaign
        )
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
    """THE admission of every run and pass, sending *sends*, under the admission gate its caller
    holds: its hold on the account and its claim of *hop* at its share; a run its *spawner*'s
    book spawned is admitted against what that book has left, whose hold binds its sends.
    *campaign* is what it spends on, *hop* the cycle it claims: ``None`` until its cut or mint
    names one, which lands it (`opening.py::land_job`)."""
    if spawner is None:
        admitted, reserve = admit_launch(
            declared=declared,
            user=account_of(stores),
            stores=stores,
            job_registry=job_registry,
            job_id=job.job_id,
            campaign_id=None if campaign is None else campaign.campaign_id,
            sends=sends,
        )
        # The campaign's ceiling as composed, never as a delegate's claim clamped it: the
        # account binds through the reservation.
        ceiling = admitted.over(Budget(usd=admitted.usd if declared.usd is None else declared.usd))
    else:
        # The spawner's room is spendable from NOW, on top of what the campaign spent.
        spent = (
            NOTHING_METERED
            if campaign is None
            else stores.campaigns.metered_spend(
                campaign.campaign_id, ceiling_meter(campaign.declaration.purpose)
            )
        )
        room = held(spawner.book, SpendBook).money_left().bound_over(spent)
        admitted = ceiling = declared.over(_within(declared, room))
        reserve = Budget()
    share = Budget(usd=ceiling.usd, tokens=ceiling.tokens)
    if campaign is not None:
        share = _share(
            share, stores=stores, job_registry=job_registry, job=job, campaign=campaign, hop=hop
        )
    hold_job(stores, job.job_id, reserve, spawner=spawner)
    job_registry.move(job.job_id, LaunchMove.ADMIT)
    if hop is not None:
        hold_on(stores, hop, job.job_id, share)
    if campaign is not None:
        _move_campaign_money(
            asked, asked=asked, stores=stores, job_registry=job_registry, campaign=campaign
        )
    return HeldBudget(
        admitted=admitted, standing=asked, job_id=job.job_id, share=share, step_rounds=step_rounds
    )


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
    order a wallet read ranks its siblings (`quota.py::admitting_before`): an arm admitted before
    an earlier-ranked one still asked would read it contending."""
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


def _within(declared: Budget, enclosing: Budget) -> Budget:
    usd = [v for v in (declared.usd, enclosing.usd) if v is not None]
    tokens = [v for v in (declared.tokens, enclosing.tokens) if v is not None]
    return Budget(usd=min(usd, default=None), tokens=min(tokens, default=None))


def hold_job(stores: Stores, job_id: str, bound: Budget, *, spawner: Spawner | None = None) -> None:
    """THE job's hold on its account, opened at admission: the coupon's reserve for it, which its
    book and every other launch's wallet read. A *spawner*'s run draws on its open cell or else
    its job, naming the kind the spawner files the run's sends as."""
    parent = None if spawner is None else draws_on(held(spawner.book, SpendBook))
    kind = None if spawner is None else spawner.kind
    stores.charges.hold(job_id, bound, parent=parent, resource=kind)


def release_run(stores: Stores, hold_id: str) -> None:
    """The job's hold closes once: at its line's end, its job's release, or `reap_dead_runs`."""
    if hold_id in money_on(stores.charges.path).open:
        stores.charges.release(hold_id)


def reap_dead_runs(projects_root: Path, job_registry: JobRegistry) -> None:
    """Releases each job whose producer is gone and closes its hold; an inner run's closes with
    the enclosing run's, whose producer it shared."""
    for job in job_registry.reap_orphans():
        if not isinstance(job.holder, InnerRun):
            release_run(tenant_stores(projects_root, WorkspaceDir(Path(job.workspace))), job.job_id)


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
            hold_id=claim.hold_id if (claim := stores.campaigns.holds(cycle).claim) else "",
            metered_on=stores.campaigns.ledger(cycle),
            meters=meter,
        )
        for cycle in {hop, *stores.campaigns.campaign_cycle_hops(hop.campaign_id)}
    }
    counts = {cycle: book.count() for cycle, book in books.items()}
    parts = reduce(SpendCount.plus, {books[c].hold_id: n for c, n in counts.items()}.values())
    money = money_on(stores.charges.path)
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


def _nothing_on(face: Budget) -> Budget:
    """Zero on each unit *face* bounds, unbounded on the rest."""
    return Budget(
        usd=UNBOUNDED if face.usd is None else 0.0, tokens=UNBOUNDED if face.tokens is None else 0
    )


def read_account_wallet(
    *,
    user: User,
    stores: Stores,
    job_registry: JobRegistry,
    excluding_job_id: str | None = None,
    excluding_campaign: str | None = None,
) -> AccountWallet:
    """What the coupon has left past every bill, less what each live run may still draw. A dead
    producer's hold closes at the sweep (`reaper.py::sweep`), never at a read."""
    coupon = read_coupon(stores)
    if coupon.unmetered:
        return AccountWallet(coupon, coupon.face)
    history = (
        ZERO_SPEND
        if excluding_campaign is None
        else campaign_spend(stores.base_dir, stores.charges, excluding_campaign).host
    )
    held = _live_holds(
        stores, job_registry, user_id=user.user_id, excluding_job_id=excluding_job_id
    )
    if held is None:
        return AccountWallet(coupon, _nothing_on(coupon.face), contended=True)
    left, spent = coupon.left, coupon.spent
    headroom = Budget(
        usd=None
        if left.usd is None
        else _grace_bounded(max(0.0, left.usd - held.usd_amount), spent) + history.at_most_usd,
        tokens=None
        if left.tokens is None
        else max(0, left.tokens - held.token_amount) + history.used_tokens,
    )
    return AccountWallet(coupon, headroom, history=history, held=held)


def account_wallet(stores: Stores) -> AccountWallet:
    """The wallet a fresh launch on this account is admitted against: what a check-in offers and
    ``/auth/coupon`` serves, so neither can say other than ``admit_launch``."""
    return read_account_wallet(
        user=account_or_opening(stores),
        stores=stores,
        job_registry=JobRegistry.attach(stores.jobs_dir),
    )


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
    """The most a launch sending *sends* may declare before ``admit_launch`` refuses it whole."""
    if wallet.contended or not sends_draw_coupon(sends):
        return Budget()
    return wallet.headroom


def admit_launch(
    *,
    declared: Budget,
    user: User,
    stores: Stores,
    job_registry: JobRegistry,
    job_id: str,
    campaign_id: str | None,
    sends: tuple[Send, ...],
) -> tuple[Budget, Budget]:
    """Refused WHOLE, never clamped. The admitted budget, then what the coupon reserves for it.

    A run none of whose *sends* draws the coupon is refused nothing here and reserves none of it,
    so a send on the box's key it did not declare is refused where it is held."""
    wallet = read_account_wallet(
        user=user,
        stores=stores,
        job_registry=job_registry,
        excluding_job_id=job_id,
        excluding_campaign=campaign_id,
    )
    refusal = launch_refusal(
        wallet, declared, sends, stores=stores, refusing=job_registry.get(job_id)
    )
    if refusal is not None:
        raise refusal
    admitted = _admitted(stores, declared, sends)
    if not sends_draw_coupon(sends):
        return admitted, _nothing_on(wallet.coupon.face)
    if wallet.contended:
        raise launch_contended("what this account has left")
    return admitted, _reserve(admitted, wallet.coupon_room)


def _admitted(stores: Stores, declared: Budget, sends: tuple[Send, ...]) -> Budget:
    """*declared*, capped at the USD one launch of this account may hold: the free tier's ceiling
    on a run any of whose *sends* draws the coupon, so neither a `start-run` budget nor a
    `set-limits` lifts it. An axis the run leaves undeclared stays unnamed, so the reserve takes
    it for no ceiling; declaring nothing reads the cap alone."""
    bound = _tier_bound(stores, sends)
    if bound is None:
        return declared
    return declared.over(Budget(usd=_lowest(declared.usd, bound)))


def _tier_bound(stores: Stores, sends: tuple[Send, ...]) -> float | None:
    """The free tier's dollar ceiling on a run any of whose *sends* draws the coupon."""
    return tier_ceiling(stores) if sends_draw_coupon(sends) else None


def _unenforceable(
    stores: Stores, sends: tuple[Send, ...], *, usd: float | None, room: Budget
) -> BudgetUnenforceableError | None:
    """THE unenforceable test, of a launch and of a set-limits, as `SpendBook.refuse_unpriced`
    would refuse at round 0: cells no rate bounds under a dollar ceiling, the run's own *usd* or
    the account's allowance (the free tier's cap, or the coupon's dollar *room* on a send that
    draws it). The allowance is named where it binds, since no run can drop it."""
    tier = _tier_bound(stores, sends)
    for send in sends:
        if not isinstance(send, BackendCells) or send.priced:
            continue
        allowance = tier is not None or (draws_coupon(send.payer) and room.usd is not None)
        if allowance or usd is not None:
            return BudgetUnenforceableError(
                backend=send.backend, binds="allowance" if allowance else "run"
            )
    return None


def launch_refusal(
    wallet: AccountWallet,
    declared: Budget,
    sends: tuple[Send, ...],
    *,
    stores: Stores,
    refusing: Job | None,
) -> SendRefusedError | None:
    """THE answer to a launch declaring *declared* and sending *sends*: ``admit_launch`` raises it
    and a check-in serves it. A provider no key pays, then cells no rate bounds under a dollar
    ceiling, then the coupon, which a run drawing none of, or a contended read, refuses nothing;
    each refusal names the first send it binds."""
    for send in sends:
        if isinstance(send, ProviderSend) and send.payer is None:
            return unpaid(send.provider)
    room, admitted = wallet.headroom, _admitted(stores, declared, sends)
    if (unpriced := _unenforceable(stores, sends, usd=declared.usd, room=room)) is not None:
        return unpriced
    drawing = next((send for send in sends if draws_coupon(send.payer)), None)
    if drawing is None or wallet.contended:
        return None
    what = "this launch" if refusing is None else refusing.what
    if wallet.launch_room_gone:
        return wallet.refused(drawing, what=what)
    # What the run itself declares: a delegate's cap past the coupon is held by the reserve.
    asked = None if declared.usd is None else admitted.usd
    if room.usd is not None and asked is not None and asked > room.usd:
        return wallet.refused(drawing, what=what, declares=Budget(usd=asked))
    if room.tokens is not None and admitted.tokens is not None and admitted.tokens > room.tokens:
        return wallet.refused(drawing, what=what, declares=Budget(tokens=admitted.tokens))
    return None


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
            user=account_of(stores),
            stores=stores,
            job_registry=job_registry,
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
    hold_job(stores, hold_id, Budget())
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
    """THE preflight a cycle's Start and a fork's preview ask, with no slot: what `admit_launch`
    raises for a launch declaring *declared* and sending *sends*."""
    return launch_refusal(account_wallet(stores), declared, sends, stores=stores, refusing=None)


def clamped_change(
    requested: Budget,
    *,
    stores: Stores,
    job_registry: JobRegistry,
    job: Job | None,
    hop: CycleHop,
    sends: tuple[Send, ...],
) -> tuple[Budget, Budget]:
    """Clamps only a NAMED, bounded money axis: a lift stays a lift, which the reservation binds.
    The change, then what the coupon reserves for it."""
    wallet = read_account_wallet(
        user=account_of(stores),
        stores=stores,
        job_registry=job_registry,
        excluding_job_id=None if job is None else job.job_id,
        excluding_campaign=hop.campaign_id,
    )
    # Refuse rather than clamp: a contended wallet's zero would write a $0 ceiling on a funded run.
    if wallet.contended:
        raise launch_contended("this campaign's ceiling")
    bound = _admitted(stores, Budget(), sends).usd
    room = wallet.headroom
    # A dollar ceiling its cells cannot be held to is refused as a launch under it is.
    if requested.usd is not None and (
        unpriced := _unenforceable(stores, sends, usd=requested.usd, room=room)
    ):
        raise unpriced
    # A campaign ceiling is the operator's: past the coupon only where none of its sends draws it.
    draws = sends_draw_coupon(sends)
    clamp = room.over(Budget(usd=_lowest(room.usd, bound))) if draws else Budget(usd=bound)
    change = requested.over(
        Budget.model_validate(
            {
                axis: UNBOUNDED
                if (v := getattr(requested, axis)) is None
                else _lowest(v, getattr(clamp, axis))
                for axis in requested.named & MONEY_AXES
            }
        )
    )
    moved = requested.named & MONEY_AXES
    # As `admit_launch` reserves: none of the coupon for a run none of whose sends draws it.
    reserve = _reserve(change.only(moved), wallet.coupon_room) if draws else _nothing_on(room)
    return change, reserve.only(moved)


def _reserve(budget: Budget, headroom: Budget) -> Budget:
    """What the coupon holds for a run, per money axis: twice the run's ceiling where it caps the
    axis, at most the coupon's room (`AccountWallet.coupon_room`); else the whole room. A USD ceiling the coupon bounds holds no
    tokens: every send under it is priced (`SpendBook.refuse_unpriced`), so the dollars bound it.
    ``None`` where no coupon bounds the axis."""
    priced = budget.usd is not None and headroom.usd is not None
    held: dict[str, float | int | Unbounded] = {}
    for axis in sorted(MONEY_AXES):
        room, ceiling = getattr(headroom, axis), getattr(budget, axis)
        if ceiling is not None:
            held[axis] = UNBOUNDED if room is None else min(room, RESERVE_PER_CEILING * ceiling)
        elif axis != "tokens" or not priced:
            held[axis] = UNBOUNDED if room is None else room
    return Budget.model_validate(held)


def _live_holds(
    stores: Stores, job_registry: JobRegistry, *, user_id: str, excluding_job_id: str | None
) -> Budget | None:
    """What the open holds still hold of the coupon (`Money.held_back`), but a job's whose producer
    is gone, though its hold stands until the sweep closes it: a hold no job is known dead for
    counts, an unloadable job's included. ``None`` fails closed on an unstamped sibling, whose hold
    is not written yet. Exclusion is by job, never by hop."""
    running = job_registry.list_holding_spend(user_id=user_id)
    own = next((j for j in running if j.job_id == excluding_job_id), None)
    if any(admitting_before(job, own) for job in running if job.job_id != excluding_job_id):
        return None
    excluded = {job.job_id for job in job_registry.list_unreaped(user_id=user_id)}
    if excluding_job_id is not None:
        excluded.add(excluding_job_id)
    return money_on(stores.charges.path).held_back(excluded)


def _grace_bounded(remaining: float, spent: UserSpend) -> float:
    """A CEILING on the remainder, so an already-exhausted account gets nothing."""
    if bill_is_floor(spent.unpriced_tokens):
        return min(remaining, settings.UNPRICED_GRACE_USD)
    return remaining


def _lowest(*values: float | None) -> float | None:
    present = [v for v in values if v is not None]
    return min(present) if present else None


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
