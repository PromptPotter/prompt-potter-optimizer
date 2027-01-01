from pydantic import Field

from promptpotter.application.datasets.loaders import version_of
from promptpotter.application.datasets.startability import dataset_reading, offered
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.command_payloads import Act
from promptpotter.domain.dataset_start import StartBlock
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.dataset_access import DatasetTier, list_readable_datasets
from promptpotter.infrastructure.store.stores import Stores


class DatasetIndexEntry(StrictModel):
    """One row in the dataset registry — backs the Dashboard ``New campaign`` view."""

    name: str = Field(description="The definition's path under its tier, `/`-separated.")
    title: str | None = Field(default=None, description="Display title: the definition's `card.title`.")
    tier: DatasetTier = Field(description="Where it is read from: the first of yours, install, research holding it.")
    summary: str | None = Field(default=None, description="What the dataset is: the definition's `card.summary`.")
    n_samples: int | None = Field(default=None, description="Rows held without a fetch; null when none are.")
    version: int | None = Field(description="The version a start takes, its newest; null where it has had one alone.")
    start_block: StartBlock | None = Field(description="Why a check-in cannot open it here; null where one can.")
    refusal: Refusal | None = Field(description="What refused its rows, naming its definition's field; null otherwise.")
    acts: list[Act] = Field(description="What its reader may do to it.")


def list_datasets(stores: Stores) -> list[DatasetIndexEntry]:
    delete = CommandKind.DELETE_DATASET
    files, stays = (
        delete in filable(stores.identity),
        (
            "Its campaigns and their results stay, but none can go on until you add the same dataset under this name again."
        ),
    )
    listed = [
        DatasetIndexEntry(
            name=ref.dataset.name,
            title=None if ref.card is None else ref.card.title,
            tier=ref.dataset.tier,
            summary=None if ref.card is None else ref.card.summary,
            n_samples=reading.n_held,
            version=version_of(stores, ref.dataset.name),
            start_block=reading.block,
            refusal=None if reading.refused is None else Refusal.of(reading.refused),
            acts=[Act.deletes(delete, ref.dataset.name, {"dataset_name": ref.dataset.name}, says=stays)]
            if files and ref.dataset.tier == "yours"
            else [],
        )
        for ref in list_readable_datasets(stores.dataset_roots)
        if offered(stores, ref.dataset.name)
        for reading in (dataset_reading(stores, ref.dataset.name),)
    ]
    return sorted(listed, key=lambda entry: entry.start_block is not None)


def no_dataset_hint(stores: Stores) -> str:
    """The terminal's note past a refusal naming no dataset: each offered name, its rows unread."""
    names = [
        f"  {ref.dataset.name}"
        for ref in list_readable_datasets(stores.dataset_roots)
        if offered(stores, ref.dataset.name)
    ]
    return "Available datasets, by name:\n\n" + ("\n".join(names) or "  (no datasets readable here)")


class DatasetIndexResponse(StrictModel):
    datasets: list[DatasetIndexEntry]
