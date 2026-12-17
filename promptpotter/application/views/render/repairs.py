"""The optimizer calls a schema repair paid twice, off the cycle's audits: a round's at its close, the
cycle's share at its stop. The optimizer's own review rides each round's facts (`render_round_block`)."""

from collections.abc import Sequence

from promptpotter.application.views.render.primitives import _node_line
from promptpotter.domain.round_audit import RoundAudit


def schema_repairs(audit: RoundAudit | None) -> int:
    return 0 if audit is None else sum(len(b.schema_repair_errors) for calls in audit.nodes.values() for b in calls)


def render_round_repairs(audit: RoundAudit | None) -> list[str]:
    repairs = schema_repairs(audit)
    return [_node_line(f"schema_repair_retries: {repairs}")] if repairs else []


def render_cycle_repairs(audits: Sequence[RoundAudit | None]) -> list[str]:
    calls = sum(len(c) for a in audits if a is not None for c in a.nodes.values())
    if not calls:
        return []
    repairs = sum(map(schema_repairs, audits))
    return [
        f"  review · schema_repair_retries: {repairs}/{calls} optimizer calls "
        f"({100.0 * repairs / calls:.0f}% paid a second round-trip)"
    ]
