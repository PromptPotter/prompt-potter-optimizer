"""A planned head-to-head priced at $0: the archive's measured cell price and each arm's treatment's measured rounds,
read through the config each arm's mint declares, so the price and the mint cannot part; and the most a start may cost."""

import math
from collections.abc import Iterable, Mapping, Sequence
from typing import Literal
from typing import NamedTuple

from pydantic import Field, computed_field

from promptpotter.application.bench.held_out import derive_verify_samples, verify_due
from promptpotter.application.bench.line import line_launches
from promptpotter.application.command_reading import RefusedArm, refused_arms
from promptpotter.application.datasets.authored import RunnableDefinition
from promptpotter.application.initialization.mint import CyclePlan
from promptpotter.application.initialization.wiring import session_bank
from promptpotter.application.pipeline_resolve import (
    DraftSource,
    Resolution,
    ServedPipeline,
    campaign_admits,
    experiment_outside_run,
    merge_outside_run,
    served_pipeline,
    unrunnable_refusal,
)
from promptpotter.application.preflight import check_cap_funds_round, check_search_split_holds_round
from promptpotter.application.scoring.sample_measurement import cell_bound, measured_cell_price
from promptpotter.domain.bank import Bank
from promptpotter.domain.bench import partition_bank
from promptpotter.domain.campaign import Purpose, ceiling_meter
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import (
    HeadToHeadRequest,
    MintCampaignPayload,
    MintHeadToHeadPayload,
    StartCheckinPayload,
)
from promptpotter.domain.cycle_state import LINE_CELLS_BY_ROUND, LINE_SPEND
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.money_admit import declare_run_budget
from promptpotter.domain.money_text import bill_text, usd_text
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import Said
from promptpotter.domain.spend import Budget, CellPrice
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.treatment import Treatment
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


class ArmPrice(StrictModel):
    head_to_head_id: str = Field(description="The budget point's head-to-head this arm joins.")
    arm_key: str
    optimizer: str
    treatment: str = Field(description="Its selection's `Treatment.digest`, as its mint hashes it.")
    rounds: int | None = Field(description="Rounds closed after the origin; null where `usd` binds an unmeasured arm.")
    rounds_basis: Literal["measured", "unmeasured"] = Field(description="`unmeasured`: no round of it closed here.")
    search_cells: int | None = Field(
        description="Cells the point's `usd` buys this arm's search, the origin's in; null where unmeasured."
    )
    bench_cells: int = Field(description="The origin's and the selection's held-out passes.")
    usd: float | None = Field(
        description="Its cells at the cell price, plus its round price per round it opens; null where unmeasured."
    )
    wall_clock_s: float | None = Field(
        description="At `cells_in_flight`; null where unmeasured or no priced cell carried a timing."
    )
    serial_s: float | None = Field(description="One cell at a time; null as `wall_clock_s` is.")
    refused: str | None = Field(description="Its mint's refusal (`spend_cap_below_round`): it closes no round.")
    ended_refused: RefusedArm | None = Field(
        description="Asked before under this key and minted no campaign: the refusal its job ended on."
    )


class HeadToHeadPrice(StrictModel):
    """Every arm of every budget point, priced at what the archive says a cell of this bank costs."""

    heads: list[MintHeadToHeadPayload | StartCheckinPayload] = Field(
        description="Per budget point: dispatched, it mints its arms."
    )
    dataset_hash: str
    search_rows: int
    bench_rows: int
    cell: CellPrice
    optimizers: dict[str, OptimizerRoundPrice | None] = Field(description="By `Treatment.digest`; null: unpriced.")
    cells_in_flight: int = Field(description="`Connector.max_cells_in_flight`, which `wall_clock_s` is read at.")
    arms: list[ArmPrice]
    usd: float | None = Field(description="Null where any arm's is.")
    wall_clock_s: float | None = Field(description="Every arm minted after the last, in turn.")
    serial_s: float | None

    @computed_field(description="SERVED: `usd` in dollars, `≥` where an arm's is a floor; null beside it.")  # type: ignore[prop-decorator]
    @property
    def usd_text(self) -> str | None:
        floor = any(self.priced_on_floor(arm.treatment) for arm in self.arms)
        return None if self.usd is None else bill_text(self.usd, floor=floor)

    def priced_on_floor(self, treatment: str) -> bool:
        """*treatment*'s arms are priced on a round price that is a floor (`OptimizerRoundPrice.floor`)."""
        return (held := self.optimizers.get(treatment)) is not None and held.floor


_PRICED_CAMPAIGNS = 8


