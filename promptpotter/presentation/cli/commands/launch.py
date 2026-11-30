"""The launch is the command's own (``initialization/open_cycle.py``); this verb owns its flags and the inline run."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import functools
import json
import logging
import re
import shlex
import signal
import sys
from collections.abc import Callable, Coroutine, Iterator, Sequence
from pathlib import Path
from typing import Any

from promptpotter.application.account import local_stores
from promptpotter.application.caller import Caller
from promptpotter.application.commands import (
    draft_editing,
    launching,
    origin_resolving,
    workspace_edits,
)
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import dispatch_start_checkin, fork_preview
from promptpotter.application.cycle_addressing import SessionCtx, cycle_target
from promptpotter.application.datasets.authored import (
    campaign_file_block,
)
from promptpotter.application.datasets.origin_readiness import checklist_field
from promptpotter.application.head_to_head_price import ArmPrice, HeadToHeadPrice
from promptpotter.application.initialization.mint import ConfigDriftError, OriginIncompleteError
from promptpotter.application.initialization.stages import HeldLaunch, Inline, Launched
from promptpotter.application.jobs.machine_status import served_machine_status
from promptpotter.application.origin_listing import no_dataset_hint
from promptpotter.application.path_patch import path_patch
from promptpotter.application.read_params import ReadParams
from promptpotter.application.runner.entry import run_watched
from promptpotter.application.session import Session
from promptpotter.application.views.render.phase import acts_line, render_completion
from promptpotter.application.views.render.primitives import said_text
from promptpotter.config.logging import setup_logging
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.checkin_draft import OriginResolution
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    ArmRequest,
    CancelPayload,
    CommandPayload,
    CyclePayload,
    EditDraftCampaignPayload,
    ForkCyclePayload,
    ForkStart,
    HeadToHeadRequest,
    IngestUploadPayload,
    MintCampaignPayload,
    MintHeadToHeadPayload,
    PauseCyclePayload,
    ResolveOriginPayload,
    StartCheckinPayload,
    StartRunPayload,
)
from promptpotter.domain.connector import BACKEND_REACHABILITY_INFO
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.draft_edit import EditDraftPatch, OptimizationOverrides
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.phases import stop_reason_outcome
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.stop import CycleResult
from promptpotter.domain.strict_model import UPLOAD_READ_BYTES
from promptpotter.presentation.cli.first_run import ensure_api_key
from promptpotter.presentation.cli.main import (
    ARM_GRAMMAR,
    SET_GRAMMAR,
    VERBS,
    budget_from_args,
    build_parser,
    lookahead_from_args,
)
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import (
    ConflictError,
    DatasetAccessError,
    PayloadInvalidError,
    PotterError,
)

logger = logging.getLogger("promptpotter.presentation.cli")


def prepare_launch(args: argparse.Namespace) -> None:
    """Runs BEFORE the loop exists: a prompt or refusal here never meets a run's Ctrl+C handler.
    A `--json` caller is a program, asked nothing: a launch no key pays refuses at its admission."""
    if not args.json_output:
        ensure_api_key()


def pipeline_summary(session: Session, pipeline_params: PipelineParams) -> str:
    pipe = session.backend_client.connector.name
    active = list(pipeline_params.steps or [])
    nodes = f"{len(active)} node{'s' if len(active) != 1 else ''}"
    if active:
        nodes += f" ({', '.join(active)})"
    return f"{pipe} · {nodes}"


def log_startup_summary(
    session: Session,
    pipeline_params: PipelineParams,
    dataset_len: int,
    backend_url: str,
    dataset_name: str | None,
) -> None:
    ds = f"{dataset_name or '?'} ({dataset_len} queries)"
    logger.info(
        "%s · backend %s · dataset %s", pipeline_summary(session, pipeline_params), backend_url, ds
    )


def backend_reach_line(connector: Connector, backend_url: str) -> str:
    """Said of a held run, whose admission probed the backend live; an ``in_process`` connector was
    never contacted, so no URL is claimed for it."""
    reached = BACKEND_REACHABILITY_INFO["live"].label
    if connector.execution == "in_process":
        return f"{reached} in-process ({connector.name}) — no wire"
    return f"{reached} at {backend_url}"


def inline_launch(args: argparse.Namespace) -> Inline:
    return Inline(no_wait=args.no_wait)


async def held_run(launched: object, dispatcher: CommandDispatcher) -> HeldLaunch | CommandResult:
    """The run held here; a launch queued on a full machine says its place in line, as
    `machine-status` words it, and ends this process: its own starts it when a slot frees."""
    assert isinstance(launched, Launched), "a launching command answers its launch"
    if launched.held:
        (held,) = launched.held
        return held
    (launch,) = launched.launches
    job_id = launch.job_id
    status = await asyncio.to_thread(
        served_machine_status, dispatcher.stores, dispatcher.job_registry
    )
    lines = [] if status.notice is None else [said_text(status.notice)]
    lines.append(
        f"Queued as job {job_id}: it starts in its own process when a slot frees. "
        f"Withdraw it: python -m promptpotter cancel-queued {job_id}"
    )
    return CommandResult(data=launch.model_dump(mode="json"), human="\n".join(lines))


def ctrl_c_pauses(
    dispatcher: CommandDispatcher, pauses: Sequence[PauseCyclePayload]
) -> contextlib.AbstractContextManager[Callable[[CyclePayload], None]]:
    """The first Ctrl+C sends *pauses* as the browser's press does, and nothing more; the second force-quits."""
    return _ctrl_c(dispatcher, pauses)


