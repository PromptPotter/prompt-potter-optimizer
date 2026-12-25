"""A read's terminal text, named by its row (`read_params.py::ReadParams.render`): each takes the
row's params, its answer and its caller, and each keyword-only parameter is a flag of its verb.
The host's install spend is said here too, the admin bot's own read."""

from pathlib import Path

from promptpotter.application.account import AccountTrail
from promptpotter.application.bulletins import AccountBulletins
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import CommandReading
from promptpotter.application.cycle_addressing import latest_launch
from promptpotter.application.cycle_reads import write_export
from promptpotter.application.evidence.head_to_head import campaign_answer
from promptpotter.application.evidence.read import Evidence
from promptpotter.application.head_to_head_price import RootsPrice, StartPreview
from promptpotter.application.jobs.machine_status import MachineStatusResponse
from promptpotter.application.jobs.quota import quota_status
from promptpotter.application.read_params import CycleDashboardParams, CycleExportParams, HierarchyParams, ReadParams
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard
from promptpotter.application.views.render.export import ExportFiles
from promptpotter.application.views.render.phase import acts_line
from promptpotter.application.views.render.primitives import _table, served_lines
from promptpotter.domain.cell_rows import HIT_SPREAD_LABELS, CellsResponse
from promptpotter.domain.command_kinds import CommandKind, RunAction
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.dashboard_rows import AHEAD_LABELS
from promptpotter.domain.hierarchy import REFUSED_WITH_WORDS, HierarchyCampaign, HierarchyCycle, HierarchyResponse
from promptpotter.domain.money_text import UNPRICED_WORD, bill_text, usd_text
from promptpotter.domain.phase_acts import ROWS_RAN_LABELS
from promptpotter.domain.phases import RUN_PHASE_INFO
from promptpotter.domain.said import said_text
from promptpotter.shared.clock import duration_words
from promptpotter.shared.command_result import CommandResult


def bulletins(_params: ReadParams, read: AccountBulletins, _caller: Caller) -> CommandResult:
    lines = [
        f"{b.posted_at} {b.id}{' (pops up)' if b.pops_up and not b.dismissed else ''}"
        f"{' (dismissed)' if b.dismissed else ''}: {b.text}"
        for b in read.bulletins
    ]
    return CommandResult(data=read.model_dump(mode="json"), human="\n".join(lines) or "none")


def trail(_params: ReadParams, read: AccountTrail, _caller: Caller, *, email: str | None) -> CommandResult:
    said = (
        (line.at[:19].replace("T", " "), line.what, line.subject, line.by and f"by {line.by}", line.device)
        for line in read.lines
    )
    rows = [" ".join(filter(None, parts)) for parts in said]
    nothing = "Nothing recorded yet." if read.accounts else f"No account with email {email}."
    unread = [f"Could not read: {', '.join(read.unreadable)}"] if read.unreadable else []
    return CommandResult(data=read.model_dump(mode="json"), human="\n".join([*(rows or [nothing]), *unread]))


def command(_params: ReadParams, read: CommandReading, _caller: Caller) -> CommandResult:
    where = f" on {read.subject}" if read.subject else ""
    said = f"{read.command_id} ({read.kind}{where}): {read.status} as of {read.last_updated_at}."
    return CommandResult(
        data=read.model_dump(mode="json"), human="\n".join((f"{said} {read.said}", *acts_line(read.next_acts)))
    )


_LAST_LAUNCH = REFUSED_WITH_WORDS["refused_with"]


def _next_verb(offers: RunAction | None) -> str:
    """The offer by the terminal's verb for the command it files: a start is a `resume` here."""
    return f"next: {next(kind.cli_verb for kind in CommandKind if offers in kind.run_actions)}"


