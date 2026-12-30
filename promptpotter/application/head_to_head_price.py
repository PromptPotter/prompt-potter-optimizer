"""The roots of a start priced at $0: the archive's measured cell price and each root's treatment's measured rounds, read
off the plan its mint writes, so the price and the mint cannot part; the most a start may cost, and what an L4 one is
expected to."""

import math
from collections.abc import Iterable, Sequence
from contextlib import aclosing
from functools import partial
from statistics import fmean
from typing import NamedTuple

from pydantic import Field, computed_field

from promptpotter.application.bench.held_out import derive_verify_samples, verify_due
from promptpotter.application.initialization.mint import CyclePlan
from promptpotter.application.inner.spawn import seat_plans
from promptpotter.application.inner.tasks import ResolvedInnerPanel
from promptpotter.application.preflight import check_cap_funds_round
from promptpotter.application.scoring.sample_measurement import cell_bound, measured_cell_price, point_bound
from promptpotter.domain.bench import HELD_OUT_SHARE
from promptpotter.domain.campaign import Campaign, ceiling_meter
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import MintCampaignPayload, StartCheckinPayload, StartForkPayload
from promptpotter.domain.cycle_state import LAUNCH_CLOCKS, LINE_CELLS_BY_ROUND, LINE_SPEND
from promptpotter.domain.money_text import bill_text, usd_text
from promptpotter.domain.origin_panel import origin_panel
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import Bills, Budget, CellPrice
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError


class OptimizerRoundPrice(FrozenModel):
    """What one round of a treatment's own optimizer calls cost, over its newest campaigns here."""

    usd: float = Field(description="Mean optimizer USD incurred per round that called it.")
    floor: bool = Field(description="A round it is over left out an optimizer part nothing priced: `usd` is a floor.")
    seconds: float = Field(description="Mean optimizer call seconds per such round; calls sent together each count.")
    cells: float | None = Field(description="Mean cells bought, none replayed, per round its line closed.")
    rounds: int = Field(description="Rounds the means are over.")
    campaigns: int = Field(description="Campaigns those rounds ran in.")


class RootPrice(StrictModel):
    label: str
    optimizer: str
    treatment: str = Field(description="Its selection's `Treatment.digest`, as its mint hashes it.")
    cell: CellPrice = Field(description="A cell of this bank on the models it runs, as the archive billed it.")
    rounds: int | None = Field(description="Rounds closed after the origin; null where `usd` binds an unmeasured root.")
    search_cells: int | None = Field(
        description="Cells the budget buys this root's search, the origin's in; null where unmeasured."
    )
    pass_cells: int = Field(description="Its origin's replicates and its held-out passes, sent beside its rounds.")
    usd: float | None = Field(
        description="Its cells at the cell price, plus its round price per round it opens, each round taken to elect a "
        "new pick; null where unmeasured."
    )
    left_out: list[str] = Field(description="What nothing prices before it runs, so `usd` is a floor where any is.")
    wall_clock_s: float | None = Field(
        description="At `cells_in_flight`; null where unmeasured or no priced cell carried a timing."
    )


class RootsPrice(StrictModel):
    """Every root of a start, priced at what the archive says a cell of this bank costs."""

    dataset_hash: str
    search_rows: int
    bench_rows: int
    optimizers: dict[str, OptimizerRoundPrice | None] = Field(description="By `Treatment.digest`; null: unpriced.")
    cells_in_flight: int = Field(description="`Connector.max_cells_in_flight`, which `wall_clock_s` is read at.")
    roots: list[RootPrice]
    unread: list[str] = Field(
        description="The rounds of each campaign that could not be read, which no figure is over."
    )
    usd: float | None = Field(description="Null where any root's is.")
    wall_clock_s: float | None = Field(description="Every root run after the last, in turn.")

    @computed_field(description="SERVED: `usd` in dollars, `≥` and what it leaves out, and `unread`; null beside it.")  # type: ignore[prop-decorator]
    @property
    def usd_text(self) -> str | None:
        if self.usd is None:
            return None
        left = list(dict.fromkeys(what for root in self.roots for what in root.left_out))
        return bill_text(self.usd, floor=bool(left)) + (
            f", not counting {', '.join([*left, *self.unread])}" if left or self.unread else ""
        )


