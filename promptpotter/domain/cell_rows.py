from collections.abc import Sequence
from typing import Any, Literal, get_args

from pydantic import Field, computed_field

from promptpotter.domain.paired_reading import MeasurandUnit, level_text
from promptpotter.domain.ruler import DELTA_STATE_LABEL, AbilityReading, DeltaState, RulerStanding, UnreadAbility
from promptpotter.domain.scoring import SampleStatus
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.worded import Worded

# Ranks what the operator READS only: the engine scores the round's draw (`AdaptiveQueue.draw`).
HardSampleOrder = Literal["info_gain", "difficulty"]
HARD_SAMPLE_ORDER_LABELS: Worded[HardSampleOrder, str] = Worded({"info_gain": "Info gain", "difficulty": "Hardness"})
assert HARD_SAMPLE_ORDER_LABELS.keys() == set(get_args(HardSampleOrder))


# The tier stops at dataset: samples differ per dataset, so a workspace scope would mean nothing.
HeatmapScope = Literal["cycle", "campaign", "dataset"]
HEATMAP_SCOPE_LABELS: Worded[HeatmapScope, str] = Worded(
    {"cycle": "This cycle", "campaign": "This campaign", "dataset": "All campaigns"}
)
assert HEATMAP_SCOPE_LABELS.keys() == set(get_args(HeatmapScope))


class SampleDifficulty(StrictModel):
    """Every number is null outside ``linked``; ``pick_score`` also where the scope holds no frontier ability."""

    state: DeltaState
    delta: float | None
    delta_se: float | None
    pick_score: float | None

    @classmethod
    def on(
        cls, ruler: RulerStanding, held: tuple[float, float] | None, *, pick_score: float | None
    ) -> SampleDifficulty:
        delta, delta_se = held if held is not None else (None, None)
        return cls(state=ruler.delta_state(held is not None), delta=delta, delta_se=delta_se, pick_score=pick_score)

    @property
    def label(self) -> str | None:
        """What to print in place of the δ; ``None`` when the sample is ``linked``."""
        return DELTA_STATE_LABEL[self.state]


class HardSampleCell(StrictModel):
    candidate: str
    sample_key: str
    fitness: float


class HardSamples(StrictModel):
    """A scope's hard-sample view, folded per request (a cycle's off its ledger); it fits nothing.
    Every sample is its ``Sample.key``; ``positions`` places each at its row in the dataset served."""

    cycle_id: str | None
    generated_at: str
    ruler: RulerStanding
    # The scope's θ on that scale (`JudgingRuler.frontier`): a reading, the absence, or ``None`` with no scale or score.
    frontier: AbilityReading | UnreadAbility | None
    # Every individual the scope measured, by id: the heatmap's rows.
    candidate_order: list[str]
    positions: dict[str, int]
    # The samples this scope measured: δ descending, then the ones off the ruler; ties by row.
    ranked_keys: list[str]
    samples: dict[str, SampleDifficulty]
    cells: list[HardSampleCell]

    def difficulty(self, key: str) -> SampleDifficulty:
        held = self.samples.get(key)
        if held is not None:
            return held
        return SampleDifficulty.on(self.ruler, None, pick_score=None)


#: `partly` is both a sample some candidates hit and others missed, and one a graded fitness part part-credited; `parted`, one
#: whose graded cells an earlier evaluator marked, each.
type HitSpread = Literal["unmeasured", "parted", "never", "partly", "always"]

HIT_SPREAD_LABELS: Worded[HitSpread, str] = Worded(
    {
        "unmeasured": "not measured yet",
        "parted": "graded by an earlier evaluator",
        "never": "never hit",
        "partly": "partly hit",
        "always": "always hit",
    }
)


def hit_spread(graded: Sequence[tuple[float, float]]) -> HitSpread:
    """Over each cell's ``(fitness, hit)``, its two roles' values."""
    if not graded:
        return "unmeasured"
    if all(hit >= 1.0 for _fitness, hit in graded):
        return "always"
    return "never" if all(fitness <= 0.0 for fitness, _hit in graded) else "partly"


