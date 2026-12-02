"""THE refusal value: what every door serves for a `shared/errors.py::PotterError` (REST's
`main.py::ErrorEnvelope`, MCP's error data and `tools/call` error result, the terminal's `--json`),
each door only rendering it, and what a store holds beside what it serves."""

from __future__ import annotations

from typing import Any

from pydantic import Field, field_validator

from promptpotter.domain.account_words import refusal_words
from promptpotter.domain.command_kinds import NextAct
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import PotterError, served_status


class Refusal(FrozenModel):
    """A refusal as served: the rest of the answer it rides in serves on beside it."""

    code: str = Field(description="The code a client branches on: the refusal's kind.")
    message: str = Field(
        description="The sentence an operator reads, naming its remedy and the Account tab it "
        "lives in, where it names one; never a verb or a flag, which its acts carry."
    )
    details: dict[str, Any] = Field(description="The refusal's facts, by name.")
    next_acts: tuple[NextAct, ...] = Field(
        default=(),
        description="The acts past it, as a stop's: each door spells one its own way (the "
        "terminal's verb and flag, the browser's control, the MCP tool its kind names).",
    )
    notes: tuple[str, ...] = Field(
        default=(),
        description="What the refusal's path left past its sentence, each line as said (a fork "
        "stub its withdrawal kept, the datasets a name could have been).",
    )

    @field_validator("code")
    @classmethod
    def _served(cls, code: str) -> str:
        served_status(code)
        return code

    @classmethod
    def of(cls, refused: PotterError) -> Refusal:
        if isinstance(refused, RefusalError):
            return refused.refusal
        return cls(
            code=refused.code,
            message=refusal_words(refused),
            details=refused.details,
            # An error below `domain/` carries a kindless act, served as the act it is.
            next_acts=tuple(
                a if isinstance(a, NextAct) else NextAct(**a.model_dump())
                for a in refused.next_acts
            ),
            notes=tuple(getattr(refused, "__notes__", ())),
        )


class RefusalError(PotterError):
    """A kept `Refusal` raised as itself (a command's end read again): every door serves it whole,
    its acts and notes with it, never a refusal rebuilt from its code and sentence."""

    def __init__(self, refusal: Refusal) -> None:
        super().__init__(refusal.message, code=refusal.code, details=refusal.details)
        self.refusal = refusal
