"""THE admission of money: pure over one `Money` fold and named inputs."""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum
from functools import reduce
from typing import NamedTuple

from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import Job
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.money_fold import Money
from promptpotter.domain.money_text import CEILING_METER_LABELS, budget_text, usd_text
from promptpotter.domain.records.money import Hold, claim_id
from promptpotter.domain.said import Tone
from promptpotter.domain.spend import (
    MONEY_AXES,
    NOTHING_METERED,
    RESERVE_PER_CEILING,
    ZERO_SPEND,
    Budget,
    CeilingMeter,
    HeldBudget,
    KeySource,
    Remainder,
    TokenUsageKind,
    UserSpend,
    bill_is_floor,
    draws_coupon,
)
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
    QuotaExceededError,
    RateLimitedError,
    SendRefusedError,
)


class Coupon(NamedTuple):
    face: Budget
    # What the box's keys paid for this account; its own keys' bills never draw the coupon.
    spent: UserSpend

    @property
    def unmetered(self) -> bool:
        return self.face.usd is None and self.face.tokens is None

    @property
    def drawn(self) -> Budget:
        """What the face is compared against: an unpriced bill counted at its bound, since what it
        may have cost is not the coupon's to give again."""
        return Budget.amount(self.spent.at_most_usd, self.spent.used_tokens)

    @property
    def left(self) -> Remainder:
        return self.face.less(self.drawn)

    @property
    def exhausted(self) -> bool:
        return self.left.run_out


class ProviderSend(NamedTuple):
    """A send this process makes on *provider*, paid per `paying_key`; ``None`` where no key pays,
    refused naming *key*, the box's setting that would hold one (`host_key_attr`)."""

    provider: str
    payer: KeySource | None
    key: str

    def unpaid(self) -> NoApiKeyError:
        """THE refusal of a send on *provider* that no key pays."""
        return NoApiKeyError(provider=self.provider, key=self.key)


class BackendCells(NamedTuple):
    """A backend's cells, paid per `cells_paid_by` and priced as its connector declares."""

    backend: str
    payer: KeySource
    priced: bool


type Send = ProviderSend | BackendCells


def sends_draw_coupon(sends: tuple[Send, ...]) -> bool:
    """Whether a launch sending *sends* draws the coupon: any of them is paid from it."""
    return any(draws_coupon(send.payer) for send in sends)


class AllowanceState(StrEnum):
    """What the host's allowance does for this account's next launch: one closed set, each surface
    reading its words off `ALLOWANCE_STATE_INFO`."""

    # The box's operator, or a face bounding no unit: nothing meters the box's keys for it.
    UNMETERED = "unmetered"
    # What the box's keys drew reached the face on some unit.
    USED_UP = "used_up"
    # Drawn is under the face, but the account's running campaigns hold the rest.
    HELD = "held"
    OPEN = "open"


class AllowanceStateInfo(NamedTuple):
    label: str
    # Stands where the amount drawn would, where no unit is bounded.
    left_word: str
    lede: str
    # `warn` where nothing is left of it for a new launch.
    tone: Tone


ALLOWANCE_STATE_INFO: dict[AllowanceState, AllowanceStateInfo] = {
    # "Allowance", never "Spend": a run's spend is its own figure, beside this one.
    AllowanceState.UNMETERED: AllowanceStateInfo(
        "Allowance",
        "unmetered",
        "Nothing meters this account's sends on the host's keys: it runs the box, or its "
        "allowance bounds no unit.",
        tone="quiet",
    ),
    AllowanceState.USED_UP: AllowanceStateInfo(
        "Allowance used up",
        "used up",
        "Used up: the host's keys send nothing more for this account. A provider your own key "
        "pays still sends, and every result stays readable.",
        tone="warn",
    ),
    AllowanceState.HELD: AllowanceStateInfo(
        "Allowance held",
        "held by your running campaigns",
        "Held: your running campaigns hold what is left, so a new one drawing it starts once one "
        "ends.",
        tone="warn",
    ),
    AllowanceState.OPEN: AllowanceStateInfo(
        "Allowance",
        "left",
        "What the host's provider keys may pay for this account over its life. A key of your own "
        "pays every send on its provider instead, billed to you, and never draws it.",
        tone="quiet",
    ),
}
assert ALLOWANCE_STATE_INFO.keys() == set(AllowanceState)


