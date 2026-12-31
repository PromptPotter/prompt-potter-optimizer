"""Any tabular file a person can export becomes one ``Table``.

The format is read off the BYTES, never trusted from the extension: a first-time user's file is an
Excel CSV in their locale's code page and separator, a JSONL saved as ``.json``.
The extension only names the sign tried first (``.tsv``).
"""

import codecs
import csv
import io
import json
import re
import zipfile
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, time
from pathlib import Path
from typing import Any, Literal

from promptpotter.config.settings import settings
from promptpotter.domain.bank import Sample
from promptpotter.domain.pipeline_schema import ANSWER_TERMS_FILE
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.extras import Extra, require_extra

# Per-upload row cap, an order of magnitude above any shipped bank: bounds the draft's footprint.
MAX_SAMPLES = 50_000
MAX_COLUMNS = 1_024
_MAX_SCANNED_ROWS = 2 * MAX_SAMPLES

# A spreadsheet is a zip of XML: what it INFLATES to is the bound, not what was uploaded.
_MAX_INFLATED_BYTES = 256 * 1024 * 1024

# One cell may hold a whole document; the upload cap already bounds it.
csv.field_size_limit(32 * 1024 * 1024)

_DELIMITERS = ",;\t|"
_SNIFF_CHARS = 64 * 1024
# The line Excel opens such a file with, which is none of its rows.
_STATED_SIGN = re.compile(r'"?sep=([^"\r\n])"?\r?\n', re.IGNORECASE)

_UNSUPPORTED = (
    "That file (an older or OpenDocument spreadsheet, a Word file, a PDF or an image?) is neither text nor an .xlsx "
    "workbook: save its table as .xlsx or CSV and drop it again."
)

IngestReason = Literal[
    "unreadable",
    "bad_json",
    "empty",
    "too_large",
    "bad_slug",
    "unsupported_format",
    "hardened_blocked",
    "missing_column",
    "missing_value",
    "several_tables",
]


class IngestError(OperatorInputError):
    """``reason`` rides the error envelope's ``details`` (``main.py::_error_response``)."""

    code = "ingest_failed"

    def __init__(self, *, reason: IngestReason, message: str) -> None:
        super().__init__(message, details={"reason": reason})
        self.reason = reason


@dataclass(frozen=True, slots=True)
class Table:
    headers: tuple[str, ...]
    rows: tuple[dict[str, str], ...]
    # Of a workbook of several sheets, the one read and those not.
    sheet: str = ""


def file_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def _is_workbook(blob: bytes) -> bool:
    if not blob.startswith(b"PK\x03\x04"):
        return False
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as zf:
            if sum(info.file_size for info in zf.infolist()) > _MAX_INFLATED_BYTES:
                raise IngestError(reason="too_large", message="The spreadsheet inflates past the upload cap.")
            if "xl/workbook.xml" in zf.namelist():
                return True
    except zipfile.BadZipFile:
        raise IngestError(reason="unreadable", message="The file is a damaged ZIP archive.") from None
    raise IngestError(reason="unsupported_format", message=_UNSUPPORTED)


def read_kept_table(path: Path) -> Table:
    # Kept only once it parsed within the caps; its async door offloads the read.
    return parse_table(path.read_bytes(), path.name)


def parse_table(blob: bytes, filename: str) -> Table:
    workbook = _is_workbook(blob)
    if workbook and settings.HARDENED_MODE:
        # A spreadsheet is a macro / zip-bomb / XXE vector.
        raise IngestError(
            reason="hardened_blocked",
            message="Spreadsheet uploads are disabled in hardened mode — export your sheet to CSV and drop it again.",
        )
    try:
        if workbook:
            return _read_workbook(blob)
        return _read_text(decode_text(blob), file_extension(filename))
    except RecursionError, MemoryError:
        raise IngestError(
            reason="too_large", message="The file nests or expands past what this server parses."
        ) from None


def file_text(blob: bytes, filename: str) -> tuple[str, str]:
    """A file as a model reads it: its own text, a spreadsheet's rows as CSV beside its `Table.sheet`."""
    if not _is_workbook(blob):
        return decode_text(blob), ""
    table, out = parse_table(blob, filename), io.StringIO()
    writer = csv.DictWriter(out, table.headers, restval="", lineterminator="\n")
    writer.writeheader()
    writer.writerows(table.rows)
    return out.getvalue(), table.sheet


