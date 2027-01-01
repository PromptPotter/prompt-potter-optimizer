from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from functools import partial
from pathlib import Path
from types import MappingProxyType
from typing import NamedTuple

from pydantic import Field

from promptpotter.application.bench.difficulty import JudgingRuler, restamped
from promptpotter.application.command_reading import roots_read
from promptpotter.application.datasets.loaders import sets_had
from promptpotter.application.evidence.comparison import (
    ORDER_CONFOUND_RHO,
    EvidencePower,
    EvidenceVariance,
    MetricReading,
    level_vs_order,
    levels_apart,
    metric_measurand,
    metric_reading,
    pair_subjects,
    power,
    variance,
)
from promptpotter.application.evidence.grid import (
    FactorGridReading,
    FactorReading,
    factors,
    grid_reading,
    levels_by_subject,
)
from promptpotter.application.evidence.head_to_head import (
    GUARD_DIFFERENCE_INFO,
    LEVEL_DIFFERENCES,
    GuardDifference,
    HeadToHead,
    HeadToHeadEntry,
    comparison_grader,
    head_to_head,
)
from promptpotter.application.evidence.metric_catalogue import (
    MetricSpec,
    available_channels,
    cell_channels,
    channel_units,
    merge_cells,
    resolve_metric,
)
from promptpotter.application.evidence.subjects import (
    RootRead,
    Side,
    SubjectCycle,
    SubjectFact,
    SubjectMask,
    SubjectReading,
    WinnerChainPoint,
    scenario_said,
)
from promptpotter.application.hierarchy_listing import FoldedLogs, account_version, producer_of, spend_logs, store_logs
from promptpotter.application.initialization.roots import root_name
from promptpotter.application.mask.divergence import ReplayMismatch, measured_instead, replay_all_mismatches
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.pipeline_resolve import Resolution, drawn_partition, resolved
from promptpotter.application.scoring.closed_rounds import LineCells, cycle_bank
from promptpotter.application.scoring.formula.compiler import CompiledExpression, refuse_reply_read
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, as_family, reads_as_filed
from promptpotter.domain.arms import Concluded, Proposed, arm_name
from promptpotter.domain.campaign import CAMPAIGN_UNREAD, CampaignCycle
from promptpotter.domain.command_kinds import NextAct
from promptpotter.domain.cycle_paths import ArmKey, CycleHop, CyclePath, Subject, parse_pool, validate_path_component
from promptpotter.domain.cycle_state import LEDGER_SPEND, CycleState, StandingRounds
from promptpotter.domain.narration import StandingArm
from promptpotter.domain.opt_search_point import Locus, loci_text
from promptpotter.domain.paired_reading import ArmName, Measurand, PairedReading, ReadingState, instrument_of
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.read_inputs import MEASURAND
from promptpotter.domain.round_ending import GOAL_AXIS_INFO
from promptpotter.domain.run_standing import closed_after_origin
from promptpotter.domain.said import Said
from promptpotter.domain.scoring import NO_CELLS, CellSheet
from promptpotter.domain.spend import LineKey, Spend
from promptpotter.domain.spend_rows import SpendRow
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.units import MeasurandUnit, level_text, numbered
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.layout import campaign_cycles_dir
from promptpotter.infrastructure.store.lines import derived
from promptpotter.infrastructure.store.read_model import line_walks
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import BadRequestError, NotFoundError, PotterError
from promptpotter.shared.measurement_context import RoleScope


class RankedEdit(StrictModel):
    """One searchpoint (keyed ``sp_hash``) against its own campaign's origin; never pooled across campaigns."""

    sp_hash: str
    campaign_id: str
    # Its campaign subject's `label` (`roots.py::root_name`).
    campaign_label: str
    label: str
    provenance: list[str] = Field(description="The candidate that ran it, by id, once per round it stood in.")
    reading: PairedReading = Field(
        description="Over its campaign's origin under the metric, on the cells both read; `family` is Holm across edits."
    )
    rank: int | None = Field(
        description="Its place by lift over the origin, 1 first: under the fitness its elections read, their lifts over "
        "each adopted, summed; under any other metric, `reading`'s. Null, and last, where neither was read."
    )


class Evidence(StrictModel):
    """The whole read for one selection of subjects — recomputed on every fetch."""

    evaluator_id: str
    subjects: list[SubjectReading]
    subjects_read: int = Field(description="How many of `subjects` the selected metric reads on at least one cell.")
    branch_subjects: int = Field(description="How many of `subjects` a winner chain stands behind: every non-campaign.")
    head_to_head: HeadToHead | None = None
    metric: MetricReading
    unread_subjects: list[str] = Field(
        description="Asked and absent from every number under the metric: nothing scored, another evaluator grades "
        "them, no cell of theirs reads under it, or their campaign could not be read (a pool names each it could not)."
    )
    factors: list[FactorReading] = Field(default_factory=list)
    grid: FactorGridReading | None = None
    variance: EvidenceVariance | None = None
    power: EvidencePower | None = None
    ranking_computed: bool = False
    edits: list[RankedEdit] = Field(default_factory=list)
    said: list[Said] = Field(
        default_factory=list, description="What the readings above settle, in words, each keyed by its reading."
    )


