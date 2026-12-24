"""The roots of a start priced at $0: the archive's measured cell price and each root's treatment's measured rounds, read
off the plan its mint writes, so the price and the mint cannot part; the most a start may cost, and what an L4 one is
expected to."""

import math
from collections.abc import Iterable, Sequence
from contextlib import aclosing
from statistics import fmean
from typing import Literal

from pydantic import Field, computed_field

from promptpotter.application.bench.held_out import derive_verify_samples
from promptpotter.application.bench.line import line_launches
from promptpotter.application.command_reading import RefusedRoot, refused_roots
from promptpotter.application.initialization.mint import CyclePlan
from promptpotter.application.inner.spawn import seat_plans
from promptpotter.application.inner.tasks import ResolvedInnerPanel
from promptpotter.application.scoring.sample_measurement import cell_bound, measured_cell_price, sized
from promptpotter.domain.campaign import Purpose, ceiling_meter
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import MintCampaignPayload, StartCheckinPayload
from promptpotter.domain.cycle_state import LINE_CELLS_BY_ROUND, LINE_SPEND
from promptpotter.domain.money_admit import declare_run_budget
from promptpotter.domain.money_text import bill_text, usd_text
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import Said
from promptpotter.domain.spend import Budget, CellPrice
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.llm.spend_book import SendBound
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
    rounds_basis: Literal["measured", "unmeasured"] = Field(description="`unmeasured`: no round of it closed here.")
    search_cells: int | None = Field(
        description="Cells the budget buys this root's search, the origin's in; null where unmeasured."
    )
    bench_cells: int = Field(description="Its held-out passes: the origin's and each graded pick's, or their one.")
    usd: float | None = Field(
        description="Its cells at the cell price, plus its round price per round it opens; null where unmeasured."
    )
    wall_clock_s: float | None = Field(
        description="At `cells_in_flight`; null where unmeasured or no priced cell carried a timing."
    )
    serial_s: float | None = Field(description="One cell at a time; null as `wall_clock_s` is.")
    ended_refused: RefusedRoot | None = Field(
        description="Asked before under this label and minted nothing: the refusal its job ended on."
    )


class RootsPrice(StrictModel):
    """Every root of a start, priced at what the archive says a cell of this bank costs."""

    dataset_hash: str
    search_rows: int
    bench_rows: int
    optimizers: dict[str, OptimizerRoundPrice | None] = Field(description="By `Treatment.digest`; null: unpriced.")
    cells_in_flight: int = Field(description="`Connector.max_cells_in_flight`, which `wall_clock_s` is read at.")
    roots: list[RootPrice]
    usd: float | None = Field(description="Null where any root's is.")
    wall_clock_s: float | None = Field(description="Every root run after the last, in turn.")
    serial_s: float | None

    @computed_field(description="SERVED: `usd` in dollars, `≥` where a root's is a floor; null beside it.")  # type: ignore[prop-decorator]
    @property
    def usd_text(self) -> str | None:
        floor = any(self.priced_on_floor(root.treatment) for root in self.roots)
        return None if self.usd is None else bill_text(self.usd, floor=floor)

    def priced_on_floor(self, treatment: str) -> bool:
        """*treatment*'s roots are priced on a round price that is a floor (`OptimizerRoundPrice.floor`)."""
        return (held := self.optimizers.get(treatment)) is not None and held.floor


_PRICED_CAMPAIGNS = 8


def optimizer_round_price(stores: Stores, treatment: str) -> OptimizerRoundPrice | None:
    """Over the newest campaigns whose `Treatment.digest` is *treatment*: a near treatment's
    rounds are never this one's."""
    ran = sorted(
        (
            campaign
            for campaign in stores.campaigns.list_campaigns(lifecycle="all")
            if campaign.treatment.digest == treatment
        ),
        key=lambda campaign: campaign.created_at,
        reverse=True,
    )
    usd = seconds = 0.0
    rounds = campaigns = 0
    floor = False
    bought: list[int] = []
    for campaign in ran[:_PRICED_CAMPAIGNS]:
        by_round = stores.campaigns.spend(campaign.root_hop, LINE_SPEND).by_round
        # The origin opens no round: what its init sent is no round's price. A floor round is kept: dropping it
        # prices the treatment low and hides the round.
        called = {n: rollup.by_kind["optimizer"] for n, rollup in by_round.items() if n > 0}
        paid = {n: b.incurred_usd for n, b in called.items() if b.incurred_usd > 0 or b.incurred_floor}
        if not paid:
            continue
        floor = floor or any(called[n].incurred_floor for n in paid)
        closed = stores.campaigns.read(campaign.root_hop, LINE_CELLS_BY_ROUND)
        bought += [closed[n] for n in paid if n in closed]
        usd += sum(paid.values())
        rounds += len(paid)
        campaigns += 1
        seconds += sum(
            sum(launch.clock.worked_s.get("optimizer", {}).values()) for launch in line_launches(stores, campaign)
        )
    if not rounds:
        return None
    return OptimizerRoundPrice(
        usd=usd / rounds,
        floor=floor,
        seconds=seconds / rounds,
        cells=sum(bought) / len(bought) if bought else None,
        rounds=rounds,
        campaigns=campaigns,
    )


