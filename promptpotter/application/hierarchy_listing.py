import re
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import NamedTuple

from pydantic import JsonValue

from promptpotter.application.bench.fork import binding_run_limits
from promptpotter.application.bench.line import cycle_bench
from promptpotter.application.command_reading import by_hand
from promptpotter.application.datasets.draft_campaign import owned_drafts
from promptpotter.application.datasets.loaders import versioned
from promptpotter.application.initialization.roots import root_name, row_name, stands_in
from promptpotter.application.jobs.launcher.admission import admissions, launch_ask, open_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_manifest import manifest_files
from promptpotter.application.pipeline_resolve import home_files
from promptpotter.application.pipeline_responses import Unread, cycle_runs_with, line_config
from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.arms import ARM_END_INFO
from promptpotter.domain.bench import (
    PASS_REFUSAL_INFO,
    RAISED_LIMIT_INFO,
    BenchScore,
    PassRefusal,
    bench_said,
    unread_bench,
)
from promptpotter.domain.campaign import (
    CAMPAIGN_UNREAD,
    LIFECYCLE_STATUS_LABELS,
    Campaign,
    CampaignCycle,
    CampaignRunsWith,
    LifecycleFilter,
    ListingLifecycle,
)
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile, ForkBasis
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.command_payloads import Act, Asked, DeleteCampaignPayload, FinalTestPayload
from promptpotter.domain.cycle_index import CycleIndex, RunStatus, supersede_walk
from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject, encode_cycle_path
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.dashboard_rows import run_said
from promptpotter.domain.hierarchy import (
    CANDIDATE_STANDING_INFO,
    CYCLE_MINT_INFO,
    CampaignFacts,
    CandidateStanding,
    CycleEntryFacts,
    CycleMint,
    CycleSpawn,
    Figure,
    FigureKey,
    FinalTestOffer,
    HierarchyCampaign,
    HierarchyCycle,
    HierarchyResponse,
    HierarchySpan,
    HierarchyState,
    HierarchyTag,
    RunAdmission,
    StartedCampaign,
    UnstartedCampaign,
)
from promptpotter.domain.money_text import LifetimeSpend, rate_priced_text, usd_text
from promptpotter.domain.paired_reading import (
    READING_STATE_INFO,
    PairedReading,
    ReadingState,
    ReadingStateKind,
    UnreadPair,
    lift_versus,
)
from promptpotter.domain.phases import RUN_PHASE_INFO, RunState
from promptpotter.domain.records.lineage import CycleMintedRecord, SpawnedBy
from promptpotter.domain.records.run_wiring import RunWiringRecord
from promptpotter.domain.said import Said
from promptpotter.domain.spend import BookKey, Spend, key_said
from promptpotter.domain.units import numbered
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.llm.model_catalogue import host_catalogue
from promptpotter.infrastructure.run_state import producer_stamps
from promptpotter.infrastructure.store.account_spend import campaign_spend, spent_under
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.dataset_access import definition_names, definition_places, resolve_dataset
from promptpotter.infrastructure.store.io import GROWN_FILES, STAMP_FILE, WORKSPACE_STATE_DIR, file_sig
from promptpotter.infrastructure.store.layout import (
    campaign_cycle_dirs,
    campaign_root_dir_for,
    campaigns_root_dir_for,
    dataset_of_campaign_id,
    drafts_root_dir_for,
)
from promptpotter.infrastructure.store.lines import derived, derived_rows
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import BadRequestError, DatasetAccessError

_UNMINTED = "Its live cycle has no mint record, so its rounds and standing are unread."
_UNSCORED = "Its config did not resolve, so its limits and bench are unread."


def _cycle_label(mint: CycleMint, cycle_id: str) -> str:
    return f"{CYCLE_MINT_INFO[mint].word} ·{cycle_id.rpartition('_')[2][:6]}"


def _figure(key: FigureKey, label: str, value: str, sub: str | None = None) -> Figure:
    return Figure(key=key, tone="quiet", label=label, value=value, sub=sub)


def caveat_row(key: str, label: str, detail: str | None = None) -> Said:
    """What an entry could not read, among its lines."""
    return Said(key=key, tone="warn", label=label, detail=detail)


def _rounds_row(closed: int, cap: int | None) -> Figure:
    value = "origin only" if cap == 0 else f"{closed} · no rounds axis" if cap is None else f"{closed} of {cap}"
    return _figure("rounds", "Rounds", value)


def _state_row(status: RunStatus) -> Figure:
    return Figure(key="state", tone=status.tone, label="State", value=status.label)


def _spend_figure(stores: Stores, key: FigureKey, label: str, spend: Spend[BookKey]) -> Figure:
    spent = spend.sent
    unsure = (
        f"up to {usd_text(float(spent.held))} more unreported"
        if spent.held > 0
        else rate_priced_text(spent.rate_priced_usd)
    )
    payers = dict.fromkeys(f"on {key_said(key.payer)}" for key, _ in spend.items() if key.payer is not None)
    paid = _figure(key, label, LifetimeSpend.of(spent).bill, " · ".join(filter(None, (*payers, unsure))) or None)
    return stores.campaigns.keys_said(paid)


def _lift_row(pair: PairedReading, versus: str) -> Figure:
    label = f"Lift {versus}"
    if pair.state is not ReadingState.READ:
        info = READING_STATE_INFO[pair.state]
        return _figure("lift", label, info.label, info.sentence)
    lift, band = pair.headline, f"{1 - pair.spec.alpha:.0%} band"
    return _figure("lift", label, lift.estimate.text, f"{band} · {lift.against(pair.a.label)}")


