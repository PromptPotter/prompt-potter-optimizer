"""A check-in draft's `draft.json`, as its reader and its `data_root.py::KINDS` row take it."""

from collections.abc import Collection
from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import Field, PrivateAttr

from promptpotter.domain.command_payloads import EditDraftCampaignPayload
from promptpotter.domain.connector import ConnectorName
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.clock import utcnow_iso


class UploadBasis(FrozenModel):
    """An uploaded table, run on the connector the operator picked."""

    kind: Literal["upload"] = "upload"
    connector: ConnectorName
    # The kept file's name under `TenantDatasetStore.upload_path`.
    kept: str
    # A pipeline its connector declares (`EditDraftPatch.mode`); `None` runs its upload chain.
    chain: tuple[str, ...] | None = None


class DatasetBasis(FrozenModel):
    """A committed dataset, run on the backend its definition names."""

    kind: Literal["dataset"] = "dataset"
    dataset: str
    # The origin it was opened from (`Campaign.origin_id`); `None`: a pick of the dataset, which a pick reopens.
    opened_from_origin: str | None = None


type DraftBasis = Annotated[UploadBasis | DatasetBasis, Field(discriminator="kind")]


class SetupStep(StrEnum):
    """The check-in's steps in the order a check-in shows them, keyed as `setup_schema` keys them."""

    OPTIMIZER = "optimizer"
    DATA = "data"
    SCORING = "scoring"
    PIPELINE = "pipeline"
    RUN = "run"


class CheckinQuestion(StrictModel):
    """A resolver question one answer closes, projected through `CHECKLIST_FIELDS`."""

    field: str
    path: list[str] = Field(description="The `EditDraftPatch` path the answer is written at.")
    step: SetupStep | None
    prompt: str
    options: list[str] = Field(description="The answers it takes; empty is free text.")


class OriginLastResolution(StrictModel):
    """One resolver turn's own output. Its findings ride ``OriginResolution.raised`` as commands."""

    assessment: str
    questions: list[CheckinQuestion]
    recap: str = Field(description="Set only on a `ready` turn.")


class RaisedCommand(StrictModel):
    """One proposal, already the command a click fires. The assistant offers it and never fires it."""

    kind: Literal["edit-draft-campaign"] = "edit-draft-campaign"
    payload: EditDraftCampaignPayload
    field: str = Field(description="The checklist field it settles (`FieldGap.field`).")
    label: str = Field(description="What the proposal does, in `CHECKLIST_FIELDS`' words.")
    evidence: str = Field(description="The citation backing the proposal.")

    @classmethod
    def of(cls, draft_id: str, patch: EditDraftPatch, field: str, label: str, evidence: str) -> RaisedCommand:
        payload = EditDraftCampaignPayload(draft_id=draft_id, patch=patch)
        return cls(payload=payload, field=field, label=label, evidence=evidence)


class OriginResolution(StrictModel):
    """The last resolver turn, kept on its draft; the mint gate is recomputed on every read."""

    last_resolution: OriginLastResolution | None = Field(
        default=None, description="Null until a resolver turn, and once other columns make another task of the rows."
    )
    raised: list[RaisedCommand] = Field(default_factory=list, description="Proposals the last turn left unclicked.")
    degraded_cause: str | None = Field(default=None, description="Why the last turn came back thin or empty, or null.")

    def task_questions(self) -> list[str]:
        """Its open questions on the task: each stands until an answer or the next turn, whatever text the task takes."""
        asked = [] if self.last_resolution is None else self.last_resolution.questions
        return [question.prompt for question in asked if question.field == "task_description"]

    def past(self, settled: Collection[str], changed: Collection[str], answered: Collection[str]) -> OriginResolution:
        """What an edit leaves of it: less each question it *answered*, each proposal and question on a field it
        *settled*, and each proposal over the config it *changed*; nothing past a change of columns, which every word
        of it read."""
        if self.last_resolution is None or {"basis", "column_query", "column_ground_truth"} & set(changed):
            return OriginResolution()
        turn = self.last_resolution
        standing = set(self.task_questions()) - set(answered)
        questions = [asked for asked in turn.questions if asked.prompt in standing or asked.field not in settled]
        moot = "config" in changed
        raised = [
            c for c in self.raised if c.field not in settled and not (moot and c.payload.patch.config is not None)
        ]
        return OriginResolution(
            last_resolution=turn.model_copy(update={"questions": questions, "recap": ""}), raised=raised
        )


