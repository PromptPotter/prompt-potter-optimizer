import asyncio
import functools
from collections.abc import AsyncIterator, Iterator, Mapping, Sequence
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, replace
from typing import Any, Literal

from promptpotter.application.bench.fork import fork_config, fork_edge, taken_arm
from promptpotter.application.config_map import measured_address
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    RunnableDefinition,
    committed_task_context,
    declare_run,
    draft_definition,
    effective_config,
)
from promptpotter.application.datasets.draft_build import draft_task_context
from promptpotter.application.datasets.origin_readiness import FieldGap
from promptpotter.application.datasets.prompts import starting_point
from promptpotter.application.datasets.startability import upload_source
from promptpotter.application.initialization.roots import bare_name, elected, root_name, stands_in, start_of
from promptpotter.application.initialization.wiring import (
    bind_resolution,
    declare_run_wiring,
    init_services,
    laid_session,
)
from promptpotter.application.intelligence.block_pool import names_set, pool_entries
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.origin import resolve_origin_opt_search_point
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    cycle_config,
    defaults_drift,
    draft_source,
    drawn_partition,
    resolved,
)
from promptpotter.application.preflight import (
    refuse_off_contract,
    refuse_off_tier,
    refuse_pass_too_large,
    refuse_search_split_below_round,
    refuse_unfit_pipeline,
    route_refusal,
    unpriced_refusal,
)
from promptpotter.application.scoring.sample_measurement import measured_cell_price, refuse_unsendable
from promptpotter.application.session import Launch, Session
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import HELD_OUT_SHARE, BankPartition, bench_split, partition_bank
from promptpotter.domain.campaign import (
    BenchSet,
    Campaign,
    CampaignCycle,
    Compare,
    Optimize,
    Purpose,
    RunDeclaration,
    RunSpec,
    bench_set_of,
    graded_apart,
    most_share,
)
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig
from promptpotter.domain.change import moved_text, moved_value, taken_over
from promptpotter.domain.checkin_draft import DraftFile, UploadBasis
from promptpotter.domain.command_events import CampaignRootRecord, CommandLanded, draft_subject
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_config import CycleConfig, LaidSpan
from promptpotter.domain.cycle_paths import ArmKey, CycleHop, Subject, validate_path_component
from promptpotter.domain.cycle_state import LAUNCH_WIRING, RESOLVED_RUN
from promptpotter.domain.draft_edit import RootStart
from promptpotter.domain.layer_fold import Layer, patch_between
from promptpotter.domain.opt_search_point import Author, IndividualLineage, NodePrompt, OptSearchPoint, wrote
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.pipeline_params import CellIdentity, laid_calls, moved_leaves
from promptpotter.domain.pipeline_schema import KeyLock, closing
from promptpotter.domain.pool import BlockPool, DemoPool
from promptpotter.domain.records.lineage import CutRead, CycleMintedRecord, CycleStart
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import BackendRevision, DefaultsDrift
from promptpotter.domain.search_point import JobSearchPoint, TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.store.cycle_log import append, mint_cycle
from promptpotter.infrastructure.store.dataset_access import (
    DatasetFraming,
    DefinitionDocuments,
    own_definition,
    state_fixed_answers,
    write_own_definition,
)
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.answer_text import truncate
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import CellUnscoreableError, ConflictError, OperatorInputError, PlainAct
from promptpotter.shared.hashing import stable_hash


def root_cycle_id_of(origin_hash: str, declaration: RunDeclaration) -> str:
    """The root cycle's id: its origin and measured knobs. It names the cycle's directory; nothing is filed under it."""
    return f"cycle_{stable_hash([origin_hash, measured_address(declaration)], length=12)}"


def runnable_partition(session: Launch, dataset: Sequence[Sample]) -> BankPartition:
    """The partition a run walks, every refusal it owes on its connector asked before anything is paid or written."""
    res = session.bound_resolution
    campaign_config, schema, selected = res.cycle.config, res.chain, res.optimizer
    refuse_unfit_pipeline(res)
    refuse_off_contract(res.params, schema)
    partition = partition_bank(dataset, campaign_config.dataset_split, seed=campaign_config.run_seed)
    refuse_search_split_below_round(res, len(partition.search))
    refuse_pass_too_large(session, partition)
    # At load no demo row is known, so its paths are asked here.
    if strays := set(selected.in_play(DemoPool)) - {"*", *(row.key for row in partition.demo)}:
        said = f"demo_pool.active names {sorted(strays)}, which the demo partition lacks"
        raise OperatorInputError(said, code="optimizer_overlay")
    if (refused := route_refusal(res)) is not None:
        raise refused
    return partition


