"""What a mint declares (`application/initialization/mint.py`): one seam at every door, an arm's record, an L4
seat and its panel."""

import asyncio
import json
from dataclasses import replace

import pytest
from factories import fact_root, samples
from rules.identity_values import _GEOMETRY, _connector_config
from world import mint_now

from edges.factories import declaration_of, run_holding
from edges.identity_world import _DECL, _INNER_NODES, _account_dataset, _DeclaredLaunch, _minted, _opened
from promptpotter.application.datasets import loaders
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    effective_config,
    load_dataset_campaign_config,
    read_dataset_definition,
    runnable_definition,
)
from promptpotter.application.initialization.mint import CyclePlan, arm_plans, mint, resolve_cycle_plan
from promptpotter.application.inner.tasks import InnerTasks, seat_layer
from promptpotter.application.jobs.launcher.admission import Asked, request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.session import Launch, Session
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import DatasetSplit
from promptpotter.domain.campaign import Arm, Compare, DeterminismClamp, Optimize, run_clamp
from promptpotter.domain.command_payloads import ArmRequest, HeadToHeadRequest
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.draft_edit import OptimizationOverrides
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.l4.cells import Seat
from promptpotter.domain.layer_fold import UNBOUNDED, Layer, fold_layers, rules_of
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, campaign_defaults, resolve_dataset
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.layout import inner_trees_dir
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.shared.errors import ConflictError, PayloadInvalidError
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


def test_every_door_declares_through_one_seam_as_a_delta_over_todays_defaults(declared_launch: _DeclaredLaunch) -> None:
    # A moved code default leaves the minted manifest alone and is named when it moves the origin.
    opened, rows_30, _, door, declared = declared_launch
    assert effective_config(declared.spec).model_dump() == door.model_dump(), (
        "a seat runs another config than the one it declared"
    )
    plan = resolve_cycle_plan(opened, effective_config(declared.spec), declared.purpose, rows_30)
    # The origin panel is a monitor: its size is no part of what a cycle measures.
    for unmeasured in (
        {"optimization": {"budget": {"usd": 9.0, "rounds": 3}}},
        {"display_metric": "composite"},
        {"origin_panel_cells": 5},
    ):
        moved = declaration_of(opened, door.overlaid(Layer("edit", unmeasured)), Optimize())
        assert (
            moved != declared
            and resolve_cycle_plan(opened, effective_config(moved.spec), moved.purpose, rows_30).cycle_id
            == plan.cycle_id
        ), f"{unmeasured} — a key that bounds spend or display only — moved the root id"
    assert not declared.spec.budget.named and declared.spec.run_seed is None, (
        "a declaration restated a budget axis or a seed no layer set"
    )
    armed = declaration_of(opened, door, Compare(arm=Arm(head_to_head_id="h", arm_key="a", replicate=1)))
    twin = declaration_of(opened, door, Compare(arm=Arm(head_to_head_id="h", arm_key="b", replicate=1)))
    assert armed.spec.shared_part() == twin.spec.shared_part(), (
        "two arms of one declaration hold different shared parts"
    )
    arm_plan = resolve_cycle_plan(opened, effective_config(armed.spec), armed.purpose, rows_30)
    assert arm_plan.origin_hash == plan.origin_hash, (
        "an arm and a seat over one dataset, partition and environment read different origins"
    )
    twin_plan = resolve_cycle_plan(opened, effective_config(twin.spec), twin.purpose, rows_30)
    run_ids = {plan.cycle_id, arm_plan.cycle_id, twin_plan.cycle_id}
    assert len(run_ids) == 3, "two arms over one content, or an arm and a seat, share a run id every surface keys on"


def _arming(stores: Stores) -> tuple[Launch, ConfigLayers, list[Sample]]:
    """An arm's session on 35 rows holding 5 out: an arm is judged on its bench, and capo searches 30."""
    rows = samples(35, "TRUE", query="claim ")
    _account_dataset(stores, "arms", rows)
    arming, door = _opened(stores, "arms")
    split = {"dataset_split": {"bench": 5, "demo": 0, "tolerance": 0}}
    return (arming, ConfigLayers((), {**door.model_dump(mode="json", exclude_unset=True), **split}), rows)


