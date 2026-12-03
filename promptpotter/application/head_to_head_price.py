"""A planned head-to-head priced at $0: the archive's measured cell price and each arm's treatment's
measured rounds, read through the config each arm's mint declares (`mint.py::arm_config`), so the
price and the mint cannot part."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from typing import Literal

from pydantic import Field

from promptpotter.application.bench.line import line_launches
from promptpotter.application.datasets.authored import ConfigLayers, dataset_experiment
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.initialization.wiring import session_bank
from promptpotter.application.pipeline_resolve import (
    Resolution,
    campaign_admits,
    merge_outside_run,
    served_pipeline,
)
from promptpotter.application.preflight import (
    check_cap_funds_round,
    check_search_split_holds_round,
)
from promptpotter.application.scoring.sample_measurement import measured_cell_price
from promptpotter.domain.bench import partition_bank
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import MintHeadToHeadPayload
from promptpotter.domain.cycle_state import LINE_CELLS_BY_ROUND, LINE_SPEND_BY_ROUND
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.spend import Budget, CellPrice
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError


class OptimizerRoundPrice(FrozenModel):
    """What one round of a treatment's own optimizer calls cost, over its newest campaigns here."""

    usd: float = Field(description="Mean optimizer USD incurred per round that called it.")
    seconds: float = Field(
        description="Mean optimizer call seconds per such round; calls sent together each count."
    )
    cells: float | None = Field(
        description="Mean cells bought (walked, no replay answering) per such round its line "
        "closed; null where none closed."
    )
    rounds: int = Field(description="Rounds the means are over.")
    campaigns: int = Field(description="Campaigns those rounds ran in.")


class ArmPrice(StrictModel):
    head_to_head_id: str = Field(description="The budget point's head-to-head this arm joins.")
    arm_key: str
    optimizer: str
    treatment: str = Field(
        description="Its selection's `Treatment.digest`, as its mint hashes it: the key its "
        "optimizer's round price is read by."
    )
    rounds: int | None = Field(
        description="Rounds closed after the origin: the point's `rounds`, or what its `usd` "
        "buys first; null where `usd` binds an unmeasured arm."
    )
    rounds_basis: Literal["measured", "unmeasured"] = Field(
        description="Whether a round's cells are its treatment's measured `cells`, or unknown "
        "because no round of it has closed here."
    )
    search_cells: int | None = Field(
        description="Cells the search measures, the origin's included: what the point's `usd`, the "
        "one axis a head-to-head holds equal (`Budget`), buys this arm, so it differs by arm; "
        "null where the arm is unmeasured."
    )
    bench_cells: int = Field(description="The origin's and the selection's held-out passes.")
    usd: float | None = Field(
        description="Search and bench at the measured cell price, plus its treatment's measured "
        "round price for every round it opens; null where the arm is unmeasured."
    )
    wall_clock_s: float | None = Field(
        description="At `cells_in_flight`; null where the arm is unmeasured or no priced cell "
        "carried a timing."
    )
    serial_s: float | None = Field(description="One cell at a time; null as `wall_clock_s` is.")
    refused: str | None = Field(
        description="What this arm's mint refuses (`spend_cap_below_round`): its budget closes no "
        "round."
    )


class HeadToHeadPrice(StrictModel):
    """Every arm of every budget point, priced at what the archive says a cell of this bank costs."""

    heads: list[MintHeadToHeadPayload] = Field(
        description="One per budget point: dispatched as `head-to-head`, it mints the arms priced."
    )
    dataset_hash: str
    search_rows: int
    bench_rows: int
    cell: CellPrice
    optimizers: dict[str, OptimizerRoundPrice | None] = Field(
        description="By `Treatment.digest`; null where no campaign of that treatment here called "
        "its optimizer in a round, so its arms are unpriced."
    )
    cells_in_flight: int = Field(
        description="The connector's ceiling (`Connector.max_cells_in_flight`) `wall_clock_s` is "
        "read at."
    )
    arms: list[ArmPrice]
    usd: float | None = Field(description="Null where any arm's is.")
    wall_clock_s: float | None = Field(description="Every arm minted after the last, in turn.")
    serial_s: float | None


_PRICED_CAMPAIGNS = 8