def arm_treatment(stores: Stores, res: Resolution) -> Treatment:
    """*res*'s selection as its mint hashes it into `Campaign.treatment` (`CyclePlan.treatment`)."""
    return res.optimizer.treatment(campaign_admits(res.cycle.config, res.chain), stores.block_packs, res.cycle.config)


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
        description="Posted as served: the launch as asked, or a draft's arms as one head-to-head on the launch's "
        "bound; null where the start is refused (`refusal`)."
    )
    unsent: list[Said] = Field(default_factory=list, description="Each launch field the press leaves out, and why.")
    costs: str | None = Field(
        default=None,
        description="SERVED: the most the press may cost, or why nothing bounds it; null beside `refusal`.",
    )
    price: HeadToHeadPrice | None = Field(
        default=None, description="A draft's arms priced; null with no arm or no priced cell."
    )
    unpriced: Refusal | None = Field(
        default=None,
        description="`cell_unpriced`: no archive row prices a cell of the press's arms, so the price is unknown and "
        "the press stands.",
    )
    refusal: Refusal | None = Field(default=None, description="The start's refusal as asked: no press is served.")


def costs_text(costs: Sequence[float | str]) -> str:
    """A start's words, each root's bound in *costs* or why it has none: the first reason, else the bounds' sum."""
    if reasons := [cost for cost in costs if isinstance(cost, str)]:
        return f"Unpriced: {reasons[0]}."
    return f"It costs at most {usd_text(sum(cost for cost in costs if not isinstance(cost, str)))}."


class _Passes(NamedTuple):
    """The cells a root's config sends beside its rounds' walks, the one list a start's bound reads; ``None``
    where nothing bounds the rounds that send them."""

    origin: int
    replicates: int
    origin_bench: int
    # The most each may be: every graded pick's held-out pass, and every saturation verify that may come due.
    elected_bench: int | None
    verified: int | None

    @classmethod
    def of(cls, plan: CyclePlan, rounds: int | None) -> _Passes:
        config, search = plan.cycle.config, len(plan.partition.search)
        held_out = 0 if config.bench_trigger == "manual" else len(plan.partition.bench)
        origin = min(config.sp_budget_origin, search)
        # An origin no round follows is what it elects, so one pass grades both.
        graded = rounds if config.bench_trigger == "every_adoption" or rounds == 0 else 1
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
            origin_bench=held_out,
            elected_bench=None if graded is None else graded * held_out,
            verified=verified,
        )


def capped_cost(purpose: Purpose, budget: Budget) -> float | str:
    """What *budget* alone bounds of a root fenced *purpose*: a search's whole bill, never a comparison's, whose
    held-out passes its budget leaves out (`campaign.py::ceiling_meter`)."""
    if budget.usd is None:
        return "it sets no dollar cap"
    return budget.usd if ceiling_meter(purpose) == "bill" else "its held-out passes are billed past its dollar cap"


async def start_cost(plan: CyclePlan, requested: Budget, *, framed: bool) -> float | str:
    """The most *plan* may bill on *requested*, or why nothing bounds it: its dollar cap, or its cells at the most one
    may cost, beside each pass past a comparison's cap: its held-out ones, its origin's replicates and its verifies."""
    budget, _ = declare_run_budget(plan.cycle.config.optimization.budget, armed=Budget(), requested=requested)
    if isinstance(capped := capped_cost(plan.purpose, budget), float):
        return capped
    if budget.rounds != 0 and budget.usd is None:
        return capped
    if not framed:
        return "its dataset's task is framed first, by a call nothing bounds"
    sent = _Passes.of(plan, budget.rounds)
    if sent.elected_bench is None or sent.verified is None:
        return "it bounds no rounds, and a round may send a pass its dollar cap leaves out"
    if plan.session.bound_resolution.evaluator.sending:
        return "a model grades its answers, and nothing bounds a grader's call before the answer it reads is written"
    cell = await cell_bound(plan.session, plan.pipeline_params)
    if cell is None or cell.usd is None:
        unpriced = () if cell is None else cell.unpriced
        return f"no rate on file prices {', '.join(unpriced)}" if unpriced else "its backend bounds no cell"
    searched = sent.origin * cell.usd if budget.rounds == 0 or budget.usd is None else budget.usd
    return searched + (sent.replicates + sent.origin_bench + sent.elected_bench + sent.verified) * cell.usd


