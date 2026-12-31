from collections import Counter
from collections.abc import Mapping, Sequence
from enum import StrEnum
from pathlib import Path
from typing import NamedTuple

from promptpotter.domain.arms import ArmState, Cut, Measured, arm_name
from promptpotter.domain.bench import BenchScore
from promptpotter.domain.cycle_paths import ArmKey, CycleHop
from promptpotter.domain.cycle_state import CycleState, StandingRounds
from promptpotter.domain.l4.inner_facts import InnerCellFacts, series_reason_head
from promptpotter.domain.l4.proxies import floor_words
from promptpotter.domain.opt_search_point import OptSearchPoint, candidate_delta
from promptpotter.domain.optimizer_state import CritiqueReadout
from promptpotter.domain.paired_reading import level_said
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.lineage import CycleMintedRecord
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.ruler import LevelSeries, UnreadAbility, withheld
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.read_model import round_audits

# One line's clip: a round shows every arm, each in a line.
MECHANISM_CAP = 100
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


def _critique_line(critique: CritiqueReadout | None) -> str:
    """The axis its fix names and how many clusters it drew: its claims are about the task model."""
    if not critique:
        return "  acted on no critique"
    clusters = len(critique.get("failure_highlights") or [])
    axis = critique.get("fix_axis") or "no axis"
    return f"  critique: its fix names {axis}; {clusters} cluster{'' if clusters == 1 else 's'}"


class _LocusEdit(NamedTuple):
    locus: str
    # The characters added or cut; ``None`` where the locus holds no prompt text.
    chars: int | None


def _edits(arm: ArmState, held: Mapping[str, OptSearchPoint]) -> list[_LocusEdit] | None:
    """What *arm* moved off its own parent; ``None`` where no round of the line holds that parent."""
    parents = arm.individual.lineage.parent_ids
    if not parents or (parent := held.get(parents[0])) is None:
        return None
    delta, before = candidate_delta(arm.individual, parent), parent.loci()
    text = delta.prompt
    return [
        _LocusEdit(locus.name, len(text[locus]) - len(before.get(locus, "")) if locus in text else None)
        for locus in delta.moved
    ]


def _reasons(arm: ArmState) -> list[str]:
    return sorted({failure.reason.value for failure in arm.validation_failures})


def _end(arm: ArmState) -> str:
    match arm:
        case Cut():
            return "refused" if arm.invalid else "cut short"
        case Measured():
            return "read whole" if arm.locked_in is None else "locked in early"
        case _:
            return arm.state


def _arm_line(close: RoundClosedRecord, key: ArmKey, held: Mapping[str, OptSearchPoint]) -> str:
    arm = close.proposed[key]
    said = [_end(arm)]
    if (edits := _edits(arm, held)) is not None:
        moved = [e.locus if e.chars is None else f"{e.locus} {e.chars:+d} chars" for e in edits]
        said.insert(0, ", ".join(moved) or "changed nothing")
    why = [str(arm.kind)] if isinstance(arm, Cut) and not arm.invalid else []
    if why := [*why, *_reasons(arm)]:
        said[-1] += f" ({', '.join(why)})"
    if not arm.invalid:
        # A lift read short of the parent's whole set stands on cells its stop selected.
        whole = None if (pair := close.vs_reference(key)) is None else pair.on_whole_set
        fold = close.folds.get(key)
        measured = "not measured" if fold is None else level_said(fold.graded_parts.fitness, fold.role("fitness"))
        if whole is not None:
            flips = whole.flips
            flipped = f" (gained {flips.gained}, lost {flips.lost})" if whole.measurand.binary else ""
            band = f" {whole.estimate.band}" if whole.estimate.band else ""
            measured += f" lift {whole.estimate.point}{band} {whole.side}{flipped}"
        said.append(measured)
    if mechanism := _clip(arm.changes_description, MECHANISM_CAP):
        said.append(f'of its task model: "{mechanism}"')
    return f"  {arm.label} {'; '.join(said)}"


def _prompt(said: str, individual: OptSearchPoint) -> str:
    fields = [f"{node}.{f}: {text}" for node, p in individual.prompts.items() for f, text in p.fields.items()]
    return "\n".join([f"{said}:", *(fields or ["no text"])])


def _ending(close: RoundClosedRecord) -> str:
    match close.election.ending:
        case RoundEnding.CROWNED:
            return f"crowned {close.head.label}"
        case RoundEnding.MOVED:
            return f"moved to {close.head.label}, uncrowned"
        case ending:
            return ending.value


def _tally(counts: Counter[str]) -> str:
    return ", ".join(name if n == 1 else f"{name} \N{MULTIPLICATION SIGN}{n}" for name, n in counts.most_common())


