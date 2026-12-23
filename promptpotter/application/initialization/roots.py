"""How the roots standing in one campaign read of each other, off what each filed: below the mint that asks it of a start
and the listing that serves it."""

from promptpotter.application.bench.line import live_cycle_run
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.command_payloads import RootsPayload
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.hashing import stable_hash


def campaign_asked(stores: Stores, payload: RootsPayload, command_id: str, source: Campaign | None) -> str:
    """The campaign *payload*'s named roots join: the one it names, else a copy's its *source*'s, else one named for
    its act, so every job of the act names one."""
    standing = stores.campaigns.standing(source) if payload.copies and source is not None else None
    return payload.into or (standing and standing.campaign) or f"campaign-{stable_hash([command_id], length=8)}"


def start_of(stores: Stores, root: Campaign) -> CycleStart | None:
    minted = stores.campaigns.read(root.root_hop, CYCLE_FACTS).minted
    return None if minted is None else minted.start


def stands_in(stores: Stores, campaign: str) -> dict[str, str]:
    """Each root of *campaign* that grades what another root standing there found, by campaign id, and that source's:
    it reads in its source's place. It started from a candidate of it, or, where its source elected none, from its
    origin with nothing edited and no round to search."""
    standing = {root.campaign_id: root for root in stores.campaigns.roots(campaign).values()}
    placed = {}
    for campaign_id, root in standing.items():
        start = start_of(stores, root)
        if start is None or start.came_from is None:
            continue
        subject = Subject.parse_address(start.came_from)
        if (source := standing.get(subject.campaign_id)) is None:
            continue
        spec, own = root.declaration.spec, start_of(stores, source) or CycleStart()
        regrades = (
            spec.budget.rounds == 0
            and spec != source.declaration.spec
            and root.treatment.digest == source.treatment.digest
            and start.model_dump(exclude={"came_from"}) == own.model_dump(exclude={"came_from"})
        )
        if subject.candidate_id or (regrades and not elected(stores, source)):
            placed[campaign_id] = source.campaign_id
    return placed


def elected(stores: Stores, root: Campaign) -> bool:
    picked = live_cycle_run(stores, stores.campaigns.live_cycle(root.root_hop)).selection
    return picked is not None and picked.round > 0
