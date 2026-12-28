from collections import defaultdict
from collections.abc import Iterable
from functools import partial
from typing import Any, NamedTuple, assert_never

from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import StandingCloses
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.paired_reading import MemberAddress, ReadingState, ReadPair
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.scoring import ANSWER_SPACE_CAP, WalkedCell
from promptpotter.infrastructure.store.archive_queries import ArmOf, OpenAt, memory_scope, walked_answers
from promptpotter.infrastructure.store.campaign_store import CampaignStore, CampaignWalk
from promptpotter.infrastructure.store.read_model import LedgerSpan, read_fold
from promptpotter.infrastructure.store.stores import Stores

# instruction/problem_description are task-specific; the reply form is its evaluator's (`matchers.py::reply_form`).
_REUSABLE_FIELDS: frozenset[str] = frozenset({"persona", "task_intent", "thinking_style"})
assert set(PROMPT_FIELDS) >= _REUSABLE_FIELDS


def _credible_lift(reading: ReadPair) -> float | None:
    """Fitness, never the composite: blocks pool across campaigns, each pricing cells its own way."""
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
    """What a closed round earned (`_accumulate` pools it): its credible lifts in slot order, the cells it walked
    (one a sample, none where no lift asks its answer space), and its individuals' reusable texts, which any round's
    lift may be read against."""

    lifts: tuple[_Earned, ...]
    walked: tuple[WalkedCell, ...]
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
        walked = {cell.key: cell for cells in closed.cells.values() for cell in cells} if lifts else {}
        texts = {
            arm.individual.id: {
                Locus(node, field): text
                for node, prompt in arm.individual.prompts.items()
                for field, text in prompt.fields.items()
                if field in _REUSABLE_FIELDS
            }
            for arm in closed.arms.values()
        }
        return cls(lifts, tuple(walked.values()), texts)


type RoundsEarned = dict[int, RoundEarned]


def _earned(closes: StandingCloses) -> RoundsEarned:
    return {n: RoundEarned.of(closed) for n, closed in closes.value().items()}


class CampaignSurvey:
    """THE cross-campaign survey; a campaign whose ledger this build cannot read is a faulted row, never a crash. An L4
    seat's is empty: its siblings run its origin by design, and it mines none of them."""

    def __init__(self, campaigns: CampaignStore) -> None:
        self._store = campaigns
        # A run says each it could not read at its start (`preflight.py::SurveyUnread`).
        self.walk = CampaignWalk([], {}) if campaigns.inner else campaigns.walk_campaigns(lifecycle="all")
        self.campaigns = self.walk.foldable

    def drawn(self, hop: CycleHop) -> PartitionRecord | None:
        """What *hop*'s chain measured on and was graded under; ``None`` where its ledger faulted."""
        return self.walk.read(hop.campaign_id, partial(drawn_partition, self._store, hop))

    def cycles(self, campaign: Campaign) -> Iterable[RoundsEarned]:
        for hop in self._store.campaign_cycle_hops(campaign.campaign_id):
            if (
                rounds := self.walk.read(
                    hop.campaign_id, partial(read_fold, LedgerSpan(self._store.ledger(hop)), StandingCloses, _earned)
                )
            ) is not None:
                yield rounds


# An open answer space is the ABSENCE of a shape: keyed by its dataset, it transfers nowhere else.
OPEN_ANSWER_SPACE = "OPEN"


class EarnedBlock:
    __slots__ = ("field", "mean_lift", "n", "text")

    def __init__(self, field: str, text: str, mean_lift: float, n: int) -> None:
        self.field = field
        self.text = text
        self.mean_lift = mean_lift
        self.n = n


def answer_space_signature(labels: Iterable[Any], *, dataset: str) -> str:
    distinct = {label for label in labels if isinstance(label, str) and label}
    if not distinct or len(distinct) > ANSWER_SPACE_CAP:
        return f"{OPEN_ANSWER_SPACE}:{dataset}"
    return "|".join(sorted(distinct))


def _accumulate(
    stores: Stores,
    rounds: RoundsEarned,
    dataset: str,
    acc: dict[tuple[str, str, str], list[float]],
    counted: set[MemberAddress],
) -> None:
    texts = {individual_id: held for closed in rounds.values() for individual_id, held in closed.texts.items()}
    for _, closed in sorted(rounds.items()):
        # A reading is its address: a fork's chain and a repair's re-close each carry it again.
        earned = [one for one in closed.lifts if one.arm not in counted]
        if not earned:
            continue
        counted.update(one.arm for one in earned)
        answers = walked_answers(stores, closed.walked, cold=False)
        answer_space = answer_space_signature((cell.ground_truth for cell in answers), dataset=dataset)
        for arm, reference_id, lift in earned:
            if (reference := texts.get(reference_id)) is None:
                continue
            own = texts[arm.individual_id]
            # By field name, across nodes: a block earned on one node's `persona` is a `persona`.
            for locus in dict.fromkeys((*reference, *own)):
                if own.get(locus) != reference.get(locus) and (block := own.get(locus, "").strip()):
                    acc[(answer_space, locus.key, block)].append(lift)


def mine_earned_blocks(stores: Stores, survey: CampaignSurvey) -> dict[str, list[EarnedBlock]]:
    """Optimize mines the campaign TREE as it stands; an arm and an L4 cell mine none."""
    match scope := memory_scope():
        case OpenAt():
            pass
        case ArmOf():
            return {}
        case _:
            assert_never(scope)

    acc: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    counted: set[MemberAddress] = set()
    for campaign in survey.campaigns:
        for rounds in survey.cycles(campaign):
            _accumulate(stores, rounds, campaign.dataset_name, acc, counted)

    by_fit: dict[str, list[EarnedBlock]] = defaultdict(list)
    for (fit, field, block), lifts in acc.items():
        by_fit[fit].append(EarnedBlock(field, block, sum(lifts) / len(lifts), len(lifts)))
    for blocks in by_fit.values():
        blocks.sort(key=lambda b: b.mean_lift, reverse=True)
    return dict(by_fit)


def earned_blocks_for(
    stores: Stores, survey: CampaignSurvey, fit_signature: str, *, per_field_cap: int = 3
) -> dict[str, tuple[str, ...]]:
    earned = mine_earned_blocks(stores, survey).get(fit_signature, [])
    by_field: dict[str, list[str]] = defaultdict(list)
    for block in earned:
        if len(by_field[block.field]) < per_field_cap:
            by_field[block.field].append(block.text)
    return {field: tuple(texts) for field, texts in by_field.items() if texts}