def _lift_over_start(bench: BenchScore | None, unchecked: int | None) -> Figure:
    """The one lift over the origin a run is given, its final test's, or why it is unknown: with no rows for one, that
    its leader's full marks on *unchecked* rows no fresh row was asked about."""
    pair = UnreadPair(state=ReadingState.HELD_ELSEWHERE) if bench is None else bench.vs_origin
    versus = lift_versus("start", pair.cell_set)
    if pair.state is ReadingState.NO_HOLDOUT and unchecked is not None:
        said = f"at full marks on {numbered(unchecked, 'question')}, not checked on fresh ones"
        return _figure("lift", f"Lift {versus}", said, READING_STATE_INFO[pair.state].sentence)
    if pair.state in (ReadingState.PENDING, ReadingState.NOT_ASKED, ReadingState.SKIPPED):
        said = "It asks the start prompt and the winner the test set, which no round read."
        return _figure("lift", f"Lift {versus}", "unknown until the final test", said)
    return _lift_row(pair, versus)


def _cycle_figures(
    status: RunStatus,
    facts: CycleEntryFacts,
    cap: int | None,
    runs_with: CampaignRunsWith | None,
    *,
    on_live_cycle: bool,
    spent: Figure,
    verifies: frozenset[int],
) -> list[Figure]:
    bench = facts.bench
    rows = [_state_row(status)]
    if runs_with is not None:
        models = [model for vendor in runs_with.vendors for model in vendor.models]
        rows.append(_figure("optimizer", "Optimizer", runs_with.optimizer, " · ".join(models) or None))
    rows.append(spent)
    if not on_live_cycle or bench is not None:
        said = unread_bench(ReadingState.HELD_ELSEWHERE) if bench is None else bench_said(bench)
        rows.append(Figure(**dict(said)))
    rows.append(_rounds_row(facts.rounds_closed, cap))
    if (standing := facts.standing) is not None:
        rows.append(_figure("selection", "Leader", standing.selection_name))
    if not on_live_cycle or bench is not None:
        pick = None if standing is None or standing.selection is None else standing.selection.round
        full = None if standing is None or pick in verifies else standing.full_marks
        rows.append(_lift_over_start(bench, full))
    return rows


def _unresolved_lines(ran: Unread[CampaignRunsWith]) -> list[Said]:
    """A cycle's refusal is served as it was raised: which data broke is what the reader acts on."""
    return [] if ran.unread is None else [caveat_row("unresolved", ran.unread)]


def _start_lines(minted: CycleMintedRecord | None) -> list[Said]:
    """Where a root's start was laid from (`CycleStart.came_from`), by id: a name may move, and its source may go."""
    if minted is None or minted.start is None or (address := minted.start.came_from) is None:
        return []
    source = Subject.parse_address(address)
    where = source.campaign_id if source.round is None else f"{source.campaign_id}, round {source.round}"
    return [Said(key="came_from", tone="quiet", label=f"Started from {where}", detail=address)]


def _cycle_said_lines(ran: Unread[CampaignRunsWith], line: Unread[CampaignConfig]) -> list[Said]:
    if ran.unread is None and line.unread is not None:
        return [caveat_row("unscored", _UNSCORED, detail=line.unread)]
    return _unresolved_lines(ran)


def candidate_lines(standing: CandidateStanding, reading: ArmReading) -> list[Said]:
    """Its standing, then why it won its round or did not."""
    lines = [Said(key="standing", tone="quiet", label=CANDIDATE_STANDING_INFO[standing])]
    if reading.why is not None:
        tone = "quiet" if reading.end is None else ARM_END_INFO[reading.end].tone
        lines.append(Said(key="why", tone=tone, label=reading.why))
    return lines


def candidate_figures(reading: ArmReading) -> list[Figure]:
    samples, own = reading.samples, reading.own
    rows = [
        _figure(
            "fitness",
            "Fitness",
            "—" if own is None or own.fitness is None else own.fitness.point,
            None
            if samples.scored is None
            else f"{samples.scored if samples.count is None else samples.count.value} scored",
        )
    ]
    if reading.criterion_reads:
        rows.append(_figure("criterion_reads", "Criterion reads", reading.criterion_reads))
    if reading.vs_reference is not None and reading.vs_reference_name is not None:
        rows.append(_lift_row(reading.vs_reference, reading.vs_reference_name))
    return rows


def superseded_tag(successor: str, mint: CycleMint) -> HierarchyTag:
    """Worn by a retired cycle or candidate: the cycle that took its place, named as its card."""
    label = f"retired by {_cycle_label(mint, Subject.parse_address(successor).cycle_id)}"
    return HierarchyTag(kind="superseded", value=successor, label=label)


class CycleShape(NamedTuple):
    """What a cycle's index names of it, no run read: how it was minted, the cell it measures, its name, its cut."""

    mint: CycleMint
    task: str | None
    label: str
    spawn: CycleSpawn | None


def seat_asker(stores: Stores, hop: CycleHop) -> SpawnedBy | None:
    """Who asked *hop*'s latest seat, off its own last launch's wiring line: a fork borrows none of its parent's."""
    wired = stores.campaigns.read(hop, last(RunWiringRecord, CYCLE))
    return None if wired is None else wired.seated_by


