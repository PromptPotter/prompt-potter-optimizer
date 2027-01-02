"""The payload model of each `command_kinds.py::CommandKind`: the accepted-key set a door
sends, each declaring the kind it carries (`PAYLOAD_MODELS`)."""

import hashlib
import json
import re
from collections import ChainMap
from collections.abc import Mapping
from typing import Annotated, Any, ClassVar, Literal, get_args

from pydantic import (
    AfterValidator,
    BeforeValidator,
    ConfigDict,
    Field,
    JsonValue,
    SecretStr,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer,
    model_validator,
)

from promptpotter.domain.arrangement import Arrangement
from promptpotter.domain.campaign import RootName
from promptpotter.domain.campaign_config import ConfigPatch, refuse_past
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.cycle_paths import CYCLE_ADDRESS_CHARS, UNIT_SEP, CycleAddress, CycleHop, CyclePath, Subject
from promptpotter.domain.dataset_name import DatasetName
from promptpotter.domain.draft_edit import EditDraftPatch, LookaheadPress, RootStart, StartAsked, UploadedFile
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.domain.scoring import MAX_PASS_ROWS
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import FrozenModel, RequestBody, StrictModel, UploadBytes, WireInt, filed_dump
from promptpotter.domain.verification import VerifyStrategy
from promptpotter.shared.named_rows import require_own_docstring

# A dataset a payload names, as long as a store's path segment may run.
PayloadDatasetName = Annotated[DatasetName, Field(min_length=1, max_length=64)]

# A row by its number, or as a run shows it (`bank.py::sample_tag`).
_Slot = Annotated[
    WireInt, Field(ge=0), BeforeValidator(lambda n: int(n[1:]) if isinstance(n, str) and n.startswith("#") else n)
]

# The longest command id a door sends or names; `CommandCall` mints a uuid's 36.
COMMAND_ID_CHARS = 64

#: Each kind's payload model, filed as the model declares its kind.
PAYLOAD_MODELS: dict[CommandKind, type[CommandPayload]] = {}


class CliSpelled(StrictModel):
    """A model the terminal spells, a command's payload or a read's input: each field by its
    dotted path, a flag or (no dash) a positional, where it is not the default `cli_spelling`
    gives; each model up the line declares its own `cli_spellings`. The terminal builds its
    arguments from `cli_spelling` and spells an act's."""

    cli_spellings: ClassVar[Mapping[str, str]] = {}

    @classmethod
    def cli_spelling(cls, path: str) -> str:
        """The terminal's spelling of the field at dotted *path*: as declared, else a required
        field's own name as a positional, else `--` its dashed leaf."""
        said: ChainMap[str, str] = ChainMap(*(vars(m).get("cli_spellings", {}) for m in cls.__mro__))
        if spelled := said.get(path):
            return spelled
        held = cls.model_fields.get(path)
        return path if held is not None and held.is_required() else f"--{path.rpartition('.')[2].replace('_', '-')}"


def _campaign_alone(address: str) -> str:
    """Refused where it names a cycle: a delete of one is never read as its campaign's."""
    if UNIT_SEP in address:
        raise ValueError(f"{address} is a cycle's address, and this takes its campaign's: {address.split(UNIT_SEP)[0]}")
    return address


CampaignAddress = Annotated[str, AfterValidator(_campaign_alone)]


class CampaignAddressed(CliSpelled):
    """A campaign's address, a command's or a read's."""

    campaign_id: CampaignAddress = Field(
        min_length=1, max_length=128, description="The campaign, by its id or a prefix naming one."
    )


class CycleAddressed(CliSpelled):
    """A cycle's address."""

    address: CycleAddress = Field(
        min_length=1,
        max_length=CYCLE_ADDRESS_CHARS,
        description="The cycle's hierarchy address, `campaign::cycle`; an L4 inner run's follows its owner's, "
        "`~`-joined. A command takes a prefix of the last campaign's id, and of its cycle's.",
    )

    @property
    def path(self) -> CyclePath:
        return Subject.parse_address(self.address).path

    @property
    def hop(self) -> CycleHop:
        """The cycle itself, in the tree that holds it."""
        return self.path[-1]


class CommandAddressed(CliSpelled):
    """A command's address, a cancel's or a read's."""

    command_id: str = Field(
        min_length=1,
        max_length=COMMAND_ID_CHARS,
        description="The command's id, as its door answered it or was sent it.",
    )


