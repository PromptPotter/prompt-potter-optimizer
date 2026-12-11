"""A kept refusal reads back whole, and a gone account's act is served 401
(`promptpotter/domain/refusal.py`)."""

import asyncio
import json
import sys
from pathlib import Path
from typing import NoReturn

import pytest
from factories import workspace
from offline_world import Router
from starlette.exceptions import HTTPException
from starlette.requests import Request
from world import World

from edges.security_world import _command, _HostTenant, _TokenBox
from promptpotter import main
from promptpotter.application.host_surface import TaskResultOf
from promptpotter.domain.command_events import WORKSPACE_SUBJECT, CommandAckRecord
from promptpotter.domain.command_kinds import CommandKind, Door, NextAct
from promptpotter.domain.command_payloads import MintCampaignPayload
from promptpotter.domain.hierarchy import RunAdmission
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.infrastructure.identity.accounts import identity_of_asker
from promptpotter.presentation.cli import main as cli_main
from promptpotter.presentation.mcp import server as mcp_server
from promptpotter.shared.errors import (
    FILED_STATUS,
    BadRequestError,
    ConflictError,
    ForbiddenError,
    MethodNotAllowedError,
    NoApiKeyError,
    NotAcceptableError,
    NotFoundError,
    OperatorInputError,
    PlainAct,
    PotterError,
    RateLimitedError,
    ServerFaultError,
    TooLargeError,
    UnauthorizedError,
    UnavailableError,
    UnsupportedMediaError,
)
from promptpotter.shared.identity import Asker

pytestmark = pytest.mark.usefixtures("served_home")


async def test_a_rejected_act_read_twice_serves_its_kept_refusal_whole_both_times(host_tenant: _HostTenant) -> None:
    stores = host_tenant.caller.stores
    filed = _command(MintCampaignPayload(dataset_name="d"), "2026-01-01T00:00:00Z", WORKSPACE_SUBJECT)
    # `producer_live` is retired: no raise names it, and a home that filed it serves it again as it was.
    kept = Refusal(
        code="producer_live",
        message="m",
        details={},
        next_acts=(NextAct(kind=CommandKind.START_RUN, field="mode.from_round", value=2),),
        notes=("a kept stub",),
    )
    stores.commands.append(filed)
    stores.commands.append(CommandAckRecord(command_id=filed.command_id, status="rejected", refusal=kept))
    for read in ("first", "second"):
        with pytest.raises(PotterError) as refused:
            await host_tenant.session.answer(TaskResultOf(filed.command_id))
        assert Refusal.of(refused.value) == kept, f"the {read} read served it rebuilt"
        assert refused.value.http_status == 409, f"the {read} read served it under {refused.value.http_status}"


async def test_a_kept_refusal_whose_code_no_group_holds_reads_and_is_served_as_this_servers_fault(
    host_tenant: _HostTenant,
) -> None:
    stores = host_tenant.caller.stores
    filed = _command(MintCampaignPayload(dataset_name="d"), "2026-01-01T00:00:00Z", WORKSPACE_SUBJECT)
    line = {"code": "zz_never_served", "message": "m", "details": {}}
    stores.commands.append(filed)
    stores.commands.append(
        CommandAckRecord.model_validate({"command_id": filed.command_id, "status": "rejected", "refusal": line})
    )
    with pytest.raises(PotterError) as refused:
        await host_tenant.session.answer(TaskResultOf(filed.command_id))
    assert (refused.value.code, refused.value.http_status) == ("internal_error", 500), refused.value.code


def _asked(method: str = "GET") -> Request:
    return Request({"type": "http", "method": method, "path": "/x", "query_string": b"", "headers": []})


def test_a_refusal_of_each_status_group_is_served_alike_by_rest_mcp_and_the_terminal(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    acts = (PlainAct(field="dry_run", value="listed"),)
    raised: list[PotterError] = [
        status_class("m", details={"path": "p"}, next_acts=acts)
        for status_class in (BadRequestError, UnauthorizedError, ForbiddenError, NotFoundError, MethodNotAllowedError)
    ] + [
        status_class("m", details={"path": "p"}, next_acts=acts)
        for status_class in (NotAcceptableError, ConflictError, TooLargeError, UnsupportedMediaError)
    ]
    raised += [OperatorInputError("m"), RateLimitedError("m", retry_after_s=1.0), ServerFaultError("m")]
    raised += [UnavailableError("m"), RefusalError(Refusal(code="producer_live", message="m", details={}))]
    assert {refused.http_status for refused in raised} == set(FILED_STATUS.values()), "guard: a status group unraised"
    for refused in raised:
        served = Refusal.of(refused).model_dump(mode="json")
        rest = asyncio.run(main.potter_error_handler(_asked(), refused))
        body = json.loads(bytes(rest.body))
        assert (rest.status_code, {k: body[k] for k in served}) == (FILED_STATUS[refused.code], served), body
        assert mcp_server._refused(refused).error.data == served, "the MCP door served another refusal"

        def refuses(_verb: str, refused: PotterError = refused) -> NoReturn:
            raise refused

        with monkeypatch.context() as terminal:
            terminal.setattr(sys, "argv", ["promptpotter", "--json", "machine-status"])
            terminal.setattr(cli_main, "verb_handler", refuses)
            capsys.readouterr()
            with pytest.raises(SystemExit):
                cli_main.main()
        assert json.loads(capsys.readouterr().out) == served, "the terminal served another refusal"


async def test_a_status_the_framework_raises_is_served_its_classs_code_and_one_no_group_holds_this_servers_fault() -> (
    None
):
    for raised, code, status in (
        (415, "unsupported_media_type", 415),
        (406, "not_acceptable", 406),
        (405, "method_not_allowed", 405),
        (418, "internal_error", 500),
    ):
        answered = await main.routing_error_handler(_asked(), HTTPException(raised, detail="said"))
        body = json.loads(bytes(answered.body))
        assert (answered.status_code, body["code"], body["message"]) == (status, code, "said"), body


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