def ctrl_c_stops_pass(
    dispatcher: CommandDispatcher, call: CommandCall[Any]
) -> contextlib.AbstractContextManager[Callable[[CyclePayload], None]]:
    """A paid pass's Ctrl+C: the `cancel` of *call*'s command, as every other door's; the second
    press force-quits."""
    return _ctrl_c(dispatcher, [CancelPayload(command_id=call.command_id)])


@contextlib.contextmanager
def _ctrl_c(
    dispatcher: CommandDispatcher, stops: Sequence[CommandPayload]
) -> Iterator[Callable[[CyclePayload], None]]:
    """Each payload the run is handed, and the first Ctrl+C's *stops* in order, are sent as any
    door's press; a refusal is said with its acts, and the run goes on."""
    loop = asyncio.get_running_loop()
    asked: set[asyncio.Task[None]] = set()

    async def send(payload: CommandPayload) -> None:
        try:
            await dispatcher.dispatch(CommandCall(payload, door=Door.TERMINAL))
        except PotterError as exc:
            refused = Refusal.of(exc)
            for line in (refused.message, *acts_line(refused.next_acts)):
                print(f"  {line}", flush=True)

    async def stop() -> None:
        for payload in stops:
            await send(payload)

    def _spawn(coro: Coroutine[Any, Any, None]) -> None:
        task = loop.create_task(coro)
        asked.add(task)
        task.add_done_callback(asked.discard)

    def dispatch(payload: CyclePayload) -> None:
        _spawn(send(payload))

    interrupted = False

    def on_sigint(_signum: int, _frame: object) -> None:
        nonlocal interrupted
        if interrupted:
            raise KeyboardInterrupt
        interrupted = True
        loop.call_soon_threadsafe(lambda: _spawn(stop()))

    previous = signal.signal(signal.SIGINT, on_sigint)
    try:
        yield dispatch
    finally:
        signal.signal(signal.SIGINT, previous)


async def run_inline(held: HeldLaunch) -> CycleResult:
    hop = held.hop
    pause = PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, reason="Ctrl+C")
    with ctrl_c_pauses(CommandDispatcher(held.opened().store), [pause]):
        _, result = await run_watched(held, readout_sink=functools.partial(print, flush=True))
    return result