class AccountWallet(NamedTuple):
    """One read of an account's coupon, and what a launch may still hold of it once in-flight
    reservations are held back."""

    coupon: Coupon
    headroom: Budget
    # What an unpriced bill is lent past the face, at most (`UNPRICED_GRACE_USD`).
    grace_usd: float
    # Headroom is quoted at zero, not twice: a contended account has money and needs a retry.
    contended: bool = False
    # The excluded campaign's own spend, which `headroom` makes room for: its ceiling counts it.
    history: UserSpend = ZERO_SPEND
    # What the account's other live runs reserve of the coupon: `headroom` is net of it.
    held: Budget = NOTHING_METERED

    @property
    def _coupon_left(self) -> Remainder:
        """`headroom` less the history it makes room for, which a campaign ceiling counts and the
        coupon already drew: what the coupon itself has for the launch."""
        return self.headroom.less(Budget.amount(self.history.at_most_usd, self.history.used_tokens))

    @property
    def coupon_room(self) -> Budget:
        """What the coupon may reserve for the launch."""
        return self._coupon_left.budget

    @property
    def launch_room_gone(self) -> bool:
        """A contended wallet quotes zero and has room: a launch still being admitted holds it."""
        return not self.contended and self._coupon_left.run_out

    @property
    def state(self) -> AllowanceState:
        if self.coupon.unmetered:
            return AllowanceState.UNMETERED
        if self.coupon.exhausted:
            return AllowanceState.USED_UP
        if self.contended or self.launch_room_gone:
            return AllowanceState.HELD
        return AllowanceState.OPEN

    def refused(
        self, drawing: Send, *, what: str, declares: Budget | None = None
    ) -> HostAllowanceExhaustedError:
        """THE allowance's refusal, in the terms ``headroom`` is computed from, so the sentence
        cannot disagree with the arithmetic: what *what* declares against the face, what is drawn
        and held, the unpriced grace, what is left, and the send that draws it."""
        face, spent = self.coupon.face, self.coupon.spent
        terms = [f"{budget_text(self.coupon.drawn, on=face)} drawn of {budget_text(face)}"]
        if self.held != NOTHING_METERED:
            terms.append(f"{budget_text(self.held, on=face)} held by your running campaigns")
        if bill_is_floor(spent.unpriced_tokens) and face.usd is not None:
            terms.append(
                f"{spent.unpriced_tokens:,} tokens no rate prices, so at most "
                f"{usd_text(self.grace_usd)} more is lent"
            )
        named: str | None = None
        match drawing:
            case ProviderSend(provider=provider):
                sends, named = f"{what}'s sends on {provider}", provider
            case BackendCells(backend=backend):
                sends = f"{what}'s {backend} cells, which go out on the box's keys"
        asks = (
            f"nothing is left for {sends}"
            if declares is None
            else f"{what} declares {budget_text(declares, on=face)}, past the "
            f"{budget_text(self.headroom, on=face)} left for {sends}"
        )
        return HostAllowanceExhaustedError(
            f"The host's allowance: {'; '.join(terms)}, so {asks}.",
            reason=LaunchRefusalReason.OVER_DECLARED
            if declares is not None
            else LaunchRefusalReason.USED_UP
            if self.coupon.exhausted
            else LaunchRefusalReason.HELD,
            provider=named,
        )


def launch_contended(subject: str) -> RateLimitedError:
    """The ``request_slot``→ADMIT window: retryable, as an exhausted ceiling is not."""
    return RateLimitedError(
        f"Another launch on this account is still being admitted, so {subject} cannot be "
        f"quoted yet. Retry in a moment.",
        retry_after_s=_ADMISSION_WINDOW_S,
        code="launch_contended",
    )


# One admission's slot-to-mark window holds no LLM call, so a second retries past it.
_ADMISSION_WINDOW_S = 1.0


def admitting_before(other: Job, mine: Job | None) -> bool:
    """*other* is still at its gate, its hold unwritten: only one EARLIER than *mine* blocks, or two
    simultaneous launches refuse each other."""
    return not other.admitted and (
        mine is None or (other.created_at, other.job_id) < (mine.created_at, mine.job_id)
    )


