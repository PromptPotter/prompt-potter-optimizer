"""A read's terminal text, named by its row (`read_params.py::ReadParams.render`): each takes the
row's params, its answer and its caller, and each keyword-only parameter is a flag of its verb.
The host's install spend is said here too, the admin bot's own read."""

import shlex
from pathlib import Path
from typing import Any

from promptpotter.application.account import AccountTrail
from promptpotter.application.bulletins import AccountBulletins
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import CommandReading
from promptpotter.application.cycle_addressing import latest_launch
from promptpotter.application.cycle_reads import write_export
from promptpotter.application.evidence.read import Evidence
from promptpotter.application.head_to_head_price import HeadToHeadPrice
from promptpotter.application.jobs.capacity import SLOT_BOUND_WORDS
from promptpotter.application.jobs.install_spend import InstallSpend
from promptpotter.application.jobs.machine_status import MachineStatusResponse
from promptpotter.application.jobs.quota import quota_status
from promptpotter.application.path_patch import arm_request, arm_spec, spelled
from promptpotter.application.read_params import (
    CycleDashboardParams,
    CycleExportParams,
    HierarchyParams,
    ReadParams,
    TrailParams,
)
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard
from promptpotter.application.views.render.evidence import evidence_lines
from promptpotter.application.views.render.export import ExportFiles
from promptpotter.application.views.render.phase import acts_line
from promptpotter.application.views.render.primitives import _table, said_text
from promptpotter.domain.cell_rows import CellsResponse
from promptpotter.domain.command_payloads import (
    CommandPayload,
    HeadToHeadRequest,
    MintHeadToHeadPayload,
    StartCheckinPayload,
)
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.dashboard_rows import AHEAD_LABELS
from promptpotter.domain.hierarchy import REFUSED_WITH_WORDS, HierarchyCampaign, HierarchyCycle, HierarchyResponse
from promptpotter.domain.layer_fold import UNBOUNDED, wire_value
from promptpotter.domain.money_text import METERED_FIGURE_WORDS, LifetimeSpend, bill_text, unpriced_parts_text, usd_text
from promptpotter.domain.phase_acts import ROWS_RAN_LABELS
from promptpotter.domain.phases import RUN_PHASE_INFO
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import OperatorInputError


def bulletins(_params: ReadParams, read: AccountBulletins, _caller: Caller) -> CommandResult:
    lines = [
        f"{b.posted_at} {b.id}{' (pops up)' if b.pops_up and not b.dismissed else ''}"
        f"{' (dismissed)' if b.dismissed else ''}: {b.text}"
        for b in read.bulletins
    ]
    return CommandResult(data=read.model_dump(mode="json"), human="\n".join(lines) or "none")


def trail(params: TrailParams, read: AccountTrail, _caller: Caller) -> CommandResult:
    said = (
        (line.at[:19].replace("T", " "), line.what, line.subject, line.by and f"by {line.by}", line.device)
        for line in read.lines
    )
    rows = [" ".join(filter(None, parts)) for parts in said]
    nothing = "Nothing recorded yet." if read.accounts else f"No account with email {params.email.strip()}."
    unread = [f"Could not read: {', '.join(read.unreadable)}"] if read.unreadable else []
    return CommandResult(data=read.model_dump(mode="json"), human="\n".join([*(rows or [nothing]), *unread]))


def command(_params: ReadParams, read: CommandReading, _caller: Caller) -> CommandResult:
    where = f" on {read.subject}" if read.subject else ""
    said = f"{read.command_id} ({read.kind}{where}): {read.status} as of {read.last_updated_at}."
    return CommandResult(
        data=read.model_dump(mode="json"), human="\n".join((f"{said} {read.said}", *acts_line(read.next_acts)))
    )


_LAST_LAUNCH = REFUSED_WITH_WORDS["refused_with"]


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
                lines += [f"    {_LAST_LAUNCH}: {refused.message}", *(f"    {a}" for a in acts_line(refused.next_acts))]
            if (climb := cycle.climb) is not None:
                lines.append(f"    {said_text(climb)}")
            lines.append("    " + " · ".join(said_text(r) for r in cycle.figures))
            lines.extend(f"    {said_text(r)}" for r in cycle.lines)
            if (said := cycle.said) is not None:
                lines.append(f"    {said.tone}: {said_text(said)}")
    # Each arm campaign's `<h2h>:<key>`: the head-to-head ids already taken.
    arms = [
        f"  {tag.value}  {campaign.address}" for campaign in listing.entries if (tag := campaign.tag("arm")) is not None
    ]
    if arms:
        lines += ["", "head-to-head arms:", *arms]
    if listing.unreadable:
        lines += ["", "unreadable campaigns:", *(f"  {u.campaign_id}  {u.fault}" for u in listing.unreadable)]
    return CommandResult(data=listing.model_dump(mode="json"), human="\n".join(lines) or "No cycles match.")


