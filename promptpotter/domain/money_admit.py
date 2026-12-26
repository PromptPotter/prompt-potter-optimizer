"""THE admission of money: pure over one `Money` fold and named inputs."""

import math
from collections.abc import Sequence
from enum import StrEnum
from fractions import Fraction
from functools import reduce
from typing import NamedTuple

from promptpotter.domain.campaign import Campaign, CampaignCycle
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import Job
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.money_fold import Money
from promptpotter.domain.money_text import CEILING_METER_LABELS, budget_text, count_text, usd_text
from promptpotter.domain.records.money import Hold
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.said import Tone
from promptpotter.domain.spend import (
    MONEY_AXES,
    NOTHING,
    RESERVE_PER_CEILING,
    ZERO_SPEND,
    Amount,
    Budget,
    CeilingMeter,
    HeldBudget,
    KeySource,
    TokenUsageKind,
    UserSpend,
    draws_coupon,
)
from promptpotter.domain.spend_rollup import FiledMeter
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    ConflictError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
    RateLimitedError,
    SendRefusedError,
)


class CouponTerms(NamedTuple):
    """What a coupon reads beside the book, none of it money: the box's config and who asks."""

    # The box's coupon (`settings.HOST_COUPON`) for an account no grant names (`Money.granted`).
    default_face: Budget
    # The box's operator: nothing meters the box's keys for them, granted or not.
    host: bool
    # What an unpriced bill is lent past the face, at most (`settings.UNPRICED_GRACE_USD`).
    grace_usd: float


class Coupon(NamedTuple):
    face: Budget
    # `Money.coupon_spent`: the account's own keys' bills never draw the coupon.
    spent: UserSpend

    @classmethod
    def of(cls, money: Money, terms: CouponTerms) -> Coupon:
        """The coupon as the account's book stands: its face as granted, else the box's."""
        granted = money.granted
        face = Budget() if terms.host else terms.default_face if granted is None else granted.face
        return cls(face=face, spent=money.coupon_spent)

    @property
    def unmetered(self) -> bool:
        return self.face.usd is None and self.face.tokens is None

    @property
    def drawn(self) -> Budget:
        return self.spent.drawn.budget

    @property
    def left(self) -> Amount:
        return self.face.as_amount.less(self.spent.drawn)

    @property
    def exhausted(self) -> bool:
        return bool(self.left.run_out)

    @property
    def drew_unpriced_tokens(self) -> bool:
        """The grace's mark (the operator's rule): tokens no rate prices were drawn, never a count of parts at no price."""
        return self.spent.unpriced_tokens > 0


class ProviderSend(NamedTuple):
    """A send this process makes on *provider*, paid per `paying_key`; ``None`` where no key pays,
    refused naming *key*, the box's setting that would hold one (`host_key_attr`)."""

    provider: str
    payer: KeySource | None
    key: str

    def unpaid(self) -> NoApiKeyError:
        return NoApiKeyError(provider=self.provider, key=self.key)


class BackendCells(NamedTuple):
    """A backend's cells, paid per `cells_paid_by` and priced as its connector declares."""

    backend: str
    payer: KeySource
    priced: bool


type Send = ProviderSend | BackendCells


def sends_draw_coupon(sends: tuple[Send, ...]) -> bool:
    return any(draws_coupon(send.payer) for send in sends)


