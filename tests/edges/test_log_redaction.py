"""No secret reaches a log line, and the run process log is never served
(`promptpotter/config/log_redaction.py`)."""

import logging
import sys

import pytest
from pydantic import SecretStr

from promptpotter.config import log_redaction
from promptpotter.config import settings as settings_mod


def test_a_secret_never_reaches_a_log_line_whatever_carries_it(monkeypatch: pytest.MonkeyPatch) -> None:
    # A configured key, a stray key-shaped value, a traceback's URL (httpx puts the bot token in
    # it), and a `SecretStr` no release named yet, in a block read after the filter was (a connector's).
    class Grown(settings_mod.EnvBlock, env_prefix="GROWN_"):
        SOME_FUTURE_WEBHOOK_URL: SecretStr = SecretStr("")

    key, bot, hook = "gsk_redact_me_xxxxxxxxxxxxxxxxxxxxxxx", "123456:telegram-bot", "https://h/x"
    stray = "sk-leakedabcdefghijklmnopqrstuv"
    blocks: list[settings_mod.EnvBlock] = []
    monkeypatch.setattr(settings_mod, "ENV_BLOCKS", blocks)
    monkeypatch.setattr(log_redaction, "ENV_BLOCKS", blocks)
    redaction = log_redaction.SecretRedactionFilter()
    settings_mod.Settings(GROQ_API_KEY=SecretStr(key), ADMIN_BOT_TELEGRAM_TOKEN=SecretStr(bot))
    Grown(SOME_FUTURE_WEBHOOK_URL=SecretStr(hook))
    try:
        raise RuntimeError(f"404 for url 'https://api.telegram.org/bot{bot}/getUpdates'")
    except RuntimeError:
        failed = sys.exc_info()
    for secret, record in (
        (key, logging.LogRecord("t", logging.INFO, "", 0, "auth=%s", (key,), None)),
        (stray, logging.LogRecord("t", logging.INFO, "", 0, f"stray={stray}", None, None)),
        (bot, logging.LogRecord("t", logging.WARNING, "", 0, "poll failed", None, failed)),
        (hook, logging.LogRecord("t", logging.INFO, "", 0, "posting to %s", (hook,), None)),
    ):
        redaction.filter(record)
        assert secret not in logging.Formatter().format(record), f"{secret} reached the log"
