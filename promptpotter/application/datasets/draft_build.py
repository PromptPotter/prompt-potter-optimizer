from __future__ import annotations

import asyncio
import re
from typing import Any

from pydantic import Field

from promptpotter.application.datasets.draft_campaign import (
    DraftCriterion,
    draft_modes,
    mode_exclusions,
    owned_draft,
)
from promptpotter.application.datasets.origin_readiness import (
    SETUP_STEP_TITLES,
    OriginReadiness,
    origin_readiness,
)
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.hierarchy_listing import draft_starts
from promptpotter.application.jobs.holds import account_wallet, draft_sends, launch_bound
from promptpotter.application.pipeline_resolve import (
    ServedPipeline,
    draft_pipeline,
    draft_source,
    source_served,
)
from promptpotter.application.pipeline_responses import (
    CampaignPipelineResponse,
    resolve_pipeline_for_draft,
)
from promptpotter.application.preflight import route_refusal
from promptpotter.application.read_workers import off_loop
from promptpotter.application.scoring.formula.matchers import MATCHERS
from promptpotter.domain.campaign_config import CampaignConfig, OptimizationConfig
from promptpotter.domain.checkin_draft import DraftFile, OriginResolution, SetupStep, UploadBasis
from promptpotter.domain.command_events import CommandRecord, draft_subject
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.money_admit import launch_refusal
from promptpotter.domain.money_text import budget_text
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.phases import LaunchStage
from promptpotter.domain.pipeline_schema import (
    ANSWER_TERMS,
    PipelineDependency,
    dependencies_from_node_roles,
)
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import CAP_AXIS_INFO, Budget, CapAxis
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.store.stores import Stores


class DraftDependency(PipelineDependency):
    """One input the draft's active pipeline needs. Soft: unfulfilled, it does not block mint."""

    fulfilled: bool


class PipelineMode(StrictModel):
    """One pipeline the connector declares, as a check-in's Mode offers it."""

    name: str
    steps: list[str]
    pickable: bool = Field(
        description="Whether `EditDraftPatch.mode` takes it: always on an upload, on a reused "
        "dataset where its chain holds the steps."
    )


class DraftCampaignWire(StrictModel):
    """A check-in's draft as every check-in route answers it; Start mints its campaign."""

    draft_id: str
    slug: str
    sample_preview: list[dict[str, str]] = Field(
        description="The upload's head, keyed by the RAW headers: render against `headers`."
    )
    n_samples: int
    scoring_matchers: list[str] = Field(description="The matchers a check-in may pick between.")
    criterion: DraftCriterion = Field(
        description="`config.scoring` read as the matcher and dials a check-in picks."
    )
    config: CampaignConfig = Field(
        description="What Start declares: the draft's partial config laid over its basis."
    )
    pipeline: CampaignPipelineResponse = Field(
        description="`GET /campaigns/{id}/pipeline`'s answer, computed from the draft."
    )
    raw_task_description: str | None = Field(description="The task; null until one is set.")
    headers: list[str]
    column_query: str | None = Field(description="The input header; null until one is set.")
    column_ground_truth: str | None = Field(description="The target header; null until one is set.")
    field_provenance: dict[str, Provenance] = Field(
        description="By checklist field id. Nothing reaches mint until `confirmed`."
    )
    origin_prompts: dict[str, dict[str, str]] = Field(
        description="Per active step, its starting prompt's fields by name."
    )
    answer_terms_size: int = Field(description="A count: a library runs to tens of thousands.")
    created_at: str
    active_steps: list[str] = Field(description="The chain this draft runs, in order.")
    modes: list[PipelineMode] = Field(
        description="The pipelines its connector declares; empty where it declares none."
    )
    mode: str | None = Field(
        description="The mode whose steps are `active_steps`; null where its chain is none of them."
    )
    dependencies: list[DraftDependency]
    readiness: OriginReadiness = Field(description="The server's mint gate, recomputed per read.")
    launch_refusal: Refusal | None = Field(
        description="`launch_refusal`'s refusal of Start at the declared budget; null if it admits."
    )
    recap: str = Field(description="One plain sentence restating what this draft would run.")
    setup_schema: dict[str, Any] = Field(
        description="JSON Schema (2020-12) of the check-in's settings, a property per step, each "
        "leaf keyed by its `EditDraftPatch` path; a `writeOnly` subtree is sent with Start only."
    )


