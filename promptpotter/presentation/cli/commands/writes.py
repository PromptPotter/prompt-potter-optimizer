import argparse
import asyncio
import sys
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from promptpotter.application.commands import campaign_acts
from promptpotter.application.commands.cycle_acts import read_payload_file
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_addressing import cycle_target
from promptpotter.application.datasets.startability import offer_extras
from promptpotter.application.maintenance.archive_maintenance import (
    inventory_measurement_archive,
    reindex_measurement_archive,
)
from promptpotter.application.maintenance.landing import Landing, holding_landing, land, landed_elsewhere, last_landing
from promptpotter.application.maintenance.reset import apply_reset, plan_reset
from promptpotter.application.views.render.maintenance import (
    render_compaction,
    render_inventory,
    render_landing,
    render_reset,
)
from promptpotter.application.views.traces import send_finished
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import PAYLOAD_MODELS, CompactArchivePayload, CyclePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.presentation.cli.main import budget_from_args
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.extras import require_extra

_ADDRESS = ("campaign_id", "address")


def given_fields(args: argparse.Namespace, model: type[BaseModel]) -> dict[str, Any]:
    """The fields of *model* its verb's arguments gave, a structured one named by a YAML file; a
    flag left unsaid leaves the model's own default."""
    return {
        name: read_payload_file(value) if isinstance(value, Path) else value
        for name, value in vars(args).items()
        if name in model.model_fields
    }


async def cmd_command(args: argparse.Namespace) -> CommandResult:
    """Every verb `cli/main.py::command_verb` derives from a payload model runs here."""
    kind = next(kind for kind in CommandKind if kind.cli_verb == args.command)
    model = PAYLOAD_MODELS[kind]
    stores = args.stores
    fields = given_fields(args, model)
    if "budget" in model.model_fields:
        fields["budget"] = budget_from_args(args)
    if issubclass(model, CyclePayload):
        # Named prefixes are the dispatcher's to resolve; the latest launch and a sole cycle are not.
        hop = (
            CycleHop(campaign_id=args.campaign, cycle_id=args.cycle)
            if args.campaign and args.cycle
            else cycle_target(stores, args.campaign, args.cycle)
        )
        fields["address"] = hop.address
    payload = OperatorInputError.validating(model, fields)
    sent = await CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.TERMINAL))
    # The address acted on, else the one field a workspace command names its subject by.
    acted = sent.payload.model_dump(mode="json")
    named = [name for name in _ADDRESS if name in model.model_fields] or [next(iter(fields))]
    ids = {name: str(acted[name]) for name in named}
    # A `{field}` in the follow-up names a field of what the kind answers, as the route serves it.
    answered = sent.result.model_dump(mode="json") if isinstance(sent.result, BaseModel) else {}
    follow_up = kind.follow_up.format_map(answered)
    return CommandResult(
        data={
            **acted,
            "command_id": sent.accepted.command_id,
            "ack": sent.ack,
            **({"answer": answered} if answered else {}),
        },
        human=" ".join(filter(None, (f"{'/'.join(ids.values())} -> {kind} {sent.ack}.", follow_up))),
    )


# A plan that ran and refused, having written nothing; a crash exits 1, an argument error 2.
REFUSED = 3


async def cmd_reset(args: argparse.Namespace) -> CommandResult:
    # It plans by today's rows and drops every file none names, a survivor under another release's name among them.
    if (unlanded := landed_elsewhere(args.stores.root.projects_root, reset=False)) is not None:
        said = unlanded.said
        return CommandResult(data={"refusal": said}, human=f"reset refused: {said}", exit_code=REFUSED)
    plan = plan_reset(args.stores.root.projects_root, tenant_id=None if args.all_tenants else args.stores.tenant_id)
    roots = [str(root) for root in plan.roots]
    drops = [str(drop.path) for drop in plan.drops]
    summary = render_reset(plan)

    if plan.refusal is not None:
        return CommandResult(
            data={"roots": roots, "would_drop": drops, "refusal": plan.refusal}, human=summary, exit_code=REFUSED
        )
    if args.dry_run:
        return CommandResult(
            data={"roots": roots, "would_drop": drops, "kept": plan.kept, "dry_run": True},
            human="reset --dry-run:\n" + summary,
        )
    if not drops:
        return CommandResult(
            data={"roots": roots, "dropped": [], "kept": plan.kept}, human=summary + "\n\nnothing to drop."
        )
    if not args.yes:
        sys.stdout.write(summary + "\n\nproceed? [y/N]: ")
        sys.stdout.flush()
        reply = sys.stdin.readline().strip().lower()
        if reply not in ("y", "yes"):
            return CommandResult(data={"roots": roots, "dropped": [], "aborted": True}, human="aborted.")

    # Off the loop: its act waits on the admission gate.
    await asyncio.to_thread(apply_reset, plan)
    return CommandResult(
        data={"roots": roots, "dropped": drops, "kept": plan.kept},
        human=(
            f"{summary}\n\nreset: dropped {len(drops):,} file(s).\n"
            "next: `python -m promptpotter new <name>` (from datasets/<name>/)."
        ),
    )


