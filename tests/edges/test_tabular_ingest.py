"""An uploaded table (`promptpotter/application/datasets/tabular_ingest.py::read_tabular`): what it reads and what bounds a walk."""

import io
import json
import re
import zipfile

import openpyxl
import pytest

from promptpotter.application.datasets.tabular_ingest import IngestError, read_tabular

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")


_EXPORTED_ROWS = [{"query": "Café au lait?", "label": "Getränk"}, {"query": "Smørrebrød", "label": "Essen"}]


async def test_an_exported_table_reads_to_the_labels_it_holds() -> None:
    # A mis-decoded label grades every cell against text the person never wrote, with no error.
    for filename, blob in (
        ("excel.csv", "query;label\r\nCafé au lait?;Getränk\r\nSmørrebrød;Essen\r\n".encode("cp1252")),
        ("unicode.txt", "query\tlabel\nCafé au lait?\tGetränk\nSmørrebrød\tEssen\n".encode("utf-16")),
        ("bare.txt", "query\tlabel\nCafé au lait?\tGetränk\nSmørrebrød\tEssen\n".encode("utf-16-le")),
        ("bom.csv", "query,label\nCafé au lait?,Getränk\nSmørrebrød,Essen\n".encode("utf-8-sig")),
        ("lines.json", "\n".join(json.dumps(r, ensure_ascii=False) for r in _EXPORTED_ROWS).encode()),
    ):
        table = await read_tabular(blob, filename)
        assert (table.headers, list(table.rows)) == (("query", "label"), _EXPORTED_ROWS), (
            f"{filename}: an exported table read to labels it does not hold"
        )


async def test_an_opendocument_repeat_count_is_the_files_claim() -> None:
    # Blanks keep their columns, tails stay unexpanded, and a valued repeat stops at the cap
    # instead of allocating what it declares.
    def ods(*rows: str) -> bytes:
        ns = " ".join(f'xmlns:{p}="urn:oasis:names:tc:opendocument:xmlns:{p}:1.0"' for p in ("office", "table", "text"))
        body = f"<table:table>{''.join(rows)}</table:table>"
        content = f"<office:document-content {ns}>{body}</office:document-content>"
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as zf:
            zf.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
            zf.writestr("content.xml", content)
        return out.getvalue()

    def row(*cells: str, repeat: int = 1) -> str:
        tag = f'table:table-row table:number-rows-repeated="{repeat}"'
        return f"<{tag}>{''.join(cells)}</table:table-row>"

    def cell(value: str, repeat: int = 1) -> str:
        tag = f'table:table-cell table:number-columns-repeated="{repeat}"'
        return f"<{tag}>{f'<text:p>{value}</text:p>' if value else ''}</table:table-cell>"

    tail = cell("", 16_384)
    sheet = ods(
        row(cell("query"), cell("", 2), cell("label"), tail),
        row(cell("Café"), cell("", 2), cell("Getränk", 1_000_000_000), tail),
        row(tail, repeat=1_048_000),
    )
    assert (await read_tabular(sheet, "s.ods")).rows == (
        {"query": "Café", "column_2": "", "column_3": "", "label": "Getränk"},
    ), "an OpenDocument repeat shifted a column or expanded a blank tail"
    for refused in (
        ods(row(cell("query"), cell("label", 1_000_000_000)), row(cell("x", 1_000_000_000))),
        ods(row(cell("query")), row(cell("q"), repeat=1_000_000_000)),
    ):
        with pytest.raises(IngestError):
            await read_tabular(refused, "s.ods")
    header_row = row(cell("query"), cell("label"))
    plain = ods(header_row, *(row(*map(cell, r.values())) for r in _EXPORTED_ROWS))
    assert list((await read_tabular(plain, "s.ods")).rows) == _EXPORTED_ROWS, "an OpenDocument misread"


async def test_an_excel_dimension_and_row_number_bound_no_walk() -> None:
    # They are claims too: the caps bound the walk, not the sheet.
    def xlsx(dimension: str, last_row: int) -> bytes:
        wb = openpyxl.Workbook()
        ws = wb.active
        assert ws is not None
        for r in ({"query": "query", "label": "label"}, *_EXPORTED_ROWS):
            ws.append(list(r.values()))
        written = io.BytesIO()
        wb.save(written)
        out = io.BytesIO()
        with zipfile.ZipFile(written) as src, zipfile.ZipFile(out, "w") as dst:
            for info in src.infolist():
                data = src.read(info)
                if info.filename == "xl/worksheets/sheet1.xml":
                    text = re.sub(r'<dimension ref="[^"]*"', f'<dimension ref="{dimension}"', data.decode())
                    data = re.sub(r'r="([AB]?)3"', rf'r="\g<1>{last_row}"', text).encode()
                dst.writestr(info, data)
        return out.getvalue()

    assert list((await read_tabular(xlsx("A1:B3", 3), "s.xlsx")).rows) == _EXPORTED_ROWS
    padded = await read_tabular(xlsx("A1:XFD1048576", 3), "s.xlsx")
    assert list(padded.rows) == _EXPORTED_ROWS, "a declared Excel dimension padded the walk"
    with pytest.raises(IngestError):
        await read_tabular(xlsx("A1:B3", 1_048_576), "s.xlsx")
