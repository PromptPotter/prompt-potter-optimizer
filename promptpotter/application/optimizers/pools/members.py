"""The pool initializers, the one roster a manifest's `run_init` walk names: each writes its pool once, before round 0's adapters read it."""

from collections.abc import Sequence
from typing import Annotated, ClassVar

from pydantic import Field

from promptpotter.application.optimizer_contract import CycleRead, Initializer, NodeContext, SelectedOptimizer, Target
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.optimizer_state import StatePart
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.pool import EARNED_SOURCE, BlockPool, DemoPool, PoolEntry, entry_id, kept, unnamed
from promptpotter.domain.strict_model import StrictModel


class PoolKnobs(StrictModel):
    active: Annotated[list[str], Knob(Estimand.SEARCH)] = Field(
        min_length=1,
        description="The entries in play, as paths: `*` for all, an entry's content id, or a "
        f"leading run of its group, a block's `field/{EARNED_SOURCE}`; a shot's sample key. A path "
        "keeping nothing is refused before any spend, except a block's, mined at run init.",
    )


class _PoolInitializer(Initializer):
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    knobs: ClassVar[type[StrictModel]] = PoolKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Target})

    def active(self, selected: SelectedOptimizer) -> list[str]:
        return selected.knobs_of(self.name, PoolKnobs).active


class BlockPoolInitializer(_PoolInitializer):
    name: str = BlockPool.kind
    pool: ClassVar[type[BlockPool]] = BlockPool
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({BlockPool})

    def held(self, _demo: Sequence[Sample] | None) -> list[PoolEntry]:
        # Earned blocks are mined at run init, so none is known before it.
        return []

    def refusal(self, selected: SelectedOptimizer, closed: bool, _demo: Sequence[Sample] | None) -> str | None:
        if bad := [p for p in self.active(selected) if p != "*" and p.partition("/")[2] != EARNED_SOURCE]:
            return f"{self.name}.active names {bad}; a block is named `*` or `field/{EARNED_SOURCE}`"
        if closed:
            return (
                f"{self.name} holds no entry a `closed` reader may name: earned blocks are mined at run init and may "
                "be none"
            )
        return None

    def initialize(self, ctx: NodeContext) -> None:
        held = [
            PoolEntry(id=entry_id(field, text), group=(field, EARNED_SOURCE), text=text)
            for field, texts in ctx.read(Target).earned_blocks().items()
            for text in texts
        ]
        active = set(kept(ctx.knobs(PoolKnobs).active, ((e.id, e.group) for e in held)))
        ctx.put(BlockPool(entries=tuple(e for e in held if e.id in active)))


class DemoPoolInitializer(_PoolInitializer):
    name: str = DemoPool.kind
    pool: ClassVar[type[DemoPool]] = DemoPool
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({DemoPool})

    def held(self, demo: Sequence[Sample] | None) -> list[PoolEntry]:
        # The split is drawn at mint, so at load no key is known.
        return [PoolEntry(id=s.key, group=(), text=s.query) for s in demo or ()]

    def refusal(self, selected: SelectedOptimizer, _closed: bool, demo: Sequence[Sample] | None) -> str | None:
        # A partition's size is its split's declaration, so only its names are refused.
        held = [(e.id, e.group) for e in self.held(demo)]
        if demo is not None and (bad := unnamed(self.active(selected), held)):
            return f"{self.name}.active names {bad}, which the demo partition lacks"
        return None

    def initialize(self, ctx: NodeContext) -> None:
        demo = ctx.read(Target).demo_split
        ctx.put(DemoPool(keys=kept(ctx.knobs(PoolKnobs).active, ((s.key, ()) for s in demo))))


MEMBERS = (BlockPoolInitializer(), DemoPoolInitializer())
