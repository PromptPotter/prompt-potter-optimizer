from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from functools import partial
from pathlib import Path
from types import MappingProxyType
from typing import NamedTuple

from pydantic import Field

from promptpotter.application.bench.difficulty import JudgingRuler, restamped
from promptpotter.application.command_reading import RefusedRoot, roots_read, unminted_roots
from promptpotter.application.evidence.comparison import (
    ArmReplicate,
    Comparability,
    EvidencePower,
    EvidenceVariance,
    MetricReading,
    OrderConfound,
    SubjectMember,
    comparability,
    metric_measurand,
    metric_reading,
    order_confound,
    pair_subjects,
    power,
    replicates,
    stamp_comparable,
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
    HeadToHead,
    HeadToHeadEntry,
    comparison_grader,
    grading_ids,
    head_to_head,
    unseen_campaign,
)
from promptpotter.application.evidence.metric_catalogue import (
    MetricSpec,
    available_channels,
    cell_channels,
    merge_cells,
    resolve_metric,
)
from promptpotter.application.evidence.subjects import (
    CellMean,
    SubjectCycle,
    SubjectMask,
    SubjectReading,
    WinnerChainPoint,
    scenario_said,
)
from promptpotter.application.hierarchy_listing import FoldedLogs, account_version, producer_of, spend_logs, store_logs
from promptpotter.application.initialization.roots import root_name
from promptpotter.application.mask.divergence import scenario_spine
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, resolved
from promptpotter.application.scoring.closed_rounds import LineCells, cycle_bank
from promptpotter.application.scoring.formula.compiler import CompiledExpression, refuse_reply_read
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, as_family, reads_as_filed
from promptpotter.domain.arms import Concluded, Proposed, arm_name
from promptpotter.domain.campaign import CAMPAIGN_UNREAD, Campaign, CampaignCycle
from promptpotter.domain.command_kinds import NextAct
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject, parse_pool, validate_path_component
from promptpotter.domain.cycle_state import (
    DASHBOARD,
    LEDGER_SPEND,
    STANDING_ROUNDS,
    VERIFY_LEDGER,
    StandingArm,
    StandingRounds,
)
from promptpotter.domain.opt_search_point import loci_text
from promptpotter.domain.paired_reading import (
    ArmKey,
    ArmName,
    Measurand,
    MeasurandUnit,
    PairedReading,
    ReadingState,
    level_text,
)
from promptpotter.domain.read_inputs import MEASURAND
from promptpotter.domain.run_standing import closed_after_origin
from promptpotter.domain.said import Said
from promptpotter.domain.scoring import NO_CELLS, CellSheet
from promptpotter.domain.spend_rollup import BilledSpend, SpendRollup
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.layout import campaign_cycles_dir
from promptpotter.infrastructure.store.read_model import derived, line_walks
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import BadRequestError, NotFoundError, PotterError
from promptpotter.shared.measurement_context import RoleScope


class EffectProvenance(StrictModel):
    """Where one occurrence of an edit was measured on disk."""

    campaign_id: str
    cycle_id: str
    round: int
    candidate_id: str


