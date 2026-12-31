import asyncio
import re
from collections.abc import Container
from dataclasses import replace
from typing import Any, get_args

from pydantic import BaseModel, Field

from promptpotter.application.datasets.authored import DatasetDefinition
from promptpotter.application.datasets.draft_campaign import draft_modes, mode_exclusions
from promptpotter.application.datasets.origin_readiness import CHECKLIST_FIELDS, FieldGap, OriginReadiness, column_gaps
from promptpotter.application.datasets.startability import draft_bank
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.optimizer_manifest import checkin_manifest, seat_place
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    draft_pipeline,
    draft_source,
    sends_on,
    unrunnable_refusal,
)
from promptpotter.application.pipeline_responses import CampaignPipelineResponse, resolve_pipeline_for_draft
from promptpotter.application.scoring.formula.compiler import own_parts
from promptpotter.application.scoring.formula.matchers import FIELD_SHARE, FIELD_VERDICTS, fitting_texts
from promptpotter.connectors import upload_choices
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign_config import CampaignConfig, OptimizationConfig, RunGoal
from promptpotter.domain.checkin_draft import (
    DatasetBasis,
    DraftFile,
    HeldDraft,
    OriginResolution,
    RaisedCommand,
    SetupStep,
    UploadBasis,
)
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.money_admit import sends_draw_coupon
from promptpotter.domain.money_text import budget_text
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_manifest import CHECKIN_NODE
from promptpotter.domain.pipeline_overlay import SteerVerdict
from promptpotter.domain.pipeline_schema import NodeRole, Setting, number_row
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.scoring import RoleWord, ScoringFormulaError
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import CAP_AXIS_INFO, HOST, MONEY_AXES, SPEND_KIND_LABELS, Budget, key_provider, key_said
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
    rows_left_out: int = Field(description="How many rows it quoted the input of, which no model reads there.")
    sheet: str = Field(description="Which sheet of its workbook was read, where it holds several.")
    kept: str = Field(
        description="The name it is kept under, by which `block_pool.active` takes a set of prompt blocks."
    )
    block_set: bool = Field(description="Whether it is such a set; the model reads none of it.")


class SetupRow(Setting):
    """One setting of a check-in, written at its `EditDraftPatch` path."""

    path: list[str]
    title: str
    unit: str = Field(default="", description="What it is typed in; the wire carries `scale` times it.")
    scale: float = 1
    blank: str | None = Field(default=None, description="What an emptied box states; null drops the value.")
    stands: str = Field(default="", description="SERVED: what applies while it holds no value, greyed in its box.")
    clears: str | None = Field(default=None, description="An enum's pick that drops its value; null offers none.")
    required: bool = False
    max_length: int | None = None


class SetupGroup(StrictModel):
    title: str
    description: str = ""
    folded: str | None = Field(default=None, description="Its answer in one line, where it is drawn closed under it.")
    rows: list[SetupRow | SetupGroup]


class ForkCut(StrictModel):
    """Where a fork's draft is cut, and what its steer meets."""

    address: str = Field(description="The cycle it is cut from")
    round: int
    candidate_id: str = Field(description="The candidate it starts from; empty for its cycle's own line")
    keep_rounds: bool = Field(description="It lifts the rounds below `round`, whose settings and prompts stand")
    steer: SteerVerdict = Field(description="`clean` inside what each node permits; `hands_on` outside it")
    permitted: dict[str, list[str]] = Field(description="Each node's permitted models")