def cycle_result_command(session: Session, cycle_result: CycleResult) -> CommandResult:
    return CommandResult(
        data={
            **cycle_result.final.model_dump(),
            "stop_reason": cycle_result.end.reason,
            "error": cycle_result.end.error and cycle_result.end.error.model_dump(),
            "bench": cycle_result.bench.model_dump(),
            "level_series": cycle_result.level_series and cycle_result.level_series.model_dump(),
            "spend": cycle_result.spend.model_dump(),
        },
        human=render_completion(
            cycle_result,
            pipeline_schema=session.bound_resolution.chain,
            dataset_name=session.dataset_name,
            campaign_dir=session.store.campaigns.campaign_root_dir(session.campaign_id),
        ),
        exit_code=stop_reason_outcome(cycle_result.end.reason).exit_code,
    )


def confirm_tty(prompt: str, *, default_no: bool = True, context: str = "") -> bool | None:
    """``None`` = stdin is no TTY: the caller picks its non-interactive default. *context* is
    said only to the person the prompt asks."""
    if not sys.stdin.isatty():
        return None
    if context:
        print(f"\n{context}\n")
    suffix = " [y/N]: " if default_no else " [Y/n]: "
    try:
        raw = input(prompt + suffix).strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return False
    if not raw:
        return not default_no
    return raw in {"y", "yes"}


_KNOB_COMMA = re.compile(r",(?=[\w.]+=)")
# A dataset name confirms no check-in field: its `--set` lays the campaign knobs alone.
_KNOBS = "config.optimization"


def _checkin_line(step: str, detail: str) -> None:
    logger.info("✓ %-13s — %s", step, detail)


def _pairs(sets: Sequence[str]) -> list[tuple[str, str]]:
    """Each ``PATH=VALUE`` as its pair; the path's grammar is `path_patch.py::path_patch`'s."""
    pairs = []
    for item in sets:
        path, sep, raw = item.partition("=")
        if not sep:
            raise PayloadInvalidError(f"expected {SET_GRAMMAR}, got {item!r}.")
        pairs.append((path.strip(), raw.strip()))
    return pairs


def _sets_to_patch(sets: list[str]) -> EditDraftPatch:
    """Shape only: every bound is the patch model's and ``plan_draft_patch``'s, as for the browser."""
    return PayloadInvalidError.validating(EditDraftPatch, path_patch(EditDraftPatch, _pairs(sets)))


def _set_knobs(sets: list[str]) -> dict[str, Any]:
    if stray := [s.partition("=")[0] for s in sets if not s.startswith(f"{_KNOBS}.")]:
        raise PayloadInvalidError(
            f"--set {', '.join(stray)} confirms a check-in field, which a dataset name "
            f"does not have. On a name: {_KNOBS}.<knob>."
        )
    dumped = _sets_to_patch(sets).model_dump(mode="json", exclude_unset=True)
    return dict(dumped.get("config", {}).get("optimization", {}))


def _gap_path(field: str) -> tuple[str, ...]:
    """The patch path `--set` confirms *field* by: a gap names a checklist row (`FieldGap.of`)."""
    row = checklist_field(field)
    assert row is not None, field
    return row.patch_path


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
        lines += ["", "The resolver asked:"]
        lines += [f"  - {q.prompt}".rstrip() for q in questions]
    lines += [
        "",
        "Confirm the open fields and re-run:",
        f"  promptpotter new --draft {draft_id} "
        + " ".join(f"--set {'.'.join(_gap_path(g.field))}=<value>" for g in gaps),
    ]
    refused.add_note("\n".join(lines))
    refused.add_note(_draft_kept(draft_id))
    return refused


