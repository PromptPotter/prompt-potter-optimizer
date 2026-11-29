"""The sole scoring gateway and its one pass driver (`drive_pass`): every walk of the backend is
opened, taken and kept here, and every pass's bracket on its cycle's ledger is `pass_bracket`.
A pass is its `DrivenPass`, and each walk answers its own facts (`Walk.sheet`, `.signal`, `.stopped`)."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Hashable, Iterator, Mapping
from contextlib import contextmanager
from typing import TYPE_CHECKING, NamedTuple

from promptpotter.application.scoring.turns import CatchUps, PhaseEnd, Turn, run_walks
from promptpotter.application.scoring.walk import Walk, WalkOpening, open_walk
from promptpotter.domain.bank import Sample
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.run_scope import run_scope, scoped
from promptpotter.shared.errors import SendRefusedError
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.scoring.race_protocol import Decider
    from promptpotter.application.session import Session


class DrivenPass[K: Hashable](NamedTuple):
    """Its walks, how the phase ended, and the run stop it ended on: a cut its walks kept, or the
    stop a keeping pass (`Pass.keeps`) ended short on, which its caller raises."""

    walks: dict[K, Walk | None]
    end: PhaseEnd
    halt: BaseException | None

    @property
    def only(self) -> Walk:
        """The walk of a pass opened on one point."""
        (walk,) = self.walks.values()
        assert walk is not None, "a one-point pass opens its walk"
        return walk


@contextmanager
def pass_bracket(enter: PhaseRecord) -> Iterator[None]:
    """Entered before its first walk opens, exited after its last call landed, whatever ends it."""
    append_record(enter)
    try:
        yield
    finally:
        append_record(PhaseRecord(phase=enter.phase, step="exit", round=enter.round))


async def drive_pass[K: Hashable](
    openings: Mapping[K, WalkOpening | None],
    session: Session,
    *,
    kind: MeasurementRole,
    keep_cut: bool = False,
    race: Decider[K] | None = None,
    catch_ups: CatchUps | None = None,
    on_turn: Callable[[K, Turn], None] | None = None,
    on_decided: Callable[[K, Walk | None], None] | None = None,
) -> DrivenPass[K]:
    """Walks opened inside the kind's filing (`Pass.spend`), so each cell's context copy carries it.
    A keeping pass keeps its cut; *keep_cut* keeps one its kind would not (a partial election)."""
    row = PASSES[kind]
    with scoped(filed_as=row.spend or run_scope().filed_as):
        walks = {
            key: None if opening is None else open_walk(opening, session, kind=kind)
            for key, opening in openings.items()
        }
        try:
            end = await run_walks(
                walks,
                session,
                keep_cut=keep_cut or row.keeps,
                catch_ups=catch_ups,
                race=race,
                on_turn=on_turn,
                on_decided=on_decided,
            )
        except (KeyboardInterrupt, asyncio.CancelledError, StopLoop, SendRefusedError) as halt:
            if not row.keeps:
                raise
            return DrivenPass(walks, PhaseEnd(None, {}), halt)
    return DrivenPass(walks, end, end.stop)


def reread_cells(
    search_point: JobSearchPoint, dataset: list[Sample], session: Session, *, kind: MeasurementRole
) -> CellSheet:
    """The rows a walk of *dataset* would take free off the archive, graded as it takes them."""
    ctx = open_walk(WalkOpening(search_point, dataset, None), session, kind=kind).ctx
    return ctx.scorer.sheet(
        replay.replayed() for s in dataset if ctx.rereads(s) and (replay := ctx.replay(s))
    )