@dataclass(frozen=True)
class CyclePlan:
    """What a mint writes and a resume checks, every refusal already asked of what the cycle runs."""

    spec: RunSpec
    # A comparison's names no ruler version until its mint fences it (`_fenced`).
    purpose: Purpose
    origin: OptSearchPoint
    partition: BankPartition
    # The draw every later read of the cycle restores, written by the seam that mints it.
    drawn: PartitionRecord
    # Configured as the declaration runs; a mint binds it to the cycle, a resume plans it bound.
    session: Launch
    # THE budget it is refused on, priced on and runs on: as declared until its admission answers it (`under`).
    budget: Budget
    # The campaign it joins and its name there; no name is its own `campaign_id`, which its mint claims.
    campaign_name: str | None = None
    label: str | None = None
    # The root it copies.
    copied: Campaign | None = None
    # Each root of its campaign whose place its act's roots take, by campaign id.
    places: frozenset[str] = frozenset()
    # The draft whose ledger paid toward it before it stood, which its mint adopts.
    adopting: str | None = None

    @property
    def cycle(self) -> CycleConfig:
        return self.session.bound_resolution.cycle

    @functools.cached_property
    def origin_point(self) -> JobSearchPoint:
        """The origin as it is SENT, its reply form and labels rendered: what a price or a cap reads."""
        schema, framing = self.session.bound_resolution.declared, self.session.framing
        return PointContext(schema=schema, framing=framing, demo=self.partition.demo).job(self.origin)

    @functools.cached_property
    def origin_hash(self) -> str:
        """What the origin SENDS over its search rows, which two declarations on one origin share; under what identity
        its backend answers is no part of it."""
        return self.origin_point.content_hash(list(self.partition.search), answer_terms=self.session.answer_terms)[:12]

    @property
    def declaration(self) -> RunDeclaration:
        return RunDeclaration(spec=self.spec, purpose=self.purpose)

    @property
    def cycle_id(self) -> str:
        return root_cycle_id_of(self.origin_hash, self.declaration)

    @property
    def treatment(self) -> Treatment:
        """The selection every refusal was asked of, hashed into `Campaign.treatment`."""
        return self.session.optimizer.treatment(self.cycle.config)

    def framed(self, framing: TaskDecomposition) -> CyclePlan:
        return replace(self, session=bind_resolution(self.session.framed(framing), self.cycle))

    def held_out_passes(self, rounds: int | None) -> int | None:
        """The most passes over its held-out rows its limit covers in *rounds*, sent by its trigger or on a press: the
        start prompt's, and one for each pick its end grades; ``None`` where nothing bounds them."""
        # A start no round follows is what it elects, so one pass grades both.
        each = self.cycle.config.bench_trigger == "every_adoption" or rounds == 0
        return 2 if not each else None if rounds is None else 1 + rounds

    @property
    def held_out_paid(self) -> int:
        """The held-out rows `HELD_OUT_SHARE` of its budget pays for in every pass (`held_out_passes`, the two it is sure
        of where nothing bounds them), at the archive's price of a cell: all of them where it holds none."""
        session, rows, usd = self.session, len(self.partition.bench), self.budget.usd
        cell = measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)
        if not rows or usd is None or cell is None:
            return rows
        paid = HELD_OUT_SHARE * usd / (self.held_out_passes(self.budget.rounds) or 2)
        return rows if paid >= rows * cell.usd else max(1, int(paid / cell.usd))

    def holding_out(self, rows: int) -> CyclePlan:
        """It with its held-out rows cut to *rows* of them."""
        if rows >= len(self.partition.bench):
            return self
        partition = self.partition.asking(rows, seed=self.cycle.config.run_seed)
        bench_rows = bench_split((s.key for s in partition.bench), self.session.bank.dataset_hash)
        cut = self.drawn.model_copy(update={"bench_ids": [s.id for s in partition.bench], "bench_rows": bench_rows})
        return replace(self, partition=partition, drawn=cut)


def plans_under(plans: Sequence[CyclePlan], budgets: Sequence[Budget]) -> list[CyclePlan]:
    """One start's *plans*, each on the budget its admission answers, a mint's held-out rows cut to those the least of
    them pays for (`CyclePlan.held_out_paid`): roots read against each other are graded on the same rows, so one that
    joins standing roots keeps theirs (`root_plans`)."""
    on, first = [replace(plan, budget=budget) for plan, budget in zip(plans, budgets, strict=True)], plans[0]
    if first.copied or isinstance(first.session, Session) or _read_beside(first):
        return on
    rows = min(plan.held_out_paid for plan in on)
    return [plan.holding_out(rows) for plan in on]


def resumed_session(plan: CyclePlan) -> Session:
    """A resume's plan, configured on the bound cycle it resumes (`resolve_resume`)."""
    assert isinstance(plan.session, Session), "a resume plans on its bound cycle"
    return plan.session


def run_spec(session: Launch, campaign_config: CampaignConfig, purpose: Purpose) -> RunSpec:
    """Every door's ONE spec; a compare run searches prompts alone."""
    if not isinstance(purpose, Optimize):
        narrowed = _prompt_axes_only(session, campaign_config)
        campaign_config = campaign_config.model_copy(update={"optimizer_narrowing": narrowed})
    return declare_run(
        campaign_config,
        root=session.store.root,
        dataset_hash=session.bank.dataset_hash,
        connector=session.dataset.connector,
    )


def resolve_cycle_plan(
    session: Launch,
    config: CampaignConfig,
    purpose: Purpose,
    dataset: Sequence[Sample],
    *,
    start: CycleStart | None = None,
    stood: Resolution | None = None,
    typed: tuple[RootStart, str] | None = None,
) -> CyclePlan:
    """*typed*: the root whose own prompts lie over what *start* runs, and the press that typed them."""
    if start is not None and start.came_from is not None:
        source = root_source(session.store, start.came_from)[1]
        stood = stood or replace(resolved(session.store, source.root_cycle), reads_menu=True)
        ran = session.store.campaigns.read(source.root_hop, RESOLVED_RUN)
        # The origin it starts from is sent under its campaign's framing, not its dataset's.
        if ran is not None and ran.read.laid.framing and config.task_framing != "off":
            session = session.framed(ran.read.laid.framing)
    spec = run_spec(session, config, purpose)
    # The one span the mint writes, so the cycle is what it reads back as.
    cycle = CycleConfig.laid(effective_config(spec, session.store.root), [LaidSpan(start=start)])
    if typed is not None and (prompts := typed[0].origin_prompts):
        nodes = bind_resolution(session, cycle).bound_resolution.declared.prompt_nodes()
        handed = starting_point(session.dataset, nodes, cycle)
        start = start or CycleStart()
        start = start.model_copy(update={"origin_prompts": {**start.origin_prompts, **prompts}})
        cycle = _credited(cycle.model_copy(update={"spans": (LaidSpan(start=start),)}), handed, typed[1])
    plan = _pool_kept(_planned(session, spec, purpose, dataset, cycle))
    refuse_off_tier(plan.session.bound_resolution, stood, session.store)
    return plan


