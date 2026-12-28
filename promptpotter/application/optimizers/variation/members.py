"""Parent choice and recombination, any manifest's to name: what one optimizer built, every other uses."""

import random
from collections.abc import Callable, Sequence
from typing import Annotated, ClassVar, Literal, NamedTuple

from pydantic import Field

from promptpotter.application import optimizer_contract
from promptpotter.application.optimizer_contract import (
    Children,
    ClosingRound,
    CycleRead,
    Lineage,
    NodeContext,
    PromptArity,
    Proposals,
    Proposing,
    Replay,
    SelectedOptimizer,
    Target,
)
from promptpotter.application.optimizers.round_values import stat_fact
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, VariationMode
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.round import OptimizerFact, walked_labels
from promptpotter.domain.strict_model import StrictModel

MatingPool = Literal["population", "measured"]


class Cross(NamedTuple):
    """A recombination's parents, in `parent_ids` order: the MAIN, the line the child continues and
    its major contributor, then the DONOR, giving a minority of loci. A cross has these two alone."""

    main: OptSearchPoint
    donor: OptSearchPoint


class MatingKnobs(StrictModel):
    offspring: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        description="The offspring one round adds to the arms it is handed, each a main parent "
        "and a donor; 0 is crossover off. A child with no main, or no donor apart from its main, "
        "is dropped.",
    )
    donor_from: Annotated[MatingPool, Knob(Estimand.SEARCH)] = Field(
        description="What the DONOR, the parent giving a minority of loci, is drawn from, any "
        "individual but the main; the main, the line the child continues, is always drawn from the "
        "population. `population`: the individuals the selector carried. `measured`: every "
        "individual a closed round of the campaign measured, its losers included."
    )
    tournament: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="Entries drawn per parent, the one highest on the line's paired-lift ladder "
        "taken: an individual sits at the adopted it was read against plus its paired fitness "
        "lift, and one no rung reaches ranks below every read one. 1 draws each parent uniformly "
        "at random, never by score.",
    )


def _fittest(
    drawn: Sequence[OptSearchPoint], rank: Callable[[OptSearchPoint], tuple[bool, float]] | None
) -> OptSearchPoint:
    # `max` keeps the first of a tie: draw order breaks it.
    return drawn[0] if rank is None else max(drawn, key=rank)


class Mating(optimizer_contract.Proposer):
    """Parent choice: each child is its main's copy naming the main, then the donor, added after the
    arms it is handed; the recombining nodes after it write it."""

    name: str = "mating"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    proposes: ClassVar[Proposing] = "adds"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    knobs: ClassVar[type[StrictModel]] = MatingKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Children, Lineage, Replay})

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.knobs_of(self.name, MatingKnobs).offspring

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        knobs = ctx.knobs(MatingKnobs)
        if knobs.offspring == 0:
            return proposals
        lineage = ctx.read(Lineage)
        mains = list(lineage.population)
        donors = list(lineage.population if knobs.donor_from == "population" else lineage.measured)

        levels = lineage.lift_levels

        def rank(individual: OptSearchPoint) -> tuple[bool, float]:
            level = levels.get(individual.id)
            return (False, 0.0) if level is None else (True, level)

        by = rank if knobs.tournament > 1 else None
        rng = ctx.read(Replay).rng()
        pairs: list[Cross] = []
        for _ in range(knobs.offspring if mains else 0):
            main = _fittest(rng.sample(mains, min(knobs.tournament, len(mains))), by)
            if rivals := [donor for donor in donors if donor.id != main.id]:
                drawn = rng.sample(rivals, min(knobs.tournament, len(rivals)))
                pairs.append(Cross(main, _fittest(drawn, by)))
        # A round's own seed is walked by none yet: its place is its order.
        labels = {seed.id: f"seed {n}" for n, seed in enumerate(mains, 1)} | walked_labels(lineage.rounds)
        children = ctx.read(Children)
        return optimizer_contract.Proposals(
            [
                *proposals.proposals,
                *(
                    children.child(
                        cross,
                        changes_description=f"crossover of {labels[cross.main.id]}, donor {labels[cross.donor.id]}",
                    )
                    for cross in pairs
                ),
            ]
        )