def cycle_shape(stores: Stores, inside: CyclePath, campaign: Campaign, hop: CycleHop, index: CycleIndex) -> CycleShape:
    mint: CycleMint = index.minted_as
    # Inner by where it lives: a rebase pair in the inner tree has no `spawned_by`.
    if mint == "root" and (index.spawned_by is not None or stores.campaigns.inner):
        mint = "inner"
    fork, parent_id, cut = index.fork, index.parent_cycle_id, index.cut_round
    spawn = (
        None
        if fork is None or parent_id is None or cut is None
        else CycleSpawn.of(Subject(hop.campaign_id, parent_id, inside=inside).address, cut, fork)
    )
    task = None if (asker := seat_asker(stores, hop)) is None else asker.task or None
    # A root is named for its dataset, an inner cycle for the outer panel cell its latest seat measures.
    label = (
        campaign.dataset_name
        if mint == "root"
        else _cycle_label(mint, hop.cycle_id)
        if task is None
        else task.rpartition("/")[2]
    )
    return CycleShape(mint, task, label, spawn)


def cycle_entry(
    stores: Stores,
    inside: CyclePath,
    campaign: Campaign,
    indexes: Mapping[str, CycleIndex],
    hop: CycleHop,
    held_line: tuple[Unread[CampaignConfig], BenchScore | None] | None,
    run: RunState,
    state: HierarchyState,
    spent: Spend[BookKey],
) -> HierarchyCycle:
    """*held_line* is its campaign's line and that line's bench; ``None`` for a cycle beside it, whose config is its
    own. What it reads past its arguments, `_cycle_sigs` names."""
    at, index = CampaignCycle(campaign, hop.cycle_id), indexes[hop.cycle_id]
    ran = cycle_runs_with(stores, at)
    runs_with, supersede = ran.value, supersede_walk(hop.cycle_id, indexes.get)
    line, bench = (line_config(stores, at), None) if held_line is None else held_line
    limits = binding_run_limits(stores, at, line.value, run)
    # Before its first launch a cycle declares no wiring, so its declared cap binds.
    cap = (None if runs_with is None else runs_with.budget_rounds) if limits is None else limits.rounds
    mint, task, label, spawn = cycle_shape(stores, inside, campaign, hop, index)
    tags = [
        _dataset_tag(stores, campaign.dataset_name, campaign.declaration.spec.dataset_hash),
        HierarchyTag(kind="mint", value=mint, label=CYCLE_MINT_INFO[mint].word),
    ]
    if supersede.ahead:
        # Only a fork's take files a supersede: its successor is a fork.
        by = Subject(hop.campaign_id, supersede.ahead[0], inside=inside).address
        tags.append(superseded_tag(by, "fork"))
    if (left := indexes.get(index.supersedes or "")) is not None and hop.cycle_id not in left.taken_forks:
        parent = Subject(hop.campaign_id, left.cycle_id, inside=inside).address
        tags.append(HierarchyTag(kind="untaken", value=parent, label="minted, never taken: its parent runs on"))
    read = stores.campaigns.state(hop, CycleState.facts)
    facts = CycleEntryFacts(
        connector=campaign.connector,
        mint=mint,
        spawn=spawn,
        task=task,
        line_live=Subject(hop.campaign_id, supersede.live, inside=inside).address,
        standing=index.standing,
        rounds_closed=index.rounds_closed,
        runs_with=runs_with,
        graded_parts=None if line.value is None else line.value.graded_parts,
        fitness_formula=index.fitness_formula,
        bench=bench,
        deep=None,
    )
    return HierarchyCycle(
        address=Subject(hop.campaign_id, hop.cycle_id, inside=inside).address,
        parent=Subject(hop.campaign_id, inside=inside).address,
        owner=(*inside, hop)[0].address,
        label=label,
        tags=tags,
        figures=_cycle_figures(
            state.status,
            facts,
            cap,
            runs_with,
            on_live_cycle=held_line is not None,
            spent=_spend_figure(stores, "spend", "Spend", spent),
            verifies=read.verifies,
        ),
        lines=[*_start_lines(read.minted), *_cycle_said_lines(ran, line)],
        acts=_cycle_acts(stores, hop, bench),
        offer=_final_test(stores, hop, bench),
        state=state,
        span=HierarchySpan(opened_at=index.created_at, last_at=index.updated_at),
        facts=facts,
        said=run_said(read.error, run, index.rounds[-1].health if index.rounds else None),
        children=[],
    )


def _dataset_tag(stores: Stores, name: str, drew: str | None = None) -> HierarchyTag:
    return HierarchyTag(kind="dataset", value=name, label=versioned(stores, name, drew))


def _campaign_tags(stores: Stores, campaign: Campaign, runs_with: CampaignRunsWith | None) -> list[HierarchyTag]:
    tags = [_dataset_tag(stores, campaign.dataset_name, campaign.declaration.spec.dataset_hash)]
    if runs_with is not None:
        tags.append(HierarchyTag(kind="optimizer", value=runs_with.optimizer, label=runs_with.optimizer))
        tags.extend(HierarchyTag(kind="vendor", value=v.vendor, label=v.vendor) for v in runs_with.vendors)
    if not campaign.active:
        status = campaign.lifecycle_status
        tags.append(HierarchyTag(kind="lifecycle", value=status, label=LIFECYCLE_STATUS_LABELS[status].lower()))
    if CONNECTORS.get(campaign.connector).self_optimization:
        tags.append(HierarchyTag(kind="self_optimization", value="l4", label="L4"))
    if (line := stores.campaigns.standing(campaign)) is not None:
        name = line.campaign_name
        tags.append(HierarchyTag(kind="campaign_name", value=name, label=f"{line.name} of {name}"))
        # The root reading in its place, whose row it stands under.
        if stand_in := next((by for by, at in stands_in(stores, name).items() if at == campaign.campaign_id), None):
            named = root_name(stores, stores.campaigns.campaign(stand_in))
            tags.append(HierarchyTag(kind="superseded", value=stand_in, label=f"read through {named}"))
    return tags