class StartPreview(StrictModel):
    """A start as its form or its line holds it: the press it posts, and what that press costs."""

    press: StartCheckinPayload | MintCampaignPayload | None = Field(
        description="Posted as served; null where the start is refused (`refusal`)."
    )
    unsent: list[Said] = Field(default_factory=list, description="Each launch field the press leaves out, and why.")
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


def costs_text(costs: Sequence[float | str], panel: str | None = None) -> str:
    """A start's words, each root's bound in *costs* or why it has none: the first reason, else the bounds' sum; then
    an L4 start's estimate (`panel_estimate`)."""
    if reasons := [cost for cost in costs if isinstance(cost, str)]:
        said = f"Unpriced: {reasons[0]}."
    else:
        said = f"It costs at most {usd_text(sum(cost for cost in costs if not isinstance(cost, str)))}."
    return said if panel is None else f"{said} {panel}"


async def panel_estimate(plans: Sequence[CyclePlan], requested: Budget) -> str | None:
    """What an L4 start is expected to bill, no cap cutting it, its rounds walked whole: its inner runs at what one
    of this panel cost in the archive, else each at its seat's own geometry (`_seat_usd`); ``None`` for no panel."""
    session = plans[0].session
    if not isinstance(panel := session.backend_client.workload.experiment, ResolvedInnerPanel):
        return None
    ran = measured_cell_price(session.store, session.bank.dataset_hash, plans[0].pipeline_params)
    if ran is not None:
        search_usd = held_out_usd = ran.usd
        basis = "each at what such a run cost in the archive, replays included"
    else:
        by_seat: dict[bool, list[float]] = {True: [], False: []}
        said: set[str] = set()
        async with aclosing(seat_plans(session.store, panel)) as seats:
            async for seat, plan in seats:
                usd, bases = await _seat_usd(plan)
                if usd is None:
                    return f"Run whole, its panel is unpriced: no rate on file prices a cell of seat {seat.id}."
                by_seat[seat.held_out].append(usd)
                said |= bases
        search_usd, held_out_usd = (fmean(usds) if usds else 0.0 for usds in (by_seat[False], by_seat[True]))
        basis = ", ".join(sorted(said))
    usd, runs, open_ended = 0.0, 0, False
    for plan in plans:
        config, search = plan.cycle.config, len(plan.partition.search)
        budget, _ = declare_run_budget(config.optimization.budget, armed=Budget(), requested=requested)
        open_ended = open_ended or budget.rounds is None
        rounds = 1 if budget.rounds is None else budget.rounds
        walked = min(config.sp_budget_origin, search) * (1 + (config.origin_replicates or 0))
        walked += rounds * plan.session.optimizer.round_walk_cells_ceiling(search)
        graded = (_bench_passes(config, rounds) or 0) * len(plan.partition.bench)
        usd += walked * search_usd + graded * held_out_usd
        runs += walked + graded
    whole = "To its first round's end" if open_ended else "Run whole"
    return f"{whole}, its inner runs come to about {usd_text(usd)}: up to {runs} of them, {basis}."


async def _cell_bounds(plan: CyclePlan, rounds: int | None) -> tuple[SendBound | None, SendBound | None]:
    """The most a cell may cost on the prompt *plan* starts from, sized to its rows, and on one its *rounds* are yet to
    write, which has no size and so stands at the backend's own limit; with no round to write one, the first is both."""
    session, params = plan.session, plan.pipeline_params
    written = await cell_bound(session, sized(session, params, [*plan.partition.search, *plan.partition.bench]))
    return written, written if rounds == 0 else await cell_bound(session, params)


