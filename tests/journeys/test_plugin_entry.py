"""An optimizer installed as a distribution of its own (`shared/plugin_registry.py`'s plug point),
judged as each built-in is: the straight entry a check built in its own venv and handed this tier
(`--entry NAME=HOME`, `scripts/gatehouse/optimizer_plugin.py`). Selected by path with its entries
handed; under the default plan no entry is a plugin's, and its facts say so."""

import pytest
from last_green import STRAIGHT
from offline_run import leg_ledger

from journeys.conftest import Legs
from journeys.leg_reads import straight_otherwise


def _handed(legs: Legs) -> list[str]:
    return list(legs.homes.get(STRAIGHT) or pytest.skip("no straight entry was handed (`--entry NAME=HOME`)"))


def test_a_handed_straight_run_grades_its_bench(legs: Legs) -> None:
    wrong = [said for name in _handed(legs) if (said := straight_otherwise(name, legs(name, kind=STRAIGHT)))]
    assert not wrong, "\n".join(wrong)


def test_a_handed_entry_serves_what_its_ledger_and_archive_say(
    legs: Legs, otherwise_than_filed: dict[str, list[str]]
) -> None:
    """Every invariant of a served leg (`served_leg.py::INVARIANTS`), each named where it broke."""
    assert _handed(legs)
    wrong = [f"{rule}: {said}" for rule, found in otherwise_than_filed.items() for said in found]
    assert not wrong, "\n".join(wrong)


def test_a_plugins_proposed_arms_carry_its_own_nodes_source(legs: Legs) -> None:
    """The plug point stamps an arm with the node that made it, `<optimizer>:<node>`: an arm a
    plugin's proposer made under a built-in's source was never its own."""
    for name in _handed(legs):
        sources = {
            variation["node"]
            for record in leg_ledger(legs(name, kind=STRAIGHT))
            if record.get("record_type") == "round_proposed"
            for proposal in record["proposals"]
            for variation in proposal["individual"]["lineage"]["variations"]
        }
        assert any(source.startswith(f"{name}:") for source in sources), (
            f"{name}: no arm carries a source of its own; arms carry {sorted(sources)}"
        )
