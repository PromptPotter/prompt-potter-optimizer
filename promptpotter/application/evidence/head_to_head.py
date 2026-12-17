from collections.abc import Callable, Collection, Iterator, Mapping, Sequence
from enum import StrEnum
from typing import NamedTuple

from pydantic import Field

from promptpotter.application.bench.line import bench_line, line_launches, line_passes, live_cycle_run, read_bench
from promptpotter.application.command_reading import RefusedArm, refused_arms
from promptpotter.application.datasets.authored import defaults_config
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.application.hierarchy_listing import campaign_status
from promptpotter.application.jobs.launcher.admission import next_launch_budget
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import cycle_config, resolved
from promptpotter.application.scoring.paired import MemberRows, grade_measurands, in_family, read_arms
from promptpotter.domain.arm_reading import DisplayMetric
from promptpotter.domain.bench import BENCH_COLUMNS, BENCH_HEADLINE, BenchColumn, BenchScore, ReadBench
from promptpotter.domain.campaign import (
    BenchSet,
    Campaign,
    CampaignCycle,
    Compare,
    DeterminismClamp,
    Group,
    Purpose,
    StoppingRule,
    bench_set_of,
    ceiling_meter,
    worked_seconds,
)
from promptpotter.domain.cycle_index import RunStatus
from promptpotter.domain.cycle_state import ARM_ACTS, LINE_SPEND, ORIGIN_PAIRINGS
from promptpotter.domain.paired_reading import Measurand, MeasuredLift, PairedReading, ReadingState, ReadPair
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.said import Said
from promptpotter.domain.scoring import Scorer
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
            "One quantity, as declared: every campaign is an arm of one head-to-head, on its bank, split, held-out "
            "rows, scorer, target model, origin and budget, with one optimizer model set and no operator's steer.",
        ),
        GuardState.UNCONTROLLED: GuardStateInfo(
            "not controlled",
            "One quantity, undeclared: nothing read here differs, and a campaign that is no arm of a "
            "head-to-head, or an arm a launch act ran off it, could read other campaigns' "
            "measurements, take an operator's steer or re-run its own rounds.",
        ),
        GuardState.DIFFERS: GuardStateInfo(
            "differs",
            "Not one quantity: what graded or bounded these headlines differs, so a gap between two "
            "is not the optimizer's alone.",
        ),
    }
)
assert GUARD_STATE_INFO.keys() == set(GuardState)


class GuardDifference(StrEnum):
    """One thing two bench headlines can differ on. The first seven are ``BenchSet``'s fields."""

    INSTRUMENT_ID = "instrument_id"
    DATASET_HASH = "dataset_hash"
    SPLIT = "split"
    BENCH_ROWS = "bench_rows"
    SCORER_ID = "scorer_id"
    MODELS = "models"
    ORIGIN = "origin"
    BUDGET = "budget"
    DEFAULTS = "defaults"
    OPTIMIZER_MODELS = "optimizer_models"
    HUMAN_INTERVENED = "human_intervened"
    ORIGIN_READING = "origin_reading"


GUARD_DIFFERENCE_INFO: Worded[GuardDifference, str] = Worded(
    {
        GuardDifference.INSTRUMENT_ID: (
            "Different instruments measured the cells: another dataset, or another inner origin under it."
        ),
        GuardDifference.DATASET_HASH: "The banks hold different rows.",
        GuardDifference.SPLIT: "The banks were split differently.",
        GuardDifference.BENCH_ROWS: ("Different rows were held out, so the headlines are graded on different cells."),
        GuardDifference.SCORER_ID: "Different scorers graded the headlines.",
        GuardDifference.MODELS: "The target pipelines ran different models.",
        GuardDifference.ORIGIN: "The campaigns started from different origins.",
        GuardDifference.BUDGET: ("The campaigns declared different budgets, stopping rules or determinism clamps."),
        GuardDifference.DEFAULTS: (
            "The campaigns were declared over different code defaults, so a key neither set ran at different values."
        ),
        GuardDifference.OPTIMIZER_MODELS: (
            "The optimizers called different models, so a gap between two headlines is the model's "
            "as much as the method's."
        ),
        GuardDifference.HUMAN_INTERVENED: (
            "An operator steered, skipped or model-overrode a cycle on a campaign's line."
        ),
        GuardDifference.ORIGIN_READING: (
            "Campaigns on one bench set read the same origin apart beyond its own noise under one "
            "formula, so the backend or a judge moved between them — a change no stamp names."
        ),
    }
)
assert GUARD_DIFFERENCE_INFO.keys() == set(GuardDifference)
assert set(BenchSet.model_fields) <= {d.value for d in GuardDifference}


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
    head_to_head_id: str | None = Field(
        description="The declared head-to-head read against; `None` where no campaign is an arm of one."
    )
    state: GuardState = Field(
        description="`differs` on any difference; else `controlled` where every campaign is an arm of that head-to-head."
    )
    differs_on: list[GuardDifference]
    origins: OriginsRead | None = Field(
        description="Its campaigns' origins on one bench set, read against each other: `apart` beyond noise (a "
        "difference), `alike`, or `unread` where any such pair filed no reading; null where no two share a bench set."
    )


