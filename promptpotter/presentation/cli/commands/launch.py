"""The launch verbs: their flags parsed into one payload, dispatched through the application's one
run def (`runner/entry.py::run_job`) where its job runs here, watched under its Ctrl+C."""

import argparse
import asyncio
import contextlib
import functools
import logging
import shlex
import signal
import sys
from collections.abc import Callable, Coroutine, Iterator, Sequence
from pathlib import Path
from typing import Any

from pydantic_core import to_jsonable_python

from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands import campaign_acts
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, launches
from promptpotter.application.commands.launching import fork_preview, job_act, start_preview
from promptpotter.application.cycle_addressing import cycle_target
from promptpotter.application.datasets.authored import campaign_file_block
from promptpotter.application.datasets.draft_build import reopen_draft
from promptpotter.application.datasets.origin_readiness import FieldGap, checklist_field
from promptpotter.application.head_to_head_price import StartPreview
from promptpotter.application.hierarchy_listing import unstarted_entry
from promptpotter.application.initialization.mint import ConfigDriftError, OriginIncompleteError
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.reaper import deaths_swept
from promptpotter.application.origin_listing import no_dataset_hint
from promptpotter.application.path_patch import evidence_command, path_patch, root_request, set_pairs, start_command
from promptpotter.application.read_params import CommandParams
from promptpotter.application.runner.entry import run_job
from promptpotter.application.views.readout import checkin_readout
from promptpotter.application.views.render import answers
from promptpotter.application.views.render.phase import refusal_text, render_completion, stop_next_lines
from promptpotter.config.logging import setup_logging
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.campaign_config import CAMPAIGN_RULE
from promptpotter.domain.checkin_draft import OriginResolution
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedJob
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    CancelPayload,
    CommandPayload,
    EditDraftCampaignPayload,
    ForkCyclePayload,
    MintCampaignPayload,
    ResolveOriginPayload,
    StartCheckinPayload,
    StartRunPayload,
    sent,
)
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.draft_edit import CampaignLayer, EditDraftPatch, OptimizationOverrides
from promptpotter.domain.job import Job
from promptpotter.domain.layer_fold import Layer, fold_layers
from promptpotter.domain.phases import StopOutcome, StopReason, stop_reason_outcome, worst_exit
from promptpotter.domain.records.box import Box
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.said import said_text
from promptpotter.domain.spend import Budget
from promptpotter.domain.spend_rows import MeteredSpend
from promptpotter.domain.strict_model import UPLOAD_READ_BYTES
from promptpotter.presentation.cli.first_run import ensure_api_key
from promptpotter.presentation.cli.main import budget_from_args, lookahead_from_args
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import DatasetAccessError, OperatorInputError, PotterError
from promptpotter.shared.identity import acting_principal

logger = logging.getLogger("promptpotter.presentation.cli")

# Where this terminal reads a readout: its check-in's, then its run's.
_SINK = functools.partial(print, flush=True)

_Verb = Callable[[argparse.Namespace, CommandDispatcher], Coroutine[Any, Any, CommandResult]]


def _launch_verb(verb: _Verb) -> Callable[[argparse.Namespace], Coroutine[Any, Any, CommandResult]]:
    """Its preamble runs BEFORE the loop exists: a prompt or refusal here never meets a run's Ctrl+C handler. A `--json`
    caller is a program, asked nothing: a launch no key pays refuses at its admission."""

    @functools.wraps(verb)
    def preamble(args: argparse.Namespace) -> Coroutine[Any, Any, CommandResult]:
        if not args.json_output:
            ensure_api_key()
        setup_logging(style="full" if args.verbose else "cli")
        return verb(args, CommandDispatcher(args.stores))

    return preamble


@contextlib.contextmanager
def ctrl_c_cancels(dispatcher: CommandDispatcher, command_id: str) -> Iterator[None]:
    """The first Ctrl+C is the `cancel` of *command_id*, a launch's or a pass's, as every other door's; a refusal is
    said, and what it launched goes on. The second force-quits."""
    loop = asyncio.get_running_loop()
    asked: set[asyncio.Task[None]] = set()

    async def stop() -> None:
        try:
            await dispatcher.dispatch(CommandCall(CancelPayload(command_id=command_id), door=Door.TERMINAL))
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


