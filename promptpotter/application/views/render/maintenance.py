"""The maintenance verbs' reports: the landing, the measurement archive's compaction and its inventory."""

from promptpotter.application.caller import Caller
from promptpotter.application.maintenance.archive_maintenance import ArchiveInventory, ArchiveReport
from promptpotter.application.maintenance.landing import LandedStamp, Landing
from promptpotter.application.read_params import ArchiveInventoryParams
from promptpotter.domain.command_payloads import ARCHIVE_MODE_INFO, ArchiveMode
from promptpotter.shared.command_result import CommandResult

_MB = 1024 * 1024


def render_landing(landing: Landing, *, written: bool, last: LandedStamp | None) -> str:
    # What it would drop that was paid for, before anything else.
    lines = [*landing.said]
    if last is not None:
        lines.append(f"last landed {last.at}")
        # The last landing's lines only where this one has none, so no total reads as a count of them.
        lines += [] if landing.said else [f"  {one}" for one in last.said]
    lines += [f"unknown {path}" for path in landing.unknown]
    lines += [f"unloadable {one.said}" for one in landing.unloadable]
    lines += [f"unproven {one.said}" for one in landing.unproven]
    if landing.tally:
        lines.append(f"in all: {landing.tally}")
    if landing.refusal is None:
        # `deploy-linux/update.sh` reads the last off a dry run, and then neither copies the root nor lands it.
        outcome = "landed" if written else "would land" if landing.changes else "nothing to land"
        lines.append(f"{outcome}: proven {landing.proven:,} file(s)")
        if landing.held_by is not None:
            lines.append(f"the landing itself would refuse now: {landing.held_by}")
    else:
        lines.append(f"refused, nothing written: {landing.refusal}")
    return "\n".join(lines)


def render_compaction(mode: ArchiveMode, report: ArchiveReport, *, dataset: str | None) -> str:
    scope = dataset or "every dataset"
    if report.archive_writers:
        return f"compact-archive[{mode}]: SKIPPED — {' '.join(report.notes)}"
    verb = "did" if report.applied else "would"
    lines = [
        f"compact-archive[{mode}] over {scope}: {verb} touch {report.files_touched} cell file(s), "
        f"{report.rows_moved} answer(s).",
        f"  hot   {report.bytes_before / _MB:8.2f} MB -> {report.bytes_after / _MB:8.2f} MB",
        f"  cold  {report.cold_bytes / _MB:8.2f} MB",
        # `restore` puts fields BACK, so its net is negative by construction.
        f"  {'cost ' if report.bytes_freed < 0 else 'freed'} {abs(report.bytes_freed) / _MB:8.2f} MB",
    ]
    lines += [f"  {note}" for note in report.notes]
    for role, n in sorted(report.rows_skipped_by_role.items()):
        lines.append(f"  skipped {n:5d} x {role}")
    if not report.applied and report.files_touched:
        lines.append("\nDry run. Re-run with --apply to write.")
    if ARCHIVE_MODE_INFO[mode].irreversible and not report.applied and report.files_touched:
        lines.append("This one is IRREVERSIBLE — the rows cost real money to measure again.")
    return "\n".join(lines)


def inventory(params: ArchiveInventoryParams, inv: ArchiveInventory, _caller: Caller) -> CommandResult:
    scope = params.dataset or "every dataset"
    megabytes = (inv.total.hot_bytes + inv.total.cold_bytes) / _MB
    lines = [
        f"archive-inventory over {scope}: {inv.total.configurations} configuration(s), "
        f"{inv.total.answers} answer(s), {megabytes:.2f} MB."
    ]
    for axis, rows in (("dataset", inv.by_dataset), ("role", inv.by_role), ("age", inv.by_age)):
        lines.append("")
        lines.append(f"  {axis:<24}{'configs':>8}{'answers':>9}{'hot MB':>10}{'cold MB':>10}")
        lines += [
            f"  {row.key[:23]:<24}{row.configurations:>8}{row.answers:>9}"
            f"{row.hot_bytes / _MB:>10.2f}{row.cold_bytes / _MB:>10.2f}"
            for row in rows
        ]
    if inv.orphan_index_rows:
        lines.append(
            f"\n{inv.orphan_index_rows} index row(s) have no answer behind them — a claim rather "
            "than a measurement. `reindex --apply` clears them."
        )
    if inv.archive_writers:
        lines.append(
            f"\n{inv.archive_writers} cycle(s) can still append, so this is a snapshot of a store "
            "that is moving. Nothing was written."
        )
    return CommandResult(data=inv.model_dump(mode="json"), human="\n".join(lines))
