from __future__ import annotations

import enum
from typing import Self

from promptpotter.application.commands.dispatcher import Applier, DispatchedToDraft
from promptpotter.application.datasets.draft_build import DraftCampaignWire, kept_draft_wire
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.origin_resolve import resolve_origin_turn
from promptpotter.application.pipeline_resolve import (
    draft_pipeline,
    draft_source,
    source_served,
)
from promptpotter.domain.checkin_draft import OriginResolution
from promptpotter.domain.command_payloads import ResolveOriginPayload
from promptpotter.domain.failures import OptimizerPromptParseError
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.errors import (
    ConflictError,
    OptimizerTimeoutError,
    PotterError,
    ServiceUnavailableError,
)

# The refusal of a turn no draft owes: a door that sent an empty answer reads it as "no turn".
RESOLVER_NOT_OWED = "resolver_not_owed"


class TurnFailure(enum.StrEnum):
    """Why a paid check-in turn set nothing up, served as `resolver_failed`'s `details.cause` with
    its sentence: the exception's own text rides as its chained cause, never the operator's."""

    said: str

    def __new__(cls, cause: str, said: str) -> Self:
        failure = str.__new__(cls, cause)
        failure._value_ = cause
        failure.said = said
        return failure

    UNPARSED = "reply_unparsed", "The check-in's model answered out of its form twice."
    TIMED_OUT = "timed_out", "The check-in's model did not answer in time."
    FAILED = "failed", "The check-in turn failed before it answered."

    @classmethod
    def of(cls, exc: Exception) -> TurnFailure:
        if isinstance(exc, OptimizerPromptParseError):
            return cls.UNPARSED
        return cls.TIMED_OUT if isinstance(exc, OptimizerTimeoutError) else cls.FAILED


class ResolveOriginResponse(StrictModel):
    """One resolver turn's outcome: the checklist state it left and the post-apply draft."""

    resolution: OriginResolution
    draft: DraftCampaignWire


async def resolve_origin(
    dispatched: DispatchedToDraft[ResolveOriginPayload],
) -> Applier[ResolveOriginResponse]:
    stores = dispatched.dispatcher.stores
    draft_id = dispatched.payload.draft_id
    draft = owned_draft(stores, draft_id)
    # Decided here for every door, before anything is filed: only the operator's re-run buys a
    # turn the draft does not owe.
    if not (dispatched.payload.rerun or draft.resolver_owed()):
        raise ConflictError(
            "No check-in turn is owed: a turn already set this draft up, or its prompts are "
            "authored. Re-run the check-in to buy one.",
            code=RESOLVER_NOT_OWED,
        )
    # Before the paid call: the turn's prompt slots are the chain's declared prompt fields.
    served = await source_served(stores, draft_source(stores, draft))
    pipeline = draft_pipeline(stores, draft, served)

    async def _apply() -> ResolveOriginResponse:
        try:
            turned = await resolve_origin_turn(stores=stores, draft=draft, pipeline=pipeline)
        except PotterError:
            raise
        except Exception as exc:
            cause = TurnFailure.of(exc)
            raise ServiceUnavailableError(
                f"{cause.said} It set nothing up; re-run the check-in to buy another turn.",
                code="resolver_failed",
                details={"cause": cause},
            ) from exc
        # A turn writes no field the pipeline reads, so the declaration read before it holds.
        wire = await kept_draft_wire(stores, turned, served)
        return ResolveOriginResponse(resolution=turned.resolution, draft=wire)

    # Its end keeps the turn's answer: a deduped retry re-spends no LLM call, after a mint too.
    return Applier(_apply)
