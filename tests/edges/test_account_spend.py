"""An account's spend (`store/account_spend.py`, `infrastructure/ledger`): a burst of sends under its
ceiling, and an outer's ceiling over its inner runs."""

import asyncio
import contextlib
import random
from pathlib import Path
from typing import Any

import pytest
from offline_world import Router
from rules.spend_values import _CELLS, _OPENED

from edges.factories import jumping_clock, spend_book
from edges.spend_world import _billing_on, _owned_chat, _priced_wire, _token_bills
from promptpotter.domain.job import CampaignLaunch, Job
from promptpotter.domain.money_admit import CouponTerms, LaunchAsk, Launching, OnCampaign, admit, moved_limits
from promptpotter.domain.money_text import CEILING_METER_LABELS
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.records.money import CallPrice, PriceRead
from promptpotter.domain.spend import HOST, NOTHING, Budget, KeySource
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import CallLabel, HeldOut, SendAsk, SendBound, SpendBook
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import PotterError, SendRefusedError

_BURST_CEILING_USD = 0.03
_PAYERS: tuple[KeySource, ...] = (HOST, "openrouter", "openrouter/team")


def _burst(tmp_path: Path, offline: Router) -> tuple[CycleEventLog, SpendBook, list[Any]]:
    """Twenty-four sends over a flaky wire under a $0.03 ceiling."""
    wire = _priced_wire(offline)
    wire.flaky = True
    rng = wire.rng
    burst_ledger = CycleEventLog(tmp_path / "burst.jsonl")
    book = spend_book(_BURST_CEILING_USD)

    async def burst() -> list[Any]:
        async def one(i: int) -> Any:
            return await _owned_chat(f"n{i}", "x" * rng.randint(10, 400), max_tokens=1500)

        return await asyncio.gather(*(one(i) for i in range(24)), return_exceptions=True)

    with _billing_on(burst_ledger, book):
        outcomes = jumping_clock(burst())
    wire.flaky = False
    return burst_ledger, book, outcomes


@pytest.mark.usefixtures("run_bound")
def test_no_burst_of_sends_records_spend_past_its_ceiling(tmp_path: Path, offline: Router) -> None:
    burst_ledger, book, outcomes = _burst(tmp_path, offline)
    ceiling_usd = _BURST_CEILING_USD
    records = _token_bills(burst_ledger)
    assert all(r.price.cost_usd is None for r in records), "a reply that reported no cost read as one"
    recorded = sum(r.price.rate_priced_usd or 0.0 for r in records)
    assert recorded <= ceiling_usd + 1e-12, f"recorded ${recorded:.6f} past a ${ceiling_usd} ceiling"
    assert recorded == pytest.approx(book.count().billed.usd), (
        "no reply reported a cost: each record is priced at our rate, and the ceiling binds on that"
    )
    assert any(isinstance(o, SendRefusedError) for o in outcomes), "the ceiling never bound"
    # A send the cancel cut mid-flight and a timeout each close at unknown, held at their bound.
    unread = [r for r in records if r.price.read == "unread"]
    assert unread and book.count().unreported.usd_amount > 0.0, "a send nobody read closed at nothing"
    counted = book.count().counted.usd
    assert counted is not None and counted <= ceiling_usd + 1e-12, "what may have been billed went past the ceiling"
    assert len(records) - len(unread) == sum(not isinstance(o, BaseException) for o in outcomes), (
        "a reply left no bill, or a failed send left one"
    )


