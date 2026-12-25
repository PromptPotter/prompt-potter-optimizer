"""What a mint declares (`application/initialization/mint.py`): the config it froze, an L4 panel's one ladder, and
the bank an inner mint names."""

import json
from dataclasses import replace

import pytest
from factories import fact_root
from world import mint_now

from edges.factories import declaration_of
from edges.identity_world import _DeclaredLaunch, _opened
from promptpotter.application.datasets.authored import effective_config, read_dataset_definition
from promptpotter.application.initialization.mint import resolve_cycle_plan
from promptpotter.application.inner.tasks import InnerTasks
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.infrastructure.store.dataset_access import resolve_dataset
from promptpotter.infrastructure.store.io import make_workspace
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.shared.identity import default_identity


def test_every_seat_of_a_panel_runs_its_panels_one_ladder() -> None:
    # A seat's own patience reaching its inner run reads its lift on another scale.
    # A checkout resolves every tier the panel's seats sit in.
    stores = build_stores(default_identity(), root=fact_root())
    member = read_dataset_definition(resolve_dataset(stores.dataset_roots, "promptpotter-self/screen"))
    assert member is not None and member.panel is not None, "guard"
    cells, _ = InnerTasks.model_validate(member.panel).resolve_cells(stores)
    assert len(cells.by_dataset) > 1, "vacuous — the panel spans one benchmark"
    laid = {
        (
            json.dumps(cell.campaign.model_dump(mode="json")["optimization"]["nodes"]["escalation"]),
            cell.optimizer.levers["escalation"]["ladder"]["l1_patience"],
        )
        for cell in cells.by_dataset.values()
    }
    assert len(laid) == 1, "a seat's own stall ladder reached its inner run"
    ((escalation, patience),) = laid
    assert json.loads(escalation)["config"]["l1_patience"] == patience, (
        "the outer's levers name another ladder than the inner runs"
    )
    some, cell = next(iter(cells.by_dataset.items()))
    levers = cell.optimizer.levers
    split = replace(
        cell,
        optimizer=replace(
            cell.optimizer, levers={**levers, "escalation": {**levers["escalation"], "ladder": {"l1": 5}}}
        ),
    )
    with pytest.raises(ValueError):
        _ = replace(cells, by_dataset={**cells.by_dataset, some: split}).owners


def test_an_inner_treeed_mint_moves_no_account_label(built_stores: Stores, declared_launch: _DeclaredLaunch) -> None:
    # An inner run reads the account's datasets and names none of its banks: the outer's mint does.
    stores = built_stores
    opened, rows_30, _, door, declared = declared_launch
    mint_now([resolve_cycle_plan(opened, effective_config(declared.spec, stores.root), declared.purpose, rows_30)])
    labelled = stores.tenant_datasets.labels()
    assert "decl" in labelled, "a campaign's mint named no bank"
    stores.campaigns.mint_cycle(owner := CycleHop(campaign_id="outer__000000", cycle_id="cycle_outer"))
    in_tree = inner_tree(stores, (owner,))
    make_workspace(in_tree.base_dir)
    inner_rows = rows_30[:-1]
    inner, _ = _opened(in_tree, "decl", inner_rows)
    inner_declared = declaration_of(inner, door, Optimize())
    inner_plan = resolve_cycle_plan(
        inner, effective_config(inner_declared.spec, stores.root), inner_declared.purpose, inner_rows
    )
    assert inner_plan.declaration.spec.dataset_hash != labelled["decl"], "the inner cut the same bank"
    mint_now([inner_plan])
    assert stores.tenant_datasets.labels() == labelled, (
        "an inner mint moved the account's label off the bank its outer named"
    )
