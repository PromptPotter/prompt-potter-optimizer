"""A check-in draft's `draft.json`, as its reader and its `data_root.py::KINDS` row take it."""

from collections.abc import Collection
from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import Field, PrivateAttr

from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import EditDraftCampaignPayload, OpenForkDraftPayload
from promptpotter.domain.connector import ConnectorName
from promptpotter.domain.cycle_paths import CycleAddress
from promptpotter.domain.draft_edit import EditDraftPatch, StartAsked
from promptpotter.domain.opt_search_point import Author, NodePrompt, Variation, wrote
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_schema import ANSWER_FIELDS_KEY, OUTPUT_SCHEMA_KEY, PipelineSchema
from promptpotter.domain.search_point import named
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import OperatorInputError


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


class ForkBasis(FrozenModel):
    """A cycle a fork is cut from, as `open-fork-draft` named the cut."""

    kind: Literal["fork"] = "fork"
    address: CycleAddress
    round: int
    candidate_id: str
    keep_rounds: bool
    reason: str


type DraftBasis = Annotated[UploadBasis | DatasetBasis | ForkBasis, Field(discriminator="kind")]


class SetupStep(StrEnum):
    """The check-in's steps in the order a check-in shows them."""

    OPTIMIZER = "optimizer"
    DATA = "data"
    GOAL = "goal"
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

    def past(self, settled: Collection[str], answered: Collection[str]) -> OriginResolution:
        """What an edit leaves of it: less each question it *answered*, and each proposal and question on a field it
        *settled*."""
        if (turn := self.last_resolution) is None:
            return self
        standing = set(self.task_questions()) - set(answered)
        questions = [asked for asked in turn.questions if asked.prompt in standing or asked.field not in settled]
        return OriginResolution(
            last_resolution=turn.model_copy(update={"questions": questions, "recap": ""}),
            raised=[c for c in self.raised if c.field not in settled],
            degraded_cause=self.degraded_cause,
        )


class DroppedFile(FrozenModel):
    """A file beside the rows, as the check-in's model reads it."""

    filename: str
    text: str
    sheet: str
    # The inputs of the rows it quoted, left out of its text: a held-out one may be among them.
    rows_left_out: int
    # The kept file's name, whose own text is laid where it is the prompt in use.
    kept: str
    # Whether it is a set of prompt blocks (`pool.py::read_blocks`), which that model reads nothing of.
    block_set: bool
    press: str


