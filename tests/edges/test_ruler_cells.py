"""The ruler on a run's cells (`domain/ruler.py`, `store/ruler_store.py`): what a round reads it on."""

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import arm_key, arm_state, cycle_result, election, measurement, round_result, samples, sheet, workspace
from offline_world import Router
from world import Shared, World

from edges.factories import jumping_clock, opened_round
from promptpotter.application.bench.cycle import RoundContext
from promptpotter.application.bench.difficulty import (
    calibrate_delta_ruler,
    judging_ruler,
    level_series_of,
    ruler_clock,
    session_ruler_scope,
)
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.intelligence.rasch import Observation
from promptpotter.application.scoring.formula.compiler import auto_scorer_id
from promptpotter.domain.l4.proxies import inner_cell_facts
from promptpotter.domain.ruler import RulerOwn, RulerReach, RulerScope, ThetaCaveat
from promptpotter.infrastructure.store.ruler_store import RulerStore
from promptpotter.shared.identity import default_identity


def test_one_tenant_ruler_judges_an_arm_only_on_the_rows_it_may_read(tmp_path: Path) -> None:
    # Versioned by its folds. C0 hits a quarter of the bank; its child changed nothing.
    pool40 = samples(40, "t", query="r")
    c0_hits = {s.key for s in pool40 if s.id % 4 == 3}
    race_rows = [(cid, s.key, float(s.key in c0_hits)) for cid in ("c0-address", "child") for s in pool40]
    foreign = [(f"f{arm}", s.key, float((s.id + arm) % 3 != 0)) for arm in range(3) for s in pool40]
    race = [Observation(*row) for row in race_rows]
    store, scope = RulerStore(tmp_path), RulerScope(scorer="acc", dataset="ds")
    opened = store.version()
    arm, stranger = RulerOwn(campaign="arm", since=opened), RulerOwn(campaign="x", since=opened)
    for folded, by, own in ((foreign, "else", None), (foreign, "else", None), (race_rows, "arm", arm)):
        store.fold(scope, folded, campaign=by, own=own)
    assert store.version() == opened + 2, "a re-fold of rows already held ticked the version"
    other = [(f"g{arm}", s.key, float(s.id % 2)) for arm in range(3) for s in pool40]
    store.fold(RulerScope(scorer="acc", dataset="other"), other, campaign="else", own=None)

    def judging(own: RulerOwn | None, judged: set[str]) -> Any:
        reach = RulerReach(version=store.version(), own=own)
        return judging_ruler(store, scope, reach, judged, objective_id="acc", n_min=4)

    outside = calibrate_delta_ruler([Observation(*row) for row in foreign], 4)
    optimizing = judging(None, {"c0-address", "child", "never-measured"})
    assert outside is not None and optimizing.ruler is not None
    assert optimizing.ruler.anchor_id == outside.anchor_id, (
        "the judged arms' rows, or another dataset's, entered the scale that judges them"
    )
    assert optimizing.stamp.excluded == ("c0-address", "child"), "one scale, two stamps"
    foreign_arm = judging(stranger, set())
    assert foreign_arm.ruler is None and foreign_arm.stamp.cold, (
        "an arm read another campaign's rows folded after its head-to-head opened"
    )
    on_race = calibrate_delta_ruler(race, 4)
    compared = judging(arm, set())
    assert on_race is not None and compared.ruler is not None, (
        "an arm's own elections never reached its ruler, so it draws one frozen subset forever"
    )
    assert compared.ruler.anchor_id == on_race.anchor_id and compared.stamp.own == arm
    # Another campaign's identical rows past the freeze are not the arm's: its fold still lands.
    store.fold(scope, foreign, campaign="arm", own=arm)
    assert store.version() == opened + 4, "an arm's rows were dropped as held by a line it never reads"