def _credited(cycle: CycleConfig, ran: OptSearchPoint, press: str) -> CycleConfig:
    """THE credit of a start's text, a root's or a fork's: *cycle*'s own start by whoever wrote *ran*, the text that would
    have run without *press*, and by *press* what it made of that; as it is where it states none."""
    *above, own = cycle.spans
    if own.start is None or not (own.start.origin_prompts or own.candidate):
        return cycle
    pressed = wrote(Author(kind="person", name=press), ran.prompts, ran.prompts | own.start.origin_prompts)
    start = own.start.model_copy(update={"written": [*ran.lineage.variations, *pressed]})
    return cycle.model_copy(update={"spans": (*above, own.model_copy(update={"start": start}))})


def _pool_kept(plan: CyclePlan) -> CyclePlan:
    """A start's alone, on what its paths keep: any other plan runs what its line's mints filed."""
    session = plan.session
    if not (paths := session.optimizer.in_play(BlockPool)):
        return plan
    earlier = [path for path in paths if not names_set(path)]
    if earlier and ((inner := session.store.campaigns.inner) or isinstance(plan.purpose, Compare)):
        who = "an inner run of a self-optimization" if inner else "an arm of a comparison"
        raise OperatorInputError(
            f"{who} draws on no earlier run: drop {earlier} from block_pool.active", code="optimizer_overlay"
        )
    cycle = plan.cycle.drawing(pool_entries(session.store, paths, plan.drawn.answer_space))
    return replace(plan, session=session.on(replace(session.bound_resolution, cycle=cycle)))


def _planned(
    session: Launch, spec: RunSpec, purpose: Purpose, dataset: Sequence[Sample], cycle: CycleConfig
) -> CyclePlan:
    configured = bind_resolution(session, cycle)
    res = configured.bound_resolution
    partition = runnable_partition(configured, dataset)
    origin = resolve_origin_opt_search_point(
        session.store.root.home,
        dataset=session.dataset,
        cycle=cycle,
        pipeline_params=configured.pipeline_params,
        schema=res.declared,
    )
    # A smaller demo pool, or one another seed ranked, leaves a shot out of it.
    shots = {key for prompt in origin.prompts.values() for key in prompt.shots}
    if strays := shots - {row.key for row in partition.demo}:
        raise OperatorInputError(
            f"the prompt this starts from quotes {len(strays)} example row(s) this split keeps outside its demo pool, "
            "where they may be graded: start it on the split it was found on",
            code="pipeline_config_invalid",
        )
    plan = CyclePlan(
        spec=spec,
        purpose=purpose,
        origin=origin,
        partition=partition,
        # Slots in the session's bank, whichever rows of it the caller hands in.
        drawn=PartitionRecord.of(
            partition,
            facts=session.bank_facts,
            instrument_id=configured.instrument_id,
            cell_identity=configured.cell_identity,
            dataset=session.measured_dataset,
        ),
        session=configured,
        budget=cycle.config.optimization.budget,
    )
    refuse_unsendable(configured, plan.origin_point, partition.search)
    return plan


def refuse_unstartable(plan: CyclePlan, *, owed: str | None) -> None:
    """What *plan* is refused under its budget: a route no rate prices under a dollar cap; and a member the rounds walk
    stating the task in its call (`NodeMember.asks_task`) where *plan* holds no word of it: no framing, none *owed* that
    its launch pays for, no reply form its origin asks. No round, none walks."""
    session, res = plan.session, plan.session.bound_resolution
    if (refused := unpriced_refusal(res, plan.budget)) is not None:
        raise refused
    asking = [m.name for m in res.optimizer.plan.first_walk if m.asks_task]
    if owed or session.framing or not asking or plan.budget.rounds == 0:
        return
    if any(plan.origin.reply_asked(node) for node in res.chain.prompt_nodes()):
        return
    off = res.cycle.config.task_framing == "off"
    said = "drop `task_framing: off`, which sends no description" if off else "state it as the task description"
    raise OperatorInputError(
        f"optimizer {res.optimizer.name!r} tells its model what the task is ({', '.join(asking)}), and this start says "
        f"it nowhere: what does a prompt of this task have to do? Answer it: {said}",
        code="optimizer_unfit_pipeline",
    )


class ConfigDriftError(ConflictError):
    code = "config_drift"

    def __init__(
        self,
        campaign: Campaign,
        *,
        current_hash: str,
        drift: DefaultsDrift | None,
        floors_moved: list[str],
        revision_moved: str | None,
        identity_moved: list[str],
        rows_moved: list[str],
    ) -> None:
        # What moved under an unmoved origin: each alone refuses, as a moved origin does.
        self.moved = bool(floors_moved or revision_moved or identity_moved or rows_moved)
        stored = campaign.root_content_hash
        named = ", ".join(truncate(" ".join(row.split()), 80) for row in rows_moved[:5])
        named += f" and {more} more" if (more := len(rows_moved) - 5) > 0 else ""
        super().__init__(
            f"campaign {campaign.campaign_id} no longer runs as minted"
            f"{'' if stored == current_hash else f' (origin {stored}, now {current_hash})'}"
            f"{f' (its panel no longer holds {named} as drawn)' if rows_moved else ''}: revert the edit, "
            f"or start a fresh campaign on {campaign.dataset_name}; this launch changed nothing of it",
            details={
                "campaign_id": campaign.campaign_id,
                "stored_hash": stored,
                "current_hash": current_hash,
                "defaults_moved": None if drift is None else drift.moved(),
                "floors_moved": floors_moved,
                "backend_revision_moved": revision_moved,
                "identity_moved": identity_moved,
                "rows_moved": rows_moved,
            },
            # A fresh campaign on the same dataset, which every door words.
            next_acts=(NextAct(kind=CommandKind.MINT_CAMPAIGN, field="dataset_name", value=campaign.dataset_name),),
        )