# A campaign's cycles, each with its index, root first.
type CycleReads = list[tuple[CycleHop, CycleIndex]]


def campaign_cycle_reads(stores: Stores, campaign: Campaign) -> CycleReads:
    """Each cycle's index read once; none of a deleted campaign's, which kept its results alone."""
    if campaign.lifecycle_status == "deleted":
        return []
    return sorted(
        stores.campaigns.campaign_cycles(campaign.campaign_id),
        key=lambda entry: (entry[0].cycle_id != campaign.root_cycle_id, entry[1].created_at),
    )


def campaign_span(campaign: Campaign, held: CycleReads) -> HierarchySpan:
    last = max((index.updated_at for _, index in held), default=campaign.created_at)
    return HierarchySpan(opened_at=campaign.created_at, last_at=last)


def campaign_status(stores: Stores, campaign: Campaign) -> RunStatus:
    """Its line cycle's, as `HierarchyState.status`, with no admission read."""
    live = stores.campaigns.live_cycle(campaign.root_hop)
    return RunStatus.of(stores.campaigns.run_state(live), lifecycle=campaign.lifecycle_status)


def campaign_entry(
    stores: Stores, inside: CyclePath, campaign: Campaign, held: CycleReads, *, depth: int
) -> HierarchyCampaign:
    kept = campaign.lifecycle_status != "deleted"
    indexes = {hop.cycle_id: index for hop, index in held}
    live_at = CampaignCycle(campaign, supersede_walk(campaign.root_cycle_id, indexes.get).live)
    holder = live_at.hop
    hops = dict.fromkeys((holder, *(hop for hop, _ in held)))
    runs, minted = _runs(stores, campaign, hops), [hop for hop, _ in held]
    hands = dict(zip(minted, by_hand(stores, *minted), strict=True))
    states = {
        hop: HierarchyState.of(run, hands.get(hop, []), lifecycle=campaign.lifecycle_status, admission=admission)
        for hop, (run, admission) in runs.items()
    }
    # What a delete removed is read by nothing, and missed by no caveat: the row says it is deleted.
    held_line = line_config(stores, live_at) if kept else Unread(None, None)
    bench: BenchScore | None = None
    if held_line.value is not None and held:
        try:
            bench = cycle_bench(stores, live_at)
        except CAMPAIGN_UNREAD as exc:
            held_line = Unread(None, str(exc))
    charges, ceiling = stores.charges, stores.campaigns.read_campaign_ceiling(campaign)
    said = {
        hop: (
            (held_line, bench) if hop == holder else None,
            runs[hop][0],
            states[hop],
            # The account's charge book files a send's bill before its line lands, so it is never behind the ledger.
            spent_under(charges, stores.campaigns.ledger(hop)),
        )
        for hop, _ in held
        if depth > 0 or hop == holder
    }
    cycles = derived_rows(
        ("cycle rows", stores.base_dir, campaign.campaign_id, filable(stores.identity)),
        {hop: (sig, said[hop], ceiling) for hop, sig in _cycle_sigs(stores, campaign, said).items()},
        lambda hop: cycle_entry(stores, inside, campaign, indexes, hop, *said[hop]),
        lambda _: (),
    )
    live, state = cycles.get(holder), states[holder]
    ran = cycle_runs_with(stores, live_at) if live is None and kept else Unread(None, None)
    runs_with = ran.value if live is None else live.facts.runs_with
    spent = campaign_spend(stores.base_dir, stores.charges, campaign.campaign_id)
    lifetime = _spend_figure(stores, "spend_lifetime", "Spent", spent)
    # Its state is its line's alone, so each run going beside the line is said among its lines.
    beside = [
        Said(
            key=f"beside:{hop.cycle_id}", tone=on.tone, label=f"{on.label}: {_cycle_label(at.minted_as, hop.cycle_id)}"
        )
        for hop, at in held
        if hop != holder and states[hop].attached
        for on in [states[hop].status]
    ]
    unminted = [caveat_row("unminted", _UNMINTED), *_unresolved_lines(ran)]
    return HierarchyCampaign(
        address=Subject(campaign.campaign_id, inside=inside).address,
        parent=Subject.of(inside).address if inside else None,
        label=row_name(stores, campaign),
        tags=_campaign_tags(stores, campaign, runs_with),
        # The campaign's row reads its live cycle's as its own, its bill the campaign's whole life.
        figures=[_state_row(state.status), lifetime]
        if live is None
        else [lifetime if row.key == "spend" else row for row in live.figures],
        lines=[*beside, *(live.lines if live is not None else unminted if kept else [])],
        state=state,
        span=campaign_span(campaign, held),
        children=list(cycles.values()) if depth > 0 else [],
        facts=CampaignFacts(
            label=campaign.label or None,
            root=Subject(campaign.campaign_id, campaign.root_cycle_id, inside=inside).address,
            root_cycle_id=campaign.root_cycle_id,
            root_label=campaign.dataset_name,
            live_cycle=Subject(campaign.campaign_id, holder.cycle_id, inside=inside).address,
            lifecycle=campaign.lifecycle_status,
            runs_with=runs_with,
            deep=None,
        ),
    )


