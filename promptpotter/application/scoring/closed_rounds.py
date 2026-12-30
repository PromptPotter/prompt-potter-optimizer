from collections.abc import Collection, Mapping

from promptpotter.application.pipeline_resolve import drawn_partition, resolved
from promptpotter.application.session import drawn_bank
from promptpotter.domain.archive_row import FiledAnswer
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.command_kinds import MINT_FRESH, CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import MOVES_ROUNDS, CycleState
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.pass_kinds import IndividualWalk, individual_cells
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.round import Round, RoundRows
from promptpotter.domain.scoring import CellSheet, GradedCell, MeasuredCell, WalkedCell
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.archive_queries import walked_answers
from promptpotter.infrastructure.store.io import unlink_robust, write_json
from promptpotter.infrastructure.store.layout import ROUND_GLOB, round_number
from promptpotter.infrastructure.store.lines import derived_rows
from promptpotter.infrastructure.store.read_model import Moment, Projection, read_state
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.measurement_context import RoleScope


def walked_rows(stores: Stores, cells: Collection[WalkedCell], evaluator: Evaluator) -> CellSheet:
    """Replicates kept (one row per sample is ``CellSheet.standing``). A configuration's rows are one kept answer, each
    signed by its filed answer; they are shared, so read-only."""
    archive = stores.archive
    filed = archive.filed(at.answer for at in cells)
    signed: dict[str, dict[WalkedCell, FiledAnswer]] = {}
    for at in cells:
        if at.answer in filed:
            signed.setdefault(at.answer.partition(".")[0], {})[at] = filed[at.answer]
    graded: dict[WalkedCell, GradedCell] = {}
    for file_key, rows in signed.items():
        graded |= derived_rows(
            ("walked_rows", archive.base_dir, evaluator.digest, file_key),
            rows,
            lambda at: evaluator.grade(filed[at.answer].cell.as_walked(at)),
            lambda cell: map(stores.evaluator_reuse.path, cell.awaits()),
        )
    return evaluator.graded(graded[at] for at in cells if at in graded)


class LineCells:
    """A line's graded cells per individual, over its walks as `line_walks` keyed them."""

    def __init__(
        self, stores: Stores, walks: Mapping[str, list[IndividualWalk[WalkedCell]]], evaluator: Evaluator
    ) -> None:
        self._stores, self._evaluator, self._walks = stores, evaluator, walks

    def sheet(self, individual_id: str, scope: RoleScope = RoleScope.REPORT) -> CellSheet:
        cells = individual_cells(self._walks.get(individual_id, ()), scope)
        return walked_rows(self._stores, cells, self._evaluator).standing()


def cycle_bank(stores: Stores, hop: CycleHop) -> Bank:
    return drawn_bank(stores, drawn_partition(stores.campaigns, hop))


def origin_cells(stores: Stores, campaign: Campaign) -> list[MeasuredCell]:
    """The root's origin as its round 0 filed it: what ``rows=origin`` names on every cycle; empty before it closed."""
    close = stores.campaigns.standing_rounds(campaign.root_hop, moment=None).rounds.get(0)
    if close is None:
        return []
    return [cell for cells in close.cells.values() for cell in walked_answers(stores, cells)]


def closed_rounds(
    stores: Stores, hop: CycleHop, evaluator: Evaluator, *, before_round: int | None = None
) -> list[Round]:
    """What a round IS to a resume, a fork and a served read; ``rounds/round_NNNN.json`` is a checkout of it."""
    return [
        _with_rows(stores, hop, close, evaluator)
        for n, close in stores.campaigns.standing_rounds(hop, moment=None).rounds.items()
        if before_round is None or n < before_round
    ]


def closed_round(
    stores: Stores, hop: CycleHop, round_num: int, evaluator: Evaluator, *, moment: Moment | None
) -> Round | None:
    close = stores.campaigns.standing_rounds(hop, moment=moment).rounds.get(round_num)
    return None if close is None else _with_rows(stores, hop, close, evaluator)


def _with_rows(stores: Stores, hop: CycleHop, close: RoundClosedRecord, evaluator: Evaluator) -> Round:
    def rows(cells: list[WalkedCell]) -> CellSheet:
        taken = walked_rows(stores, cells, evaluator)
        if lost := len({at.key for at in cells}) - len(taken):
            # A landing drops an answer it cannot read. The origin has no round before it.
            before = NextAct(kind=CommandKind.START_RUN, field="mode.from_round", value=close.round - 1)
            again = "a run resumed from before it" if close.round else "only a fresh campaign"
            said = f"round {close.round} of cycle {hop.cycle_id} closed on {lost} answer(s) the archive lost"
            raise NotFoundError(f"{said}; {again} walks it again.", next_acts=(before if close.round else MINT_FRESH,))
        return taken

    sheets = RoundRows(cells={k: rows(v) for k, v in close.cells.items()})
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

    def __init__(self, stores: Stores, hop: CycleHop) -> None:
        self._stores, self._hop = stores, hop
        self._layout = stores.campaigns.layout(hop)
        # Each round's file by the offset of the close it holds; `None` until the first sync.
        self._written: dict[int, int] | None = None

    def feed(self, record: CycleRecord) -> None:
        if isinstance(record, MOVES_ROUNDS):
            self._sync()

    def _sync(self) -> None:
        own = read_state(self._layout.cycle_dir, CycleState.own_rounds).rounds
        landed = {n: at for n, close in own.items() if (at := close.at_offset) is not None}
        rounds = self._layout.rounds
        on_disk = sorted(rounds.glob(ROUND_GLOB)) if rounds.exists() else []
        numbered = {n for path in on_disk if (n := round_number(path)) is not None}
        stale, due, written = files_due(own, landed, numbered, self._written, self.at_offset)
        self._written = written
        for path in on_disk:
            if round_number(path) in stale:
                unlink_robust(path)
        if not due:
            return
        # Off the records, as every outside reader: a criterion lock moves them, never a held session.
        evaluator = resolved(self._stores, self._stores.campaigns.campaign_cycle(self._hop)).evaluator
        for n in due:
            written[n] = landed[n]
            path = self._layout.round_file(n)
            try:
                closed = closed_round(self._stores, self._hop, n, evaluator, moment=None)
            except NotFoundError:
                # The round read refuses it, so its file says nothing either.
                unlink_robust(path)
                continue
            if closed is not None:
                write_json(path, filed_dump(closed))