class CommandPayload(CliSpelled, RequestBody):
    """Base of every payload on the generic ``POST /commands/{kind}`` route; THE MODEL IS the accepted-key set.
    A payload's address base is the subject it is filed on."""

    kind: ClassVar[CommandKind]
    cli_spellings: ClassVar[Mapping[str, str]] = {
        "budget.usd": "--max-usd",
        "budget.tokens": "--max-tokens",
        "budget.rounds": "--max-rounds",
        "budget.wall_clock_s": "--max-wall-clock",
    }

    def __init_subclass__(cls, kind: CommandKind | None = None, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if kind is None:
            return
        require_own_docstring(cls, kind)
        if kind in PAYLOAD_MODELS:
            raise TypeError(f"{kind} already carries {PAYLOAD_MODELS[kind].__name__}")
        cls.kind = kind
        PAYLOAD_MODELS[kind] = cls

    def act_digest(self) -> str:
        """What an idempotency key names: the act as its `CommandRecord` keeps it, and the bytes of
        each field it leaves out; a secret's text enters no stored digest."""
        dump = json.dumps(filed_dump(self), ensure_ascii=False, separators=(",", ":"))
        digest = hashlib.sha256(f"{self.kind}\0".encode())
        digest.update(dump.encode())
        for name, info in type(self).model_fields.items():
            value = getattr(self, name)
            if not info.exclude or value is None:
                continue
            raw = value.encode() if isinstance(value, str) else value
            if not isinstance(raw, bytes):
                raise TypeError(f"{type(self).__name__}.{name} drops a {type(value).__name__}")
            digest.update(f"\0{name}\0{len(raw)}\0".encode())
            digest.update(raw)
        return digest.hexdigest()


class ReasonedPayload(CommandPayload):
    reason: str = Field(default="", max_length=512, description="Recorded with the command.")

    @field_validator("reason")
    @classmethod
    def _one_line(cls, reason: str) -> str:
        """A stop's words carry it on one line (`PauseAsk.said`): runs of whitespace fold to a space."""
        return " ".join(reason.split())


class CampaignPayload(CampaignAddressed, CommandPayload):
    """Filed on a campaign, whose prefix the dispatcher resolves for every door."""


class CyclePayload(CycleAddressed, CommandPayload):
    """Filed on a cycle; its kind's row answers whether it acts on an inner run (`Row.on_inner`)."""


class LoopPayload(CyclePayload):
    """Only a RUNNING loop takes it, off its cycle's inbox (`command_log.py::Controls`) — which is why these sit below `application/`."""


class SkipSearchpointPayload(LoopPayload, kind=CommandKind.SKIP_SEARCHPOINT):
    """Cut one candidate's walk at its next sample boundary; the round carries on with the rest."""

    candidate_id: str = Field(
        min_length=1,
        max_length=128,
        description="The candidate to skip, of the round being scored. Only its own walk takes the skip.",
    )


class PauseCyclePayload(ReasonedPayload, LoopPayload, kind=CommandKind.PAUSE):
    """Ask a running cycle to stop at its next checkpoint; it resumes from there."""


class SetSampleLookaheadPayload(LookaheadPress, LoopPayload, kind=CommandKind.SET_SAMPLE_LOOKAHEAD):
    """Arm how many calls each candidate holds out and how many candidates send at once; unpressed, a run sends one
    call at a time. An assistant turns the speed up only when the person said so for this run, or told it to always."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"auto": "--every-round"}


# A launch's step: its run pauses `stepped` past this many rounds, 0 before round 1 closes.
StepRounds = Annotated[WireInt, Field(ge=0, le=100)] | None


class LaunchPayload(CommandPayload):
    """A launch kind: its run may start at a look-ahead, filed as `set-sample-lookahead` on its
    cycle at the press, for its job."""

    cli_spellings: ClassVar[Mapping[str, str]] = {
        "lookahead.cells": "--lookahead",
        "lookahead.abreast": "--abreast",
        "lookahead.auto": "--every-round",
    }

    lookahead: LookaheadPress | None = Field(
        default=None, description="The look-ahead this launch's walk starts at, pressed as `set-sample-lookahead`."
    )


class SubmittedArm(StrictModel):
    """One arm an operator wrote: an EDIT of the round's parent or of a draft, never a whole individual."""

    draft: int | None = Field(
        default=None,
        strict=True,
        ge=0,
        description="The draft this arm changes, by its index at the hold: what it leaves out is the draft's, and "
        "`keep` alone measures the draft as proposed too. Omit to edit the round's parent.",
    )
    prompt_fields: dict[str, dict[str, str]] = Field(
        default_factory=dict,
        description="`{node: {field: text}}`: the prompt fields this arm rewrites, each under the "
        "prompt node that declares it; every other one is the parent's.",
    )
    shots: dict[str, list[str]] = Field(
        default_factory=dict,
        description="`{node: [sample key]}`: the demo-pool shots this arm sets on each prompt node, "
        "in render order; `[]` clears them, and a node absent keeps the parent's.",
    )
    pipeline_overlay: dict[str, dict[str, Any]] = Field(
        default_factory=dict, description="`{node: {param: value}}` laid over the parent's pipeline params."
    )
    changes_description: str | None = Field(
        default=None,
        min_length=1,
        max_length=2000,
        description="Its title; one changing a draft may leave it out: the draft's, said to be changed by hand.",
    )

    @model_validator(mode="after")
    def _edits_something(self) -> SubmittedArm:
        if not self.prompt_fields and not self.shots and not self.pipeline_overlay:
            raise ValueError("an arm that edits nothing is what it starts from")
        if self.draft is None and self.changes_description is None:
            raise ValueError("an arm of your own needs a `changes_description`")
        return self


class SubmitArmsPayload(LoopPayload, kind=CommandKind.SUBMIT_ARMS):
    """Answer a cycle holding for a round's arms (`optimization.arm_gate`) with arms of its own,
    drafts kept, or both. One naming no arm is answered with the drafts the hold offers."""

    arms: list[SubmittedArm] = Field(
        default_factory=list,
        max_length=32,
        description="Each an edit of the round's parent, with its `changes_description`, or of the draft its `draft` "
        "names: at least one of `prompt_fields`, `shots`, `pipeline_overlay`.",
    )
    keep: list[Annotated[int, Field(strict=True, ge=0)]] = Field(
        default_factory=list,
        max_length=64,
        description="The drafts to measure as proposed, by their index at the hold.",
    )

    @model_validator(mode="after")
    def _keeps_a_draft_once(self) -> SubmitArmsPayload:
        if len(set(self.keep)) != len(self.keep):
            raise ValueError("a draft is kept once")
        return self


class DeleteCyclePayload(CyclePayload, kind=CommandKind.DELETE_CYCLE):
    """Remove ONE stub cycle, the singular of the empty-cycle sweep; refused for a cycle holding
    rounds or a live producer (pause it first)."""


class CleanupEmptyCyclesPayload(CyclePayload, kind=CommandKind.CLEANUP_EMPTY_CYCLES):
    """Remove the stub cycles a mint left behind when it never reached round 0."""


class ChangeRunLimitsPayload(CyclePayload, kind=CommandKind.SET_LIMITS):
    """Raise or lower an existing cycle's spend, token, round or wall-clock bound; a budget- or round-halted cycle continues by a higher ceiling, then a `start-run`,
    but beside a live cycle, which a raise goes to, by a `start-run` naming the higher ceiling.
    The spend and token caps are the campaign's as its page states them: beside other runs a move
    is this one's budget alone, and one that would leave a run less than it holds is refused.
    Spend is clamped against the account allowance. On a root of a comparison it moves that root
    alone, and leaves the comparison only when a ceiling moved."""

    # An axis it does not name stays as it stands; ``unbounded`` lifts it.
    budget: Budget = Budget()

    @model_validator(mode="after")
    def _names_an_axis(self) -> ChangeRunLimitsPayload:
        if not self.budget.named:
            raise ValueError("a budget naming at least one of usd / tokens / rounds / wall_clock_s is required")
        return self


class StartRunPayload(LaunchPayload, CyclePayload, kind=CommandKind.START_RUN):
    """A run of an existing cycle: what bounds it (``budget``, ``step_rounds``), what pays it from here (``keys``) and
    the shape it takes (``mode``)."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"mode.from_round": "--from"}

    keys: dict[str, str] = Field(
        default_factory=dict,
        description="The keys it pays on from this launch, by place, laid over those its campaign filed (the config's "
        "`keys`). Empty: it pays on those.",
    )
    budget: Budget = Budget()
    step_rounds: StepRounds = None
    mode: RunMode = RunMode()


class OpenForkDraftPayload(ReasonedPayload, LaunchPayload, CyclePayload, kind=CommandKind.OPEN_FORK_DRAFT):
    """Open a fork of a cycle as a draft, prefilled with where it is cut and what it changes; nothing runs until
    ``start-fork``."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"round": "--rewind", "reason": "--rewind-reason"}

    budget: Budget = Field(
        default_factory=Budget,
        description="Bounds the fork's first launch, as a start-run's; an axis left out is the "
        "fork's config's, inherited from its parent.",
    )
    round: int = Field(default=0, ge=0)
    candidate_id: str = Field(default="", max_length=128)
    start: CycleStart = CycleStart()
    keep_rounds: bool = Field(
        default=False,
        description=(
            "False (the default) is `operator_steered`: a clean offshoot from the origin, "
            "re-scoring the edited searchpoint. True is `operator_rewind` — rounds 0..round-1 "
            "are lifted and the fork continues at `round` under the start's overrides, which is "
            "what an 'apply this from here' press means and what the terminal spells "
            "`resume --rewind N`."
        ),
    )

    @model_validator(mode="after")
    def _rewinds_past_its_origin(self) -> OpenForkDraftPayload:
        if self.keep_rounds and self.round == 0:
            raise ValueError(
                "keep_rounds at round 0 lifts no round to continue from; fork without "
                "keep_rounds to start over at the origin"
            )
        if self.keep_rounds and self.candidate_id:
            raise ValueError(
                "keep_rounds re-runs round `round` from where its line stood going into it, so it "
                "names no candidate; fork without keep_rounds to start from one"
            )
        refuse_past("fork", self.start.config)
        if self.start.came_from is not None or self.start.written:
            raise ValueError("a fork is cut at its own `address`, `round` and `candidate_id`: it names no other source")
        if self.keep_rounds and self.start.origin_prompts:
            raise ValueError(
                "keep_rounds lifts the parent's round 0 as its origin, so the start must not "
                "declare origin_prompts; fork without keep_rounds to start from an edited origin"
            )
        return self


class VerifyCandidatePayload(CyclePayload, kind=CommandKind.VERIFY_CANDIDATE):
    """``samples`` omitted is the ANSWER, not an absence: the count is derived from the
    per-candidate round budget and the rounds run since this cycle's last verification. A larger
    explicit count is
    refused, naming the budget — which is what keeps one click on a million-row dataset from being
    a million-cell bill.

    Addressed by its cycle and ``candidate_id``, so an L4 inner candidate is as reachable as a top-level one."""

    candidate_id: str = Field(min_length=1, max_length=128)
    samples: WireInt | None = Field(
        default=None,
        ge=1,
        le=MAX_PASS_ROWS,
        description="Additional samples to score; omitted, derived. Samples this candidate "
        "already has in the cross-cycle archive are skipped.",
    )
    strategy: VerifyStrategy = Field(
        default="random",
        description="Which unseen cells to buy: 'random', or 'hard' — the highest-δ cells on the "
        "cycle's ruler first, which read BELOW the candidate's level by construction, so the "
        "paired lift is the number to read there.",
    )
    seed: WireInt | None = Field(default=None, description="RNG seed for reproducible sample picks (default: random).")


class LiveCyclePayload(CampaignPayload):
    """Addressed to a campaign, applied to and recorded on the cycle holding its line."""


class FinalTestPayload(LiveCyclePayload, kind=CommandKind.FINAL_TEST):
    """Ask the campaign's start prompt and its winner the test set, or skip that final test."""

    skip: bool = Field(
        default=False, description="Send nothing and drop the offer: a later press without it still runs the test."
    )


class ArchiveCampaignPayload(ReasonedPayload, CampaignPayload, kind=CommandKind.ARCHIVE_CAMPAIGN):
    """Flag a campaign archived: hidden from the default listing, restorable by unarchive; the tree
    does not move."""


class UnarchiveCampaignPayload(ReasonedPayload, CampaignPayload, kind=CommandKind.UNARCHIVE_CAMPAIGN):
    """Restore an archived campaign to active."""


class DeleteCampaignPayload(ReasonedPayload, CampaignPayload, kind=CommandKind.DELETE_CAMPAIGN):
    """Delete a campaign for good; other campaigns still reuse its cached measurements."""

    keep_results: bool = Field(
        default=False,
        description="Keep its manifest, reports and summary trace; delete only what resuming, "
        "auditing and mirroring it needs.",
    )


LifecyclePayload = ArchiveCampaignPayload | UnarchiveCampaignPayload | DeleteCampaignPayload


class EditCampaignPayload(CampaignPayload, kind=CommandKind.EDIT_CAMPAIGN):
    """Name a root, or move it into or out of a campaign; answered with what that campaign's roots now say side by
    side, or the one priced command that would let them. Its id still addresses it, and nothing of it is measured
    again."""

    label: str | None = Field(
        default=None,
        max_length=200,
        description='Its name wherever a human reads it, its campaign\'s too; `""` calls it by its dataset again.',
    )
    into: RootName | None = Field(
        default=None,
        description="The campaign it joins, by name, leaving the one it stands in; null leaves and joins none. Unsent "
        "moves nothing.",
    )

    @model_validator(mode="after")
    def _edits_something(self) -> EditCampaignPayload:
        if self.label is None and "into" not in self.model_fields_set:
            raise ValueError("an edit names a `label` or an `into`")
        return self

    # A null `into` leaves and an unsent one moves nothing, so the record keeps what was sent alone.
    @model_serializer(mode="wrap")
    def _as_sent(self, dump: SerializerFunctionWrapHandler) -> dict[str, JsonValue]:
        return {name: value for name, value in dump(self).items() if name in self.model_fields_set}


class DraftAddressed(CliSpelled):
    """A check-in draft's address, a command's or a read's."""

    draft_id: str = Field(min_length=8, max_length=128, pattern=r"^[A-Za-z0-9_-]+$")


class DraftPayload(DraftAddressed, CommandPayload):
    """Filed on the draft, whose Start lands what it was commanded on the root cycle."""


class DiscardDraftPayload(DraftAddressed, CommandPayload, kind=CommandKind.DISCARD_DRAFT):
    """Discard an open check-in for good; what its calls cost stays billed to the workspace."""


class CancelQueuedRunPayload(CommandPayload, kind=CommandKind.CANCEL_QUEUED):
    """Withdraw a launch waiting for a machine slot; nothing ran and nothing was spent."""

    job_id: str = Field(
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9_-]+$",
        description="The queued job id, as `machine-status` lists it.",
    )


