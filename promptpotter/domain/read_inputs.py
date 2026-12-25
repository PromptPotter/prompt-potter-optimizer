"""Each terminal read's wire inputs: the fields its `read_params.py::ReadParams` model extends and its verb derives its
flags from (`cli/main.py::READ_VERBS`), here so the lazy `--help` imports no application model."""

from typing import ClassVar

from pydantic import Field

from promptpotter.domain.cell_rows import HardSampleOrder, HeatmapScope
from promptpotter.domain.command_payloads import DESCEND_TAIL, CliSpelled, CycleAddressed
from promptpotter.domain.dataset_name import DatasetName
from promptpotter.domain.export import EXPORT_TIER_INFO, ExportTier
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.hierarchy import ListingLifecycle
from promptpotter.domain.scoring import SampleStatus

# The evidence read's default metric: the seed's own lift where the cells carry one, else fitness.
MEASURAND = "measurand"


class EvidenceInput(CliSpelled):
    cli_spellings: ClassVar[dict[str, str]] = {"dataset": "dataset"}

    subject: list[str] = Field(
        default_factory=list,
        description=(
            "Subjects to pool, one per repetition of the parameter: "
            "`campaign:<campaign_id>` (its root origin), `cycle:<campaign_id>/<cycle_id>` "
            "(one branch, read at its last elected winner) or "
            "`candidate:<campaign_id>/<cycle_id>/r<round>/<candidate_id>` (one searchpoint, at its round). May span "
            "campaigns and datasets, which the comparability verdict then reports on.\n\n"
            "An L4 inner run is addressed like any other, plus the inner-tree chain it lives "
            "in: `;in=<campaign>::<cycle>`, root-first and `~`-joined, the same codec as "
            "`?descend=` because it is the same question. An inner tree is structurally an "
            "ordinary projects tree, so every kind above resolves inside one unchanged.\n\n"
            "A MASK rides the address, `;`-separated, so the record and the "
            "counterfactual can be two channels of one read: `;samples=3,7,11` restricts "
            "every value to those samples, and `;lens=evaluator:<part>=<expression>` (cycles only) "
            "re-decides the branch's elections under another criterion and reads it at the "
            "winner that would have stood. The response carries what that changed in "
            "`subjects[].scenario`, worded once as `scenario.said`, its caveat the said's detail."
        ),
    )
    dataset: str = Field(
        default="",
        description=(
            "Expand to one `campaign:` subject per campaign measuring the bank this dataset name labels now, in "
            "addition to any named by `subject`. Matched on the bank hash each manifest declares, so it catches an A/B "
            "arm, a fork and a rename, and two banks under one name never pool."
        ),
    )
    ranking: bool = Field(
        default=False,
        description=(
            "Also rank every SEARCHPOINT measured in the selection's CAMPAIGN subjects against its own campaign's "
            "origin, keyed on `sp_hash` so a prompt-only edit ranks like a config one. Rows pool within ONE campaign "
            "and never across two — they share no anchor to be compared through. OFF by default because it is the "
            "widest walk here: the roster half reads one document per subject, while this opens EVERY round of every "
            "campaign selected. Scored on the SELECTED metric, in its units."
        ),
    )
    winner_chain: bool = Field(
        default=False,
        description=(
            "Also serve the branch standing behind each cycle / candidate subject — the winner chain from its origin "
            "to its head, each point read on its own cells. OFF by default for the same reason as `ranking`: every "
            "point past the origin opens a round file. A campaign subject serves none, having no branch."
        ),
    )
    config: bool = Field(
        default=False,
        description=(
            "Also serve WHAT each searchpoint is — one flat `key -> value` map over its RESOLVED node config plus its "
            "prompt fields, which is what lines two of them up against each other. OFF by default because a prompt "
            "field is the largest thing this read puts on the wire and a four-channel comparison carries four."
        ),
    )
    metric: str = Field(
        default=MEASURAND,
        description=(
            "Which number to compare on: a key from the catalogue the response echoes back, or `expr:<formula>` "
            "composed over `metric.namespace`. Both are resolved against THIS selection: a metric no selected subject "
            "carries is not offered, and `measurand` is the seed's own lift where the cells carry one and the cell's "
            "own fitness where a cell is a sample."
        ),
    )
    graded_by: str = Field(
        default="",
        description=(
            "The subject, in `subject`'s grammar, whose campaign's evaluator grades the read; unset, the oldest "
            "campaign's. A subject another evaluator grades is not read: it is named in `unread_subjects` and said why, "
            "never a refusal of the read."
        ),
    )
    grid: str = Field(
        default="",
        description=(
            "Cross two of the factors in `factors` and serve the POOLED value at each coordinate — "
            "`dataset,llm_only.model`. Answers 'which combination', where the factor marginals answer 'which level on "
            "average'. Every other factor is marginalised into the cells and named in `grid.marginalised`; to hold one "
            "fixed, narrow `subject` to its level instead, so the server pools over what is actually being looked at. "
            "Requested rather than served for all pairs because a roster varying on fifteen keys has 105 of them. Two "
            "axes at any number of factors."
        ),
    )


