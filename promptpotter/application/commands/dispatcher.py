import asyncio
import contextlib
import inspect
import types
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable, Coroutine, Sequence
from dataclasses import dataclass, field, replace
from typing import Annotated, Any, Literal, TypeAliasType, Union, cast, get_args, get_origin, overload

from pydantic import BaseModel, TypeAdapter, ValidationError

from promptpotter.application.cycle_addressing import resolve_cycle, resolve_subject
from promptpotter.application.datasets.draft_build import DraftCampaignWire
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.fork_draft import read_draft_wire
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_effects import DraftEffect, LaunchAnswer, LaunchedJob, NoEffect, StandingEffect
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
    DiscardDraftPayload,
    DraftAddressed,
    DraftPayload,
    EditDraftCampaignPayload,
    LaunchPayload,
    LiveCyclePayload,
    LoopPayload,
)
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.draft_edit import StartPatch
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.holders import launched
from promptpotter.infrastructure.producer_lock import minted_producer, producer_path, this_producer
from promptpotter.infrastructure.store.command_log import FILER_DIED
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments
from promptpotter.infrastructure.store.io import Listening, await_free, cancelled_out
from promptpotter.infrastructure.store.stores import Stores, resolve_cycle_path
from promptpotter.shared.errors import BadRequestError, ConflictError, NotFoundError, OperatorInputError, PotterError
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
    host's), whether a full machine refuses it rather than queue it (*no_wait*), a host's own *program* and *rows*, and
    the *documents* of a definition its mint writes."""

    payload: P
    idempotency_key: str = field(default_factory=lambda: uuid.uuid4().hex)
    command_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    door: Door = field(kw_only=True)
    # A host program's own name (`CommandRecord.client`).
    client: str | None = field(default=None, kw_only=True)
    here: bool = field(default=False, kw_only=True)
    slot: Literal["machine", "host"] = field(default="machine", kw_only=True)
    no_wait: bool = field(default=False, kw_only=True)
    program: object | None = field(default=None, kw_only=True)
    rows: Sequence[Sample] | None = field(default=None, kw_only=True)
    documents: DefinitionDocuments | None = field(default=None, kw_only=True)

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
        """Where it was pressed, which an act it files in turn names (a cancel's pause, a superseded parent's)."""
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


# A kind's handler: what its row names, its act after the filing, `async` or a plain `def` run off the loop. One
# answering a `StandingEffect` ends `accepted`, left for the loop to end; any other `applied`.
type Handler = Callable[[Any], object]
# What its row's `word` names: the loop's word on a press it accepted, raising what the loop refused.
type Word = Callable[[CommandDispatcher, Any, str], Awaitable[None]]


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
    command's it stops, so a stop never reaches past what its caller could have filed; an act on a fork's draft, its
    opening's), and a start at depth, launched or laid on its draft, the press's own."""
    kind = payload.kind
    if isinstance(payload, CancelPayload):
        filed = stores.commands.book().filing(payload.command_id)
        kind = kind if filed is None else filed.kind
    elif (
        isinstance(payload, DraftPayload | DiscardDraftPayload)
        and (draft := stores.drafts.read_draft(payload.draft_id)) is not None
    ):
        kind = draft.acts_as(kind)
    start = payload.patch.start if isinstance(payload, EditDraftCampaignPayload) else payload
    if isinstance(start, LaunchPayload | StartPatch) and start.lookahead is not None:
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


def command_answer(kind: CommandKind) -> object | None:
    """The modelled answer of the kind's handler, what every door answers; `None` where it answers nothing, or what its
    press stands for, and the door the record instead. Any other no wire model carries is refused here."""
    applied = returned(handler_of(kind))
    if isinstance(applied, TypeAliasType):
        applied = applied.__value__
    # A discriminated union is carried whole (its discriminator is the answer's shape); its arms are what it annotates.
    carried = get_args(applied)[0] if get_origin(applied) is Annotated else applied
    arms = get_args(carried) if get_origin(carried) in (Union, types.UnionType) else (carried,)
    if all(arm in (None, type(None), StandingEffect) for arm in arms):
        return None
    if all(arm is type(None) or (isinstance(arm, type) and issubclass(arm, BaseModel)) for arm in arms):
        return applied
    raise TypeError(f"{kind} applies {applied!r}, which no wire model carries")


def keeps_answer(kind: CommandKind) -> bool:
    """A modelled answer is kept on its end: its task's result and its retry answer the act's own, whatever became of
    its target since. Read live instead: a launch's jobs and a draft. A secret's act answers no retry, so none is
    kept."""
    return kind.retry_keyed and command_answer(kind) not in (None, LaunchAnswer, DraftCampaignWire)


