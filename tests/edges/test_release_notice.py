"""An install hears of a security release at every door, and a failed check is unknown
(`promptpotter/application/release_notice.py`)."""

import urllib.error
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root
from fastapi.testclient import TestClient

from promptpotter.application import embedded_run, release_notice
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.settings import APP_VERSION, settings
from promptpotter.infrastructure.identity.accounts import build_identity_bundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.main import app
from promptpotter.presentation.cli import main as cli_main

pytestmark = pytest.mark.usefixtures("served_home")


def _pypi(version: str, *, yanked: str | None = None, advisories: tuple[str, ...] = ()) -> dict[str, Any]:
    vulnerabilities = [{"id": a, "fixed_in": ["9.9.9"], "withdrawn": None} for a in advisories]
    info = {"version": version, "yanked": yanked is not None, "yanked_reason": yanked}
    return {"info": info, "vulnerabilities": vulnerabilities}


def test_a_release_reading_is_security_newer_or_current_and_a_failed_check_unknown(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    latest = _pypi("9.9.9")
    for installed, state in (
        (_pypi(APP_VERSION, yanked="security: upgrade to 9.9.9 (GHSA-x)"), "security"),
        (_pypi(APP_VERSION, advisories=("PYSEC-1",)), "security"),
        (_pypi(APP_VERSION, yanked="broken wheel"), "newer"),
        (_pypi(APP_VERSION), "newer"),
    ):
        assert release_notice.read_release(installed, latest).state == state, installed
    assert release_notice.read_release(_pypi(APP_VERSION), _pypi(APP_VERSION)).state == "current"
    # PyPI's latest differing is not newer: a prerelease installed above the latest final is not behind it.
    for here, out, state in (
        ("0.10.0rc1", "0.9.1", "current"),
        ("0.10.0rc1", "0.10.0", "newer"),
        ("0.10.0", "0.10.0rc2", "current"),
    ):
        assert release_notice.read_release(_pypi(here), _pypi(out)).state == state, (here, out)

    def refused(_url: str) -> dict[str, Any]:
        raise urllib.error.URLError("unreachable")

    for switched_on, fetch in ((True, refused), (False, lambda _url: _pypi(APP_VERSION))):
        monkeypatch.setattr(settings, "RELEASE_CHECK", switched_on)
        monkeypatch.setattr(release_notice, "_fetched", fetch)
        monkeypatch.setattr(release_notice, "_held", None)
        assert release_notice.release_notice().state == "unknown", f"check on={switched_on} read as known"


async def test_a_security_yank_reaches_the_host_at_every_door(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def yanked(url: str) -> dict[str, Any]:
        return _pypi("9.9.9") if url.endswith("promptpotter/json") else _pypi(APP_VERSION, yanked="security: GHSA-x")

    monkeypatch.setattr(settings, "RELEASE_CHECK", True)
    monkeypatch.setattr(release_notice, "_fetched", yanked)
    monkeypatch.setattr(release_notice, "_held", None)
    monkeypatch.setattr(settings, "PROMPTPOTTER_AUTH", "off")
    idle = JobRegistry(tmp_path / "jobs", capacity=lambda _live: 0)
    monkeypatch.setattr(app.state, "job_registry", idle, raising=False)
    signed_in = build_identity_bundle(IdentityPaths(fact_root().projects_root))
    monkeypatch.setattr(app.state, "identity_bundle", signed_in, raising=False)
    # The REST door the webapp's banner reads: the server's last answer, unknown before its periodic step's first.
    assert TestClient(app).get("/api/v1/auth/me").json()["release"]["state"] == "unknown"
    release_notice.refresh_release()
    served = TestClient(app).get("/api/v1/auth/me").json()["release"]
    assert served["state"] == "security" and "GHSA-x" in served["said"]["label"], served
    # The terminal's entry line, and the embedded run's readout.
    cli_main._say_release()
    told: list[str] = []
    await embedded_run._tell_release(told.append)
    assert "GHSA-x" in capsys.readouterr().err and "GHSA-x" in told[0], told
