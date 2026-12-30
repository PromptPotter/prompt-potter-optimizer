"""The files dropped on a check-in beside its rows: which one IS the rows, and what the others hand its model."""

import json
from collections.abc import Sequence
from contextlib import suppress
from typing import Any

from promptpotter.application.account_holdings import record_upload
from promptpotter.application.datasets.startability import checkin_rows, quoted
from promptpotter.application.datasets.tabular_ingest import IngestError, file_extension, file_text, reads_as_table
from promptpotter.domain.checkin_draft import DraftFile, DroppedFile
from promptpotter.domain.draft_edit import UploadedFile
from promptpotter.domain.pool import read_blocks
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError

#: What one turn reads of them together: every turn pays for the whole of it.
MAX_FILES_CHARS = 100_000
_LEFT_OUT = "[a row of the data]"


def rows_first(files: Sequence[UploadedFile]) -> list[UploadedFile]:
    """*files* with the one that is the dataset leading: the only one reading as a table, or alone and no prose."""
    if len(files) == 1 and file_extension(files[0].filename) not in ("md", "txt"):
        return list(files)
    tables = [file for file in files if reads_as_table(file.blob, file.filename) and not _is_set(file)]
    if len(tables) != 1:
        which = "No file here reads" if not tables else f"{' and '.join(f.filename for f in tables)} each read"
        raise IngestError(
            reason="several_tables" if tables else "unreadable",
            message=f"{which} as a table of rows. Drop the file with your rows first, then the others onto its check-in.",
        )
    return [*tables, *(file for file in files if file is not tables[0])]


def with_files(stores: Stores, draft: DraftFile, sent: Sequence[UploadedFile], press: str) -> tuple[DroppedFile, ...]:
    """*draft*'s files with *sent* joined by *press*, one of a held name in its place, each kept as uploaded."""
    held = {file.filename: file for file in draft.files}
    rows, sets = checkin_rows(stores, draft), {file.filename for file in sent if _is_set(file)}
    whole = {file.filename: file_text(file.blob, file.filename) for file in sent}
    read = {name: ("", 0) if name in sets else _less_rows(text, draft, rows) for name, (text, _) in whole.items()}
    texts = {name: file.text for name, file in held.items()} | {name: text for name, (text, _) in read.items()}
    if (size := sum(map(len, texts.values()))) > MAX_FILES_CHARS:
        raise IngestError(
            reason="too_large",
            message=f"The files beside the rows hold {size:,} characters; a check-in reads {MAX_FILES_CHARS:,}. "
            "Drop only the parts that say how the task is done.",
        )
    for file in sent:
        (text, left_out), name = read[file.filename], file.filename
        kept = stores.tenant_datasets.keep_upload(file.blob, file_extension(name))
        record_upload(stores, filename=name, kept=kept)
        held[name] = DroppedFile(
            filename=name,
            text=text,
            sheet=whole[name][1],
            rows_left_out=left_out,
            kept=kept.name,
            block_set=name in sets,
            press=press,
        )
    return tuple(held.values())


def _is_set(file: UploadedFile) -> bool:
    """Whether it lists prompt blocks, by its form alone; refused where a line of one is none."""
    try:
        return bool(read_blocks(file_text(file.blob, file.filename)[0]))
    except ValueError as exc:
        raise IngestError(reason="unreadable", message=f"{file.filename} is a set of prompt blocks: {exc}.") from exc


def answer_shape(sent: Sequence[UploadedFile]) -> dict[str, Any] | None:
    """The one JSON schema of an object *sent* holds, by its form: what the program lays as the answer's."""
    shapes: list[tuple[str, dict[str, Any]]] = []
    for file in sent:
        with suppress(ValueError, RecursionError):
            said = json.loads(file_text(file.blob, file.filename)[0])
            shapes += [(file.filename, shape) for shape in _object_schemas(said)]
    if len(shapes) > 1:
        names = " and ".join(dict.fromkeys(name for name, _ in shapes))
        raise OperatorInputError(f"{len(shapes)} answer shapes stand in {names}; hand in the one its answers take.")
    return shapes[0][1] if shapes else None


def _object_schemas(said: object) -> list[dict[str, Any]]:
    """Each object schema in *said*, at any depth, less those inside another."""
    if isinstance(said, dict) and said.get("type") == "object" and isinstance(said.get("properties"), dict):
        return [said]
    held = said.values() if isinstance(said, dict) else said if isinstance(said, list) else ()
    return [shape for part in held for shape in _object_schemas(part)]


def _less_rows(text: str, draft: DraftFile, rows: Sequence[dict[str, str]]) -> tuple[str, int]:
    """*text* less each input it quotes, and how many rows that is: the model that writes the starting prompt reads it, and
    the search may never read them. Before the input column is known it is the one holding the most text."""
    column = draft.column_query or max(draft.headers, key=lambda name: sum(len(row.get(name, "")) for row in rows))
    quotes, told = quoted(text, [row.get(column, "") for row in rows])
    return quotes.sub(_LEFT_OUT, text), len(told)