def reads_as_table(blob: bytes, filename: str) -> bool:
    """Whether a file holds rows rather than prose: two columns or more, each delimited line as wide as its header."""
    try:
        if not _is_workbook(blob) and not (text := decode_text(blob)).lstrip().startswith(("{", "[")):
            return bool(_STATED_SIGN.match(text)) or any(_split_by(sign, text)[0] for sign in _DELIMITERS)
        return len(parse_table(blob, filename).headers) > 1
    except IngestError:
        return False


def decode_text(blob: bytes) -> str:
    """A BOM names its encoding; without one, UTF-8 if it decodes, else Windows-1252 — what Excel writes."""
    for bom, encoding in (
        (codecs.BOM_UTF32_LE, "utf-32"),
        (codecs.BOM_UTF32_BE, "utf-32"),
        (codecs.BOM_UTF8, "utf-8-sig"),
        (codecs.BOM_UTF16_LE, "utf-16"),
        (codecs.BOM_UTF16_BE, "utf-16"),
    ):
        if blob.startswith(bom):
            return blob.decode(encoding, errors="replace")
    head = blob[:_SNIFF_CHARS]
    # UTF-16 with no BOM: in Latin text one byte of every pair is NUL, the other never.
    half = len(head) // 2
    for nuls, clean, encoding in (
        (head[1::2].count(0), head[::2].count(0), "utf-16-le"),
        (head[::2].count(0), head[1::2].count(0), "utf-16-be"),
    ):
        if half and nuls > 0.9 * half and clean < 0.01 * half:
            return blob.decode(encoding, errors="replace")
    if b"\x00" in head or blob.startswith(b"%PDF"):
        raise IngestError(reason="unsupported_format", message=_UNSUPPORTED)
    try:
        return blob.decode("utf-8")
    except UnicodeDecodeError:
        return blob.decode("cp1252", errors="replace")


def _read_text(text: str, extension: str) -> Table:
    stripped = text.lstrip()
    if stripped.startswith(("{", "[")):
        first_line = stripped.split("\n", 1)[0].strip()
        if stripped.startswith("{") and "\n" in stripped.strip() and _is_json_object(first_line):
            return _records_to_table(_jsonl_records(stripped))
        return _records_to_table(_json_records(stripped))
    named = "\t" if extension in ("tsv", "tab") else ""
    split = {sign: _split_by(sign, text) for sign in _DELIMITERS}
    # A sign that makes a table, the extension's first; else the widest header, and of one column the sign in no cell.
    sign = max(split, key=lambda s: (split[s][0], s == named, *split[s][1:]))
    stated = _STATED_SIGN.match(text)
    rows = _numbered(text, stated[1] if stated else sign)
    try:
        if stated:
            next(rows)
        _, header = next(rows, (0, []))
        if not any(cell.strip() for cell in header):
            raise IngestError(reason="unreadable", message="File has no header row.")
        headers = _unique_headers(header)
        return _records_to_table(_record(headers, cells, f"Line {line}") for line, cells in rows)
    except csv.Error as exc:
        raise IngestError(reason="unreadable", message=f"Parse failed: {exc}") from None


def _numbered(text: str, sign: str) -> Iterator[tuple[int, list[str]]]:
    """Each record beside the line it starts on; one of several lines must close its quotes, or it swallowed them."""
    lines, start = list(io.StringIO(text)), 0
    reader = csv.reader(lines, delimiter=sign)
    for cells in reader:
        if reader.line_num - start > 1:
            try:
                list(csv.reader(lines[start : reader.line_num], delimiter=sign, strict=True))
            except csv.Error:
                said = f'line {start + 1} opens a double quote (") that nothing closes, so it holds the lines after it.'
                raise csv.Error(f'{said} Close it, or write one that is text as "" in a quoted cell.') from None
        yield start + 1, cells
        start = reader.line_num


def _record(headers: list[str], cells: Sequence[Any], at: str) -> dict[str, Any]:
    past = cells[len(headers) :]
    # A sheet pads each row with a thousand blanks, counted first.
    if past.count(None) < len(past) and any(map(_stringify_cell, past)):
        said = f"{at} holds more cells than its header of {len(headers)} ({', '.join(headers)})."
        do = "Name every column there, delete a title above it, and double-quote a cell that holds the separator."
        raise IngestError(reason="unreadable", message=f"{said} {do}")
    return dict(zip(headers, cells, strict=False))