class GuardMember(FrozenModel):
    """What one campaign ran that the guard compares: its row serves it whole."""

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
    # The campaign's `ArmActRecord` acts, on any line: an arm with any stands outside its head-to-head.
    left_comparison: tuple[ArmAct, ...]


def _joins(member: GuardMember, record: Group) -> bool:
    purpose = member.purpose
    return (
        isinstance(purpose, Compare) and purpose.arm.head_to_head_id == record.group_id and not member.left_comparison
    )


def _apart(values: Sequence[object]) -> bool:
    return any(value != values[0] for value in values[1:])


def pair_guard(
    members: Sequence[GuardMember], record: Group | None, *, origins: OriginsRead | None, root: Root
) -> PairGuard:
    bench_sets = [m.bench_set for m in members if m.bench_set is not None]
    budgets = [(m.budget, m.stopping, m.determinism) for m in members]
    # The mint refused an arm off its record's stopping or clamp; only its budget moves after it.
    standing = defaults_config(root).optimization.budget
    off_record = record is not None and any(m.budget != standing.over(record.shared.budget) for m in members)
    differs_on = [GuardDifference(f) for f in BenchSet.model_fields if _apart([getattr(b, f) for b in bench_sets])]
    if _apart(budgets) or off_record:
        differs_on.append(GuardDifference.BUDGET)
    pins = [m.bench_defaults_pin for m in members]
    if _apart(pins) or not (record is None or all(p == record.shared.bench_defaults_pin for p in pins)):
        differs_on.append(GuardDifference.DEFAULTS)
    if len({m.optimizer_models for m in members}) > 1:
        differs_on.append(GuardDifference.OPTIMIZER_MODELS)
    if any(m.human_intervened for m in members):
        differs_on.append(GuardDifference.HUMAN_INTERVENED)
    if origins is OriginsRead.APART:
        differs_on.append(GuardDifference.ORIGIN_READING)
    if differs_on:
        state = GuardState.DIFFERS
    elif bool(members) and record is not None and all(_joins(m, record) for m in members):
        state = GuardState.CONTROLLED
    else:
        state = GuardState.UNCONTROLLED
    sentence = GUARD_STATE_INFO[state].sentence
    if differs_on:
        sentence += f" Differs on: {', '.join(d.value for d in differs_on)}."
    if left := sorted({act.value for m in members for act in m.left_comparison}):
        sentence += f" Left its comparison by: {', '.join(left)}."
    if origins is OriginsRead.UNREAD:
        sentence += _ORIGINS_UNREAD
    return PairGuard(
        sentence=sentence,
        head_to_head_id=None if record is None else record.group_id,
        state=state,
        differs_on=differs_on,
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
    optimizer: str
    swapped_in: list[str] = Field(description="Members this arm's optimizer walks and some other arm's does not.")
    member: GuardMember
    guard: PairGuard
    treatment_digest: str
    spend_metered: MeteredSpend | None
    status: RunStatus
    elects_on: DisplayMetric | None = Field(description="The column its electing round chose on; null before one.")
    bench: BenchScore
    spend: SpendRollup | None
    calls: int | None
    worked_s: float | None
    rounds: int
    incurred_usd_ratio: float | None
    optimizer_incurred_usd_ratio: float | None
    worked_ratio: float | None


class ContrastArm(StrictModel):
    """One arm of the matrix: a treatment, and the campaigns that ran it — its replicates."""

    optimizer: str
    treatment_digest: str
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
    se_clustered: float | None
    se_naive: float | None = Field(
        description="The SE were every replicate pairing independent: what clustering fixes."
    )
    design_effect: float | None = Field(
        description="(`se_clustered` / `se_naive`)²: how far a replicate-blind reading overstates the evidence."
    )


class HeadToHead(StrictModel):
    """The campaigns' bench headlines side by side, and whether one bench set graded them all."""

    rows: list[HeadToHeadRow]
    covers_selection: bool
    guard: PairGuard
    headline: BenchColumn
    verdict: bool | None = Field(description="Null where it gives none: `verdict_line` says why.")
    refused_arms: list[RefusedArm] = Field(
        description="Declared arms that minted no campaign, by key, each with the refusal its job ended on."
    )
    contrasts: list[ArmContrast] = Field(description="Every two bench-graded treatments, oldest arm as `a`.")
    ratio_reference: str | None
    verdict_line: Said
    notes: list[str]


class HeadToHeadEntry(NamedTuple):
    reading: SubjectReading
    stores: Stores
    campaign_id: str


class Grader(NamedTuple):
    scorer: Scorer
    record: Group | None
    # The campaigns its scorer grades, by address: every other campaign's subjects are unread.
    grades: frozenset[str]


class _Entry(NamedTuple):
    row: HeadToHeadRow
    walks: frozenset[str]
    origin: MemberRows | None
    selected: MemberRows | None
    sample_keys: list[str]
    # What its lines filed of its origin's bench pass over another campaign's, by that campaign and the scorer.
    origin_pairings: dict[tuple[str, str], PairedReading]
    windows: list[tuple[float, float]]


def _declared(campaigns: list[tuple[Stores, Campaign]]) -> Group | None:
    """The record most arms name; a tie goes to the oldest arm's, so *campaigns* is oldest first."""
    named = [(s, p.arm.head_to_head_id) for s, c in campaigns if isinstance(p := c.declaration.purpose, Compare)]
    if not named:
        return None
    ids = [h2h_id for _, h2h_id in named]
    h2h_id = max(dict.fromkeys(ids), key=ids.count)
    stores = next(s for s, named_id in named if named_id == h2h_id)
    return stores.campaigns.load_group(h2h_id)


def comparison_grader(
    campaigns: Mapping[str, tuple[Stores, Campaign]], graded_by: tuple[Stores, Campaign] | None
) -> Grader:
    """One scorer grades a read, so its columns are one quantity: *graded_by*'s campaign's, else the oldest's of
    *campaigns* (by address). A campaign another scorer grades is outside it, never a refusal of the read."""
    scorers = {address: resolved(stores, c.root_cycle).scorer for address, (stores, c) in campaigns.items()}
    oldest = sorted(campaigns, key=lambda address: campaigns[address][1].created_at)
    scorer = scorers[oldest[0]] if graded_by is None else resolved(graded_by[0], graded_by[1].root_cycle).scorer
    grades = [address for address in oldest if scorers[address].id == scorer.id]
    return Grader(scorer, _declared([campaigns[address] for address in grades]), frozenset(grades))


def head_to_head(entries: list[HeadToHeadEntry], grader: Grader, asked: Collection[str]) -> HeadToHead | None:
    """*entries* oldest first: the ratio reference and the reference-row tie both read that order."""
    if not entries:
        return None
    scorer, record, root = grader.scorer, grader.record, entries[0].stores.root
    read = [_read(e, scorer, record) for e in entries]
    base = next((g.row for g in read if g.row.spend is not None and g.row.worked_s is not None), None)
    graded = [g for g in read if isinstance(g.row.bench, ReadBench)]
    origins = _origins_read(graded, scorer)
    reference = (
        max(graded, key=lambda g: sum(_agree(g, o, origins, root) for o in graded), default=None)
        if record is None
        else None
    )
    guard = _guard(graded, record, origins, root)
    ungraded_arms = [
        g.row.campaign_id
        for g in read
        if not isinstance(g.row.bench, ReadBench) and record is not None and _joins(g.row.member, record)
    ]
    refused = [] if record is None else refused_arms(entries[0].stores, [record.group_id])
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
                    **_ratios(g.row, base),
                }
            )
            for g in read
        ],
        covers_selection=set(asked) <= {g.row.subject for g in read},
        guard=guard,
        headline=BENCH_HEADLINE,
        verdict=verdict,
        refused_arms=refused,
        contrasts=_contrasts(graded, record, scorer, origins, root),
        ratio_reference=None if base is None else base.campaign_id,
        verdict_line=_verdict_line(guard, verdict_absent, len(graded), ungraded_arms, refused),
        notes=_notes(
            verdict,
            guard,
            len(read) - len(graded) - len(ungraded_arms),
            [g.row.campaign_id for g in read if any(_overlapped(g, o) for o in read if o is not g)],
            uncontrolled=[g.row.campaign_id for g in read if g.row.guard.state is GuardState.UNCONTROLLED],
            elected_apart=[
                g.row.campaign_id for g in graded if g.row.elects_on is not None and g.row.elects_on != BENCH_HEADLINE
            ],
        ),
    )


