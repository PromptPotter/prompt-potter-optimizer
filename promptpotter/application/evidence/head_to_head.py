from collections.abc import Iterator, Mapping, Sequence
from enum import StrEnum
from typing import NamedTuple

from pydantic import Field

from promptpotter.application.bench.line import bench_line, line_launches, line_passes, live_cycle_run, read_bench
from promptpotter.application.command_reading import RefusedArm, refused_arms
from promptpotter.application.datasets.authored import defaults_config
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.application.hierarchy_listing import campaign_status
from promptpotter.application.initialization.mint import stands_in
from promptpotter.application.jobs.launcher.admission import next_launch_budget
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, resolved
from promptpotter.application.scoring.paired import MemberRows, grade_measurands, in_family, read_arms
from promptpotter.domain.bench import BENCH_COLUMNS, BENCH_HEADLINE, BenchColumn, BenchScore, BenchTrigger, ReadBench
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
from promptpotter.domain.cycle_index import RunStatus
from promptpotter.domain.cycle_state import ARM_ACTS, LINE_SPEND, ORIGIN_PAIRINGS
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.paired_reading import Measurand, MeasuredLift, PairedReading, ReadingState, ReadPair
from promptpotter.domain.pipeline_params import CellIdentity
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.said import Said
from promptpotter.domain.spend import Budget
from promptpotter.domain.spend_rollup import MeteredSpend, SpendRollup
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import epoch_seconds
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
        GuardDifference.INSTRUMENT_ID: (
            "Different instruments measured the cells: another dataset, or another inner origin under it."
        ),
        GuardDifference.DATASET_HASH: "The banks hold different rows.",
        GuardDifference.SPLIT: "The banks were split differently.",
        GuardDifference.BENCH_ROWS: ("Different rows were held out, so the headlines are graded on different cells."),
        GuardDifference.EVALUATOR_ID: "Different evaluators graded the headlines.",
        GuardDifference.MODELS: "The target pipelines ran different models.",
        GuardDifference.ORIGIN_READING: (
            "Campaigns on one bench set read the same origin apart beyond its own noise under one "
            "formula, so the backend or a judge moved between them — a change no stamp names."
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
    campaign: str | None = Field(description="The campaign read against; `None` where no root here stands in one.")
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
    """How many of a root's *of* held-out rows the search it started from saw, off both filed draws: *rows* is null
    where their banks are two, which numbers no row alike."""

    by: str
    rows: int | None
    of: int

    def __str__(self) -> str:
        if self.rows is None:
            return f"{self.by}'s search ran on another bank, so how many held-out rows it saw is unknown"
        return f"{self.rows} of {self.of} held-out rows were seen by {self.by}'s search"


class GuardMember(FrozenModel):
    """What one campaign ran that the guard compares: the guard's input, never served; its row serves its
    `purpose` and `bench_set`."""

    purpose: Purpose
    # `None` where the line drew no partition: nothing is held out for it to be graded on.
    bench_set: BenchSet | None
    budget: Budget
    stopping: StoppingRule
    determinism: DeterminismClamp | None
    # `config_map.py::bench_defaults_pin`; the optimizer's defaults are its treatment, apart by design.
    bench_defaults_pin: str
    optimizer_models: tuple[str, ...]
    human_intervened: bool
    # The root's `ArmActRecord` acts, on any line: one with any is read as a human's.
    left_comparison: tuple[ArmAct, ...]
    # The campaign its last membership line joined.
    campaign: str | None = None
    # What its cells were graded under beside their bench set, as its mint drew them.
    cell_identity: CellIdentity = Field(default_factory=dict)
    treatment_digest: str = ""
    # As declared, `None` where no layer named one; with `draw`, which measurement of its origin and treatment it is.
    run_seed: int | None = None
    draw: int | None = None
    bench_trigger: BenchTrigger = "manual"
    halt_at_fitness: float | None = None
    # The origin and treatment of the root it reads in place of, whose seed and draw it then holds (`_place`).
    place: tuple[str, str] | None = None
    seen: tuple[SeenRows, ...] = ()

    @property
    def side(self) -> tuple[str | None, str]:
        """The two factors a comparison varies: its origin, and the treatment it ran, or its source's in whose place
        it reads."""
        if self.place is not None:
            return self.place
        return None if self.bench_set is None else self.bench_set.origin, self.treatment_digest


class ReadCampaign(NamedTuple):
    """The campaign a read is taken against: its name, and what its oldest standing root declares."""

    name: str
    declared: RunSpec

    def fences(self, member: GuardMember) -> bool:
        return isinstance(member.purpose, Compare) and member.campaign == self.name


def _apart(values: Sequence[object]) -> bool:
    return any(value != values[0] for value in values[1:])


def _searched_apart(members: Sequence[GuardMember], record: ReadCampaign | None, root: Root) -> list[GuardDifference]:
    """What *members* searched apart on, in the order served. A campaign's own budget and defaults bind its roots; with
    no campaign read against, nothing declared a fence."""
    versions = [m.purpose.ruler_version for m in members if isinstance(m.purpose, Compare)]
    budgets = [m.budget for m in members]
    pins = [m.bench_defaults_pin for m in members]
    if record is not None:
        budgets.append(defaults_config(root).optimization.budget.over(record.declared.budget))
        pins.append(record.declared.bench_defaults_pin)
    # A draw run twice is one measurement (`_measured`), so a side's draws are a set.
    draws: dict[tuple[str | None, str], set[tuple[int | None, int | None]]] = {}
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
        GuardDifference.DEFAULTS: _apart(pins),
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


def pair_guard(
    members: Sequence[GuardMember], record: ReadCampaign | None, *, origins: OriginsRead | None, root: Root
) -> PairGuard:
    differs_on = [
        GuardDifference(f)
        for f in graded_apart([(m.bench_set, m.cell_identity) for m in members if m.bench_set is not None])
    ]
    if origins is OriginsRead.APART:
        differs_on.append(GuardDifference.ORIGIN_READING)
    uncontrolled_on = _searched_apart(members, record, root)
    if differs_on:
        state = GuardState.DIFFERS
        sentence = f"{GUARD_STATE_INFO[state].sentence} Differs on: {', '.join(d.value for d in differs_on)}."
    elif members and record is not None and not uncontrolled_on:
        state = GuardState.CONTROLLED
        sentence = GUARD_STATE_INFO[state].sentence
    else:
        state = GuardState.UNCONTROLLED
        first = next(iter(uncontrolled_on), None)
        why = (
            "no campaign declared this comparison"
            if first is None
            else _unfenced(members, record)
            if first is GuardDifference.UNFENCED and record is not None
            else str(next(seen for m in members for seen in m.seen))
            if first is GuardDifference.BENCH_ROWS_SEEN
            else GUARD_DIFFERENCE_INFO[first]
        )
        sentence = f"{GUARD_STATE_INFO[state].label}: {why}."
    if left := sorted({act.value for m in members for act in m.left_comparison}):
        sentence += f" Left its comparison by: {', '.join(left)}."
    if origins is OriginsRead.UNREAD:
        sentence += _ORIGINS_UNREAD
    return PairGuard(
        sentence=sentence,
        campaign=None if record is None else record.name,
        state=state,
        differs_on=differs_on,
        uncontrolled_on=uncontrolled_on,
        origins=origins,
    )


VERDICT_ABSENT_INFO: Worded[ReadingState, str] = Worded(
    {
        ReadingState.UNDER_TWO_CELLS: ("No verdict: a head-to-head needs two campaigns with a graded bench set."),
        ReadingState.PENDING: (
            "No verdict yet: a declared arm of this head-to-head has no bench headline or minted no campaign, so "
            "the graded rows are not the comparison that was declared."
        ),
    }
)
assert VERDICT_ABSENT_INFO.keys() <= set(ReadingState)


class HeadToHeadRow(StrictModel):
    """One campaign's bench headline beside what it cost to reach."""

    subject: str
    campaign_id: str
    root_name: str | None = Field(description="What its campaign calls it; null where it stands in none.")
    optimizer: str
    swapped_in: list[str] = Field(description="Members this arm's optimizer walks and some other arm's does not.")
    purpose: Purpose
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
    spend: SpendRollup | None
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
        description="Their mean and t-test, SE clustered by row; `family.p_adjusted` is Holm's. Null under two rows."
    )
    q_value: float | None = Field(description="Benjamini-Hochberg's q over `lift.family`, never gating; null if none.")
    design_effect: float | None = Field(
        description="(clustered SE / the SE were every replicate pairing independent)²: how far a replicate-blind "
        "reading overstates the evidence."
    )


