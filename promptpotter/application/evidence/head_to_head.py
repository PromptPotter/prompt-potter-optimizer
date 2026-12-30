from collections.abc import Collection, Iterator, Mapping, Sequence
from enum import StrEnum
from functools import partial
from typing import Any, Literal, NamedTuple

from pydantic import Field

from promptpotter.application.bench.line import bench_rows, cycle_bench, line_passes, pair_on_bench
from promptpotter.application.command_reading import CampaignRoots, hands_read, roots_read
from promptpotter.application.datasets.loaders import version_of
from promptpotter.application.evidence.subjects import RootRead
from promptpotter.application.hierarchy_listing import campaign_status
from promptpotter.application.initialization.roots import root_name, stands_in
from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.application.scoring.paired import MemberRows, grade_measurands, in_family, read_arms
from promptpotter.application.session import drawn_bank
from promptpotter.domain.bench import BENCH_HEADLINE, BenchScore, BenchTrigger, bench_said
from promptpotter.domain.campaign import (
    BenchSet,
    Campaign,
    CampaignCycle,
    Compare,
    Purpose,
    RunSpec,
    bench_set_of,
    ceiling_meter,
    graded_apart,
    most_share,
    worked_seconds,
)
from promptpotter.domain.campaign_config import DeterminismClamp
from promptpotter.domain.cycle_index import RunStatus
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.cycle_state import LAUNCH_CLOCKS, LINE_SPEND
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.paired_reading import Measurand, MeasuredLift, ReadingState, ReadPair
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.said import Said
from promptpotter.domain.spend import MONEY_AXES, Budget
from promptpotter.domain.spend_rows import MeteredSpend
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.store.account_spend import spent_off_line
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.statistics import bh_adjusted
from promptpotter.shared.worded import Worded, Wording


class GuardState(StrEnum):
    """Whether the bench headlines a guard is taken over are one quantity."""

    CONTROLLED = "controlled"
    UNCONTROLLED = "uncontrolled"
    DIFFERS = "differs"


GUARD_STATE_INFO: Worded[GuardState, Wording] = Worded(
    {
        GuardState.CONTROLLED: Wording(
            "controlled",
            "One quantity, and origin or optimizer alone apart: every search was fenced in one campaign, on its ruler "
            "version, budget, defaults and optimizer models, its draws paired, with no operator's steer or act.",
        ),
        GuardState.UNCONTROLLED: Wording(
            "not controlled",
            "One quantity, so its verdict is served, but the searches ran apart on more than one origin or optimizer: "
            "a gap between two headlines is not that one's alone.",
        ),
        GuardState.DIFFERS: Wording(
            "differs", "Not one quantity: what graded these headlines differs, so no verdict is served."
        ),
    }
)
assert GUARD_STATE_INFO.keys() == set(GuardState)


class GuardDifference(StrEnum):
    """One thing two campaigns ran apart on. The first five made their headlines two quantities (`PairGuard.differs_on`:
    `campaign.py::graded_apart`'s fields, a pick's target models, then the origins' reading); the rest only searched
    apart, in the order `PairGuard.uncontrolled_on` serves them."""

    INSTRUMENT_ID = "instrument_id"
    BENCH_ROWS = "bench_rows"
    EVALUATOR_ID = "evaluator_id"
    MODELS = "models"
    ORIGIN_READING = "origin_reading"
    DATASET_HASH = "dataset_hash"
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
            "were measured by different instruments: another backend, agent or inner origin answered their cells"
        ),
        GuardDifference.BENCH_ROWS: "have different test sets: a question, or its right answer, is not in every one",
        GuardDifference.EVALUATOR_ID: "were graded by different evaluators",
        GuardDifference.MODELS: "ran different target models, from the start or in the prompt each elected",
        GuardDifference.ORIGIN_READING: (
            "share one bench set and read one origin apart beyond its own noise under one formula, so the backend or a "
            "judge moved between them, a change no stamp names"
        ),
        GuardDifference.DATASET_HASH: (
            "the searches drew on different rows, so one could learn from training questions another never had"
        ),
        GuardDifference.ORIGIN_AND_OPTIMIZER: "origin and optimizer both differ",
        GuardDifference.BENCH_ROWS_SEEN: "held-out rows were seen by the search whose candidate a root started from",
        GuardDifference.UNFENCED: (
            "a search not fenced in the campaign read against could read other searches' measurements"
        ),
        GuardDifference.RULER_VERSION: "the searches read different ruler versions, or one no record names",
        GuardDifference.BUDGET: (
            "the campaigns ran under different budgets, each less what its other branches spent, or determinism clamps"
        ),
        GuardDifference.BENCH_TRIGGER: "the campaigns graded their held-out rows at different moments",
        GuardDifference.HALT_AT_FITNESS: "the campaigns halt at different fitnesses",
        GuardDifference.DEFAULTS: (
            "the campaigns were declared over different code defaults, so a key neither set ran at different values"
        ),
        GuardDifference.OPTIMIZER_MODELS: (
            "the optimizers called different models, so a gap is the model's as much as the method's"
        ),
        GuardDifference.HUMAN_INTERVENED: (
            "a person went back, cut a candidate short or changed something in the middle of a campaign's line"
        ),
        GuardDifference.DRAWS_UNPAIRED: "the sides ran different draws, so a gap carries the noise between draws",
    }
)
assert GUARD_DIFFERENCE_INFO.keys() == set(GuardDifference)
assert set(BenchSet.model_fields) - {"origin"} <= {d.value for d in GuardDifference}