async def _launch(
    args: argparse.Namespace, dispatcher: CommandDispatcher, payload: CommandPayload, *, here: bool = True
) -> LaunchAnswer:
    """Dispatched as any door's, answering the jobs it asked, its job this terminal's to run (*here*) and a full
    machine refused under `--no-wait`; a dataset refusal keeps its own words, then says what this account can start."""
    call = CommandCall(payload, door=Door.TERMINAL, here=here, no_wait=getattr(args, "no_wait", False))
    args.launched = call.command_id
    try:
        answer = (await dispatcher.dispatch(call)).answer
    except DatasetAccessError as refused:
        refused.add_note(no_dataset_hint(dispatcher.stores))
        raise
    assert isinstance(answer, LaunchAnswer), f"{payload.kind} answers no launch"
    return answer


async def _in_line(dispatcher: CommandDispatcher, launch: LaunchedJob) -> CommandResult:
    status = await asyncio.to_thread(machine_status, dispatcher.job_registry, identity=dispatcher.stores.identity)
    lines = [] if status.notice is None else [said_text(status.notice)]
    lines.append(
        f"Queued as job {launch.job_id}: it starts in its own process when a slot frees. "
        f"Withdraw it: python -m promptpotter cancel-queued {launch.job_id}"
    )
    return CommandResult(data=launch.model_dump(mode="json"), human="\n".join(lines))