# Each pair of graded arms on one bench set, by campaign, and how their origins read against each other.
type _Origins = dict[frozenset[str], OriginsRead]


def _pairs[T](graded: Sequence[T]) -> Iterator[tuple[T, T]]:
    return ((a, b) for i, a in enumerate(graded) for b in graded[i + 1 :])


def _origins_read(graded: Sequence[_Entry], scorer: Scorer) -> _Origins:
    """Each pair on one bench set off the pairing either line filed under *scorer*: no bench is paired here. Apart
    where a filed reading separates them, alike where one was read and none does, unread where none was read."""

    def filed(a: _Entry, b: _Entry) -> OriginsRead:
        held = (
            a.origin_pairings.get((b.row.campaign_id, scorer.id)),
            b.origin_pairings.get((a.row.campaign_id, scorer.id)),
        )
        if not (read := [pairing for pairing in held if isinstance(pairing, ReadPair)]):
            return OriginsRead.UNREAD
        return OriginsRead.APART if any(pairing.headline.separated for pairing in read) else OriginsRead.ALIKE

    return {
        frozenset((a.row.campaign_id, b.row.campaign_id)): filed(a, b)
        for a, b in _pairs(graded)
        if a.row.member.bench_set == b.row.member.bench_set
    }


def _guard(graded: Sequence[_Entry], record: Group | None, origins: _Origins, root: Root) -> PairGuard:
    """One apart pair makes the set differ; one unread pair leaves it unread, whatever the others read alike."""
    read = {origins.get(frozenset((a.row.campaign_id, b.row.campaign_id))) for a, b in _pairs(graded)}
    said = next((state for state in (OriginsRead.APART, OriginsRead.UNREAD, OriginsRead.ALIKE) if state in read), None)
    return pair_guard([g.row.member for g in graded], record, origins=said, root=root)