class OriginsRead(StrEnum):
    """How the origins of campaigns on one bench set read against each other: `unread` where one's bench pass read
    nothing, never `alike`."""

    ALIKE = "alike"
    APART = "apart"
    UNREAD = "unread"


_ORIGINS_UNREAD = (
    " Origins unread: two origins' bench passes here do not pair, so a backend or a judge that moved between them is "
    "unobserved."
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
        "difference), `alike`, or `unread` where any such pair does not read; null where no two share a bench set."
    )


class SeenRows(NamedTuple):
    """How many of a root's *of* held-out rows the search it started from saw, by content off both filed draws, or why
    that is unknown: their banks share no row, or its source's draw does not read."""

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
    """What one campaign ran that the guard compares: the guard's input, never served."""

    purpose: Purpose
    bench_set: BenchSet
    budget: Budget
    determinism: DeterminismClamp | None
    # `RunSpec.bench_defaults`; the optimizer's defaults are its treatment, apart by design.
    bench_defaults: dict[str, Any]
    optimizer_models: tuple[str, ...]
    # Each act that marks its live line hands-on, in words that name it.
    hands: tuple[str, ...]
    # The campaign its last membership line joined.
    campaign_name: str | None
    # The bank its search drew on, and which version of its dataset that is, where the dataset has had two.
    dataset_hash: str
    version: tuple[str, int] | None
    # Its test set: each row's question (`Sample.question_key`) by its key.
    test_questions: dict[str, str]
    # As declared, `None` where no layer named one; with `draw`, which measurement of its origin and treatment it is.
    run_seed: int | None
    draw: int | None
    bench_trigger: BenchTrigger
    halt_at_fitness: float | None
    # The two factors a comparison varies: the origin and treatment it reads as, its own or the root's it reads in
    # place of, whose seed and draw it holds.
    side: tuple[str, str]
    seen: tuple[SeenRows, ...]
    # What the target pipeline its headline grades runs, empty where that is unread: a pick may move a model.
    target_models: frozenset[str]

    @property
    def arm(self) -> tuple[str, ...]:
        """What its replicates share: its side, on one bank."""
        return *self.side, self.dataset_hash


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
        GuardDifference.DATASET_HASH: _apart([m.dataset_hash for m in members]),
        GuardDifference.ORIGIN_AND_OPTIMIZER: all(_apart(factor) for factor in zip(*draws, strict=True))
        and bool(draws),
        GuardDifference.BENCH_ROWS_SEEN: any(m.seen for m in members),
        GuardDifference.UNFENCED: record is not None and not all(map(record.fences, members)),
        GuardDifference.RULER_VERSION: None in versions or _apart(versions),
        GuardDifference.BUDGET: _apart(budgets) or _apart([m.determinism for m in members]),
        GuardDifference.BENCH_TRIGGER: _apart([m.bench_trigger for m in members]),
        GuardDifference.HALT_AT_FITNESS: _apart([m.halt_at_fitness for m in members]),
        GuardDifference.DEFAULTS: _apart(defaults),
        GuardDifference.OPTIMIZER_MODELS: _apart([m.optimizer_models for m in members]),
        GuardDifference.HUMAN_INTERVENED: any(m.hands for m in members),
        GuardDifference.DRAWS_UNPAIRED: _apart(list(draws.values())),
    }
    return [fact for fact, held in apart.items() if held]


