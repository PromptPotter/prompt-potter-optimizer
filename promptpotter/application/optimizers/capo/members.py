from __future__ import annotations

import ast
import random
from collections.abc import Mapping, Sequence
from typing import Annotated, ClassVar

from pydantic import Field

from promptpotter.application import optimizer_contract
from promptpotter.application.optimizer_contract import (
    Calls,
    Children,
    CycleRead,
    Draw,
    Lineage,
    MeasuredRound,
    NodeContext,
    PromptArity,
    Proposals,
    Proposing,
    Ranking,
    Replay,
    RewriteKnobs,
    RoundSamples,
    SelectedOptimizer,
    Target,
)
from promptpotter.application.optimizers.paper_templates import (
    rewrite,
    rewritten,
    shown,
    task_description,
    unmarked,
)
from promptpotter.application.optimizers.race import CapoObjective, PairedTTest, Race
from promptpotter.application.optimizers.variation.members import Survival, SurvivalKnobs
from promptpotter.domain.arm_reading import DisplayMetric
from promptpotter.domain.arms import Proposal
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, VariationMode
from promptpotter.domain.optimizer_state import StatePart
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.pool import DemoPool, Pool
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import OptimizerFact, Round
from promptpotter.domain.scoring import NO_CELLS, ROW_GRADES, CellSheet, GradedCell
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.bounded_parse import parse_bounded


def init_prompt(ctx: NodeContext) -> str:
    node = ctx.read(Target).prompt_node
    return ctx.read(Calls).prompt().compile_prompt(task_description=task_description(ctx, node))


def crossover_prompt(ctx: NodeContext, mother: OptSearchPoint, father: OptSearchPoint) -> str:
    node = ctx.read(Target).prompt_node
    return (
        ctx.read(Calls)
        .prompt()
        .compile_prompt(
            task_description=task_description(ctx, node),
            mother=shown(ctx, mother, node),
            father=shown(ctx, father, node),
        )
    )


def mutation_prompt(ctx: NodeContext, individual: OptSearchPoint) -> str:
    node = ctx.read(Target).prompt_node
    return (
        ctx.read(Calls)
        .prompt()
        .compile_prompt(
            task_description=task_description(ctx, node), instruction=shown(ctx, individual, node)
        )
    )


class PopulationKept(Replayed, kind="population_kept"):
    survivors: list[ArmKey]
    # Each survivor's scores on the cells earlier rounds read it on, which a replay's one round lacks.
    earlier: dict[ArmKey, dict[str, float]]

    def means(self, rows: Mapping[ArmKey, CellSheet]) -> dict[ArmKey, float]:
        """promptolution's CAPO: each survivor's mean raw score over every cell it was evaluated
        on, its cache across rounds included; an arm with no graded cell is unranked."""
        return {
            key: sum(read.values()) / len(read)
            for key in self.survivors
            if (read := {**self.earlier.get(key, {}), **_scores(rows[key].cells)})
        }

    def rank(self, rows: Mapping[ArmKey, CellSheet]) -> list[ArmKey]:
        """Best-first on ``means``."""
        means = self.means(rows)
        return sorted(means, key=lambda key: -means[key])

    def replay(self, ctx: ReplayContext) -> list[ArmKey]:
        return self.rank({key: ctx.round_data.rows(key) for key in self.survivors})


_SHOT_MOVES = ("add", "drop", "reorder")


def mutate_shots(
    shots: Sequence[str], pool: Sequence[str], *, k_max: int, rng: random.Random
) -> list[str]:
    """promptolution's three moves, drawn uniformly: add a pool shot, drop one, or only reorder."""
    out = list(shots)
    move = rng.choice(_SHOT_MOVES)
    unused = [i for i in pool if i not in out]
    if move == "add" and len(out) < k_max and unused:
        out.append(rng.choice(unused))
    elif move == "drop" and out:
        out.pop(rng.randrange(len(out)))
    rng.shuffle(out)
    return out


def cross_shots(parents: Sequence[Sequence[str]], *, rng: random.Random) -> list[str]:
    union = list(dict.fromkeys(i for shots in parents for i in shots))
    n = sum(len(shots) for shots in parents) // len(parents)
    return rng.sample(union, min(n, len(union)))


