"""LEVI (arXiv 2605.09764): its node members."""

import math
import random
from collections.abc import Mapping, Sequence
from typing import Annotated, ClassVar

import numpy as np
from pydantic import Field, model_validator

from promptpotter.application import optimizer_contract
from promptpotter.application.intelligence.rasch import logistic
from promptpotter.application.optimizer_contract import (
    Calls,
    Children,
    ClosingRound,
    CycleRead,
    ElectsOnKnobs,
    Lineage,
    MeasuredRound,
    NodeContext,
    Proposals,
    Ranking,
    Replay,
    RewriteKnobs,
    RoundSamples,
    SelectedOptimizer,
    Target,
)
from promptpotter.application.optimizers.fence import UntrustedText, fence_untrusted
from promptpotter.application.optimizers.rewrite import Rewrite, shown, task_description
from promptpotter.application.optimizers.round_values import mean_on, round_samples, stat_fact
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.domain.arms import Proposal
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.evaluator import PartText
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.optimizer_state import StatePart, StateSlice
from promptpotter.domain.paired_reading import ArmKey, Estimate, level_said
from promptpotter.domain.pipeline_schema import INITIAL_POPULATION, NodeKind
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import OptimizerFact, walked_labels
from promptpotter.domain.scoring import CellSheet, GradedCell, GradedParts
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.statistics import greedy_column_subset


class DescriptorStats(StrictModel):
    """Welford's running count, mean and squared-deviation sum per descriptor dimension."""

    count: int
    mean: list[float]
    m2: list[float]


class LeviCalibration(StrictModel):
    # Sample keys, in the order every later round walks them.
    proxy: list[str]
    centroids: list[list[float]]
    stats: DescriptorStats


class LeviElite(StrictModel):
    """Holds an id, never the individual, which is one of the population the run carries."""

    cell: int
    score: float
    # The round whose rows MEASURED it, where its feedback is read back from.
    round: int
    individual_id: str


class DescriptorCalibration(StateSlice, kind="descriptor_calibration"):
    # ``None`` on the origin's document: round 1 is the calibration round that sets it.
    calibration: LeviCalibration | None = None


class EliteArchive(StateSlice, kind="elite_archive"):
    """One elite per occupied descriptor cell."""

    elites: list[LeviElite] = Field(default_factory=list)


def _prompt(ctx: NodeContext, individual: OptSearchPoint) -> str:
    node = ctx.read(Target).prompt_node
    return f"--- PROMPT START ---\n{shown(ctx, individual, node)}\n--- PROMPT END ---"


def _score(ctx: NodeContext, score: float) -> str:
    """An elite's level, on the part the archive ranks by."""
    part = ctx.knobs(MapElitesKnobs).elects_on
    unit = ctx.read(Target).graded(()).evaluator.parts[part].unit
    return level_said(part, Estimate.unbanded(score, n=None, unit=unit))


PARADIGM_SHIFT_FILLS = frozenset({"problem_description", "representatives"})


def paradigm_shift_prompt(ctx: NodeContext, shown: Sequence[tuple[OptSearchPoint, float | None]]) -> str:
    """E.7; a calibration-round seed is shown unscored, none being measured."""
    blocks = [
        f"### Representative {n}"
        + ("" if score is None else f" (score: {_score(ctx, score)})")
        + f"\n{_prompt(ctx, individual)}"
        for n, (individual, score) in enumerate(shown, start=1)
    ]
    return (
        ctx.read(Calls)
        .prompt()
        .compile_prompt(
            problem_description=task_description(ctx, ctx.read(Target).prompt_node), representatives="\n\n".join(blocks)
        )
    )


