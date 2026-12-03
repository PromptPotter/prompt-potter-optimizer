from __future__ import annotations

import re
from typing import TYPE_CHECKING, Literal, NamedTuple

from pydantic import Field, computed_field

from promptpotter.domain.checkin_draft import DraftFile, SetupStep
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    from promptpotter.application.pipeline_resolve import Resolution


SETUP_STEP_TITLES: Worded[SetupStep, str] = Worded(
    {
        SetupStep.OPTIMIZER: "Optimizer",
        SetupStep.DATA: "Data",
        SetupStep.SCORING: "Scoring",
        SetupStep.PIPELINE: "Pipeline",
        SetupStep.HEAD_TO_HEAD: "Head-to-head",
        SetupStep.RUN: "Run bounds",
    }
)
assert SETUP_STEP_TITLES.keys() == set(SetupStep)


class ChecklistField(NamedTuple):
    # The `EditDraftPatch` path one answer writes: a draft attribute, or a path into its `config`.
    patch_path: tuple[str, ...]
    # The step whose fold sets it; None where the chat answers it.
    step: SetupStep | None
    # What a proposal of a value reads as.
    proposal: str
    # Its answer is one of the upload's headers.
    of_headers: bool = False


#: THE checklist: every field the gate keys a gap by, and what a resolver may propose or ask.
CHECKLIST_FIELDS: dict[str, ChecklistField] = {
    "column.query": ChecklistField(
        ("column_query",), SetupStep.DATA, "Read the input from “{}”", of_headers=True
    ),
    "column.ground_truth": ChecklistField(
        ("column_ground_truth",), SetupStep.DATA, "Grade against “{}”", of_headers=True
    ),
    "task_description": ChecklistField(("raw_task_description",), None, "Set the task: “{}”"),
}
_NODE_MODEL = re.compile(r"node\.(?P<node>.+)\.model")


def checklist_field(field: str) -> ChecklistField | None:
    if node := _NODE_MODEL.fullmatch(field):
        return ChecklistField(
            ("config", "pipeline_overlay", node["node"], "model"),
            SetupStep.PIPELINE,
            f"Run {node['node']} on “{{}}”",
        )
    return CHECKLIST_FIELDS.get(field)


GapReason = Literal["unset", "proposed_unconfirmed", "conflict"]


class FieldGap(StrictModel):
    """One origin field that still blocks mint — also the ``422 origin_incomplete`` body's ``details.gaps``."""

    field: str = Field(description="Checklist field id, e.g. `column.query`.")
    reason: GapReason
    hint: str = Field(description="One operator-facing line on how to close it.")
    step: SetupStep | None = Field(
        description="The step whose fold closes it; null where the chat answers it."
    )

    @classmethod
    def of(cls, field: str, reason: GapReason, hint: str) -> FieldGap:
        if (row := checklist_field(field)) is None:
            raise ValueError(f"{field!r} is no checklist field (`CHECKLIST_FIELDS`)")
        return cls(field=field, reason=reason, hint=hint, step=row.step)


class OriginReadiness(StrictModel):
    """The mint gate's verdict; a surface gates Start on it and never re-derives it."""

    gaps: tuple[FieldGap, ...]

    @computed_field(description="True iff no field still blocks mint.")  # type: ignore[prop-decorator]
    @property
    def complete(self) -> bool:
        return not self.gaps


def origin_readiness(draft: DraftFile, pipeline: Resolution) -> OriginReadiness:
    """Over the *pipeline* the draft's declaration resolves to. Ready is not mintable: a node's
    required ``{{template vars}}`` are checked only at mint."""
    gaps = _column_gaps(draft)
    said = draft.field_provenance.get("task_description", Provenance.UNSET)
    if said is not Provenance.CONFIRMED or draft.raw_task_description is None:
        proposed = said is Provenance.PROPOSED
        gaps.append(
            FieldGap.of(
                "task_description",
                "proposed_unconfirmed" if proposed else "unset",
                "Describe what the prompt should do. [task framing]"
                + (" (proposed — confirm or correct)." if proposed else ""),
            )
        )
    gaps += [
        FieldGap.of(
            f"node.{node.name}.model",
            "unset",
            f"Set the model for LLM node {node.name!r} in the "
            f"{SETUP_STEP_TITLES[SetupStep.PIPELINE]} step.",
        )
        for node in pipeline.chain.nodes
        if node.is_llm and not pipeline.params.node(node.name).model
    ]
    return OriginReadiness(gaps=tuple(gaps))


def columns_confirmed(draft: DraftFile) -> bool:
    """The gate's column clause: only past it may anything cut the upload's rows."""
    return not _column_gaps(draft)


def _column_gaps(draft: DraftFile) -> list[FieldGap]:
    gaps: list[FieldGap] = []
    for key, column, label in (
        ("column.query", draft.column_query, "input"),
        ("column.ground_truth", draft.column_ground_truth, "target"),
    ):
        said = draft.field_provenance.get(key, Provenance.UNSET)
        if said is Provenance.CONFIRMED and column is not None and column in draft.headers:
            if (row := draft.first_blank_row.get(column)) is not None:
                hint = (
                    f"Row {row} has an empty “{column}” cell, and every row needs both columns. "
                    "Pick another column, or fill the cell and upload the file again."
                )
                gaps.append(FieldGap.of(key, "conflict", hint))
        elif said is Provenance.PROPOSED:
            hint = f"Confirm the {label} column (proposed {column!r})."
            gaps.append(FieldGap.of(key, "proposed_unconfirmed", hint))
        else:
            hint = (
                f"Pick which uploaded column is the {label}. "
                f"Available: {', '.join(draft.headers) or '<none>'}."
            )
            gaps.append(FieldGap.of(key, "unset", hint))
    if draft.column_query is not None and draft.column_query == draft.column_ground_truth:
        hint = (
            "Input and target are the same column, so every answer trivially matches. "
            "Pick two different columns."
        )
        gaps.append(FieldGap.of("column.ground_truth", "conflict", hint))
    return gaps
