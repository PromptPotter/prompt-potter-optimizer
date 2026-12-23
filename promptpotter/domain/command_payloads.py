"""The payload model of each `command_kinds.py::CommandKind`: the accepted-key set a door
sends, each declaring the kind it carries (`PAYLOAD_MODELS`)."""

import hashlib
import json
import re
from collections import ChainMap
from collections.abc import Mapping
from typing import Annotated, Any, ClassVar, Literal, NamedTuple, TypeVar, get_args

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    PlainSerializer,
    SecretStr,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer,
    model_validator,
)

from promptpotter.domain.bulletin import BULLETIN_TEXT_CHARS
from promptpotter.domain.campaign import ArmName
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.cycle_paths import CycleAddress, CycleHop, CyclePath, Subject
from promptpotter.domain.dataset_name import DatasetName
from promptpotter.domain.draft_edit import CampaignLayer, EditDraftPatch, OptimizationOverrides
from promptpotter.domain.opt_search_point import NodePrompt
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.scoring import MAX_PASS_ROWS
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import RequestBody, StrictModel, UploadBytes, WireInt, filed_dump
from promptpotter.domain.verification import VerifyStrategy
from promptpotter.shared.named_rows import require_own_docstring
from promptpotter.shared.worded import Worded

# A dataset a payload names, as long as a store's path segment may run.
PayloadDatasetName = Annotated[DatasetName, Field(min_length=1, max_length=64)]

# The longest cycle address: a chain of `store/lineage_queries.py::MAX_CYCLE_DEPTH` hops, each of two ids.
CYCLE_ADDRESS_CHARS = 1024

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


