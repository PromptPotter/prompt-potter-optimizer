from enum import StrEnum
from pathlib import Path

from promptpotter.domain.arm_reading import fold_fitness_text
from promptpotter.domain.arms import Cut
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.l4.inner_facts import InnerCellFacts, series_reason_head
from promptpotter.domain.l4.proxies import floor_words
from promptpotter.domain.optimizer_state import CritiqueReadout
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.ruler import LevelSeries, UnreadAbility, withheld
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.read_model import round_audits

# One line's clip: a round shows every arm and cluster, each in a line.
CLAIM_CAP = 200
MECHANISM_CAP = 160
ERROR_CAP = 120


def _clip(text: str, cap: int) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= cap else flat[: cap - 1] + "…"


def _fired(audit: RoundAudit | None) -> str:
    if audit is None or not audit.nodes:
        return "no optimizer call"
    calls = []
    for node, blocks in audit.nodes.items():
        # One entry per node: a node called N times reads `node ×N`, its repairs summed, its failures counted.
        many = f" \N{MULTIPLICATION SIGN}{len(blocks)}" if len(blocks) > 1 else ""
        repaired = sum(len(block.schema_repair_errors) for block in blocks)
        said = f" repaired {repaired}x" if repaired else ""
        errors = [error for block in blocks if (error := block.output.error)]
        counted = f" {len(errors)}/{len(blocks)}" if many else ""
        failed = f" FAILED{counted}: {_clip(errors[-1], ERROR_CAP)}" if errors else ""
        calls.append(f"{node}{many}{said}{failed}")
    return "calls " + ", ".join(calls)


def _level(series: LevelSeries, rnd: int) -> str:
    read = series.levels[rnd]
    if read is None:
        return "θ: no scored cell"
    if withheld(caveat := read.caveat):
        return f"θ withheld: {series_reason_head(caveat)}"
    assert not isinstance(read, UnreadAbility), "the absence withholds"
    origin = series.level(0)
    lift = None if origin is None else read.lift_over(origin)
    over = "" if lift is None else f", {lift.point} over the origin"
    note = "" if read.caveat is None else f" ({series_reason_head(read.caveat)})"
    return f"θ {read.theta:+.2f}{over}{note}"


def _steer(critique: CritiqueReadout | None) -> list[str]:
    if not critique:
        return ["  acted on no critique"]
    lines = []
    if fix := critique.get("priority_fix"):
        lines.append(f"  critique's priority: {_clip(fix, CLAIM_CAP)}")
    for cluster in critique.get("failure_highlights") or []:
        lines.append(
            f"  cluster {_clip(cluster['mechanism'], MECHANISM_CAP)} "
            f"({len(cluster['sample_ids'])} rows): {_clip(cluster['claim'], CLAIM_CAP)}"
        )
    return lines


def _arm_line(close: RoundClosedRecord, key: ArmKey) -> str:
    arm = close.proposed[key]
    mechanism = _clip(arm.changes_description, MECHANISM_CAP) or "(no mechanism stated)"
    reasons = ", ".join(sorted({v.reason.value for v in arm.validation_failures}))
    flagged = f" ({reasons})" if reasons else ""
    outcome = (arm.kind if isinstance(arm, Cut) else arm.state) + flagged
    if arm.invalid:
        return f"  {arm.label} {outcome} — {mechanism}"
    # A lift read short of the parent's whole set stands on cells its stop selected.
    whole = None if (pair := close.vs_reference(key)) is None else pair.on_whole_set
    measured = f"fitness {fold_fitness_text(close.folds.get(key))}"
    if whole is not None:
        flips = whole.flips
        moved = f" (gained {flips.gained}, lost {flips.lost})" if whole.measurand.binary else ""
        band = f" {whole.estimate.band}" if whole.estimate.band else ""
        measured += f" lift {whole.estimate.point}{band} {whole.side}{moved}"
    return f"  {arm.label} {outcome} {measured} — {mechanism}"


def _elected(close: RoundClosedRecord) -> str:
    selected = close.election.selected
    if selected is None or selected not in close.arms:
        return "elected nothing"
    return f"elected {close.arms[selected].label}"


def _head(hop: CycleHop, stop: StopReason, facts: InnerCellFacts, *, floored: bool) -> str:
    """The stop and the floor's words are its run's, read off the run; the levels, the cell's."""
    head = f"inner run {hop.campaign_id}: stopped {stop}"
    if floored:
        said = floor_words(stop, facts.rounds_ran)
        return f"{head}, scored at the floor: {said}"
    origin, lift = facts.bench_origin_level, facts.bench_final_lift
    if origin is not None and lift is not None:
        head += f"; its held-out rows from {origin:.3f} to {origin + lift:.3f}"
    return head


class TranscriptUnread(StrEnum):
    """Why a cell's inner run reads nothing: each a fact of the record, never a guess at a cause."""

    UNNAMED = "its row names no run"
    # A deleted buyer and another account's alike: neither is named.
    NO_BUYER = "no cycle this account holds bought its answer"
    GONE = "the inner tree of the cycle that bought its answer no longer holds the run"
    UNCLOSED = "the run never closed"


def _unread(why: TranscriptUnread) -> str:
    return f"inner run: UNREADABLE — {why}; only this cell's numbers remain."


def inner_transcript(
    ran: tuple[CampaignStore, CycleHop] | TranscriptUnread, facts: InnerCellFacts, *, floored: bool
) -> str:
    """Every round the inner run closed, read where it ran (*ran*, the buying cycle's inner tree and
    the run's hop in it): what it was told, what each arm tried and how it measured."""
    if isinstance(ran, TranscriptUnread):
        return _unread(ran)
    campaigns, hop = ran
    stated = campaigns.read(hop, CYCLE_FACTS, moment=None)
    if stated.final is None or stated.stop_reason is None:
        return _unread(TranscriptUnread.UNCLOSED)
    head = _head(hop, stated.stop_reason, facts, floored=floored)
    scanned = campaigns.standing_rounds(hop, moment=None)
    closes = [scanned.rounds[n] for n in sorted(scanned.rounds)]
    if not closes:
        return f"{head}; it closed no round"
    audits = round_audits(Path(campaigns.cycle_dir(hop)), [c.round for c in closes])
    lines = [f"{head}; {len(closes) - 1} rounds closed past its origin"]
    series = scanned.series[closes[-1].round]
    for close, audit in zip(closes[1:], audits[1:], strict=True):
        lines.append(f"R{close.round} {_level(series, close.round)}; {_elected(close)}; {_fired(audit)}")
        # The critique its opening wrote, which its generator acted on.
        lines.extend(_steer(close.closed_state.feedback()))
        lines.extend(_arm_line(close, key) for key in close.proposed)
        if not close.proposed:
            lines.append("  no arm proposed")
    return "\n".join(lines)