class FewShot(optimizer_contract.Proposer):
    name: ClassVar[str] = "few_shot"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    prompt_arity: ClassVar[PromptArity] = "one"
    proposes: ClassVar[Proposing] = "edits"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    knobs: ClassVar[type[StrictModel]] = optimizer_contract.ShotKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Children, Replay, Target})
    draws: ClassVar[Mapping[type[Pool], Draw]] = {
        DemoPool: optimizer_contract.CountKnob(optimizer_contract.ShotKnobs, "k_max")
    }

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        k_max = ctx.knobs(optimizer_contract.ShotKnobs).k_max
        pool = [s.key for s in ctx.drawn(DemoPool)]
        node = ctx.read(Target).prompt_node.name
        children, replay = ctx.read(Children), ctx.read(Replay)
        return optimizer_contract.Proposals(
            [
                children.edit(
                    proposal,
                    prompt_loci={
                        Locus(node, SHOTS_KEY): mutate_shots(
                            proposal.individual.prompt(node).shots,
                            pool,
                            k_max=k_max,
                            rng=replay.rng(f":{i}"),
                        )
                    },
                )
                for i, proposal in enumerate(proposals.proposals)
            ]
        )


class BlocksKnobs(StrictModel):
    block_size: Annotated[int, Knob(Estimand.SELECTION, Estimand.STOPPING)] = Field(
        ge=1,
        description="Cells per block. An eliminator decides only once a block is complete, and a "
        "paired t-test read on one block wants 30 or more.",
    )
    max_blocks: Annotated[int, Knob(Estimand.SELECTION)] = Field(
        ge=1,
        description="The most blocks a round's panel holds — fewer where the search split cannot "
        "fill them.",
    )