class HeadToHead(StrictModel):
    """The campaigns' bench headlines side by side, and whether one bench set graded them all."""

    rows: list[HeadToHeadRow]
    guard: PairGuard
    headline: BenchColumn
    verdict: bool | None = Field(description="Null where it gives none: `verdict_line` says why.")
    refused_arms: list[RefusedArm] = Field(
        description="Declared arms that minted no campaign, by key, each with the refusal its job ended on."
    )
    contrasts: list[ArmContrast] = Field(
        description="Every two bench-graded pairs of origin and treatment, oldest arm as `a`."
    )
    verdict_line: Said
    notes: list[str]


class HeadToHeadEntry(NamedTuple):
    reading: SubjectReading
    stores: Stores
    campaign_id: str


class Grader(NamedTuple):
    evaluator: Evaluator
    record: ReadCampaign | None
    # The campaigns its evaluator grades, by address: every other campaign's subjects are unread.
    grades: frozenset[str]


class _Entry(NamedTuple):
    row: HeadToHeadRow
    member: GuardMember
    walks: frozenset[str]
    origin: MemberRows | None
    selected: MemberRows | None
    sample_keys: list[str]
    # What its lines filed of its origin's bench pass over another campaign's, by that campaign and the evaluator.
    origin_pairings: dict[tuple[str, str], PairedReading]
    windows: list[tuple[float, float]]
    # The part its campaign's `graded_parts` gives the `fitness` role: the headline's.
    fitness_part: str
    # The roots it reads in place of: the one it started from a candidate of, and that one's own.
    sources: tuple[str, ...]