def _failure(i: int, cell: GradedCell, rows: CellSheet) -> str:
    """E19a: a miss told as a wrong answer only where the fitness reads a cell right at 1 and wrong at 0; elsewhere
    its input, the label it was graded against (none where a verifier graded), its reply and its score."""
    facts = cell.facts
    if rows.reads_right:
        return f"### Failure {i}\nInput: {facts.query}\nExpected: {facts.ground_truth}\nGot: {facts.predicted}"
    truth = [] if facts.verifier_graded or not facts.ground_truth else [f"Ground truth: {facts.ground_truth}"]
    lines = [f"### Failure {i}", f"Input: {facts.query}", *truth, f"Got: {facts.predicted}"]
    fitness = rows.part("fitness")
    held = Estimate.unbanded(cell.value(fitness), n=None, unit=rows.evaluator.role("fitness").unit)
    return "\n".join([*lines, f"Score: {level_said(fitness, held)}"])


def _failures(rows: CellSheet, knobs: LeviRefineKnobs, rng: random.Random) -> str:
    fitness = rows.part("fitness")
    failed = [r for r in rows if r.scored(fitness) and r.value(fitness) < knobs.failure_below]
    picked = rng.sample(failed, min(knobs.feedback_failures, len(failed)))
    if not picked:
        return ""
    traces = "\n\n".join(_failure(i, cell, rows) for i, cell in enumerate(picked, start=1))
    return f"## Failures\n{fence_untrusted(UntrustedText(traces))}\n\n"


def _inspirations(ctx: NodeContext, inspirations: Sequence[tuple[OptSearchPoint, float]]) -> str:
    return "".join(
        f"## Inspiration\nScore: {_score(ctx, score)}\n{_prompt(ctx, individual)}\n\n"
        for individual, score in inspirations
    )


class ProxyCssKnobs(StrictModel):
    discovery: Annotated[int, Knob(Estimand.SELECTION)] = Field(
        ge=1,
        description="The discovery set: the search-split cells, first in bank order, the "
        "calibration round scores every calibration prompt on and the proxy is chosen among.",
    )
    size: Annotated[int, Knob(Estimand.SELECTION)] = Field(
        ge=1,
        description="K_proxy: the discovery-set cells every round after calibration scores its "
        "arms on, chosen once from the calibration prompts' rows.",
    )
    rank_weight: Annotated[float, Knob(Estimand.SELECTION)] = Field(
        ge=0.0,
        description="r: the weight on rank faithfulness — the share of calibration-prompt pairs "
        "the proxy orders as the discovery set does.",
    )
    separation_weight: Annotated[float, Knob(Estimand.SELECTION)] = Field(
        ge=0.0,
        description="s: the weight on separation — how widely the calibration prompts' scores "
        "spread on the chosen cells.",
    )
    redundancy_weight: Annotated[float, Knob(Estimand.SELECTION)] = Field(
        ge=0.0, description="c: the penalty on redundancy — a cell's mean |Pearson r| with the cells already chosen."
    )

    @model_validator(mode="after")
    def _proxy_fits_discovery(self) -> ProxyCssKnobs:
        if self.size > self.discovery:
            raise ValueError("proxy_css: size must be at most discovery, the set it is chosen from")
        return self


def choose_proxy(
    knobs: ProxyCssKnobs, rows_by_arm: Mapping[ArmKey, CellSheet], order: list[str], elects_on: str
) -> list[str]:
    part = compile_expression(elects_on, source="map_elites.elects_on")
    graded = [part.cells(rows) for rows in rows_by_arm.values()]
    cells = [key for key in order if all(key in g for g in graded)]
    if not cells:
        raise ValueError("LEVI's calibration round graded no cell for every calibration prompt")
    picked = greedy_column_subset(
        [[g[c] for c in cells] for g in graded],
        knobs.size,
        rank_weight=knobs.rank_weight,
        separation_weight=knobs.separation_weight,
        redundancy_weight=knobs.redundancy_weight,
    )
    return [cells[j] for j in sorted(picked)]