def _revision_moved(recorded: BackendRevision | None, running: BackendRevision | None) -> str | None:
    """``None`` where nothing recorded one: an unknown revision names no move."""
    ran = None if recorded is None else recorded.reported
    now = None if running is None else running.reported
    return None if ran is None or ran == now else moved_text(moved_value("backend revision", ran, now))


def _rows_moved(session: Session) -> list[str]:
    """Each row its cycle drew that the panel this launch opened with cannot measure, by its query."""
    client, moved = session.backend_client, list[str]()
    if (entry := client.connector.panel_entry) is not None:
        for row in session.drawn.bank:
            try:
                entry(client.workload, row)
            except CellUnscoreableError:
                moved.append(row.query)
    return moved


def resolve_resume(
    session: Session, campaign: Campaign, dataset: Sequence[Sample], *, forking: tuple[CycleConfig, str] | None = None
) -> CyclePlan:
    """*session*'s cycle planned as it runs now, or, *forking*, the fork of it laid before its cut
    (`bench/fork.py::fork_config`) and the press that asks it, refused where the campaign drifted alike."""
    plan, drift = _resumed(session, campaign, dataset)
    if drift.details["stored_hash"] != drift.details["current_hash"] or drift.moved:
        raise drift
    if forking is None:
        return plan
    (laid, press), ran = forking, plan.origin
    if (cut := laid.spans[-1].cut) is not None and cut.candidate is not None:
        standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
        edge = fork_edge(standing, cut.candidate.round, cut.candidate)
        lineage = IndividualLineage(variations=taken_arm(standing, session.hop, edge))
        ran = standing.at(edge.round).arms[edge.arm].state.individual.model_copy(update={"lineage": lineage})
    declared = campaign.declaration
    return _planned(session, declared.spec, declared.purpose, dataset, _credited(laid, ran, press))


def _resumed(session: Session, campaign: Campaign, dataset: Sequence[Sample]) -> tuple[CyclePlan, ConfigDriftError]:
    """*session*'s cycle planned as it runs now, beside what moved under it: each asker refuses on its own share."""
    declared = campaign.declaration

    def resumed(bound: Session) -> CyclePlan:
        cycle = cycle_config(bound.store, CampaignCycle(campaign, bound.cycle_id))
        return _planned(bound, declared.spec, declared.purpose, dataset, cycle)

    plan = checked = resumed(session)
    if session.hop != campaign.root_hop:
        # A fork's start is its cycle's declared delta: the root's own content is what is checked.
        checked = resumed(session.bound(campaign.root_cycle))
    # What a launch resolved is the run's it resumes, against that run's cycle as now planned; the origin and the cells
    # it shares are the campaign's.
    campaigns = session.store.campaigns
    recorded = campaigns.read(session.hop, RESOLVED_RUN)
    launch = campaigns.read(session.hop, LAUNCH_WIRING)
    wired = None if launch is None else launch.wiring
    ran = plan
    if launch is not None and launch.cycle_id != session.cycle_id:
        ran = resumed(session.bound(CampaignCycle(campaign, launch.cycle_id)))
    drawn = drawn_partition(campaigns, campaign.root_hop)
    drift = ConfigDriftError(
        campaign,
        current_hash=checked.origin_hash,
        drift=defaults_drift(wired, ran.treatment, ran.session.bound_resolution.optimizer.manifest_laid()),
        floors_moved=[]
        if recorded is None
        else moved_leaves(laid_calls(recorded.model_floors), laid_calls(ran.session.bound_resolution.model_floors)),
        revision_moved=_revision_moved(None if wired is None else wired.backend_revision, ran.session.backend_revision),
        identity_moved=moved_leaves(drawn.cell_identity, checked.session.cell_identity),
        rows_moved=_rows_moved(session),
    )
    return plan, drift


def root_source(stores: Stores, address: str) -> tuple[Subject, Campaign]:
    """What a root's `from_` names and the campaign it is of: that campaign's own root, spelled by its id alone, or a
    candidate of its line."""
    subject = Subject.parse_address(address)
    if subject.inside:
        raise OperatorInputError(f"{address} is an inner run's: it belongs to the run that spawned it")
    campaign = stores.campaigns.campaign(subject.campaign_id)
    if subject.candidate_id:
        return subject, campaign
    if subject.cycle_id not in ("", campaign.root_cycle_id):
        raise OperatorInputError(f"{address} is a fork, never a root: name its campaign, or a candidate of its line")
    return subject._replace(cycle_id=""), campaign


def _candidate_laid(stores: Stores, at: CampaignCycle, named: RoundArm) -> tuple[CycleConfig, CycleStart]:
    """A candidate of *at* as an origin, laid as a fork that names it and edits nothing (`bench/fork.py::fork_config`),
    and the start that states it whole, so the new root reads nothing of its source's."""
    arm = fork_edge(standing := stores.campaigns.standing_rounds(at.hop, moment=None), named.round, named)
    cut = CutRead(candidate=arm, budget=Budget())
    laid = fork_config(stores, at, stores.campaigns.cut_span(at.hop, CycleStart(), cut, moment=None))
    prompts = {node.name: NodePrompt() for node in resolved(stores, at).chain.prompt_nodes()} | laid.origin_over({})
    return laid, CycleStart(origin_prompts=prompts, written=taken_arm(standing, at.hop, arm))