def _account(spent: Sequence[RoundClosedRecord], discarded: int, held: Mapping[str, OptSearchPoint]) -> str:
    """The run counted off its filed records, an arm whose parent none holds left out of the edits."""
    arms = [arm for close in spent for arm in close.proposed.values()]
    ends = Counter(_end(arm) for arm in arms)
    refused = Counter(reason for arm in arms if arm.invalid for reason in _reasons(arm))
    undone = f" ({discarded} discarded by a rebase)" if discarded else ""
    crowned = sum(close.improved for close in spent)
    proposals = ", ".join(
        [
            f"{len(arms)} proposals",
            *(f"{n} {end}" + (f" ({_tally(refused)})" if end == "refused" else "") for end, n in ends.items()),
        ]
    )
    said = [f"{len(spent)} rounds spent{undone}, {crowned} crowned", proposals]
    if edits := [edit for arm in arms for edit in _edits(arm, held) or ()]:
        ((locus, n),) = Counter(edit.locus for edit in edits).most_common(1)
        where = f"{n} of {len(edits)} edits in {locus}"
        if chars := [edit.chars for edit in edits if edit.chars is not None]:
            grown = sum(moved > 0 for moved in chars)
            where += f", {grown} of {len(chars)} text edits longer than what they replaced ({min(chars):+d} to {max(chars):+d} chars)"
        said.append(where)
    return f"THE OPTIMIZER'S RUN: {'; '.join(said)}"


def _head(hop: CycleHop, stop: StopReason, bench: BenchScore | None, rounds_ran: int, *, floored: bool) -> str:
    head = f"inner run {hop.campaign_id}: stopped {stop}"
    if floored:
        return f"{head}, scored at the floor: {floor_words(stop, rounds_ran)}"
    if bench and (own := bench.origin) and (last := bench.selected) and own.fitness and last.fitness:
        head += f"; its held-out rows from {own.fitness.point} to {last.fitness.point}"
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


class _Span(NamedTuple):
    """One cycle of the inner line: what it stands on, and its own rounds, from its cut on."""

    hop: CycleHop
    standing: StandingRounds
    minted: CycleMintedRecord | None

    @property
    def own(self) -> list[RoundClosedRecord]:
        cut = 1 if self.minted is None else max(1, self.minted.cut_round or 0)
        return [close for n, close in sorted(self.standing.rounds.items()) if n >= cut]


def _rebase_line(span: _Span, before: _Span) -> str:
    assert span.minted is not None and span.minted.from_candidate is not None, "a line moves on to a fork"
    assert span.minted.cut_round is not None, "a fork's mint names its cut"
    at, cut = span.minted.from_candidate, span.minted.cut_round
    stood = arm_name(at.arm, before.standing.rounds[at.round].arms[at.arm], at.round).label
    left = ", ".join(f"R{n}" for n in sorted(before.standing.rounds) if n >= cut)
    return f"REBASED: the line stands on {stood} from R{cut} on; discarded {left or 'no round'}"


def inner_transcript(
    ran: tuple[CampaignStore, CycleHop] | TranscriptUnread, facts: InnerCellFacts, *, floored: bool
) -> str:
    """Every round the inner run spent, read where it ran (*ran*, the buying cycle's inner tree and the run's root in
    it), a rebase's discarded ones included: what its optimizer did, then the run counted."""
    if isinstance(ran, TranscriptUnread):
        return _unread(ran)
    campaigns, root = ran
    line = campaigns.line(root)
    stated = campaigns.state(line[-1], CycleState.facts)
    if stated.final is None or stated.stop_reason is None:
        return _unread(TranscriptUnread.UNCLOSED)
    head = _head(line[-1], stated.stop_reason, stated.bench, facts.rounds_ran, floored=floored)
    spans = [
        _Span(hop, campaigns.standing_rounds(hop, moment=None), campaigns.state(hop, CycleState.facts).minted)
        for hop in line
    ]
    spent = [close for span in spans for close in span.own]
    if not spent:
        return f"{head}; it closed no round past its origin"
    held = {
        arm.individual.id: arm.individual
        for span in spans
        for close in span.standing.rounds.values()
        for arm in close.arms.values()
    }
    lines = [head]
    for i, span in enumerate(spans):
        if i:
            lines.append(_rebase_line(span, spans[i - 1]))
        if own := span.own:
            series = span.standing.at(own[-1].round).series
            assert series is not None, "a close banks its series beside it"
            closes = [close for _, close in sorted(span.standing.rounds.items())]
            audits = round_audits(Path(campaigns.cycle_dir(span.hop)), [close.round for close in own])
            for close, audit in zip(own, audits, strict=True):
                stall = rounds_without_advance([c for c in closes if c.round <= close.round])
                lines.append(
                    f"R{close.round} {_level(series, close.round)}; {_ending(close)}; stall {stall}; {_fired(audit)}"
                )
                # The critique its opening wrote, which its generator acted on.
                lines.append(_critique_line(close.closed_state.feedback()))
                lines.extend(_arm_line(close, key, held) for key in close.proposed)
                if not close.proposed:
                    lines.append("  no arm proposed")
    kept = sum(n > 0 for n in spans[-1].standing.rounds)
    lines.append(_account(spent, len(spent) - kept, held))
    start = spans[-1].standing.rounds[0].head.individual
    lines.append(_prompt("THE PROMPT IT STARTED FROM", start))
    if stated.bench is not None and (last := stated.bench.selected) is not None:
        end = held[last.arm.key]
        same = "It ended on the prompt it started from."
        lines.append(same if end.id == start.id else _prompt("THE PROMPT IT ENDED ON", end))
    return "\n".join(lines)
