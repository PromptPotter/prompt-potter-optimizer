"""A fork as a draft: what it holds laid over the cycle it is cut from, and every draft's one read."""

from dataclasses import replace
from typing import Any

from promptpotter.application.bench.fork import carried, fork_config, fork_edge, named_candidate
from promptpotter.application.datasets.draft_build import (
    DraftCampaignWire,
    DraftReopenResponse,
    ForkCut,
    draft_wire,
    paying,
    reopened,
    setup_rows,
)
from promptpotter.application.datasets.draft_campaign import new_draft, owned_draft
from promptpotter.application.datasets.draft_patch import drafted_split, laid_start
from promptpotter.application.datasets.origin_readiness import OriginReadiness
from promptpotter.application.datasets.prompts import starting_point
from promptpotter.application.datasets.startability import campaign_dataset
from promptpotter.application.intelligence.block_pool import pool_entries
from promptpotter.application.jobs.launcher.admission import sends_on
from promptpotter.application.pipeline_resolve import (
    Resolution,
    cycle_config,
    draft_source,
    drawn_partition,
    edited_prompts,
    permitted_models,
    resolved,
    source_served,
    steer_verdict,
)
from promptpotter.application.pipeline_responses import resolve_pipeline_for_campaign, resolve_pipeline_for_fork
from promptpotter.application.preflight import refuse_off_tier
from promptpotter.application.read_workers import off_loop
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.application.scoring.formula.compiler import fitness_rows
from promptpotter.application.scoring.formula.matchers import fitting_texts
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, ConfigPatch
from promptpotter.domain.checkin_draft import DraftFile, ForkBasis, OriginResolution, SetupStep
from promptpotter.domain.command_payloads import OpenForkDraftPayload
from promptpotter.domain.cycle_config import CycleConfig
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.draft_edit import EditDraftPatch, StartAsked
from promptpotter.domain.layer_fold import Folded, Layer, fold_layers
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.opt_search_point import NodePrompt
from promptpotter.domain.pipeline_params import NODES_PATH, laid_calls, lay_nodes
from promptpotter.domain.pool import BlockPool
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import NotFoundError, OperatorInputError


def _beneath(
    stores: Stores, at: CampaignCycle, payload: OpenForkDraftPayload
) -> tuple[CutRead, CycleConfig, dict[str, Any]]:
    """What a fork of *at* lays its start over: what its cut reads that no ledger of its line holds (its candidate, refused
    where none is, the limits it keeps, `bench/fork.py::carried`), the cycle that lays, its config's document."""
    if (named := named_candidate(payload)) is not None:
        fork_edge(stores.campaigns.standing_rounds(at.hop, moment=None), payload.round, named)
    budget = carried(stores, at.hop, lifts=None if payload.keep_rounds else 0)
    cut, read = CutRead(candidate=named, budget=budget), resolved(stores, at).read
    stood = fork_config(stores, at, stores.campaigns.cut_span(at.hop, CycleStart(), cut, moment=None))
    held = stood.config.model_dump(mode="json", exclude_unset=True)
    calls, tier = laid_calls(read.dataset_overlay), laid_calls(read.laid.free_tier_overlay)
    held["pipeline_overlay"] = lay_nodes(calls, tier, held.get("pipeline_overlay", {}), *stood.start_nodes)
    return cut, stood, held


