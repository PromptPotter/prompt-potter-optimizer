"""Only a stranger's visit is kept, it ages out, and the digest counts today and dates from when its
store began (`promptpotter/presentation/api/middleware/visits.py`)."""

import pytest
from factories import fact_root
from fastapi.testclient import TestClient
from starlette.applications import Starlette
from starlette.types import Receive, Scope, Send

from edges.security_world import _who
from promptpotter.application import app_visits
from promptpotter.infrastructure.store.visit_records import VisitRecord, visit_record_store
from promptpotter.presentation.api.middleware.oidc import OWNER_DEVICE_COOKIE_NAME
from promptpotter.presentation.api.middleware.visits import OutsideVisitsMiddleware

pytestmark = pytest.mark.usefixtures("served_home")


# The retention step ages out the requests the first step kept.
def test_only_a_strangers_visit_is_kept_its_query_only_where_nothing_answered_and_it_ages_out() -> None:
    # A signed-in request and the admin's marked browser are their own trail's; a served sign-in
    # code never lands.

    async def answering(scope: Scope, _receive: Receive, send: Send) -> None:
        if scope["path"] == "/signed-in":
            scope.setdefault("state", {})["identity_ctx"] = _who("ada-id")
        status = 404 if scope["path"].endswith(".env") else 200
        await send({"type": "http.response.start", "status": status, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    door = Starlette()
    door.state.root = fact_root()

    async def at_door(scope: Scope, receive: Receive, send: Send) -> None:
        # The scope Starlette's door hands its middleware: the app, whose state holds the `Root`.
        await OutsideVisitsMiddleware(answering)({**scope, "app": door}, receive, send)

    outsider = TestClient(at_door, client=("34.178.107.69", 50000))
    outsider.get("/api/v1/auth/callback/google?code=one-time-sign-in-code")
    outsider.get("/.env?probe=1")
    outsider.get("/signed-in")
    outsider.get("/login", headers={"cookie": f"{OWNER_DEVICE_COOKIE_NAME}=1"})
    TestClient(at_door).get("/from-this-side")
    visits = visit_record_store(fact_root())
    kept = [(r.row["path"], r.row["query"]) for r in visits.kept(app_visits.OUTSIDE_REQUESTS)]
    assert kept == [("/api/v1/auth/callback/google", ""), ("/.env", "probe=1")], (
        "an outside visit kept a served query, a signed-in request, the admin's browser, or this side"
    )
    # Telling a day drops what is past retention, a digest as surely as a request.
    stale = VisitRecord(at="2000-01-01T00:00:00Z", row={"path": "/stale", "day": "2000-01-01"})
    for table in (app_visits.OUTSIDE_REQUESTS, app_visits._DIGESTS):
        visits.keep(table, stale)
    app_visits.mark_told(fact_root(), app_visits.VisitsDigest(day="2001-01-02", text="told", ring=False))
    aged = visits.kept(app_visits.OUTSIDE_REQUESTS)
    assert [r.row["path"] for r in aged] == [path for path, _ in kept], (
        "a request past retention outlived the day's telling"
    )
    assert [r.row["day"] for r in visits.kept(app_visits._DIGESTS)] == ["2001-01-02"], (
        "a digest past retention outlived the day's telling"
    )


def test_a_visits_digest_counts_today_and_dates_counting_from_when_its_store_began() -> None:
    now, day = 1_800_000_000.0, 86400.0
    # (began, the week oldest first, whether it says when counting began)
    for began, week, said in (
        (now, "— · — · — · — · — · — · 0", True),
        (now - 3 * day, "— · — · — · — · 0 · 0 · 0", True),
        (now - 30 * day, "0 · 0 · 0 · 0 · 0 · 0 · 0", False),
    ):
        text = app_visits.visits_digest([], day="d", now=now, began=began).text
        trend = next(line for line in text.splitlines() if line.startswith("People per day"))
        assert trend.split(": ", 1)[1].split(" (")[0] == week, f"began {began}: {trend}"
        assert ("counting began" in trend) is said, trend
    # The store's first ask stamps it; neither a visit kept after nor a day's telling moves it.
    visits = visit_record_store(fact_root())
    began = visits.began()
    visits.keep(app_visits.OUTSIDE_REQUESTS, VisitRecord(at="2030-01-01T00:00:00Z", row={}))
    app_visits.mark_told(fact_root(), app_visits.VisitsDigest(day="2030-01-01", text="told", ring=False))
    assert visits.began() == began, "when counting began moved after it was stamped"
