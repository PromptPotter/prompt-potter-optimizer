import hashlib
import json
import logging
import re
from collections.abc import Sequence
from functools import partial
from pathlib import Path

from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.cycle_paths import validate_path_component
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.pipeline_schema import ANSWER_TERMS_FILE
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.dataset_access import definition_names
from promptpotter.infrastructure.store.io import parse_yaml, write_bytes, write_json, write_text, write_yaml
from promptpotter.infrastructure.store.layout import dataset_id_prefix
from promptpotter.infrastructure.store.lines import Log, derived, model_line, read_file, read_rows
from promptpotter.shared.errors import FileKind, FileUnreadableError

logger = logging.getLogger(__name__)

# Panels a definition's `source:` built for this tenant, and the task directories they name.
MATERIALIZED_DIR = "materialized"
# Every bank, ONCE, under its `dataset_hash`; `labels.jsonl` beside them maps each name onto one.
BANKS_DIR = "banks"
# Every file uploaded, under its own content: an upload definition's `source:` reads it from here.
UPLOADS_DIR = "uploads"
# What `keep_upload` names one.
UPLOAD_NAME = re.compile(r"[0-9a-f]{64}(\.\w{1,8})?")
LABELS_FILE = "labels.jsonl"
# Which bank each fetched `source:` recipe cut: a content fact, so an inner tree shares it.
CUTS_FILE = "cuts.jsonl"
# Beside a dataset's definition: the rows a person added to it or took out.
ADDED_FILE = "added.jsonl"
# Beside the datasets: every question a search drew, a check-in's model was shown or a starting prompt quoted.
READ_FILE = "questions-read.jsonl"
# Each dataset's decomposed framing, which shadows its definition's committed one.
TASK_CONTEXT_DIR = "task-context"


class BankLabel(FrozenModel):
    """A line of `labels.jsonl`: *label* names the bank *dataset_hash*."""

    label: str
    dataset_hash: str


class BankCut(FrozenModel):
    """A line of `cuts.jsonl`: the fetched `source:` recipe *source* cut the bank *dataset_hash*."""

    source: str
    dataset_hash: str


class AddedRow(FrozenModel):
    """A line of a dataset's `added.jsonl`: *row* as a person's act left it, its set and whether it is taken out on it.
    The last line of a row's content stands (`loaders.py::held_bank` lays it over the dataset's own)."""

    row: Sample
    # The command that filed it, its asker's id and when: the command log is reset with the run data.
    batch: str
    by: str
    at: str


class QuestionsRead(FrozenModel):
    """A line of `questions-read.jsonl`: what one act was the first here to read, each a `Sample.question_key`."""

    questions: tuple[str, ...]


