"""The acts on a running cycle and its command: stop, limits, the queue, the loop's presses and stub cleanup."""

import asyncio
import contextlib
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Any

from promptpotter.application.command_reading import ended_refusal, launched_jobs, owned_command
from promptpotter.application.commands.dispatcher import (
    Dispatched,
    DispatchedToCycle,
    DispatchedToLoop,
    Handled,
    Replaying,
)
from promptpotter.application.commands.launching import cancel_launch
from promptpotter.application.jobs.launcher.admission import campaign_sends, change_budget
from promptpotter.application.jobs.launcher.opening import deletable_stubs, destroying
from promptpotter.application.jobs.reaper import deaths_swept
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.served_dashboard import current_caps
from promptpotter.domain.command_effects import StandingEffect
from promptpotter.domain.command_payloads import (
    CancelPayload,
    CancelQueuedRunPayload,
    ChangeRunLimitsPayload,
    CleanupEmptyCyclesPayload,
    DeleteCyclePayload,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    SkipSearchpointPayload,
    SubmitArmsPayload,
)
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.dashboard_rows import ArmedCaps
from promptpotter.domain.phases import (
    ARMS_NO_GATE,
    LOOKAHEAD_NO_RUN,
    PAUSE_NO_RUN,
    SKIP_NO_WALK,
    RunPhase,
    skip_unwalked,
)
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.spend import MONEY_AXES
from promptpotter.infrastructure.store.io import Listening, read_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, CycleBusyError, NotFoundError, OperatorInputError
from promptpotter.shared.identity import acting_principal


async def cancel(dispatched: Dispatched[CancelPayload]) -> None:
    """A pass still acting: applied, it stands on the log until the pass ends, read by that pass alone
    (`CommandBook.stop`). A launch: every job it launched, opened or not (`launching.py::cancel_launch`). A command
    that ended otherwise is left as it ended, and anything else acting is refused, nothing touched."""
    dispatcher, target = dispatched.dispatcher, dispatched.payload.command_id
    stores = dispatcher.stores
    owned = await asyncio.to_thread(owned_command, stores, target)
    kind = owned.filed.kind
    jobs = await asyncio.to_thread(launched_jobs, dispatcher.job_registry, owned)
    if jobs is not None:
        await cancel_launch(dispatcher, jobs, dispatched.door)
    elif owned.status == "filed" and not kind.cancellable_acting:
        raise ConflictError(f"{kind} acts to its end; ask again once it ends", code="task_uncancellable")
    elif owned.status == "accepted":
        raise ConflictError(f"{kind} stands for its loop, which takes it", code="task_uncancellable")


def change_run_limits(dispatched: DispatchedToCycle[ChangeRunLimitsPayload]) -> ArmedCaps:
    """Answers the caps as ARMED, each against its own book: a clamp is said where it was made. Clamped to the account
    FIRST: unclamped, a raise here is the way around the host-wallet gate. Settable on every root of a comparison: a
    change that moves a ceiling the root runs under moves it alone, off its comparison's budget, so the act is its exit
    (decisions.md § 0009); a change restating the ceilings it stands under leaves the root in its comparison."""
    dispatcher, at, change = dispatched.dispatcher, dispatched.at, dispatched.payload
    stores = dispatcher.stores
    changed = change_budget(
        change.budget,
        overshoot=change.overshoot,
        stores=stores,
        job_registry=dispatcher.job_registry,
        at=at,
        # A change naming no money axis reads no config: it sends nothing a clamp asks of.
        sends=campaign_sends(stores, at) if change.budget.named & MONEY_AXES else (),
    )
    if changed:
        stores.campaigns.act(at.hop, ArmAct.SET_LIMITS)
    return current_caps(stores, at.hop)


async def limits_armed(replaying: Replaying[ChangeRunLimitsPayload]) -> ArmedCaps:
    """Off the cycle as it stands: caps are a standing state, so what binds now is the honest answer
    to a retry, whatever moved them since; a cycle deleted since answers its 404."""
    return await asyncio.to_thread(current_caps, replaying.stores, replaying.payload.hop)


def cancel_queued_run(dispatched: Dispatched[CancelQueuedRunPayload]) -> None:
    """A queued FORK's stub stays for ``cleanup-empty-cycles``: deleting a cycle is that verb's."""
    dispatcher, job_id = dispatched.dispatcher, dispatched.payload.job_id
    stores, registry = dispatcher.stores, dispatcher.job_registry
    # Its own launch only: a job's principal never changes, so it is asked outside the gate.
    job = registry.get(job_id)
    if (
        job is None
        or job.principal_id != acting_principal(stores.identity).id
        or registry.cancel_queued(job_id) is None
    ):
        raise NotFoundError("Not found", code="not_found")


def read_payload_file(path: Path) -> Any:
    """A structured payload field the terminal names by a YAML file."""
    try:
        return read_yaml(path)
    except (OSError, ValueError) as exc:
        raise OperatorInputError(str(exc)) from exc