_PRICED_CAMPAIGNS = 8


def _called_rounds(stores: Stores, campaign: Campaign) -> tuple[list[Bills], list[int], float]:
    """*campaign*'s optimizer calls in each round that paid for one, the cells each of those bought as it closed, and
    the calls' seconds."""
    by_round = stores.campaigns.spend(campaign.root_hop, LINE_SPEND).by_round
    # The origin opens no round: what its init sent is no round's price. A floor round is kept: dropping it
    # prices the treatment low and hides the round.
    called = {n: spent.where(lambda key: key.kind == "optimizer").incurred for n, spent in by_round.items() if n > 0}
    paid = {n: bills for n, bills in called.items() if bills.usd > 0 or bills.floor}
    closed = stores.campaigns.read(campaign.root_hop, LINE_CELLS_BY_ROUND)
    launches = stores.campaigns.read(campaign.root_hop, LAUNCH_CLOCKS)
    clocks = (launch.clock.worked_s.get("optimizer", {}) for launch in launches)
    return [*paid.values()], [closed[n] for n in paid if n in closed], sum(sum(clock.values()) for clock in clocks)


def optimizer_round_price(stores: Stores, walk: CampaignWalk, treatment: str) -> OptimizerRoundPrice | None:
    """Over the newest of *walk*'s campaigns whose `Treatment.digest` is *treatment*: a near treatment's
    rounds are never this one's."""
    ran = [c for c in walk.foldable if c.treatment.digest == treatment]
    ran.sort(key=lambda campaign: campaign.created_at, reverse=True)
    each = (walk.read(c.campaign_id, partial(_called_rounds, stores, c)) for c in ran[:_PRICED_CAMPAIGNS])
    called = [read for read in each if read is not None and read[0]]
    if not called:
        return None
    paid, bought = [b for rounds, _, _ in called for b in rounds], [n for _, cells, _ in called for n in cells]
    return OptimizerRoundPrice(
        usd=sum(b.usd for b in paid) / len(paid),
        floor=any(b.floor for b in paid),
        seconds=sum(seconds for _, _, seconds in called) / len(paid),
        cells=sum(bought) / len(bought) if bought else None,
        rounds=len(paid),
        campaigns=len(called),
    )


def _unread_rounds(walk: CampaignWalk) -> list[str]:
    """What no round price is over: each campaign *walk* could not read, whose rounds may be of any treatment."""
    return [f"the rounds of {campaign_id}, which could not be read" for campaign_id in walk.unreadable]


class StartPreview(StrictModel):
    """A start as its draft, its form or its line holds it: the press it posts, and what that press costs."""

    press: StartCheckinPayload | StartForkPayload | MintCampaignPayload | None = Field(
        description="Posted as served; null where the start is refused (`refusal`)."
    )
    costs: str | None = Field(
        default=None,
        description="SERVED: the most the press may cost, or why nothing bounds it, an L4 start's estimate after it; "
        "null beside `refusal`.",
    )
    price: RootsPrice | None = Field(
        default=None, description="Its named roots priced; null where it names none or nothing prices them."
    )
    unpriced: Refusal | None = Field(
        default=None,
        description="Why its named roots have no price (no archive row prices a cell of them, or no cell price reads "
        "their budget): the price is unknown and the press stands.",
    )
    refusal: Refusal | None = Field(default=None, description="The start's refusal as asked: no press is served.")


# What leaves a start's price unknown and refuses no start.
UNPRICED = frozenset({"cell_unpriced", "budget_unpriced", "budget_unbounded"})


class StartCost(NamedTuple):
    """The most one root may bill, each part a figure or why nothing bounds it, and what its cap leaves short."""

    searches: float | str
    # What a comparison's cap leaves out: its held-out passes, its origin's replicates and its verifies.
    passes: float | str = 0.0
    short: str | None = None