def _unfenced(members: Sequence[GuardMember], record: ReadCampaign) -> str:
    n, of = sum(not record.fences(m) for m in members), len(members)
    if n < of:
        return f"{n} of {of} searches {'was' if n == 1 else 'were'} not fenced"
    return {1: "its search was not fenced", 2: "neither search was fenced"}.get(of, "no search was fenced")


def _versions(members: Sequence[GuardMember]) -> str:
    """The versions of one dataset *members* drew on, leading a sentence; empty where they drew on one."""
    held = sorted({m.version for m in members if m.version is not None})
    if len(held) < 2 or len({name for name, _ in held}) > 1:
        return ""
    return f"{' against '.join(f'version {version}' for _, version in held)}: "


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
    said = GUARD_DIFFERENCE_INFO[first]
    return f"{_versions(members)}{said}" if first is GuardDifference.DATASET_HASH else said


def pair_guard(
    members: Sequence[GuardMember], record: ReadCampaign | None, *, origins: OriginsRead | None
) -> PairGuard:
    differs_on = [GuardDifference(f) for f in graded_apart([m.bench_set for m in members])]
    picked = [m for m in members if m.target_models]
    if GuardDifference.MODELS not in differs_on and any(
        a.arm != b.arm and a.target_models != b.target_models for a, b in _pairs(picked)
    ):
        differs_on.append(GuardDifference.MODELS)
    if origins is OriginsRead.APART:
        differs_on.append(GuardDifference.ORIGIN_READING)
    uncontrolled_on = _searched_apart(members, record)
    if differs_on:
        state = GuardState.DIFFERS
        sentence = f"{GUARD_STATE_INFO[state].sentence} Differs on: {', '.join(d.value for d in differs_on)}."
        if GuardDifference.BENCH_ROWS in differs_on:
            asked = [m.test_questions for m in members]
            shared = set(asked[0]).intersection(*asked)
            n = len({question for held in asked for key, question in held.items() if key not in shared})
            apart = f"{_versions(members)}their test sets differ by {n} question{'s' * (n != 1)}."
            sentence += f" {apart.capitalize()}"
    elif members and record is not None and not uncontrolled_on:
        state = GuardState.CONTROLLED
        sentence = GUARD_STATE_INFO[state].sentence
    else:
        state = GuardState.UNCONTROLLED
        sentence = f"{GUARD_STATE_INFO[state].label}: {_uncontrolled(members, record, uncontrolled_on)}."
    if hands := "; ".join(dict.fromkeys(hand for m in members for hand in m.hands)):
        first = not differs_on and uncontrolled_on[0] is GuardDifference.HUMAN_INTERVENED
        sentence = f"{'' if first else f'{sentence} '}Not a controlled comparison: {hands}."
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
    spend_metered: MeteredSpend | None
    status: RunStatus
    elects_on: str | None = Field(
        description="The campaign part its electing round chose on, by name; null before one."
    )
    bench: BenchScore
    bench_said: Said = Field(description="SERVED: `bench` in words, read or why not.")
    calls: int | None
    worked_s: float | None


class ContrastArm(StrictModel):
    """One arm of the matrix: a treatment on an origin, and the campaigns that ran it — its replicates."""

    optimizer: str
    treatment_digest: str
    origin: str
    version: int | None = Field(description="Its dataset's, once that has two: an arm runs on one.")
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


class HeadToHead(StrictModel):
    """The campaigns' bench headlines side by side, and whether one bench set graded them all."""

    rows: list[HeadToHeadRow]
    guard: PairGuard
    headline: str = Field(description="The part every level and lift here reads, by name.")
    contrasts: list[ArmContrast] = Field(
        description="Every two bench-graded arms, oldest as `a`: an origin and a treatment on one set of rows."
    )
    verdict_line: Said
    notes: list[str]


class HeadToHeadEntry(NamedTuple):
    # Its evidence subject, by key.
    subject: str
    root: RootRead