def accepted_standing(hold: str | None, refusal: Refusal | None, unheld: Refusal | None = None) -> Handled[None]:
    """A loop press, accepted for the loop to take and stamped with *hold*, the job that held its cycle when it was
    asked, so a run takes only a press of its own. Refused where no running loop will take it: *refusal*, its kind's of
    the cycle's run state at the act, else *unheld* where its ask found no job holding the cycle (accepted then, no
    run would take it and nothing would say so)."""
    if refused := refusal or (unheld if hold is None else None):
        raise RefusalError(refused)
    return Handled(None, ack="accepted", effect=StandingEffect(hold=hold))


def pause_cycle(dispatched: DispatchedToLoop[PauseCyclePayload]) -> Handled[None]:
    state = dispatched.dispatcher.stores.campaigns.run_state(dispatched.at.hop)
    return accepted_standing(dispatched.hold, state.pause_refusal, PAUSE_NO_RUN)


def submit_arms(dispatched: DispatchedToLoop[SubmitArmsPayload]) -> Handled[None]:
    state = dispatched.dispatcher.stores.campaigns.run_state(dispatched.at.hop)
    refusal = state.arms_refusal(dispatched.payload.keep, authored=len(dispatched.payload.arms))
    accepted = accepted_standing(dispatched.hold, refusal, ARMS_NO_GATE)
    dispatcher, hop = dispatched.dispatcher, dispatched.at.hop
    word = partial(_arms_word, dispatcher.stores, dispatcher.job_registry, hop, dispatched.command_id)
    return replace(accepted, word=word)


async def _arms_word(stores: Stores, jobs: JobRegistry, hop: CycleHop, command_id: str) -> None:
    """The word of the run that holds *hop* on the answer it accepted, which its round alone can judge
    (`round.py::operator_arms`), raised where it refused or dropped it. A round's bank naming it is that word too: its
    producer may be lost before the ack."""
    campaigns = stores.campaigns

    def heard() -> bool | None:
        # Its gate first: read shut, what the log and the bank read next is all its run will say.
        held = campaigns.run_state(hop).run_phase is RunPhase.GATE
        if stores.commands.book().status(command_id) != "accepted":
            return True
        submitted = campaigns.standing_rounds(hop, moment=None).submitted.values()
        return True if any(banked.command_id == command_id for banked in submitted) else None if held else False

    async with deaths_swept(stores.root):
        answered = await Listening().until(heard, stores.commands.path, campaigns.layout(hop).ledger)
    refused = (
        await asyncio.to_thread(ended_refusal, stores, jobs, command_id) if answered else RefusalError(ARMS_NO_GATE)
    )
    if refused is not None:
        raise refused


async def arms_answered(replaying: Replaying[SubmitArmsPayload]) -> None:
    """A retry of an answer its run has not judged yet waits for that word as its first call does."""
    await _arms_word(replaying.stores, replaying.jobs, replaying.payload.hop, replaying.end.command_id)


def skip_searchpoint(dispatched: DispatchedToLoop[SkipSearchpointPayload]) -> Handled[None]:
    campaigns, hop = dispatched.dispatcher.stores.campaigns, dispatched.at.hop
    named = dispatched.payload.candidate_id
    refusal = campaigns.run_state(hop).skip_refusal
    if refusal is None and not campaigns.standing_rounds(hop, moment=None).walks_on(named):
        refusal = skip_unwalked(named)
    return accepted_standing(dispatched.hold, refusal, SKIP_NO_WALK)


def set_sample_lookahead(dispatched: DispatchedToLoop[SetSampleLookaheadPayload]) -> Handled[None]:
    payload, stores = dispatched.payload, dispatched.dispatcher.stores
    state = stores.campaigns.run_state(dispatched.at.hop)
    if (left := state.superseded_refusal) is not None:
        raise RefusalError(left)
    if not payload.armed:
        # A disarm leaves the loop nothing to take: the record removes the arming.
        return Handled(None)
    if payload.auto:
        # A mode: it stands across launches, held by no run.
        return accepted_standing(dispatched.hold, None)
    # One press is spent by its round, so it needs a run; turning the mode off never does: applied, it ends a
    # standing `auto` at its own ack and arms nothing.
    if state.lookahead_refusal is not None or dispatched.hold is None:
        mode = stores.commands.book().controls(stores.campaigns.subject(dispatched.at.hop)).lookahead
        if mode is not None and mode.press.auto:
            return Handled(None)
    return accepted_standing(dispatched.hold, state.lookahead_refusal, LOOKAHEAD_NO_RUN)


def delete_cycle(dispatched: DispatchedToCycle[DeleteCyclePayload]) -> None:
    dispatcher, hop = dispatched.dispatcher, dispatched.at.hop
    with destroying(dispatcher.stores, dispatcher.job_registry, hop.campaign_id, cycle_id=hop.cycle_id):
        deleted, reason = dispatcher.stores.campaigns.cleanup_stub_fork_if_empty(hop)
    if not deleted:
        raise ConflictError(reason, code="command_rejected")


def cleanup_empty_cycles(dispatched: DispatchedToCycle[CleanupEmptyCyclesPayload]) -> None:
    dispatcher, hop = dispatched.dispatcher, dispatched.at.hop
    stores = dispatcher.stores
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