class _Warm(NamedTuple):
    """One warm round on a graded ruler: the parent hits the easiest 16 of 40 cells, and each
    round's cells must still be the pool's, or the election reads rows the held-out bench never would."""

    drawing: Any
    pool: list[Any]
    sampler: Any
    search: list[Any]

    @property
    def session(self) -> Any:
        return self.drawing.cycle.session

    def drawn_on(self, round_num: int) -> list[int]:
        at = replace(self.drawing, round_num=round_num)
        return [int(s.id) for s in self.sampler.draw(BenchContext(at, self.sampler), self.search).cells]

    def folded(self, arms: str, grade: Callable[[Any], float]) -> None:
        """A fold of every pool cell by eight arms, the round reopened on the lines it now holds."""
        self.session.store.ruler.fold(
            session_ruler_scope(self.session),
            [(f"{arms}{arm}", s.key, grade(s)) for arm in range(8) for s in self.pool],
            campaign="else",
            own=None,
        )
        self.drawing.cycle.difficulty.open_round(self.drawing.cycle.rounds, ruler_clock(self.session))


@pytest.fixture
def warm(offline: Router) -> _Warm:  # ~0.5 s a fact
    graded_pool = samples(40, "TRUE", query="d")
    offline.backend.answers = lambda _prompt, query: int(query.removeprefix("d")) < 16

    async def opened() -> RoundContext:
        async with opened_round(workspace(), offline, graded_pool) as ctx:
            return ctx

    drawing = jumping_clock(opened())
    session = drawing.cycle.session
    made = _Warm(drawing, graded_pool, drawing.cycle.session.optimizer.plan.sampler, list(session.drawn.search))
    made.folded("f", lambda s: 1.0 - (s.id + 0.5) / 40)
    assert drawing.cycle.difficulty.ruler is not None, "guard: the draw under test is the warm one"
    return made


@pytest.mark.usefixtures("optimizing_memory")
def test_a_round_draws_fresh_cells_off_the_pool_whichever_its_parents_ruler(warm: _Warm) -> None:
    rounds_drawn = {n: warm.drawn_on(n) for n in range(1, 11)}
    assert warm.drawn_on(3) == rounds_drawn[3], "a resumed round drew other cells"
    assert len({tuple(sorted(ids)) for ids in rounds_drawn.values()}) == len(rounds_drawn), (
        "a round re-read the cells an earlier round drew"
    )
    assert all(min(ids) < 10 and max(ids) >= 30 for ids in rounds_drawn.values()), (
        "a round's draw narrowed onto one band of the ruler"
    )
    parent_rate = sum(sid < 16 for ids in rounds_drawn.values() for sid in ids) / sum(
        len(ids) for ids in rounds_drawn.values()
    )
    assert parent_rate == pytest.approx(16 / 40, abs=0.08), (
        "the parent reads one rate on its rounds' cells and another on the pool"
    )


class _Traced(NamedTuple):
    closed: Callable[..., Any]
    hits: dict[str, list[float]]
    tenant: RulerStore
    frozen: int
    run: list[Any]


_SCOPE = RulerScope(scorer="acc", dataset="ds")


def _series(tenant: RulerStore, lines: list[Any], own: RulerOwn | None = None) -> list[Any]:
    reach = RulerReach(version=tenant.version(), own=own)
    return level_series_of(tenant, _SCOPE, reach, lines, n_min=4)


@pytest.fixture
def traced() -> _Traced:
    """A run of four rounds on a warm tenant ruler."""
    bank = samples(12, "t")

    def graded(hits: list[float]) -> Any:
        return sheet(measurement(s.id, h, objective=h, sample_key=s.key) for s, h in zip(bank, hits, strict=True))

    def closed(n: int, walked: dict[str, list[float]], pick: str | None, held_on: str) -> Any:
        return round_result(
            n,
            arms=[arm_state(k) for k in walked],
            cells={arm_key(k): graded(h) for k, h in walked.items()},
            election=election(pick and arm_key(pick), adopted=arm_key(held_on)),
        )

    hits = {
        "o": [float(i % 4 == 0) for i in range(12)],
        "a": [float(i % 2 == 0) for i in range(12)],
        "b": [float(i % 6 == 0) for i in range(12)],
    }
    # Graded, never binary: tied δ would pin most cells to the prior.
    tenant = workspace().ruler
    tenant.fold(
        _SCOPE, [(f"f{arm}", s.key, (s.id + 0.5) / 12) for arm in range(8) for s in bank], campaign="else", own=None
    )
    frozen = tenant.version()
    run = [closed(0, {"o": hits["o"]}, "o", "o"), closed(1, {"a": hits["a"], "b": hits["b"]}, "a", "a")]
    for rr in run:
        # After its election, as `DifficultyView.fold` banks a round.
        rows = [(rr.arms[k].config_key, c.key, c.grade.objective) for k, sh in rr.held_rows.cells.items() for c in sh]
        tenant.fold(_SCOPE, rows, campaign="run", own=None)
    run += [closed(2, {"b": hits["b"], "a": hits["a"]}, None, "a")]
    return _Traced(closed, hits, tenant, frozen, run)