# What a root started beside others brings of its source, by a campaign block's own keys; all else is its act's.
_ORIGIN_KEYS = ("pipeline_overlay", "exclude_nodes")
_TREATMENT_KEYS = {"optimizer", "nodes", "arm_gate"}


def laid_roots(
    stores: Stores, layers: ConfigLayers, roots: Sequence[RootStart], alone: bool, start: CycleStart | None
) -> dict[str, tuple[ConfigLayers, CycleStart | None, Resolution | None]]:
    """Each of an act's *roots* laid (`root_lay`), under its own patch its share of the nodes typed for the act. They are
    the optimizer's the act names (a draft's are filed naming it, `ConfigLayers.addressed`), so a root running another
    takes none and one no root runs is refused; where it names none, the one its layers run where a root runs it, else
    each root's whose manifest declares them. One no such manifest declares is refused."""

    def runs(held: ConfigLayers) -> str:
        return str(held.folded().document["optimization"]["optimizer"])

    loop = dict(layers.campaign.get("optimization") or {})
    typed = loop.pop("nodes", None)
    bare = layers._replace(campaign={**layers.campaign, "optimization": loop}) if typed else layers
    laid = {root.label: root_lay(stores, bare, root, alone=alone, start=start) for root in roots}
    if not typed:
        return laid
    names, act = {label: runs(own) for label, (own, *_) in laid.items()}, runs(layers)
    owners = {act} if loop.get("optimizer") or act in names.values() else {*names.values()}
    ran = owners & {*names.values()}
    rosters = {n: select_optimizer(bench_choice(stores.root, n), stores.root).manifest.nodes for n in ran}
    if stray := sorted(typed.keys() - set().union(*rosters.values())):
        said = f"config.optimization.nodes names {stray}, which no root takes: they are typed for "
        said += f"{', '.join(sorted(owners))}, and the roots run {', '.join(sorted({*names.values()}))}"
        raise OperatorInputError(said, code="optimizer_overlay", details={"refused": said})
    for label, (own, started, stood) in laid.items():
        nodes = {node: held for node, held in typed.items() if node in rosters.get(names[label], ())}
        share = {"optimization": {"optimizer": names[label], "nodes": nodes}}
        laid[label] = own._replace(basis=(*own.basis, Layer("campaign", share, layers.pressed))), started, stood
    return laid


def root_lay(
    stores: Stores, layers: ConfigLayers, root: RootStart, *, alone: bool, start: CycleStart | None
) -> tuple[ConfigLayers, CycleStart | None, Resolution | None]:
    """*root* over its act's *layers* and the origin its act starts from (*start*): what it is started from, then its
    patch, its prompts apart (`resolve_cycle_plan`). Alone, its source's whole declaration stands under the act's edit;
    beside others its source brings its origin and its treatment, and everything else is the act's. Either way it pays on
    its source's keys, the act's own laid over. Last, what its source runs."""
    stood = None
    if root.from_ is not None:
        subject, source = root_source(stores, root.from_)
        spec = source.declaration.spec
        declared = spec.config.stated
        stood, start = replace(resolved(stores, source.root_cycle), reads_menu=True), _root_taken(stores, source)
        paid = stood.cycle.config.keys | (layers.campaign.get("keys") or {})
        origin: list[Mapping[str, Any]] = [{key: declared[key] for key in _ORIGIN_KEYS if key in declared}]
        origin.append({"keys": paid})
        if subject.candidate_id:
            at, arm = CampaignCycle(source, subject.cycle_id), ArmKey(subject.candidate_id)
            laid, start = _candidate_laid(stores, at, RoundArm(round=subject.round or 0, arm=arm))
            start = start.model_copy(update={"came_from": subject.address})
            stood = replace(resolved(stores, at), cycle=laid, reads_menu=True)
            narrowing = laid.config.model_dump(mode="json", exclude_unset=True, include={"optimizer_narrowing"})
            origin += [narrowing, *({"pipeline_overlay": nodes} for nodes in laid.start_nodes)]
        if alone:
            base = functools.reduce(ConfigLayers.under, origin, ConfigLayers.over_defaults(stores.root, declared))
            layers = base.under(layers.campaign, pressed=layers.pressed)
        else:
            its, act = effective_config(spec, stores.root).model_dump(mode="json"), layers.folded().document
            ran, runs = ({k: v for k, v in held["optimization"].items() if k in _TREATMENT_KEYS} for held in (its, act))
            origin.append({"optimization": patch_between(CAMPAIGN_RULE, runs, ran, "optimization")})
            layers = functools.reduce(ConfigLayers.under, origin, layers)
    layers = layers.under(root.config.stated, pressed=True)
    return layers, start, stood


def _root_taken(stores: Stores, source: Campaign) -> CycleStart:
    """*source*'s own start as another root's: where it came from, and who wrote it there."""
    start = start_of(stores, source) or CycleStart()
    taken = taken_over(source.campaign_id, "C0", start.written)
    return start.model_copy(update={"came_from": source.campaign_id, "written": taken})


def root_purpose(stores: Stores, campaign_name: str, held: Purpose, *, compared: bool) -> Purpose:
    """The fence of a root that *held* its source's purpose: *compared* (its act's roots are one comparison, or the
    campaign it is started into holds a fenced one), a comparison whose version its mint names."""
    fenced = any(
        isinstance(r.declaration.purpose, Compare) for r in stores.campaigns.roots(campaign_name).held.values()
    )
    return Compare(ruler_version=None) if compared or fenced or isinstance(held, Compare) else held


def _graded_on(res: Resolution, drawn: PartitionRecord, origin: str) -> tuple[BenchSet, CellIdentity]:
    """What grades a root's headline, off its declaration and its draw."""
    bench = bench_set_of(drawn, evaluator_id=res.grading_id(origin), models=res.params.models, origin=origin)
    return bench, drawn.cell_identity