class Blocks(optimizer_contract.Sampler):
    """The same cells in the same blocks every round, resume and fork: never shuffled."""

    name: ClassVar[str] = "blocks"
    kind: ClassVar[NodeKind] = NodeKind.SAMPLER
    knobs: ClassVar[type[StrictModel]] = BlocksKnobs
    size_knob: ClassVar[str | None] = None

    def drawn(self, knobs: BlocksKnobs, search: int, _pipeline: str) -> optimizer_contract.DrawSize:
        n_blocks = min(knobs.max_blocks, search // knobs.block_size)
        return optimizer_contract.DrawSize(
            cells=n_blocks * knobs.block_size, block_size=knobs.block_size
        )

    def round_facts(self, selected: SelectedOptimizer, round_result: Round) -> list[OptimizerFact]:
        if not round_result.proposed:
            return []
        block_size = selected.knobs_of(self.name, BlocksKnobs).block_size
        deepest = max(
            (-(-len(round_result.rows(key)) // block_size) for key in round_result.proposed),
            default=0,
        )
        return [
            OptimizerFact(
                key="blocks", label="Blocks raced", text=str(deepest), value=deepest, kind="stat"
            )
        ]

    def draw(self, ctx: NodeContext, pool: list[Sample]) -> RoundSamples:
        knobs = ctx.knobs(BlocksKnobs)
        n_blocks = min(knobs.max_blocks, len(pool) // knobs.block_size)
        if n_blocks == 0:
            raise ValueError(
                f"blocks: the search split holds {len(pool)} rows, fewer than one block of "
                f"{knobs.block_size}"
            )
        cells = pool[: n_blocks * knobs.block_size]
        return optimizer_contract.RoundSamples(
            cells=cells, order=list(cells), block_size=knobs.block_size
        )


def _scores(cells: Sequence[GradedCell]) -> dict[str, float]:
    return {c.key: float(ROW_GRADES["fitness"].read(c)) for c in cells if c.scored}


class CapoInitKnobs(RewriteKnobs):
    size: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=2, description="The individuals the initial population holds — the paper's μ."
    )
    k_max: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0, description="The most demo-pool shots an initial individual is given."
    )
    length_penalty: Annotated[float, Knob(Estimand.SELECTION, Estimand.STOPPING)] = Field(
        ge=0.0,
        description="The paper's gamma: what CAPO's objective charges per cell for the "
        "prompt's length over the longest initial prompt's. The race and the population both "
        "rank on that objective; the campaign's formula still scores every arm.",
    )


def seed_instructions(raw: str) -> list[str] | None:
    """The reply's array of instructions, stripped; ``None`` out of form, an array holding no
    non-blank string included."""
    start, end = raw.find("["), raw.rfind("]")
    try:
        listed = parse_bounded(ast.literal_eval, raw[start : end + 1]) if 0 <= start < end else None
    except ValueError:
        return None
    if not isinstance(listed, list) or not all(isinstance(s, str) for s in listed):
        return None
    return [s.strip() for s in listed if s.strip()] or None


class CapoInit(optimizer_contract.Proposer):
    """Draws the initial population, which sets the objective every later race and selection ranks on."""

    name: ClassVar[str] = "capo_init"
    kind: ClassVar[NodeKind] = NodeKind.LLM
    prompt_arity: ClassVar[PromptArity] = "one"
    proposes: ClassVar[Proposing] = "opens"
    variation_mode: ClassVar[VariationMode] = "llm"
    knobs: ClassVar[type[StrictModel]] = CapoInitKnobs
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({CapoObjective})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset(
        {Calls, Children, Lineage, Replay, Target}
    )
    draws: ClassVar[Mapping[type[Pool], Draw]] = {
        DemoPool: optimizer_contract.CountKnob(CapoInitKnobs, "k_max")
    }

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.knobs_of(self.name, CapoInitKnobs).size

    def refuse_pipeline(self, schema: PipelineSchema) -> None:
        if not schema.prompt_nodes():
            raise ValueError(
                "CAPO's objective charges each cell for its prompt's length, and this pipeline "
                "renders no prompt node CAPO could edit"
            )

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        knobs = ctx.knobs(CapoInitKnobs)
        raw = await ctx.read(Calls).ask(init_prompt(ctx))
        listed = seed_instructions(raw)
        instructions = listed or []
        pool = [s.key for s in ctx.drawn(DemoPool)]
        target = ctx.read(Target)
        node = target.prompt_node
        shots = Locus(node.name, SHOTS_KEY)
        rng = ctx.read(Replay).rng()
        drawn = rng.sample(instructions, min(knobs.size, len(instructions)))
        children = ctx.read(Children)
        origin = ctx.read(Lineage).origin
        # Out of form, the reply is one child refused, as every text node's is (`paper_templates.py`).
        initial = optimizer_contract.Proposals(
            (
                []
                if listed is not None
                else [children.child([origin], failures=[unmarked(self.name, raw)])]
            )
            + [
                children.child(
                    [origin],
                    prompt_loci={
                        **rewritten(ctx, node, text),
                        shots: rng.sample(pool, min(rng.randint(0, knobs.k_max), len(pool))),
                    },
                    changes_description=f"initial instruction {n + 1}",
                )
                for n, text in enumerate(drawn)
            ]
        )
        # The longest initial prompt that stands; where none stands, the origin each was drawn from.
        live = [p.individual for p in initial.proposals if not p.invalid] or [origin]
        ctx.put(
            CapoObjective(
                length_penalty=knobs.length_penalty,
                length_norm=max(
                    len(ind.render_target(node, target.framing, demo=target.demo_split))
                    for ind in live
                ),
            )
        )
        return initial


def _mated(ctx: NodeContext, proposals: Proposals) -> list[list[OptSearchPoint]]:
    lineage = ctx.read(Lineage)
    return [lineage.parents(p.individual) for p in proposals.proposals]


class CapoCrossover(optimizer_contract.Proposer):
    name: ClassVar[str] = "capo_crossover"
    kind: ClassVar[NodeKind] = NodeKind.LLM
    prompt_arity: ClassVar[PromptArity] = "one"
    proposes: ClassVar[Proposing] = "edits"
    variation_mode: ClassVar[VariationMode] = "llm"
    knobs: ClassVar[type[StrictModel]] = RewriteKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Calls, Children, Lineage, Target})

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        pairs = _mated(ctx, proposals)
        if lone := [len(pair) for pair in pairs if len(pair) != 2]:
            raise ValueError(f"a crossover merges two parents; an offspring names {lone[0]}")
        answers = await ctx.read(Calls).ask_each(
            {i: crossover_prompt(ctx, a, b) for i, (a, b) in enumerate(pairs)}
        )
        return optimizer_contract.Proposals(
            [rewrite(ctx, p, raw) for p, raw in zip(proposals.proposals, answers, strict=True)]
        )


