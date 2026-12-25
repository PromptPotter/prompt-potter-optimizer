"""Where a run files answers and its memory scope is applied; maintenance rewrites the archive itself."""

from collections import Counter
from collections.abc import Callable, Iterable
from functools import partial
from typing import TYPE_CHECKING, Any, ClassVar, NamedTuple, assert_never

from pydantic import Field

from promptpotter.domain.archive_row import ArchiveEntry, FiledAnswer
from promptpotter.domain.bank import Bank
from promptpotter.domain.cycle_line import CAMPAIGN_WALKS, Line, RecordClasses, line_union
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import BOUGHT_ANSWERS, WALKED_ANSWERS
from promptpotter.domain.records.passes import UntakenBoughtRecord
from promptpotter.domain.scoring import MeasuredCell, WalkedCell
from promptpotter.domain.strict_model import FrozenModel, filed_dump
from promptpotter.infrastructure.run_scope import held, run_scope
from promptpotter.infrastructure.store.io import write_jsonl
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile, file_keys, standing
from promptpotter.infrastructure.store.read_model import LedgerIndex, read_line, read_rows
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.infrastructure.store.campaign_store import CampaignStore, CampaignWalk
    from promptpotter.infrastructure.store.stores import Stores


class CampaignWalks(NamedTuple):
    """One campaign's walks, read when memory is: a cycle it forks after the scope is its own too."""

    campaigns: CampaignStore
    campaign_id: str

    def read[V, L](self, line: Line[V, L]) -> L:
        return read_line(self.campaigns.campaign_root_dir(self.campaign_id), line)


class OpenAt(NamedTuple):
    """Optimize: every campaign's answers as filed but what the running campaign's walks bought and
    none took (`UntakenBoughtRecord`), and the ruler version at each round's open. A press moves
    the bill, never the record; ``None``: a read no campaign runs, which leaves nothing out."""

    walks: CampaignWalks | None = None


class ArmOf(NamedTuple):
    """A compare arm or an L4 cell: its campaign's walks alone, and the ruler at ``ruler_version``
    (its comparison's open; 0 for a cell) plus its own campaign's lines since."""

    walks: CampaignWalks
    ruler_version: int


type MemoryScope = OpenAt | ArmOf


def memory_scope() -> MemoryScope:
    """The run scope's: a read outside a run names its own (`run_scope.py::scoped`), never the whole archive by default."""
    if (scope := run_scope().memory) is None:
        raise RuntimeError(
            "no memory scope is named, so what this read remembers is unknown: a run takes its "
            "purpose's at its scope, and a read outside one names its own"
        )
    return scope if isinstance(scope, OpenAt) else held(scope, ArmOf)


class _UntakenBought:
    records: ClassVar[RecordClasses] = (UntakenBoughtRecord,)

    def __init__(self) -> None:
        self._found: set[str] = set()

    def feed(self, record: UntakenBoughtRecord) -> None:
        self._found.update(record.answers)

    def value(self) -> frozenset[str]:
        return frozenset(self._found)


LedgerIndex.readers(_UntakenBought)
_UNTAKEN_BOUGHT = line_union(_UntakenBought, CAMPAIGN_WALKS)


def _left_out(walks: CampaignWalks) -> frozenset[str]:
    """What the campaign's walks bought and none of them took since: its spans' alone."""
    bought = walks.read(_UNTAKEN_BOUGHT)
    taken = walks.read(WALKED_ANSWERS) if bought else frozenset[str]()
    return bought - taken


def _remembered() -> Callable[[FiledAnswer], bool] | None:
    """An open span grows with its ledger, so a walk is remembered once its record lands."""
    match scope := memory_scope():
        case OpenAt(walks=walks):
            if walks is None or not (out := _left_out(walks)):
                return None
            return lambda answer: answer.answer not in out
        case ArmOf(walks=walks):
            own = walks.read(WALKED_ANSWERS)
            return lambda answer: answer.answer in own
        case _:
            assert_never(scope)


def every_campaign_now() -> bool:
    """Whether this task's memory is the whole archive as it stands: the one a shared fold serves."""
    match scope := memory_scope():
        case OpenAt():
            return True
        case ArmOf():
            return False
        case _:
            assert_never(scope)


def buying_cycle(stores: Stores, walk: CampaignWalk, answer: str) -> CycleHop | None:
    """The cycle of *walk*'s campaigns whose own walks bought *answer*, never one that replayed it; ``None`` where none
    it reads did. It reads the ledgers, never memory, so Optimize and Compare read it alike."""
    campaigns = stores.campaigns

    def bought_in(campaign_id: str) -> CycleHop | None:
        hops = campaigns.campaign_cycle_hops(campaign_id)
        return next((hop for hop in hops if answer in campaigns.read(hop, BOUGHT_ANSWERS)), None)

    found = (walk.read(campaign.campaign_id, partial(bought_in, campaign.campaign_id)) for campaign in walk.foldable)
    return next(filter(None, found), None)