def _read_beside(plan: CyclePlan) -> list[Campaign]:
    """The standing roots *plan* is read against in the campaign it joins: none whose place another takes."""
    if (name := plan.campaign_name) is None:
        return []
    stores = plan.session.store
    replaced = plan.places | set(stands_in(stores, name).values())
    return [one for one in stores.campaigns.roots(name).held.values() if one.campaign_id not in replaced]


def _refuse_unalike(plans: Sequence[CyclePlan]) -> None:
    """Each plan's headline one quantity (`campaign.py::graded_apart`) with its campaign's, whose formula is the one most
    live runs share, or the first plan's where none stands, under a name no standing root holds. A copy stands where its
    source does. What only searched apart mints: the read serves it as not controlled (`head_to_head.py::pair_guard`)."""
    first, stores, name = plans[0], plans[0].session.store, plans[0].campaign_name
    assert name is not None, "a root is asked alike of the campaign it joins"
    refuse_root_named(stores, name)
    standing = stores.campaigns.roots(name)
    graded = [_graded_on(plan.session.bound_resolution, plan.drawn, plan.origin_hash) for plan in plans]

    def stood(root: Campaign) -> tuple[BenchSet, CellIdentity]:
        res = resolved(stores, stores.campaigns.campaign_cycle(live := stores.campaigns.live_cycle(root.root_hop)))
        return _graded_on(res, drawn_partition(stores.campaigns, live), root.root_content_hash)

    if read := [(stood(one), one) for one in _read_beside(first)]:
        declared = resolved(stores, read[0][1].root_cycle).grading_id(read[0][1].root_content_hash)
        shared = most_share([bench.evaluator_id for (bench, _), _ in read], declared)
        root, oldest = next((own, one) for own, one in read if own[0].evaluator_id == shared)
        stood_by = f"{root_name(stores, oldest)}, started {oldest.created_at},"
    else:
        root, stood_by = graded[0], f"{first.label}"
    # A campaign a copy opens takes its source first, under the source's own name.
    taken = standing.ids
    if (source := first.copied) is not None and not taken and stores.campaigns.standing(source) is None:
        taken[root_name(stores, source)] = source.campaign_id
    for plan, own in zip(plans, graded, strict=True):
        beside = plan.copied is not None and plan.copied.campaign_id in taken.values()
        if not beside and (differs := graded_apart([root, own])):
            raise ConflictError(
                f"{plan.label} is graded apart from {stood_by} of {name} on {', '.join(differs)}; "
                "nothing was minted: declare them alike, or name a campaign that holds no root yet",
                code="root_off_bench_set",
                details={"differs_on": differs, "roots": taken},
            )
        if plan.label in taken:
            raise ConflictError(
                f"{plan.label} of {name} is root {taken[plan.label]} already; nothing was minted",
                code="root_label_taken",
            )


def refuse_root_named(stores: Stores, name: str) -> None:
    """A campaign's name is no root's id: one word would address both."""
    if name in stores.campaigns.list_campaign_ids():
        raise ConflictError(f"{name} is a root's own id: name the campaign another word", code="campaign_name_taken")


def _fenced(plans: Sequence[CyclePlan], campaign_name: str) -> list[CyclePlan]:
    """*plans* as roots of *campaign_name*, each comparison at one ruler version: the one its oldest standing fenced root
    holds, whose rounds have moved the tenant's since."""
    stores = plans[0].session.store
    fences = (root.declaration.purpose for root in stores.campaigns.roots(campaign_name).held.values())
    held = next((fence for fence in fences if isinstance(fence, Compare)), None)
    held = held or Compare(ruler_version=stores.ruler.version())
    return [replace(plan, purpose=held) if isinstance(plan.purpose, Compare) else plan for plan in plans]


def _copied(session: Launch, source: Campaign, dataset: Sequence[Sample]) -> CyclePlan:
    """*source* planned again whole, its filed declaration, own start, pool, drawn rows and purpose, through a resume's
    checks: refused as well on a default that moved, which a resume goes on over."""
    plan, drift = _resumed(session.bound(source.root_cycle), source, dataset)
    if drift.details["stored_hash"] != drift.details["current_hash"] or drift.moved or drift.details["defaults_moved"]:
        raise drift
    (own,), spec = plan.cycle.spans, source.declaration.spec
    span = LaidSpan(start=_root_taken(session.store, source), blocks=own.blocks)
    cycle = CycleConfig.laid(effective_config(spec, session.store.root), [span])
    again = _planned(session := plan.session, spec, source.declaration.purpose, dataset, cycle)
    drawn = drawn_partition(session.store.campaigns, source.root_hop)
    return replace(again, copied=source, drawn=drawn, partition=drawn.restored(session.bank.samples))


