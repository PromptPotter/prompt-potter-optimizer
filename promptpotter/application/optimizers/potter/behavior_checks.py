"""What L2's steers are scored on, dataset-INDEPENDENT, so the metric anchors optimizer-prompt iteration across
datasets."""

import re
from typing import cast

from promptpotter.application.optimizers.potter.dispatch.schemas import L2_REPLY_KIND, L2ContextReply, control_alone
from promptpotter.domain.round_audit import RoundAudit

L2_NOTE_FLOOR_CHARS = 40

# An edit's label or a row's id. A bare integer names neither: `\d` alone passes "round 2".
_EVIDENCE_RE = re.compile(r"#\d+|\bC\d+\.\d+")


def l2_checks(audit: RoundAudit | None, row: str | None) -> list[bool]:
    """Whether the note *row*'s call left is substantive and whether it names an edit or a row. EMPTY where no steer
    was written, L2 not firing or answering a control alone: neither is a conformance failure."""
    block = None if audit is None or row is None else audit.newest(row)
    reply = None if block is None else block.output.reply
    if reply is None or reply.kind != L2_REPLY_KIND or control_alone(reply.said):
        return []
    note = cast(L2ContextReply, reply.said).note.strip()
    return [len(note) >= L2_NOTE_FLOOR_CHARS, _EVIDENCE_RE.search(note) is not None]