class CancelPayload(CommandAddressed, CommandPayload, kind=CommandKind.CANCEL):
    """Stop a command still acting, by its id: a verify or bench pass stops at its next cell and
    answers over what it measured. One that ended is left as it ended."""


class DeleteAnswersPayload(CommandPayload, kind=CommandKind.DELETE_ANSWERS):
    """Delete every answer one dataset measured, for good: each is paid LLM spend and nothing puts it back. Unapplied
    it only reports; refused while a campaign stands on one of them, naming it, or a cycle can still append."""

    dataset: PayloadDatasetName = Field(description="The dataset whose answers go.")
    apply: bool = Field(default=False, description="Delete (default: report only).")


class EditDraftCampaignPayload(DraftPayload, kind=CommandKind.EDIT_DRAFT_CAMPAIGN):
    """Sparse-patch a check-in draft; answers the draft as the patch left it."""

    # Typed: a dict defers validation past the capability gate. Required: no patch records a no-op.
    patch: EditDraftPatch


class ResolveOriginPayload(DraftPayload, kind=CommandKind.RESOLVE_ORIGIN):
    """One resolver turn over the draft's open gaps; what it proposes waits on a click. The turn
    is bought only where one is owed (no turn ever set the draft up, and its prompts are not
    authored), whichever door sends it: any other is refused `resolver_not_owed`, unless it is the
    operator's re-run."""

    rerun: bool = Field(
        default=False,
        description="The operator asked for this turn again (the check-in's re-run): bought "
        "whether or not one is owed. An answer that names no task sends it without.",
    )


