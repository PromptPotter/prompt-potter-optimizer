"""Parent choice and recombination, any manifest's to name: what one optimizer built, every other uses."""

import random
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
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
from promptpotter.domain.phase_acts import Coupling
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode, PipelineSchema
from promptpotter.domain.pool import BlockPool, PoolEntry, asked
from promptpotter.domain.round import OptimizerFact, walked_labels
from promptpotter.domain.strict_model import StrictModel

MatingPool = Literal["population", "measured", "block_pool"]


class Cross(NamedTuple):
    """A recombination's parents, in `parent_ids` order: the MAIN, the line the child continues and
    its major contributor, then the DONOR, giving a minority of loci. A cross has these two alone."""

    main: OptSearchPoint
    donor: OptSearchPoint


class MatingKnobs(StrictModel):
    couplings: ClassVar[tuple[Coupling, ...]] = (
        Coupling(
            name="block_donor_without_blocks",
            knobs=("donor_from", "offspring"),
            relation="donor_from `block_pool` draws each donor from what `block_pool.active` keeps.",
            consequence="`block_pool.active` names nothing here, so no offspring has a donor.",
            severity="refused",
            predicate=lambda k, f: (
                k.donor_from == "block_pool" and k.offspring > 0 and not f.selection.in_play(BlockPool)
            ),
        ),
        Coupling(
            name="left_empty_without_blocks",
            knobs=("left_empty", "donor_from"),
            relation="left_empty weighs the places a donor drawn from `block_pool` fills.",
            consequence="the donor is an individual, so no place is laid and the setting is inert.",
            severity="inert",
            predicate=lambda k, _: k.left_empty < 1 and k.donor_from != "block_pool",
        ),
    )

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
        "individual a closed round of the campaign measured, its losers included. `block_pool`: no "
        "individual but blocks drawn for each open prompt field off what `block_pool.active` keeps, "
        "a minority of those fields given; the child names its main alone, and its description each "
        "block it took. Blocks under two fields give no child."
    )
    blocks_per_field: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="The most blocks of one field a donor drawn from `block_pool` joins, in the order "
        "the run's seed draws them.",
    )
    left_empty: Annotated[float, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        le=1,
        description="Lays a set out instead of improving a prompt, where `donor_from` is `block_pool`: each child is "
        "the start's prompt, whose every open field has `blocks_per_field` places, each left empty with this "
        "probability, else given the block with the fewest answers so far, never one block twice in a field; the run's "
        "seed breaks ties and orders them. How an answer came out is never read. 1 lays nothing out: a donor gives a minority of the fields.",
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
    arms it is handed; the recombining nodes after it write it. Drawn blocks are no parent, so a
    child of theirs is written here."""

    name: str = "mating"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    proposes: ClassVar[Proposing] = "adds"
    variation_mode: ClassVar[VariationMode] = "deterministic"
    knobs: ClassVar[type[StrictModel]] = MatingKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Children, Lineage, Replay, Target})

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.knobs_of(self.name, MatingKnobs).offspring

    def new_text_in(self, selected: SelectedOptimizer, node: PipelineNode) -> list[str]:
        knobs = selected.knobs_of(self.name, MatingKnobs)
        return node.open_prompt_fields if knobs.offspring and knobs.donor_from == "block_pool" else []

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        knobs = ctx.knobs(MatingKnobs)
        if knobs.offspring == 0:
            return proposals
        lineage = ctx.read(Lineage)
        lays = knobs.donor_from == "block_pool" and knobs.left_empty < 1
        mains = [lineage.origin] if lays else list(lineage.population)
        donors = list(lineage.population if knobs.donor_from == "population" else lineage.measured())

        levels = lineage.lift_levels()

        def rank(individual: OptSearchPoint) -> tuple[bool, float]:
            level = levels.get(individual.id)
            return (False, 0.0) if level is None else (True, level)

        by = rank if knobs.tournament > 1 else None
        rng = ctx.read(Replay).rng()
        # A round's own seed is walked by none yet: its place is its order.
        labels = {seed.id: f"seed {n}" for n, seed in enumerate(mains, 1)} | walked_labels(lineage.rounds)
        children, target = ctx.read(Children), ctx.read(Target)
        out = list(proposals.proposals)
        answers = Counter[str]()
        if lays:
            pool = dict.fromkeys(block for node in target.schema.prompt_nodes() for block in target.pool_blocks(node))
            answers.update({block.id: block.answers for block in asked(pool, lineage.rounds)})
        # What a block drawn this round is about to be asked: as many rows as an arm of the last round.
        due = max((fold.walked for fold in lineage.rounds[-1].folds.values()), default=1)
        for _ in range(knobs.offspring if mains else 0):
            main = _fittest(rng.sample(mains, min(knobs.tournament, len(mains))), by)
            said = f"crossover of {labels[main.id]}, donor "
            if knobs.donor_from == "block_pool":
                if given := drawn_blocks(main, target, knobs, rng, answers):
                    ids = dict.fromkeys(block.id for blocks in given.values() for block in blocks)
                    answers.update(dict.fromkeys(ids, due))
                    took = ", ".join(ids)
                    texts = {locus: _joined(blocks) for locus, blocks in given.items()}
                    out.append(children.child([main], prompt_loci=texts, changes_description=said + took))
            elif rivals := [donor for donor in donors if donor.id != main.id]:
                donor = _fittest(rng.sample(rivals, min(knobs.tournament, len(rivals))), by)
                out.append(children.child(Cross(main, donor), changes_description=said + labels[donor.id]))
        return optimizer_contract.Proposals(out)


def _joined(blocks: Sequence[PoolEntry]) -> str:
    return "\n\n".join(block.text for block in blocks)


def drawn_blocks(
    main: OptSearchPoint, target: Target, knobs: MatingKnobs, rng: random.Random, answers: Mapping[str, int]
) -> dict[Locus, list[PoolEntry]]:
    """What a donor of blocks gives *main*: for each open prompt field 1 to `blocks_per_field` of the pool's, any number
    alike likely, and of the fields that differ `donor_take`'s minority; under `left_empty`, in every field the places
    it fills, by the fewest *answers*. None that its node would be refused for."""
    drawn, stands = {}, main.loci()
    for node in target.schema.prompt_nodes():
        for locus in (Locus(node.name, field) for field in node.open_prompt_fields):
            fits = [block for block in target.pool_blocks(node) if block.field == locus.key]
            if not (held := [b for b in fits if not target.schema.drops_name(node.name, stands.get(locus), b.text)]):
                continue
            if knobs.left_empty == 1:
                drawn[locus] = rng.sample(held, rng.randint(1, min(knobs.blocks_per_field, len(held))))
            elif places := sum(rng.random() >= knobs.left_empty for _ in range(knobs.blocks_per_field)):
                fewest = sorted(rng.sample(held, len(held)), key=lambda b: answers[b.id])[:places]
                drawn[locus] = rng.sample(fewest, len(fewest))
    if knobs.left_empty < 1:
        return drawn
    differing = [locus for locus, blocks in drawn.items() if stands.get(locus) != _joined(blocks)]
    return {locus: drawn[locus] for locus in donor_take(differing, rng)}


def crossable(cross: Cross, schema: PipelineSchema) -> list[Locus]:
    """The loci the donor can give the main: each the two differ on, shots left to
    `shot_crossover`, and of the config loci those the donor sets and a search may move: a key the
    fold laid (a model's route) follows its model; no prompt that drops a name its backend fills."""
    first, second = cross.main.loci(), cross.donor.loci()
    movable = schema.node_param_keys()
    return [
        locus
        for locus in dict.fromkeys((*first, *second))
        if (kind := schema.locus_kind(*locus)) != "shots"
        and first.get(locus) != second.get(locus)
        and (kind != "config" or (locus in second and locus.key in movable.get(locus.node, ())))
        and not (kind == "prompt" and schema.drops_name(locus.node, first.get(locus), second.get(locus)))
    ]


def most_donated(crossable: int) -> int:
    """The most loci a donor gives a pair differing on *crossable*: under half, so the main stays
    the major contributor, and one where they differ on two. 0 under two: any child is a parent."""
    return 0 if crossable < 2 else max(1, (crossable - 1) // 2)


def donor_take(loci: Sequence[Locus], rng: random.Random) -> list[Locus]:
    """What the donor gives of the crossable *loci*: k drawn at random, k uniform over 1 to
    `most_donated`. None where under two are crossable."""
    most = most_donated(len(loci))
    return rng.sample(loci, rng.randint(1, most)) if most else []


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
            parents = lineage.parents(proposal.individual)
            if written != [ctx.row(Mating)] or len(parents) == 1:
                out.append(proposal)
            elif take := donor_take(crossable(Cross(*parents), schema), rng):
                # By the donor's position in the cross.
                out.append(children.edit(proposal, take=dict.fromkeys(take, 1)))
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
