"""Rules of money admission (`domain/money_admit.py`) on the account's book (`domain/money_fold.py`): what a
launch is admitted on, and what the book still holds and draws as its lines stand."""

import random
from collections.abc import Callable
from dataclasses import replace
from functools import partial

import pytest
from factories import bill_of

from promptpotter.domain import money_admit
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import CampaignLaunch, Job
from promptpotter.domain.money_admit import CampaignShare, CouponTerms, Landed, LaunchAsk, Launching, Spawned, job_hold
from promptpotter.domain.money_fold import Money, MoneyFold, MoneyRecord
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.records.money import Granted, Hold, Release
from promptpotter.domain.spend import Budget, KeySource, TokenUsageKind
from promptpotter.shared.errors import HostAllowanceExhaustedError, PotterError, RateLimitedError
from rules.spend_values import _CELLS, _OPENED


def _fed(*lines: MoneyRecord) -> Money:
    fold = MoneyFold()
    for line in lines:
        fold.feed(line)
    return fold.value()


def _under(hold_id: str, parent: str | None, usd: float = 0.1, key_source: KeySource = "host") -> Hold:
    """A call's hold under *parent*."""
    return Hold.account(hold_id, Budget(usd=usd), parent=parent, key_source=key_source, resource="optimizer", node="o")


def _nested(hold_id: str, parent: str | None, kind: TokenUsageKind | None, node: str | None) -> Hold:
    """As v0.8.21 filed them: a nested run's job hold named no kind; a job's hold is the one with no node."""
    ledger = "l" if node == "l1_generate" else None
    return Hold.account(hold_id, Budget(usd=1.0), parent=parent, resource=kind, node=node, ledger=ledger)


def _job(job_id: str, created_at: str, admitted_at: str | None = None) -> Job:
    holder = CampaignLaunch(dataset_name="d", slot="machine")
    job = Job(job_id, "u", "u", "w", None, holder, None, RunPhase.QUEUED, created_at, None, None)
    return replace(job, admitted_at=admitted_at)


def test_a_launch_is_admitted_on_its_books_lines_and_its_ask_alone() -> None:
    # No store is read: the coupon's face and every hold are book lines, the box's terms and jobs the ask's.
    fold = MoneyFold()
    for line in (Granted(face=Budget(usd=1.0), since=_OPENED), job_hold("other", Budget(usd=0.6), None)):
        fold.feed(line)
    mine, earlier = _job("mine", "2026-01-02T00:00:00Z"), _job("earlier", "2026-01-01T00:00:00Z")
    # The box's face, $0.3, is not the granted $1.0 the book names: a launch declaring $0.3 fits only the grant's.
    terms = CouponTerms(Budget(usd=0.3), host=False, grace_usd=0.0)
    for declared, running, refused in (
        (0.5, (), HostAllowanceExhaustedError),
        (0.3, (), None),
        (0.3, (earlier,), RateLimitedError),
    ):
        ask = LaunchAsk(None, None, Budget(usd=declared), _CELLS)
        decide = partial(money_admit.admit, fold.value(), ask, job=mine, campaign=None, on=None)
        if refused is not None:
            with pytest.raises(refused):
                decide(drawn=Launching(terms, None, running))
            continue
        lines, held = decide(drawn=Launching(terms, None, running))
        assert [line.hold_id for line in lines] == ["mine"], "a launch with no cycle filed more than its hold"
        assert held.admitted.usd == pytest.approx(declared), "the launch was clamped, not admitted whole"
        assert (lines[0].bound.usd or 0.0) <= 0.4 + 1e-9, "the reserve took more than the grant less the other hold"

    # A spawn draws on its spawner's job, refused where the book let that job go; a resume's campaign
    # spend widens its ceiling's room, never the coupon's. Read: the refusal, else what its hold draws on and reserves.
    def launched(
        lines: tuple[MoneyRecord, ...], drawn: Launching | Spawned, campaign: CampaignShare | None
    ) -> str | tuple[str | None, float | None]:
        try:
            [hold, *_], _ = money_admit.admit(
                _fed(*lines), LaunchAsk(None, None, Budget(), _CELLS), job=mine, campaign=campaign, on=None, drawn=drawn
            )
        except PotterError as refusal:
            return refusal.code
        return hold.parent, hold.bound.usd

    spawner = (job_hold("job", Budget(usd=0.05), None), _under("cell", "job", 0.01), Release(hold_id="cell"))
    spawned = Spawned("job", "bench", "l")
    # The campaign's ledger billed $0.6 of the $1.0 coupon.
    paid = (
        Granted(face=Budget(usd=1.0), since=_OPENED),
        Hold.account("paid", Budget(usd=1.0), parent=None, ledger="c/cycles/a/ledger.jsonl"),
        bill_of("paid", 0.6),
    )
    resumed = CampaignShare("c", "bill", ())
    books: tuple[tuple[tuple[MoneyRecord, ...], Launching | Spawned, CampaignShare | None, object, str], ...] = (
        ((*spawner, Release(hold_id="job")), spawned, None, "spawner_ended", "a spawn drew on a job its book let go"),
        (spawner, spawned, None, ("job", None), "a spawn under a live job drew on another hold"),
        (paid, Launching(terms, None, ()), resumed, (None, pytest.approx(0.4)), "a resume reserved past the coupon"),
    )
    for book, drawn, campaign, made, why in books:
        assert launched(book, drawn, campaign) == made, why