class HierarchyInput(CliSpelled):
    cli_spellings: ClassVar[dict[str, str]] = {"descend": "--inside"}

    descend: str | None = Field(default=None, max_length=512, description=DESCEND_TAIL)
    dataset: str | None = Field(default=None, description="Filter to one dataset")
    lifecycle: ListingLifecycle = Field(
        default="active",
        description="'active' (default), 'archived' or 'deleted' — the visibility intent; "
        "'unstarted' — the open check-ins; or 'all'",
    )
    campaign: str | None = Field(default=None, description="Filter to one campaign id")
    attached: bool = Field(default=False, description="Keep only the cycles a producer holds")
    depth: int = Field(default=1, ge=0, le=1, description="0 serves campaigns alone, 1 their cycles")


class CycleDashboardInput(CycleAddressed):
    at: int | None = Field(default=None, ge=0, description="A line of the leaf cycle's own ledger")
    series: str | None = Field(
        default=None,
        max_length=64,
        description="The `series_version` of the closed series the asker holds: matching, the "
        "answer does not re-send it (`series_held`)",
    )
    samples: str | None = Field(
        default=None, description="A comma-separated sample-id set each arm's overlap is read on"
    )


class CycleExportInput(CycleAddressed):
    cli_spellings: ClassVar[dict[str, str]] = {"tier": "--tier"}

    tier: ExportTier = Field(description="; ".join(f"{tier}: {info.label}" for tier, info in EXPORT_TIER_INFO.items()))


class HeadToHeadPriceInput(CliSpelled):
    plan: HeadToHeadPlan = Field(description="The head-to-head plan (`HeadToHeadPlan`).")


class DatasetCellsInput(CliSpelled):
    cli_spellings: ClassVar[dict[str, str]] = {"descend": "--inside"}

    name: DatasetName = Field(min_length=1, description="The dataset name")
    limit: int = Field(default=50, ge=1, le=1000, description="Samples per page.")
    max_unmeasured: int | None = Field(
        default=None, ge=0, le=1000, description="Cap on unmeasured samples kept in the ranking; None = no trim."
    )
    scope: HeatmapScope = Field(
        default="dataset",
        description="dataset=cross-campaign, each measurement graded under its own campaign's criterion and "
        "refused (`log_criteria_differ`) where those differ; campaign=the cycle holding the campaign's line "
        "(needs campaign_id); cycle=one cycle (needs both ids).",
    )
    campaign_id: str | None = Field(
        default=None, max_length=128, description="Required when scope is campaign or cycle."
    )
    cycle_id: str | None = Field(default=None, max_length=128, description="Required when scope=cycle.")
    descend: str | None = Field(
        default=None,
        max_length=512,
        description=f"{DESCEND_TAIL} Present, every scope is read from the inner tree; needs "
        "campaign_id + cycle_id (the root hop) to walk from.",
    )
    order: HardSampleOrder | None = Field(
        default=None,
        description="Override the ranking key for this read; unset, the cycle's "
        "`CampaignConfig.hard_sample_order`, a dataset scope's `difficulty`. The resolved value comes back on `order`.",
    )
    candidate_id: str | None = Field(
        default=None,
        description="Keep only this individual's cells (`CellCandidate.candidate_id`). A "
        "campaign's candidates carry one; a dataset-scope column does not, so there it keeps "
        "nothing.",
    )
    round: int | None = Field(
        default=None,
        description="Keep only this round's cells. A dataset-scope column carries no round, so there it keeps nothing.",
    )
    status: SampleStatus | None = Field(default=None, description="Keep only cells with this mark.")
    at: int | None = Field(
        default=None,
        ge=0,
        description="Replay scope=cycle to this line of the cycle's own ledger — the dashboard "
        "route's `at`: the candidates named and the cells walked by then. Refused on any other "
        "scope, which no single ledger offset addresses.",
    )