def _said(
    e: Evidence,
    unit: MeasurandUnit,
    why: Mapping[str, str],
    chain_points: int | None,
    apart: Mapping[str, GuardDifference],
    sides: Mapping[str, Side],
) -> list[Said]:
    """Every sentence a surface prints about this read, worded once beside the numbers it states: *why* each unread
    subject no plain lack of cells explains is absent, what sets each level *apart*, and each campaign's side."""
    m, v, p, g, at = e.metric, e.variance, e.power, e.grid, partial(level_text, unit=unit)
    out: list[Said] = []

    def say(key: str, label: str, sub: str | None = None, *, warn: bool = False) -> None:
        out.append(Said(key=key, tone="warn" if warn else "quiet", label=label, sub=sub))

    if e.unread_subjects:
        # A subject with a row was read, and none of its cells evaluates under the metric.
        labels = {r.key: r.label for r in e.subjects}
        absent = [
            f"{labels.get(k, k)} ({why.get(k, 'no cell reads under it' if k in labels else 'nothing scored')})"
            for k in e.unread_subjects
        ]
        say("unread", f"Not read under {m.spec.label}: {'; '.join(absent)}.", "Absent from every number, never low.")
    if missing := [f"{r.label} ({len(r.unscorable_cells)})" for r in e.subjects if r.unscorable_cells]:
        say("unreadable", f"Cells measured but unreadable: {', '.join(missing)}.", "Absent, never zero.")
    shared = f"{len(m.covered_cells)} cell(s) any subject reached; {len(m.scored_cells)} shared by all of them,"
    say("coverage", shared, "which is what the pairs and the variance split are over.")
    if chain_points is not None:
        say("chains", f"{chain_points} point(s) across {e.branch_subjects} branch(es),", "each on its round's cells.")
    if not (found := [d for d in LEVEL_DIFFERENCES if d in apart.values()]):
        say("levels", "These levels compare: one difficulty scale read them all.")
    for d in found:
        unknown = d is GuardDifference.RULER_UNSTAMPED
        if d is found[0]:
            said = f"These levels {'may' if unknown else 'do'} not compare: {GUARD_DIFFERENCE_INFO[d]}."
            say("levels", said, warn=True)
        if not unknown:
            named = ", ".join(r.label for r in e.subjects if apart.get(r.key) is d)
            say(f"level:{d.value}", f"These levels stand apart: {named}.", f"{GUARD_DIFFERENCE_INFO[d]}.", warn=True)
    runs = defaultdict[Side, list[tuple[float, str]]](list)
    for r in e.subjects:
        if r.kind == "campaign" and r.estimate is not None:
            runs[sides[r.key]].append((r.estimate.value, r.cycle.instrument_id))
    for side, same in sorted(runs.items()):
        read, instruments = [level for level, _ in same], len({instrument for _, instrument in same})
        if len(same) > 1:
            arm = f"{side.treatment[:8]} on {side.start[:6]}"
            ran = f"Arm {arm} ran {len(same)} times, spread {at(max(read) - min(read))}."
            drift = f"Not a replicate: {instruments} measurement identities, so the spread is engine drift."
            noise = "A replicate: that spread is noise." if instruments == 1 else drift
            say(":".join(("replicate", *side)), ran, noise, warn=instruments > 1)
    if v is not None:
        over = f"Over {v.n_cells} cell(s) all {v.n_subjects} subjects measured, a mean scatters by "
        null = f"{at(v.null_subject_scatter)} under the null:"
        told = "nothing here is told apart from noise." if v.subject_sd_below_noise else "the subjects differ."
        say("variance", over + null, told, warn=v.subject_sd_below_noise)
    if p is not None:
        se = f"At {p.cells_per_subject} cells/subject the paired SE is {at(p.paired_se)},"
        mde = f"{se} so the smallest detectable effect is {at(p.min_detectable_effect)}."
        cost = "" if p.cells_for_largest_gap is None else f"; resolving it takes ~{p.cells_for_largest_gap} cells"
        say("power", mde, f"The widest gap on the roster is {at(p.largest_subject_gap)}{cost}.")
    if (rho := level_vs_order(e.subjects)) is not None:
        said = f"Run-order confound: value vs order \N{GREEK SMALL LETTER RHO} {rho:+.2f}."
        chronology = "The order is also the chronology: subject and run time cannot be told apart."
        confounded = abs(rho) >= ORDER_CONFOUND_RHO
        say("order_confound", said, chronology if confounded else None, warn=confounded)
    if m.n_tests:
        say("pairs", f"Holm corrects across the {m.n_tests} pair(s) read here,", "never across metrics.")
    axes = () if g is None else (g.row_key, g.col_key)
    if aliases := [f for f in e.factors if f.key in axes and f.confounded_with]:
        aliased = "; ".join(f"{f.key} is aliased by {', '.join(f.confounded_with)}" for f in aliases)
        say("aliased", f"{aliased}.", "They cut this selection into identical groups: one contrast.", warn=True)
    if g is not None and g.marginalised:
        pooled = f"Pooled into every cell: {', '.join(g.marginalised)}."
        say("marginalised", pooled, "Narrow the selection to hold one.")
    return out


class _Accum:
    def __init__(self, arm: ArmName) -> None:
        self.arm = arm
        self.provenance: list[str] = []
        self.sheet = NO_CELLS


def campaigns_on_dataset(stores: Stores, walk: CampaignWalk, dataset_name: str) -> list[str]:
    """The campaigns of *walk* that drew a set of rows *dataset_name* has had (`loaders.py::sets_had`); refused, naming
    which absence holds, where it answers none: no bank by that name, or a bank no campaign it reads measures."""
    bank = stores.tenant_datasets.labelled(dataset_name)
    if bank is None:
        refusal = NotFoundError(f"No dataset is named {dataset_name!r} here.")
        if dataset_name in stores.campaigns.list_campaign_ids():
            refusal = NotFoundError(
                f"No dataset is named {dataset_name!r}; it names a campaign.",
                next_acts=(NextAct(field="subject", value=dataset_name),),
            )
        raise refusal
    banks = sets_had(stores, dataset_name, bank.dataset_hash)
    measured = [
        c.campaign_id
        for c in walk.foldable
        if (drawn := walk.read(c.campaign_id, partial(drawn_partition, stores.campaigns, c.root_hop))) is not None
        and drawn.dataset_hash in banks
    ]
    if not measured:
        unread = f" Could not be read: {', '.join(walk.unreadable)}." if walk.unreadable else ""
        raise NotFoundError(f"No campaign measures the bank {dataset_name!r} labels.{unread}")
    return measured