async def dataset_price(stores: Stores, plan: HeadToHeadPlan, dataset: RunnableDefinition) -> HeadToHeadPrice:
    """*plan*'s heads over the stored *dataset* it names, its bank as a mint on it opens it."""
    source = DraftSource(dataset, dataset.owner, dataset.endpoint, {}, stores.root)
    experiment = experiment_outside_run(stores, dataset)
    served = await served_pipeline(stores, dataset.owner, endpoint=dataset.endpoint, experiment=experiment)
    bank, _ = await session_bank(stores, dataset, connector=dataset.owner, experiment=experiment)
    heads = plan.heads()
    merges = arm_resolutions(stores, heads, source, served, bank, name=plan.dataset_name)
    return price_head_to_head(stores, heads, merges, source, bank, name=plan.dataset_name)


def arm_resolutions(
    stores: Stores,
    heads: Sequence[MintHeadToHeadPayload | StartCheckinPayload],
    source: DraftSource,
    served: ServedPipeline,
    bank: Bank,
    *,
    name: str,
) -> list[Resolution]:
    """Each arm of *heads* as its mint lays it over the launch *source* a start reads (its
    connector, local pipeline and layers), in *heads*' order; run init's refusal of any is raised: nothing is priced
    that run init refuses. *name* is the dataset its mint holds."""
    merges = [
        merge_outside_run(stores, source.local, source.layers.over(arms.declared_optimization(arm)), served, bank=bank)
        for arms in map(_arms_of, heads)
        for arm in arms.arms
    ]
    # Asked of each arm, whose layers differ.
    for merge in merges:
        if (refused := unrunnable_refusal(merge, name, source.dataset)) is not None:
            raise refused
    return merges


def price_head_to_head(
    stores: Stores,
    heads: Sequence[MintHeadToHeadPayload | StartCheckinPayload],
    merges: Sequence[Resolution],
    source: DraftSource,
    bank: Bank,
    *,
    name: str,
) -> HeadToHeadPrice:
    """*heads* priced on their arms' *merges* (`arm_resolutions`) and *bank*."""
    # One act's arms lay only their optimizer over one environment: the first resolves what all run.
    config = merges[0].cycle.config
    partition = partition_bank(bank.samples, config.dataset_split, seed=config.run_seed)
    cell = measured_cell_price(stores, bank.dataset_hash, merges[0].params)
    if cell is None:
        # An upload names no dataset a campaign could be minted on yet.
        mint = NextAct(kind=CommandKind.MINT_CAMPAIGN, field="dataset_name", value=name)
        minted = () if source.dataset is None else (mint,)
        raise OperatorInputError(
            f"no archive row prices a cell of {name} on the models it runs, so there is no measured price "
            "to read. Buy one with a campaign's origin round, whose cells the archive files.",
            code="cell_unpriced",
            next_acts=minted,
        )
    armed = [(m, arm_treatment(stores, m).digest) for m in merges]
    return priced_head_to_head(
        heads,
        armed,
        dataset_hash=bank.dataset_hash,
        search=len(partition.search),
        bench=len(partition.bench),
        cell=cell,
        optimizers={d: optimizer_round_price(stores, d) for d in sorted({d for _, d in armed})},
        cells_in_flight=source.connector.max_cells_in_flight,
        refused=refused_arms(stores, {_arms_of(head).head_to_head_id for head in heads}),
    )


def _arms_of(head: MintHeadToHeadPayload | StartCheckinPayload) -> HeadToHeadRequest:
    """The arms *head* mints, dispatched: a draft's Start priced is one that starts arms."""
    assert head.head_to_head is not None, "a priced start names its arms"
    return head.head_to_head


def priced_head_to_head(
    heads: Sequence[MintHeadToHeadPayload | StartCheckinPayload],
    armed: Sequence[tuple[Resolution, str]],
    *,
    dataset_hash: str,
    search: int,
    bench: int,
    cell: CellPrice,
    optimizers: Mapping[str, OptimizerRoundPrice | None],
    cells_in_flight: int,
    refused: Sequence[RefusedArm] = (),
) -> HeadToHeadPrice:
    """*armed*: each arm resolved as its mint declares it (`mint.py::root_plans`), beside its
    treatment's digest (`arm_treatment`), in *heads*' order; *refused*: the arms of them asked before that minted
    no campaign (`command_reading.py::refused_arms`)."""
    ended = {(arm.head_to_head_id, arm.arm_key): arm for arm in refused}
    keyed = [(arms.head_to_head_id, arm.arm_key) for arms in map(_arms_of, heads) for arm in arms.arms]
    arms = [
        _arm_price(
            head_to_head_id,
            arm_key,
            res,
            treatment,
            search=search,
            bench=bench,
            cell=cell,
            optimizers=optimizers,
            cells_in_flight=cells_in_flight,
            ended_refused=ended.get((head_to_head_id, arm_key)),
        )
        for (head_to_head_id, arm_key), (res, treatment) in zip(keyed, armed, strict=True)
    ]
    return HeadToHeadPrice(
        heads=list(heads),
        dataset_hash=dataset_hash,
        search_rows=search,
        bench_rows=bench,
        cell=cell,
        optimizers=dict(optimizers),
        cells_in_flight=cells_in_flight,
        arms=arms,
        usd=_in_turn(arm.usd for arm in arms),
        wall_clock_s=_in_turn(arm.wall_clock_s for arm in arms),
        serial_s=_in_turn(arm.serial_s for arm in arms),
    )


