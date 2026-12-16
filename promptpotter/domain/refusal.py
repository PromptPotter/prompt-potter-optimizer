"""THE refusal value: what every door serves for a `shared/errors.py::PotterError` (REST's
`main.py::ErrorEnvelope`, MCP's error data and `tools/call` error result, the terminal's `--json`),
each door only rendering it, and what a store holds beside what it serves."""

from typing import Any, Never

from pydantic import Field

from promptpotter.domain.account_words import refusal_words
from promptpotter.domain.command_kinds import NextAct
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import FiledCode, PotterError, served_row


class Refusal(FrozenModel):
    """A refusal as served: the rest of the answer it rides in serves on beside it."""

    code: FiledCode = Field(description="The code a client branches on: the refusal's kind.")
    message: str = Field(description="The sentence an operator reads, naming its remedy; never a verb or flag.")
    details: dict[str, Any] = Field(description="The refusal's facts, by name.")
    next_acts: tuple[NextAct, ...] = Field(
        default=(), description="The acts past it, as a stop's; each door spells its own."
    )
    notes: tuple[str, ...] = Field(
        default=(), description="What the refusal's path left past its sentence, each line as said."
    )

    @classmethod
    def of(cls, refused: PotterError) -> Refusal:
        if isinstance(refused, RefusalError):
            return refused.refusal
        return cls(
            code=refused.code,
            message=refusal_words(refused),
            details=refused.details,
            # An error below `domain/` carries a kindless act, served as the act it is.
            next_acts=tuple(a if isinstance(a, NextAct) else NextAct(**a.model_dump()) for a in refused.next_acts),
            notes=tuple(getattr(refused, "__notes__", ())),
        )


class RefusalError(PotterError[Never]):
    """A kept `Refusal` raised as itself (a command's end read again): every door serves it whole,
    its acts and notes with it, under its filed code's status (`served_row`), a retired code's too."""

    def __init__(self, refusal: Refusal) -> None:
        super().__init__(refusal.message, details=refusal.details)
        self.code, _status = served_row(refusal.code)
        # A code no group holds is served as the fault it is, its sentence and facts as filed.
        self.refusal = Refusal(**{**dict(refusal), "code": self.code})
