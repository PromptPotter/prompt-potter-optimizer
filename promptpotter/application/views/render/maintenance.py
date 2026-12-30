"""The maintenance verbs' reports: the landing and the measurement archive's deletion."""

from promptpotter.application.maintenance.archive_maintenance import AnswersDeletion
from promptpotter.application.maintenance.landing import LandedStamp, Landing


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
    else:
        lines.append(f"refused, nothing written: {landing.refusal}")
    return "\n".join(lines)


def render_deletion(report: AnswersDeletion, *, dataset: str) -> str:
    verb = "deleted" if report.applied else "would delete"
    lines = [
        f"delete-answers over {dataset}: {verb} {report.answers} answer(s) in {report.files} cell file(s), "
        f"{report.bytes / 1024**2:.2f} MB."
    ]
    if not report.applied and report.answers:
        lines.append("\nDry run. Re-run with --apply to write.")
        lines.append("This one is IRREVERSIBLE — the rows cost real money to measure again.")
    return "\n".join(lines)
