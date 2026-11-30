from __future__ import annotations

from pydantic import SecretStr

from promptpotter.config.settings import ENV_FILE, settings
from promptpotter.infrastructure.store.io import write_text


def keep_api_key(key: str) -> None:
    """The key lands in the `.env` the settings read, and in this process's settings."""
    write_text(ENV_FILE, f"OPENROUTER_API_KEY={key}\n")
    settings.OPENROUTER_API_KEY = SecretStr(key)
