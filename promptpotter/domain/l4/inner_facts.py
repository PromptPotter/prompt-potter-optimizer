from enum import StrEnum

from pydantic import Field

from promptpotter.domain.paired_reading import Estimate
from promptpotter.domain.ruler import THETA_CAVEAT_INFO, ThetaCaveat
from promptpotter.domain.strict_model import FrozenModel


class SeriesGap(StrEnum):
    """Why a level series differences nothing where no `ThetaCaveat` says so."""

    NEVER_STARTED = "never_started"
    UNREAD_ROUND = "unread_round"
    NO_L1_ROUND = "no_l1_round"


SERIES_GAP_HEAD: dict[SeriesGap, str] = {
    SeriesGap.NEVER_STARTED: "it never started, so it read no level series",
    SeriesGap.UNREAD_ROUND: "a round holds no scored cell on its series' δ scale",
    SeriesGap.NO_L1_ROUND: "it closed no L1 round, so its series holds no level past its origin's",
}
assert set(SERIES_GAP_HEAD) == set(SeriesGap), "every SeriesGap renders a head"


def series_reason_head(reason: ThetaCaveat | SeriesGap) -> str:
    if isinstance(reason, ThetaCaveat):
        return THETA_CAVEAT_INFO[reason].label
    return SERIES_GAP_HEAD[reason]


class InnerCellFacts(FrozenModel):
    """Carried BESIDE the measurement, never as ``OuterSampleProxies`` fields the formula could score.
    What was MEASURED alone: no word of its run's vocabulary and no address, which are run data."""

    final_lift: Estimate | None = Field(
        description="The last round's pick on the paired-lift ladder (`run_standing.py::lift_levels`, origin 0); "
        "null where no round past the origin closed or a rung was never read"
    )
    peak_lift: Estimate | None = Field(
        description="The best round's pick on the paired-lift ladder; null as `final_lift`"
    )
    mean_round_delta: Estimate | None = Field(
        description="The mean level less the origin's, the last level held forward to the round budget: the in-sample "
        "θ lift, a column, never a ranked term; null where `series_reason` names why"
    )
    series_reason: ThetaCaveat | SeriesGap | None = Field(
        description="Why the level series differences nothing; null where it does"
    )
    rounds_ran: int = Field(description="The rounds the inner cycle closed past its origin")
    round_budget: int = Field(description="The round budget, never below the rounds it ran")
    bench_origin_level: Estimate | None = Field(description="The origin's headline on the held-out rows")
    bench_final_lift: Estimate | None = Field(
        description="The last standing selection's held-out headline less the origin's"
    )
    search_usd_at_most: float = Field(
        description="What its search incurred, a replayed call at its first bill and no held-out pass in it; a call whose "
        "bill was never read at the most it may have cost"
    )
    nodes_called: list[str] = Field(
        description="Sorted, each node its run's ledger banked a call of: the nodes that ran"
    )
