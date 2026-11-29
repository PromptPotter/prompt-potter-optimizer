"""A read's terminal text, named by its row (`read_params.py::ReadParams.render`): each takes the
row's params, its answer and its caller, and each keyword-only parameter is a flag of its verb.
The host's install spend is said here too, the admin bot's own read."""

from __future__ import annotations

from pathlib import Path

from promptpotter.application.bulletins import AccountBulletins
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import CommandReading
from promptpotter.application.cycle_addressing import latest_launch
from promptpotter.application.cycle_reads import write_export
from promptpotter.application.evidence.read import Evidence
from promptpotter.application.jobs.capacity import SLOT_BOUND_WORDS
from promptpotter.application.jobs.install_spend import InstallSpend
from promptpotter.application.jobs.machine_status import MachineStatusResponse
from promptpotter.application.read_params import (
    CycleDashboardParams,
    CycleExportParams,
    HierarchyParams,
    ReadParams,
)
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard
from promptpotter.application.views.render.evidence import evidence_lines
from promptpotter.application.views.render.export import ExportFiles
from promptpotter.application.views.render.phase import acts_line
from promptpotter.application.views.render.primitives import said_text
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.hierarchy import HierarchyCampaign, HierarchyCycle, HierarchyResponse
from promptpotter.domain.money_text import RATE_PRICED_LABEL, usd_text
from promptpotter.domain.phases import RUN_PHASE_INFO
from promptpotter.shared.command_result import CommandResult


def bulletins(_params: ReadParams, read: AccountBulletins, _caller: Caller) -> CommandResult:
    lines = [
        f"{b.posted_at} {b.id}{' (pops up)' if b.pops_up and not b.dismissed else ''}"
        f"{' (dismissed)' if b.dismissed else ''}: {b.text}"
        for b in read.bulletins
    ]
    return CommandResult(data=read.model_dump(mode="json"), human="\n".join(lines) or "none")


def command(_params: ReadParams, read: CommandReading, _caller: Caller) -> CommandResult:
    where = f" on {read.subject}" if read.subject else ""
    said = f"{read.command_id} ({read.kind}{where}): {read.status} as of {read.last_updated_at}."
    return CommandResult(
        data=read.model_dump(mode="json"),
        human="\n".join((f"{said} {read.said}", *acts_line(read.next_acts))),
    )


def _cycle_line(cycle: HierarchyCycle, *, active: bool) -> str:
    state = cycle.state
    return (
        cycle.address
        + ("" if state.stop is None else f"  {state.stop.said}")
        + (
            f"  next: {state.admission.offers}"
            if state.admission.refusal is None
            else f"  ({state.admission.refusal.message})"
        )
        + ("  <- latest launch" if active else "")
    )


def cycles(params: HierarchyParams, listing: HierarchyResponse, caller: Caller) -> CommandResult:
    inside = params.inside
    hop = latest_launch(caller.stores, inside=inside)
    active = None if hop is None else Subject.of((*inside, hop)).address
    lines: list[str] = []
    for campaign in listing.entries:
        if not isinstance(campaign, HierarchyCampaign):
            continue
        for cycle in campaign.children:
            lines.append(_cycle_line(cycle, active=cycle.address == active))
            if (refused := cycle.state.admission.refused_with) is not None:
                lines += [
                    f"    refused: {refused.message}",
                    *(f"    {a}" for a in acts_line(refused.next_acts)),
                ]
            if (climb := cycle.climb) is not None:
                lines.append(f"    {said_text(climb)}")
            lines.append("    " + " · ".join(said_text(r) for r in cycle.figures))
            lines.extend(f"    {said_text(r)}" for r in cycle.lines)
            if (said := cycle.said) is not None:
                lines.append(f"    {said.tone}: {said_text(said)}")
    # Each arm campaign's `<h2h>:<key>`: the head-to-head ids already taken.
    arms = [
        f"  {tag.value}  {campaign.address}"
        for campaign in listing.entries
        if (tag := campaign.tag("arm")) is not None
    ]
    if arms:
        lines += ["", "head-to-head arms:", *arms]
    return CommandResult(
        data=listing.model_dump(mode="json"),
        human="\n".join(lines) or "No cycles match.",
    )


def evidence(_params: ReadParams, ev: Evidence, _caller: Caller, *, top: int) -> CommandResult:
    return CommandResult(data=ev.model_dump(), human="\n".join(evidence_lines(ev, top=top)))


