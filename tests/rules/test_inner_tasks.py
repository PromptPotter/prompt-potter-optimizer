"""Rules of an L4 panel's seats (`application/inner/tasks.py`): what it seats, levers and pins."""

from typing import Any

import pytest
from factories import fact_root, inner_cells

from promptpotter.application.datasets.authored import read_dataset_definition
from promptpotter.application.datasets.loaders import samples_from_dicts
from promptpotter.application.inner.tasks import InnerTasks, ResolvedInnerPanel
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import DatasetSplit, partition_bank
from promptpotter.domain.l4.cells import cell_key
from promptpotter.domain.layer_fold import Folded
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import running_only
from promptpotter.infrastructure.store.dataset_access import resolve_dataset
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.identity import default_identity
from rules.identity_values import _GEOMETRY


def test_l4s_outer_escalation_nodes_are_levers() -> None:
    # L4's outer graph: the escalation nodes walk nowhere, LEVI's seed walks its phase.
    l4_graph = running_only(parse_pipeline_response(inner_cells("potter", "levi").pipeline()), exclude=[])
    escalations = {"l2_context", "l3_plan", "levi_seed"}
    assert escalations <= set(l4_graph.node_config_schema(steer_bound=False, laid=Folded())), (
        "an outer node the inner run fires is no lever"
    )


def test_a_panel_seats_no_outer_dataset_so_no_inner_run_spawns() -> None:
    # L4's one depth door (no spawn checks a depth): a seat on an outer dataset would run its
    # inner campaign on a connector that spawns.
    stores = build_stores(default_identity(), root=fact_root())
    run = read_dataset_definition(resolve_dataset(stores, "promptpotter-self/run"))
    assert run is not None and run.panel is not None, "guard"
    nested = {"kind": "seat", "id": "nested", "inner_dataset": "promptpotter-self/e2e"}
    with pytest.raises(PayloadInvalidError) as refused:
        InnerTasks.model_validate({**run.panel, "tasks": [nested]}).resolve_cells(stores)
    assert refused.value.code == "pipeline_config_invalid", "a nested L4 seat resolved"


def test_an_l4_pool_seats_a_held_out_environment_out_of_the_pin() -> None:
    # So the cell replays once searched, and a pool's zero split cannot draw it by mistake.
    task = {"kind": "seat", "id": "gsm_hard/8b", "inner_dataset": "gsm_hard", "inner_model": "m"}
    other = {**task, "id": "hotpotqa/8b", "inner_dataset": "hotpotqa"}
    seats = {"inner_benchmark": "gsm_hard", "inner_campaign": _GEOMETRY}

    def rows(*tasks: dict[str, Any]) -> list[Sample]:
        panel = ResolvedInnerPanel(inner_panel=InnerTasks.model_validate({**seats, "tasks": tasks}))
        return samples_from_dicts(panel.samples({task["id"]: "i", other["id"]: "j"}))

    seated, drawn = rows({**task, "held_out": True}, other)
    searched, _ = rows(task, other)
    assert seated.held_out and not searched.held_out, "a held-out environment was searched"
    content = {k: v for k, v in task.items() if k != "id"}
    assert seated.source_pin == {**content, "instrument": "i"} and seated.key == searched.key, (
        "the seat entered the pin, so the held-out cell never replays once searched"
    )
    # A seat's id is its label in the panel: renamed, its banked cells still replay.
    renamed = {**task, "id": "gsm_hard/renamed"}
    relabelled = ResolvedInnerPanel(inner_panel=InnerTasks.model_validate({**seats, "tasks": [renamed, other]}))
    moved, _ = samples_from_dicts(relabelled.samples({renamed["id"]: "i", other["id"]: "j"}))
    assert moved.key == searched.key, "renaming a seat moved its cell key"
    environments = partition_bank([seated, drawn], DatasetSplit(bench=0, demo=0, tolerance=0), seed=0)
    assert (environments.search, environments.bench) == ((drawn,), (seated,)), (
        "a held-out environment was drawn for the search"
    )


def test_a_cells_key_moves_with_its_inner_matchers_revision_and_is_byte_equal_without_one() -> None:
    # A cell's answer is its inner run's outcome, graded once: under another contract it is another cell.
    # The first literal is the key as it read at d1526bc71, before a key named a revision.
    for revisions, key in (({}, "42403582fd142b21"), ({"em_match": 2}, "5aeaef7fe47938fe")):
        assert cell_key("root", 4, "t", revisions) == key, f"a seat whose inner formula holds {revisions}"
    assert cell_key("root", 4, "t", {"em_match": 3}) != cell_key("root", 4, "t", {"em_match": 2})