async def _seat_usd(plan: CyclePlan) -> tuple[float | None, set[str]]:
    """One inner run of a seat, its rounds walked whole and each adoption graded, with what priced it: a cell at the
    archive's price or the most it may cost (`_cell_bounds`), ``None`` where neither prices it."""
    session, config = plan.session, plan.cycle.config
    search, held_out, rounds = plan.partition.search, plan.partition.bench, config.optimization.budget.rounds
    assert rounds is not None, "a panel lays its seats' rounds (`InnerTasks.resolve_cells`)"
    origin = min(config.sp_budget_origin, len(search)) * (1 + (config.origin_replicates or 0)) + len(held_out)
    unwritten = rounds * (session.optimizer.round_walk_cells_ceiling(len(search)) + len(held_out))
    measured = measured_cell_price(session.store, session.bank.dataset_hash, plan.pipeline_params)
    if measured is not None:
        usd, said = (origin + unwritten) * measured.usd, {"a cell at the archive's price"}
    else:
        cell, later = await _cell_bounds(plan, rounds)
        if cell is None or cell.usd is None or later is None or later.usd is None:
            return None, set()
        usd = origin * cell.usd + unwritten * later.usd
        said = {"a cell the archive does not price at the most it may cost"}
    if session.bound_resolution.evaluator.sending:
        said |= {"graders' calls left out"}
    if (calls := optimizer_round_price(session.store, plan.treatment.digest)) is None:
        return usd, said | {"optimizer calls left out: no campaign here priced a round of them"}
    if calls.floor:
        said |= {"some optimizer calls unpriced"}
    return usd + rounds * calls.usd, said


def _bench_passes(config: CampaignConfig, rounds: int | None) -> int | None:
    """The most held-out passes *rounds* send: an origin no round follows is what it elects, so one grades both; under
    `every_adoption` one more a round, ``None`` where nothing bounds the rounds."""
    if config.bench_trigger == "manual":
        return 0
    if config.bench_trigger == "every_adoption":
        return None if rounds is None else 1 + rounds
    return 1 if rounds == 0 else 2


def _verify_cells(plan: CyclePlan, rounds: int | None) -> int | None:
    """The most cells the saturation verifies of *rounds* buy, one pass a round, since a rebased cycle counts its own
    (`held_out.py::verify_on_saturation`); ``None`` where nothing bounds the rounds."""
    if rounds is None:
        return None
    search = len(plan.partition.search)
    per_round = plan.session.optimizer.round_cells(search)
    return rounds * derive_verify_samples(round_cell_budget=per_round, rounds_unverified=rounds, unmeasured=search)


def capped_cost(purpose: Purpose, budget: Budget) -> float | str:
    """What *budget* alone bounds of a root fenced *purpose*: a search's whole bill, never a comparison's, whose
    held-out passes its budget leaves out (`campaign.py::ceiling_meter`)."""
    if budget.usd is None:
        return "it sets no dollar cap"
    return budget.usd if ceiling_meter(purpose) == "bill" else "its held-out passes are billed past its dollar cap"


async def start_cost(plan: CyclePlan, requested: Budget, *, framed: bool) -> float | str:
    """The most *plan* may bill on *requested*, or why nothing bounds it: its dollar cap, or its cells at the most one
    may cost, beside each pass past a comparison's cap: its held-out ones, its origin's replicates and its verifies."""
    config = plan.cycle.config
    budget, _ = declare_run_budget(config.optimization.budget, armed=Budget(), requested=requested)
    if isinstance(capped := capped_cost(plan.purpose, budget), float):
        return capped
    if budget.rounds != 0 and budget.usd is None:
        return capped
    if not framed:
        return "its dataset's task is framed first, by a call nothing bounds"
    passes, verified = _bench_passes(config, budget.rounds), _verify_cells(plan, budget.rounds)
    if passes is None or verified is None:
        return "it bounds no rounds, and a round may send a pass its dollar cap leaves out"
    if plan.session.bound_resolution.evaluator.sending:
        return "a model grades its answers, and nothing bounds a grader's call before the answer it reads is written"
    cell, elected = await _cell_bounds(plan, budget.rounds)
    if cell is None or cell.usd is None or elected is None or elected.usd is None:
        unpriced = () if elected is None else elected.unpriced
        return f"no rate on file prices {', '.join(unpriced)}" if unpriced else "its backend bounds no cell"
    origin, held_out = min(config.sp_budget_origin, len(plan.partition.search)), len(plan.partition.bench)
    searched = origin * cell.usd if budget.rounds == 0 or budget.usd is None else budget.usd
    of_origin = (config.origin_replicates or 0) * origin + min(passes, 1) * held_out
    of_elected = max(passes - 1, 0) * held_out + verified
    return searched + of_origin * cell.usd + of_elected * elected.usd


