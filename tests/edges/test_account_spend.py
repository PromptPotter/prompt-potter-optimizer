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
from promptpotter.domain.money_admit import (
    CouponTerms,
    LaunchAsk,
    Launching,
    OnCampaign,
    admit,
    clamped,
    moved_cap,
    retaken,
    wallet_on,
)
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
    """One account's book: two campaigns *on* it under a cap each, their runs in flight and their calls out, moved
    through the money doors alone, each act a line or a write a run may die after."""

    def __init__(self, account_dir: Path, rng: random.Random) -> None:
        self.rng, self.book, self.face = rng, ChargeBook(account_dir), Budget(usd=rng.uniform(2, 12))
        account_dir.mkdir(parents=True)
        self.book.grant(self.face, afresh=False)
        self.terms = CouponTerms(Budget(), host=False, grace_usd=self.face.usd_amount)
        meters = [rng.choice(list(CEILING_METER_LABELS)) for _ in "cd"]
        self.on = {c: OnCampaign(c, meter, None) for c, meter in zip("cd", meters, strict=True)}
        self.out: list[tuple[str, str, KeySource, float]] = []
        for on in self.on.values():
            self.move(on, "", "", Budget(usd=rng.uniform(1, 8)))

    def cap(self, on: OnCampaign) -> Budget:
        filed = self.book.folded.of_subject("campaign", on.directory)
        return Budget() if filed is None else filed.bound

    def start(self, on: OnCampaign, _run: str, at: str, usd: Budget) -> None:
        purse = usd if self.book.folded.runs(on.directory) and self.rng.random() < 0.8 else Budget()
        ask = LaunchAsk(None, None, Budget(), _CELLS, armed=self.cap(on), requested=purse)
        job = Job(at, "u", "u", "w", None, CampaignLaunch("d", "machine"), None, RunPhase.QUEUED, _OPENED, None, None)
        drawn, claims = Launching(self.terms, None), on._replace(ledger=at)
        self.book.file(*admit(self.book.folded, ask, job=job, on=claims, drawn=drawn)[0])

    def move(self, on: OnCampaign, run: str, _at: str, usd: Budget) -> None:
        money, runs = self.book.folded, self.book.folded.runs(on.directory)
        beside = money._replace(open={h: hold for h, hold in money.open.items() if h not in runs})
        wallet = wallet_on(beside, self.terms, excluding=None, on=on)
        change = clamped(usd, wallet, _CELLS, tier=None)
        lines = moved_cap(money, on, change, asked=usd, pressed=run)
        after = money._replace(open=money.open | {line.hold_id: line for line in lines})
        self.book.file(*lines, *(retaken(after, on, self.cap(on).over(change), wallet) if lines else ()))

    def send(self, on: OnCampaign, run: str, _at: str, usd: Budget) -> None:
        book = SpendBook(
            charges=self.book,
            hold_id=run,
            metered_on=None,
            meters=on.meter,
            ceiling=self.cap(on),
            campaign=on.directory,
        )
        label, payer = CallLabel("n", self.rng.choice(("optimizer", "backend", "bench"))), self.rng.choice(_PAYERS)
        most = usd.usd_amount / 4  # Under what a purse brings, so several are out at once.
        ask, ledger = SendAsk(label, SendBound(1, 1, most), payer), self.book.folded.runs(on.directory)[run].ledger
        self.out.append((run, book.hold(ask, ledger=ledger), payer, most))

    def settle(self, *_: object) -> None:
        run, call, payer, most = self.out.pop(self.rng.randrange(len(self.out)))
        if self.book.folded.holding(run):  # A dead run's calls out are billed by no one.
            paid = self.rng.choice((None, 0.0, most, most * self.rng.random()))
            read: PriceRead = "unread" if paid is None else "reported"
            price = CallPrice(kind="optimizer", model=None, provider=None, read=read, usd=paid)
            self.book.settle(call, payer, [(price, 9)])

    def fork(self, on: OnCampaign, run: str, at: str, _usd: Budget) -> None:
        self.book.file_claim(run, self.book.account_dir / at, self.book.folded.runs(on.directory)[run].bound)

    def die(self, _on: OnCampaign, run: str, *_: object) -> None:
        self.book.release(run)


def test_billed_plus_held_passes_no_ceiling_and_no_allowance_whatever_runs_beside(tmp_path: Path) -> None:
    # Money spent past what an operator named, in silence and for good: over random histories, read after every write.
    for seed in range(40):
        purses = _Purses(tmp_path / str(seed), rng := random.Random(seed))
        for step in range(40):
            on, money = purses.on[rng.choice("cd")], purses.book.folded
            live, usd = sorted(money.runs(on.directory)), Budget(usd=rng.uniform(0.02, 4))
            acts = [
                "start",
                "move",
                *(["settle"] * 2 if purses.out else ()),
                *(["send"] * 4 + ["fork", "die"] if live else ()),
            ]
            act, at = rng.choice(acts), f"{on.directory}/cycles/r{step}/ledger.jsonl"
            with contextlib.suppress(PotterError, HeldOut):
                getattr(purses, act)(on, rng.choice(live or [""]), at, usd)
            money, told = purses.book.folded, f"history {seed}, step {step}: {act}"
            spent, face = money.coupon_spent.at_bound.usd, purses.face.usd_amount
            bounds = [("the allowance", spent, spent + money.held_back(()).usd, face)]
            for each in purses.on.values():
                filed = money.filed_under(each.directory).metered(each.meter).at_bound.usd
                bounds.append(("a ceiling", filed, each.counted(money).usd, purses.cap(each).usd_amount))
            for what, billed, counted, bound in bounds:
                assert counted <= max(billed, bound) + 1e-6, f"{told}: billed plus held passes {what}"
            under = sum(money.filed_under(c).sent.at_bound.usd for c in purses.on)
            assert under == pytest.approx(money.spent.sent.at_bound.usd), (
                f"{told}: a bill lies under no campaign, or two"
            )
            if not any(money.runs(c) for c in purses.on):
                assert money.held_back(()) == NOTHING, f"{told}: money stays held once nothing runs"