async def _ingest_checkin(args: argparse.Namespace, dispatcher: CommandDispatcher) -> str:
    file_path = Path(args.dataset)

    def _bounded_read() -> bytes:
        with file_path.open("rb") as fh:
            return fh.read(UPLOAD_READ_BYTES)

    payload = PayloadInvalidError.validating(
        IngestUploadPayload,
        {
            "blob": await asyncio.to_thread(_bounded_read),
            "filename": file_path.name,
            "slug": args.slug,
        },
    )
    # A refusal is `cli/main.py::main`'s to say, in its own words, as every verb's.
    draft = (
        await dispatcher.answer(
            workspace_edits.ingest_upload, CommandCall(payload, door=Door.TERMINAL)
        )
    ).result
    _checkin_line("ingest", f"{draft.n_samples} rows → check-in '{draft.slug}' ({draft.draft_id})")
    return draft.draft_id


async def _hold_checkin(
    args: argparse.Namespace,
    dispatcher: CommandDispatcher,
    draft_id: str,
    patch: EditDraftPatch | None,
) -> HeldLaunch | CommandResult:
    # Dispatched, as the browser's: a direct draft write records nothing and re-bills every retry.
    if patch is not None:
        await dispatcher.answer(
            draft_editing.edit_draft_campaign,
            CommandCall(
                EditDraftCampaignPayload(draft_id=draft_id, patch=patch), door=Door.TERMINAL
            ),
        )
    last_turn: OriginResolution | None = None
    # A `new <file>` sends the one command an empty Send does: the server buys the turn only where
    # one is owed. One turn: a residual gap surfaces below with --set instructions.
    _checkin_line("origin resolver", "asking for the AI check-in")
    try:
        turn = await dispatcher.answer(
            origin_resolving.resolve_origin,
            CommandCall(ResolveOriginPayload(draft_id=draft_id), door=Door.TERMINAL),
        )
    except ConflictError as refused:
        if refused.code != origin_resolving.RESOLVER_NOT_OWED:
            raise
        _checkin_line(
            "origin resolver", "no turn owed: one already ran, or the prompts are authored"
        )
    else:
        last_turn = turn.result.resolution
    # The Start checks the origin's readiness, once, on its one backend read.
    try:
        launched = await dispatch_start_checkin(
            dispatcher.stores,
            CommandCall(
                StartCheckinPayload(
                    draft_id=draft_id,
                    budget=budget_from_args(args),
                    lookahead=lookahead_from_args(args),
                ),
                door=Door.TERMINAL,
            ),
            inline=inline_launch(args),
        )
    except OriginIncompleteError as refused:
        raise _said_incomplete(refused, last_turn, draft_id) from None
    _checkin_line("origin", f"complete — check-in {draft_id} started")
    held = await held_run(launched, dispatcher)
    if isinstance(held, HeldLaunch):
        _checkin_line("campaign", f"minted {held.hop.campaign_id} from check-in {draft_id}")
    return held


def _named_mint(args: argparse.Namespace, dispatcher: CommandDispatcher) -> MintCampaignPayload:
    declared = None
    budget = budget_from_args(args)
    if args.config:
        path = Path(args.config)
        declared = campaign_file_block(path)
    dataset_name = args.dataset
    if not dataset_name:
        refused = PayloadInvalidError("`new` requires a dataset name (`new justlogic/d234`).")
        refused.add_note(no_dataset_hint(dispatcher.stores))
        raise refused
    knobs = _set_knobs(args.sets)
    task_text = (
        Path(args.task_file).read_text(encoding="utf-8") if args.task_file else args.task_text
    )

    return PayloadInvalidError.validating(
        MintCampaignPayload,
        {
            "dataset_name": dataset_name,
            "optimization": knobs or None,
            "campaign_config": declared,
            "task_text": task_text,
            "budget": budget,
            "step_rounds": args.step_rounds,
            "lookahead": lookahead_from_args(args),
        },
    )


def cmd_new(args: argparse.Namespace) -> Coroutine[Any, Any, CommandResult]:
    prepare_launch(args)
    return _new(args)


