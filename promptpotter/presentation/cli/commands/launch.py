"""The launch verbs: their flags parsed into one payload, dispatched through the application's one
launch door (`launching.py::dispatch_launch`), and a run held here watched under its Ctrl+C."""

import argparse
import asyncio
import contextlib
import functools
import logging
import signal
import sys
from collections.abc import Callable, Coroutine, Iterator, Sequence
from pathlib import Path
from typing import Any

from pydantic_core import to_jsonable_python

from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands import campaign_acts
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, CommandOutcome
from promptpotter.application.commands.launching import dispatch_launch, fork_preview
from promptpotter.application.cycle_addressing import cycle_target
from promptpotter.application.datasets.authored import campaign_file_block
from promptpotter.application.datasets.origin_readiness import checklist_field
from promptpotter.application.initialization.mint import ConfigDriftError, OriginIncompleteError
from promptpotter.application.initialization.stages import Inline, Launched, job_cycle
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.origin_listing import no_dataset_hint
from promptpotter.application.path_patch import arm_request, path_patch, set_pairs
from promptpotter.application.read_params import CommandParams
from promptpotter.application.runner.entry import run_job
from promptpotter.application.views.render import answers
from promptpotter.application.views.render.phase import refusal_text, render_completion
from promptpotter.application.views.render.primitives import said_text
from promptpotter.config.logging import setup_logging
from promptpotter.domain.checkin_draft import OriginResolution
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CancelPayload,
    CommandPayload,
    EditDraftCampaignPayload,
    ForkCyclePayload,
    ForkStart,
    MintCampaignPayload,
    MintHeadToHeadPayload,
    PauseCyclePayload,
    ResolveOriginPayload,
    StartCheckinPayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.phases import stop_reason_outcome, worst_exit
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import UPLOAD_READ_BYTES
from promptpotter.presentation.cli.first_run import ensure_api_key
from promptpotter.presentation.cli.main import budget_from_args, lookahead_from_args
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import ConflictError, DatasetAccessError, OperatorInputError, PotterError

logger = logging.getLogger("promptpotter.presentation.cli")

_Verb = Callable[[argparse.Namespace, CommandDispatcher], Coroutine[Any, Any, CommandResult]]


def _launch_verb(verb: _Verb) -> Callable[[argparse.Namespace], Coroutine[Any, Any, CommandResult]]:
    """Its preamble runs BEFORE the loop exists: a prompt or refusal here never meets a run's Ctrl+C handler. A `--json`
    caller is a program, asked nothing: a launch no key pays refuses at its admission."""

    @functools.wraps(verb)
    def preamble(args: argparse.Namespace) -> Coroutine[Any, Any, CommandResult]:
        if not args.json_output:
            ensure_api_key()
        setup_logging(style="full" if args.verbose else "cli")
        inline = Inline(no_wait=getattr(args, "no_wait", False))
        return verb(args, CommandDispatcher(args.stores, inline=inline))

    return preamble


def ctrl_c_stops_pass(dispatcher: CommandDispatcher, call: CommandCall[Any]) -> contextlib.AbstractContextManager[None]:
    """A paid pass's Ctrl+C: the `cancel` of *call*'s command, as every other door's; the second press force-quits."""
    return _ctrl_c(dispatcher, [CancelPayload(command_id=call.command_id)])


@contextlib.contextmanager
def _ctrl_c(dispatcher: CommandDispatcher, stops: Sequence[CommandPayload]) -> Iterator[None]:
    """The first Ctrl+C sends *stops* in order as any door's press; a refusal is said, and the run
    goes on. The second force-quits."""
    loop = asyncio.get_running_loop()
    asked: set[asyncio.Task[None]] = set()

    async def stop() -> None:
        for payload in stops:
            try:
                await dispatcher.dispatch(CommandCall(payload, door=Door.TERMINAL))
            except PotterError as exc:
                print(refusal_text(Refusal.of(exc)), file=sys.stderr, flush=True)

    interrupted = False

    def on_sigint(_signum: int, _frame: object) -> None:
        nonlocal interrupted
        if interrupted:
            raise KeyboardInterrupt
        interrupted = True
        loop.call_soon_threadsafe(lambda: asked.add(loop.create_task(stop())))

    previous = signal.signal(signal.SIGINT, on_sigint)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, previous)


async def _launch(dispatcher: CommandDispatcher, payload: CommandPayload) -> CommandOutcome[Launched, Any]:
    """Dispatched through the one launch door; a dataset refusal keeps its own words, then says what
    this account can start."""
    try:
        return await dispatch_launch(dispatcher, CommandCall(payload, door=Door.TERMINAL))
    except DatasetAccessError as refused:
        refused.add_note(no_dataset_hint(dispatcher.stores))
        raise


