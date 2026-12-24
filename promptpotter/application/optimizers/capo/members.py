import random
from collections.abc import Mapping, Sequence
from typing import Annotated, ClassVar

from pydantic import Field

from promptpotter.application import optimizer_contract
from promptpotter.application.optimizer_contract import (
    Calls,
    Children,
    ClosingRound,
    CycleRead,
    Draw,
    ElectsOnKnobs,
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
from promptpotter.application.optimizers.race import OutscoredRace, Race
from promptpotter.application.optimizers.rewrite import ReplyForm, Rewrite, rewritten, task_description
from promptpotter.application.optimizers.round_values import round_samples, stat_fact
from promptpotter.application.optimizers.variation.members import Survival, SurvivalKnobs
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.domain.arms import Proposal, arm_end, is_leader_eligible
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.opt_search_point import Locus, VariationMode
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.pool import DemoPool, Pool
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import OptimizerFact
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedParts
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import StrictModel


class PopulationKept(Replayed, kind="population_kept"):
    survivors: list[ArmKey]
    # The campaign part ranked on (`population.elects_on`).
    elects_on: str
    # Each survivor's scores on the cells earlier rounds read it on, which a replay's one round lacks.
    earlier: dict[ArmKey, dict[str, float]]

    def means(self, rows: Mapping[ArmKey, CellSheet]) -> dict[ArmKey, float]:
        """promptolution's CAPO: each survivor's mean raw score over every cell it was evaluated
        on, its cache across rounds included; an arm with no graded cell is unranked."""
        part = compile_expression(self.elects_on, source="population.elects_on")
        return {
            key: sum(read.values()) / len(read)
            for key in self.survivors
            if (read := {**self.earlier.get(key, {}), **part.cells(rows[key])})
        }

    def rank(self, rows: Mapping[ArmKey, CellSheet]) -> list[ArmKey]:
        """Best-first on ``means``."""
        means = self.means(rows)
        return sorted(means, key=lambda key: -means[key])

    def replay(self, ctx: ReplayContext) -> list[ArmKey]:
        return self.rank({key: ctx.round_data.rows(key) for key in self.survivors})


_SHOT_MOVES = ("add", "drop", "reorder")


def mutate_shots(shots: Sequence[str], pool: Sequence[str], *, k_max: int, rng: random.Random) -> list[str]:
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
    name: str = "few_shot"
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
                            proposal.individual.prompt(node).shots, pool, k_max=k_max, rng=replay.rng(f":{i}")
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
        ge=1, description="The most blocks a round's panel holds — fewer where the search split cannot fill them."
    )


class Blocks(optimizer_contract.Sampler):
    """The same cells in the same blocks every round, resume and fork: never shuffled."""

    name: str = "blocks"
    kind: ClassVar[NodeKind] = NodeKind.SAMPLER
    knobs: ClassVar[type[StrictModel]] = BlocksKnobs
    size_knob: ClassVar[str | None] = None

    def drawn(self, knobs: BlocksKnobs, search: int, _pipeline: str) -> optimizer_contract.DrawSize:
        n_blocks = min(knobs.max_blocks, search // knobs.block_size)
        return optimizer_contract.DrawSize(cells=n_blocks * knobs.block_size, block_size=knobs.block_size)

    def round_facts(self, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        if not closing.round.proposed:
            return []
        block_size = selected.knobs_of(self.name, BlocksKnobs).block_size
        deepest = max((-(-len(closing.round.rows(key)) // block_size) for key in closing.round.proposed), default=0)
        return [stat_fact("blocks", "Blocks raced", str(deepest), deepest)]

    def draw(self, ctx: NodeContext, pool: list[Sample]) -> RoundSamples:
        knobs = ctx.knobs(BlocksKnobs)
        n_blocks = min(knobs.max_blocks, len(pool) // knobs.block_size)
        if n_blocks == 0:
            raise ValueError(
                f"blocks: the search split holds {len(pool)} rows, fewer than one block of {knobs.block_size}"
            )
        return round_samples(pool[: n_blocks * knobs.block_size], knobs.block_size)


class CapoInitKnobs(RewriteKnobs):
    size: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=2, description="The individuals the initial population holds — the paper's μ."
    )
    k_max: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0, description="The most demo-pool shots an initial individual is given."
    )


class CapoInit(Rewrite):
    """Draws the initial population, whose longest prompt divides the length every race charges (`rows=initial`)."""

    name = "capo_init"
    proposes: ClassVar[Proposing] = "opens"
    form: ClassVar[ReplyForm] = "array"
    knobs: ClassVar[type[StrictModel]] = CapoInitKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Calls, Children, Lineage, Replay, Target})
    draws: ClassVar[Mapping[type[Pool], Draw]] = {DemoPool: optimizer_contract.CountKnob(CapoInitKnobs, "k_max")}

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.knobs_of(self.name, CapoInitKnobs).size

    def refuse_pipeline(self, schema: PipelineSchema) -> None:
        if not schema.prompt_nodes():
            raise ValueError(
                "CAPO's objective charges each cell for its prompt's length, and this pipeline "
                "renders no prompt node CAPO could edit"
            )

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        knobs, target, calls = ctx.knobs(CapoInitKnobs), ctx.read(Target), ctx.read(Calls)
        node = target.prompt_node
        raw = await calls.ask(calls.prompt().compile_prompt(task_description=task_description(ctx, node)))
        listed = self.texts(raw.said)
        instructions = listed or []
        pool = [s.key for s in ctx.drawn(DemoPool)]
        shots = Locus(node.name, SHOTS_KEY)
        rng = ctx.read(Replay).rng()
        picked = rng.sample(range(len(instructions)), min(knobs.size, len(instructions)))
        children = ctx.read(Children)
        origin = ctx.read(Lineage).origin
        # Out of form, the reply is one child refused, as every rewrite's is.
        initial = optimizer_contract.Proposals(
            (
                []
                if listed is not None
                else [children.child([origin], failures=[self.refused(ctx, raw.said)], built_from=[raw.item()])]
            )
            + [
                children.child(
                    [origin],
                    prompt_loci={
                        **rewritten(ctx, node, instructions[index]),
                        shots: rng.sample(pool, min(rng.randint(0, knobs.k_max), len(pool))),
                    },
                    changes_description=f"initial instruction {n + 1}",
                    built_from=[raw.item(str(index))],
                )
                for n, index in enumerate(picked)
            ]
        )
        return initial


class ShotCrossover(optimizer_contract.Proposer):
    name: str = "shot_crossover"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    prompt_arity: ClassVar[PromptArity] = "one"
    proposes: ClassVar[Proposing] = "edits"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Children, Lineage, Replay, Target})

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        rng = ctx.read(Replay).rng()
        node = ctx.read(Target).prompt_node.name
        children, lineage = ctx.read(Children), ctx.read(Lineage)
        return optimizer_contract.Proposals(
            [
                children.edit(p, prompt_loci={Locus(node, SHOTS_KEY): cross_shots(mates, rng=rng)})
                for p in proposals.proposals
                for mates in [[m.prompt(node).shots for m in lineage.parents(p.individual)]]
            ]
        )