def export_written(
    params: CycleExportParams, files: ExportFiles, _caller: Caller, *, out: Path | None
) -> CommandResult:
    ids = {"campaign_id": params.campaign_id, "cycle_id": params.cycle_id, "tier": params.tier}
    single = files.single
    if single is not None and out is None:
        return CommandResult(data={**ids, "text": single}, human=single.rstrip("\n"))
    root = (out or Path.cwd()) / files.name
    write_export(files, root)
    written = sorted(files.files)
    return CommandResult(
        data={**ids, "dir": str(root), "files": written},
        human=f"{params.tier}: wrote {len(written)} file(s) under {root}",
    )


def dashboard(
    _params: CycleDashboardParams, dash: ServedDashboard | WarmingDashboard, _caller: Caller
) -> CommandResult:
    admission = dash.admission
    lines = [f"{dash.campaign_id}/{dash.cycle_id}: {RUN_PHASE_INFO[dash.run_phase].label}"]
    if isinstance(dash, ServedDashboard):
        lines[0] += f" · round {dash.round} · {len(dash.rounds)} closed"
        if dash.said is not None:
            lines.append(said_text(dash.said))
        lines.append(dash.caps.said)
        lines += [f"parallel calls: {line}" for line in dash.lookahead.lines()]
    if dash.stop is not None:
        lines.append(dash.stop.said)
    if (refused := admission.refused_with) is not None:
        lines += [f"refused: {refused.message}", *acts_line(refused.next_acts)]
    if admission.refusal is None:
        lines.append(f"next: {admission.offers}")
    else:
        lines += [f"({admission.refusal.message})", *acts_line(admission.refusal.next_acts)]
    return CommandResult(data=dash.model_dump(mode="json"), human="\n".join(lines))


def machine_status(
    _params: ReadParams, status: MachineStatusResponse, _caller: Caller
) -> CommandResult:
    lines = [
        f"running {status.occupied} of {status.capacity} (ceiling {status.ceiling}), "
        f"{status.queued} queued"
    ]
    said = status.model_dump()
    lines += [SLOT_BOUND_WORDS[b].format(**said) for b in (status.bound, status.account_bound) if b]
    notice = status.notice
    lines.append("a slot is free" if notice is None else said_text(notice))
    lines += [
        f"running: {slot.what} ({slot.user}) since {slot.started_at or 'starting'}"
        for slot in status.running
    ]
    lines += [
        f"queued #{entry.position}: {entry.job_id}  {entry.what}  since {entry.created_at}"
        for entry in status.queue
    ]
    lines += [
        f"refused {refusal.released_at}: {refusal.job_id}  {refusal.what}  {refusal.reason}"
        for refusal in status.refused
    ]
    lines += [f"unswept {step}" for step in status.unswept]
    lines += [f"unloadable {job}" for job in status.unloadable]
    return CommandResult(data=status.model_dump(mode="json"), human="\n".join(lines))


def install_spend(spend: InstallSpend) -> str:
    """The host's every account, its totals first, as its admin bot says them."""
    rows = spend.accounts
    if not rows:
        return "No accounts on this install."
    torn = spend.unreadable
    total = spend.total
    lines = [
        f"{len(rows)} account{'' if len(rows) == 1 else 's'}, "
        f"{usd_text(total.used_usd)} billed + {usd_text(total.rate_priced_usd)} "
        f"{RATE_PRICED_LABEL} / {total.used_tokens:,} tokens"
        + (f" (excludes {torn} unreadable)" if torn else "")
    ]
    for r in rows:
        who = r.email or r.user_id
        if r.unreadable:
            lines.append(f"{who}: unreadable — {r.unreadable}")
            continue
        spent = r.spent.total
        flags = []
        if r.face.usd is None:
            flags.append("host, unmetered")
        if spent.unpriced_tokens:
            flags.append(f"{spent.unpriced_tokens:,} unpriced")
        if r.spent.user.used_tokens:
            flags.append(f"{usd_text(r.spent.user.sent_usd)} on its own keys")
        if r.over.usd_amount or r.over.token_amount:
            flags.append(f"⚠ {usd_text(r.over.usd_amount)}/{r.over.token_amount:,} past its coupon")
        lines.append(
            f"{who}: {usd_text(spent.used_usd)} billed + {usd_text(spent.rate_priced_usd)} "
            f"{RATE_PRICED_LABEL} / {spent.used_tokens:,} tok · "
            f"{r.campaigns} campaigns / {r.cycles} cycles"
            + (f" · {'; '.join(flags)}" if flags else "")
        )
    return "\n".join(lines)