def held_wallet(
    money: Money,
    coupon: Coupon,
    running: Sequence[Job],
    *,
    excluding: str | None,
    history: UserSpend,
    grace_usd: float,
) -> AccountWallet:
    """What the coupon has left past every bill, less what each run in flight may still draw, as
    *money* stands: a dead producer's hold holds nothing from its death on, swept or not. A job of
    *running* still at its gate, earlier than *excluding*, quotes it contended: its hold is not
    written yet. Exclusion is by job, never by hop; *history* is the excluded campaign's own spend,
    which its ceiling counts."""
    if coupon.unmetered:
        return AccountWallet(coupon, coupon.face, grace_usd=grace_usd)
    own = next((job for job in running if job.job_id == excluding), None)
    if any(admitting_before(job, own) for job in running if job.job_id != excluding):
        return AccountWallet(coupon, _nothing_on(coupon.face), grace_usd=grace_usd, contended=True)
    held = money.held_back(() if excluding is None else (excluding,))
    left, spent = coupon.left, coupon.spent
    usd = None if left.usd is None else max(0.0, left.usd - held.usd_amount)
    # A ceiling on the remainder, so an already-exhausted account gets nothing.
    if usd is not None and bill_is_floor(spent.unpriced_tokens):
        usd = min(usd, grace_usd)
    headroom = Budget(
        usd=None if usd is None else usd + history.at_most_usd,
        tokens=None
        if left.tokens is None
        else max(0, left.tokens - held.token_amount) + history.used_tokens,
    )
    return AccountWallet(coupon, headroom, grace_usd=grace_usd, history=history, held=held)


def capped(declared: Budget, sends: tuple[Send, ...], tier: float | None) -> Budget:
    """*declared*, capped at the USD one launch of this account may hold: the free tier's *tier* on
    a run any of whose *sends* draws the coupon, so neither a `start-run` budget nor a `set-limits`
    lifts it. An axis the run leaves undeclared stays unnamed, so the reserve takes it for no
    ceiling; declaring nothing reads the cap alone."""
    if tier is None or not sends_draw_coupon(sends):
        return declared
    return declared.over(Budget(usd=_lowest(declared.usd, tier)))


def _unenforceable(
    sends: tuple[Send, ...], *, usd: float | None, room: Budget, tier: float | None
) -> BudgetUnenforceableError | None:
    """THE unenforceable test, of a launch and of a set-limits, as `SpendBook.refuse_unpriced`
    would refuse at round 0: cells no rate bounds under a dollar ceiling, the run's own *usd* or
    the account's allowance (the free tier's cap, or the coupon's dollar *room* on a send that
    draws it). The allowance is named where it binds, since no run can drop it."""
    tiered = tier is not None and sends_draw_coupon(sends)
    for send in sends:
        if not isinstance(send, BackendCells) or send.priced:
            continue
        allowance = tiered or (draws_coupon(send.payer) and room.usd is not None)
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
    tier: float | None,
    refusing: Job | None,
) -> SendRefusedError | None:
    """THE answer to a launch declaring *declared* and sending *sends*: `admit` raises it and a
    check-in serves it. A provider no key pays, then cells no rate bounds under a dollar ceiling,
    then the coupon, which a run drawing none of, or a contended read, refuses nothing; each
    refusal names the first send it binds."""
    for send in sends:
        if isinstance(send, ProviderSend) and send.payer is None:
            return send.unpaid()
    room, admitted = wallet.headroom, capped(declared, sends, tier)
    if (unpriced := _unenforceable(sends, usd=declared.usd, room=room, tier=tier)) is not None:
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


def launch_admitted(
    wallet: AccountWallet,
    declared: Budget,
    sends: tuple[Send, ...],
    *,
    tier: float | None,
    refusing: Job | None,
) -> tuple[Budget, Budget]:
    """Refused WHOLE, never clamped. The admitted budget, then what the coupon reserves for it.

    A run none of whose *sends* draws the coupon is refused nothing here and reserves none of it,
    so a send on the box's key it did not declare is refused where it is held."""
    refusal = launch_refusal(wallet, declared, sends, tier=tier, refusing=refusing)
    if refusal is not None:
        raise refusal
    admitted = capped(declared, sends, tier)
    if not sends_draw_coupon(sends):
        return admitted, _nothing_on(wallet.coupon.face)
    if wallet.contended:
        raise launch_contended("what this account has left")
    return admitted, _reserve(admitted, wallet.coupon_room)


