import asyncio
import re
from collections.abc import Container
from dataclasses import replace
from typing import Any, get_args

from pydantic import Field

from promptpotter.application.datasets.authored import DatasetDefinition
from promptpotter.application.datasets.draft_campaign import draft_modes, mode_exclusions, owned_draft
from promptpotter.application.datasets.origin_readiness import (
    CHECKLIST_FIELDS,
    SETUP_STEP_TITLES,
    FieldGap,
    OriginReadiness,
    column_gaps,
)
from promptpotter.application.jobs.launcher.admission import account_wallet, launch_bound, refuse_money, sends_on
from promptpotter.application.optimizer_manifest import checkin_manifest, seat_place
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    draft_pipeline,
    draft_source,
    source_config,
    source_served,
    unrunnable_refusal,
)
from promptpotter.application.pipeline_responses import CampaignPipelineResponse, resolve_pipeline_for_draft
from promptpotter.application.preflight import refuse_off_tier, route_refusal
from promptpotter.application.read_workers import off_loop
from promptpotter.application.scoring.formula.compiler import own_parts
from promptpotter.application.scoring.formula.matchers import FIELD_SHARE, FIELD_VERDICTS, fitting_texts
from promptpotter.connectors import upload_choices
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign_config import CampaignConfig, OptimizationConfig, RunGoal
from promptpotter.domain.checkin_draft import (
    DraftFile,
    HeldDraft,
    OriginResolution,
    RaisedCommand,
    SetupStep,
    UploadBasis,
)
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.money_admit import LaunchAsk, Send
from promptpotter.domain.money_text import budget_text
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_manifest import CHECKIN_NODE
from promptpotter.domain.pipeline_schema import NodeRole
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.scoring import RoleWord, ScoringFormulaError
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import CAP_AXIS_INFO, SPEND_KIND_LABELS, Budget, CapAxis, key_provider, key_said
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.llm.wallet import key_ring, provider_send
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError, PotterError


class DraftDependency(FrozenModel):
    """One input the draft's active pipeline needs. Soft: unfulfilled, it does not block mint."""

    kind: str
    node: str
    title: str
    hint: str
    fulfilled: bool


class PipelineMode(StrictModel):
    """One pipeline the connector declares, as a check-in's Mode offers it."""

    name: str
    steps: list[str]
    pickable: bool = Field(description="`EditDraftPatch.mode` takes it: on any upload, or where its chain holds them.")


class ConnectorChoice(StrictModel):
    """One connector an upload may run on, taken by `EditDraftPatch.connector`."""

    name: str
    says: str = Field(description="Its one clause about itself.")


class HeldFile(StrictModel):
    """A file beside the rows (`checkin_draft.py::DroppedFile`) less its text."""

    filename: str
    rows_left_out: int = Field(description="How many inputs of the rows it quoted, which no model reads there.")


class DraftCampaignWire(StrictModel):
    """A check-in's draft as every check-in route answers it; Start mints its campaign."""

    draft_id: str
    held: HeldDraft
    config: CampaignConfig = Field(description="What Start declares: the draft's partial config laid over its basis.")
    goal: RunGoal | None = Field(description="What the run serves; null where it optimizes an optimizer (L4).")
    pipeline: CampaignPipelineResponse = Field(description="`GET /campaigns/{id}/pipeline`'s answer, off the draft.")
    proposals: list[RaisedCommand] = Field(description="What the upload's own rows propose, recomputed per read.")
    answer_terms_size: int = Field(description="A count: a library runs to tens of thousands.")
    files: list[HeldFile] = Field(
        default_factory=list, description="The files its check-in's model reads beside the rows."
    )
    active_steps: list[str] = Field(description="The chain this draft runs, in order.")
    connectors: list[ConnectorChoice] = Field(
        description="What may answer an upload's rows; empty on a reused dataset, whose definition names its own."
    )
    modes: list[PipelineMode] = Field(description="The pipelines its connector declares; empty where it declares none.")
    mode: str | None = Field(description="The mode whose steps are `active_steps`; null where none matches.")
    dependencies: list[DraftDependency]
    readiness: OriginReadiness = Field(description="The server's mint gate, recomputed per read.")
    launch_refusal: Refusal | None = Field(description="Start's refusal at the declared budget; null if it admits.")
    recap: str = Field(description="One plain sentence restating what this draft would run.")
    setup_schema: dict[str, Any] = Field(description="JSON Schema of the settings.")


async def read_draft_wire(stores: Stores, draft: DraftFile) -> DraftCampaignWire:
    served = await source_served(stores, draft_source(stores, draft))
    return await off_loop(draft_wire, stores, draft, served)