def test_every_round_reads_its_standing_parent_on_the_one_scale_its_series_stamps(traced: _Traced) -> None:
    [series] = _series(traced.tenant, [traced.run])
    levels = {rnd: series.level(rnd) for rnd in series.rounds}
    assert series.stamp.version == traced.tenant.version() and series.stamp.excluded == ("a", "o"), (
        "the series read a scale its own parent line moved, or not the run's clock"
    )
    assert all(lv is not None and lv.ruler == series.stamp for lv in levels.values()), (
        "a round's level sat on another scale than the series'"
    )
    assert levels[1] is not None and levels[0] is not None and levels[1].theta > levels[0].theta
    assert levels[1] == levels[2], "a held round read another individual than the parent standing into it"


def test_a_series_reads_one_fit_less_every_lines_parents_and_no_row_past_its_reach(traced: _Traced) -> None:
    # Two scales would let UCB sum across a fork and its parent line; an L4 cell reads its outer
    # cycle's round-0 version plus its own lines.
    t = traced
    fork = [t.run[0], t.closed(1, {"a": t.hits["a"], "b": t.hits["b"]}, "b", "b")]
    for lines, own, excluded in (
        ([t.run, fork], None, ("a", "b", "o")),
        ([t.run], RulerOwn(campaign="run", since=t.frozen), ("a", "o")),
        ([t.run], RulerOwn(campaign="x", since=t.frozen), ()),
    ):
        read = _series(t.tenant, lines, own)
        assert {s.stamp for s in read} == {read[0].stamp} and read[0].stamp.excluded == excluded, (
            f"{len(lines)} line(s) at {own} read their levels on two scales, or past their reach"
        )


def test_a_series_on_no_delta_scale_withholds_its_theta_lift_with_its_caveat(traced: _Traced) -> None:
    lone = workspace(default_identity("lone")).ruler
    lone.fold(_SCOPE, [("f0", s.key, (s.id + 1) / 16) for s in samples(12, "t")], campaign="else", own=None)
    [cold] = _series(lone, [traced.run])
    caveats = {lv.caveat for lv in cold.levels.values() if lv is not None}
    assert cold.stamp.cold and caveats == {ThetaCaveat.COLD_RULER}, (
        "a series on no δ scale read as one that differences"
    )
    ran = [round_result(1), round_result(2)]
    withheld = inner_cell_facts(replace(cycle_result([0.40, 0.55], 0.30, ran), level_series=cold))
    assert withheld.mean_round_delta is None, (
        "a reader asked the stamp, not the series' caveat, and differenced a cold series"
    )
    assert withheld.series_reason is ThetaCaveat.COLD_RULER, "the withheld θ lift lost the caveat its series carries"


async def test_a_resume_after_its_familys_scorer_moved_runs_and_rules_on_the_scorer_its_mint_declared(
    world: World, line: Shared
) -> None:
    # The mint's `scoring` rides its declared patch; the family file is not read for it again.
    hop, scorer = line.made
    minted, adopted = scorer.id, world.adopt(line)
    with adopted.family() as held:
        scoring = held["campaign"]["scoring"]
        scoring["per_sample"] = "em_match(predicted, ground_truth)"
    edited = auto_scorer_id(scoring["per_sample"], scoring.get("per_cell"), judge_instrument=None)
    assert edited != minted, "guard: the family's edit names the scorer the mint declared"
    resumed = await adopted.resume(hop)
    assert resumed.session.scoring.scorer.id == minted, "a resume scored on the family's edited scorer"
    assert session_ruler_scope(resumed.session).scorer == minted, (
        "the resumed round's ruler was read under another scorer than the one its cells were graded by"
    )