class CellCandidate(StrictModel):
    """Who measured a cell: a round's candidate or, in dataset scope, a configuration."""

    key: str = Field(description="What `CellRow.candidate` joins on; opaque, never parsed.")
    label: str = Field(description="`C{round}.{n}` in a campaign; in dataset scope its first-measured role.")
    candidate_id: str | None = Field(default=None, description="The individual's lineage id. Null in dataset scope.")
    round: int | None = Field(default=None, description="Null in dataset scope.")
    cycle_id: str | None = Field(default=None, description="Null in dataset scope.")
    live: bool = Field(
        default=False, description="No score report has landed for it, so its cells are a prefix of the walk."
    )
    created_at: str | None = Field(
        default=None, description="When the configuration was first measured; dataset scope only."
    )
    graded_at: str = Field(
        description="A cycle whose evaluator grades its cells, as the answer read takes it: two of a line, two columns."
    )


class CellRow(StrictModel):
    """One cell as a table row — enough to scan, sort by the served order and open."""

    position: int
    answer: str = Field(description="The address of the answer this row read — what opens it.")
    candidate: str = Field(description="`CellCandidate.key` of the candidate that measured it.")
    status: SampleStatus
    fitness: float | None = Field(default=None, description="The graded per-cell score. Null on an ungraded row.")
    fitness_text: str | None = Field(default=None, description="`fitness` in its fitness part's unit; null beside it.")
    cached: bool = False
    predicted: str = Field(default="", description="Trimmed for display.")


#: `CellSpan`'s facts that no other table heads, by field.
type SpanFact = Literal[
    "model", "provider", "seconds", "config", "input_tokens", "output_tokens", "cache_read_tokens", "estimated"
]

SPAN_FACT_WORDS: Worded[SpanFact, str] = Worded(
    {
        "model": "Model",
        "provider": "Provider",
        "seconds": "Seconds",
        "config": "Config",
        "input_tokens": "Input tokens",
        "output_tokens": "Output tokens",
        "cache_read_tokens": "Provider cache",
        "estimated": "Counted",
    }
)


class CellSpan(StrictModel):
    """One pipeline node's part in a cell — the span of the trace."""

    node: str
    model: str | None = None
    provider: str | None = None
    input: str | None = Field(
        default=None, description="The prompt this node was sent, rendered at read time; null on a node with no prompt."
    )
    config: dict[str, Any] = Field(default_factory=dict, description="The node's config, prompt excepted.")
    outputs: dict[str, Any] = Field(
        default_factory=dict, description="The observation keys this node emits, as the row banked them."
    )
    seconds: float | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cache_read_tokens: int | None = None
    cost_usd: float | None = Field(
        default=None, description="What the node's provider reported it billed; null where none."
    )
    rate_priced_usd: float | None = Field(
        default=None, description="Our rate table's price of an unbilled node's tokens; never spent."
    )
    estimated: bool = Field(default=False, description="Token counts from the chars/4 fallback, not the provider.")

    @computed_field(description="SERVED: `seconds` worded; null beside it.")  # type: ignore[prop-decorator]
    @property
    def seconds_text(self) -> str | None:
        return None if self.seconds is None else level_text(self.seconds, "seconds")

    @computed_field(description="SERVED: `cost_usd` in dollars; null beside it.")  # type: ignore[prop-decorator]
    @property
    def cost_usd_text(self) -> str | None:
        return None if self.cost_usd is None else level_text(self.cost_usd, "usd")

    @computed_field(description="SERVED: `rate_priced_usd` in dollars; null beside it.")  # type: ignore[prop-decorator]
    @property
    def rate_priced_usd_text(self) -> str | None:
        return None if self.rate_priced_usd is None else level_text(self.rate_priced_usd, "usd")


class Cell(StrictModel):
    """One answer opened — the detail panel's whole read."""

    answer: str
    position: int = Field(description="Its sample's slot in the dataset the read names.")
    dataset_hash: str = Field(description="The bank that measured it, by content.")
    role: str = Field(default="", description="Why the pass that measured it ran.")
    created_at: str | None = None
    prompt_fields_id: str | None = Field(
        default=None, description="The configuration's address (a measured arm's `sp_hash`)."
    )
    query: str
    ground_truth: str | None = Field(description="The label the answer was graded against; null if verifier-graded.")
    ground_truth_text: str = Field(description="That label as a surface shows it (`scoring::ground_truth_text`).")
    predicted: str
    status: SampleStatus
    ungraded: str | None = Field(default=None, description="Why no evaluator reads it, in words; null where one does.")
    fitness: float | None = None
    fitness_text: str | None = Field(default=None, description="`fitness` in its fitness part's unit; null beside it.")
    error: str | None = None
    terminal_node: str | None = None
    seconds: float | None = None
    cached: bool = Field(default=False, description="Replayed: the archive answered, so no provider was reached.")
    spans: list[CellSpan] = Field(default_factory=list, description="One per pipeline node, in chain order.")
    other_outputs: dict[str, Any] = Field(
        default_factory=dict, description="Everything else the row banked, keyed as stored; no node declares it."
    )

    @computed_field(description="SERVED: `seconds` worded; null beside it.")  # type: ignore[prop-decorator]
    @property
    def seconds_text(self) -> str | None:
        return None if self.seconds is None else level_text(self.seconds, "seconds")


