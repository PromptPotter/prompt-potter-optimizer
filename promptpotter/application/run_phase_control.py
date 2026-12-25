import asyncio
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

from promptpotter.domain.command_payloads import UNARMED, LookaheadPress, SkipSearchpointPayload, SubmitArmsPayload
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.phases import CampaignPhase, PauseCause
from promptpotter.domain.records.provider import FlightRecord, FlightWaiting
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.records.run_wiring import BenchOpenFold
from promptpotter.domain.refusal import Refusal
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.telemetry import bound_round
from promptpotter.infrastructure.run_scope import held, run_scope
from promptpotter.infrastructure.store.command_log import CommandLog, Controls, PauseAsk
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.stores import Stores


@dataclass(frozen=True)
class Flight:
    """``waiting`` is the call a DECISION is held on under in-order absorption."""

    out: int = 0
    allowed: int = 0
    most: int = 0
    waiting: FlightWaiting | None = None
    # ``None`` where no book bounds them; against a reserve it is the WORST case.
    affordable: int | None = None
    cell_usd: float | None = None


class FlightGauge:
    """Filed at the act it reports, a phase's read or landing (`_ScoringPhase.read` / `land`), and
    only where the reading moved: its place on the ledger is the run's order, never a clock's."""

    def __init__(self) -> None:
        self._reader: Callable[[], Flight] | None = None
        self._published = Flight()

    def open(self, reader: Callable[[], Flight]) -> None:
        if self._reader is not None:
            raise RuntimeError("a scoring phase is already publishing on this gauge")
        self._reader = reader
        self.touch()

    def close(self) -> None:
        self._reader = None
        self.touch()

    def touch(self) -> None:
        reading = self._reader() if self._reader is not None else Flight()
        if reading != self._published:
            self._published = reading
            append_record(
                FlightRecord(
                    round=bound_round(),
                    out=int(reading.out),
                    allowed=int(reading.allowed),
                    most=int(reading.most),
                    affordable=None if reading.affordable is None else int(reading.affordable),
                    cell_usd=None if reading.cell_usd is None else float(reading.cell_usd),
                    waiting=reading.waiting,
                )
            )


def close_dead_bench(stores: Stores, hop: CycleHop) -> None:
    """Every holder calls it as it takes the cycle: a bench bracket still open is a dead one's."""
    if LedgerIndex.of(stores.campaigns.ledger(hop)).view(BenchOpenFold):
        stores.campaigns.append(hop, PhaseRecord(phase=CampaignPhase.BENCH, step="exit"))


