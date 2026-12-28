from dataclasses import dataclass
from functools import cached_property
from typing import get_args

from pydantic import Field

from promptpotter.application.pipeline_resolve import Resolution, resolved
from promptpotter.domain.arms import ArmStateKind
from promptpotter.domain.campaign import Campaign, CampaignCycle
from promptpotter.domain.cycle_paths import SubjectKind
from promptpotter.domain.paired_reading import Estimate
from promptpotter.domain.ruler import AbilityReading, UnreadAbility
from promptpotter.domain.said import Said
from promptpotter.domain.spend_rows import BilledSpend
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.worded import Worded

SUBJECT_KIND_LABELS: Worded[SubjectKind, str] = Worded(
    {"campaign": "origin", "cycle": "branch head", "candidate": "searchpoint"}
)
assert SUBJECT_KIND_LABELS.keys() == set(get_args(SubjectKind))


@dataclass(frozen=True, eq=False)
class RootRead:
    """One root in one read of evidence: resolved once, whatever subjects, grader and rows of the read ask it."""

    stores: Stores
    campaign: Campaign

    @cached_property
    def live(self) -> CampaignCycle:
        return CampaignCycle(self.campaign, self.stores.campaigns.live_cycle(self.campaign.root_hop).cycle_id)

    @cached_property
    def resolution(self) -> Resolution:
        return resolved(self.stores, self.live)

    @cached_property
    def grading_id(self) -> str:
        return self.resolution.grading_id(self.campaign.root_content_hash)

    @property
    def declared_grading_id(self) -> str:
        """Its root cycle's, whatever a rewind since runs under."""
        return resolved(self.stores, self.campaign.root_cycle).grading_id(self.campaign.root_content_hash)


class CellMean(StrictModel):
    """One side channel's mean over a point's cells, worded once for every reader."""

    key: str = Field(description="The channel, for code to pair two points' means on.")
    label: str
    value: float
    text: str = Field(description="`value` in the channel's unit.")
    lead: bool = Field(description="Shown in the lead row, above the rest.")


class SubjectMask(StrictModel):
    """The mask echoed back, so a legend says what a channel IS without re-splitting an address."""

    lens: str | None
    samples: list[int] | None


_SCENARIO_CAVEAT = (
    "This re-ranks the RECORD under the formula you named — it does not re-run the campaign. θ is not re-fitted and no "
    "election is replayed, so the round named here is where the two readings first part, not a verdict the campaign "
    "reached. The chain STOPS at that round: past it the run would have stood on a parent it never had, and no "
    "measurement says what that produces. `ab` replay is what re-derives an election exactly."
)


def scenario_said(
    lens: str | None,
    *,
    recorded_winner_key: str | None,
    scenario_winner_key: str | None,
    first_divergent_round: int | None,
    invariant_rounds: int,
    total_rounds: int,
    n_samples_scored: int,
) -> Said:
    """What the mask did to this branch: ``warn`` where it parts, its detail the caveat no surface can be trusted to
    remember. Both winners are read at *first_divergent_round* (else the last), never two different rounds."""
    verdict = (
        "never parts from the record"
        if first_divergent_round is None
        else (
            f"parts from the record at round {first_divergent_round}, where it would have crowned "
            f"{(scenario_winner_key or '-')[:8]} instead of {(recorded_winner_key or '-')[:8]}"
        )
    )
    rounds = "round" if total_rounds == 1 else "rounds"
    samples = "sample" if n_samples_scored == 1 else "samples"
    return Said(
        key="scenario",
        tone="quiet" if first_divergent_round is None else "warn",
        label=(
            f"under {lens or '-'}: {verdict}. {invariant_rounds} of {total_rounds} {rounds} "
            f"unchanged; the head reads over {n_samples_scored} {samples}."
        ),
        detail=_SCENARIO_CAVEAT,
    )


class WinnerChainPoint(StrictModel):
    """One winner-chain step, read on ITS OWN cells (not `overlap`'s shared ones, so never "trajectory")."""

    candidate_id: str
    round: int
    label: str
    estimate: Estimate | None
    n_cells: int | None


class SubjectCycle(StrictModel):
    """The cycle a subject's point was read in, shared by every subject of that cycle."""

    address: str = Field(description="The cycle's hierarchy address.")
    # Its campaign's treatment digest: replicates of one behaviour key pair, whoever minted them.
    arm_id: str
    # The bank its cycle drew, by content: what two subjects compare on. `dataset_name` labels it.
    dataset_hash: str
    dataset_name: str
    instrument_id: str
    rounds_scored: int


class SubjectReading(StrictModel):
    """One subject: identity, per-cell values keyed by query (unreadable in `unscorable_cells`), one estimate."""

    key: str
    kind: SubjectKind
    address: str = Field(description="The hierarchy address of the point it resolved to: its cycle, round and arm.")
    candidate_id: str
    label: str
    cycle: SubjectCycle
    # The model each target node ran at this point: a replicate holds the bank and these.
    models: dict[str, str]
    created_at: str
    # `None` is UNKNOWN (an unstamped ruler): never render it as `True`.
    comparable: bool | None
    comparable_note: str
    mask: SubjectMask | None
    # What the mask did to this branch (`scenario_said`), on a masked cycle alone.
    scenario: Said | None
    winner_chain: list[WinnerChainPoint] | None
    config: dict[str, str] | None
    # `""` where the ledger names no source for the point, which groups with nothing.
    authorship: str
    human_intervened: bool
    status: ArmStateKind = Field(
        description="The arm's lineage state; `proposed`/`measuring` = every figure here is a prefix so far."
    )
    expected_samples: int | None = Field(
        description="The walk's sized cell count, `n_cells`' denominator; null pre-cell."
    )
    # `None` where the point carries no score report — never 0, which means "it earned every cell".
    cached_samples: int | None
    # The point's own rows on the scale its cycle's last close read the series on: the absence where that scale carries
    # none of its scored cells; null off a scale, or with no scored cell.
    ability: AbilityReading | UnreadAbility | None
    round: int
    spend_to_round: BilledSpend | None = Field(
        description="Its cycle's bill through `round`: each round's bill, a round that filed none counted only where "
        "every candidate of it sent nothing; null where any round to it is unknown."
    )
    cell_means: list[CellMean] = Field(
        description="Each side channel's mean over the point's cells, display order; uncarried = absent, never 0."
    )
    values: dict[str, float]
    estimate: Estimate | None
    n_cells: int | None
    unscorable_cells: list[str]
    levels: dict[str, str] = Field(default_factory=dict)