class CampaignAddressed(CliSpelled):
    """A campaign's address, a command's or a read's."""

    campaign_id: str = Field(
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

    # A person types the address as its two ids, joined at the terminal (`cycle_addressing.py::cycle_target`).
    cli_spellings: ClassVar[Mapping[str, str]] = {"campaign_id": "--campaign", "cycle_id": "--cycle"}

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
    """Cut the candidate being scored at its next sample boundary; the round carries on with the rest."""


class PauseCyclePayload(ReasonedPayload, LoopPayload, kind=CommandKind.PAUSE):
    """Ask a running cycle to stop at its next checkpoint; it resumes from there."""


# `max` names the backend's ceiling, resolved at each cell, so it moves with the ceiling.
type LookaheadCells = Annotated[WireInt, Field(ge=1)] | Literal["max"]
# `all` names every candidate still walking, however many the round has left.
type LookaheadAbreast = Annotated[WireInt, Field(ge=1)] | Literal["all"]


class LookaheadPress(StrictModel):
    """How many cells ahead each candidate sends, how many candidates send at once, and whether
    that stands every round."""

    cells: LookaheadCells = Field(
        description="Samples per candidate: 1 is one at a time; `max` holds as many as the backend "
        "admits, wherever its ceiling moves."
    )
    abreast: LookaheadAbreast = Field(
        default=1,
        description="Candidates at once, counted from the one deciding in walk order: 1 sends "
        "ahead for that one alone; `all` for every candidate still walking.",
    )
    auto: bool = Field(default=False, description="This press stands every round, until pressed off.")

    @property
    def armed(self) -> bool:
        """False on a disarm: one at a time on both axes, this round only."""
        return self.auto or self.cells != 1 or self.abreast != 1

    @property
    def max_speed(self) -> bool:
        return self.cells == "max" and self.abreast == "all"


UNARMED = LookaheadPress(cells=1)
MAX_SPEED = LookaheadPress(cells="max", abreast="all")


class SetSampleLookaheadPayload(LookaheadPress, LoopPayload, kind=CommandKind.SET_SAMPLE_LOOKAHEAD):
    """Arm how many cells ahead each candidate sends and how many candidates send at once."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"auto": "--every-round"}


# A launch's step: its run pauses `stepped` past this many rounds, 0 before round 1 closes.
StepRounds = Annotated[WireInt, Field(ge=0, le=100)] | None


class LaunchPayload(CommandPayload):
    """A launch kind: its run may start at a look-ahead, filed as `set-sample-lookahead` on its
    cycle once the run holds it, before the walk's first cell."""

    cli_spellings: ClassVar[Mapping[str, str]] = {
        "lookahead.cells": "--lookahead",
        "lookahead.abreast": "--abreast",
        "lookahead.auto": "--every-round",
    }

    lookahead: LookaheadPress | None = Field(
        default=None, description="The look-ahead this launch's walk starts at, pressed as `set-sample-lookahead`."
    )


class SubmittedArm(StrictModel):
    """One arm an operator wrote: an EDIT of the round's parent, never a whole individual."""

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
    changes_description: str = Field(min_length=1, max_length=2000)

    @model_validator(mode="after")
    def _edits_the_parent(self) -> SubmittedArm:
        if not self.prompt_fields and not self.shots and not self.pipeline_overlay:
            raise ValueError("an arm that edits nothing is the round's parent")
        return self


class SubmitArmsPayload(LoopPayload, kind=CommandKind.SUBMIT_ARMS):
    """Answer a cycle holding for a round's arms (`optimization.arm_gate`) with arms of its own,
    drafts kept, or both."""

    arms: list[SubmittedArm] = Field(
        default_factory=list,
        max_length=32,
        description="Each an edit of the round's parent: `changes_description` and at least one "
        "of `prompt_fields`, `shots`, `pipeline_overlay`.",
    )
    keep: list[Annotated[int, Field(strict=True, ge=0)]] = Field(
        default_factory=list,
        max_length=64,
        description="The drafts to measure as proposed, by their index at the hold.",
    )

    @model_validator(mode="after")
    def _answers_with_an_arm(self) -> SubmitArmsPayload:
        if not self.arms and not self.keep:
            raise ValueError("an answer to the arm gate carries an arm of its own or keeps a draft")
        if len(set(self.keep)) != len(self.keep):
            raise ValueError("a draft is kept once")
        return self


class DeleteCyclePayload(CyclePayload, kind=CommandKind.DELETE_CYCLE):
    """Remove ONE stub cycle, the singular of the empty-cycle sweep; refused for a cycle holding
    rounds or a live producer (pause it first)."""


class CleanupEmptyCyclesPayload(CyclePayload, kind=CommandKind.CLEANUP_EMPTY_CYCLES):
    """Remove the stub cycles a mint left behind when it never reached round 0."""


class ChangeRunLimitsPayload(CyclePayload, kind=CommandKind.SET_LIMITS):
    """Raise or lower an existing cycle's spend, token, round or wall-clock bound, or switch its
    overshoot; a budget- or round-halted cycle continues by a higher ceiling, then a `start-run`.
    Spend is clamped against the account allowance. On an arm of a head-to-head it moves that arm
    alone, and leaves the comparison only when a ceiling or the switch moved."""

    # An axis it does not name stays as it stands; ``unbounded`` lifts it.
    budget: Budget = Budget()
    overshoot: bool | None = Field(
        default=None,
        description="on: a call holds its node's mean billed cost in this run once one has "
        "billed, a bill past it drawn on the run's hold and reported; off (the default): every "
        "call holds its worst case, so no ceiling is ever passed. Omit to leave it as it stands.",
    )

    @model_validator(mode="after")
    def _names_an_axis(self) -> ChangeRunLimitsPayload:
        if not self.budget.named and self.overshoot is None:
            raise ValueError(
                "a budget naming at least one of usd / tokens / rounds / wall_clock_s, or `overshoot`, is required"
            )
        return self


class StartRunPayload(LaunchPayload, CyclePayload, kind=CommandKind.START_RUN):
    """A run of an existing cycle: what bounds it (``budget``, ``step_rounds``) and the shape it
    takes (``mode``)."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"mode.from_round": "--from"}

    budget: Budget = Budget()
    step_rounds: StepRounds = None
    mode: RunMode = RunMode()


class ForkCyclePayload(ReasonedPayload, LaunchPayload, CyclePayload, kind=CommandKind.FORK_CYCLE):
    """The cut, and the shape of the fork's first run (``mode``) — one act, so one command.
    A parent a producer still holds is paused by the fork's act once the fork's run is admitted."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"round": "--rewind", "reason": "--rewind-reason"}

    budget: Budget = Field(
        default_factory=Budget,
        description="Bounds the fork's first launch, as a start-run's; an axis left out is the "
        "fork's config's, inherited from its parent.",
    )
    mode: RunMode = RunMode()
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
    def _rewinds_past_its_origin(self) -> ForkCyclePayload:
        if self.mode.from_round is not None:
            raise ValueError(
                "a fork's cut is `round`; `mode.from_round` would rewind its parent in place too, "
                "so it is refused here: cut at the round instead"
            )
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
        if self.start.config_overrides.budget.named:
            raise ValueError("a fork's budget is the payload's own `budget`, not the seed's")
        if self.start.came_from is not None:
            raise ValueError("a fork is cut at its own `address`, `round` and `candidate_id`, never `came_from`")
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


class HeldOutPayload(LiveCyclePayload, kind=CommandKind.HELD_OUT):
    """Grade the campaign's origin and its selection on the held-out bench rows."""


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
        description='Its name wherever a human reads it, its campaign\'s too; `""` restores the dataset-name fallback.',
    )
    campaign: ArmName | None = Field(
        default=None,
        description="The campaign it joins, by name, leaving the one it stands in; null leaves and joins none. Unsent "
        "moves nothing.",
    )

    @model_validator(mode="after")
    def _edits_something(self) -> EditCampaignPayload:
        if self.label is None and "campaign" not in self.model_fields_set:
            raise ValueError("an edit names a `label` or a `campaign`")
        return self

    # A null campaign leaves and an unsent one moves nothing, so the record keeps what was sent alone.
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


