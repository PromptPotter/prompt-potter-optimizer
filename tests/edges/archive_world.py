"""What the archive's edge files share: an arm's remembered reading, an origin's forks and a displaced
line."""

from typing import NamedTuple

from promptpotter.application.hierarchy_listing import list_hierarchy
from promptpotter.domain.bank import Bank
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.hierarchy import HierarchyCampaign
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.scoring import Scorer
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import ArmOf, list_populations, load_population
from promptpotter.infrastructure.store.stores import Stores


def _remembered_at(stores: Stores, scope: ArmOf, bank: Bank) -> set[str]:
    """Every answer a population read under the arm's *scope* holds."""
    with scoped(memory=scope):
        return {
            answer.answer for entry in list_populations(stores, bank) for answer in load_population(stores, entry, bank)
        }


class _OriginForks(NamedTuple):
    hop: CycleHop
    scorer: Scorer
    # The crowned arm of `line`'s round 1, what it paid, and the arm's memory before either fork.
    key: ArmKey
    paid: set[str | None]
    before: set[str]
    unmodified: CycleHop
    edited: CycleHop


class _Displaced(NamedTuple):
    parent: CycleHop
    fork: CycleHop
    before: list[tuple[int, ArmKey]]


def _listed(stores: Stores, campaign_id: str) -> HierarchyCampaign:
    [listed] = list_hierarchy(
        stores, inside=(), dataset=None, lifecycle="all", campaign_id=campaign_id, attached_only=False, depth=1
    ).entries
    assert isinstance(listed, HierarchyCampaign), "guard"
    return listed