def fork_lay(stores: Stores, at: CampaignCycle, payload: OpenForkDraftPayload) -> Resolution:
    """A fork of *at* laid before its cut, its cycle as its mint reads back (`bench/fork.py::fork_config`), over what it
    stands on (`_beneath`) and what a pool it moves keeps. Refused where its asker may not babysit its steer
    (decisions.md § 0005), then by the lay itself: a setting the rounds it keeps would overrule, an evaluator that asks
    another reply than they were sent under or a grader they hold no reply of, a pool path that keeps nothing, an
    unknown candidate, a knob its optimizer does not take, and of what is typed a clear of nothing and a value off the
    free tier."""
    steer = payload.start.config.block("pipeline_overlay")
    if steer_verdict(stores, permitted_models(stores, at.campaign), steer) == "refused":
        raise NotFoundError("Not found", code="not_found")
    cut, stood, held = _beneath(stores, at, payload)
    laid = fork_config(stores, at, stores.campaigns.cut_span(at.hop, payload.start, cut, moment=None))
    forked = replace(ran := replace(resolved(stores, at), reads_menu=True), cycle=laid)
    if payload.keep_rounds:
        # Only run init reads these, and round 0 stands.
        for init in forked.optimizer.plan.initializers:
            steer = steer | {init.name: payload.start.config.block(*NODES_PATH, init.name, "config")}
        if named := ", ".join(f"{node}.{key}" for node, keys in steer.items() for key in keys):
            said = f"A rewind keeps rounds that carry their own settings, so its steer of {named} would never run."
            raise OperatorInputError(f"{said} Steer without `--rewind` (`keep_rounds`) to start from an edited origin.")
    typed = Layer("start", payload.start.config.stated, pressed=True)
    onto = {"pipeline_overlay": laid_calls(ran.read.dataset_overlay)}
    fold_layers(CAMPAIGN_RULE, [typed], under=Folded(held), onto=onto)
    forked.refuse_unoffered()
    refuse_off_tier(forked, replace(ran, cycle=stood), stores)
    evaluator = forked.proven_evaluator()
    said = ""
    if payload.keep_rounds and not forked.asks_as(ran):
        reads = ", ".join(fitness_rows(laid.config)) or "the evaluator's `fitness`"
        said = f"A rewind keeps rounds sent under their own reply form, and {reads} asks another: none would replay."
    elif payload.keep_rounds and evaluator.sending:
        kept = closed_rounds(stores, at.hop, evaluator, before_round=payload.round)
        waiting = [sheet for closed in kept for sheet in closed.held_rows.cells.values() if sheet.awaits()]
        if owed := {part for sheet in waiting for cell in sheet for part in cell.grade.awaits} & evaluator.sending:
            graders = ", ".join(sorted(owed))
            said = f"A rewind keeps rounds as they were answered, and {graders} has not graded them: they would read unscored."
    if said:
        raise OperatorInputError(f"{said} Fork without `--rewind` (`keep_rounds`) to measure from round 0 under it.")
    if (paths := forked.optimizer.in_play(BlockPool)) == ran.optimizer.in_play(BlockPool):
        return forked
    entries = pool_entries(stores, paths, drawn_partition(stores.campaigns, at.hop).answer_space)
    return replace(forked, cycle=laid.drawing(entries))


def _starts_from(stores: Stores, at: CampaignCycle, laid: CycleConfig) -> dict[str, NodePrompt]:
    """The prompts a cycle *laid* over *at*'s line runs (`starting_point`)."""
    nodes = resolved(stores, at).chain.prompt_nodes()
    return starting_point(campaign_dataset(stores, at.campaign), nodes, laid).prompts


def fork_press(stores: Stores, at: CampaignCycle, payload: OpenForkDraftPayload) -> OpenForkDraftPayload:
    """*payload* as held, its start cut to what moved off what the fork of *at* starts from (`_beneath`): a prompt node
    rides where its fields differ, an overlay key where its value differs from the row the pipeline read serves there or
    its node's `model` moves, which drops what the old one was sent with, all else as asked."""
    start, subject = payload.start, Subject.of((at.hop,))
    if (named := named_candidate(payload)) is not None:
        subject = subject._replace(candidate_id=named.arm, round=named.round)
    held = {node: prompt.fields for node, prompt in start.origin_prompts.items()}
    prompts = edited_prompts(held, _starts_from(stores, at, _beneath(stores, at, payload)[1]))
    config = start.config.stated
    if typed := config.pop("pipeline_overlay", None):
        rows, overlay = resolve_pipeline_for_campaign(stores, at.campaign, at=subject).node_config_schema, {}
        for node, keys in typed.items():
            served = {row.key: row.value for row in rows.get(node, [])}
            # A clear is the lay's to answer (`fork_lay`).
            moved = {k: v for k, v in keys.items() if v is None or k not in served or v != served[k]}
            if moved:
                overlay[node] = keys if "model" in moved else moved
        config |= {"pipeline_overlay": overlay} if overlay else {}
    cut = CycleStart(origin_prompts=prompts, config=ConfigPatch.model_validate(config))
    return OpenForkDraftPayload(**{**dict(payload), "start": cut})


def fork_ask(stores: Stores, parent: CampaignCycle, forked: Resolution, payload: OpenForkDraftPayload) -> LaunchAsk:
    """What the fork *forked* lays asks of money: it inherits no standing budget of its *parent*'s cycle."""
    declared, sends = forked.cycle.config.optimization.budget, sends_on(stores, forked)
    replaces = stores.charges.held_on(stores.campaigns.ledger(parent.hop)) if payload.keep_rounds else None
    return LaunchAsk(None, parent.campaign, declared, sends, payload.budget, supersedes=replaces)


def held_cut(draft: DraftFile) -> OpenForkDraftPayload:
    if not isinstance(draft.basis, ForkBasis):
        raise OperatorInputError(f"draft {draft.draft_id!r} is a check-in's: `start-checkin` starts it.")
    return draft.cut(draft.basis)