async def _watch(dispatcher: CommandDispatcher, answer: LaunchAnswer) -> CommandResult:
    """The job run here, through the one run def, watched to its end under its Ctrl+C; a launch
    queued on a full machine says its place in line, as `machine-status` words it, and ends this process: its own
    starts it when a slot frees."""
    (launch,) = answer.launches
    stores, jobs = dispatcher.stores, dispatcher.job_registry
    if not await asyncio.to_thread(jobs.holds, launch.job_id):
        return await _in_line(dispatcher, launch)

    with ctrl_c_cancels(dispatcher, answer.command_id):
        # The render's session is the one the run ended on: under `--on-divergence fork`, it differs.
        try:
            session, ended = await run_job(launch.job_id, stores, job_act(), readout_sink=_SINK)
        except RefusalError as refused:
            if refused.code != "command_cancelled":
                raise
            # Stopped before its job held a cycle: its END line says so, and the terminal quits as on a Ctrl+C.
            raise KeyboardInterrupt from None
        except asyncio.CancelledError:
            if not (await asyncio.to_thread(jobs.known, launch.job_id)).in_line:
                raise
            # Its place went to another as it planned here, so it is back in line.
            return await _in_line(dispatcher, launch)
    spend = MeteredSpend.of(ended.spend, ceiling_meter(session.purpose))
    return CommandResult(
        data={
            **ended.final.model_dump(),
            "stop_reason": ended.end.reason,
            "error": ended.end.error and ended.end.error.model_dump(),
            "bench": ended.bench.model_dump(),
            "level_series": ended.level_series and ended.level_series.model_dump(),
            "spend": spend.model_dump(),
        },
        human=render_completion(
            ended,
            spend,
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
_SPLIT = "config.dataset_split"
_SEED = "config.run_seed"


def _task_text(args: argparse.Namespace) -> str | None:
    typed: str | None = args.task_text
    if args.task_file is None:
        return typed
    if typed is not None:
        raise OperatorInputError("a task is given by --task-file or --task-text, one of them.")
    try:
        return Path(args.task_file).read_text(encoding="utf-8")
    except (OSError, ValueError) as unread:
        raise OperatorInputError(f"--task-file is not read: {unread}") from None


def _draft_kept(
    args: argparse.Namespace, press: StartCheckinPayload, gaps: Sequence[FieldGap] = (), *, preview: bool
) -> list[str]:
    """The check-in kept, where one is: what it cost, and the line typed on it: the press, a *preview* or its Start,
    what this terminal alone was asked, each edit typed that it does not hold, and each open field."""
    if (draft := args.stores.drafts.read_draft(press.draft_id)) is None:
        return []
    (spent,) = unstarted_entry(args.stores, draft, start=None).figures
    here = [flag for flag, asked in (("--preview", preview), ("--no-wait", args.no_wait)) if asked]
    potter = "promptpotter" if args.tenant is None else shlex.join(["promptpotter", "--tenant", args.tenant])
    line = [potter, start_command(press), *here, *map(shlex.quote, args.unlaid)]
    for gap in gaps:
        # A gap names a checklist row (`FieldGap.of`), which `--set` confirms by its patch path.
        row = checklist_field(gap.field)
        assert row is not None, gap.field
        line.append(f"--set {'.'.join(row.patch_path)}=<value>")
    return [
        f"Check-in {press.draft_id} is kept. It has cost {', '.join(filter(None, [spent.value, spent.sub]))}.\n"
        f"Go on in the browser, or by:\n  {' '.join(line)}\nDrop it by:\n  {potter} discard-draft {press.draft_id}"
    ]


def interrupted_lines(args: argparse.Namespace) -> list[str]:
    """What a Ctrl+C left, past an act that said no stop of its own. A launch's is read off its jobs: a cycle one holds
    is paused, and a start none of them holds a cycle of started nothing, its check-in kept."""
    if not any(launches(kind) for kind in CommandKind if kind.cli_verb == args.command):
        replayed = "next: every cell it measured is banked, and a rerun replays them"
        return ["Stopped.", replayed, f"cli:  `{args.command}`"]
    # Unset where it was stopped before its launch was asked, or before its file was a check-in.
    launched, checkin = getattr(args, "launched", None), getattr(args, "checkin", None)
    registry, asker = CommandDispatcher(args.stores).job_registry, acting_principal(args.stores.identity)
    jobs = [] if launched is None else registry.launched_by(launched, principal_id=asker.id)
    if len(jobs) > 1 and not all(job.released for job in jobs):
        return [f"Each root runs in its own process and was asked to stop. How each ended: `command {launched}`"]
    if any(job.hop is not None for job in jobs):
        return ["Paused. Completed work is saved.", *stop_next_lines(StopReason.PAUSED)]
    return ["Nothing was started.", *([] if checkin is None else _draft_kept(args, checkin, preview=args.preview))]


def _still_open(gaps: Sequence[FieldGap], turn: OriginResolution | None) -> str:
    lines = ["Open fields:", *(f"  - {g.field}: {g.hint}" for g in gaps)]
    if turn is not None and turn.degraded_cause:
        lines += ["", f"The resolver turn came back thin: {turn.degraded_cause}."]
    questions = turn.last_resolution.questions if turn and turn.last_resolution else []
    if questions:
        lines += ["", "The resolver asked:", *(f"  - {q.prompt}".rstrip() for q in questions)]
        lines += ["Answer in a text file by `--file PATH`, which the check-in reads and sets up from again."]
    return "\n".join(lines)


async def _checkin(args: argparse.Namespace, dispatcher: CommandDispatcher) -> LaunchAnswer | CommandResult:
    """A FILE ingested, or a kept `--draft`, edited by `--config`, then by `--set` and `--task-*`, and resolved as the
    browser's Send does, then started, or previewed and kept; a refusal past the ingest says the check-in is kept."""
    if args.draft and args.dataset:
        raise OperatorInputError("a check-in starts from a FILE or a kept --draft, one of them.")
    if args.step_rounds is not None:
        raise OperatorInputError("--step-rounds steps a dataset NAME's start; bound a check-in's by --max-rounds.")
    block = campaign_file_block(Path(args.config)) if args.config else {}
    stated = OperatorInputError.validating(CampaignLayer, block)
    layer = stated.model_dump(mode="json", exclude_unset=True, exclude={"optimization": {"budget"}})
    OperatorInputError.validating(OptimizationOverrides, layer.get("optimization") or {}, under=(_KNOBS,))
    start = {
        # The launch's own bound, which no draft holds; its flags lay over the file's.
        "budget": {**sent(stated.optimization and stated.optimization.budget), **sent(budget_from_args(args))},
        "lookahead": lookahead_from_args(args),
        "roots": [root_request(raw) for raw in args.roots],
        "into": args.into,
    }
    flagged = {"raw_task_description": _task_text(args), "slug": args.draft and args.slug}
    named = {k: v for k, v in flagged.items() if v is not None}
    if args.files:
        named["files"] = await asyncio.to_thread(_files_beside, args.files)
    laid_sets = path_patch(EditDraftPatch, set_pairs(args.sets))
    if twice := sorted(named.keys() & laid_sets.keys()):
        raise OperatorInputError(f"{', '.join(twice)} is given by --set and by its own flag, one of them.")
    typed = laid_sets | named
    # All refused before the file is read, which then names the draft; one edit, so it is laid whole or not at all.
    OperatorInputError.validating(EditDraftPatch, typed)
    layers = [Layer("file", layer), Layer("typed", typed.get("config") or {})]
    if config := fold_layers(CAMPAIGN_RULE, layers, as_patch=True).document:
        typed["config"] = config
    patch = OperatorInputError.validating(EditDraftPatch, typed)
    OperatorInputError.validating(StartCheckinPayload, {"draft_id": args.draft or "to-ingest", **start})
    draft_id = args.draft or await _ingested(args, dispatcher)
    payload, turn = StartCheckinPayload.model_validate({"draft_id": draft_id, **start}), None
    flags = {"config": args.config, "task-file": args.task_file, "task-text": args.task_text, "slug": flagged["slug"]}
    stated_by = [(name, value) for name, value in flags.items() if value is not None]
    args.unlaid = [
        word
        for name, value in (*stated_by, *(("file", f) for f in args.files), *(("set", s) for s in args.sets))
        for word in (f"--{name}", value)
    ]
    args.checkin = payload
    try:
        # Dispatched, as the browser's: a direct draft write records nothing and re-bills every retry.
        if typed:
            edit = EditDraftCampaignPayload(draft_id=draft_id, patch=patch)
            try:
                await dispatcher.answer(campaign_acts.edit_draft_campaign, CommandCall(edit, door=Door.TERMINAL))
            except PotterError as refused:
                refused.add_note("Nothing typed was laid on the check-in: correct the refused edit in the line below.")
                raise
        args.unlaid = []
        # The draft's read decides whether a turn is owed; one turn, and a residual gap surfaces
        # below with --set instructions.
        opened = await reopen_draft(dispatcher.stores, draft_id)
        draft = opened.draft
        if opened.turn_owed:
            resolve = CommandCall(ResolveOriginPayload(draft_id=draft_id), door=Door.TERMINAL)
            with checkin_readout(dispatcher.stores, draft_id, _SINK):
                resolved = (await dispatcher.answer(campaign_acts.resolve_origin, resolve)).result
            turn, draft = resolved.resolution, resolved.draft
        # No one is asked here, so what the rows propose is laid and said; `--set` says otherwise.
        for proposal in draft.proposals:
            laid = CommandCall(proposal.payload, door=Door.TERMINAL)
            await dispatcher.answer(campaign_acts.edit_draft_campaign, laid)
            logger.info("Check-in laid: %s (%s)", proposal.label, proposal.evidence)
        started = await _started(args, dispatcher, payload)
    except PotterError as exc:
        gaps = exc.gaps if isinstance(exc, OriginIncompleteError) else ()
        still = [_still_open(gaps, turn)] if gaps else []
        for note in (*still, *_draft_kept(args, payload, gaps, preview=args.preview)):
            exc.add_note(note)
        raise
    if isinstance(started, StartPreview):
        return _previewed(started, *_draft_kept(args, payload, preview=started.refusal is not None))
    return started


def _bounded_read(path: Path) -> bytes:
    with path.open("rb") as fh:
        return fh.read(UPLOAD_READ_BYTES)


def _files_beside(paths: Sequence[str]) -> list[dict[str, Any]]:
    try:
        return [{"filename": Path(path).name, "blob": _bounded_read(Path(path))} for path in paths]
    except OSError as unread:
        raise OperatorInputError(f"--file is not read: {unread}") from None


async def _ingested(args: argparse.Namespace, dispatcher: CommandDispatcher) -> str:
    path = Path(args.dataset)
    payload = campaign_acts.upload_payload([(path.name, await asyncio.to_thread(_bounded_read, path))], args.slug)
    call = CommandCall(payload, door=Door.TERMINAL)
    return (await dispatcher.answer(campaign_acts.ingest_upload, call)).result.draft_id


def _named_mint(args: argparse.Namespace, dispatcher: CommandDispatcher) -> MintCampaignPayload:
    if not args.dataset:
        refused = OperatorInputError("`new` requires a dataset name (`new justlogic/d234`).")
        refused.add_note(no_dataset_hint(dispatcher.stores))
        raise refused
    if args.slug:
        raise OperatorInputError("--slug names the dataset a FILE becomes; a dataset name has its own.")
    if args.files:
        raise OperatorInputError(
            f"--file is read by a check-in, and a dataset name opens none: `open-dataset-draft {args.dataset}` does, "
            "then `new --draft ID --file PATH`."
        )
    taken = (f"{_KNOBS}.", f"{_SPLIT}.", f"{_SEED}=")
    if stray := [s.partition("=")[0] for s in args.sets if not s.startswith(taken)]:
        raise OperatorInputError(
            f"--set {', '.join(stray)} edits a draft, and a dataset name opens none. On a name: {_KNOBS}.<knob>, "
            f"{_SPLIT}.<count> or {_SEED}."
        )
    pairs, axis = set_pairs(args.sets), f"{_KNOBS}.budget."
    config = path_patch(EditDraftPatch, [pair for pair in pairs if not pair[0].startswith(axis)]).get("config", {})
    # The launch's own bound, which no draft holds; its flags lay over it.
    capped = path_patch(Budget, [(path.removeprefix(axis), raw) for path, raw in pairs if path.startswith(axis)])
    return OperatorInputError.validating(
        MintCampaignPayload,
        {
            "dataset_name": args.dataset,
            "roots": [root_request(raw) for raw in args.roots],
            "into": args.into,
            "dataset_split": config.get("dataset_split"),
            "run_seed": config.get("run_seed"),
            "optimization": config.get("optimization"),
            "campaign_config": args.config and campaign_file_block(Path(args.config)),
            "task_text": _task_text(args),
            "budget": {**capped, **budget_from_args(args).model_dump(exclude_unset=True)},
            "step_rounds": args.step_rounds,
            "lookahead": lookahead_from_args(args),
        },
    )


def _previewed(read: StartPreview, *notes: str) -> CommandResult:
    refused = read.refusal
    human = f"{answers.start_costs(read)}\nNothing was started." if refused is None else refusal_text(refused)
    return CommandResult(
        data={**read.model_dump(mode="json"), "notes": notes},
        human="\n\n".join([human, *notes]),
        exit_code=0 if refused is None else StopOutcome.FAILED.exit_code,
    )


@_launch_verb
async def cmd_new(args: argparse.Namespace, dispatcher: CommandDispatcher) -> CommandResult:
    if args.draft is None and not (args.dataset and await asyncio.to_thread(Path(args.dataset).is_file)):
        named = await _started(args, dispatcher, _named_mint(args, dispatcher))
        started = _previewed(named) if isinstance(named, StartPreview) else named
    else:
        started = await _checkin(args, dispatcher)
    if isinstance(started, CommandResult):
        return started
    if len(started.launches) > 1:
        return await _watch_all(args, dispatcher, started)
    try:
        return await _watch(dispatcher, started)
    except PotterError as refused:
        # Refused in its job: the check-in it started from still stands, where it started from one.
        if (checkin := getattr(args, "checkin", None)) is not None:
            for note in _draft_kept(args, checkin, preview=False):
                refused.add_note(note)
        raise


async def _started(
    args: argparse.Namespace, dispatcher: CommandDispatcher, payload: MintCampaignPayload | StartCheckinPayload
) -> LaunchAnswer | StartPreview:
    """*payload* previewed, or launched: one root here, several each in its own process."""
    if args.preview:
        return await start_preview(dispatcher.stores, payload)
    return await _launch(args, dispatcher, payload, here=len(payload.roots) < 2)


async def _watch_all(args: argparse.Namespace, dispatcher: CommandDispatcher, answer: LaunchAnswer) -> CommandResult:
    """Each root runs in its own process, as a server launch does; this waits on every root's END line, woken by its
    write. A root refused before it minted fails the act, named by its label."""
    stores, jobs = dispatcher.stores, dispatcher.job_registry
    asked = [launch.job_id for launch in answer.launches]
    logger.info(
        "Each root writes readout.log in its cycle (`cycles` lists them); Ctrl+C pauses every root, and cancels one "
        "that holds no cycle yet."
    )

    def every_end(box: Box) -> list[Job] | None:
        roots = [box.jobs[job_id] for job_id in asked]
        return roots if all(root.released for root in roots) else None

    with ctrl_c_cancels(dispatcher, answer.command_id):
        async with deaths_swept(stores.root):
            ended = await jobs.until(every_end)
    hops = [root.hop for root in ended if root.hop is not None]
    stops = [stores.campaigns.run_state(hop).stop for hop in hops]
    params = CommandParams(command_id=answer.command_id)
    read = await asyncio.to_thread(read_command, stores, jobs, params.command_id)
    # A root that minted no cycle ended on its job's refusal, which the read says by its label: a failure, never a
    # silent root fewer; one withdrawn on request reads as an end unobserved.
    unminted = [
        StopOutcome.FAILED if standing.refusal.code != "command_cancelled" else None
        for standing in read.standings
        if standing.refusal is not None and not standing.started
    ]
    said = answers.command(params, read, Caller(stores, jobs))
    left = [] if hops else ["\n".join(interrupted_lines(args))]
    # The one campaign they stand in, whole: the roots it held before this start too.
    if hops and (stands := stores.campaigns.standing(stores.campaigns.campaign(hops[0].campaign_id))) is not None:
        roots = stores.campaigns.roots(stands.campaign_name).ids.values()
        left = [f"Read it: python -m promptpotter {evidence_command(roots)}"]
    return CommandResult(
        data=to_jsonable_python(LaunchAnswer(command_id=answer.command_id, launches=list(map(LaunchedJob.of, ended)))),
        human="\n\n".join([said.human or "", *left]),
        exit_code=worst_exit(
            [
                *(None if s is None or s.stop_reason is None else stop_reason_outcome(s.stop_reason) for s in stops),
                *unminted,
            ]
        ),
    )


def _payload(args: argparse.Namespace, hop: CycleHop) -> StartRunPayload | ForkCyclePayload:
    """The whole payload the flags spell, refused as every door refuses one: a `--rewind` or a `--steer` cuts a fork."""
    shared = {
        "address": hop.address,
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
        "start": CycleStart(pipeline_overlay=_steer_overlay(args.steer or [])),
    }
    return OperatorInputError.validating(ForkCyclePayload, {**shared, **fork})


def _steer_overlay(specs: list[str]) -> dict[str, dict[str, str]]:
    """Split only: the server reads each value in its param's declared type (`campaign_config.py::LaidSpan.typed`)."""
    overlay: dict[str, dict[str, str]] = {}
    for spec in specs:
        key, sep, raw = spec.partition("=")
        node, dot, param = key.strip().partition(".")
        if not sep or not dot or not node or not param:
            raise OperatorInputError(f"--steer expects NODE.PARAM=VALUE, got {spec!r}")
        overlay.setdefault(node, {})[param] = raw.strip()
    return overlay


def _confirm_steer(dispatcher: CommandDispatcher, hop: CycleHop, payload: ForkCyclePayload) -> ForkCyclePayload:
    """The press the server cuts from *payload* (`launching.py::fork_preview`), the one body `cmd_resume` sends. C0 is
    INHERITED; a steer to a non-PERMITTED model needs ``campaign.babysit``: refused as served where the press is null,
    else only warned. The cap is the authorization; the prompt is a courtesy, and a non-TTY run (None) proceeds on it."""
    preview = fork_preview(dispatcher.stores, hop, payload)
    if preview.press is None:
        assert preview.refusal is not None, "a null press is its steer's refusal"
        raise RefusalError(preview.refusal)
    if preview.steer == "clean":
        return preview.press
    overlay = preview.press.start.pipeline_overlay
    steered = ", ".join(f"{n}.{p}={v!r}" for n, cfg in sorted(overlay.items()) for p, v in sorted(cfg.items()))
    print(
        f"\n⚠  Steering {steered} — NOT permitted by\n   the origin: {preview.permitted or '{} (nothing sanctioned)'}."
        "\n   This branch will be marked babysat (its cells capped at grade B); the origin's C0 is inherited.\n"
    )
    if _confirmed("Proceed with the babysit steer?") is False:
        raise SystemExit("Cancelled. The active campaign is unchanged.")
    return preview.press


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
    if isinstance(payload, ForkCyclePayload):
        payload = _confirm_steer(dispatcher, hop, payload)
    try:
        launched = await _launch(args, dispatcher, payload)
        if isinstance(payload, StartRunPayload):
            after = "" if args.resume_from_round is None else f" from after round {args.resume_from_round}"
            logger.info("Resuming cycle %s%s", hop.cycle_id, after)
        # A halt on divergence is the run's DIVERGED stop: its `next_acts` name the fork.
        return await _watch(dispatcher, launched)
    except ConfigDriftError as drift:
        return await _watch(dispatcher, await _launch(args, dispatcher, _fresh_mint(args, drift)))
