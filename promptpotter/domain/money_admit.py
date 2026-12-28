"""THE admission of money: pure over one `Money` fold and named inputs."""

import math
from enum import StrEnum
from functools import reduce
from typing import NamedTuple

from promptpotter.domain.campaign import Campaign, CampaignCycle
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.job import Job
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.money_fold import Money
from promptpotter.domain.money_text import CEILING_METER_LABELS, budget_text, count_text, usd_text
from promptpotter.domain.records.money import Hold
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.said import Tone
from promptpotter.domain.spend import (
    METER_KINDS,
    MONEY_AXES,
    NOTHING,
    Amount,
    Bills,
    Budget,
    CeilingMeter,
    HeldBudget,
    KeySource,
    SpendCount,
    TokenUsageKind,
    draws_coupon,
    usd_room,
)
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    ConflictError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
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
    spent: Bills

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
        return self.spent.at_bound.budget

    @property
    def left(self) -> Amount:
        return self.face.as_amount.less(self.spent.at_bound)

    @property
    def exhausted(self) -> bool:
        return bool(self.left.run_out)

    @property
    def drew_unpriced_tokens(self) -> bool:
        """The grace's mark (the operator's rule): tokens no rate prices were drawn, never a count of parts at no price."""
        return self.spent.unread_tokens > 0


class ProviderSend(NamedTuple):
    """A send this process makes on *provider*, paid per `paying_key`; ``None`` where no key pays, refused naming
    the key its campaign *named*, or *key*, the box's setting that would hold one (`host_key_attr`)."""

    provider: str
    payer: KeySource | None
    key: str
    named: str | None

    def unpaid(self) -> NoApiKeyError:
        return NoApiKeyError(provider=self.provider, key=self.key, named=self.named)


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
    # What the launch's campaign ceiling counts already, which `headroom` makes room for.
    history: Amount = NOTHING
    # What the account's other live runs took of the coupon: `headroom` is net of it.
    held: Amount = NOTHING

    @property
    def coupon_room(self) -> Budget:
        """What the coupon itself has for the launch: `headroom` less the history it makes room for."""
        return self.headroom.as_amount.less(self.history).budget

    @property
    def launch_room_gone(self) -> bool:
        return bool(self.coupon_room.as_amount.run_out)

    @property
    def state(self) -> AllowanceState:
        if self.coupon.unmetered:
            return AllowanceState.UNMETERED
        if self.coupon.exhausted:
            return AllowanceState.USED_UP
        if self.launch_room_gone:
            return AllowanceState.HELD
        return AllowanceState.OPEN

    def past(self, declared: Budget, ask: LaunchAsk, *, tier: float | None) -> AccountWallet:
        """As the launch asked beside *ask*, which declares *declared*, reads it, its take held: an axis unnamed holds
        nothing."""
        whole = whole_run(capped(declared, ask.sends, tier), ask.meter)
        taken = _taken(self, whole, ask).as_amount.floored(NOTHING)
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
                f"{spent.unread_tokens:,} tokens no rate prices, so at most {usd_text(self.grace_usd)} more is lent"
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


class OnCampaign(NamedTuple):
    """The campaign a run is admitted on, as the book names it: its directory (its ceiling's subject), the meter its
    ceiling binds and the ledger of the cycle the run claims, ``None`` where its press makes one yet."""

    directory: str
    meter: CeilingMeter
    ledger: str | None

    def counted(self, money: Money, *, but: str | None = None) -> Amount:
        """What its ceiling counts: every bill and replay ever filed under it, a deleted cycle's included, and what each
        run in flight on it but *but*'s still holds."""
        filed = money.filed_under(self.directory).metered(self.meter).at_bound
        return reduce(Amount.plus, money.promised(self.directory, self.meter, but=but).values(), filed)


def wallet_on(money: Money, terms: CouponTerms, *, excluding: str | None, on: OnCampaign | None) -> AccountWallet:
    """What the coupon has left past every bill, less what each run in flight may still draw, as the book *money*
    stands: one fold of its lines. What the ceiling of the campaign the launch is *on* counts is made room for."""
    coupon, grace_usd = Coupon.of(money, terms), terms.grace_usd
    if coupon.unmetered:
        return AccountWallet(coupon, coupon.face, grace_usd=grace_usd)
    history = NOTHING if on is None else on.counted(money, but=excluding)
    held = money.held_back(() if excluding is None else (excluding,))
    left = coupon.left
    # The account's one grace, which its jobs in flight share: a ceiling, so an already-exhausted account gets nothing.
    if coupon.face.usd is not None and coupon.drew_unpriced_tokens:
        left = left._replace(usd=min(left.usd, grace_usd))
    return AccountWallet(coupon, left.less(held).bound_over(history), grace_usd, history=history, held=held)


