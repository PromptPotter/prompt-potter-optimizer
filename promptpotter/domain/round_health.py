from typing import Literal, NamedTuple, get_args

from pydantic import Field

from promptpotter.domain.paired_reading import Estimate
from promptpotter.domain.said import Tone
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.statistics import sign_test_p
from promptpotter.shared.worded import Worded

HealthGrade = Literal["healthy", "degraded", "critical", "unmeasured"]


class HealthGradeInfo(NamedTuple):
    tone: Tone


HEALTH_GRADE_INFO: Worded[HealthGrade, HealthGradeInfo] = Worded(
    {
        "healthy": HealthGradeInfo("success"),
        "degraded": HealthGradeInfo("warn"),
        "critical": HealthGradeInfo("danger"),
        "unmeasured": HealthGradeInfo("quiet"),
    }
)

HealthCause = Literal[
    "origin_unmeasured",
    # The origin measured SOME cells: `origin_unmeasured` is none, `holed` is any round's rate.
    "origin_incomplete",
    "structural",
    "unscoreable",
    "holed",
    # Why most of what `origin_unmeasured`, `origin_incomplete` or `holed` misses holds no grade, though measured:
    # `DegradationHealth.lacking`, never its `cause`.
    "asks_failed",
    "replies_ungraded",
    "terms_absent",
    "evidence_starved",
    "structural_untested",
    "persistent",
    # Over the degraded bar: `degraded` with a structural failure among them, `transient` with none.
    "degraded",
    "transient",
]


class HealthCauseInfo(NamedTuple):
    """``title`` follows the round's name; ``remedy`` names the decisions the surfaces offer."""

    title: str
    remedy: str


HEALTH_CAUSE_INFO: Worded[HealthCause, HealthCauseInfo] = Worded(
    {
        "origin_unmeasured": HealthCauseInfo(
            "not measured",
            "Re-score the origin. If it stops in the same place, read the error on the last cell that "
            "was measured — the cause is upstream of the prompt.",
        ),
        "origin_incomplete": HealthCauseInfo(
            "cells missing",
            "Re-score the origin before spending a round on top of it — errored cells are never served from cache.",
        ),
        "structural": HealthCauseInfo(
            "failing structurally", "Consider aborting and fixing the config before spending more rounds."
        ),
        "unscoreable": HealthCauseInfo(
            "answers cut off or blank",
            "For cut ones, raise the answering node's `max_tokens` or have it reason less. For blank ones that were "
            "not cut, read one reply against the form the prompt asks for.",
        ),
        "holed": HealthCauseInfo(
            "cells returned nothing",
            "Re-measure: errored cells are never served from cache. If they keep failing, the cause "
            "is upstream of the prompt — read the row's error before changing anything.",
        ),
        "asks_failed": HealthCauseInfo(
            "its grader's asks failed",
            "Resuming asks again. A refused key is mended first. A model or route the provider does not serve is the one "
            "written in the grader's part: a fork or a new campaign lays another.",
        ),
        "replies_ungraded": HealthCauseInfo(
            "its grader's replies hold no grade",
            "On a new campaign, have the rubric ask for what its table holds: asking again reads the same reply.",
        ),
        "terms_absent": HealthCauseInfo(
            "its formula names a term the rows lack",
            "Fix the formula, or what should file the term, and re-read the cells, never re-buy them.",
        ),
        "evidence_starved": HealthCauseInfo(
            "an enricher is starved", "Restore the backend (its quota) and re-measure — don't burn rounds chasing it."
        ),
        "structural_untested": HealthCauseInfo(
            "failing structurally, never clean", "Consider aborting and fixing the config before spending more rounds."
        ),
        "persistent": HealthCauseInfo("degraded round after round", "Consider aborting and fixing the config."),
        "degraded": HealthCauseInfo(
            "degraded",
            "Read the node's error before trusting this round's numbers; no action is needed if the "
            "next round comes back clean.",
        ),
        "transient": HealthCauseInfo(
            "degraded by transient failures",
            "No action is needed; if the next round degrades too, read the node's error.",
        ),
    }
)
assert HEALTH_CAUSE_INFO.keys() == set(get_args(HealthCause))