def clamped(
    requested: Budget, wallet: AccountWallet, sends: tuple[Send, ...], *, tier: float | None
) -> tuple[Budget, Budget]:
    """Clamps only a NAMED, bounded money axis: a lift stays a lift, which the reservation binds.
    The change, then what the coupon reserves for it."""
    # Refuse rather than clamp: a contended wallet's zero would write a $0 ceiling on a funded run.
    if wallet.contended:
        raise launch_contended("this campaign's ceiling")
    bound, room = capped(Budget(), sends, tier).usd, wallet.headroom
    # A dollar ceiling its cells cannot be held to is refused as a launch under it is.
    if requested.usd is not None and (
        unpriced := _unenforceable(sends, usd=requested.usd, room=room, tier=tier)
    ):
        raise unpriced
    # A campaign ceiling is the operator's: past the coupon only where none of its sends draws it.
    draws = sends_draw_coupon(sends)
    clamp = room.over(Budget(usd=_lowest(room.usd, bound))) if draws else Budget(usd=bound)
    moved = requested.named & MONEY_AXES
    change = requested.over(
        Budget.model_validate(
            {
                axis: UNBOUNDED
                if (v := getattr(requested, axis)) is None
                else _lowest(v, getattr(clamp, axis))
                for axis in moved
            }
        )
    )
    # As a launch reserves: none of the coupon for a run none of whose sends draws it.
    reserve = _reserve(change.only(moved), wallet.coupon_room) if draws else _nothing_on(room)
    return change, reserve.only(moved)


def _reserve(budget: Budget, headroom: Budget) -> Budget:
    """What the coupon holds for a run, per money axis: twice the run's ceiling where it caps the
    axis, at most the coupon's room (`AccountWallet.coupon_room`); else the whole room. A USD
    ceiling the coupon bounds holds no tokens: every send under it is priced
    (`SpendBook.refuse_unpriced`), so the dollars bound it. ``None`` where no coupon bounds the
    axis."""
    priced = budget.usd is not None and headroom.usd is not None
    held: dict[str, float | int | Unbounded] = {}
    for axis in sorted(MONEY_AXES):
        room, ceiling = getattr(headroom, axis), getattr(budget, axis)
        if ceiling is not None:
            held[axis] = UNBOUNDED if room is None else min(room, RESERVE_PER_CEILING * ceiling)
        elif axis != "tokens" or not priced:
            held[axis] = UNBOUNDED if room is None else room
    return Budget.model_validate(held)


def _nothing_on(face: Budget) -> Budget:
    """Zero on each unit *face* bounds, unbounded on the rest."""
    return Budget(
        usd=UNBOUNDED if face.usd is None else 0.0, tokens=UNBOUNDED if face.tokens is None else 0
    )


def _lowest(*values: float | None) -> float | None:
    present = [v for v in values if v is not None]
    return min(present) if present else None


def _within(declared: Budget, enclosing: Budget) -> Budget:
    usd = [v for v in (declared.usd, enclosing.usd) if v is not None]
    tokens = [v for v in (declared.tokens, enclosing.tokens) if v is not None]
    return Budget(usd=min(usd, default=None), tokens=min(tokens, default=None))


class Landed(NamedTuple):
    """A job in flight on a campaign and the cycle it landed on: that cycle's ledger, relative to
    the account, which its claim of the cycle names (`claim_id`), and what the cycle metered."""

    job: Job
    hop: CycleHop
    ledger: str
    metered: Budget


class CampaignShare(NamedTuple):
    """A campaign's ceiling as an admission shares it: the hold it stands as (the campaign's
    directory, relative to the account), the meter it binds, what the campaign metered, and each
    job in flight landed on one of its cycles, oldest first."""

    ceiling: str
    meter: CeilingMeter
    spent: Budget
    landed: tuple[Landed, ...]