type ArchiveMode = Literal["compact", "restore", "purge-cold", "reclaim"]


class ArchiveModeInfo(NamedTuple):
    label: str
    sentence: str
    # Its apply deletes for good: nothing puts the rows back.
    irreversible: bool = False


#: What each archive verb does, as the operator picks one.
ARCHIVE_MODE_INFO: Worded[ArchiveMode, ArchiveModeInfo] = Worded(
    {
        "compact": ArchiveModeInfo(
            "Compact",
            "Moves the fields nothing reads out of candidate runs into a compressed store beside "
            "them. Origin and round-parent runs are never touched — they serve almost every cache "
            "replay.",
        ),
        "restore": ArchiveModeInfo("Restore", "Puts every moved field back and drops the compressed copy."),
        "purge-cold": ArchiveModeInfo(
            "Purge",
            "Deletes the compressed copy for good. The rows cost real money and hours to measure "
            "again, and nothing puts them back.",
            irreversible=True,
        ),
        "reclaim": ArchiveModeInfo(
            "Reclaim",
            "Deletes every answer one dataset measured, and names the runs that lose them. Nothing puts them back.",
            irreversible=True,
        ),
    }
)


class CompactArchivePayload(CommandPayload, kind=CommandKind.COMPACT_ARCHIVE):
    """``apply`` defaults to False on every mode, including the destructive one: a preview is what
    the operator consents on, so the write has to be asked for rather than defaulted into."""

    mode: ArchiveMode
    dataset: PayloadDatasetName | None = Field(
        default=None, description="Scope to one dataset (default: every dataset)."
    )
    apply: bool = Field(default=False, description="Write (default: report only).")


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


def sent(stated: BaseModel | None) -> dict[str, JsonValue]:
    """The fields *stated* was sent with: a default there records a knob nobody set."""
    return {} if stated is None else stated.model_dump(mode="json", exclude_unset=True)


# The CommandRecord carries what was sent of a payload's part, never its defaults.
_M = TypeVar("_M", bound=BaseModel)
Sent = Annotated[_M, PlainSerializer(sent, return_type=dict[str, JsonValue])]