def test_the_book_holds_and_draws_as_its_lines_stand() -> None:
    # An under-hold overspends silently; an over-hold refuses a launch the coupon would pay.
    ledger = "c/cycles/a/ledger.jsonl"
    dead = job_hold("dead", Budget(usd=1.0), None)
    claims = (
        job_hold("live", Budget(usd=1.0), None),
        dead,
        Hold.claim("live", ledger, Budget(usd=0.4)),
        Hold.claim("dead", ledger, Budget(usd=0.6)),
        Hold.ceiling("c", Budget(usd=1.0), Budget(usd=2.0)),
    )
    inner = job_hold("inner", Budget(usd=0.5), None).model_copy(update={"parent": "outer"})
    orphaned = (inner, Hold.claim("inner", ledger, Budget(usd=0.2)), Hold.claim("released", ledger, Budget(usd=0.3)))
    # A set-limits raced by a job's end restates its released hold above a call opened before the release.
    held = job_hold("job", Budget(usd=1.0), None)
    restated = (
        held,
        Release(hold_id="job"),
        _under("c1", "job"),
        held.restated(Budget(usd=2.0)),
        _under("c2", "job"),
        Release(hold_id="c1"),
        Release(hold_id="job"),
    )
    v0_8_21 = (
        _nested("outer", None, None, None),
        _nested("aside", "outer", "bench", None),
        _nested("cell", "outer", "backend", "backend_cell"),
        _nested("inner", "cell", None, None),
        _nested("call", "inner", "optimizer", "l1_generate"),
        bill_of("call", 0.1),
        Release(hold_id="aside"),
    )
    run, cap = job_hold("run", Budget(usd=1.0), None), job_hold("cap", Budget(usd=0.25), None)
    overshot = (run, _under("c1", "run", 0.10), bill_of("c1", 0.02), _under("c2", "run", 0.02), bill_of("c2", 0.05))
    at_cap = (cap, _under("c1", "cap", 0.25), bill_of("c1", 0.25))

    def open_beside_dead(money: Money) -> set[str]:
        return set(money.leased(lambda job_id: job_id == "dead").open)

    rows: tuple[tuple[tuple[MoneyRecord, ...], Callable[[Money], object], object, str], ...] = (
        (
            claims,
            lambda m: (
                {m.by_subject.get(("campaign", "c", None)), "live", m.by_subject.get(("cycle", ledger, "live"))}
                <= open_beside_dead(m)
            ),
            True,
            "a live claim or a ceiling read ended beside a dead job",
        ),
        (
            (*claims, Release(hold_id="live")),
            lambda m: m.holds[m.by_subject[("cycle", ledger, "live")]].bound.usd,
            0.4,
            "a stop lost what its released job claimed",
        ),
        (
            orphaned,
            lambda m: {"inner", m.by_subject.get(("cycle", ledger, "inner"))} <= set(m.leased(lambda _: False).open),
            True,
            "a spawned job's claim read unheld",
        ),
        (
            (_under("inner", "outer"), dead),
            lambda m: "inner" in open_beside_dead(m),
            True,
            "a hold under a parent the book let go read ended beside an ended job",
        ),
        ((*restated, dead), lambda m: "c2" in open_beside_dead(m), True, "a call under a restated job read ended"),
        (
            (*restated, bill_of("c2", 0.05)),
            lambda m: m.drawn["job"].total.at_most_usd,
            0.05,
            "a restated job drew none of the bill of the call it held above",
        ),
        (
            v0_8_21,
            lambda m: (m.spent.host.used_usd, m.drawn["outer"].host.used_usd),
            (0.1, 0.1),
            "a base book billed otherwise, or a bill skipped its job",
        ),
        (
            v0_8_21,
            lambda m: set(m.by_node) == {("inner", "l1_generate")},
            True,
            "a call of a base book's nested run filed its node under another job",
        ),
        (
            (_under("own", None, 1.0, key_source="user"), _under("host", "own", 0.3)),
            lambda m: m.held_back(()).usd,
            0.3,
            "a host-paid send under an own-key hold held none of the coupon, or the own key's bound did",
        ),
        (
            overshot,
            lambda m: (m.drawn["run"].total.sent_usd, m.left(run).usd),
            (0.07, 0.93),
            "a bill past its hold drew less than its whole bill on the run's hold",
        ),
        (at_cap, lambda m: m.left(cap).usd, 0.0, "a book billed to its bound read past it"),
        (
            (*at_cap, _under("c2", "cap", 0.125), bill_of("c2", 0.125)),
            lambda m: m.left(cap).usd,
            -0.125,
            "the remainder lost the overdraft a bill past its bound drew",
        ),
    )
    for lines, read, expected, why in rows:
        assert read(_fed(*lines)) == pytest.approx(expected), why


