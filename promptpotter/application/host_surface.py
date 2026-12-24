"""The surface a host assistant drives: tools and prompts, one registry for every host.

The tools ARE the catalogue — a `CommandKind` row a host may press (`Press.host`) and a `ReadKind`
row a host may call (`ReadParams.host`) that answers once — so no transport adds or drops one, but the
two a door offers a host that draws the page (`PAGE_TOOLS`). A `HostSession` serves one caller: every
`HostRequest` enters at `HostSession.answer`, admitted there once; a tool call validates its
arguments as the row's own model off the event loop, and runs a command through the one dispatcher
or a read through its `ReadParams.answer`. A kind its row answers as a task
(`CommandKind.answering`) answers a `HostTask`, the MCP Tasks handle: its status is how its run
ended (`command_reading.py::_on_cycle`), a reaped job's included, its result the answer its one dispatch recorded, and its cancel each job's own
command. A task held at its arms gate asks for its input (`HostHold`), answered as `submit-arms`.
Transports: in-process (call `answer`) and `presentation/mcp/`.
"""

import asyncio
import functools
import inspect
import json
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator, Coroutine, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast, get_args, get_origin

from pydantic import Field, JsonValue, TypeAdapter, ValidationError
from pydantic_core import to_jsonable_python

from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import (
    TERMINAL,
    ArmsHold,
    CommandReading,
    TaskStatus,
    owned_command,
    read_command,
)
from promptpotter.application.commands.dispatcher import (
    MAX_IDEMPOTENCY_KEY_CHARS,
    CommandCall,
    CommandDispatcher,
    command_answer,
    kept_answer,
    launches,
)
from promptpotter.application.cycle_addressing import followed_cycle, resolve_cycle
from promptpotter.application.cycle_reads import view_cycle
from promptpotter.application.exhibit import read_stores
from promptpotter.application.jobs.quota import refuse_request_rate
from promptpotter.application.optimizer_manifest import checkin_template
from promptpotter.application.read_params import PARAMS_FOR_READ, CommandParams, ReadEnvelope, ReadParams, read_at
from promptpotter.application.read_workers import off_loop
from promptpotter.config.paths import webapp_static_root
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_events import CommandAckRecord
from promptpotter.domain.command_kinds import CommandKind, Door, ReadKind, filable
from promptpotter.domain.command_payloads import (
    CYCLE_ADDRESS_CHARS,
    PAYLOAD_MODELS,
    CancelPayload,
    CommandAcceptedBody,
    CommandPayload,
    SubmitArmsPayload,
)
from promptpotter.domain.cycle_paths import Subject, encode_cycle_path
from promptpotter.domain.phases import arms_offered
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.said import Said, said_text
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.io import Listening
from promptpotter.shared.errors import ConflictError, ForbiddenError, NotFoundError, OperatorInputError
from promptpotter.shared.named_rows import returned

# A command tool's one argument beside its payload: what a retried call is recognised by.
IDEMPOTENCY_KEY = "idempotency_key"
_KEY_SCHEMA = {
    "type": "string",
    "minLength": 1,
    "maxLength": MAX_IDEMPOTENCY_KEY_CHARS,
    "description": "Chosen by the caller and sent again on a retry, which then answers the first "
    "call's outcome instead of acting twice.",
}