class ShotCrossover(optimizer_contract.Proposer):
    name: ClassVar[str] = "shot_crossover"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    prompt_arity: ClassVar[PromptArity] = "one"
    proposes: ClassVar[Proposing] = "edits"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Children, Lineage, Replay, Target})

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        rng = ctx.read(Replay).rng()
        node = ctx.read(Target).prompt_node.name
        children = ctx.read(Children)
        return optimizer_contract.Proposals(
            [
                children.edit(
                    p,
                    prompt_loci={
                        Locus(node, SHOTS_KEY): cross_shots(
                            [m.prompt(node).shots for m in mates], rng=rng
                        )
                    },
                )
                for p, mates in zip(proposals.proposals, _mated(ctx, proposals), strict=True)
            ]
        )


class CapoMutate(optimizer_contract.Proposer):
    """A child its crossover already failed is passed on untouched: it will never be measured."""

    name: ClassVar[str] = "capo_mutate"
    kind: ClassVar[NodeKind] = NodeKind.LLM
    prompt_arity: ClassVar[PromptArity] = "one"
    proposes: ClassVar[Proposing] = "edits"
    variation_mode: ClassVar[VariationMode] = "llm"
    knobs: ClassVar[type[StrictModel]] = RewriteKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Calls, Children, Lineage, Target})

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        live = [i for i, p in enumerate(proposals.proposals) if not p.invalid]
        answers = await ctx.read(Calls).ask_each(
            {i: mutation_prompt(ctx, proposals.individuals[i]) for i in live}
        )
        mutated = list(proposals.proposals)
        for i, raw in zip(live, answers, strict=True):
            was = mutated[i].individual.lineage.changes_description
            mutated[i] = rewrite(ctx, mutated[i], raw, f"{was}, rephrased")
        return optimizer_contract.Proposals(mutated)


class PopulationRejoin(optimizer_contract.Proposer):
    """Members go AHEAD of the offspring: they walk first, so every offspring is raced against them."""

    name: ClassVar[str] = "population_rejoin"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    proposes: ClassVar[Proposing] = "adds"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage})
    consults: ClassVar[frozenset[type]] = frozenset({Survival})

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.reached_knobs(self, SurvivalKnobs).size

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        return optimizer_contract.Proposals(
            [
                *(Proposal(individual=m) for m in ctx.read(Lineage).population),
                *proposals.proposals,
            ]
        )


class PopulationSelector(optimizer_contract.RankingSelector):
    """Ranks the race's survivors as the reference ranks them (`PopulationKept.rank`); `survival`
    keeps the top μ."""

    name: ClassVar[str] = "population"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Replay})
    elects_partial: ClassVar[bool] = True
    elects_on: ClassVar[DisplayMetric] = "fitness"

    def parent_cells(
        self,
        ctx: NodeContext,
        panel: RoundSamples,
        rows: Mapping[ArmKey, CellSheet],
    ) -> list[Sample]:
        # The incumbent's reading is the cells it walked as a member; round 1's origin reads block one.
        walked = {cell.key for cell in rows.get(ArmKey(ctx.read(Lineage).parent.id), NO_CELLS)}
        return [s for s in panel.cells if s.key in walked] or panel.cells[: panel.block_size]

    def parent_read(self, panel: optimizer_contract.DrawSize) -> int:
        # Round 1's origin is no arm and reads block one; later the incumbent races as an arm.
        return panel.block_size

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking:
        lineage = ctx.read(Lineage)
        earlier = {
            key: read
            for key in measured.electable
            if (
                read := {
                    k: v for rr in lineage.rounds for k, v in _scores(rr.rows(key).cells).items()
                }
            )
        }
        inputs = PopulationKept(survivors=measured.electable, earlier=earlier)
        ranked = ctx.read(Replay).decide(inputs, inputs.rank(measured.rows))
        carried = lineage.population
        verdict = (
            f"ranked {len(ranked)} surviving arms by mean score on every cell each was read "
            f"on; best {measured.labels[ranked[0]]}"
            if ranked
            else f"no arm survived the race; the population of {len(carried)} stands"
        )
        # The incumbent races as an arm, so it stands on the score every arm does.
        means = inputs.means(measured.rows)
        return Ranking(
            standing=means,
            arms=means,
            verdict_reason=verdict,
            ranked=[measured.arms[key].individual for key in ranked] if ranked else carried,
        )


MEMBERS = (
    FewShot(),
    Blocks(),
    Race("paired_t", PairedTTest),
    CapoInit(),
    CapoCrossover(),
    ShotCrossover(),
    CapoMutate(),
    PopulationRejoin(),
    PopulationSelector(),
)
