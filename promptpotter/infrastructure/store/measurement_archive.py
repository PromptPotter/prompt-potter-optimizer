import json
import re
import uuid
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import replace
from enum import Enum
from pathlib import Path
from typing import Any

from promptpotter.config.paths import MEASUREMENTS_DIR
from promptpotter.domain.archive_row import ArchiveConfig, ArchiveEntry, FiledAnswer
from promptpotter.domain.l4.proxies import read_inner_report
from promptpotter.domain.measurement_provenance import REUSABLE_MIN_GRADE, meets_grade
from promptpotter.domain.pipeline_params import NodeCall, NodeChain, laid_chain
from promptpotter.domain.pipeline_schema import config_key
from promptpotter.domain.results_health import is_deprecated
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.io import (
    ARCHIVE_LOCKS_FILE,
    KeyedLocks,
    KeyHold,
    archive_locks,
    iter_files,
    read_lines,
    replace_lines,
    rewrite_lines,
    write_json,
)
from promptpotter.infrastructure.store.read_model import KeptRows, Log, RowTail, read_file
from promptpotter.shared.hashing import ADDRESS_HEX, CANONICAL_PIN, stable_hash
from promptpotter.shared.measurement_context import MeasurementRole

_INDEX_FOLD_KEY = "k"


_ADDRESS = re.compile(f"[0-9a-f]{{{ADDRESS_HEX}}}")


def is_address(key: str) -> bool:
    return _ADDRESS.fullmatch(key) is not None


class ArchiveFile(Enum):
    """Every file the archive writes, at ``{folder}/{key}{suffix}`` under ``measurements/``.
    A key is a content address; the unkeyed INDEX is one file, its key ``""``."""

    folder: str
    suffix: str
    keyed: bool

    INDEX = ("", "index.jsonl", False)
    CONFIG = ("configs", ".json", True)
    CELLS = ("cells", ".jsonl", True)
    # Every walk's claims, one per cell, held until its holder filed the cell's answer or gave it up, and every archive
    # file's write lock (`io.py::write_lock`): one byte per key.
    LOCKS = ("", ARCHIVE_LOCKS_FILE, False)

    def __init__(self, folder: str, suffix: str, keyed: bool) -> None:
        self.folder = folder
        self.suffix = suffix
        self.keyed = keyed

    def _admits(self, key: str) -> bool:
        return is_address(key) if self.keyed else key == ""

    def file_name(self, key: str) -> str:
        if not self._admits(key):
            raise ValueError(f"{self.name} files no key {key!r}: a key is a content address")
        return f"{key}{self.suffix}"

    def key_of(self, name: str) -> str | None:
        key = name[: len(name) - len(self.suffix)]
        return key if name.endswith(self.suffix) and self._admits(key) else None


assert all(
    (other.key_of(kind.file_name("0" * ADDRESS_HEX if kind.keyed else "")) is None) == (other is not kind)
    for kind in ArchiveFile
    for other in ArchiveFile
    if other.folder == kind.folder
), "two archive kinds name one file, so one kind's walker rewrites the other's"
assert all(
    kind.key_of(kind.file_name(key)) == key and not kind._admits(f"{key}/")
    for kind in ArchiveFile
    for key in ["f" * ADDRESS_HEX if kind.keyed else ""]
), "an archive kind names a file it does not enumerate, or a key holding a separator names one"


assert config_key([("solve", NodeCall.model_validate(CANONICAL_PIN))]) == "f50c75d3792a48e09028a5e79dacd742", (
    "a moved configuration key strands every banked cell filed under the old one"
)


def _fold_key(key: str, dataset_hash: str) -> str:
    return f"{key}|{dataset_hash}"


def chain_keys(node_configs: NodeChain) -> list[str]:
    """The key of each prefix of a node chain, its first node's first: a cell files under the
    prefix ending at the node that answered it."""
    return [config_key(node_configs[:n]) for n in range(1, len(node_configs) + 1)]


def file_keys(entry: ArchiveEntry) -> list[str]:
    return chain_keys(entry.node_configs)


def _file_of(entry: ArchiveEntry, cell: MeasuredCell) -> str:
    terminal = cell.pipeline.terminal_node
    # A failed cell answers for the WHOLE configuration, whichever node it failed at.
    if terminal and not cell.errored:
        for (name, _), key in zip(entry.node_configs, chain_keys(entry.node_configs), strict=True):
            if name == terminal:
                return key
    return entry.config_key


