"""The push to main: CI's word on the pushed tip (`scripts/gate.py::_prove_tips`)."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import gate
import pytest

_URL = "https://github.com/PromptPotter/prompt-potter-optimizer/actions/runs/1"
_TIP = "a" * 40
_REFS = f"refs/heads/main {_TIP} refs/heads/main {'b' * 40}\n"


# 1. A push to main passes on CI's success on that very tip, and on nothing else.
def test_a_push_to_main_passes_on_ci_success_alone(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    listed: list[list[str]] = []

    def answers(said: tuple[int, str] | None) -> Callable[..., tuple[int, str]]:
        def gh(argv: Sequence[str], *_: object, **__: object) -> tuple[int, str]:
            listed.append(list(argv))
            if said is None:
                raise FileNotFoundError(argv[0])
            return said

        return gh

    for said, passes in (
        ((0, f"completed success {_URL}"), True),
        ((0, f"completed failure {_URL}"), False),
        ((0, f"completed cancelled {_URL}"), False),
        ((0, f"in_progress  {_URL}"), False),
        ((0, f"queued  {_URL}"), False),
        ((0, ""), False),
        ((1, "error connecting to api.github.com"), False),
        (None, False),
    ):
        monkeypatch.setattr(gate, "run", answers(said))
        assert gate._prove_tips(_REFS) == (0 if passes else 1), said
        refusal = capsys.readouterr().out
        assert (refusal == "") is passes, said
        if not passes:
            assert _TIP in refusal and "gh pr checks" in refusal, said
        if said and _URL in said[1] and not passes:
            assert _URL in refusal, said
    # The tip is what CI is asked about, never the main it lands on.
    assert {argv[argv.index("--commit") + 1] for argv in listed} == {_TIP}
