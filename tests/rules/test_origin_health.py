"""Rules of an origin's health (`domain/results_health.py`): what the gate reads of its misses."""

from factories import measurement, measurements, scorer_of, sheet

from promptpotter.application.scoring.paired import origin_floor
from promptpotter.domain.results_health import compute_round_health, origin_said
from promptpotter.domain.round_health import DegradationHealth, OriginReading
from promptpotter.domain.scoring import NO_RESULT


def _origin_health(
    said: list[str], truths: list[str], permanent: bool = True
) -> tuple[DegradationHealth, OriginReading | None]:
    """A cell that said nothing errored; each was asked in text."""
    read = scorer_of().sheet(
        measurement(
            i,
            None,
            predicted=p,
            ground_truth=t,
            error_category=None if p else "SERVER",
            pipeline_data={"reply_slot": ""},
        ).facts
        for i, (p, t) in enumerate(zip(said, truths, strict=True))
    )
    return compute_round_health(
        sheet=read,
        prior_healths=[],
        not_attempted=0,
        permanent=permanent,
        constant_floor=origin_floor(read) if permanent else None,
    )


def test_an_origin_no_reply_of_which_matches_reads_none_right_and_a_hard_one_does_not() -> None:
    truths, form = ["TRUE"] * 38 + ["FALSE"] * 2, "**{'ok': 1}**"
    for said, against, grade, cause, none_right in (
        ([form] * 40, truths, "healthy", None, True),
        # A cell that errored is no reply: the ones that came back still all miss.
        (["", *[form] * 39], truths, "degraded", "origin_incomplete", True),
        ([form] * 40, ["TRUE", "FALSE"] * 20, "healthy", None, True),
        (["TRUE", *[form] * 39], truths, "healthy", None, False),
        (truths, truths, "healthy", None, False),
        (["FALSE"] * 40, truths, "healthy", None, False),
        # Replies no label parsed from, all of them or one.
        ([NO_RESULT] * 40, truths, "critical", "unscoreable", False),
        ([NO_RESULT, *[form] * 39], truths, "degraded", "origin_incomplete", False),
        # Four wrong cells the constant answer gets right cannot separate the two, though the
        # bracket on their difference clears zero; six can. A label per cell has no constant answer.
        ([form] * 5, ["TRUE"] * 4 + ["FALSE"], "healthy", None, False),
        ([form] * 7, ["TRUE"] * 6 + ["FALSE"], "healthy", None, True),
        ([form] * 40, [f"t{i}" for i in range(40)], "healthy", None, False),
    ):
        health, start = _origin_health(said, against)
        read = (health.grade, health.cause, start is not None and start.none_right)
        assert read == (grade, cause, none_right), f"{said[:2]} x{len(said)} against {against[:2]}"
    later, start = _origin_health([form] * 40, truths, permanent=False)
    assert (later.grade, start) == ("healthy", None), "a later round is read as the origin"


def test_a_later_round_counts_an_origin_clean_only_where_its_pipeline_ran_clean() -> None:
    truths, form = ["TRUE"] * 38 + ["FALSE"] * 2, "**{'ok': 1}**"
    for said, clean in (([form] * 40, 1), (["", "", *[form] * 38], 0)):
        origin, start = _origin_health(said, truths)
        assert start is not None and start.none_right, "the replies it scored all miss"
        later, _ = compute_round_health(
            sheet=sheet(measurements([0.0] * 40)),
            prior_healths=[origin],
            not_attempted=0,
            permanent=False,
            constant_floor=None,
        )
        assert later.prior_clean_rounds == clean, f"{said.count('')} errored cells read clean"


def test_an_origin_whose_misses_are_mostly_out_of_form_says_so() -> None:
    truths, bold = ["TRUE"] * 20 + ["FALSE"] * 20, ["**TRUE**"] * 20
    for hits, misses, halts in (
        (bold, ["TRUE"] * 20, True),
        (bold, bold, False),
        (bold, ["TRUE"] * 10 + ["**TRUE**"] * 10, False),
        # Hits read out of form alike: the form parts no miss from a hit.
        (["TRUE"] * 20, ["TRUE"] * 20, False),
        (["TRUE"] * 5 + bold[5:], ["TRUE"] * 20, True),
    ):
        health, start = _origin_health(hits + misses, truths)
        assert start is not None and start.halts is halts, f"{misses[0]!r}: halts {not halts}"
        said = origin_said(start, health)
        detail = "" if said is None or said.key != "origin_out_of_form" else said.detail or ""
        assert bool(detail) is halts, f"{misses[0]!r}: said {said}"
        assert not halts or "20 of 20 misses" in detail, detail