def _base64_bounded(schema: object) -> object:
    """A bytes field's bound is on its decoded bytes; its base64 argument is bounded as encoded."""
    if isinstance(schema, list):
        return [_base64_bounded(s) for s in schema]
    if not isinstance(schema, dict):
        return schema
    bounded = {k: _base64_bounded(v) for k, v in schema.items()}
    if bounded.get("format") == "base64url" and isinstance(cap := bounded.get("maxLength"), int):
        bounded["maxLength"] = 4 * -(-cap // 3)
    return bounded


@dataclass(frozen=True, slots=True)
class HostTool:
    """One catalogue row offered as a tool: named by its kind, its input its row's model, described
    by that model's own docstring."""

    kind: CommandKind | ReadKind

    @property
    def name(self) -> str:
        return self.kind.value

    @property
    def model(self) -> type[CommandPayload] | type[ReadParams]:
        if isinstance(self.kind, CommandKind):
            return PAYLOAD_MODELS[self.kind]
        return PARAMS_FOR_READ[self.kind]

    @property
    def description(self) -> str:
        doc = inspect.cleandoc(vars(self.model).get("__doc__") or "")
        if isinstance(self.kind, CommandKind):
            return f"{doc} (A recorded command; gate: {self.kind.capability}.)"
        return doc

    @property
    def read_only(self) -> bool:
        return not isinstance(self.kind, CommandKind)

    @property
    def destructive(self) -> bool:
        """MCP's `destructiveHint`: a read writes nothing; a command's row says."""
        return isinstance(self.kind, CommandKind) and self.kind.destructive

    @property
    def as_task(self) -> bool:
        return isinstance(self.kind, CommandKind) and self.kind.answering == "task"

    def input_schema(self) -> dict[str, Any]:
        schema = cast(dict[str, Any], _base64_bounded(self.model.model_json_schema()))
        if self.read_only:
            return schema
        return {
            **schema,
            "properties": {**schema.get("properties", {}), IDEMPOTENCY_KEY: _KEY_SCHEMA},
            "required": [*schema.get("required", []), IDEMPOTENCY_KEY],
        }

    def answers(self) -> object | None:
        """A read's answer, or a command's modelled applied answer (`command_answer`); ``None``
        where the command answers its record."""
        if isinstance(self.kind, CommandKind):
            return command_answer(self.kind)
        return returned(PARAMS_FOR_READ[self.kind].answer)

    def output_schema(self) -> dict[str, Any] | None:
        """The answer's JSON Schema, an object at its root as MCP requires: a non-object answer is
        carried under ``result`` (`structured`)."""
        return _output(self)[0]

    def structured(self, value: JsonValue) -> dict[str, JsonValue]:
        """The call's value as its `output_schema` declares it."""
        carried = _output(self)[1] or not isinstance(value, dict)
        return {"result": value} if carried else value  # type: ignore[return-value]

    def arguments(self, sent: Mapping[str, Any]) -> CommandCall[CommandPayload] | ReadParams:
        """Validated as JSON, the wire a host speaks: an upload's bytes arrive base64, decoded here,
        so a call runs this off the event loop. A command's call carries the key its caller sent
        (`CommandCall` refuses none)."""
        fields = dict(sent)
        key = "" if self.read_only else str(fields.pop(IDEMPOTENCY_KEY, "") or "")
        try:
            validated = self.model.model_validate_json(json.dumps(fields))
        except ValidationError as exc:
            raise OperatorInputError.refusing(exc.errors()) from exc
        if isinstance(validated, ReadParams):
            return validated
        return CommandCall(validated, key, door=Door.HOST)


@functools.cache
def _output(tool: HostTool) -> tuple[dict[str, Any] | None, bool]:
    """A tool's output schema and whether its answer rides under ``result``, built once."""
    if (answers := tool.answers()) is None:
        return None, False
    schema = TypeAdapter(answers).json_schema(mode="serialization", by_alias=True)
    if schema.get("type") == "object":
        return schema, False
    defs = schema.pop("$defs", None)
    carried = {"type": "object", "properties": {"result": schema}, "required": ["result"]}
    return (carried if defs is None else {**carried, "$defs": defs}), True


def _answers_once(read: ReadKind) -> bool:
    """A streamed read has no single answer to hand a tool call; its route is its only door."""
    return get_origin(returned(PARAMS_FOR_READ[read].answer)) is not AsyncIterator


# Each described by its model's own docstring, which the model refuses to be declared without.
HOST_TOOLS: dict[str, HostTool] = {
    **{k.value: HostTool(k) for k in CommandKind if k.host},
    **{r.value: HostTool(r) for r in PARAMS_FOR_READ if PARAMS_FOR_READ[r].host and _answers_once(r)},
}


def host_tool(name: str) -> HostTool:
    if (tool := HOST_TOOLS.get(name)) is None:
        raise NotFoundError(f"no tool {name!r}")
    return tool


def _jsonable(value: object) -> JsonValue:
    return to_jsonable_python(value, by_alias=True)  # type: ignore[no-any-return]


# The answer a hold asks for, as a form's flat fields: the payload's own, less its cycle's address.
_ARMS = SubmitArmsPayload.model_fields


class HostHold(FrozenModel):
    """A task held at its arms gate, asking for its input: worded by the hold's own acts, its form
    `SubmitArmsPayload`'s answer fields, answered once under `key` (`AnswerHold`)."""

    task_id: str
    message: str
    hold: ArmsHold

    @property
    def key(self) -> str:
        return f"held:{self.task_id}:{self.hold.hop.cycle_id}:{self.hold.held_at}"

    def requested_schema(self) -> dict[str, JsonValue]:
        """`keep` picks among the drafts the hold offers; `arms`, a list of objects no form field
        holds, is sent as its JSON text."""
        fields: dict[str, JsonValue] = {
            "arms": {"type": "string", "description": f"{_ARMS['arms'].description} A JSON list."}
        }
        if self.hold.drafts:
            fields["keep"] = {
                "type": "array",
                "description": _ARMS["keep"].description,
                "items": {"anyOf": [{"const": str(i), "title": said_text(d)} for i, d in enumerate(self.hold.drafts)]},
            }
        return {"type": "object", "properties": fields}

    def answered(self, content: Mapping[str, Any]) -> SubmitArmsPayload:
        try:
            arms = json.loads(str(content.get("arms") or "[]"))
        except ValueError as exc:
            raise OperatorInputError(f"arms is no JSON list: {exc}") from exc
        keep = [int(i) for i in content.get("keep") or []]
        if not arms and not keep:
            # Before the filing: the hold is answered once under its key, and this answers nothing.
            raise RefusalError(arms_offered(self.hold.drafts))
        sent = {"address": self.hold.hop.address, "arms": arms, "keep": keep}
        return OperatorInputError.validating(SubmitArmsPayload, sent)


class HostTask(FrozenModel):
    """A task-answered call as the MCP Tasks extension tracks it: its command, read afresh off the
    account's log each time it is asked, with the holds asking for its input."""

    task_id: str
    status: TaskStatus
    status_message: str
    created_at: str
    last_updated_at: str
    holds: tuple[HostHold, ...]

    @classmethod
    def of(cls, read: CommandReading) -> HostTask:
        asking = _asking(read)
        return cls(
            task_id=read.command_id,
            status=read.status,
            status_message=read.said,
            created_at=read.created_at,
            last_updated_at=read.last_updated_at,
            holds=tuple(HostHold(task_id=read.command_id, message=asking, hold=h) for h in read.holds),
        )


@dataclass(frozen=True, slots=True)
class HostAnswer:
    """What a tool call answers: a JSON value, or the task tracking it."""

    value: JsonValue = None
    task: HostTask | None = None


class HostRequest[A](ABC):
    """One request a host sends its session, answered through `HostSession.answer` alone, which
    admits it once at the caller's request rate: a new request is a new arm here, never a door
    of its own."""

    @property
    def reads(self) -> bool:
        """A read, drawn from the read bucket; every other request from the write one."""
        return True

    @abstractmethod
    async def answered_by(self, session: HostSession) -> A: ...


@dataclass(frozen=True, slots=True)
class CallTool(HostRequest[HostAnswer]):
    """One tool call: a read answers its answer, a command its applied answer or its record, and
    a task kind the task it opened."""

    name: str
    arguments: Mapping[str, Any]

    @property
    def reads(self) -> bool:
        """An unknown name draws as a read, then is refused by `answered_by`."""
        return (tool := HOST_TOOLS.get(self.name)) is None or tool.read_only

    async def answered_by(self, session: HostSession) -> HostAnswer:
        return await session._call_tool(host_tool(self.name), self.arguments)


@dataclass(frozen=True, slots=True)
class TaskStatusOf(HostRequest[HostTask]):
    task_id: str

    async def answered_by(self, session: HostSession) -> HostTask:
        return HostTask.of(await session._read(self.task_id))


@dataclass(frozen=True, slots=True)
class TaskResultOf(HostRequest[tuple[str, HostAnswer] | HostHold]):
    """Once the task is terminal, its tool's name and answer, read from what its command's end
    kept and never acted again: a launch answers its record, any other kind the answer that end
    keeps (`keeps_answer`), a refusal the one its door served. A gate's hold is no end: one not
    yet *asked* (by its `HostHold.key`) is answered as its input request, and the result waits
    past one asked."""

    task_id: str
    asked: frozenset[str] = frozenset()

    async def answered_by(self, session: HostSession) -> tuple[str, HostAnswer] | HostHold:
        return await session._task_result(self.task_id, self.asked)


@dataclass(frozen=True, slots=True)
class AnswerHold(HostRequest[None]):
    """What a host's person answered a `HostHold`, as the existing `submit-arms` filed at the host
    door under the hold's key, so an answer retried acts once. A decline sends none."""

    held: HostHold
    content: Mapping[str, Any]

    @property
    def reads(self) -> bool:
        return False

    async def answered_by(self, session: HostSession) -> None:
        answer = CommandCall(self.held.answered(self.content), self.held.key, door=Door.HOST)
        await session._dispatcher().dispatch(answer)


@dataclass(frozen=True, slots=True)
class CancelTask(HostRequest[HostTask]):
    """What every other door stops it by: its command's `cancel`."""

    task_id: str

    @property
    def reads(self) -> bool:
        return False

    async def answered_by(self, session: HostSession) -> HostTask:
        return HostTask.of(await session._cancel(self.task_id))


@dataclass(frozen=True, slots=True)
class ListTools(HostRequest[list[HostTool]]):
    """The tools its caller may call: every read its row lets a host call, and each command its gate
    files (`command_kinds.py::filable`): a scoped bearer is listed no kind its scope refuses, and no
    read a host may call refuses a reader of its account."""

    async def answered_by(self, session: HostSession) -> list[HostTool]:
        kinds = filable(session.caller.stores.identity)
        return [t for t in HOST_TOOLS.values() if t.read_only or t.kind in kinds]


@dataclass(frozen=True, slots=True)
class RenderPrompt(HostRequest[str]):
    name: str
    arguments: Mapping[str, str]

    async def answered_by(self, session: HostSession) -> str:
        return await session._render_prompt(self.name, self.arguments)


# The webapp's views a host's page may draw, by `webapp/lib/address.ts::FAMILY_IDS`' names.
type HostView = Literal["leader", "candidates", "spend", "heatmap", "samples", "optimizer"]
HOST_VIEWS: tuple[HostView, ...] = get_args(HostView.__value__)


class ShownRun(FrozenModel):
    """What the page draws, and all it reads: a run pinned by its address, or why there is none."""

    address: str | None = Field(description="The cycle's hierarchy address; null where there is no run to draw.")
    said: Said | None = Field(description="Why there is none, or whose a followed run is where not the caller's own.")
    views: tuple[HostView, ...]


class ShowRun(FrozenModel, HostRequest[ShownRun]):
    """Draws a run's live views in the chat. Each call draws a new box; earlier boxes stay and refresh
    themselves while they are on screen, so call it again only for another run or other views, never to
    update one. Draw no chart of your own."""

    address: str | None = Field(
        default=None,
        min_length=1,
        max_length=CYCLE_ADDRESS_CHARS,
        description="The run's address, `campaign::cycle`, as `hierarchy` lists it; the run to follow where none is sent.",
    )
    views: tuple[HostView, ...] = Field(default=("leader", "candidates"), min_length=1, description="What to draw.")

    async def answered_by(self, session: HostSession) -> ShownRun:
        return await off_loop(self._shown, session.caller)

    def _shown(self, caller: Caller) -> ShownRun:
        if self.address is None:
            followed = followed_cycle(caller.stores)
            return ShownRun(address=followed.address, said=followed.said, views=self.views)
        named = Subject.parse_address(self.address)
        stores = read_stores(caller.stores, named.root_campaign_id)
        nowhere = NotFoundError(f"No run stands at {self.address!r}: read `{ReadKind.HIERARCHY}` for its address.")
        if not named.cycle_id:  # a bare id: which campaign's cycle it names is never guessed
            raise nowhere
        try:
            path = view_cycle(stores, resolve_cycle(stores, named).path).path
        except NotFoundError as exc:
            raise nowhere from exc
        return ShownRun(address=encode_cycle_path(path), said=None, views=self.views)


class ReadAddress(FrozenModel, HostRequest[ReadEnvelope]):
    """The drawn page's own read: the answer at an address, or a null body where the validator held still stands."""

    address: str = Field(min_length=1, description="A read's route under the API, its query included.")
    held: str | None = Field(default=None, description="The validator of the answer the page holds.")

    async def answered_by(self, session: HostSession) -> ReadEnvelope:
        try:
            read = read_at(self.address)
        except NotFoundError as exc:
            raise ForbiddenError(_ONLY_READS) from exc
        # A write's address, `/commands/<kind>`, reads as the command of that id.
        writes = isinstance(read, CommandParams) and read.command_id in CommandKind
        if writes or not read.host or read.frame is not None or read.framing == "file":
            raise ForbiddenError(_ONLY_READS)
        return await read.enveloped(session.caller, self.held)


# What a press in the page meets, and a read no host is answered.
_ONLY_READS = "This box only reads: ask for it in the chat, or open PromptPotter."

# What a door offers beside the catalogue where its host draws `HOST_PAGE`: each described by its own model.
PAGE_TOOLS: dict[str, type[ShowRun] | type[ReadAddress]] = {"show-run": ShowRun, "read": ReadAddress}
HOST_PAGE = "ui://promptpotter/run"


def host_page() -> Path | None:
    """The page as built, one file loading nothing beside it; ``None`` where the install holds none."""
    page = webapp_static_root() / "boxes" / "index.html"
    return page if page.is_file() else None


class HostSession:
    """One caller's host requests. Every request enters at `answer`, admitted there once at the
    caller's request rate; a task it opened is its command, read off the account's log."""

    def __init__(self, caller: Caller) -> None:
        self.caller = caller
        # Each act this session opened, held to its end so it is never collected mid-act: what a
        # result waits on in this process. Its status and its answer are its command's, on the log.
        self._acting: dict[str, asyncio.Task[object]] = {}

    async def answer[A](self, request: HostRequest[A]) -> A:
        refuse_request_rate(self.caller.stores.identity, read=request.reads)
        return await request.answered_by(self)

    def _dispatcher(self) -> CommandDispatcher:
        return CommandDispatcher(self.caller.stores, job_registry=self.caller.jobs)

    async def _call_tool(self, tool: HostTool, arguments: Mapping[str, Any]) -> HostAnswer:
        sent = await off_loop(tool.arguments, arguments)
        if isinstance(sent, ReadParams):
            return HostAnswer(_jsonable(await sent.answered(self.caller)))
        if tool.as_task:
            return HostAnswer(task=HostTask.of(await self._open(sent)))
        outcome = await self._dispatcher().dispatch(sent)
        return HostAnswer(_jsonable(outcome.answer))

    async def _open(self, sent: CommandCall[CommandPayload]) -> CommandReading:
        """Its act runs on past the answer; the task answered is the command it filed, or the
        first act's where the call was a retry. A refusal before its filing (what the kind's row and
        its address say) is the call's answer, and a launch's handler's too: a launch's task opens
        on the jobs it asked. Any other handler's refusal is the task's, failed, its refusal kept."""
        opened = await self._dispatcher().open(sent)
        command_id = opened.accepted.command_id
        act: Coroutine[Any, Any, object] = opened.act
        if launches(sent.kind):
            # Its act past the ask is each job's, in that job's process: nothing of it is left to run here.
            await act
            return await self._read(command_id)
        acting = asyncio.create_task(act)
        self._acting[command_id] = acting
        acting.add_done_callback(functools.partial(self._settled, command_id))
        return await self._read(command_id)

    def _settled(self, command_id: str, acting: asyncio.Task[object]) -> None:
        """Its act ended: what it raised is on its command's end, taken here."""
        self._acting.pop(command_id, None)
        if not acting.cancelled():
            acting.exception()

    async def _read(self, command_id: str) -> CommandReading:
        stores, jobs = self.caller.stores, self.caller.jobs
        return await off_loop(read_command, stores, jobs, command_id)

    async def _task_result(self, task_id: str, asked: frozenset[str]) -> tuple[str, HostAnswer] | HostHold:
        """Woken by each write its reading folds (`CommandParams.folds`), wherever its act or its jobs run; a run held
        at one round's gate holds afresh at the next."""
        stores, jobs = self.caller.stores, self.caller.jobs
        read = await self._read(task_id)
        while read.status not in TERMINAL:
            for held in HostTask.of(read).holds:
                if held.key not in asked:
                    return held
            folded, _ = await off_loop(CommandParams(command_id=task_id).folds, self.caller)

            def moved(standing: CommandReading = read) -> CommandReading | None:
                fresh = read_command(stores, jobs, task_id)
                return None if fresh == standing else fresh

            read = await Listening().until(moved, *folded.logs)
        tool = host_tool(read.kind)
        owned = await off_loop(owned_command, self.caller.stores, task_id)
        match owned.end:
            case CommandAckRecord(refusal=Refusal() as refusal):
                raise RefusalError(refusal)
            case CommandAckRecord(status="rejected", detail=detail):
                raise ConflictError(f"{read.kind}: {detail}", code="command_rejected")
            # The book's status, never the end's: a press its run released untaken still ends `accepted` until a
            # boundary voids it, and a filing whose filer died has no end.
            case _ if (ended := owned.status) in ("cancelled", "voided"):
                raise ConflictError(read.said, code="command_cancelled" if ended == "cancelled" else "command_voided")
        if tool.answers() is None:
            accepted = CommandAcceptedBody(command_id=task_id, subject=read.subject)
            return tool.name, HostAnswer(_jsonable(accepted))
        if read.launches is not None:
            refused = [standing.refusal for standing in read.standings if standing.refusal is not None]
            if read.status == "failed" and len(refused) == len(read.standings):
                # No job of it ran: its result is the refusal its END line filed, as a rejected command's is.
                raise RefusalError(refused[0])
            answer = LaunchAnswer(command_id=task_id, launches=read.launches)
            return tool.name, HostAnswer(_jsonable(answer))
        assert owned.end is not None, "a terminal command has ended"
        assert isinstance(tool.kind, CommandKind), "a task is a command's"
        return tool.name, HostAnswer(_jsonable(kept_answer(tool.kind, owned.end)))

    async def _cancel(self, command_id: str) -> CommandReading:
        """Its one `cancel`, keyed by it so a retried cancel acts once."""
        cancel = CommandCall(CancelPayload(command_id=command_id), f"cancel:{command_id}", door=Door.HOST)
        await self._dispatcher().dispatch(cancel)
        return await self._read(command_id)

    async def _render_prompt(self, name: str, arguments: Mapping[str, str]) -> str:
        prompt = HOST_PROMPTS.get(name)
        if prompt is None:
            raise NotFoundError(f"no prompt {name!r}")
        if missing := [a for a in prompt.arguments if not arguments.get(a)]:
            raise OperatorInputError(f"prompt {name!r} needs {', '.join(missing)}")
        instruction = _TO_THE_GATE.format(draft_id=arguments["draft_id"])
        template = await off_loop(checkin_template, self.caller.stores.root)
        return template.compile_prompt(consultation_instruction=instruction)


def _asking(read: CommandReading) -> str:
    """A hold's request in its task's words and its own acts' (`NextAct`), the one source."""
    acts = "; ".join(f"{a.kind} {a.field}: {a.value}" for a in read.next_acts if a.field)
    return f"{read.said} ({acts})"


# Prompts: what a host is told to do, seeded from the bench's own check-in text.
@dataclass(frozen=True, slots=True)
class HostPrompt:
    name: str
    description: str
    arguments: tuple[str, ...]


REACH_THE_ORIGIN_GATE = HostPrompt(
    "reach-the-origin-gate", "Carry an open check-in to its run's round-0 origin gate.", ("draft_id",)
)
HOST_PROMPTS = {REACH_THE_ORIGIN_GATE.name: REACH_THE_ORIGIN_GATE}

# Filled into the check-in's own `{{consultation_instruction}}`: the resolver turn's text, driven by tools.
_TO_THE_GATE = (
    f"Here you return no JSON object: you work draft {{draft_id}} through PromptPotter's tools, "
    f"under the invariants above. Read it with `{ReadKind.DRAFT}`; close each open gap with "
    f"`{CommandKind.EDIT_DRAFT_CAMPAIGN}` where the data decides it, or run "
    f"`{CommandKind.RESOLVE_ORIGIN}` for a resolver turn, citing your evidence as above; ask the "
    f"operator where it does not. When no gap is open, `{CommandKind.START_CHECKIN}` launches the "
    "run. It halts at the round-0 origin gate only where the origin's health trips the gate, and "
    "its task then ends naming that stop; a healthy origin goes straight on into the search. If "
    f"it halts, read its `{ReadKind.CYCLE_DASHBOARD}` and resume it with "
    f"`{CommandKind.START_RUN}` only once the operator says: that resume proceeds past the gate."
)