class HealthReading(FrozenModel):
    """A graded cause in words, read off the facts its round stamped (`results_health.py::health_reading`)."""

    cause: HealthCause
    title: str = Field(description="The round and its cause in one line.")
    advice: str = Field(description="What the counts say, then the cause's remedy.")


class ConstantFloor(FrozenModel):
    """The origin read PAIRED against answering one label to every cell, on the cells both scored."""

    label: str = Field(description="The label the constant answer gives: the most common truth.")
    floor: float = Field(description="What the constant answer scores: the share of truths it is.")
    lift: Estimate = Field(description="The origin's mean per-cell fitness minus the floor's score on that cell.")
    below: bool = Field(description="The lift's own verdict (`MeasuredLift.side`) reads the origin under the floor.")


class OriginReading(FrozenModel):
    """How round 0 reads as a start, apart from whether its pipeline ran clean; read on a fitness
    that reads a cell right or wrong alone (`scoring.py::CellSheet.reads_right`)."""

    constant_floor: ConstantFloor | None
    # Every reply parsed, none right, and under the constant answer: the form or the matcher.
    none_right: bool
    # False where every cell it scored is right; `None` where it scored none.
    headroom: bool | None
    # The misses and hits it read against a truth, and those whose reply its matcher read out of form
    # (`Grade.out_of_form`).
    misses: int
    misses_out_of_form: int
    hits: int
    hits_out_of_form: int

    @property
    def out_of_form(self) -> bool:
        """Most of its misses are replies out of form, a larger share than of its hits: the form parts
        misses from hits, a format failure, never a skill one. Hits read out of form alike blame no form."""
        parts = self.hits == 0 or self.misses_out_of_form * self.hits > self.hits_out_of_form * self.misses
        return 2 * self.misses_out_of_form > self.misses and parts

    @property
    def halts(self) -> bool:
        """What a strict origin gate halts on, apart from its pipeline's health: a form its misses fail only where
        they are more than chance leaves (an exact sign test, so six at least). Fewer are said, and halt nothing."""
        return self.none_right or (self.out_of_form and 2 * sign_test_p(self.misses_out_of_form, 0) < 0.05)


class DegradationHealth(FrozenModel):
    """A round's pipeline verdict from what the backend reported; it never stops the run.

    Facts only: its words are read off them, never stamped (`results_health.py::health_reading`)."""

    grade: HealthGrade
    # `None` on `healthy` and on `unmeasured`, a non-origin round that measured nothing.
    cause: HealthCause | None = None
    # Beside a `cause` that counts cells short: what most of them lack, where they were measured.
    lacking: HealthCause | None = None
    samples: int
    structural_count: int
    # Attempted cells that reported nothing (re-run).
    hole_count: int
    # Attempted cells that came back blank: in ``samples``.
    no_result_count: int
    # Reported cut at the token limit, blank or not (`MeasuredCell.cut_off`).
    cut_count: int
    # Panel cells never SENT: no row, and outside ``samples``.
    not_attempted: int
    # Sent and measured, a part a decision reads absent (`CellSheet.lacks`): in ``samples``, no rate.
    unscored: int
    degraded_rate: float
    consecutive_degraded_rounds: int
    prior_clean_rounds: int
    dominant_node: str | None = None
    node_failure_rates: dict[str, float] = Field(default_factory=dict)
    node_warnings: dict[str, list[str]] = Field(default_factory=dict)
    last_error: str | None = None

    @property
    def scored_cells(self) -> int:
        """Sent cells that carry a verdict, a blank reply's miss among them."""
        return self.samples - self.hole_count - self.unscored