def _campaign_read(roots: list[tuple[Stores, Campaign]]) -> ReadCampaign | None:
    """The campaign most of *roots* stand in; a tie goes to the oldest's, so they are oldest first. Its declaration is
    its oldest root's that no other reads in place of."""
    standing = [
        (stores, line.campaign) for stores, root in roots if (line := stores.campaigns.standing(root)) is not None
    ]
    if not standing:
        return None
    names = [name for _, name in standing]
    most = max(dict.fromkeys(names), key=names.count)
    stores = next(stores for stores, name in standing if name == most)
    placed = stands_in(stores, most)
    oldest = next(r for r in stores.campaigns.roots(most).values() if r.campaign_id not in placed.values())
    return ReadCampaign(most, oldest.declaration.spec)


def comparison_grader(
    campaigns: Mapping[str, tuple[Stores, Campaign]], graded_by: tuple[Stores, Campaign] | None
) -> Grader:
    """One evaluator grades a read, so its columns are one quantity: *graded_by*'s campaign's, else the oldest's of
    *campaigns* (by address). A campaign another evaluator grades is outside it, never a refusal of the read."""
    evaluators = {address: resolved(stores, c.root_cycle).evaluator for address, (stores, c) in campaigns.items()}
    oldest = sorted(campaigns, key=lambda address: campaigns[address][1].created_at)
    evaluator = (
        evaluators[oldest[0]] if graded_by is None else resolved(graded_by[0], graded_by[1].root_cycle).evaluator
    )
    grades = [address for address in oldest if evaluators[address].id == evaluator.id]
    return Grader(evaluator, _campaign_read([campaigns[address] for address in grades]), frozenset(grades))


