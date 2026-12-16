"""A command's key: a retry answers the act it filed, still running, returned or minted, and other
bytes under it are refused (`promptpotter/infrastructure/store/command_log.py`)."""

import asyncio
import functools
from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from factories import workspace
from world import Shared, World, minted_plans

from edges.factories import declaration_of
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands import launching, measuring
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Handled
from promptpotter.application.datasets.authored import effective_config
from promptpotter.application.datasets.draft_campaign import new_draft
from promptpotter.application.initialization.mint import fresh_campaign_id, resolve_cycle_plan
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.checkin_draft import DatasetBasis
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedJob
from promptpotter.domain.command_events import CommandAckRecord
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import CancelPayload, StartCheckinPayload, VerifyCandidatePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.shared.errors import ConflictError, PotterError

type _Reading = tuple[str, str, str, str, int]


async def _returns() -> None:
    return None


async def _midway(started: asyncio.Event, release: asyncio.Event) -> None:
    started.set()
    await release.wait()


class _Log:
    """The account's log, and the verify acts a fact sets: each command read as every door reads
    it, `(its status as the log folds it, its reading by id, that reading past its cancel, a
    retry's answer, its acks)`."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, hop: CycleHop) -> None:
        self.stores = stores = workspace()
        self.sender = CommandDispatcher(stores)
        self.hop = hop
        self.acts: dict[str, Callable[[], Awaitable[None]]] = {}

        async def acting(dispatched: Any) -> None:
            await self.acts[getattr(dispatched.payload, "candidate_id", "settings")]()

        monkeypatch.setattr(measuring, "verify_candidate", acting)

    def verify(self, key: str) -> CommandCall[Any]:
        payload = VerifyCandidatePayload(campaign_id=self.hop.campaign_id, cycle_id=self.hop.cycle_id, candidate_id=key)
        return CommandCall(payload, key, door=Door.HOST)

    def first(self, key: str) -> str | None:
        book = self.stores.commands.book()
        return next((r.command_id for _, r in book.lines() if r.idempotency_key == key), None)

    def folded(self, key: str) -> tuple[str, int]:
        book, command_id = self.stores.commands.book(), self.first(key)
        filed = None if command_id is None else book.filing(command_id)
        if command_id is None or filed is None:
            return "-", 0
        acked = sum(
            isinstance(e, CommandAckRecord) and e.command_id == command_id for e in book.subject_events(filed.subject)
        )
        return str(book.status(command_id)), acked

    async def retried(self, key: str, call: CommandCall[Any] | None) -> str:
        if call is None:
            return "-"
        self.acts[key], filed = _returns, self.first(key)
        try:
            got = await self.sender.dispatch(call)
        except PotterError as refused:
            return type(refused).__name__
        return "replayed" if got.accepted.command_id == filed else "re-filed"

    async def reading(self, key: str, retry: CommandCall[Any] | None) -> _Reading:
        status, acked = self.folded(key)
        command_id = self.first(key)
        if command_id is None:
            return status, "-", "-", await self.retried(key, retry), acked

        def read() -> str:
            return read_command(self.stores, self.sender.job_registry, command_id).status

        before = read()
        try:
            cancel = CancelPayload(command_id=command_id)
            await self.sender.dispatch(CommandCall(cancel, door=Door.HOST))
            after = read()
        except PotterError as refused:
            after = refused.code
        return status, before, after, await self.retried(key, retry), acked


@pytest.fixture
def command_log(monkeypatch: pytest.MonkeyPatch, world: World, ran_24: Shared) -> _Log:
    world.adopt(ran_24)
    return _Log(monkeypatch, ran_24.made)


_DONE = ("applied", "completed", "completed", "replayed", 1)


async def test_a_command_whose_act_still_runs_reads_filed_and_a_retry_answers_that_act(
    monkeypatch: pytest.MonkeyPatch, command_log: _Log, world: World
) -> None:
    log = command_log
    started, release = asyncio.Event(), asyncio.Event()
    log.acts["alive"] = functools.partial(_midway, started, release)
    flight = asyncio.ensure_future(log.sender.dispatch(log.verify("alive")))
    await started.wait()
    assert await log.reading("alive", None) == ("filed", "working", "working", "-", 0)
    retry = asyncio.ensure_future(log.sender.dispatch(log.verify("alive")))
    release.set()
    first, again = await flight, await retry
    assert again.accepted.command_id == first.accepted.command_id, "a key acted twice"
    # The key names its act, bytes included: other bytes under it are refused, never answered as the first.
    with pytest.raises(ConflictError, check=lambda e: e.code == "idempotency_key_reused"):
        await log.sender.dispatch(CommandCall(log.verify("corrected").payload, "alive", door=Door.HOST))
    # An act that returned: its retry replays it.
    log.acts["done"] = _returns
    await log.sender.dispatch(log.verify("done"))
    assert await log.reading("done", log.verify("done")) == _DONE
    # A Start whose answer was lost after its mint consumed its draft: its retry answers that launch.
    async with world.opened(30) as starting:
        rows = list(starting.bank.samples)
        declared = declaration_of(starting, starting.bound_resolution.cycle.config, Optimize())
        plan = resolve_cycle_plan(
            starting, effective_config(declared.spec, starting.store.root), declared.purpose, rows
        )
    draft = new_draft(slug="moved", basis=DatasetBasis(dataset="moved"), n_samples=1, sample_preview=[], headers=[])
    log.stores.drafts.write_draft(draft)

    async def start_checkin(_: object) -> Handled[LaunchAnswer]:
        launches = [LaunchedJob(job_id="started", hop=None, what="the Start")]
        return Handled(LaunchAnswer(command_id="start", launches=launches), ack="accepted")

    monkeypatch.setattr(launching, "start_checkin", start_checkin)
    start = CommandCall(StartCheckinPayload(draft_id=draft.draft_id), "start", door=Door.HOST)
    await log.sender.dispatch(start)
    await minted_plans([plan], campaign_id=fresh_campaign_id(starting), adopting=draft.draft_id)
    assert (*log.folded("start"), await log.retried("start", start)) == ("accepted", 1, "replayed")