# The terminal's spelling of a `--set` pair.
SET_GRAMMAR = "PATH=VALUE"

# The terminal's spelling of a root: its label, the address it starts from, and each key it lays over that.
ROOT_GRAMMAR = f"LABEL[:from=ADDRESS][,{SET_GRAMMAR}…]"


class PaidAsShown(CommandPayload):
    """A start whose page said which keys pay it."""

    payers: list[str] | None = Field(
        default=None,
        description="The keys its page showed paying it, as served; it is refused where others would pay it now. Null: "
        "none was shown.",
    )


class StartCheckinPayload(PaidAsShown, DraftPayload, kind=CommandKind.START_CHECKIN):
    """Start a check-in as its draft holds it, `DraftFile.start` its roots and limits. Acked at admission, so it lands
    with the draft on the root cycle."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"draft_id": "--draft"}


class StartForkPayload(PaidAsShown, DraftPayload, kind=CommandKind.START_FORK):
    """Cut the fork its draft holds and run it. A rewind takes its parent's line, so its act pauses a parent still
    running; an offshoot leaves it running."""

    on_divergence: OnDivergence = OnDivergence.HALT
    step_rounds: StepRounds = None


class MintCampaignPayload(PaidAsShown, StartAsked, LaunchPayload, kind=CommandKind.MINT_CAMPAIGN):
    """Mint the roots of a campaign on an authored dataset and launch each; none named is one root from the dataset."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"dataset_name": "dataset", "roots": "--root"}
    dataset_name: PayloadDatasetName
    step_rounds: StepRounds = None
    config: ConfigPatch | None = Field(
        default=None,
        description="Laid over the dataset's own `campaign` block before the mint freezes it, by its own paths; only "
        "the keys sent move anything, and `null` clears the dataset's value. Its `optimization.budget` is each root's "
        "standing one, under the act's `budget`.",
    )
    task_text: str | None = Field(
        default=None,
        min_length=1,
        max_length=16384,
        description="The task description to frame from, in place of the dataset's own",
    )

    @property
    def copies(self) -> bool:
        match self.roots:
            case [RootStart(from_=str(address)) as root]:
                whole = not root.lays and self.config is None and self.task_text is None
                return whole and not Subject.parse_address(address).candidate_id
        return False


