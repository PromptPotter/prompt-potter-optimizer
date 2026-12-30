from pydantic import SecretStr

from promptpotter.config.settings import ENV_FILE, settings
from promptpotter.infrastructure.llm.registry import host_key, providers
from promptpotter.infrastructure.store.io import write_text


def lacks_api_key() -> bool:
    """No provider key in the settings and no `.env` to hold one: a first run asks for a key."""
    return not ENV_FILE.exists() and not any(map(host_key, providers()))


def keep_api_key(key: str) -> None:
    """The key lands in the `.env` the settings read, and in this process's settings."""
    write_text(ENV_FILE, f"OPENROUTER_API_KEY={key}\n")
    settings.OPENROUTER_API_KEY = SecretStr(key)