class DroppedFile(FrozenModel):
    """A file beside the rows, as the check-in's model reads it."""

    filename: str
    text: str
    # The inputs of the rows it quoted, left out of its text: a held-out one may be among them.
    rows_left_out: int


class HeldDraft(FrozenModel):
    """What a draft holds that its wire serves as held; every other served field is a read of the draft."""

    slug: str
    n_samples: int
    sample_preview: tuple[dict[str, str], ...] = Field(description="The upload's head, keyed by the RAW `headers`.")
    raw_task_description: str | None = Field(description="The task; null until one is set.")
    created_at: str
    headers: tuple[str, ...]
    column_query: str | None = Field(description="The input header; null until one is set.")
    column_ground_truth: str | None = Field(description="The target header; null until one is set.")
    fixed_answers: bool | None = Field(
        description="Whether its answers are a fixed set; null until this check-in says."
    )
    field_provenance: dict[str, Provenance] = Field(description="By checklist field id; none mints until `confirmed`.")
    origin_prompts: dict[str, dict[str, str]] = Field(description="Per active step, its origin prompt's fields.")


class DraftFile(HeldDraft):
    """`draft.json`. ``config`` is a partial `CampaignConfig`: the draft's edit layer over its basis
    (`pipeline_resolve.py::DraftSource.layers`)."""

    # Its address: the directory `DraftStore` keeps it in, stamped by `at`.
    _draft_id: str = PrivateAttr()
    basis: DraftBasis
    config: dict[str, Any]
    updated_at: str
    # Per header, the first row (1-based, file order) whose cell is blank: that column cuts no bank.
    first_blank_row: dict[str, int]
    decomposed_task_context: dict[str, Any]
    answer_terms: tuple[str, ...]
    files: tuple[DroppedFile, ...] = ()
    # A file or an answer came since the last turn.
    unread: bool = False
    # A resolver turn has run on it: an edit keeps it, so a reopen reviews, never re-resolves.
    resolver_ran: bool
    # What the last turn left and no edit since has answered (`patch`).
    resolution: OriginResolution = Field(default_factory=OriginResolution)

    def at(self, draft_id: str) -> DraftFile:
        addressed = self.model_copy()
        addressed._draft_id = draft_id
        return addressed

    @property
    def draft_id(self) -> str:
        return self._draft_id

    @property
    def dataset_name(self) -> str:
        """The dataset it was cut from, or an upload's, minted under its slug."""
        return self.basis.dataset if isinstance(self.basis, DatasetBasis) else self.slug

    def resolver_owed(self) -> bool:
        """No turn ever set it up, so a revisit never re-buys one or re-proposes authored prompts; or a file or
        an answer came that none has read."""
        return not (self.resolver_ran or self.authored_prompts()) or self.unread

    def confirmed_task(self) -> str:
        assert self.raw_task_description is not None, "a Start passed a gate holding no task"
        return self.raw_task_description

    def authored_prompts(self) -> bool:
        # Wiped strings count as blank: emptied fields read unauthored, as an empty map does.
        return any(t.strip() for fields in self.origin_prompts.values() for t in fields.values())

    def committed_prompts(self, chain: PipelineSchema) -> dict[str, dict[str, str]]:
        """Over the *chain* the draft runs. The raw task, where held, seeds `instruction` only on a chain
        of ONE prompt node that declares it, and only where that node holds no authored text."""
        nodes, task = chain.prompt_nodes(), self.raw_task_description
        committed = {}
        for node in nodes:
            fields = dict(self.origin_prompts.get(node.name, {}))
            seeds = len(nodes) == 1 and "instruction" in node.prompt_fields
            if seeds and task and not any(text.strip() for text in fields.values()):
                fields = {"instruction": task}
            committed[node.name] = fields
        return committed

    def patch(
        self, provenance: dict[str, Provenance] | None = None, *, answered: Collection[str] = (), **changes: object
    ) -> DraftFile:
        """Every edit leaves what it did not answer of the last turn (`OriginResolution.past`), which a turn's own patch
        sets; another target column clears what was said of the old one's answers."""
        retargeted = changes.get("column_ground_truth", self.column_ground_truth) != self.column_ground_truth
        return self.model_copy(
            update={
                "updated_at": utcnow_iso(),
                "resolution": self.resolution.past(provenance or {}, changes, answered),
                **({"fixed_answers": None} if retargeted else {}),
                "field_provenance": {**self.field_provenance, **(provenance or {})},
                **changes,
            }
        )
