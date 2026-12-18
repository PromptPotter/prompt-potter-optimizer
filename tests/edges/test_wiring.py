"""A resume over what moved (`application/initialization/wiring.py`): a moved origin, card, panel or connector."""

import asyncio
import json
import sys
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import fact_root, fake_connector, inner_cells
from offline_world import Router
from world import World, mint_now

from edges.factories import seat_definitions, spend_book
from edges.identity_world import _DECL, _MODELS, _account_dataset, _DeclaredLaunch, _MintedRoot, _opened
from promptpotter.application.bench.line import cycle_bench
from promptpotter.application.datasets import authored
from promptpotter.application.datasets.authored import effective_config
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.initialization import wiring
from promptpotter.application.initialization.mint import ConfigDriftError, resolve_cycle_plan, resolve_resume
from promptpotter.application.initialization.wiring import JUDGE_INSTRUMENT_KEY, declare_run_wiring
from promptpotter.application.inner import spawn
from promptpotter.application.inner.spawn import inner_campaign_id
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import campaign_admits, cycle_config, defaults_drift, resolved
from promptpotter.application.session import InnerSpawnContext, Session
from promptpotter.connectors.dbllmbench import DbllmbenchPanel
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import PassRefusal
from promptpotter.domain.campaign import Campaign, CampaignCycle, CampaignRefusedError, Optimize
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.cycle_state import DASHBOARD, RESOLVED_RUN
from promptpotter.domain.l4.cells import PinnedCell
from promptpotter.domain.records.run_wiring import BackendRevision
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.capabilities import refresh_model_capabilities
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.session_pointer import read_active_pointer
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import CellUnscoreableError, ConflictError


def test_a_minted_campaign_holds_its_declaration_and_no_drifted_origin_remints_it(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # Its banked rounds stand on the origin it holds; a resume past the mint moves no launch.
    stores, (opened, campaign) = built_stores, minted_root
    assert campaign.declaration == declared_launch.declared, "the manifest holds another declaration than the door made"
    manifest_path = CampaignLayout(stores.campaigns.campaign_root_dir(campaign.campaign_id)).manifest
    manifest = manifest_path.read_bytes()
    with pytest.raises(ConflictError):
        stores.campaigns.create_campaign(campaign.model_copy(update={"root_content_hash": "drift"}))
    assert manifest_path.read_bytes() == manifest, (
        "a drifted origin re-minted over the campaign its banked rounds stand on"
    )
    pointed = read_active_pointer(stores.base_dir)
    resolve_resume(opened, campaign, declared_launch.rows_30)
    assert read_active_pointer(stores.base_dir) == pointed, (
        "a resume moved the latest launch before its run held the cycle"
    )


def test_a_resume_over_moved_defaults_names_each_laid_leaf_that_moved_and_reads_an_unfiled_mint_unknown(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot, monkeypatch: pytest.MonkeyPatch
) -> None:
    # What it runs under says so on the record every launch writes: a warning, never a refusal.
    stores, declared = built_stores, declared_launch.declared
    opened, held = minted_root
    CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held.root_hop)))
    budget = effective_config(declared.spec).optimization.budget
    running = select_optimizer(effective_config(declared.spec).optimization, fact_root())
    runs_under = running.treatment(
        campaign_admits(effective_config(declared.spec), opened.pipeline_read.declared_schema()), stores.block_packs
    )
    assert defaults_drift(stores, held, running=runs_under) is None, "a resume on unmoved defaults drifted"
    # The optimizer's defaults are its whole treatment: a part moved under one declaration is named.
    reshipped = held.model_copy(update={"treatment": held.treatment.model_copy(update={"manifest": "older"})})
    by_part = defaults_drift(stores, reshipped, running=runs_under)
    assert by_part is not None and by_part.moved() == ["manifest"], "a moved manifest drifted nothing, or blamed more"
    moved = authored.defaults_config().model_dump(mode="json")
    moved["optimization"]["elimination_n_min"] = 9
    monkeypatch.setattr(authored, "defaults_config", lambda: CampaignConfig.model_validate(moved))
    drift = defaults_drift(stores, held, running=runs_under)
    assert drift is not None and drift.moved() == ["optimization.elimination_n_min: 6 → 9"], (
        "a moved default-laid knob drifted nothing, or named another leaf than the one that moved"
    )
    declare_run_wiring(opened, budget)
    served = stores.campaigns.read(held.root_hop, DASHBOARD)
    assert served is not None and served.defaults_drift == drift, "a launch past a moved default served no drift"
    resolve_resume(opened, held, declared_launch.rows_30)  # the origin unmoved: it warns, and resumes
    # A mint that filed no value (a line older than the step): the resume reads unknown, never unmoved.
    filed = stores.campaigns.read(held.root_hop, RESOLVED_RUN)
    assert filed is not None and filed.default_laid is not None, "the mint filed no laid default"
    stores.campaigns.append(held.root_hop, filed.model_copy(update={"default_laid": None}))
    monkeypatch.undo()
    unknown = defaults_drift(stores, held, running=runs_under)
    assert unknown is not None and unknown.bench is None and "unknown" in unknown.moved()[0], (
        "a resume onto defaults nobody filed read them unmoved"
    )
    opened.record_resolved_run()
    carried = stores.campaigns.read(held.root_hop, RESOLVED_RUN)
    assert carried is not None and carried.default_laid is None, "a later launch filed today's defaults as the mint's"


