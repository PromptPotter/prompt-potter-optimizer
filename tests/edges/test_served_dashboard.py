"""The closed series' version (`served_dashboard.py::_serve`, `hierarchy_subtree.py::line_retired`): a poll holding it
is answered off the aggregates held, building none of the series."""

from typing import Any

import pytest
from world import Shared

from promptpotter.application import hierarchy_subtree as hierarchy_subtree_module
from promptpotter.application import served_dashboard as dashboard_module
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain.dashboard_rows import LineArm, ServedRound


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