def _matches_subset(node_configs: NodeChain, predicate: dict[str, dict[str, Any]]) -> bool:
    by_name = dict(laid_chain(node_configs))
    if not predicate:
        # An L4 outer names no model: its seats' are its bank's. A chain naming one is another instrument.
        return not any(cfg.get("model") for cfg in by_name.values())
    for node_name, subdict in predicate.items():
        cfg = by_name.get(node_name)
        if cfg is None:
            return False
        if subdict and not (subdict.items() <= cfg.items()):
            return False
    return True


def _cell_row(line: bytes) -> tuple[str, FiledAnswer]:
    answer = answer_of(line)
    return answer.answer, answer


def _cell_line(answer: FiledAnswer) -> bytes:
    return json.dumps(answer.wire(), ensure_ascii=False).encode("utf-8")


def index_row(line: str | bytes) -> tuple[str, ArchiveEntry]:
    row: dict[str, Any] = json.loads(line)
    entry = ArchiveEntry.model_validate({k: v for k, v in row.items() if k != _INDEX_FOLD_KEY})
    return row[_INDEX_FOLD_KEY], entry


def answer_of(line: str | bytes) -> FiledAnswer:
    """A cell line's ONE reader (`data_root.py::_ARCHIVE_SHAPES`), strict to its nested report."""
    row = json.loads(line)
    if not isinstance(row, dict):
        raise ValueError(f"a cell line holds an answer, not a {type(row).__name__}")
    answer = FiledAnswer.from_wire(row)
    read_inner_report(answer.cell.pipeline)
    return answer


def standing_rank(answer: FiledAnswer) -> tuple[bool, str, str]:
    """A cell's filed answers rank by one key: a live answer (neither errored nor deprecated) first, then the
    higher provenance grade, then the oldest; so a later answer never displaces what a closed round read."""
    cell = answer.cell
    return (cell.errored or is_deprecated(cell), answer.provenance, answer.created_at)


def standing(answers: Iterable[FiledAnswer]) -> dict[str, FiledAnswer]:
    taken: dict[str, FiledAnswer] = {}
    for answer in answers:
        key = answer.cell.sample_key
        if (held := taken.get(key)) is None or standing_rank(answer) < standing_rank(held):
            taken[key] = answer
    return taken


def _keep_lines(path: Path, stands: Callable[[str], bool]) -> None:
    def keep(lines: list[str]) -> tuple[list[str] | None, None]:
        kept = [line for line in lines if stands(line)]
        return (kept if len(kept) < len(lines) else None), None

    rewrite_lines(path, keep)