def open_fork(stores: Stores, payload: OpenForkDraftPayload) -> DraftCampaignWire:
    at = stores.campaigns.campaign_cycle(payload.hop)
    # A rewind's origin is its parent's, whose round 0 it lifts.
    laid = cycle_config(stores, at) if payload.keep_rounds else fork_lay(stores, at, payload).cycle
    prompts = _starts_from(stores, at, laid)
    basis = ForkBasis(**{name: getattr(payload, name) for name in ForkBasis.model_fields if name != "kind"})
    draft = new_draft(slug=at.campaign.dataset_name, basis=basis, n_samples=0, sample_preview=[], headers=[])
    return _kept(
        stores,
        draft.patch(
            config=payload.start.config.stated,
            origin_prompts={node: dict(prompt.fields) for node, prompt in prompts.items()},
            start=StartAsked(budget=payload.budget, lookahead=payload.lookahead),
            resolver_ran=True,
        ),
    )


def edit_fork(stores: Stores, draft: DraftFile, patch: EditDraftPatch) -> DraftCampaignWire:
    """*draft* with *patch* applied, refused whole where its fork would not be laid."""
    config, cut = draft.config, held_cut(draft)
    moves = {"config", "start"} | (set() if cut.keep_rounds else {"origin_prompts"})
    sent = set() if patch.start is None else patch.start.model_fields_set
    if stray := sorted((patch.model_fields_set - moves) | {f"start.{name}" for name in sent & {"roots", "into"}}):
        raise OperatorInputError(f"patch.{', patch.'.join(stray)}: a fork keeps its campaign's own.")
    if patch.config is not None:
        layers = [Layer("draft", config), Layer("edit", patch.config.stated, pressed=True)]
        onto = _beneath(stores, stores.campaigns.campaign_cycle(cut.hop), cut)[2]
        config = fold_layers(CAMPAIGN_RULE, layers, onto=onto).document
    prompts = {**draft.origin_prompts, **(patch.origin_prompts or {})}
    start = draft.start if patch.start is None else laid_start(draft.start, patch.start)
    return _kept(stores, draft.patch(config=config, origin_prompts=prompts, start=start))


def _kept(stores: Stores, draft: DraftFile) -> DraftCampaignWire:
    wire = fork_wire(stores, draft)
    stores.drafts.write_draft(draft)
    return wire


def fork_wire(stores: Stores, draft: DraftFile) -> DraftCampaignWire:
    cut = held_cut(draft)
    at = stores.campaigns.campaign_cycle(cut.hop)
    forked = fork_lay(stores, at, cut)
    config, permitted, paid = forked.cycle.config, permitted_models(stores, at.campaign), paying(stores, forked)
    rows = setup_rows(draft, config, below=config.evaluator, stated=None, paid_by=paid)
    line, named = at.campaign.label or at.campaign.dataset_name, named_candidate(cut)
    if named is not None:
        arm = stores.campaigns.standing_rounds(at.hop, moment=None).at(named.round).arms[named.arm]
        line += f", from {arm.state.label}"
    return DraftCampaignWire(
        draft_id=draft.draft_id,
        held=draft,
        fork=ForkCut(
            address=cut.address,
            round=cut.round,
            candidate_id=cut.candidate_id,
            keep_rounds=cut.keep_rounds,
            steer=steer_verdict(stores, permitted, cut.start.config.block("pipeline_overlay")),
            permitted=permitted,
        ),
        config=config,
        goal=None,
        pipeline=resolve_pipeline_for_fork(stores, at, draft.draft_id, forked),
        proposals=[],
        answer_terms_size=0,
        active_steps=list(forked.chain.active_steps),
        connectors=[],
        modes=[],
        mode=None,
        dependencies=[],
        readiness=OriginReadiness(gaps=()),
        recap=f"A fork of {line}: PromptPotter will go on from round {cut.round}, the earlier rounds kept."
        if cut.keep_rounds
        else f"A fork of {line}: PromptPotter will start over beside it, from the prompt held here.",
        setup={SetupStep.SCORING: rows[SetupStep.SCORING], SetupStep.RUN: [paid, rows[SetupStep.RUN][1]]},
        graders=fitting_texts(forked.bank),
    )


async def read_draft_wire(stores: Stores, draft: DraftFile) -> DraftCampaignWire:
    if isinstance(draft.basis, ForkBasis):
        return await off_loop(fork_wire, stores, draft)
    return await off_loop(draft_wire, stores, draft, await source_served(stores, draft_source(stores, draft)))


async def reopen_draft(stores: Stores, draft_id: str) -> DraftReopenResponse:
    """404 once started or discarded."""
    draft = await off_loop(owned_draft, stores, draft_id)
    if isinstance(draft.basis, ForkBasis):
        wire = await off_loop(fork_wire, stores, draft)
        return DraftReopenResponse(draft=wire, resolution=OriginResolution(), turn_owed=False, turn_refusal=None)
    served = await source_served(stores, draft_source(stores, draft))
    return await off_loop(reopened, stores, await off_loop(drafted_split, stores, draft, served), served)