class DeleteDatasetPayload(CommandPayload, kind=CommandKind.DELETE_DATASET):
    """Delete a dataset of your own, so its name is free again. Its uploaded file and every campaign on it stay, but
    none resumes until a dataset of that name is added; refused while a run or an open check-in uses it."""

    dataset_name: PayloadDatasetName


class EditRowsPayload(CommandPayload, kind=CommandKind.EDIT_ROWS):
    """Add rows to a dataset or take rows out of it, for each campaign started after; one started before keeps the rows
    it drew, and every stored answer stands. The person says which set new rows join, the training set or the test set:
    an assistant asks them and never picks. A question a search has read never joins the test set. A row taken out is put
    back by adding it again."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"file": "file"}
    model_config = ConfigDict(val_json_bytes="base64", ser_json_bytes="base64")

    dataset_name: PayloadDatasetName
    # The bytes ride the act, never its record: each row they add stands on its own line.
    file: UploadBytes | None = Field(
        default=None,
        exclude=True,
        repr=False,
        description="The file of rows to add, base64 over JSON: any an upload takes, under the upload's own columns, or "
        "`query` and `ground_truth` for a dataset no upload made.",
    )
    joins: Literal["training", "test"] | None = Field(
        default=None,
        description="The set every row joins, as the person said: `training`, which a run searches and writes its "
        "prompts from, or `test`, which the final test asks. A file needs this or `joins_column`.",
    )
    joins_column: str | None = Field(
        default=None, max_length=256, description="The file's column saying `training` or `test` for each row."
    )
    take_out: list[_Slot] = Field(
        default_factory=list,
        max_length=MAX_PASS_ROWS,
        description="Rows to take out, by the number a run shows (`#007`).",
    )
    force: bool = Field(default=False, description="Go on where the dataset is measured again from nothing.")


class IngestUploadPayload(CommandPayload, kind=CommandKind.INGEST_UPLOAD):
    """Parse an uploaded tabular file into a durable check-in draft; ``start-checkin`` mints its campaign."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"files": "--file"}
    # A JSON door (a host's tool call) sends the bytes base64; a form or a terminal hands them raw.
    model_config = ConfigDict(val_json_bytes="base64", ser_json_bytes="base64")

    filename: str = Field(default="", max_length=256)
    slug: PayloadDatasetName | None = Field(default=None, description="Optional slug override.")
    # The bytes ride the act, never its record: the upload store keeps them (`record_upload`).
    blob: UploadBytes = Field(
        exclude=True,
        repr=False,
        description="The file's bytes, base64: any tabular file (delimited text in any encoding, "
        "JSON, JSONL, XLSX); any columns.",
    )
    files: list[UploadedFile] = Field(
        default_factory=list, description="More files its check-in reads beside the rows, as `EditDraftPatch.files`."
    )