def _act(plans: list[CyclePlan]) -> list[Session]:
    """*plans* minted as one act mints a head-to-head's arms, each on its job asked at the door
    (`jobs/launcher/admission.py::request_jobs`), released with the act."""
    stores = plans[0].session.store
    asks = [LaunchAsk(None, None, effective_config(p.spec).optimization.budget, ()) for p in plans]
    registry, holder = JobRegistry.attach(stores.jobs_dir), CampaignLaunch(dataset_name="arms", slot="machine")

    async def minted(openings: Asked) -> list[Session]:
        return [cycle async for cycle in mint(plans, openings=openings)]

    with request_jobs(stores=stores, job_registry=registry, holder=[holder] * len(asks), asks=asks) as openings:
        return asyncio.run(minted(openings))


@pytest.mark.usefixtures("offline")
def test_an_arm_off_its_head_to_heads_record_is_refused_before_it_mints(built_stores: Stores) -> None:
    stores = built_stores
    arming, door_layers, rows = _arming(stores)
    optimizer = door_layers.config(fact_root()).optimization.optimizer

    def arm_of(key: str, budget: Budget, *, h2h: str = "h") -> list[CyclePlan]:
        request = HeadToHeadRequest(
            head_to_head_id=h2h,
            arms=[ArmRequest(arm_key=key, optimization=OptimizationOverrides(optimizer=optimizer))],
            budget=budget,
        )
        return asyncio.run(arm_plans(arming, door_layers, request, rows))

    # No dollar cap: a backend holding its own sends prices no cell before a run.
    _act(arm_of("a", Budget(usd=UNBOUNDED, rounds=2)))
    # An arm declared over another budget never joins its head-to-head, and takes no campaign.
    standing = stores.campaigns.list_campaigns(lifecycle="all")
    with pytest.raises(ConflictError):
        arm_of("b", Budget(usd=UNBOUNDED, rounds=3))
    assert stores.campaigns.list_campaigns(lifecycle="all") == standing, (
        "an arm refused off its head-to-head's record minted a campaign"
    )
    # Two acts on one fresh id each plan off no record: the second to mint is held to the first's
    # record, so one comparison never holds two shared parts.
    early = arm_of("x", Budget(usd=UNBOUNDED, rounds=3), h2h="race")
    _act(arm_of("y", Budget(usd=UNBOUNDED, rounds=2), h2h="race"))
    declared_race = stores.campaigns.load_group("race")
    assert declared_race is not None, "a fresh id's first mint declared no record"
    with pytest.raises(ConflictError):
        _act(early)
    assert stores.campaigns.load_group("race") == declared_race, (
        "an act that planned off no record rewrote the record another act minted under"
    )
    assert [
        campaign.declaration.spec.shared_part()
        for campaign in stores.campaigns.list_campaigns(lifecycle="all")
        if isinstance(p := campaign.declaration.purpose, Compare) and p.arm.head_to_head_id == "race"
    ] == [declared_race.shared], "one comparison holds arms of two shared parts"
    # An act on an id another act's job holds on the book is refused before it pays or mints, never queued behind it.
    standing = stores.campaigns.list_campaigns(lifecycle="all")
    acting = run_holding(stores, standing[0].root_hop)
    stores.campaigns.hold_group("race", acting)
    with pytest.raises(ConflictError, check=lambda e: e.code == "head_to_head_busy"):
        _act(arm_of("z", Budget(usd=UNBOUNDED, rounds=2), h2h="race"))
    assert stores.campaigns.list_campaigns(lifecycle="all") == standing, (
        "an act on a held head-to-head minted a campaign"
    )


