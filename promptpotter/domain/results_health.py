from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

from promptpotter.domain.paired_reading import level_text
from promptpotter.domain.round_health import (
    HEALTH_CAUSE_INFO,
    ConstantFloor,
    DegradationHealth,
    HealthCause,
    HealthGrade,
    HealthReading,
    OriginReading,
)
from promptpotter.domain.said import Said
from promptpotter.domain.scoring import (
    NO_RESULT,
    CellSheet,
    GradedCell,
    MeasuredCell,
    NodeWarning,
)
from promptpotter.shared.errors import ErrorCategory

STRUCTURAL_FLAG_RATE: float = 0.30
DEGRADED_RATE_FLAG: float = 0.20
CONSECUTIVE_DEGRADED_CRITICAL: int = 3
UNSCOREABLE_RATE: float = 0.50
EVIDENCE_STARVED_RATE: float = 0.40
# The share of its panel a round must have SENT before any rate below may grade the pipeline.
MEASURED_COVERAGE_FLOOR: float = 0.50


@dataclass(frozen=True)
class ResultClassification:
    """``infra`` deprecates the sample, never the candidate; ``fatal`` eliminates on one hit."""

    advisory_codes: frozenset[str]
    infra_codes: frozenset[str]
    fatal_codes: frozenset[str]

    @property
    def deprecates(self) -> bool:
        return bool(self.fatal_codes or self.infra_codes)

    @property
    def all_codes(self) -> list[str]:
        return sorted(self.advisory_codes | self.infra_codes | self.fatal_codes)

    @property
    def dominant_fatal(self) -> str | None:
        """``fatal_codes`` ONLY: an infra deprecation never takes the one-sighting fast path."""
        return next(iter(sorted(self.fatal_codes)), None)


# Head-anchored: a refusal opens with the apology, and one mid-reasoning is not a refusal.
_REFUSAL_PATTERN = re.compile(
    r"^\s*(?:i'?m\s+sorry|i\s+apologi[sz]e|i\s+cannot|i\s+can'?t|i'?m\s+(?:not\s+able|unable))\b",
    re.IGNORECASE,
)


UNKNOWN_STEP: str = "unknown"


def _collect_advisories(facts: MeasuredCell) -> set[str]:
    advisories = {_advisory_key(w) for w in facts.pipeline.diagnostics.warnings}
    reached = facts.pipeline.terminal_node or UNKNOWN_STEP
    if not advisories and facts.errored:
        advisories.add(f"{reached}:error")
    # A refusal finishes ``stop`` with no warning: every other channel sees a plain MISS.
    if _REFUSAL_PATTERN.match(facts.predicted[:120]):
        advisories.add(f"{reached}:model_refusal")
    return advisories


def _advisory_key(warning: NodeWarning) -> str:
    return f"{warning.step or UNKNOWN_STEP}:{warning.code or 'unknown'}"


def _terminal_llm_shape(facts: MeasuredCell, node: str) -> tuple[str | None, int | None]:
    usage = facts.pipeline.step_tokens.get(node)
    if usage is None:
        return (None, None)
    return (usage.finish_reason, usage.tokens.reasoning)


def _answered(facts: MeasuredCell) -> bool:
    predicted = facts.predicted.strip()
    return bool(predicted) and predicted != NO_RESULT


def ran_to_output_ceiling(facts: MeasuredCell) -> bool:
    """An answer cut at its token ceiling: a miss the prompt's length owns, never infra."""
    node = facts.pipeline.terminal_node
    return (
        node is not None
        and not facts.errored
        and _answered(facts)
        and _terminal_llm_shape(facts, node)[0] == "length"
    )


