"""Elimination on a cut fixture or a refused endpoint (`application/optimizers/race.py::PoBBCheck`)."""

from collections.abc import Callable
from typing import Any, NamedTuple

import httpx
import pytest
from factories import measurement, measurements, pobb_knobs, samples, scorer_of, sheet, workspace
from offline_world import Router

from edges.factories import on_jumping_clock, opened_round
from promptpotter.application import optimizer_contract as node_contract
from promptpotter.application.optimizers.race import PoBBCheck, PoBBKnobs
from promptpotter.domain.arms import Cut, Refused
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.scoring import CellSheet


def _charged_by_length() -> tuple[CellSheet, CellSheet]:
    # A length-priced composite: 14 verdicts won and one lost; every tie is the longer answer's loss.
    scorer = scorer_of("label_match(predicted, ground_truth)", "fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))")

    def walked(hits: set[int], tokens: int) -> CellSheet:
        steps = {"step_tokens": {"solve": {"input": tokens, "output": 0}}}
        return scorer.sheet(
            measurement(
                sid,
                None,
                query=f"q{sid}",
                predicted="a" if sid in hits else "b",
                ground_truth="a",
                error=None,
                pipeline_data=steps,
            ).facts
            for sid in range(34)
        )

    return walked(set(range(17)), 2768), walked(set(range(14, 18)), 692)


class _Trailing(NamedTuple):
    cfg: PoBBKnobs
    parent: ArmKey
    behind_perfect_prior: Callable[..., Any]


@pytest.fixture
def trailing() -> _Trailing:
    """An ε ramping in from its floor, and an arm read behind a perfect prior."""
    # The depths come from `fit_theta`'s dispersion rule.
    cfg = pobb_knobs(epsilon=0.30, epsilon_floor=0.15)
    parent = ArmKey("parent")

    def behind_perfect_prior(n: int, misses: int) -> Any:
        check = PoBBCheck(cfg, n_min=6, ruler=None, parent=parent, admission=None)
        field = {
            ArmKey("winner"): sheet(measurements([1.0] * n)),
            parent: sheet(measurements([1.0] * 28)),
            ArmKey("arm"): sheet(measurements([0.0] * misses + [1.0] * (n - misses))),
        }
        return check.check(field, dict.fromkeys([ArmKey("winner"), ArmKey("arm")], 28)).get(ArmKey("arm"))

    return _Trailing(cfg, parent, behind_perfect_prior)


def test_epsilon_ramps_in_from_its_floor(trailing: _Trailing) -> None:
    cfg, parent, _ = trailing
    graded = PoBBCheck(cfg, n_min=6, ruler=None, parent=parent, admission=None)
    for n, epsilon in ((6, 0.15), (9, 0.225), *((n, 0.30) for n in range(12, 29))):
        assert graded.epsilon_at(n) == pytest.approx(epsilon), f"ε at {n} cells"
    flat = PoBBCheck(pobb_knobs(epsilon=0.30, epsilon_floor=0.30), n_min=6, ruler=None, parent=parent, admission=None)
    assert flat.epsilon_at(6) == pytest.approx(0.30), "a floor at ε does not ramp"
    shipped = PoBBCheck(pobb_knobs(), n_min=6, ruler=None, parent=parent, admission=None)
    assert shipped.epsilon_at(shipped.n_min) == pytest.approx(shipped.epsilon), (
        "the manifest sits floor and ε on the same value, so an untouched campaign never grades"
    )


def test_an_arm_behind_a_perfect_prior_is_cut_on_the_epsilon_that_fired(trailing: _Trailing) -> None:
    behind_perfect_prior = trailing.behind_perfect_prior
    # The field shares one fit, so a single adverse cell leaves the arm a share above the ramp.
    assert behind_perfect_prior(6, 1) is None and behind_perfect_prior(9, 1) is None, "one adverse cell was cut"
    cut = behind_perfect_prior(9, 2)
    assert cut is not None and cut.check_result["epsilon"] == pytest.approx(0.225), (
        "the decision archives the bar that FIRED, never the configured ε"
    )
    late = behind_perfect_prior(26, 4)
    assert late is not None and late.outcome == "eliminated"
    assert late.check_result["epsilon"] == pytest.approx(0.30)


def test_an_arm_is_never_cut_on_cells_its_rival_never_sat(trailing: _Trailing) -> None:
    _, parent, _ = trailing
    unpaired = PoBBCheck(pobb_knobs(epsilon=0.05), n_min=4, ruler=None, parent=parent, admission=None)
    field = {
        ArmKey("lucky_leader"): sheet(measurements([1.0] * 8, sample_ids=list(range(8)))),
        parent: sheet(measurements([0.0] * 20)),
        ArmKey("challenger"): sheet(measurements([0.0] * 5, sample_ids=[9, 12, 13, 14, 8])),
    }
    assert not unpaired.check(field, {ArmKey("challenger"): 28}), "an arm was cut on cells its rival never sat"


def test_a_cost_terms_tie_breaks_never_pin_p_best_at_a_coin(trailing: _Trailing) -> None:
    cfg, parent, _ = trailing
    longer, terse_parent = _charged_by_length()
    standings: list[node_contract.RaceSnapshot] = []
    charged = PoBBCheck(cfg, n_min=6, ruler=None, parent=parent, admission=None, on_snapshot=standings.append)
    charged.check({parent: terse_parent, ArmKey("l"): longer}, {ArmKey("l"): 28})
    assert standings[-1].p_best > 0.5, "a cost term's tie-breaks pinned p_best at a coin"


def test_one_label_on_an_n_min_prefix_read_against_no_parent_cuts_no_arm(trailing: _Trailing) -> None:
    _, parent, _ = trailing
    unpaired_check = PoBBCheck(pobb_knobs(), n_min=6, ruler=None, parent=parent, admission=None)
    constant = measurements([1.0, 0.0, 0.0, 1.0, 0.0, 0.0])
    assert not unpaired_check.check({ArmKey("c"): sheet(constant)}, {ArmKey("c"): 28}), (
        "one label on an n_min prefix, read against no parent, cut an arm the panel never judged"
    )


@on_jumping_clock
async def test_a_rung_the_endpoint_refuses_reads_refused_on_its_arm_never_broken(offline: Router) -> None:
    said = {"detail": "Unsupported value: 'reasoning_effort' does not support 'high' here."}
    offline.backend.faults["/matches"] = [httpx.Response(400, json=said) for _ in range(12)]
    async with opened_round(workspace(), offline, samples(12, "TRUE"), optimization={"origin_gate": "off"}) as opened:
        origin = opened.cycle.rounds[0]
    arm = origin.origin
    assert isinstance(arm, Cut) and arm.reason == Refused(parameter="reasoning_effort"), (
        f"a refused rung read {arm.state} {getattr(arm, 'reason', None)}, not REFUSED"
    )
    (reading,) = origin.arm_readings()
    assert (reading.end, reading.refused_parameter) == ("refused", "reasoning_effort"), (
        "the served arm does not say REFUSED or name the parameter"
    )
