import asyncio
import contextlib
import inspect
import types
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable, Coroutine, Sequence
from dataclasses import dataclass, field, replace
from typing import Annotated, Any, Literal, TypeAliasType, Union, cast, get_args, get_origin, overload

from pydantic import BaseModel, TypeAdapter

from promptpotter.application.cycle_addressing import resolve_cycle, resolve_subject
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.views.render.phase import stop_next_lines
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedEffect, NoEffect
from promptpotter.domain.command_events import (
    WORKSPACE_SUBJECT,
    CommandAckRecord,
    CommandAckStatus,
    CommandEffect,
    CommandRecord,
    draft_subject,
)
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    COMMAND_ID_CHARS,
    CampaignPayload,
    CancelPayload,
    CommandAcceptedBody,
    CommandPayload,
    CyclePayload,
    DraftAddressed,
    DraftPayload,
    LaunchPayload,
    LiveCyclePayload,
    LoopPayload,
)
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.phases import StopReason
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.producer_lock import minted_producer, producer_path, this_producer
from promptpotter.infrastructure.store.command_log import FILER_DIED
from promptpotter.infrastructure.store.draft_store import DraftClaim
from promptpotter.infrastructure.store.io import Listening, await_free, cancelled_out
from promptpotter.infrastructure.store.stores import Stores, resolve_cycle_path
from promptpotter.shared.errors import (
    BadRequestError,
    ConflictError,
    FileKind,
    FileUnreadableError,
    NotFoundError,
    OperatorInputError,
    PotterError,
)
from promptpotter.shared.identity import acting_principal, require_capability
from promptpotter.shared.named_rows import imported, returned

_HANDLER_PACKAGE = "promptpotter.application.commands"
# The longest key a door accepts; each declares it on its own wire (a header, a tool's schema).
MAX_IDEMPOTENCY_KEY_CHARS = 256


@dataclass(frozen=True, slots=True)
class CommandCall[P: CommandPayload]:
    """A remote door passes the key its caller retries under, and a retry under it answers the first act; an in-process
    sender sends once, under a fresh one. Its command id is minted here, so a door names what it filed (its `cancel`)
    before the act answers. *door* is where it was pressed, named by every caller. A launch's are the call's too:
    whether the door that pressed it runs its job itself (*here*), the *slot* that job asks (a host program's run its
    host's), whether a full machine refuses it rather than queue it (*no_wait*), and a host's own *program* and *rows*,
    which its ask plans on as its job does."""

    payload: P
    idempotency_key: str = field(default_factory=lambda: uuid.uuid4().hex)
    command_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    door: Door = field(kw_only=True)
    here: bool = field(default=False, kw_only=True)
    slot: Literal["machine", "host"] = field(default="machine", kw_only=True)
    no_wait: bool = field(default=False, kw_only=True)
    program: object | None = field(default=None, kw_only=True)
    rows: Sequence[Sample] | None = field(default=None, kw_only=True)

    def __post_init__(self) -> None:
        if not 0 < len(self.command_id) <= COMMAND_ID_CHARS:
            raise BadRequestError(f"A command id is 1 to {COMMAND_ID_CHARS} characters.", code="command_id_invalid")
        key = self.idempotency_key.strip()
        if not key:
            raise BadRequestError(
                "An idempotency key is required on every command a door sends.", code="idempotency_key_missing"
            )
        if len(key) > MAX_IDEMPOTENCY_KEY_CHARS:
            raise BadRequestError(
                f"An idempotency key is at most {MAX_IDEMPOTENCY_KEY_CHARS} characters.",
                code="idempotency_key_too_long",
            )
        object.__setattr__(self, "idempotency_key", key)

    @property
    def kind(self) -> CommandKind:
        return self.payload.kind


@dataclass(frozen=True, slots=True)
class Replaying[P: CommandPayload]:
    """A retry's first act, answered off its end: never off the target it named, which that act
    may have moved, minted or deleted since. A launch's jobs read live, off *jobs*."""

    stores: Stores
    jobs: JobRegistry
    payload: P
    end: CommandAckRecord

    def misread(self, said: str) -> FileUnreadableError:
        """Its end acks another kind's effect: the account's command log that holds it."""
        return FileUnreadableError(FileKind.COMMAND_LOG, path=str(self.stores.commands.path), reason=said)