def select_evidence(
    stores: Stores,
    *,
    subjects: Sequence[Subject],
    dataset: str = "",
    grid: str = "",
    include_ranking: bool = False,
    include_winner_chain: bool = False,
    metric: str = MEASURAND,
    graded_by: Subject | None = None,
    held: Locations = MappingProxyType({}),
) -> Evidence:
    specs, walk = list(subjects), CampaignWalk([], {})
    if dataset:
        name, inside = parse_pool(dataset)
        leaf = inner_tree(stores, inside)
        pool = leaf.campaigns.walk_campaigns(lifecycle="all")
        named, members = {s.key for s in specs}, campaigns_on_dataset(leaf, pool, name)
        specs += [spec for cid in members if (spec := Subject(cid, inside=inside)).key not in named]
        walk.unreadable.update({Subject(cid, inside=inside).address: why for cid, why in pool.unreadable.items()})
    axes = [a.strip() for a in grid.split(",") if a.strip()]
    if grid and len(axes) != 2:
        raise BadRequestError(
            f"A grid takes exactly two factor names separated by a comma, got {grid!r}. It has two "
            "axes at any number of factors — the rest are marginalised into the cells."
        )
    return subject_evidence(
        stores,
        specs,
        walk=walk,
        include_ranking=include_ranking,
        include_winner_chain=include_winner_chain,
        metric=metric,
        grid=(axes[0], axes[1]) if axes else None,
        graded_by=graded_by,
        held=held,
    )


class _ChainPoint(NamedTuple):
    round: int
    candidate_id: str
    label: str
    sheet: CellSheet
    bench: CellSheet
    arm: StandingArm

    @property
    def concluded(self) -> Concluded | None:
        return state if isinstance(state := self.arm.state, Concluded) else None


class _Cycle(NamedTuple):
    stores: Stores
    hop: CycleHop
    walked: StandingRounds
    cells: LineCells

    def mask(self, samples: frozenset[int] | None) -> frozenset[str] | None:
        """A `;samples=` mask names slots in the bank the cycle drew; rows pair on keys."""
        if samples is None:
            return None
        return frozenset(k for k, s in cycle_bank(self.stores, self.hop).position_of.items() if s in samples)

    def sheet(self, individual_id: str, scope: RoleScope = RoleScope.REPORT) -> CellSheet:
        return self.cells.sheet(individual_id, scope)

    def point(self, round_num: int | None, *, candidate_id: str = "") -> _ChainPoint | None:
        if round_num is None:
            return None
        for found, arm in self.walked.at(round_num).arms.items():
            if candidate_id and found != candidate_id:
                continue
            return _ChainPoint(
                round=round_num,
                candidate_id=found,
                label=arm_name(found, arm.state, round_num).label,
                sheet=self.sheet(found),
                bench=self.sheet(found, RoleScope.BENCH),
                arm=arm,
            )
        return None


class _Head(NamedTuple):
    label: str
    created_at: str
    point: _ChainPoint
    scenario: Said | None = None
    chain: list[_ChainPoint] | None = None


class _SubjectRead(NamedTuple):
    """Memoised across fetches (`derived`): never mutate one."""

    head: _Head
    channels: dict[str, dict[str, float]]
    cycle: SubjectCycle
    # The fit the last close read its series on, so every subject of the cycle levels on one scale.
    scale: JudgingRuler | None
    # What its run is and took, its pipeline first: none of it a figure of the point's own cells.
    run: list[SubjectFact]
    # Every row of its run's test set is asked of it.
    tested: bool
    # Its run was graded by another formula than its campaign's, which grades it here.
    regraded: bool

    def awaits(self) -> set[str]:
        """Each grader's reply a row it read awaits (`GradedCell.awaits`)."""
        points = (self.head.point, *(self.head.chain or ()))
        return {key for point in points for sheet in (point.sheet, point.bench) for key in sheet.awaits()}


def _replies_awaited(stores: Stores, found: _SubjectRead | None) -> Iterable[Path]:
    return () if found is None else map(stores.evaluator_reuse.path, found.awaits())