def head_to_head(entries: list[HeadToHeadEntry], grader: Grader) -> HeadToHead | None:
    """*entries* oldest first: the reference-row tie reads that order."""
    if not entries:
        return None
    evaluator, record, root = grader.evaluator, grader.record, entries[0].stores.root
    read = [_read(e, evaluator, record) for e in entries]
    # A root whose candidate another here started from keeps its row, and that one reads in its place.
    replaced = {source for g in read for source in g.sources}
    graded = [g for g in read if isinstance(g.row.bench, ReadBench) and g.row.campaign_id not in replaced]
    measured, doubled = _measured(graded)
    origins = _origins_read(graded, evaluator)
    reference = (
        max(graded, key=lambda g: sum(_agree(g, o, origins, root) for o in graded), default=None)
        if record is None
        else None
    )
    guard = _guard(graded, record, origins, root)
    ungraded_arms = [
        g.row.campaign_id
        for g in read
        if not isinstance(g.row.bench, ReadBench)
        and g.row.campaign_id not in replaced
        and record is not None
        and record.fences(g.member)
        and not g.member.left_comparison
    ]
    refused = [] if record is None else refused_arms(entries[0].stores, [record.name])
    verdict_absent = (
        ReadingState.UNDER_TWO_CELLS
        if len(graded) < 2
        else ReadingState.PENDING
        if (ungraded_arms or refused) and guard.state is not GuardState.DIFFERS
        else None
    )
    verdict = None if verdict_absent is not None else guard.state is not GuardState.DIFFERS
    everywhere = frozenset.intersection(*(g.walks for g in read))
    return HeadToHead(
        rows=[
            g.row.model_copy(
                update={
                    "guard": g.row.guard
                    if reference is None or not isinstance(g.row.bench, ReadBench)
                    else _guard([g, reference], None, origins, root),
                    "swapped_in": sorted(g.walks - everywhere),
                }
            )
            for g in read
        ],
        guard=guard,
        headline=BENCH_HEADLINE,
        verdict=verdict,
        refused_arms=refused,
        contrasts=_contrasts(measured, record, evaluator, origins, root),
        verdict_line=_verdict_line(guard, verdict_absent, len(graded), ungraded_arms, refused),
        notes=_notes(
            verdict,
            guard,
            sum(not isinstance(g.row.bench, ReadBench) for g in read) - len(ungraded_arms),
            [g.row.campaign_id for g in read if any(_overlapped(g, o) for o in read if o is not g)],
            uncontrolled=[g.row.campaign_id for g in read if g.row.guard.state is GuardState.UNCONTROLLED],
            doubled=[(_called(g), _called(older)) for g, older in doubled],
            elected_apart=[
                g.row.campaign_id for g in graded if g.row.elects_on is not None and g.row.elects_on != g.fitness_part
            ],
        ),
    )


def _called(entry: _Entry) -> str:
    return entry.row.root_name or entry.row.campaign_id


def _measured(graded: Sequence[_Entry]) -> tuple[list[_Entry], list[tuple[_Entry, _Entry]]]:
    """*graded*, oldest first, less each campaign alike an older one in origin, treatment, declared run seed and draw,
    which is that one's measurement again; and each of those beside the older."""
    first: dict[object, _Entry] = {}
    doubled = []
    for g in graded:
        older = first.setdefault((g.member.side, g.member.run_seed, g.member.draw), g)
        if older is not g:
            doubled.append((g, older))
    return list(first.values()), doubled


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


def _guard(graded: Sequence[_Entry], record: ReadCampaign | None, origins: _Origins, root: Root) -> PairGuard:
    """One apart pair makes the set differ; one unread pair leaves it unread, whatever the others read alike."""
    read = {origins.get(frozenset((a.row.campaign_id, b.row.campaign_id))) for a, b in _pairs(graded)}
    said = next((state for state in (OriginsRead.APART, OriginsRead.UNREAD, OriginsRead.ALIKE) if state in read), None)
    return pair_guard([g.member for g in graded], record, origins=said, root=root)


def _agree(a: _Entry, b: _Entry, origins: _Origins, root: Root) -> bool:
    """Unread origins differ on nothing read: the pair agrees as far as anything filed says."""
    return _guard([a, b], None, origins, root).state is not GuardState.DIFFERS


def _overlapped(a: _Entry, b: _Entry) -> bool:
    return any(sa < eb and sb < ea for sa, ea in a.windows for sb, eb in b.windows)


def _sources(stores: Stores, root: Campaign, campaign: str | None) -> list[Campaign]:
    """The roots of *campaign* that *root* reads in place of, nearest first."""
    placed = {} if campaign is None else stands_in(stores, campaign)
    sources: list[Campaign] = []
    at = root.campaign_id
    while (at := placed.get(at, "")) != "":
        sources.append(stores.campaigns.campaign(at))
    return sources


def _seen(stores: Stores, drawn: PartitionRecord, source: Campaign) -> SeenRows | None:
    """Every row *source*'s draw left its search, a demonstration and a validation row among them."""
    joined, theirs = stores.campaigns.standing(source), drawn_partition(stores.campaigns, source.root_hop)
    called = source.campaign_id if joined is None else joined.name
    if theirs.dataset_hash != drawn.dataset_hash:
        return SeenRows(called, None, len(drawn.bench_ids))
    rows = len(set(drawn.bench_ids) & (theirs.bank_ids - set(theirs.bench_ids)))
    return SeenRows(called, rows, len(drawn.bench_ids)) if rows else None