def costs_text(plans: Sequence[CyclePlan], costs: Sequence[StartCost], panel: str | None, *, tiered: bool) -> str:
    """A start's words: what its roots may bill at most and the call a book admits while anything is left, or the first
    reason nothing bounds them, what is not known beside it said apart; the free tier's limit where that is what binds
    (*tiered*); each cap under one round; then its held-out rows, and an L4 start's estimate (*panel*,
    `panel_estimate`)."""
    known = [cost.searches for cost in costs if not isinstance(cost.searches, str)]
    beside = [cost.passes for cost in costs if not isinstance(cost.passes, str)]
    unbounded = next((cost.passes for cost in costs if isinstance(cost.passes, str)), None)
    limit = ", the most one launch of a free account may spend" if tiered else ""
    if why := next((cost.searches for cost in costs if isinstance(cost.searches, str)), None):
        said = f"Unpriced: {why}."
    elif unbounded is not None:
        said = (
            f"Its searches cost at most {usd_text(sum(known))}{limit}, and one call more where a cap ends one. Its "
            f"held-out and verify passes, which no cap counts, come beside that at a price not known: {unbounded}."
        )
    else:
        past = ceiling_meter(plans[0].purpose) != "bill"
        limit += " with its held-out and verify passes, which no cap counts" if past else ""
        said = f"It costs at most {usd_text(sum(known) + sum(beside))}{limit}, and one call more where a cap ends it."
    said = " ".join([said, *(cost.short for cost in costs if cost.short is not None)])
    session, rows = plans[0].session, len(plans[0].partition.bench)
    if rows and plans[0].cycle.config.bench_trigger == "at_end":
        cell = measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)
        cut = len(session.bank.samples) - len(plans[0].partition.bank)
        held_out = f"{rows} of the {rows + cut}" if cut else f"the {rows}"
        passes = plans[0].held_out_passes(plans[0].budget.rounds) or 0
        about = "" if cell is None else f", about {usd_text(passes * rows * len(plans) * cell.usd)} of it"
        why = f": {HELD_OUT_SHARE:.0%} of its budget pays no more" if cut else ""
        said += f" The start prompt and the winner are each asked {held_out} rows the search never sees{about}{why}."
    return said if panel is None else f"{said} {panel}"


async def panel_estimate(plans: Sequence[CyclePlan]) -> str | None:
    """What an L4 start is expected to bill, no cap cutting it, its rounds walked whole: its inner runs at what one
    of this panel cost in the archive, else each at its seat's own geometry (`_seat_run`), else only how many runs and
    cells they are; ``None`` for no panel."""
    session = plans[0].session
    if not isinstance(panel := session.backend_client.workload.experiment, ResolvedInnerPanel):
        return None
    ran = measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)
    left: set[str] = set()
    unmeasured = False
    basis = "each at what such a run cost in the archive, replays included"
    if ran is not None:
        search_run = held_out_run = ran.usd
    else:
        by_seat: dict[bool, list[_SeatRun]] = {True: [], False: []}
        async with aclosing(seat_plans(session.store, panel)) as seats:
            async for seat, plan in seats:
                by_seat[seat.held_out].append(run := _seat_run(plan))
                left.update(run.left_out)
        unmeasured = any(run.usd is None for runs in by_seat.values() for run in runs)
        # A seat nothing measured leaves the count of cells, never a bound worded as a price.
        search_run, held_out_run = (
            fmean(run.cells if unmeasured or run.usd is None else run.usd for run in runs) if runs else 0.0
            for runs in (by_seat[False], by_seat[True])
        )
        basis = "a cell at the archive's price"
    total, runs, open_ended = 0.0, 0, False
    for plan in plans:
        open_ended = open_ended or plan.budget.rounds is None
        rounds = 1 if plan.budget.rounds is None else plan.budget.rounds
        sent = _Passes.of(plan, rounds)
        per_round = plan.session.optimizer.round_walk_cells_ceiling(len(plan.partition.search)) + sent.panel
        walked = sent.origin + sent.replicates + rounds * per_round
        graded = sent.origin_bench + (sent.elected_bench or 0)
        total += walked * search_run + graded * held_out_run
        runs += walked + graded
        left |= {_VERIFY} if sent.verified else set()
    whole = "To its first round's end" if open_ended else "Run whole"
    if unmeasured:
        return (
            f"{whole}, it is up to {runs} inner runs of about {round(total)} cells in all. Nothing measured prices "
            "them, so only a dollar cap bounds the bill."
        )
    said_left = f"; not counting {', '.join(sorted(left))}" if left else ""
    return f"{whole}, its inner runs come to about {usd_text(total)}: up to {runs} of them, {basis}{said_left}."


