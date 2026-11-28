"""Every read verb: its ``ReadKind`` row's params off argv, answered as every door answers it, then
said by its row's renderer (`read_params.py::ReadParams.render`); and the small verbs that read the
machine and the trail."""

from __future__ import annotations

import argparse
import asyncio
import inspect
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

from pydantic_core import to_jsonable_python

from promptpotter.application import health, notices
from promptpotter.application.account import local_stores, tenant_trail, trail_by_email
from promptpotter.application.caller import Caller
from promptpotter.application.commands.loop_commands import read_payload_file
from promptpotter.application.cycle_addressing import cycle_target
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import PARAMS_FOR_READ, ReadParams
from promptpotter.application.views.trail import trail_notes, trail_rows
from promptpotter.config.logging import setup_logging
from promptpotter.config.paths import default_projects_root
from promptpotter.presentation.cli.main import VERBS
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.named_rows import imported

type Render = Callable[..., CommandResult]

_CYCLE = frozenset({"campaign_id", "cycle_id"})
# The flags a per-cycle row's verb addresses its cycle by (`cycle_target`).
_ADDRESSING = frozenset({"campaign", "cycle"})


def rendered(params: type[ReadParams]) -> Render | None:
    """The row's renderer, imported; ``None`` where the row names none and answers its JSON."""
    return (
        None if params.render is None else cast("Render", imported("promptpotter", params.render))
    )


def render_flags(params: type[ReadParams]) -> tuple[str, ...]:
    """The flags the row's renderer reads: its keyword-only parameters."""
    render = rendered(params)
    if render is None:
        return ()
    taken = inspect.signature(render).parameters.values()
    return tuple(p.name for p in taken if p.kind is inspect.Parameter.KEYWORD_ONLY)


def _unread_flags() -> list[str]:
    """Every read verb's flag that lands on no field of its row's model, no flag its renderer
    reads and no cycle address: a value `cmd_read` would drop unsaid."""
    unread: list[str] = []
    for verb in VERBS:
        if verb.read is None:
            continue
        params = PARAMS_FOR_READ[verb.read]
        fields = params.model_fields.keys()
        taken = {*fields, *render_flags(params), *(_ADDRESSING if fields >= _CYCLE else ())}
        unread += [f"{verb.name} {a.dest}" for a in verb.args if a.dest not in taken]
    return unread


if unread := _unread_flags():
    raise TypeError(f"read verb flags no row field or renderer takes: {', '.join(unread)}")


async def cmd_read(args: argparse.Namespace) -> CommandResult:
    setup_logging(style="full" if args.verbose else "cli")
    verb = next(verb for verb in VERBS if verb.name == args.command)
    assert verb.read is not None
    model = PARAMS_FOR_READ[verb.read]
    stores = local_stores(tenant=args.tenant)
    # A flag left unset leaves the row's own default; a structured field is named by a YAML file.
    fields: dict[str, Any] = {
        name: read_payload_file(value) if isinstance(value, Path) else value
        for name, value in vars(args).items()
        if name in model.model_fields and value is not None
    }
    if model.model_fields.keys() >= _CYCLE:
        hop = cycle_target(stores, args.campaign, args.cycle)
        fields |= {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id}
    params = PayloadInvalidError.validating(model, fields)
    caller = Caller(stores)
    answer = await params.answered(caller)
    if (render := rendered(model)) is None:
        return CommandResult(data=to_jsonable_python(answer))
    flags = {name: getattr(args, name) for name in render_flags(model)}
    return render(params, answer, caller, **flags)


async def cmd_close_admission(args: argparse.Namespace) -> CommandResult:
    registry = JobRegistry.attach(local_stores(tenant=args.tenant).jobs_dir)
    held = await asyncio.to_thread(registry.close_for_landing, args.target)
    return CommandResult(
        data={"target": args.target, "held": [job.job_id for job in held]},
        # The first word is the verdict `deploy-linux/update.sh` reads.
        human="\n".join(
            [f"held {job.what} ({job.user_id}) on {job.code_revision[:12]}" for job in held]
            or [f"closed to all but {args.target}"]
        ),
    )


async def cmd_health(_args: argparse.Namespace) -> CommandResult:
    checked = await asyncio.to_thread(notices.check_and_tell)
    return CommandResult(
        data={one.probe.name: one.reading._asdict() for one in checked},
        # The state leads each line: `deploy-linux/update.sh` reads it.
        human="\n".join(f"{one.reading.state} {health.row(one)}" for one in checked),
        exit_code=int(any(one.reading.state == "broken" for one in checked)),
    )


async def cmd_trail(args: argparse.Namespace) -> CommandResult:
    email = args.email.strip()
    trail = (
        trail_by_email(default_projects_root(), email)
        if email
        else tenant_trail(local_stores(tenant=args.tenant))
    )
    nothing = "Nothing recorded yet." if trail.own else f"No account with email {email}."
    return CommandResult(
        data={
            "accounts": sorted(trail.own),
            "lines": [line._asdict() for line in trail.lines],
            "unreadable": trail.unreadable,
        },
        human="\n".join([*(trail_rows(trail) or [nothing]), *trail_notes(trail)]),
    )
