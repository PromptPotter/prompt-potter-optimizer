"""THE admission of money: pure over one `Money` fold and named inputs."""

import math
import uuid
from collections.abc import Collection
from enum import StrEnum
from functools import reduce
from operator import attrgetter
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
    CYCLE_AXES,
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
    usd_sum,
)
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    ConflictError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
    SendRefusedError,
)

NO_BUDGET = Budget()
UNBOUND = Amount()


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

    def capped(self, declared: Budget, sends: tuple[Send, ...], tier: float | None) -> Budget:
        """*declared*, capped at the USD one launch of this account may hold: the free tier's *tier* past what its campaign
        counted, on a run any of whose *sends* draws the coupon, so no budget of a `start-run` lifts it. An axis the run
        leaves undeclared stays unnamed, so what it takes reads no ceiling there; declaring nothing reads the cap alone."""
        if tier is None or not sends_draw_coupon(sends):
            return declared
        return declared.over(Budget(usd=_lowest(declared.usd, usd_sum(tier, self.history.usd))))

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

    def counted(self, money: Money, *, but: Collection[str] = ()) -> Amount:
        """What its ceiling counts: every bill and replay ever filed under it, a deleted cycle's included, and what each
        run in flight on it or waiting, but those *but* names, still holds."""
        filed = money.filed_under(self.directory).metered(self.meter).at_bound
        return filed.plus(money.promised(self.directory, self.meter, but=but))

    def given(self, money: Money, declared: Budget = NO_BUDGET) -> Budget:
        """What the campaign was given on each money axis: what its press or a set-limits filed, over what *declared*
        names."""
        filed = money.of_subject("campaign", self.directory)
        return declared.over(NO_BUDGET if filed is None else filed.bound).only(MONEY_AXES)

    def ceiling(self, money: Money, declared: Budget = NO_BUDGET) -> Budget:
        """THE campaign's ceiling, filed nowhere: what it was `given`, and what the runs that joined it brought
        (`Money.brought`)."""
        given = self.given(money, declared)
        return given.as_amount.plus(money.brought(self.directory, self.meter)).budget.only(given.named)

    def against(self, money: Money, job: str, own: Budget) -> Amount:
        """What *job*'s run has against its purse, its calls out aside: on each axis its *own* budget caps, what it drew;
        on any other, what its campaign's ceiling counts."""
        counted, drew = self.counted(money, but=(job,)), money.drew(job, self.meter)
        return counted._replace(**{axis: getattr(drew, axis) for axis in own.capping.named})


def wallet_on(
    money: Money, terms: CouponTerms, *, excluding: Collection[str] = (), history: Amount = NOTHING
) -> AccountWallet:
    """What the coupon has left past every bill, less what each run in flight but those *excluding* names may still
    draw, as the book *money* stands: one fold of its lines. The *history* its launch's purse counts already
    (`OnCampaign.against`) is made room for."""
    coupon, grace_usd = Coupon.of(money, terms), terms.grace_usd
    if coupon.unmetered:
        return AccountWallet(coupon, coupon.face, grace_usd=grace_usd, history=history)
    held = money.held_back(excluding)
    left = coupon.left
    # The account's one grace, which its jobs in flight share: a ceiling, so an already-exhausted account gets nothing.
    if coupon.face.usd is not None and coupon.drew_unpriced_tokens:
        left = left._replace(usd=min(left.usd, grace_usd))
    return AccountWallet(coupon, left.less(held).bound_over(history), grace_usd, history=history, held=held)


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
    room, admitted = wallet.headroom, wallet.capped(declared, sends, tier)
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


def _whole(
    budget: Budget,
    sends: tuple[Send, ...],
    meter: CeilingMeter,
    *,
    tier: float | None,
    billed: Amount = NOTHING,
    drew: Amount = NOTHING,
) -> Budget:
    """The most a run on *budget* may still bill past what is *billed* against it: on the free tier one launch's, past
    what it *drew*."""
    left = whole_run(budget, meter).as_amount.less(billed)
    if tier is None or not sends_draw_coupon(sends):
        return left.budget
    return left._replace(usd=min(left.usd, whole_run(Budget(usd=tier), meter).usd_amount - drew.usd)).budget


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


def _lowest(*values: float | None) -> float | None:
    present = [v for v in values if v is not None]
    return min(present) if present else None


def _held(message: str, kind: CommandKind, *axes: str) -> ConflictError:
    acts = tuple(NextAct(kind=kind, field=f"budget.{axis}", value="a higher cap") for axis in axes)
    return ConflictError(code="campaign_ceiling_held", message=message, next_acts=acts)


