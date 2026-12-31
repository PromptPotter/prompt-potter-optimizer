from pydantic import Field

from promptpotter.domain.paired_reading import Estimate
from promptpotter.domain.strict_model import FrozenModel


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
    rounds_ran: int = Field(description="The rounds the inner cycle closed past its origin")
    round_budget: int = Field(description="The round budget, never below the rounds it ran")
    bench_origin_level: Estimate | None = Field(description="The origin's headline on the held-out rows")
    nodes_called: list[str] = Field(
        description="Sorted, each node its run's ledger banked a call of: the nodes that ran"
    )