class Grader(NamedTuple):
    evaluator: Evaluator
    record: ReadCampaign | None
    # The campaigns its evaluator grades, by address: every other campaign's subjects are unread.
    grades: frozenset[str]

    def regrades(self, runs: Sequence[str]) -> Said:
        """*runs*, by label, that a rewind under another formula left behind: this read's and their own page's part."""
        parts = dict.fromkeys((self.evaluator.part("fitness"), self.evaluator.part("composite")))
        reads = ", ".join(f"{part} = {self.evaluator.texts[part]}" for part in parts)
        return Said(
            key="regraded",
            tone="attention",
            label=f"{', '.join(runs)}: read here under {reads}, the formula its campaign runs under now.",
            sub="Its own page keeps the scores of the formula it ran under.",
        )


class _Entry(NamedTuple):
    row: HeadToHeadRow
    member: GuardMember
    walks: frozenset[str]
    selected: MemberRows | None
    sample_keys: list[str]
    origin: MemberRows | None
    windows: list[tuple[float, float]]
    # Its pick was elected on a part a formula of its campaign sets apart from the headline's.
    elected_apart: bool
    # The roots it reads in place of: the one it started from a candidate of, and that one's own.
    sources: tuple[str, ...]
    # The rows it drew, as slots in its bank: its search's, its test set and its demonstrations.
    drew: tuple[tuple[int, ...], ...]


def _read_against(roots: list[RootRead]) -> ReadCampaign | None:
    """The campaign most of *roots* stand in; a tie goes to the oldest's, so they are oldest first. Its declaration is
    its oldest root's that no other reads in place of."""
    standing = [
        (r.stores, line.campaign_name) for r in roots if (line := r.stores.campaigns.standing(r.campaign)) is not None
    ]
    if not standing:
        return None
    most = most_share([name for _, name in standing], standing[0][1])
    stores = next(stores for stores, name in standing if name == most)
    placed = stands_in(stores, most)
    oldest = next(r for r in stores.campaigns.roots(most).held.values() if r.campaign_id not in placed.values())
    return ReadCampaign(most, oldest.declaration.spec)


def comparison_grader(
    walk: CampaignWalk, campaigns: Mapping[str, RootRead], graded_by: RootRead | None
) -> Grader | None:
    """One evaluator grades a read, so its columns are one quantity: *graded_by*'s campaign's, else the one most of
    *campaigns* (by address) share. A campaign another evaluator grades is outside it, never a refusal of the read, and
    so is one whose own does not compile or whose optimizer is gone, which joins *walk*; ``None`` where none has one."""

    def own(root: RootRead) -> str:
        # The table reads each arm's evaluator and its installed optimizer's nodes, so one short of either is out here.
        _ = root.resolution.evaluator, root.resolution.optimizer
        return root.grading_id

    read = {address: walk.read(address, partial(own, root)) for address, root in campaigns.items()}
    oldest = sorted((at for at, grading in read.items() if grading), key=lambda at: campaigns[at].campaign.created_at)
    if not oldest:
        return None
    declared = campaigns[oldest[0]].declared_grading_id
    grading = own(graded_by) if graded_by else most_share([read[address] for address in oldest], declared)
    grades = [address for address in oldest if read[address] == grading]
    evaluator = (graded_by or campaigns[grades[0]]).resolution.evaluator
    return Grader(evaluator, _read_against([campaigns[address] for address in grades]), frozenset(grades))


