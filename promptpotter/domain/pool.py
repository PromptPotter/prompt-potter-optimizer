"""A pool is the entries a variation node may draw from, banked so a round reads only what its own state holds.

Each pool is a ``StateSlice`` of one kind from one ``PoolSource``, banking what a reader draws.
"""

import enum
from collections.abc import Collection, Iterable, Mapping
from typing import ClassVar, NamedTuple

from pydantic import Field

from promptpotter.domain.bank import Sample
from promptpotter.domain.optimizer_state import StateSlice
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded


class PoolSource(enum.StrEnum):
    # The blocks runs earned: they move under a running campaign, so the pool banks its entries whole.
    EARNED = "earned"
    # The cycle's demo split, pinned by its bank's hash: the pool banks sample keys.
    PARTITION = "partition"


class PoolSourceInfo(NamedTuple):
    """What its `active` paths name, by where its entries come from."""

    one: str
    many: str
    in_play: str


POOL_SOURCE_INFO: Worded[PoolSource, PoolSourceInfo] = Worded(
    {
        PoolSource.EARNED: PoolSourceInfo("campaign", "campaigns", "Phrasings in play"),
        PoolSource.PARTITION: PoolSourceInfo("row", "rows", "Rows in play"),
    }
)


def entry_id(field: str, text: str) -> str:
    """A block's id is its content: an edited text is a new entry, never the old id re-pointed."""
    return f"{field}.{stable_hash(text, length=10)}"


class PoolEntry(FrozenModel):
    # A block's leads with its field (`entry_id`); a shot's is its sample key.
    id: str
    text: str


class PoolOffer(FrozenModel):
    """One path an initializer's `active` knob may name."""

    path: str = Field(description="The value to write into `active`")
    label: str = Field(description="What the path reads as, cut")
    entries: int | None = Field(default=None, description="How many entries `*` keeps; null where nothing counted them")


def kept(paths: Collection[str], ids: Iterable[str]) -> tuple[str, ...]:
    """The *ids* some path keeps, ``*`` or the id itself, in source order."""
    return tuple(i for i in ids if "*" in paths or i in paths)


class Pool(StateSlice, kind=None):
    source: ClassVar[PoolSource]
    writers = "many"


class BlockPool(Pool, kind="block_pool"):
    source: ClassVar[PoolSource] = PoolSource.EARNED
    # Required, so a reader no walked initializer writes for is refused at load.
    entries: tuple[PoolEntry, ...]


class DemoPool(Pool, kind="demo_pool"):
    source: ClassVar[PoolSource] = PoolSource.PARTITION
    keys: tuple[str, ...]

    def drawn(self, demo: Mapping[str, Sample]) -> tuple[Sample, ...]:
        """Its rows in draw order, off the cycle's demo split."""
        return tuple(demo[key] for key in self.keys)
