from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from promptpotter.infrastructure.store.io import Appended, appending


class Log[R]:
    """The appender of a folded log (`CycleEventLog`, `CommandLog`, `ChargeBook`); a leaf file no
    fold reads keeps `io.py::append_jsonl`. *encode* is the row adapter, as the log's reader reads
    a line back. A batch is one locked write, landing past the torn tail `io.py::appending` cuts;
    *check* runs under that lock, so what it raises refuses the rows inside the write; and a
    batch holding a row *durable* names is fsynced before it returns."""

    def __init__(
        self,
        path: Path,
        encode: Callable[[R], bytes],
        *,
        durable: Callable[[R], bool] = lambda _: False,
    ) -> None:
        self.path, self._encode, self._durable = path, encode, durable

    def append(self, *rows: R, check: Callable[[], object] = lambda: None) -> Appended:
        lines = tuple(map(self._encode, rows))
        with appending(self.path, durable=any(map(self._durable, rows))) as put:
            check()
            return Appended(lines, put(b"\n".join(lines)))