def _live(money: Money, landed: Landed) -> bool:
    """Its job admitted and its hold held (`Money.leased`): its claim spends on the campaign."""
    return landed.job.admitted and landed.job.job_id in money.open


def _claimed(money: Money, landed: Landed) -> Hold:
    """A live job's claim of the cycle it landed on: admission files it with the job's hold."""
    claim = money.holds.get(claim_id(landed.job.job_id, landed.ledger))
    if claim is None:
        raise RuntimeError(
            f"job {landed.job.job_id} holds spend on {landed.hop} with no claim of it filed"
        )
    return claim


def _held(share: Budget, own: Budget) -> Budget:
    """A sibling's share less what its cycle has metered, which the campaign's spend counts."""
    left = share.less(own)
    return Budget.amount(max(0.0, left.usd or 0.0), max(0, left.tokens or 0))


def _share(
    ceiling: Budget, money: Money, campaign: CampaignShare, job: Job, on: Landed | None
) -> Budget:
    """THE share of the campaign's *ceiling* a claim of *on*'s cycle is admitted at, read off the
    hold tree: the ceiling less the campaign's metered spend and what each other live cycle's claim
    still holds (a fork's parent holds its share until its line ends), past this cycle's own
    metered spend. A fork not cut yet (*on* ``None``) is shared beside every live cycle, and an
    axis binds every live cycle or none."""
    beside, hop = NOTHING_METERED, None if on is None else on.hop
    for other in campaign.landed:
        if other.job.job_id == job.job_id or other.hop == hop:
            continue
        if admitting_before(other.job, job):
            raise launch_contended("this campaign's ceiling")
        if not _live(money, other):
            continue
        held = _claimed(money, other).bound
        for axis in sorted(MONEY_AXES):
            ours, theirs = getattr(ceiling, axis), getattr(held, axis)
            if (ours is None) != (theirs is None):
                cycle = other.hop.cycle_id
                unbounded = f"cycle {cycle}" if theirs is None else "this launch"
                raise QuotaExceededError(
                    code="campaign_ceiling_unshared",
                    message=(
                        f"Only one of this launch and cycle {cycle} holds a {axis} "
                        f"ceiling ({unbounded} runs with none), and a campaign's {axis} ceiling "
                        "binds every live cycle or none. Pause the other one, or move the "
                        "campaign's ceiling."
                    ),
                    next_acts=(NextAct(kind=CommandKind.SET_LIMITS, field=f"budget.{axis}"),),
                )
        beside = beside.plus(_held(held, other.metered))
    left = ceiling.less(campaign.spent, beside)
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
                f"{budget_text(campaign.spent, on=ceiling)} {CEILING_METER_LABELS[campaign.meter]}"
                f"{held_beside} the campaign's ceiling."
            ),
            next_acts=(NextAct(kind=CommandKind.SET_LIMITS),),
        )
    return left.bound_over(NOTHING_METERED if on is None else on.metered)


def reshare(
    money: Money,
    campaign: CampaignShare,
    moved: Budget,
    *,
    asked: Budget,
    pending: tuple[Hold, Landed] | None = None,
) -> list[Hold]:
    """THE move of a campaign's ceiling as *money* stands, as the lines its door files in one write
    under the gate it holds: the ceiling restated as armed (``None`` lifts), carrying what was
    *asked* of the axes it moves, then each live cycle's claim re-shared oldest first, from what
    the rest held going in, an admission's *pending* claim among them; a reshare never refuses, a
    share running short."""
    moved = moved.only(MONEY_AXES)
    if not moved.named:
        return []
    filed = money.holds.get(campaign.ceiling)
    prior, was_asked = (Budget(), Budget()) if filed is None else (filed.bound, filed.asked)
    ceiling, now_asked = prior.over(moved), was_asked.over(asked.only(moved.named))
    if (ceiling, now_asked) == (prior, was_asked):
        return []
    lines = [Hold.ceiling(campaign.ceiling, ceiling, now_asked)]
    # Read before any moves.
    held = {
        on.job.job_id: (_claimed(money, on), on.metered)
        for on in campaign.landed
        if _live(money, on)
    }
    if pending is not None:
        claimed, on = pending
        held[on.job.job_id] = (claimed, on.metered)
    for job_id, (claim, own) in held.items():
        beside = reduce(
            Budget.plus,
            (_held(c.bound, metered) for o, (c, metered) in held.items() if o != job_id),
            NOTHING_METERED,
        )
        share = claim.bound.over(
            moved.less(campaign.spent, beside).bound_over(own).only(moved.named)
        )
        if share != claim.bound:
            lines.append(claim.restated(share))
    return lines