def _is_json_object(line: str) -> bool:
    try:
        return isinstance(json.loads(line), dict)
    except json.JSONDecodeError:
        return False


def _split_by(sign: str, text: str) -> tuple[bool, int, bool]:
    """Whether *sign* makes a table of *text*, the width of its header, and whether each record is as wide."""
    try:
        widths = [len(record) for record in csv.reader(io.StringIO(text), delimiter=sign) if record]
    except csv.Error:
        widths = []
    agree = len(set(widths)) == 1
    return agree and len(widths) > 1 and widths[0] > 1, widths[0] if widths else 0, agree


def _json_records(text: str) -> list[dict[str, Any]]:
    try:
        doc: Any = json.loads(text)
    except json.JSONDecodeError as exc:
        raise IngestError(reason="bad_json", message=f"JSON parse failed: {exc}") from None
    if isinstance(doc, list):
        return _list_records(doc)
    if isinstance(doc, dict):
        # Every top-level list of rows, whatever it is called: `train` + `test` are one bank.
        nested = [
            record
            for value in doc.values()
            if isinstance(value, list) and value and all(isinstance(r, dict) for r in value)
            for record in value
        ]
        if nested:
            return nested
        cols = {k: v for k, v in doc.items() if isinstance(v, list)}
        if cols and len(cols) == len(doc) and len({len(v) for v in cols.values()}) == 1:
            n = len(next(iter(cols.values())))
            return [{k: cols[k][i] for k in cols} for i in range(n)]
    raise IngestError(
        reason="bad_json",
        message="JSON must hold rows: a list of objects, a list of lists under a header row, "
        "an object wrapping such a list, or an object of equal-length columns.",
    )


def _list_records(doc: list[Any]) -> list[dict[str, Any]]:
    if all(isinstance(r, dict) for r in doc):
        return doc
    if doc and all(isinstance(r, list) for r in doc):
        headers = _unique_headers(doc[0])
        return [_record(headers, row, f"Row {number}") for number, row in enumerate(doc[1:], start=2)]
    if all(not isinstance(r, (dict, list)) for r in doc):
        return [{"value": r} for r in doc]
    raise IngestError(reason="bad_json", message="A JSON list must hold rows of one kind.")


def _jsonl_records(text: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for ordinal, line in enumerate(text.split("\n"), start=1):
        if not (stripped := line.strip()):
            continue
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise IngestError(reason="bad_json", message=f"Line {ordinal}: JSON parse failed: {exc}") from None
        if not isinstance(obj, dict):
            raise IngestError(reason="bad_json", message=f"Line {ordinal}: a JSONL row is an object.")
        records.append(obj)
    return records


def _check_width(columns: int) -> None:
    if columns > MAX_COLUMNS:
        raise IngestError(reason="too_large", message=f"Upload exceeds the per-file cap of {MAX_COLUMNS} columns.")


def _unique_headers(raw: Iterable[Any]) -> list[str]:
    """A blank header is named by position, a repeated one numbered: a column is never dropped."""
    cells = list(raw)
    _check_width(len(cells))
    headers: dict[str, None] = {}
    for i, cell in enumerate(cells, start=1):
        base = name = _stringify_cell(cell) or f"column_{i}"
        n = 2
        while name in headers:
            name, n = f"{base}_{n}", n + 1
        headers[name] = None
    return list(headers)


def _records_to_table(records: Iterable[dict[Any, Any]]) -> Table:
    keys: dict[Any, None] = {}
    raw_rows: list[dict[Any, str]] = []
    for rec in records:
        keys |= dict.fromkeys(rec)
        _check_width(len(keys))
        cells = {key: _stringify_cell(value) for key, value in rec.items()}
        if not any(cells.values()):
            continue
        if len(raw_rows) >= MAX_SAMPLES:
            raise IngestError(reason="too_large", message=f"Upload exceeds the per-file cap of {MAX_SAMPLES} rows.")
        raw_rows.append(cells)
    if not keys:
        raise IngestError(reason="empty", message="No rows found in the upload.")
    if not raw_rows:
        raise IngestError(reason="empty", message="Upload parsed but has zero data rows.")
    headers = _unique_headers(keys)
    rows = tuple({h: row.get(k, "") for h, k in zip(headers, keys, strict=True)} for row in raw_rows)
    return Table(headers=tuple(headers), rows=rows)


def _stringify_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value).strip()


