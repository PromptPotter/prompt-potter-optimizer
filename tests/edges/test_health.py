"""A health poll's refusal stops at once and is told once, the probes reach only the offered backends, and
a checkout's built page reads broken once its tree moves (`promptpotter/application/health.py`,
`promptpotter/presentation/admin_bot.py`)."""

import asyncio
import json
import subprocess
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

pytestmark = pytest.mark.usefixtures("served_home")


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


def test_a_first_file_in_a_directory_made_after_a_load_breaks_the_kept_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A directory no listed file sits in went unstatted, so its first file left "held" on a moved tree.
    def git(*argv: str) -> str:
        return subprocess.run(["git", *argv], cwd=tmp_path, check=True, capture_output=True, text=True).stdout

    git("init", "-q")
    (tmp_path / ".gitignore").write_text("webapp/out/\n", encoding="utf-8")
    (tmp_path / "webapp" / "out").mkdir(parents=True)
    (tmp_path / "webapp" / "main.ts").write_text("export {};\n", encoding="utf-8")
    git("add", "-A")
    tree = git("write-tree", "--prefix=webapp/").strip()
    (tmp_path / "webapp" / "out" / health.BUILD_SOURCE).write_text(json.dumps({"webapp_tree": tree}), encoding="utf-8")
    monkeypatch.setattr(health, "source_checkout_root", lambda: tmp_path)
    monkeypatch.setattr(health, "webapp_static_root", lambda: tmp_path / "webapp" / "out")
    monkeypatch.setattr(health, "_kept", {})

    assert (said := health.webapp_bundle()) is not None and said.state == "held", said
    (tmp_path / "webapp" / "x").mkdir()
    assert (said := health.webapp_bundle()) is not None and said.state == "held", said
    (tmp_path / "webapp" / "x" / "first.ts").write_text("export {};\n", encoding="utf-8")
    assert (said := health.webapp_bundle()) is not None and said.state == "broken", said