def unstarted_entry(stores: Stores, draft: DraftFile) -> UnstartedCampaign:
    """An open check-in as a campaign: its spend is what the check-in cost."""
    spent = spent_under(stores.charges, stores.drafts.ledger(draft.draft_id))
    dataset, discard = draft.dataset_name, CommandKind.DISCARD_DRAFT
    said = "unstarted fork" if isinstance(draft.basis, ForkBasis) else "unstarted"
    return UnstartedCampaign(
        address=draft.draft_id,
        parent=None,
        label=draft.slug,
        tags=[
            # A start takes the newest version; a fork keeps its campaign's, whose own entry says it.
            _dataset_tag(stores, dataset)
            if isinstance(draft.basis, DatasetBasis)
            else HierarchyTag(kind="dataset", value=dataset, label=dataset),
            HierarchyTag(kind="lifecycle", value="unstarted", label=said),
        ],
        figures=[_spend_figure(stores, "spend_lifetime", "Spent", spent)],
        lines=[],
        span=HierarchySpan(opened_at=draft.created_at, last_at=draft.updated_at),
        acts=[Act.deletes(discard, draft.slug, {"draft_id": draft.draft_id})]
        if draft.acts_as(discard) in filable(stores.identity)
        else [],
    )


def _cycle_acts(stores: Stores, hop: CycleHop, bench: BenchScore | None) -> list[Act]:
    """Its bench's pass: offered where it is admitted, while it runs, and where its reading is waited on."""
    if bench is None or bench.refusal in (PassRefusal.INNER, PassRefusal.READ_ONLY):
        return []
    acting = stores.commands.book().acting(stores.campaigns.subject(hop), FinalTestPayload)
    # Read under a pass's hold alone.
    by = acting[0][0] if acting and bench.refusal is PassRefusal.IN_FLIGHT else None
    if by is None and bench.refusal is not None and bench.state.kind is not ReadingStateKind.WAITING:
        return []
    return [
        Act(
            kind=CommandKind.FINAL_TEST,
            sends={"campaign_id": hop.campaign_id},
            label="Run the final test",
            doing="Testing…",
            running=by is not None,
            refusal=None if bench.refusal is None else PASS_REFUSAL_INFO[bench.refusal],
            stops=None if by is None else Act.cancels(by),
        )
    ]


def _final_test(stores: Stores, hop: CycleHop, bench: BenchScore | None) -> FinalTestOffer | None:
    if bench is None or (offer := bench.offer) is None or not bench.waits:
        return None
    here: dict[str, JsonValue] = {"campaign_id": hop.campaign_id}
    leaves = " A root whose limit moves leaves its comparison." if offer.compared else ""
    acts = [
        Act(kind=CommandKind.FINAL_TEST, sends=here, label="Run the final test", doing="Testing…"),
        Act(
            kind=CommandKind.START_RUN,
            sends={"address": Subject(hop.campaign_id, hop.cycle_id).address, "budget": {}},
            label="Raise the limit",
            title="Raise the limit and search on",
            says=f"The run searches on under the new limit, and the final test waits for you again at its end.{leaves}",
            asks=[
                Asked(
                    field=f"budget.{offer.raises}",
                    label=RAISED_LIMIT_INFO[offer.raises].label,
                    value="",
                    required=True,
                    counts=offer.raises != "usd",
                )
            ],
            button="Raise and search on",
        ),
        Act(kind=CommandKind.FINAL_TEST, sends={**here, "skip": True}, label="Skip the test"),
    ]
    files = filable(stores.identity)
    said = Said(key="offer", tone="quiet", label="Not tested on unseen rows.", sub=offer.said)
    return FinalTestOffer(said=said, acts=[act for act in acts if act.kind in files])


def _campaign_acts(entry: HierarchyCampaign, files: Collection[CommandKind]) -> list[Act]:
    """What a reader filing *files* may do to a listed campaign."""
    here: dict[str, JsonValue] = {"campaign_id": entry.address}
    dataset, joined, label = entry.tag("dataset"), entry.tag("campaign_name"), entry.label
    edit = partial(Act, kind=CommandKind.EDIT_CAMPAIGN, button="Save")
    acts: list[Act] = []
    if dataset is not None:
        acts.append(
            Act(
                kind=CommandKind.MINT_CAMPAIGN,
                sends={"dataset_name": dataset.value, "roots": [{"label": "", "from_": entry.address}]},
                label="Duplicate",
                title=f'Duplicate "{label}"',
                says="The same setup and origin again, on the next draw, in the same campaign.",
                # A root's name is letters, digits, "-" and "_" (`campaign.py::RootName`).
                asks=[Asked(field="roots.0.label", label="Name", value=f"{re.sub('[^A-Za-z0-9_-]+', '-', label)}-2")],
                priced_by="start-preview",
                button="Start",
            )
        )
    into = Asked(
        field="into",
        label="Campaign",
        value=joined.value if joined else "",
        placeholder="letters, digits, - and _",
        required=True,
    )
    acts.append(edit(sends=here, label="Move to campaign…", title=f'Move "{label}" to a campaign', asks=[into]))
    if joined is not None:
        acts.append(edit(sends={**here, "into": None}, label="Remove from campaign"))
    name = Asked(
        field="label",
        label="Name",
        value=label if joined else entry.facts.label or "",
        placeholder=dataset.value if dataset else "",
    )
    acts.append(edit(sends=here, label="Rename", title=f'Rename "{label}"', asks=[name]))
    if entry.facts.lifecycle == "archived":
        acts.append(Act(kind=CommandKind.UNARCHIVE_CAMPAIGN, sends=here, label="Unarchive"))
    else:
        acts.append(Act(kind=CommandKind.ARCHIVE_CAMPAIGN, sends=here, label="Archive"))
    spares = str(DeleteCampaignPayload.model_fields["keep_results"].description)
    keep = Asked(field="keep_results", label="Keep its results", value=False, note=spares)
    acts.append(Act.deletes(CommandKind.DELETE_CAMPAIGN, label, here, keep))
    return [act for act in acts if act.kind in files]


