"""Every read verb: its ``ReadKind`` row's params off argv, answered as every door answers it, then said by its row's
renderer (`read_params.py::ReadParams.render`); and the small verbs that read the machine."""

import argparse
import asyncio
import inspect
import sys
from collections.abc import Awaitable, Callable
from typing import cast

from pydantic import ConfigDict
from pydantic_core import to_jsonable_python

from promptpotter.application import health, notices
from promptpotter.application.account_holdings import trail_by_email
from promptpotter.application.caller import Caller
from promptpotter.application.cycle_addressing import cycle_target
from promptpotter.application.jobs.interlock import deploy_lock, stamp_deploy_hold
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.landing import Landing, entry_landing, holding_landing
from promptpotter.application.read_params import PARAMS_FOR_READ, ReadParams, TrailParams, read_at
from promptpotter.application.views.render import answers
from promptpotter.config.logging import setup_logging
from promptpotter.domain.command_payloads import CycleAddressed
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.presentation.cli.commands.writes import given_fields
from promptpotter.presentation.cli.main import READ_VERBS, VERBS
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.named_rows import imported

type Render = Callable[..., CommandResult | Awaitable[CommandResult]]


def rendered(params: type[ReadParams]) -> Render | None:
    """The row's renderer, imported; ``None`` where the row names none and answers its JSON."""
    return None if params.render is None else cast("Render", imported("promptpotter", params.render))


def render_flags(params: type[ReadParams]) -> tuple[str, ...]:
    """The flags the row's renderer reads: its keyword-only parameters."""
    render = rendered(params)
    if render is None:
        return ()
    taken = inspect.signature(render).parameters.values()
    return tuple(p.name for p in taken if p.kind is inspect.Parameter.KEYWORD_ONLY)


def _unread_flags() -> list[str]:
    """Every read verb whose fields its row's model does not extend, or whose own flag its
    renderer does not read: a value `cmd_read` would drop unsaid."""
    unread: list[str] = []
    for read, said in READ_VERBS.items():
        params = PARAMS_FOR_READ[read]
        if said.fields not in params.__mro__:
            unread.append(f"{said.name} {said.fields}")
        unread += [f"{said.name} {a.dest}" for a in said.args if a.dest not in render_flags(params)]
    return unread


if unread := _unread_flags():
    raise TypeError(f"read verb flags no row field or renderer takes: {', '.join(unread)}")


async def cmd_read(args: argparse.Namespace) -> CommandResult:
    setup_logging(style="full" if args.verbose else "cli")
    verb = next(verb for verb in VERBS if verb.name == args.command)
    assert verb.read is not None
    model = PARAMS_FOR_READ[verb.read]
    stores = args.stores
    fields = given_fields(args, model)
    if CycleAddressed in model.__mro__:
        fields["address"] = cycle_target(stores, args.campaign, args.cycle).address
    return await _said(OperatorInputError.validating(model, fields), args)


async def cmd_trail(args: argparse.Namespace) -> CommandResult:
    """The `trail` read, or with an email what it did across the box: the terminal's and its bot's own ask, on no wire."""
    if not (email := args.email.strip()):
        return await cmd_read(args)
    read = await asyncio.to_thread(trail_by_email, args.stores.root, email)
    return answers.trail(TrailParams(), read, Caller(args.stores), email=email)


async def cmd_read_at(args: argparse.Namespace) -> CommandResult:
    setup_logging(style="full" if args.verbose else "cli")
    params = read_at(args.address)
    if params.frame is not None:
        raise OperatorInputError(f"`{params.read}` is a stream, which a terminal does not follow")
    return await _said(params, args)


async def _said(params: ReadParams, args: argparse.Namespace) -> CommandResult:
    """The read's answer, said by its row's renderer, else its JSON as the route frames it."""
    caller = Caller(args.stores)
    answer = await params.answered(caller)
    if (render := rendered(type(params))) is None:
        return CommandResult(data=to_jsonable_python(answer, inf_nan_mode="null"))
    # `cmd_read_at` takes no renderer's flag: each reads as unsaid.
    flags = {name: getattr(args, name, None) for name in render_flags(type(params))}
    said = render(params, answer, caller, **flags)
    return await said if isinstance(said, Awaitable) else said


class _TargetKey(FrozenModel):
    """Lax on purpose (``extra="ignore"``): the running code reads a key file a later release may have reshaped."""

    model_config = ConfigDict(frozen=True, extra="ignore")
    key: str


async def cmd_deploy_wait(args: argparse.Namespace) -> CommandResult:
    target = _TargetKey.model_validate_json(sys.stdin.buffer.read()).key
    jobs = args.stores.jobs_dir
    # The lock's parent stands before the deploy opens it.
    jobs.mkdir(parents=True, exist_ok=True)
    held = await asyncio.to_thread(JobRegistry.attach(jobs).holding_a_landing_to, target)
    await asyncio.to_thread(stamp_deploy_hold, jobs)
    lock = deploy_lock(jobs)
    return CommandResult(
        data={"target": target, "lock": str(lock), "held": [job.job_id for job in held]},
        # The first word is the verdict `deploy-linux/update.sh` reads.
        human="\n".join([f"held {job.what} ({job.user_id})" for job in held] or [f"clear {lock}"]),
    )


async def cmd_deploy_starts(args: argparse.Namespace) -> CommandResult:
    root = args.stores.root

    def asked() -> Landing | None:
        with holding_landing(root.projects_root):
            # The server's own entry (`main.py`), which serves any campaign.
            return entry_landing(root, every_treatment=True)

    # Off the loop: the hold waits on a landing another entry has in flight.
    landing = await asyncio.to_thread(asked)
    said = "as it stands" if landing is None else f"landing it first: proven {landing.proven:,} file(s)"
    return CommandResult(data={"landed": landing is None}, human=f"this code starts on {root.home}, {said}")


async def cmd_health(args: argparse.Namespace) -> CommandResult:
    checked = await asyncio.to_thread(notices.check_and_tell, args.stores.root)
    return CommandResult(
        data={one.probe.name: one.reading._asdict() for one in checked},
        # The state leads each line: `deploy-linux/update.sh` reads it.
        human="\n".join(f"{one.reading.state} {health.row(one)}" for one in checked),
        exit_code=int(any(one.reading.state == "broken" for one in checked)),
    )
