"""The acts on a running cycle and its command: stop, limits, the queue, the loop's presses and stub cleanup."""

from __future__ import annotations

import asyncio
import contextlib
from pathlib import Path
from typing import Any

from promptpotter.application.command_reading import launched_jobs, owned_command
from promptpotter.application.commands.dispatcher import (
    Applier,
    Dispatched,
    DispatchedToCycle,
    RejectedError,
    Replaying,
)
from promptpotter.application.commands.launching import launch_cancels
from promptpotter.application.jobs import quota
from promptpotter.application.jobs.launcher.admission import campaign_sends, change_budget
from promptpotter.application.jobs.launcher.opening import deletable_stubs, destroying
from promptpotter.application.served_dashboard import current_caps
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import (
    CancelPayload,
    CancelQueuedRunPayload,
    ChangeRunLimitsPayload,
    CleanupEmptyCyclesPayload,
    DeleteCyclePayload,
    PauseCyclePayload,
    SetConcurrentCyclesPayload,
    SetSampleLookaheadPayload,
    SkipSearchpointPayload,
    SubmitArmsPayload,
)
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.dashboard_rows import ArmedCaps
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.spend import MONEY_AXES
from promptpotter.infrastructure.store.io import read_yaml
from promptpotter.shared.errors import CycleBusyError, NotFoundError, OperatorInputError, TaskUncancellableError
from promptpotter.shared.identity import acting_principal

# A paid pass reads its cancel as its pause, by its own command id (`RunControl.acting`): it stops
# at its next cell and answers over what it banked. Every kind `measuring.py` answers is one.
_PASS_KINDS = frozenset(k for k in CommandKind if k.handler.startswith("measuring:"))


async def cancel(dispatched: Dispatched[CancelPayload]) -> Applier[object]:
    """A pass still acting: applied, it stands on the log until the pass ends, read by that pass
    alone (`CommandBook.stop`). A launch: each job it launched, by its own act
    (`launching.py::launch_cancels`). A command that ended otherwise is left as it ended, and
    anything else acting is refused, nothing touched."""
    dispatcher, target = dispatched.dispatcher, dispatched.payload.command_id
    stores = dispatcher.stores

    async def _ask() -> None:
        owned = await asyncio.to_thread(owned_command, stores, target)
        kind = owned.filed.kind
        jobs = await asyncio.to_thread(launched_jobs, dispatcher.job_registry, owned)
        if jobs is not None:
            for act in await asyncio.to_thread(launch_cancels, jobs, stores, dispatched.door):
                await dispatcher.dispatch(act)
        elif owned.status == "filed" and kind not in _PASS_KINDS:
            raise TaskUncancellableError(f"{kind} acts to its end; ask again once it ends")
        elif owned.status == "accepted":
            raise TaskUncancellableError(f"{kind} stands for its loop, which takes it")

    return Applier.silent(_ask)


async def change_run_limits(dispatched: DispatchedToCycle[ChangeRunLimitsPayload]) -> Applier[ArmedCaps]:
    """Answers the caps as ARMED, each against its own book: a clamp is said where it was made.
    Clamped to the account FIRST: unclamped, a raise here is the way around the host-wallet gate.
    Settable on every arm of a head-to-head: a change that moves a ceiling the arm runs under moves
    it alone, off its head-to-head's budget, so the act is its exit (decisions.md § 0009); a change
    restating the ceilings it stands under leaves the arm in its comparison."""
    dispatcher, at, change = dispatched.dispatcher, dispatched.at, dispatched.payload
    stores = dispatcher.stores

    def _change_budget() -> bool:
        return change_budget(
            change.budget,
            overshoot=change.overshoot,
            stores=stores,
            job_registry=dispatcher.job_registry,
            at=at,
            # A change naming no money axis reads no config: it sends nothing a clamp asks of.
            sends=campaign_sends(stores, at) if change.budget.named & MONEY_AXES else (),
        )

    async def _apply() -> ArmedCaps:
        if await asyncio.to_thread(_change_budget):
            await asyncio.to_thread(stores.campaigns.act, at.hop, ArmAct.SET_LIMITS)
        return await asyncio.to_thread(current_caps, stores, at.hop)

    return Applier(_apply)


async def limits_armed(replaying: Replaying[ChangeRunLimitsPayload]) -> ArmedCaps:
    """Off the cycle as it stands: caps are a standing state, so what binds now is the honest answer
    to a retry, whatever moved them since; a cycle deleted since answers its 404."""
    sent = replaying.payload
    hop = CycleHop(campaign_id=sent.campaign_id, cycle_id=sent.cycle_id)
    return await asyncio.to_thread(current_caps, replaying.stores, hop)