def head_to_head(
    entries: list[HeadToHeadEntry], grader: Grader, walk: CampaignWalk, named: Collection[str]
) -> HeadToHead | None:
    """*entries* beside every other root of the campaign read against, oldest first: the reference-row tie reads that
    order. *walk* holds each campaign not read, *named* those a subject named, by address: one standing here withholds
    the verdict."""
    if not entries:
        return None
    evaluator, record = grader.evaluator, grader.record
    stores, asked = entries[0].root.stores, {e.root.campaign.campaign_id for e in entries}
    address = stores.campaigns.campaign_address
    roots = CampaignRoots({}, {}) if record is None else roots_read(stores, record.name)
    entries = [
        *entries,
        *(_root_entry(stores, one.root) for one in roots.standing.values() if one.root.campaign_id not in asked),
    ]
    entries.sort(key=lambda e: e.root.campaign.created_at)
    placed_at = [(address(e.root.campaign.campaign_id), e) for e in entries]
    read = [g for at, e in placed_at if (g := walk.read(at, partial(_read, e, evaluator, record)))]
    if not read:
        return None
    # A root whose candidate another here started from keeps its row, and that one reads in its place.
    replaced = {source for g in read for source in g.sources}
    graded = [g for g in read if g.row.bench.state is ReadingState.READ and g.row.campaign_id not in replaced]
    measured, doubled = _measured(graded)
    origins = _origins_read(graded, evaluator)

    def agreeing(g: _Entry) -> int:
        return sum(_guard([g, o], None, origins).state is not GuardState.DIFFERS for o in graded)

    reference = max(graded, key=agreeing, default=None) if record is None else None
    guard = _guard(graded, record, origins)
    counted, _ = _measured([g for g in read if g.row.campaign_id not in replaced])

    def stands_here(at: str) -> bool:
        if record is None:
            return at in named
        line = stores.commands.book().standing_root(Subject.parse_address(at))
        return line is not None and line.campaign_name == record.name

    # A root whose cells read and whose run does not is in *entries* and no walk.
    runless = (address(one.campaign_id) for one in roots.unread.values())
    placed = {address(source) for source in replaced}
    unread = [at for at in dict.fromkeys([*walk.unreadable, *runless]) if at not in placed and stands_here(at)]
    pending = [
        _called(g)
        for g in counted
        if g.row.bench.state is not ReadingState.READ
        and record is not None
        and record.fences(g.member)
        and not g.member.hands
    ]
    waited = list(dict.fromkeys([*pending, *_awaited(roots, counted)]))
    alike, absent = guard.state is not GuardState.DIFFERS, None
    if len(graded) < 2:
        unheld = [_called(g) for g in read if not g.row.bench.bench_size and g.row.campaign_id not in replaced]
        absent = f"No verdict: a head-to-head needs two campaigns with a graded bench set. {len(graded)} here."
        absent += f" No rows were held out of {', '.join(unheld)}." if unheld else ""
    elif alike and len({g.member.arm for g in measured}) < 2:
        absent = "No verdict: every graded root here is a draw of one search. Add a root that differs to compare."
    elif alike and unread:
        absent = f"No verdict: {', '.join(unread)} could not be read, so the graded rows are not the whole comparison."
    elif alike and waited:
        absent = (
            "No verdict yet: a root of this campaign has no bench headline, so the graded rows are not the whole "
            f"comparison. Ungraded: {', '.join(waited)}."
        )
    verdict = alike if absent is None else None
    everywhere = frozenset.intersection(*(g.walks for g in read))
    contrasts = _contrasts(measured, record, evaluator, origins)
    return HeadToHead(
        rows=[
            g.row.model_copy(
                update={
                    "guard": g.row.guard
                    if reference is None or g.row.bench.state is not ReadingState.READ
                    else _guard([g, reference], None, origins),
                    "swapped_in": sorted(g.walks - everywhere),
                }
            )
            for g in read
        ],
        guard=guard,
        headline=evaluator.graded_parts.part(BENCH_HEADLINE),
        contrasts=contrasts,
        # An unknown verdict warns like a refused one.
        verdict_line=Said(
            key="verdict",
            tone="success" if verdict else "warn",
            label="Bench head-to-head" + ("" if guard.campaign_name is None else f" {guard.campaign_name}"),
            sub=absent or guard.sentence,
        ),
        notes=_notes(
            verdict,
            guard,
            read,
            graded,
            doubled,
            sum(g.row.bench.state is not ReadingState.READ and _called(g) not in waited for g in read),
        ),
    )


def _root_entry(stores: Stores, root: Campaign) -> HeadToHeadEntry:
    return HeadToHeadEntry(Subject(root.campaign_id).key, RootRead(stores, root))


def _called(entry: _Entry) -> str:
    return entry.row.root_name or entry.row.campaign_id


def _awaited(roots: CampaignRoots, counted: Sequence[_Entry]) -> list[str]:
    """Each root a verdict over *counted* waits for: one that runs and no bench grades yet."""
    ungraded = {g.row.campaign_id for g in counted if g.row.bench.state is not ReadingState.READ}
    return [n for n, r in roots.standing.items() if r.in_flight and r.root.campaign_id in ungraded]


def _measured(read: Sequence[_Entry]) -> tuple[list[_Entry], list[tuple[_Entry, _Entry]]]:
    """*read*, oldest first, less each campaign alike another in arm, declared run seed, draw and the rows it drew, which
    is that one's measurement again; and each of those beside the one counted, the oldest graded, else the oldest."""
    first: dict[object, _Entry] = {}
    doubled = []
    for g in sorted(read, key=lambda g: g.row.bench.state is not ReadingState.READ):
        older = first.setdefault((g.member.arm, g.member.run_seed, g.member.draw, g.drew), g)
        if older is not g:
            doubled.append((g, older))
    again = {g.row.campaign_id for g, _ in doubled}
    return [g for g in read if g.row.campaign_id not in again], doubled


