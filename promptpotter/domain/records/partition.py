from collections.abc import Iterable, Sequence
from functools import cached_property
from typing import Literal

from promptpotter.domain.bank import BankFacts, Sample
from promptpotter.domain.bench import BankPartition, DatasetSplit, bench_split
from promptpotter.domain.paired_reading import CellSet
from promptpotter.domain.pipeline_params import CellIdentity
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.scoring import ANSWER_SPACE_CAP


def answer_space_of(search: Iterable[Sample], dataset: str) -> str:
    """The answers *search* takes. An open space is the ABSENCE of a shape: keyed by its dataset, it transfers nowhere
    else."""
    distinct = {row.ground_truth for row in search if isinstance(row.ground_truth, str) and row.ground_truth}
    return "|".join(sorted(distinct)) if 0 < len(distinct) <= ANSWER_SPACE_CAP else f"OPEN:{dataset}"


class PartitionRecord(BankFacts, CycleRecord):
    """The partition a cycle's mint drew, as slots in its bank; a fork reads its parent's off the chain."""

    record_type: Literal["bank_partition"] = "bank_partition"
    # `paired_reading.py::instrument_of` at the draw: its cells' identity is filed, never a point's.
    instrument_id: str
    # The whole identity its cells were graded under: a resume or an arm under a moved one refuses.
    cell_identity: CellIdentity
    split: DatasetSplit
    # `answer_space_of` its search split: what a phrasing earned here was earned on.
    answer_space: str
    search_ids: list[int]
    bench_ids: list[int]
    # The held-out content two campaigns are compared on.
    bench_rows: CellSet
    demo_ids: list[int]
    validation_ids: list[int]

    @classmethod
    def of(
        cls,
        partition: BankPartition,
        *,
        facts: BankFacts,
        instrument_id: str,
        cell_identity: CellIdentity,
        dataset: str,
    ) -> PartitionRecord:
        return cls(
            **dict(facts),
            instrument_id=instrument_id,
            cell_identity=cell_identity,
            split=partition.split,
            answer_space=answer_space_of(partition.search, dataset),
            search_ids=[s.id for s in partition.search],
            bench_ids=[s.id for s in partition.bench],
            bench_rows=bench_split((s.key for s in partition.bench), facts.dataset_hash),
            demo_ids=[s.id for s in partition.demo],
            validation_ids=[s.id for s in partition.validation],
        )

    def asking(self, bench: Sequence[Sample]) -> PartitionRecord:
        """It with its held-out rows cut to *bench*."""
        rows = bench_split((s.key for s in bench), self.dataset_hash)
        return self.model_copy(update={"bench_ids": [s.id for s in bench], "bench_rows": rows})

    def restored(self, bank: Sequence[Sample]) -> BankPartition:
        """*bank* is the one ``dataset_hash`` names, so a slot is its position."""
        return BankPartition(
            split=self.split,
            search=tuple(bank[i] for i in self.search_ids),
            bench=tuple(bank[i] for i in self.bench_ids),
            demo=tuple(bank[i] for i in self.demo_ids),
            validation=tuple(bank[i] for i in self.validation_ids),
        )

    @cached_property
    def bank_ids(self) -> frozenset[int]:
        return frozenset([*self.search_ids, *self.bench_ids, *self.demo_ids, *self.validation_ids])