ACCOUNT_SUBJECT = "account"
MACHINE_SUBJECT = "machine"
MONEY_SUBJECT = "money"


@dataclass(frozen=True, slots=True)
class FoldedLogs:
    """What a read folds, named once: its version is computed from it, a wait on the read listens to its `logs`, and a
    feed frame naming one of its `subjects` re-asks it."""

    # Each subject it folds, whose text is its name on the feed (`cycle_reads.py::feed_versions`).
    subjects: tuple[StoreSubject | str, ...]
    # Read by their stats: a subject's stamp (`io.py::stamp`), a ledger, or a file a hand may edit.
    files: tuple[Path, ...] = ()
    # Each fact read off no log's stats, computed at the ask, and the files a write of one lands in, which move for
    # others too: a wait hears them, and no version reads them.
    unmarked: tuple[object, ...] = ()
    marks: tuple[Path, ...] = ()
    # The first instant the version moves with no write.
    until: float | None = None

    @classmethod
    def of(cls, parts: Iterable[FoldedLogs]) -> FoldedLogs:
        """Every log and fact of *parts*, each log once."""
        held = list(parts)
        return cls(
            tuple(dict.fromkeys(subject for part in held for subject in part.subjects)),
            tuple(dict.fromkeys(path for part in held for path in part.files)),
            tuple(fact for part in held for fact in part.unmarked),
            tuple(dict.fromkeys(path for part in held for path in part.marks)),
            min((part.until for part in held if part.until is not None), default=None),
        )

    @property
    def version(self) -> tuple[object, ...]:
        return *((str(path), file_sig(path)) for path in self.files), *self.unmarked

    @property
    def logs(self) -> tuple[Path, ...]:
        """What a wait listens to, beside `until`: every file whose write moves the version."""
        return tuple(dict.fromkeys((*self.files, *self.marks)))


class StoreSubject(NamedTuple):
    """A store on the feed, or one campaign of it; a follower's exhibit is that campaign, never a store of its own."""

    exhibit: bool
    inside: CyclePath
    campaign_id: str | None

    def __str__(self) -> str:
        said = "store", "exhibit" * self.exhibit, encode_cycle_path(self.inside), self.campaign_id
        return ":".join(filter(None, said))


def store_subject(stores: Stores, campaign_id: str | None = None) -> StoreSubject:
    exhibit, inside = stores.campaigns.reaches is not None, stores.campaigns.inside
    return StoreSubject(exhibit, inside, None if exhibit and not inside else campaign_id)


def store_logs(stores: Stores, campaign_id: str | None = None) -> FoldedLogs:
    """What the store's writers stamp: *campaign_id* alone, or the one a follower's store reaches, by its stamp and its
    cycles' `io.py::GROWN_FILES`; else every campaign and the workspace's files."""
    subject = store_subject(stores, campaign_id)
    if one := campaign_id or (None if subject.inside else stores.campaigns.reaches):
        root = campaign_root_dir_for(stores.base_dir, one)
        grown = (cycle / name for cycle in campaign_cycle_dirs(root) for name in GROWN_FILES)
        return FoldedLogs((subject,), (root / STAMP_FILE, *grown))
    roots = (campaigns_root_dir_for(stores.base_dir), stores.base_dir)
    return FoldedLogs((subject,), tuple(root / STAMP_FILE for root in roots))


def spend_logs(stores: Stores, campaign_ids: Collection[str] | None = None) -> FoldedLogs:
    """What a read of its campaigns' spend folds (`CampaignStore.spend`): its logs, and each inner tree's at any depth
    under a cycle of theirs, whose own ledgers its sends are filed on."""
    held = stores.campaigns.list_campaign_ids() if campaign_ids is None else sorted(campaign_ids)
    trees = (inner_tree(stores, (hop,)) for cid in held for hop in stores.campaigns.campaign_cycle_hops(cid))
    own = (store_logs(stores, cid) for cid in ((None,) if campaign_ids is None else held))
    return FoldedLogs.of((*own, *(spend_logs(t) for t in trees if t.base_dir.is_dir())))


def definition_logs(stores: Stores, names: Iterable[str]) -> FoldedLogs:
    """What each definition named stands on, in the tier its name resolves to; a name no tier holds is itself a fact,
    and no file is known to listen for: an account's own is stamped as it is written, one a hand makes is heard at the
    next wake. It names no subject: the store or the account it is read for does."""
    files: list[Path] = []
    unheld: list[str] = []
    for name in sorted(names):
        try:
            dataset = resolve_dataset(stores.dataset_roots, name)
        except DatasetAccessError:
            unheld.append(name)
        else:
            files += definition_places(dataset)
    return FoldedLogs((), files=tuple(files), unmarked=tuple(unheld))


