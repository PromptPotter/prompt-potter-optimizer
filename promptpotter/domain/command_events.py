"""What was ASKED: the events of the account's command log (`store/command_log.py`), never a cycle
ledger's, which keeps what happened, and which roots each campaign holds. A command is its filing and the
status events after it; its status is their fold by `COMMAND_TRANSITIONS`."""

from typing import Annotated, Any, Literal, Self, get_args

from pydantic import Field, SerializeAsAny, TypeAdapter, ValidationInfo, field_validator, model_validator

from promptpotter.domain.campaign import RootName
from promptpotter.domain.command_effects import DraftEffect, NoEffect, StandingEffect
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import PAYLOAD_MODELS, CommandPayload, IngestUploadPayload
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.identity import Principal

CommandAckStatus = Literal["accepted", "applied", "rejected", "voided", "cancelled"]
COMMAND_ACK_STATUSES: tuple[CommandAckStatus, ...] = get_args(CommandAckStatus)
# Where a command stands: filed and nothing after, or the status its last event moved it to.
CommandStatus = Literal["filed", CommandAckStatus]

# The subject a command is filed on, as the log spells it: the workspace, a draft, or a campaign or
# cycle at its address (`Subject.key`, unmasked).
WORKSPACE_SUBJECT = ""
CLIENT_CHARS = 64
_DRAFT = "draft:"


def draft_subject(draft_id: str) -> str:
    return f"{_DRAFT}{draft_id}"


def draft_of(spelled: str) -> str | None:
    return spelled.removeprefix(_DRAFT) if spelled.startswith(_DRAFT) else None


def subject_of(spelled: str) -> Subject | None:
    """The campaign or cycle *spelled* names; ``None`` for the workspace or a draft."""
    if spelled == WORKSPACE_SUBJECT or draft_of(spelled) is not None:
        return None
    return Subject.parse(spelled)


_ID = "[^:;/~]+"
# Its grammar is its schema's, so a spelling that moves moves the landing key, and the landing refuses a log every
# reader would.
SpelledSubject = Annotated[str, Field(pattern=f"^({_DRAFT}.+|({_ID}::{_ID}~)*{_ID}(::{_ID})?)?$")]


class RecordedIngestUploadPayload(IngestUploadPayload):
    """An upload as its record keeps it: the bytes its dump excludes are held elsewhere."""

    blob: None = Field(default=None, exclude=True)  # type: ignore[assignment]


def recorded_shape(kind: CommandKind) -> type[CommandPayload]:
    return RecordedIngestUploadPayload if kind is CommandKind.INGEST_UPLOAD else PAYLOAD_MODELS[kind]


class CommandRecord(FrozenModel):
    """``CommandDispatcher`` alone files it, on the subject it resolved. Its payload is typed by its
    kind on load, so a row in a retired shape refuses there, never at its replay."""

    record_type: Literal["command"] = "command"
    command_id: str
    kind: CommandKind
    payload: SerializeAsAny[CommandPayload]
    idempotency_key: str
    # `CommandPayload.act_digest`: the act its key names, the fields `payload` leaves out included.
    act_digest: str
    issued_by: Principal
    # The API token it was filed through; ``None`` for a session or the terminal.
    token_id: str | None = None
    door: Door
    # What a host program calls itself, unproven: words for a person, never read for a right.
    client: str | None = Field(default=None, max_length=CLIENT_CHARS)
    subject: SpelledSubject
    # The producer that files and acts it: gone with no end, the act died with it (`producer_alive`).
    filer: str
    timestamp: str = Field(default_factory=utcnow_iso)

    @field_validator("payload", mode="before")
    @classmethod
    def _typed_by_kind(cls, raw: object, info: ValidationInfo) -> object:
        kind = info.data.get("kind")
        if isinstance(raw, dict) and isinstance(kind, CommandKind):
            return recorded_shape(kind).model_validate(raw)
        return raw

    @property
    def through(self) -> str:
        """Its door in words, the API's sign-in apart from its token."""
        match self.door:
            case Door.API:
                return "the page" if self.token_id is None else "the API"
            case Door.TERMINAL:
                return "the terminal"
            case Door.HOST:
                return self.client or "a host program"