def classify_result(facts: MeasuredCell) -> ResultClassification:
    """Truncation and an empty answer are INFRA, row-deterministic at best; a backend 4xx is FATAL at once.

    A fatal code is one row of the failure map: every failure is two axes. The DETECTION POINT picks the
    record, its score effect and lifecycle (parse-time → `ValidationFailure`, synthetic 0, per
    candidate; mid-eval → `RuntimeFailure`, a real score and rate, accumulated and deduped;
    post-parse → `ValidatorOutcome`, no score effect, per round). The NURSE OWNER falls out of the
    record: only a `RuntimeFailure` carries a choice, `owner: NurseOwner` ∈ {L1, OPERATOR}.

    | | Failure 1 | Failure 2 | Failure 3 | Failure 4 |
    |---|---|---|---|---|
    | Producer → Nurse | L1 → L1 | L1 → L1 / OPERATOR | L2 → L3 | L2 → L3 |
    | Detector | `children.py::overlay_failures`, potter's `validators.py`, at parse | `DegradationCheck`, mid-eval | L2's patience (`escalation.py::decide_heal`) | `layout.py::validate_l1_layout`, post-parse |
    | Record | `ValidationFailure` | `RuntimeFailure` | (patience event) | `ValidatorOutcome` |
    | Storage | the arm's `validation_failures`; a round with no arm, `L1Readout.l1_parse_failure` | `Cycle.runtime_failures`, off the banked rounds | the ladder's L2 `stall_count` | `L2Memory.guard_breaches` |
    | Nurse's writeback | L1 re-proposes a valid override | L1 retunes the node · or the operator trims schema/model | `L3Memory.plan` | `L3Memory.plan` |
    | Score effect | synthetic 0 | real score, candidate eliminated mid-eval | none | none: fires after L2 ran |

    Two rules a new row keeps: every `content_empty` row is gated on the result not having answered
    (the advisory describes one ATTEMPT; the backend's retry beside it can succeed), and a fatal code
    is deterministic for the whole config, so a rule that could fire on a row that answered correctly
    eliminates a good one.
    """
    advisories = _collect_advisories(facts)
    # A warning with no ``kind`` is NOT structural: under-count, never over-eliminate.
    warnings = facts.pipeline.diagnostics.warnings
    structural_advs = {_advisory_key(w) for w in warnings if w.kind == "structural"}
    infra: set[str] = set()
    fatals: set[str] = set()

    node = facts.pipeline.terminal_node
    finish_reason, reasoning_tokens = (
        (None, None) if node is None else _terminal_llm_shape(facts, node)
    )
    # A reply with no answer: every extractor reads it `none`. ``content_empty`` describes ONE
    # ATTEMPT (the backend retries, and that retry can answer); a cut at the ceiling is the result's.
    if (
        node is not None
        and not _answered(facts)
        and (f"{node}:content_empty" in advisories or finish_reason == "length")
    ):
        # Reasoning tokens prove the model WORKED, so an empty answer is the ROUTE's, never the candidate's;
        # neither a reported zero nor an unreported count proves it.
        if reasoning_tokens:
            infra.add(
                f"{node}:reasoning_budget_exhausted"
                if finish_reason == "length"
                else f"{node}:reasoning_only_response"
            )
        else:
            infra.add(
                f"{node}:{'output_truncated' if finish_reason == 'length' else 'empty_response'}"
            )

    for adv in advisories:
        if adv.endswith((":content_filtered", ":model_refusal")):
            # Infra, not fatal: a filter trips on one row's text and a refusal on one phrasing, so
            # neither is deterministic for the config and the rate, never one sighting, cuts.
            infra.add(adv)
        elif adv in structural_advs:
            # Source-stamped structural is deterministic for the config, so fatal.
            fatals.add(adv)

    if facts.error_category == ErrorCategory.CLIENT:
        fatals.add("backend:client_error")

    return ResultClassification(
        advisory_codes=frozenset(advisories),
        infra_codes=frozenset(infra),
        fatal_codes=frozenset(fatals),
    )


def is_deprecated(facts: MeasuredCell) -> bool:
    return classify_result(facts).deprecates


def _failure_kind(step_statuses: Mapping[str, str], warning: NodeWarning) -> str | None:
    """A node that finished ``success`` produced its evidence: a recovered retry is a cost, never a failure."""
    if warning.kind in ("structural", "transient") and step_statuses.get(warning.step) != "success":
        return warning.kind
    return None