def test_a_resume_whose_origin_moved_refuses_naming_what_moved(
    declared_launch: _DeclaredLaunch, minted_root: _MintedRoot, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A row is what moved under the resume and the leaves its refusal names: never an origin other
    # than its rounds stand on. The candidates a ranker reads beside the bank's answers are origin
    # content too; the origin hashes what it sends alone, so only the drawn record sees a moved grader.
    opened, held_campaign = minted_root
    rows_30, last = declared_launch.rows_30, opened.pipeline_read.declared_schema().active_steps[-1]
    real = wiring.identity_layer

    def regraded(*args: Any, **kwargs: Any) -> dict[str, dict[str, Any]]:
        out = real(*args, **kwargs)
        out.setdefault(last, {})[JUDGE_INSTRUMENT_KEY] = "moved"
        return out

    def refused(at: Session, rows: list[Sample]) -> dict[str, Any]:
        with pytest.raises(ConfigDriftError) as drift:
            resolve_resume(at, held_campaign, rows)
        return drift.value.details

    refused(replace(opened, bank=Bank.of(rows_30[:-1])), rows_30[:-1])
    refused(replace(opened, answer_terms=("an unlisted label",)), rows_30)
    with monkeypatch.context() as moved:
        moved.setattr(wiring, "identity_layer", regraded)
        assert refused(opened, rows_30)["identity_moved"] == [f"{last}.{JUDGE_INSTRUMENT_KEY}"], (
            "a resume under another grader than its cells were graded by ran, or named another leaf"
        )
    ran = BackendRevision(expected="r1", reported="r1", unread=None)
    declare_run_wiring(
        replace(opened, backend_revision=ran), effective_config(declared_launch.declared.spec).optimization.budget
    )
    bumped = replace(opened, backend_revision=ran.model_copy(update={"reported": "r2"}))
    assert refused(bumped, rows_30)["backend_revision_moved"], (
        "a resume on a backend that moved its revision under an unmoved origin ran"
    )


async def test_a_resume_past_a_moved_card_refuses_only_where_it_moved_the_laid_floor(world: World) -> None:
    # What the origin read of a card is the floor it laid: a card moving a leaf it never read
    # resumes; one moving the laid floor refuses, naming that leaf and no unmoved origin hash.
    root = await world.campaign(rounds=0)
    for card, floors_moved in (
        ({"context_length": 4096}, None),
        ({"supported_parameters": ["temperature"]}, ["llm_only.reasoning_effort"]),
    ):
        world.net.catalogue = [{"id": _MODELS[1], **card}]
        assert await refresh_model_capabilities() == 1, "no snapshot refreshed"
        if floors_moved is None:
            await world.resume(root.hop)
            continue
        with pytest.raises(ConfigDriftError) as refused:
            await world.resume(root.hop)
        details = refused.value.details
        assert (details["floors_moved"], details["stored_hash"] in str(refused.value)) == (
            floors_moved,
            details["stored_hash"] != details["current_hash"],
        ), f"{card}: the refusal named another leaf than the floor, or an unmoved origin as moved"


async def test_a_moved_panel_is_banked_as_moved_while_the_measured_roster_stands(world: World) -> None:
    # Each launch restates what it resolved through run init's own door, off the panel its
    # family declares as the launch reads it.
    measured, moved = (DbllmbenchPanel(questions=[{"id": q}]) for q in ("q1", "q2"))

    async def world_rows(_stores: Any, _panel: Any) -> list[dict[str, Any]]:
        # The world's own rows, whatever the panel lists: only the panel moves.
        assert world.script is not None
        return [sample.model_dump(mode="json") for sample in world.script.samples]

    owning = fake_connector("panelled", experiment_model=DbllmbenchPanel, extract_experiment=world_rows)
    # Its cells are priced by no rate: a token ceiling bounds them.
    tokens = Budget.model_validate({"usd": "unbounded", "tokens": 10**7})
    hop = None
    with world.served_by(owning):
        for panel in (measured, moved, measured):
            with world.family() as held:
                held["panel"] = panel.model_dump(mode="json")
            launched = (
                world.campaign(rows=24, step_rounds=0, budget=tokens)
                if hop is None
                else world.resume(hop, step_rounds=0)
            )
            hop = (await launched).hop
            resolved = world.stores.campaigns.read(hop, RESOLVED_RUN)
            assert resolved is not None
            assert resolved.experiment == measured.model_dump(mode="json"), (
                "a later launch's roster displaced the one every round measured"
            )
            assert resolved.moved_panel == (None if panel is measured else moved.model_dump(mode="json")), (
                "a launch on another panel than the measured one stood unreported, or never cleared"
            )


class _Moved(NamedTuple):
    """A campaign whose dataset was re-pointed at another connector since its mint, and what the
    network was asked before any door refused it."""

    campaign: Campaign
    seat: Any
    spawning: InnerSpawnContext
    asked: tuple[int, int]


@pytest.fixture
def moved(
    built_stores: Stores, offline: Router, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> Iterator[_Moved]:
    """A resume runs on the connector its campaign was minted on: its dataset re-pointed since is
    refused, before any probes or binds a connector. A continuing inner seat is minted in the
    outer's inner tree, under the id it spawns at."""
    stores, held_campaign = built_stores, minted_root.campaign
    seats = inner_cells("potter", dataset="decl")
    (inner_seat,) = seats.cells
    owner = held_campaign.root_hop
    spawning = InnerSpawnContext(
        stores=stores,
        inside=(owner,),
        enclosing=(),
        acting=(),
        cells=seats,
        definitions=seat_definitions(stores, seats),
        purpose=Optimize(),
        ruler=0,
    )
    in_tree, inner_config = _opened(inner_tree(stores, (owner,)), "decl", declared_launch.rows_30)
    plan = resolve_cycle_plan(in_tree, inner_config, Optimize(), declared_launch.rows_30)
    inner = select_optimizer(seats.held(inner_seat).campaign.optimization, stores.root)
    mint_now([plan], campaign_id=inner_campaign_id("decl", inner_seat, seats.own(inner_seat, {}), inner))
    decl_definition = stores.tenant_datasets.dataset_dir("decl") / DEFINITION_FILE
    as_minted = decl_definition.read_text(encoding="utf-8")
    write_yaml(decl_definition, {**_DECL, "pipeline": {"connector": "n8n"}})
    asked = (len(offline.backend.asked), len(offline.harness.asked))
    yield _Moved(held_campaign, inner_seat, spawning, asked)
    decl_definition.write_text(as_minted, encoding="utf-8")


def _unprobed(offline: Router, moved: _Moved) -> None:
    assert (len(offline.backend.asked), len(offline.harness.asked)) == moved.asked, (
        "a door probed or bound a connector before it refused the moved one"
    )


def test_every_resume_door_refuses_a_campaign_whose_connector_moved(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    built_stores: Stores,
    offline: Router,
    moved: _Moved,
) -> None:
    # A row is a resume door and the code it serves.
    def terminal() -> object:
        with monkeypatch.context() as cli:
            resume = ["promptpotter", "--json", "resume", "--campaign", moved.campaign.campaign_id]
            cli.setattr(sys, "argv", resume)
            capsys.readouterr()
            with pytest.raises(SystemExit):
                cli_main.main()
        return json.loads(capsys.readouterr().out)["code"]

    def embedded() -> object:
        hop, nothing = moved.campaign.root_hop, Budget()
        with pytest.raises(CampaignRefusedError) as refused:
            asyncio.run(run_campaign(hop, stores=built_stores, budget=nothing, mode=RunMode()))
        return refused.value.code

    for door in (terminal, embedded):
        assert door() == PassRefusal.CONNECTOR_MOVED.value, (
            f"the {door.__name__} resume ran a campaign on a connector its dataset no longer names"
        )
        _unprobed(offline, moved)


def test_the_inner_door_refuses_a_continuing_seat_whose_connector_moved_as_the_cells_fault(
    tmp_path: Path, offline: Router, moved: _Moved
) -> None:
    # The inner door asks it of a continuing seat before its session opens: the cell's fault.
    pin = PinnedCell(cell=moved.seat, instrument="i").pin()
    with (
        scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
        scoped(book=spend_book(1000.0)),
        scoped(round=0),
        pytest.raises(CellUnscoreableError) as inner,
    ):
        asyncio.run(
            spawn.run_inner_cycle(
                InProcessWorkload(None, None, None, spawn=moved.spawning),
                Sample(id=0, query=moved.seat.id, ground_truth=None, source_pin=pin),
                {},
            )
        )
    refused_inner = inner.value.__cause__
    assert isinstance(refused_inner, CampaignRefusedError), "the inner door refused no campaign"
    assert refused_inner.refusal is PassRefusal.CONNECTOR_MOVED, (
        "the inner seat ran a campaign on a connector its dataset no longer names"
    )
    _unprobed(offline, moved)


def test_the_served_bench_offers_no_grade_on_a_moved_connector(built_stores: Stores, moved: _Moved) -> None:
    # The served bench reads the one refusal its pass's admission raises.
    stores, held_campaign = built_stores, moved.campaign
    holder = stores.campaigns.live_cycle(held_campaign.root_hop)
    bench_config = cycle_config(stores, CampaignCycle(held_campaign, holder.cycle_id)).config.model_copy(
        update={"scoring": {"per_sample": "label_match(predicted, ground_truth)"}}
    )
    bench_read = cycle_bench(
        stores,
        CampaignCycle(held_campaign, holder.cycle_id),
        replace(
            resolved(stores, CampaignCycle(held_campaign, holder.cycle_id)).configured_as(bench_config),
            verifier_graded=False,
        ),
    ).status
    assert (bench_read.can_run, bench_read.refusal) == (False, PassRefusal.CONNECTOR_MOVED), (
        "the served bench offers a grade on a connector its dataset no longer names"
    )


def test_a_resume_after_a_recut_reads_the_bank_its_cycle_drew(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # Never the newer one its dataset's label moved to since.
    opened, campaign = minted_root
    recut = [*declared_launch.rows_30[:-1], declared_launch.rows_30[-1].model_copy(update={"query": "x"})]
    _account_dataset(built_stores, "decl", recut)
    reopened, _ = _opened(built_stores, "decl")
    assert reopened.bank != opened.bank, "vacuous — the label never moved"
    assert reopened.bound(campaign.root_cycle).bank == opened.bank, (
        "a resume after a re-cut switched its cycle onto the new bank"
    )
