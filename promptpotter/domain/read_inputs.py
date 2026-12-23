"""Each terminal read's wire inputs: the fields its `read_params.py::ReadParams` model extends and its verb derives its
flags from (`cli/main.py::READ_VERBS`), here so the lazy `--help` imports no application model."""

from typing import ClassVar

from pydantic import Field

from promptpotter.domain.cell_rows import HardSampleOrder, HeatmapScope
from promptpotter.domain.command_payloads import CYCLE_ADDRESS_CHARS, CliSpelled, CommandAddressed, CycleAddressed
from promptpotter.domain.cycle_paths import CycleAddress
from promptpotter.domain.dataset_name import DatasetName
from promptpotter.domain.export import EXPORT_TIER_INFO, ExportTier
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.hierarchy import ListingLifecycle
from promptpotter.domain.scoring import SampleStatus

# The evidence read's default metric: the seed's own lift where the cells carry one, else fitness.
MEASURAND = "measurand"


class ReadInput(CliSpelled):
    """A terminal read's input, whose docstring describes the read at every door: its verb's `--help` and its row's."""


class BulletinsInput(ReadInput):
    """What the host posted to every account, newest first, each marked if this account dismissed it."""


class TrailInput(ReadInput):
    """What an account did, oldest first, in UTC: its sign-ins, its consent, every upload, every attempt the server
    refused and every command, the terminal's own included. Bare, the caller's own account's; with an ``email``, every
    account on the box that carries it, which only whoever runs the box may ask."""

    cli_spellings: ClassVar[dict[str, str]] = {"email": "email"}

    email: str = Field(default="", description="An account's email address.")


class MachineStatusInput(ReadInput):
    """Machine occupancy: how many campaigns may run here and how many do, and the slots the
    caller may see."""


class CommandInput(CommandAddressed, ReadInput):
    """One command the caller filed, by its id: where it stands, at the address it was filed
    on; a launch's by the jobs it launched. Not found for another's."""


class ArchiveInventoryInput(ReadInput):
    """What the measurement archive holds: configurations, answers and bytes by dataset, role and age, with the index
    rows no answer stands behind, which make every other count an upper bound. What a reclaim is sized against, so it is
    read before one, which destroys its own evidence. An archive the install owns only whoever runs the box may count."""

    dataset: DatasetName | None = Field(default=None, description="Scope to one dataset (default: every dataset).")


class EvidenceInput(ReadInput):
    """The cross-subject read: the bench head-to-head, roster, comparability, replicates and
    decomposition, then a merged interval per subject with every pairwise test under the selected
    metric."""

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
            "in: `;in=<campaign>::<cycle>`, root-first and `~`-joined, its owner cycle's address. An inner tree is structurally an "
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


class HierarchyInput(ReadInput):
    """Every campaign in one store the caller owns, as hierarchy entries, each with its cycles: the account's, or the
    inner store of the cycle at ``address``."""

    cli_spellings: ClassVar[dict[str, str]] = {"address": "--inside"}

    address: CycleAddress | None = Field(
        default=None,
        max_length=CYCLE_ADDRESS_CHARS,
        description="The address of the cycle whose L4 inner campaigns are listed; unset, the account's own.",
    )
    dataset: str | None = Field(default=None, description="Filter to one dataset")
    lifecycle: ListingLifecycle = Field(
        default="active",
        description="'active' (default), 'archived' or 'deleted' — the visibility intent; "
        "'unstarted' — the open check-ins; or 'all'",
    )
    campaign: str | None = Field(default=None, description="Filter to one campaign id")
    attached: bool = Field(default=False, description="Keep only the cycles a producer holds")
    depth: int = Field(default=1, ge=0, le=1, description="0 serves campaigns alone, 1 their cycles")


class CycleDashboardInput(CycleAddressed, ReadInput):
    """Live telemetry for the viewed cycle: the fold of its own ledger chain.

    A cycle with no declared wiring answers ``warming_up``, an absent one is not found; over HTTP
    it honours ``If-None-Match`` with a 304. ``at`` is an offset in the addressed cycle's own
    ledger, the moment a hierarchy step's ``facts.offset`` carries: the state as of that line.
    """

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


class CycleExportInput(CycleAddressed, ReadInput):
    """One reading of the cycle, chosen by what its reader does next — the CLI's ``export --tier``.

    ``chat`` and ``report`` are text to paste, ``deploy`` is ``export.json``; ``notebook`` and
    ``package`` are several files, served as one zip. ``deploy`` and ``package`` are refused as a
    conflict until the cycle has written ``export.json``.
    """

    cli_spellings: ClassVar[dict[str, str]] = {"tier": "--tier"}

    tier: ExportTier = Field(description="; ".join(f"{tier}: {info.label}" for tier, info in EXPORT_TIER_INFO.items()))


class HeadToHeadPriceInput(ReadInput):
    """What a head-to-head plan costs before any of it is minted, in dollars, calls and wall
    clock; each budget point carries the ``head-to-head`` payload that mints its arms.

    A read despite the POST: no LLM call is made and nothing is minted.
    """

    plan: HeadToHeadPlan = Field(description="The head-to-head plan (`HeadToHeadPlan`).")


class DatasetCellsInput(ReadInput):
    """The measurement log; under a filter, ``samples`` and ``candidates`` shrink to the ones
    holding a kept cell."""

    name: DatasetName = Field(min_length=1, description="The dataset name")
    limit: int = Field(default=50, ge=1, le=1000, description="Samples per page.")
    max_unmeasured: int | None = Field(
        default=None, ge=0, le=1000, description="Cap on unmeasured samples kept in the ranking; None = no trim."
    )
    scope: HeatmapScope = Field(
        default="dataset",
        description="dataset=cross-campaign, each measurement graded under its own campaign's criterion and "
        "refused (`log_criteria_differ`) where those differ; campaign=the cycle holding the campaign's line; "
        "cycle=the one cycle addressed.",
    )
    address: str | None = Field(
        default=None,
        max_length=CYCLE_ADDRESS_CHARS,
        description="The hierarchy address the scope is read at: a cycle's for `cycle`; a campaign's, or that of a "
        "cycle of it, for `campaign`. Below an L4 inner chain, every scope is read from that inner tree.",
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