class OpenDatasetDraftPayload(CommandPayload, kind=CommandKind.OPEN_DATASET_DRAFT):
    """Open a dataset, or one of its campaigns' own start, as a prefilled check-in draft; nothing runs until
    ``start-checkin``."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"campaign_id": "campaign_id"}

    dataset_name: PayloadDatasetName
    campaign_id: CampaignAddress | None = Field(
        default=None,
        min_length=1,
        max_length=128,
        description="The campaign, which measured the dataset, whose own start the draft opens with: its prompts, "
        "settings and limits. Unset, the dataset's.",
    )


class SetUserSettingsPayload(CommandPayload, kind=CommandKind.SET_USER_SETTINGS):
    """Persist the caller's own settings; one unsent stands as it was."""

    demo_mode_enabled: bool | None = Field(
        default=None, description="Follow the host's exhibit, read-only, while nothing of the account's runs."
    )
    arrangement: Arrangement | None = Field(
        default=None, description="Where the boxes of a campaign's page stand; null puts them back as they first stood."
    )

    @model_validator(mode="after")
    def _sets_something(self) -> SetUserSettingsPayload:
        sent = self.model_fields_set
        if not sent or ("demo_mode_enabled" in sent and self.demo_mode_enabled is None):
            raise ValueError("a settings write names a `demo_mode_enabled`, true or false, or an `arrangement`")
        return self

    # A null `arrangement` resets it and an unsent one leaves it, so the record keeps what was sent alone.
    @model_serializer(mode="wrap")
    def _as_sent(self, dump: SerializerFunctionWrapHandler) -> dict[str, JsonValue]:
        return {name: value for name, value in dump(self).items() if name in self.model_fields_set}