type Replay[R] = Callable[[Replaying[Any]], Awaitable[R]]


# What a deduped retry answers for a command whose applied form answers nothing either.
async def _no_body(_: Replaying[Any]) -> None: ...


@dataclass(frozen=True, slots=True)
class Handled[R]:
    """What a handler's *answer* cannot say: the ack its end files (`accepted` leaves the loop to end it), the loop's
    *word* on what it accepted, awaited past that ack where the loop judges it and raising what the loop refused,
    the effect that ack names where no rule derives it (`_effect`), and whether the act erased the log it was filed in
    (an account's own deletion: its end is filed nowhere, as nothing of the account may stay). A bare answer ends
    `applied`."""

    answer: R
    ack: CommandAckStatus = "applied"
    effect: CommandEffect | None = None
    erases_filing: bool = False
    word: Callable[[], Awaitable[None]] | None = None


def _effect(handled: Handled[Any]) -> CommandEffect:
    """The effect its end names: the handler's where it set one, else a launch's its every job, any other none."""
    if handled.effect is not None:
        return handled.effect
    if isinstance(handled.answer, LaunchAnswer):
        return LaunchedEffect(launches=handled.answer.launches)
    return NoEffect()


@dataclass(frozen=True, slots=True)
class Dispatched[P: CommandPayload]:
    dispatcher: CommandDispatcher
    call: CommandCall[P]

    @property
    def payload(self) -> P:
        return self.call.payload

    @property
    def command_id(self) -> str:
        """What it is filed as: a pass reads its `cancel` by it (`RunControl.acting`)."""
        return self.call.command_id

    @property
    def door(self) -> Door:
        """Where it was pressed, which an act it files in turn names (a cancel's pause, a fork's parent's)."""
        return self.call.door


@dataclass(frozen=True, slots=True)
class DispatchedToCycle[P: CommandPayload](Dispatched[P]):
    at: CampaignCycle


@dataclass(frozen=True, slots=True)
class DispatchedToLoop[P: CommandPayload](DispatchedToCycle[P]):
    """A loop press, with the job that held its cycle when it was asked (`None` where none did), read before its
    filing: a press is asked of the run that held its cycle then, never of one that took it since."""

    hold: str | None


@dataclass(frozen=True, slots=True)
class DispatchedToDraft[P: CommandPayload](Dispatched[P]):
    claim: DraftClaim


@dataclass(frozen=True, slots=True)
class CommandOutcome[R, P: CommandPayload]:
    # What the dispatcher acted on: its address resolved from the prefix the door sent.
    payload: P
    accepted: CommandAcceptedBody
    result: R
    ack: CommandAckStatus

    @property
    def answer(self) -> object:
        """What every door serves: the model its kind applies (a launch's, its jobs), else the filing it was accepted
        as."""
        return self.accepted if command_answer(self.payload.kind) is None else self.result


@dataclass(frozen=True, slots=True)
class Opened[R, P: CommandPayload]:
    """A command filed (the first act's, for a retry), its *act* awaited by whoever opened it."""

    accepted: CommandAcceptedBody
    act: Coroutine[Any, Any, CommandOutcome[R, P]]


# A kind's handler: what its row names, its act after the filing, `async` or a plain `def` run off the loop.
type Handler = Callable[[Any], object]


def addressed[P: CommandPayload](stores: Stores, payload: P) -> P:
    """*payload* as the dispatcher acts on it: its addressed campaign id and a cycle command's
    address resolved from the prefixes any door sent, by the one rule every read takes (`resolve_subject`). A door that
    tracks what it sent holds this."""
    if isinstance(payload, CyclePayload):
        fields = {"address": resolve_cycle(stores, Subject.of(payload.path)).address}
    elif isinstance(payload, CampaignPayload):
        fields = {"campaign_id": resolve_subject(stores, Subject(payload.campaign_id)).campaign_id}
    else:
        return payload
    return payload.model_copy(update=fields)


