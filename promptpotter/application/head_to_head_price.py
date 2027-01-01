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

from promptpotter.application.bench.line import held_out_passes
from promptpotter.application.initialization.mint import CyclePlan
from promptpotter.application.inner.spawn import seat_plans
from promptpotter.application.inner.tasks import ResolvedInnerPanel
from promptpotter.application.preflight import check_blocks_drawn, check_cap_funds_round
from promptpotter.application.scoring.sample_measurement import measured_cell_price
from promptpotter.domain.bench import HELD_OUT_SHARE
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import MintCampaignPayload, StartCheckinPayload, StartForkPayload
from promptpotter.domain.cycle_state import LAUNCH_CLOCKS, LINE_CELLS_BY_ROUND, LINE_SPEND
from promptpotter.domain.money_text import bill_text, usd_said
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import Bills, Budget, CellPrice
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.units import numbered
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
    pass_cells: int = Field(description="Its origin's replicates and its final tests, set aside from its rounds.")
    usd: float | None = Field(
        description="Its cells at the cell price, plus its round price per round it opens, each round taken to elect a "
        "new pick; null where unmeasured."
    )
    left_out: list[str] = Field(description="What nothing prices before it runs, so `usd` is a floor where any is.")
    wall_clock_s: float | None = Field(
        description="One call at a time; null where unmeasured or no priced cell carried a timing."
    )