class AllowanceState(StrEnum):
    """What the host's allowance does for this account's next launch: one closed set, each surface
    reading its words off `ALLOWANCE_STATE_INFO`."""

    # The box's operator, or a face bounding no unit: nothing meters the box's keys for it.
    UNMETERED = "unmetered"
    # What the box's keys drew reached the face on some unit.
    USED_UP = "used_up"
    # Drawn is under the face, but the account's running jobs hold the rest.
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
        "Nothing meters this account's sends on the host's keys: it runs the box, or its allowance bounds no unit.",
        tone="quiet",
    ),
    AllowanceState.USED_UP: AllowanceStateInfo(
        "Allowance used up",
        "used up",
        "Used up, over every account opened with this sign-in: the host's keys send nothing more for it. A provider "
        "your own key pays still sends, and every result stays readable.",
        tone="warn",
    ),
    AllowanceState.HELD: AllowanceStateInfo(
        "Allowance held",
        "held by your running jobs",
        "Held: your running jobs hold what is left, so a new one drawing it starts once one ends.",
        tone="warn",
    ),
    AllowanceState.OPEN: AllowanceStateInfo(
        "Allowance",
        "left",
        "What the host's provider keys may pay for this sign-in, for life: deleting the account does not refill it. A "
        "key of your own pays every send on its provider instead, billed to you, and never draws it.",
        tone="quiet",
    ),
}
assert ALLOWANCE_STATE_INFO.keys() == set(AllowanceState)


class AccountWallet(NamedTuple):
    """One read of an account's coupon, and what a launch may still hold of it."""

    coupon: Coupon
    headroom: Budget
    # What an unpriced bill is lent past the face, at most (`UNPRICED_GRACE_USD`).
    grace_usd: float
    # Headroom is quoted at zero, not twice: a contended account has money and needs a retry.
    contended: bool = False
    # The excluded campaign's own spend, which `headroom` makes room for: its ceiling counts it.
    history: UserSpend = ZERO_SPEND
    # What the account's other live runs reserve of the coupon: `headroom` is net of it.
    held: Amount = NOTHING

    @property
    def _coupon_left(self) -> Amount:
        """`headroom` less the history it makes room for, which a campaign ceiling counts and the
        coupon already drew: what the coupon itself has for the launch."""
        return self.headroom.as_amount.less(self.history.drawn)

    @property
    def coupon_room(self) -> Budget:
        return self._coupon_left.budget

    @property
    def launch_room_gone(self) -> bool:
        """A contended wallet quotes zero and has room: a launch still being admitted holds it."""
        return not self.contended and bool(self._coupon_left.run_out)

    @property
    def state(self) -> AllowanceState:
        if self.coupon.unmetered:
            return AllowanceState.UNMETERED
        if self.coupon.exhausted:
            return AllowanceState.USED_UP
        if self.contended or self.launch_room_gone:
            return AllowanceState.HELD
        return AllowanceState.OPEN

    def past(self, declared: Budget, ask: LaunchAsk, *, tier: float | None) -> AccountWallet:
        """As the launch asked beside *ask*, which declares *declared*, reads it, its reserve held: an axis unnamed holds
        nothing."""
        if self.contended:
            return self
        taken = _reserved(self, capped(declared, ask.sends, tier), ask).as_amount.floored(NOTHING)
        return self._replace(headroom=self.headroom.as_amount.less(taken).budget, held=self.held.plus(taken))

    def refused(self, drawing: Send, *, what: str, declares: Budget | None = None) -> HostAllowanceExhaustedError:
        """THE allowance's refusal, in the terms ``headroom`` is computed from, so the sentence
        cannot disagree with the arithmetic."""
        face, spent = self.coupon.face, self.coupon.spent
        terms = [f"{budget_text(self.coupon.drawn, on=face)} drawn of {budget_text(face)}"]
        if self.held != NOTHING:
            terms.append(f"{budget_text(self.held, on=face)} held by your running jobs")
        if self.coupon.drew_unpriced_tokens and face.usd is not None:
            terms.append(
                f"{spent.unpriced_tokens:,} tokens no rate prices, so at most {usd_text(self.grace_usd)} more is lent"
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
    # The ``request_slot``→ADMIT window: retryable, as an exhausted ceiling is not.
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
    return not other.admitted and (mine is None or (other.created_at, other.job_id) < (mine.created_at, mine.job_id))


def wallet_on(
    money: Money, terms: CouponTerms, running: Sequence[Job], *, excluding: str | None, campaign: str | None
) -> AccountWallet:
    """What the coupon has left past every bill, less what each run in flight may still draw, as the book *money*
    stands: one fold of its lines. A job of *running* (the box's fold) still at its gate, earlier than *excluding*,
    quotes it contended; the spend under *campaign* (its directory, `Hold.ceiling`), which its ceiling counts, is made
    room for."""
    coupon, grace_usd = Coupon.of(money, terms), terms.grace_usd
    history = ZERO_SPEND if campaign is None else money.spent_under(campaign).host
    if coupon.unmetered:
        return AccountWallet(coupon, coupon.face, grace_usd=grace_usd)
    own = next((job for job in running if job.job_id == excluding), None)
    if any(admitting_before(job, own) for job in running if job.job_id != excluding):
        return AccountWallet(coupon, _nothing_on(coupon.face), grace_usd=grace_usd, contended=True)
    held = money.held_back(() if excluding is None else (excluding,))
    left = coupon.left
    # The account's one grace, which its jobs in flight share: a ceiling, so an already-exhausted account gets nothing.
    if coupon.face.usd is not None and coupon.drew_unpriced_tokens:
        left = left._replace(usd=min(left.usd, grace_usd))
    return AccountWallet(coupon, left.less(held).bound_over(history.drawn), grace_usd, history=history, held=held)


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
    the account's allowance, named where it binds, since no run can drop it."""
    tiered = tier is not None and sends_draw_coupon(sends)
    for send in sends:
        if not isinstance(send, BackendCells) or send.priced:
            continue
        allowance = tiered or (draws_coupon(send.payer) and room.usd is not None)
        if allowance or usd is not None:
            return BudgetUnenforceableError(backend=send.backend, binds="allowance" if allowance else "run")
    return None


def launch_refusal(
    wallet: AccountWallet, declared: Budget, sends: tuple[Send, ...], *, tier: float | None, refusing: Job | None
) -> SendRefusedError | None:
    """THE answer to a launch declaring *declared* and sending *sends*: `admit` raises it and a check-in serves it. A
    provider no key pays, then cells no rate bounds under a dollar ceiling, then the coupon, which a run drawing none
    of, or a contended read, refuses nothing; each refusal names the first send it binds."""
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
    ask: LaunchAsk,
    *,
    tier: float | None,
    refusing: Job | None,
    drew: Amount = NOTHING,
) -> tuple[Budget, Budget]:
    """Refused WHOLE, never clamped: the admitted budget, then what the coupon reserves for it. Its call alone refuses
    nothing here but at its send (`wallet.py::sending_key`), since an answer already held costs nothing."""
    refusal = launch_refusal(wallet, declared, ask.sends, tier=tier, refusing=refusing)
    if refusal is not None:
        raise refusal
    admitted = capped(declared, ask.sends, tier)
    return admitted, _reserved(wallet, admitted, ask, drew)


