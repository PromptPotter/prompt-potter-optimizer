import sys

from promptpotter.application.first_run import keep_api_key, lacks_api_key
from promptpotter.config.settings import ENV_FILE, settings


def ensure_api_key() -> None:
    if not sys.stdin.isatty() or not lacks_api_key():
        return
    print(
        f"\nNo API key found. {settings.BRAND_SHORT_NAME} routes the optimizer LLM through "
        "OpenRouter by default (the optimizer prompt is too large for "
        "Groq's free tier). Get a key at https://openrouter.ai/keys.",
        file=sys.stderr,
    )
    try:
        key = input("Paste your OpenRouter API key (or press Enter to skip): ").strip()
    except EOFError, KeyboardInterrupt:
        print("", file=sys.stderr)
        return
    if not key:
        print("Skipping. Set OPENROUTER_API_KEY in .env or your shell before running again.", file=sys.stderr)
        return
    keep_api_key(key)
    print(f"Wrote {ENV_FILE}.", file=sys.stderr)