class MeasurementArchive:
    """Keyed by content, never by the connector: a dataset repointed elsewhere is served its old rows."""

    def __init__(self, base_dir: Path):
        self._base_dir = base_dir

    @property
    def base_dir(self) -> Path:
        return self._base_dir

    def _store_dir(self) -> Path:
        return self._base_dir / MEASUREMENTS_DIR

    def folder(self, kind: ArchiveFile) -> Path:
        return self._store_dir() / kind.folder

    def path(self, kind: ArchiveFile, key: str = "") -> Path:
        return self.folder(kind) / kind.file_name(key)

    def _named(self, kind: ArchiveFile) -> Iterator[tuple[str, Path]]:
        """The one enumeration: each file `path` builds for *kind*, beside its key."""
        try:
            for path, _st in iter_files(self.folder(kind)):
                if path.parent == self.folder(kind) and (key := kind.key_of(path.name)) is not None:
                    yield key, path
        except OSError:
            return

    def keys(self, kind: ArchiveFile) -> list[str]:
        return sorted(key for key, _ in self._named(kind))

    def _index_path(self) -> Path:
        return self.path(ArchiveFile.INDEX)

    def cell_path(self, file_key: str) -> Path:
        return self.path(ArchiveFile.CELLS, file_key)

    def config(self, key: str) -> ArchiveConfig | None:
        return read_file(self.path(ArchiveFile.CONFIG, key), ArchiveConfig.model_validate_json)

    def _live_rows(self) -> dict[str, ArchiveEntry]:
        """Every read stats the file: an in-process L4 inner cycle appends to the same dir."""
        return KeptRows.of(self._index_path(), index_row).held()

    def _cells(self, file_key: str) -> dict[str, FiledAnswer]:
        """A cell file's answers by address. Its tail takes this process's appends unread: on Windows, opening a
        just-appended file waits out a scan."""
        return KeptRows.of(self.cell_path(file_key), _cell_row).held()

    def answers(self, file_key: str) -> list[FiledAnswer]:
        return list(self._cells(file_key).values())

    def file_answers(
        self,
        entry: ArchiveEntry,
        graded: Iterable[tuple[MeasuredCell, str]],
        *,
        role: MeasurementRole,
        created_at: str,
        output_keys: Mapping[str, tuple[str, ...]],
    ) -> list[str]:
        """Each cell beside its provenance grade, filed with the outputs each node declared; the
        addresses come back in that order."""
        by_file: dict[str, list[FiledAnswer]] = {}
        refs: list[str] = []
        for cell, provenance in graded:
            file_key = _file_of(entry, cell)
            ref = f"{file_key}.{uuid.uuid4().hex[:12]}"
            refs.append(ref)
            by_file.setdefault(file_key, []).append(
                FiledAnswer(
                    replace(cell, answer=ref),
                    config_key=entry.config_key,
                    dataset_hash=entry.dataset_hash,
                    role=role,
                    provenance=provenance,
                    created_at=created_at,
                    output_keys=output_keys,
                )
            )
        if not refs:
            return refs
        # First: no answer is ever on disk under a configuration nothing describes.
        self._register(entry.model_copy(update={"name": role.value, "created_at": created_at}))
        for file_key, filed in by_file.items():
            Log(self.cell_path(file_key), _cell_line).append(*filed)
        return refs

    def _register(self, entry: ArchiveEntry) -> None:
        if (fold_key := _fold_key(entry.config_key, entry.dataset_hash)) in self._live_rows():
            return
        config = filed_dump(entry, include=set(ArchiveConfig.model_fields))
        write_json(self.path(ArchiveFile.CONFIG, entry.config_key), config)
        row = {_INDEX_FOLD_KEY: fold_key, **filed_dump(entry)}
        # Asked and appended under the index's write lock: two processes never both land one key.
        index = Log[dict[str, Any]](self._index_path(), lambda line: json.dumps(line, ensure_ascii=False).encode())
        index.append_made(lambda: () if fold_key in self._live_rows() else (row,))

    def filed(self, refs: Iterable[str]) -> dict[str, FiledAnswer]:
        """The answers at *refs*, their addresses, each file asked once; one that names no answer is left out."""
        files = {ref: ref.partition(".")[0] for ref in refs}
        held = {key: self._cells(key) for key in set(files.values()) if is_address(key)}
        return {ref: held[key][ref] for ref, key in files.items() if ref in held.get(key, {})}

    def population(self, entry: ArchiveEntry) -> list[FiledAnswer]:
        found = [
            answer
            for file_key in file_keys(entry)
            for answer in self._cells(file_key).values()
            if answer.dataset_hash == entry.dataset_hash
        ]
        found.sort(key=lambda answer: answer.created_at)
        return found

    def measured(self, entry: ArchiveEntry, sample_keys: frozenset[str]) -> list[FiledAnswer]:
        """The configuration's answers on *sample_keys*, under every bank that measured them."""
        found = [
            answer
            for file_key in file_keys(entry)
            for answer in self._cells(file_key).values()
            if answer.cell.sample_key in sample_keys
        ]
        found.sort(key=lambda answer: answer.created_at)
        return found

    def list_all(self, *, dataset_hash: str | None = None) -> list[ArchiveEntry]:
        entries = list(self._live_rows().values())
        if dataset_hash is None:
            return entries
        return [e for e in entries if e.dataset_hash == dataset_hash]

    def entry(self, key: str, dataset_hash: str) -> ArchiveEntry | None:
        return self._live_rows().get(_fold_key(key, dataset_hash))

    def sized(self, file_key: str) -> list[tuple[int, FiledAnswer]]:
        """Each answer beside the bytes its line takes."""
        return [(len(line.encode("utf-8")), answer_of(line)) for line in read_lines(self.cell_path(file_key))]

    def delete_measured(self, dataset_hash: str) -> None:
        """Every answer the bank measured, then the index lines left standing on none."""
        for file_key in self.keys(ArchiveFile.CELLS):
            _keep_lines(self.cell_path(file_key), lambda line: answer_of(line).dataset_hash != dataset_hash)
        self.drop_unanswered()

    def drop_unanswered(self) -> None:
        """Each index line no answer stands behind goes; one whose answers stand undescribed stays, where `reindex`
        drops it. A writer registers before it files, so its caller answers for there being none."""
        answers = (answer for file_key in self.keys(ArchiveFile.CELLS) for answer in self.answers(file_key))
        held = {_fold_key(answer.config_key, answer.dataset_hash) for answer in answers}
        _keep_lines(self._index_path(), lambda line: index_row(line)[0] in held)

    def reindex(self, *, apply: bool) -> dict[str, int]:
        if not apply:
            return self._built_index()[1]
        return replace_lines(self._index_path(), self._built_index)

    def _built_index(self) -> tuple[list[str], dict[str, int]]:
        first: dict[str, ArchiveEntry] = {}
        undescribed = 0
        for file_key in self.keys(ArchiveFile.CELLS):
            for answer in self._cells(file_key).values():
                fold_key = _fold_key(answer.config_key, answer.dataset_hash)
                held = first.get(fold_key)
                if held is not None and held.created_at <= answer.created_at:
                    continue
                described = self.config(answer.config_key)
                if described is None:
                    undescribed += 1
                    continue
                first[fold_key] = ArchiveEntry(
                    **described.model_dump(),
                    dataset_hash=answer.dataset_hash,
                    name=answer.role,
                    created_at=answer.created_at,
                )
        indexed = sorted(first.items(), key=lambda held: (held[1].created_at, held[0]))
        lines = [
            json.dumps({_INDEX_FOLD_KEY: k, **filed_dump(entry)}, ensure_ascii=False) + "\n" for k, entry in indexed
        ]
        return lines, {"indexed": len(indexed), "undescribed": undescribed}

    def measurements_for_config(
        self, predicate: dict[str, dict[str, Any]], *, dataset_hash: str | None = None, newest: int | None = None
    ) -> Iterator[FiledAnswer]:
        matching = [
            entry
            for entry in self.list_all(dataset_hash=dataset_hash)
            if _matches_subset(entry.node_configs, predicate)
        ]
        if newest is not None:
            matching.sort(key=lambda entry: entry.created_at, reverse=True)
            del matching[newest:]
        for entry in matching:
            yield from self.population(entry)