def _refuse_ceiling(money: Money, on: OnCampaign, ceiling: Budget, *, purse: Budget, job: str, least: Budget) -> None:
    """Refuses *job* on *on*'s *ceiling*: a run joining it with a *purse* that leaves an axis of it open, or one whose
    purse, or what the ceiling has left on an axis its purse leaves open, does not pay for the *least* one call of it may
    cost."""
    own = purse.capping
    joins = purse.named and job not in money.runs(on.directory)
    if joins and (lacks := sorted(ceiling.capping.named - own.named)):
        raise _held(
            f"This campaign's ceiling ({budget_text(ceiling)}) is held by another run, so a run beside it brings its "
            f"own budget on each axis it bounds: name {' and '.join(lacks)}, or wait until that run ends.",
            CommandKind.START_RUN,
            *lacks,
        )
    if short := _short(own.as_amount, least):
        raise _held(
            f"The {budget_text(own)} this run brings is less than the {budget_text(least, on=own)} one call of it "
            "may cost. Name a higher budget.",
            CommandKind.START_RUN,
            *short,
        )
    ceiling, beside = ceiling.only(MONEY_AXES - own.named), (job,)
    left = ceiling.as_amount.less(on.counted(money, but=beside))
    if not (gone := left.run_out or _short(left, least)):
        return
    meter, filed = CEILING_METER_LABELS[on.meter], money.filed_under(on.directory).metered(on.meter)
    said = count_text(SpendCount.of(filed), meter, on=ceiling) or f"{budget_text(NOTHING, on=ceiling)} {meter}"
    others = money.promised(on.directory, on.meter, but=beside)
    held = "" if others == NOTHING else f" and {budget_text(others, on=ceiling)} held by its other runs"
    has = f"{budget_text(left, on=ceiling)} left, less than the {budget_text(least, on=ceiling)} one call may cost"
    raise _held(
        f"This campaign's ceiling ({budget_text(ceiling)}) {'is used up' if left.run_out else f'has {has}'}: "
        f"{said}{held}. Raise the campaign's ceiling.",
        CommandKind.SET_LIMITS,
        *gone,
    )


def _short(left: Amount, least: Budget) -> tuple[str, ...]:
    """Each axis *left* does not pay for *least* on."""
    return tuple(axis for axis, has in left._asdict().items() if usd_room(has - (getattr(least, axis) or 0)) < 0)


def _on_own(money: Money, on: OnCampaign, requested: Budget, pressed: str | None) -> frozenset[str]:
    """The axes *requested*, *pressed* on a run, caps that run's own budget on: each it brought one on beside what its
    campaign was given."""
    claim = money.runs(on.directory).get(pressed or "")
    own = NO_BUDGET if claim is None else claim.bound
    return requested.capping.named & own.capping.named & on.given(money).capping.named


def moved_cap(
    money: Money, on: OnCampaign, requested: Budget, *, pressed: str | None, room: Amount = UNBOUND
) -> list[Hold]:
    """THE move of *on*'s ceiling to what *requested* names of it, as the lines its door files in one write under the
    gate it holds. On each axis it moves one amount alone: the budget the run it was *pressed* on brought, in flight or
    waiting, else what the campaign was given; past what that drew by the coupon's *room* at most. A lift lifts both.
    Refused where it falls under what is spent and held of it."""
    runs, given, brought = money.runs(on.directory), on.given(money), money.brought(on.directory, on.meter)
    claim, filed = runs.get(job := pressed or ""), money.of_subject("campaign", on.directory)
    own, asked = NO_BUDGET if claim is None else claim.bound, NO_BUDGET if filed is None else filed.asked
    mine, stood = _on_own(money, on, requested, pressed), (given, asked)
    for axis in sorted(requested.named & MONEY_AXES):
        at, asked, moved = attrgetter(axis), asked.only(asked.named - {axis}), requested.only((axis,))
        if (cap := at(requested)) is None:
            given, own = given.over(moved), own.over(moved.only(own.named))
            continue
        was, rest = own if axis in mine else given, at(brought)
        if axis in mine:
            rest += at(given) - at(own)
            holds = (spent := at(money.drew(job, on.meter))) + at(money.out(job, on.meter))
        else:
            open_ = [run for run, held in runs.items() if at(held.bound) is None]
            spent, holds = (at(on.counted(money, but=but)) - rest for but in (open_, ()))
        to, old = min(cap - rest, spent + at(room)), at(was.as_amount)
        if usd_room(to - old) == 0:
            # A cap named again is the one that stands: no float noise moves it.
            to = old
        elif to < old and usd_room(to - holds) < 0:
            # Each run by its cycle, as its claim's ledger names it under the campaign's directory.
            names = {(run.ledger or "").removeprefix(on.directory).split("/")[2] for run in runs.values()}
            least = budget_text(Budget(**{axis: rest + holds}))
            why, way = f"{least} is spent or held", "Name a higher cap"
            if axis in mine:
                why = f"this run moves its own budget alone, so no lower than {least} from here"
            elif names:
                why += f", {' and '.join(sorted(names))} in flight or waiting"
                way = "Pause it first, or name a higher cap"
            raise _held(f"The cap was not moved to {budget_text(moved)}: {why}. {way}.", CommandKind.SET_LIMITS, axis)
        if usd_room(cap - rest - to) > 0:
            asked = asked.over(moved)
        laid = was.over(Budget(**{axis: to}))
        given, own = (given, laid) if axis in mine else (laid, own)
    lines = [] if claim is None or own == claim.bound else [claim.restated(own)]
    if (given, asked) != stood:
        lines.append(money.refiling(Hold.ceiling(on.directory, given, asked)))
    return lines