# The terminal's spelling of a `--set` pair, and of an arm with its knobs after its optimizer.
SET_GRAMMAR = "PATH=VALUE"
ARM_GRAMMAR = f"KEY=OPTIMIZER[,{SET_GRAMMAR}…]"


class ArmRequest(StrictModel):
    """One arm as asked: its key, and the optimizer it runs with that optimizer's knobs."""

    arm_key: ArmName
    optimization: Sent[OptimizationOverrides] = Field(
        description="Laid over the dataset's own `optimization`: `optimizer` is required, and "
        "`halt_at_fitness` is refused, since every arm runs the head-to-head's budget to its end."
    )

    @model_validator(mode="after")
    def _runs_the_head_to_heads_budget(self) -> ArmRequest:
        sent = self.optimization.model_fields_set
        if "optimizer" not in sent:
            raise ValueError("an arm names the optimizer it runs")
        if "halt_at_fitness" in sent:
            raise ValueError("an arm sets no halt_at_fitness: every arm runs the head-to-head's budget to its end")
        return self


class HeadToHeadRequest(StrictModel):
    """Arms of one head-to-head asked in one act: all admitted or none; each arm mints or refuses alone."""

    head_to_head_id: ArmName
    arms: list[ArmRequest] = Field(
        min_length=1,
        max_length=16,
        description="An id already declared takes these as further arms, each graded on its bench set; one that searches "
        "apart from it is read as not controlled.",
    )
    budget: Budget = Field(
        default_factory=Budget,
        description="Every arm's own: each campaign spends up to it on its own book. An axis left "
        "out is the dataset's.",
    )

    @model_validator(mode="after")
    def _keys_distinct(self) -> HeadToHeadRequest:
        keys = [arm.arm_key for arm in self.arms]
        if len(set(keys)) != len(keys):
            raise ValueError("an arm key names one arm")
        return self

    def declared_optimization(self, arm: ArmRequest) -> dict[str, JsonValue]:
        budget = self.budget.model_dump(mode="json", exclude_unset=True)
        return {**sent(arm.optimization), **({"budget": budget} if budget else {})}


# The terminal's spelling of a root: its label, the address it starts from, and each key it lays over that.
ROOT_GRAMMAR = f"LABEL[:from=ADDRESS][,{SET_GRAMMAR}…]"


def _names_a_root_or_candidate(address: str) -> str:
    """A campaign, its root cycle, or a round's candidate, each by its hierarchy address."""
    subject = Subject.parse_address(address)
    if subject.at is not None or (subject.round is not None and not subject.candidate_id):
        raise ValueError(f"{address!r} names no root: a campaign's address, or a candidate's `…/r<round>/<candidate>`")
    return address


RootAddress = Annotated[
    str, Field(min_length=1, max_length=CYCLE_ADDRESS_CHARS), AfterValidator(_names_a_root_or_candidate)
]


class RootPatch(StrictModel):
    """What one root lays over what it starts from, by a cycle start's own keys. The split, the seed, the budget, the
    stopping rule and the evaluator are the act's, so no root holds one."""

    origin_prompts: dict[str, NodePrompt] = Field(
        default_factory=dict, description="Its origin's prompts, each prompt node it names whole."
    )
    config_overrides: Sent[OptimizationOverrides] = Field(
        default_factory=OptimizationOverrides,
        description="Its `optimizer`, `nodes` and `arm_gate`; `halt_at_fitness` is refused, since a root runs its "
        "act's budget to its end.",
    )

    @model_validator(mode="after")
    def _halts_on_no_fitness(self) -> RootPatch:
        if "halt_at_fitness" in self.config_overrides.model_fields_set:
            raise ValueError("a root sets no halt_at_fitness: it runs its act's budget to its end")
        return self


class RootStart(StrictModel):
    """One root a start mints: what its campaign calls it, what it starts from, and what it lays over that."""

    label: ArmName
    from_: RootAddress | None = Field(
        default=None,
        description="Null starts from the dataset. A campaign's address brings that root's origin and treatment; a "
        "candidate's brings its prompts, pipeline values and snippet versions, laid as a fork lays them.",
    )
    patch: Sent[RootPatch] = Field(default_factory=RootPatch, description="Laid over what it starts from, last.")