async def _new(args: argparse.Namespace) -> CommandResult:
    setup_logging(style="full" if args.verbose else "cli")
    is_file = args.dataset and await asyncio.to_thread(Path(args.dataset).is_file)
    if args.draft is None and not is_file:
        dispatcher = CommandDispatcher(
            local_stores(args.root, tenant=args.tenant), inline=inline_launch(args)
        )
        return await mint_and_run(dispatcher, _named_mint(args, dispatcher))
    if args.step_rounds is not None or (args.draft and args.dataset):
        raise PayloadInvalidError(
            "a check-in starts from a FILE or a kept --draft, one of them, and takes no "
            "--step-rounds."
        )
    sets = args.sets
    patch = _sets_to_patch(sets) if sets else None
    dispatcher = CommandDispatcher(local_stores(args.root, tenant=args.tenant))
    draft_id = args.draft or await _ingest_checkin(args, dispatcher)
    try:
        held = await _hold_checkin(args, dispatcher, draft_id, patch)
    except PotterError as exc:
        exc.add_note(_draft_kept(draft_id))
        raise
    return held if isinstance(held, CommandResult) else await _run_origin(held)


@contextlib.contextmanager
def _named_dataset(dispatcher: CommandDispatcher) -> Iterator[None]:
    """The refusal's own words, then what this account can start: a rewrite would drop its reason."""
    try:
        yield
    except DatasetAccessError as refused:
        refused.add_note(no_dataset_hint(dispatcher.stores))
        raise


async def mint_and_run(dispatcher: CommandDispatcher, mint: MintCampaignPayload) -> CommandResult:
    with _named_dataset(dispatcher):
        launched = (await dispatcher.dispatch(CommandCall(mint, door=Door.TERMINAL))).result
    held = await held_run(launched, dispatcher)
    if isinstance(held, CommandResult):
        return held
    _checkin_line("campaign", f"minted {held.hop.campaign_id}")
    return await _run_origin(held)


def _arm_request(raw: str) -> dict[str, Any]:
    arm_key, sep, spec = raw.partition("=")
    if not sep or not spec:
        raise PayloadInvalidError(f"--arm takes {ARM_GRAMMAR}, got {raw!r}")
    # A comma opens a knob only where `name=` follows it: a value may hold one.
    optimizer, *knobs = _KNOB_COMMA.split(spec)
    return {
        "arm_key": arm_key,
        "optimization": path_patch(
            OptimizationOverrides, _pairs([f"optimizer={optimizer}", *knobs])
        ),
    }


def _head_to_head_payload(args: argparse.Namespace) -> MintHeadToHeadPayload:
    return PayloadInvalidError.validating(
        MintHeadToHeadPayload,
        {
            "dataset_name": args.dataset,
            "head_to_head": {
                "head_to_head_id": args.head_to_head,
                "arms": [_arm_request(raw) for raw in args.arms],
                "budget": budget_from_args(args),
            },
        },
    )


def _spelled(value: object) -> str:
    return value if isinstance(value, str) else json.dumps(value)


def _arm_spec(arm: ArmRequest) -> str:
    knobs = arm.optimization.model_dump(mode="json", exclude_unset=True)
    head = f"{arm.arm_key}={knobs.pop('optimizer')}"
    nodes = (knobs.pop("nodes", None) or {}).items()
    sets = [f"{field}={_spelled(value)}" for field, value in sorted(knobs.items())]
    sets += [
        f"nodes.{n}.config.{k}={_spelled(v)}" for n, o in nodes for k, v in o["config"].items()
    ]
    return ",".join([head, *sets])


def head_to_head_command(mint: MintHeadToHeadPayload) -> str:
    """The `head-to-head` that dispatches *mint*, read back through the verb's own parser first."""
    request = mint.head_to_head
    words = ["head-to-head", mint.dataset_name, "--head-to-head", request.head_to_head_id]
    for arm in request.arms:
        words += ["--arm", _arm_spec(arm)]
    for axis in sorted(request.budget.named):
        bound = getattr(request.budget, axis)
        flag = CommandPayload.cli_spelling(f"budget.{axis}")
        words += [flag, "none" if bound is None else _spelled(bound)]
    back = _head_to_head_payload(build_parser(VERBS).parse_args(words)).head_to_head

    def declared(r: HeadToHeadRequest) -> list[tuple[str, dict[str, Any]]]:
        return [(a.arm_key, r.declared_optimization(a)) for a in r.arms]

    if mint.campaign_config is not None or declared(back) != declared(request):
        raise PotterError(f"no `head-to-head` command line spells {mint.model_dump()}")
    return shlex.join(["python", "-m", "promptpotter", *words])


