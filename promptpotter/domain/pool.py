"""A pool is the entries a variation node may draw from, banked so a round reads only what its own state holds.

Each pool is a ``StateSlice`` of one kind from one ``PoolSource``, banking what a reader draws.
"""

import enum
import json
from collections import Counter
from collections.abc import Collection, Iterable, Mapping
from typing import ClassVar, NamedTuple

from pydantic import Field

from promptpotter.domain.bank import Sample
from promptpotter.domain.optimizer_state import StateSlice
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.bounded_parse import parse_bounded
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded


class PoolSource(enum.StrEnum):
    # The blocks runs earned, which move under a running campaign, and those handed in: the pool banks its entries whole.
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
    # The set or campaign `block_pool.active` kept a block of; a shot has none.
    source: str = ""
    # The answers a block had in the campaigns `block_pool.active` names as `<campaign>/asked`, as the start was laid.
    answers: int = 0

    @property
    def field(self) -> str:
        """The prompt field a block is written in."""
        return self.id.partition(".")[0]


def read_blocks(text: str) -> tuple[PoolEntry, ...]:
    """The blocks a file lists, a line a block: a JSON object of its prompt ``field`` and its ``text``, whatever else it
    says unread. None where no line is one; where one is, the file is a set, and a line that is none is refused."""
    blocks, refused = dict[str, PoolEntry](), list[str]()
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        try:
            said = parse_bounded(json.loads, line)
        except ValueError:
            said = None
        field, block = (said.get("field"), said.get("text")) if isinstance(said, dict) else (None, None)
        if field not in PROMPT_FIELDS:
            refused.append(f"line {number} names no prompt field: its `field` is one of {', '.join(PROMPT_FIELDS)}")
        elif not isinstance(block, str) or not block.strip():
            refused.append(f"line {number} holds no `text`")
        elif (at := entry_id(field, block)) in blocks:
            refused.append(f"line {number} holds a block the set already lists")
        else:
            blocks[at] = PoolEntry(id=at, text=block)
    if blocks and refused:
        raise ValueError(refused[0])
    return tuple(blocks.values())


def laid_in(field: str, text: str, blocks: Iterable[PoolEntry]) -> set[PoolEntry]:
    """The *blocks* a prompt's *field* is joined of, each whole between its blank lines and the longest first: one that
    stands inside another drawn is not drawn itself."""
    found, left = set[PoolEntry](), f"\n\n{text}\n\n"
    for block in sorted(blocks, key=lambda b: len(b.text), reverse=True):
        if block.field == field and (whole := f"\n\n{block.text}\n\n") in left:
            found.add(block)
            left = left.replace(whole, "\n\n\0\n\n")
    return found


def asked(blocks: Collection[PoolEntry], rounds: Iterable[Round]) -> tuple[PoolEntry, ...]:
    """*blocks*, each one's answers raised by those *rounds* got of a prompt it is laid in, never by how one came out. An
    arm a fork's chain carries again counts once."""
    arms = {
        (rr.round, key, arm.individual.id): (arm, rr.folds.get(key)) for rr in rounds for key, arm in rr.arms.items()
    }
    had = Counter[PoolEntry]()
    for arm, fold in arms.values():
        texts = [said for prompt in arm.individual.prompts.values() for said in prompt.fields.items()]
        held = set[PoolEntry]().union(*(laid_in(field, text, blocks) for field, text in texts))
        had.update(dict.fromkeys(held, 0 if fold is None else fold.walked))
    return tuple(block.model_copy(update={"answers": block.answers + had[block]}) for block in blocks)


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
