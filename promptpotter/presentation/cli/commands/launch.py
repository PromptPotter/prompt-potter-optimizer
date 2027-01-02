"""The launch verbs: their flags parsed into one payload, dispatched through the application's one
run def (`runner/entry.py::run_job`) where its job runs here, watched under its Ctrl+C."""

import argparse
import asyncio
import contextlib
import functools
import json
import logging
import shlex
import signal
import sys
from collections.abc import Callable, Coroutine, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from pydantic_core import to_jsonable_python

from promptpotter.application.bench.line import run_result
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands import campaign_acts
from promptpotter.application.commands.cycle_acts import read_payload_file
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, launches
from promptpotter.application.commands.launching import job_act, start_preview
from promptpotter.application.cycle_addressing import cycle_target
from promptpotter.application.dataset_listing import no_dataset_hint
from promptpotter.application.datasets.fork_draft import reopen_draft
from promptpotter.application.datasets.origin_readiness import FieldGap, checklist_field
from promptpotter.application.head_to_head_price import StartPreview
from promptpotter.application.hierarchy_listing import unstarted_entry
from promptpotter.application.initialization.mint import ConfigDriftError, OriginIncompleteError
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.reaper import deaths_swept
from promptpotter.application.path_patch import evidence_command, path_patch, root_request, set_pairs
from promptpotter.application.pipeline_responses import STEER_OUTSIDE_INFO
from promptpotter.application.read_params import CommandParams
from promptpotter.application.runner.entry import run_job
from promptpotter.application.views.readout import checkin_readout
from promptpotter.application.views.render import answers
from promptpotter.application.views.render.phase import refusal_text, render_completion, stop_next_lines
from promptpotter.config.logging import setup_logging
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, ConfigPatch
from promptpotter.domain.checkin_draft import OriginResolution
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedJob
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    CancelPayload,
    CommandPayload,
    DiscardDraftPayload,
    EditDraftCampaignPayload,
    MintCampaignPayload,
    OpenForkDraftPayload,
    ResolveOriginPayload,
    StartCheckinPayload,
    StartForkPayload,
    StartRunPayload,
)
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.job import Job
from promptpotter.domain.layer_fold import Layer, fold_layers
from promptpotter.domain.phases import StopOutcome, StopReason, stop_reason_outcome, worst_exit
from promptpotter.domain.records.box import Box
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import said_text
from promptpotter.domain.spend_rows import MeteredSpend
from promptpotter.presentation.cli.first_run import ensure_api_key
from promptpotter.presentation.cli.main import bounded_read, budget_from_args, lookahead_from_args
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
    lines = [said_text(entry.said) for entry in status.queue if entry.job_id == launch.job_id]
    lines.append(
        f"Queued as job {launch.job_id}: it starts in its own process at its turn. "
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
            run_result(session.store, session.store.campaigns.campaign_cycle(session.hop), ended.bench),
            pipeline_schema=session.bound_resolution.chain,
            dataset_name=session.dataset_said,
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


def _config(args: argparse.Namespace, typed: Mapping[str, Any]) -> dict[str, Any]:
    """`--config`'s `campaign` section under what `--set config.…` *typed*: one patch."""
    filed = read_payload_file(Path(args.config)) if args.config else {"campaign": {}}
    if not isinstance(filed, dict) or "campaign" not in filed:
        raise OperatorInputError(f"{args.config} holds no `campaign` section: what it changes goes under one.")
    parts = (filed["campaign"], typed)
    asked = [OperatorInputError.validating(ConfigPatch, part, under=("config",)).stated for part in parts]
    return fold_layers(CAMPAIGN_RULE, [Layer("asked", part) for part in asked], as_patch=True).document


def _config_sets(args: argparse.Namespace) -> dict[str, Any]:
    """`--set` where no draft is edited: a config's paths alone."""
    pairs = set_pairs(args.sets)
    if stray := [path for path, _ in pairs if not path.startswith("config.")]:
        raise OperatorInputError(f"--set {', '.join(stray)} edits a draft, and this opens none: set config.PATH=VALUE.")
    return dict(path_patch(CycleStart, pairs).get("config", {}))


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


def _draft_kept(args: argparse.Namespace, draft_id: str, gaps: Sequence[FieldGap] = (), *, preview: bool) -> list[str]:
    """The check-in kept, where one is: what it cost, and the line typed on it: a *preview* or its Start,
    what this terminal alone was asked, each edit typed that it does not hold, and each open field."""
    if (draft := args.stores.drafts.read_draft(draft_id)) is None:
        return []
    (spent,) = unstarted_entry(args.stores, draft).figures
    here = [flag for flag, asked in (("--preview", preview), ("--no-wait", args.no_wait)) if asked]
    potter = "promptpotter" if args.tenant is None else shlex.join(["promptpotter", "--tenant", args.tenant])
    line = [
        potter,
        f"new {StartCheckinPayload.cli_spelling('draft_id')} {draft_id}",
        *here,
        *map(shlex.quote, args.unlaid),
    ]
    line += [f"--set {gap.typed}=<value>" for gap in gaps]
    cost = ", ".join(filter(None, [spent.value, spent.sub]))
    return [
        f"Check-in {draft_id} is kept. It has cost {cost}.\n"
        f"Go on in the browser, or by:\n  {' '.join(line)}\nDrop it by:\n  {potter} discard-draft {draft_id}"
    ]


def interrupted_lines(args: argparse.Namespace) -> list[str]:
    """What a Ctrl+C left, past an act that said no stop of its own. A launch that asked its jobs made its runs, which
    stand paused; one stopped before started nothing, its check-in kept."""
    if not any(launches(kind) for kind in CommandKind if kind.cli_verb == args.command):
        replayed = "next: every cell it measured is banked, and a rerun replays them"
        return ["Stopped.", replayed, f"cli:  `{args.command}`"]
    # Unset where it was stopped before its launch was asked, or before its file was a check-in.
    launched, checkin = getattr(args, "launched", None), getattr(args, "checkin", None)
    registry, asker = CommandDispatcher(args.stores).job_registry, acting_principal(args.stores.identity)
    jobs = [] if launched is None else registry.launched_by(launched, principal_id=asker.id)
    if len(jobs) > 1 and not all(job.released for job in jobs):
        return [f"Each root runs in its own process and was asked to stop. How each ended: `command {launched}`"]
    if jobs:
        return ["Paused. Completed work is saved.", *stop_next_lines(StopReason.PAUSED)]
    return ["Nothing was started.", *([] if checkin is None else _draft_kept(args, checkin, preview=args.preview))]


def _still_open(gaps: Sequence[FieldGap], turn: OriginResolution | None) -> str:
    lines = ["Open fields:", *(f"  - {g.typed}: {g.hint}" for g in gaps)]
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
    typed = path_patch(EditDraftPatch, set_pairs(args.sets))
    if config := _config(args, typed.pop("config", None) or {}):
        typed["config"] = config
    lookahead = lookahead_from_args(args)
    # A flag lays over what the config or a `--set start.` says.
    start = typed.pop("start", None) or {}
    budget = {
        **((config.get("optimization") or {}).pop("budget", None) or {}),
        **(start.get("budget") or {}),
        **budget_from_args(args).model_dump(mode="json"),
    }
    flags = {
        "budget": budget,
        "lookahead": lookahead and lookahead.model_dump(mode="json"),
        "roots": [root_request(raw) for raw in args.roots],
        "into": args.into,
    }
    if start := {**start, **{name: value for name, value in flags.items() if value}}:
        typed["start"] = start
    flagged = {"raw_task_description": _task_text(args), "slug": args.draft and args.slug}
    named = {k: v for k, v in flagged.items() if v is not None}
    if args.files:
        named["files"] = await asyncio.to_thread(_files_beside, args.files)
    if twice := sorted(named.keys() & typed.keys()):
        raise OperatorInputError(f"{', '.join(twice)} is given by --set and by its own flag, one of them.")
    typed |= named
    # All refused before the file is read, which then names the draft; one edit, so it is laid whole or not at all.
    patch = OperatorInputError.validating(EditDraftPatch, typed)
    draft_id = args.draft or await _ingested(args, dispatcher)
    payload, turn = StartCheckinPayload(draft_id=draft_id), None
    texts = {"config": args.config, "task-file": args.task_file, "task-text": args.task_text, "slug": flagged["slug"]}
    stated_by = [(name, value) for name, value in texts.items() if value is not None]
    stated_by += [("set", f"start.{name}={json.dumps(value)}") for name, value in start.items()]
    args.unlaid = [
        word
        for name, value in (
            *stated_by,
            *(("file", f) for f in args.files),
            *(("set", s) for s in args.sets if not s.startswith("start.")),
        )
        for word in (f"--{name}", value)
    ]
    args.checkin = draft_id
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
        for file in draft.files:
            if file.sheet:
                logger.info("%s: %s", file.filename, file.sheet)
        if opened.turn_owed:
            resolve = CommandCall(ResolveOriginPayload(draft_id=draft_id), door=Door.TERMINAL)
            with checkin_readout(dispatcher.stores, draft_id, _SINK):
                resolved = (await dispatcher.answer(campaign_acts.resolve_origin, resolve)).result
            turn, draft = resolved.resolution, resolved.draft
        if draft.held.own_prompt:
            logger.info("Starting prompt: your prompt, as it stands")
        # No one is asked here, so what the rows propose, or the turn in their place, is laid and said; `--set` says
        # otherwise.
        said = [] if turn is None else [c for c in turn.raised if (row := checklist_field(c.field)) and row.by_rows]
        for proposal in (*draft.proposals, *said):
            laid = CommandCall(proposal.payload, door=Door.TERMINAL)
            await dispatcher.answer(campaign_acts.edit_draft_campaign, laid)
            logger.info("Check-in laid: %s (%s)", proposal.label, proposal.evidence)
        started = await _started(args, dispatcher, payload, len(draft.held.start.roots))
    except PotterError as exc:
        gaps = exc.gaps if isinstance(exc, OriginIncompleteError) else ()
        still = [_still_open(gaps, turn)] if gaps else []
        for note in (*still, *_draft_kept(args, draft_id, gaps, preview=args.preview)):
            exc.add_note(note)
        raise
    if isinstance(started, StartPreview):
        return _previewed(started, *_draft_kept(args, draft_id, preview=started.refusal is not None))
    return started


def _files_beside(paths: Sequence[str]) -> list[dict[str, Any]]:
    try:
        return [{"filename": Path(path).name, "blob": bounded_read(Path(path))} for path in paths]
    except OSError as unread:
        raise OperatorInputError(f"--file is not read: {unread}") from None


async def _ingested(args: argparse.Namespace, dispatcher: CommandDispatcher) -> str:
    path = Path(args.dataset)
    payload = campaign_acts.upload_payload([(path.name, await asyncio.to_thread(bounded_read, path))], args.slug)
    call = CommandCall(payload, door=Door.TERMINAL)
    draft = (await dispatcher.answer(campaign_acts.ingest_upload, call)).result
    if draft.held.sheet:
        logger.info("%s: %s", path.name, draft.held.sheet)
    return draft.draft_id


def _named_mint(args: argparse.Namespace, dispatcher: CommandDispatcher) -> MintCampaignPayload:
    if not args.dataset:
        refused = OperatorInputError("`new` requires a dataset name (`new justlogic/d234`).")
        refused.add_note(no_dataset_hint(dispatcher.stores))
        raise refused
    try:
        validate_dataset_name(args.dataset)
    except ValueError:
        here = "a folder, not the file with the rows" if Path(args.dataset).is_dir() else "no file here"
        raise OperatorInputError(f"{args.dataset} is {here}, and no dataset has such a name.") from None
    if args.slug:
        raise OperatorInputError("--slug names the dataset a FILE becomes; a dataset name has its own.")
    if args.files:
        raise OperatorInputError(
            f"--file is read by a check-in, and a dataset name opens none: `open-dataset-draft {args.dataset}` does, "
            "then `new --draft ID --file PATH`."
        )
    return OperatorInputError.validating(
        MintCampaignPayload,
        {
            "dataset_name": args.dataset,
            "roots": [root_request(raw) for raw in args.roots],
            "into": args.into,
            "config": _config(args, _config_sets(args)) or None,
            "task_text": _task_text(args),
            "budget": budget_from_args(args),
            "step_rounds": args.step_rounds,
            "lookahead": lookahead_from_args(args),
        },
    )


def _previewed(read: StartPreview, *notes: str) -> CommandResult:
    human = f"{answers.start_costs(read)}\nNothing was started."
    if (refused := read.refusal) is not None:
        human = refusal_text(refused)
    return CommandResult(
        data={**read.model_dump(mode="json"), "notes": notes},
        human="\n\n".join([human, *notes]),
        exit_code=0 if refused is None else StopOutcome.FAILED.exit_code,
    )


@_launch_verb
async def cmd_new(args: argparse.Namespace, dispatcher: CommandDispatcher) -> CommandResult:
    if args.draft is None and not (args.dataset and await asyncio.to_thread(Path(args.dataset).is_file)):
        named = await _started(args, dispatcher, (mint := _named_mint(args, dispatcher)), len(mint.roots))
        started = _previewed(named) if isinstance(named, StartPreview) else named
    else:
        started = await _checkin(args, dispatcher)
    if isinstance(started, CommandResult):
        return started
    if len(started.launches) > 1:
        return await _watch_all(dispatcher, started)
    return await _watch(dispatcher, started)


async def _started(
    args: argparse.Namespace,
    dispatcher: CommandDispatcher,
    payload: MintCampaignPayload | StartCheckinPayload,
    roots: int,
) -> LaunchAnswer | StartPreview:
    """*payload* previewed, or its *roots* launched: one root here, several each in its own process."""
    if args.preview:
        return await start_preview(dispatcher.stores, payload)
    return await _launch(args, dispatcher, payload, here=roots < 2)


async def _watch_all(dispatcher: CommandDispatcher, answer: LaunchAnswer) -> CommandResult:
    """Each root runs in its own process, as a server launch does; this waits on every root's END line, woken by its
    write. A root refused before it started fails the act, named by its label."""
    stores, jobs = dispatcher.stores, dispatcher.job_registry
    asked = [launch.job_id for launch in answer.launches]
    logger.info("Each root writes readout.log in its cycle (`cycles` lists them); Ctrl+C pauses every root.")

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
    # A root that never started ended on its job's refusal, which the read says by its label: a failure, never a silent
    # root fewer; one withdrawn on request reads as an end unobserved.
    unstarted = [
        StopOutcome.FAILED if standing.refusal.code != "command_cancelled" else None
        for standing in read.standings
        if standing.refusal is not None and not standing.started
    ]
    said = answers.command(params, read, Caller(stores, jobs))
    left: list[str] = []
    # The one campaign they stand in, whole: the roots it held before this start too.
    if (stands := stores.campaigns.standing(stores.campaigns.campaign(hops[0].campaign_id))) is not None:
        roots = stores.campaigns.roots(stands.campaign_name).ids.values()
        left = [f"Read it: python -m promptpotter {evidence_command(roots)}"]
    return CommandResult(
        data=to_jsonable_python(LaunchAnswer(command_id=answer.command_id, launches=list(map(LaunchedJob.of, ended)))),
        human="\n\n".join([said.human or "", *left]),
        exit_code=worst_exit(
            [
                *(None if s is None or s.stop_reason is None else stop_reason_outcome(s.stop_reason) for s in stops),
                *unstarted,
            ]
        ),
    )


def _payload(args: argparse.Namespace, address: str) -> StartRunPayload | OpenForkDraftPayload:
    """The whole payload the flags spell, refused as every door refuses one: a `--rewind` or a `--set` cuts a fork."""
    shared = {"address": address, "budget": budget_from_args(args), "lookahead": lookahead_from_args(args)}
    if args.rewind_to_round is None and not args.sets:
        mode = {"from_round": args.resume_from_round, "on_divergence": args.on_divergence}
        resumed = {**shared, "step_rounds": args.step_rounds, "mode": mode, "keys": dict(set_pairs(args.keys))}
        return OperatorInputError.validating(StartRunPayload, resumed)
    if args.resume_from_round is not None:
        raise OperatorInputError("--from rewinds this cycle in place, and --rewind or --set cuts a fork: one of them.")
    args.sets = [*args.sets, *(f"config.keys.{pair}" for pair in args.keys)]
    fork = {
        "round": args.rewind_to_round or 0,
        "keep_rounds": args.rewind_to_round is not None,
        "reason": args.rewind_reason.strip(),
        "start": {"config": _config_sets(args)},
    }
    return OperatorInputError.validating(OpenForkDraftPayload, {**shared, **fork})


async def _fork(
    args: argparse.Namespace, dispatcher: CommandDispatcher, payload: OpenForkDraftPayload
) -> CommandResult:
    """The fork *payload* opens as a draft, started here, or dropped where it does not start. C0 is INHERITED; a steer
    to a non-PERMITTED model needs ``campaign.hands_on``, else only warned. The cap is the authorization; the prompt is
    a courtesy, and a non-TTY run (None) proceeds on it."""
    opened = await dispatcher.answer(campaign_acts.open_fork_draft, CommandCall(payload, door=Door.TERMINAL))
    draft_id, fork, config = opened.result.draft_id, opened.result.fork, payload.start.config
    assert fork is not None, "a fork's draft names its cut"
    try:
        if fork.steer != "clean":
            asked = config.block("pipeline_overlay").items()
            steered = ", ".join(f"{n}.{p}={v!r}" for n, cfg in sorted(asked) for p, v in sorted((cfg or {}).items()))
            permitted = "; ".join(f"{n}: {', '.join(models) or 'none'}" for n, models in sorted(fork.permitted.items()))
            outside = STEER_OUTSIDE_INFO[fork.steer]
            print(f"\n⚠  {outside.title}\n   Asked: {steered}. Permitted models: {permitted}.\n   {outside.detail}\n")
            if _confirmed("Proceed with the hands-on steer?") is False:
                raise SystemExit("Cancelled. The active campaign is unchanged.")
        started = {"draft_id": draft_id, "on_divergence": args.on_divergence, "step_rounds": args.step_rounds}
        launched = await _launch(args, dispatcher, OperatorInputError.validating(StartForkPayload, started))
    except BaseException:
        if dispatcher.stores.drafts.read_draft(draft_id) is not None:
            await dispatcher.dispatch(CommandCall(DiscardDraftPayload(draft_id=draft_id), door=Door.TERMINAL))
        raise
    return await _watch(dispatcher, launched)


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
    target = cycle_target(dispatcher.stores, args.address)
    payload = _payload(args, target.address)
    try:
        if isinstance(payload, OpenForkDraftPayload):
            return await _fork(args, dispatcher, payload)
        launched = await _launch(args, dispatcher, payload)
        after = "" if args.resume_from_round is None else f" from after round {args.resume_from_round}"
        logger.info("Resuming cycle %s%s", target.cycle_id, after)
        # A halt on divergence is the run's DIVERGED stop: its `next_acts` name the fork.
        return await _watch(dispatcher, launched)
    except ConfigDriftError as drift:
        return await _watch(dispatcher, await _launch(args, dispatcher, _fresh_mint(args, drift)))