def _clock(seconds: float | None) -> str:
    if seconds is None:
        return "--"
    return f"{seconds / 3600:.1f} h" if seconds >= 3600 else f"{seconds / 60:.0f} min"


def _arm_line(arm: ArmPrice) -> str:
    address = f"{arm.head_to_head_id}:{arm.arm_key}"
    refused = "" if arm.refused is None else f"  REFUSED: {arm.refused}"
    return (
        f"  {address:<34} {arm.optimizer:<8} {arm.rounds:>3} rounds"
        f"  {arm.search_cells:>5} + {arm.bench_cells:<4} calls  {usd_text(arm.usd):>8}"
        f"  {_clock(arm.wall_clock_s):>7} ({_clock(arm.serial_s)} serial){refused}"
    )


def _human(price: HeadToHeadPrice) -> str:
    cell = price.cell
    timed = "untimed" if cell.seconds is None else f"{cell.seconds:.1f}s"
    head = (
        f"bank {price.dataset_hash[:12]} · {price.search_rows} search rows, {price.bench_rows} "
        f"held out · a cell {usd_text(cell.usd)} and {timed}, over the archive's {cell.cells} newest "
        f"rows · {price.cells_in_flight} cells in flight"
    )
    optimizers = [
        f"  {name:<8} unpriced: no campaign here called it in a round, so its arms leave its "
        "own calls out"
        if held is None
        else f"  {name:<8} {usd_text(held.usd)} and {held.seconds:.0f}s a round, over {held.rounds} "
        f"rounds of {held.campaigns} campaign(s)"
        for name, held in price.optimizers.items()
    ]
    mints = " && \\\n  ".join(head_to_head_command(head) for head in price.heads)
    return "\n".join(
        [
            head,
            "Optimizer calls, as measured here:",
            *optimizers,
            "Arms (calls = search + held-out cells; a point's arms are held equal on search):",
            *map(_arm_line, price.arms),
            f"Total {usd_text(price.usd)} · {_clock(price.wall_clock_s)} "
            f"({_clock(price.serial_s)} serial), every arm minted after the last.",
            "Mint them, one head-to-head per budget point:",
            f"  {mints}",
        ]
    )


def price_said(_params: ReadParams, price: HeadToHeadPrice, _caller: Caller) -> CommandResult:
    """The price read's text: its mint lines are this verb's own grammar."""
    return CommandResult(data=price.model_dump(mode="json"), human=_human(price))


def cmd_head_to_head(args: argparse.Namespace) -> Coroutine[Any, Any, CommandResult]:
    prepare_launch(args)
    return _head_to_head(args)


