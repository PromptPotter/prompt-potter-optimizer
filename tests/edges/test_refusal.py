"""A kept refusal reads back whole, and a gone account's act is served 401
(`promptpotter/domain/refusal.py`)."""

from pathlib import Path

import pytest
from factories import workspace
from offline_world import Router
from world import World

from edges.security_world import _command, _HostTenant, _TokenBox
from promptpotter.application.host_surface import TaskResultOf
from promptpotter.domain.command_events import WORKSPACE_SUBJECT, CommandAckRecord, KeptRefusal
from promptpotter.domain.command_kinds import CommandKind, Door, NextAct
from promptpotter.domain.command_payloads import MintCampaignPayload
from promptpotter.domain.hierarchy import RunAdmission
from promptpotter.domain.refusal import Refusal
from promptpotter.infrastructure.identity.accounts import identity_of_asker
from promptpotter.shared.errors import NoApiKeyError, PotterError, UnauthorizedError
from promptpotter.shared.identity import Asker

pytestmark = pytest.mark.usefixtures("served_home")


async def test_a_rejected_act_read_twice_serves_its_kept_refusal_whole_both_times(host_tenant: _HostTenant) -> None:
    stores = host_tenant.caller.stores
    filed = _command(MintCampaignPayload(dataset_name="d"), "2026-01-01T00:00:00Z", WORKSPACE_SUBJECT)
    kept = Refusal(
        code="command_rejected",
        message="m",
        details={},
        next_acts=(NextAct(kind=CommandKind.START_RUN, field="mode.from_round", value=2),),
        notes=("a kept stub",),
    )
    stores.commands.append(filed)
    stores.commands.append(
        CommandAckRecord(
            command_id=filed.command_id, status="rejected", refusal=KeptRefusal(http_status=409, refusal=kept)
        )
    )
    for read in ("first", "second"):
        with pytest.raises(PotterError) as refused:
            await host_tenant.session.answer(TaskResultOf(filed.command_id))
        assert Refusal.of(refused.value) == kept, f"the {read} read served it rebuilt"


async def test_a_launch_refusal_on_the_run_dock_names_the_act_it_bars(offline: Router, tmp_path: Path) -> None:
    stores = workspace()
    run = stores.campaigns.run_state(await World(stores, offline, tmp_path).minted())
    keyless = Refusal.of(NoApiKeyError(provider="openrouter", key="OPENROUTER_API_KEY"))
    admission = RunAdmission.of(run, launch_refusal=keyless, filable=tuple(CommandKind))
    assert admission.refusal is not None and admission.offers is None, "guard: a launch is offered"
    assert admission.refusal.message.startswith("Start run is refused: No openrouter key"), admission.refusal.message


def test_an_act_whose_asking_account_is_gone_is_served_401(token_box: _TokenBox) -> None:
    with pytest.raises(UnauthorizedError) as refused:
        identity_of_asker(Asker("gone-id", "cookie", None), Door.API, token_box.paths)
    assert (refused.value.code, refused.value.http_status) == ("account_gone", 401), refused.value