class ProxySelected(Replayed, ProxyCssKnobs, kind="proxy_selected"):
    """The knobs the proxy was chosen under ride flat beside the calibration they read."""

    calibration_ids: list[ArmKey]
    order: list[str]
    # The campaign part each calibration prompt's cells are read on (`map_elites.elects_on`).
    elects_on: str

    def choose(self, rows_by_arm: Mapping[ArmKey, CellSheet]) -> list[str]:
        return choose_proxy(self, rows_by_arm, self.order, self.elects_on)

    def replay(self, ctx: ReplayContext) -> list[str]:
        return self.choose({cid: ctx.round_data.sheet_of(cid) for cid in self.calibration_ids})


class ProxyCss(optimizer_contract.Sampler):
    """The same cells in the same order every round, resume and fork."""

    name: str = "proxy_css"
    kind: ClassVar[NodeKind] = NodeKind.SAMPLER
    knobs: ClassVar[type[StrictModel]] = ProxyCssKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({DescriptorCalibration})
    size_knob: ClassVar[str | None] = None

    def drawn(self, knobs: ProxyCssKnobs, search: int, pipeline: str) -> optimizer_contract.DrawSize:
        # The proxy is chosen among the discovery set, which the search split must hold whole.
        if knobs.discovery > search:
            return optimizer_contract.DrawSize(cells=0, block_size=0)
        cells = knobs.discovery if pipeline == INITIAL_POPULATION else knobs.size
        return optimizer_contract.DrawSize(cells=cells, block_size=cells)

    def draw(self, ctx: NodeContext, pool: list[Sample]) -> RoundSamples:
        calibration = ctx.slice(DescriptorCalibration).calibration
        if calibration is None:
            knobs = ctx.knobs(ProxyCssKnobs)
            if knobs.discovery > len(pool):
                raise ValueError(
                    f"proxy_css: a discovery set of {knobs.discovery} cells needs a search split "
                    f"that large, and this one holds {len(pool)}"
                )
            return round_samples(pool[: knobs.discovery], knobs.discovery)
        by_key = {s.key: s for s in pool}
        if missing := [key for key in calibration.proxy if key not in by_key]:
            raise ValueError(f"proxy_css: {len(missing)} proxy cells left the search split")
        return round_samples([by_key[key] for key in calibration.proxy], len(calibration.proxy))


def _lloyd(points: np.ndarray, k: int, rng: np.random.Generator, iterations: int) -> tuple[np.ndarray, np.ndarray]:
    """A cluster left empty keeps its centre."""
    centres = points[rng.choice(len(points), size=k, replace=False)].copy()
    labels = np.full(len(points), -1)
    for _ in range(iterations):
        distances = ((points[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
        moved = distances.argmin(axis=1)
        if np.array_equal(moved, labels):
            break
        labels = moved
        for c in range(k):
            if (members := points[labels == c]).size:
                centres[c] = members.mean(axis=0)
    return centres, labels


def _generator(ctx: NodeContext) -> np.random.Generator:
    return np.random.default_rng(ctx.read(Replay).rng().getrandbits(64))


def _welford(stats: DescriptorStats, x: Sequence[float]) -> DescriptorStats:
    count = stats.count + 1
    mean, m2 = list(stats.mean), list(stats.m2)
    for d, value in enumerate(x):
        delta = value - mean[d]
        mean[d] += delta / count
        m2[d] += delta * (value - mean[d])
    return DescriptorStats(count=count, mean=mean, m2=m2)


def _normalized(stats: DescriptorStats, x: Sequence[float]) -> list[float]:
    out = []
    for d, value in enumerate(x):
        sd = math.sqrt(stats.m2[d] / stats.count)
        z = (value - stats.mean[d]) / sd if sd > 0.0 else 0.0
        out.append(logistic(z))
    return out


def _nearest(centroids: Sequence[Sequence[float]], x: Sequence[float]) -> int:
    return int(((np.asarray(centroids) - np.asarray(x)) ** 2).sum(axis=1).argmin())


class MapElitesKnobs(ElectsOnKnobs):
    centroids: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="The Voronoi cells the archive partitions descriptor space into; each keeps "
        "only the best individual mapped to it.",
    )
    cvt_samples: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="The uniform draws inside the calibration prompts' descriptor bounds that "
        "k-means places the centroids among; at least `centroids`.",
    )
    descriptors: Annotated[
        list[str], Knob(Estimand.SEARCH), PartText(scopes=frozenset({"cell", "rows"}), answers="number")
    ] = Field(
        min_length=1,
        description="Texts of the campaign's evaluator that place an arm in the archive: a text over the arm's rows "
        "gives one coordinate (`average(target_prompt_chars)`, its scored prompt's length), a text of one number per "
        "cell one per proxy cell (`objective`, its score profile). An arm any coordinate is absent for is not placed.",
    )
    lloyd_iterations: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="The most Lloyd steps a k-means runs, the centroids' and the paradigm "
        "shift's clusters alike, short of converging.",
    )

    @model_validator(mode="after")
    def _draws_cover_centroids(self) -> MapElitesKnobs:
        # Checked where the manifest resolves, before the calibration round is paid.
        if self.cvt_samples < self.centroids:
            raise ValueError("map_elites: cvt_samples must be at least centroids")
        return self


