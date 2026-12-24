"""The identity edges' shared builders: a campaign declared, opened and minted on an account dataset, and an
L4 cell's inner seat."""

import asyncio
from collections.abc import Sequence
from dataclasses import replace
from typing import Any, NamedTuple

from factories import LAUNCHED_DATASET, defaulted_config, inner_cells, samples
from offline_world import Router
from world import minted_now

from edges.factories import launched, launched_bank, seat_definitions, spend_book
from promptpotter.application.bench.cycle import RoundContext
from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.application.inner import spawn
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.run_phase_control import RunControl
from promptpotter.application.scoring.sample_measurement import CellLine
from promptpotter.application.session import InnerSpawnContext, Launch, Session
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign import Campaign, RunDeclaration
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.l4.cells import PinnedCell
from promptpotter.domain.paired_reading import ArmKey, MeasuredPass, PassArm
from promptpotter.domain.pipeline_schema import PipelineNode
from promptpotter.domain.run_handles import Spawner
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import InputAuthor
from promptpotter.shared.measurement_context import MeasurementRole


async def inner_seat(
    stores: Stores, world: Router, optimizer: str, overrides: dict[str, dict[str, Any]], *, round_num: int = 1
) -> RoundContext:
    """An L4 cell's inner campaign as the spawn opens it (`spawn.py::_open_seat`): *optimizer*'s
    seat on `LAUNCHED_DATASET`, *overrides* its arm, under an outer cycle's inner tree."""
    launched_bank(stores, world, samples(40, "TRUE"))
    laid = defaulted_config({"optimization": {"optimizer": optimizer, "degradation_threshold": 0.0}})
    seats = inner_cells(optimizer, dataset=LAUNCHED_DATASET, campaign=laid)
    (cell_seat,) = seats.cells
    stores.campaigns.mint_cycle(owner := CycleHop(campaign_id="outer", cycle_id="cycle-0"))
    spawning = InnerSpawnContext(
        stores=stores, cells=seats, definitions=seat_definitions(stores, seats), search_rows={cell_seat.id: 40}
    )
    pin = PinnedCell(cell=cell_seat, instrument="i").pin()
    asked = Sample(id=0, query=cell_seat.id, ground_truth=None, source_pin=pin)
    # Under the outer run's book, as a cell's spawn reads it (`tasks.py::enter_inner_cell`).
    workload = InProcessWorkload(None, None, None, spawn=spawning)
    with scoped(account=stores):
        # The outer run's book, on the account its spawn's runs are admitted on.
        outer = spend_book(1000.0)
        # The outer run asks, its control for its own cycle (`run_phase_control.py::RunControl`); the seat's run arms
        # around no outer here.
        asking = RunControl(commands=stores.commands, cycle=stores.campaigns.subject(owner))
        # The outer pass whose cell it is: a panel arm the outer optimizer wrote.
        host = MeasuredPass(arm=PassArm(key=ArmKey("arm"), author=InputAuthor.OPTIMIZER), role=MeasurementRole.PANEL)
        with scoped(book=outer, pause=asking), scoped(round=0, measured=host, cell_line=CellLine()):
            cell = spawn._resolve_inner_cell(workload, asked, {"optimizer_prompt_overrides": overrides})
            async with (
                spawn._open_seat(
                    cell,
                    inner_tree(stores, (owner,)),
                    Spawner(outer, "backend", 0, host, stores.campaigns.ledger(owner), cell_seat.id),
                ) as (job_id, act),
                Opening.of(inner_tree(stores, (owner,)), job_id) as opening,
                act(opening) as seated,
                launched(seated, round_num=round_num) as ctx,
            ):
                return ctx


_INNER_NODES: dict[str, Any] = {"potter": {"adaptive_queue": {"config": {"sp_budget_round": 3}}}}


_MODELS = ["openai/gpt-oss-20b:nitro", "openai/gpt-oss-20b"]


class _DeclaredLaunch(NamedTuple):
    opened: Launch
    rows_30: list[Sample]
    solve: PipelineNode
    door: CampaignConfig
    declared: RunDeclaration


_DECL: dict[str, Any] = {
    "pipeline": {"connector": "termnorm", "nodes": {"llm_only": {"config": {"model": "openai/gpt-oss-20b:nitro"}}}},
    "campaign": {"optimization": {"degradation_threshold": 0.4}},
}


def _opened(stores: Stores, name: str, rows: Sequence[Sample] | None = None) -> tuple[Launch, CampaignConfig]:
    """A launch on the account's *name* as every door opens one, and the config its definition
    lays; *rows* replace its labelled bank as a host's rows do (`embedded_run.py::run_campaign`)."""

    async def opening() -> tuple[Launch, CampaignConfig]:
        async with init_services(offered_dataset(stores, name), stores=stores) as session:
            dataset = session.dataset
            assert dataset is not None
            if rows is not None:
                stores.tenant_datasets.put_bank(bank := Bank.of(rows))
                session = replace(session, bank=bank)
            return laid_session(session, ConfigLayers.of(stores.root, dataset, None))

    return asyncio.run(opening())


def _minted(stores: Stores, name: str, rows: Sequence[Sample] | None = None) -> Session:
    """A campaign on *name* minted through the real door, nothing run, bound to its root cycle."""
    return asyncio.run(minted_now(*_opened(stores, name, rows)))[0]


def _account_dataset(stores: Stores, name: str, rows: Sequence[Sample]) -> None:
    """The account's own *name* on TermNorm, labelled on *rows*."""
    write_yaml(stores.tenant_datasets.dataset_dir(name) / DEFINITION_FILE, _DECL)
    stores.tenant_datasets.put_bank(bank := Bank.of(rows))
    stores.tenant_datasets.relabel(name, bank.dataset_hash)


class _MintedRoot(NamedTuple):
    opened: Session
    campaign: Campaign