def _rungs(stores: Stores, payload: CommandPayload) -> list[str]:
    """The capabilities *payload* acts under, each named by its row and its payload alone: its kind's (a cancel's, the
    command's it stops, so a stop never reaches past what its caller could have filed), and a launch at depth the
    press's own."""
    kind = payload.kind
    if isinstance(payload, CancelPayload):
        filed = stores.commands.book().filing(payload.command_id)
        kind = kind if filed is None else filed.kind
    if isinstance(payload, LaunchPayload) and payload.lookahead is not None:
        return [kind.capability, CommandKind.SET_SAMPLE_LOOKAHEAD.capability]
    return [kind.capability]


# The act as its filing keeps it, the digest its key names (`CommandPayload.act_digest`) and the
# subject it is filed on (`_filed_on`), which a retry's key is looked up under.
type _Recorded = tuple[CommandPayload, str, str]


def handler_of(kind: CommandKind) -> Handler:
    return cast(Handler, imported(_HANDLER_PACKAGE, kind.handler))


def launches(kind: CommandKind) -> bool:
    """Whether *kind* asks jobs and answers them (`LaunchAnswer`): its act past the ask is each job's."""
    return command_answer(kind) is LaunchAnswer


def interrupted_lines(verb: str) -> list[str]:
    """Past a second Ctrl+C, which quit before *verb*'s act said its stop: a run's is its paused
    stop (`stop_next_lines`), and a pass is pressed again, replaying every cell it banked."""
    kinds = [kind for kind in CommandKind if kind.cli_verb == verb]
    if any(launches(kind) for kind in kinds):
        return stop_next_lines(StopReason.PAUSED)
    return ["next: every cell it measured is banked, and a rerun replays them", f"cli:  `{verb}`"]


def command_answer(kind: CommandKind) -> object | None:
    """The modelled answer of the kind's handler (`R`, or a `Handled[R]`'s), what every door answers; `None` where it
    answers nothing and the door the record instead. Any other `R` no wire model carries is refused here."""
    applied = returned(handler_of(kind))
    if get_origin(applied) is Handled:
        (applied,) = get_args(applied)
    if applied is None or applied is type(None):
        return None
    if isinstance(applied, TypeAliasType):
        applied = applied.__value__
    # A discriminated union is carried whole (its discriminator is the answer's shape); its arms are what it annotates.
    carried = get_args(applied)[0] if get_origin(applied) is Annotated else applied
    arms = get_args(carried) if get_origin(carried) in (Union, types.UnionType) else (carried,)
    if all(arm is type(None) or (isinstance(arm, type) and issubclass(arm, BaseModel)) for arm in arms):
        return applied
    raise TypeError(f"{kind} applies {applied!r}, which no wire model carries")


def keeps_answer(kind: CommandKind) -> bool:
    """A task kind's modelled answer is kept on its end: its task's result and its retry answer
    the act's own, whatever became of its target since. A launch's is its jobs, read live."""
    return kind.answering == "task" and command_answer(kind) not in (None, LaunchAnswer)


def kept_answer_shape(kind: CommandKind) -> TypeAdapter[Any] | None:
    return TypeAdapter(command_answer(kind)) if keeps_answer(kind) else None


def kept_answer(kind: CommandKind, end: CommandAckRecord) -> object:
    return cast(TypeAdapter[Any], kept_answer_shape(kind)).validate_python(end.answer)


async def _kept(replaying: Replaying[Any]) -> object:
    return kept_answer(replaying.payload.kind, replaying.end)


def replay_of(kind: CommandKind) -> Replay[Any]:
    """How a retry of *kind* answers its first act: the replay its row names, else what its end
    kept, else nothing for a kind that answers nothing. A kind whose end keeps its answer
    (`keeps_answer`), or that answers nothing and whose loop judges nothing (`Handled.word`), names none."""
    if kind.replay is not None:
        return cast(Replay[Any], imported(_HANDLER_PACKAGE, kind.replay))
    if keeps_answer(kind):
        return _kept
    if command_answer(kind) is None:
        return _no_body
    raise TypeError(f"{kind} answers a retry with nothing its end keeps; its row names no replay")