class Launching(NamedTuple):
    """What a launch is admitted against: its account's wallet, and the free tier's dollar cap."""

    wallet: AccountWallet
    tier: float | None


class Spawned(NamedTuple):
    """A spawned run's spawner, as its admission reads it: the hold its spawner's book draws on
    (`draws_on`), what that book has left, and the kind and ledger its spawner files its sends at."""

    parent: str
    room: Remainder
    kind: TokenUsageKind
    ledger: str


class MoneyAsk(NamedTuple):
    """One admission of a run or pass sending *sends*, every read it decides on named: *campaign*
    is what it spends on, *on* the cycle it claims, ``None`` until its cut or mint names one, which
    lands it (`opening.py::land_job`)."""

    job: Job
    declared: Budget
    asked: Budget
    sends: tuple[Send, ...]
    step_rounds: int | None
    campaign: CampaignShare | None
    on: Landed | None
    drawn: Launching | Spawned


def admit(money: Money, ask: MoneyAsk) -> tuple[list[Hold], HeldBudget]:
    """THE admission of every run and pass, as *money* stands: its hold on the account, its claim
    of its cycle at its share and the reshare that claim stands in, the lines its door files in one
    write. A launch is admitted against its wallet; a spawned run against what its spawner's book
    has left, whose hold binds its sends, refused where that book let it go."""
    job, declared, campaign, drawn = ask.job, ask.declared, ask.campaign, ask.drawn
    if isinstance(drawn, Launching):
        admitted, reserve = launch_admitted(
            drawn.wallet, declared, ask.sends, tier=drawn.tier, refusing=job
        )
        # The campaign's ceiling as composed, never as a delegate's claim clamped it: the
        # account binds through the reservation.
        ceiling = admitted.over(Budget(usd=admitted.usd if declared.usd is None else declared.usd))
        spawned = None
    else:
        if not money.holding(drawn.parent):
            raise QuotaExceededError(
                code="spawner_ended",
                message=f"The run spawning job {job.job_id} has ended: its hold draws nothing more.",
            )
        # The spawner's room is spendable from NOW, on top of what the campaign spent.
        spent = NOTHING_METERED if campaign is None else campaign.spent
        admitted = ceiling = declared.over(_within(declared, drawn.room.bound_over(spent)))
        reserve, spawned = Budget(), drawn
    share = Budget(usd=ceiling.usd, tokens=ceiling.tokens)
    if campaign is not None:
        share = _share(share, money, campaign, job, ask.on)
    # One write on the book: its hold, its claim, and the reshare its claim stands in.
    lines = [job_hold(job.job_id, reserve, spawned)]
    pending = None
    if ask.on is not None:
        lines.append(claim := Hold.claim(job.job_id, ask.on.ledger, share))
        pending = (claim, ask.on)
    if campaign is not None:
        lines += reshare(money, campaign, ask.asked, asked=ask.asked, pending=pending)
    return lines, HeldBudget(
        admitted=admitted,
        standing=ask.asked,
        job_id=job.job_id,
        share=share,
        step_rounds=ask.step_rounds,
    )


def job_hold(job_id: str, bound: Budget, spawned: Spawned | None) -> Hold:
    """THE job's hold on its account, as admission files it: the coupon's reserve for it, which its
    book and every other launch's wallet read. A *spawned* run's draws on its spawner's, naming the
    kind its spawner files its sends as and the ledger they land on, where every bill under it is
    filed too (`MoneyFold._file`)."""
    if spawned is None:
        return Hold.account(job_id, bound, parent=None)
    parent, kind, ledger = spawned.parent, spawned.kind, spawned.ledger
    return Hold.account(job_id, bound, parent=parent, resource=kind, ledger=ledger, spawned=True)