def _reserved(wallet: AccountWallet, budget: Budget, ask: LaunchAsk, drew: Amount = NOTHING) -> Budget:
    """What the coupon reserves (`_reserve`): for *ask*'s run at *budget* where a send of it draws the coupon, and for
    its call where that does."""
    runs, call = sends_draw_coupon(ask.sends), ask.call
    if call is not None and not draws_coupon(call.send.payer):
        call = None
    if not runs and call is None:
        return _nothing_on(wallet.coupon.face)
    if wallet.contended:
        raise launch_contended("what this account has left")
    nothing = NOTHING.budget
    return _reserve(
        budget if runs else nothing, wallet.coupon_room, call=nothing if call is None else call.most, drew=drew
    )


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
    if requested.usd is not None and (unpriced := _unenforceable(sends, usd=requested.usd, room=room, tier=tier)):
        raise unpriced
    # A campaign ceiling is the operator's: past the coupon only where none of its sends draws it.
    draws = sends_draw_coupon(sends)
    clamp = room.over(Budget(usd=_lowest(room.usd, bound))) if draws else Budget(usd=bound)
    moved = requested.named & MONEY_AXES
    change = requested.over(
        Budget.model_validate(
            {
                axis: UNBOUNDED if (v := getattr(requested, axis)) is None else _lowest(v, getattr(clamp, axis))
                for axis in moved
            }
        )
    )
    # As a launch reserves: none of the coupon for a run none of whose sends draws it.
    reserve = _reserve(change.only(moved), wallet.coupon_room) if draws else _nothing_on(room)
    return change, reserve.only(moved)