def _cycle_line(cycle: HierarchyCycle, *, active: bool) -> str:
    state = cycle.state
    return (
        cycle.address
        + ("" if state.stop is None else f"  {state.stop.said}")
        + (
            f"  {_next_verb(state.admission.offers)}"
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
        # A deleted one kept its results, and no cycle a line below would name.
        if campaign.facts.lifecycle == "deleted":
            lines += [campaign.address, "    " + " · ".join(said_text(r) for r in campaign.figures)]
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
    # Each root of a campaign, by both names: the ones already taken.
    roots = [
        f"  {tag.label}  {one.address}" for one in listing.entries if (tag := one.tag("campaign_name")) is not None
    ]
    if roots:
        lines += ["", "campaign roots:", *roots]
    if listing.unreadable:
        lines += ["", "unreadable campaigns:", *(f"  {u.campaign_id}  {u.fault}" for u in listing.unreadable)]
    return CommandResult(data=listing.model_dump(mode="json"), human="\n".join(lines) or "No cycles match.")


async def evidence(_params: ReadParams, ev: Evidence, caller: Caller) -> CommandResult:
    if ev.head_to_head is not None and (read := ev.head_to_head.answer) is not None and not read.priced:
        ev.head_to_head.answer = await campaign_answer(caller.stores, read.campaign_name)
    return CommandResult(data=ev.model_dump(), human="\n".join(served_lines(ev)))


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
        lines.append(_next_verb(admission.offers))
    else:
        lines += [f"({admission.refusal.message})", *acts_line(admission.refusal.next_acts)]
    return CommandResult(data=dash.model_dump(mode="json"), human="\n".join(lines))


def measurement_log(_params: ReadParams, log: CellsResponse, _caller: Caller) -> CommandResult:
    level = "ungraded" if log.mean_fitness_text is None else f"mean fitness {log.mean_fitness_text}"
    spreads = ", ".join(f"{held.n} {HIT_SPREAD_LABELS[held.spread]}" for held in log.hit_spreads)
    lines = [
        f"{log.name} ({log.scope}, by {log.order}): {log.total_measurements} graded measurement(s), {level}; "
        f"{log.ungraded_measurements} ungraded, {log.parted_measurements} graded by an earlier evaluator, in no mean",
        f"samples: {log.measured_samples} measured{spreads and f' ({spreads})'}, {log.unmeasured_samples} unmeasured; "
        f"{log.ruler.label or f'δ ruler {log.ruler.calibration_model}'}",
        *(f"unreadable campaign {campaign}: {reason}" for campaign, reason in log.unreadable_campaigns.items()),
        *(
            f"{s.hard_sample_rank}. #{s.position} {HIT_SPREAD_LABELS[s.hit_spread]} n={s.n_measured} {s.query[:60]!r}"
            for s in log.samples
        ),
    ]
    return CommandResult(data=log.model_dump(mode="json"), human="\n".join(lines))


def machine_status(_params: ReadParams, status: MachineStatusResponse, caller: Caller) -> CommandResult:
    bound = quota_status(stores=caller.stores, job_registry=caller.jobs).bound_text
    lines = [*map(said_text, status.lines), *([] if bound is None else [bound])]
    return CommandResult(data=status.model_dump(mode="json"), human="\n".join(lines))


_ROOT_COLUMNS = (
    ("  root", "<36"),
    ("optimizer", "<9"),
    ("a cell", ">9"),
    ("rounds", ">7"),
    ("calls", ">13"),
    ("cost", ">10"),
    ("wall", ">9"),
    ("", ""),
)


def start_costs(read: StartPreview) -> str:
    """What the press costs, and each of its named roots priced."""
    lines = [read.costs or "", *(f"Left out: {said_text(field)}" for field in read.unsent)]
    if read.unpriced is not None:
        lines.append(f"No measured price: {read.unpriced.message}")
    if read.price is not None:
        lines += _roots_price(read.price)
    return "\n".join(lines)


def _roots_price(price: RootsPrice) -> list[str]:
    head = (
        f"bank {price.dataset_hash[:12]} · {price.search_rows} search rows, {price.bench_rows} "
        f"held out · {price.cells_in_flight} cells in flight"
    )
    carried = {d: {r.label: r.optimizer for r in price.roots if r.treatment == d} for d in price.optimizers}
    optimizers = [
        f"  {d[:12]} {next(iter(carried[d].values())):<8} "
        + (
            f"{UNPRICED_WORD}: no campaign of this treatment has run; its roots leave its own calls out"
            if held is None
            else f"{bill_text(held.usd, floor=held.floor)} and {duration_words(held.seconds)} a round"
            + ("" if held.cells is None else f", {round(held.cells)} cells bought")
            + f", over {held.rounds} rounds of {held.campaigns} campaign(s)"
        )
        + f" · roots {', '.join(sorted(carried[d]))}"
        for d, held in price.optimizers.items()
    ]
    roots = [
        (
            f"  {root.label}",
            root.optimizer,
            usd_text(root.cell.usd),
            "?" if root.rounds is None else str(root.rounds),
            f"{'?' if root.search_cells is None else root.search_cells} + {root.pass_cells}",
            UNPRICED_WORD if root.usd is None else bill_text(root.usd, floor=bool(root.left_out)),
            duration_words(root.wall_clock_s),
            ""
            if (ended := root.ended_refused) is None
            else f"  {ended.said.label}: {ended.refusal.code}: {ended.refusal.message}",
        )
        for root in price.roots
    ]
    return [
        head,
        "Optimizer calls, as measured here:",
        *optimizers,
        "Roots (calls = search + replicate and held-out cells):",
        *_table(_ROOT_COLUMNS, roots),
        f"Total {price.usd_text or UNPRICED_WORD} · {duration_words(price.wall_clock_s)}, "
        "every root run after the last.",
    ]