async def _watch(dispatcher: CommandDispatcher, launched: Launched) -> CommandResult:
    """The run held here, watched to its end, Ctrl+C pausing it; a launch queued on a full machine says its place in
    line, as `machine-status` words it, and ends this process: its own starts it when a slot frees."""
    if not launched.inline:
        (launch,) = launched.launches
        status = await asyncio.to_thread(machine_status, dispatcher.job_registry, identity=dispatcher.stores.identity)
        lines = [] if status.notice is None else [said_text(status.notice)]
        lines.append(
            f"Queued as job {launch.job_id}: it starts in its own process when a slot frees. "
            f"Withdraw it: python -m promptpotter cancel-queued {launch.job_id}"
        )
        return CommandResult(data=launch.model_dump(mode="json"), human="\n".join(lines))
    (launch,) = launched.inline
    # The render's session is the one opened: under `--on-divergence fork`, the run's differs.
    async with job_cycle(dispatcher.stores, launch.job_id) as session:
        pause = PauseCyclePayload(**dict(session.hop), reason="Ctrl+C")
        with _ctrl_c(CommandDispatcher(session.store), [pause]):
            _, ended = await run_job(launch.job_id, session, readout_sink=functools.partial(print, flush=True))
    return CommandResult(
        data={
            **ended.final.model_dump(),
            "stop_reason": ended.end.reason,
            "error": ended.end.error and ended.end.error.model_dump(),
            "bench": ended.bench.model_dump(),
            "level_series": ended.level_series and ended.level_series.model_dump(),
            "spend": ended.spend.model_dump(),
        },
        human=render_completion(
            ended,
            pipeline_schema=session.bound_resolution.chain,
            dataset_name=session.dataset_name,
            campaign_dir=session.store.campaigns.campaign_root_dir(session.campaign_id),
        ),
        exit_code=stop_reason_outcome(ended.end.reason).exit_code,
    )


def _confirmed(prompt: str, *, context: str = "") -> bool | None:
    """``None`` = stdin is no TTY: the caller picks its non-interactive default. *context* is said
    only to the person the prompt asks."""
    if not sys.stdin.isatty():
        return None
    if context:
        print(f"\n{context}\n")
    try:
        return input(f"{prompt} [y/N]: ").strip().lower() in {"y", "yes"}
    except EOFError, KeyboardInterrupt:
        print()
        return False


# A dataset name confirms no check-in field: its `--set` lays the campaign knobs alone.
_KNOBS = "config.optimization"


def _draft_kept(draft_id: str) -> str:
    return (
        f"Check-in {draft_id} is kept: finish it by `promptpotter new --draft {draft_id}` or in "
        f"the browser, or drop it with `promptpotter discard-draft {draft_id}`."
    )


def _said_incomplete(
    refused: OriginIncompleteError, turn: OriginResolution | None, draft_id: str
) -> OriginIncompleteError:
    """The Start's own refusal, with what this terminal can do about it."""
    gaps = refused.gaps
    lines = ["Open fields:", *(f"  - {g.field}: {g.hint}" for g in gaps)]
    if turn is not None and turn.degraded_cause:
        lines += ["", f"The resolver turn came back thin: {turn.degraded_cause}."]
    questions = turn.last_resolution.questions if turn and turn.last_resolution else []
    if questions:
        lines += ["", "The resolver asked:", *(f"  - {q.prompt}".rstrip() for q in questions)]
    sets = []
    for gap in gaps:
        # A gap names a checklist row (`FieldGap.of`), which `--set` confirms by its patch path.
        row = checklist_field(gap.field)
        assert row is not None, gap.field
        sets.append(f"--set {'.'.join(row.patch_path)}=<value>")
    lines += ["", "Confirm the open fields and re-run:", f"  promptpotter new --draft {draft_id} " + " ".join(sets)]
    refused.add_note("\n".join(lines))
    return refused