def subject_evidence(
    stores: Stores,
    specs: list[Subject],
    *,
    walk: CampaignWalk | None = None,
    include_ranking: bool = False,
    include_winner_chain: bool = False,
    metric: str = MEASURAND,
    grid: tuple[str, str] | None = None,
    graded_by: Subject | None = None,
    held: Locations = MappingProxyType({}),
) -> Evidence:
    """*held* are the subjects its caller already located (`located`): the rest are located here. *walk* holds, by
    address, each campaign its caller could not read, and joins each this could not: out of every number, and said."""
    walk = walk or CampaignWalk([], {})
    wanted: dict[str, Subject] = {s.key: s for s in specs}
    asked_for = {*wanted, *walk.unreadable}
    asked = wanted if graded_by is None else wanted | {graded_by.key: graded_by}
    held = {**held, **located(stores, (s for key, s in asked.items() if key not in held))}
    campaign_at = {key: Subject(spec.campaign_id, inside=spec.inside).address for key, spec in wanted.items()}

    def read_in[V](spec: Subject, read: Callable[[], V]) -> V | None:
        # A lens is its asker's: what it refuses is theirs to read, never its campaign's fault.
        return read() if spec.lens else walk.read(campaign_at[spec.key], read)

    walk.unreadable.update({campaign_at[key]: at for key in wanted if isinstance(at := held[key], PotterError)})
    answering: dict[str, _Located] = {}
    reads: dict[str, _SubjectRead] = {}
    folded: dict[RootRead, tuple[object, ...]] = {}
    for key, spec in wanted.items():
        if not isinstance(at := held[key], _Located):
            continue
        read = partial(_read_subject, at, spec)
        # A lens grades through the campaign's resolved config, which no signature here covers.
        if not spec.lens:
            if at.root not in folded:
                folded[at.root] = spend_logs(at.root.stores, [at.root.campaign.campaign_id]).version
            read = partial(
                derived,
                ("evidence_subject", at.root.stores.campaigns.ledger(at.root.campaign.root_hop), spec.key),
                read,
                sig=(folded[at.root], at.name),
                awaits=partial(_replies_awaited, at.root.stores),
            )
        if (found := read_in(spec, read)) is not None:
            answering[key], reads[key] = at, found
    owners = {campaign_at[key]: at.root for key, at in answering.items()}
    named = None if graded_by is None else held[graded_by.key]
    if graded_by is not None and named is None:
        raise BadRequestError(f"`graded_by` {graded_by.key!r} names no campaign to read an evaluator off.")
    if isinstance(named, PotterError):
        raise named
    grader = comparison_grader(walk, owners, named and named.root)
    # Another evaluator's subject is unread beside the rest, never a refusal of the read.
    ungraded = [k for k in reads if grader is not None and campaign_at[k] not in {*grader.grades, *walk.unreadable}]
    reads = {k: found for k, found in reads.items() if k not in ungraded and campaign_at[k] not in walk.unreadable}

    if grader is None or not reads:
        if len(wanted) == 1 and walk.unreadable.keys() & set(campaign_at.values()):
            raise walk.unreadable[next(iter(campaign_at.values()))]
        other = "".join(f" {address} could not be read: {fault}" for address, fault in walk.unreadable.items())
        if grader and ungraded:
            other += f" Another evaluator than {grader.evaluator.id} grades {', '.join(ungraded)}."
        raise BadRequestError(
            f"None of {', '.join(sorted(wanted)) or 'the subjects named'} has scored rows to read.{other} "
            "A campaign answers here once its origin has run, a cycle once its branch has, a "
            "candidate once it has been measured; one that does not exist answers never."
        )
    available = available_channels({key: found.channels for key, found in reads.items()}) | frozenset(
        grader.evaluator.facts.parts
    )
    units = channel_units(found.head.point.sheet for found in reads.values())
    spec_metric, compiled = resolve_metric(metric, available, grader.evaluator, units)
    refuse_reply_read(compiled, grader.evaluator)

    measurand = metric_measurand(spec_metric, compiled, grader.evaluator)
    # Its map is the grader's, and a part the metric reads weighs its cells by its own origin's rows.
    anchored = {key for key, found in reads.items() if not reads_as_filed(found.head.point.sheet.evaluator, measurand)}
    # One set of questions for every figure: the test set once each was asked it, the training questions until then.
    tested = all(found.tested for found in reads.values())
    rows = [
        _reading_row(
            answering[key],
            wanted[key],
            found,
            compiled,
            tested=tested,
            read_as_graded=key not in anchored,
            metric=spec_metric,
            include_winner_chain=include_winner_chain,
        )
        for key, found in reads.items()
    ]
    # Every campaign has a C1.1: a candidate two of them here would call alike is named with its own.
    names = Counter(label for label, _ in {(r.label, campaign_at[r.key]) for r in rows if r.kind == "candidate"})
    for r in rows:
        if r.kind == "candidate" and names[r.label] > 1:
            r.label = f"{answering[r.key].name} · {r.label}"
    rows.sort(key=lambda r: (r.created_at, r.round, r.key))
    apart = levels_apart(rows)
    points = {k: found.head.point.arm.state.individual for k, found in reads.items()}
    levels = levels_by_subject(rows, {k: loci_text(point.loci()) for k, point in points.items()})
    for r in rows:
        unknown = apart.get(r.key) is GuardDifference.RULER_UNSTAMPED
        r.levels, r.comparable = levels[r.key], None if unknown else r.key not in apart

    members = {key: _member(answering[key].at.hop, wanted[key], found) for key, found in reads.items()}
    unranked: list[tuple[float | None, RankedEdit]] = []
    if include_ranking:
        for row in (r for r in rows if r.kind == "campaign"):
            anchor = "" if (report := reads[row.key].head.point.concluded) is None else report.sp_hash
            cycle = answering[row.key].graded()
            masked = wanted[row.key].samples is not None
            unranked += _campaign_edits(
                cycle, members[row.key], measurand, masked=masked, anchor_hash=anchor, campaign_label=row.label
            )

    edits = _ranked(unranked, f"edits:{measurand.key}")
    scored = {r.key: r.values for r in rows if r.values}
    decomposition = variance(scored, measurand.unit)
    reading = metric_reading(
        spec_metric,
        rows,
        available,
        members=members,
        points=points,
        measurand=measurand,
        evaluator=grader.evaluator,
        units=units,
        graded_by=graded_by and graded_by.key,
    )
    arms = [HeadToHeadEntry(r.key, answering[r.key].root) for r in _campaign_channels(rows, campaign_at)]
    answer = Evidence(
        evaluator_id=grader.evaluator.id,
        subjects=rows,
        subjects_read=sum(1 for r in rows if r.n_cells),
        branch_subjects=sum(1 for r in rows if r.kind != "campaign"),
        head_to_head=head_to_head(arms, grader, walk, frozenset(campaign_at.values())),
        metric=reading,
        unread_subjects=sorted(asked_for - {r.key for r in rows if r.values}),
        factors=factors(rows, levels, spec_metric),
        grid=grid_reading(rows, levels, spec_metric, grid) if grid else None,
        variance=decomposition,
        power=power(decomposition, rows),
        ranking_computed=include_ranking,
        edits=edits,
    )
    chain_points = sum(len(r.winner_chain or ()) for r in rows) if include_winner_chain else None
    why = {
        key: f"could not be read: {fault}"
        for key in asked_for
        if (fault := walk.unreadable.get(campaign_at.get(key, key))) is not None
    }
    why |= dict.fromkeys(ungraded, f"another evaluator than {grader.evaluator.id} grades it")
    why |= dict.fromkeys(anchored, "read on its own origin's scale under this metric, which no other's shares")
    sides = {r.key: answering[r.key].root.side for r in rows if r.kind == "campaign"}
    answer.said += _said(answer, spec_metric.unit, why, chain_points, apart, sides)
    if left := [r.label for r in rows if reads[r.key].regraded]:
        answer.said.append(grader.regrades(left))
    return answer