def crossable(cross: Cross, schema: PipelineSchema) -> list[Locus]:
    """The loci the donor can give the main: each the two differ on, shots left to
    `shot_crossover`, and of the config loci those the donor sets and a search may move: a key the
    fold laid (a model's route) follows its model."""
    first, second = cross.main.loci(), cross.donor.loci()
    movable = schema.node_param_keys()
    return [
        locus
        for locus in dict.fromkeys((*first, *second))
        if (kind := schema.locus_kind(*locus)) != "shots"
        and first.get(locus) != second.get(locus)
        and (kind != "config" or (locus in second and locus.key in movable.get(locus.node, ())))
    ]


def most_donated(crossable: int) -> int:
    """The most loci a donor gives a pair differing on *crossable*: under half, so the main stays
    the major contributor, and one where they differ on two. 0 under two: any child is a parent."""
    return 0 if crossable < 2 else max(1, (crossable - 1) // 2)


def donor_take(cross: Cross, schema: PipelineSchema, rng: random.Random) -> dict[Locus, int] | None:
    """The take the donor gives: k crossable loci drawn at random, k uniform over 1 to
    `most_donated`, by the donor's position in the cross. None where under two are crossable."""
    loci = crossable(cross, schema)
    if not (most := most_donated(len(loci))):
        return None
    return dict.fromkeys(rng.sample(loci, rng.randint(1, most)), 1)


class LocusCrossover(optimizer_contract.Proposer):
    """Crossover of each child naming a main and a donor, every other passed on untouched: the donor
    gives a minority of loci (`donor_take`), each value a parent's, so it invents nothing."""

    name: str = "locus_crossover"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    prompt_arity: ClassVar[PromptArity] = "each"
    proposes: ClassVar[Proposing] = "edits"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Children, Lineage, Replay, Target})

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({Mating})

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        rng = ctx.read(Replay).rng()
        lineage, children = ctx.read(Lineage), ctx.read(Children)
        schema = ctx.read(Target).schema
        out = []
        for proposal in proposals.proposals:
            # Only a child `mating` drew and nothing has written since: a recombination it receives
            # (a host's, a measured member rejoining) keeps its id.
            written = [v.node.rpartition(":")[2] for v in proposal.individual.lineage.variations]
            if written != [ctx.row(Mating)]:
                out.append(proposal)
                continue
            cross = Cross(*lineage.parents(proposal.individual))
            if (take := donor_take(cross, schema, rng)) is not None:
                out.append(children.edit(proposal, take=take))
        return optimizer_contract.Proposals(out)


class SurvivalKnobs(StrictModel):
    size: Annotated[int, Knob(Estimand.SELECTION, Estimand.STOPPING)] = Field(
        ge=1,
        description="μ, the individuals carried into the next round: the selector's ranking, "
        "best first, cut to this many. A race reading μ cuts an arm once μ others are "
        "significantly better, since it can no longer be among them.",
    )


class Survival(optimizer_contract.Survivor):
    """Top-μ survival over whatever the selector ranks: the selector orders, this node cuts."""

    name: str = "survival"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    knobs: ClassVar[type[StrictModel]] = SurvivalKnobs

    def round_facts(self, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        if not closing.round.proposed:
            return []
        kept = len(closing.round.closed_state.population)
        size = selected.knobs_of(self.name, SurvivalKnobs).size
        return [stat_fact("population", "Population", f"{kept} kept (μ {size})", kept)]

    def survive(self, ctx: NodeContext, ranked: Sequence[OptSearchPoint]) -> Sequence[OptSearchPoint]:
        return ranked[: ctx.knobs(SurvivalKnobs).size]


MEMBERS = (Mating(), LocusCrossover(), Survival())
