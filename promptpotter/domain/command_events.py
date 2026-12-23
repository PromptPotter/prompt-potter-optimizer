"""What was ASKED: the events of the account's command log (`store/command_log.py`), never a cycle
ledger's, which keeps what happened, and which roots each campaign holds. A command is its filing and the
status events after it; its status is their fold by `COMMAND_TRANSITIONS`."""

from functools import cache
from typing import Annotated, Any, Literal, Self, get_args

from pydantic import (
    AfterValidator,
    Field,
    SerializeAsAny,
    TypeAdapter,
    ValidationInfo,
    create_model,
    field_validator,
    model_validator,
)

from promptpotter.domain.campaign import RootName
from promptpotter.domain.command_effects import DraftOpenedEffect, LaunchedEffect, NoEffect, StandingEffect
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import PAYLOAD_MODELS, CommandPayload
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import PotterError
from promptpotter.shared.identity import Principal

CommandAckStatus = Literal["accepted", "applied", "rejected", "voided", "cancelled"]
COMMAND_ACK_STATUSES: tuple[CommandAckStatus, ...] = get_args(CommandAckStatus)
# Where a command stands: filed and nothing after, or the status its last event moved it to.
CommandStatus = Literal["filed", CommandAckStatus]

# The subject a command is filed on, as the log spells it: the workspace, a draft, or a campaign or
# cycle in `Subject`'s own encoding (`Subject.key`, its inner-tree chain kept).
WORKSPACE_SUBJECT = ""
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


def _reads_back(spelled: str) -> str:
    """A retired spelling refuses on load, so the landing refuses a log every reader would, until a step translates it."""
    try:
        subject_of(spelled)
    except PotterError as refused:
        raise ValueError(refused.message) from refused
    return spelled


SpelledSubject = Annotated[str, AfterValidator(_reads_back)]


@cache
def recorded_shape(kind: CommandKind) -> type[CommandPayload]:
    """*kind*'s payload as its record keeps it: a field the dump excludes (an upload's bytes) is held elsewhere."""
    model = PAYLOAD_MODELS[kind]
    held_elsewhere: dict[str, Any] = {
        name: (None, Field(default=None, exclude=True))
        for name, info in model.model_fields.items()
        if info.exclude and info.is_required()
    }
    if not held_elsewhere:
        return model
    return create_model(f"Recorded{model.__name__}", __base__=model, **held_elsewhere)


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


CommandEffect = Annotated[NoEffect | StandingEffect | DraftOpenedEffect | LaunchedEffect, Field(discriminator="kind")]


class CommandAckRecord(FrozenModel):
    """``applied`` = it HAPPENED; a loop command is ``accepted`` first, for the hold its
    `StandingEffect` names, and stays so if untaken until the run boundary ``voided`` it. ``cancelled``: its act was interrupted. A ``rejected``
    act keeps the refusal its door served, and a task kind's applied act its modelled answer
    (`dispatcher.py::keeps_answer`): what its task's result and its retry answer."""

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
        if self.status == "accepted" and isinstance(self.effect, NoEffect):
            raise ValueError("an accept names the hold it stands for or the launch it admitted")
        return self


class CommandLanded(FrozenModel):
    """A draft's mint adopted it as a cycle (`initialization/mint.py`): every command filed on ``subject``
    reads as ``onto``'s, ahead of the cycle's own."""

    record_type: Literal["command_landed"] = "command_landed"
    subject: SpelledSubject
    onto: SpelledSubject
    timestamp: str = Field(default_factory=utcnow_iso)


class CampaignRootRecord(FrozenModel):
    """A root joins or leaves a campaign: a campaign IS its roots' last lines (`CampaignStore.roots`), so neither act
    moves a file. Origin, treatment and draw are the manifest's, so a deleted root's draw still counts."""

    record_type: Literal["campaign_root"] = "campaign_root"
    # The root's own (`Subject.key`).
    subject: SpelledSubject
    campaign: RootName
    # What *campaign* calls it, always filed: no other root standing there is called so.
    name: str = Field(min_length=1)
    state: Literal["joined", "left"]
    origin: str
    treatment: str
    draw: int | None = Field(ge=1)
    # The command that asked it; ``None`` only where a landing found none on the log.
    command_id: str | None
    timestamp: str = Field(default_factory=utcnow_iso)


CommandLogRow = Annotated[
    CommandRecord | CommandAckRecord | CommandLanded | CampaignRootRecord, Field(discriminator="record_type")
]
COMMAND_LOG_ADAPTER: TypeAdapter[CommandLogRow] = TypeAdapter(CommandLogRow)


def _moves(*to: CommandAckStatus) -> dict[CommandAckStatus, CommandStatus | None]:
    return {event: (event if event in to else None) for event in COMMAND_ACK_STATUSES}


_ENDED: tuple[CommandAckStatus, ...] = ("applied", "rejected", "voided", "cancelled")
_ROWS: dict[CommandStatus, dict[CommandAckStatus, CommandStatus | None]] = {
    "filed": _moves("accepted", "applied", "rejected", "cancelled"),
    "accepted": _moves("applied", "voided", "cancelled"),
    **{ended: _moves() for ended in _ENDED},
}
# EXHAUSTIVE over (status, event): a ``None`` value is a move the fold refuses, so it moves nothing.
COMMAND_TRANSITIONS: dict[tuple[CommandStatus, CommandAckStatus], CommandStatus | None] = {
    (status, event): to for status, row in _ROWS.items() for event, to in row.items()
}