class HeldDraft(FrozenModel):
    """What a draft holds that its wire serves as held; every other served field is a read of the draft."""

    slug: str
    n_samples: int
    sample_preview: tuple[dict[str, str], ...] = Field(description="The upload's head, keyed by the RAW `headers`.")
    raw_task_description: str | None = Field(description="The task; null until one is set.")
    created_at: str
    headers: tuple[str, ...]
    sheet: str = Field(default="", description="Which sheet of its workbook was read, where it holds several.")
    column_query: str | None = Field(description="The input header; null until one is set.")
    column_ground_truth: str | None = Field(description="The target header; null until one is set.")
    fixed_answers: bool | None = Field(
        description="Whether its answers are a fixed set; null until this check-in says."
    )
    field_provenance: dict[str, Provenance] = Field(description="By checklist field id; none mints until `confirmed`.")
    origin_prompts: dict[str, dict[str, str]] = Field(description="Per active step, its origin prompt's fields.")
    start: StartAsked = Field(description="What its Start runs under.")
    kept_columns: tuple[str, ...] = Field(default=(), description="The columns a person keeps for a prompt to name.")
    given_away: tuple[int, ...] = Field(default=(), description="Rows its start prompt quotes, from 1: none is asked.")
    shown: tuple[int, ...] = Field(default=(), description="Rows its check-in's model read, from 1: none is held out.")

    @property
    def keeps(self) -> tuple[str, ...]:
        """The columns its questions keep: a person's, and those a person's own prompt names. Never its answer's, nor an
        input column that `Bank.fills` names already."""
        texts = [text for fields in self.origin_prompts.values() for text in fields.values()] if self.own_prompt else ()
        said = {self.column_ground_truth, *({self.column_query} & {"query", "question"})}
        return tuple(h for h in self.headers if h in {*self.kept_columns, *named("\n".join(texts))} - said)

    @property
    def sends(self) -> str:
        """Every text its start's prompts hold, the task's where none is authored (`committed_prompts`)."""
        held = [*self.origin_prompts.values(), *(p.fields for r in self.start.roots for p in r.origin_prompts.values())]
        texts = [text for fields in held for text in fields.values()]
        return "\n".join(texts if self.authored_prompts() else [*texts, self.raw_task_description or ""])

    @property
    def own_prompt(self) -> bool:
        """Its starting prompt is settled: no turn writes it."""
        return self.field_provenance.get("origin_prompts") is Provenance.CONFIRMED and self.authored_prompts()

    def authored_prompts(self) -> bool:
        # Wiped strings count as blank: emptied fields read unauthored, as an empty map does.
        return any(t.strip() for fields in self.origin_prompts.values() for t in fields.values())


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
    written: list[Variation] = Field(default_factory=list)
    # A file or an answer came since the last turn.
    unread: bool = False
    # A resolver turn has run on it: an edit keeps it, so a reopen reviews, never re-resolves.
    resolver_ran: bool
    # What the last turn left and no edit since has answered (`OriginResolution.past`).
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

    def acts_as(self, kind: CommandKind) -> CommandKind:
        """The kind whose rung an act of *kind* on it takes: a fork's draft is its cycle's runner's to edit and discard."""
        return CommandKind.OPEN_FORK_DRAFT if isinstance(self.basis, ForkBasis) else kind

    def cut(self, basis: ForkBasis) -> OpenForkDraftPayload:
        """The fork it holds now, as its opening would ask it; a rewind's prompts are its parent's origin, shown alone."""
        held = {} if basis.keep_rounds else self.origin_prompts
        prompts = {node: {"fields": fields} for node, fields in held.items()}
        asked = {**basis.model_dump(exclude={"kind"}), "start": {"origin_prompts": prompts, "config": self.config}}
        asked |= {"budget": self.start.budget, "lookahead": self.start.lookahead}
        return OperatorInputError.validating(OpenForkDraftPayload, asked)

    def resolver_owed(self) -> bool:
        """No turn ever set it up, so a revisit never re-buys one or re-proposes authored prompts; or a file or
        an answer came that none has read."""
        return not (self.resolver_ran or self.authored_prompts()) or self.unread

    def confirmed_task(self) -> str:
        assert self.raw_task_description is not None, "a Start passed a gate holding no task"
        return self.raw_task_description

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

    def credited(self, by: Author, was: DraftFile, chain: PipelineSchema) -> DraftFile:
        """Itself, *by* the writer of what it moved of the prompts *was* committed over *chain*."""
        held = ({n: NodePrompt(fields=f) for n, f in one.committed_prompts(chain).items()} for one in (was, self))
        return self.model_copy(update={"written": [*self.written, *wrote(by, *held)]})

    def reply_shape(self, chain: PipelineSchema) -> tuple[dict[str, dict[str, Any]], list[str]]:
        """The fields of the reply it lays on *chain*'s scored node, none where it lays none, and those a run grades."""
        node, overlay = chain.scored_node, self.config.get("pipeline_overlay") or {}
        call = (overlay.get(node.name) or {}) if node and node.reads(ANSWER_FIELDS_KEY) else {}
        return (call.get(OUTPUT_SCHEMA_KEY) or {}).get("properties") or {}, call.get(ANSWER_FIELDS_KEY) or []

    def grading(self, chain: PipelineSchema, graded: list[str]) -> dict[str, Any]:
        """Its config, a run grading the fields *graded* of that reply; as it stands on none."""
        if not graded:
            return self.config
        fields, _ = self.reply_shape(chain)
        if (node := chain.scored_node) is None or not {*graded} <= fields.keys():
            raise OperatorInputError(f"patch.answer_field: {graded} is not among the answer's fields {[*fields]}.")
        laid = {**self.config["pipeline_overlay"][node.name], ANSWER_FIELDS_KEY: graded}
        return {**self.config, "pipeline_overlay": {**self.config["pipeline_overlay"], node.name: laid}}

    def patch(self, provenance: dict[str, Provenance] | None = None, **changes: object) -> DraftFile:
        """Another target column clears what was said of the old one's answers, the graded field of a reply among it."""
        if changes.get("column_ground_truth", self.column_ground_truth) != self.column_ground_truth:
            calls = (self.config.get("pipeline_overlay") or {}).items()
            overlay = {node: {k: v for k, v in call.items() if k != ANSWER_FIELDS_KEY} for node, call in calls}
            changes = {"fixed_answers": None, "config": {**self.config, "pipeline_overlay": overlay}, **changes}
        return self.model_copy(
            update={
                "updated_at": utcnow_iso(),
                "field_provenance": {**self.field_provenance, **(provenance or {})},
                **changes,
            }
        )