class _Purses:
    """One account's book: two campaigns *on* it under a cap each, their runs waiting and in flight and their calls out,
    moved through the money doors alone, each act a line or a write a run may die after."""

    def __init__(self, account_dir: Path, rng: random.Random) -> None:
        self.rng, self.book, self.face = rng, ChargeBook(account_dir), Budget(usd=rng.uniform(2, 12))
        account_dir.mkdir(parents=True)
        self.book.grant(self.face, afresh=False)
        self.terms = Launching(CouponTerms(Budget(), host=False, grace_usd=self.face.usd_amount), None)
        meters = [rng.choice(list(CEILING_METER_LABELS)) for _ in "cd"]
        self.on = {c: OnCampaign(c, meter, None) for c, meter in zip("cd", meters, strict=True)}
        self.out: list[tuple[str, SendAsk]] = []
        for on in self.on.values():
            self.move(on, "", "", self.named(1, 8))

    def named(self, least: float, most: float) -> Budget:
        return Budget(usd=(usd := self.rng.uniform(least, most)), tokens=int(usd * self.rng.uniform(500, 2000)))

    def start(self, on: OnCampaign, run: str, at: str, usd: Budget) -> None:
        """A new run at the cycle *at*, now or in line; or *run*'s turn, where it waits for one."""
        waiting = run and run not in self.book.folded.open
        run, on = (run, on) if waiting else (at, on._replace(ledger=at))
        ask = LaunchAsk(None, None, Budget(), _CELLS, self.rng.choice((usd, Budget())))
        job = Job(run, "u", "u", "w", None, CampaignLaunch("d", "machine"), None, RunPhase.QUEUED, _OPENED, None, None)
        starts = waiting or self.rng.random() < 0.7
        self.book.take(lambda: admit(self.book.folded, ask, job=job, on=on, drawn=self.terms, starts=bool(starts)))

    def move(self, on: OnCampaign, run: str, _at: str, usd: Budget) -> None:
        self.book.take(lambda: (moved_limits(self.book.folded, on, usd, _CELLS, self.terms, pressed=run), None))

    def send(self, on: OnCampaign, run: str, _at: str, usd: Budget) -> None:
        book = SpendBook(
            charges=self.book,
            hold_id=run,
            metered_on=None,
            meters=on.meter,
            ceiling=on.given(self.book.folded),
            campaign=on.directory,
        )
        label, payer = CallLabel("n", self.rng.choice(("optimizer", "backend", "bench"))), self.rng.choice(_PAYERS)
        # Under what a purse brings, so several are out at once.
        bound = SendBound(1, int((usd.tokens or 0) / 4), usd.usd_amount / 4)
        ask, ledger = SendAsk(label, bound, payer), self.book.folded.runs(on.directory)[run].ledger
        self.out.append((book.hold(ask, ledger=ledger), ask))

    def settle(self, *_: object) -> None:
        """One call's answer, its run alive or ended: its bill, one nobody read, or none for one that never left."""
        call, ask = self.out.pop(self.rng.randrange(len(self.out)))
        most = ask.bound.budget
        if self.rng.random() < 0.2:
            self.book.release(call)
            return
        paid = self.rng.choice((None, 0.0, most.usd_amount, most.usd_amount * self.rng.random()))
        read: PriceRead = "unread" if paid is None else "reported"
        price = CallPrice(kind=ask.label.kind, model=None, provider=None, read=read, usd=paid)
        self.book.settle(call, ask.paid_by, [(price, 0 if paid is None else self.rng.randint(0, most.tokens or 0))])

    def fork(self, on: OnCampaign, run: str, at: str, _usd: Budget) -> None:
        self.book.file_claim(run, self.book.account_dir / at, self.book.folded.runs(on.directory)[run].bound)

    def die(self, _on: OnCampaign, run: str, *_: object) -> None:
        self.book.release(run)


def test_billed_plus_held_passes_no_ceiling_and_no_allowance_whatever_runs_beside(tmp_path: Path) -> None:
    # Money spent past what an operator named, in silence and for good: over random histories, read after every write.
    for seed in range(40):
        purses = _Purses(tmp_path / str(seed), rng := random.Random(seed))
        # What each bound lacks: nothing, or what a set-limits named below what was spent.
        lacks = dict.fromkeys(("the allowance", *purses.on), NOTHING)
        for step in range(40):
            on, money = purses.on[rng.choice("cd")], purses.book.folded
            runs = sorted(money.runs(on.directory))
            live = [run for run in runs if run in money.open]
            acts = [
                *(["start"] * 2),
                "move",
                *(["settle"] * 2 if purses.out else ()),
                *(["send"] * 5 + ["fork"] if live else ()),
                *(["die"] if runs else ()),
            ]
            act, at = rng.choice(acts), f"{on.directory}/cycles/r{step}/ledger.jsonl"
            with contextlib.suppress(PotterError, HeldOut):
                run = rng.choice((live if act in ("send", "fork") else runs) or [""])
                getattr(purses, act)(on, run, at, purses.named(0.02, 4))
            money, told = purses.book.folded, f"history {seed}, step {step}: {act}"
            drawn = money.coupon_spent.at_bound.plus(money.held_back(()))
            past = {"the allowance": drawn.less(purses.face.as_amount)}
            past |= {c: each.counted(money).less(each.ceiling(money).as_amount) for c, each in purses.on.items()}
            for bound, over in past.items():
                if act != "move" or bound != on.directory:
                    kept = all(now <= was + 1e-6 for now, was in zip(over, lacks[bound], strict=True))
                    assert kept, f"{told}: billed plus held passes {bound} by {over}, {lacks[bound]} before"
                lacks[bound] = over.floored(NOTHING)
            under = sum(money.filed_under(c).sent.at_bound.usd for c in purses.on)
            assert under == pytest.approx(money.spent.sent.at_bound.usd), (
                f"{told}: a bill lies under no campaign, or two"
            )
            for c, each in purses.on.items():
                if not money.runs(c):
                    brought = each.ceiling(money).as_amount.less(each.given(money).as_amount)
                    drew = money.filed_under(c).metered(each.meter).at_bound
                    assert brought.usd <= drew.usd + 1e-6, f"{told}: an ended run left its campaign what it never drew"
            if not any(money.runs(c) for c in purses.on):
                assert money.held_back(()) == NOTHING, f"{told}: money stays held once nothing runs"