def _coordinates(rows: CellSheet, proxy: Sequence[str], descriptors: Sequence[str]) -> list[float] | None:
    """E19: each descriptor text's coordinates on an arm's *rows*, a text over rows one, a text per cell one per
    *proxy* cell; ``None`` where any is absent, so the arm is not placed."""
    out: list[float] = []
    for text in descriptors:
        compiled = compile_expression(text, source="map_elites.descriptors")
        if compiled.reads_rows:
            if (value := compiled.read(rows).value) is None:
                return None
            out.append(value)
            continue
        held = compiled.cells(rows)
        if any(cell not in held for cell in proxy):
            return None
        out.extend(held[cell] for cell in proxy)
    return out


def _calibrate(
    ctx: NodeContext, offered: list[tuple[ArmKey, OptSearchPoint, CellSheet]], order: list[str]
) -> LeviCalibration:
    """Alg. 1 lines 8-14."""
    knobs = ctx.knobs(MapElitesKnobs)
    rows_by_arm = {key: rows for key, _, rows in offered}
    inputs = ProxySelected(
        calibration_ids=list(rows_by_arm),
        order=order,
        elects_on=knobs.elects_on,
        **ctx.knobs(ProxyCssKnobs).model_dump(),
    )
    proxy = ctx.read(Replay).decide(inputs, inputs.choose(rows_by_arm))
    placed = [d for _, _, rows in offered if (d := _coordinates(rows, proxy, knobs.descriptors)) is not None]
    if not placed:
        raise ValueError("LEVI's calibration round placed no calibration prompt on the proxy")
    stats = DescriptorStats(count=0, mean=[0.0] * len(placed[0]), m2=[0.0] * len(placed[0]))
    for d in placed:
        stats = _welford(stats, d)
    seen = np.asarray([_normalized(stats, d) for d in placed])
    if knobs.centroids > 1 and (seen.min(axis=0) == seen.max(axis=0)).all():
        raise ValueError(
            f"LEVI's calibration placed {len(placed)} prompt(s) on one descriptor point: every "
            "centroid would land there and the archive hold one cell"
        )
    rng = _generator(ctx)
    draws = rng.uniform(seen.min(axis=0), seen.max(axis=0), size=(knobs.cvt_samples, seen.shape[1]))
    centres, _ = _lloyd(draws, knobs.centroids, rng, knobs.lloyd_iterations)
    return LeviCalibration(proxy=proxy, centroids=centres.tolist(), stats=stats)