def capped(declared: Budget, sends: tuple[Send, ...], tier: float | None) -> Budget:
    """*declared*, capped at the USD one launch of this account may hold: the free tier's *tier* on
    a run any of whose *sends* draws the coupon, so neither a `start-run` budget nor a `set-limits`
    lifts it. An axis the run leaves undeclared stays unnamed, so what it takes reads no ceiling there; declaring
    nothing reads the cap alone."""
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
    provider no key pays, then cells no rate bounds under a dollar ceiling, then the coupon, which refuses a run drawing
    none of it nothing; each refusal names the first send it binds."""
    for send in sends:
        if isinstance(send, ProviderSend) and send.payer is None:
            return send.unpaid()
    room, admitted = wallet.headroom, capped(declared, sends, tier)
    if (unpriced := _unenforceable(sends, usd=declared.usd, room=room, tier=tier)) is not None:
        return unpriced
    drawing = next((send for send in sends if draws_coupon(send.payer)), None)
    if drawing is None:
        return None
    what = "this launch" if refusing is None else refusing.what
    if wallet.launch_room_gone:
        return wallet.refused(drawing, what=what)
    # What the run itself declares: a delegate's cap past the coupon takes the room there is.
    asked = None if declared.usd is None else admitted.usd
    if room.usd is not None and asked is not None and asked > room.usd:
        return wallet.refused(drawing, what=what, declares=Budget(usd=asked))
    if room.tokens is not None and admitted.tokens is not None and admitted.tokens > room.tokens:
        return wallet.refused(drawing, what=what, declares=Budget(tokens=admitted.tokens))
    return None


def whole_run(budget: Budget, meter: CeilingMeter) -> Budget:
    """The most a run on *budget* bills in all: its budget, twice where its *meter* leaves the bench's passes out."""
    return budget.only(MONEY_AXES).times(1 if "bench" in METER_KINDS[meter] else 2)


def _taken(wallet: AccountWallet, whole: Budget, ask: LaunchAsk) -> Budget:
    """What *ask*'s run takes of the coupon, whole and per money axis: *whole*, the most it may still bill, and the most
    its call may cost where both cap the axis, at most the coupon's room; else that room. Nothing where neither draws
    it."""
    call, room = ask.call, wallet.coupon_room
    if call is not None and not draws_coupon(call.send.payer):
        call = None
    if not (runs := sends_draw_coupon(ask.sends)) and call is None:
        face = wallet.coupon.face
        return Budget(usd=UNBOUNDED if face.usd is None else 0.0, tokens=UNBOUNDED if face.tokens is None else 0)
    budget = whole if runs else NOTHING.budget
    beside = NOTHING.budget if call is None else call.most
    held: dict[str, float | int | Unbounded] = {}
    for axis in _bounding(budget, room):
        left, most, called = (getattr(each, axis) for each in (room, budget, beside))
        if left is None:
            held[axis] = UNBOUNDED
        else:
            held[axis] = left if most is None or called is None else min(left, most + called)
    return Budget.model_validate(held)


def _bounding(budget: Budget, room: Budget) -> list[str]:
    """The axes a take bounds: no tokens where dollars cap both the run and the coupon, since every send under them is
    priced (`SpendBook.refuse_unpriced`)."""
    return ["usd"] if budget.usd is not None and room.usd is not None else sorted(MONEY_AXES)


def clamped(requested: Budget, wallet: AccountWallet, sends: tuple[Send, ...], *, tier: float | None) -> Budget:
    """Clamps only a NAMED, bounded money axis: a lift stays a lift, which what the run took of the coupon binds."""
    bound, room = capped(Budget(), sends, tier).usd, wallet.headroom
    # A dollar ceiling its cells cannot be held to is refused as a launch under it is.
    if requested.usd is not None and (unpriced := _unenforceable(sends, usd=requested.usd, room=room, tier=tier)):
        raise unpriced
    # A campaign ceiling is the operator's: past the coupon only where none of its sends draws it.
    clamp = room.over(Budget(usd=_lowest(room.usd, bound))) if sends_draw_coupon(sends) else Budget(usd=bound)
    return requested.over(
        Budget.model_validate(
            {
                axis: UNBOUNDED if (v := getattr(requested, axis)) is None else _lowest(v, getattr(clamp, axis))
                for axis in requested.named & MONEY_AXES
            }
        )
    )


def _lowest(*values: float | None) -> float | None:
    present = [v for v in values if v is not None]
    return min(present) if present else None


def _held(message: str, kind: CommandKind, *axes: str) -> ConflictError:
    acts = tuple(NextAct(kind=kind, field=f"budget.{axis}", value="a higher cap") for axis in axes)
    return ConflictError(code="campaign_ceiling_held", message=message, next_acts=acts)


