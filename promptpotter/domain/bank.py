import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from typing import Any

from pydantic import ConfigDict, JsonValue, PrivateAttr

from promptpotter.domain.scoring import all_verifier_graded
from promptpotter.domain.strict_model import FrozenModel, StrictModel, filed_dump
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.hashing import dataset_hash, stable_hash


class Sample(StrictModel):
    # `extra="ignore"`: a dataset row carries whatever columns the operator's file had.
    model_config = ConfigDict(extra="ignore")

    id: int
    query: str
    # ``None`` DECLARES a verifier-graded cell; a placeholder string reads as a MISS on every row.
    ground_truth: str | None

    # The bare question, where ``query`` also carries context a grader must not read; else ``None``.
    question: str | None = None

    # Part of the SAMPLE's content address, never the instrument's: there, a growing panel re-keys every shared cell.
    source_pin: dict[str, JsonValue] | None = None

    # The columns its dataset keeps for a prompt to name (`Bank.fills`), never its answer.
    kept_columns: dict[str, str] | None = None

    # Where the row sits, never what it is: out of `key`, so its cells replay under any membership. ``None`` says
    # nothing: a split ranks it (`bench.py::partition_bank`).
    held_out: bool | None = None

    # A person's act on the row (`tenant_dataset_store.py::AddedRow`), out of `key` too. One taken out keeps its slot
    # and its rank, so no other row changes sides, and is asked nowhere.
    added: bool = False
    taken_out: bool = False

    # The benchmark this row measures, read raw: ``None`` is the one it is filed under. Out of `key`.
    measured_dataset: str | None = None

    # Hashed once, at validation: every read of a cell's address takes it.
    _key: str = PrivateAttr()

    def model_post_init(self, _ctx: object) -> None:
        self._key = sample_key(
            query=self.query, ground_truth=self.ground_truth, question=self.question, source_pin=self.source_pin
        )
        if self.kept_columns:
            self._key = stable_hash([self._key, self.kept_columns])

    @property
    def key(self) -> str:
        return self._key

    @property
    def question_key(self) -> str:
        """THE spelling of whether two rows are one question: what each asks, its kept columns too, never its answer."""
        return stable_hash([self.query.strip(), {name: v.strip() for name, v in (self.kept_columns or {}).items()}])

    def banked(self) -> dict[str, JsonValue]:
        return filed_dump(self, exclude={"id"}, exclude_defaults=True)

    @classmethod
    def from_dict(cls, data: dict[str, Any], fallback_id: int | None = None) -> Sample:
        if "id" not in data and fallback_id is not None:
            data = {**data, "id": fallback_id}
        return cls(**data)


class BankFacts(FrozenModel):
    """What a bank tells its grader: made by `Bank.facts`, filed flat at the draw (`PartitionRecord`)."""

    dataset_hash: str
    # What every reader compiles its evaluator under.
    verifier_graded: bool
    # What every reader reads its replies by; ``None`` where the bank is open.
    closed_labels: tuple[str, ...] | None
    # `protocol.py::Connector.two_valued_observations` of the experiment its rows are asked in.
    two_valued_observations: frozenset[str]


_MAX_PROPOSED_ANSWERS = 40