class MapElites(optimizer_contract.RankingSelector):
    name: str = "map_elites"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR
    knobs: ClassVar[type[StrictModel]] = MapElitesKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({DescriptorCalibration, EliteArchive})
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({DescriptorCalibration, EliteArchive})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Replay})
    consults: ClassVar[frozenset[type]] = frozenset({ProxyCss})

    def elects_on(self, selected: SelectedOptimizer, _graded: GradedParts) -> str:
        return selected.knobs_of(self.name, MapElitesKnobs).elects_on

    def round_facts(self, _selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        state = closing.round.closed_state
        if (calibration := state.slice(DescriptorCalibration).calibration) is None:
            return []
        elites, k = len(state.slice(EliteArchive).elites), len(calibration.proxy)
        return [
            stat_fact("archive", "Archive", f"{elites} of {len(calibration.centroids)} cells", elites),
            stat_fact("proxy", "Proxy K", str(k), k),
        ]

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking:
        knobs = ctx.knobs(MapElitesKnobs)
        offered = [(key, measured.arms[key].individual, measured.rows[key]) for key in measured.electable]
        calibration = ctx.slice(DescriptorCalibration).calibration
        if calibration is None:
            # The origin is the fifth calibration prompt (App. A).
            parent = measured.adopted
            offered.insert(0, (parent.key, parent.individual, parent.rows))
            order = [cell.key for cell in measured.adopted.rows]
            calibration = _calibrate(ctx, offered, order)
        stats = calibration.stats
        elites = {e.cell: e for e in ctx.slice(EliteArchive).elites}
        placed = kept = 0
        arms = set(measured.arms)
        placed_scores: dict[ArmKey, float] = {}
        part = compile_expression(knobs.elects_on, source="map_elites.elects_on")
        # Alg. 2's TRYINSERT, in walk order.
        for key, ind, rows in offered:
            graded = part.cells(rows)
            x = _coordinates(rows, calibration.proxy, knobs.descriptors)
            if x is None or any(c not in graded for c in calibration.proxy):
                continue
            placed += 1
            stats = _welford(stats, x)
            cell = _nearest(calibration.centroids, _normalized(stats, x))
            score = mean_on(graded, calibration.proxy)
            if key in arms:
                placed_scores[key] = score
            if cell not in elites or score > elites[cell].score:
                kept += 1
                elites[cell] = LeviElite(cell=cell, score=score, round=ctx.round_num, individual_id=ind.id)
        calibration = calibration.model_copy(update={"stats": stats})
        archive = sorted(elites.values(), key=lambda e: e.cell)
        lineage = ctx.read(Lineage)
        held = {ind.id: ind for ind in (*lineage.population, *(ind for _, ind, _ in offered))}
        # An individual holding two cells stands on its better.
        standing: dict[ArmKey, float] = {}
        for e in archive:
            at = ArmKey(e.individual_id)
            standing[at] = max(e.score, standing.get(at, e.score))
        ctx.put(DescriptorCalibration(calibration=calibration))
        ctx.put(EliteArchive(elites=archive))
        return Ranking(standing=standing, arms=placed_scores, ranked=[held[cid] for cid in standing])


class LeviParadigmShiftKnobs(RewriteKnobs):
    interval: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="One paradigm shift every this many evaluations: each round after calibration "
        "is one paradigm shift and `interval - 1` refinements.",
    )
    n_clusters: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="k: the clusters k-means cuts the occupied cells into; each hands its best "
        "elite to the paradigm shift as a representative.",
    )


class LeviSeedKnobs(RewriteKnobs):
    n_diverse_seeds: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1, description="The seeds the calibration round asks for, each shown every prompt before it."
    )