# Each pair of graded arms on one bench set, by campaign, and how their origins read against each other.
type _Origins = dict[frozenset[str], OriginsRead]


def _pairs[T](graded: Sequence[T]) -> Iterator[tuple[T, T]]:
    return ((a, b) for i, a in enumerate(graded) for b in graded[i + 1 :])


def _origins_read(graded: Sequence[_Entry], evaluator: Evaluator) -> _Origins:
    """Each pair on one bench set, its origins' bench passes read against each other under *evaluator*."""

    def paired(a: _Entry, b: _Entry) -> OriginsRead:
        if a.origin is None or b.origin is None:
            return OriginsRead.UNREAD
        pairing = pair_on_bench(a.origin, b.origin, evaluator, sample_keys=a.sample_keys)
        if not isinstance(pairing, ReadPair):
            return OriginsRead.UNREAD
        return OriginsRead.APART if pairing.headline.separated else OriginsRead.ALIKE

    return {
        frozenset((a.row.campaign_id, b.row.campaign_id)): paired(a, b)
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
    """Every row *source*'s draw left its search, a demonstration among them."""
    called, draw = root_name(stores, source), partial(drawn_partition, stores.campaigns, source.root_hop)
    # Its own walk: what else of *source* does not read says nothing of its draw.
    walk, of = CampaignWalk([], {}), len(drawn.bench_ids)
    if (theirs := walk.read(source.campaign_id, draw)) is None:
        return SeenRows(called, "unread", of)
    own = drawn_bank(stores, drawn)
    if theirs.dataset_hash not in stores.tenant_datasets.banks_sharing(frozenset(own.position_of)):
        return SeenRows(called, "another bank", of)
    asked = drawn_bank(stores, theirs).samples
    searched = {asked[slot].question_key for slot in theirs.bank_ids.difference(theirs.bench_ids)}
    rows = sum(own.samples[slot].question_key in searched for slot in drawn.bench_ids)
    return SeenRows(called, rows, len(drawn.bench_ids)) if rows else None


def _line_budget(stores: Stores, at: CampaignCycle, declared: Budget) -> Budget:
    """The budget *at*'s line ran under: its campaign's, less what the campaign's other branches spent of it."""
    campaigns, budget = stores.campaigns, declared.over(stores.campaigns.armed_budget(at))
    line, root = map(campaigns.cycle_dir, campaigns.line(at.hop)), campaigns.campaign_root_dir(at.campaign.campaign_id)
    spent = spent_off_line(stores.charges, root, line).metered(ceiling_meter(at.campaign.declaration.purpose)).at_bound
    capped = {axis: (getattr(budget, axis), getattr(spent, axis)) for axis in MONEY_AXES}
    left = {axis: max(cap - off, 0) for axis, (cap, off) in capped.items() if cap is not None and off}
    return budget.over(Budget(**left))


def _read(entry: HeadToHeadEntry, evaluator: Evaluator, record: ReadCampaign | None) -> _Entry:
    subject, root = entry
    stores, campaign, campaign_id = root.stores, root.campaign, root.campaign.campaign_id
    config, selected = root.resolution.cycle.config, root.resolution.optimizer
    at, hop, parts = root.live, root.live.hop, config.graded_parts
    passes = line_passes(stores, campaign)
    bench, drawn = cycle_bench(stores, at, grader=evaluator), drawn_partition(stores.campaigns, hop)
    bank = drawn_bank(stores, drawn)
    walked = stores.campaigns.standing_rounds(hop, moment=None)
    rounds, standing = walked.rounds, walked.standing
    origin_round = rounds.get(0)
    pick = None if standing is None else standing.selection
    electing = None if pick is None else rounds.get(pick.round)
    election = None if electing is None else electing.election
    # Live off the line's ledgers once a launch has ended: before one, nothing is banked to read.
    launches = stores.campaigns.read(campaign.root_hop, LAUNCH_CLOCKS)
    cost = stores.campaigns.spend(campaign.root_hop, LINE_SPEND) if launches else None
    windows = [
        (start, end)
        for run in launches
        if (start := epoch_seconds(run.started_at)) is not None and (end := epoch_seconds(run.finished_at)) is not None
    ]
    elected = pick if pick is not None and pick.round > 0 else None
    stands_on = (
        walked.at(elected.round).arms[elected.key].state.individual
        if elected is not None
        else None
        if origin_round is None
        else origin_round.origin.individual
    )
    joined = stores.campaigns.standing(campaign)
    called = campaign_id if joined is None else joined.name
    sources = _sources(stores, campaign, None if joined is None else joined.campaign_name)
    place = sources[-1] if sources else campaign
    declared = place.declaration.spec.config
    member = GuardMember(
        purpose=campaign.declaration.purpose,
        bench_set=bench_set_of(
            drawn,
            evaluator_id=root.grading_id,
            models={} if origin_round is None else origin_round.origin.individual.pipeline_params.models,
            origin=campaign.root_content_hash,
        ),
        budget=_line_budget(stores, at, config.optimization.budget),
        determinism=config.optimization.determinism,
        bench_defaults=campaign.declaration.spec.bench_defaults,
        optimizer_models=tuple(sorted({call.answered_by()[1] for call in selected.node_configs.values()})),
        hands=tuple(f"in {called}, {said.label}" for hand, said in next(hands_read(stores, hop)) if hand.marks),
        campaign_name=None if joined is None else joined.campaign_name,
        dataset_hash=drawn.dataset_hash,
        version=None
        if (version := version_of(stores, name := campaign.dataset_name, drawn.dataset_hash)) is None
        else (name, version),
        test_questions={(row := bank.samples[slot]).key: row.question_key for slot in drawn.bench_ids},
        run_seed=declared.run_seed,
        draw=place.draw,
        bench_trigger=config.bench_trigger,
        halt_at_fitness=config.optimization.halt_at_fitness,
        # `wish`, what counts after right answers, is the campaign's own, so no treatment digest holds it.
        side=(
            place.root_content_hash,
            " ".join([place.treatment.digest, *map(str, declared.model_dump(include={"wish"}).values())]),
        ),
        seen=tuple(seen for source in sources if (seen := _seen(stores, drawn, source)) is not None),
        target_models=frozenset() if stands_on is None else frozenset(stands_on.pipeline_params.models.values()),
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
            guard=pair_guard([member], record, origins=None),
            spend_metered=None
            if cost is None
            else MeteredSpend.of(cost.spend, ceiling_meter(campaign.declaration.purpose)),
            status=campaign_status(stores, campaign),
            elects_on=None if election is None else election.elects_on,
            bench=bench,
            bench_said=bench_said(bench, campaign_id),
            calls=None if cost is None else cost.calls,
            worked_s=worked_seconds(launches),
        ),
        member=member,
        walks=frozenset(selected.member_nodes),
        selected=None
        if passes is None or bench.selected is None
        else bench_rows(stores, hop, drawn, passes, bench.selected.arm.key, evaluator),
        sample_keys=[] if passes is None else passes.origin.sample_keys,
        origin=None if passes is None else bench_rows(stores, hop, drawn, passes, passes.origin.arm.key, evaluator),
        windows=windows,
        # A composite no formula lays reads `fitness`.
        elected_apart=election is not None
        and parts.fitness
        not in (on := election.elects_on, config.evaluator.get(on, parts.fitness if on == parts.composite else on)),
        sources=tuple(source.campaign_id for source in sources),
        drew=(tuple(drawn.search_ids), tuple(drawn.bench_ids), tuple(drawn.demo_ids)),
    )


def _contrasts(
    graded: list[_Entry], record: ReadCampaign | None, evaluator: Evaluator, origins: _Origins
) -> list[ArmContrast]:
    arms: dict[tuple[str, ...], list[_Entry]] = {}
    for g in graded:
        if g.selected is not None:
            arms.setdefault(g.member.arm, []).append(g)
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
        origin, treatment = (ran := group[0].member).side
        return ContrastArm(
            optimizer=group[0].row.optimizer,
            treatment_digest=treatment,
            origin=origin,
            version=None if ran.version is None else ran.version[1],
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
    elected_apart = [_called(g) for g in graded if g.elected_apart]
    concurrent = [_called(g) for g in read if any(_overlapped(g, o) for o in read if o is not g)]
    notes: list[str] = []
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