def _read(entry: HeadToHeadEntry, evaluator: Evaluator, record: ReadCampaign | None) -> _Entry:
    reading, stores, campaign_id = entry
    campaign = stores.campaigns.campaign(campaign_id)
    config = cycle_config(stores, campaign.root_cycle).config
    at = CampaignCycle(campaign, stores.campaigns.live_cycle(campaign.root_hop).cycle_id)
    hop = at.hop
    selected = select_optimizer(config.optimization, stores.root)
    passes = line_passes(stores, campaign)
    run = live_cycle_run(stores, hop)
    line, bench, (origin_pass, selected_pass) = read_bench(
        stores, passes, evaluator, line=bench_line(stores, at, config, run=run)
    )
    drawn = line.drawn
    rounds = stores.campaigns.standing_rounds(hop, moment=None).rounds
    origin_round = rounds.get(0)
    electing = None if (pick := run.selection) is None else rounds.get(pick.round)
    election = None if electing is None else electing.election
    # Live off the line's ledgers once a launch has ended: before one, nothing is banked to read.
    launches = line_launches(stores, campaign)
    cost = stores.campaigns.spend(campaign.root_hop, LINE_SPEND) if launches else None
    spend = None if cost is None else cost.spend
    windows = [
        (start, end)
        for run in launches
        if (start := epoch_seconds(run.started_at)) is not None and (end := epoch_seconds(run.finished_at)) is not None
    ]
    left: list[ArmAct] = stores.campaigns.read(hop, ARM_ACTS)
    joined = stores.campaigns.standing(campaign)
    sources = _sources(stores, campaign, None if joined is None else joined.campaign)
    place = sources[-1] if sources else campaign
    member = GuardMember(
        purpose=campaign.declaration.purpose,
        bench_set=bench_set_of(
            dataset_hash=drawn.dataset_hash,
            split=drawn.split,
            bench_rows=drawn.bench_rows,
            evaluator_id=evaluator.id,
            instrument_id=drawn.instrument_id,
            origin_params=None if origin_round is None else origin_round.origin.individual.pipeline_params,
            origin=campaign.root_content_hash,
        ),
        budget=next_launch_budget(config, stores=stores, at=at),
        stopping=config.optimization.stopping,
        determinism=config.optimization.determinism,
        bench_defaults_pin=campaign.declaration.spec.bench_defaults_pin,
        optimizer_models=tuple(sorted({selected.model(node) for node in selected.llm_nodes})),
        human_intervened=reading.human_intervened,
        left_comparison=tuple(left),
        campaign=None if joined is None else joined.campaign,
        cell_identity=drawn.cell_identity,
        treatment_digest=campaign.treatment.digest,
        run_seed=place.declaration.spec.run_seed,
        draw=place.draw,
        bench_trigger=config.bench_trigger,
        halt_at_fitness=config.optimization.halt_at_fitness,
        place=(place.root_content_hash, place.treatment.digest) if sources else None,
        seen=tuple(seen for source in sources if (seen := _seen(stores, drawn, source)) is not None),
    )
    return _Entry(
        row=HeadToHeadRow(
            subject=reading.key,
            campaign_id=campaign_id,
            root_name=None if joined is None else joined.name,
            optimizer=config.optimization.optimizer,
            # Set once every arm is read: what an arm was swapped in for is a fact of the set.
            swapped_in=[],
            purpose=member.purpose,
            bench_set=member.bench_set,
            guard=pair_guard([member], record, origins=None, root=stores.root),
            treatment_digest=member.treatment_digest,
            spend_metered=None
            if spend is None
            else MeteredSpend.of(spend, ceiling_meter(campaign.declaration.purpose)),
            status=campaign_status(stores, campaign),
            elects_on=None if election is None else election.elects_on,
            bench=bench,
            spend=spend,
            calls=None if cost is None else cost.calls,
            worked_s=worked_seconds(launches),
            rounds=run.rounds_closed,
        ),
        member=member,
        walks=frozenset(selected.member_nodes),
        origin=origin_pass,
        selected=selected_pass,
        sample_keys=[] if passes is None else passes.origin.sample_keys,
        origin_pairings=stores.campaigns.read(hop, ORIGIN_PAIRINGS),
        windows=windows,
        fitness_part=config.graded_parts.fitness,
        sources=tuple(source.campaign_id for source in sources),
    )


