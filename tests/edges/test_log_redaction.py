"""No secret reaches a log line, and the run process log is never served
(`promptpotter/config/log_redaction.py`)."""

import logging
import sys

import pytest
from pydantic import SecretStr

from promptpotter.application.cycle_files import FileScope, read_cycle_file
from promptpotter.config import log_redaction
from promptpotter.config import settings as settings_mod
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import NotFoundError

pytestmark = pytest.mark.usefixtures("served_home")


def test_the_run_process_log_is_the_runtimes_and_never_served(built_stores: Stores) -> None:
    # It holds host paths, the backend URL and tracebacks.
    logged = CycleHop(campaign_id="camp-logged", cycle_id="cycle_logged")
    job_log = CycleLayout(cycle_dir_for(built_stores.base_dir, logged)).job_log
    job_log.parent.mkdir(parents=True)
    job_log.write_text("Traceback: /srv/promptpotter backend=http://10.0.0.5\n", encoding="utf-8")
    hidden_at: tuple[tuple[FileScope, str], ...] = (
        ("cycle", ".runtime/job.log"),
        ("campaign", f"cycles/{logged.cycle_id}/.runtime/job.log"),
    )
    for scope, hidden in hidden_at:
        with pytest.raises(NotFoundError):
            read_cycle_file(built_stores, (logged,), scope=scope, file=hidden)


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
