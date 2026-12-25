from collections.abc import Sequence
from functools import cached_property
from typing import Literal

from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import BankPartition, DatasetSplit, bench_split
from promptpotter.domain.paired_reading import CellSet
from promptpotter.domain.pipeline_params import CellIdentity
from promptpotter.domain.records import CycleRecord


class PartitionRecord(CycleRecord):
    """The partition a cycle's mint drew, as slots in its bank; a fork reads its parent's off the chain."""

    record_type: Literal["bank_partition"] = "bank_partition"
    dataset_hash: str
    # `bank.py::Bank.verifier_graded` at the draw: what every reader compiles its evaluator under.
    verifier_graded: bool
    # `bank.py::Bank.closed_labels` at the draw: what every reader reads its replies by.
    closed_labels: tuple[str, ...] | None
    # `protocol.py::Connector.two_valued_observations` of its experiment at the draw.
    two_valued_observations: frozenset[str]
    # `paired_reading.py::instrument_of` at the draw: its cells' identity is filed, never a point's.
    instrument_id: str
    # The whole identity its cells were graded under: a resume or an arm under a moved one refuses.
    cell_identity: CellIdentity
    split: DatasetSplit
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
        dataset_hash: str,
        verifier_graded: bool,
        closed_labels: tuple[str, ...] | None,
        two_valued_observations: frozenset[str],
        instrument_id: str,
        cell_identity: CellIdentity,
    ) -> PartitionRecord:
        return cls(
            dataset_hash=dataset_hash,
            verifier_graded=verifier_graded,
            closed_labels=closed_labels,
            two_valued_observations=two_valued_observations,
            instrument_id=instrument_id,
            cell_identity=cell_identity,
            split=partition.split,
            search_ids=[s.id for s in partition.search],
            bench_ids=[s.id for s in partition.bench],
            bench_rows=bench_split((s.key for s in partition.bench), dataset_hash),
            demo_ids=[s.id for s in partition.demo],
            validation_ids=[s.id for s in partition.validation],
        )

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