async def kept_draft_wire(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftCampaignWire:
    """*draft* kept once its response is built, off the loop: the wire reads the account's wallet."""

    def _kept() -> DraftCampaignWire:
        wire = draft_wire(stores, draft, served)
        stores.drafts.write_draft(draft)
        return wire

    return await asyncio.to_thread(_kept)


class DraftReopenResponse(StrictModel):
    """A re-opened check-in: its draft and what the last resolver turn left."""

    draft: DraftCampaignWire
    resolution: OriginResolution = Field(description="What the last resolver turn left, as `resolve-origin` answered.")
    turn_owed: bool = Field(
        description="A check-in turn is owed: none set this draft up and no prompt is authored, or none read a file it "
        "holds; false, only a re-run buys one."
    )
    turn_refusal: Refusal | None = Field(description="What refuses a check-in turn now; null where one may be bought.")


async def reopen_draft(stores: Stores, draft_id: str) -> DraftReopenResponse:
    """404 once started or discarded."""
    draft = await off_loop(owned_draft, stores, draft_id)
    served = await source_served(stores, draft_source(stores, draft))
    return await off_loop(_reopened, stores, draft, served)


def _reopened(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftReopenResponse:
    pipeline = draft_pipeline(stores, draft, served)
    refused = turn_refusal(stores, draft, pipeline, draft_source(stores, draft).dataset)
    return DraftReopenResponse(
        draft=draft_wire(stores, draft, served),
        resolution=draft.resolution,
        turn_owed=draft.resolver_owed(),
        turn_refusal=None if refused is None else Refusal.of(refused),
    )


def proposed_labels(pipeline: Resolution) -> tuple[str, ...] | None:
    """The labels its rows propose as a fixed set, while neither the check-in nor a definition says whether they are
    one and its scoring would read them; ``None`` where they propose none."""
    bank = pipeline.bank
    if bank is None or bank.fixed_answers is not None:
        return None
    fixed = bank.stating(True).facts(pipeline.bank_facts.two_valued_observations)
    return replace(pipeline, bank_facts=fixed).labels if bank.repeats_answers else None


def drafted_parts(draft: DraftFile, config: CampaignConfig, bank: Bank | None) -> dict[str, str | None]:
    """Each part an upload's *bank* drafts that *config* does not run, by name: the first `fitness` text reading a reply
    against its every truth (`fitting_texts`) unless the running one does, and beside a share `fields`, its verdicts,
    ``None`` taking out one no truth holds. A part the operator laid (`evaluator.<name>` confirmed) is theirs."""
    if bank is None or not isinstance(draft.basis, UploadBasis):
        return {}
    fitness, laid = config.graded_parts.fitness, config.evaluator
    fit = [text for text in fitting_texts(bank) if "predicted" in text]
    theirs = {n for n in (fitness, "fields") if draft.field_provenance.get(f"evaluator.{n}") is Provenance.CONFIRMED}
    if not fit or (fitness in theirs and laid.get(fitness) != FIELD_SHARE):
        return {}
    text = laid[fitness] if laid.get(fitness) in fit else fit[0]
    drafted = {fitness: text, "fields": FIELD_VERDICTS if FIELD_SHARE in fit else None}
    return {n: t for n, t in drafted.items() if n not in theirs and laid.get(n) != t}


def row_proposals(draft: DraftFile, pipeline: Resolution) -> list[RaisedCommand]:
    """What the dataset's own rows propose, on the channel a resolver turn's proposals ride."""
    offered: list[RaisedCommand] = []
    if (labels := proposed_labels(pipeline)) is not None:
        field = "fixed_answers"
        label = CHECKLIST_FIELDS[field].proposal.format(" | ".join(labels))
        evidence = f"{len(labels)} distinct answers over {draft.n_samples} rows"
        patch = EditDraftPatch(fixed_answers=True)
        offered.append(RaisedCommand.of(draft.draft_id, patch, field, label, evidence))
    config = pipeline.cycle.config
    # One proposal: a part over these golds is refused beside a `fitness` that grades none of them. None beside a turn's
    # for the same part, which quotes a person.
    turned = {command.field for command in draft.resolution.raised}
    drafted = drafted_parts(draft, config, pipeline.bank)
    if drafted and (field := f"evaluator.{next(iter(drafted))}") not in turned:
        patch = EditDraftPatch.model_validate({"config": {"evaluator": drafted}})
        if part_refusal(pipeline, patch) is None:
            fitness, gold = config.graded_parts.fitness, f"every “{draft.column_ground_truth}”"
            running = f"the running {config.evaluator.get(fitness)!r} does not grade {gold}"
            evidence = running if fitness in drafted else f"{gold} names its fields"
            said = "; ".join(f"Take {n} out" if t is None else f"Score {n} by “{t}”" for n, t in drafted.items())
            offered.append(RaisedCommand.of(draft.draft_id, patch, field, said, evidence))
    return offered


def part_refusal(pipeline: Resolution, patch: EditDraftPatch) -> PotterError | None:
    """What refuses the evaluator parts *patch* lays over *pipeline*, answered, never raised: asked before a proposal
    offers them, as the edit that applies them is."""
    if patch.config is None or not (parts := patch.config.block("evaluator")):
        return None
    try:
        pipeline.overlaid(Layer("proposal", {"evaluator": parts})).proven_evaluator()
    except (OperatorInputError, ScoringFormulaError) as refused:
        return refused
    return None


def origin_readiness(draft: DraftFile, pipeline: Resolution) -> OriginReadiness:
    """Over the *pipeline* the draft's declaration resolves to. Ready is not mintable: a node's
    required ``{{template vars}}`` are checked only at mint."""
    gaps = column_gaps(draft)
    if (labels := proposed_labels(pipeline)) is not None:
        hint = (
            f"Say whether every answer is one of these {len(labels)}, which the solver is then shown (true), "
            f"or not (false): {' | '.join(labels)}."
        )
        gaps.append(FieldGap.of("fixed_answers", "proposed_unconfirmed", hint))
    said = draft.field_provenance.get("task_description", Provenance.UNSET)
    if said is not Provenance.CONFIRMED or draft.raw_task_description is None:
        proposed = said is Provenance.PROPOSED
        gaps.append(
            FieldGap.of(
                "task_description",
                "proposed_unconfirmed" if proposed else "unset",
                "Describe what the prompt should do. [task framing]"
                + (" (proposed — confirm or correct)." if proposed else ""),
            )
        )
    gaps += [
        FieldGap.of(
            f"node.{node.name}.model",
            "unset",
            f"Set the model for LLM node {node.name!r} in the {SETUP_STEP_TITLES[SetupStep.PIPELINE]} step.",
        )
        for node in pipeline.chain.nodes
        if node.is_llm and not pipeline.params.node(node.name).model
    ]
    return OriginReadiness(gaps=tuple(gaps))


def turn_refusal(
    stores: Stores, draft: DraftFile, pipeline: Resolution, dataset: DatasetDefinition | None
) -> PotterError | None:
    """THE refusal a check-in turn on *draft* meets before its paid call, answered, never raised: what run init
    refuses (a turn's prompt slots are the chain's), then its provider's unpaid key. `resolve-origin` raises it, a
    reopened draft serves it; a route stands, since a turn may set the model that clears it."""
    if (refused := unrunnable_refusal(pipeline, draft.dataset_name, dataset)) is not None:
        return refused
    provider = checkin_manifest(stores.root).config.answered_by()[0]
    send = provider_send(stores, pipeline.cycle.config.keys, seat_place(CHECKIN_NODE), provider)
    return send.unpaid() if send.payer is None else None


def draft_wire(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftCampaignWire:
    pipeline, source = draft_pipeline(stores, draft, served), draft_source(stores, draft)
    config = pipeline.cycle.config
    active = list(pipeline.chain.active_steps)
    upload = isinstance(draft.basis, UploadBasis)
    modes = [
        PipelineMode(name=name, steps=steps, pickable=upload or mode_exclusions(pipeline.declared, steps) is not None)
        for name, steps in draft_modes(served.over({})).items()
    ]
    sends = sends_on(stores, source_config(stores, source), source.connector)
    # What its Start is refused for, off the draft alone: run init's, its mint's routes', then its money.
    unrunnable = unrunnable_refusal(pipeline, draft.dataset_name, source.dataset)
    refused: PotterError | None = unrunnable or route_refusal(pipeline)
    if refused is None:
        try:
            refuse_off_tier(pipeline, None, stores)
            refuse_money(stores, [LaunchAsk(None, None, config.optimization.budget, sends)])
        except PotterError as barred:
            refused = barred
    sources = ", ".join(sorted(n.name for n in pipeline.chain.running_nodes if n.role == NodeRole.CANDIDATE_SOURCE))
    return DraftCampaignWire(
        draft_id=draft.draft_id,
        held=draft,
        config=config,
        goal=None if source.connector.self_optimization else RunGoal.of(config),
        pipeline=resolve_pipeline_for_draft(stores, draft, pipeline),
        answer_terms_size=len(draft.answer_terms),
        files=[HeldFile(**file.model_dump(exclude={"text"})) for file in draft.files],
        active_steps=active,
        connectors=[ConnectorChoice(name=n, says=c.says) for n, c in upload_choices().items()] if upload else [],
        modes=modes,
        mode=next((m.name for m in modes if m.steps == active), None),
        dependencies=[
            DraftDependency(
                kind="answer_terms",
                node=sources,
                title="Answer terms",
                hint=f"The candidate-source stage ({sources}) ranks each query against a target library. Drop the full "
                "target list (one entry per line, or a single-column CSV/Excel) so ranking isn't limited to the "
                "answers already in your data.",
                fulfilled=bool(draft.answer_terms),
            )
        ]
        if sources
        else [],
        readiness=origin_readiness(draft, pipeline),
        proposals=row_proposals(draft, pipeline),
        launch_refusal=None if refused is None else Refusal.of(refused),
        recap=_recap(draft, served.connector.name, config),
        setup_schema=setup_schema(
            draft,
            config,
            below=source.layers._replace(campaign={}).folded().document.get("evaluator") or {},
            stated=None if source.dataset is None else source.dataset.fixed_answers,
            launch=launch_bound(account_wallet(stores), sends),
            graders=fitting_texts(pipeline.bank),
            paid_by=_paid_by(stores, pipeline, sends),
        ),
    )


def _paid_by(stores: Stores, pipeline: Resolution, sends: tuple[Send, ...]) -> dict[str, Any]:
    """Which key pays (`CampaignConfig.keys`), said in a line by who pays now, and opened a pick per provider and per
    part. A backend that answers on its own key offers none."""
    said: dict[str, dict[str, None]] = {}
    words = dict[str, str](SPEND_KIND_LABELS.items())
    on: dict[str, set[str]] = {provider: {provider} for _, provider in pipeline.paid_places if provider}
    for place, provider in pipeline.paid_places:
        on.setdefault(part := place.partition("/")[0], set()).add(provider)
        payer = provider_send(stores, pipeline.cycle.config.keys, place, provider).payer if provider else sends[0].payer
        said.setdefault("no key" if payer is None else key_said(payer), {})[words[part]] = None
    fields = {}
    for place, providers in on.items():
        ring = [key for key in key_ring(stores) if not providers.isdisjoint((key_provider(key), ""))]
        clears = "as above" if place in words else "your default"
        fields[place] = {"type": "string", "title": words.get(place, place), "enum": ring, "clears": clears}
    own = {} if "backend" in on else {"description": f"{pipeline.connector.name} answers on its own key."}
    folded = "; ".join(key if len(said) == 1 else f"{', '.join(parts)}: {key}" for key, parts in said.items())
    return _object(fields, title="Paid by", folded=folded, **own)


def _recap(draft: DraftFile, connector: str, config: CampaignConfig) -> str:
    """No rounds: the Start step sends them after this is said."""
    task = draft.raw_task_description or ""
    first = next((line.strip() for line in task.splitlines() if line.strip()), "")
    title = re.sub(r"[.\s]+$", "", re.sub(r"^#+\s*", "", first))
    lead = (
        f"evolve a prompt for “{title}”"
        if 0 < len(title) <= 72
        else f"evolve a prompt that turns each “{draft.column_query or 'your input'}” into "
        f"the right “{draft.column_ground_truth or 'the target'}”"
    )
    part = config.graded_parts.fitness
    fitness = config.evaluator.get(part)
    scored = f"scoring by {fitness}" if fitness is not None else f"with no {part!r} part to score by"
    return f"PromptPotter will {lead} — running {connector}, {scored}."


def _field(schema: dict[str, Any], name: str, title: str, said: str | None = None) -> dict[str, Any]:
    """One property off a model's own schema, so its bounds have one source; the null arm drops.
    Its developer `description` is never served: an operator line is *said*."""
    prop = dict(schema["properties"][name])
    prop.pop("description", None)
    arms = [arm for arm in prop.pop("anyOf", ()) if arm.get("type") != "null"]
    prop = {**(arms[0] if arms else {}), **prop}
    if prop.get("default") is None:
        prop.pop("default", None)
    return {**prop, "title": title, **({} if said is None else {"description": said})}


def setup_schema(
    draft: DraftFile,
    config: CampaignConfig,
    *,
    below: Container[str],
    stated: bool | None,
    launch: Budget,
    graders: list[str],
    paid_by: dict[str, Any],
) -> dict[str, Any]:
    """*config*: what the draft resolves to; its budget is the declared ceiling a blank launch cap leaves binding.
    *below*: the evaluator parts a layer under the draft writes, which show through where the draft's own text drops.
    *stated*: what a saved dataset's definition says of its answers, which a blank leaves standing.
    *graders*: the texts its rows may be graded by (`fitting_texts`), the `fitness` part's `examples`."""
    patch, budget, declared = EditDraftPatch.model_json_schema(), Budget.model_json_schema(), config.optimization.budget

    def column(key: str, title: str) -> dict[str, Any]:
        said = draft.field_provenance.get(key, Provenance.UNSET)
        unsaid = said is Provenance.CONFIRMED
        return {"type": "string", "title": title, "enum": list(draft.headers)} | (
            {} if unsaid else {"description": said.value}
        )

    def cap(axis: CapAxis, bound: float | None = None) -> dict[str, Any]:
        """Bounded at what admission takes, never defaulted to it: a clamped run halts mid-way."""
        field = _field(budget, axis, CAP_AXIS_INFO[axis].title)
        return field if bound is None else {**field, "maximum": bound}

    # What a blank launch cap leaves binding: the declared ceiling, else the account's allowance.
    money = (
        "your account's allowance"
        if declared.usd is None and declared.tokens is None
        else f"the campaign's {budget_text(declared)} ceiling"
    )
    rounds = declared.rounds
    over = "with no rounds cap" if rounds is None else f"over {'1 round' if rounds == 1 else f'up to {rounds} rounds'}"
    said = "Stop once the adopted prompt, measured again, surely reaches this; blank never stops on fitness."
    halt = _field(OptimizationConfig.model_json_schema(), "halt_at_fitness", "Halt at fitness", said)
    data = {
        "slug": _field(patch, "slug", "Name"),
        "column_query": column("column.query", "Input column"),
        "column_ground_truth": column("column.ground_truth", "Target column"),
    }
    data["fixed_answers"] = {
        "type": "string",
        "title": "Every answer is one of a fixed set",
        "enum": ["true", "false"],
        **({} if stated is None else {"description": f"{str(stated).lower()} in the dataset"}),
    }
    caps = {"usd": cap("usd", launch.usd), "tokens": cap("tokens", launch.tokens)}
    caps |= {"rounds": cap("rounds"), "wall_clock_s": cap("wall_clock_s")}
    campaign = {"optimization": _object({"halt_at_fitness": halt}), "keys": paid_by}
    if isinstance(draft.basis, UploadBasis):
        said = "The search never reads them, and grading on them is a press of its own, so a start costs nothing more."
        bench = _field(config.dataset_split.model_json_schema(), "bench", "Rows kept for the final check", said)
        campaign["dataset_split"] = _object({"bench": bench}, required=["bench"])
    run = {
        "config": _object(campaign, title="This campaign"),
        "start": _object(
            {
                "budget": _object(
                    caps, title="This launch only", description=f"Left blank, {money} binds this launch, {over}."
                )
            }
        ),
    }
    # One text field per part the knob names and each the draft lays beside them; adding a part or moving the knob is
    # `--set`'s and REST's (B18).
    roles: dict[str, list[str]] = {}
    for role in get_args(RoleWord):
        roles.setdefault(config.graded_parts.part(role), []).append(role)
    parts = {
        name: {"type": "string", "minLength": 1, "title": f"{name} ({', '.join(words)})" if words else name}
        for name, words in {**roles, **{n: [] for n in draft.config.get("evaluator") or {} if n not in roles}}.items()
    }
    fitness, composite = config.graded_parts.fitness, config.graded_parts.composite
    parts[fitness]["examples"] = graders
    required = [name for name in parts if name in below or name in roles.keys() - own_parts(config.graded_parts)]
    if composite != fitness and composite in required:
        # Its blank weighs nothing: the `fitness` part by its name.
        parts[composite]["blank"] = fitness
        required.remove(composite)
    scoring = {"config": _object({"evaluator": _object(parts, required=required)}, title="This campaign")}
    steps: dict[str, Any] = {
        SetupStep.DATA: _object(data, title=SETUP_STEP_TITLES[SetupStep.DATA], required=["slug"]),
        SetupStep.SCORING: _object(scoring, title=SETUP_STEP_TITLES[SetupStep.SCORING]),
        SetupStep.RUN: _object(run, title=SETUP_STEP_TITLES[SetupStep.RUN]),
    }
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", **_object(steps)}


def _object(properties: dict[str, Any], **keys: object) -> dict[str, Any]:
    return {"type": "object", **keys, "properties": properties}


def draft_task_context(draft: DraftFile) -> TaskDecomposition:
    return TaskDecomposition.from_dict({**draft.decomposed_task_context, "raw_description": draft.confirmed_task()})