@dataclass(frozen=True)
class RunControl:
    """What a producer is FOR: *cycle* is the cycle it holds, a run's or a scoring pass's, under the job *hold* names,
    and its inbox (pause, skips, look-ahead, arms answers) is read there and nowhere else. Every ``take_*`` /
    ``spend_*`` acks ``applied`` on the account's log. Unarmed, it reads an empty inbox."""

    commands: CommandLog | None = None
    cycle: Subject | None = None
    # The runs AROUND *cycle*, outermost first, never *cycle* itself. Their pause stops this run; of their
    # look-ahead only Max speed reaches it, through its cycle's subject (`CommandBook.lookahead`).
    enclosing: tuple[Subject, ...] = ()
    # The commands whose passes this control acts for, outermost first: a `cancel` of one is its
    # pause while that command acts, and of no other act on its cycle.
    acting: tuple[str, ...] = ()
    # The job its run holds *cycle* under: a pause standing for another hold is never this run's.
    hold: str | None = None

    def __post_init__(self) -> None:
        if self.commands is None and (self.cycle is not None or self.enclosing or self.acting):
            raise ValueError("a control over a cycle reads that cycle's commands off the log")

    @property
    def rung_by(self) -> tuple[Path, ...]:
        """The log every command it reads is filed on, whose append wakes a wait on it."""
        return () if self.commands is None else (self.commands.path,)

    @property
    def around_spawn(self) -> tuple[Subject, ...]:
        """The runs around a run this control's run spawns, outermost first, ending at its own cycle, which asks;
        none where it is for no cycle."""
        return () if self.cycle is None else (*self.enclosing, self.cycle)

    def _log(self) -> CommandLog:
        assert self.commands is not None, "an armed control holds the log (`__post_init__`)"
        return self.commands

    def _inbox(self) -> Controls:
        if self.cycle is None:
            return Controls()
        return self._log().book().controls(self.cycle).for_holds({self.hold})

    def _outer_paused(self) -> Subject | None:
        """The innermost enclosing run a pause stands on."""
        if not self.enclosing:
            return None
        book = self._log().book()
        return next((o for o in reversed(self.enclosing) if book.controls(o).pause), None)

    def _cancelled(self) -> PauseAsk | None:
        """The `cancel` standing on the innermost command this control acts for."""
        if not self.acting:
            return None
        book = self._log().book()
        return next((s for a in reversed(self.acting) if (s := book.stop(a)) is not None), None)

    def pause_requested(self) -> bool:
        """A pause is a CLEAN EXIT: poll it only where work already done is on disk. A pass's
        ``cancel`` is its pause, read by the command it names."""
        if self._inbox().pause is not None or self._cancelled() is not None:
            return True
        return self._outer_paused() is not None

    def paused(self, stop: KeyboardInterrupt | asyncio.CancelledError) -> bool:
        """*stop* is a pause this control was asked, never a cancel of the task itself: the one stop
        a pass answers with the reading over what it banked."""
        task = asyncio.current_task()
        cancelled = isinstance(stop, asyncio.CancelledError) and task is not None and task.cancelling()
        return not cancelled and self.pause_requested()

    def take_pause(self) -> tuple[PauseCause, str] | None:
        """``None`` where nothing on a ledger asked: a signal or a cancellation, which the caller names."""
        inbox = self._inbox()
        if (asked := inbox.pause) is not None:
            self._log().ack(asked.command_id, "applied")
            return PauseCause.COMMAND, asked.said
        # Its pass's own end drops it: nothing to ack.
        if (stop := self._cancelled()) is not None:
            return PauseCause.COMMAND, stop.said
        if (outer := self._outer_paused()) is not None:
            return PauseCause.ENCLOSING, f"enclosing run {outer.cycle_id} was paused"
        return None

    def _skips(self) -> list[tuple[str, str]]:
        """Each skip standing and the candidate it names, off one read of the log."""
        if self.cycle is None:
            return []
        book = self._log().book()
        standing = book.controls(self.cycle).for_holds({self.hold}).skips
        filed = [record for ask in standing if (record := book.filing(ask.command_id)) is not None]
        return [
            (record.command_id, record.payload.candidate_id)
            for record in filed
            if isinstance(record.payload, SkipSearchpointPayload)
        ]

    def skips_asked(self) -> frozenset[str]:
        """The candidates a skip stands on."""
        return frozenset(named for _, named in self._skips())

    def spend_skip(self, candidate_id: str) -> None:
        self._log().ack(next(skip for skip, named in self._skips() if named == candidate_id), "applied")

    def void_skips(self, candidate_id: str) -> None:
        """*candidate_id*'s walk ended: a skip still naming it waits for no other."""
        if skips := [skip for skip, named in self._skips() if named == candidate_id]:
            self._log().void(skips, "its candidate's walk had ended")

    def standing_submission(self, opened_at: str) -> tuple[str, SubmitArmsPayload] | None:
        """The first answer to the gate declared at *opened_at*, not taken: the round's arms are banked before
        `take_submission` acks them. An answer filed before that gate read an earlier one open, its ack landing once
        that one closed however late: it answers no gate, and is voided as this one meets it."""
        standing = self._inbox().submissions
        if stale := [ask.command_id for ask, _ in standing if ask.at < opened_at]:
            self._log().void(stale, "it was asked before this gate opened")
        return next(((ask.command_id, asked) for ask, asked in standing if ask.at >= opened_at), None)

    def take_submission(self, command_id: str) -> None:
        self._log().ack(command_id, "applied")

    def refuse_submission(self, command_id: str, refusal: Refusal) -> None:
        self._log().ack(command_id, "rejected", refusal.message, refusal)

    def void_submissions(self) -> None:
        """The gate's close (`round.py::operator_arms`): every answer still standing under this run's hold answers no
        later gate."""
        if standing := self._inbox().submissions:
            self._log().void([ask.command_id for ask, _ in standing], "the gate closed on another answer")

    def sample_lookahead(self) -> LookaheadPress:
        if self.cycle is None:
            return UNARMED
        return self._log().book().lookahead(self.cycle).press

    def spend_sample_lookahead(self) -> None:
        """One ack per round removes a plain press and leaves an ``auto`` one standing; a
        followed Max speed is its enclosing run's to spend."""
        asked = self._inbox().lookahead
        if asked is not None and not asked.taken:
            self._log().ack(asked.command_id, "applied")


def run_control() -> RunControl:
    """THE run's control, its scope's ``pause``; an unarmed one where none is bound."""
    pause = run_scope().pause
    return RunControl() if pause is None else held(pause, RunControl)


class RunBoundary:
    """A producer's stretch on a cycle, a run's or a scoring pass's, which its job's claim holds
    (`holders.py::holder_of`): the one writer of a control's *cycle* and *hold*, armed over the control it is opened
    under (its runs around, its acts then these), keyed by that job. A pass's close calls `release`, which settles
    what it never took while its job still holds the cycle (`CampaignStore.settle_inbox`: an answer it banked is
    applied, the rest voided); a run's stop settles at `CampaignStore.declare_stop`, and a run never calls it."""

    def __init__(self, stores: Stores, hop: CycleHop, *, acting: tuple[str, ...] = ()) -> None:
        self._stores, self._hop = stores, hop
        held, opener = stores.campaigns.holder(hop), run_control()
        self.control = replace(
            opener,
            commands=stores.commands,
            cycle=stores.campaigns.subject(hop),
            acting=(*opener.acting, *acting),
            hold=None if held is None else held.job.job_id,
        )

    def release(self) -> None:
        self._stores.campaigns.settle_inbox(self._hop)
