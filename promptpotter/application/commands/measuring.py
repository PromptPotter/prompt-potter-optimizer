from __future__ import annotations

import asyncio

from promptpotter.application.bench import held_out as held_out_pass
from promptpotter.application.bench.export import ExportProjection
from promptpotter.application.bench.line import (
    bank_campaign_result,
    bench_origin,
    bench_selection,
    declare_line_bench,
    line_passes,
    live_cycle_run,
    read_cycle_bench,
)
from promptpotter.application.commands.dispatcher import Applier, DispatchedToCycle
from promptpotter.application.initialization.scoring_scope import open_diagnostic, verb_ledger
from promptpotter.application.jobs.holds import campaign_sends
from promptpotter.application.jobs.launcher.admission import paid_pass
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.run_stop import RUN_STOPS, run_end
from promptpotter.application.session import LaunchClock
from promptpotter.application.views.readout import ReadoutProjection
from promptpotter.domain.bench import PASS_REFUSAL_INFO, BenchScore
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_effects import VerifySaturated
from promptpotter.domain.command_kinds import (
    HeldOutPayload,
    VerifyCandidatePayload,
)
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.phases import stop_refused
from promptpotter.domain.records.passes import PassGradedRecord
from promptpotter.domain.spend import Budget
from promptpotter.domain.verification import BenchPasses
from promptpotter.infrastructure.projections.live_dashboard import DashboardCheckout
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ConflictError
from promptpotter.shared.measurement_context import MeasurementRole


async def verify_candidate(
    dispatched: DispatchedToCycle[VerifyCandidatePayload],
) -> Applier[PassGradedRecord | VerifySaturated]:
    """Answers the graded pass, or what was already measured where that is every sample; its end
    keeps that answer, so a retry and its task's result read this pass, never a later one."""
    stores, at, payload = dispatched.dispatcher.stores, dispatched.at, dispatched.payload

    async def _apply_verify() -> PassGradedRecord | VerifySaturated:
        held_out_pass.refuse_unverifiable(stores, at)
        # Taken HERE, not inside `verify_candidate`: the loop's saturation check calls that under its book.
        async with paid_pass(
            stores=stores,
            pass_kind=MeasurementRole.VERIFY,
            at=at,
            declared=Budget(),
            sends=campaign_sends(stores, at),
            acting=dispatched.command_id,
        ):
            return await held_out_pass.verify_candidate(
                stores=stores,
                at=at,
                candidate_id=payload.candidate_id,
                samples=payload.samples,
                strategy=payload.strategy,
                seed=payload.seed,
                acting=dispatched.command_id,
            )

    return Applier(_apply_verify)


async def held_out(dispatched: DispatchedToCycle[HeldOutPayload]) -> Applier[BenchScore]:
    """Answers the line's headline, which its end keeps."""
    stores, at = dispatched.dispatcher.stores, dispatched.at
    return Applier(lambda: grade_line_bench(stores=stores, at=at, acting=dispatched.command_id))


class BenchTriggerError(ConflictError):
    """The bench pass cannot be sent for this cycle as it stands on disk."""


async def grade_line_bench(*, stores: Stores, at: CampaignCycle, acting: str) -> BenchScore:
    """Admitted exactly where the served status says so (``BenchStatus.can_run``)."""
    async with paid_pass(
        stores=stores,
        pass_kind=MeasurementRole.BENCH,
        at=at,
        declared=Budget(),
        sends=campaign_sends(stores, at),
        acting=acting,
    ):
        status = read_cycle_bench(stores, at).status
        if status.refusal is not None:
            held = "" if status.held_by is None else f" Holder: {status.held_by}."
            raise BenchTriggerError(PASS_REFUSAL_INFO[status.refusal] + held)
        return await _grade(stores, at, acting)


async def _grade(stores: Stores, at: CampaignCycle, acting: str) -> BenchScore:
    hop = at.hop
    standing = stores.campaigns.standing_rounds(hop, moment=None).rounds
    rounds = [standing[n] for n in sorted(standing)]
    async with open_diagnostic(stores, at, acting=acting) as opened:
        session, config = opened.session, opened.config
        origin_sp = opened.points.measured(rounds[0].origin)
        clock = LaunchClock.now()
        optimizer = select_optimizer(config.optimization)
        cycle_dir = CycleDir(stores.campaigns.cycle_dir(hop))
        dashboard = DashboardCheckout(cycle_dir)
        assert dashboard.live.value() is not None, "a launched cycle with rounds is declared"
        dashboard.drain()
        readout = ReadoutProjection(
            stores,
            session.bound_resolution,
            session.dataset,
            measured_unit=session.backend_client.connector.measured_unit,
            sink=None,
        )
        banked: BenchPasses | None = None
        # The round an `at_end` launch grades under: its last.
        with (
            verb_ledger(stores, hop) as ledger,
            scoped(round=rounds[-1].round),
            LedgerIndex.of(ledger.path).projecting() as projecting,
        ):
            dashboard = projecting.add(dashboard)
            readout.open_readout(hop)
            projecting.add(readout)
            projecting.add(ExportProjection(stores, at, session.dataset))
            try:
                try:
                    banked = await bench_origin(
                        session,
                        origin_sp,
                        origin_id=rounds[0].origin.individual.id,
                    )
                    assert banked is not None, "the line holder holds its origin's pass"
                    banked = await bench_selection(
                        session,
                        rounds,
                        points=opened.points,
                        banked=banked,
                        trigger=config.bench_trigger,
                    )
                except (KeyboardInterrupt, asyncio.CancelledError) as stop:
                    # The pass banked itself stopped, so the line's reading over it is the answer.
                    if not session.span.control.paused(stop):
                        raise
                    banked = line_passes(stores, session.campaign)
                score = declare_line_bench(
                    session,
                    config,
                    passes=banked,
                    selecting=False,
                    ending=live_cycle_run(stores, hop).ending,
                )
            except RUN_STOPS as stop:
                raise stop_refused(run_end(stop).reason) from None
            finally:
                # The verb's own clock and cost; each pass it sent banked itself as it was graded.
                if banked is not None:
                    bank_campaign_result(
                        session,
                        clock=clock,
                        finished_at=utcnow_iso(),
                        optimizer_phases=optimizer.phases,
                    )
        return score