def row_failure(facts: MeasuredCell) -> tuple[str | None, str | None]:
    """A warning-bearing structural node outranks one merely stamped ``failed``, which is silent collateral."""
    diagnostics = facts.pipeline.diagnostics
    step_statuses = diagnostics.step_statuses
    structural_node: str | None = None
    transient_node: str | None = None
    warned_nodes: set[str] = set()
    for w in diagnostics.warnings:
        node = w.step or None
        if node is not None:
            warned_nodes.add(node)
        kind = _failure_kind(step_statuses, w)
        if kind == "structural" and structural_node is None:
            structural_node = node
        elif kind == "transient" and transient_node is None:
            transient_node = node
        # An unknown kind still lands in warned_nodes, so the silent-failed arm cannot grade it structural.
    if structural_node is not None:
        return "structural", structural_node
    # A node stamped ``failed`` with NO warning is an unexplained hard break → structural.
    if silent := [n for n, st in step_statuses.items() if st == "failed" and n not in warned_nodes]:
        return "structural", silent[0]
    if transient_node is not None:
        return "transient", transient_node
    degraded = (n for n, st in step_statuses.items() if st == "degraded")
    return next((("transient", n) for n in degraded), (None, None))


def is_degraded(facts: MeasuredCell) -> bool:
    """A cell that warned and still answered is not degraded; an errored one is ``MeasuredCell.errored``'s."""
    return not facts.errored and row_failure(facts)[0] is not None


def evidence_starved_node(rates: dict[str, float]) -> str | None:
    return max(
        (n for n in rates if rates[n] >= EVIDENCE_STARVED_RATE),
        key=lambda n: rates[n],
        default=None,
    )


@dataclass(frozen=True)
class _RoundCounts:
    """A round's cells, folded once; every rate divides by ``attempted``, so read none before the
    coverage precondition passed."""

    attempted: int
    structural: int
    transient: int
    no_result: int
    holes: int
    not_attempted: int
    unscored: int
    prior_clean_rounds: int
    consecutive_degraded_rounds: int
    dominant_node: str | None
    last_error: str | None
    node_failure_rates: dict[str, float]
    node_warnings: dict[str, list[str]]
    permanent: bool

    @property
    def asked(self) -> int:
        return self.attempted + self.not_attempted

    @property
    def structural_rate(self) -> float:
        return self.structural / self.attempted

    @property
    def no_result_rate(self) -> float:
        return self.no_result / self.attempted

    @property
    def hole_rate(self) -> float:
        return self.holes / self.attempted

    @property
    def degraded_rate(self) -> float:
        # A hole can never be in the numerator: in the denominator it grades a round healthier the more it failed.
        classifiable = self.attempted - self.holes
        return (self.structural + self.transient) / classifiable if classifiable else 0.0

    @property
    def starved_node(self) -> str | None:
        # A starved node's per-sample failures are usually ``transient``, so structural attribution misses it.
        return evidence_starved_node(self.node_failure_rates)

    def health(self) -> DegradationHealth:
        """Never add a PRECISION clause: a Wilson width is not a failure RATE, and grades every small-n round degraded."""
        attempted, permanent = self.attempted, self.permanent
        # A PRECONDITION for a permanent reference alone: a later short round is re-measured.
        if attempted <= 0 or (permanent and attempted < self.asked * MEASURED_COVERAGE_FLOOR):
            return DegradationHealth(
                grade="critical" if permanent else "unmeasured",
                cause="origin_unmeasured" if permanent else None,
                samples=attempted,
                structural_count=self.structural,
                hole_count=self.holes,
                no_result_count=self.no_result,
                not_attempted=self.not_attempted,
                unscored=self.unscored,
                last_error=self.last_error,
                degraded_rate=0.0,
                consecutive_degraded_rounds=0,
                prior_clean_rounds=self.prior_clean_rounds,
            )
        grade, cause = _grade(self)
        return DegradationHealth(
            grade=grade,
            cause=cause,
            samples=attempted,
            not_attempted=self.not_attempted,
            unscored=self.unscored,
            last_error=self.last_error,
            structural_count=self.structural,
            hole_count=self.holes,
            no_result_count=self.no_result,
            degraded_rate=self.degraded_rate,
            consecutive_degraded_rounds=self.consecutive_degraded_rounds,
            prior_clean_rounds=self.prior_clean_rounds,
            dominant_node=self.starved_node if cause == "evidence_starved" else self.dominant_node,
            node_failure_rates=self.node_failure_rates,
            node_warnings=self.node_warnings,
        )


