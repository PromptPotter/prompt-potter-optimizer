import json
from collections.abc import Mapping
from dataclasses import dataclass, fields
from functools import cached_property, lru_cache
from typing import Required, get_type_hints

from promptpotter.domain.judges import JudgeSpec
from promptpotter.domain.pipeline_params import NodeChain, PipelineParams
from promptpotter.domain.pipeline_schema import config_key
from promptpotter.domain.scoring import CELL_ROW, GradedParts, MeasuredCell
from promptpotter.domain.strict_model import FrozenModel, filed_dump
from promptpotter.domain.wire_record import typed_record
from promptpotter.shared.measurement_context import MeasurementRole


class ArchiveConfig(FrozenModel):
    """A configuration as its archive file holds it: nothing any dataset or answer says of it."""

    # ``PipelineSchema.sp_hash``, what the arm sends; never indexes entries.
    prompt_fields_id: str
    node_configs: NodeChain
    pipeline_params: PipelineParams

    @cached_property
    def config_key(self) -> str:
        """The archive's address: what its cells file under, the cell identity hashed in (a hot read: once per cell)."""
        return config_key(self.node_configs)

    @property
    def individual(self) -> str:
        """The individual measured, by what it sends: one spans an entry per cell identity, so it
        names a row to a reader and is never the archive's address (``config_key``)."""
        return self.prompt_fields_id


class ArchiveEntry(ArchiveConfig):
    """A configuration under ONE dataset; ``name`` and ``created_at`` are its first answer's."""

    dataset_hash: str
    name: str = ""
    created_at: str = ""


def _stated(row: Mapping[str, object], key: str) -> str:
    value = row.get(key)
    if type(value) is not str:
        raise TypeError(f"a filed answer states its {key}; this row holds {value!r}")
    return value


def _stamp(row: Mapping[str, object], key: str) -> str | None:
    return None if row.get(key) is None else _stated(row, key)


def _output_keys(row: Mapping[str, object]) -> dict[str, tuple[str, ...]]:
    value = row.get("output_keys")
    if not isinstance(value, dict) or not all(
        type(node) is str and isinstance(keys, list) and all(type(k) is str for k in keys)
        for node, keys in value.items()
    ):
        raise TypeError(f"a filed answer states its nodes' output_keys; this row holds {value!r}")
    return {node: tuple(keys) for node, keys in value.items()}


class Grading(FrozenModel):
    """What a cell was graded under: a config's ``evaluator`` and ``graded_parts``, the ``judges`` its parts read and
    the ``rows=origin`` values its line bound."""

    evaluator: dict[str, str]
    graded_parts: GradedParts
    judges: dict[str, JudgeSpec]
    bound: dict[str, float]


@lru_cache(maxsize=256)
def _grading(filed: str) -> Grading:
    """One value for every row that files it, as its walk filed one (`walk.py`): a held archive holds a config's
    evaluator once, never once an answer. Keyed on the text in its order, which `FiledAnswer.wire` writes back."""
    return Grading.model_validate(json.loads(filed))


@dataclass(frozen=True, slots=True)
class FiledAnswer:
    """Filed under ``(config_key, cell.sample_key)``; ``dataset_hash`` is the bank that measured it, ``output_keys``
    each node's outputs as the pipeline that answered declared them, ``grading`` the scoring it was graded under: a read
    opens the answer by what was filed, never today's declaration or a dataset's."""

    cell: MeasuredCell
    config_key: str
    dataset_hash: str
    role: MeasurementRole
    provenance: str
    created_at: str
    output_keys: Mapping[str, tuple[str, ...]]
    grading: Grading
    compaction: str | None = None
    purged: str | None = None

    @classmethod
    def from_wire(cls, row: Mapping[str, object]) -> FiledAnswer:
        """Refuses a key it does not declare, so a retired one is named where the row drops."""
        if undeclared := sorted(row.keys() - _FILED_KEYS):
            raise KeyError(f"a filed answer declares no {', '.join(undeclared)}")
        return cls(
            MeasuredCell.from_wire(row),
            config_key=_stated(row, "config_key"),
            dataset_hash=_stated(row, "dataset_hash"),
            role=MeasurementRole(_stated(row, "role")),
            provenance=_stated(row, "provenance"),
            created_at=_stated(row, "created_at"),
            output_keys=_output_keys(row),
            grading=_grading(json.dumps(row.get("grading"))),
            compaction=_stamp(row, "compaction"),
            purged=_stamp(row, "purged"),
        )

    def wire(self) -> dict[str, object]:
        out = {
            **self.cell.wire(),
            "config_key": self.config_key,
            "dataset_hash": self.dataset_hash,
            "role": self.role.value,
            "provenance": self.provenance,
            "created_at": self.created_at,
            "output_keys": {node: list(keys) for node, keys in self.output_keys.items()},
            "grading": filed_dump(self.grading),
        }
        if self.compaction is not None:
            out["compaction"] = self.compaction
        if self.purged is not None:
            out["purged"] = self.purged
        return out

    @property
    def answer(self) -> str:
        if (address := self.cell.answer) is None:
            raise TypeError(f"the answer to {self.cell.sample_key} carries no archive address")
        return address


_STAMPED = get_type_hints(FiledAnswer)
# The row `FiledAnswer.wire` writes, by wire key: the cell's keys laid flat beside each stamp.
FILED_ROW = typed_record(
    "FiledAnswerRecord",
    "A :class:`FiledAnswer` on the wire: its cell's keys laid flat beside each stamp.",
    {
        **get_type_hints(CELL_ROW, include_extras=True),
        **{
            f.name: _STAMPED[f.name] if f.default is None else Required[_STAMPED[f.name]]
            for f in fields(FiledAnswer)
            if f.name != "cell"
        },
    },
    module=__name__,
    open=False,
)
_FILED_KEYS = frozenset(FILED_ROW.__annotations__)
