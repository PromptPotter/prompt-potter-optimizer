"""A third-party optimizer's members as small as the bench allows, shipped outside the package and
loaded through their entry points alone: a random panel, a rephrasing llm node, a rewording one answering in its own reply model, a keep-the-best
selector. Its manifest is a folder in the install (`../example/`)."""

from typing import TYPE_CHECKING, Annotated, ClassVar

from pydantic import Field

from example_optimizer import prompts
from promptpotter.application import optimizer_contract
from promptpotter.application.optimizer_contract import Calls, Children, Lineage, Replay, RewriteKnobs, Target
from promptpotter.application.optimizers.rewrite import Rewrite, rewritten, shown
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.records.decision import DecisionInputs
from promptpotter.domain.records.llm_calls import REPLY_KINDS
from promptpotter.domain.strict_model import StrictModel

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import (
        MeasuredRound,
        NodeContext,
        Proposals,
        Ranking,
        RoundSamples,
        SelectedOptimizer,
    )
    from promptpotter.domain.bank import Sample
    from promptpotter.domain.scoring import GradedParts


class ExampleKept(DecisionInputs, kind="example_kept"):
    """Archived on the ledger; a ``Replayed`` subclass would have a resume re-derive it."""

    ranked: list[ArmKey]


class DrawKnobs(StrictModel):
    size: Annotated[int, Knob(Estimand.SELECTION)] = Field(ge=1, description="Cells a round draws.")


class RandomDraw(optimizer_contract.Sampler):
    name: str = "example_draw"
    kind: ClassVar[NodeKind] = NodeKind.SAMPLER
    knobs: ClassVar[type[StrictModel]] = DrawKnobs
    sees = frozenset({Replay})
    size_knob: ClassVar[str | None] = "size"

    def drawn(self, knobs: DrawKnobs, search: int, _pipeline: str) -> optimizer_contract.DrawSize:
        cells = min(knobs.size, search)
        return optimizer_contract.DrawSize(cells=cells, block_size=cells)

    def draw(self, ctx: NodeContext, pool: list[Sample]) -> RoundSamples:
        cells = ctx.read(Replay).rng().sample(pool, min(ctx.knobs(DrawKnobs).size, len(pool)))
        return optimizer_contract.RoundSamples(cells=cells, order=list(cells), block_size=len(cells))


class ProposeKnobs(RewriteKnobs):
    variants: Annotated[int, Knob(Estimand.SEARCH)] = Field(ge=1, description="Arms a round proposes.")


class Propose(Rewrite):
    name = "propose"
    proposes: ClassVar[optimizer_contract.Proposing] = "opens"
    fills: ClassVar[frozenset[str]] = frozenset({"task_description", "instruction"})
    knobs: ClassVar[type[StrictModel]] = ProposeKnobs

    def arms(self, selected: SelectedOptimizer) -> int:
        return selected.knobs_of(self.name, ProposeKnobs).variants

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        parent, node = ctx.read(Lineage).parent, ctx.read(Target).prompt_node
        prompt = prompts.rephrase_prompt(ctx, instruction=shown(ctx, parent, node))
        variants = ctx.knobs(ProposeKnobs).variants
        answers = await ctx.read(Calls).ask_each(dict.fromkeys(range(variants), prompt))
        return optimizer_contract.Proposals(
            [self.child(ctx, node, [parent], raw, f"rephrase {i}") for i, raw in enumerate(answers)]
        )


class Reworded(StrictModel):
    """The reworder's reply model, its own: the schema its row binds."""

    prompt: str = Field(description="The reworded instruction, whole.")


REPLY_KINDS.files("example.reworded", Reworded)


class Reword(Rewrite):
    """One arm a round beside the rephrasings, its instruction asked back as a structured reply in its own model."""

    name = "reword"
    proposes: ClassVar[optimizer_contract.Proposing] = "adds"
    fills: ClassVar[frozenset[str]] = frozenset({"task_description", "instruction"})
    response_model: ClassVar[type[StrictModel]] = Reworded

    def arms(self, _selected: SelectedOptimizer) -> int:
        return 1

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        parent, node = ctx.read(Lineage).parent, ctx.read(Target).prompt_node
        reply = await ctx.read(Calls).answer(Reworded, prompts.reword_filled(ctx, instruction=shown(ctx, parent, node)))
        written = rewritten(ctx, node, reply.said.prompt)
        child = ctx.read(Children).child(
            [parent], prompt_loci=written, changes_description="reworded", built_from=[reply.item("prompt")]
        )
        return optimizer_contract.Proposals([*proposals.proposals, child])


class Keep(optimizer_contract.RankingSelector):
    """Ranks alone: the bench crowns the best where it beats the parent, and holds otherwise."""

    name: str = "example_keep"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR
    sees = frozenset({Lineage, Replay})

    def elects_on(self, _selected: SelectedOptimizer, graded: GradedParts) -> str:
        """The part the campaign's `graded_parts` names `composite`: the fold `rank` reads."""
        return graded.composite

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking:
        folds = measured.folds
        # An arm with no composite is unread, never ranked; a parent with none sets no bar.
        fitness = {key: value for key in measured.electable if (value := folds[key].value("composite")) is not None}
        ranked = sorted(fitness, key=lambda key: -fitness[key])
        ctx.read(Replay).decide(ExampleKept(ranked=ranked), ranked)
        bar = folds[measured.adopted.key].value("composite")
        return optimizer_contract.Ranking(
            standing=fitness if bar is None else {measured.adopted.key: bar, **fitness},
            arms=fitness,
            ranked=list(ctx.read(Lineage).population),
        )


DRAW, PROPOSE, REWORD, KEEP = RandomDraw(), Propose(), Reword(), Keep()
