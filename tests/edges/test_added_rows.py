"""The rows a person adds to a dataset (`application/datasets/added_rows.py`), beside what its searches read."""

import pytest

from edges.identity_world import _DECL, _minted
from promptpotter.application.datasets.added_rows import edit_dataset_rows
from promptpotter.application.datasets.loaders import opened_bank
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.domain.bank import Bank
from promptpotter.domain.bench import DatasetSplit, partition_bank
from promptpotter.domain.command_payloads import EditRowsPayload
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError

_SPLIT = {"bench": 6, "demo": 4, "tolerance": 0}


@pytest.mark.usefixtures("offline")
def test_no_row_a_search_read_is_in_the_test_set_after_any_edit(built_stores: Stores) -> None:
    def table(numbers: range, truth: str = "TRUE", p: str = "claim") -> bytes:
        return "\n".join(["query,ground_truth", *(f"{p} number {n},{truth}" for n in numbers)]).encode()

    kept, own = built_stores.tenant_datasets.keep_upload(table(range(40)), "csv"), range(40)
    # Its first five are quoted in the prompt it starts from, so it leaves them out.
    quoted = {"leaves_out": [1, 2, 3, 4, 5]}
    source = {"recipe": "table", "upload": kept.name, "query": "query", "truth": "ground_truth", **quoted}
    campaign = {**_DECL["campaign"], "dataset_split": _SPLIT}
    definition = {**_DECL, "source": source, "campaign": campaign}
    write_yaml(built_stores.tenant_datasets.dataset_dir("fed") / DEFINITION_FILE, definition)
    minted = _minted(built_stores, "fed")
    drawn, read = minted.drawn, {f"claim number {n}" for n in range(5)}
    read |= {row.query for row in (*drawn.search, *drawn.demo)}
    built_stores.campaigns.delete_campaign(minted.campaign_id, keep_results=False)

    def bank() -> Bank:
        return opened_bank(built_stores, offered_dataset(built_stores, "fed"))

    def edited(file: bytes | None = None, joins: str | None = None, *, out: bool = False) -> None:
        # Every row but the new one the edit before it brought, as a person names them.
        slots = [row.id for row in bank().asked if row.query.startswith("claim")] if out else []
        asked = EditRowsPayload.model_validate({"dataset_name": "fed", "file": file, "joins": joins, "take_out": slots})
        edit_dataset_rows(built_stores, asked, "press")
        sets = partition_bank(bank().samples, DatasetSplit(**_SPLIT), seed=0)
        assert not read & {row.query for row in sets.bench}, f"in the test set though read: {joins=} {out=}"

    edited(table(range(5), p="new"), "test")
    edited(table(range(5, 10), p="new"), "training")
    with pytest.raises(OperatorInputError):
        edited(table(range(5)), "test")
    edited(table(own), "training")
    edited(out=True)
    with pytest.raises(OperatorInputError):
        edited(table(own), "test")
    edited(table(own), "training")
    edited(out=True)
    edited(table(own, "FALSE"), "training")
    held = {row.query for row in bank().asked if row.held_out}
    assert any(query.startswith("new") for query in held), "vacuous: no added row is in the test set"
