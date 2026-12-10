"""Rules of the δ ruler (`domain/ruler.py`): when it warms, what it withholds, and the cells a round
reads it on."""

from factories import level_series, round_result

from promptpotter.application.bench.difficulty import calibrate_delta_ruler
from promptpotter.application.intelligence.adaptive_queue_mechanism import covered_prefix, stratum_shares
from promptpotter.application.intelligence.rasch import Observation, fit_theta
from promptpotter.application.scoring.round_analysis import compute_round_diagnostics
from promptpotter.domain.bank import Sample
from promptpotter.domain.ruler import ThetaCaveat, anchor_id_of, flat_ruler_id, theta_caveat
from rules.ruler_values import _anchored


def test_a_delta_ruler_warms_only_once_a_second_arm_answers() -> None:
    # Eight samples clear any sample floor, so the arm count is the binding condition.
    arm_a = [Observation("a", str(sid), 1.0 if sid % 3 else 0.0) for sid in range(8)]
    arm_b = [Observation("b", str(sid), 1.0 if sid < 5 else 0.0) for sid in range(8)]
    flat = calibrate_delta_ruler(arm_a, 4)
    assert flat is None, "one arm warmed the ruler: its δ would be read off the arm under test"
    warm = calibrate_delta_ruler(arm_a + arm_b, 4)
    assert warm is not None and warm.calibration_model == "1PL", "a second arm left δ flat"


def test_a_draw_led_by_one_level_still_covers_every_dataset_and_model_of_its_pool() -> None:
    pool = [
        Sample(id=i, query=f"{d}/{m}/{seed}", ground_truth=None, source_pin={"d": d, "m": m})
        for i, (d, m, seed) in enumerate(
            (d, m, seed) for d in ("easy", "hard") for m in ("small", "large") for seed in (0, 1)
        )
    ]
    drawn = covered_prefix(pool, 3)
    for axis in ("d", "m"):
        covered = {s.source_pin[axis] for s in drawn}  # type: ignore[index]
        assert len(covered) == 2, "a draw dropped a dataset or model of its pool"
    assert drawn[0].query == "easy/small/0", "the cover reordered a draw it already covered"


def test_a_theta_off_the_judging_scale_is_withheld_and_its_caveat_names_why() -> None:
    # A child on cells the judging scale does not carry stays off it until its round folds.
    fitted = _anchored({"1": 1.5, "2": -1.25, "3": 0.0})
    child = {sid: float(sid == "7") for sid in ("7", "8", "9")}
    assert fit_theta(child, fitted.entries(), binary=True) is None, "a child read on unlinked cells carried a θ"
    tied = _anchored({"1": 0.0, "2": 0.0, "3": 3.0})
    for scale, read_on, expected in (
        (fitted, ["1", "2", "3"], None),
        (fitted, ["1", "2", "3", "7"], ThetaCaveat.UNMEASURED_DELTA),
        (tied, ["1", "2", "3"], ThetaCaveat.PRIOR_PINNED),
        (None, ["1", "2"], ThetaCaveat.COLD_RULER),
    ):
        served = theta_caveat(scale, read_on, prior_dominated=False)
        assert served is expected, "a state θ was read in is not the caveat it carries"


def test_a_line_read_on_cells_the_scale_lacks_still_differences_its_levels() -> None:
    # Adaptive rows read each arm on its own cells: θ is item-free on one scale, so they difference.
    for caveat, differences in (
        (ThetaCaveat.UNMEASURED_DELTA, True),
        (ThetaCaveat.COLLAPSED_BAND, False),
        (ThetaCaveat.PRIOR_PINNED, False),
    ):
        series = level_series(0.30, [0.31, 0.32, 0.30], caveat=caveat)
        first, last = series.level(0), series.level(3)
        lift = None if first is None or last is None else last.lift_over(first)
        assert (lift is not None) == differences, (
            f"`{caveat}` withheld a level it only footnotes, or read one it withholds"
        )


def test_a_round_whose_band_collapsed_withholds_its_own_level_alone() -> None:
    series = level_series(0.30, [0.31, 0.32, 0.30])
    collapsed = series.levels[2]
    assert collapsed is not None
    levels = {**series.levels, 2: collapsed.model_copy(update={"caveat": ThetaCaveat.COLLAPSED_BAND})}
    line = series.model_copy(update={"levels": levels})
    read = [rnd for rnd in line.rounds if line.level(rnd) is not None]
    assert read == [0, 1, 3], "one round's collapsed band withheld another round's level"


def test_a_ruler_id_names_its_delta_never_key_order_and_a_cold_one_names_its_objective() -> None:
    fitted = _anchored({"1": 1.5, "2": -1.25, "3": 0.0})
    assert fitted.anchor_id == anchor_id_of({"3": 0.0, "2": -1.25, "1": 1.5}, 0.0, 2.0, "1PL")
    assert fitted.anchor_id != anchor_id_of({"1": 1.5, "2": -1.2500001, "3": 0.0}, 0.0, 2.0, "1PL")
    assert flat_ruler_id("acc") != flat_ruler_id("acc_minus_latency")


def test_a_stratum_short_of_its_share_hands_the_rest_on_and_an_empty_one_takes_nothing() -> None:
    assert stratum_shares([2, 10, 10], 9) == [2, 4, 3]
    assert stratum_shares([0, 5], 4) == [0, 4]
    assert stratum_shares([1, 1], 5) == [1, 1]
    assert stratum_shares([30], 20) == [20]


def test_a_round_no_cell_ran_reports_no_error_rate() -> None:
    for scored, rate in ((0, None), (2, 0.0)):
        report = compute_round_diagnostics(round_result(1, candidates_scored=scored), None)
        assert report.error_rate == rate and report.warning_rate == rate, (
            f"{scored} arms scored reported error_rate {report.error_rate}, not {rate}"
        )