async def set_concurrent_cycles(dispatched: Dispatched[SetConcurrentCyclesPayload]) -> Applier[object]:
    stores, limit = dispatched.dispatcher.stores, dispatched.payload.max_concurrent_cycles

    async def _apply() -> None:
        quota.set_concurrent_cycles(stores=stores, limit=limit)

    return Applier.silent(_apply)


async def cancel_queued_run(dispatched: Dispatched[CancelQueuedRunPayload]) -> Applier[object]:
    """A queued FORK's stub stays for ``cleanup-empty-cycles``: deleting a cycle is that verb's."""
    dispatcher, job_id = dispatched.dispatcher, dispatched.payload.job_id

    def _apply() -> None:
        stores, registry = dispatcher.stores, dispatcher.job_registry
        # Its own launch only: a job's principal never changes, so it is asked outside the gate.
        job = registry.get(job_id)
        if (
            job is None
            or job.principal_id != acting_principal(stores.identity).id
            or registry.cancel_queued(job_id) is None
        ):
            raise NotFoundError("Not found", code="not_found")

    return Applier.blocking(_apply)


# The loop's presses are refused where no running loop will take it: accepted then, the next launch
# would drop it with nothing done.
def read_payload_file(path: Path) -> Any:
    """A structured payload field the terminal names by a YAML file."""
    try:
        return read_yaml(path)
    except (OSError, ValueError) as exc:
        raise OperatorInputError(str(exc)) from exc


async def pause_cycle(dispatched: DispatchedToCycle[PauseCyclePayload]) -> Applier[object]:
    return Applier.for_loop(
        dispatched, dispatched.dispatcher.stores.campaigns.run_state(dispatched.at.hop).pause_refusal
    )


async def submit_arms(dispatched: DispatchedToCycle[SubmitArmsPayload]) -> Applier[object]:
    state = dispatched.dispatcher.stores.campaigns.run_state(dispatched.at.hop)
    return Applier.for_loop(dispatched, state.arms_refusal(dispatched.payload.keep))


async def skip_searchpoint(dispatched: DispatchedToCycle[SkipSearchpointPayload]) -> Applier[object]:
    return Applier.for_loop(
        dispatched, dispatched.dispatcher.stores.campaigns.run_state(dispatched.at.hop).skip_refusal
    )


async def set_sample_lookahead(dispatched: DispatchedToCycle[SetSampleLookaheadPayload]) -> Applier[object]:
    payload = dispatched.payload
    if not payload.armed:
        # A disarm leaves the loop nothing to take: the record removes the arming.
        async def _disarm() -> None:
            return None

        return Applier.silent(_disarm)
    # `auto` is a mode and stands across launches; one press is spent by its round, so it needs a run.
    return Applier.for_loop(
        dispatched,
        "" if payload.auto else dispatched.dispatcher.stores.campaigns.run_state(dispatched.at.hop).lookahead_refusal,
    )


async def delete_cycle(dispatched: DispatchedToCycle[DeleteCyclePayload]) -> Applier[object]:
    dispatcher, hop = dispatched.dispatcher, dispatched.at.hop
    stores = dispatcher.stores

    def _apply() -> None:
        with destroying(stores, dispatcher.job_registry, hop.campaign_id, cycle_id=hop.cycle_id):
            deleted, reason = stores.campaigns.cleanup_stub_fork_if_empty(hop)
        if not deleted:
            raise RejectedError(reason)

    return Applier.blocking(_apply)


async def cleanup_empty_cycles(dispatched: DispatchedToCycle[CleanupEmptyCyclesPayload]) -> Applier[object]:
    dispatcher, hop = dispatched.dispatcher, dispatched.at.hop
    stores = dispatcher.stores

    def _apply() -> None:
        for _pass in range(2):
            deleted = False
            for stub in deletable_stubs(stores, hop):
                # Asked again at the act: one a run or a pass took since the list stays.
                with (
                    contextlib.suppress(CycleBusyError),
                    destroying(stores, dispatcher.job_registry, stub.campaign_id, cycle_id=stub.cycle_id),
                ):
                    deleted |= stores.campaigns.cleanup_stub_fork_if_empty(stub)[0]
            if not deleted:
                break

    return Applier.blocking(_apply)