async def read_draft_wire(stores: Stores, draft: DraftFile) -> DraftCampaignWire:
    served = await source_served(stores, draft_source(stores, draft))
    return await off_loop(draft_wire, stores, draft, served)


async def kept_draft_wire(
    stores: Stores, draft: DraftFile, served: ServedPipeline
) -> DraftCampaignWire:
    """*draft* kept once its response is built, off the loop: the wire reads the account's wallet."""

    def _kept() -> DraftCampaignWire:
        wire = draft_wire(stores, draft, served)
        stores.drafts.write_draft(draft)
        return wire

    return await asyncio.to_thread(_kept)


class HeldStart(FrozenModel):
    """The Start holding a check-in: its stage, and the command a reopen follows to its end."""

    stage: LaunchStage = Field(
        description="`queued` waits on a machine slot, `starting` is minting it."
    )
    command_id: str = Field(
        description="The `start-checkin` command that filed it, whose reading says how it ends."
    )


class DraftReopenResponse(StrictModel):
    """A re-opened check-in: its draft and what the last resolver turn left."""

    draft: DraftCampaignWire
    resolution: OriginResolution = Field(
        description="What the last resolver turn left, as `resolve-origin` answered it."
    )
    resolution_pending: bool = Field(
        description="Its task is on file and no resolver turn ever set it up: the one case a "
        "surface sends `resolve-origin` unasked."
    )
    start: HeldStart | None = Field(
        description="The Start that holds it, at its stage; set, a reopen offers no second Start."
    )


async def reopen_draft(stores: Stores, draft_id: str) -> DraftReopenResponse:
    """404 once started or discarded."""
    draft = await off_loop(owned_draft, stores, draft_id)
    served = await source_served(stores, draft_source(stores, draft))
    return await off_loop(_reopened, stores, draft, served)