def walked_answers(stores: Stores, cells: Iterable[WalkedCell], *, cold: bool) -> list[MeasuredCell]:
    """Rejoined with what a compaction moved where *cold* (`Evaluator.reads_cold`), so no other read pays for it."""
    return [
        (stores.archive.whole(stored) if cold else stored).cell
        for _, answer, _ in cells
        if (stored := stores.archive.answer(answer)) is not None
    ]


def _configurations_on(stores: Stores, bank: Bank, keys: frozenset[str]) -> list[ArchiveEntry]:
    """One entry per configuration filed under any bank measuring *keys*: history is by content."""
    banks = {bank.dataset_hash} | stores.tenant_datasets.banks_sharing(keys)
    first: dict[str, ArchiveEntry] = {}
    for entry in stores.archive.list_all():
        if entry.dataset_hash in banks:
            first.setdefault(entry.config_key, entry)
    return list(first.values())


def bench_reads(stores: Stores, *, bank: Bank, sample_keys: frozenset[str]) -> int:
    """Never memory-scoped, under either purpose: a holdout was spent by every read, on every bank."""
    graded: set[str] = set()
    for entry in _configurations_on(stores, bank, sample_keys):
        if any(answer.role == MeasurementRole.BENCH for answer in stores.archive.measured(entry, sample_keys)):
            graded.add(entry.config_key)
    return len(graded)


def load_population(stores: Stores, entry: ArchiveEntry, bank: Bank, *, cold: bool = False) -> list[FiledAnswer]:
    """The configuration's answers on *bank*'s rows, whichever bank measured them; rejoined with what a compaction
    moved where *cold* (`Evaluator.reads_cold`), so only a grade reading it pays."""
    answers = stores.archive.measured(entry, frozenset(bank.position_of))
    if (remembered := _remembered()) is not None:
        answers = [answer for answer in answers if remembered(answer)]
    held = list(standing(answers).values())
    return [stores.archive.whole(answer) for answer in held] if cold else held


def list_populations(stores: Stores, bank: Bank) -> list[ArchiveEntry]:
    entries = _configurations_on(stores, bank, frozenset(bank.position_of))
    if _remembered() is None:
        return entries
    return [e for e in entries if load_population(stores, e, bank)]


def signed_populations(stores: Stores, bank: Bank) -> list[tuple[ArchiveEntry, list[list[Any]]]]:
    """Each configuration beside what moves its population: its cell files and, for a task remembering its own walks,
    how many of them sit in each (a replay moves no file), or, for one leaving out what its walks bought and none took,
    how many of those sit in each, negated. A configuration in none of a task's walks is left out unread."""
    sigs = stores.archive.cell_signatures()
    own: Counter[str] | None = None
    left: Counter[str] = Counter()
    match scope := memory_scope():
        case ArmOf(walks=walks):
            own = Counter(ref.partition(".")[0] for ref in walks.read(WALKED_ANSWERS))
        case OpenAt(walks=walks):
            if walks is not None:
                left = Counter(ref.partition(".")[0] for ref in _left_out(walks))
        case _:
            assert_never(scope)
    out: list[tuple[ArchiveEntry, list[list[Any]]]] = []
    for entry in _configurations_on(stores, bank, frozenset(bank.position_of)):
        sig = [list(part) for part in stores.archive.signature(entry, sigs) or ()]
        if own is not None:
            walked = [[key, own[key]] for key in file_keys(entry) if own[key]]
            if not walked:
                continue
            sig += walked
        sig += [[key, -left[key]] for key in file_keys(entry) if left[key]]
        out.append((entry, sig))
    return out


class SampleFoldRow(FrozenModel):
    config_key: str
    # The part the fold reads (the `hit` role's), by name: its closure id. Another id refolds.
    parts: dict[str, str]
    sig: list[list[Any]]
    # The reply store as it stood where a row left out awaits a grader's reply (`LLMReuseCache.signature`); a move refolds.
    replies: tuple[int, int] | None = None
    # ``(slot, hit, failure_mode)`` per cell, in walk order; a slot in the fold's own bank.
    cells: list[tuple[int, bool, str | None]] = Field(default_factory=list)
    # ``(slot, query, ground_truth)`` per sample this row was first to introduce.
    new_samples: list[tuple[int, str, str]] = Field(default_factory=list)


def sample_fold_rows(stores: Stores, *, dataset_hash: str) -> list[SampleFoldRow]:
    """Every campaign's, as it stands: a task remembering less reads none."""
    if not every_campaign_now():
        return []
    return read_rows(stores.archive.path(ArchiveFile.SAMPLE_FOLD, dataset_hash), SampleFoldRow.model_validate_json)


def write_sample_fold(stores: Stores, *, dataset_hash: str, rows: Iterable[SampleFoldRow]) -> None:
    if not every_campaign_now():
        return
    write_jsonl(stores.archive.path(ArchiveFile.SAMPLE_FOLD, dataset_hash), (filed_dump(row) for row in rows))