def _in_turn(figures: Iterable[float | None]) -> float | None:
    held = list(figures)
    return None if None in held else sum(s for s in held if s is not None)


def _arm_price(
    head_to_head_id: str,
    arm_key: str,
    res: Resolution,
    treatment: str,
    *,
    search: int,
    bench: int,
    cell: CellPrice,
    optimizers: Mapping[str, OptimizerRoundPrice | None],
    cells_in_flight: int,
    ended_refused: RefusedArm | None,
) -> ArmPrice:
    if (unfit := check_search_split_holds_round(res, search)) is not None:
        raise OperatorInputError(unfit, code="search_split_holds_no_round")
    config, selected = res.cycle.config, res.optimizer
    budget, held = config.optimization.budget, optimizers[treatment]
    bought = _search_bought(
        budget,
        origin=min(config.sp_budget_origin, search),
        per_round=None if held is None or held.cells is None else round(held.cells),
        cell_usd=cell.usd,
        optimizer_usd=0.0 if held is None else held.usd,
    )
    refusal = check_cap_funds_round(res, budget.usd, search, None, cell.usd)
    # Unmeasured: a usd point's rounds hang on the cells a round buys, which nothing measured.
    rounds, search_cells = (budget.rounds if budget.usd is None else None), None
    usd = wall_clock_s = serial_s = None
    if bought is not None and held is not None:
        rounds, opened, search_cells = bought
        cells, calls_s = search_cells + 2 * bench, opened * held.seconds
        usd = cells * cell.usd + opened * held.usd
        if cell.seconds is not None:
            wall_clock_s = cells * cell.seconds / cells_in_flight + calls_s
            serial_s = cells * cell.seconds + calls_s
    return ArmPrice(
        head_to_head_id=head_to_head_id,
        arm_key=arm_key,
        optimizer=selected.name,
        treatment=treatment,
        rounds=rounds,
        rounds_basis="unmeasured" if usd is None else "measured",
        search_cells=search_cells,
        bench_cells=2 * bench,
        usd=usd,
        wall_clock_s=wall_clock_s,
        serial_s=serial_s,
        refused=None if refusal is None else refusal.title,
        ended_refused=ended_refused,
    )


def _search_bought(
    budget: Budget, *, origin: int, per_round: int | None, cell_usd: float, optimizer_usd: float
) -> tuple[int, int, int] | None:
    """(rounds closed, rounds whose optimizer calls were sent, cells), or None where a round's
    cells were never measured (*per_round* None): `usd` is read as the search-incurred ceiling a
    `compare` arm meters, so the round it runs out in is cut there. A refusal is the point's."""
    if unread := sorted(axis for axis in ("tokens", "wall_clock_s") if getattr(budget, axis) is not None):
        raise OperatorInputError(
            f"this budget point binds {', '.join(unread)}, which no cell price reads: bound it "
            "in `usd` or `rounds`, or price it by hand.",
            code="budget_unpriced",
        )
    cap = budget.rounds
    round_usd = None if per_round is None else per_round * cell_usd + optimizer_usd
    if budget.usd is None or (round_usd is not None and round_usd <= 0):
        if cap is None:
            raise OperatorInputError(
                "this budget point bounds no round: name `rounds`, or a `usd` a cell costs against.",
                code="budget_unbounded",
            )
        return None if per_round is None else (cap, cap, origin + cap * per_round)
    if per_round is None or round_usd is None:
        return None
    left = budget.usd - origin * cell_usd
    if left < 0:
        return 0, 0, math.floor(budget.usd / cell_usd)
    closed = math.floor(left / round_usd)
    if cap is not None and cap <= closed:
        return cap, cap, origin + cap * per_round
    left -= closed * round_usd
    # The meter refuses a send its ceiling cannot hold, so a round it cannot open costs nothing.
    if left < optimizer_usd:
        return closed, closed, origin + closed * per_round
    left -= optimizer_usd
    return closed, closed + 1, origin + closed * per_round + math.floor(left / cell_usd)