class DatasetItem(StrictModel):
    position: int
    sample_key: str = Field(description="What the sample is (`Sample.key`), as evidence's `gained`/`lost` name it.")
    query: str
    ground_truth: str | None = Field(
        default=None, description="The row's label; null where the cell is verifier-graded."
    )
    hard_sample_rank: int = Field(description="1-based position in the served ranking under `order`; never re-derived.")
    delta_label: str | None = Field(description="Printed in place of δ where the ruler has none; null otherwise.")
    pick_score: float | None = Field(description="The sample's acquisition score at the frontier, or null.")
    delta: float | None = Field(description="The ruler's difficulty δ for this sample (higher = harder).")
    delta_se: float | None = Field(description="SE of that δ (large = barely measured).")
    n_measured: int = Field(
        default=0,
        description="This sample's cells graded as the newest evaluator of what was asked for grades, one an "
        "individual: the denominator of `mean_fitness`.",
    )
    mean_fitness: float | None = Field(
        default=None, description="Mean graded fitness over those cells; null when none."
    )
    mean_fitness_text: str | None = Field(default=None, description="`mean_fitness` in its fitness part's unit.")
    hit_spread: HitSpread = Field(
        description="How often its cells got it right by the newest evaluator's mark: `parted` where an earlier one "
        "marked every graded cell, `unmeasured` where it holds none."
    )


class CellsResponse(StrictModel):
    """The measurement log of one scope, in served order: a client never re-sorts it."""

    name: str
    scope: HeatmapScope
    order: HardSampleOrder = Field(description="The key `samples` are ranked by, echoed so a client labels it.")
    ruler: RulerStanding = Field(description="The one δ ruler every `delta` and `pick_score` below is read on.")
    samples: list[DatasetItem]
    candidates: list[CellCandidate]
    cells: list[CellRow]
    total_measurements: int = Field(
        description="Graded cells of all that was asked for, whatever samples the page holds, as every count and mean beside it."
    )
    parted_measurements: int = Field(
        description="Of those, the cells an earlier evaluator of the line graded on another fitness part, which every "
        "mean here leaves out."
    )
    ungraded_measurements: int = Field(
        description="Filed cells no criterion grades, so no level holds them: their campaign locked none yet, no "
        "campaign this account holds made them, or their campaign is in `unreadable_campaigns`. A cycle scope's are "
        "rows (`UNSC`), of a round it kept whose own evaluator no longer compiles."
    )
    unreadable_campaigns: dict[str, str] = Field(
        description="Each campaign with a record or an evaluator this scope could not read, by id, to the refusal "
        "code (`ledger_unreadable`): what it left unread is counted in `ungraded_measurements`."
    )
    scale_thresholds: list[int] = Field(
        description="Each `elimination_n_min` a cycle that bought answers graded here runs on, a fork's start "
        "override beside its root's. A dataset scope holding more than one, or none, or whose cycles score "
        "different composite parts, fits no ruler (`ruler.state` reads `not_fitted`): no rule picks among them."
    )
    unit: MeasurandUnit | None = Field(
        description="What every `fitness` here reads in: its `fitness` role part's. Null where no criterion grades a "
        "cell."
    )
    mean_fitness: float | None = Field(description="Mean graded fitness across those cells; null when none.")
    never_hit: int = Field(description="Samples asked for whose `hit_spread` is `never`.")
    partly_hit: int = Field(description="Samples asked for whose `hit_spread` is `partly`.")
    always_hit: int = Field(description="Samples asked for whose `hit_spread` is `always`.")
    measured_samples: int = Field(description="Samples asked for whose `hit_spread` is any other.")
    unmeasured_samples: int = Field(description="Samples asked for whose `hit_spread` is `unmeasured`.")

    @computed_field(description="SERVED: `mean_fitness` in `unit`; null beside either.")  # type: ignore[prop-decorator]
    @property
    def mean_fitness_text(self) -> str | None:
        unit, level = self.unit, self.mean_fitness
        return None if unit is None or level is None else level_text(level, unit)
