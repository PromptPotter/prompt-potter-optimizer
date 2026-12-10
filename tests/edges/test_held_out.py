"""A noise floor's band and a rescore's bracket (`application/bench/held_out.py::verify_reading`)."""

import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any, NoReturn

import pytest
from factories import ledger_records, samples, workspace
from offline_world import Router

from edges.factories import on_jumping_clock, run_wiring
from edges.scoring_world import _asked, _peer_round
from promptpotter.application.bench import held_out
from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.scoring.search_point_scorer import drive_pass
from promptpotter.application.scoring.walk import WalkOutcome
from promptpotter.domain.bank import Sample
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.phases import WalkEnd
from promptpotter.infrastructure.ledger import CycleEventLog


def cycle_ledger(cycle: Cycle) -> CycleEventLog:
    return CycleEventLog.open(CycleDir(cycle.session.store.campaigns.cycle_dir(cycle.session.hop)))


def _bench_says(body: dict[str, Any]) -> str:
    if "Create overall 15 prompts" in _asked(body):
        return json.dumps(["Solve it GOOD.", "Solve it OK."])
    return "<prompt>Solve it BAD.</prompt>"


# More bench rows than the connector sends at once (`termnorm.py`'s `max_cells_in_flight`), so a
# pause can land on a pass with rows still unsent.
_BENCH_ROWS = 20


_BENCH_BANK = samples(32, "TRUE")


def _bench_solves(prompt: str, sample: Sample) -> bool:
    return "GOOD" in prompt or ("OK" in prompt and sample.id % 2 == 0)


@asynccontextmanager
async def _peer_bench(offline: Router) -> AsyncIterator[Cycle]:
    """The bench's CAPO campaign held open in its run, round 0 closed by run init's door."""
    bench_nodes = {
        "blocks": {"config": {"block_size": 4, "max_blocks": 2}},
        "capo_init": {"config": {"size": 2, "k_max": 0}},
        "mating": {"config": {"offspring": 1}},
        "few_shot": {"config": {"k_max": 0}},
        "survival": {"config": {"size": 2}},
    }
    offline.llm.says = _bench_says
    async with _peer_round(
        workspace(), offline, "capo", bench_nodes, _bench_solves, bank=_BENCH_BANK, bench=_BENCH_ROWS
    ) as ctx:
        yield ctx.cycle


@pytest.mark.usefixtures("optimizing_memory")
@on_jumping_clock
async def test_a_noise_floor_that_scored_cells_and_read_no_band_files_them_unread(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    async with _peer_bench(offline) as bench:
        session, origin_sp = bench.session, bench.points.job(bench.rounds[0].origin.individual)
        replicates: list[int] = []

        async def _second_stops(*args: Any, **kwargs: Any) -> Any:
            driven = await drive_pass(*args, **kwargs)
            replicates.append(len(replicates))
            if len(replicates) > 1:
                # The second replicate's walk ended short of its rows on a client error.
                walk = driven.only
                walk.order = [*walk.order, walk.order[-1]]
                walk.outcome = WalkOutcome(ended_on=WalkEnd.CLIENT_ERROR)
            return driven

        with monkeypatch.context() as patched:
            patched.setattr("promptpotter.application.bench.line.drive_pass", _second_stops)
            band = await held_out.measure_noise_floor(session, origin_sp, 2)
    assert band.verification.cells and band.reading is None, "the scored cells were not kept"
    assert band.state is ReadingState.MEMBER_UNSCOREABLE, "a band read from one replicate"


@pytest.mark.usefixtures("optimizing_memory")
@on_jumping_clock
async def test_a_rescore_that_raises_ends_the_bands_mark_at_its_brackets_exit(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    async with _peer_bench(offline) as bench:
        ledger = cycle_ledger(bench)
        session, origin_sp = bench.session, bench.points.job(bench.rounds[0].origin.individual)

        async def _outage(*_: object, **__: object) -> NoReturn:
            raise RuntimeError("the rescore raised")

        failed_from = ledger.next_offset
        with monkeypatch.context() as patched:
            patched.setattr("promptpotter.application.bench.line.drive_pass", _outage)
            with pytest.raises(RuntimeError):
                await held_out.measure_noise_floor(session, origin_sp, 2)
        state = CycleState()
        state.feed(run_wiring("llm_only"))
        for at, record in enumerate(ledger_records(ledger)):
            if at >= failed_from:
                state.feed(record)
        served = state.dashboard()
        assert served is not None
        assert [(m.state, m.failed_as) for m in served.verification if m.kind == "noise_floor"] == [
            ("failed", ReadingState.PASS_STOPPED)
        ], "a noise floor that raised left its mark running"