class ReplayFeed:
    """Drawn from EVERY dataset: a cell is the sample's content under a configuration, never its panel."""

    def __init__(self, archive: MeasurementArchive, node_configs: NodeChain) -> None:
        self._archive = archive
        self._node_configs = node_configs
        self._tails = [RowTail(archive.cell_path(key), answer_of) for key in chain_keys(node_configs)]
        self._served: dict[str, tuple[bool, str, str]] = {}

    def advance(self) -> dict[str, FiledAnswer]:
        """Each cell's answer where it changed, by `standing_rank`, among the reusable ones."""
        banked: list[FiledAnswer] = []
        for tail in self._tails:
            if (read := tail.past()) is not None:
                banked.extend(read.rows)
        fresh: dict[str, FiledAnswer] = {}
        for answer in banked:
            cell = answer.cell
            key = cell.sample_key
            if not key or cell.hole or not meets_grade(answer.provenance, REUSABLE_MIN_GRADE):
                continue
            rank = standing_rank(answer)
            if (served := self._served.get(key)) is None or rank < served:
                self._served[key] = rank
                fresh[key] = answer
        return fresh

    def claim(self, sample_key: str) -> KeyHold | None:
        """An OS lock the kernel drops with its holder, so none can time a live holder out; its
        holder files the cell's answer before it releases the lock, which a waiter then replays,
        handed the claim by `claim_once_free`."""
        return self._claims().take(self.cell_key(sample_key))

    async def claim_once_free(self, sample_key: str) -> KeyHold:
        """The claim, handed over as its holder lets go or dies (`KeyedLocks.once_free`)."""
        return await self._claims().once_free(self.cell_key(sample_key))

    def _claims(self) -> KeyedLocks:
        return archive_locks(self._archive.path(ArchiveFile.LOCKS).parent)

    def cell_key(self, sample_key: str) -> str:
        return stable_hash([laid_chain(self._node_configs), sample_key], length=ADDRESS_HEX)
