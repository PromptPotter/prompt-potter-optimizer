"""A launch's owed decomposition (`application/commands/launching.py::framing_paid`): paid once, after its
plan's refusals and before its mint, at every door, as a draft's check-in turn decomposes its task."""

import asyncio
from typing import Any

import pytest
from offline_run import DATASET, campaign_config, stand_in_fetch, stated, synthetic_rows
from offline_world import ByCallIdentity
from world import Script, World

from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import job_act, mint_campaign
from promptpotter.application.datasets import ingest
from promptpotter.application.datasets.authored import committed_task_context, runnable_definition
from promptpotter.application.datasets.draft_build import draft_task_context
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.origin_resolve import resolve_origin_turn
from promptpotter.application.pipeline_resolve import draft_pipeline, draft_source, source_served
from promptpotter.application.runner.entry import run_job
from promptpotter.application.session import Session
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import MintCampaignPayload
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import FRAMING_FILE, resolve_dataset
from promptpotter.infrastructure.store.layout import draft_dirs
from promptpotter.shared.errors import PayloadInvalidError

_TASK = "Sort these claims."


@pytest.fixture
def owing(world: World, monkeypatch: pytest.MonkeyPatch) -> World:
    """The world's dataset owing its framing: its family's `task.md` cut to a body no one decomposed, and a check-in
    that answers a decomposition (the script's own fills every field blank, which commits nothing)."""
    task = world.stores.install_datasets_root / DATASET.split("/")[0] / FRAMING_FILE
    task.write_text(f"{_TASK}\n", encoding="utf-8", newline="\n")
    shape = ByCallIdentity._shape

    def decomposed(script: ByCallIdentity, layer: str | None, *said: Any) -> dict[str, Any]:
        answer = shape(script, layer, *said)
        # A check-in is no optimizer layer's reply; it alone carries a task context.
        if layer is None and "task_context" in answer:
            answer["task_context"] = {"domain": "claims"}
        return answer

    monkeypatch.setattr(ByCallIdentity, "_shape", decomposed)
    return world


def _decompositions(world: World) -> int:
    asked = (sent.get("response_format", {}).get("json_schema", {}).get("name") for sent in world.net.llm.sent)
    return sum(name == "CheckinOutput" for name in asked)


def _framing(world: World) -> TaskDecomposition:
    return committed_task_context(world.stores, runnable_definition(resolve_dataset(world.stores, DATASET)))


async def _launched(world: World, task_text: str | None = None) -> Session:
    """A mint through the host's door, its job run here: its origin alone."""
    config = campaign_config("potter", 0, bench_trigger="at_end")
    world._lay(Script(config, 40, 0))
    payload = MintCampaignPayload(
        dataset_name=DATASET, budget=Budget(), campaign_config=stated(config), task_text=task_text
    )
    call = CommandCall(payload, door=Door.HOST, here=True, slot="host")
    (launch,) = (await CommandDispatcher(world.stores).answer(mint_campaign, call)).result.launches
    session, _ = await run_job(launch.job_id, world.stores, job_act(None, None), readout_sink=None)
    return session


async def test_a_launch_owing_its_framing_pays_it_once_and_mints_the_cycle_its_filed_framing_names(
    owing: World,
) -> None:
    # The cycle id hashes the framing: a mint on the framing as planned, before it was paid, names another cycle.
    first = await _launched(owing)
    assert (_decompositions(owing), _framing(owing).domain) == (1, "claims"), "the owed framing was not paid once"
    again = await _launched(owing)
    assert _decompositions(owing) == 1, "a launch on a framed dataset paid its decomposition again"
    assert first.hop.cycle_id == again.hop.cycle_id, "the launch that paid the framing minted off another one"
    assert not draft_dirs(owing.stores.campaigns.workspace), "the draft a framing was paid on outlived its mint"


async def test_a_doors_description_and_a_drafts_turn_file_the_same_framing(owing: World) -> None:
    await _launched(owing, task_text=_TASK)
    launched = _framing(owing)
    landed = await ingest.ingest_draft(stores=owing.stores, blob=b"q,a\nx,1\n", filename="u.csv")
    draft = owned_draft(owing.stores, landed.draft_id).patch(raw_task_description=_TASK)
    served = await source_served(owing.stores, draft_source(owing.stores, draft))
    turned = await resolve_origin_turn(
        stores=owing.stores, draft=draft, pipeline=draft_pipeline(owing.stores, draft, served)
    )
    assert _decompositions(owing) == 2, "a launch's description or a draft's turn sent no check-in of its own"
    assert draft_task_context(turned) == launched, "a draft's turn and a door's description decompose apart"


@pytest.mark.usefixtures("owing")
def test_a_launch_its_plan_refuses_pays_no_framing_and_leaves_no_draft(world: World) -> None:
    rows = synthetic_rows(96)
    with world.family() as held:
        held["campaign"]["scoring"]["per_sample"] = "em_match(predicted, ground_truth)"
    # A gold its matcher's contract refuses: the plan's bind raises, before the framing is asked for.
    world._lay(Script(campaign_config("potter", 0, bench_trigger="at_end"), 96, 0))
    stand_in_fetch(world.stores, [*rows[:7], rows[7].model_copy(update={"ground_truth": "A"}), *rows[8:]])
    payload = MintCampaignPayload(dataset_name=DATASET, budget=Budget())
    call = CommandCall(payload, door=Door.HOST, here=True, slot="host")
    (launch,) = asyncio.run(CommandDispatcher(world.stores).answer(mint_campaign, call)).result.launches
    with pytest.raises(PayloadInvalidError):
        asyncio.run(run_job(launch.job_id, world.stores, job_act(None, None), readout_sink=None))
    assert world.net.llm.sent == [], "a launch refused at its plan paid its decomposition"
    assert not draft_dirs(world.stores.campaigns.workspace), "a refused launch left a draft"


async def test_two_arms_of_a_head_to_head_owing_its_framing_pay_it_once_between_them(owing: World) -> None:
    # Each arm's job plans and mints alone, in its turn: the second reads the framing the first filed.
    await owing.head_to_head({"a": "potter", "b": "capo"}, "framed", rounds=0)
    assert _decompositions(owing) == 1, "two arms each paid the decomposition their dataset owed"