def _agree(a: _Entry, b: _Entry, origins: _Origins, root: Root) -> bool:
    """Unread origins differ on nothing read: the pair agrees as far as anything filed says."""
    return _guard([a, b], None, origins, root).state is not GuardState.DIFFERS


def _ratios(row: HeadToHeadRow, base: HeadToHeadRow | None) -> dict[str, float | None]:
    def over(fact: Callable[[HeadToHeadRow], float | None]) -> float | None:
        value, of_base = fact(row), None if base is None else fact(base)
        return None if value is None or of_base is None or of_base <= 0.0 else value / of_base

    return {
        "incurred_usd_ratio": over(lambda r: None if r.spend is None else r.spend.total_incurred_usd),
        "optimizer_incurred_usd_ratio": over(
            lambda r: None if r.spend is None else r.spend.by_kind["optimizer"].incurred_usd
        ),
        "worked_ratio": over(lambda r: r.worked_s),
    }


def _overlapped(a: _Entry, b: _Entry) -> bool:
    return any(sa < eb and sb < ea for sa, ea in a.windows for sb, eb in b.windows)


def _read(entry: HeadToHeadEntry, scorer: Scorer, record: Group | None) -> _Entry:
    reading, stores, campaign_id = entry
    campaign = stores.campaigns.campaign(campaign_id)
    config = cycle_config(stores, campaign.root_cycle).config
    at = CampaignCycle(campaign, stores.campaigns.live_cycle(campaign.root_hop).cycle_id)
    hop = at.hop
    selected = select_optimizer(config.optimization, stores.root)
    passes = line_passes(stores, campaign)
    run = live_cycle_run(stores, hop)
    line, bench, (origin_pass, selected_pass) = read_bench(
        stores, passes, scorer, line=bench_line(stores, at, config, run=run)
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
    member = GuardMember(
        purpose=campaign.declaration.purpose,
        bench_set=bench_set_of(
            dataset_hash=drawn.dataset_hash,
            split=drawn.split,
            bench_rows=drawn.bench_rows,
            scorer_id=scorer.id,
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
    )
    return _Entry(
        row=HeadToHeadRow(
            subject=reading.key,
            campaign_id=campaign_id,
            optimizer=config.optimization.optimizer,
            # Set once every arm is read: what an arm was swapped in for is a fact of the set.
            swapped_in=[],
            member=member,
            guard=pair_guard([member], record, origins=None, root=stores.root),
            treatment_digest=campaign.treatment.digest,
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
            incurred_usd_ratio=None,
            optimizer_incurred_usd_ratio=None,
            worked_ratio=None,
        ),
        walks=frozenset(selected.member_nodes),
        origin=origin_pass,
        selected=selected_pass,
        sample_keys=[] if passes is None else passes.origin.sample_keys,
        origin_pairings=stores.campaigns.read(hop, ORIGIN_PAIRINGS),
        windows=windows,
    )


def _contrasts(
    graded: list[_Entry], record: Group | None, scorer: Scorer, origins: _Origins, root: Root
) -> list[ArmContrast]:
    arms: dict[str, list[_Entry]] = {}
    for g in graded:
        if g.selected is not None:
            arms.setdefault(g.row.treatment_digest, []).append(g)
    headline = next(m for m in grade_measurands(scorer) if m.key == BENCH_COLUMNS[BENCH_HEADLINE].grade)
    read = [_contrast(a, b, headline, _guard([*a, *b], record, origins, root)) for a, b in _pairs(list(arms.values()))]
    # decisions.md § 0009: a controlled and an uncontrolled reading never share a family; one that differs is in none.
    for state in (GuardState.CONTROLLED, GuardState.UNCONTROLLED):
        at = [i for i, c in enumerate(read) if c.guard.state is state]
        lifts = in_family(
            [read[i].lift for i in at],
            record.group_id if record is not None and state is GuardState.CONTROLLED else "bench",
        )
        q_values = iter(bh_adjusted([lift.p_value for lift in lifts if lift is not None]))
        for i, lift in zip(at, lifts, strict=True):
            read[i] = read[i].model_copy(update={"lift": lift, "q_value": None if lift is None else next(q_values)})
    return read


def _contrast(a: list[_Entry], b: list[_Entry], headline: Measurand, guard: PairGuard) -> ArmContrast:
    def arm(group: list[_Entry]) -> ContrastArm:
        return ContrastArm(
            optimizer=group[0].row.optimizer,
            treatment_digest=group[0].row.treatment_digest,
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
        se_clustered=clustered,
        se_naive=naive,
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
    named = "" if guard.head_to_head_id is None else f" {guard.head_to_head_id}"
    return Said(key="verdict", tone="success" if held else "warn", label=f"Bench head-to-head{named}", sub=sentence)


def _notes(
    verdict: bool | None,
    guard: PairGuard,
    n_outside: int,
    concurrent: list[str],
    *,
    uncontrolled: list[str],
    elected_apart: list[str],
) -> list[str]:
    notes = []
    if guard.head_to_head_id is not None:
        notes.append(f"Read against head-to-head {guard.head_to_head_id}'s declared bench set and budget.")
    if guard.head_to_head_id is not None and uncontrolled:
        notes.append(
            f"NOT CONTROLLED: {', '.join(uncontrolled)}. Ran as no arm of head-to-head {guard.head_to_head_id}, so its "
            "search could read other campaigns' measurements and take an operator's steer."
        )
    if verdict is True:
        notes.append("Every contrast below is read on the same rows.")
    if verdict is False:
        notes.append(
            "A row off the declared or most shared bench set is marked, and a contrast across two "
            "is read and labelled, outside the correction."
        )
    if elected_apart:
        notes.append(
            f"{', '.join(elected_apart)} elected its pick on another column than the bench's {BENCH_HEADLINE}: quote "
            f"each election on its `election.reads_on`, every contrast on {BENCH_HEADLINE}."
        )
    notes += [f"`{d.value}`: {GUARD_DIFFERENCE_INFO[d]}" for d in guard.differs_on]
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