async def _head_to_head(args: argparse.Namespace) -> CommandResult:
    """Each arm runs in its own process, as a server launch does; this waits on them all."""
    setup_logging(style="full" if args.verbose else "cli")
    stores = local_stores(args.root, tenant=args.tenant)
    payload = _head_to_head_payload(args)
    dispatcher = CommandDispatcher(stores)
    with _named_dataset(dispatcher):
        outcome = await dispatcher.answer(
            launching.mint_head_to_head, CommandCall(payload, door=Door.TERMINAL)
        )
    answer = outcome.answer
    assert isinstance(answer, LaunchAnswer), "a launch kind answers its LaunchAnswer"
    arms = [
        (arm.arm_key, launch.hop)
        for arm, launch in zip(payload.head_to_head.arms, answer.launches, strict=True)
        if launch.hop is not None
    ]
    for arm_key, hop in arms:
        cycle_dir = stores.campaigns.cycle_dir(hop).absolute()
        _checkin_line(f"arm {arm_key}", f"{hop.campaign_id} → {cycle_dir}")
    logger.info("Each arm writes readout.log in its cycle; Ctrl+C pauses every arm.")
    pauses = [
        PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, reason="Ctrl+C")
        for _, hop in arms
    ]
    launched = outcome.result
    assert isinstance(launched, Launched), "a terminal head-to-head is detached"
    with ctrl_c_pauses(dispatcher, pauses):
        await asyncio.gather(*launched.exits)
    ended = [
        f"  {arm_key}: {hop.campaign_id} — {dispatcher.stores.campaigns.run_state(hop).run_phase.value}"
        for arm_key, hop in arms
    ]
    subjects = " ".join(f"--subject campaign:{hop.campaign_id}" for _, hop in arms)
    return CommandResult(
        data=answer.model_dump(mode="json"),
        human="\n".join(
            [
                f"Head-to-head {payload.head_to_head.head_to_head_id}:",
                *ended,
                "",
                f"Read it: python -m promptpotter evidence {subjects}",
            ]
        ),
    )


async def _run_origin(held: HeldLaunch) -> CommandResult:
    session = held.opened()
    dataset_name = session.dataset_name or "?"
    _checkin_line(
        "backend",
        backend_reach_line(session.backend_client.connector, session.backend_client.base_url),
    )
    _checkin_line("dataset", f"{dataset_name} ({len(session.bank.samples)} queries)")
    _checkin_line("pipeline", pipeline_summary(session, session.pipeline_params))

    logger.info("Campaign: %s", session.store.campaigns.campaign_root_dir(session.campaign_id))

    _checkin_line("origin", "launching origin scoring")
    result = await run_inline(held)
    return cycle_result_command(session, result)


def _run_mode(args: argparse.Namespace) -> RunMode:
    """`--from`'s bound is `RunMode.from_round`'s, refused as every door refuses a payload."""
    return PayloadInvalidError.validating(
        RunMode, {"from_round": args.resume_from_round, "on_divergence": args.on_divergence}
    )


def _payload(args: argparse.Namespace, hop: CycleHop) -> StartRunPayload | ForkCyclePayload:
    """The whole payload the flags spell: a `--rewind` or a `--steer` cuts a fork, refused as
    every door refuses one."""
    budget, mode, lookahead = budget_from_args(args), _run_mode(args), lookahead_from_args(args)
    if args.rewind_to_round is None and not args.steer:
        return StartRunPayload(
            campaign_id=hop.campaign_id,
            cycle_id=hop.cycle_id,
            budget=budget,
            step_rounds=args.step_rounds,
            mode=mode,
            lookahead=lookahead,
        )
    if args.step_rounds is not None:
        raise PayloadInvalidError("--step-rounds steps a cycle's own run; a fork's run takes none.")
    return PayloadInvalidError.validating(
        ForkCyclePayload,
        {
            "campaign_id": hop.campaign_id,
            "cycle_id": hop.cycle_id,
            "round": args.rewind_to_round or 0,
            "keep_rounds": args.rewind_to_round is not None,
            "reason": args.rewind_reason.strip(),
            "start": ForkStart(pipeline_overlay=_steer_overlay(args.steer or [])),
            "budget": budget,
            "mode": mode,
            "lookahead": lookahead,
        },
    )


async def _dispatch_held(
    args: argparse.Namespace, ctx: SessionCtx, payload: StartRunPayload | ForkCyclePayload
) -> HeldLaunch | CommandResult:
    """*ctx* follows the cycle the command answers (a fork) and stays put when the hold is refused."""
    dispatcher = CommandDispatcher(ctx.store, inline=inline_launch(args))
    outcome = await dispatcher.dispatch(CommandCall(payload, door=Door.TERMINAL))
    held = await held_run(outcome.result, dispatcher)
    if isinstance(held, HeldLaunch):
        ctx.cycle_id = held.hop.cycle_id
    return held


