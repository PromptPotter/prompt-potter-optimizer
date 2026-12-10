"""A sign-up files whether the operator was told, the ceiling counts accounts on disk, and racing
first arrivals open one place (`promptpotter/application/account.py`)."""

import asyncio
import threading
import uuid
from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from factories import fact_root, workspace
from fastapi import BackgroundTasks, Request
from fastapi.testclient import TestClient
from offline_world import Router
from pydantic import SecretStr

from edges.security_world import _SignUp, _writer
from promptpotter.application import account
from promptpotter.application.jobs import quota
from promptpotter.application.jobs.launcher.admission import paid_call, request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.job import ScoringPass
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.infrastructure.store.user_store import count_accounts
from promptpotter.main import app
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.presentation.api.routers import auth
from promptpotter.shared.errors import RateLimitedError
from promptpotter.shared.identity import IdentityContext, TenantId, UserId, default_identity
from promptpotter.shared.measurement_context import MeasurementRole

pytestmark = pytest.mark.usefixtures("served_home")


async def test_a_sign_up_files_whether_the_operator_was_told_on_the_trail_the_operator_reads(
    sign_up: _SignUp, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # No admin bot (the offline world's own), then one Telegram takes, then one it refuses.
    monkeypatch.setattr(settings_mod.settings, "MAX_ACCOUNTS", 100)
    flow = f"{auth.OAUTH_FLOW_COOKIE_NAME}=google.st.n".encode()
    for who, bot, told in (("nobot", None, "skipped"), ("heard", 200, "sent"), ("unheard", 403, "refused")):  # fmt: skip
        if bot is not None:
            monkeypatch.setattr(settings_mod.settings, "ADMIN_BOT_TELEGRAM_TOKEN", SecretStr("t"))
            monkeypatch.setattr(settings_mod.settings, "ADMIN_BOT_CHAT_ID", "1")
            offline.token_endpoints["api.telegram.org/bott/sendMessage"] = (bot, {"ok": bot == 200})
        after = BackgroundTasks()
        await auth.callback(
            Request(
                {
                    "type": "http",
                    "app": app,
                    "scheme": "https",
                    "server": ("testserver", 443),
                    "path": "/auth/callback/google",
                    "query_string": f"state=st&code={who}".encode(),
                    "headers": [(b"cookie", flow)],
                }
            ),
            after,
            "google",
        )
        await after()
        lines = account.trail_by_email(Root.at(sign_up.projects.parent), f"{who}@x.com").lines
        filed = [line.subject for line in lines if line.what == account.OPERATOR_NOTIFIED]
        assert filed == [f"{told}: New PromptPotter account: {who}@x.com"], (
            f"{who}'s sign-up left {filed} for the operator's notice"
        )


async def test_a_refused_sign_up_files_its_unheard_notice_on_the_terminals_trail(sign_up: _SignUp) -> None:
    # No admin bot: the refusal at the ceiling is about no account, so the box's own read holds it.
    for who in ("ada", "bob"):
        await sign_up.sign_in(who)
    flow = f"{auth.OAUTH_FLOW_COOKIE_NAME}=google.st.n".encode()
    after = BackgroundTasks()
    scope = {
        "type": "http",
        "app": app,
        "scheme": "https",
        "server": ("testserver", 443),
        "path": "/auth/callback/google",
        "query_string": b"state=st&code=eve",
        "headers": [(b"cookie", flow)],
    }
    await auth.callback(Request(scope), after, "google")
    await after()
    lines = account.tenant_trail(workspace(account.registered_or_default_identity(fact_root(), None))).lines
    filed = [
        line.subject
        for line in lines
        if line.what == account.OPERATOR_NOTIFIED and "Sign-up refused for eve" in line.subject
    ]
    assert [line.partition(": ")[0] for line in filed] == ["skipped"], (
        f"a refused sign-up's notice left {filed} on the operator's read"
    )


async def test_the_ceiling_counts_accounts_on_disk_and_never_refuses_an_existing_one_or_the_host(
    sign_up: _SignUp,
) -> None:
    _, projects, paths, _, sign_in = sign_up
    for who in ("ada", "bob"):
        assert (await sign_in(who))[1] is not None, f"{who} was refused under the ceiling"
    sessions_before = sorted(paths.sessions_dir.iterdir())
    where, session = await sign_in("eve")
    assert (where, session) == ("/?auth_error=accounts_full", None), (
        "a sign-up past the ceiling opened a session, or the browser was not told why"
    )
    assert sorted(paths.sessions_dir.iterdir()) == sessions_before, "a refused sign-up kept a session"
    assert count_accounts(projects) == 2, "a sign-up past the ceiling opened an account"
    assert (await sign_in("ada"))[1] is not None, "an existing account was refused at the ceiling"
    assert (await sign_in("root"))[1] is not None, "the host was refused at the ceiling"
    assert count_accounts(projects) == 3


async def test_two_first_arrivals_racing_for_the_last_place_open_one_and_refuse_the_other(
    sign_up: _SignUp, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, projects, _, _, sign_in = sign_up
    monkeypatch.setattr(settings_mod.settings, "MAX_ACCOUNTS", 4)
    # Three accounts on disk leave the one last place.
    for who in ("ada", "bob", "root"):
        await sign_in(who)
    start = threading.Barrier(2)

    def arrive(user: str) -> bool:
        stranger = IdentityContext(user_id=UserId(user), tenant_id=TenantId(user))
        start.wait()
        try:
            return account.arrive(build_stores(stranger, root=fact_root()), device=None).opened
        except account.AccountCeilingError:
            return False

    opened = await asyncio.gather(asyncio.to_thread(arrive, "racer-1"), asyncio.to_thread(arrive, "racer-2"))
    assert sorted(opened) == [False, True], "two first sign-ins at the ceiling both opened"
    assert count_accounts(projects) == 4


def test_every_write_a_session_sends_is_metered_and_a_throttle_banks_no_trail_line(
    sign_up: _SignUp, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A free verb's write too, or a flood of refusals would be a flood of writes. The host is
    # never throttled.
    home, _, _, bundle, _ = sign_up
    monkeypatch.setattr(settings_mod.settings, "MAX_ACCOUNTS", 100)
    monkeypatch.setattr(app.state, "job_registry", JobRegistry(home / "jobs", capacity=lambda _: 1), raising=False)
    session_id, writer = _writer(bundle)
    browser = TestClient(app, cookies={SESSION_COOKIE_NAME: session_id})

    def label() -> Any:
        return browser.post(
            f"/api/v1/commands/{CommandKind.RENAME_CAMPAIGN}",
            json={"campaign_id": "nobody", "label": "x"},
            headers={"Idempotency-Key": uuid.uuid4().hex},
        )

    def refusals() -> int:
        lines = account.tenant_trail(build_stores(writer, root=fact_root())).lines
        return sum(line.what == "request_refused" for line in lines)

    assert label().status_code == 404 and refusals() == 1, "a refused write left no trail line"
    with pytest.raises(RateLimitedError):
        while True:
            quota.refuse_request_rate(writer, read=False)
    throttled = label()
    assert (throttled.status_code, throttled.json()["code"]) == (429, "rate_limited"), (
        "a free verb wrote past its session's write rate"
    )
    assert refusals() == 1, "a throttled write banked a trail line"
    assert browser.get("/api/v1/auth/me").status_code == 200, "a throttled writer lost its reads"
    host = default_identity()
    for _ in range(200):
        quota.refuse_request_rate(host, read=False)


async def test_paid_asks_racing_on_one_rate_token_admit_exactly_one(
    sign_up: _SignUp, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The token is debited under the gate it is read under (a slot's ask), or in one step (a
    # slotless call): else a burst each reads the same untouched bucket.
    home, _, _, bundle, _ = sign_up
    monkeypatch.setattr(settings_mod.settings, "USER_RATE_BURST", 1)
    monkeypatch.setattr(settings_mod.settings, "USER_RATE_PER_MIN", 1e-9)
    passes = JobRegistry(home / "pass" / "jobs", capacity=lambda _: 8)

    async def slot(stores: Stores, racing: threading.Barrier) -> None:
        def asked() -> None:
            racing.wait()
            request_jobs(stores=stores, job_registry=passes, holder=ScoringPass(MeasurementRole.VERIFY))

        await asyncio.to_thread(asked)

    async def slotless(stores: Stores, racing: threading.Barrier) -> None:
        await asyncio.to_thread(racing.wait)
        async with paid_call(stores=stores, bucket="turn", provider="openrouter"):
            pass

    async def ask(
        door: Callable[[Stores, threading.Barrier], Awaitable[None]], writer: IdentityContext, racing: threading.Barrier
    ) -> bool:
        try:
            await door(build_stores(writer, root=fact_root()), racing)
        except RateLimitedError:
            return False
        return True

    for door in (slot, slotless):
        monkeypatch.setattr(quota, "_rate_buckets", {})
        _, writer = _writer(bundle)
        racing = threading.Barrier(4)
        admitted = await asyncio.gather(*(ask(door, writer, racing) for _ in range(4)))
        assert sorted(admitted) == [False, False, False, True], f"{door.__name__}: one token, many"
