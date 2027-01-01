"""The files dropped on a check-in beside its rows: which one IS the rows, and what the others hand its model."""

import re
from collections.abc import Sequence

from promptpotter.application.account_holdings import record_upload
from promptpotter.application.datasets.startability import checkin_rows
from promptpotter.application.datasets.tabular_ingest import IngestError, file_extension, file_text, reads_as_table
from promptpotter.domain.checkin_draft import DraftFile, DroppedFile
from promptpotter.domain.draft_edit import UploadedFile
from promptpotter.domain.pool import read_blocks
from promptpotter.infrastructure.store.stores import Stores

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


def with_files(stores: Stores, draft: DraftFile, sent: Sequence[UploadedFile]) -> tuple[DroppedFile, ...]:
    """*draft*'s files with *sent* joined, one of a held name in its place, each kept as uploaded."""
    held = {file.filename: file for file in draft.files}
    rows, sets = checkin_rows(stores, draft), [file for file in sent if _is_set(file)]
    for file in sent:
        text, left_out = ("", 0) if file in sets else _less_rows(file_text(file.blob, file.filename), draft, rows)
        held[file.filename] = DroppedFile(filename=file.filename, text=text, rows_left_out=left_out, block_set=None)
    if (size := sum(len(file.text) for file in held.values())) > MAX_FILES_CHARS:
        raise IngestError(
            reason="too_large",
            message=f"The files beside the rows hold {size:,} characters; a check-in reads {MAX_FILES_CHARS:,}. "
            "Drop only the parts that say how the task is done.",
        )
    for file in sent:
        kept = stores.tenant_datasets.keep_upload(file.blob, file_extension(file.filename))
        record_upload(stores, filename=file.filename, kept=kept)
        if file in sets:
            held[file.filename] = held[file.filename].model_copy(update={"block_set": kept.name})
    return tuple(held.values())


def _is_set(file: UploadedFile) -> bool:
    """Whether it lists prompt blocks, by its form alone; refused where a line of one is none."""
    try:
        return bool(read_blocks(file_text(file.blob, file.filename)))
    except ValueError as exc:
        raise IngestError(reason="unreadable", message=f"{file.filename} is a set of prompt blocks: {exc}.") from exc


def _less_rows(text: str, draft: DraftFile, rows: Sequence[dict[str, str]]) -> tuple[str, int]:
    """*text* less each input it quotes from the rows, and how many: a file may repeat rows the search never reads, and
    the model that writes the starting prompt reads this one. A quote stands apart, no word beside it, so a file keeps
    its own words where the inputs are terms; one word alone is none. Before the input column is known it is the one
    holding the most text."""
    column = draft.column_query or max(draft.headers, key=lambda name: sum(len(row.get(name, "")) for row in rows))
    inputs = {cell for row in rows if len((cell := row.get(column, "").strip()).split()) > 1}
    held = sorted((cell for cell in inputs if cell in text), key=len, reverse=True)
    if not held:
        return text, 0
    quoted: set[str] = set()

    def left_out(match: re.Match[str]) -> str:
        quoted.add(match[0])
        return _LEFT_OUT

    return re.sub(rf"(?<!\w)(?<!\w )(?:{'|'.join(map(re.escape, held))})(?! ?\w)", left_out, text), len(quoted)