@dataclass(frozen=True, slots=True)
class Bank:
    """Rows by content: a row's slot is its position, so ``dataset_hash`` names every slot too."""

    samples: tuple[Sample, ...]
    dataset_hash: str
    position_of: Mapping[str, int]
    # Its definition's or its check-in's ``fixed_answers``, ``None`` where neither says: a statement about the rows,
    # never one of them, so out of `dataset_hash`.
    fixed_answers: bool | None = None

    @classmethod
    def of(cls, rows: Iterable[Sample]) -> Bank:
        samples = tuple(row if row.id == slot else row.model_copy(update={"id": slot}) for slot, row in enumerate(rows))
        _refuse_kept(samples)
        return cls(samples, dataset_hash(samples), {s.key: s.id for s in samples})

    @classmethod
    def read(cls, rows: Iterable[Mapping[str, Any]]) -> Bank:
        return cls.of(banked_row(slot, row) for slot, row in enumerate(rows))

    @property
    def repeats_answers(self) -> bool:
        """Whether its rows look like a taxonomy's, the evidence a check-in proposes a fixed set on: labels repeat at
        any size, while sums and spans repeat too, only less (0.44 distinct a row, measured). Every cell sends the
        list, so a longer one is stated by a person or a definition, never proposed."""
        return 2 <= len(self.distinct_truths) <= min(_MAX_PROPOSED_ANSWERS, len(self.samples) // 3)

    def stating(self, fixed_answers: bool | None) -> Bank:
        return replace(self, fixed_answers=fixed_answers)

    def banked(self) -> list[dict[str, JsonValue]]:
        return [row.banked() for row in self.samples]

    def facts(self, two_valued: frozenset[str]) -> BankFacts:
        return BankFacts(
            dataset_hash=self.dataset_hash,
            verifier_graded=self.verifier_graded,
            closed_labels=self.closed_labels,
            two_valued_observations=two_valued,
        )

    @property
    def verifier_graded(self) -> bool:
        """The ONE answer to whether the bank carries no label; its mint records it (`PartitionRecord`)."""
        return all_verifier_graded(s.ground_truth for s in self.samples)

    @property
    def closed_labels(self) -> tuple[str, ...] | None:
        """THE closed label set its truths are; ``None`` where nothing states they are one. Its mint records it."""
        return self.distinct_truths if self.fixed_answers else None

    @property
    def distinct_truths(self) -> tuple[str, ...]:
        return tuple(sorted({truth for s in self.asked if (truth := (s.ground_truth or "").strip())}))

    @property
    def asked(self) -> tuple[Sample, ...]:
        """Its rows but the ones taken out."""
        return tuple(s for s in self.samples if not s.taken_out)

    def fills(self, row: Sample) -> dict[str, str]:
        """What *row* fills in a prompt, by name: the question, the closed answers, its kept columns, which win a name."""
        labels = {"labels": "\n".join(self.closed_labels)} if self.closed_labels else {}
        return {"query": row.query, "question": row.question or row.query, **labels, **(row.kept_columns or {})}

    def names_on(self, declared: Iterable[str]) -> tuple[str, ...]:
        """THE names a prompt may hold on a node whose backend fills *declared*, those first."""
        return tuple(dict.fromkeys((*declared, *(name for row in self.samples[:1] for name in self.fills(row)))))


def _refuse_kept(samples: tuple[Sample, ...]) -> None:
    """A column no `{{name}}` spells, and the answer's under any header: it differs, and ends every row's truth."""
    for name in (samples and samples[0].kept_columns) or ():
        rows = [((s.kept_columns or {})[name].strip().casefold(), (s.ground_truth or "").casefold()) for s in samples]
        told = len({value for value, _ in rows}) > 1 and all(value and truth.endswith(value) for value, truth in rows)
        if told or re.search(r"[{}]", name):
            why = "it holds the right answer" if told else "a kept name holds no brace"
            raise OperatorInputError(f"column {name!r} cannot be kept: {why}", code="source_incomplete")


def banked_row(slot: int, row: Mapping[str, object]) -> Sample:
    """A banked row is this build's own write, so a key ``Sample`` does not declare is refused, never
    ignored; the store names the bank it read it from."""
    if undeclared := sorted(row.keys() - Sample.model_fields.keys()):
        raise ValueError(
            f"row {slot} carries {', '.join(undeclared)}: a build whose rows declared other fields wrote it"
        )
    return Sample.model_validate({**row, "id": slot})


#: How wide a row's slot is printed; served, so the browser's `lib/format.ts::fmtSampleTag` pads alike.
SAMPLE_TAG_DIGITS = 3


def sample_tag(position: int) -> str:
    """A row's slot as every surface prints it: ``#007``."""
    return f"#{position:0{SAMPLE_TAG_DIGITS}d}"


def sample_key(
    *, query: str, ground_truth: str | None, question: str | None, source_pin: dict[str, JsonValue] | None
) -> str:
    """Position and dataset name are not in it; normalized as a measured row stores these fields, so the two agree."""
    return stable_hash(
        {"query": query, "ground_truth": ground_truth or "", "question": question or None, "source_pin": source_pin}
    )
