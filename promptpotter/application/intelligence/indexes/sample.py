from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any

from promptpotter.domain.archive_row import ArchiveEntry, FiledAnswer
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.results_health import UNKNOWN_STEP
from promptpotter.domain.scoring import CellSheet
from promptpotter.infrastructure.store import archive_queries
from promptpotter.infrastructure.store.archive_queries import SampleFoldRow
from promptpotter.infrastructure.store.stores import Stores


def _hit_part(evaluator: Evaluator) -> dict[str, str]:
    """The one part the fold reads, `hit`'s, by name: its closure id."""
    return {evaluator.part("hit"): evaluator.role("hit").id}


@dataclass
class SampleRecord:
    query: str
    sample_id: int
    hit_rate: float


@dataclass
class FailureModeCount:
    failure_mode: str
    sample_count: int
    fraction: float


class SampleIndex:
    def __init__(self, *, bank: Bank, sample_ids: frozenset[int]) -> None:
        # Its populations hold only this bank's rows, whichever bank measured them.
        self._bank = bank
        # The search split, applied at REPLAY so the persisted fold stays whole.
        self._admitted = sample_ids
        self._rows: dict[str, SampleFoldRow] | None = None
        self._reset()

    def _reset(self) -> None:
        # Admitted or not, so the persisted fold does not depend on who wrote it.
        self._introduced: set[int] = set()
        self._samples: dict[int, Sample] = {}
        self._hits: dict[int, list[bool]] = defaultdict(list)
        self._failure_modes: dict[int, list[str]] = defaultdict(list)
        self._cache_records: list[SampleRecord] | None = None

    def register(self, sample: Sample) -> None:
        self._samples[sample.id] = sample

    def _derive(
        self, graded: CellSheet, prior: SampleFoldRow | None
    ) -> tuple[list[tuple[int, bool, str | None]], list[tuple[int, str, str]]]:
        cells: list[tuple[int, bool, str | None]] = []
        new_samples = [] if prior is None else list(prior.new_samples)
        part = graded.part("hit")

        for cell in graded:
            facts = cell.facts
            sid = self._bank.position_of[facts.sample_key]
            if sid not in self._introduced:
                self._introduced.add(sid)
                new_samples.append((sid, facts.query, facts.ground_truth))
            # An uncharged error holds no part: absent, never a miss.
            if not cell.scored(part):
                continue

            hit = graded.hit(cell)
            # An errored row is not a bottleneck reading, so it carries no failure mode.
            failure_mode = None if (hit or facts.errored) else facts.pipeline.terminal_node or UNKNOWN_STEP
            cells.append((sid, hit, failure_mode))

        return cells, new_samples

    def replay_row(self, row: SampleFoldRow) -> None:
        """The SOLE mutation path, so a row derived now and one read off disk cannot disagree."""
        admitted = self._admitted

        for sid, query, ground_truth in row.new_samples:
            self._introduced.add(sid)
            if sid not in self._samples and sid in admitted:
                self.register(Sample(id=sid, query=query, ground_truth=ground_truth))

        for sid, hit, failure_mode in row.cells:
            if sid not in admitted:
                continue
            self._hits[sid].append(hit)
            if failure_mode is not None:
                self._failure_modes[sid].append(failure_mode)

        self._cache_records = None

    def _replay(self) -> None:
        self._reset()
        for row in (self._rows or {}).values():
            self.replay_row(row)

    def records(self) -> list[SampleRecord]:
        if self._cache_records is not None:
            return self._cache_records
        self._cache_records = [
            SampleRecord(
                query=sample.query if (sample := self._samples.get(sid)) else "",
                sample_id=sid,
                hit_rate=round(sum(hits) / len(hits), 4),
            )
            for sid, hits in sorted(self._hits.items())
            if hits
        ]
        return self._cache_records

    def persistent_failures(self, min_streak: int = 3) -> list[SampleRecord]:
        return [
            r
            for r in self.records()
            if len(hits := self._hits[r.sample_id]) >= min_streak and not any(hits[-min_streak:])
        ]

    def failure_clusters(self, max_clusters: int = 5) -> list[FailureModeCount]:
        """Each sample filed under its dominant failure mode, the largest cluster first."""
        dominant = Counter(Counter(modes).most_common(1)[0][0] for modes in self._failure_modes.values() if modes)
        total = dominant.total()
        return [
            FailureModeCount(failure_mode=mode, sample_count=n, fraction=n / total)
            for mode, n in sorted(dominant.items(), key=lambda x: -x[1])[:max_clusters]
        ]

    def _fold_population(
        self,
        entry: ArchiveEntry,
        population: list[FiledAnswer],
        evaluator: Evaluator,
        sig: list[list[Any]],
        prior: SampleFoldRow | None,
        replies: tuple[int, int],
    ) -> SampleFoldRow:
        """The WHOLE population goes on the first unerrored row lacking the `hit` role's part: a per-row skip folds
        a part as if scored entire. A row whose part awaits a grader's reply is left out alone, signed by the store."""
        sheet = evaluator.sheet(answer.cell for answer in population)
        hit = sheet.part("hit")
        awaiting = any(hit in cell.grade.awaits for cell in sheet)
        row = SampleFoldRow(
            config_key=entry.config_key, parts=_hit_part(evaluator), sig=sig, replies=replies if awaiting else None
        )
        if any(not cell.scored(hit) and hit not in cell.grade.awaits for cell in sheet if not cell.facts.errored):
            return row
        cells, new_samples = self._derive(sheet, prior)
        return row.model_copy(update={"cells": cells, "new_samples": new_samples})

    def _persisted(self, stores: Stores, parts: dict[str, str]) -> dict[str, SampleFoldRow]:
        """A fold with any row read under another `hit` part is rejected whole."""
        rows = archive_queries.sample_fold_rows(stores, dataset_hash=self._bank.dataset_hash)
        if any(row.parts != parts for row in rows):
            return {}
        return {row.config_key: row for row in rows}

    def refresh(self, stores: Stores, *, evaluator: Evaluator) -> None:
        """A population this evaluator cannot score is SKIPPED, never 0.0, which poisons every reading."""
        # Its rows refold under a `hit` part that moved (an origin aggregate's bound value re-grades it).
        parts = _hit_part(evaluator)
        if self._rows is None or any(row.parts != parts for row in self._rows.values()):
            self._rows = self._persisted(stores, parts)
            self._replay()

        rows: dict[str, SampleFoldRow] = {}
        moved = 0
        replies = stores.evaluator_reuse.signature()
        # Signed BEFORE loaded: a population growing between the two keeps the OLDER and refolds.
        for entry, sig in archive_queries.signed_populations(stores, self._bank):
            key = entry.config_key
            held = self._rows.get(key)
            if held is None or held.sig != sig or held.replies not in (None, replies):
                population = archive_queries.load_population(stores, entry, self._bank, cold=evaluator.reads_cold)
                if not population:
                    continue
                held = self._fold_population(entry, population, evaluator, sig, held, replies)
                moved += 1
            rows[key] = held

        if moved or rows.keys() != self._rows.keys():
            self._rows = rows
            self._replay()
            archive_queries.write_sample_fold(stores, dataset_hash=self._bank.dataset_hash, rows=rows.values())

    @classmethod
    def ensure_for(
        cls, stores: Stores | None, *, evaluator: Evaluator, bank: Bank, sample_ids: frozenset[int]
    ) -> SampleIndex | None:
        if stores is None:
            return None
        idx = cls(bank=bank, sample_ids=sample_ids)
        idx.refresh(stores, evaluator=evaluator)
        return idx