def evidence(_params: ReadParams, ev: Evidence, _caller: Caller) -> CommandResult:
    return CommandResult(data=ev.model_dump(), human="\n".join(evidence_lines(ev)))


def export_written(
    params: CycleExportParams, files: ExportFiles, _caller: Caller, *, out: Path | None
) -> CommandResult:
    ids = {"address": params.address, "tier": params.tier}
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
        if dash.overshot is not None and dash.overshot.said is not None:
            lines.append(said_text(dash.overshot.said))
        lines += [f"parallel calls: {line}" for line in dash.lookahead.lines()]
        lines += dash.rounds[-1].spend_lines() if dash.rounds else []
        if dash.rounds and (ran := dash.rounds[-1].rows_ran) is not None:
            lines.append(f"round {dash.rounds[-1].round} rows {ROWS_RAN_LABELS[ran]}")
        lines += [] if dash.round_axis.live is None else dash.current_round.spend_lines()
        if dash.ahead:
            rounds = [a.arm.round for a in dash.ahead]
            first, last = min(rounds), max(rounds)
            spans = f"round {first}" if first == last else f"rounds {first}-{last}"
            lines.append(f"{len(dash.ahead)} {AHEAD_LABELS['ahead']} ({spans})")
    if dash.stop is not None:
        lines.append(dash.stop.said)
    if (refused := admission.refused_with) is not None:
        lines += [f"{_LAST_LAUNCH}: {refused.message}", *acts_line(refused.next_acts)]
    if admission.refusal is None:
        lines.append(f"next: {admission.offers}")
    else:
        lines += [f"({admission.refusal.message})", *acts_line(admission.refusal.next_acts)]
    return CommandResult(data=dash.model_dump(mode="json"), human="\n".join(lines))


def measurement_log(_params: ReadParams, log: CellsResponse, _caller: Caller) -> CommandResult:
    level = "ungraded" if log.mean_fitness_text is None else f"mean fitness {log.mean_fitness_text}"
    lines = [
        f"{log.name} ({log.scope}, by {log.order}): {log.total_measurements} graded measurement(s), {level}; "
        f"{log.ungraded_measurements} ungraded",
        f"samples: {log.measured_samples} measured ({log.never_hit} never hit, {log.partly_hit} partly, "
        f"{log.always_hit} always), {log.unmeasured_samples} unmeasured; ruler {log.ruler.state}",
        *(f"unreadable campaign {campaign}: {reason}" for campaign, reason in log.unreadable_campaigns.items()),
        *(f"{s.hard_sample_rank}. #{s.position} {s.hit_spread} n={s.n_measured} {s.query[:60]!r}" for s in log.samples),
    ]
    return CommandResult(data=log.model_dump(mode="json"), human="\n".join(lines))