def _reserve(budget: Budget, headroom: Budget, *, call: Budget = NOTHING.budget, drew: Amount = NOTHING) -> Budget:
    """What the coupon holds for a job, per money axis: `RESERVE_PER_CEILING` times its *budget*, less what its cycle
    *drew* before it, and the most its *call* may cost where both cap the axis, at most the coupon's room; else the whole room. Where dollars cap the run and the
    coupon it holds no tokens: every send under them is priced (`SpendBook.refuse_unpriced`)."""
    priced = budget.usd is not None and headroom.usd is not None
    held: dict[str, float | int | Unbounded] = {}
    for axis in ("usd",) if priced else sorted(MONEY_AXES):
        room, ceiling, beside = (getattr(each, axis) for each in (headroom, budget, call))
        if room is None:
            held[axis] = UNBOUNDED
        elif ceiling is None or beside is None:
            held[axis] = room
        else:
            held[axis] = min(room, max(0, RESERVE_PER_CEILING * ceiling - getattr(drew, axis)) + beside)
    return Budget.model_validate(held)


def _nothing_on(face: Budget) -> Budget:
    return Budget(usd=UNBOUNDED if face.usd is None else 0.0, tokens=UNBOUNDED if face.tokens is None else 0)


def _lowest(*values: float | None) -> float | None:
    present = [v for v in values if v is not None]
    return min(present) if present else None


class Landed(NamedTuple):
    """A job in flight on a campaign, the cycle it landed on, and that cycle's ledger (its claim's subject)."""

    job: Job
    hop: CycleHop
    ledger: str


class CampaignShare(NamedTuple):
    """A campaign's ceiling as an admission shares it: its directory (the ceiling's subject), the meter it binds, and
    each job in flight landed on one of its cycles, oldest first. What each meters is the book's (`Money.filed`)."""

    directory: str
    meter: CeilingMeter
    landed: tuple[Landed, ...]

    def spent(self, money: Money) -> FiledMeter:
        """What every send and replay filed under the campaign meters, a deleted cycle's included."""
        return money.filings_under(self.directory).metered[self.meter]

    def metered(self, money: Money, on: Landed) -> Amount:
        return money.filings_under(on.ledger).metered[self.meter].admitted


def _live(money: Money, landed: Landed) -> bool:
    return landed.job.admitted and landed.job.job_id in money.open


def _claimed(money: Money, landed: Landed) -> Hold:
    """A live job's claim of the cycle it landed on: admission files it with the job's hold."""
    claim = money.of_subject("cycle", landed.ledger, landed.job.job_id)
    if claim is None:
        raise RuntimeError(f"job {landed.job.job_id} holds spend on {landed.hop} with no claim of it filed")
    return claim


def _earlier(money: Money, on: Landed) -> Amount:
    """What *on*'s job kept on the cycles it forked itself off, each claim of one left at what its cycle spent."""
    claims = (
        money.holds[hold_id]
        for (kind, ledger, job), hold_id in money.by_subject.items()
        if (kind, job) == ("cycle", on.job.job_id) and ledger != on.ledger
    )
    return reduce(Amount.plus, (claim.bound.as_amount for claim in claims if claim.part is not None), NOTHING)