def _grade(counts: _RoundCounts) -> tuple[HealthGrade, HealthCause | None]:
    """Ordered by severity, so a cause never masks one graded above it."""
    if counts.structural_rate >= STRUCTURAL_FLAG_RATE:
        return "critical", "structural"
    if counts.no_result_rate >= UNSCOREABLE_RATE:
        return "critical", "unscoreable"
    if counts.hole_rate >= UNSCOREABLE_RATE:
        return "critical", "holed"
    if counts.starved_node is not None:
        return "critical", "evidence_starved"
    if counts.prior_clean_rounds == 0 and counts.structural > 0:
        return "critical", "structural_untested"
    if counts.consecutive_degraded_rounds >= CONSECUTIVE_DEGRADED_CRITICAL:
        return "critical", "persistent"
    if counts.permanent and (counts.holes or counts.no_result or counts.not_attempted):
        # ANY missing cell, not a rate: this baseline is permanent.
        return "degraded", "origin_incomplete"
    if counts.degraded_rate >= DEGRADED_RATE_FLAG:
        return "degraded", "degraded" if counts.structural else "transient"
    return "healthy", None


def _origin_unmeasured_finding(health: DegradationHealth) -> str:
    asked = health.samples + health.not_attempted
    # ``asked`` is 0 when the connector returned an empty list and the walk finished.
    measured = (
        f"only {health.samples} of {asked} origin cells were measured"
        if asked
        else "the origin measured nothing"
    )
    unsent = (
        f" {health.not_attempted} were never sent — the walk stopped early, so those "
        "cells did not fail, they never ran."
        if health.not_attempted
        else " The pipeline/connector returned no result rows at all (a crash or "
        "an empty return, not a wrong answer)."
    )
    ungraded = (
        f" {health.unscored} of the cells that DID run carry no verdict — the scoring "
        "formula names a term their rows do not carry, so they were measured and "
        "not graded."
        if health.unscored
        else ""
    )
    return (
        f"{measured}, so there is no origin to elect candidates against and nothing here says "
        f"anything about the prompt.{unsent}{ungraded}"
    )


def health_finding(health: DegradationHealth, cause: HealthCause) -> str:
    """What the stamped counts say, before the cause's remedy; rates divide by cells SENT."""
    node = health.dominant_node
    where = f"{node} " if node else ""
    msgs = health.node_warnings.get(node or "", [])
    # Every sentence it rides opens on *node* (`where`), so it is not named again.
    reported = f" It reports «{'; '.join(msgs[:2])}»." if msgs else ""
    sent = health.samples
    match cause:
        case "origin_unmeasured":
            return _origin_unmeasured_finding(health)
        case "evidence_starved":
            pct = round(health.node_failure_rates.get(node or "", 0.0) * 100)
            return (
                f"{where}produced no evidence on {pct}% of samples — the enricher is "
                f"starved (e.g. quota / rate-limit exhausted), not a prompt fault.{reported}"
            )
        case "unscoreable":
            pct = round(health.no_result_count / sent * 100)
            return (
                f"the pipeline produced no extractable answer on {pct}% of samples — "
                "the model's output isn't matching what the grader reads (it ran "
                "successfully, but no parseable label came back)."
            )
        case "holed":
            # Counts, not a percentage: the rate is over cells SENT, and a round cut short sent few.
            never_sent = (
                f", and {health.not_attempted} more were never sent" if health.not_attempted else ""
            )
            return (
                f"{health.hole_count} of the {sent} cells this round measured returned no "
                f"measurement at all — they were attempted and errored{never_sent}. There is "
                "nothing here to optimize against and nothing about the prompt to conclude."
            )
        case "persistent":
            return (
                f"{where}degraded {health.consecutive_degraded_rounds} rounds running — "
                f"likely a persistent pipeline problem.{reported}"
            )
        case "structural" | "structural_untested":
            pct = round(health.structural_count / sent * 100)
            return (
                f"{where}failing structurally on {pct}% of samples — likely a config/schema "
                f"fault, not noise.{reported}"
            )
        case "origin_incomplete":
            return (
                f"the origin scored {_short_of(health)}. "
                "This baseline is what "
                "every later round's lift is read against, so the shortfall is permanent and "
                "silent: overlap lines will quote the surviving cells as though nothing were "
                "missing."
            )
        case "degraded":
            pct = round(health.degraded_rate * 100)
            return (
                f"{where}degraded on {pct}% of samples, {health.structural_count} of them failing "
                f"STRUCTURALLY — under the abort bar, but not noise.{reported}"
            )
        case "transient":
            pct = round(health.degraded_rate * 100)
            return (
                f"{where}degraded on {pct}% of samples, all transient — the numbers are soft but "
                f"usable.{reported}"
            )


