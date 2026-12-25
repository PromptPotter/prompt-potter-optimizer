import asyncio
from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from enum import StrEnum
from functools import partial
from pathlib import Path
from typing import Any, Literal, NamedTuple

from pydantic import Field

from promptpotter.application.bench.line import bench_line, line_launches, line_passes, live_cycle_run, read_bench
from promptpotter.application.command_reading import CampaignRoots, RefusedRoot, StandingRoot, roots_read
from promptpotter.application.commands.launching import asked_alone, start_preview
from promptpotter.application.datasets.authored import effective_config, load_dataset_campaign_config
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.head_to_head_price import capped_cost, costs_text
from promptpotter.application.hierarchy_listing import campaign_status
from promptpotter.application.initialization.mint import act_declares
from promptpotter.application.initialization.roots import root_name, spelled, stands_in
from promptpotter.application.jobs.launcher.admission import admitted, campaign_share, next_launch_budget
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.path_patch import evidence_command, start_command
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, resolved
from promptpotter.application.scoring.paired import MemberRows, grade_measurands, in_family, read_arms
from promptpotter.domain.bench import (
    BENCH_HEADLINE,
    PASS_REFUSAL_INFO,
    BenchColumn,
    BenchScore,
    BenchTrigger,
    ReadBench,
    bench_said,
    held_out_command,
)
from promptpotter.domain.campaign import (
    BenchSet,
    Campaign,
    CampaignCycle,
    Compare,
    DeterminismClamp,
    Purpose,
    RunSpec,
    StoppingRule,
    bench_set_of,
    ceiling_meter,
    graded_apart,
    worked_seconds,
)
from promptpotter.domain.command_kinds import NextAct, acts_filed, filable
from promptpotter.domain.command_payloads import (
    HeldOutPayload,
    MintCampaignPayload,
    RootsPayload,
    RootStart,
    SplitLayer,
    StartCheckinPayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_index import RunStatus
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.cycle_state import ARM_ACTS, LINE_SPEND, ORIGIN_PAIRINGS
from promptpotter.domain.draft_edit import CampaignLayer
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.paired_reading import LIFT_SIDE_INFO, Measurand, MeasuredLift, PairedReading, ReadPair
from promptpotter.domain.phases import RUN_PHASE_INFO, RunPhase, run_phase_label
from promptpotter.domain.pipeline_params import CellIdentity
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.said import Said
from promptpotter.domain.spend import Budget
from promptpotter.domain.spend_rollup import MeteredSpend
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.store.campaign_store import CampaignWalk, UnreadRoot
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.errors import PotterError
from promptpotter.shared.statistics import bh_adjusted
from promptpotter.shared.worded import Worded


class GuardState(StrEnum):
    """Whether the bench headlines a guard is taken over are one quantity."""

    CONTROLLED = "controlled"
    UNCONTROLLED = "uncontrolled"
    DIFFERS = "differs"


class GuardStateInfo(NamedTuple):
    label: str
    sentence: str


GUARD_STATE_INFO: Worded[GuardState, GuardStateInfo] = Worded(
    {
        GuardState.CONTROLLED: GuardStateInfo(
            "controlled",
            "One quantity, and origin or optimizer alone apart: every search was fenced in one campaign, on its ruler "
            "version, budget, defaults and optimizer models, its draws paired, with no operator's steer or act.",
        ),
        GuardState.UNCONTROLLED: GuardStateInfo(
            "not controlled",
            "One quantity, so its verdict is served, but the searches ran apart on more than one origin or optimizer: "
            "a gap between two headlines is not that one's alone.",
        ),
        GuardState.DIFFERS: GuardStateInfo(
            "differs", "Not one quantity: what graded these headlines differs, so no verdict is served."
        ),
    }
)
assert GUARD_STATE_INFO.keys() == set(GuardState)


class GuardDifference(StrEnum):
    """One thing two campaigns ran apart on. The first seven made their headlines two quantities (`PairGuard.differs_on`:
    `campaign.py::graded_apart`'s fields, then the origins' reading); the rest only searched apart, in the order
    `PairGuard.uncontrolled_on` serves them."""

    INSTRUMENT_ID = "instrument_id"
    DATASET_HASH = "dataset_hash"
    SPLIT = "split"
    BENCH_ROWS = "bench_rows"
    EVALUATOR_ID = "evaluator_id"
    MODELS = "models"
    ORIGIN_READING = "origin_reading"
    ORIGIN_AND_OPTIMIZER = "origin_and_optimizer"
    BENCH_ROWS_SEEN = "bench_rows_seen"
    UNFENCED = "unfenced"
    RULER_VERSION = "ruler_version"
    BUDGET = "budget"
    BENCH_TRIGGER = "bench_trigger"
    HALT_AT_FITNESS = "halt_at_fitness"
    DEFAULTS = "defaults"
    OPTIMIZER_MODELS = "optimizer_models"
    HUMAN_INTERVENED = "human_intervened"
    DRAWS_UNPAIRED = "draws_unpaired"


GUARD_DIFFERENCE_INFO: Worded[GuardDifference, str] = Worded(
    {
        # The first seven are said of two roots: "<a> and <b> …" (`campaign_answer`).
        GuardDifference.INSTRUMENT_ID: (
            "were measured by different instruments: another dataset, or another inner origin under it"
        ),
        GuardDifference.DATASET_HASH: "were measured on banks that hold different rows",
        GuardDifference.SPLIT: "split their banks differently",
        GuardDifference.BENCH_ROWS: "held out different rows, so the headlines are graded on different cells",
        GuardDifference.EVALUATOR_ID: "were graded by different evaluators",
        GuardDifference.MODELS: "started from pipelines that run different target models",
        GuardDifference.ORIGIN_READING: (
            "share one bench set and read one origin apart beyond its own noise under one formula, so the backend or a "
            "judge moved between them, a change no stamp names"
        ),
        GuardDifference.ORIGIN_AND_OPTIMIZER: "origin and optimizer both differ",
        GuardDifference.BENCH_ROWS_SEEN: "held-out rows were seen by the search whose candidate a root started from",
        GuardDifference.UNFENCED: (
            "a search not fenced in the campaign read against could read other searches' measurements"
        ),
        GuardDifference.RULER_VERSION: "the searches read different ruler versions, or one no record names",
        GuardDifference.BUDGET: "the campaigns ran under different budgets, stopping rules or determinism clamps",
        GuardDifference.BENCH_TRIGGER: "the campaigns graded their held-out rows at different moments",
        GuardDifference.HALT_AT_FITNESS: "the campaigns halt at different fitnesses",
        GuardDifference.DEFAULTS: (
            "the campaigns were declared over different code defaults, so a key neither set ran at different values"
        ),
        GuardDifference.OPTIMIZER_MODELS: (
            "the optimizers called different models, so a gap is the model's as much as the method's"
        ),
        GuardDifference.HUMAN_INTERVENED: (
            "an operator steered, skipped, rewound, forked or model-overrode a cycle on a campaign's line"
        ),
        GuardDifference.DRAWS_UNPAIRED: "the sides ran different draws, so a gap carries the noise between draws",
    }
)
assert GUARD_DIFFERENCE_INFO.keys() == set(GuardDifference)
assert set(BenchSet.model_fields) - {"origin"} <= {d.value for d in GuardDifference}


class OriginsRead(StrEnum):
    """How the origins of campaigns on one bench set read against each other, as their lines filed it
    (`OriginBenchPairedRecord`): `unread` where neither line filed a read pairing, never `alike`."""

    ALIKE = "alike"
    APART = "apart"
    UNREAD = "unread"


_ORIGINS_UNREAD = (
    " Origins unread: no line filed its origin's bench pass against another's here, so a backend or a judge that "
    "moved between them is unobserved."
)


class PairGuard(FrozenModel):
    """Whether the bench headlines it is taken over are one quantity; it LABELS a comparison and refuses none."""

    sentence: str = Field(description="`state` in words, with what differs behind it.")
    campaign_name: str | None = Field(
        description="The campaign read against, by the name its roots are filed under, never the label of a "
        "`campaign_id`; `None` where no root here stands in one."
    )
    state: GuardState = Field(
        description="`differs` where `differs_on` names anything, and no verdict is served; else `controlled` where a "
        "campaign is read against and `uncontrolled_on` names nothing."
    )
    differs_on: list[GuardDifference] = Field(description="What graded the headlines apart.")
    uncontrolled_on: list[GuardDifference] = Field(
        description="What the searches ran apart on, the first in `sentence`: the verdict stands, labelled."
    )
    origins: OriginsRead | None = Field(
        description="Its campaigns' origins on one bench set, read against each other: `apart` beyond noise (a "
        "difference), `alike`, or `unread` where any such pair filed no reading; null where no two share a bench set."
    )


class SeenRows(NamedTuple):
    """How many of a root's *of* held-out rows the search it started from saw, off both filed draws, or why that is
    unknown: their banks are two, which numbers no row alike, or its source's draw does not read."""

    by: str
    rows: int | Literal["another bank", "unread"]
    of: int

    def __str__(self) -> str:
        if self.rows == "another bank":
            return f"{self.by}'s search ran on another bank, so how many held-out rows it saw is unknown"
        if self.rows == "unread":
            return f"{self.by}'s draw could not be read, so how many held-out rows its search saw is unknown"
        return f"{self.rows} of {self.of} held-out rows were seen by {self.by}'s search"


class GuardMember(FrozenModel):
    """What one campaign ran that the guard compares: the guard's input, never served; its row serves its
    `bench_set`."""

    purpose: Purpose
    bench_set: BenchSet
    budget: Budget
    stopping: StoppingRule
    determinism: DeterminismClamp | None
    # `RunSpec.bench_defaults`; the optimizer's defaults are its treatment, apart by design.
    bench_defaults: dict[str, Any]
    optimizer_models: tuple[str, ...]
    human_intervened: bool
    # The root's `ArmActRecord` acts, on any line: one with any is read as a human's.
    left_comparison: tuple[ArmAct, ...]
    # The campaign its last membership line joined.
    campaign_name: str | None
    # What its cells were graded under beside their bench set, as its mint drew them.
    cell_identity: CellIdentity
    # As declared, `None` where no layer named one; with `draw`, which measurement of its origin and treatment it is.
    run_seed: int | None
    draw: int | None
    bench_trigger: BenchTrigger
    halt_at_fitness: float | None
    # The two factors a comparison varies: the origin and treatment it reads as, its own or the root's it reads in
    # place of, whose seed and draw it holds.
    side: tuple[str, str]
    seen: tuple[SeenRows, ...]


class ReadCampaign(NamedTuple):
    """The campaign a read is taken against: its name, and what its oldest standing root declares."""

    name: str
    declared: RunSpec

    def fences(self, member: GuardMember) -> bool:
        return isinstance(member.purpose, Compare) and member.campaign_name == self.name


def _apart(values: Sequence[object]) -> bool:
    return any(value != values[0] for value in values[1:])


def _searched_apart(members: Sequence[GuardMember], record: ReadCampaign | None) -> list[GuardDifference]:
    """What *members* searched apart on, in the order served. A campaign's own budget and defaults bind its roots; with
    no campaign read against, nothing declared a fence."""
    versions = [m.purpose.ruler_version for m in members if isinstance(m.purpose, Compare)]
    budgets = [m.budget for m in members]
    defaults = [m.bench_defaults for m in members]
    if record is not None:
        budgets.append(record.declared.whole_budget)
        defaults.append(record.declared.bench_defaults)
    # A draw run twice is one measurement (`_measured`), so a side's draws are a set.
    draws: dict[tuple[str, str], set[tuple[int | None, int | None]]] = {}
    for m in members:
        draws.setdefault(m.side, set()).add((m.run_seed, m.draw))
    apart = {
        GuardDifference.ORIGIN_AND_OPTIMIZER: all(_apart(factor) for factor in zip(*draws, strict=True))
        and bool(draws),
        GuardDifference.BENCH_ROWS_SEEN: any(m.seen for m in members),
        GuardDifference.UNFENCED: record is not None and not all(map(record.fences, members)),
        GuardDifference.RULER_VERSION: None in versions or _apart(versions),
        GuardDifference.BUDGET: _apart(budgets) or _apart([(m.stopping, m.determinism) for m in members]),
        GuardDifference.BENCH_TRIGGER: _apart([m.bench_trigger for m in members]),
        GuardDifference.HALT_AT_FITNESS: _apart([m.halt_at_fitness for m in members]),
        GuardDifference.DEFAULTS: _apart(defaults),
        GuardDifference.OPTIMIZER_MODELS: _apart([m.optimizer_models for m in members]),
        GuardDifference.HUMAN_INTERVENED: any(m.human_intervened or m.left_comparison for m in members),
        GuardDifference.DRAWS_UNPAIRED: _apart(list(draws.values())),
    }
    return [fact for fact, held in apart.items() if held]


def _unfenced(members: Sequence[GuardMember], record: ReadCampaign) -> str:
    n, of = sum(not record.fences(m) for m in members), len(members)
    if n < of:
        return f"{n} of {of} searches {'was' if n == 1 else 'were'} not fenced"
    return {1: "its search was not fenced", 2: "neither search was fenced"}.get(of, "no search was fenced")


def _uncontrolled(
    members: Sequence[GuardMember], record: ReadCampaign | None, uncontrolled_on: Sequence[GuardDifference]
) -> str:
    """The first thing *members* searched apart on, in words."""
    first = next(iter(uncontrolled_on), None)
    if first is None:
        return "no campaign declared this comparison"
    if first is GuardDifference.UNFENCED and record is not None:
        return _unfenced(members, record)
    if first is GuardDifference.BENCH_ROWS_SEEN:
        return str(next(seen for m in members for seen in m.seen))
    return GUARD_DIFFERENCE_INFO[first]


def pair_guard(
    members: Sequence[GuardMember], record: ReadCampaign | None, *, origins: OriginsRead | None
) -> PairGuard:
    differs_on = [GuardDifference(f) for f in graded_apart([(m.bench_set, m.cell_identity) for m in members])]
    if origins is OriginsRead.APART:
        differs_on.append(GuardDifference.ORIGIN_READING)
    uncontrolled_on = _searched_apart(members, record)
    if differs_on:
        state = GuardState.DIFFERS
        sentence = f"{GUARD_STATE_INFO[state].sentence} Differs on: {', '.join(d.value for d in differs_on)}."
    elif members and record is not None and not uncontrolled_on:
        state = GuardState.CONTROLLED
        sentence = GUARD_STATE_INFO[state].sentence
    else:
        state = GuardState.UNCONTROLLED
        sentence = f"{GUARD_STATE_INFO[state].label}: {_uncontrolled(members, record, uncontrolled_on)}."
    if left := sorted({act.value for m in members for act in m.left_comparison}):
        sentence += f" Left its comparison by: {', '.join(left)}."
    if origins is OriginsRead.UNREAD:
        sentence += _ORIGINS_UNREAD
    return PairGuard(
        sentence=sentence,
        campaign_name=None if record is None else record.name,
        state=state,
        differs_on=differs_on,
        uncontrolled_on=uncontrolled_on,
        origins=origins,
    )


class HeadToHeadRow(StrictModel):
    """One campaign's bench headline beside what it cost to reach."""

    subject: str
    campaign_id: str
    root_name: str | None = Field(description="What its campaign calls it; null where it stands in none.")
    optimizer: str
    swapped_in: list[str] = Field(description="Members this arm's optimizer walks and some other arm's does not.")
    # `None` where the line drew no partition: nothing is held out for it to be graded on.
    bench_set: BenchSet | None
    guard: PairGuard
    treatment_digest: str
    spend_metered: MeteredSpend | None
    status: RunStatus
    elects_on: str | None = Field(
        description="The campaign part its electing round chose on, by name; null before one."
    )
    bench: BenchScore
    bench_said: Said = Field(description="SERVED: `bench` in words, read or why not.")
    calls: int | None
    worked_s: float | None
    rounds: int


class ContrastArm(StrictModel):
    """One arm of the matrix: a treatment on an origin, and the campaigns that ran it — its replicates."""

    optimizer: str
    treatment_digest: str
    origin: str
    replicates: list[str] = Field(description="Bench-graded campaigns of this treatment, oldest first: the arm mean's.")


class ArmContrast(StrictModel):
    """Arm `b` over arm `a` per shared bench row (replicate means differenced), the row the cluster."""

    a: ContrastArm
    b: ContrastArm
    guard: PairGuard
    differences: dict[str, float] = Field(description="Per-row differences by `Sample.key`; every figure reads them.")
    lift: MeasuredLift | None = Field(
        description="Their mean and t-test, SE clustered by row; `family.p_adjusted` is Holm's over the `controlled` "
        "contrasts, no other carries a family. Null under two rows."
    )
    q_value: float | None = Field(description="Benjamini-Hochberg's q over `lift.family`, never gating; null if none.")
    design_effect: float | None = Field(
        description="(clustered SE / the SE were every replicate pairing independent)²: how far a replicate-blind "
        "reading overstates the evidence."
    )


type AnswerState = Literal[
    "single", "same_draw", "one_side", "running", "unended", "apart", "needs_rows", "needs_bench", "verdict"
]


class CampaignAnswer(StrictModel):
    """What a campaign's roots say side by side, or the command that would let them: a fold over the roots it reads,
    each by its name there, never stored."""

    campaign_name: str | None = Field(
        description="The name its roots are filed under, never the label of a `campaign_id`; null where the root asked "
        "about stands in none."
    )
    state: AnswerState | None = Field(description="Null beside no campaign, or roots that do not read: `said` says.")
    said: str = Field(description="SERVED: the answer in words, a line each, its commands as a terminal types them.")
    next_acts: list[NextAct] = Field(
        description="Each command `said` offers, its payload whole, posted as served; none its reader may not file."
    )
    priced: bool = Field(
        description="Whether `said` prices each of them; an answer off the logs leaves a start's price, and its refusal, "
        "to the start's preview, asked of its `press`."
    )


class HeadToHead(StrictModel):
    """The campaigns' bench headlines side by side, and whether one bench set graded them all."""

    rows: list[HeadToHeadRow]
    guard: PairGuard
    headline: BenchColumn
    refused_roots: list[RefusedRoot] = Field(
        description="Roots asked and never minted, by label, each with the refusal its job ended on."
    )
    contrasts: list[ArmContrast] = Field(
        description="Every two bench-graded pairs of origin and treatment, oldest arm as `a`."
    )
    verdict_line: Said
    notes: list[str]
    answer: CampaignAnswer | None = Field(
        default=None,
        description="What the campaign these stand in says, over every root of it; null where they stand in none.",
    )


class HeadToHeadEntry(NamedTuple):
    # Its evidence subject, by key.
    subject: str
    human_intervened: bool
    stores: Stores
    campaign_id: str


class Grader(NamedTuple):
    evaluator: Evaluator
    # What the read grades by, as declared: `pipeline_resolve.py::Resolution.grading_id`.
    grading: str
    record: ReadCampaign | None
    # The cycles it does not grade, by directory, each with why: a subject read on one is unread.
    apart: Mapping[Path, str]


class _Entry(NamedTuple):
    row: HeadToHeadRow
    member: GuardMember
    walks: frozenset[str]
    selected: MemberRows | None
    sample_keys: list[str]
    # What its lines filed of its origin's bench pass over another campaign's, by that campaign and the evaluator.
    origin_pairings: dict[tuple[str, str], PairedReading]
    windows: list[tuple[float, float]]
    # The part its campaign's `graded_parts` gives the `fitness` role: the headline's.
    fitness_part: str
    # The roots it reads in place of: the one it started from a candidate of, and that one's own.
    sources: tuple[str, ...]
    # Its elected candidate, ``None`` where its origin stands.
    elected: Subject | None
    # What the target pipeline it stands on runs.
    target_models: frozenset[str]


def _read_against(roots: list[tuple[Stores, Campaign]]) -> ReadCampaign | None:
    """The campaign most of *roots* stand in; a tie goes to the oldest's, so they are oldest first. Its declaration is
    its oldest root's that no other reads in place of."""
    standing = [
        (stores, line.campaign_name) for stores, root in roots if (line := stores.campaigns.standing(root)) is not None
    ]
    if not standing:
        return None
    names = [name for _, name in standing]
    most = max(dict.fromkeys(names), key=names.count)
    stores = next(stores for stores, name in standing if name == most)
    placed = stands_in(stores, most)
    oldest = next(r for r in stores.campaigns.roots(most).held.values() if r.campaign_id not in placed.values())
    return ReadCampaign(most, oldest.declaration.spec)


def comparison_grader(
    cycles: Mapping[Path, tuple[Stores, CampaignCycle]], graded_by: tuple[Stores, CampaignCycle] | None
) -> Grader:
    """One evaluator grades a read, so its columns are one quantity: the cycle *graded_by*'s, else that of the oldest
    campaign of *cycles* (by directory) which one grades whole. Two are one where they are declared alike. A cycle another
    grades is outside it, and beside another campaign so is each of one whose origin and live line two grade; never a
    refusal of the read."""
    gradings = {cycle_dir: _grading(*cycle) for cycle_dir, cycle in cycles.items()}
    alone = len({cycle_dir.parent for cycle_dir in cycles}) == 1
    split = {d for d, (stores, at) in cycles.items() if not alone and len(grading_ids(stores, at.campaign)) > 1}
    oldest = sorted(cycles, key=lambda cycle_dir: (cycle_dir in split, cycles[cycle_dir][1].campaign.created_at))
    by = cycles[oldest[0]] if graded_by is None else graded_by
    evaluator, grading = resolved(*by).evaluator, _grading(*by)
    apart = {d: f"another evaluator than {evaluator.id} grades it" for d in oldest if gradings[d] != grading}
    apart |= dict.fromkeys(split, "two evaluators grade it, one its origin and one its fork, so it is read alone")
    roots = {d.parent: (stores, at.campaign) for d in oldest if d not in apart for stores, at in (cycles[d],)}
    return Grader(evaluator, grading, _read_against(list(roots.values())), apart)


def _grading(stores: Stores, at: CampaignCycle) -> str:
    return resolved(stores, at).grading_id(at.campaign.root_content_hash)


def grading_ids(stores: Stores, campaign: Campaign) -> set[str]:
    """What its origin's cycle and its live line's are graded by, as each declares it."""
    line = CampaignCycle(campaign, stores.campaigns.live_cycle(campaign.root_hop).cycle_id)
    return {_grading(stores, at) for at in (campaign.root_cycle, line)}


def head_to_head(
    entries: list[HeadToHeadEntry], grader: Grader, walk: CampaignWalk, named: Collection[str]
) -> HeadToHead | None:
    """*entries* oldest first: the reference-row tie reads that order. *walk* holds each campaign its caller could not
    read, *named* those a subject named, by address: one standing here withholds the verdict."""
    if not entries:
        return None
    evaluator, record = grader.evaluator, grader.record
    read = [_read(e, grader) for e in entries]
    # A root whose candidate another here started from keeps its row, and that one reads in its place.
    replaced = {source for g in read for source in g.sources}
    graded = [g for g in read if isinstance(g.row.bench, ReadBench) and g.row.campaign_id not in replaced]
    measured, doubled = _measured(graded)
    origins = _origins_read(graded, evaluator)

    def agreeing(g: _Entry) -> int:
        return sum(_guard([g, o], None, origins).state is not GuardState.DIFFERS for o in graded)

    reference = max(graded, key=agreeing, default=None) if record is None else None
    guard = _guard(graded, record, origins)
    stores = entries[0].stores
    roots = CampaignRoots({}, {}, [], {}) if record is None else roots_read(stores, record.name)
    # A root running beside those asked for that the grader grades whole is waited for while no bench grades it; one
    # whose evaluator does not resolve is unread.
    asked, others = replaced | {g.row.campaign_id for g in read}, CampaignWalk([], {})
    running = [one.root for one in roots.standing.values() if one.in_flight and one.root.campaign_id not in asked]
    whole = [r for r in running if others.read(r.campaign_id, partial(grading_ids, stores, r)) == {grader.grading}]
    beside = [*read, *(_read(_root_entry(stores, r), grader) for r in whole)]
    counted, _ = _measured([g for g in beside if g.row.campaign_id not in replaced])

    def stands_here(at: str) -> bool:
        if record is None:
            return at in named
        line = stores.commands.book().standing_root(Subject.parse_address(at))
        return line is not None and line.campaign_name == record.name

    address = stores.campaigns.campaign_address
    # A root whose cells read and whose run does not is in *entries* and no walk.
    runless = (one.campaign_id for one in roots.unread.values() if one.campaign_id in asked)
    faulted = [*walk.unreadable, *map(address, runless), *map(address, others.unreadable)]
    placed = {address(source) for source in replaced}
    unread = [at for at in dict.fromkeys(faulted) if at not in placed and stands_here(at)]
    pending = [
        _called(g)
        for g in counted
        if not isinstance(g.row.bench, ReadBench)
        and record is not None
        and record.fences(g.member)
        and not g.member.left_comparison
    ]
    refused, waited = roots.refused, list(dict.fromkeys([*pending, *_awaited(roots, counted)]))
    alike, absent = guard.state is not GuardState.DIFFERS, None
    if len(graded) < 2:
        absent = f"No verdict: a head-to-head needs two campaigns with a graded bench set. {len(graded)} here."
    elif alike and unread:
        absent = f"No verdict: {', '.join(unread)} could not be read, so the graded rows are not the whole comparison."
    elif alike and waited:
        absent = (
            "No verdict yet: a root of this campaign has no bench headline, so the graded rows are not the whole "
            f"comparison. Ungraded: {', '.join(waited)}."
        )
    verdict = alike if absent is None else None
    # What was never minted has no reading to wait for: it is named beside the verdict, never in its way.
    unminted = ", ".join(f"{root.label} ({root.refusal.code})" for root in refused)
    never = f" Never minted, so read in none of it: {unminted}." if refused else ""
    everywhere = frozenset.intersection(*(g.walks for g in read))
    contrasts = _contrasts(measured, record, evaluator, origins)
    return HeadToHead(
        rows=[
            g.row.model_copy(
                update={
                    "guard": g.row.guard
                    if reference is None or not isinstance(g.row.bench, ReadBench)
                    else _guard([g, reference], None, origins),
                    "swapped_in": sorted(g.walks - everywhere),
                }
            )
            for g in read
        ],
        guard=guard,
        headline=BENCH_HEADLINE,
        refused_roots=refused,
        contrasts=contrasts,
        # An unknown verdict warns like a refused one.
        verdict_line=Said(
            key="verdict",
            tone="success" if verdict else "warn",
            label="Bench head-to-head" + ("" if guard.campaign_name is None else f" {guard.campaign_name}"),
            sub=(absent or guard.sentence) + never,
        ),
        notes=_notes(
            verdict,
            guard,
            read,
            graded,
            doubled,
            sum(not isinstance(g.row.bench, ReadBench) and _called(g) not in waited for g in read),
        ),
    )


def _root_entry(stores: Stores, root: Campaign) -> HeadToHeadEntry:
    index = stores.campaigns.load(root.root_hop, moment=None)
    return HeadToHeadEntry(
        Subject(root.campaign_id).key, index is not None and index.human_intervened, stores, root.campaign_id
    )


def _called(entry: _Entry) -> str:
    return entry.row.root_name or entry.row.campaign_id


def _awaited(roots: CampaignRoots, counted: Sequence[_Entry]) -> dict[str, RunPhase]:
    """How each root a verdict over *counted* waits for runs: one no bench grades yet, or one still opening."""
    ungraded = {g.row.campaign_id for g in counted if not isinstance(g.row.bench, ReadBench)}
    running = {
        n: r.state.run_phase for n, r in roots.standing.items() if r.in_flight and r.root.campaign_id in ungraded
    }
    return running | roots.opening


def _measured(read: Sequence[_Entry]) -> tuple[list[_Entry], list[tuple[_Entry, _Entry]]]:
    """*read*, oldest first, less each campaign alike another in origin, treatment, declared run seed and draw, which
    is that one's measurement again; and each of those beside the one counted, the oldest graded, else the oldest."""
    first: dict[object, _Entry] = {}
    doubled = []
    for g in sorted(read, key=lambda g: not isinstance(g.row.bench, ReadBench)):
        older = first.setdefault((g.member.side, g.member.run_seed, g.member.draw), g)
        if older is not g:
            doubled.append((g, older))
    again = {g.row.campaign_id for g, _ in doubled}
    return [g for g in read if g.row.campaign_id not in again], doubled


# Each pair of graded arms on one bench set, by campaign, and how their origins read against each other.
type _Origins = dict[frozenset[str], OriginsRead]


def _pairs[T](graded: Sequence[T]) -> Iterator[tuple[T, T]]:
    return ((a, b) for i, a in enumerate(graded) for b in graded[i + 1 :])


def _origins_read(graded: Sequence[_Entry], evaluator: Evaluator) -> _Origins:
    """Each pair on one bench set off the pairing either line filed under *evaluator*: no bench is paired here. Apart
    where a filed reading separates them, alike where one was read and none does, unread where none was read. A
    pairing is filed by the closure id of the part its headline reads, *evaluator*'s `fitness` role's."""
    fitness = evaluator.role("fitness").id

    def filed(a: _Entry, b: _Entry) -> OriginsRead:
        held = (
            a.origin_pairings.get((b.row.campaign_id, fitness)),
            b.origin_pairings.get((a.row.campaign_id, fitness)),
        )
        if not (read := [pairing for pairing in held if isinstance(pairing, ReadPair)]):
            return OriginsRead.UNREAD
        return OriginsRead.APART if any(pairing.headline.separated for pairing in read) else OriginsRead.ALIKE

    return {
        frozenset((a.row.campaign_id, b.row.campaign_id)): filed(a, b)
        for a, b in _pairs(graded)
        if a.member.bench_set == b.member.bench_set
    }


def _guard(graded: Sequence[_Entry], record: ReadCampaign | None, origins: _Origins) -> PairGuard:
    """One apart pair makes the set differ; one unread pair leaves it unread, whatever the others read alike."""
    read = {origins.get(frozenset((a.row.campaign_id, b.row.campaign_id))) for a, b in _pairs(graded)}
    said = next((state for state in (OriginsRead.APART, OriginsRead.UNREAD, OriginsRead.ALIKE) if state in read), None)
    return pair_guard([g.member for g in graded], record, origins=said)


def _overlapped(a: _Entry, b: _Entry) -> bool:
    return any(sa < eb and sb < ea for sa, ea in a.windows for sb, eb in b.windows)


def _sources(stores: Stores, root: Campaign, campaign_name: str | None) -> list[Campaign]:
    """The roots of *campaign_name* that *root* reads in place of, nearest first."""
    placed = {} if campaign_name is None else stands_in(stores, campaign_name)
    sources: list[Campaign] = []
    at = root.campaign_id
    while (at := placed.get(at, "")) != "":
        sources.append(stores.campaigns.campaign(at))
    return sources


def _seen(stores: Stores, drawn: PartitionRecord, source: Campaign) -> SeenRows | None:
    """Every row *source*'s draw left its search, a demonstration and a validation row among them."""
    called, draw = root_name(stores, source), partial(drawn_partition, stores.campaigns, source.root_hop)
    # Its own walk: what else of *source* does not read says nothing of its draw.
    theirs = CampaignWalk([], {}).read(source.campaign_id, draw)
    if theirs is None or theirs.dataset_hash != drawn.dataset_hash:
        return SeenRows(called, "unread" if theirs is None else "another bank", len(drawn.bench_ids))
    rows = len(set(drawn.bench_ids) & (theirs.bank_ids - set(theirs.bench_ids)))
    return SeenRows(called, rows, len(drawn.bench_ids)) if rows else None


def _read(entry: HeadToHeadEntry, grader: Grader) -> _Entry:
    """*entry*'s bench, on its live line, graded by the read's one *grader*."""
    subject, human_intervened, stores, campaign_id = entry
    campaign = stores.campaigns.campaign(campaign_id)
    res = resolved(stores, campaign.root_cycle)
    config = res.cycle.config
    at = CampaignCycle(campaign, stores.campaigns.live_cycle(campaign.root_hop).cycle_id)
    hop, evaluator = at.hop, grader.evaluator
    selected = select_optimizer(config.optimization, stores.root)
    passes = line_passes(stores, campaign)
    run = live_cycle_run(stores, hop)
    line, bench, (_, selected_pass) = read_bench(
        stores, passes, evaluator, line=bench_line(stores, at, config, run=run)
    )
    drawn = line.drawn
    walked = stores.campaigns.standing_rounds(hop, moment=None)
    rounds = walked.rounds
    origin_round = rounds.get(0)
    electing = None if (pick := run.selection) is None else rounds.get(pick.round)
    election = None if electing is None else electing.election
    # Live off the line's ledgers once a launch has ended: before one, nothing is banked to read.
    launches = line_launches(stores, campaign)
    cost = stores.campaigns.spend(campaign.root_hop, LINE_SPEND) if launches else None
    windows = [
        (start, end)
        for run in launches
        if (start := epoch_seconds(run.started_at)) is not None and (end := epoch_seconds(run.finished_at)) is not None
    ]
    elected = pick if pick is not None and pick.round > 0 else None
    stands_on = (
        walked.arms[elected.round, elected.key].state.individual
        if elected is not None
        else None
        if origin_round is None
        else origin_round.origin.individual
    )
    left: list[ArmAct] = stores.campaigns.read(hop, ARM_ACTS)
    joined = stores.campaigns.standing(campaign)
    sources = _sources(stores, campaign, None if joined is None else joined.campaign_name)
    place = sources[-1] if sources else campaign
    member = GuardMember(
        purpose=campaign.declaration.purpose,
        bench_set=bench_set_of(
            dataset_hash=drawn.dataset_hash,
            split=drawn.split,
            bench_rows=drawn.bench_rows,
            evaluator_id=res.grading_id(campaign.root_content_hash),
            instrument_id=drawn.instrument_id,
            origin_params=None if origin_round is None else origin_round.origin.individual.pipeline_params,
            origin=campaign.root_content_hash,
        ),
        budget=next_launch_budget(config, stores=stores, at=at),
        stopping=config.optimization.stopping,
        determinism=config.optimization.determinism,
        bench_defaults=campaign.declaration.spec.bench_defaults,
        optimizer_models=tuple(sorted({selected.model(node) for node in selected.llm_nodes})),
        human_intervened=human_intervened,
        left_comparison=tuple(left),
        campaign_name=None if joined is None else joined.campaign_name,
        cell_identity=drawn.cell_identity,
        run_seed=place.declaration.spec.run_seed,
        draw=place.draw,
        bench_trigger=config.bench_trigger,
        halt_at_fitness=config.optimization.halt_at_fitness,
        side=(place.root_content_hash, place.treatment.digest),
        seen=tuple(seen for source in sources if (seen := _seen(stores, drawn, source)) is not None),
    )
    return _Entry(
        row=HeadToHeadRow(
            subject=subject,
            campaign_id=campaign_id,
            root_name=None if joined is None else joined.name,
            optimizer=config.optimization.optimizer,
            # Set once every arm is read: what an arm was swapped in for is a fact of the set.
            swapped_in=[],
            bench_set=member.bench_set,
            guard=pair_guard([member], grader.record, origins=None),
            treatment_digest=campaign.treatment.digest,
            spend_metered=None
            if cost is None
            else MeteredSpend.of(cost.spend, ceiling_meter(campaign.declaration.purpose)),
            status=campaign_status(stores, campaign),
            elects_on=None if election is None else election.elects_on,
            bench=bench,
            bench_said=bench_said(bench, campaign_id),
            calls=None if cost is None else cost.calls,
            worked_s=worked_seconds(launches),
            rounds=run.rounds_closed,
        ),
        member=member,
        walks=frozenset(selected.member_nodes),
        selected=selected_pass,
        sample_keys=[] if passes is None else passes.origin.sample_keys,
        origin_pairings=stores.campaigns.read(hop, ORIGIN_PAIRINGS),
        windows=windows,
        fitness_part=config.graded_parts.fitness,
        sources=tuple(source.campaign_id for source in sources),
        elected=None
        if elected is None
        else Subject(campaign_id, hop.cycle_id, candidate_id=elected.key, round=elected.round),
        target_models=frozenset() if stands_on is None else frozenset(stands_on.pipeline_params.models.values()),
    )


def _contrasts(
    graded: list[_Entry], record: ReadCampaign | None, evaluator: Evaluator, origins: _Origins
) -> list[ArmContrast]:
    arms: dict[tuple[str, str], list[_Entry]] = {}
    for g in graded:
        if g.selected is not None:
            arms.setdefault(g.member.side, []).append(g)
    headline = next(m for m in grade_measurands(evaluator) if m.key == BENCH_HEADLINE)
    read = [_contrast(a, b, headline, _guard([*a, *b], record, origins)) for a, b in _pairs(list(arms.values()))]
    if record is None:
        return read
    # decisions.md § 0009: the controlled contrasts are the campaign's one family; any other claims nothing.
    at = [i for i, c in enumerate(read) if c.guard.state is GuardState.CONTROLLED]
    lifts = in_family([read[i].lift for i in at], record.name)
    q_values = iter(bh_adjusted([lift.p_value for lift in lifts if lift is not None]))
    for i, lift in zip(at, lifts, strict=True):
        read[i] = read[i].model_copy(update={"lift": lift, "q_value": None if lift is None else next(q_values)})
    return read


def _contrast(a: list[_Entry], b: list[_Entry], headline: Measurand, guard: PairGuard) -> ArmContrast:
    def arm(group: list[_Entry]) -> ContrastArm:
        origin, treatment = group[0].member.side
        return ContrastArm(
            optimizer=group[0].row.optimizer,
            treatment_digest=treatment,
            origin=origin,
            replicates=[g.row.campaign_id for g in group],
        )

    reading = read_arms(
        [g.selected for g in a if g.selected is not None],
        [g.selected for g in b if g.selected is not None],
        cells=a[0].sample_keys,
        measurand=headline,
    )
    clustered, naive = reading.se_clustered, reading.se_naive
    return ArmContrast(
        a=arm(a),
        b=arm(b),
        guard=guard,
        differences=reading.differences,
        lift=reading.lift,
        q_value=None,
        design_effect=None if clustered is None or naive is None else (clustered / naive) ** 2,
    )


def _notes(
    verdict: bool | None,
    guard: PairGuard,
    read: Sequence[_Entry],
    graded: Sequence[_Entry],
    doubled: Sequence[tuple[_Entry, _Entry]],
    n_outside: int,
) -> list[str]:
    uncontrolled = [_called(g) for g in read if g.row.guard.state is GuardState.UNCONTROLLED]
    elected_apart = [_called(g) for g in graded if g.row.elects_on not in (None, g.fitness_part)]
    concurrent = [_called(g) for g in read if any(_overlapped(g, o) for o in read if o is not g)]
    notes = []
    if guard.campaign_name is not None:
        notes.append(f"Read against campaign {guard.campaign_name}'s declared bench set and budget.")
    if guard.campaign_name is not None and uncontrolled:
        notes.append(
            f"NOT CONTROLLED: {', '.join(uncontrolled)}. Each one's guard names what it ran apart from campaign "
            f"{guard.campaign_name}'s declaration."
        )
    if verdict is True:
        notes.append("Every contrast below is read on the same rows.")
    if verdict is False:
        notes.append(
            "A row off the declared or most shared bench set is marked, and a contrast across two "
            "is read and labelled, outside the correction."
        )
    notes += [f"{_called(g)}: same draw as {_called(older)}: no second measurement." for g, older in doubled]
    if elected_apart:
        notes.append(
            f"{', '.join(elected_apart)} elected its pick on another column than the bench's {BENCH_HEADLINE}: quote "
            f"each election on its own column, every contrast on {BENCH_HEADLINE}."
        )
    notes += [f"`{d.value}`: {GUARD_DIFFERENCE_INFO[d]}" for d in (*guard.differs_on, *guard.uncontrolled_on)]
    if n_outside > 0:
        notes.append(
            f"{n_outside} campaign(s) carry no bench headline — nothing held out, or the "
            "line has not graded its selection — and sit outside the verdict."
        )
    if concurrent:
        notes.append(
            f"{', '.join(concurrent)} ran concurrently on one content-addressed cache: the first to reach a cell paid "
            "and the rest replayed it, so the bill and the clock split by arrival. The USD ratios price INCURRED "
            "spend, which counts a replay as paid; the worked-seconds ratio stays confounded."
        )
    return notes


type _Press = MintCampaignPayload | StartCheckinPayload | StartRunPayload | HeldOutPayload


class _Ask(NamedTuple):
    """One command of an answer: what it is for, its payload, and what is said past it, a sentence each."""

    need: str
    press: _Press
    # The most it may cost where the logs say it; ``None`` for a start, which its preview alone prices or refuses.
    cost: str | None = None
    after: str = ""
    # What it leaves the reader to fill, so nothing prices it.
    unfilled: str = ""


def campaign_answer_read(stores: Stores, campaign_name: str | None) -> CampaignAnswer:
    """The answer off the logs alone, so no start it offers is planned: each one's preview says what it costs, or why
    it is refused, where its press is shown."""
    return _answered(stores, campaign_name, *_campaign_fold(stores, campaign_name))


async def campaign_answer(stores: Stores, campaign_name: str | None) -> CampaignAnswer:
    """The answer with each start's preview asked (`start_preview`): its price beside it, or its refusal in its place."""
    state, lines = await asyncio.to_thread(_campaign_fold, stores, campaign_name)
    return _answered(stores, campaign_name, state, [await _previewed(stores, line) for line in lines])


async def _previewed(stores: Stores, line: str | _Ask) -> str | _Ask:
    if isinstance(line, str) or line.unfilled or not isinstance(line.press, MintCampaignPayload | StartCheckinPayload):
        return line
    try:
        preview = await start_preview(stores, line.press)
    except PotterError as unread:
        return _refused(line.need, str(unread))
    if preview.refusal is not None:
        return _refused(line.need, preview.refusal.message)
    return line._replace(cost=preview.costs)


def _refused(need: str, why: str) -> str:
    """A command refused as it stands runs nothing, so its reason stands in its place."""
    return f"{need} Its start is refused: {why.rstrip('.')}."


def _answered(
    stores: Stores, campaign_name: str | None, state: AnswerState | None, lines: Sequence[str | _Ask]
) -> CampaignAnswer:
    asks = [line for line in lines if isinstance(line, _Ask)]
    whole = [
        (ask.press.kind, ask.press.model_dump(mode="json", exclude_unset=True)) for ask in asks if not ask.unfilled
    ]
    acts = [NextAct(kind=kind, press=press) for kind, press in whole]
    return CampaignAnswer(
        campaign_name=campaign_name,
        state=state,
        said="\n".join(line if isinstance(line, str) else _offered(line) for line in lines),
        next_acts=list(acts_filed(acts, filable(stores.identity))),
        priced=all(ask.cost is not None or ask.unfilled for ask in asks),
    )


def _offered(ask: _Ask) -> str:
    press = ask.press
    typed = held_out_command(press.campaign_id) if isinstance(press, HeldOutPayload) else start_command(press)
    run = f"Run: {typed} {ask.unfilled}".rstrip()
    return " ".join(filter(None, (ask.need, f"{run}.", ask.cost, ask.after)))


def _asked_again(stores: Stores, root: RefusedRoot) -> str | _Ask:
    """The refused *root* named with why, and its own act asked again as it was asked, for it alone."""
    filed = stores.commands.book().filing(root.command_id)
    assert filed is not None and isinstance(filed.payload, RootsPayload), "a refused root is read off its filing"
    need = f"{root.said.label}: {root.refusal.code}: {' '.join(root.refusal.message.split()).rstrip('.')}."
    try:
        press = asked_alone(stores, filed.payload, root.command_id, root.label, root.campaign_name)
    except PotterError as gone:
        return _refused(need, str(gone))
    after = ""
    if isinstance(press, MintCampaignPayload) and press.campaign_config is not None:
        after = "FILE holds the declaration it was asked on, less any `optimization.nodes`: the root names its own."
    return _Ask(need, press, after=after)


def _campaign_fold(stores: Stores, campaign_name: str | None) -> tuple[AnswerState | None, list[str | _Ask]]:
    if campaign_name is None:
        return None, ["It stands in no campaign."]
    try:
        roots = roots_read(stores, campaign_name)
        standing, walk = {name: one.root for name, one in roots.standing.items()}, CampaignWalk([], {})
        cycles = {
            stores.campaigns.cycle_dir(root.root_hop): (stores, root.root_cycle)
            for root in standing.values()
            if walk.read(root.campaign_id, partial(grading_ids, stores, root))
        }
        grader = comparison_grader(cycles, None) if cycles else None
        read = []
        for at, (_, cycle) in cycles.items():
            root = cycle.campaign
            if grader is not None and at not in grader.apart:
                read.append(walk.read(root.campaign_id, partial(_read_root, stores, root, grader)))
        faults = {
            name: UnreadRoot(root.campaign_id, walk.unreadable[root.campaign_id])
            for name, root in standing.items()
            if root.campaign_id in walk.unreadable
        }
        if unread := roots.unread | faults:
            return None, [
                f"{campaign_name}: not read. {name} ({root.campaign_id}): {root.fault}" for name, root in unread.items()
            ]
        placed = stands_in(stores, campaign_name).values()
        unended = {n: one for n, one in roots.standing.items() if one.unended and one.root.campaign_id not in placed}
        state: AnswerState
        lines: list[str | _Ask]
        if grader is None:
            state, lines = "running", [_waits(roots.opening)]
        else:
            held = [g for g in read if g is not None]
            state, lines = _standing_fold(stores, campaign_name, roots, held, grader, unended.keys())
        resumes = [_resumed(stores, name, one) for name, one in unended.items()]
        return state, [*lines, *resumes, *(_asked_again(stores, root) for root in roots.refused)]
    except PotterError as exc:
        return None, [f"{campaign_name}: not read. {exc}"]


def _read_root(stores: Stores, root: Campaign, grader: Grader) -> _Entry:
    return _read(_root_entry(stores, root), grader)


def _standing_fold(
    stores: Stores,
    campaign_name: str,
    roots: CampaignRoots,
    read: Sequence[_Entry],
    grader: Grader,
    unended: Collection[str],
) -> tuple[AnswerState, list[str | _Ask]]:
    """The first state that holds of *campaign_name*'s roots, each *grader* grades as *read*, less each another reads in
    place of, *unended* the names of those whose search stands short of its end. A draw filed twice is one, read off
    whichever is graded."""
    standing = {name: one.root for name, one in roots.standing.items()}
    evaluator, _, record, apart = grader
    replaced = {source for g in read for source in g.sources}
    reading = [g for g in read if g.row.campaign_id not in replaced]
    measured, doubled = _measured(reading)
    awaited = _awaited(roots, measured)
    if roots.opening:
        return "running", [_waits(awaited)]
    cycle_of = stores.campaigns.cycle_dir
    left = [
        f"{name} is left out: {apart[at]}." for name, r in standing.items() if (at := cycle_of(r.root_hop)) in apart
    ]
    if left and len(measured) < 2:
        return "apart", [f"Not comparable: {' '.join(left)}"]
    assert record is not None, "a campaign's own roots stand in it"
    notes: list[str | _Ask] = [f"Note: {one}" for one in left]
    notes += [
        f"Note: {_called(again)} is the same draw as {_called(older)}; it is counted once." for again, older in doubled
    ]
    origins = _origins_read(measured, evaluator)
    pairs = [(a, b) for a, b in _pairs(measured) if a.member.side != b.member.side]
    if not pairs:
        if len(reading) == 1:
            return "single", [f"{campaign_name}: one root. Add another to compare."]
        if len(measured) == 1:
            again, older = doubled[0]
            ask = _Ask(
                f"{campaign_name}: {_called(again)} is the same draw as {_called(older)}, so it is no second "
                "measurement; a copy takes another draw.",
                MintCampaignPayload(
                    dataset_name=standing[_called(again)].dataset_name,
                    into=campaign_name,
                    roots=[RootStart(label=_free(_called(again), "-2", standing), from_=again.row.campaign_id)],
                ),
            )
            return "same_draw", [ask]
        return "one_side", [
            f"{campaign_name}: {len(measured)} draws of one search. Add a root that differs to compare.",
            *notes,
        ]
    if awaited:
        return "running", [_waits(awaited)]
    searching = [g for g in measured if _called(g) in unended]
    short = "Not comparable yet: a search has not ended."
    if any(not isinstance(g.row.bench, ReadBench) for g in searching):
        return "unended", [short, *notes]
    for a, b in pairs:
        if a.target_models and b.target_models and a.target_models != b.target_models:
            x, y = (", ".join(sorted(g.target_models)) for g in (a, b))
            return "apart", [
                f"Not comparable: {_called(a)} and {_called(b)} elected different target models ({x}, {y}), so their "
                "headlines grade different pipelines."
            ]
    for a, b in pairs:
        if (fact := _unrowed(a, b, _guard([a, b], record, origins))) is not None:
            # Only a search that ended can lack held-out rows.
            if searching:
                return "unended", [short, *notes]
            return "needs_rows", [*_rows_asks(stores, campaign_name, fact, measured, read, standing, record), *notes]
    if ungraded := [g for g in measured if not isinstance(g.row.bench, ReadBench)]:
        ask = _Ask(
            f"Not comparable yet: {_called(ungraded[0])} has no bench reading.",
            HeldOutPayload(campaign_id=ungraded[0].row.campaign_id),
            f"Unpriced: no held-out pass of {_called(ungraded[0])} has been priced.",
        )
        return "needs_bench", [ask, *notes]
    contrasts = _contrasts(measured, record, evaluator, origins)
    notes += [
        f"Note: {name} never searched: its run ended before round 1."
        for name, budget in ((_called(g), g.member.budget) for g in measured if g.row.rounds == 0)
        if budget.rounds != 0 and not (roots.standing[name].in_flight or roots.standing[name].unended)
    ]
    named = {g.row.campaign_id: g for g in measured}
    return "verdict", [*(_contrast_line(campaign_name, c, named, record) for c in contrasts), *notes]


def _waits(awaited: Mapping[str, RunPhase]) -> str:
    held = _listed([f"{name} is {RUN_PHASE_INFO[phase].label.lower()}" for name, phase in awaited.items()])
    return f"Not comparable yet: {held}. This reads again as each ends."


def _resumed(stores: Stores, name: str, one: StandingRoot) -> str | _Ask:
    """The root *name*, its search not ended, named with how it stands and its resume, sent as its cycle's read
    serves it, at what its campaign's ceiling has left."""
    at = stores.campaigns.campaign_cycle(one.live)
    offered, stop = admitted(stores, at, one.state), one.state.stop
    phase = run_phase_label(one.state.run_phase, None if stop is None else stop.stop_reason).lower()
    need = f"{name}'s search has not ended ({phase})."
    if offered.refusal is not None:
        return _refused(need, offered.refusal.message)
    budget = next_launch_budget(cycle_config(stores, at).config, stores=stores, at=at)
    if budget.usd is not None:
        spent = campaign_share(stores, at.campaign, ()).spent(stores.charges.money()).admitted
        budget = budget.over(Budget(usd=max(0.0, budget.usd - spent.usd)))
    press = StartRunPayload.model_validate({"address": one.live.address, **offered.payload})
    return _Ask(need, press, costs_text([capped_cost(at.campaign.declaration.purpose, budget)]))


def _unrowed(a: _Entry, b: _Entry, guard: PairGuard) -> str | None:
    """Why no bench pass on the rows *a* and *b* hold would read them side by side."""
    empty = [_called(g) for g in (a, b) if not g.row.bench.bench_size]
    if empty:
        return f"{empty[0]} holds no rows out" if len(empty) == 1 else f"{' and '.join(empty)} hold no rows out"
    if guard.differs_on:
        return f"{_called(a)} and {_called(b)} {GUARD_DIFFERENCE_INFO[guard.differs_on[0]]}"
    for g in (a, b):
        if not isinstance(g.row.bench, ReadBench) and (refusal := g.row.bench.refusal) is not None:
            return f"{_called(g)}: {PASS_REFUSAL_INFO[refusal].rstrip('.')}"
    return None


def _free(name: str, suffix: str, taken: Iterable[str]) -> str:
    """*name* as a start labels a root, called so by none of *taken*."""
    stem, held, n = spelled(name) or "root", set(taken), 1
    label = f"{stem[: 64 - len(suffix)]}{suffix}"
    while label in held:
        n += 1
        label = f"{stem[: 60 - len(suffix)]}{suffix}-{n}"
    return label


def unseen_campaign(campaign_name: str) -> str:
    """The campaign the searches of *campaign_name* start again in, on held-out rows none of them saw."""
    return _free(campaign_name, "-unseen", (campaign_name,))


def _rows_asks(
    stores: Stores,
    campaign_name: str,
    fact: str,
    measured: Sequence[_Entry],
    read: Sequence[_Entry],
    standing: Mapping[str, Campaign],
    record: ReadCampaign,
) -> list[str | _Ask]:
    """Every root's elected candidate graded on one set of held-out rows, or every search again on rows held out of it,
    each on the largest demo pool any drew, which holds every example a prompt quotes, and a search on the widest
    budget any ran on. Both state the campaign block *record* was declared on, wherever the dataset's own would run them
    otherwise. That second start is offered whole while no root of its campaign stands or is opening."""
    names = {root.campaign_id: name for name, root in standing.items()}
    dataset = standing[_called(measured[0])].dataset_name
    declared = load_dataset_campaign_config(offered_dataset(stores, dataset))
    act, stated = act_declares(effective_config(record.declared, stores.root), stores.root), {}
    if act != act_declares(declared, stores.root):
        budget = record.declared.budget.model_dump(mode="json")
        act["optimization"] = {**act.get("optimization", {}), "budget": budget}
        stated = {"campaign_config": CampaignLayer.model_validate(act)}
    rows = max(g.row.bench.bench_size for g in read) or declared.dataset_split.bench
    demo = max(drawn_partition(stores.campaigns, root.root_hop).split.demo for root in standing.values())
    split = SplitLayer.model_validate({"demo": demo} | ({"bench": rows} if rows else {}))
    # The seed every search drew on, which holds the examples their prompts quote in the demo pool again; one the
    # dataset declares is not sent, and searches on several share none.
    seeds = {cycle_config(stores, root.root_cycle).config.run_seed for root in standing.values()}
    unsent = len(seeds) > 1 or (not stated and declared.run_seed in seeds)
    seed: dict[str, Any] = {} if unsent else {"run_seed": seeds.pop()}
    held_in = f" FILE holds the `campaign` {record.name} was declared on." if stated else ""
    unfilled = "" if rows else "--set config.dataset_split.bench=N"
    held: dict[str, RootStart] = {}
    again: dict[str, RootStart] = {}
    ran = {g.row.campaign_id: g.member.budget for g in read}
    budgets: list[Budget] = []
    for g in measured:
        label = _free(_called(g), "-held", [*standing, *held])
        held[label] = RootStart(label=label, from_=g.row.campaign_id if g.elected is None else g.elected.address)
        searched = g.sources[-1] if g.sources else g.row.campaign_id
        label = _free(names[searched], "", again)
        again[label] = RootStart(label=label, from_=searched)
        budgets.append(ran.get(searched, g.member.budget))
    unelected = [_called(g) for g in measured if g.elected is None]
    origins = (
        f"; {_listed(unelected)} elected no candidate, so {'its' if len(unelected) == 1 else 'each'} origin is graded"
        if unelected
        else ""
    )
    two = len(measured) == 2
    unseen = f"For rows {'neither' if two else 'no'} search saw, {'both' if two else 'all'}"
    begun = roots_read(stores, into := unseen_campaign(campaign_name))
    second: str | _Ask
    if begun.standing or begun.unread:
        second = f"{unseen} started again. Read them: {evidence_command(stores.campaigns.roots(into).ids.values())}"
    elif begun.opening:
        second = f"{unseen} are starting again."
    else:
        second = _Ask(
            f"{unseen} start again.",
            MintCampaignPayload(
                dataset_name=dataset,
                into=into,
                roots=list(again.values()),
                budget=_widest(budgets),
                dataset_split=split,
                **seed,
                **stated,
            ),
            after=f"Only origin cells replay.{held_in}",
            unfilled=unfilled,
        )
    return [
        _Ask(
            f"Not comparable yet: {fact}.",
            MintCampaignPayload(
                dataset_name=dataset,
                into=campaign_name,
                roots=list(held.values()),
                budget=Budget(rounds=0),
                dataset_split=split,
                **seed,
                **stated,
            ),
            after=f"One bench pass per root on {rows or 'N'} rows, which {'both searches' if two else 'every search'} may "
            f"have seen{origins}.{held_in}",
            unfilled=unfilled,
        ),
        second,
    ]


def _widest(budgets: Sequence[Budget]) -> Budget:
    """Each axis any of *budgets* names at its largest, lifted where one of them does not bind it."""
    held = {axis: [getattr(b, axis) for b in budgets] for axis in frozenset().union(*(b.named for b in budgets))}
    return Budget(**{axis: UNBOUNDED if None in each else max(each) for axis, each in held.items()})


def _listed(names: Sequence[str]) -> str:
    return " and ".join(filter(None, (", ".join(names[:-1]), names[-1])))


def _contrast_line(
    campaign_name: str, contrast: ArmContrast, named: Mapping[str, _Entry], record: ReadCampaign | None
) -> str:
    groups = [[named[run] for run in arm.replicates] for arm in (contrast.a, contrast.b)]
    a, b = (_called(group[0]) + (f" ({len(group)} draws)" if len(group) > 1 else "") for group in groups)
    if (lift := contrast.lift) is None:
        read = f"{b} over {a} reads on under two held-out rows, no verdict"
    else:
        verdict = LIFT_SIDE_INFO[lift.side].verdict
        if lift.family is not None and lift.family.n_tests > 1:
            verdict += f" once Holm-corrected across {lift.family.n_tests} pairs"
        read = f"{b} over {a} {lift.estimate.text} on {lift.estimate.n} held-out rows, {verdict}"
    members = [g.member for group in groups for g in group]
    controlled = contrast.guard.state is GuardState.CONTROLLED
    why = (
        "Controlled"
        if controlled
        else f"Not controlled: {_uncontrolled(members, record, contrast.guard.uncontrolled_on)}"
    )
    return f"{campaign_name}: {read}. {why}."