class StartCheckinPayload(LaunchPayload, DraftPayload, kind=CommandKind.START_CHECKIN):
    """The draft says what the campaign IS; ``budget`` bounds what THIS launch spends, and no
    draft field holds it. Acked at admission, so it lands with the draft on the root cycle."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"draft_id": "--draft"}
    budget: Budget = Budget()
    into: ArmName | None = Field(default=None, description="The campaign its root joins, by name; null joins none.")
    head_to_head: HeadToHeadRequest | None = Field(
        default=None,
        description="Start the draft as these arms of one head-to-head, its origin every arm's, "
        "in place of one campaign. Its own `budget` binds each arm, so `budget` is refused "
        "beside it.",
    )

    @model_validator(mode="after")
    def _arms_run_their_own_budget(self) -> StartCheckinPayload:
        if self.head_to_head is not None and self.budget.named:
            raise ValueError("a head-to-head's arms run its budget")
        if self.head_to_head is not None and self.lookahead is not None:
            raise ValueError("a head-to-head's arms start one at a time; press each arm's own")
        if self.head_to_head is not None and self.into is not None:
            raise ValueError("a head-to-head's arms join the campaign its id names")
        return self


_STATED = "A campaign declaration standing in for the dataset's own `dataset.yaml::campaign`, laid over the defaults"


class MintHeadToHeadPayload(CommandPayload, kind=CommandKind.HEAD_TO_HEAD):
    """Mint arms of one head-to-head on a dataset in one act and launch each — every arm planned,
    priced and admitted before any is minted, so a refused arm leaves none behind."""

    dataset_name: PayloadDatasetName
    head_to_head: HeadToHeadRequest
    campaign_config: Sent[CampaignLayer] | None = Field(default=None, description=f"{_STATED}, every arm's")
    cli_spellings: ClassVar[Mapping[str, str]] = {
        "dataset_name": "dataset",
        "head_to_head.head_to_head_id": "--head-to-head",
        "head_to_head.arms": "--arm",
    }


# The split as `CampaignLayer` lays it: each count optional, only the sent ones moving.
class SplitLayer(get_args(CampaignLayer.model_fields["dataset_split"].annotation)[0]):  # type: ignore[misc]
    """A `dataset_split` an operator sends, laid over the dataset's own."""


class MintCampaignPayload(LaunchPayload, kind=CommandKind.MINT_CAMPAIGN):
    """Mint the roots of a campaign on an authored dataset and launch each; none named is one root from the dataset."""

    cli_spellings: ClassVar[Mapping[str, str]] = {"dataset_name": "dataset", "roots": "--root", "into": "--into"}
    dataset_name: PayloadDatasetName
    roots: list[RootStart] = Field(
        default_factory=list,
        max_length=16,
        description="Two or more are one comparison, all admitted or none, each on the act's budget and graded on one "
        "bench set. One from a root with nothing laid over it is a copy: that root's own declaration and start, on "
        "the next draw.",
    )
    into: ArmName | None = Field(
        default=None,
        description="The campaign its roots join, by name. Null: a copy joins its source's, and any other named root "
        "a campaign named for this act.",
    )
    dataset_split: Sent[SplitLayer] | None = Field(
        default=None, description="Laid over the dataset's own `dataset_split`; `bench` rows leave every root's search."
    )
    budget: Budget = Budget()
    step_rounds: StepRounds = None
    optimization: Sent[OptimizationOverrides] | None = Field(
        default=None,
        description="Laid over the dataset's own `optimization` before the mint freezes it; only "
        "the fields sent move anything",
    )
    campaign_config: Sent[CampaignLayer] | None = Field(
        default=None, description=f"{_STATED}; `optimization` still lays over it"
    )
    task_text: str | None = Field(
        default=None,
        min_length=1,
        max_length=16384,
        description="The task description to frame from, in place of the dataset's own",
    )

    @property
    def copies(self) -> bool:
        """One root from another with nothing laid over it: its source's declaration, whole."""
        laid = (self.optimization, self.campaign_config, self.dataset_split, self.task_text)
        match self.roots:
            case [RootStart(from_=str(address)) as root]:
                whole = not root.patch.model_fields_set and all(part is None for part in laid)
                return whole and not Subject.parse_address(address).candidate_id
        return False

    @model_validator(mode="after")
    def _roots_are_one_act(self) -> MintCampaignPayload:
        labels = [root.label for root in self.roots]
        if len(set(labels)) != len(labels):
            raise ValueError("a label names one root")
        if self.into is not None and not self.roots:
            raise ValueError("`into` names the campaign its roots join: name a root")
        if len(self.roots) > 1 and self.lookahead is not None:
            raise ValueError("the roots of one act start one at a time; press each root's own look-ahead")
        return self