def _short_of(health: DegradationHealth) -> str:
    """The cells an origin asked and scored, and every one it did not, by why."""
    short = ", ".join(
        f"{count} {what}"
        for count, what in (
            (health.hole_count, "errored"),
            (health.no_result_count, "answered no label"),
            (health.unscored, "measured but ungraded"),
            (health.not_attempted, "never sent"),
        )
        if count
    )
    return f"{health.scored_cells} of {health.samples + health.not_attempted} cells — {short}"


def health_reading(round_num: int, health: DegradationHealth) -> HealthReading | None:
    """Worded at every read from the stamped facts, so a rewording reaches every closed round."""
    cause = health.cause
    if cause is None:
        return None
    info = HEALTH_CAUSE_INFO[cause]
    who = "Origin" if round_num == 0 else f"Round {round_num}"
    return HealthReading(
        cause=cause,
        title=f"{who}: {info.title}",
        advice=f"{health_finding(health, cause)} {info.remedy}",
    )


def origin_said(origin: OriginReading, health: DegradationHealth) -> Said | None:
    """How round 0 reads as a start, off its stamped reading: the loudest of no reply right, none
    wrong, and its constant-answer floor; *health* counts the cells it scored."""
    floor = origin.constant_floor
    if origin.none_right:
        assert floor is not None, "read none right against the constant answer it reads under"
        return Said(
            key="none_right",
            tone="danger",
            label="Origin: no reply matches the truth",
            detail=f"All {health.scored_cells} replies parse and none matches its truth, where "
            f"answering «{floor.label}» to every cell scores {level_text(floor.floor, 'score')}. "
            "Read one reply beside its truth: one in its matcher's form that never matches points "
            "at the matcher or the truth column. Fix either on a new campaign.",
        )
    if origin.out_of_form:
        return Said(
            key="origin_out_of_form",
            tone="danger",
            label="Origin misses are replies out of form",
            detail=f"{origin.misses_out_of_form} of {origin.misses} misses are replies out of "
            "form: its matcher found no answer where the reply form puts it, so it read a "
            "fallback or nothing. A format failure reads as a skill miss here, and a candidate "
            "that only fixes the form reads as a gain. Read one such reply beside its truth, and "
            "state the form in the origin's prompt on a new campaign.",
        )
    if origin.headroom is False:
        return Said(
            key="origin_no_headroom",
            tone="warn",
            label="Origin has no headroom",
            detail=f"All {health.scored_cells} cells the origin scored are right, so no candidate "
            "can raise fitness on them. Measure harder cells.",
        )
    if floor is None:
        return None
    lift = floor.lift
    collapse = lift.value < 0.0
    verdict = (
        "a candidate is paid for collapsing to that one label."
        if collapse
        else "a candidate collapsing to it scores below the origin."
    )
    return Said(
        key="floor_rewards_collapse" if collapse else "floor_cleared",
        tone="warn" if collapse else "quiet",
        label=f"Origin {'under' if collapse else 'over'} the constant-answer floor",
        value=lift.point,
        sub=lift.band,
        detail=f"Answering «{floor.label}» to every cell scores "
        f"{level_text(floor.floor, 'score')}; on the same cells the origin reads "
        f"{lift.point} against it, so {verdict}",
    )


def _node_failure_rates(results: Sequence[GradedCell]) -> dict[str, float]:
    total = len(results)
    if total <= 0:
        return {}
    counts: dict[str, int] = {}
    for r in results:
        diagnostics = r.facts.pipeline.diagnostics
        statuses = diagnostics.step_statuses
        failed_nodes: set[str] = {n for n, st in statuses.items() if st == "failed"}
        for w in diagnostics.warnings:
            if w.step and _failure_kind(statuses, w) is not None:
                failed_nodes.add(w.step)
        for n in failed_nodes:
            counts[n] = counts.get(n, 0) + 1
    return {n: c / total for n, c in counts.items()}