def price_roots(plans: Sequence[CyclePlan], requested: Budget, *, on: str | None) -> RootsPrice:
    """One start's named roots, each off its own plan and run to *requested*; *on* is the dataset a campaign can buy its
    first cell on, none for an upload no Start committed."""
    first, stores = plans[0], plans[0].session.store
    refused = refused_roots(stores, {plan.campaign for plan in plans if plan.campaign is not None})
    ended = {root.label: root for root in refused}
    optimizers = {held: optimizer_round_price(stores, held) for held in sorted({p.treatment.digest for p in plans})}
    roots = [
        _root_price(
            plan, requested, optimizers[plan.treatment.digest], ended_refused=ended.get(plan.label or ""), on=on
        )
        for plan in plans
    ]
    return RootsPrice(
        dataset_hash=first.session.bank.dataset_hash,
        search_rows=len(first.partition.search),
        bench_rows=len(first.partition.bench),
        optimizers=optimizers,
        cells_in_flight=first.session.backend_client.connector.max_cells_in_flight,
        roots=roots,
        usd=_in_turn(root.usd for root in roots),
        wall_clock_s=_in_turn(root.wall_clock_s for root in roots),
        serial_s=_in_turn(root.serial_s for root in roots),
    )


def _in_turn(figures: Iterable[float | None]) -> float | None:
    held = list(figures)
    return None if None in held else sum(s for s in held if s is not None)


def _root_price(
    plan: CyclePlan,
    requested: Budget,
    held: OptimizerRoundPrice | None,
    *,
    ended_refused: RefusedRoot | None,
    on: str | None,
) -> RootPrice:
    assert plan.label is not None, "a named root is planned under its label"
    session, config = plan.session, plan.cycle.config
    cell = measured_cell_price(session.store, session.bank.dataset_hash, plan.pipeline_params)
    if cell is None:
        raise OperatorInputError(
            f"no archive row prices a cell of {session.measured_dataset} on the models it runs, so there is no measured "
            "price to read. Buy one with a campaign's origin round, whose cells the archive files.",
            code="cell_unpriced",
            next_acts=() if on is None else (NextAct(kind=CommandKind.MINT_CAMPAIGN, field="dataset_name", value=on),),
        )
    budget, _ = declare_run_budget(config.optimization.budget, armed=Budget(), requested=requested)
    if (passes := _bench_passes(config, budget.rounds)) is None:
        raise OperatorInputError(
            "every adoption is graded on the held-out rows, and this budget bounds no round: name `rounds`.",
            code="budget_unbounded",
        )
    held_out = passes * len(plan.partition.bench)
    bought = _search_bought(
        budget,
        bench_usd=held_out * cell.usd if ceiling_meter(plan.purpose) == "bill" else 0.0,
        origin=min(config.sp_budget_origin, len(plan.partition.search)),
        per_round=None if held is None or held.cells is None else round(held.cells),
        cell_usd=cell.usd,
        optimizer_usd=0.0 if held is None else held.usd,
    )
    # Unmeasured: the rounds a dollar cap closes hang on the cells a round buys, which nothing measured.
    rounds, search_cells = (budget.rounds if budget.usd is None else None), None
    usd = wall_clock_s = serial_s = None
    if bought is not None:
        rounds, opened, search_cells = bought
        cells = search_cells + held_out
        calls_usd, calls_s = (0.0, 0.0) if held is None else (opened * held.usd, opened * held.seconds)
        usd = cells * cell.usd + calls_usd
        if cell.seconds is not None:
            wall_clock_s = cells * cell.seconds / session.backend_client.connector.max_cells_in_flight + calls_s
            serial_s = cells * cell.seconds + calls_s
    return RootPrice(
        label=plan.label,
        optimizer=session.bound_resolution.optimizer.name,
        treatment=plan.treatment.digest,
        cell=cell,
        rounds=rounds,
        rounds_basis="unmeasured" if usd is None else "measured",
        search_cells=search_cells,
        bench_cells=held_out,
        usd=usd,
        wall_clock_s=wall_clock_s,
        serial_s=serial_s,
        ended_refused=ended_refused,
    )


def _search_bought(
    budget: Budget, *, bench_usd: float, origin: int, per_round: int | None, cell_usd: float, optimizer_usd: float
) -> tuple[int, int, int] | None:
    """(rounds closed, rounds whose optimizer calls were sent, cells), or None where a round's
    cells were never measured (*per_round* None): `usd`, less the held-out passes it meters too (*bench_usd*), is the
    search's ceiling, so the round it runs out in is cut there. A refusal is the budget's."""
    if unread := sorted(axis for axis in ("tokens", "wall_clock_s") if getattr(budget, axis) is not None):
        raise OperatorInputError(
            f"this budget binds {', '.join(unread)}, which no cell price reads: bound it "
            "in `usd` or `rounds`, or price it by hand.",
            code="budget_unpriced",
        )
    cap, usd = budget.rounds, None if budget.usd is None else max(0.0, budget.usd - bench_usd)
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
