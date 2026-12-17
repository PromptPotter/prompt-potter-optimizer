"""A health poll's refusal stops at once and is told once, and the probes reach only the offered backends
(`promptpotter/application/health.py`, `promptpotter/presentation/admin_bot.py`)."""

import asyncio
import time
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root
from offline_world import Router
from pydantic import SecretStr

from promptpotter.application import health, notices
from promptpotter.config import settings as settings_mod
from promptpotter.config.settings import settings
from promptpotter.presentation import admin_bot


@pytest.mark.usefixtures("offline")
def test_a_refused_poll_stops_at_once_and_its_refusal_is_told_once_until_a_poll_is_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, offline: Router, caplog: pytest.LogCaptureFixture
) -> None:
    # No probe of Telegram second-guesses the refusal (none sees a second poller); a blip is retried.
    bot_token = "123456:telegram-bot-token-xyz"
    monkeypatch.setattr(settings_mod.settings, "ADMIN_BOT_TELEGRAM_TOKEN", SecretStr(bot_token))

    told: list[str] = []

    def tell(text: str, **_: bool) -> bool:
        told.append(text)
        if text.startswith("✓"):
            raise EOFError  # seen enough: the channel is held again
        return True

    slept: list[float] = []

    def sleep(seconds: float) -> None:
        slept.append(seconds)
        if len(slept) == 3:
            raise EOFError

    def polled(status: int, body: dict[str, Any]) -> list[float]:
        offline.token_endpoints[f"api.telegram.org/bot{bot_token}/getUpdates"] = (status, body)
        slept.clear()
        with pytest.raises(EOFError):
            admin_bot.run_bot(fact_root(), bot_token, "1", None)
        return list(slept)

    with monkeypatch.context() as box:
        box.setattr(time, "sleep", sleep)
        box.setenv("PROMPTPOTTER_HOME", str(tmp_path / "bot-box"))
        box.setattr(notices, "notify_operator", tell)
        box.setattr(notices, "check_and_tell", lambda _root: [])
        box.setattr(notices, "forward_trail_to_briefing", lambda _root: False)
        box.setattr(notices, "tell_power", lambda _root, was: was)
        box.setattr(notices, "tell_visits_digest", lambda _root: None)
        for method, result in (("getMe", {"username": "potter_bot"}), ("getWebhookInfo", {})):
            offline.token_endpoints[f"api.telegram.org/bot{bot_token}/{method}"] = (200, {"ok": True, "result": result})
        caplog.clear()
        assert admin_bot._RETRY_BACKOFF_S not in polled(409, {}), "a refused poll was retried"
        assert len(told) == 1 and "channel:telegram" in told[0], "the poll's refusal went untold"
        assert admin_bot._RETRY_BACKOFF_S not in polled(401, {}), "a refused token was retried"
        assert len(told) == 1, "a refusal standing already was told again"
        checked = asyncio.run(health.check(fact_root()))
        (channel,) = [c for c in checked if c.probe.name == "channel:telegram"]
        assert channel.reading.state == "broken" and channel.change is None, (
            "a probe second-guessed the poll's own refusal"
        )
        assert polled(502, {}) == [admin_bot._RETRY_BACKOFF_S] * 3, "a blip stopped the poll"
        assert polled(200, {"ok": True, "result": []}) == [], "guard: an answer is polled on"
        assert len(told) == 2, "an answered poll left its channel's refusal standing"
    assert not [r for r in caplog.records if r.exc_info], "a poll attempt logged a traceback"


@pytest.mark.usefixtures("built_stores")
def test_health_probes_only_the_backends_the_offer_reaches(monkeypatch: pytest.MonkeyPatch) -> None:
    def backends() -> set[str]:
        return {p.name.split(":")[1] for p in health.probes(fact_root()) if p.name.startswith("backend:")}

    everywhere = backends()
    monkeypatch.setattr(settings, "DATASET_OFFER", "email-tagging")
    assert backends() == {"termnorm"} < everywhere, "health probed a backend no offered dataset names"


@pytest.mark.usefixtures("built_stores")
def test_the_served_health_says_what_each_probe_stands_on_now_its_words_included(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A served `held "admits <old host>"` after the host moved, or `held` with no origin, hides a door answering 421.
    root = fact_root()

    def served(name: str) -> tuple[object, object]:
        row = health.briefing(root)[name]
        return row["state"], row["said"]

    for origin, standing in [
        ("https://app.example.com", ("held", "admits app.example.com")),
        ("https://new.example.com", ("held", "admits new.example.com")),
        ("", ("unverified", "no PUBLIC_ORIGIN: the MCP door answers 421 to every host")),
    ]:
        monkeypatch.setattr(settings, "PUBLIC_ORIGIN", origin)
        assert served("door:mcp") == standing, origin
    assert "door:mcp" in health.verdict(root).unverified
    # A filed probe whose words change is filed again: the served row is the last read's, not the first's.
    token = "123456:telegram-bot-token-xyz"
    monkeypatch.setattr(settings, "ADMIN_BOT_TELEGRAM_TOKEN", SecretStr(token))
    for refused in ("HTTP 401", "HTTP 409", "HTTP 409"):
        checked = health.poll_answered(root, token, refused)
    assert checked.change is None, "the same words were filed twice"
    assert health.briefing(root)["channel:telegram"]["said"] == "refused: HTTP 409"