class _Ceiling:
    """A campaign's ceiling on one *axis*, moved through the money doors alone; *cuts*: its forks are cut, a launch's
    own included, which lands once its cycle is."""

    def __init__(self, axis: str, *, cuts: bool) -> None:
        self.axis, self.cuts, self.fold = axis, cuts, MoneyFold()
        self.landed: dict[str, Landed] = {}
        self.cap: int | None = None
        self.filed = 0

    def file(self, *lines: MoneyRecord) -> None:
        for line in lines:
            self.fold.feed(line)

    def on(self) -> tuple[Money, CampaignShare]:
        return self.fold.value(), CampaignShare("c", "bill", tuple(self.landed.values()))

    def ledger(self) -> str:
        self.filed += 1
        return f"c/cycles/{self.filed}/ledger.jsonl"

    def admit(self, name: str) -> None:
        (money, share), named = self.on(), Budget() if self.cap is None else Budget(**{self.axis: self.cap})
        on = Landed(_job(name, _OPENED, _OPENED), CycleHop(campaign_id="c", cycle_id=name), self.ledger())
        drawn = Launching(CouponTerms(Budget(), host=True, grace_usd=0.0), None, ())
        ask = LaunchAsk(None, None, Budget(), _CELLS, armed=named)
        at = None if self.cuts else on
        lines, held = money_admit.admit(money, ask, job=on.job, campaign=share, on=at, drawn=drawn)
        self.file(*lines)
        if self.cuts:
            claim, (money, share) = Hold.claim(name, on.ledger, held.share), self.on()
            self.file(*money_admit.reshare(money, share, held.standing, asked=held.standing, pending=(claim, on)))
        self.landed[name] = on

    def move(self, cap: int) -> None:
        (money, share), moved, self.cap = self.on(), Budget(**{self.axis: cap}), cap
        self.file(*money_admit.reshare(money, share, moved, asked=moved))

    def spend(self, name: str, part: float) -> None:
        room, self.filed = self.rooms()[name], self.filed + 1
        billed = part * (room if self.cap is not None else 1_000)
        ledger = self.landed[name].ledger
        call = Hold.account(f"call{self.filed}", Budget(), parent=name, resource="optimizer", ledger=ledger)
        usd, tokens = (billed, 0) if self.axis == "usd" else (0.0, int(billed))
        self.file(call, bill_of(call.hold_id, usd).model_copy(update={"tokens": tokens}))

    def fork(self, name: str) -> None:
        if self.cuts:
            (money, share), on = self.on(), self.landed[name]
            claim = money.of_subject("cycle", on.ledger, name)
            assert claim is not None
            left, kept = money_admit.forked(claim, share.metered(money, on))
            onto = self.landed[name] = on._replace(ledger=self.ledger())
            self.file(money.refiling(Hold.claim(name, onto.ledger, left)).restated(left, claim.part), kept)

    def close(self, name: str) -> None:
        self.file(Release(hold_id=name))
        del self.landed[name]

    def rooms(self) -> dict[str, float]:
        money, share = self.on()
        claims = {name: money.of_subject("cycle", on.ledger, name) for name, on in self.landed.items()}
        return {
            name: getattr(claim.bound.as_amount.less(share.metered(money, self.landed[name])), self.axis)
            for name, claim in claims.items()
            if claim is not None
        }

    def spent(self) -> float:
        money, share = self.on()
        return float(getattr(share.spent(money).admitted, self.axis))


