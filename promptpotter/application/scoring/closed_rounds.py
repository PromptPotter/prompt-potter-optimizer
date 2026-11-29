from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import replace

from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.application.session import SessionState
from promptpotter.domain.bank import Bank
from promptpotter.domain.command_kinds import MINT_FRESH, CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import MOVES_ROUNDS, OWN_ROUNDS
from promptpotter.domain.pass_kinds import IndividualWalk, individual_cells
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.round import Round, RoundRows
from promptpotter.domain.scoring import CellSheet, MeasuredCell, Scorer, WalkedCell
from promptpotter.infrastructure.store.archive_queries import walked_answers
from promptpotter.infrastructure.store.io import unlink_robust, write_json
from promptpotter.infrastructure.store.layout import ROUND_GLOB, round_number
from promptpotter.infrastructure.store.read_model import Moment, Projection, derived, read_line
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.measurement_context import RoleScope


def walked_rows(stores: Stores, cells: Sequence[WalkedCell], scorer: Scorer) -> CellSheet:
    """Replicates kept (one row per sample is ``CellSheet.standing``); the sheet is shared, so read-only."""
    replayed = {answer: was for _, answer, was in cells}

    def read(facts: MeasuredCell, was_replayed: bool) -> MeasuredCell:
        # Stamped BEFORE the grade, as the walk does: a formula may read the clock.
        return facts.replayed() if was_replayed else replace(facts, cached=False)

    def grade() -> CellSheet:
        return scorer.sheet(
            read(facts, replayed[answer])
            for facts in walked_answers(stores, cells)
            if (answer := facts.answer) is not None
        )

    return derived(
        ("walked_rows", stores.archive.base_dir, scorer.id, tuple(cells)),
        sig=stores.archive.files_signature({answer.partition(".")[0] for answer in replayed}),
        compute=grade,
    )


class LineCells:
    """A line's graded cells per individual: its walks keyed once at the read, so a reader asking
    every individual visits each walk once, never every walk per individual."""

    def __init__(
        self, stores: Stores, walks: Iterable[IndividualWalk[WalkedCell]], scorer: Scorer
    ) -> None:
        self._stores, self._scorer = stores, scorer
        self._walks: dict[str, list[IndividualWalk[WalkedCell]]] = {}
        for walk in walks:
            self._walks.setdefault(walk.individual_id, []).append(walk)

    def sheet(self, individual_id: str, scope: RoleScope = RoleScope.REPORT) -> CellSheet:
        walks = self._walks.get(individual_id, [])
        measured = individual_cells(walks, individual_id, scope)
        return walked_rows(self._stores, measured, self._scorer).standing()


def cycle_bank(stores: Stores, hop: CycleHop) -> Bank:
    bank = stores.tenant_datasets.bank(drawn_partition(stores.campaigns, hop).dataset_hash)
    if bank is None:
        raise NotFoundError(f"cycle {hop.cycle_id} names no bank still held")
    return bank


def closed_rounds(
    stores: Stores,
    hop: CycleHop,
    scorer: Scorer,
    *,
    before_round: int | None = None,
    moment: Moment | None,
) -> list[Round]:
    """What a round IS to a resume, a fork and a served read; ``rounds/round_NNNN.json`` is a checkout of it."""
    return [
        _with_rows(stores, hop, close, scorer)
        for n, close in stores.campaigns.standing_rounds(hop, moment=moment).rounds.items()
        if before_round is None or n < before_round
    ]


def closed_round(
    stores: Stores,
    hop: CycleHop,
    round_num: int,
    scorer: Scorer,
    *,
    moment: Moment | None,
) -> Round | None:
    close = stores.campaigns.standing_rounds(hop, moment=moment).rounds.get(round_num)
    return None if close is None else _with_rows(stores, hop, close, scorer)


def _with_rows(stores: Stores, hop: CycleHop, close: RoundClosedRecord, scorer: Scorer) -> Round:
    def rows(cells: list[WalkedCell]) -> CellSheet:
        walked = {key for key, _, _ in cells}
        taken = walked_rows(stores, cells, scorer)
        if len(taken) != len(walked):
            kept = {cell.key for cell in taken}
            # The origin has no round before it: only a fresh campaign measures it again.
            before = NextAct(
                kind=CommandKind.START_RUN, field="mode.from_round", value=close.round - 1
            )
            again = "a run resumed from before it" if close.round else "only a fresh campaign"
            raise NotFoundError(
                f"round {close.round} of cycle {hop.cycle_id} closed on answers the measurement "
                f"archive no longer holds (samples {sorted(walked - kept)}). Its rows "
                f"cannot be read back; {again} walks it again.",
                next_acts=(before if close.round else MINT_FRESH,),
            )
        return taken

    sheets = RoundRows(
        cells={k: rows(v) for k, v in close.cells.items()},
        panel={k: rows(v) for k, v in close.panel_cells.items()},
    )
    return close.read_back(sheets)


class RoundFileProjection(Projection):
    """The ONE writer of ``rounds/round_NNNN.json``, a view of the cycle's own standing rounds: at
    each line that moves them (`MOVES_ROUNDS`) a round no longer standing loses its file and a round
    whose close moved is written as the round read answers it, so a round the read refuses has no
    file, and a disk fault is its ledger's warning as any projection's is."""

    derives = "rounds/round_NNNN.json"
    takes = MOVES_ROUNDS

    def __init__(self, stores: Stores, hop: CycleHop, state: SessionState) -> None:
        self._stores, self._hop, self._state = stores, hop, state
        self._layout = stores.campaigns.layout(hop)
        # Each round's file by the offset of the close it holds; `None` until the first sync.
        self._written: dict[int, int] | None = None

    def feed(self, record: CycleRecord) -> None:
        if isinstance(record, MOVES_ROUNDS):
            self._sync()

    def _sync(self) -> None:
        own = read_line(self._layout.cycle_dir, OWN_ROUNDS).rounds
        landed = {n: at for n, close in own.items() if (at := close.at_offset) is not None}
        rounds = self._layout.rounds
        on_disk = sorted(rounds.glob(ROUND_GLOB)) if rounds.exists() else []
        for path in on_disk:
            if (n := round_number(path)) is not None and n not in own:
                unlink_robust(path)
        if self._written is None:
            # A file a past process wrote holds its close; the line just landed is never written.
            held = {round_number(path) for path in on_disk}
            self._written = {n: at for n, at in landed.items() if n in held and at < self.at_offset}
        written = self._written = {n: at for n, at in self._written.items() if n in own}
        scorer = self._state.scoring.scorer
        for n, at in landed.items():
            if written.get(n) == at:
                continue
            written[n] = at
            path = self._layout.round_file(n)
            try:
                closed = closed_round(self._stores, self._hop, n, scorer, moment=None)
            except NotFoundError:
                # The round read refuses it, so its file says nothing either.
                unlink_robust(path)
                continue
            if closed is not None:
                write_json(path, closed.model_dump(mode="json"))