CommandEffect = Annotated[NoEffect | StandingEffect | DraftEffect, Field(discriminator="kind")]


class CommandAckRecord(FrozenModel):
    """``applied`` = it HAPPENED; a loop command is ``accepted`` first, for the hold its
    `StandingEffect` names, and stays so if untaken until the run boundary ``voided`` it, or until the loop, judging it,
    ``rejected`` it. ``cancelled``: its act was interrupted. A ``rejected`` act keeps the refusal its door served, an
    applied one its modelled answer (`dispatcher.py::keeps_answer`): what its task's result and its retry answer."""

    record_type: Literal["command_ack"] = "command_ack"
    command_id: str
    status: CommandAckStatus
    detail: str = ""
    effect: CommandEffect = Field(default_factory=NoEffect)
    answer: dict[str, Any] | None = None
    refusal: Refusal | None = None
    timestamp: str = Field(default_factory=utcnow_iso)

    @model_validator(mode="after")
    def _accepted_names_what_stands(self) -> Self:
        if self.status == "accepted" and not isinstance(self.effect, StandingEffect):
            raise ValueError("an accept names the hold it stands for")
        return self


class CommandLanded(FrozenModel):
    """A draft's mint adopted it as a cycle (`initialization/mint.py`): every command filed on ``subject``
    reads as ``onto``'s, ahead of the cycle's own."""

    record_type: Literal["command_landed"] = "command_landed"
    subject: SpelledSubject
    onto: SpelledSubject
    timestamp: str = Field(default_factory=utcnow_iso)


class PressesCarried(FrozenModel):
    """A run's cut moved its job *hold* from ``subject`` onto ``onto``, the fork it goes on in
    (`opening.py::land_job`), and the job's presses with it: what stands on ``subject`` for the run, not for a walk or
    a gate of it (`command_log.py::RUN_PRESSES`), stands on ``onto`` from here, one accepted later for *hold* too."""

    record_type: Literal["presses_carried"] = "presses_carried"
    subject: SpelledSubject
    onto: SpelledSubject
    hold: str
    timestamp: str = Field(default_factory=utcnow_iso)


class CampaignRootRecord(FrozenModel):
    """A root joins or leaves a campaign: a campaign IS its roots' last lines (`CampaignStore.roots`), so neither act
    moves a file. Origin, treatment and draw are the manifest's, so a deleted root's draw still counts."""

    record_type: Literal["campaign_root"] = "campaign_root"
    # The root's own (`Subject.key`).
    subject: SpelledSubject
    # The name its campaign's roots are filed under, never the label of a `campaign_id`.
    campaign_name: RootName
    # What that campaign calls it, always filed: no other root standing there is called so.
    name: str = Field(min_length=1)
    state: Literal["joined", "left"]
    origin: str
    treatment: str
    draw: int | None = Field(ge=1)
    # The command that asked it; ``None`` only where a landing found none on the log.
    command_id: str | None
    timestamp: str = Field(default_factory=utcnow_iso)


CommandLogRow = Annotated[
    CommandRecord | CommandAckRecord | CommandLanded | PressesCarried | CampaignRootRecord,
    Field(discriminator="record_type"),
]
COMMAND_LOG_ADAPTER: TypeAdapter[CommandLogRow] = TypeAdapter(CommandLogRow)


def _moves(*to: CommandAckStatus) -> dict[CommandAckStatus, CommandStatus | None]:
    return {event: (event if event in to else None) for event in COMMAND_ACK_STATUSES}


_ENDED: tuple[CommandAckStatus, ...] = ("applied", "rejected", "voided", "cancelled")
_ROWS: dict[CommandStatus, dict[CommandAckStatus, CommandStatus | None]] = {
    "filed": _moves("accepted", "applied", "rejected", "cancelled"),
    "accepted": _moves(*_ENDED),
    **{ended: _moves() for ended in _ENDED},
}
# EXHAUSTIVE over (status, event): a ``None`` value is a move the fold refuses, so it moves nothing.
COMMAND_TRANSITIONS: dict[tuple[CommandStatus, CommandAckStatus], CommandStatus | None] = {
    (status, event): to for status, row in _ROWS.items() for event, to in row.items()
}