class RankedEdit(StrictModel):
    """One searchpoint (keyed ``sp_hash``) against its own campaign's origin; never pooled across campaigns."""

    sp_hash: str
    campaign_id: str
    # Its campaign subject's `label` (`roots.py::root_name`).
    campaign_label: str
    label: str
    provenance: list[EffectProvenance]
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
    comparability: Comparability
    head_to_head: HeadToHead | None = None
    metric: MetricReading
    unread_subjects: list[str] = Field(
        description="Asked and absent from every number under the metric: nothing scored, another evaluator or two "
        "grade them, no cell of theirs reads under it, or their campaign could not be read (a pool names each it could "
        "not)."
    )
    factors: list[FactorReading] = Field(default_factory=list)
    grid: FactorGridReading | None = None
    replicates: list[ArmReplicate] = Field(default_factory=list)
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
    split: str | None,
    chain_points: int | None,
    oc: OrderConfound | None,
) -> list[Said]:
    """Every sentence a surface prints about this read, worded once beside the numbers it states; *why* each unread
    subject no plain lack of cells explains is absent; *split* the campaign read alone that two evaluators grade."""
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
    if split is not None:
        under = f"Two evaluators grade {split}, its origin's and its live line's: every number here reads under"
        say("evaluators", f"{under} {e.evaluator_id}.", "The live line's own numbers are its cycle's read.", warn=True)
    if missing := [f"{r.label} ({len(r.unscorable_cells)})" for r in e.subjects if r.unscorable_cells]:
        say("unreadable", f"Cells measured but unreadable: {', '.join(missing)}.", "Absent, never zero.")
    shared = f"{len(m.covered_cells)} cell(s) any subject reached; {len(m.scored_cells)} shared by all of them,"
    say("coverage", shared, "which is what the pairs and the variance split are over.")
    if chain_points is not None:
        say("chains", f"{chain_points} point(s) across {e.branch_subjects} branch(es),", "each on its round's cells.")
    for r in e.replicates:
        ran = f"Arm {r.arm_id[:8]} ran {len(r.campaign_ids)} times, spread {at(r.level_spread)}."
        drift = f"Not a replicate: {r.n_instruments} measurement identities, so the spread is engine drift."
        noise = r.n_instruments == 1
        say(f"replicate:{r.arm_id}", ran, "A replicate: that spread is noise." if noise else drift, warn=not noise)
    if v is not None:
        over = f"Over {v.n_cells} cell(s) all {v.n_subjects} subjects measured, a mean scatters by "
        null = f"{at(v.null_subject_scatter)} under the null:"
        apart = "nothing here is told apart from noise." if v.subject_sd_below_noise else "the subjects differ."
        say("variance", over + null, apart, warn=v.subject_sd_below_noise)
    if p is not None:
        se = f"At {p.cells_per_subject} cells/subject the paired SE is {at(p.paired_se)},"
        mde = f"{se} so the smallest detectable effect is {at(p.min_detectable_effect)}."
        cost = "" if p.cells_for_largest_gap is None else f"; resolving it takes ~{p.cells_for_largest_gap} cells"
        say("power", mde, f"The widest gap on the roster is {at(p.largest_subject_gap)}{cost}.")
    if oc is not None and oc.level_vs_order is not None:
        rho = f"Run-order confound: value vs order \N{GREEK SMALL LETTER RHO} {oc.level_vs_order:+.2f}."
        chronology = "The order is also the chronology: subject and run time cannot be told apart."
        say("order_confound", rho, chronology if oc.order_confounded else None, warn=oc.order_confounded)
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
        self.provenance: list[EffectProvenance] = []
        self.sheet = NO_CELLS