def _share(ceiling: Budget, money: Money, campaign: CampaignShare, job: Job | None, on: Landed | None) -> Budget:
    """THE share of the campaign's *ceiling* a claim of *on*'s cycle is admitted at, read off the hold tree: the ceiling
    less the campaign's metered spend and what each other live cycle's claim still holds (a fork's parent holds its
    share until its line ends), past this cycle's own metered spend. A launch on no cycle yet (*on* ``None``) is shared
    beside every live cycle, one still asked (*job* ``None``) too, and an axis binds every live cycle or none."""
    beside: list[Amount] = []
    hop = None if on is None else on.hop
    for other in campaign.landed:
        if (job is not None and other.job.job_id == job.job_id) or other.hop == hop:
            continue
        if job is not None and admitting_before(other.job, job):
            raise launch_contended("this campaign's ceiling")
        if not _live(money, other):
            continue
        held = _claimed(money, other).bound
        for axis in sorted(MONEY_AXES):
            ours, theirs = getattr(ceiling, axis), getattr(held, axis)
            if (ours is None) != (theirs is None):
                cycle = other.hop.cycle_id
                unbounded = f"cycle {cycle}" if theirs is None else "this launch"
                raise ConflictError(
                    code="campaign_ceiling_unshared",
                    message=(
                        f"Only one of this launch and cycle {cycle} holds a {axis} ceiling ({unbounded} runs with "
                        f"none), and a campaign's {axis} ceiling binds every live cycle or none. Pause the other one, "
                        "or move the campaign's ceiling."
                    ),
                    next_acts=(
                        NextAct(kind=CommandKind.SET_LIMITS, field=f"budget.{axis}", value="the cap they share"),
                    ),
                )
        # Less what its cycle has metered, which the campaign's spend counts.
        beside.append(held.as_amount.less(campaign.metered(money, other)).floored(NOTHING))
    spent, out = campaign.spent(money), reduce(Amount.plus, beside, NOTHING)
    left = ceiling.as_amount.less(spent.admitted).less(out)
    if left.run_out:
        # A raise by itself is divided among the live cycles alone (`reshare`): beside one, only a launch naming it is
        # admitted at it.
        remedy, kind = ". Raise the campaign's ceiling.", CommandKind.SET_LIMITS
        if beside:
            remedy = (
                f" and {budget_text(out, on=ceiling)} held by its other live cycles, which a raise by itself goes "
                "to. Pause one, or start the run with a higher ceiling named."
            )
            kind = CommandKind.START_RUN
        meter = CEILING_METER_LABELS[campaign.meter]
        said = count_text(spent.beside(), meter, on=ceiling) or f"{budget_text(NOTHING, on=ceiling)} {meter}"
        raise ConflictError(
            code="campaign_ceiling_held",
            message=f"This campaign's ceiling ({budget_text(ceiling)}) is used up: {said}{remedy}",
            next_acts=tuple(NextAct(kind=kind, field=f"budget.{axis}", value="a higher cap") for axis in left.run_out),
        )
    return left.bound_over(NOTHING if on is None else campaign.metered(money, on))


def _ceiling(declared: Budget, admitted: Budget) -> Budget:
    """The campaign's ceiling as composed: a delegate's clamp binds the account's reservation alone."""
    return Budget(usd=admitted.usd if declared.usd is None else declared.usd, tokens=admitted.tokens)


def ceiling_refusal(
    money: Money, campaign: CampaignShare, declared: Budget, sends: tuple[Send, ...], *, tier: float | None
) -> ConflictError | None:
    """What `admit` raises of *campaign*'s ceiling, answered at the ask; a sibling still at its gate refuses nothing."""
    try:
        _share(_ceiling(declared, capped(declared, sends, tier)), money, campaign, None, None)
    except ConflictError as refused:
        return refused
    return None