@pytest.mark.usefixtures("offline")
def test_a_replicate_is_numbered_at_the_mint_by_its_treatment_across_every_act(built_stores: Stores) -> None:
    # A later act's arm on a standing treatment is its next replicate, on its own seed, and arms of
    # one replicate share theirs (common random numbers).
    stores = built_stores
    arming, door_layers, rows = _arming(stores)

    def act(h2h: str, *arms: tuple[str, OptimizationOverrides]) -> dict[str, Compare]:
        request = HeadToHeadRequest(
            head_to_head_id=h2h,
            arms=[ArmRequest(arm_key=key, optimization=sent) for key, sent in arms],
            budget=Budget(usd=UNBOUNDED, rounds=2),
        )
        minted = _act(asyncio.run(arm_plans(arming, door_layers, request, rows)))
        purposes: dict[str, Compare] = {}
        for cycle in minted:
            campaign = stores.campaigns.load_campaign(cycle.hop.campaign_id)
            assert campaign is not None and isinstance(campaign.declaration.purpose, Compare)
            purposes[campaign.declaration.purpose.arm.arm_key] = campaign.declaration.purpose
        return purposes

    on_potter = OptimizationOverrides(optimizer="potter")
    reps = act("reps", ("p1", on_potter), ("c1", OptimizationOverrides(optimizer="capo")))
    reps |= act("reps", ("p2", on_potter), ("p3", on_potter))
    assert {key: purpose.arm.replicate for key, purpose in reps.items()} == {"p1": 1, "c1": 1, "p2": 2, "p3": 3}, (
        "a later act's arm on a standing treatment was numbered as its first replicate"
    )
    seeded = DeterminismClamp(temperature=0.0, seed=7)
    seeds = {key: run_clamp(seeded, purpose) for key, purpose in reps.items()}
    assert seeds["p1"] != seeds["p2"] != seeds["p3"] != seeds["p1"], (
        "two replicates of one treatment drew one seed, so the evidence reads one draw as two"
    )
    assert seeds["p1"] == seeds["c1"], "two arms of one replicate drew apart"
    # A knob set to its default is no other treatment, so the evidence pools the two arms.
    stated = OptimizationOverrides(optimizer="potter", arm_gate=campaign_defaults()["optimization"]["arm_gate"])
    knob = act("knob", ("k1", on_potter), ("k2", stated))
    assert [knob[key].arm.replicate for key in ("k1", "k2")] == [1, 2], (
        "an arm stating a default knob ran as replicate 1 of a treatment it shares"
    )


def test_an_l4_seat_declares_through_the_door_every_campaign_takes(
    built_stores: Stores, declared_launch: _DeclaredLaunch
) -> None:
    # An arm so declared runs what a campaign minted on that declaration resolves to.
    stores = built_stores
    opened, rows_30, solve, _, _ = declared_launch
    seats = [Seat(kind="seat", id="decl/seed-3", run_seed=3)]
    panel = InnerTasks(inner_benchmark="decl", inner_campaign=_GEOMETRY, inner_nodes=_INNER_NODES, tasks=seats)
    cells, _ = panel.resolve_cells(stores)
    (l4_seat,) = cells.cells
    seat_config = cells.held(l4_seat).campaign.overlaid(seat_layer(l4_seat, [solve]))
    clamp = seat_config.optimization.determinism
    laid = (
        seat_config.sp_budget_origin,
        seat_config.dataset_split,
        seat_config.bench_trigger,
        seat_config.optimization.budget.rounds,
        None if clamp is None else clamp.temperature,
    )
    assert laid == (4, DatasetSplit(bench=20, demo=0, tolerance=2), "every_adoption", 2, 0.0), (
        "a seat ran another geometry than its panel's `inner_campaign` lays"
    )
    for unread in (
        {},
        {**_GEOMETRY, "bench_trigger": "at_end"},
        {**_GEOMETRY, "optimization": {"budget": {"rounds": 1}}},
    ):
        with pytest.raises(PayloadInvalidError):
            InnerTasks(inner_benchmark="decl", inner_campaign=unread, tasks=seats).resolve_cells(stores)
    l4 = declaration_of(opened, seat_config, Optimize())
    assert effective_config(l4.spec).model_dump() == seat_config.model_dump(), (
        "an L4 seat runs another config than the one its seat declared"
    )
    assert l4.spec.run_seed == 3, "an L4 seat's declaration lost the seed its seat names"
    # The seat's inner run opens that ACCOUNT definition inside its inner tree: an inner tree isolates
    # campaign state, never the account's datasets, or a tenant seat refuses every arm.
    stores.campaigns.mint_cycle(owner := CycleHop(campaign_id="outer__000000", cycle_id="cycle_outer"))
    in_tree = inner_tree(stores, (owner,))
    assert resolve_dataset(in_tree, "decl") == resolve_dataset(stores, "decl"), (
        "an inner run resolved its seat's account dataset elsewhere than the panel that seated it"
    )
    assert in_tree.campaigns.campaign_root_dir("c").is_relative_to(inner_trees_dir(stores.shared_root)), (
        "an inner run's campaign state left its inner tree for the account's"
    )
    l4_arm = declaration_of(opened, seat_config, Compare(arm=Arm(head_to_head_id="h4", arm_key="a", replicate=1)))
    planned = resolve_cycle_plan(opened, effective_config(l4_arm.spec), l4_arm.purpose, rows_30)
    (minted,) = mint_now([planned])
    assert (
        cycle_config(stores, stores.campaigns.campaign_cycle(minted.hop)).config.model_dump()
        == effective_config(l4_arm.spec).model_dump()
    ), "an arm runs another config than a campaign declared that way"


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


