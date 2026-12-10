"""An upload refused keeps nothing of it, and one tenant's refusal never holds another's
(`promptpotter/application/datasets/ingest.py`)."""

import asyncio

import pytest

from edges.security_world import _delegate_of, _tree, _uploader
from promptpotter.application.datasets import tabular_ingest
from promptpotter.application.datasets.ingest import ingest_draft
from promptpotter.application.datasets.tabular_ingest import IngestError
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import NotFoundError

pytestmark = pytest.mark.usefixtures("served_home")


@pytest.mark.usefixtures("offline")
async def test_a_header_of_one_repeated_name_is_refused_at_once_while_a_second_tenant_is_answered(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ada, eve = (_uploader(u) for u in ("ada-id", "eve-id"))
    header = b"a," * 100_000 + b"a\n"
    # Bounded by what was read, never by seconds: every cell a header names passes through here.
    named: list[object] = []
    stringify = tabular_ingest._stringify_cell

    def counted(cell: object) -> str:
        named.append(cell)
        return stringify(cell)

    monkeypatch.setattr(tabular_ingest, "_stringify_cell", counted)

    async def refusal() -> IngestError:
        with pytest.raises(IngestError) as refused:
            await ingest_draft(stores=ada, blob=header, filename="wide.csv")
        return refused.value

    refused, answered = await asyncio.gather(refusal(), ingest_draft(stores=eve, blob=b"q,a\nx,y\n", filename="t.csv"))
    assert refused.reason == "too_large", "a header past the column cap was read"
    assert len(named) < 100, f"a header past the column cap had {len(named)} cells named before its refusal"
    assert answered.slug == "t", "a second tenant's upload went unanswered beside it"


@pytest.mark.usefixtures("offline")
async def test_a_refused_upload_keeps_nothing_of_it(built_stores: Stores) -> None:
    # Bytes no table parses, and a delegate's check-in refused before it is fetched.
    for refused, stores, blob in (
        (IngestError, _uploader("ada-id"), b"\x00\x01 not a table \x00"),
        (NotFoundError, _delegate_of(built_stores), b"q,a\nx,y\n"),
    ):
        before = await asyncio.to_thread(_tree, stores)
        with pytest.raises(refused):
            await ingest_draft(stores=stores, blob=blob, filename="x.csv")
        assert await asyncio.to_thread(_tree, stores) == before, "a refused upload was kept"
