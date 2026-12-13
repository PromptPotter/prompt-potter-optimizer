"""What a mint declares (`application/initialization/mint.py`): the config it froze, an L4 panel's one ladder, and
the bank an inner mint names."""

import json
from dataclasses import replace

import pytest
from factories import fact_root, samples
from rules.identity_values import _connector_config
from world import mint_now

from edges.factories import declaration_of
from edges.identity_world import _DECL, _account_dataset, _DeclaredLaunch, _minted, _opened
from promptpotter.application.datasets import loaders
from promptpotter.application.datasets.authored import effective_config, read_dataset_definition, runnable_definition
from promptpotter.application.initialization.mint import resolve_cycle_plan
from promptpotter.application.inner.tasks import InnerTasks
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.shared.identity import default_identity


@pytest.mark.usefixtures("offline")
def test_a_campaign_runs_the_config_it_froze_whatever_its_dataset_file_says_later(built_stores: Stores) -> None:
    stores = built_stores
    definition = stores.tenant_datasets.dataset_dir("fz") / DEFINITION_FILE
    _account_dataset(stores, "fz", samples(4, "TRUE"))
    write_yaml(definition, {**_DECL, "campaign": {"optimization": {"budget": {"rounds": 12}}}})
    at = _minted(stores, "fz").at
    later = _connector_config(optimization={"optimizer": "capo", "budget": {"rounds": 3}})
    write_yaml(definition, {**_DECL, "campaign": later.model_dump(mode="json")})
    ran = cycle_config(stores, at).config
    assert (ran.optimization.optimizer, ran.optimization.budget.rounds) == ("potter", 12), (
        "a campaign ran its dataset file's later config instead of the one it froze"
    )


def test_every_seat_of_a_panel_runs_its_panels_one_measurand_and_one_ladder() -> None:
    # A seat's own discount or patience reaching its inner run reads its lift on another scale.
    # A checkout resolves every tier the panel's seats sit in.
    stores = build_stores(default_identity(), root=fact_root())
    member = read_dataset_definition(resolve_dataset(stores, "promptpotter-self/multistep-gen"))
    assert member is not None and member.panel is not None, "guard"
    trec = {"kind": "seat", "id": "trec-coarse-8b/seed-1", "inner_dataset": "trec-coarse-8b", "run_seed": 1}
    _held_hub_cut(stores, "trec-coarse-8b", 1083)
    panel = {**member.panel, "tasks": [member.panel["tasks"][0], trec]}
    cells, _ = InnerTasks.model_validate(panel).resolve_cells(stores)
    assert len(cells.by_dataset) > 1, "vacuous — the panel spans one benchmark"
    laid = {
        (
            str(cell.campaign.scoring),
            json.dumps(cell.campaign.model_dump(mode="json")["optimization"]["nodes"]["escalation"]),
            json.dumps(cell.optimizer.levers[cell.optimizer.measurement]["scoring"]),
            cell.optimizer.levers["escalation"]["ladder"]["l1_patience"],
        )
        for cell in cells.by_dataset.values()
    }
    assert len(laid) == 1, "a seat's own scoring or stall ladder reached its inner run"
    ((scoring, escalation, named, patience),) = laid
    assert (json.loads(named), json.loads(escalation)["config"]["l1_patience"]) == (scoring, patience), (
        "the outer's levers name another measurand or ladder than the inner runs"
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


def _held_hub_cut(stores: Stores, name: str, rows: int) -> None:
    """*name*'s hub cut held at its published *rows*: resolve reads the bank a seat opens on, and no hub answers."""
    source = runnable_definition(resolve_dataset(stores, name)).source
    assert source is not None, "guard"
    stores.tenant_datasets.record_cut(loaders.cut_identity(source), Bank.of(samples(rows, "x", query="q ")))


def test_an_inner_treeed_mint_moves_no_account_label(built_stores: Stores, declared_launch: _DeclaredLaunch) -> None:
    # An inner run reads the account's datasets and names none of its banks: the outer's mint does.
    stores = built_stores
    opened, rows_30, _, door, declared = declared_launch
    mint_now([resolve_cycle_plan(opened, effective_config(declared.spec, stores.root), declared.purpose, rows_30)])
    labelled = stores.tenant_datasets.labels()
    assert "decl" in labelled, "a campaign's mint named no bank"
    stores.campaigns.mint_cycle(owner := CycleHop(campaign_id="outer__000000", cycle_id="cycle_outer"))
    in_tree = inner_tree(stores, (owner,))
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