def test_an_account_dataset_stating_one_axis_of_its_split_reads_the_rest_from_the_defaults(
    built_stores: Stores,
) -> None:
    # An account definition is data no landing edits: one it cannot read loses every run on it.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("bench-only") / DEFINITION_FILE,
        {"pipeline": {"connector": "termnorm"}, "campaign": {"dataset_split": {"bench": 100}}},
    )
    under = campaign_defaults()["dataset_split"]
    dataset = runnable_definition(resolve_dataset(built_stores, "bench-only"))
    assert load_dataset_campaign_config(dataset).dataset_split == DatasetSplit(**{**under, "bench": 100}), (
        "a split stating its bench alone did not read its other axes off `defaults.yaml`"
    )
    # A member's panel restating the bench keeps the tolerance its family's panel lays.
    panel = fold_layers(
        rules_of(InnerTasks),
        [
            Layer("family", {"inner_campaign": _GEOMETRY}),
            Layer("member", {"inner_campaign": {"dataset_split": {"bench": 100}}}),
        ],
    ).document
    seats = [Seat(kind="seat", id="bench-only/seed-0", run_seed=0)]
    # Resolve reads the bank the seat opens on: past its 100-row bench, rows enough for its draws.
    built_stores.tenant_datasets.put_bank(bank := Bank.of(samples(120, "TRUE", query="claim ")))
    built_stores.tenant_datasets.relabel("bench-only", bank.dataset_hash)
    held = InnerTasks(inner_benchmark="bench-only", tasks=seats, inner_nodes=_INNER_NODES, **panel)
    cells, _ = held.resolve_cells(built_stores)
    assert cells.held(cells.cells[0]).campaign.dataset_split == DatasetSplit(
        **{**_GEOMETRY["dataset_split"], "bench": 100}
    ), "a seat lost the tolerance its family's panel lays under a member's bench"


def test_an_inner_treeed_mint_moves_no_account_label(built_stores: Stores, declared_launch: _DeclaredLaunch) -> None:
    # An inner run reads the account's datasets and names none of its banks: the outer's mint does.
    stores = built_stores
    opened, rows_30, _, door, declared = declared_launch
    mint_now([resolve_cycle_plan(opened, effective_config(declared.spec), declared.purpose, rows_30)])
    labelled = stores.tenant_datasets.labels()
    assert "decl" in labelled, "a campaign's mint named no bank"
    stores.campaigns.mint_cycle(owner := CycleHop(campaign_id="outer__000000", cycle_id="cycle_outer"))
    in_tree = inner_tree(stores, (owner,))
    inner_rows = rows_30[:-1]
    inner, _ = _opened(in_tree, "decl", inner_rows)
    inner_declared = declaration_of(inner, door, Optimize())
    inner_plan = resolve_cycle_plan(inner, effective_config(inner_declared.spec), inner_declared.purpose, inner_rows)
    assert inner_plan.declaration.spec.dataset_hash != labelled["decl"], "the inner cut the same bank"
    mint_now([inner_plan])
    assert stores.tenant_datasets.labels() == labelled, (
        "an inner mint moved the account's label off the bank its outer named"
    )