async def cmd_land_data(args: argparse.Namespace) -> CommandResult:
    root = args.stores.root
    last = last_landing(root.projects_root)

    def landing_once() -> Landing:
        with holding_landing(root.projects_root):
            return land(root, reset=args.reset, writes=not args.dry_run)

    # Off the loop: the hold waits on a landing another entry has in flight.
    landing = await asyncio.to_thread(landing_once)
    written = not (landing.refused or args.dry_run)
    return CommandResult(
        data={
            "written": written,
            "refusal": landing.refusal,
            "proven": landing.proven,
            "last_landing": None if last is None else last.model_dump(mode="json"),
            "said": list(landing.said),
            "unknown": [str(path) for path in landing.unknown],
            "unloadable": [one.said for one in landing.unloadable],
            "unproven": [one.said for one in landing.unproven],
        },
        human=render_landing(landing, written=written, last=last),
        exit_code=0 if landing.refused is None else REFUSED,
    )


async def cmd_compact_archive(args: argparse.Namespace) -> CommandResult:
    stores = args.stores
    mode = str(args.mode)
    dataset: str | None = getattr(args, "dataset", None)
    # A read, so off the command highway: a census filed as a `CommandRecord` bills a no-op.
    if mode == "inventory":
        inventory = inventory_measurement_archive(stores, dataset=dataset)
        return CommandResult(data=inventory.model_dump(mode="json"), human=render_inventory(inventory, dataset=dataset))
    payload = OperatorInputError.validating(CompactArchivePayload, given_fields(args, CompactArchivePayload))
    sent = await CommandDispatcher(stores).answer(
        campaign_acts.compact_archive, CommandCall(payload, door=Door.TERMINAL)
    )
    report = sent.result
    return CommandResult(
        data=report.model_dump(mode="json"), human=render_compaction(payload.mode, report, dataset=dataset)
    )


async def cmd_reindex(args: argparse.Namespace) -> CommandResult:
    stores = args.stores
    apply = bool(args.apply)
    counts = reindex_measurement_archive(stores, apply=apply)
    human = (
        f"reindex: {'indexed' if apply else 'would index'} {counts['indexed']} run(s), "
        f"{counts['undescribed']} undescribed left out."
    )
    if not apply:
        human += "\nDry run. Re-run with --apply to write."
    return CommandResult(data={**counts, "applied": apply}, human=human)


async def cmd_send_traces(args: argparse.Namespace) -> CommandResult:
    sent = await asyncio.to_thread(send_finished, args.stores, args.campaign)
    if sent.refusal is not None:
        return CommandResult(
            data={"refusal": sent.refusal}, human=f"send-traces refused: {sent.refusal}", exit_code=REFUSED
        )
    human = [f"{name}: {said}" for name, said in sent.by_viewer.items()]
    return CommandResult(data={"viewers": sent.by_viewer}, human="\n".join(human), exit_code=1 if sent.failed else 0)


async def cmd_offer_extras(args: argparse.Namespace) -> CommandResult:
    extras = sorted(offer_extras(args.stores.root))
    return CommandResult(data={"extras": extras}, human="\n".join(extras))


async def cmd_pin_roster(args: argparse.Namespace) -> CommandResult:
    (connector,) = (c for c in CONNECTORS.table.values() if c.pin_roster is not None)
    assert connector.pin_roster is not None and connector.extra is not None
    require_extra(connector.extra)
    path = connector.pin_roster(args.dataset, args.version)
    return CommandResult(data={"path": str(path)}, human=f"pin-roster: {path.name} written.")