def _divided(left: float, live: Sequence[tuple[float, float]]) -> list[float]:
    """The share of each *live* line, its (part, spent), of a ceiling with *left* unspent: what they may reach in all,
    divided by their parts, none under what it spent, which the others then make room for. Lines of no bounded part
    weigh alike. A function of the parts, so a ceiling lowered and raised back ends where it began."""
    if left == math.inf:
        return [left] * len(live)
    bounded = 0 < sum(part for part, _ in live) < math.inf
    lines = [(Fraction(part if bounded else 1), Fraction(spent)) for part, spent in live]
    sharing, past = None, lines
    while past != sharing:
        sharing = past
        each = (Fraction(left) + sum(spent for _, spent in sharing)) / (sum(part for part, _ in sharing) or 1)
        past = [(part, spent) for part, spent in sharing if each * part > spent]
    return [float(max(each * part, spent)) for part, spent in lines]


def forked(claim: Hold, spent: Amount) -> tuple[Budget, Hold]:
    """A run's *claim* as it cuts its fork, its cycle having *spent*: the fork's share, and the claim left at the rest."""
    return claim.bound.as_amount.less(spent).budget, claim.restated(spent.budget, claim.part)


def reshare(
    money: Money, campaign: CampaignShare, moved: Budget, *, asked: Budget, pending: tuple[Hold, Landed] | None = None
) -> list[Hold]:
    """THE move of a campaign's ceiling as *money* stands, as the lines its door files in one write
    under the gate it holds: the ceiling restated as armed (``None`` lifts), carrying what was
    *asked* of the axes it moves, then the moved ceiling divided among the live runs' claims by their
    parts (`Hold.part`), a run's whole line counted. An admission's *pending* claim is filed here among them, and
    every part restated at what its line holds as it is admitted. A reshare never refuses, a share running short."""
    moved = moved.only(MONEY_AXES)
    filed = money.of_subject("campaign", campaign.directory)
    prior, was_asked = (Budget(), Budget()) if filed is None else (filed.bound, filed.asked)
    ceiling, now_asked = prior.over(moved), was_asked.over(asked.only(moved.named))
    live = {on.job.job_id: (_claimed(money, on), on) for on in campaign.landed if _live(money, on)}
    if pending is not None:
        live[pending[1].job.job_id] = pending
    runs: list[tuple[Hold, Budget, Amount, Amount]] = []
    for claim, on in live.values():
        spent, part = (past := _earlier(money, on)).plus(campaign.metered(money, on)), claim.part
        if part is None or pending:
            part = Amount(*map(max, claim.bound.as_amount.plus(past), spent, strict=True)).budget
        runs.append((claim, part, past, spent))
    left = moved.as_amount.less(campaign.spent(money).admitted)
    dollars, tokens = (
        _divided(room, [(part.as_amount[axis], spent[axis]) for _, part, _, spent in runs])
        for axis, room in enumerate(left)
    )
    unmoved = (ceiling, now_asked) == (prior, was_asked)
    lines = [] if unmoved else [money.refiling(Hold.ceiling(campaign.directory, ceiling, now_asked))]
    for (claim, part, past, _), usd, counted in zip(runs, dollars, tokens, strict=True):
        reached = Amount(usd, counted if counted == math.inf else int(counted)).less(past).budget
        share = claim.bound if unmoved else claim.bound.over(reached.only(moved.named))
        if (share, part) != (claim.bound, claim.part):
            lines.append(claim.restated(share, part))
    return lines


class Launching(NamedTuple):
    """What a launch's admission reads beside the book, none of it money: its coupon's terms, the free tier's USD cap
    per launch (`free_tier.py::tier_ceiling`, the box's config), and the jobs in flight on the account (the box's fold,
    which answers job contention)."""

    terms: CouponTerms
    tier: float | None
    running: tuple[Job, ...]


class Spawned(NamedTuple):
    """A spawned run's spawner, as its admission reads it (`draws_on`)."""

    parent: str
    kind: TokenUsageKind
    ledger: str


