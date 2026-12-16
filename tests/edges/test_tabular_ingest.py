"""An uploaded table (`promptpotter/application/datasets/tabular_ingest.py::read_tabular`): what it reads."""

import io
import json
import zipfile

from promptpotter.application.datasets.tabular_ingest import read_tabular

_EXPORTED_ROWS = [{"query": "Café au lait?", "label": "Getränk"}, {"query": "Smørrebrød", "label": "Essen"}]


def _ods(*rows: tuple[tuple[str, int], ...]) -> bytes:
    """An OpenDocument sheet of *rows*, each cell its value and the columns it repeats over."""
    ns = " ".join(f'xmlns:{p}="urn:oasis:names:tc:opendocument:xmlns:{p}:1.0"' for p in ("office", "table", "text"))
    body = "".join(
        "<table:table-row>"
        + "".join(
            f'<table:table-cell table:number-columns-repeated="{n}">{f"<text:p>{v}</text:p>" if v else ""}'
            "</table:table-cell>"
            for v, n in cells
        )
        + "</table:table-row>"
        for cells in rows
    )
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as zf:
        zf.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
        content = f"<office:document-content {ns}><table:table>{body}</table:table></office:document-content>"
        zf.writestr("content.xml", content)
    return out.getvalue()


async def test_an_exported_table_reads_to_the_labels_it_holds() -> None:
    # A mis-decoded label grades every cell against text the person never wrote, with no error.
    aligned = [{"query": "Café", "column_2": "", "column_3": "", "label": "Getränk"}]
    for filename, blob, held in (
        ("excel.csv", "query;label\r\nCafé au lait?;Getränk\r\nSmørrebrød;Essen\r\n".encode("cp1252"), _EXPORTED_ROWS),
        ("unicode.txt", "query\tlabel\nCafé au lait?\tGetränk\nSmørrebrød\tEssen\n".encode("utf-16"), _EXPORTED_ROWS),
        ("bare.txt", "query\tlabel\nCafé au lait?\tGetränk\nSmørrebrød\tEssen\n".encode("utf-16-le"), _EXPORTED_ROWS),
        ("bom.csv", "query,label\nCafé au lait?,Getränk\nSmørrebrød,Essen\n".encode("utf-8-sig"), _EXPORTED_ROWS),
        ("lines.json", "\n".join(json.dumps(r, ensure_ascii=False) for r in _EXPORTED_ROWS).encode(), _EXPORTED_ROWS),
        # An OpenDocument repeat is the file's claim: blanks keep their columns.
        ("aligned.ods", _ods((("query", 1), ("", 2), ("label", 1)), (("Café", 1), ("", 2), ("Getränk", 1))), aligned),
    ):
        table = await read_tabular(blob, filename)
        assert (table.headers, list(table.rows)) == (tuple(held[0]), held), (
            f"{filename}: an exported table read to labels it does not hold"
        )