def _reopened(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftReopenResponse:
    """A Start's command is the last `start-checkin` filed on the draft, whoever in the account
    filed it (`command_reading.py::owned_command`); its claim refuses every command until it mints."""
    stage = draft_starts(stores).get(draft.draft_id)
    filed = [
        event.command_id
        for event in stores.commands.book().subject_events(draft_subject(draft.draft_id))
        if isinstance(event, CommandRecord) and event.kind == CommandKind.START_CHECKIN
    ]
    return DraftReopenResponse(
        draft=draft_wire(stores, draft, served),
        resolution=draft.resolution,
        resolution_pending=draft.resolution_pending(),
        start=None if stage is None else HeldStart(stage=stage, command_id=filed[-1]),
    )


# What the draft holds that its wire serves as held: every other field is a read of it.
_SERVED_AS_HELD = set(DraftCampaignWire.model_fields) & set(DraftFile.model_fields) - {"config"}


def draft_wire(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftCampaignWire:
    pipeline = draft_pipeline(stores, draft, served)
    config = pipeline.cycle.config
    active = list(pipeline.chain.active_steps)
    upload = isinstance(draft.basis, UploadBasis)
    modes = [
        PipelineMode(
            name=name,
            steps=steps,
            pickable=upload or mode_exclusions(pipeline.declared, steps) is not None,
        )
        for name, steps in draft_modes(served.over({})).items()
    ]
    # The refusal this Start's press meets, `launch_refusal`'s then its mint's routes'.
    wallet, sends = account_wallet(stores), draft_sends(stores, draft)
    refused = launch_refusal(
        wallet, config.optimization.budget, sends, tier=tier_ceiling(stores), refusing=None
    ) or route_refusal(pipeline, stores=stores)
    roles = {n.name: n.role for n in pipeline.chain.running_nodes if n.role is not None}
    return DraftCampaignWire(
        **draft.model_dump(include=_SERVED_AS_HELD),
        draft_id=draft.draft_id,
        scoring_matchers=sorted(MATCHERS),
        criterion=pipeline.criterion,
        config=config,
        pipeline=resolve_pipeline_for_draft(stores, draft, pipeline),
        answer_terms_size=len(draft.answer_terms),
        active_steps=active,
        modes=modes,
        mode=next((m.name for m in modes if m.steps == active), None),
        dependencies=[
            DraftDependency(
                **dep.model_dump(), fulfilled=dep.kind == ANSWER_TERMS and bool(draft.answer_terms)
            )
            for dep in dependencies_from_node_roles(roles)
        ],
        readiness=origin_readiness(draft, pipeline),
        launch_refusal=None if refused is None else Refusal.of(refused),
        recap=_recap(draft, served.connector.name, pipeline.criterion),
        setup_schema=setup_schema(
            draft, launch=launch_bound(wallet, sends), declared=config.optimization.budget
        ),
    )


def _recap(draft: DraftFile, connector: str, criterion: DraftCriterion) -> str:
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
    scorer = criterion.matcher or "its formula"
    return f"PromptPotter will {lead} — running {connector}, scoring by {scorer}."


def _field(
    schema: dict[str, Any], name: str, title: str, said: str | None = None
) -> dict[str, Any]:
    """One property off a model's own schema, so its bounds have one source; the null arm drops.
    Its developer `description` is never served: an operator line is *said*."""
    prop = dict(schema["properties"][name])
    prop.pop("description", None)
    arms = [arm for arm in prop.pop("anyOf", ()) if arm.get("type") != "null"]
    prop = {**(arms[0] if arms else {}), **prop}
    if prop.get("default") is None:
        prop.pop("default", None)
    return {**prop, "title": title, **({} if said is None else {"description": said})}


def setup_schema(draft: DraftFile, *, launch: Budget, declared: Budget) -> dict[str, Any]:
    patch, budget = EditDraftPatch.model_json_schema(), Budget.model_json_schema()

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
    over = (
        "with no rounds cap"
        if rounds is None
        else f"over {'1 round' if rounds == 1 else f'up to {rounds} rounds'}"
    )
    halt = _field(
        OptimizationConfig.model_json_schema(),
        "halt_at_fitness",
        "Halt at fitness",
        "Stop once a candidate's fitness surely reaches this; blank never stops on fitness.",
    )
    data = {
        "slug": _field(patch, "slug", "Name"),
        "column_query": column("column.query", "Input column"),
        "column_ground_truth": column("column.ground_truth", "Target column"),
    }
    caps = {"usd": cap("usd", launch.usd), "tokens": cap("tokens", launch.tokens)}
    caps |= {"rounds": cap("rounds"), "wall_clock_s": cap("wall_clock_s")}
    run = {
        "config": _object(
            {"optimization": _object({"halt_at_fitness": halt})}, title="This campaign"
        ),
        "budget": _object(
            caps,
            title="This launch only",
            description=f"Blank: {money} binds this launch, {over}.",
            writeOnly=True,
        ),
    }
    steps: dict[str, Any] = {
        SetupStep.DATA: _object(data, title=SETUP_STEP_TITLES[SetupStep.DATA], required=["slug"]),
        SetupStep.RUN: _object(run, title=SETUP_STEP_TITLES[SetupStep.RUN]),
    }
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", **_object(steps)}


def _object(properties: dict[str, Any], **keys: object) -> dict[str, Any]:
    return {"type": "object", **keys, "properties": properties}


def draft_task_context(draft: DraftFile) -> TaskDecomposition:
    return TaskDecomposition.from_dict(
        {**draft.decomposed_task_context, "raw_description": draft.confirmed_task()}
    )
