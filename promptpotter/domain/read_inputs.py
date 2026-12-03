"""Each terminal read's wire inputs: the fields its `read_params.py::ReadParams` model extends and its
verb derives its flags from (`terminal_grammar.py::READ_VERBS`), here so the lazy `--help` imports
no application model."""

from __future__ import annotations

from typing import ClassVar

from pydantic import Field

from promptpotter.domain.command_payloads import (
    DESCEND_TAIL,
    CliSpelled,
    CycleAddressed,
)
from promptpotter.domain.export import EXPORT_TIER_INFO, ExportTier
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.hierarchy import ListingLifecycle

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
            "An L4 inner run is addressed like any other, plus the sandbox chain it lives "
            "in: `;in=<campaign>::<cycle>`, root-first and `~`-joined, the same codec as "
            "`?descend=` because it is the same question. A sandbox is structurally an "
            "ordinary projects tree, so every kind above resolves inside one unchanged.\n\n"
            "A MASK rides the address, `;`-separated, so the record and the "
            "counterfactual can be two channels of one read: `;samples=3,7,11` restricts "
            "every value to those samples, and `;lens=score:<formula>` (cycles only) "
            "re-decides the branch's elections under another criterion and reads it at the "
            "winner that would have stood. The response carries what that changed in "
            "`subjects[].scenario`, worded once as `scenario.said`, its caveat the said's detail."
        ),
    )
    dataset: str = Field(
        default="",
        description=(
            "Expand to one `campaign:` subject per campaign measuring the bank this dataset "
            "name labels now, in addition to any named by `subject`. Matched on the bank hash "
            "each manifest declares, so it catches an A/B arm, a fork and a rename, and two "
            "banks under one name never pool."
        ),
    )
    ranking: bool = Field(
        default=False,
        description=(
            "Also rank every SEARCHPOINT measured in the selection's CAMPAIGN subjects against "
            "its own campaign's origin, keyed on `sp_hash` so a prompt-only edit ranks like a "
            "config one. Rows pool within ONE campaign and never across two — they share no "
            "anchor to be compared through. OFF by default because it is the widest walk here: "
            "the roster half reads one document per subject, while this opens EVERY round of "
            "every campaign selected. Scored on the SELECTED metric, in its units."
        ),
    )
    winner_chain: bool = Field(
        default=False,
        description=(
            "Also serve the branch standing behind each cycle / candidate subject — the "
            "winner chain from its origin to its head, each point read on its own cells. "
            "OFF by default for the same reason as `ranking`: every point past the origin "
            "opens a round file. A campaign subject serves none, having no branch."
        ),
    )
    config: bool = Field(
        default=False,
        description=(
            "Also serve WHAT each searchpoint is — one flat `key -> value` map over its "
            "RESOLVED node config plus its prompt fields, which is what lines two of them "
            "up against each other. OFF by default because a prompt field is the largest "
            "thing this read puts on the wire and a four-channel comparison carries four."
        ),
    )
    metric: str = Field(
        default=MEASURAND,
        description=(
            "Which number to compare on: a key from the catalogue the response echoes "
            "back, or `expr:<formula>` composed over `metric.namespace`. Both are resolved "
            "against THIS selection: a metric no selected subject carries is not offered, "
            "and `measurand` is the seed's own lift where the cells carry one and the cell's "
            "own fitness where a cell is a sample."
        ),
    )
    grid: str = Field(
        default="",
        description=(
            "Cross two of the factors in `factors` and serve the POOLED value at each "
            "coordinate — `dataset,llm_only.model`. Answers 'which combination', where the "
            "factor marginals answer 'which level on average'. Every other factor is "
            "marginalised into the cells and named in `grid.marginalised`; to hold one fixed, "
            "narrow `subject` to its level instead, so the server pools over what is actually "
            "being looked at. Requested rather than served for all pairs because a roster "
            "varying on fifteen keys has 105 of them. Two axes at any number of factors."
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
    depth: int = Field(
        default=1, ge=0, le=1, description="0 serves campaigns alone, 1 their cycles"
    )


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

    tier: ExportTier = Field(
        description="; ".join(f"{tier}: {info.label}" for tier, info in EXPORT_TIER_INFO.items())
    )


class HeadToHeadPriceInput(CliSpelled):
    plan: HeadToHeadPlan = Field(description="The head-to-head plan (`HeadToHeadPlan`).")