class IngestUploadPayload(CommandPayload, kind=CommandKind.INGEST_UPLOAD):
    """Parse an uploaded tabular file into a durable check-in draft; ``start-checkin`` mints its campaign."""

    # A JSON door (a host's tool call) sends the bytes base64; a form or a terminal hands them raw.
    model_config = ConfigDict(val_json_bytes="base64", ser_json_bytes="base64")

    filename: str = Field(default="", max_length=256)
    slug: PayloadDatasetName | None = Field(default=None, description="Optional slug override.")
    # The bytes ride the act, never its record: the upload store keeps them (`record_upload`).
    blob: UploadBytes = Field(
        exclude=True,
        repr=False,
        description="The file's bytes, base64: any tabular file (delimited text in any encoding, "
        "JSON, JSONL, XLSX, XLS, ODS); any columns.",
    )


class OpenDatasetDraftPayload(CommandPayload, kind=CommandKind.OPEN_DATASET_DRAFT):
    """Open an authored dataset's files as a prefilled check-in draft; nothing runs until ``start-checkin``."""

    dataset_name: PayloadDatasetName


class OpenOriginDraftPayload(CommandPayload, kind=CommandKind.OPEN_ORIGIN_DRAFT):
    """Open a prior origin as a prefilled check-in draft, its prompts verbatim; nothing runs until ``start-checkin``."""

    origin_id: str = Field(min_length=1, max_length=128)


class SetUserSettingsPayload(CommandPayload, kind=CommandKind.SET_USER_SETTINGS):
    """Persist the caller's per-user preferences."""

    # A switch: its absence is off.
    cli_spellings: ClassVar[Mapping[str, str]] = {"demo_mode_enabled": "--demo-mode-enabled"}
    demo_mode_enabled: bool


class AcceptTermsPayload(CommandPayload, kind=CommandKind.ACCEPT_TERMS):
    """Record the caller's acceptance of the Terms, server-stamped; a version other than the live one is refused."""

    version: str = Field(min_length=1, max_length=64)


class PostBulletinPayload(CommandPayload, kind=CommandKind.POST_BULLETIN):
    """Post a bulletin to every account on this box; only its host may."""

    text: str = Field(min_length=1, max_length=BULLETIN_TEXT_CHARS)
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
    """Delete an account: its tree, its tokens, grants, sign-ins and bulletin dismissals; refused while it runs anything. Only the host may."""

    user_id: str = Field(min_length=1, max_length=128)


class SetApiKeyPayload(CommandPayload, kind=CommandKind.SET_API_KEY):
    """Hold the caller's own key for a provider: its sends there go out on it, past the coupon.
    Never served back, and recorded masked."""

    provider: str = Field(min_length=1, max_length=64)
    secret: SecretStr


class RemoveApiKeyPayload(CommandPayload, kind=CommandKind.REMOVE_API_KEY):
    """Drop the caller's key for a provider; its next send there draws the coupon again."""

    provider: str = Field(min_length=1, max_length=64)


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


class CommandAcceptedBody(StrictModel):
    """What a command whose applied form answers nothing returns: the record it appended."""

    command_id: str = Field(description="Stable id of the appended `CommandRecord`.")
    subject: str = Field(description="The address the dispatcher filed it on; empty for the workspace.")