def root_plans(
    session: Launch,
    layers: ConfigLayers,
    roots: Sequence[RootStart],
    dataset: Sequence[Sample],
    *,
    campaign_name: str,
    compared: bool,
    copies: bool = False,
    start: CycleStart | None = None,
    press: str,
) -> list[CyclePlan]:
    """THE one place a named root is planned, over the act's *layers* and the origin it starts from (*start*): every
    refusal it owes, before any label is taken or anything paid."""
    stores = session.store
    sources = {root.label: root_source(stores, root.from_) for root in roots if root.from_ is not None}
    plans: list[CyclePlan] = []
    alone = len(roots) == 1 and not compared
    laid = {} if copies else laid_roots(stores, layers, roots, alone=alone, start=start)
    for root in roots:
        source = sources[root.label][1] if root.label in sources else None
        if copies:
            assert source is not None, "a copy names the root it copies"
            plan = _copied(session, source, dataset)
        else:
            own, started, stood = laid[root.label]
            armed, config = laid_session(session, own)
            held = Optimize() if source is None else source.declaration.purpose
            purpose = root_purpose(stores, campaign_name, held, compared=compared)
            if isinstance(purpose, Compare) and config.optimization.halt_at_fitness is not None:
                raise ConflictError(
                    "a compared root stops on its budget, never on a fitness: drop the halt fitness",
                    code="arm_halt_refused",
                )
            typed = root, press
            plan = resolve_cycle_plan(armed, config, purpose, dataset, start=started, stood=stood, typed=typed)
        plans.append(replace(plan, campaign_name=campaign_name, label=root.label))
    # What `stands_in` will read of them once minted: the act's roots share its budget.
    grades_origins = not copies and plans[0].spec.whole_budget.rounds == 0
    places = frozenset(
        source.campaign_id
        for root in roots
        if (named := sources.get(root.label)) is not None
        for subject, source in (named,)
        if subject.candidate_id or (grades_origins and not root.lays and not elected(stores, source))
    )
    plans = [replace(plan, places=places) for plan in plans]
    if not copies and (beside := _read_beside(plans[0])):
        # Its budget may pay for more or fewer: on other rows it would be read against none of them.
        kept = len(drawn_partition(stores.campaigns, beside[0].root_hop).bench_ids)
        plans = [plan.holding_out(kept) for plan in plans]
    _refuse_unalike(plans)
    if any(isinstance(plan.purpose, Compare) and not plan.partition.bench for plan in plans):
        raise OperatorInputError(
            "A comparison grades on rows kept for the final check, which no root's search reads, and this start keeps none.",
            code="roots_hold_out_none",
            next_acts=(PlainAct(field="config.dataset_split.bench", value="N"),),
        )
    return plans


def _prompt_axes_only(session: Launch, campaign_config: CampaignConfig) -> dict[str, dict[str, KeyLock]]:
    return {
        node.name: closing(node.param_keys, campaign_config.optimizer_narrowing.get(node.name))
        for node in session.pipeline_read.declared_schema(laid_calls(campaign_config.pipeline_overlay)).declared_nodes
    }


def _minted(plan: CyclePlan, *, campaign_id: str, command_id: str | None) -> Session:
    """All of *plan*'s campaign but its manifest."""
    draw = None
    if plan.campaign_name is not None:
        # A campaign this copy opens holds its source too, which so far stood in none.
        held = plan.session.store.campaigns
        if (
            (source := plan.copied) is not None
            and held.standing(source) is None
            and not held.roots(plan.campaign_name).ids
        ):
            called = root_name(plan.session.store, source)
            file_root(plan.session.store, source, plan.campaign_name, called, command_id=command_id)
        book = plan.session.store.commands.book()
        draw = book.last_draw(plan.campaign_name, plan.origin_hash, plan.treatment.digest) + 1
    # Never sweep the inner tree here: its name carries the campaign id, so only ANOTHER's dies.
    hop = CycleHop(campaign_id=campaign_id, cycle_id=plan.cycle_id)
    validate_path_component(hop.cycle_id)
    validate_path_component(hop.campaign_id)
    stores = plan.session.store
    campaigns = stores.campaigns
    campaign = Campaign(
        campaign_id=hop.campaign_id,
        dataset_name=plan.session.measured_dataset,
        created_at=utcnow_iso(),
        root_cycle_id=hop.cycle_id,
        root_content_hash=plan.origin_hash,
        treatment=plan.treatment,
        declaration=plan.declaration,
        draw=draw,
        lifecycle_status="active",
    )
    if plan.adopting is not None:
        stores.drafts.copy_onto(plan.adopting, campaigns.cycle_dir(hop))
    # The mint first, its start on it; then the draw, so it is on disk before any launch, fork or
    # read of the cycle, and what the origin hash was taken under, before the campaign is visible.
    mint_cycle(stores, hop, CycleMintedRecord(start=plan.cycle.own_start, blocks=plan.cycle.spans[-1].blocks))
    append(stores, hop, plan.drawn)
    session = plan.session.bound(CampaignCycle(campaign, hop.cycle_id)).on(plan.session.bound_resolution)
    session.record_resolved_run()
    declare_run_wiring(session, plan.cycle.config.optimization.budget)
    # Before its manifest, so a draw taken is counted whatever cuts the mint short.
    if plan.campaign_name is not None:
        file_root(stores, campaign, plan.campaign_name, plan.label, command_id=command_id)
    return session


def file_root(
    stores: Stores,
    root: Campaign,
    campaign_name: str,
    label: str | None,
    *,
    command_id: str | None,
    state: Literal["joined", "left"] = "joined",
) -> None:
    """Files that *root* stands in *campaign_name*, called *label*, its `bare_name` where none is given, or that it left
    it: its draw is its manifest's, so one that leaves and joins again is the same measurement."""
    line = CampaignRootRecord(
        subject=stores.campaigns.root_subject(root.campaign_id).key,
        campaign_name=campaign_name,
        name=label or bare_name(root),
        state=state,
        origin=root.root_content_hash,
        treatment=root.treatment.digest,
        draw=root.draw,
        command_id=command_id,
    )
    stores.commands.append(line)


