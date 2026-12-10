"""The seal's format, pinned by a known answer (`promptpotter/infrastructure/identity/sealing.py`)."""

import functools

from promptpotter.infrastructure.identity import sealing
from rules.security_values import _seal_refuses


def test_the_seal_format_is_pinned_by_a_known_answer() -> None:
    # A format drift would read every box's sealed keys as tampered.
    key, bound = bytes(range(32)), ("acct", "groq", "2026-11-27T00:00:00Z")
    vector = "AYUB7SdNPU27hS45judFYdLA4unXoDlwgVDHphK79f3ZqBTbJcNoqOK0kgzak51tmihq6JYA6knUrg7rEltlraJBjp_GpFU4"
    assert sealing.unseal(key, vector, bound=bound) == "sk-known-answer"
    for moved in (("other", *bound[1:]), (bound[0], "openai", bound[2]), (*bound[:2], "2026")):
        opened = functools.partial(sealing.unseal, key, vector, bound=moved)
        assert _seal_refuses(opened), f"opened as {moved}"
    assert _seal_refuses(lambda: sealing.unseal(bytes(32), vector, bound=bound)), "another key"
    assert sealing.file_tag(key, ["acct", "groq"]) == "IA6OqGvg7TIevXcAziMngupVEhz_DLzd335BRP1laNM="
