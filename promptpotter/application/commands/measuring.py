import asyncio
import time

from promptpotter.application.bench import held_out as held_out_pass
from promptpotter.application.bench.export import ExportProjection
from promptpotter.application.bench.line import (
    bank_campaign_result,
    bench_origin,
    bench_selection,
    cycle_bench,
    declare_line_bench,
    line_passes,
)
from promptpotter.application.commands.dispatcher import DispatchedToCycle
from promptpotter.application.initialization.scoring_scope import open_diagnostic, verb_ledger
from promptpotter.application.jobs.launcher.admission import campaign_sends, paid_pass
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.run_stop import RUN_STOPS, run_end
from promptpotter.application.views.readout import ReadoutProjection
from promptpotter.domain.bench import PASS_REFUSAL_INFO, BenchScore
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_effects import VerifySaturated
from promptpotter.domain.command_payloads import HeldOutPayload, VerifyCandidatePayload
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.paired_reading import READING_STATE_INFO
from promptpotter.domain.phases import StopReason, stop_refused
from promptpotter.domain.records.passes import PassGradedRecord
from promptpotter.domain.run_handles import LaunchClock
from promptpotter.domain.spend import Budget
from promptpotter.domain.verification import BenchPasses
from promptpotter.infrastructure.projections.live_dashboard import DashboardCheckout
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ConflictError, DiagnosticError
from promptpotter.shared.measurement_context import MeasurementRole


async def verify_candidate(dispatched: DispatchedToCycle[VerifyCandidatePayload]) -> PassGradedRecord | VerifySaturated:
    """Answers the graded pass, or what was already measured where that is every sample; its end
    keeps that answer, so a retry and its task's result read this pass, never a later one."""
    stores, at, payload = dispatched.dispatcher.stores, dispatched.at, dispatched.payload
    held_out_pass.refuse_unverifiable(stores, at)
    # Taken and opened HERE, not inside `verify_candidate`: the loop's saturation check calls that under its book, on
    # its own session.
    async with (
        paid_pass(
            stores=stores,
            pass_kind=MeasurementRole.VERIFY,
            at=at,
            declared=Budget(),
            sends=campaign_sends(stores, at),
            acting=dispatched.command_id,
        ),
        open_diagnostic(stores, at) as session,
    ):
        with verb_ledger(stores, at.hop):
            answered = await held_out_pass.verify_candidate(
                session,
                candidate_id=payload.candidate_id,
                samples=payload.samples,
                strategy=payload.strategy,
                seed=payload.seed,
            )
    if isinstance(answered, VerifySaturated):
        return answered
    # Its pass is filed however its walk ended; the verb answers a stop no pause asked, or nothing read, as refused.
    banked, label = answered.verification, answered.verification.arm.label
    if (stop := banked.stop) is not None and stop.cause is not StopReason.PAUSED:
        if isinstance(stop.cause, StopReason):
            raise stop_refused(stop.cause)
        raise DiagnosticError(f"scoring stopped after {len(banked.cells)} cell(s): {stop.said}.")
    if answered.reading is None:
        raise DiagnosticError(
            f"the fresh cells of {label!r} produced no scoreable sample — there is nothing to read beside the "
            "recorded measurement."
        )
    return answered


async def held_out(dispatched: DispatchedToCycle[HeldOutPayload]) -> BenchScore:
    """Answers the line's headline, which its end keeps."""
    return await grade_line_bench(stores=dispatched.dispatcher.stores, at=dispatched.at, acting=dispatched.command_id)


class BenchTriggerError(ConflictError):
    """The bench pass cannot be sent for this cycle as it stands on disk."""


async def grade_line_bench(*, stores: Stores, at: CampaignCycle, acting: str) -> BenchScore:
    """Admitted exactly where the served status says so (``BenchScore.can_run``)."""
    async with paid_pass(
        stores=stores,
        pass_kind=MeasurementRole.BENCH,
        at=at,
        declared=Budget(),
        sends=campaign_sends(stores, at),
        acting=acting,
    ):
        asked = cycle_bench(stores, at)
        if asked.refusal is not None:
            held = "" if asked.held_by is None else f" Holder: {asked.held_by}."
            raise BenchTriggerError(PASS_REFUSAL_INFO[asked.refusal] + held)
        standing = stores.campaigns.standing_rounds(at.hop, moment=None).rounds
        rounds = [standing[n] for n in sorted(standing)]
        async with open_diagnostic(stores, at) as session:
            origin_sp = session.points.measured(rounds[0].origin)
            clock = LaunchClock(started_at=utcnow_iso(), monotonic=time.monotonic())
            readout = ReadoutProjection(session, sink=None)
            banked: BenchPasses | None = None
            # The round an `at_end` launch grades under: its last.
            with (
                verb_ledger(stores, at.hop) as ledger,
                scoped(round=rounds[-1].round),
                LedgerIndex.of(ledger.path).projecting() as projecting,
            ):
                projecting.add(DashboardCheckout(CycleDir(stores.campaigns.cycle_dir(at.hop))))
                readout.open_readout(session)
                projecting.add(readout)
                projecting.add(ExportProjection(stores, at))
                try:
                    try:
                        banked = await bench_origin(session, origin_sp, origin=rounds[0].origin.individual)
                        assert banked is not None, "the line holder holds its origin's pass"
                        trigger = session.bound_resolution.cycle.config.bench_trigger
                        banked = await bench_selection(session, rounds, banked=banked, trigger=trigger)
                    except (KeyboardInterrupt, asyncio.CancelledError) as stop:
                        # The pass banked itself stopped, so the line's reading over it is the answer.
                        if not run_control().paused(stop):
                            raise
                        banked = line_passes(stores, session.campaign)
                    score = declare_line_bench(session.store, session.at)
                except RUN_STOPS as stop:
                    declare_line_bench(session.store, session.at)
                    raise stop_refused(run_end(stop).reason) from None
                finally:
                    # The verb's own clock and cost; each pass it sent banked itself as it was graded.
                    if banked is not None:
                        phases = session.bound_resolution.optimizer.phases
                        bank_campaign_result(session, clock=clock, finished_at=utcnow_iso(), optimizer_phases=phases)
            _refuse_unread(score)
            return score


def _refuse_unread(score: BenchScore) -> None:
    """RAISES where a pass the line's reading stands on ended with nothing to read, once it is banked: its asker gets
    a refusal, never an answer with no score in it. A pause's cut pass is owed, not faulted."""
    info = READING_STATE_INFO[score.state]
    paused = score.stop is not None and score.stop.cause is StopReason.PAUSED
    if score.subject is None or paused or not info.fault:
        return
    assert score.expected is not None and score.scored is not None, "a pass that decides the line states its rows"
    if score.stop is not None and isinstance(score.stop.cause, StopReason):
        raise stop_refused(score.stop.cause, unmeasured=score.expected - score.scored)
    warned = f" Its backend said: {score.stop.warning}" if score.stop is not None and score.stop.warning else ""
    raise DiagnosticError(
        f"The held-out pass of the {score.subject} graded {score.scored} of {score.expected} rows. {info.sentence}{warned}"
    )