def ceiling_refusal(
    money: Money, on: OnCampaign, ceiling: Budget, *, purse: Budget, job: str | None
) -> ConflictError | None:
    """What *on*'s *ceiling* refuses *job*: a run bringing a *purse* that leaves an axis of it unbounded, or one drawing
    on a ceiling with nothing left."""
    if purse.named:
        if lacks := [axis for axis in sorted(MONEY_AXES) if None is getattr(purse, axis) != getattr(ceiling, axis)]:
            return _held(
                f"This campaign's ceiling ({budget_text(ceiling)}) is held by a run in flight, so a run beside it brings "
                f"its own budget on each axis it bounds: name {' and '.join(lacks)}, or wait until that run ends.",
                CommandKind.START_RUN,
                *lacks,
            )
        return None
    if not (gone := ceiling.as_amount.less(on.counted(money, but=job)).run_out):
        return None
    meter, filed = CEILING_METER_LABELS[on.meter], money.filed_under(on.directory).metered(on.meter)
    said = count_text(SpendCount.of(filed), meter, on=ceiling) or f"{budget_text(NOTHING, on=ceiling)} {meter}"
    beside = reduce(Amount.plus, money.promised(on.directory, on.meter, but=job).values(), NOTHING)
    held = "" if beside == NOTHING else f" and {budget_text(beside, on=ceiling)} held by its other runs in flight"
    return _held(
        f"This campaign's ceiling ({budget_text(ceiling)}) is used up: {said}{held}. Raise the campaign's ceiling.",
        CommandKind.SET_LIMITS,
        *gone,
    )


def moved_cap(money: Money, on: OnCampaign, moved: Budget, *, asked: Budget, pressed: str | None) -> list[Hold]:
    """THE move of a campaign's ceiling as *money* stands, as the lines its door files in one write under the gate it
    holds: the ceiling at what *moved* names (``None`` lifts), carrying what was *asked* of those axes, and the purse of
    the run it was *pressed* on moved by as much. Refused where it lowers a cap below what the runs in flight hold."""
    moved = moved.only(MONEY_AXES)
    filed, runs = money.of_subject("campaign", on.directory), money.runs(on.directory)
    prior, was_asked = (Budget(), Budget()) if filed is None else (filed.bound, filed.asked)
    ceiling, now_asked = prior.over(moved), was_asked.over(asked.only(moved.named))
    if (ceiling, now_asked) == (prior, was_asked):
        return []
    lines = [money.refiling(Hold.ceiling(on.directory, ceiling, now_asked))]
    by = {a: getattr(ceiling.as_amount, a) - was for a, was in prior.as_amount._asdict().items() if a in moved.named}
    if (claim := runs.get(pressed or "")) is not None and claim.bound.named:
        own = {a: v + by[a] for a in by if (v := getattr(claim.bound, a)) is not None and abs(by[a]) < math.inf}
        lines.append(claim.restated(claim.bound.over(Budget(**{a: max(0, v) for a, v in own.items()}))))
    after = money._replace(open=money.open | {line.hold_id: line for line in lines})
    left = ceiling.as_amount.less(on.counted(after))
    loose = {a for a in by for run in runs.values() if run.bound.named and getattr(run.bound, a) is None}
    if runs and (short := [a for a, n in by.items() if n < 0 and (a in loose or usd_room(getattr(left, a)) < 0)]):
        # Each run by its cycle, as its claim's ledger names it under the campaign's directory.
        held = " and ".join(
            sorted((run.ledger or "").removeprefix(on.directory).split("/")[2] for run in runs.values())
        )
        raise _held(
            f"The cap was not lowered to {budget_text(ceiling)}: {budget_text(on.counted(after), on=ceiling)} is spent or "
            f"held by {held}, still in flight. Pause it first, or name a higher cap.",
            CommandKind.SET_LIMITS,
            *short,
        )
    return lines


def retaken(money: Money, on: OnCampaign, ceiling: Budget, wallet: AccountWallet) -> list[Hold]:
    """What each run in flight on *on* takes of the coupon once *ceiling* or its purse moved, beside what it drew: all it
    may still bill, at most the room *wallet* reads without them: each its calls out, then the runs with a purse first."""
    runs, billed, lines = money.runs(on.directory), on._replace(meter="bill"), []
    outs = {job: money.below(job, host=True) for job in runs}
    room = wallet.coupon_room.as_amount.less(reduce(Amount.plus, outs.values(), NOTHING))
    for job, claim in sorted(runs.items(), key=lambda run: not run[1].bound.named):
        most = whole_run(claim.bound if claim.bound.named else ceiling, on.meter)
        spent = money.drawn_under(job, host=False).at_bound if claim.bound.named else billed.counted(money, but=job)
        left = most.as_amount.less(spent).less(outs[job])
        take = Amount(*(r if r == math.inf else max(0, min(r, n)) for r, n in zip(room, left, strict=True)))
        room = Amount(*(r if r == math.inf else r - t for r, t in zip(room, take, strict=True)))
        bound = take.plus(outs[job]).bound_over(money.drawn_under(job, host=True).at_bound)
        lines.append(money.open[job].restated(bound.only(_bounding(most, wallet.coupon_room))))
    return lines


