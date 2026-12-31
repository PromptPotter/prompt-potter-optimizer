from collections import defaultdict
from collections.abc import Collection, Sequence
from functools import partial
from statistics import fmean
from typing import NamedTuple

from promptpotter.application.datasets.tabular_ingest import decode_text
from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.cycle_state import StandingCloses
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.paired_reading import MemberAddress, ReadingState, ReadPair
from promptpotter.domain.pool import PoolEntry, asked, entry_id, read_blocks
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.read_model import LedgerSpan, read_fold
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.tenant_dataset_store import UPLOAD_NAME
from promptpotter.shared.errors import OperatorInputError

# Of what runs earned; a set one hands in takes any: instruction/problem_description are task-specific; the reply form is its evaluator's (`matchers.py::reply_form`).
_REUSABLE_FIELDS: frozenset[str] = frozenset({"persona", "task_intent", "thinking_style"})
assert set(PROMPT_FIELDS) >= _REUSABLE_FIELDS


def _credible_lift(reading: ReadPair) -> float | None:
    """Fitness, never the run's timed lead: blocks pool across campaigns, each with a goal of its own."""
    lift = reading.on_whole_set
    if lift is None or lift.estimate.ci_lo is None or lift.estimate.ci_lo <= 0:
        return None
    return lift.estimate.value


class _Earned(NamedTuple):
    """An arm's credible lift over the individual it was READ against: a round's arms may have several parents."""

    arm: MemberAddress
    reference_id: str
    lift: float


class RoundEarned(NamedTuple):
    """What a closed round earned (`_accumulate` pools it): its credible lifts in slot order, and its individuals'
    reusable texts, which any round's lift may be read against."""

    lifts: tuple[_Earned, ...]
    texts: dict[str, dict[Locus, str]]

    @classmethod
    def of(cls, closed: RoundClosedRecord) -> RoundEarned:
        lifts = tuple(
            _Earned(reading.b.address, reading.a.address.individual_id, lift)
            for key in closed.proposed
            if (reading := closed.vs_reference(key)) is not None
            and reading.state is ReadingState.READ
            and (lift := _credible_lift(reading)) is not None
        )
        texts = {
            arm.individual.id: {
                Locus(node, field): text
                for node, prompt in arm.individual.prompts.items()
                for field, text in prompt.fields.items()
                if field in _REUSABLE_FIELDS
            }
            for arm in closed.arms.values()
        }
        return cls(lifts, texts)


type RoundsEarned = dict[int, RoundEarned]


def _earned(closes: StandingCloses) -> RoundsEarned:
    return {n: RoundEarned.of(closed) for n, closed in closes.value().items()}


def _accumulate(
    stores: Stores,
    campaign: Campaign,
    answer_space: str,
    acc: dict[tuple[str, str], list[float]],
    counted: set[MemberAddress],
) -> None:
    """Pools what *campaign* earned, where it searched *answer_space*."""
    if drawn_partition(stores.campaigns, campaign.root_hop).answer_space != answer_space:
        return
    for hop in stores.campaigns.campaign_cycle_hops(campaign.campaign_id):
        rounds = read_fold(LedgerSpan(stores.campaigns.ledger(hop)), StandingCloses, _earned)
        texts = {individual_id: held for closed in rounds.values() for individual_id, held in closed.texts.items()}
        for _, closed in sorted(rounds.items()):
            # A reading is its address: a fork's chain and a repair's re-close each carry it again.
            for arm, reference_id, lift in [one for one in closed.lifts if one.arm not in counted]:
                counted.add(arm)
                if (reference := texts.get(reference_id)) is None:
                    continue
                own = texts[arm.individual_id]
                # By field name, across nodes: a block earned on one node's `persona` is a `persona`.
                for locus in dict.fromkeys((*reference, *own)):
                    if own.get(locus) != reference.get(locus) and (block := own.get(locus, "").strip()):
                        acc[(locus.key, block)].append(lift)


# How many blocks of one field a campaign's path keeps.
_PER_FIELD = 3


def _mined(stores: Stores, walk: CampaignWalk, reached: Collection[str], answer_space: str) -> list[PoolEntry]:
    """The blocks the campaigns *reached* earned on *answer_space*, the best mean lift first."""
    acc: dict[tuple[str, str], list[float]] = defaultdict(list)
    counted: set[MemberAddress] = set()
    for campaign in walk.foldable:
        if campaign.campaign_id in reached:
            walk.read(campaign.campaign_id, partial(_accumulate, stores, campaign, answer_space, acc, counted))
    lifts = {at: fmean(held) for at, held in acc.items()}
    best = sorted(lifts, key=lambda at: lifts[at], reverse=True)
    return [PoolEntry(id=entry_id(field, text), text=text) for field, text in best]


