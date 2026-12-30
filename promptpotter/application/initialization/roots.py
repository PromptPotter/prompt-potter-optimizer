"""How the roots standing in one campaign read of each other, off what each filed: below the mint that asks it of a start
and the listing that serves it."""

import re
import unicodedata
from functools import partial

from promptpotter.domain.campaign import Campaign
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.hashing import stable_hash


def campaign_asked(stores: Stores, into: str | None, command_id: str, copied: Campaign | None) -> str:
    """The campaign an act's named roots join: the one it names (*into*), else a copy's its source's (*copied*, none
    where it copies none), one the source opens with it bearing the source's own name, else one named for its act, so
    every job of the act names one."""
    if into is not None:
        return into
    act = stable_hash([command_id], length=8)
    if copied is None:
        return f"campaign-{act}"
    held = stores.campaigns
    if (standing := held.standing(copied)) is not None:
        return standing.campaign_name
    name = (spelled(root_name(stores, copied)) or spelled(bare_name(copied)))[:64]
    # Never one another campaign or a root's id holds.
    return f"{name[:55]}-{act}" if held.roots(name).ids or name in held.list_campaign_ids() else name


def spelled(name: str) -> str:
    """*name* in the letters a campaign's takes (`RootName`), an accented one by its base letter; empty where it holds
    none of them."""
    letters = "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c))
    return re.sub(r"[^A-Za-z0-9_-]+", "-", letters).strip("-")


def row_name(stores: Stores, root: Campaign) -> str:
    """What *root*'s own row is headed: what the campaign it stands in calls it, else its label, else its dataset."""
    line = stores.campaigns.standing(root)
    return (root.label or root.dataset_name) if line is None else line.name


def root_name(stores: Stores, root: Campaign) -> str:
    """What a text with no row beside it calls *root*, no two alike: its row's name, else its `bare_name`."""
    line = stores.campaigns.standing(root)
    return (root.label or bare_name(root)) if line is None else line.name


def bare_name(root: Campaign) -> str:
    """What *root* is called where nobody named it: its dataset with its id's suffix."""
    return f"{root.dataset_name} ·{root.campaign_id.rpartition('__')[2]}"


def start_of(stores: Stores, root: Campaign) -> CycleStart | None:
    minted = stores.campaigns.state(root.root_hop, CycleState.facts).minted
    return None if minted is None else minted.start


def stands_in(stores: Stores, campaign_name: str) -> dict[str, str]:
    """Each root of *campaign_name* that grades what another root standing there found, by campaign id, and that
    source's: it reads in its source's place. It started from a candidate of it, or, where its source elected none, from
    its origin with nothing edited and no round to search."""
    standing = {root.campaign_id: root for root in stores.campaigns.roots(campaign_name).held.values()}
    # One root's fault is its own row's: here it is placed nowhere, and none in its place, beside every other.
    placed, walk = {}, CampaignWalk([], {})
    for campaign_id, root in standing.items():
        start = walk.read(campaign_id, partial(start_of, stores, root))
        if start is None or start.came_from is None:
            continue
        subject = Subject.parse_address(start.came_from)
        if (source := standing.get(subject.campaign_id)) is None:
            continue
        spec, own = root.declaration.spec, walk.read(source.campaign_id, partial(start_of, stores, source))
        regrades = (
            spec.whole_budget.rounds == 0
            and spec.model_dump() != source.declaration.spec.model_dump()
            and root.treatment.digest == source.treatment.digest
            and start.model_dump(exclude=(told := {"came_from", "written"}))
            == (own or CycleStart()).model_dump(exclude=told)
        )
        if subject.candidate_id or (
            regrades and walk.read(source.campaign_id, partial(elected, stores, source)) is False
        ):
            placed[campaign_id] = source.campaign_id
    return placed


def elected(stores: Stores, root: Campaign) -> bool:
    standing = stores.campaigns.standing_rounds(stores.campaigns.live_cycle(root.root_hop), moment=None).standing
    return standing is not None and standing.selection is not None and standing.selection.round > 0