def test_a_share_is_a_function_of_the_ceiling_and_the_parts() -> None:
    # Money passed or withheld in silence: over random histories of the doors, a run that forked itself beside its twin.
    for axis in ("usd", "tokens"):
        for seed in range(100):
            rng, whole, cut = random.Random(seed), _Ceiling(axis, cuts=False), _Ceiling(axis, cuts=True)
            for step in range(14):
                acts = ["admit"] if not whole.landed else ["admit", "spend", "spend", "fork", "fork", "move", "close"]
                act, scale, part = rng.choice(acts), rng.uniform(0.3, 3.0), rng.random()
                name = f"r{step}" if act == "admit" else rng.choice(sorted(whole.landed))
                was, before = whole.cap, whole.rooms()
                cap = int(scale * (10_000 if was is None else was))
                for run in (whole, cut):
                    if act == "admit":
                        # A launch names more than the campaign holds, which admits none.
                        run.cap = None if was is None else int(max(was, whole.spent() + sum(before.values()))) + 100
                        run.admit(name)
                    elif act == "spend":
                        run.spend(name, part)
                    elif act == "move":
                        run.move(cap)
                        there = run.rooms()
                        for back in (cap // 2, cap):
                            run.move(back)
                        assert run.rooms() == pytest.approx(there), f"{axis} {seed}: there and back ended elsewhere"
                    else:
                        getattr(run, act)(name)
                rooms, told = whole.rooms(), f"{axis}, history {seed}, step {step}: {act}"
                assert cut.rooms() == pytest.approx(rooms, abs=1e-6), f"{told}: a run's own fork moved a share"
                assert min(rooms.values(), default=0.0) >= -1e-6, f"{told}: a share lies below its spend"
                if whole.cap is not None and act != "close":
                    out = whole.spent() + sum(rooms.values())
                    assert out <= max(whole.cap, whole.spent()) + 1e-6, f"{told}: the shares pass the ceiling"
                if act == "move" and was is not None and cap >= was:
                    assert all(rooms[n] >= before[n] - 1e-6 for n in rooms), f"{told}: a raise lowered a share"
