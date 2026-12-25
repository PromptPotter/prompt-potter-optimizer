from functools import partial

from pydantic import Field, computed_field

from promptpotter.application.datasets.startability import dataset_reading, offered
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.dataset_start import StartBlock
from promptpotter.domain.hierarchy import UnreadableEntry
from promptpotter.domain.paired_reading import level_text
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
    start_block: StartBlock | None = Field(description="Why a check-in cannot open it here; null where one can.")
    refusal: Refusal | None = Field(description="What refused its rows, naming its definition's field; null otherwise.")


def list_datasets(stores: Stores) -> list[DatasetIndexEntry]:
    return [
        DatasetIndexEntry(
            name=ref.dataset.name,
            title=None if ref.card is None else ref.card.title,
            tier=ref.dataset.tier,
            summary=None if ref.card is None else ref.card.summary,
            n_samples=reading.n_held,
            start_block=reading.block,
            refusal=None if reading.refused is None else Refusal.of(reading.refused),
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
    n_samples: int | None = Field(default=None, description="Dataset sample count; ``null`` if unmaterialized")
    n_campaigns: int = Field(description="Active campaigns minted from this origin")
    origin_fitness: float | None = Field(default=None, description="The origin's C0 score, as its round 0 closed")
    created_at: str = Field(description="ISO 8601 — earliest campaign on this origin")

    @computed_field(description="SERVED: `origin_fitness` as a score; null beside it.")  # type: ignore[prop-decorator]
    @property
    def origin_fitness_text(self) -> str | None:
        return None if self.origin_fitness is None else level_text(self.origin_fitness, "score")


class OriginListResponse(StrictModel):
    origins: list[OriginEntry] = Field(description="Runnable origins, newest first")
    total: int = Field(description="Number of origins")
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
    n_samples = {
        r.dataset.name: dataset_reading(stores, r.dataset.name).n_held
        for r in list_readable_datasets(stores.dataset_roots)
    }
    out: list[OriginEntry] = []
    walk = stores.campaigns.walk_campaigns(None, lifecycle="active")
    for origin_id, group in _by_origin(walk.readable).items():
        canonical = _canonical(group)
        # In reach only: its campaigns still list, each refusing a launch on the dataset it lost.
        if canonical.dataset_name not in n_samples:
            continue
        # The BEST across the origin's campaigns: origin scoring is nondeterministic at the backend.
        scores = [
            origin.fitness
            for c in group
            if (index := walk.read(c.campaign_id, partial(stores.campaigns.load, c.root_hop, moment=None))) is not None
            for origin in index.rounds[:1]
            if origin.round == 0 and origin.fitness is not None
        ]
        out.append(
            OriginEntry(
                origin_id=origin_id,
                dataset_name=canonical.dataset_name,
                label=canonical.label,
                n_samples=n_samples.get(canonical.dataset_name),
                n_campaigns=len(group),
                origin_fitness=max(scores) if scores else None,
                created_at=canonical.created_at,
            )
        )
    return OriginListResponse(
        origins=sorted(out, key=lambda o: o.created_at, reverse=True), total=len(out), unreadable=walk.entries()
    )


class DatasetIndexResponse(StrictModel):
    datasets: list[DatasetIndexEntry]