async def _checkin(args: argparse.Namespace, dispatcher: CommandDispatcher) -> Launched:
    """A FILE ingested, or a kept `--draft`, edited by `--set` and resolved as the browser's Send
    does, then started; a refusal past the ingest says the check-in is kept."""
    if args.draft and args.dataset:
        raise OperatorInputError("a check-in starts from a FILE or a kept --draft, one of them.")
    start = {"budget": budget_from_args(args), "lookahead": lookahead_from_args(args)}
    if args.step_rounds is not None:
        start["step_rounds"] = args.step_rounds
    patch = OperatorInputError.validating(EditDraftPatch, path_patch(EditDraftPatch, set_pairs(args.sets)))
    draft_id = args.draft or await _ingested(args, dispatcher)
    try:
        payload = OperatorInputError.validating(StartCheckinPayload, {"draft_id": draft_id, **start})
        # Dispatched, as the browser's: a direct draft write records nothing and re-bills every retry.
        if args.sets:
            edit = EditDraftCampaignPayload(draft_id=draft_id, patch=patch)
            await dispatcher.answer(campaign_acts.edit_draft_campaign, CommandCall(edit, door=Door.TERMINAL))
        # The one command an empty Send sends: the server buys the turn only where one is owed. One
        # turn: a residual gap surfaces below with --set instructions.
        resolve = CommandCall(ResolveOriginPayload(draft_id=draft_id), door=Door.TERMINAL)
        turn = None
        try:
            turn = (await dispatcher.answer(campaign_acts.resolve_origin, resolve)).result.resolution
        except ConflictError as refused:
            if refused.code != campaign_acts.RESOLVER_NOT_OWED:
                raise
        try:
            return (await _launch(dispatcher, payload)).launch
        except OriginIncompleteError as refused:
            raise _said_incomplete(refused, turn, draft_id) from None
    except PotterError as exc:
        exc.add_note(_draft_kept(draft_id))
        raise


async def _ingested(args: argparse.Namespace, dispatcher: CommandDispatcher) -> str:
    file_path = Path(args.dataset)

    def _bounded_read() -> bytes:
        with file_path.open("rb") as fh:
            return fh.read(UPLOAD_READ_BYTES)

    payload = campaign_acts.upload_payload(await asyncio.to_thread(_bounded_read), file_path.name, args.slug)
    call = CommandCall(payload, door=Door.TERMINAL)
    return (await dispatcher.answer(campaign_acts.ingest_upload, call)).result.draft_id


def _named_mint(args: argparse.Namespace, dispatcher: CommandDispatcher) -> MintCampaignPayload:
    if not args.dataset:
        refused = OperatorInputError("`new` requires a dataset name (`new justlogic/d234`).")
        refused.add_note(no_dataset_hint(dispatcher.stores))
        raise refused
    if stray := [s.partition("=")[0] for s in args.sets if not s.startswith(f"{_KNOBS}.")]:
        raise OperatorInputError(
            f"--set {', '.join(stray)} confirms a check-in field, which a dataset name "
            f"does not have. On a name: {_KNOBS}.<knob>."
        )
    knobs = path_patch(EditDraftPatch, set_pairs(args.sets)).get("config", {}).get("optimization")
    return OperatorInputError.validating(
        MintCampaignPayload,
        {
            "dataset_name": args.dataset,
            "optimization": knobs,
            "campaign_config": args.config and campaign_file_block(Path(args.config)),
            "task_text": Path(args.task_file).read_text(encoding="utf-8") if args.task_file else args.task_text,
            "budget": budget_from_args(args),
            "step_rounds": args.step_rounds,
            "lookahead": lookahead_from_args(args),
        },
    )


@_launch_verb
async def cmd_new(args: argparse.Namespace, dispatcher: CommandDispatcher) -> CommandResult:
    if args.draft is None and not (args.dataset and await asyncio.to_thread(Path(args.dataset).is_file)):
        launched = (await _launch(dispatcher, _named_mint(args, dispatcher))).launch
    else:
        launched = await _checkin(args, dispatcher)
    return await _watch(dispatcher, launched)


@_launch_verb
async def cmd_head_to_head(args: argparse.Namespace, dispatcher: CommandDispatcher) -> CommandResult:
    """Each arm runs in its own process, as a server launch does; this waits on them all. Arms never
    queue, so each names its cycle."""
    request = {
        "head_to_head_id": args.head_to_head,
        "arms": [arm_request(raw) for raw in args.arms],
        "budget": budget_from_args(args),
    }
    payload = OperatorInputError.validating(
        MintHeadToHeadPayload, {"dataset_name": args.dataset, "head_to_head": request}
    )
    outcome = await _launch(dispatcher, payload)
    hops = [launch.hop for launch in outcome.launch.launches if launch.hop is not None]
    logger.info("Each arm writes readout.log in its cycle (`cycles` lists them); Ctrl+C pauses every arm.")
    pauses = [PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, reason="Ctrl+C") for hop in hops]
    with _ctrl_c(dispatcher, pauses):
        await asyncio.gather(*outcome.launch.exits)
    stores = dispatcher.stores
    stops = [stores.campaigns.run_state(hop).stop for hop in hops]
    params = CommandParams(command_id=outcome.accepted.command_id)
    read = await asyncio.to_thread(read_command, stores, dispatcher.job_registry, params.command_id)
    said = answers.command(params, read, Caller(stores, dispatcher.job_registry))
    subjects = " ".join(f"--subject campaign:{hop.campaign_id}" for hop in hops)
    return CommandResult(
        data=to_jsonable_python(outcome.answer),
        human=f"{said.human}\n\nRead it: python -m promptpotter evidence {subjects}",
        exit_code=worst_exit(
            [None if s is None or s.stop_reason is None else stop_reason_outcome(s.stop_reason) for s in stops]
        ),
    )