@contextlib.asynccontextmanager
async def filer_outlived(stores: Stores, command_id: str) -> AsyncIterator[None]:
    """For the block's span: a command its filer died acting on is ended `cancelled` at that death, the write a wait on
    the log hears. This process ends its own filings itself (`CommandDispatcher._applied`)."""
    commands = stores.commands
    filed = (await asyncio.to_thread(commands.book)).filing(command_id)
    if filed is None or filed.filer == minted_producer(commands.jobs_dir):
        yield
        return

    async def outlive() -> None:
        await await_free(producer_path(commands.jobs_dir, filed.filer))
        if (await asyncio.to_thread(commands.book)).end(command_id) is None:
            with contextlib.suppress(NotFoundError):  # The account went with its log.
                await asyncio.to_thread(commands.ack, command_id, "cancelled", FILER_DIED)

    outliving = asyncio.create_task(outlive())
    try:
        yield
    finally:
        if (fault := await cancelled_out(outliving)) is not None:
            raise fault


class CommandDispatcher:
    def __init__(self, stores: Stores, job_registry: JobRegistry | None = None) -> None:
        self.stores = stores
        self._attached = job_registry

    @property
    def job_registry(self) -> JobRegistry:
        if self._attached is None:
            self._attached = JobRegistry.attach(self.stores.jobs_dir)
        return self._attached

    @overload
    async def answer[R, P: CommandPayload](
        self, handler: Callable[[Any], Awaitable[Handled[R]]], call: CommandCall[P]
    ) -> CommandOutcome[R, P]: ...
    @overload
    async def answer[R, P: CommandPayload](
        self, handler: Callable[[Any], Awaitable[R]], call: CommandCall[P]
    ) -> CommandOutcome[R, P]: ...
    @overload
    async def answer[R, P: CommandPayload](
        self, handler: Callable[[Any], Handled[R]], call: CommandCall[P]
    ) -> CommandOutcome[R, P]: ...
    @overload
    async def answer[R, P: CommandPayload](
        self, handler: Callable[[Any], R], call: CommandCall[P]
    ) -> CommandOutcome[R, P]: ...
    async def answer(self, handler: Handler, call: CommandCall[Any]) -> CommandOutcome[Any, Any]:
        """`dispatch`, its answer typed by *handler*'s own (a `Handled`'s `R`): refused unless *handler*
        is the one the call's row names, so the type a caller reads is what the act answers."""
        if handler is not handler_of(call.kind):
            raise TypeError(f"{call.kind} is answered by {call.kind.handler}, not {handler!r}")
        return await self.dispatch(call)

    async def dispatch(self, call: CommandCall[Any]) -> CommandOutcome[object, Any]:
        return await (await self.open(call)).act

    async def open(self, call: CommandCall[Any]) -> Opened[object, Any]:
        """The payload's address base IS its target ledger, acted on as `addressed` resolves it. What the kind's row
        and the payload's address say is refused here, unfiled: its rungs (checked first, so a caller without them
        learns nothing of which addresses resolve), its door, an inner run, its target, a draft's claim. Every other
        refusal is its handler's, after the filing, which it ends `rejected`. The one read made for a handler before
        the filing is a loop press's hold (`_on_cycle`), which refuses nothing."""
        kind = call.kind
        await self.require_rung(call.payload)
        call = replace(call, payload=await asyncio.to_thread(addressed, self.stores, call.payload))
        if not kind.pressed_at(call.door):
            raise BadRequestError(
                f"command {kind.value!r} is not pressed at the {call.door} door.", code="command_door_refused"
            )
        if isinstance(call.payload, CyclePayload) and len(call.payload.path) > 1 and kind.on_inner:
            raise OperatorInputError(kind.on_inner, code="inner_cycle_unaddressed")
        filed_as, subject = await asyncio.to_thread(self._filed_on, call.payload)
        # Off the loop: an upload's act hashes its bytes.
        recorded = (filed_as, await asyncio.to_thread(filed_as.act_digest), subject)
        if kind.retry_keyed:
            # Before any check of its target: the first act may have minted or deleted it.
            found = await self._settled(subject, kind, recorded[1], call.idempotency_key)
            if found is not None:
                record, end = found
                accepted = CommandAcceptedBody(command_id=record.command_id, subject=subject)
                return Opened(accepted, self._replayed(call.payload, accepted, end))
        match call.payload:
            case CyclePayload():
                return await self._on_cycle(call, recorded)
            case LiveCyclePayload():
                return await self._on_live_cycle(call, recorded)
            case CampaignPayload():
                return await self._on_campaign(call, recorded)
            case DraftPayload():
                return await self._on_draft(call, recorded)
            case DraftAddressed(draft_id=draft_id):
                await asyncio.to_thread(owned_draft, self.stores, draft_id)
        return await self._filed(Dispatched(self, call), recorded)

    async def require_rung(self, payload: CommandPayload) -> None:
        """Asked at its filing, and again where a job acts it (`launching.py::job_act`): its asker's account may hold
        one no longer."""
        for acts_under in await asyncio.to_thread(_rungs, self.stores, payload):
            require_capability(self.stores.identity, acts_under, subject=f"command {payload.kind.value!r}")

    async def _settled(
        self, subject: str, kind: CommandKind, act_digest: str, idempotency_key: str
    ) -> tuple[CommandRecord, CommandAckRecord] | None:
        """The act a retry under *idempotency_key* answers, once a first call still acting on it
        ended, woken by the end's append on the log: a key acts once."""
        commands = self.stores.commands
        asked = await asyncio.to_thread(lambda: commands.book().keyed(subject, kind, act_digest, idempotency_key))
        if asked is None:
            return None

        def ended() -> tuple[tuple[CommandRecord, CommandAckRecord] | None] | None:
            if (found := commands.book().keyed(subject, kind, act_digest, idempotency_key)) is None:
                return (None,)
            return None if (end := found[1]) is None else ((found[0], end),)

        async with filer_outlived(self.stores, asked[0].command_id):
            return (await Listening().until(ended, commands.path))[0]

    async def _replayed(
        self, payload: CommandPayload, accepted: CommandAcceptedBody, end: CommandAckRecord
    ) -> CommandOutcome[object, Any]:
        replaying = Replaying(self.stores, self.job_registry, payload, end)
        result = await replay_of(payload.kind)(replaying)
        return CommandOutcome(payload=payload, accepted=accepted, result=result, ack=end.status)

    def _filed_on(self, payload: CommandPayload) -> tuple[CommandPayload, str]:
        """*payload* as it is filed, a cycle's address whole from the account's tree, and the subject it is filed on,
        both read off its address alone."""
        match payload:
            case CyclePayload():
                at = Subject.of((*self.stores.campaigns.inside, *payload.path))
                return payload.model_copy(update={"address": at.address}), at.key
            case LiveCyclePayload():
                campaign = self.stores.campaigns.campaign(payload.campaign_id)
                holder = self.stores.campaigns.live_cycle(campaign.root_hop)
                return payload, self.stores.campaigns.subject(holder).key
            case CampaignPayload():
                return payload, Subject(payload.campaign_id).key
            case DraftPayload():
                return payload, draft_subject(payload.draft_id)
        return payload, WORKSPACE_SUBJECT

    async def _on_campaign(
        self, call: CommandCall[CampaignPayload], recorded: _Recorded
    ) -> Opened[object, CampaignPayload]:
        self.stores.campaigns.campaign(call.payload.campaign_id)
        return await self._filed(Dispatched(self, call), recorded)

    async def _on_live_cycle(
        self, call: CommandCall[LiveCyclePayload], recorded: _Recorded
    ) -> Opened[object, LiveCyclePayload]:
        campaign = self.stores.campaigns.campaign(call.payload.campaign_id)
        at = CampaignCycle(campaign, self.stores.campaigns.live_cycle(campaign.root_hop).cycle_id)
        return await self._filed(DispatchedToCycle(self, call, at), recorded)

    async def _on_cycle(self, call: CommandCall[CyclePayload], recorded: _Recorded) -> Opened[object, CyclePayload]:
        """Acted on by the dispatcher of the tree that holds the cycle: an inner run's is its owner's inner tree's."""
        stores, hop = resolve_cycle_path(self.stores, call.payload.path)
        acting = self if stores is self.stores else CommandDispatcher(stores, job_registry=self._attached)
        at = stores.campaigns.campaign_cycle(hop)
        if stores.campaigns.load(hop, moment=None) is None:
            raise NotFoundError(f"cycle not found: {hop.campaign_id}/{hop.cycle_id}", code="command_target_not_found")
        if isinstance(call.payload, LoopPayload):
            # The one read for a handler before its filing; it refuses nothing, and a holder gone since only makes the
            # stamp older than the filing.
            held = stores.campaigns.holder(hop)
            hold = None if held is None else held.job.job_id
            return await acting._filed(DispatchedToLoop(acting, call, at, hold), recorded)
        return await acting._filed(DispatchedToCycle(acting, call, at), recorded)

    async def _on_draft(self, call: CommandCall[DraftPayload], recorded: _Recorded) -> Opened[Any, DraftPayload]:
        # Under the draft's claim, which a Start holds until its mint closed: no command lands inside
        # a mint or writes a minted draft back. Owned first, so another user's held claim says nothing.
        draft_id = owned_draft(self.stores, call.payload.draft_id).draft_id
        claim = self.stores.drafts.claim(draft_id)
        try:
            # A queued Start's claim is its job on disk, its asker gone (`JobRegistry.draft_starts`).
            if draft_id in self.job_registry.draft_starts(user_id=str(self.stores.identity.user_id)):
                raise ConflictError(
                    f"draft {draft_id!r} is held by a Start waiting for a slot; withdraw it or retry once it ran.",
                    code="draft_held",
                )
            opened = await self._filed(DispatchedToDraft(self, call, claim), recorded)
        except BaseException:
            claim.release()
            raise

        async def _released() -> CommandOutcome[Any, DraftPayload]:
            try:
                return await opened.act
            finally:
                claim.release()

        return Opened(opened.accepted, _released())

    async def _filed[P: CommandPayload](self, dispatched: Dispatched[P], recorded: _Recorded) -> Opened[object, P]:
        """Its filer is the producer token, which a first filing takes off the loop."""
        payload, act_digest, subject = recorded
        call = dispatched.call
        filer = await asyncio.to_thread(this_producer, self.stores.jobs_dir)
        self.stores.commands.file(
            CommandRecord(
                command_id=call.command_id,
                kind=call.kind,
                payload=payload,
                idempotency_key=call.idempotency_key,
                act_digest=act_digest,
                issued_by=acting_principal(self.stores.identity),
                token_id=self.stores.identity.token_id,
                subject=subject,
                filer=filer,
            )
        )
        accepted = CommandAcceptedBody(command_id=call.command_id, subject=subject)
        return Opened(accepted, self._applied(dispatched, accepted))

    async def _applied[P: CommandPayload](
        self, dispatched: Dispatched[P], accepted: CommandAcceptedBody
    ) -> CommandOutcome[object, P]:
        """The filing and its end are one scope: what its handler raises ends it ``rejected``, its refusal kept, and a
        filing no act ended is ended ``cancelled``. A plain `def` handler runs off the loop, its one offload."""
        call, handler = dispatched.call, handler_of(dispatched.call.kind)
        kind, command_id, log = call.kind, call.command_id, self.stores.commands
        ended = False
        try:
            try:
                if inspect.iscoroutinefunction(handler):
                    answered = await handler(dispatched)
                else:
                    answered = await asyncio.to_thread(handler, dispatched)
                handled = answered if isinstance(answered, Handled) else Handled(answered)
            except Exception as exc:
                ended = True
                refusal = Refusal.of(exc) if isinstance(exc, PotterError) else None
                await asyncio.to_thread(log.ack, command_id, "rejected", str(exc), refusal)
                raise
            applied = handled.answer
            kept = filed_dump(applied) if keeps_answer(kind) else None
            ended = True
            if not handled.erases_filing:
                ack = CommandAckRecord(command_id=command_id, status=handled.ack, effect=_effect(handled), answer=kept)
                await asyncio.to_thread(log.append, ack)
        except BaseException as exc:
            if not ended:
                await asyncio.to_thread(log.ack, command_id, "cancelled", f"interrupted: {type(exc).__name__}")
            raise
        if handled.word is not None:
            await handled.word()
        reached = handled.ack if handled.word is None else "applied"
        return CommandOutcome(payload=call.payload, accepted=accepted, result=applied, ack=reached)