def _campaign_channels(rows: list[SubjectReading], campaign_at: Mapping[str, str]) -> list[SubjectReading]:
    """One row per campaign: each reads that campaign's result, so a second pairs it with itself."""
    chosen: dict[str, str] = {}
    for r in sorted(rows, key=lambda r: r.kind != "campaign"):
        if r.kind != "candidate" and r.mask is None:
            chosen.setdefault(campaign_at[r.key], r.key)
    return [r for r in rows if r.key in chosen.values()]


class _Located(NamedTuple):
    """The address resolved ONCE by `located` — inner tree, campaign manifest, cycle dir."""

    root: RootRead
    cycle_dir: Path

    @property
    def at(self) -> CampaignCycle:
        return CampaignCycle(self.root.campaign, self.cycle_dir.name)

    @property
    def name(self) -> str:
        return root_name(self.root.stores, self.root.campaign)

    def graded(self) -> _Cycle:
        hop, stores = self.at.hop, self.root.stores
        cells = LineCells(stores, line_walks(self.cycle_dir), self.root.resolution.evaluator)
        return _Cycle(stores, hop, stores.campaigns.standing_rounds(hop, moment=None), cells)


# Each subject by its key: `None` for an address naming nothing, its fault for a campaign that does not read.
type Locations = Mapping[str, _Located | PotterError | None]


def _at(stores: Stores, spec: Subject, roots: dict[Path, RootRead]) -> _Located | PotterError | None:
    """An address that names nothing answers `None`; a deleted campaign, and one whose manifest does not read, its
    fault, which refuses it alone. Subjects of one campaign share its root's one read (*roots*)."""
    try:
        leaf, _ = inner_tree(stores, spec.inside), spec.cycle_id and validate_path_component(spec.cycle_id)
        campaign_dir = leaf.campaigns.campaign_root_dir(spec.campaign_id)
    except BadRequestError, NotFoundError, ValueError:
        return None
    if (root := roots.get(campaign_dir)) is None:
        try:
            if leaf.campaigns.load_campaign(spec.campaign_id) is None:
                return None
            root = roots[campaign_dir] = RootRead(leaf, leaf.campaigns.campaign(spec.campaign_id))
        except CAMPAIGN_UNREAD as fault:
            return fault
    # The root cycle by the manifest, never a directory walk: a fork sits beside it.
    cycle_id = spec.cycle_id or root.campaign.root_cycle_id
    return _Located(root, campaign_cycles_dir(campaign_dir) / cycle_id)


def located(stores: Stores, subjects: Iterable[Subject]) -> Locations:
    """Each subject at its address, by its key."""
    roots: dict[Path, RootRead] = {}
    return {spec.key: _at(stores, spec, roots) for spec in subjects}


def _beside(at: RootRead) -> FoldedLogs:
    """Its campaign's, and those of every root it stands beside, as the campaign's one reading holds them
    (`command_reading.py::roots_read`): what holds each standing one, off the box log."""
    own = {at.campaign.campaign_id}
    if (line := at.stores.campaigns.standing(at.campaign)) is None:
        return spend_logs(at.stores, own)
    roots = roots_read(at.stores, line.campaign_name)
    standing = roots.standing.values()
    named = own | {one.campaign_id for one in roots.unread.values()} | {one.root.campaign_id for one in standing}
    # The box log marks their producers: *at* stands here, so one of these names it.
    return FoldedLogs.of((spend_logs(at.stores, named), *(producer_of(at.stores, one.live) for one in standing)))


def evidence_logs(stores: Stores, held: Locations, dataset: str) -> FoldedLogs:
    """What a read of the subjects *held* folds: each one's campaign and the roots it stands beside, a subject naming
    none that reads its store, whose mint or repair may make it, a pool's store, every manifest of which picks its members, and the
    account, whose log says which root stands where."""
    pool = () if not dataset else (spend_logs(inner_tree(stores, parse_pool(dataset)[1])),)
    roots = dict.fromkeys(at.root if isinstance(at, _Located) else None for at in held.values())
    each = (store_logs(stores) if root is None else _beside(root) for root in roots)
    return FoldedLogs.of((*each, account_version(stores), *pool))