@contextmanager
def minting(
    plans: Sequence[CyclePlan],
    *,
    source: OpenedSource | None = None,
    campaign_id: str | None = None,
    command_id: str | None = None,
) -> Iterator[list[Session]]:
    """THE mint of a launch's campaigns, at every door, for the block that asks their jobs, under the one admission gate
    both hold: what the campaign they join refuses of them is asked again there, so no other act's root stands between,
    then their *source* lands, and they are made in order. Their manifests are the commit, before any job is asked, so
    a death leaves no job without its run; a raise in the block unmakes them, and a draft they adopt is spent past it."""
    assert campaign_id is None or len(plans) == 1, "a caller's campaign id names one cycle"
    stores, made, minted = plans[0].session.store, list[str](), list[Session]()
    if plans[0].campaign_name is not None:
        _refuse_unalike(plans)
        if any(isinstance(plan.purpose, Compare) for plan in plans):
            plans = _fenced(plans, plans[0].campaign_name)
    if source is not None:
        source.land()
    try:
        for plan in plans:
            made.append(campaign_id or stores.campaigns.claim_campaign_id(plan.session.measured_dataset))
            minted.append(_minted(plan, campaign_id=made[-1], command_id=command_id))
        for session in minted:
            stores.campaigns.create_campaign(session.campaign)
        yield minted
        for plan, session in zip(plans, minted, strict=True):
            if (draft_id := plan.adopting) is not None:
                # What was billed and commanded on it reads as this cycle's, ahead of its own; roots compared start on one
                # budget, so there the bill they share is the account's alone.
                if not isinstance(plan.purpose, Compare):
                    stores.charges.land(stores.drafts.ledger(draft_id), stores.campaigns.ledger(session.hop))
                if stores.commands.book().subject_events(drafted := draft_subject(draft_id)):
                    onto = stores.campaigns.subject(session.hop).key
                    stores.commands.append(CommandLanded(subject=drafted, onto=onto))
                stores.drafts.drop(draft_id)
    except BaseException:
        for one in made:
            stores.campaigns.unmake_campaign(one)
        raise
    # The name labels the bank its newest campaign declares; an inner tree's datasets are the account's.
    if not stores.campaigns.inner:
        stores.tenant_datasets.relabel(minted[-1].measured_dataset, plans[-1].spec.dataset_hash)


class OriginIncompleteError(OperatorInputError):
    code = "origin_incomplete"

    def __init__(self, gaps: tuple[FieldGap, ...]) -> None:
        self.gaps = gaps
        fields = ", ".join(gap.typed for gap in gaps) or "<none>"
        super().__init__(
            f"origin incomplete, nothing minted — unresolved fields: {fields}",
            details={"gaps": [gap.model_dump() for gap in gaps]},
        )


def upload_documents(stores: Stores, draft: DraftFile, pipeline: Resolution) -> DefinitionDocuments | None:
    """What an upload's Start writes as its definition; ``None`` for any other's."""
    if not isinstance(basis := draft.basis, UploadBasis):
        return None
    drafted = draft_source(stores, draft)
    return DefinitionDocuments(
        draft.slug,
        source=upload_source(draft, basis),
        fixed_answers=draft.fixed_answers,
        pipeline=drafted.local,
        # What the draft states and no default, as a shipped dataset's `dataset.yaml::campaign` does.
        campaign=dict(drafted.layers.campaign),
        description=draft.confirmed_task(),
        framing=draft_task_context(draft),
        origin=draft.committed_prompts(pipeline.chain),
    )


@dataclass(frozen=True, slots=True)
class OpenedSource:
    """THE opened source of a launch's plans; a check-in's carries the start its origin rides and its landing."""

    session: Launch
    layers: ConfigLayers
    start: CycleStart | None = None
    draft: DraftFile | None = None
    documents: DefinitionDocuments | None = None

    def land(self) -> None:
        """Once every plan passed its refusals, so a refused Start takes no slug; answer terms, and what the check-in
        said of a saved dataset's answers, land on a tenant's dataset only."""
        stores = self.session.store
        if self.documents is not None:
            write_own_definition(stores.dataset_roots, self.documents)
        if (draft := self.draft) is None:
            return
        slug = draft.dataset_name
        if own_definition(stores.dataset_roots, slug) is None:
            return
        if self.documents is None and draft.fixed_answers is not None:
            state_fixed_answers(stores.dataset_roots, slug, draft.fixed_answers)
        if draft.answer_terms:
            stores.tenant_datasets.write_answer_terms(slug, draft.answer_terms)


@asynccontextmanager
async def open_source(
    stores: Stores,
    dataset: RunnableDefinition,
    layers: ConfigLayers,
    *,
    program: object | None = None,
    rows: Sequence[Sample] | None = None,
    documents: DefinitionDocuments | None = None,
) -> AsyncIterator[OpenedSource]:
    """A definition's, on a host's own *program* and *rows* where its run is one (`embedded_run.py`)."""
    async with init_services(dataset, stores=stores, program=program) as session:
        if rows is not None:
            bank = Bank.of(rows).stating(dataset.fixed_answers)
            stores.tenant_datasets.put_bank(bank)
            session = replace(session, bank=bank, bank_facts=bank.facts(session.bank_facts.two_valued_observations))
        yield OpenedSource(session, layers, documents=documents)


@asynccontextmanager
async def open_draft(
    stores: Stores, draft: DraftFile, pipeline: Resolution, served: ServedPipeline
) -> AsyncIterator[OpenedSource]:
    """A check-in's *draft*, on the *pipeline* and bank its Start's one backend read (*served*) resolved: a read of it,
    which only a caller holding its claim lands."""
    documents = upload_documents(stores, draft, pipeline)
    # Off the loop: the slug's claim reads every tier.
    definition = await asyncio.to_thread(draft_definition, stores, draft, documents)
    # Its typed task is its framing where no turn decomposed one: a check-in's Start owes none.
    if draft.raw_task_description and not committed_task_context(stores, definition):
        framing = DatasetFraming(draft.confirmed_task(), draft_task_context(draft))
        definition = replace(definition, framing=framing)
    # An origin authored over an existing slug writes no dataset: only the start its draft lays carries it.
    start = pipeline.cycle.own_start
    async with init_services(definition, stores=stores, served=served, bank=pipeline.bank) as session:
        layers = draft_source(stores, draft).layers
        yield OpenedSource(session, layers, start, draft, documents)