class DraftCampaignWire(StrictModel):
    """A check-in's draft as every check-in route answers it; Start mints its campaign."""

    draft_id: str
    held: HeldDraft
    fork: ForkCut | None = Field(default=None, description="Null on a check-in, whose Start mints a campaign.")
    config: CampaignConfig = Field(description="What Start declares: the draft's partial config laid over its basis.")
    goal: RunGoal | None = Field(
        description="What the run serves; null on a fork and where it optimizes an optimizer (L4)."
    )
    pipeline: CampaignPipelineResponse = Field(description="`GET /campaigns/{id}/pipeline`'s answer, off the draft.")
    proposals: list[RaisedCommand] = Field(description="What the upload's own rows propose, recomputed per read.")
    answer_terms_size: int = Field(description="A count: a library runs to tens of thousands.")
    files: list[HeldFile] = Field(
        default_factory=list, description="The files handed in beside the rows, which its check-in's model reads."
    )
    active_steps: list[str] = Field(description="The chain this draft runs, in order.")
    connectors: list[ConnectorChoice] = Field(
        description="What may answer an upload's rows; empty on a reused dataset, whose definition names its own."
    )
    modes: list[PipelineMode] = Field(description="The pipelines its connector declares; empty where it declares none.")
    mode: str | None = Field(description="The mode whose steps are `active_steps`; null where none matches.")
    dependencies: list[DraftDependency]
    readiness: OriginReadiness = Field(description="The server's mint gate, recomputed per read.")
    recap: str = Field(description="One plain sentence restating what this draft would run.")
    bounds: str = Field(description="SERVED: its Start's limit, rounds and payer in one line.")
    setup: dict[SetupStep, list[SetupRow | SetupGroup]] = Field(description="The settings of each step that has some.")
    graders: list[str] = Field(description="The texts its rows may be graded by, the `fitness` part's pick list.")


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