class AcceptTermsPayload(CommandPayload, kind=CommandKind.ACCEPT_TERMS):
    """Record the caller's acceptance of the Terms, server-stamped; a version other than the live one is refused."""

    version: str = Field(min_length=1, max_length=64)


class PostBulletinPayload(CommandPayload, kind=CommandKind.POST_BULLETIN):
    """Post a bulletin to every account on this box; only its host may."""

    text: str = Field(min_length=1, max_length=2000)
    pops_up: bool = Field(
        default=False, description="Open it at sign-in and on each page load until the account dismisses it."
    )


class WithdrawBulletinPayload(CommandPayload, kind=CommandKind.WITHDRAW_BULLETIN):
    """Take a bulletin back from every account on this box; only its host may."""

    bulletin_id: str = Field(min_length=1, max_length=64)


class DismissBulletinPayload(CommandPayload, kind=CommandKind.DISMISS_BULLETIN):
    """Dismiss one bulletin for the caller's account: it pops up no more, and the list marks it."""

    bulletin_id: str = Field(min_length=1, max_length=64)


class BlockEmailPayload(CommandPayload, kind=CommandKind.BLOCK_EMAIL):
    """Refuse every sign-in of an email on this box; only its host may."""

    email: str = Field(min_length=1, max_length=320)


class UnblockEmailPayload(CommandPayload, kind=CommandKind.UNBLOCK_EMAIL):
    """Lift an email's block on this box; only its host may."""

    email: str = Field(min_length=1, max_length=320)


class GrantDelegationPayload(CommandPayload, kind=CommandKind.GRANT_DELEGATION):
    """Delegate capabilities, named by a comma-separated list, from the host's account to another; only its host may."""

    user_id: str = Field(min_length=1, max_length=128)
    capabilities: str = Field(min_length=1, max_length=512)


class RevokeDelegationPayload(CommandPayload, kind=CommandKind.REVOKE_DELEGATION):
    """Take back an account's delegation; only the host may."""

    user_id: str = Field(min_length=1, max_length=128)


class SetCouponPayload(CommandPayload, kind=CommandKind.SET_COUPON):
    """Set an account's coupon face: dollars and tokens, `unbounded` leaving a unit unbounded; `afresh` starts its draw now. Only the host may."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"afresh": "--afresh"}
    user_id: str = Field(min_length=1, max_length=128)
    budget: Budget
    afresh: bool = False


class DeleteAccountPayload(CommandPayload, kind=CommandKind.DELETE_ACCOUNT):
    """Delete an account: its tree, its tokens, grants, sign-ins and bulletin dismissals; refused while it runs
    anything. If it used the free allowance, a scrambled fingerprint of it and how much it used are kept. The host may,
    and an account itself at the API."""

    user_id: str = Field(min_length=1, max_length=128)


class SetApiKeyPayload(CommandPayload, kind=CommandKind.SET_API_KEY):
    """Hold the caller's own key, replace it, or make a key the one new campaigns start on. Its sends go out past the
    coupon. Never served back, and recorded masked."""

    # `provider` or `provider/name`; `provider/host` is the box's.
    key: str = Field(pattern=r"^[a-z]+(/[A-Za-z0-9._-]{1,40})?$")
    secret: SecretStr | None = Field(default=None, max_length=512, description="Blank keeps the one held.")
    default: bool = Field(default=False, description="New campaigns start on it; none already made moves.")


class RemoveApiKeyPayload(CommandPayload, kind=CommandKind.REMOVE_API_KEY):
    """Drop one of the caller's keys: a campaign that names it sends nothing more on its provider."""

    key: str = Field(min_length=1, max_length=64)


