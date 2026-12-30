"""What a campaign's ceiling binds, whatever runs under it (`domain/money_admit.py`, on the account's own book)."""

import contextlib
import random
import tempfile
from pathlib import Path

from factories import fact_root

from promptpotter.domain.job import CampaignLaunch, Job
from promptpotter.domain.money_admit import CouponTerms, LaunchAsk, Launching, OnCampaign, admit, moved_limits
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.records.money import CallPrice
from promptpotter.domain.spend import HOST, NOTHING, Amount, Budget
from promptpotter.infrastructure.llm.spend_book import CallLabel, HeldOut, SendAsk, SendBound, SpendBook
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import PotterError
from rules.spend_values import _CELLS, _OPENED

_ON, _TERMS = OnCampaign("c", "bill", None), Launching(CouponTerms(Budget(usd=1000.0), host=False, grace_usd=0.0), None)
_ACTS = ["start"] * 2 + ["cap", "fork", "die"] + ["send"] * 4 + ["answer"] * 2


class _Campaign:
    """One campaign's runs on a real book, each act a step, and what their provider *took*, told by no line of it."""

    def __init__(self, account: str, seed: int) -> None:
        self.rng, self.book, self.took = random.Random(seed), ChargeBook(Path(account)), NOTHING
        self.runs, self.out = dict[str, SpendBook](), list[tuple[str, Amount]]()

    def act(self, step: int) -> None:
        rng, book, live = self.rng, self.book, self.book.folded.runs("c")
        run, at, act = rng.choice(sorted(live) or [""]), f"c/cycles/r{step}/ledger.jsonl", rng.choice(_ACTS)
        budget = Budget(usd=rng.uniform(0.1, 4), tokens=rng.randint(100, 4000))
        budget = budget.only(rng.choice((("usd",), ("tokens",), ("usd", "tokens"))))
        if act == "start":
            seat = CampaignLaunch("d", "machine")
            job = Job(f"r{step}", "u", "u", "w", None, seat, None, RunPhase.QUEUED, _OPENED, None, None)
            ask, on = LaunchAsk(None, None, Budget(), _CELLS, rng.choice((budget, Budget()))), _ON._replace(ledger=at)
            book.take(lambda: admit(book.folded, ask, job=job, on=on, drawn=_TERMS))
            self.runs[at] = SpendBook(charges=book, hold_id=job.job_id, metered_on=None, meters="bill", campaign="c")
        elif act == "cap":
            book.take(lambda: (moved_limits(book.folded, _ON, budget, _CELLS, _TERMS, pressed=run), None))
        elif act == "send" and self.runs:  # by any run there ever was, an ended one too
            usd, tokens, by = rng.uniform(0.01, 0.5), rng.randint(1, 500), rng.choice(sorted(self.runs))
            send = SendAsk(CallLabel("n", "optimizer"), SendBound(1, tokens, usd), HOST)
            call, billed = self.runs[by].hold(send, ledger=by), Amount(rng.uniform(0, usd), rng.randint(0, tokens))
            self.took, self.out = self.took.plus(billed), [*self.out, (call, billed)]
        elif act == "answer" and self.out:  # its bill, or one nobody read
            call, billed = self.out.pop(rng.randrange(len(self.out)))
            unread = CallPrice(kind="optimizer", model=None, provider=None, read="unread", usd=None), 0
            bill = CallPrice(**{**dict(unread[0]), "read": "reported", "usd": billed.usd}), int(billed.tokens)
            book.settle(call, HOST, [rng.choice((bill, bill, unread))])
        elif act == "fork" and live:
            book.file_claim(run, book.account_dir / at, live[run].bound)
        elif act == "die" and live:
            book.release(run)


def test_what_a_provider_took_is_counted_and_what_is_counted_stays_under_the_ceiling() -> None:
    fact_root()  # Only a process that opened its data root files money.
    for seed in range(12):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as account:
            campaign = _Campaign(account, seed)
            for step in range(60):
                with contextlib.suppress(PotterError, HeldOut):
                    campaign.act(step)
                counted, cap = _ON.counted(m := campaign.book.folded), _ON.ceiling(m).as_amount
                past = (*campaign.took.less(counted), *counted.less(cap))
                assert max(past) < 1e-6, f"history {seed}, step {step}: {campaign.took}, {counted}, {cap}"
