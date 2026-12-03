from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import replace

from promptpotter.application.pipeline_resolve import drawn_partition, resolved
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign import CampaignCycle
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


def walks_sheet(
    stores: Stores, walks: Iterable[IndividualWalk[WalkedCell]], scorer: Scorer, scope: RoleScope
) -> CellSheet:
    """One individual's graded rows over its *walks* in *scope*, one per sample."""
    return walked_rows(stores, individual_cells(walks, scope), scorer).standing()


class LineCells:
    """A line's graded cells per individual, over its walks as `line_walks` keyed them."""

    def __init__(
        self, stores: Stores, walks: Mapping[str, list[IndividualWalk[WalkedCell]]], scorer: Scorer
    ) -> None:
        self._stores, self._scorer, self._walks = stores, scorer, walks

    def sheet(self, individual_id: str, scope: RoleScope = RoleScope.REPORT) -> CellSheet:
        return walks_sheet(self._stores, self._walks.get(individual_id, ()), self._scorer, scope)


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


def files_due(
    own: Collection[int],
    landed: Mapping[int, int],
    on_disk: Collection[int],
    written: Mapping[int, int] | None,
    at_offset: int,
) -> tuple[set[int], list[int], dict[int, int]]:
    """``(stale, due, kept)``: the files of rounds no longer standing, the rounds whose landed close
    is not the one their file holds, and the standing rounds' files by their close's offset.
    *written* is ``None`` before a process's first sync: a file a past process wrote holds its
    close, and the line at *at_offset*, just landed, is never written."""
    if written is None:
        written = {n: at for n, at in landed.items() if n in on_disk and at < at_offset}
    kept = {n: at for n, at in written.items() if n in own}
    due = [n for n, at in landed.items() if kept.get(n) != at]
    return {n for n in on_disk if n not in own}, due, kept


class RoundFileProjection(Projection):
    """The ONE writer of ``rounds/round_NNNN.json``, a view of the cycle's own standing rounds: at
    each line that moves them (`MOVES_ROUNDS`) a round no longer standing loses its file and a round
    whose close moved is written as the round read answers it, so a round the read refuses has no
    file, and a disk fault is its ledger's warning as any projection's is."""

    derives = "rounds/round_NNNN.json"
    takes = MOVES_ROUNDS

    def __init__(self, stores: Stores, at: CampaignCycle) -> None:
        self._stores, self._at, self._hop = stores, at, at.hop
        self._layout = stores.campaigns.layout(at.hop)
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
        numbered = {n for path in on_disk if (n := round_number(path)) is not None}
        stale, due, written = files_due(own, landed, numbered, self._written, self.at_offset)
        self._written = written
        for path in on_disk:
            if round_number(path) in stale:
                unlink_robust(path)
        # Off the records, as every outside reader: a criterion lock moves them, never a held session.
        scorer = resolved(self._stores, self._at).scorer
        for n in due:
            written[n] = landed[n]
            path = self._layout.round_file(n)
            try:
                closed = closed_round(self._stores, self._hop, n, scorer, moment=None)
            except NotFoundError:
                # The round read refuses it, so its file says nothing either.
                unlink_robust(path)
                continue
            if closed is not None:
                write_json(path, closed.model_dump(mode="json"))