def arm_treatment(stores: Stores, res: Resolution) -> Treatment:
    """*res*'s selection as its mint hashes it into `Campaign.treatment` (`CyclePlan.treatment`)."""
    return res.optimizer.treatment(campaign_admits(res.cycle.config, res.chain), stores.block_packs)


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
    bought: list[int] = []
    for campaign in ran[:_PRICED_CAMPAIGNS]:
        by_round = stores.campaigns.read(campaign.root_hop, LINE_SPEND_BY_ROUND)
        # The origin opens no round: what its init sent is no round's price.
        paid = {
            n: spent
            for n, rollup in by_round.items()
            if n > 0 and (spent := rollup.by_kind["optimizer"].incurred_usd) > 0
        }
        if not paid:
            continue
        closed = stores.campaigns.read(campaign.root_hop, LINE_CELLS_BY_ROUND)
        bought += [closed[n] for n in paid if n in closed]
        usd += sum(paid.values())
        rounds += len(paid)
        campaigns += 1
        seconds += sum(
            sum(launch.clock.worked_s.get("optimizer", {}).values())
            for launch in line_launches(stores, campaign)
        )
    if not rounds:
        return None
    return OptimizerRoundPrice(
        usd=usd / rounds,
        seconds=seconds / rounds,
        cells=sum(bought) / len(bought) if bought else None,
        rounds=rounds,
        campaigns=campaigns,
    )


async def price_head_to_head(stores: Stores, plan: HeadToHeadPlan) -> HeadToHeadPrice:
    heads = plan.heads()
    dataset = offered_dataset(stores, plan.dataset_name)
    connector = dataset.owner
    panel = dataset_experiment(stores, dataset, connector)
    experiment = None if panel is None else panel.experiment
    served = await served_pipeline(
        stores, connector, endpoint=dataset.endpoint, experiment=experiment
    )
    bank, _ = await session_bank(stores, dataset, connector=connector, experiment=experiment)
    layers = ConfigLayers.of(dataset, None)
    # Each arm's as its mint lays it (`mint.py::arm_config`), in *heads*' order.
    merges = [
        merge_outside_run(
            stores,
            dataset.pipeline,
            layers.over(head.head_to_head.declared_optimization(arm)),
            served,
            bank=bank,
        )
        for head in heads
        for arm in head.head_to_head.arms
    ]
    # Every arm runs one environment (`Group.shared`): the first resolves what all run.
    config = merges[0].cycle.config
    partition = partition_bank(bank.samples, config.dataset_split, seed=config.run_seed)
    cell = measured_cell_price(stores, bank.dataset_hash, merges[0].params)
    if cell is None:
        raise OperatorInputError(
            f"no archive row prices a cell of {plan.dataset_name} on the models it runs, so "
            "there is no measured price to read. Buy one with a campaign's origin round, whose "
            "cells the archive files.",
            code="cell_unpriced",
            next_acts=(
                NextAct(
                    kind=CommandKind.MINT_CAMPAIGN, field="dataset_name", value=plan.dataset_name
                ),
            ),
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
        cells_in_flight=connector.max_cells_in_flight,
    )


def priced_head_to_head(
    heads: Sequence[MintHeadToHeadPayload],
    armed: Sequence[tuple[Resolution, str]],
    *,
    dataset_hash: str,
    search: int,
    bench: int,
    cell: CellPrice,
    optimizers: Mapping[str, OptimizerRoundPrice | None],
    cells_in_flight: int,
) -> HeadToHeadPrice:
    """*armed*: each arm resolved as its mint declares it (`mint.py::arm_config`), beside its
    treatment's digest (`arm_treatment`), in *heads*' order."""
    keyed = [
        (head.head_to_head.head_to_head_id, arm.arm_key)
        for head in heads
        for arm in head.head_to_head.arms
    ]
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
    )


def _search_bought(
    budget: Budget, *, origin: int, per_round: int | None, cell_usd: float, optimizer_usd: float
) -> tuple[int, int, int] | None:
    """(rounds closed, rounds whose optimizer calls were sent, cells), or None where a round's
    cells were never measured (*per_round* None): `usd` is read as the search-incurred ceiling a
    `compare` arm meters, so the round it runs out in is cut there. A refusal is the point's."""
    if unread := sorted(
        axis for axis in ("tokens", "wall_clock_s") if getattr(budget, axis) is not None
    ):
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
                "this budget point bounds no round: name `rounds`, or a `usd` a cell costs "
                "against.",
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
