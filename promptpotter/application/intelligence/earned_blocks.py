from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping
from typing import Any, assert_never

from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import StandingRounds
from promptpotter.domain.opt_search_point import OptSearchPoint, candidate_delta
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.paired_reading import MemberAddress, ReadingState, ReadPair
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.scoring import ANSWER_SPACE_CAP
from promptpotter.infrastructure.store.archive_queries import ArmOf, OpenAt, memory_scope, walked_answers
from promptpotter.infrastructure.store.campaign_store import CampaignStore, CampaignWalk
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import FileUnreadableError


class CampaignSurvey:
    """THE cross-campaign survey; a campaign whose ledger this build cannot read is a faulted row, never a crash. An L4
    seat's is empty: its siblings run its origin by design, and it mines none of them."""

    def __init__(self, campaigns: CampaignStore) -> None:
        self._store = campaigns
        walk = CampaignWalk([], []) if campaigns.inner else campaigns.walk_campaigns(lifecycle="all")
        self.campaigns = walk.readable
        # A campaign whose manifest is unreadable faulted before any ledger of it was asked.
        self.faulted: dict[str, FileUnreadableError] = {u.campaign_id: u.fault for u in walk.unreadable}

    def standing(self, hop: CycleHop) -> StandingRounds | None:
        return self._read(hop, lambda: self._store.standing_rounds(hop, moment=None))

    def drawn(self, hop: CycleHop) -> PartitionRecord | None:
        """What *hop*'s chain measured on and was graded under; ``None`` where its ledger faulted."""
        return self._read(hop, lambda: drawn_partition(self._store, hop))

    def _read[V](self, hop: CycleHop, read: Callable[[], V | None]) -> V | None:
        if hop.campaign_id in self.faulted:
            return None
        try:
            return read()
        except FileUnreadableError as exc:
            # A run says it at its start (`preflight.py::SurveyUnread`).
            self.faulted[hop.campaign_id] = exc
            return None

    def cycles(self, campaign: Campaign) -> Iterable[StandingRounds]:
        for hop in self._store.campaign_cycle_hops(campaign.campaign_id):
            if (standing := self.standing(hop)) is not None:
                yield standing


# instruction/problem_description are task-specific; the reply form is its evaluator's (`matchers.py::reply_form`).
_REUSABLE_FIELDS: frozenset[str] = frozenset({"persona", "task_intent", "thinking_style"})
assert set(PROMPT_FIELDS) >= _REUSABLE_FIELDS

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


def _answer_space_signature(stores: Stores, closed: RoundClosedRecord, dataset: str) -> str:
    walked = {cell[0]: cell for cells in closed.cells.values() for cell in cells}
    return answer_space_signature(
        (cell.ground_truth for cell in walked_answers(stores, walked.values(), cold=False)), dataset=dataset
    )


def _credible_lift(reading: ReadPair) -> float | None:
    """Fitness, never the composite: blocks pool across campaigns, each pricing cells its own way."""
    lift = reading.on_whole_set
    if lift is None or lift.estimate.ci_lo is None or lift.estimate.ci_lo <= 0:
        return None
    return lift.estimate.value


def _accumulate(
    stores: Stores,
    closed: RoundClosedRecord,
    dataset: str,
    acc: dict[tuple[str, str, str], list[float]],
    individuals: Mapping[str, OptSearchPoint],
    counted: set[MemberAddress],
) -> None:
    earned: list[tuple[OptSearchPoint, str, float]] = []
    for key, arm in closed.proposed.items():
        reading = closed.vs_reference(key)
        if reading is None or reading.state is not ReadingState.READ or (lift := _credible_lift(reading)) is None:
            continue
        # A reading is its address: a fork's chain and a repair's re-close each carry it again.
        if reading.b.address not in counted:
            counted.add(reading.b.address)
            earned.append((arm.individual, reading.a.address.individual_id, lift))
    if not earned:
        return
    answer_space = _answer_space_signature(stores, closed, dataset)
    # Diffed against the individual the lift was READ against: a round's arms may have several parents.
    for individual, reference_id, lift in earned:
        reference = individuals.get(reference_id)
        if reference is None:
            continue
        delta = candidate_delta(individual, reference)
        # By field name, across nodes: a block earned on one node's `persona` is a `persona`.
        for locus, text in delta.prompt.items():
            if locus.key in _REUSABLE_FIELDS and (block := text.strip()):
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
        for standing in survey.cycles(campaign):
            individuals = {
                arm.individual.id: arm.individual for held in standing.rounds.values() for arm in held.arms.values()
            }
            for held in standing.rounds.values():
                _accumulate(stores, held, campaign.dataset_name, acc, individuals, counted)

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