def producer_of(stores: Stores, hop: CycleHop) -> FoldedLogs:
    """What holds the cycle, which the box log marks, and whether it beats, until its beat's edge."""
    campaigns, jobs_dir = stores.campaigns, stores.jobs_dir
    held, edge = producer_stamps(campaigns.cycle_dir(hop), hop, jobs_dir, campaigns.claimer(hop))
    return FoldedLogs((), unmarked=(held, edge is not None), marks=(jobs_dir / BOX_LOG_FILE,), until=edge)


def store_version(stores: Stores, campaign_id: str | None = None) -> FoldedLogs:
    """The store's subject's, or *campaign_id*'s alone: what its writers stamp, each definition its campaigns name, which
    no writer stamps, each job open on it with its producer, and what it shows of the charge book (`_charged`). An inner
    tree is opened before its run's job is asked, so the box log marks one appearing too."""
    (own, sig), marks = _own_logs(stores, campaign_id), (stores.jobs_dir / BOX_LOG_FILE, stores.charges.path)
    key = "charged", stores.base_dir, campaign_id, filable(stores.identity)
    charged = derived(key, partial(_charged, stores, campaign_id), of=marks, sig=sig)
    return FoldedLogs.of((own, FoldedLogs((), unmarked=(charged,), marks=marks)))


def _own_logs(stores: Stores, campaign_id: str | None) -> tuple[FoldedLogs, object]:
    """`store_version` but for the charge book, and what a launch asks stands on: that and its account's files."""
    held = stores.campaigns.list_campaign_ids() if campaign_id is None else [campaign_id]
    opened = [
        (hop, job, flying)
        for job, flying in open_jobs(stores).values()
        if (hop := job.hop) is not None and campaign_id in (None, hop.campaign_id)
    ]
    producers = (producer_of(stores, hop) for hop, _, flying in opened if flying)
    named = definition_logs(stores, {dataset_of_campaign_id(cid) for cid in held})
    own = FoldedLogs.of((store_logs(stores, campaign_id), FoldedLogs((), unmarked=(*opened,)), *producers, named))
    return own, (own.version, FoldedLogs((), _filed(stores)).version)


def _filed(stores: Stores) -> tuple[Path, Path]:
    """The account's files a launch's ask stands on: its command log's stamp and its keys."""
    return stores.account_dir / WORKSPACE_STATE_DIR / STAMP_FILE, stores.api_keys.path


def _runs(
    stores: Stores, campaign: Campaign, hops: Iterable[CycleHop]
) -> dict[CycleHop, tuple[RunState, RunAdmission]]:
    """`admissions` of *hops*, each asking once what its own files say, for the version and for the row."""
    key = "asks", stores.base_dir, campaign.campaign_id, filable(stores.identity)
    signed = _cycle_sigs(stores, campaign, hops)
    asks = derived_rows(key, signed, partial(launch_ask, stores, campaign), lambda _: ())
    return admissions(stores, campaign, asks)


def _cycle_sigs(stores: Stores, campaign: Campaign, hops: Iterable[CycleHop]) -> dict[CycleHop, object]:
    """What each of *hops* reads but the book's money: its own ledger, its siblings' by what they say of its line (a
    fork's parent is read as of its cut, which no append moves), the job that claimed it last, and what every cycle
    of *campaign* shares."""
    campaigns, jobs = stores.campaigns, read_box(stores.jobs_dir).jobs
    indexes = {hop.cycle_id: index for hop, index in campaigns.campaign_cycles(campaign.campaign_id)}
    named = definition_logs(stores, {campaign.dataset_name}).version
    shared = campaign, named, FoldedLogs((), (*_filed(stores), *home_files(stores.root))).version

    def own(hop: CycleHop) -> object:
        index, job = indexes.get(hop.cycle_id), jobs.get(campaigns.claimer(hop) or "")
        left = None if index is None else indexes.get(index.supersedes or "")
        line = supersede_walk(hop.cycle_id, indexes.get), left is not None and hop.cycle_id in left.taken_forks
        held = None if job is None or job.released else producer_of(stores, hop).unmarked
        return file_sig(campaigns.ledger(hop)), line, job, held

    return {hop: (own(hop), shared) for hop in hops}


def _charged(stores: Stores, campaign_id: str | None) -> object:
    """What a campaign's reads show that other campaigns move, by value: what is filed on it, what the account's money
    refuses its launches and which root of it stands in. No inner run launches."""
    campaigns = stores.campaigns
    if campaigns.inner:
        root = stores.base_dir if campaign_id is None else campaign_root_dir_for(stores.base_dir, campaign_id)
        return spent_under(stores.charges, root)
    if (one := campaign_id or stores.campaigns.reaches) is None:
        return None
    try:
        campaign, hops = campaigns.campaign(one), campaigns.campaign_cycle_hops(one)
        launches = [admission for _, admission in _runs(stores, campaign, hops).values()]
        placed = None if (line := campaigns.standing(campaign)) is None else stands_in(stores, line.campaign_name)
        return campaign_spend(stores.base_dir, stores.charges, one), launches, placed
    except CAMPAIGN_UNREAD as fault:
        return str(fault)