def _read_subject(at: _Located, spec: Subject) -> _SubjectRead | None:
    head = _resolve_head(at, spec)
    if head is None:
        return None
    root, basis = at.root, _cycle_basis(at.root.stores, at.at, head.point)
    regraded = resolved(root.stores, at.at).grading_id(root.campaign.root_content_hash) != root.grading_id
    return _SubjectRead(head, cell_channels(head.point.sheet), *basis, regraded)


def _member(hop: CycleHop, spec: Subject, read: _SubjectRead) -> MemberRows:
    point, cycle = read.head.point, read.cycle
    arm = ArmName(key=ArmKey(point.candidate_id), round=point.round, label=point.label)
    return _member_rows((*spec.inside, hop), arm, point.sheet, cycle.instrument_id)


def _member_rows(path: CyclePath, arm: ArmName, sheet: CellSheet, instrument_id: str) -> MemberRows:
    """A read of what its campaigns already paid for: a report member that bought nothing."""
    pairs = RoundPairs(path=path, instrument_id=instrument_id, measurands=())
    return pairs.member(arm.key, sheet, name=arm, role=None, cut=False, report=0)


def _resolve_head(at: _Located, spec: Subject) -> _Head | None:
    cycle = at.graded()
    index = at.root.stores.campaigns.load(cycle.hop)
    scenario, chain = (None, None)
    if spec.kind == "campaign":
        point: _ChainPoint | None = cycle.point(0)
    elif spec.lens:
        if (read := _scenario(at.root.stores, spec, cycle)) is None:
            return None
        scenario, chain = read
        point = chain[-1]
    elif spec.kind == "cycle":
        stands = cycle.walked.standing
        picked = None if stands is None else stands.selection
        point = cycle.point(0) if picked is None else cycle.point(picked.round, candidate_id=picked.key)
    else:
        point = cycle.point(spec.round, candidate_id=spec.candidate_id)
    if point is None:
        return None
    if not (masked := _masked(point, cycle.mask(spec.samples))).sheet:
        return None
    origin = spec.kind == "campaign"
    # Two campaigns of one setup share a cycle id, so a branch head is named with its campaign.
    return _Head(
        label=at.name if origin else f"{at.name} · {spec.cycle_id}" if spec.kind == "cycle" else point.label,
        created_at=at.root.campaign.created_at if origin else "" if index is None else index.created_at,
        point=masked,
        scenario=scenario,
        chain=chain,
    )


def _masked(point: _ChainPoint, keys: frozenset[str] | None) -> _ChainPoint:
    if keys is None:
        return point
    return point._replace(
        sheet=point.sheet.where(lambda cell: cell.key in keys), bench=point.bench.where(lambda cell: cell.key in keys)
    )


def _scenario(stores: Stores, spec: Subject, cycle: _Cycle) -> tuple[Said, list[_ChainPoint]] | None:
    """The branch under its lens, ENDING on the first round a decision of which re-derives elsewhere: past it the run
    stands on a parent nothing measured. An optimizer edited since the run is no part of what a lens asks."""
    assert spec.lens is not None, "a scenario is a lensed subject's"
    record = load_mask_record(stores, spec.campaign_id, lens=spec.lens)
    if (recorded := next((c for c in record if c.cycle_id == spec.cycle_id), None)) is None:
        return None
    crowns, stood = cycle.walked.crowns, ""
    steps: list[tuple[int, str]] = []
    parted, instead = None, None
    found: list[ReplayMismatch] = []
    for rd in recorded.rounds:
        if found := replay_all_mismatches(recorded.context(rd)):
            parted, instead = rd, measured_instead(found, rd)
            break
        stood = crowns.get(rd.round, stood)
        steps.append((rd.round, stood))
    kept = len(steps)
    if parted is not None and instead is not None:
        steps.append((parted.round, instead))
    # A line that parts on its origin's own round still stands on the origin.
    points = [p for n, key in steps or [(0, "")] if (p := cycle.point(n, candidate_id=key))]
    if not points:
        return None
    keys = cycle.mask(spec.samples)
    return (
        scenario_said(
            spec.lens.spelling,
            parted=None if parted is None else parted.round,
            on=sorted({m.kind for m in found}),
            recorded="" if parted is None else parted.election.ended_on,
            instead=instead,
            invariant_rounds=kept,
            total_rounds=len(recorded.rounds),
            n_samples_scored=len(_masked(points[-1], keys).sheet),
        ),
        [_masked(p, keys) for p in points],
    )


def _winner_chain(
    at: _Located, head: _Head, spec: Subject, compiled: CompiledExpression, metric: MetricSpec
) -> list[WinnerChainPoint]:
    """Each point reads its OWN cells: subsets move between rounds, so the head's would redraw earlier ones."""
    if head.chain is not None:
        return [_winner_chain_point(p, compiled, metric) for p in head.chain]
    cycle = at.graded()
    crowns, stood = cycle.walked.crowns, head.point.round
    rounds = [r for r in sorted({0, *(r for r in crowns if r < stood)}) if r != stood]
    points = [
        _masked(p, cycle.mask(spec.samples))
        for r in rounds
        if (p := cycle.point(r, candidate_id=crowns.get(r, ""))) is not None
    ]
    return [
        *(_winner_chain_point(p, compiled, metric) for p in points),
        _winner_chain_point(head.point, compiled, metric),
    ]


