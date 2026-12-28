"""The maintenance verbs' reports: the landing, the measurement archive's deletion and its inventory."""

from promptpotter.application.caller import Caller
from promptpotter.application.maintenance.archive_maintenance import AnswersDeletion, ArchiveInventory
from promptpotter.application.maintenance.landing import LandedStamp, Landing
from promptpotter.application.read_params import ArchiveInventoryParams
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


def render_deletion(report: AnswersDeletion, *, dataset: str) -> str:
    verb = "deleted" if report.applied else "would delete"
    lines = [
        f"delete-answers over {dataset}: {verb} {report.answers} answer(s) in {report.files} cell file(s), "
        f"{report.bytes / _MB:.2f} MB."
    ]
    if not report.applied and report.answers:
        lines.append("\nDry run. Re-run with --apply to write.")
        lines.append("This one is IRREVERSIBLE — the rows cost real money to measure again.")
    return "\n".join(lines)


def inventory(params: ArchiveInventoryParams, inv: ArchiveInventory, _caller: Caller) -> CommandResult:
    scope = params.dataset or "every dataset"
    lines = [
        f"archive-inventory over {scope}: {inv.total.configurations} configuration(s), "
        f"{inv.total.answers} answer(s), {inv.total.bytes / _MB:.2f} MB."
    ]
    for axis, rows in (("dataset", inv.by_dataset), ("role", inv.by_role), ("age", inv.by_age)):
        lines.append("")
        lines.append(f"  {axis:<24}{'configs':>8}{'answers':>9}{'MB':>10}")
        lines += [
            f"  {row.key[:23]:<24}{row.configurations:>8}{row.answers:>9}{row.bytes / _MB:>10.2f}" for row in rows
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
