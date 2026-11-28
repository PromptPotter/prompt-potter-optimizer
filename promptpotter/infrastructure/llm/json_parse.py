from __future__ import annotations

import logging
from typing import Any

import httpx
from json_repair import repair_json
from pydantic import BaseModel

logger = logging.getLogger(__name__)


def try_parse_json(content: str, provider: str) -> Any | None:
    text = content.strip()
    # Groq and Kimi emit a fence even under ``response_format=json``.
    if text.startswith("```"):
        first_nl = text.find("\n")
        if first_nl != -1:
            text = text[first_nl + 1 :]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
    try:
        return repair_json(text, return_objects=True)
    except ValueError:
        logger.debug("%s response not valid JSON: %s", provider, content[:200])
        return None


def _unwrap_single_element_list(parsed: Any) -> Any:
    # Groq/openai-oss occasionally wraps the object in a one-element list; every model is a root object.
    if isinstance(parsed, list) and len(parsed) == 1 and isinstance(parsed[0], dict):
        return parsed[0]
    return parsed


def parse_response_content(
    content: str,
    response_model: type[BaseModel] | None,
    response_schema: dict[str, Any] | None,
    provider_name: str,
) -> Any | None:
    if not content or not content.strip():
        # An EMPTY body raises here rather than leaking past the schema guard as ``parsed=None``.
        if response_model is not None:
            response_model.model_validate(None)
        return None
    if response_model is None and response_schema is None:
        return None
    parsed = try_parse_json(content, provider_name)
    if response_model is None:
        return parsed
    if parsed is None:
        raise ValueError(
            f"{provider_name} returned unparseable JSON for {response_model.__name__}: "
            f"{content[:500]!r}"
        )
    parsed = _unwrap_single_element_list(parsed)
    return response_model.model_validate(parsed)


def failed_generation(exc: httpx.HTTPStatusError) -> str | None:
    """The generation Groq's `json_validate_failed` 400 refused, which the reply's own parse reads."""
    if exc.response.status_code != 400 or "json_validate_failed" not in exc.response.text:
        return None
    error = exc.response.json().get("error")
    generated = error.get("failed_generation") if isinstance(error, dict) else None
    return generated if isinstance(generated, str) else None