def pool_offers(stores: Stores, answer_space: str) -> list[str]:
    """The paths `pool_entries` takes on *answer_space*, one a campaign name, `*` first."""
    walk = stores.campaigns.walk_campaigns(lifecycle="all")
    earned = {c.campaign_id for c in walk.foldable if _mined(stores, walk, [c.campaign_id], answer_space)}
    names = stores.campaigns.filed_under(walk)
    offered = sorted({names[at] for at in earned} - {names[at] for at in walk.unreadable})
    return ["*", *offered] if offered and not walk.unreadable else offered


def names_set(path: str) -> bool:
    """Whether *path* reads a file the account was handed, by the name it is kept under, and so no earlier run."""
    return UPLOAD_NAME.fullmatch(path.partition("/")[0]) is not None


def _refused(path: str, said: str) -> OperatorInputError:
    return OperatorInputError(f"block_pool.active names {path!r}, which {said}", code="optimizer_overlay")


def _of_set(stores: Stores, path: str) -> list[PoolEntry]:
    """The blocks of the set *path* names, or of its one ``/field`` or ``/entry id``, in the order it lists them."""
    kept, _, part = path.partition("/")
    try:
        blocks = read_blocks(decode_text(stores.tenant_datasets.upload_path(kept).read_bytes()))
    except FileNotFoundError:
        raise _refused(path, "is no file this account was handed") from None
    except ValueError as exc:
        raise _refused(path, f"is no set of blocks: {exc}") from exc
    if not (held := [block for block in blocks if part in ("", block.field, block.id)]):
        raise _refused(path, "keeps no block: a set lists one a line, a JSON object with a prompt `field` and a `text`")
    return held


def pool_entries(stores: Stores, paths: Sequence[str], answer_space: str) -> tuple[PoolEntry, ...]:
    """What `block_pool.active` keeps: of a set the account was handed, what `_of_set` reads; of the blocks other runs
    measured as a lift on *answer_space*, a path is ``*``, a campaign by id or name, one ``/field`` of it, or an entry's
    id. ``<campaign>/asked`` keeps none: it adds to each block the answers that campaign had of it, on any dataset.
    Refused where a campaign it reaches does not read, or it keeps none; no path opens no campaign."""
    if not paths:
        return ()
    walk = stores.campaigns.walk_campaigns(lifecycle="all")
    names, pool, counted = stores.campaigns.filed_under(walk), dict[str, PoolEntry](), set[str]()
    for path in paths:
        if names_set(path):
            kept = _of_set(stores, path)
            pool |= {block.id: block.model_copy(update={"source": path.partition("/")[0]}) for block in kept}
            continue
        by_id = path.partition(".")[0] in _REUSABLE_FIELDS
        named, _, field = ("*", "", "") if by_id else path.partition("/")
        reached = {at for at in names if named in ("*", at)} or {at for at, name in names.items() if name == named}
        if field == "asked" and reached and not reached & walk.unreadable.keys():
            counted |= reached
            continue
        mined = _mined(stores, walk, reached, answer_space)
        by_field: dict[str, list[PoolEntry]] = defaultdict(list)
        for block in mined:
            by_field[block.field].append(block)
        best = [block for at, held in by_field.items() if field in ("", at) for block in held[:_PER_FIELD]]
        said = "keeps no phrasing earned on this task's answers" if reached else "reaches no campaign"
        if unread := sorted(reached & walk.unreadable.keys()):
            said = f"reaches campaign {unread[0]!r}, which cannot be read: {walk.unreadable[unread[0]]}"
        kept = [block for block in mined if block.id == path] if by_id else best
        if unread or not kept:
            raise _refused(path, said)
        source = "earlier runs" if named == "*" else named
        pool |= {block.id: block.model_copy(update={"source": source}) for block in kept}
    if not pool:
        raise _refused(path, "keeps no block, only the answers counted for one: name beside it what to keep")
    blocks = tuple(pool.values())
    for campaign_id in counted:
        ledgers = [stores.campaigns.ledger(hop) for hop in stores.campaigns.campaign_cycle_hops(campaign_id)]
        folds = [read_fold(LedgerSpan(ledger), StandingCloses, StandingCloses.value) for ledger in ledgers]
        blocks = asked(blocks, [closed for rounds in folds for closed in rounds.values()])
    return blocks
