"""`Doc`: a model's JSON document, the one door every document store keeps its file through."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from pydantic import BaseModel

from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.io import write_json, write_lock
from promptpotter.infrastructure.store.read_model import read_file
from promptpotter.shared.errors import FileKind


class Doc[M: BaseModel]:
    """*model*'s file, read and written whole: absent reads ``None``, and a file *model* does not
    validate, an empty one included, refuses as stored config, never reads as absent."""

    def __init__(self, path: Path, model: type[M]) -> None:
        self.path = path
        self._model = model

    def load(self) -> M | None:
        return read_file(self.path, self._model.model_validate_json, FileKind.STORED_CONFIG)

    @contextmanager
    def editing(self) -> Iterator[M | None]:
        """The document as it stands, its write lock held until the block ends, so two edits never
        both read the file the other replaces: a `save` inside the block is the edit."""
        with write_lock(self.path):
            yield self.load()

    def save(self, doc: M) -> None:
        write_json(self.path, filed_dump(doc))