def _winner_chain_point(point: _ChainPoint, compiled: CompiledExpression, metric: MetricSpec) -> WinnerChainPoint:
    values = compiled.cells(point.sheet)
    return WinnerChainPoint(
        candidate_id=point.candidate_id,
        round=point.round,
        label=point.label,
        estimate=merge_cells(values, metric),
        n_cells=len(values) or None,
    )


class _SideChannel(NamedTuple):
    label: str
    # `None` reads in characters, a unit no measurand takes.
    unit: MeasurandUnit | None
    per: int
    hint: str


# In display order, each read as its mean over the questions asked.
SIDE_CHANNELS: dict[str, _SideChannel] = {
    "cost": _SideChannel("Price of 1,000", "usd", 1000, "What 1,000 answers cost."),
    "latency": _SideChannel("Time", "seconds", 1, "What an answer took, as measured when it was first asked."),
    "tokens": _SideChannel("Tokens", "tokens", 1, "What an answer took, read and written."),
    "target_prompt_chars": _SideChannel("Prompt length", None, 1, "The prompt as sent, its question in it."),
}
# A prompt, a description and a nested value are no setting one line can print.
_ONE_LINE = frozenset({"model", "enum", "number", "bool", "string"})
_TESTED = "On the test set, which no round of the search ever read, so no candidate was chosen on it."
_TRAINED = "On the training questions it measured, never the final result."


def _figures(
    found: _SubjectRead, compiled: CompiledExpression, metric: MetricSpec, *, tested: bool, graded: bool
) -> list[SubjectFact]:
    """What a point's cells read, on its test rows where *tested*; a figure no cell carries is left out."""
    point, facts = found.head.point, list[SubjectFact]()
    sheet = point.bench if tested else point.sheet
    label = GOAL_AXIS_INFO["right"].title if metric.key == MEASURAND and metric.binary else metric.label
    level = merge_cells(compiled.cells(sheet), metric) if graded else None
    if level is not None:
        mark = "" if tested else " estimate" if point.concluded else " so far"
        said = _TESTED if tested else _TRAINED
        facts.append(SubjectFact(key="level", label=label, text=f"{level.point}{mark}", hint=said))
        if level.band is not None:
            facts.append(SubjectFact(key="band", label="Range", text=level.band, hint="Its 95% interval."))
    if graded and found.tested and not tested and (held := merge_cells(compiled.cells(point.bench), metric)):
        facts.append(SubjectFact(key="test", label="Test set", text=held.text, hint=_TESTED))
    channels = cell_channels(sheet).values()
    for key, side in SIDE_CHANNELS.items():
        if carried := [cell[key] for cell in channels if key in cell]:
            mean = side.per * sum(carried) / len(carried)
            text = f"{round(mean):,} chars" if side.unit is None else level_text(mean, side.unit)
            facts.append(SubjectFact(key=key, label=side.label, text=text, value=mean, hint=side.hint))
    asked = numbered(len(sheet), "test question" if tested else "training question")
    return [*facts, SubjectFact(key="questions", label="Questions", text=asked)]


def _run_facts(
    res: Resolution, point: _ChainPoint, *, dataset: str, rounds: int, spent: Spend[LineKey] | None
) -> list[SubjectFact]:
    """What its run is, then each setting *point* ran on, as its run's config rows name and lock it."""
    config, chain = res.cycle.config, res.schema.nodes
    optimizer = " · ".join(filter(None, (config.optimization.optimizer, res.optimizer.model())))
    facts = [
        SubjectFact(key="pipeline", label="Pipeline", text=" → ".join(node.name for node in chain)),
        SubjectFact(key="dataset", label="Dataset", text=dataset),
        SubjectFact(key="goal", label="Goal", text=config.goal.said),
        SubjectFact(key="optimizer", label="Optimizer", text=optimizer, hint="What writes its prompts, and the model."),
        SubjectFact(key="rounds", label="Rounds", text=str(rounds), hint="The rounds its run has closed."),
    ]
    if spent is not None:
        bill = SpendRow.of(spent).billed_usd_text
        facts.append(SubjectFact(key="spent", label="Spent", text=bill, hint="Its run's bill through its round."))
    if isinstance(state := point.arm.state, Proposed | None):
        return facts
    laid = PipelineParams.model_validate(state.resolved_params).laid_nodes
    for name, rows in res.schema.node_config_schema(steer_bound=False, laid=res.param_fold).items():
        for row in rows:
            at = Locus(name, row.key)
            if row.kind in _ONE_LINE and (value := laid.get(name, {}).get(row.key)) is not None:
                facts.append(
                    SubjectFact(
                        key=at.name,
                        label=(row.key if len(chain) == 1 else f"{name} · {row.key}").replace("_", " "),
                        text=loci_text({at: value})[at.name],
                        hint=row.summary,
                        open=bool(row.movable_by),
                    )
                )
    return facts


def _spend_to_round(
    stores: Stores, hop: CycleHop, by_round: Mapping[int, Spend[LineKey]], rnd: int
) -> Spend[LineKey] | None:
    """The bill through round *rnd*: each round's spend, a round none covers adding nothing only where every
    candidate of it is served the empty bill under the dashboard's own rule (`DashboardCandidate.bill`); else unknown."""
    unread = [r for r in range(rnd + 1) if r not in by_round]
    if unread:
        dashboard = stores.campaigns.state(hop, CycleState.dashboard)
        if dashboard is None or not {row.round for row in dashboard.rounds}.issuperset(unread):
            return None
        rows = [row for row in dashboard.line if row.reading.arm.round in unread]
        if any(row.bill(None, dashboard.checks) is None for row in rows):
            return None
    return Spend.sum(by_round[r] for r in range(rnd + 1) if r in by_round)