async def _cell_bounds(plan: CyclePlan, rounds: int | None) -> tuple[SendBound | None, SendBound | None]:
    """The most a cell may cost on the prompt *plan* starts from, and on one its *rounds* are yet to write, which has no
    size and so stands at the backend's own limit, if it has one; with no round to write one, the first is both."""
    written = await point_bound(plan.session, plan.origin_point, [*plan.partition.search, *plan.partition.bench])
    return written, written if rounds == 0 else await cell_bound(plan.session, plan.session.pipeline_params)


class _SeatRun(NamedTuple):
    cells: int
    # At the archive's price of a cell; ``None`` where it holds none.
    usd: float | None
    left_out: list[str]


def _seat_run(plan: CyclePlan) -> _SeatRun:
    """One inner run of a seat, its rounds walked whole and each adoption graded."""
    session, rounds = plan.session, plan.budget.rounds
    assert rounds is not None, "a panel lays its seats' rounds (`InnerTasks.resolve_cells`)"
    sent = _Passes.of(plan, rounds)
    walked = session.optimizer.round_walk_cells_ceiling(len(plan.partition.search)) + sent.panel
    cells = sent.origin + sent.replicates + sent.origin_bench + rounds * walked + (sent.elected_bench or 0)
    measured = measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)
    walk = session.store.campaigns.walk_campaigns(lifecycle="all")
    calls = optimizer_round_price(session.store, walk, plan.treatment.digest)
    usd = None if measured is None else cells * measured.usd + (0.0 if calls is None else rounds * calls.usd)
    return _SeatRun(cells, usd, [*_left_out(plan, sent, calls), *_unread_rounds(walk)])


class _Passes(NamedTuple):
    """The cells a root's config sends beside its rounds' walks, the one list every price of a start reads; ``None``
    where nothing bounds the rounds that send them."""

    origin: int
    replicates: int
    # The most a round buys its new pick of the origin panel once it elected (`runner/measure.py::measure_overlap`),
    # beside the walks its round's cells count.
    panel: int
    origin_bench: int
    # The most each may be: every graded pick's held-out pass, and every saturation verify that may come due.
    elected_bench: int | None
    verified: int | None

    @classmethod
    def of(cls, plan: CyclePlan, rounds: int | None) -> _Passes:
        config, search = plan.cycle.config, len(plan.partition.search)
        held_out = 0 if config.bench_trigger == "manual" else len(plan.partition.bench)
        origin, passes = min(config.sp_budget_origin, search), plan.held_out_passes(rounds)
        per_round = plan.session.optimizer.round_cells(search)
        # The last round's and back from it, the most and the widest a cycle sends; a line its controller may fork can be
        # a new cycle each round, which counts its own.
        due: list[int] = []
        for at in range(rounds or 0, 0, -1):
            if not due or plan.session.optimizer.plan.controller is not None or verify_due(due[-1], at):
                due.append(at)
        verified = rounds and sum(
            derive_verify_samples(round_cell_budget=per_round, rounds_unverified=at, unmeasured=search) for at in due
        )
        return cls(
            origin=origin,
            replicates=(config.origin_replicates or 0) * origin,
            panel=len(origin_panel(plan.partition.search[:origin], size=config.origin_panel_cells)),
            origin_bench=held_out,
            elected_bench=None if passes is None else (passes - 1) * held_out,
            verified=verified,
        )


_VERIFY = "the fresh check of a pick at full marks"


def _left_out(plan: CyclePlan, sent: _Passes, calls: OptimizerRoundPrice | None) -> list[str]:
    """What an expected price of *plan* leaves out, since only its run says what it costs or whether it is sent."""
    rounds_follow = sent.verified != 0
    left = {
        "graders' calls": plan.session.bound_resolution.evaluator.sending,
        _VERIFY: rounds_follow,
        "the rows an edit was written for, where its round did not draw them": rounds_follow,
        "optimizer calls nothing here priced": rounds_follow and (calls is None or calls.floor),
    }
    return [what for what, held in left.items() if held]