def _sheet_cell(value: Any) -> Any:
    # A spreadsheet stores every number as a float, `3.0` for the label `3`, and every day as its midnight.
    value = value.date() if isinstance(value, datetime) and value.time() == time.min else value
    return int(value) if isinstance(value, float) and value.is_integer() else value


def _read_workbook(blob: bytes) -> Table:
    require_extra(Extra.EXCEL)
    import openpyxl  # lazy: an extra, and off the hot text path

    try:
        wb = openpyxl.load_workbook(io.BytesIO(blob), read_only=True, data_only=True)
    except Exception as exc:  # openpyxl raises a grab-bag of errors on bad blobs
        raise IngestError(reason="unreadable", message=f"Excel parse failed: {exc}") from exc
    try:
        if (ws := wb.active) is None:
            raise IngestError(reason="unreadable", message="Excel workbook has no active sheet.")
        # The declared <dimension> and row `r=` gaps are the file's claim: the caps bound the walk.
        ws.reset_dimensions()
        rows = ws.iter_rows(max_row=_MAX_SCANNED_ROWS + 1, max_col=MAX_COLUMNS + 1, values_only=True)
        unread = ", ".join(repr(sheet.title) for sheet in wb.worksheets if sheet.title != ws.title)
        said = f"Read the sheet {ws.title!r}, the one open when the file was saved, and not {unread}" if unread else ""
        return replace(_records_to_table(_sheet_records(rows)), sheet=said)
    finally:
        wb.close()


def _sheet_records(rows: Iterable[tuple[Any, ...]]) -> Iterator[dict[str, Any]]:
    headers: list[str] = []
    for scanned, cells in enumerate(rows, start=1):
        # A blank row is skipped, never free: a run of them is the file's claim, so it counts toward a ceiling.
        if scanned > _MAX_SCANNED_ROWS:
            said = f"Upload exceeds the per-file cap of {_MAX_SCANNED_ROWS} rows, blank ones included."
            raise IngestError(reason="too_large", message=said)
        if headers:
            yield {h: _sheet_cell(c) for h, c in _record(headers, cells, f"Row {scanned}").items()}
        elif filled := [i for i, cell in enumerate(cells, start=1) if _stringify_cell(cell)]:
            headers = _unique_headers(cells[: filled[-1]])
    if not headers:
        raise IngestError(reason="unreadable", message="The sheet has no header row.")


def materialize_samples(table: Table, *, query_col: str, ground_truth_col: str) -> list[Sample]:
    """In FILE order: a run's partition seed ranks rows by content, so no position is tied to a label."""
    for label, col in (("query", query_col), ("ground_truth", ground_truth_col)):
        if col not in table.headers:
            raise IngestError(
                reason="missing_column",
                message=(
                    f"{label} column {col!r} is not one of the uploaded headers {list(table.headers) or '<none>'}."
                ),
            )
    # Validated in FILE order so a rejection quotes the operator's own row number.
    samples: list[Sample] = []
    for ordinal, row in enumerate(table.rows, start=1):
        for col in (query_col, ground_truth_col):
            if not row.get(col, ""):
                raise IngestError(reason="missing_value", message=f"Row {ordinal}: empty {col!r} cell.")
        samples.append(Sample(id=ordinal - 1, query=row[query_col], ground_truth=row[ground_truth_col]))
    return samples


def _dedup_terms(values: Iterable[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(term for value in values if (term := value.strip()) not in ("", "--")))


def parse_answer_terms(blob: bytes, filename: str) -> tuple[str, ...]:
    if not _is_workbook(blob) and file_extension(filename) in ("txt", ""):
        terms = _dedup_terms(decode_text(blob).splitlines())
    else:
        table = parse_table(blob, filename)
        terms = _dedup_terms(row.get(table.headers[0], "") for row in table.rows)
    if not terms:
        raise IngestError(reason="empty", message="The answer terms have no usable entry (every line was blank).")
    return terms


def read_answer_terms_file(dataset_dir: Path) -> tuple[str, ...]:
    path = dataset_dir / ANSWER_TERMS_FILE
    return _dedup_terms(path.read_text(encoding="utf-8").splitlines()) if path.is_file() else ()


def answer_terms_from_rows(rows: Iterable[dict[str, Any]], column: str) -> tuple[str, ...]:
    return _dedup_terms(str(row.get(column, "")) for row in rows)