def _cycle_basis(
    stores: Stores, at: CampaignCycle, point: _ChainPoint
) -> tuple[SubjectCycle, JudgingRuler | None, list[SubjectFact], bool]:
    hop = at.hop
    scanned = stores.campaigns.standing_rounds(hop, moment=None)
    standing, series = scanned.rounds, scanned.level_series
    spent = stores.campaigns.spend(hop, LEDGER_SPEND)
    drawn = drawn_partition(stores.campaigns, hop)
    res = resolved(stores, at)
    n_min = res.cycle.config.optimization.elimination_n_min
    scale = None if series is None else restamped(stores.ruler, series.stamp, n_min=n_min)
    cycle = SubjectCycle(
        address=stores.campaigns.subject(hop).address,
        dataset_hash=drawn.dataset_hash,
        dataset_name=at.campaign.dataset_name,
        instrument_id=instrument_of(drawn.cell_identity),
    )
    run = _run_facts(
        res,
        point,
        dataset=at.campaign.dataset_name,
        rounds=closed_after_origin(list(standing)),
        spent=_spend_to_round(stores, hop, spent.by_round, point.round),
    )
    return cycle, scale, run, 0 < len(drawn.bench_ids) <= len(point.bench)


def _reading_row(
    at: _Located,
    spec: Subject,
    read: _SubjectRead,
    compiled: CompiledExpression,
    *,
    tested: bool,
    read_as_graded: bool,
    metric: MetricSpec,
    include_winner_chain: bool,
) -> SubjectReading:
    head = read.head
    values = compiled.cells(head.point.sheet) if read_as_graded else {}
    pipeline, *run = read.run
    state = head.point.arm.state
    assert state is not None, "a point is an arm its records named"
    return SubjectReading(
        key=spec.key,
        kind=spec.kind,
        address=spec._replace(
            cycle_id=at.cycle_dir.name, round=head.point.round, candidate_id=head.point.candidate_id
        ).address,
        candidate_id=head.point.candidate_id,
        label=head.label,
        cycle=read.cycle,
        created_at=head.created_at,
        comparable=None,
        mask=(
            SubjectMask(
                lens=spec.lens.spelling if spec.lens else None, samples=sorted(spec.samples) if spec.samples else None
            )
            if spec.lens or spec.samples
            else None
        ),
        scenario=head.scenario,
        winner_chain=(
            _winner_chain(at, head, spec, compiled, metric)
            if include_winner_chain and spec.kind != "campaign"
            else None
        ),
        status=state.state,
        expected_samples=None if isinstance(state, Proposed) else state.expected_samples,
        ability=None if read.scale is None else read.scale.frontier(head.point.sheet),
        round=head.point.round,
        facts=[pipeline, *_figures(read, compiled, metric, tested=tested, graded=read_as_graded), *run],
        values=values,
        estimate=merge_cells(values, metric),
        n_cells=len(values) or None,
        unscorable_cells=sorted(head.point.sheet.by_key().keys() - values.keys()),
    )


def _ranked(edits: list[tuple[float | None, RankedEdit]], family_id: str) -> list[RankedEdit]:
    """Each edit beside the lift it is placed by; one with none sorts last, so a place in the served order is a rank."""
    ordered = sorted(edits, key=lambda e: (e[0] is None, -(e[0] or 0.0), e[1].label))
    stamped = as_family([edit.reading for _, edit in ordered], family_id)
    return [
        edit.model_copy(update={"reading": reading, "rank": None if lift is None else n})
        for n, ((lift, edit), reading) in enumerate(zip(ordered, stamped, strict=True), 1)
    ]


def _campaign_edits(
    cycle: _Cycle, origin: MemberRows, measurand: Measurand, *, masked: bool, anchor_hash: str, campaign_label: str
) -> list[tuple[float | None, RankedEdit]]:
    """Each edit beside its lift over the origin: its level on the elections' ladder, since a round draws rows the origin
    never read; its own pair's where that ladder answers another read (another metric, a mask, another foot)."""
    address = origin.address
    hop = address.path[-1]
    accums: dict[str, _Accum] = {}
    walked = [(n, key, arm.state) for n, held in cycle.walked.held.items() for key, arm in held.arms.items()]
    for round_num, cand_id, state in walked:
        if not isinstance(state, Concluded) or state.sp_hash == anchor_hash:
            continue
        acc = accums.setdefault(state.sp_hash, _Accum(arm_name(cand_id, state, round_num)))
        if cand_id not in acc.provenance:
            acc.sheet = acc.sheet.merged(cycle.sheet(cand_id))
        acc.provenance.append(cand_id)
    levels, _, parts = ladder = cycle.stores.campaigns.lift_levels(hop)
    on_ladder = (ladder.foot, parts) == (address.individual_id, measurand.parts) and measurand.key in parts

    def lift(edit: RankedEdit) -> float | None:
        if on_ladder and not masked:
            return next((levels[at] for at in reversed(edit.provenance) if at in levels), None)
        return edit.reading.headline.estimate.value if edit.reading.state is ReadingState.READ else None

    edits = [
        RankedEdit(
            sp_hash=sp_hash,
            campaign_id=hop.campaign_id,
            campaign_label=campaign_label,
            label=acc.arm.label,
            provenance=acc.provenance,
            reading=pair_subjects(
                origin, _member_rows(address.path, acc.arm, acc.sheet, origin.instrument_id), measurand, masked=masked
            ),
            rank=None,  # placed by `_ranked`, once every edit is read
        )
        for sp_hash, acc in accums.items()
    ]
    return [(lift(edit), edit) for edit in edits]