def machine_status(_params: ReadParams, status: MachineStatusResponse, caller: Caller) -> CommandResult:
    lines = [f"running {status.occupied} of {status.ceiling}, {status.queued} queued"]
    quota = quota_status(stores=caller.stores, job_registry=caller.jobs)
    if quota.bound:
        lines.append(SLOT_BOUND_WORDS[quota.bound].format(**quota.model_dump()))
    notice = status.notice
    lines.append("a slot is free" if notice is None else said_text(notice))
    lines += [f"running: {slot.what} ({slot.user}) since {slot.started_at or 'starting'}" for slot in status.running]
    lines += [
        f"queued #{entry.position}: {entry.job_id}  {entry.what}  since {entry.created_at}" for entry in status.queue
    ]
    lines += [
        f"refused {refusal.released_at or 'at an unknown time'}: {refusal.job_id}  {refusal.what}  {refusal.reason}"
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
        f"{LifetimeSpend.of(total).bill} billed + {usd_text(total.rate_priced_usd)} "
        f"{METERED_FIGURE_WORDS['rate_priced']} / {total.used_tokens:,} tokens"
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
        if spent.bill_floor:
            flags.append(unpriced_parts_text(spent.unpriced_parts))
        if r.spent.user.used_tokens:
            flags.append(f"{usd_text(r.spent.user.sent_usd)} on its own keys")
        if r.over.usd_amount or r.over.token_amount:
            flags.append(f"⚠ {usd_text(r.over.usd_amount)}/{r.over.token_amount:,} past its coupon")
        lines.append(
            f"{who}: {LifetimeSpend.of(spent).bill} billed + {usd_text(spent.rate_priced_usd)} "
            f"{METERED_FIGURE_WORDS['rate_priced']} / {spent.used_tokens:,} tok · "
            f"{r.campaigns} campaigns / {r.cycles} cycles" + (f" · {'; '.join(flags)}" if flags else "")
        )
    return "\n".join(lines)


def head_to_head_command(mint: MintHeadToHeadPayload | StartCheckinPayload) -> str:
    """The `head-to-head` that dispatches *mint*, read back through its own grammar first; no terminal line starts a
    draft's arms (`new --draft` starts one campaign)."""
    if not isinstance(mint, MintHeadToHeadPayload):
        raise AssertionError(f"no terminal line starts draft {mint.draft_id}'s arms")
    request = mint.head_to_head
    specs = [arm_spec(arm) for arm in request.arms]
    words = ["head-to-head", mint.dataset_name, "--head-to-head", request.head_to_head_id]
    words += [word for spec in specs for word in ("--arm", spec)]
    budget = request.budget
    bounds = {axis: UNBOUNDED if (b := getattr(budget, axis)) is None else spelled(b) for axis in sorted(budget.named)}
    words += [word for axis, bound in bounds.items() for word in (CommandPayload.cli_spelling(f"budget.{axis}"), bound)]
    back = OperatorInputError.validating(
        HeadToHeadRequest,
        {
            "head_to_head_id": request.head_to_head_id,
            "arms": [arm_request(spec) for spec in specs],
            "budget": {axis: wire_value(bound, text=False) for axis, bound in bounds.items()},
        },
    )

    def declared(r: HeadToHeadRequest) -> list[tuple[str, dict[str, Any]]]:
        return [(a.arm_key, r.declared_optimization(a)) for a in r.arms]

    if mint.campaign_config is not None or declared(back) != declared(request):
        raise AssertionError(f"no terminal line spells {mint.model_dump()}")
    return shlex.join(["python", "-m", "promptpotter", *words])


def _clock(seconds: float | None) -> str:
    if seconds is None:
        return "--"
    return f"{seconds / 3600:.1f} h" if seconds >= 3600 else f"{seconds / 60:.0f} min"


def _priced(usd: float | None, *, floor: bool) -> str:
    return "unpriced" if usd is None else bill_text(usd, floor=floor)


_ARM_COLUMNS = (
    ("  arm", "<36"),
    ("optimizer", "<9"),
    ("rounds", "<15"),
    ("calls", ">13"),
    ("cost", ">10"),
    ("wall", ">9"),
    ("  serial", "<14"),
    ("", ""),
)


def head_to_head_price(_params: ReadParams, price: HeadToHeadPrice, _caller: Caller) -> CommandResult:
    cell = price.cell
    timed = "untimed" if cell.seconds is None else f"{cell.seconds:.1f}s"
    head = (
        f"bank {price.dataset_hash[:12]} · {price.search_rows} search rows, {price.bench_rows} "
        f"held out · a cell {usd_text(cell.usd)} and {timed}, over the archive's {cell.cells} newest "
        f"rows · {price.cells_in_flight} cells in flight"
    )
    carried = {d: {a.arm_key: a.optimizer for a in price.arms if a.treatment == d} for d in price.optimizers}
    optimizers = [
        f"  {d[:12]} {next(iter(carried[d].values())):<8} "
        + (
            "unpriced: no campaign of this treatment has run; its arms leave its own calls out"
            if held is None
            else f"{bill_text(held.usd, floor=held.floor)} and {held.seconds:.0f}s a round"
            + ("" if held.cells is None else f", {held.cells:.0f} cells bought")
            + f", over {held.rounds} rounds of {held.campaigns} campaign(s)"
        )
        + f" · arms {', '.join(sorted(carried[d]))}"
        for d, held in price.optimizers.items()
    ]
    arms = [
        (
            f"  {arm.head_to_head_id}:{arm.arm_key}",
            arm.optimizer,
            f"{'?' if arm.rounds is None else arm.rounds} {arm.rounds_basis}",
            f"{'?' if arm.search_cells is None else arm.search_cells} + {arm.bench_cells}",
            _priced(arm.usd, floor=price.priced_on_floor(arm.treatment)),
            _clock(arm.wall_clock_s),
            f"  ({_clock(arm.serial_s)})",
            ("" if arm.refused is None else f"  REFUSED: {arm.refused}")
            + (
                ""
                if (ended := arm.ended_refused) is None
                else f"  {ended.said.label}: {ended.refusal.code}: {ended.refusal.message}"
            ),
        )
        for arm in price.arms
    ]
    mints = " && \\\n  ".join(head_to_head_command(head) for head in price.heads)
    lines = [
        head,
        "Optimizer calls, as measured here:",
        *optimizers,
        "Arms (calls = search + held-out cells; a point's arms are held equal on search):",
        *_table(_ARM_COLUMNS, arms),
        f"Total {price.usd_text or 'unpriced'} ·{_clock(price.wall_clock_s)} "
        f"({_clock(price.serial_s)} serial), every arm minted after the last.",
        "Mint them, one head-to-head per budget point:",
        f"  {mints}",
    ]
    return CommandResult(data=price.model_dump(mode="json"), human="\n".join(lines))