def reopened(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftReopenResponse:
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
    required ``{{template vars}}`` are checked only at mint. A copy owes none: the campaign it copies started."""
    if isinstance(draft.basis, DatasetBasis) and draft.basis.campaign_id is not None:
        return OriginReadiness(gaps=())
    gaps, (fields, graded) = column_gaps(draft), draft.reply_shape(pipeline.chain)
    if fields and not (gaps or graded):
        hint = f"Say which field of the answer holds “{draft.column_ground_truth}”: {', '.join(fields)}."
        gaps.append(FieldGap.of("answer_field", "unset", hint))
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
    return OriginReadiness(gaps=tuple(gaps))


def turn_refusal(
    stores: Stores, draft: DraftFile, pipeline: Resolution, dataset: DatasetDefinition | None
) -> PotterError | None:
    """THE refusal a check-in turn on *draft* meets before its paid call, answered, never raised: what run init refuses (a
    turn's prompt slots are the chain's), a file naming what no start prompt may, then its provider's unpaid key.
    `resolve-origin` raises it, a reopened draft serves it; a route stands: a turn may set the model that clears it."""
    if (refused := unrunnable_refusal(pipeline, draft.dataset_name, dataset)) is not None:
        return refused
    for file in [] if draft.own_prompt or pipeline.bank is None else draft.files:
        laid = draft.patch({"origin_prompts": Provenance.CONFIRMED}, origin_prompts={"": {"": file.text}})
        try:
            draft_bank(stores, laid, dataset)
        except OperatorInputError as kept:
            return OperatorInputError(f"{file.filename}: {kept}. Take it out of the file and hand the file in again.")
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
    sources = ", ".join(sorted(n.name for n in pipeline.chain.running_nodes if n.role == NodeRole.CANDIDATE_SOURCE))
    paid, bound = paying(stores, pipeline), binding(stores, draft, pipeline)
    setup = setup_rows(
        draft,
        config,
        below=source.layers._replace(campaign={}).folded().document.get("evaluator") or {},
        stated=None if source.dataset is None else source.dataset.fixed_answers,
        paid_by=paid,
        bound=bound,
    )
    fields, graded = draft.reply_shape(pipeline.chain)
    if len(fields) > 1:
        setup[SetupStep.DATA].append(_row("answer_field", "Graded field", ", ".join(graded) or None, options=[*fields]))
    return DraftCampaignWire(
        draft_id=draft.draft_id,
        held=draft,
        config=config,
        goal=None if source.connector.self_optimization else RunGoal.of(config),
        pipeline=resolve_pipeline_for_draft(stores, draft, pipeline),
        answer_terms_size=len(draft.answer_terms),
        files=[HeldFile(**file.model_dump(include=set(HeldFile.model_fields))) for file in draft.files],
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
        recap=_recap(draft, served.connector.name, config),
        bounds=bounds_text(draft, bound, paid),
        setup=setup,
        graders=fitting_texts(pipeline.bank),
    )


def paying(stores: Stores, pipeline: Resolution) -> SetupGroup:
    """Which key pays (`CampaignConfig.keys`), said in a line by who pays now, and opened a pick per provider and per
    part, one no longer held still named. A backend that answers on its own key offers none."""
    said: dict[str, dict[str, None]] = {}
    words = dict[str, str](SPEND_KIND_LABELS.items())
    on: dict[str, set[str]] = {provider: {provider} for _, provider in pipeline.paid_places if provider}
    for place, provider in pipeline.paid_places:
        on.setdefault(part := place.partition("/")[0], set()).add(provider)
        payer = provider_send(stores, pipeline.cycle.config.keys, place, provider).payer if provider else HOST
        key = "no key" if payer is None else key_said(payer, stores.identity.tenant_id)
        said.setdefault(key, {})[words[part]] = None
    rows: list[SetupRow | SetupGroup] = []
    for place, providers in on.items():
        ring = [key for key in key_ring(stores) if not providers.isdisjoint((key_provider(key), ""))]
        clears = "as above" if place in words else "your default"
        paid = pipeline.cycle.config.keys.get(place)
        picks = ring if paid is None or paid in ring else [*ring, paid]
        rows.append(_row(f"config.keys.{place}", words.get(place, place), paid, options=picks, clears=clears))
    own = "" if "backend" in on else f"{pipeline.connector.name} answers on its own key."
    folded = "; ".join(key if len(said) == 1 else f"{', '.join(parts)}: {key}" for key, parts in said.items())
    return SetupGroup(title="Paid by", folded=folded, description=own, rows=rows)


def binding(stores: Stores, draft: DraftFile, pipeline: Resolution) -> Budget:
    """What binds each run of *draft*'s start: its own caps over the declared ones, the free tier's at most."""
    bound, tier = pipeline.cycle.config.optimization.budget.over(draft.start.budget), tier_ceiling(stores)
    if tier is None or not sends_draw_coupon(sends_on(stores, pipeline)):
        return bound
    return bound.over(Budget(usd=tier if bound.usd is None else min(bound.usd, tier)))


def bounds_text(draft: DraftFile, bound: Budget, paid_by: SetupGroup) -> str:
    each = " a root" if len(draft.start.roots) > 1 else ""
    limit = "No spending limit" if bound.capping.named.isdisjoint(MONEY_AXES) else f"At most {budget_text(bound)}{each}"
    n = bound.rounds
    rounds = "no rounds limit" if n is None else "1 round" if n == 1 else f"up to {n} rounds"
    return " · ".join(filter(None, (limit, rounds, paid_by.folded or paid_by.description)))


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
    quoted = f" It asks none of the {n} rows the starting prompt quotes." if (n := len(draft.given_away)) else ""
    shown = f" The final check asks none of the {n} rows the check-in has read." if (n := len(draft.shown)) else ""
    return f"PromptPotter will {lead} — running {connector}, {scored}.{quoted}{shown}"


def _row(at: str, title: str, value: object, *, off: type[BaseModel] | None = None, **facts: Any) -> SetupRow:
    """The setting written at *at*: an enum, or what the field of *off* it is takes, so its bounds have one source."""
    path = at.split(".")
    if off is not None:
        facts = number_row(off, path[-1]) | facts
    return SetupRow.model_validate(
        {"key": path[-1], "path": path, "title": title, "value": value, "kind": "enum"} | facts
    )


def setup_rows(
    draft: DraftFile,
    config: CampaignConfig,
    *,
    below: Container[str],
    stated: bool | None,
    paid_by: SetupGroup,
    bound: Budget,
) -> dict[SetupStep, list[SetupRow | SetupGroup]]:
    """*config*: what the draft resolves to. *below*: the evaluator parts a layer under the draft writes, which show
    through where the draft's own text drops. *stated*: what a saved dataset's definition says of its answers, which a
    blank leaves standing. *bound*: `binding`'s."""
    launch = draft.start.budget.model_dump(mode="json")

    def column(key: str, title: str, value: str | None) -> SetupRow:
        said = draft.field_provenance.get(f"column.{key}", Provenance.UNSET)
        unsaid = "" if said is Provenance.CONFIRMED else said.value
        return _row(f"column_{key}", title, value, options=list(draft.headers), description=unsaid)

    longest = EditDraftPatch.model_json_schema()["properties"]["slug"]["anyOf"][0]["maxLength"]
    fixed, said = draft.fixed_answers, "" if stated is None else f"{str(stated).lower()} in the dataset"
    asked = "Every answer is one of a fixed set"
    data: list[SetupRow | SetupGroup] = [
        _row("slug", "Name", draft.slug, kind="string", required=True, max_length=longest, description=draft.sheet),
        column("query", "Input column", draft.column_query),
        column("ground_truth", "Target column", draft.column_ground_truth),
        _row("fixed_answers", asked, fixed, options=["true", "false"], description=said),
    ]
    said = "Stop once the adopted prompt, measured again, surely reaches this; blank never stops on fitness."
    at, halt = "config.optimization.halt_at_fitness", config.optimization.halt_at_fitness
    campaign: list[SetupRow | SetupGroup] = [
        _row(at, "Halt at fitness", halt, off=OptimizationConfig, description=said),
        paid_by,
    ]
    if isinstance(draft.basis, UploadBasis):
        said = "The search never reads them. The run asks them of its start prompt and its winner, out of its budget."
        at, split = "config.dataset_split.bench", config.dataset_split
        title = "Rows kept for the final check"
        campaign.append(_row(at, title, split.bench, off=type(split), required=True, description=said))
    caps: list[SetupRow | SetupGroup] = []
    for axis, cap in CAP_AXIS_INFO.items():
        stands = "none" if (held := getattr(bound, axis)) is None else f"{held / cap.scale:.10g}"
        facts = {"unit": cap.unit, "scale": cap.scale, "stands": stands}
        caps.append(_row(f"start.budget.{axis}", cap.title, launch.get(axis), off=Budget, **facts))
    # One text field per part the knob names and each the draft lays beside them; adding a part or moving the knob is
    # `--set`'s and REST's (B18).
    roles: dict[str, list[str]] = {}
    for role in get_args(RoleWord):
        roles.setdefault(config.graded_parts.part(role), []).append(role)
    fitness, composite = config.graded_parts.fitness, config.graded_parts.composite
    parts: list[SetupRow | SetupGroup] = []
    for name in dict.fromkeys([*roles, *(draft.config.get("evaluator") or {})]):
        title = f"{name} ({', '.join(roles[name])})" if name in roles else name
        required = name in below or name in roles.keys() - own_parts(config.graded_parts)
        # Its blank weighs nothing: the `fitness` part by its name.
        emptied = {"blank": fitness} if required and name == composite != fitness else {"required": required}
        parts.append(_row(f"config.evaluator.{name}", title, config.evaluator.get(name), kind="string", **emptied))
    return {
        SetupStep.DATA: data,
        SetupStep.SCORING: [SetupGroup(title="This campaign", rows=parts)],
        SetupStep.RUN: [
            SetupGroup(title="This campaign", rows=campaign),
            SetupGroup(title="This launch only", rows=caps),
        ],
    }


def draft_task_context(draft: DraftFile) -> TaskDecomposition:
    return TaskDecomposition(**draft.decomposed_task_context, raw_description=draft.confirmed_task())