class LeviSeed(Rewrite):
    """The seed pass `M_l.DIVERSESEED` (Alg. 1): the calibration round's arms."""

    name = "levi_seed"
    proposes: ClassVar[optimizer_contract.Proposing] = "opens"
    fills: ClassVar[frozenset[str]] = PARADIGM_SHIFT_FILLS
    knobs: ClassVar[type[StrictModel]] = LeviSeedKnobs

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.knobs_of(self.name, LeviSeedKnobs).n_diverse_seeds

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        origin = ctx.read(Lineage).origin
        node, calls = ctx.read(Target).prompt_node, ctx.read(Calls)
        shown: list[tuple[OptSearchPoint, float | None]] = [(origin, None)]
        seeds: list[Proposal] = []
        for i in range(ctx.knobs(LeviSeedKnobs).n_diverse_seeds):
            raw = await calls.ask(paradigm_shift_prompt(ctx, shown), i)
            proposal = self.child(ctx, node, [origin], raw, f"diverse seed {i + 1}")
            seeds.append(proposal)
            if not proposal.validation_failures:
                shown.append((proposal.individual, None))
        return optimizer_contract.Proposals(seeds)


class LeviParadigmShift(Rewrite):
    """The large model's route (§3.2, App. F)."""

    name = "levi_paradigm_shift"
    proposes: ClassVar[optimizer_contract.Proposing] = "adds"
    fills: ClassVar[frozenset[str]] = PARADIGM_SHIFT_FILLS
    knobs: ClassVar[type[StrictModel]] = LeviParadigmShiftKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({DescriptorCalibration, EliteArchive})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Calls, Children, Lineage, Replay, Target})
    consults: ClassVar[frozenset[type]] = frozenset({MapElites})

    def arms(self, _selected: SelectedOptimizer) -> int:
        return 1

    def round_facts(self, _selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        if closing.round.closed_state.slice(DescriptorCalibration).calibration is None:
            return []
        # Calibration is round 1, and every round after it runs one paradigm shift.
        shifts = closing.round.round - 1
        return [stat_fact("paradigm_shifts", "Paradigm shifts", str(shifts), shifts)]

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        n_clusters = ctx.knobs(LeviParadigmShiftKnobs).n_clusters
        shift = await self._shift(ctx, n_clusters, len(proposals.proposals))
        return optimizer_contract.Proposals([*proposals.proposals, shift])

    async def _shift(self, ctx: NodeContext, n_clusters: int, idx: int) -> Proposal:
        calibration = ctx.slice(DescriptorCalibration).calibration
        if calibration is None:
            raise ValueError("levi_paradigm_shift: no calibration stands, so no elite to shift from")
        elites = ctx.slice(EliteArchive).elites
        centroids = np.asarray(calibration.centroids)
        occupied = np.asarray([centroids[e.cell] for e in elites])
        k = min(n_clusters, len(elites))
        _, labels = _lloyd(occupied, k, _generator(ctx), ctx.knobs(MapElitesKnobs).lloyd_iterations)
        clusters: dict[int, list[LeviElite]] = {}
        for elite, label in zip(elites, labels.tolist(), strict=True):
            clusters.setdefault(label, []).append(elite)
        representatives = sorted(
            (max(members, key=lambda e: e.score) for members in clusters.values()), key=lambda e: -e.score
        )
        held = {ind.id: ind for ind in ctx.read(Lineage).population}
        regions = [held[e.individual_id] for e in representatives]
        prompt = paradigm_shift_prompt(ctx, [(ind, e.score) for ind, e in zip(regions, representatives, strict=True)])
        return self.child(
            ctx,
            ctx.read(Target).prompt_node,
            regions,
            await ctx.read(Calls).ask(prompt, idx),
            f"paradigm shift from {len(representatives)} regions",
        )


class LeviRefineKnobs(RewriteKnobs):
    sampler_temperatures: Annotated[list[float], Knob(Estimand.SEARCH)] = Field(
        min_length=1,
        description="T: the softmax temperatures a refinement's parent is drawn from the elites "
        "under, exp(score / T), one picked uniformly per call — lower favours the best.",
    )
    n_inspirations: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0, description="Other elites a refinement is shown beside its parent."
    )
    inspiration_drop: Annotated[float, Knob(Estimand.SEARCH)] = Field(
        ge=0.0, le=1.0, description="How often a refinement is shown no inspiration at all."
    )
    feedback_failures: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0, description="The parent's failed proxy cells a refinement is shown, drawn at random."
    )
    failure_below: Annotated[float, Knob(Estimand.SEARCH)] = Field(
        gt=0.0,
        le=1.0,
        description="A proxy cell the parent scored under this fitness is a failure a refinement may be shown.",
    )