class TenantDatasetStore:
    def __init__(self, base_dir: Path):
        self._base_dir = base_dir
        self._read = Log[QuestionsRead](self.committed_datasets_root() / READ_FILE, model_line)
        self._labels = Log[BankLabel](base_dir / BANKS_DIR / LABELS_FILE, model_line)
        self._cuts = Log[BankCut](base_dir / BANKS_DIR / CUTS_FILE, model_line)

    def committed_datasets_root(self) -> Path:
        return self._base_dir / "datasets"

    def dataset_dir(self, slug: str) -> Path:
        validate_dataset_name(slug)
        return self.committed_datasets_root() / slug

    def added(self, slug: str) -> Log[AddedRow]:
        """In the account's own folder of the name, a shipped dataset's too, which no file but a definition shadows."""
        return Log(self.dataset_dir(slug) / ADDED_FILE, model_line)

    def file_questions(self, read: frozenset[str]) -> None:
        if fresh := read - self.questions_filed():
            self._read.append(QuestionsRead(questions=tuple(sorted(fresh))))

    def questions_filed(self) -> frozenset[str]:
        lines = read_rows(self._read.path, QuestionsRead.model_validate_json)
        return frozenset(question for line in lines for question in line.questions)

    def list_slugs(self) -> list[str]:
        return definition_names(self.committed_datasets_root())

    def _bank_path(self, digest: str) -> Path:
        return self._base_dir / BANKS_DIR / f"{validate_path_component(digest)}.json"

    def put_bank(self, bank: Bank) -> None:
        held = self.bank(bank.dataset_hash)
        if held is None:
            write_json(self._bank_path(bank.dataset_hash), {"items": bank.banked()})
        elif held.dataset_hash != bank.dataset_hash:
            raise RuntimeError(f"bank {bank.dataset_hash} on disk holds other rows than its hash")

    def relabel(self, label: str, digest: str) -> None:
        """A label moves; no bank and no measurement filed under either hash is rewritten."""
        validate_dataset_name(label)
        if self.hash_of(label) != digest:
            self._labels.append(BankLabel(label=label, dataset_hash=digest))

    def labels(self) -> dict[str, str]:
        """The last line naming a label is where it stands."""
        return {row.label: row.dataset_hash for row in read_rows(self._labels.path, BankLabel.model_validate_json)}

    def hash_of(self, label: str) -> str | None:
        return self.labels().get(label)

    def bank(self, digest: str) -> Bank | None:
        path = self._bank_path(digest)
        return derived(("bank", path), of=[path], compute=partial(_read_bank_file, path))

    def labelled(self, label: str) -> Bank | None:
        digest = self.hash_of(label)
        return None if digest is None else self.bank(digest)

    def record_cut(self, source: str, bank: Bank) -> None:
        self.put_bank(bank)
        self._cuts.append(BankCut(source=source, dataset_hash=bank.dataset_hash))

    def cut(self, source: str) -> Bank | None:
        """The last line naming *source* is its cut."""
        cuts = read_rows(self._cuts.path, BankCut.model_validate_json)
        held = {row.source: row.dataset_hash for row in cuts}.get(source)
        return None if held is None else self.bank(held)

    def banks_sharing(self, keys: frozenset[str]) -> frozenset[str]:
        """Every held bank measuring any of *keys*: a re-cut shares its rows' history by content."""
        root = self._base_dir / BANKS_DIR
        found: set[str] = set()
        for path in sorted(root.glob("*.json")) if root.is_dir() else ():
            # A survey: a bank this build cannot read shares no proven rows, and its own read refuses it.
            try:
                held = derived(("bank_keys", path), of=[path], compute=partial(_keys, path))
            except FileUnreadableError as exc:
                logger.warning("%s", exc)
                continue
            if not held.isdisjoint(keys):
                found.add(path.stem)
        return frozenset(found)

    def materialized_panel_dir(self, name: str) -> Path:
        """Where a panel recipe materializes a connector panel and the task directories it names."""
        return self._base_dir / MATERIALIZED_DIR / dataset_id_prefix(name)

    def keep_upload(self, blob: bytes, extension: str) -> Path:
        """Every upload, kept BEFORE it is parsed, so a file the parser refused or crashed on can be re-read."""
        suffix = f".{extension}" if extension.isalnum() and len(extension) <= 8 else ""
        path = self.upload_path(f"{hashlib.sha256(blob).hexdigest()}{suffix}")
        write_bytes(path, blob)
        return path

    def upload_path(self, name: str) -> Path:
        return self._base_dir / UPLOADS_DIR / validate_path_component(name)

    def task_context_path(self, name: str) -> Path:
        return self._base_dir / TASK_CONTEXT_DIR / f"{dataset_id_prefix(name)}.yaml"

    def task_context_claim(self, name: str) -> Path:
        """The OS lock a decomposition of *name* is decided, paid and filed under: a launch racing it waits there, then
        reads what it filed."""
        return self._base_dir / TASK_CONTEXT_DIR / f".{dataset_id_prefix(name)}.claim"

    def load_task_context(self, name: str) -> TaskDecomposition:
        held = read_file(self.task_context_path(name), read_task_context, FileKind.STORED_CONFIG)
        return TaskDecomposition() if held is None else held

    def save_task_context(self, name: str, framing: TaskDecomposition) -> Path | None:
        """`None` on an empty record: this tier shadows the definition's committed framing, and an empty file buries it."""
        if not framing:
            return None
        path = self.task_context_path(name)
        write_yaml(path, framing.to_dict())
        return path

    def write_answer_terms(self, slug: str, library: Sequence[str]) -> Path:
        path = self.dataset_dir(slug) / ANSWER_TERMS_FILE
        write_text(path, "\n".join(library))
        return path


def read_task_context(raw: bytes) -> TaskDecomposition:
    return TaskDecomposition.model_validate(parse_yaml(raw) or {})


def read_bank(raw: bytes) -> Bank:
    return Bank.read(json.loads(raw)["items"])


def _read_bank_file(path: Path) -> Bank | None:
    """Every store read of a bank file, refused as a bank where its bytes or a row are not this build's."""
    return read_file(path, read_bank, FileKind.BANK)


def _keys(path: Path) -> frozenset[str]:
    bank = _read_bank_file(path)
    return frozenset() if bank is None else frozenset(bank.position_of)