def kept_answer(kind: CommandKind, end: CommandAckRecord) -> object:
    """Read where it is asked for again and nowhere else, so one in an older release's shape stops no landing."""
    try:
        return TypeAdapter[Any](command_answer(kind)).validate_python(end.answer)
    except ValidationError as exc:
        raise ConflictError(
            f"`{kind}` was done under an older release, whose answer this one does not read. It is not done again.",
            code="older_release",
        ) from exc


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
                end = ("applied",) if launched(commands.jobs_dir, command_id) else ("cancelled", FILER_DIED)
                await asyncio.to_thread(commands.ack, command_id, *end)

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
        self, handler: Callable[[Any], Awaitable[R]], call: CommandCall[P]
    ) -> CommandOutcome[R, P]: ...
    @overload
    async def answer[R, P: CommandPayload](
        self, handler: Callable[[Any], R], call: CommandCall[P]
    ) -> CommandOutcome[R, P]: ...
    async def answer(self, handler: Handler, call: CommandCall[Any]) -> CommandOutcome[Any, Any]:
        """`dispatch`, its answer typed by *handler*'s own: refused unless *handler* is the one the call's row names,
        so the type a caller reads is what the act answers."""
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
                return Opened(accepted, self._replayed(call.payload, accepted, record, end))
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
        self, payload: CommandPayload, accepted: CommandAcceptedBody, filed: CommandRecord, end: CommandAckRecord
    ) -> CommandOutcome[object, Any]:
        """A retry's answer, off the first act's end: never off the target it named, which that act may have moved,
        minted or deleted since."""
        kind, jobs = filed.kind, self.job_registry
        result: object = None
        if isinstance(end.effect, DraftEffect):
            result = await read_draft_wire(self.stores, owned_draft(self.stores, end.effect.draft_id))
        elif launches(kind):
            asked = await asyncio.to_thread(jobs.launched_by, filed.command_id, principal_id=filed.issued_by.id)
            result = LaunchAnswer(command_id=filed.command_id, launches=[LaunchedJob.of(job) for job in asked])
        elif keeps_answer(kind):
            result = kept_answer(kind, end)
        reached = await self._reached(payload, filed.command_id, end.status)
        return CommandOutcome(payload=payload, accepted=accepted, result=result, ack=reached)

    async def _reached(self, payload: CommandPayload, command_id: str, ack: CommandAckStatus) -> CommandAckStatus:
        """Where its caller reads it: past the loop's word on it, where its kind's row names one."""
        if payload.kind.word is None:
            return ack
        await cast(Word, imported(_HANDLER_PACKAGE, payload.kind.word))(self, payload, command_id)
        return "applied"

    def _filed_on(self, payload: CommandPayload) -> tuple[CommandPayload, str]:
        """*payload* as it is filed, a cycle's address whole from the account's tree, and the subject it is filed on,
        both read off its address alone."""
        match payload:
            case CyclePayload():
                at = Subject.of((*self.stores.campaigns.inside, *payload.path))
                return payload.model_copy(update={"address": at.address}), at.key
            case LiveCyclePayload():
                campaign = self.stores.campaigns.kept_campaign(payload.campaign_id)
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
        # A run set aside is there to delete; each other act on it reads it, which refuses.
        if call.payload.campaign_id not in self.stores.campaigns.older():
            self.stores.campaigns.kept_campaign(call.payload.campaign_id)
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
        if stores.campaigns.load(hop) is None:
            raise NotFoundError(f"cycle not found: {hop.address}", code="command_target_not_found")
        if isinstance(call.payload, LoopPayload):
            # The one read for a handler before its filing; it refuses nothing, and a holder gone since only makes the
            # stamp older than the filing.
            held = stores.campaigns.holder(hop)
            hold = None if held is None else held.job.job_id
            return await acting._filed(DispatchedToLoop(acting, call, at, hold), recorded)
        return await acting._filed(DispatchedToCycle(acting, call, at), recorded)

    async def _on_draft(self, call: CommandCall[DraftPayload], recorded: _Recorded) -> Opened[Any, DraftPayload]:
        # Under the draft's claim, which a Start holds to the end of its press: no command lands inside
        # a mint or writes a minted draft back. Owned first, so another user's held claim says nothing.
        draft_id = owned_draft(self.stores, call.payload.draft_id).draft_id
        claim = self.stores.drafts.claim(draft_id)
        try:
            opened = await self._filed(Dispatched(self, call), recorded)
        except BaseException:
            claim.retire()
            raise

        async def _released() -> CommandOutcome[Any, DraftPayload]:
            try:
                return await opened.act
            finally:
                claim.retire()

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
                door=call.door,
                client=call.client,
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
        kind, command_id = call.kind, call.command_id
        ended = False

        async def end(status: CommandAckStatus, **said: Any) -> None:
            # An account deleted meanwhile, by this act or beside it, took its log with it: its end is filed nowhere.
            with contextlib.suppress(NotFoundError):
                ack = CommandAckRecord(command_id=command_id, status=status, **said)
                await asyncio.to_thread(self.stores.commands.append, ack)

        try:
            try:
                if inspect.iscoroutinefunction(handler):
                    applied = await handler(dispatched)
                else:
                    applied = await asyncio.to_thread(handler, dispatched)
            except Exception as exc:
                ended = True
                refusal = Refusal.of(exc) if isinstance(exc, PotterError) else None
                await end("rejected", detail=str(exc), refusal=refusal)
                raise
            ack: CommandAckStatus = "applied"
            effect: CommandEffect = NoEffect()
            if isinstance(applied, StandingEffect):
                ack, effect, applied = "accepted", applied, None
            elif isinstance(applied, DraftCampaignWire):
                effect = DraftEffect(draft_id=applied.draft_id)
            kept = filed_dump(applied) if keeps_answer(kind) else None
            ended = True
            await end(ack, effect=effect, answer=kept)
        except BaseException as exc:
            if not ended:
                await end("cancelled", detail=f"interrupted: {type(exc).__name__}")
            raise
        reached = await self._reached(call.payload, command_id, ack)
        return CommandOutcome(payload=call.payload, accepted=accepted, result=applied, ack=reached)