def _softmax_pick(elites: Sequence[LeviElite], temperature: float, rng: random.Random) -> LeviElite:
    top = max(e.score for e in elites)
    weights = [math.exp((e.score - top) / temperature) for e in elites]
    return rng.choices(list(elites), weights=weights)[0]


class LeviRefine(Rewrite):
    """The small model's route (§3.2, Alg. 2 lines 9-10)."""

    name = "levi_refine"
    proposes: ClassVar[optimizer_contract.Proposing] = "opens"
    fills: ClassVar[frozenset[str]] = frozenset(
        {"problem_description", "parent_score", "parent_prompt", "feedback_section", "inspirations_section"}
    )
    knobs: ClassVar[type[StrictModel]] = LeviRefineKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({DescriptorCalibration, EliteArchive})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Calls, Children, Lineage, Replay, Target})
    consults: ClassVar[frozenset[type]] = frozenset({LeviParadigmShift, MapElites})

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.reached_knobs(self, LeviParadigmShiftKnobs).interval - 1

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        if (calibration := ctx.slice(DescriptorCalibration).calibration) is None:
            raise ValueError("levi_refine: no calibration stands, so no elite to refine")
        proxy, elites = set(calibration.proxy), ctx.slice(EliteArchive).elites
        shift = ctx.knobs(LeviParadigmShiftKnobs)
        asked = [self._refinement(ctx, proxy, elites, i) for i in range(shift.interval - 1)]
        replies = await ctx.read(Calls).ask_each({i: p for i, (_, p) in enumerate(asked)})
        node, labels = ctx.read(Target).prompt_node, walked_labels(ctx.read(Lineage).rounds)
        return optimizer_contract.Proposals(
            [
                self.child(ctx, node, [parent], raw, f"refine {labels[parent.id]}")
                for (parent, _), raw in zip(asked, replies, strict=True)
            ]
        )

    def _refinement(
        self, ctx: NodeContext, proxy: set[str], elites: Sequence[LeviElite], idx: int
    ) -> tuple[OptSearchPoint, str]:
        knobs = ctx.knobs(LeviRefineKnobs)
        rng = ctx.read(Replay).rng(f":{idx}")
        parent = _softmax_pick(elites, rng.choice(knobs.sampler_temperatures), rng)
        others = [e for e in elites if e is not parent]
        inspirations = (
            [] if rng.random() < knobs.inspiration_drop else rng.sample(others, min(knobs.n_inspirations, len(others)))
        )
        lineage = ctx.read(Lineage)
        measured_in = next(rr for rr in lineage.rounds if rr.round == parent.round)
        rows = measured_in.sheet_of(parent.individual_id)
        held = {ind.id: ind for ind in lineage.population}
        node = ctx.read(Target).prompt_node
        # E.6 without its meta-advice: the paper publishes no template for it (App. B).
        prompt = (
            ctx.read(Calls)
            .prompt()
            .compile_prompt(
                problem_description=task_description(ctx, node),
                parent_score=_score(ctx, parent.score),
                parent_prompt=shown(ctx, held[parent.individual_id], node),
                feedback_section=_failures(rows.where(lambda cell: cell.facts.sample_key in proxy), knobs, rng),
                inspirations_section=_inspirations(ctx, [(held[e.individual_id], e.score) for e in inspirations]),
            )
        )
        return held[parent.individual_id], prompt


MEMBERS = (ProxyCss(), LeviSeed(), LeviParadigmShift(), LeviRefine(), MapElites())