def _steer_overlay(specs: list[str]) -> dict[str, dict[str, str]]:
    """Split only: the server reads each value in its param's declared type (`launching.py::_typed_steer`)."""
    overlay: dict[str, dict[str, str]] = {}
    for spec in specs:
        key, sep, raw = spec.partition("=")
        node, dot, param = key.strip().partition(".")
        if not sep or not dot or not node or not param:
            raise PayloadInvalidError(f"--steer expects NODE.PARAM=VALUE, got {spec!r}")
        overlay.setdefault(node, {})[param] = raw.strip()
    return overlay


def _confirm_steer(ctx: SessionCtx, overlay: dict[str, dict[str, object]]) -> None:
    """C0 is INHERITED; a steer to a non-PERMITTED model needs ``campaign.babysit``, the dispatcher's gate: this only warns."""
    preview = fork_preview(ctx.store, ctx.hop, overlay)
    if preview.steer == "clean":
        return
    steered = ", ".join(
        f"{node}.{param}={value!r}"
        for node, cfg in sorted(overlay.items())
        for param, value in sorted(cfg.items())
    )
    print()
    print(f"⚠  Steering {steered} — NOT permitted by")
    print(f"   the origin: {preview.permitted or '{} (nothing sanctioned)'}.")
    print("   This branch will be marked babysat (grade C); the origin's C0 is inherited.")
    print()
    # The cap is the authorization; the prompt is a courtesy, and a non-TTY run (None) proceeds on the cap.
    if confirm_tty("Proceed with the babysit steer?", default_no=True) is False:
        raise SystemExit("Cancelled. The active campaign is unchanged.")


async def _pivot_to_fresh(
    args: argparse.Namespace, ctx: SessionCtx, drift: ConfigDriftError
) -> CommandResult:
    (act,) = drift.next_acts
    answer = confirm_tty(
        f"Start a fresh campaign on `{act.value}` instead?", default_no=True, context=str(drift)
    )
    if answer is None:
        raise drift
    if not answer:
        raise SystemExit("Cancelled. Revert the config edits and retry `resume`.")
    fresh = {
        act.field: act.value,
        "budget": budget_from_args(args),
        "lookahead": lookahead_from_args(args),
    }
    return await mint_and_run(
        CommandDispatcher(ctx.store, inline=inline_launch(args)),
        MintCampaignPayload.model_validate(fresh),
    )


def cmd_resume(args: argparse.Namespace) -> Coroutine[Any, Any, CommandResult]:
    prepare_launch(args)
    return _resume(args)


async def _resume(args: argparse.Namespace) -> CommandResult:
    setup_logging(style="full" if args.verbose else "cli")
    stores = local_stores(args.root, tenant=args.tenant)
    target = cycle_target(stores, args.campaign, args.cycle)
    ctx = SessionCtx(stores, target.campaign_id, target.cycle_id)

    payload = _payload(args, ctx.hop)
    if isinstance(payload, ForkCyclePayload) and payload.start.pipeline_overlay:
        _confirm_steer(ctx, payload.start.pipeline_overlay)
    try:
        held = await _dispatch_held(args, ctx, payload)
    except ConfigDriftError as drift:
        return await _pivot_to_fresh(args, ctx, drift)
    if isinstance(held, CommandResult):
        return held

    session = held.opened()
    logger.info(
        "Resuming cycle %s%s",
        ctx.cycle_id,
        "" if args.resume_from_round is None else f" from after round {args.resume_from_round}",
    )
    log_startup_summary(
        session,
        session.pipeline_params,
        len(session.bank.samples),
        session.backend_client.base_url,
        session.dataset_name,
    )
    logger.info("Campaign: %s", session.store.campaigns.campaign_root_dir(ctx.campaign_id))

    # A halt on divergence is the run's DIVERGED stop: its `next_acts` name the fork.
    cycle_result = await run_inline(held)
    return cycle_result_command(session, cycle_result)