class RootsPrice(StrictModel):
    """Every root of a start, priced at what the archive says a cell of this bank costs."""

    dataset_hash: str
    search_rows: int
    bench_rows: int
    optimizers: dict[str, OptimizerRoundPrice | None] = Field(description="By `Treatment.digest`; null: unpriced.")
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
    about: dict[str, str] = Field(
        default={}, description="SERVED: what the press may cost, by the path of the setting it is about."
    )
    warns: str = Field(
        default="", description="SERVED: a limit under one round's price, and what it would run without; else empty."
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

    @computed_field(description="SERVED: `about` and `warns` as one text.")  # type: ignore[prop-decorator]
    @property
    def costs(self) -> str:
        return " ".join(filter(None, (*self.about.values(), self.warns)))


# What leaves a start's price unknown and refuses no start.
UNPRICED = frozenset({"cell_unpriced", "budget_unpriced", "budget_unbounded"})


def costs_text(
    plans: Sequence[CyclePlan], panel: str | None, *, tiered: bool, uploaded: bool
) -> tuple[dict[str, str], str]:
    """A start's words by the setting each is about, and its warnings: each cap under one round, and what it would run
    without. On its dollar cap: the most its roots may bill, every call counted; the free tier's limit where that is
    what binds (*tiered*); an L4 start's estimate (*panel*, `panel_estimate`). On its test set, where an *uploaded*
    bank sets it, else on the cap: how its questions are split, and what is set aside for the final test."""
    if (most := _in_turn(plan.budget.usd for plan in plans)) is None:
        said = "Unpriced: it sets no dollar cap."
    else:
        limit = ", the most one launch of a free account may spend" if tiered else ""
        said = f"It costs at most {usd_said(most)}{limit}."
    short = filter(None, (_under_round(plan) for plan in plans if plan.budget.rounds != 0))
    undrawn = dict.fromkeys(filter(None, (check_blocks_drawn(plan.session) for plan in plans)))
    cap = "start.budget.usd"
    about = {cap: " ".join(filter(None, (said, panel)))}
    sides: list[str] = []
    if part := next((plan.partition for plan in plans if plan.partition.shown), None):
        test = f", test set {len(part.bench)}" if part.bench else ""
        sides.append(f"Its questions: the writer reads {len(part.shown)}, training set {len(part.search)}{test}.")
    session, rows, trigger = plans[0].session, len(plans[0].partition.bench), plans[0].cycle.config.bench_trigger
    if rows and trigger != "every_adoption":
        cell = measured_cell_price(session)
        cut = len(session.bank.asked) - len(plans[0].partition.bank)
        asked = f"{rows} of the {numbered(rows + cut, 'question')}" if cut else f"the {numbered(rows, 'question')}"
        passes = held_out_passes(plans[0].cycle.config, plans[0].budget.rounds) or 0
        price = "" if cell is None else f", about {usd_said(passes * rows * len(plans) * cell.usd)} of the cost"
        why = f": {HELD_OUT_SHARE:.0%} of its budget pays no more" if cut else ""
        said = f"The start prompt and the winner are each asked {asked} of the test set{price}{why}."
        if trigger == "manual":
            fewer = f", at most {HELD_OUT_SHARE:.0%} of the limit: where that pays for fewer questions, fewer are asked"
            aside = f"Its price is set aside once the first cells are measured{'' if cut else fewer}. "
            aside = "" if most is None else aside
            said += f" {aside}None of it is sent until you ask for it at the end."
        sides.append(said)
    if sides:
        about |= {"config.dataset_split.bench": " ".join(sides)} if uploaded else {cap: " ".join([about[cap], *sides])}
    return about, " ".join([*short, *(f"{note.title}: {note.detail}" for note in undrawn)])


async def panel_estimate(plans: Sequence[CyclePlan]) -> str | None:
    """What an L4 start is expected to bill, no cap cutting it, its rounds walked whole: its inner runs at what one
    of this panel cost in the archive, else each at its seat's own geometry (`_seat_run`), else only how many runs and
    cells they are; ``None`` for no panel."""
    session = plans[0].session
    if not isinstance(panel := session.backend_client.workload.experiment, ResolvedInnerPanel):
        return None
    ran = measured_cell_price(session)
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
        per_round = plan.session.optimizer.round_walk_cells_ceiling(len(plan.partition.search))
        walked = sent.origin + sent.replicates + rounds * per_round
        graded = sent.origin_bench + (sent.elected_bench or 0)
        total += walked * search_run + graded * held_out_run
        runs += walked + graded
        left |= {_VERIFY} if _round_follows(plan) else set()
    whole = "To its first round's end" if open_ended else "Run whole"
    if unmeasured:
        return (
            f"{whole}, it is up to {runs} inner runs of about {round(total)} cells in all. Nothing measured prices "
            "them, so only a dollar cap bounds the bill."
        )
    said_left = f"; not counting {', '.join(sorted(left))}" if left else ""
    return f"{whole}, its inner runs come to about {usd_said(total)}: up to {runs} of them, {basis}{said_left}."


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
    walked = session.optimizer.round_walk_cells_ceiling(len(plan.partition.search))
    cells = sent.origin + sent.replicates + sent.origin_bench + rounds * walked + (sent.elected_bench or 0)
    measured = measured_cell_price(session)
    walk = session.store.campaigns.walk_campaigns(lifecycle="all")
    calls = optimizer_round_price(session.store, walk, plan.treatment.digest)
    usd = None if measured is None else cells * measured.usd + (0.0 if calls is None else rounds * calls.usd)
    return _SeatRun(cells, usd, [*_left_out(plan, calls), *_unread_rounds(walk)])


class _Passes(NamedTuple):
    """The cells a root's config sends beside its rounds' walks, the one list every price of a start reads; ``None``
    where nothing bounds the rounds that send them."""

    origin: int
    replicates: int
    origin_bench: int
    # The most it may be: every graded pick's held-out pass.
    elected_bench: int | None

    @classmethod
    def of(cls, plan: CyclePlan, rounds: int | None) -> _Passes:
        config, opening, held_out = plan.cycle.config, len(plan.partition.opening), len(plan.partition.bench)
        origin, passes = min(config.sp_budget_origin, opening), held_out_passes(config, rounds)
        return cls(
            origin=origin,
            replicates=(config.origin_replicates or 0) * origin,
            origin_bench=held_out,
            elected_bench=None if passes is None else (passes - 1) * held_out,
        )


_VERIFY = "the fresh check of a pick at full marks"


def _round_follows(plan: CyclePlan) -> bool:
    """That a round of *plan* has another after it, which its fresh check and its edits' own rows are asked for."""
    return plan.budget.rounds is None or plan.budget.rounds > 1


def _left_out(plan: CyclePlan, calls: OptimizerRoundPrice | None) -> list[str]:
    """What an expected price of *plan* leaves out, since only its run says what it costs or whether it is sent."""
    left = {
        "graders' calls": plan.session.bound_resolution.evaluator.sending,
        _VERIFY: _round_follows(plan),
        "the rows an edit was written for, where its round did not draw them": _round_follows(plan),
        "optimizer calls nothing here priced": plan.budget.rounds != 0 and (calls is None or calls.floor),
    }
    return [what for what, held in left.items() if held]


def _under_round(plan: CyclePlan) -> str | None:
    """That *plan*'s dollar cap is under what one round is expected to cost, at what a cell billed in the archive; where
    none billed yet this says nothing."""
    session = plan.session
    if (cell := measured_cell_price(session)) is None:
        return None
    short = check_cap_funds_round(session.bound_resolution, plan.budget, plan.partition, cell.usd, billed=True)
    if short is None:
        return None
    whose = "" if plan.label is None else f" of {plan.label}"
    return (
        f"The start and one round{whose} are expected to need a limit of about {usd_said(short.need)}, more than the "
        f"{usd_said(short.cap)} set: the run may stop before its first round ends."
    )


def price_roots(plans: Sequence[CyclePlan], *, on: str | None) -> RootsPrice:
    """One start's named roots, each off its own plan and run to its budget; *on* is the dataset a campaign can buy its
    first cell on, none for an upload no Start committed."""
    first, stores = plans[0], plans[0].session.store
    walk, treatments = stores.campaigns.walk_campaigns(lifecycle="all"), sorted({p.treatment.digest for p in plans})
    optimizers = {held: optimizer_round_price(stores, walk, held) for held in treatments}
    roots = []
    for plan in plans:
        assert plan.label is not None, "a named root is planned under its label"
        session, held = plan.session, optimizers[plan.treatment.digest]
        cell = measured_cell_price(session)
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
                "every adoption is graded on the test set, and this budget bounds no round: name `rounds`.",
                code="budget_unbounded",
            )
        pass_cells = sent.replicates + sent.origin_bench + sent.elected_bench
        bought = _search_bought(
            budget,
            passes_usd=pass_cells * cell.usd,
            origin=sent.origin,
            per_round=None if held is None or held.cells is None else round(held.cells),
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
                wall_clock_s = cells * cell.seconds + calls_s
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
                left_out=_left_out(plan, held),
                wall_clock_s=wall_clock_s,
            )
        )
    return RootsPrice(
        dataset_hash=first.session.bank.dataset_hash,
        search_rows=len(first.partition.training),
        bench_rows=len(first.partition.bench),
        optimizers=optimizers,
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
    cells were never measured (*per_round* None): `usd`, less the passes set aside of it (*passes_usd*), is the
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
