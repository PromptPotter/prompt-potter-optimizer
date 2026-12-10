"""Rules of money admission (`domain/money_admit.py`): what a launch is admitted on, what a claim
holds, and what a search buys."""

from functools import partial

import pytest
from factories import bill_of

from promptpotter.application.head_to_head_price import _search_bought
from promptpotter.domain import money_admit
from promptpotter.domain.job import CampaignLaunch, Job
from promptpotter.domain.money_admit import CouponTerms, LaunchAsk, Launching, job_hold
from promptpotter.domain.money_fold import MoneyFold
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.records.money import Granted, Hold, Release, claim_id
from promptpotter.domain.spend import Budget
from promptpotter.shared.errors import HostAllowanceExhaustedError, OperatorInputError, RateLimitedError
from rules.spend_values import _CELLS, _OPENED


def test_a_launch_is_admitted_on_its_books_lines_and_its_ask_alone() -> None:
    # No store is read: the coupon's face and every hold are book lines, the box's terms and jobs the ask's.
    def job(job_id: str, created_at: str) -> Job:
        holder = CampaignLaunch(dataset_name="d", slot="machine")
        return Job(job_id, "u", "u", "w", None, holder, None, RunPhase.QUEUED, created_at, None, None, "rev")

    fold = MoneyFold()
    for line in (Granted(face=Budget(usd=1.0), since=_OPENED), job_hold("other", Budget(usd=0.6), None)):
        fold.feed(line)
    mine, earlier = job("mine", "2026-01-02T00:00:00Z"), job("earlier", "2026-01-01T00:00:00Z")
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


def test_a_dead_jobs_claim_holds_nothing_in_the_read_that_drops_its_money_and_a_ceiling_stands() -> None:
    # Liveness is asked of a job's hold alone; its claims follow it, a ceiling never ends.
    fold, ledger = MoneyFold(), "c/cycles/a/ledger.jsonl"
    for hold in (
        job_hold("live", Budget(usd=1.0), None),
        job_hold("dead", Budget(usd=1.0), None),
        Hold.claim("live", ledger, Budget(usd=0.4)),
        Hold.claim("dead", ledger, Budget(usd=0.6)),
        Hold.ceiling("c", Budget(usd=1.0), Budget(usd=2.0)),
    ):
        fold.feed(hold)
    asked: list[str] = []

    def ended(job: str) -> bool:
        asked.append(job)
        return job == "dead"

    money = fold.value().leased(ended)
    assert sorted(asked) == ["dead", "live"], f"liveness was asked of {asked}, not the jobs alone"
    assert sorted(money.open) == sorted(["c", "live", claim_id("live", ledger)]), (
        "a dead job's claim held its share, or a ceiling or live claim read ended"
    )
    assert money.held_back(()).usd == pytest.approx(1.0), "a ceiling or a claim held the coupon"
    fold.feed(Release(hold_id="live"))
    closed = fold.value()
    assert claim_id("live", ledger) not in closed.open, "a released job's claim stayed open"
    assert closed.holds[claim_id("live", ledger)].bound.usd == 0.4, "a stop lost what it claimed"


def test_a_spawned_jobs_claim_holds_while_its_job_does_and_an_orphan_claim_holds_nothing() -> None:
    # A spawned run's job hold draws on its spawner's, which this book may no longer keep; a
    # claim restated after its job's release names a job no hold is open for.
    fold, ledger = MoneyFold(), "c/cycles/a/ledger.jsonl"
    spawned = job_hold("inner", Budget(usd=0.5), None).model_copy(update={"parent": "outer"})
    for hold in (
        spawned,
        Hold.claim("inner", ledger, Budget(usd=0.2)),
        Hold.claim("released", ledger, Budget(usd=0.3)),
    ):
        fold.feed(hold)
    money = fold.value().leased(lambda _job: False)
    assert sorted(money.open) == sorted(["inner", claim_id("inner", ledger)]), (
        "a spawned job's claim read unheld, or an orphan claim held its share"
    )


def test_a_hold_under_a_parent_the_book_let_go_reads_beside_an_ended_job_and_its_restated_job_keeps_it() -> None:
    # A spawn names its spawner's hold, which the book may have let go; a set-limits raced by a
    # job's end restates its released hold above a call opened from a read before the release.
    def under(hold_id: str, parent: str) -> Hold:
        return job_hold(hold_id, Budget(usd=0.1), None).model_copy(
            update={"parent": parent, "resource": "optimizer", "node": "o"}
        )

    job = job_hold("job", Budget(usd=1.0), None)
    restate = (job, Release(hold_id="job"), under("c1", "job"), job.restated(Budget(usd=2.0)))
    released = (under("c2", "job"), Release(hold_id="c1"), Release(hold_id="job"))
    fold = MoneyFold()
    for lines, still in (((under("inner", "outer"),), ["inner"]), ((*restate, *released), ["c2"])):
        fold = MoneyFold()
        for line in (*lines, job_hold("dead", Budget(usd=1.0), None)):
            fold.feed(line)
        assert sorted(fold.value().leased(lambda job_id: job_id == "dead").open) == still, (
            "a hold under a parent the book let go raised beside an ended job, or read ended"
        )
    fold.feed(bill_of("c2", 0.05))
    assert fold.value().drawn["job"].total.at_most_usd == pytest.approx(0.05), (
        "a restated job let go of the call it held above, and drew none of its bill"
    )


def test_a_search_buys_what_its_point_funds_at_a_measured_round_and_nothing_where_unmeasured() -> None:
    # Origin 2 cells; a measured round 4 cells at $0.25 and $1 of optimizer calls: $2 a round.
    rows: list[tuple[Budget, int | None, tuple[int, int, int] | None]] = [
        (Budget(usd=10.0), 4, (4, 5, 20)),  # the fifth round opens and is cut 2 cells in
        (Budget(rounds=3), 4, (3, 3, 14)),
        (Budget(usd=10.0, rounds=2), 4, (2, 2, 10)),
        (Budget(usd=0.25), 4, (0, 0, 1)),  # the origin is cut where the usd runs out
        (Budget(usd=9.0), 4, (4, 4, 18)),  # $0.50 left opens no round its call would overrun
        (Budget(rounds=3), None, None),
        (Budget(usd=10.0), None, None),
    ]
    for point, per_round, bought in rows:
        assert _search_bought(point, origin=2, per_round=per_round, cell_usd=0.25, optimizer_usd=1.0) == bought, (
            f"{point} at {per_round} cells a round"
        )
    with pytest.raises(OperatorInputError) as refused:
        _search_bought(Budget(), origin=2, per_round=None, cell_usd=0.25, optimizer_usd=1.0)
    assert refused.value.code == "budget_unbounded", "an unmeasured arm escaped its point's refusal"