def _collect_node_warnings(results: Sequence[GradedCell]) -> dict[str, list[str]]:
    seen: dict[str, dict[str, str]] = {}
    for r in results:
        for w in r.facts.pipeline.diagnostics.warnings:
            if w.kind not in ("structural", "transient") or not w.step:
                continue
            by_code = seen.setdefault(w.step, {})
            code = w.code or "unknown"
            if code not in by_code:
                # The step and code are the warning's fields: the sentence is its message alone.
                by_code[code] = (w.message.strip() or code)[:200]
    return {step: list(by_code.values()) for step, by_code in seen.items()}


def _trailing_degraded(prior_healths: Sequence[DegradationHealth]) -> int:
    count = 0
    for h in reversed(prior_healths):
        if h.grade == "unmeasured":
            continue
        if h.grade == "healthy":
            break
        count += 1
    return count


def truth_graded(results: Iterable[GradedCell]) -> list[GradedCell]:
    """The cells an origin is read right or wrong on: scored, against a ground truth."""
    return [r for r in results if r.scored and r.facts.ground_truth]


def compute_round_health(
    *,
    sheet: CellSheet,
    # Oldest to newest: ``_trailing_degraded`` walks it reversed.
    prior_healths: Sequence[DegradationHealth],
    # Cells the walk never sent: they have no row in *sheet*.
    not_attempted: int,
    permanent: bool,
    constant_floor: ConstantFloor | None,
) -> tuple[DegradationHealth, OriginReading | None]:
    """A round's two readings, stamped here alone: its pipeline's health and, on the *permanent*
    origin read of a fitness that reads cells right or wrong, how the origin reads as a start."""
    results = sheet.cells
    structural = transient = no_result = holes = 0
    # An errored cell's grade carries no `unscored`: only a measured row can lack a verdict.
    unscored = sum(1 for r in results if r.grade.unscored is not None)
    structural_nodes: dict[str, int] = {}
    # From the END: `Walk.take` appends the row of the cell that aborts the round before returning.
    last_error = next(
        (msg for r in reversed(results) if r.facts.errored and (msg := r.facts.error or "")),
        None,
    )
    for r in results:
        # Not on a verifier-graded cell, where NO_RESULT is the backend's SHAPE and every row would count.
        if r.facts.predicted == NO_RESULT and not r.facts.verifier_graded:
            no_result += 1
        # A typed non-transport error carries no diagnostics: uncounted, it joins the denominator alone.
        if r.facts.errored:
            holes += 1
            continue
        kind, node = row_failure(r.facts)
        if kind == "structural":
            structural += 1
            if node is not None:
                structural_nodes[node] = structural_nodes.get(node, 0) + 1
        elif kind == "transient":
            transient += 1
    dominant = (
        max(structural_nodes, key=lambda k: structural_nodes[k]) if structural_nodes else None
    )

    # An ``unmeasured`` prior (a probe round, zero samples) is TRANSPARENT: neither clean nor a chain break.
    prior_clean = sum(1 for h in prior_healths if h.grade == "healthy")
    consecutive = 1 + _trailing_degraded(prior_healths) if structural + transient + holes > 0 else 0
    health = _RoundCounts(
        attempted=len(results),
        structural=structural,
        transient=transient,
        no_result=no_result,
        holes=holes,
        not_attempted=not_attempted,
        unscored=unscored,
        prior_clean_rounds=prior_clean,
        consecutive_degraded_rounds=consecutive,
        dominant_node=dominant,
        last_error=last_error,
        node_failure_rates=_node_failure_rates(results),
        node_warnings=_collect_node_warnings(results),
        permanent=permanent,
    ).health()
    if not (permanent and sheet.reads_right):
        return health, None
    scored = [f for r in sheet.scoreable if (f := r.grade.fitness) is not None]
    truth = [f for r in truth_graded(sheet) if (f := r.grade.fitness) is not None]
    wrong = bool(truth) and max(truth) <= 0.0 and not health.no_result_count
    misses = [r for r in truth_graded(sheet) if not r.hit]
    return health, OriginReading(
        constant_floor=constant_floor,
        none_right=wrong and constant_floor is not None and constant_floor.below,
        headroom=sum(scored) / len(scored) < 1.0 if scored else None,
        misses=len(misses),
        misses_out_of_form=sum(1 for r in misses if r.grade.answer_form not in (None, "in_form")),
    )