def moved_limits(
    money: Money, on: OnCampaign, requested: Budget, sends: tuple[Send, ...], drawn: Launching, *, pressed: str | None
) -> list[Hold]:
    """A set-limits' every move of money (`moved_cap`): the run it was *pressed* on and each drawing on what moves take of
    the coupon what they may bill from then on, and no other run's take moves."""
    draws = sends_draw_coupon(sends)
    shared = (requested.named & MONEY_AXES) - _on_own(money, on, requested, pressed)
    runs = money.runs(on.directory).items()
    drawing = [job for job, run in runs if job == pressed or shared - run.bound.capping.named]
    wallet = wallet_on(money, drawn.terms, excluding=drawing)
    # A dollar ceiling its cells cannot be held to is refused as a launch under it is.
    if requested.usd is not None and (
        unpriced := _unenforceable(sends, usd=requested.usd, room=wallet.headroom, tier=drawn.tier)
    ):
        raise unpriced
    # A campaign's ceiling is the operator's: past the coupon where none of its sends draws it.
    room = wallet.coupon_room.as_amount if draws else UNBOUND
    if not (lines := moved_cap(money, on, requested, pressed=pressed, room=room)) or not draws:
        return lines
    after = money.filing(lines)
    return lines + _retaken(after, on, [job for job in drawing if job in money.open], sends, wallet, tier=drawn.tier)


def _retaken(
    money: Money, on: OnCampaign, jobs: list[str], sends: tuple[Send, ...], wallet: AccountWallet, *, tier: float | None
) -> list[Hold]:
    """What each of *jobs* takes of the coupon once its purse or its campaign's ceiling moved, beside what it drew: all
    it may still bill, at most the room *wallet* reads without them, each its calls out first."""
    runs, billed, lines = money.runs(on.directory), on._replace(meter="bill"), []
    ceiling, outs = on.ceiling(money), {job: money.below(job, host=True) for job in jobs}
    room = wallet.coupon_room.as_amount.less(reduce(Amount.plus, outs.values(), NOTHING))
    for job in jobs:
        own, drew = runs[job].bound.capping, money.drawn_under(job, host=False).at_bound
        spent = billed.against(money, job, own)
        most = _whole(ceiling.over(own), sends, on.meter, tier=tier, billed=spent, drew=drew)
        left = most.as_amount.less(outs[job])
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
    # The cycle's own declaration, its seed laid (`CycleConfig`), under what an operator named for the cycle.
    declared: Budget
    sends: tuple[Send, ...]
    # What its press names: its money the campaign's ceiling where it runs there alone, else its own purse (`joining`).
    requested: Budget = NO_BUDGET
    # The closed-round count its run pauses at.
    pause_at_round: int | None = None
    # An inner run's spawner, whose hold it draws on.
    spawner: Spawner | None = None
    # A paid call's whole ask, or beside a planned run's the framing its press pays first.
    call: CallAsk | None = None
    # The meter its campaign's ceiling will bind, where its press makes the campaign.
    meter: CeilingMeter = "bill"
    # The cycle a fork takes the place of as it starts, as the book names it (`Hold.ledger`): it waits for no run of it.
    supersedes: str | None = None
    # The most one call of it may cost, where its press reads it: less than that starts no run.
    least: Budget = NO_BUDGET

    @property
    def first(self) -> Budget:
        """The most its first send may cost: one call's of its run, or the framing's its press pays."""
        mosts = [self.least] if self.call is None else [self.least, self.call.most]
        usd = max((most.usd for most in mosts if most.usd is not None), default=None)
        return Budget(usd=usd, tokens=max((most.tokens for most in mosts if most.tokens is not None), default=None))