class PopulationRejoin(optimizer_contract.Proposer):
    """Members go AHEAD of the offspring: they walk first, so every offspring is raced against them."""

    name: str = "population_rejoin"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    proposes: ClassVar[Proposing] = "adds"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage})
    consults: ClassVar[frozenset[type]] = frozenset({Survival})

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.reached_knobs(self, SurvivalKnobs).size

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        return optimizer_contract.Proposals(
            [*(Proposal(individual=m, built_from=[]) for m in ctx.read(Lineage).population), *proposals.proposals]
        )


class PopulationSelector(optimizer_contract.RankingSelector):
    """Ranks the race's survivors as the reference ranks them (`PopulationKept.rank`); `survival`
    keeps the top μ."""

    name: str = "population"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR
    knobs: ClassVar[type[StrictModel]] = ElectsOnKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Replay})

    def elects_on(self, selected: SelectedOptimizer, _graded: GradedParts) -> str:
        return selected.knobs_of(self.name, ElectsOnKnobs).elects_on

    def adopted_cells(self, ctx: NodeContext, panel: RoundSamples, rows: Mapping[ArmKey, CellSheet]) -> list[Sample]:
        # The incumbent's reading is the cells it walked as a member; round 1's origin reads block one.
        walked = {cell.key for cell in rows.get(ArmKey(ctx.read(Lineage).parent.id), NO_CELLS)}
        return [s for s in panel.cells if s.key in walked] or panel.cells[: panel.block_size]

    def adopted_read(self, panel: optimizer_contract.DrawSize) -> int:
        # An incumbent racing as an arm is read on its walk; one that is no arm (round 1's origin) reads block one.
        return panel.block_size

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking:
        lineage, elects_on = ctx.read(Lineage), ctx.knobs(ElectsOnKnobs).elects_on
        part = compile_expression(elects_on, source="population.elects_on")
        arms, adopted = measured.arms, measured.adopted
        # Round 1's initial population replaces the origin. From then on the incumbent stands: as the arm it raced as,
        # unless its race cut it, or on its own cells where others are electable and it is not. With no arm electable the
        # population is carried whole.
        cut = adopted.key in arms and arm_end(arms[adopted.key]) == "eliminated"
        stands = ctx.round_num > 1 and bool(measured.electable) and not cut
        apart = [adopted.key] if stands and adopted.key not in measured.electable else []
        survivors, rows = [*apart, *measured.electable], {**measured.rows, **dict.fromkeys(apart, adopted.rows)}
        earlier = {
            key: read
            for key in survivors
            if (read := {k: v for rr in lineage.rounds for k, v in part.cells(rr.rows(key)).items()})
        }
        inputs = PopulationKept(survivors=survivors, elects_on=elects_on, earlier=earlier)
        ranked = ctx.read(Replay).decide(inputs, inputs.rank(rows))
        means = {k: m for k, m in inputs.means(rows).items() if k in apart or is_leader_eligible(arms[k])}
        # Behind every arm that may lead, a cut one still fills the population: a lone member finds no donor.
        kept = [
            adopted.individual if key in apart else arms[key].individual
            for key in sorted(ranked, key=lambda key: key not in means)
        ]
        return Ranking(
            # No arm is crowned over an incumbent no cell reads.
            standing={} if stands and adopted.key not in means else means,
            arms={k: m for k, m in means.items() if k not in apart},
            ranked=kept or lineage.population,
        )


MEMBERS = (
    FewShot(),
    Blocks(),
    Race(OutscoredRace),
    CapoInit(),
    ShotCrossover(),
    PopulationRejoin(),
    PopulationSelector(),
)