def _contrasts(
    graded: list[_Entry], record: ReadCampaign | None, evaluator: Evaluator, origins: _Origins, root: Root
) -> list[ArmContrast]:
    arms: dict[tuple[str | None, str], list[_Entry]] = {}
    for g in graded:
        if g.selected is not None:
            arms.setdefault(g.member.side, []).append(g)
    headline = next(m for m in grade_measurands(evaluator) if m.key == BENCH_COLUMNS[BENCH_HEADLINE].role)
    read = [_contrast(a, b, headline, _guard([*a, *b], record, origins, root)) for a, b in _pairs(list(arms.values()))]
    # decisions.md § 0009: a controlled and an uncontrolled reading never share a family; one that differs is in none.
    for state in (GuardState.CONTROLLED, GuardState.UNCONTROLLED):
        at = [i for i, c in enumerate(read) if c.guard.state is state]
        lifts = in_family(
            [read[i].lift for i in at],
            record.name if record is not None and state is GuardState.CONTROLLED else "bench",
        )
        q_values = iter(bh_adjusted([lift.p_value for lift in lifts if lift is not None]))
        for i, lift in zip(at, lifts, strict=True):
            read[i] = read[i].model_copy(update={"lift": lift, "q_value": None if lift is None else next(q_values)})
    return read


def _contrast(a: list[_Entry], b: list[_Entry], headline: Measurand, guard: PairGuard) -> ArmContrast:
    def arm(group: list[_Entry]) -> ContrastArm:
        bench = group[0].row.bench_set
        assert bench is not None, "a graded campaign drew the rows its bench is read on"
        return ContrastArm(
            optimizer=group[0].row.optimizer,
            treatment_digest=group[0].member.side[1],
            origin=group[0].member.side[0] or bench.origin,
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


def _verdict_line(
    guard: PairGuard, absent: ReadingState | None, n_graded: int, ungraded_arms: list[str], refused: list[RefusedArm]
) -> Said:
    """Its title names the head-to-head; an unknown verdict warns like a refused one."""
    counted = [f"Ungraded: {', '.join(ungraded_arms)}."] if ungraded_arms else []
    if refused:
        counted.append(f"Refused: {', '.join(f'arm {arm.arm_key} ({arm.refusal.code})' for arm in refused)}.")
    sentence = (
        guard.sentence
        if absent is None
        else f"{VERDICT_ABSENT_INFO[absent]} {n_graded} here."
        if absent is not ReadingState.PENDING
        else " ".join([VERDICT_ABSENT_INFO[absent], *counted])
    )
    held = absent is None and guard.state is not GuardState.DIFFERS
    named = "" if guard.campaign is None else f" {guard.campaign}"
    return Said(key="verdict", tone="success" if held else "warn", label=f"Bench head-to-head{named}", sub=sentence)


def _notes(
    verdict: bool | None,
    guard: PairGuard,
    n_outside: int,
    concurrent: list[str],
    *,
    uncontrolled: list[str],
    doubled: list[tuple[str, str]],
    elected_apart: list[str],
) -> list[str]:
    notes = []
    if guard.campaign is not None:
        notes.append(f"Read against campaign {guard.campaign}'s declared bench set and budget.")
    if guard.campaign is not None and uncontrolled:
        notes.append(
            f"NOT CONTROLLED: {', '.join(uncontrolled)}. Each one's guard names what it ran apart from campaign "
            f"{guard.campaign}'s declaration."
        )
    if verdict is True:
        notes.append("Every contrast below is read on the same rows.")
    if verdict is False:
        notes.append(
            "A row off the declared or most shared bench set is marked, and a contrast across two "
            "is read and labelled, outside the correction."
        )
    notes += [f"{again}: same draw as {older}: no second measurement." for again, older in doubled]
    if elected_apart:
        notes.append(
            f"{', '.join(elected_apart)} elected its pick on another column than the bench's {BENCH_HEADLINE}: quote "
            f"each election on its `election.reads_on`, every contrast on {BENCH_HEADLINE}."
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
