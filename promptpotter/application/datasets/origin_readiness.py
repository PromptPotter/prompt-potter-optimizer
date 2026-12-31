import re
from typing import Literal, NamedTuple

from pydantic import Field, computed_field

from promptpotter.domain.checkin_draft import DraftFile, SetupStep
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.worded import Worded

SETUP_STEP_TITLES: Worded[SetupStep, str] = Worded(
    {
        SetupStep.OPTIMIZER: "Optimizer",
        SetupStep.DATA: "Data",
        SetupStep.GOAL: "Goal",
        SetupStep.SCORING: "Scoring",
        SetupStep.PIPELINE: "Pipeline",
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
    # The dataset's own rows propose it, so a resolver turn settles it, or offers its own in their place, or leaves it
    # to a person.
    by_rows: bool = False


#: THE checklist: every field the gate keys a gap by, and what a resolver may propose or ask.
CHECKLIST_FIELDS: dict[str, ChecklistField] = {
    "column.query": ChecklistField(("column_query",), SetupStep.DATA, "Read the input from “{}”", of_headers=True),
    "column.ground_truth": ChecklistField(
        ("column_ground_truth",), SetupStep.DATA, "Grade against “{}”", of_headers=True
    ),
    "answer_field": ChecklistField(("answer_field",), SetupStep.DATA, "Grade the answer's field “{}”"),
    "fixed_answers": ChecklistField(
        ("fixed_answers",), SetupStep.DATA, "Every answer is one of a fixed set: “{}”", by_rows=True
    ),
    "goal.within_s": ChecklistField(
        ("config", "goal", "within_s"), SetupStep.GOAL, "Aim for an answer within {} s", by_rows=True
    ),
    "goal.within_usd": ChecklistField(
        ("config", "goal", "within_usd"), SetupStep.GOAL, "Aim for an answer at ${} or less", by_rows=True
    ),
    "task_description": ChecklistField(("raw_task_description",), None, "Set the task: “{}”"),
}
_EVALUATOR_PART = re.compile(r"evaluator\.(?P<part>.+)")


def checklist_field(field: str) -> ChecklistField | None:
    if part := _EVALUATOR_PART.fullmatch(field):
        return ChecklistField(
            ("config", "evaluator", part["part"]), SetupStep.SCORING, f"Score {part['part']} by “{{}}”", by_rows=True
        )
    return CHECKLIST_FIELDS.get(field)


GapReason = Literal["unset", "proposed_unconfirmed", "conflict"]


class FieldGap(StrictModel):
    """One origin field that still blocks mint — also the ``422 origin_incomplete`` body's ``details.gaps``."""

    field: str = Field(description="Checklist field id, e.g. `column.query`.")
    reason: GapReason
    hint: str = Field(description="One operator-facing line on how to close it.")
    step: SetupStep | None = Field(description="The step whose fold closes it; null where the chat answers it.")

    @classmethod
    def of(cls, field: str, reason: GapReason, hint: str) -> FieldGap:
        return cls(field=field, reason=reason, hint=hint, step=CHECKLIST_FIELDS[field].step)

    @property
    def typed(self) -> str:
        """The `EditDraftPatch` path that closes it, as a person types it."""
        return ".".join(CHECKLIST_FIELDS[self.field].patch_path)


class OriginReadiness(StrictModel):
    """The mint gate's verdict; a surface gates Start on it and never re-derives it."""

    gaps: tuple[FieldGap, ...]

    @computed_field(description="True iff no field still blocks mint.")  # type: ignore[prop-decorator]
    @property
    def complete(self) -> bool:
        return not self.gaps


def column_gaps(draft: DraftFile) -> list[FieldGap]:
    """The gate's column clause: only past it may anything cut the upload's rows."""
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
        else:
            proposed = said is Provenance.PROPOSED
            asks = f"Confirm the {label} column (proposed {column!r})" if proposed else f"Pick the {label} column"
            hint = f"{asks}. The file has: {', '.join(draft.headers) or '<none>'}."
            gaps.append(FieldGap.of(key, "proposed_unconfirmed" if proposed else "unset", hint))
    if draft.column_query is not None and draft.column_query == draft.column_ground_truth:
        hint = "Input and target are the same column, so every answer trivially matches. Pick two different columns."
        gaps.append(FieldGap.of("column.ground_truth", "conflict", hint))
    return gaps
