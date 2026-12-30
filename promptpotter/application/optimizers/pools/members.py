"""The pool initializers, the one roster a manifest's `run_init` walk names: each writes its pool once, before round 0's adapters read it."""

from typing import Annotated, ClassVar

from pydantic import Field

from promptpotter.application.optimizer_contract import CycleRead, Initializer, NodeContext, SelectedOptimizer, Target
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.optimizer_state import StatePart
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.pool import BlockPool, DemoPool, kept
from promptpotter.domain.strict_model import StrictModel


class BlockPoolKnobs(StrictModel):
    active: Annotated[list[str], Knob(Estimand.SEARCH)] = Field(
        description="The prompt blocks L1 is shown and `mating` may draw a donor of, as paths. Of the phrasings earlier "
        "runs measured as a lift on this answer space: `*` for every campaign of the account, a campaign's id or name, "
        "`<campaign>/<field>`, or one phrasing's id. Of a set of blocks handed to a check-in: the name its file is kept "
        "under (its SHA-256 and extension), `<file>/<field>`, or `<file>/<block id>`; `<campaign>/asked` "
        "counts what that campaign asked of them, on any dataset, for `mating.left_empty`. None opens no other campaign and shows nothing. Read once, where a start or a fork names it; a path keeping "
        "nothing, or a campaign that cannot be read, is refused before anything is made."
    )


class DemoPoolKnobs(StrictModel):
    active: Annotated[list[str], Knob(Estimand.SEARCH)] = Field(
        min_length=1,
        description="The held-out rows in play: `*` for all, or a row's sample key. A key the demo split lacks is "
        "refused before any spend.",
    )


class _PoolInitializer(Initializer):
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Target})


class BlockPoolInitializer(_PoolInitializer):
    name: str = BlockPool.kind
    pool: ClassVar[type[BlockPool]] = BlockPool
    knobs: ClassVar[type[StrictModel]] = BlockPoolKnobs
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({BlockPool})

    def active(self, selected: SelectedOptimizer) -> list[str]:
        return selected.knobs_of(self.name, BlockPoolKnobs).active

    def initialize(self, ctx: NodeContext) -> None:
        target = ctx.read(Target)
        blocks = (block for node in target.schema.prompt_nodes() for block in target.pool_blocks(node))
        ctx.put(BlockPool(entries=tuple(dict.fromkeys(blocks))))


class DemoPoolInitializer(_PoolInitializer):
    name: str = DemoPool.kind
    pool: ClassVar[type[DemoPool]] = DemoPool
    knobs: ClassVar[type[StrictModel]] = DemoPoolKnobs
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({DemoPool})

    def active(self, selected: SelectedOptimizer) -> list[str]:
        return selected.knobs_of(self.name, DemoPoolKnobs).active

    def initialize(self, ctx: NodeContext) -> None:
        demo = ctx.read(Target).demo_split
        ctx.put(DemoPool(keys=kept(ctx.knobs(DemoPoolKnobs).active, (s.key for s in demo))))


MEMBERS = (BlockPoolInitializer(), DemoPoolInitializer())