class MintApiTokenPayload(CommandPayload, kind=CommandKind.MINT_API_TOKEN):
    """Mint a named bearer token of the caller's account, scoped to what it may command; its text
    is served by this answer alone."""

    name: str = Field(min_length=1, max_length=64)
    scopes: list[str] = Field(
        min_length=1, max_length=16, description="The `grant-delegation` names it may command; reads need none."
    )


class RevokeApiTokenPayload(CommandPayload, kind=CommandKind.REVOKE_API_TOKEN):
    """Revoke one of the caller's tokens: its next request is refused, and its open streams end."""

    token_id: str = Field(min_length=1, max_length=64)


# The registry is complete here: every kind carried; a cycle kind's row answering whether it acts on an inner run; a host
# tool's description (its model's docstring) naming no path or terminal verb; a secret's payload matched on no retry; no
# undeclared key kept, a steer no handler owns.
_TICKED = re.compile(r"`+([^`]+)`+")
_VERBS = frozenset(k.cli_verb for k in CommandKind if k.cli_verb)
if _faults := [
    *(f"{k}: carried by no payload model" for k in CommandKind if k not in PAYLOAD_MODELS),
    *(
        f"{k}: is cycle-scoped and its row answers no `on_inner`"
        for k, model in PAYLOAD_MODELS.items()
        if issubclass(model, CyclePayload) and k.on_inner is None
    ),
    *(
        f"{k}: its tool description names `{ticked}`"
        for k, model in PAYLOAD_MODELS.items()
        if k.host
        for ticked in _TICKED.findall(vars(model).get("__doc__") or "")
        if ".py::" in ticked or ticked.split()[0] in _VERBS
    ),
    *(
        f"{k}: holds a secret yet is matched on a retry"
        for k, model in PAYLOAD_MODELS.items()
        if k.retry_keyed
        and any(SecretStr in (f.annotation, *get_args(f.annotation)) for f in model.model_fields.values())
    ),
    *(
        f"{k}: accepts undeclared keys"
        for k, model in PAYLOAD_MODELS.items()
        if model.model_config["extra"] != "forbid"
    ),
]:
    raise RuntimeError(f"command payloads: {'; '.join(_faults)}")


class Asked(FrozenModel):
    """One field of its payload an act asks its presser for."""

    field: str = Field(description="Where the answer goes in `sends`, by its dotted path.")
    label: str
    value: str | bool = Field(description="What its box opens with; a switch where a bool.")
    placeholder: str = ""
    note: str = Field("", description="The words beside its box; a count's, said of a text that is none.")
    required: bool = False
    options: dict[str, str] = Field({}, description="The values it is picked from, each with its words.")
    counts: bool = Field(False, description="A whole number from 1; left blank it is not sent.")


class Act(FrozenModel):
    """One press a read offers its reader: every surface draws it, words it and sends it from this alone."""

    kind: CommandKind
    sends: dict[str, JsonValue] = Field(description="The body it posts, but what `asks` fills.")
    label: str
    doing: str = Field("", description="Its label while it runs.")
    running: bool = Field(False, description="Whether it runs now, whoever pressed it.")
    refusal: str | None = Field(None, description="Why it cannot be pressed now; null where it can.")
    costs: str = Field("", description="What a press costs, where that is known before it.")
    stops: Act | None = Field(None, description="The `cancel` of the command doing it now; null while none does.")
    title: str | None = Field(None, description="Its dialog's; null sends at the press.")
    says: str = Field("", description="What it does; where a button holds its questions, what they set.")
    asks: list[Asked] = Field([], description="What its presser may answer first; none sends `sends` as it is.")
    button: str = Field("", description="What its dialog sends by.")
    removes: bool = Field(False, description="Its subject is gone once it lands.")

    @classmethod
    def deletes(
        cls, kind: CommandKind, label: str, sends: dict[str, JsonValue], *asks: Asked, says: str | None = None
    ) -> Act:
        return cls(
            kind=kind,
            sends=sends,
            label="Delete",
            title=f'Delete "{label}"?',
            says=says or str(PAYLOAD_MODELS[kind].__doc__),
            asks=[*asks],
            button="Delete",
            removes=True,
        )

    @classmethod
    def cancels(cls, command_id: str, says: str = "") -> Act:
        return cls(kind=CommandKind.CANCEL, sends={"command_id": command_id}, label="Stop", says=says)


class CommandAcceptedBody(StrictModel):
    """What a command whose applied form answers nothing returns: the record it appended."""

    command_id: str = Field(description="Stable id of the appended `CommandRecord`.")
    subject: str = Field(description="The address the dispatcher filed it on; empty for the workspace.")
