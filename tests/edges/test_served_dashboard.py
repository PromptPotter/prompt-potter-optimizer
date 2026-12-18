"""The closed series' version (`served_dashboard.py::_serve`, `hierarchy_subtree.py::line_retired`): a poll holding it
is answered off the aggregates held, building none of the series."""

import asyncio
from typing import Any

import pytest
from factories import ledger_records
from world import Shared, World

from edges.factories import arm_walk
from promptpotter.application import hierarchy_subtree as hierarchy_subtree_module
from promptpotter.application import served_dashboard as dashboard_module
from promptpotter.application.caller import Caller
from promptpotter.application.read_params import CycleDashboardParams
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.application.views.render import answers
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.dashboard_rows import AHEAD_LABELS, LineArm, ServedRound
from promptpotter.domain.phase_acts import ROWS_RAN_LABELS
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord, RoundEnteredRecord
from promptpotter.infrastructure.ledger import CycleEventLog


@pytest.mark.usefixtures("optimizing_memory")
def test_a_poll_holding_its_series_builds_no_closed_round_arm_or_placed_line(
    displaced: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    built: list[str] = []
    serve, place = ServedRound.served, hierarchy_subtree_module._place_lines

    def round_served(self: ServedRound, *args: Any) -> ServedRound:
        built.append("round")
        return serve(self, *args)

    def arm(**fields: Any) -> LineArm:
        built.extend([] if fields["in_flight"] else ["arm"])
        return LineArm(**fields)

    def placed(*args: Any) -> Any:
        built.append("placed")
        return place(*args)

    monkeypatch.setattr(ServedRound, "served", round_served)
    monkeypatch.setattr(dashboard_module, "LineArm", arm)
    monkeypatch.setattr(hierarchy_subtree_module, "_place_lines", placed)
    hop = displaced.made.parent
    with displaced.reading() as stores:
        sent = served_dashboard(stores, hop)
        assert isinstance(sent, ServedDashboard) and sent.rounds and sent.line, "guard: a closed series to hold"
        assert {"round", "arm"} <= set(built), "guard: the spies stand on what a sent series builds"
        built.clear()
        held = served_dashboard(stores, hop, series=sent.series_version)
        assert isinstance(held, ServedDashboard) and held.series_held and not held.rounds
        assert built == [], f"a held series built {sorted(set(built))}"
        apart = {"rounds", "line", "series_held"}
        assert held.model_dump(exclude=apart) == sent.model_dump(exclude=apart), "a held answer read another figure"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_read_at_a_moment_names_every_later_candidate_and_the_head_names_none(world: World, line: Shared) -> None:
    # The head's round 3 is in flight: one arm announced past round 2's close, no round file holds it.
    adopted, (hop, _) = world.adopt(line), line.made
    stores = adopted.stores
    (ledger := CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))).append(RoundEnteredRecord(round=3))
    arm_walk(ledger, [], rnd=3, individual="in-flight")
    records = ledger_records(stores.campaigns.ledger(hop))
    closed_1 = next(at for at, r in enumerate(records) if isinstance(r, RoundClosedRecord) and r.round == 1)
    second_2 = [at for at, r in enumerate(records) if isinstance(r, ArmRecord) and r.round == 2][1]
    head = served_dashboard(stores, hop)
    assert isinstance(head, ServedDashboard) and head.ahead == [], "the head named a candidate ahead of itself"
    assert head.round_axis.unfiled == 3, "guard: the head's round 3 is in flight"
    # Round 1 closed; then round 2 in flight, its first arm walked and its second not yet announced.
    for moment, unfiled in ((closed_1, None), (second_2 - 1, 2)):
        then = served_dashboard(stores, hop, at=moment)
        held = served_dashboard(stores, hop, at=moment, series=getattr(then, "series_version", None))
        assert isinstance(then, ServedDashboard) and isinstance(held, ServedDashboard) and held.series_held
        assert then.round_axis.unfiled == unfiled, f"guard: moment {moment} is not where it was meant"
        measured = {a.address for a in then.line}
        later = [a for a in head.line if a.address not in measured]
        assert {a.reading.arm.round for a in later} == {2, 3}, f"guard: rounds 2 and 3 are past moment {moment}"
        assert [(a.address, a.arm) for a in then.ahead] == [(a.address, a.reading.arm) for a in later], moment
        assert held.ahead == then.ahead, f"a held series at {moment} served another ahead"
    # The terminal door spans the rounds ahead by their least and greatest, in whatever order they come.
    mid = served_dashboard(stores, hop, at=second_2 - 1)
    assert isinstance(mid, ServedDashboard)
    asked = CycleDashboardParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, at=second_2 - 1)
    said = answers.dashboard(asked, mid.model_copy(update={"ahead": mid.ahead[::-1]}), Caller(stores)).human or ""
    assert f"{len(mid.ahead)} {AHEAD_LABELS['ahead']} (rounds 2-3)" in said.splitlines(), said
    # ... and how its last closed round's rows ran, in the served word.
    last = mid.rounds[-1]
    assert last.rows_ran is not None, "guard: round 1's measure filed how its rows ran"
    assert f"round {last.round} rows {ROWS_RAN_LABELS[last.rows_ran]}" in said.splitlines(), said


@pytest.mark.usefixtures("optimizing_memory")
def test_a_round_re_entered_and_closed_with_no_measure_opened_serves_no_rows_ran(world: World, line: Shared) -> None:
    # A `--from 2` rewind enters round 2 anew; its close is filed again with no measure opened since.
    adopted, (hop, _) = world.adopt(line), line.made
    stores = adopted.stores
    before = served_dashboard(stores, hop)
    assert isinstance(before, ServedDashboard) and before.rounds[-1].round == 2, "guard: round 2 closed"
    assert before.rounds[-1].rows_ran is not None, "guard: round 2's measure filed how its rows ran"
    records = ledger_records(stores.campaigns.ledger(hop))
    close = next(r for r in records if isinstance(r, RoundClosedRecord) and r.round == 2)
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    ledger.append(RoundEnteredRecord(round=2, rewound=True))
    ledger.append(close)
    after = served_dashboard(stores, hop)
    assert isinstance(after, ServedDashboard) and after.rounds[-1].round == 2, "guard: round 2 closed again"
    assert after.rounds[-1].rows_ran is None, "a re-run round served the displaced run's rows"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_moment_held_by_its_etag_is_answered_anew_once_the_head_runs_another_round(
    world: World, line: Shared
) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    stores = adopted.stores
    records = ledger_records(stores.campaigns.ledger(hop))
    first = next(at for at, r in enumerate(records) if isinstance(r, RoundClosedRecord) and r.round == 1)
    asked = CycleDashboardParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, at=first)
    etag = asked.validated(Caller(stores)).version
    asyncio.run(adopted.resume(hop, from_round=1))
    fresh = asked.validated(Caller(stores))
    assert fresh.version != etag, "the head ran a round and a moment's ETag stood: a 304 served the old ahead"
    then, head = fresh.build(), served_dashboard(stores, hop)
    assert isinstance(then, ServedDashboard) and isinstance(head, ServedDashboard)
    measured = {a.address for a in then.line}
    assert [a.address for a in then.ahead] == [a.address for a in head.line if a.address not in measured] != []
