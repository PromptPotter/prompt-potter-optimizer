from functools import partial

from pydantic import Field

from promptpotter.application.datasets.loaders import version_of
from promptpotter.application.datasets.startability import dataset_reading, offered
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.command_payloads import Act
from promptpotter.domain.dataset_start import StartBlock
from promptpotter.domain.hierarchy import UnreadableEntry
from promptpotter.domain.paired_reading import Estimate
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
    return [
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


def no_dataset_hint(stores: Stores) -> str:
    """The terminal's note past a refusal naming no dataset: each offered name, its rows unread."""
    names = [
        f"  {ref.dataset.name}"
        for ref in list_readable_datasets(stores.dataset_roots)
        if offered(stores, ref.dataset.name)
    ]
    return "Available datasets, by name:\n\n" + ("\n".join(names) or "  (no datasets readable here)")


class OriginEntry(StrictModel):
    """A MINTED origin, its id the mint's hash; a dataset no campaign ran is a `DatasetIndexEntry`."""

    origin_id: str = Field(description="Origin content identity — its campaigns' root_content_hash")
    dataset_name: str = Field(description="Dataset this origin starts from")
    label: str = Field(default="", description="Operator-supplied label, if any")
    n_campaigns: int = Field(description="Active campaigns minted from this origin")
    origin_fitness: Estimate | None = Field(default=None, description="The origin's C0 score, as its round 0 closed")
    created_at: str = Field(description="ISO 8601 — earliest campaign on this origin")


class OriginListResponse(StrictModel):
    origins: list[OriginEntry] = Field(description="Runnable origins, newest first")
    unreadable: list[UnreadableEntry] = Field(
        description="Campaigns whose manifest or ledger is unreadable: `origins` counts none of the first and scores none."
    )


def _by_origin(campaigns: list[Campaign]) -> dict[str, list[Campaign]]:
    by_origin: dict[str, list[Campaign]] = {}
    for campaign in campaigns:
        by_origin.setdefault(campaign.origin_id, []).append(campaign)
    return by_origin


def _canonical(group: list[Campaign]) -> Campaign:
    return min(group, key=lambda c: c.created_at)


def canonical_origin_campaign(stores: Stores, origin_id: str) -> Campaign | None:
    group = _by_origin(stores.campaigns.list_campaigns(None, lifecycle="active")).get(origin_id)
    return _canonical(group) if group else None


def list_origins(stores: Stores) -> OriginListResponse:
    in_reach = {ref.dataset.name for ref in list_readable_datasets(stores.dataset_roots)}
    out: list[OriginEntry] = []
    walk = stores.campaigns.walk_campaigns(None, lifecycle="active")
    for origin_id, group in _by_origin(walk.readable).items():
        canonical = _canonical(group)
        # In reach only: its campaigns still list, each refusing a launch on the dataset it lost.
        if canonical.dataset_name not in in_reach:
            continue
        # The BEST across the origin's campaigns: origin scoring is nondeterministic at the backend.
        scores = [
            level
            for c in group
            if (
                standing := walk.read(c.campaign_id, partial(stores.campaigns.standing_rounds, c.root_hop, moment=None))
            )
            and (origin := standing.rounds.get(0))
            and origin.fold
            and (level := origin.fold.role("fitness"))
        ]
        out.append(
            OriginEntry(
                origin_id=origin_id,
                dataset_name=canonical.dataset_name,
                label=canonical.label,
                n_campaigns=len(group),
                origin_fitness=max(scores, key=lambda level: level.value, default=None),
                created_at=canonical.created_at,
            )
        )
    return OriginListResponse(origins=sorted(out, key=lambda o: o.created_at, reverse=True), unreadable=walk.entries())


class DatasetIndexResponse(StrictModel):
    datasets: list[DatasetIndexEntry]