async def start_cost(plan: CyclePlan, *, framed: bool) -> StartCost:
    """The most *plan* may bill on its budget: its dollar cap, or with no round its cells at the most one may cost,
    beside each pass past a comparison's cap."""
    capped = "it sets no dollar cap" if plan.budget.usd is None else plan.budget.usd
    short = None if plan.budget.rounds == 0 else _under_round(plan)
    if ceiling_meter(plan.purpose) == "bill":
        return StartCost(capped, short=short)
    passes = await _past_cap(plan) if framed else "its dataset's task is framed first, by a call nothing bounds"
    if plan.budget.rounds == 0 and not isinstance(passes, str):
        cell, _ = await _cell_bounds(plan, 0)
        assert cell is not None and cell.usd is not None, "its passes are priced on it"
        capped = _Passes.of(plan, 0).origin * cell.usd
    return StartCost(capped, passes, short)


def _under_round(plan: CyclePlan) -> str | None:
    """That *plan*'s dollar cap is under what one round is expected to cost, at what a cell billed in the archive: the
    most a cell may cost says nothing of it, so where none billed yet this says nothing."""
    session = plan.session
    if (cell := measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)) is None:
        return None
    short = check_cap_funds_round(session.bound_resolution, plan.budget, len(plan.partition.search), None, cell.usd)
    if short is None:
        return None
    whose = "its" if plan.label is None else f"{plan.label}'s"
    return f"One round is expected to cost about {usd_text(short.need)}, so {whose} cap may end it before one closes."


async def _past_cap(plan: CyclePlan) -> float | str:
    """What a comparison's cap leaves out of *plan*, at the most each cell may cost, or why nothing bounds it."""
    sent = _Passes.of(plan, plan.budget.rounds)
    if sent.elected_bench is None or sent.verified is None:
        return "it bounds no rounds, and a round may send such a pass"
    if plan.session.bound_resolution.evaluator.sending:
        return "a model grades its answers, and nothing bounds a grader's call before the answer it reads is written"
    cell, elected = await _cell_bounds(plan, plan.budget.rounds)
    if cell is None or cell.usd is None or elected is None or elected.usd is None:
        if (known := elected or cell) is not None and known.unpriced:
            return f"no rate on file prices {', '.join(known.unpriced)}"
        if cell is not None and elected is None:
            return "they send prompts its rounds are yet to write, whose length nothing bounds"
        return "its backend bounds no cell"
    return (sent.replicates + sent.origin_bench) * cell.usd + (sent.elected_bench + sent.verified) * elected.usd