def account_version(stores: Stores) -> FoldedLogs:
    """The `account` subject's: what the account filed (its command log and workspace state), its drafts, the files a
    sign-in or the host writes for it, the host's bulletins and the install's price and model lists; each definition it
    is offered, its own and the install's, and the host's catalogue and manifests, which a hand edits. Of its charge book
    the coupon alone: the rest is `money_version`'s, so a run moves none. A store reaching one campaign holds none of it: it names its
    reader's, whose switch decides that it is read at all."""
    if stores.campaigns.reaches is not None:
        return FoldedLogs((ACCOUNT_SUBJECT,))
    install = stores.root.install_datasets_root
    offered = {*stores.tenant_datasets.list_slugs(), *(definition_names(install) if install.is_dir() else ())}
    tree = stores.account_dir
    stamps = (tree / WORKSPACE_STATE_DIR / STAMP_FILE, drafts_root_dir_for(tree) / STAMP_FILE)
    told = (stores.users.path, stores.api_keys.path, IdentityPaths(stores.projects_root).bulletins)
    home, book = stores.root.home, stores.charges
    lists = (*sorted(home.glob("*.json")), host_catalogue(home), *manifest_files(stores.root))
    own = FoldedLogs((ACCOUNT_SUBJECT,), (*stamps, *told, *lists), unmarked=(book.folded.granted,), marks=(book.path,))
    return FoldedLogs.of((own, definition_logs(stores, offered)))


def money_version(stores: Stores) -> FoldedLogs:
    """The `money` subject's: the account's charge book, which every bill and hold of a run moves."""
    return FoldedLogs((MONEY_SUBJECT,), (stores.charges.path,))


def machine_version(stores: Stores) -> FoldedLogs:
    """The `machine` subject's, the same for every reader of it: the jobs dir's stamp, which marks what is read beside
    it: its live jobs (a box log line) and why admission is closed (a landing's stamp; a deploy's hold, stamped as it
    is taken by `interlock.py::stamp_deploy_hold` and as it ends by `reaper.py::sweep_deaths`)."""
    jobs = JobRegistry.attach(stores.jobs_dir)
    held = (*(job.job_id for job in jobs.list_in_flight()), jobs.admission_closed())
    return FoldedLogs((MACHINE_SUBJECT,), (jobs.jobs_dir / STAMP_FILE,), unmarked=held)


def entry_logs(stores: Stores, campaign_id: str | None = None) -> FoldedLogs:
    """What an entry of the store folds: its campaigns, or *campaign_id* alone, and its account."""
    return FoldedLogs.of((store_version(stores, campaign_id), account_version(stores)))


def list_hierarchy(
    stores: Stores,
    *,
    inside: CyclePath,
    dataset: str | None,
    lifecycle: ListingLifecycle,
    campaign_id: str | None,
    attached_only: bool,
    depth: int,
) -> HierarchyResponse:
    if attached_only and depth == 0:
        raise BadRequestError("`attached` keeps the cycles a producer holds; depth 0 serves none.")
    leaf, files = inner_tree(stores, inside), filable(stores.identity)
    # No manifest holds an open check-in, so the store is asked only after a stored lifecycle.
    stored: LifecycleFilter | None = None if lifecycle == "unstarted" else lifecycle
    walk = CampaignWalk([], {}) if stored is None else leaf.campaigns.walk_campaigns(dataset, lifecycle=stored)
    built: list[tuple[str, HierarchyCampaign]] = []
    own = account_version(leaf).version

    def entered(campaign: Campaign) -> HierarchyCampaign:
        return campaign_entry(leaf, inside, campaign, campaign_cycle_reads(leaf, campaign), depth=depth)

    for campaign in walk.readable:
        if campaign_id not in (None, one := campaign.campaign_id):
            continue
        sig = campaign, store_version(leaf, one).version, own
        row = partial(derived, ("listed", leaf.base_dir, one, depth, files), partial(entered, campaign), sig=sig)
        if (listed := walk.read(one, row)) is not None:
            built.append((campaign.root_cycle_id, listed))
    rooted: dict[str, list[HierarchyCampaign]] = {}
    for root, entry in sorted(built, key=lambda pair: pair[1].span.last_at, reverse=True):
        if attached_only:
            attached = [c for c in entry.children if c.state.attached]
            if not attached:
                continue
            entry = entry.model_copy(update={"children": attached})
        rooted.setdefault(root, []).append(entry)
    unstarted: list[UnstartedCampaign] = []
    # A check-in is the account's (`Stores.drafts`): an inner tree lists none.
    if not inside and campaign_id is None and not attached_only and lifecycle in ("unstarted", "all"):
        drafts = sorted(owned_drafts(leaf), key=lambda d: d.updated_at, reverse=True)
        unstarted = [unstarted_entry(leaf, draft) for draft in drafts if dataset in (None, draft.dataset_name)]
    started = [entry for group in rooted.values() for entry in group]
    attached = [c for entry in started for c in entry.children if c.state.attached]
    attached.sort(key=lambda c: RUN_PHASE_INFO[c.state.status.run_phase].dock_priority)
    delete, goes = CommandKind.DELETE_CAMPAIGN, "Its folder goes for good. What it spent stays on your account."
    unread = [one for one in walk.entries() if campaign_id in (None, one.campaign_id)]
    for at, old in enumerate(unread):
        if old.older and delete in files:
            sends: dict[str, JsonValue] = {"campaign_id": old.campaign_id, "keep_results": False}
            act = Act.deletes(delete, old.campaign_id, sends, says=f"{old.fault}\n\n{goes}")
            unread[at] = old.model_copy(update={"acts": [act]})
    return HierarchyResponse(
        entries=[*unstarted, *(StartedCampaign(**dict(entry), acts=_campaign_acts(entry, files)) for entry in started)],
        docked=[cycle.address for cycle in attached],
        unreadable=unread,
    )