def _payload(args: argparse.Namespace, hop: CycleHop) -> StartRunPayload | ForkCyclePayload:
    """The whole payload the flags spell, refused as every door refuses one: a `--rewind` or a `--steer` cuts a fork."""
    shared = {
        "campaign_id": hop.campaign_id,
        "cycle_id": hop.cycle_id,
        "budget": budget_from_args(args),
        "mode": {"from_round": args.resume_from_round, "on_divergence": args.on_divergence},
        "lookahead": lookahead_from_args(args),
    }
    if args.step_rounds is not None:
        shared["step_rounds"] = args.step_rounds
    if args.rewind_to_round is None and not args.steer:
        return OperatorInputError.validating(StartRunPayload, shared)
    fork = {
        "round": args.rewind_to_round or 0,
        "keep_rounds": args.rewind_to_round is not None,
        "reason": args.rewind_reason.strip(),
        "start": ForkStart(pipeline_overlay=_steer_overlay(args.steer or [])),
    }
    return OperatorInputError.validating(ForkCyclePayload, {**shared, **fork})


def _steer_overlay(specs: list[str]) -> dict[str, dict[str, str]]:
    """Split only: the server reads each value in its param's declared type (`launching.py::_typed_steer`)."""
    overlay: dict[str, dict[str, str]] = {}
    for spec in specs:
        key, sep, raw = spec.partition("=")
        node, dot, param = key.strip().partition(".")
        if not sep or not dot or not node or not param:
            raise OperatorInputError(f"--steer expects NODE.PARAM=VALUE, got {spec!r}")
        overlay.setdefault(node, {})[param] = raw.strip()
    return overlay


def _confirm_steer(dispatcher: CommandDispatcher, hop: CycleHop, overlay: dict[str, dict[str, object]]) -> None:
    """C0 is INHERITED; a steer to a non-PERMITTED model needs ``campaign.babysit``, the dispatcher's gate: this only
    warns. The cap is the authorization; the prompt is a courtesy, and a non-TTY run (None) proceeds on the cap."""
    preview = fork_preview(dispatcher.stores, hop, overlay)
    if preview.steer == "clean":
        return
    steered = ", ".join(f"{n}.{p}={v!r}" for n, cfg in sorted(overlay.items()) for p, v in sorted(cfg.items()))
    print(
        f"\n⚠  Steering {steered} — NOT permitted by\n   the origin: {preview.permitted or '{} (nothing sanctioned)'}."
        "\n   This branch will be marked babysat (its cells capped at grade B); the origin's C0 is inherited.\n"
    )
    if _confirmed("Proceed with the babysit steer?") is False:
        raise SystemExit("Cancelled. The active campaign is unchanged.")


def _fresh_mint(args: argparse.Namespace, drift: ConfigDriftError) -> MintCampaignPayload:
    """A drifted definition's fresh campaign, minted only on the person's yes."""
    (act,) = drift.next_acts
    answer = _confirmed(f"Start a fresh campaign on `{act.value}` instead?", context=str(drift))
    if answer is None:
        raise drift
    if not answer:
        raise SystemExit("Cancelled. Revert the config edits and retry `resume`.")
    fresh = {act.field: act.value, "budget": budget_from_args(args), "lookahead": lookahead_from_args(args)}
    return MintCampaignPayload.model_validate(fresh)


@_launch_verb
async def cmd_resume(args: argparse.Namespace, dispatcher: CommandDispatcher) -> CommandResult:
    hop = cycle_target(dispatcher.stores, args.campaign, args.cycle)
    payload = _payload(args, hop)
    if isinstance(payload, ForkCyclePayload) and payload.start.pipeline_overlay:
        _confirm_steer(dispatcher, hop, payload.start.pipeline_overlay)
    try:
        launched = (await _launch(dispatcher, payload)).launch
        for held in (launch.hop for launch in launched.inline if launch.hop is not None):
            after = "" if args.resume_from_round is None else f" from after round {args.resume_from_round}"
            logger.info("Resuming cycle %s%s", held.cycle_id, after)
        # A halt on divergence is the run's DIVERGED stop: its `next_acts` name the fork.
        return await _watch(dispatcher, launched)
    except ConfigDriftError as drift:
        # Refused where its cycle is opened, by this process (`job_cycle`): no round of it ran.
        return await _watch(dispatcher, (await _launch(dispatcher, _fresh_mint(args, drift))).launch)