def price_roots(plans: Sequence[CyclePlan], *, on: str | None) -> RootsPrice:
    """One start's named roots, each off its own plan and run to its budget; *on* is the dataset a campaign can buy its
    first cell on, none for an upload no Start committed."""
    first, stores = plans[0], plans[0].session.store
    walk, treatments = stores.campaigns.walk_campaigns(lifecycle="all"), sorted({p.treatment.digest for p in plans})
    optimizers = {held: optimizer_round_price(stores, walk, held) for held in treatments}
    in_flight = first.session.backend_client.connector.max_cells_in_flight
    roots = []
    for plan in plans:
        assert plan.label is not None, "a named root is planned under its label"
        session, held = plan.session, optimizers[plan.treatment.digest]
        cell = measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)
        if cell is None:
            raise OperatorInputError(
                f"no archive row prices a cell of {session.measured_dataset} on the models it runs, so there is no "
                "measured price to read. Buy one with a campaign's origin round, whose cells the archive files.",
                code="cell_unpriced",
                next_acts=()
                if on is None
                else (NextAct(kind=CommandKind.MINT_CAMPAIGN, field="dataset_name", value=on),),
            )
        budget = plan.budget
        sent = _Passes.of(plan, budget.rounds)
        if sent.elected_bench is None:
            raise OperatorInputError(
                "every adoption is graded on the held-out rows, and this budget bounds no round: name `rounds`.",
                code="budget_unbounded",
            )
        pass_cells = sent.replicates + sent.origin_bench + sent.elected_bench
        bought = _search_bought(
            budget,
            passes_usd=pass_cells * cell.usd if ceiling_meter(plan.purpose) == "bill" else 0.0,
            origin=sent.origin,
            per_round=None if held is None or held.cells is None else round(held.cells) + sent.panel,
            cell_usd=cell.usd,
            optimizer_usd=0.0 if held is None else held.usd,
        )
        # Unmeasured: the rounds a dollar cap closes hang on the cells a round buys, which nothing measured.
        rounds, search_cells = (budget.rounds if budget.usd is None else None), None
        usd = wall_clock_s = None
        if bought is not None:
            rounds, opened, search_cells = bought
            cells = search_cells + pass_cells
            calls_usd, calls_s = (0.0, 0.0) if held is None else (opened * held.usd, opened * held.seconds)
            usd = cells * cell.usd + calls_usd
            if cell.seconds is not None:
                wall_clock_s = cells * cell.seconds / in_flight + calls_s
        roots.append(
            RootPrice(
                label=plan.label,
                optimizer=session.bound_resolution.optimizer.name,
                treatment=plan.treatment.digest,
                cell=cell,
                rounds=rounds,
                search_cells=search_cells,
                pass_cells=pass_cells,
                usd=usd,
                left_out=_left_out(plan, sent, held),
                wall_clock_s=wall_clock_s,
            )
        )
    return RootsPrice(
        dataset_hash=first.session.bank.dataset_hash,
        search_rows=len(first.partition.search),
        bench_rows=len(first.partition.bench),
        optimizers=optimizers,
        cells_in_flight=in_flight,
        roots=roots,
        unread=_unread_rounds(walk),
        usd=_in_turn(root.usd for root in roots),
        wall_clock_s=_in_turn(root.wall_clock_s for root in roots),
    )


def _in_turn(figures: Iterable[float | None]) -> float | None:
    held = list(figures)
    return None if None in held else sum(s for s in held if s is not None)


def _search_bought(
    budget: Budget, *, passes_usd: float, origin: int, per_round: int | None, cell_usd: float, optimizer_usd: float
) -> tuple[int, int, int] | None:
    """(rounds closed, rounds whose optimizer calls were sent, cells), or None where a round's
    cells were never measured (*per_round* None): `usd`, less the passes it meters too (*passes_usd*), is the
    search's ceiling, so the round it runs out in is cut there. A refusal is the budget's."""
    if unread := sorted(axis for axis in ("tokens", "wall_clock_s") if getattr(budget, axis) is not None):
        raise OperatorInputError(
            f"this budget binds {', '.join(unread)}, which no cell price reads: bound it "
            "in `usd` or `rounds`, or price it by hand.",
            code="budget_unpriced",
        )
    cap, usd = budget.rounds, None if budget.usd is None else max(0.0, budget.usd - passes_usd)
    if cap == 0 and (usd is None or origin * cell_usd <= usd):
        return 0, 0, origin
    round_usd = None if per_round is None else per_round * cell_usd + optimizer_usd
    if usd is None or (round_usd is not None and round_usd <= 0):
        if cap is None:
            raise OperatorInputError(
                "this budget bounds no round: name `rounds`, or a `usd` a cell costs against.", code="budget_unbounded"
            )
        return None if per_round is None else (cap, cap, origin + cap * per_round)
    if per_round is None or round_usd is None:
        return None
    left = usd - origin * cell_usd
    if left < 0:
        return 0, 0, math.floor(usd / cell_usd)
    closed = math.floor(left / round_usd)
    if cap is not None and cap <= closed:
        return cap, cap, origin + cap * per_round
    left -= closed * round_usd
    # The meter refuses a send its ceiling cannot hold, so a round it cannot open costs nothing.
    if left < optimizer_usd:
        return closed, closed, origin + closed * per_round
    left -= optimizer_usd
    return closed, closed + 1, origin + closed * per_round + math.floor(left / cell_usd)