class Launching(NamedTuple):
    """What a launch's admission reads beside the book, none of it money: its coupon's terms and the free tier's USD cap
    per launch (`free_tier.py::tier_ceiling`, the box's config)."""

    terms: CouponTerms
    tier: float | None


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
    """What a run's, an arm's, a pass's or a paid call's money admission asks; *at* is the cycle it claims, none until
    its press makes one."""

    at: CampaignCycle | None
    campaign: Campaign | None
    declared: Budget
    sends: tuple[Send, ...]
    armed: Budget = Budget()
    # What its press names, its campaign's ceiling as it starts alone, else the purse it joins the runs in flight with.
    requested: Budget = Budget()
    # The closed-round count its run pauses at.
    pause_at_round: int | None = None
    # An inner run's spawner, whose hold it draws on.
    spawner: Spawner | None = None
    # A paid call's whole ask, or beside a planned run's the framing its press pays first.
    call: CallAsk | None = None
    # The meter its campaign's ceiling will bind, where its press makes the campaign.
    meter: CeilingMeter = "bill"
    # A fork that takes its parent's place as it starts: it waits for no run of its campaign.
    supersedes: bool = False

    @property
    def ceiling(self) -> Budget:
        """Its campaign's as composed: the cycle's own declaration, its seed laid (`CycleConfig`), under what an operator
        named."""
        return self.declared.over(self.armed)


def admit(
    money: Money, ask: LaunchAsk, *, job: Job, on: OnCampaign | None, drawn: Launching | Spawned
) -> tuple[list[Hold], HeldBudget]:
    """THE admission of every run, pass and paid call, as *money* stands, refused WHOLE and never clamped: its hold on
    the account, and its claim of its cycle on the campaign it is *on* (``None`` for a call or a pass on none), at the
    purse its press brings, which raises that campaign's ceiling by as much, else at none, in one write. A launch draws
    on its wallet; a spawn is refused where its spawner's hold ended: each send asks every enclosing book."""
    purse = ask.requested.only(MONEY_AXES)
    declared = ask.ceiling.over(purse)
    if isinstance(drawn, Launching):
        counts = None if purse.named else on
        wallet = wallet_on(money, drawn.terms, excluding=job.job_id, on=counts)
        # Its call alone refuses nothing here but at its send (`wallet.py::sending_key`): an answer held costs nothing.
        if (refusal := launch_refusal(wallet, declared, ask.sends, tier=drawn.tier, refusing=job)) is not None:
            raise refusal
        admitted = capped(declared, ask.sends, drawn.tier)
        whole = whole_run(admitted, ask.meter if on is None else on.meter)
        if counts is not None:
            whole = whole.as_amount.less(counts._replace(meter="bill").counted(money, but=job.job_id)).budget
        hold = job_hold(job.job_id, _taken(wallet, whole, ask), None)
    elif money.holding(drawn.parent):
        admitted, hold = declared, job_hold(job.job_id, Budget(), drawn)
    else:
        raise ConflictError(
            code="spawner_ended", message=f"The run spawning job {job.job_id} has ended: its hold draws nothing more."
        )
    # The campaign's ceiling as composed: a delegate's clamp binds the account's hold alone.
    ceiling = ask.ceiling if purse.named else declared.over(admitted.only(MONEY_AXES - declared.named)).only(MONEY_AXES)
    lines = [hold]
    if on is not None:
        if (refused := ceiling_refusal(money, on, ceiling, purse=purse, job=job.job_id)) is not None:
            raise refused
        if purse.named:
            bounded = [axis for axis in MONEY_AXES if getattr(ceiling, axis) is not None]
            more = ceiling.as_amount.plus(purse.as_amount).budget.only(bounded)
            lines += moved_cap(money, on, more, asked=more, pressed=None)
        if on.ledger is not None:
            lines.append(money.refiling(Hold.claim(job.job_id, on.ledger, purse)))
    return lines, HeldBudget(admitted=admitted, job_id=job.job_id, ceiling=ceiling)


def job_hold(job_id: str, bound: Budget, spawned: Spawned | None) -> Hold:
    """THE job's hold on its account: the coupon's reserve for it. A *spawned* run's draws on its
    spawner's, naming the kind and ledger its spawner files its sends at (`MoneyFold._file`)."""
    if spawned is None:
        return Hold.account(job_id, bound, parent=None)
    parent, kind, ledger = spawned.parent, spawned.kind, spawned.ledger
    return Hold.account(job_id, bound, parent=parent, resource=kind, ledger=ledger, spawned=True)