class CallAsk(NamedTuple):
    """One LLM call under no ceiling: its send, and the most it may cost."""

    send: ProviderSend
    most: Budget


class LaunchAsk(NamedTuple):
    """What a run's, an arm's, a pass's or a paid call's money admission asks, stated in the process that runs it (a
    launch's act, `commands/launching.py::job_act`); *at* is the cycle it claims, none where its open mints one."""

    at: CampaignCycle | None
    campaign: Campaign | None
    declared: Budget
    sends: tuple[Send, ...]
    armed: Budget = Budget()
    requested: Budget = Budget()
    step_rounds: int | None = None
    # An inner run's spawner, whose hold it draws on.
    spawner: Spawner | None = None
    # Paid on its hold beside its run, before any cycle stands: the framing a launch owes, or a paid call's whole ask.
    call: CallAsk | None = None


def declare_run_budget(declared: Budget, *, armed: Budget, requested: Budget) -> tuple[Budget, Budget]:
    """*declared* is the cycle's, its seed laid (`CycleConfig`), so composed BEFORE admission;
    second, the axes an operator named (*armed*: its campaign's and its cycle's, then
    *requested*)."""
    asked = armed.over(requested)
    return declared.over(asked), asked


def admit(
    money: Money,
    ask: LaunchAsk,
    *,
    job: Job,
    campaign: CampaignShare | None,
    on: Landed | None,
    drawn: Launching | Spawned,
) -> tuple[list[Hold], HeldBudget]:
    """THE admission of every run, pass and paid call, as *money* stands: its hold on the account, its claim
    of *on*'s cycle (``None`` until its cut or mint names one) at its share of *campaign*'s ceiling
    and the reshare that claim stands in, in one write: with no cycle yet, the ceiling it names moves with its claim, at
    its LAND (`admission.py::land_admitted`), so one division counts both. A launch draws on its wallet; a spawn is
    admitted at its declared budget, refused where its spawner's hold ended: each send asks every enclosing book."""
    declared, asked = declare_run_budget(ask.declared, armed=ask.armed, requested=ask.requested)
    if isinstance(drawn, Launching):
        wallet = wallet_on(
            money,
            drawn.terms,
            drawn.running,
            excluding=job.job_id,
            campaign=None if campaign is None else campaign.directory,
        )
        drew = NOTHING if on is None else money.filings_under(on.ledger).spent.host.drawn
        admitted, reserve = launch_admitted(wallet, declared, ask, tier=drawn.tier, refusing=job, drew=drew)
        spawned = None
    else:
        if not money.holding(drawn.parent):
            raise ConflictError(
                code="spawner_ended",
                message=f"The run spawning job {job.job_id} has ended: its hold draws nothing more.",
            )
        admitted = declared
        reserve, spawned = Budget(), drawn
    share = _ceiling(declared, admitted)
    if campaign is not None:
        share = _share(share, money, campaign, job, on)
    # One write on the book: its hold, its claim, and the reshare its claim stands in.
    lines = [job_hold(job.job_id, reserve, spawned)]
    if campaign is not None and on is not None:
        claim = money.refiling(Hold.claim(job.job_id, on.ledger, share))
        lines += reshare(money, campaign, asked, asked=asked, pending=(claim, on))
    return lines, HeldBudget(
        admitted=admitted, standing=asked, job_id=job.job_id, share=share, step_rounds=ask.step_rounds
    )


def job_hold(job_id: str, bound: Budget, spawned: Spawned | None) -> Hold:
    """THE job's hold on its account: the coupon's reserve for it. A *spawned* run's draws on its
    spawner's, naming the kind and ledger its spawner files its sends at (`MoneyFold._file`)."""
    if spawned is None:
        return Hold.account(job_id, bound, parent=None)
    parent, kind, ledger = spawned.parent, spawned.kind, spawned.ledger
    return Hold.account(job_id, bound, parent=parent, resource=kind, ledger=ledger, spawned=True)