def campaigns_on_dataset(stores: Stores, walk: CampaignWalk, dataset_name: str) -> list[str]:
    """The campaigns of *walk* measuring the bank *dataset_name* labels now, matched on the bank each drew; refused, naming
    which absence holds, where it answers none: no bank by that name, or a bank no campaign it reads measures."""
    digest = stores.tenant_datasets.hash_of(dataset_name)
    if digest is None:
        refusal = NotFoundError(f"No dataset is named {dataset_name!r} here.")
        if dataset_name in stores.campaigns.list_campaign_ids():
            refusal = NotFoundError(
                f"No dataset is named {dataset_name!r}; it names a campaign.",
                next_acts=(NextAct(field="subject", value=dataset_name),),
            )
        raise refusal
    measured = [
        c.campaign_id
        for c in walk.foldable
        if (drawn := walk.read(c.campaign_id, partial(drawn_partition, stores.campaigns, c.root_hop))) is not None
        and drawn.dataset_hash == digest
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
    include_config: bool = False,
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
        include_config=include_config,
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
        for (rnd, found), arm in self.walked.arms.items():
            if rnd != round_num or (candidate_id and found != candidate_id):
                continue
            return _ChainPoint(
                round=rnd,
                candidate_id=found,
                label=arm_name(found, arm.state, rnd).label,
                sheet=self.sheet(found),
                bench=self.sheet(found, RoleScope.BENCH),
                arm=arm,
            )
        return None


class _Head(NamedTuple):
    label: str
    created_at: str
    point: _ChainPoint
    authorship: str
    human_intervened: bool
    scenario: Said | None = None
    chain: list[_ChainPoint] | None = None


class _SubjectRead(NamedTuple):
    """Memoised across fetches (`derived`): never mutate one."""

    head: _Head
    channels: dict[str, dict[str, float]]
    cycle: SubjectCycle
    # The fit the last close read its series on, so every subject of the cycle levels on one scale.
    scale: JudgingRuler | None
    # The bill through the point's round; unknown where any round to it is (`_spend_to_round`).
    spend_to_round: BilledSpend | None

    def awaits(self) -> bool:
        """Whether a row it read awaits a grader's reply (`CellSheet.awaits`)."""
        points = (self.head.point, *(self.head.chain or ()))
        return any(sheet.awaits() for point in points for sheet in (point.sheet, point.bench))


def subject_evidence(
    stores: Stores,
    specs: list[Subject],
    *,
    walk: CampaignWalk | None = None,
    include_ranking: bool = False,
    include_winner_chain: bool = False,
    include_config: bool = False,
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
    campaign_of = {key: spec.campaign_id for key, spec in wanted.items()}
    campaign_at = {key: Subject(spec.campaign_id, inside=spec.inside).address for key, spec in wanted.items()}

    def read_in[V](spec: Subject, read: Callable[[], V]) -> V | None:
        # A lens is its asker's: what it refuses is theirs to read, never its campaign's fault.
        return read() if spec.lens else walk.read(campaign_at[spec.key], read)

    def answers(at: _Located, spec: Subject) -> bool:
        return derived(
            ("evidence_answers", at.campaign_dir, spec.key),
            of=[at.root_ledger],
            sig=_folded(at).version,
            compute=partial(_answers, at, spec),
        )

    walk.unreadable.update({campaign_at[key]: at for key in wanted if isinstance(at := held[key], PotterError)})
    answering = {
        key: at
        for key, spec in wanted.items()
        if isinstance(at := held[key], _Located) and read_in(spec, partial(answers, at, spec))
    }
    alone = len({at.campaign_dir for at in answering.values()}) == 1

    def gradable(at: _Located) -> bool:
        # The table reads each arm's line and its installed optimizer's nodes, and beside another campaign both of its
        # evaluators (`comparison_grader`): one short of any is out here.
        res = resolved(at.stores, at.cycle)
        _ = res.evaluator, res.optimizer, at.stores.campaigns.live_cycle(at.campaign.root_hop)
        return alone or bool(grading_ids(at.stores, at.campaign))

    owners = {
        at.cycle_dir: (at.stores, at.cycle)
        for key, at in answering.items()
        if walk.read(campaign_at[key], partial(gradable, at))
    }
    named = None if graded_by is None else held[graded_by.key]
    if graded_by is not None and named is None:
        raise BadRequestError(f"`graded_by` {graded_by.key!r} names no campaign to read an evaluator off.")
    if isinstance(named, PotterError):
        raise named
    grader = comparison_grader(owners, named and (named.stores, named.cycle)) if owners else None
    # A subject the grader leaves apart is unread beside the rest, never a refusal of the read.
    ungraded = {k: grader.apart[at.cycle_dir] for k, at in answering.items() if grader and at.cycle_dir in grader.apart}
    reads: dict[str, _SubjectRead] = {}
    for key, at in answering.items():
        if key in ungraded:
            continue
        spec = wanted[key]
        read = partial(_read_subject, at, spec)
        # A lens grades through the campaign's resolved config, which no signature here covers.
        if not spec.lens:
            read = partial(
                derived,
                ("evidence_subject", at.campaign_dir, spec.key),
                of=[at.root_ledger],
                sig=(_folded(at).version, at.name),
                compute=read,
                awaits=lambda found: found is not None and found.awaits(),
                replies=at.stores.evaluator_reuse.signature,
            )
        if (found := read_in(spec, read)) is None:
            continue
        reads[key] = found

    unread = {key: walk.unreadable.get(campaign_at.get(key, key)) for key in sorted(asked_for)}
    why = {key: f"could not be read: {fault}" for key, fault in unread.items() if fault is not None} | ungraded
    if grader is None or not reads:
        if len(wanted) == 1 and (fault := unread[next(iter(wanted))]) is not None:
            raise fault
        other = "".join(f" {key}: {said.rstrip('.')}." for key, said in why.items())
        raise BadRequestError(
            f"None of {', '.join(sorted(wanted)) or 'the subjects named'} has scored rows to read.{other} "
            "A campaign answers here once its origin has run, a cycle once its branch has, a "
            "candidate once it has been measured; one that does not exist answers never."
        )
    available = available_channels({key: found.channels for key, found in reads.items()}) | frozenset(
        grader.evaluator.facts.parts
    )
    spec_metric, compiled = resolve_metric(metric, available, grader.evaluator.part("fitness"))
    refuse_reply_read(compiled, grader.evaluator)

    measurand = metric_measurand(spec_metric, compiled, grader.evaluator)
    # Its map is the grader's, and a part the metric reads weighs its cells by its own origin's rows.
    anchored = {key for key, found in reads.items() if not reads_as_filed(found.head.point.sheet.evaluator, measurand)}
    rows = [
        _reading_row(
            answering[key],
            wanted[key],
            found,
            compiled,
            read_as_graded=key not in anchored,
            metric=spec_metric,
            include_winner_chain=include_winner_chain,
            include_config=include_config,
        )
        for key, found in reads.items()
    ]
    # Every campaign has a C1.1: a candidate two of them here would call alike is named with its own.
    names = Counter(label for label, _ in {(r.label, campaign_at[r.key]) for r in rows if r.kind == "candidate"})
    for r in rows:
        if r.kind == "candidate" and names[r.label] > 1:
            r.label = f"{answering[r.key].name} · {r.label}"
    rows.sort(key=lambda r: (r.created_at, r.round, r.key))
    rows = stamp_comparable(rows)
    # Not behind `include_config`: that flag gates serving the map, and the factors need levels on every read.
    levels = levels_by_subject(rows, {k: _config_of(found.head.point) for k, found in reads.items()})
    rows = [r.model_copy(update={"levels": levels[r.key]}) for r in rows]

    members = {key: _member(answering[key].cycle.hop, wanted[key], found) for key, found in reads.items()}
    unranked: list[tuple[float | None, RankedEdit]] = []
    if include_ranking:
        for row in (r for r in rows if r.kind == "campaign"):
            anchor = "" if (report := reads[row.key].head.point.concluded) is None else report.sp_hash
            cycle = answering[row.key].graded()
            unranked += _campaign_edits(
                cycle, members[row.key], measurand, anchor_hash=anchor, campaign_label=row.label
            )

    edits = _ranked(unranked, f"edits:{measurand.key}")
    scored = {r.key: r.values for r in rows if r.values}
    decomposition = variance(scored, measurand.unit)
    reading = metric_reading(
        spec_metric,
        rows,
        available,
        members=members,
        measurand=measurand,
        evaluator=grader.evaluator,
        graded_by=graded_by and graded_by.key,
    )
    arms = [
        HeadToHeadEntry(r.key, r.human_intervened, answering[r.key].stores, campaign_of[r.key])
        for r in _campaign_channels(rows, campaign_at)
    ]
    answer = Evidence(
        evaluator_id=grader.evaluator.id,
        subjects=rows,
        subjects_read=sum(1 for r in rows if r.n_cells),
        branch_subjects=sum(1 for r in rows if r.kind != "campaign"),
        comparability=comparability(rows),
        head_to_head=head_to_head(arms, grader, walk, frozenset(campaign_at.values())),
        metric=reading,
        unread_subjects=sorted(asked_for - {r.key for r in rows if r.values}),
        factors=factors(rows, levels, spec_metric),
        grid=grid_reading(rows, levels, spec_metric, grid) if grid else None,
        replicates=replicates(rows, campaign_of),
        variance=decomposition,
        power=power(decomposition, rows),
        ranking_computed=include_ranking,
        edits=edits,
    )
    chain_points = sum(len(r.winner_chain or ()) for r in rows) if include_winner_chain else None
    why |= dict.fromkeys(anchored, "read on its own origin's scale under this metric, which no other's shares")
    # Beside another campaign such a one is apart (`comparison_grader`).
    whole = next((r for r in rows if alone and r.kind == "campaign"), None)
    graders = (
        None
        if whole is None
        else walk.read(
            campaign_at[whole.key], partial(grading_ids, answering[whole.key].stores, answering[whole.key].campaign)
        )
    )
    split = whole.label if whole is not None and graders is not None and len(graders) > 1 else None
    answer.said += _said(answer, spec_metric.unit, why, split, chain_points, order_confound(rows))
    return answer


def _campaign_channels(rows: list[SubjectReading], campaign_at: Mapping[str, str]) -> list[SubjectReading]:
    """One row per campaign: each reads that campaign's result, so a second pairs it with itself."""
    chosen: dict[str, SubjectReading] = {}
    for r in rows:
        if r.kind == "candidate" or r.mask is not None:
            continue
        ident = campaign_at[r.key]
        if ident not in chosen or (r.kind == "campaign" and chosen[ident].kind != "campaign"):
            chosen[ident] = r
    picked = {r.key for r in chosen.values()}
    return [r for r in rows if r.key in picked]


class _Located(NamedTuple):
    """The address resolved ONCE by `_at` — inner tree, campaign manifest, campaign dir, cycle dir."""

    stores: Stores
    campaign: Campaign
    campaign_dir: Path
    cycle_dir: Path

    @property
    def cycle(self) -> CampaignCycle:
        return CampaignCycle(self.campaign, self.cycle_dir.name)

    @property
    def root_ledger(self) -> Path:
        return self.stores.campaigns.ledger(self.campaign.root_hop)

    @property
    def name(self) -> str:
        return root_name(self.stores, self.campaign)

    def graded(self) -> _Cycle:
        hop, graded_under = self.cycle.hop, resolved(self.stores, self.cycle).evaluator
        cells = LineCells(self.stores, line_walks(self.cycle_dir, moment=None), graded_under)
        return _Cycle(self.stores, hop, self.stores.campaigns.read(hop, STANDING_ROUNDS), cells)


# Each subject by its key: `None` for an address naming nothing, its fault for a campaign that does not read.
type Locations = Mapping[str, _Located | PotterError | None]


def _at(stores: Stores, spec: Subject) -> _Located | PotterError | None:
    """An address that names nothing answers `None`; a deleted campaign, and one whose manifest does not read, its
    fault, which refuses it alone."""
    try:
        leaf, _ = inner_tree(stores, spec.inside), spec.cycle_id and validate_path_component(spec.cycle_id)
    except BadRequestError, NotFoundError, ValueError:
        return None
    campaign_dir = next((d for d in leaf.campaigns.iter_campaign_dirs() if d.name == spec.campaign_id), None)
    if campaign_dir is None:
        return None
    try:
        campaign = leaf.campaigns.campaign(spec.campaign_id)
    except CAMPAIGN_UNREAD as fault:
        return fault
    # The root cycle by the manifest, never a directory walk: a fork sits beside it.
    cycle_id = spec.cycle_id or campaign.root_cycle_id
    return _Located(leaf, campaign, campaign_dir, campaign_cycles_dir(campaign_dir) / cycle_id)


def _folded(at: _Located) -> FoldedLogs:
    """Its campaign's stamps: the archive, the manifest and the ledger it reads are its writers'."""
    return spend_logs(at.stores, [at.campaign.campaign_id])


def located(stores: Stores, subjects: Iterable[Subject]) -> Locations:
    """Each subject at its address, by its key."""
    return {spec.key: _at(stores, spec) for spec in subjects}


def _beside(at: _Located) -> FoldedLogs:
    """Its campaign's, and those of every root it stands beside, as the campaign's one reading holds them
    (`command_reading.py::roots_read`): what holds each standing one, and each unminted one's place, off the box log; and
    the unminted ones of the campaign its answer starts them again in."""
    own = {at.campaign.campaign_id}
    if (line := at.stores.campaigns.standing(at.campaign)) is None:
        return spend_logs(at.stores, own)
    roots = roots_read(at.stores, line.campaign_name)
    standing = roots.standing.values()
    unminted = unminted_roots(at.stores, [line.campaign_name, unseen_campaign(line.campaign_name)])
    places = ((seat, root.command_id if isinstance(root, RefusedRoot) else root) for seat, root in unminted.items())
    return FoldedLogs.of(
        (
            spend_logs(
                at.stores,
                own | {one.campaign_id for one in roots.unread.values()} | {one.root.campaign_id for one in standing},
            ),
            FoldedLogs((), unmarked=tuple(places)),
            # The box log marks both: *at* stands here, so one of these names it.
            *(producer_of(at.stores, one.live) for one in standing),
        )
    )


def evidence_logs(stores: Stores, held: Locations, dataset: str) -> FoldedLogs:
    """What a read of the subjects *held* folds: each one's campaign and the roots it stands beside, a subject naming
    none that reads its store, whose mint or repair may make it, a pool's store, every manifest of which picks its members, and the
    account, whose log says which root stands where and whose datasets price the answer's commands."""
    pool = () if not dataset else (spend_logs(inner_tree(stores, parse_pool(dataset)[1])),)
    each = (_beside(at) if isinstance(at, _Located) else store_logs(stores) for at in held.values())
    return FoldedLogs.of((*each, account_version(stores), *pool))


def _answers(at: _Located, spec: Subject) -> bool:
    head = _resolve_head(at, spec)
    return head is not None and bool(head.point.sheet)


def _read_subject(at: _Located, spec: Subject) -> _SubjectRead | None:
    head = _resolve_head(at, spec)
    if head is None or not head.point.sheet:
        return None
    return _SubjectRead(head, cell_channels(head.point.sheet), *_cycle_basis(at.stores, at.cycle, head.point.round))


def _member(hop: CycleHop, spec: Subject, read: _SubjectRead) -> SubjectMember:
    point, cycle = read.head.point, read.cycle
    arm = ArmName(key=ArmKey(point.candidate_id), round=point.round, label=point.label)
    return SubjectMember(
        _member_rows((*spec.inside, hop), arm, point.sheet, cycle.instrument_id, cycle.dataset_hash),
        masked=spec.samples is not None,
    )


def _member_rows(
    path: CyclePath, arm: ArmName, sheet: CellSheet, instrument_id: str, dataset_hash: str | None
) -> MemberRows:
    """A read of what its campaigns already paid for, on the bank its cycle drew: a report member that bought nothing."""
    pairs = RoundPairs(path=path, instrument_id=instrument_id, dataset_hash=dataset_hash, measurands=())
    return pairs.member(arm.key, sheet, name=arm, role=None, cut=False, report=0)


def _resolve_head(at: _Located, spec: Subject) -> _Head | None:
    cycle = at.graded()
    index = at.stores.campaigns.load(cycle.hop, moment=None)
    scenario, chain = (None, None)
    if spec.kind == "campaign":
        point: _ChainPoint | None = cycle.point(0)
    elif spec.lens:
        if (read := _scenario(at.stores, spec, cycle)) is None:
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
    masked = _masked(point, cycle.mask(spec.samples))
    origin = spec.kind == "campaign"
    # Two campaigns of one setup share a cycle id, so a branch head is named with its campaign.
    return _Head(
        label=at.name if origin else f"{at.name} · {spec.cycle_id}" if spec.kind == "cycle" else point.label,
        created_at=at.campaign.created_at if origin else "" if index is None else index.created_at,
        point=masked,
        authorship=masked.arm.state.individual.lineage.source,
        human_intervened=index is not None and index.human_intervened,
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
    record = load_mask_record(stores, spec.campaign_id, spec.samples, lens=spec.lens)
    if (recorded := next((c for c in record.cycles if c.cycle_id == spec.cycle_id), None)) is None:
        return None
    steps = scenario_spine(recorded)
    if not (points := [p for s in steps if (p := cycle.point(s.round, candidate_id=s.scenario_key))]):
        return None
    last = steps[-1]
    parted = last.scenario_key != last.recorded_key
    keys = cycle.mask(spec.samples)
    return (
        scenario_said(
            spec.lens.spelling if spec.lens else None,
            recorded_winner_key=last.recorded_key,
            scenario_winner_key=last.scenario_key,
            first_divergent_round=last.round if parted else None,
            invariant_rounds=len(steps) - 1 if parted else len(steps),
            # The cycle's, not the chain's: the chain stops at the parting.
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


def _config_of(point: _ChainPoint) -> dict[str, str]:
    return loci_text(point.arm.state.individual.loci())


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
    lead: bool


# In display order.
SIDE_CHANNELS: dict[str, _SideChannel] = {
    "target_prompt_chars": _SideChannel("prompt length", None, lead=True),
    "latency": _SideChannel("avg time / cell", "seconds", lead=True),
    "cost": _SideChannel("avg cost / cell", "usd", lead=False),
    "tokens": _SideChannel("avg tokens / cell", "tokens", lead=False),
}


def _cell_means(channels: dict[str, dict[str, float]]) -> list[CellMean]:
    means: list[CellMean] = []
    for channel, side in SIDE_CHANNELS.items():
        if carried := [cell[channel] for cell in channels.values() if channel in cell]:
            mean = sum(carried) / len(carried)
            text = f"{round(mean):,} chars" if side.unit is None else level_text(mean, side.unit)
            means.append(CellMean(key=channel, label=side.label, value=mean, text=text, lead=side.lead))
    return means


def _spend_to_round(stores: Stores, hop: CycleHop, by_round: Mapping[int, SpendRollup], rnd: int) -> BilledSpend | None:
    """The bill through round *rnd*: each round's rollup, a round none covers adding nothing only where every
    candidate of it is served the empty bill under the dashboard's own rule (`ArmReading.served`); else unknown."""
    total = SpendRollup()
    unread = [r for r in range(rnd + 1) if r not in by_round]
    if unread:
        dashboard = stores.campaigns.read(hop, DASHBOARD)
        graded = stores.campaigns.read(hop, VERIFY_LEDGER).graded
        closed = {} if dashboard is None else {row.round: row for row in dashboard.rounds}
        for r in unread:
            if r not in closed:
                return None
            for row in closed[r].candidates:
                verify = None if (got := graded.get(row.reading.arm.key)) is None else got[1]
                if row.reading.served(verify, None).spend is None:
                    return None
    for r in range(rnd + 1):
        if (rollup := by_round.get(r)) is not None:
            total.absorb(rollup)
    return BilledSpend.of(total.by_kind)


def _cycle_basis(
    stores: Stores, at: CampaignCycle, rnd: int
) -> tuple[SubjectCycle, JudgingRuler | None, BilledSpend | None]:
    campaign, hop = at.campaign, at.hop
    scanned = stores.campaigns.read(hop, STANDING_ROUNDS)
    standing, series = scanned.rounds, scanned.level_series
    spent = stores.campaigns.spend(hop, LEDGER_SPEND)
    drawn = drawn_partition(stores.campaigns, hop)
    opt = cycle_config(stores, at).config.optimization
    scale = None if series is None else restamped(stores.ruler, series.stamp, n_min=opt.elimination_n_min)
    cycle = SubjectCycle(
        address=stores.campaigns.subject(hop).address,
        arm_id=campaign.treatment.digest,
        dataset_hash=drawn.dataset_hash,
        dataset_name=campaign.dataset_name,
        instrument_id=drawn.instrument_id,
        rounds_scored=closed_after_origin(list(standing)),
    )
    return cycle, scale, _spend_to_round(stores, hop, spent.by_round, rnd)


def _reading_row(
    at: _Located,
    spec: Subject,
    read: _SubjectRead,
    compiled: CompiledExpression,
    *,
    read_as_graded: bool,
    metric: MetricSpec,
    include_winner_chain: bool,
    include_config: bool,
) -> SubjectReading:
    head, channels = read.head, read.channels
    values = compiled.cells(head.point.sheet) if read_as_graded else {}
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
        models=state.individual.pipeline_params.models,
        created_at=head.created_at,
        comparable=None,
        comparable_note="",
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
        config=_config_of(head.point) if include_config else None,
        authorship=head.authorship,
        human_intervened=head.human_intervened,
        status=state.state,
        expected_samples=None if isinstance(state, Proposed) else state.expected_samples,
        cached_samples=None if head.point.concluded is None or (fold := head.point.arm.fold) is None else fold.cached,
        ability=None if read.scale is None else read.scale.frontier(head.point.sheet),
        round=head.point.round,
        spend_to_round=read.spend_to_round,
        cell_means=_cell_means(channels),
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
    cycle: _Cycle, origin: SubjectMember, measurand: Measurand, *, anchor_hash: str, campaign_label: str
) -> list[tuple[float | None, RankedEdit]]:
    """Each edit beside its lift over the origin: its level on the elections' ladder, since a round draws rows the origin
    never read; its own pair's where that ladder answers another read (another metric, a mask, another foot)."""
    address = origin.rows.address
    hop = address.path[-1]
    accums: dict[str, _Accum] = {}
    for (round_num, cand_id), arm in cycle.walked.arms.items():
        state = arm.state
        if not isinstance(state, Concluded) or state.sp_hash == anchor_hash:
            continue
        acc = accums.setdefault(state.sp_hash, _Accum(arm_name(cand_id, state, round_num)))
        if all(p.candidate_id != cand_id for p in acc.provenance):
            acc.sheet = acc.sheet.merged(cycle.sheet(cand_id))
        acc.provenance.append(
            EffectProvenance(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=round_num, candidate_id=cand_id)
        )
    levels, _, parts = ladder = cycle.stores.campaigns.lift_levels(hop)
    on_ladder = (ladder.foot, parts) == (address.individual_id, measurand.parts) and measurand.key in parts

    def lift(edit: RankedEdit) -> float | None:
        if on_ladder and not origin.masked:
            return next((levels[p.candidate_id] for p in reversed(edit.provenance) if p.candidate_id in levels), None)
        return edit.reading.headline.estimate.value if edit.reading.state is ReadingState.READ else None

    edits = [
        RankedEdit(
            sp_hash=sp_hash,
            campaign_id=hop.campaign_id,
            campaign_label=campaign_label,
            label=acc.arm.label,
            provenance=acc.provenance,
            reading=pair_subjects(
                origin,
                SubjectMember(
                    _member_rows(address.path, acc.arm, acc.sheet, origin.rows.instrument_id, origin.rows.dataset_hash),
                    masked=False,
                ),
                measurand,
            ),
            rank=None,  # placed by `_ranked`, once every edit is read
        )
        for sp_hash, acc in accums.items()
    ]
    return [(lift(edit), edit) for edit in edits]