def joining(money: Money, on: OnCampaign | None, ask: LaunchAsk, *, job: str) -> Budget:
    """The purse *ask*'s run draws on beside the runs of its campaign, in flight or waiting: what its press names, which
    its claim keeps for good; none where it runs there alone, or named nothing."""
    runs = {} if on is None else money.runs(on.directory)
    if (own := runs.get(job)) is not None:
        return own.bound
    return ask.requested.only(MONEY_AXES) if runs else NO_BUDGET


def admit(
    money: Money,
    ask: LaunchAsk,
    *,
    job: Job | None,
    on: OnCampaign | None,
    drawn: Launching | Spawned,
    starts: bool = True,
) -> tuple[list[Hold], HeldBudget | None]:
    """THE admission of every run, pass and paid call, as *money* stands, refused WHOLE and never clamped, its lines
    filed in one write: what its press names, the campaign's ceiling or its own purse (`joining`), its hold on the
    account, and its claim of its cycle at that purse on the campaign it is *on* (``None`` for a call). An offer is what
    it answers for no *job*, filed nowhere.
    One that *starts* later is its claim alone. A launch draws on its wallet; a spawn is refused where its spawner's hold
    ended: each send asks every enclosing book."""
    job_id = uuid.uuid4().hex if job is None else job.job_id
    purse, lines, claims = joining(money, on, ask, job=job_id), list[Hold](), list[Hold]()
    if on is not None:
        if purse.named:
            # What it stands beside, stated on the book, which every read lays what the runs that joined brought over.
            given, held = on.given(money, ask.declared), money.of_subject("campaign", on.directory)
            asked = NO_BUDGET if held is None else held.asked
            lines = [money.refiling(Hold.ceiling(on.directory, given, asked))] if given != on.given(money) else []
        else:
            lines = moved_cap(money, on, ask.requested, pressed=None)
        if on.ledger is not None:
            claims = [money.refiling(Hold.claim(job_id, on.ledger, purse))]
        money = money.filing(lines)
    # With no campaign yet, what its press names is its ceiling's.
    ceiling, own = ask.declared.over(ask.requested).only(MONEY_AXES), purse.capping
    if on is not None:
        ceiling = on.ceiling(money, ask.declared)
    if not starts:
        assert on is not None, "a run that starts later claims its cycle"
        # What it names is asked now, and what its campaign has left once it starts.
        if ask.requested.only(MONEY_AXES).named:
            _refuse_ceiling(money, on, ceiling, purse=purse, job=job_id, least=ask.first)
        return lines + claims, None
    declared = ask.declared.over(ask.requested.only(CYCLE_AXES)).over(ceiling).over(own)
    if isinstance(drawn, Launching):
        # What stands against its purse already, in its ceiling's meter and in all it billed.
        counts = (None, None) if on is None else (on, on._replace(meter="bill"))
        history, billed = (NOTHING if each is None else each.against(money, job_id, own) for each in counts)
        wallet = wallet_on(money, drawn.terms, excluding=(job_id,), history=history)
        # Its call alone refuses nothing here but at its send (`wallet.py::sending_key`): an answer held costs nothing.
        if (refusal := launch_refusal(wallet, declared, ask.sends, tier=drawn.tier, refusing=job)) is not None:
            raise refusal
        admitted = wallet.capped(declared, ask.sends, drawn.tier)
        whole = _whole(admitted, ask.sends, ask.meter if on is None else on.meter, tier=drawn.tier, billed=billed)
        hold = job_hold(job_id, _taken(wallet, whole, ask), None)
    elif drawn.parent in money.open:
        admitted, hold = declared, job_hold(job_id, NO_BUDGET, drawn)
    else:
        raise ConflictError(
            code="spawner_ended", message=f"The run spawning job {job_id} has ended: its hold draws nothing more."
        )
    if not purse.named:
        # The campaign's as composed: a delegate's clamp binds the account's hold alone.
        ceiling = ceiling.over(admitted.only(MONEY_AXES - declared.named))
    if on is not None:
        _refuse_ceiling(money, on, ceiling, purse=purse, job=job_id, least=ask.first)
        ceiling = ceiling.as_amount.less(money.brought(on.directory, on.meter)).budget.only(ceiling.named)
    return [*lines, hold, *claims], HeldBudget(admitted=admitted, job_id=job_id, ceiling=ceiling)


def job_hold(job_id: str, bound: Budget, spawned: Spawned | None) -> Hold:
    """THE job's hold on its account: the coupon's reserve for it. A *spawned* run's draws on its
    spawner's, naming the kind and ledger its spawner files its sends at (`money_fold.py::_file`)."""
    if spawned is None:
        return Hold.account(job_id, bound, parent=None)
    parent, kind, ledger = spawned.parent, spawned.kind, spawned.ledger
    return Hold.account(job_id, bound, parent=parent, resource=kind, ledger=ledger, spawned=True)
