"""A wrong identity, or a quiet cross-contamination.

Owns the hashes a measurement is filed under (`sp_hash`, `prompt_hashes`, `hash_call`,
`inner_campaign_id`), `application/pipeline_resolve.py`, `domain/pipeline_overlay.py`, the held-out
partition and what reaches a scored prompt. Two things that differ answer as one, or one thing is
scored on text it was never meant to carry.
"""

from __future__ import annotations

import ast
import asyncio
import contextlib
import copy
import io
import json
import random
import re
import shutil
import sys
import threading
import time
import zipfile
from collections.abc import AsyncIterator, Callable, Iterator, Sequence
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import date
from pathlib import Path
from typing import Annotated, Any, ClassVar, NamedTuple, cast
from unittest.mock import Mock

import httpx
import openpyxl
import pytest
import yaml
from factories import (
    BENCH_TARGET,
    L4_PANEL,
    LAUNCHED_DATASET,
    PARENT,
    PROMPT_INFO,
    arm_state,
    arm_walk,
    booked,
    declaration_of,
    defaulted_config,
    fact_root,
    inner_cells,
    inner_seat,
    jumping_clock,
    l4_panel,
    laid_ledger,
    launched_bank,
    ledger_records,
    measurement,
    on_jumping_clock,
    opened_round,
    pipeline_schema,
    prompted,
    round_result,
    samples,
    seat_definitions,
    set_cycle,
    sheet,
    spend_book,
    workspace,
)
from offline_run import (
    DATASET,
    RAN_LINES,
    ROUND_CELLS,
    BehaviourTrace,
    Canon,
    _prose,
    _unvouched,
    campaign_config,
    cut_from_keys,
    derived_moved,
    unrun,
)
from offline_world import LLM_ONLY_NODE, Router, prompt_node
from pydantic import BaseModel, Field, SecretStr, ValidationError
from world import Shared, World, mint_now, minted_now, shared_run

from promptpotter.application import optimizers
from promptpotter.application.bench import llm_call as call_mod
from promptpotter.application.bench.children import (
    admission_failures,
    carried_writes,
    length_failures,
    overlay_failures,
)
from promptpotter.application.bench.cycle import RoundContext
from promptpotter.application.bench.fork import (
    cut_operator_fork,
    declare_steered_values,
)
from promptpotter.application.bench.line import cycle_bench
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.bench.task_context import (
    CheckinOutput,
    OriginFinding,
    checkin_output,
)
from promptpotter.application.commands import launching, origin_resolving
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Opened
from promptpotter.application.commands.launching import (
    dispatch_start_checkin,
    fork_preview,
    parse_cycle_start,
)
from promptpotter.application.config_map import bench_defaults_pin
from promptpotter.application.cycle_reads import served_round
from promptpotter.application.datasets import (
    ingest,
    loaders,
    origin_resolve,
    startability,
    tabular_ingest,
)
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    campaign_file_block,
    campaign_framing,
    committed_task_context,
    dataset_campaign_block,
    declare_run,
    draft_definition,
    effective_config,
    load_dataset_campaign_config,
    read_dataset_definition,
    runnable_definition,
    validated_campaign_config,
    with_node_templates,
)
from promptpotter.application.datasets.draft_campaign import (
    DraftCriterion,
    draft_criterion,
    draft_modes,
    new_draft,
    owned_draft,
    upload_pipeline_json,
)
from promptpotter.application.datasets.draft_patch import (
    DraftPatchPlan,
    _authored_contract,
    apply_draft_patch,
    plan_draft_patch,
)
from promptpotter.application.datasets.loaders import archive_entry, samples_from_dicts
from promptpotter.application.datasets.origin_resolve import (
    build_origin_consultation,
    raised_commands,
)
from promptpotter.application.datasets.prompts import declared_origin_prompts
from promptpotter.application.datasets.tabular_ingest import IngestError, read_tabular
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.hierarchy_listing import entries_version, list_hierarchy
from promptpotter.application.initialization import mint as init_mint
from promptpotter.application.initialization import wiring
from promptpotter.application.initialization.mint import (
    ConfigDriftError,
    CyclePlan,
    OriginIncompleteError,
    arm_plans,
    fresh_campaign_id,
    resolve_cycle_plan,
    resolve_resume,
    upload_documents,
)
from promptpotter.application.initialization.open_cycle import drain_cycle, enter_cycle
from promptpotter.application.initialization.scoring_scope import verb_ledger
from promptpotter.application.initialization.stages import Inline
from promptpotter.application.initialization.wiring import (
    JUDGE_INSTRUMENT_KEY,
    bind_resolution,
    declare_run_wiring,
    identity_layer,
    init_services,
    laid_session,
)
from promptpotter.application.inner import spawn
from promptpotter.application.inner.spawn import (
    CONNECTOR,
    inner_campaign_id,
    promptpotter_wire_adapter,
)
from promptpotter.application.inner.tasks import (
    InnerTasks,
    ResolvedInnerPanel,
    inner_instrument_config,
)
from promptpotter.application.intelligence.indexes.sample import SampleIndex
from promptpotter.application.jobs.holds import hold_on
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_contract import (
    NODE_MEMBERS,
    Calls,
    Children,
    MintFacts,
    Proposals,
    RoundSamples,
    Steer,
    Target,
    unfit_pipeline,
)
from promptpotter.application.optimizer_manifest import (
    ManifestSelection,
    base_optimizer_template,
    bench_choice,
    checkin_manifest,
    checkin_template,
    manifest_file,
    running_prompt,
    select_optimizer,
    steered_selection,
)
from promptpotter.application.optimizers import member_files
from promptpotter.application.optimizers.capo.members import (
    ShotCrossover,
    cross_shots,
    mutate_shots,
)
from promptpotter.application.optimizers.gepa.members import GepaReflect, ParetoScores
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    l1_target_schema,
    offers_param,
)
from promptpotter.application.optimizers.potter.dispatch.facade import DispatchHub, PotterView
from promptpotter.application.optimizers.potter.dispatch.injections.panels import (
    clustered_sample_ids,
)
from promptpotter.application.optimizers.potter.dispatch.l1_wire_schema import (
    build_l1_response_schema,
)
from promptpotter.application.optimizers.potter.dispatch.layout import (
    NODE_LAYOUTS,
    VOLATILE_REGION,
    edit_layout,
    resolve_layout_override,
    resolve_node_layout,
)
from promptpotter.application.optimizers.potter.dispatch.schemas import L2ContextOutput
from promptpotter.application.optimizers.potter.knobs import L1GenerateKnobs
from promptpotter.application.optimizers.potter.l1 import parse_population
from promptpotter.application.optimizers.potter.members import l2_steer
from promptpotter.application.optimizers.potter.records import L1Layout, Ladder
from promptpotter.application.optimizers.potter.validators import l1_shots_in_demo_pool
from promptpotter.application.origin import resolve_origin_opt_search_point
from promptpotter.application.origin_listing import list_datasets, list_origins
from promptpotter.application.pipeline_resolve import (
    ParamLayers,
    Resolution,
    ServedPipeline,
    basis_source,
    campaign_admits,
    configured,
    cycle_config,
    declared_config,
    defaults_drift,
    draft_config,
    draft_pipeline,
    draft_source,
    experiment_outside_run,
    laid_config,
    laid_reply_form,
    permitted_narrowing,
    pipeline_read,
    resolved,
    resolved_output_schemas,
    served_pipeline,
    source_served,
)
from promptpotter.application.pipeline_responses import (
    ForkPreviewResponse,
    campaign_config_map,
    node_rows,
    resolve_pipeline_at,
)
from promptpotter.application.preflight import refuse_off_contract
from promptpotter.application.read_params import DatasetCellsParams
from promptpotter.application.run_stop import run_end
from promptpotter.application.runner.entry import (
    completing,
    declare_run_stop,
    run_optimization,
)
from promptpotter.application.runner.round import round_context
from promptpotter.application.scoring.formula.compiler import auto_scorer_id, campaign_terms
from promptpotter.application.scoring.formula.matchers import admits, matcher_of, reply_form
from promptpotter.application.scoring.walk import filed_entry
from promptpotter.application.session import InnerSpawnContext, Launch, Session
from promptpotter.application.views.measurement_log import cells_scope
from promptpotter.config import paths
from promptpotter.config.paths import (
    PACKAGE_ROOT,
    install_datasets_root,
)
from promptpotter.config.settings import settings
from promptpotter.connectors import CONNECTORS, termnorm, upload_connector
from promptpotter.connectors import harbor as harbor_connector
from promptpotter.connectors.dbllmbench import DbllmbenchPanel
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import (
    BankPartition,
    DatasetSplit,
    PassRefusal,
    partition_bank,
)
from promptpotter.domain.campaign import (
    Arm,
    Campaign,
    CampaignCycle,
    CampaignRefusedError,
    Compare,
    DeterminismClamp,
    Optimize,
    RunDeclaration,
    run_clamp,
)
from promptpotter.domain.campaign_config import (
    CallTarget,
    CampaignConfig,
    CycleConfig,
    LaidSpan,
    OptimizerChoice,
    refuse_code_defaults,
)
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile, UploadBasis
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    ArmRequest,
    ForkCyclePayload,
    ForkStart,
    HeadToHeadRequest,
    PauseCyclePayload,
    ResolveOriginPayload,
    StartCheckinPayload,
)
from promptpotter.domain.connector import (
    BackendUnreachableError,
    ConnectorName,
    InProcessWorkload,
)
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import DASHBOARD, RESOLVED_RUN
from promptpotter.domain.dataset_source import Source
from promptpotter.domain.dataset_start import DatasetUnstartableError, StartBlock
from promptpotter.domain.draft_edit import EditDraftPatch, NodeOutputEdit, OptimizationOverrides
from promptpotter.domain.failures import OptimizerPromptParseError, ValidationReason
from promptpotter.domain.fork import ConfigOverrides
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.l4.cells import OUTER_PROMPT_FIELDS, PinnedCell, Seat
from promptpotter.domain.layer_fold import (
    UNBOUNDED,
    Folded,
    Lay,
    Layer,
    fold_layers,
    patch_between,
    rules_of,
)
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.opt_search_point import (
    IndividualLineage,
    Locus,
    NodePrompt,
    OptSearchPoint,
    Variation,
    candidate_delta,
)
from promptpotter.domain.optimizer_template import TEMPLATE_TOKEN_RE
from promptpotter.domain.phases import PauseCause, RunPhase, StopReason
from promptpotter.domain.pipeline_overlay import (
    normalize_model_id,
    permitted_models_from_narrowing,
    steers_disallowed_model,
)
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams, resolved_key
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import (
    ANSWER_AS_JSON,
    ANSWER_AS_TEXT,
    REPLY_FORM_FIELD,
    SCHEMA_RENAME_PARAM,
    SCHEMA_TOGGLE_PARAM,
    ManifestNodeOverlay,
    NodeConfigParam,
    NodeKind,
    NodeOutputSchema,
    NodePromptInfo,
    NodeRole,
    NodeSearchNarrowing,
    ObservationMapping,
    ParamIntent,
    PipelineNode,
    PipelineSchema,
    description_key,
    narrowing_of,
    pickable,
    running_only,
)
from promptpotter.domain.pool import EARNED_SOURCE, entry_id
from promptpotter.domain.prompt_block import Authored, BlockPack, Presumption, PromptPart, Snippet
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord, CycleStart
from promptpotter.domain.records.money import Bill, CallPrice, Hold
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.records.run_wiring import BackendRevision, ScoringLockedRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.scoring import GradedCell, ScoringFormulaError
from promptpotter.domain.search_point import SHOTS_KEY, JobSearchPoint, TaskDecomposition
from promptpotter.domain.spend import Budget, HeldBudget
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.identity import grants
from promptpotter.infrastructure.ledger import CycleEventLog, MutedLog, append_record
from promptpotter.infrastructure.llm import pricing
from promptpotter.infrastructure.llm.base import ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.capabilities import refresh_model_capabilities
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.llm.reuse_cache import LLMReuseCache, hash_call
from promptpotter.infrastructure.producer_lock import cycle_held
from promptpotter.infrastructure.projections.live_dashboard import (
    DashboardCheckout,
)
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import SampleFoldRow
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_FILE,
    FRAMING_FILE,
    DatasetCard,
    DefinitionDocuments,
    ResolvedDataset,
    campaign_defaults,
    install_dataset,
    list_readable_datasets,
    read_framing_file,
    resolve_dataset,
    write_own_definition,
)
from promptpotter.infrastructure.store.draft_store import DRAFT_FILE
from promptpotter.infrastructure.store.io import (
    rewrite_lines,
    rmtree_robust,
    write_json,
    write_yaml,
)
from promptpotter.infrastructure.store.layout import (
    CampaignLayout,
    CycleLayout,
    inner_sandboxes_dir,
)
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projection, derived, file_sig
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.session_pointer import read_active_pointer
from promptpotter.infrastructure.store.stores import Stores, build_stores, sandbox_store
from promptpotter.presentation.cli import main as cli_main
from promptpotter.presentation.cli.commands import launch as cli_launch
from promptpotter.shared.errors import (
    CellUnscoreableError,
    ConflictError,
    DatasetAccessError,
    FileKind,
    FileUnreadableError,
    OptimizerOutputError,
    PayloadInvalidError,
    PotterError,
    SlugTakenError,
)
from promptpotter.shared.hashing import dataset_hash, stable_hash
from promptpotter.shared.identity import CAMPAIGN_BABYSIT_CAP, default_identity

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")

_L1 = Variation(node="potter:l1_generate", mode="llm")
_DATASETS = install_datasets_root()
_RESEARCH = Path(__file__).resolve().parents[1] / "research" / "datasets"


def _install(name: str) -> ResolvedDataset:
    return install_dataset(_DATASETS, name)


_INNER = "justlogic/d234"
# A panel's `inner_campaign` that reads a held-out area: two rounds, a bench, every adoption graded.
_GEOMETRY: dict[str, Any] = {
    "scoring": "label_match(predicted, ground_truth)",
    "sp_budget_origin": 40,
    "dataset_split": {"bench": 20, "demo": 0, "tolerance": 2},
    "bench_trigger": "every_adoption",
    "optimization": {"budget": {"rounds": 2}, "determinism": {"temperature": 0.0}},
}


def _connector_config(**fields: Any) -> CampaignConfig:
    threshold = campaign_defaults()["optimization"]["degradation_threshold"]
    defaults = {"degradation_threshold": threshold}
    optimization = {**defaults, **fields.pop("optimization", {})}
    return defaulted_config({"optimization": optimization, **fields})


# 1. Hashes — what a measurement is filed under

_CAPO_MUTATED = {
    "capo_mutate": {"instruction": "Rephrase [{{instruction}}] to {{task_description}}."}
}
_TERMNORM = {"pipeline": {"connector": "termnorm"}}


def _unranked() -> PipelineSchema:
    return pipeline_schema(
        [
            PipelineNode(
                name="solve", kind=NodeKind.LLM, current_config=NodeCall(model="m"), tunes_llm=False
            )
        ]
    )


def test_a_value_the_canonical_form_cannot_spell_is_refused() -> None:
    # A value the canonical form cannot spell is refused, never stringified into a stored key.
    with pytest.raises(TypeError):
        stable_hash({"when": Path(".")})


def test_the_judge_a_cell_is_graded_by_moves_its_archive_key_and_no_arm_id() -> None:
    schema = pipeline_schema(
        [
            PipelineNode(
                name="llm_only",
                kind=NodeKind.LLM,
                current_config=NodeCall(model="m", provider="p"),
                tunes_llm=False,
            )
        ]
    )

    sent = ParamLayers(schema=schema).fold()[0]

    def identity(judges: dict[str, JudgeSpec]) -> dict[str, dict[str, Any]]:
        return identity_layer(None, None, None, judges, schema.active_steps, base_url="")

    def sp_hash(judges: dict[str, JudgeSpec]) -> str:
        return schema.sp_hash(sent.keyed_by(identity(judges)))

    def judge(name: str, model: str) -> JudgeSpec:
        return JudgeSpec(
            name=name, stages=[JudgeStage(role="grade", temperature=0.0, model=model, provider="p")]
        )

    hashes = {
        "none": sp_hash({}),
        "sealqa@a": sp_hash({"answer": judge("sealqa", "a")}),
        "sealqa@b": sp_hash({"answer": judge("sealqa", "b")}),
        # Same models, different rubric: the fingerprint hashes the judge's prompt text.
        "simpleqa@a": sp_hash({"answer": judge("simpleqa", "a")}),
        "rekeyed": sp_hash({"correctness": judge("sealqa", "a")}),
        "two_steps": sp_hash({"answer": judge("sealqa", "a"), "grounded": judge("simpleqa", "a")}),
    }
    assert len(set(hashes.values())) == len(hashes), f"judge identity collides: {hashes}"
    assert sp_hash({"answer": judge("sealqa", "a")}) == hashes["sealqa@a"], (
        "an unchanged judge must not move the key"
    )
    assert (
        sp_hash({"grounded": judge("simpleqa", "a"), "answer": judge("sealqa", "a")})
        == hashes["two_steps"]
    ), "declaration order must not re-cut the measurement key"
    # The point sends `sent` under every judge: its cells file apart, its arm id stays.
    point = PointContext(schema=schema, framing=TaskDecomposition(), demo=[]).job(
        configured(OptSearchPoint(pipeline_params=sent), schema)
    )
    a, b = (
        archive_entry(
            point,
            dataset_hash="bank",
            pipeline_schema=schema,
            cell_identity=identity({"answer": judge("sealqa", model)}),
        )
        for model in ("a", "b")
    )
    assert a.prompt_fields_id == b.prompt_fields_id, "a judge moved the arm id: what it sends"
    assert a.config_key != b.config_key, "two judges filed their cells under one archive address"


def _armed(
    optimizer: str, arm: dict[str, dict[str, Any]], drafted: dict[str, Any] | None = None
) -> ManifestSelection:
    """*optimizer* as an L4 cell's seat selects it: the arm's edit laid last
    (`spawn.py::arm_layer`) over the cell's config, which a draft's node edits may already carry."""
    laid = {"optimizer": optimizer, "degradation_threshold": 0.0, "nodes": drafted or {}}
    return select_optimizer(
        defaulted_config({"optimization": laid}).overlaid(spawn.arm_layer(arm)).optimization,
        fact_root(),
    )


def test_an_l4_override_moves_the_prompt_and_the_hash_of_every_preset(
    built_stores: Stores,
) -> None:
    values = {"task_description": "sort the list", "instruction": "Sort it."}
    every = frozenset(Presumption)

    def runs(selected: ManifestSelection) -> str:
        config = selected.node_config("capo_mutate")
        return running_prompt("capo_mutate", config, selected.manifest).compile_prompt(**values)

    capo, potter, mutated = _armed("capo", {}), _armed("potter", {}), _armed("capo", _CAPO_MUTATED)
    assert runs(mutated) == "Rephrase [Sort it.] to sort the list." != runs(capo), (
        "the mutated CAPO prompt never reached the request it sends"
    )
    assert mutated.treatment(every, built_stores.block_packs).digest != (
        capo.treatment(every, built_stores.block_packs).digest
    ), "two inner cells under two arms stamp ONE treatment — a bank reads them as one arm"
    # A valid layout edit on one node: `diagnostics` stays placed. A drafted edit is one node's too.
    reword = {"capo_mutate": {"config": {"instruction": "Reword {{instruction}}"}}}
    layout = {"l1_critique": {"layout": {"thinking_style": ["axis_memory"]}}}
    for base, moved, edited_node in (
        (capo, mutated, "capo_mutate"),
        (potter, _armed("potter", layout), "l1_critique"),
        (capo, _armed("capo", {}, reword), "capo_mutate"),
    ):
        hashes, rehashed = base.prompt_hashes(), moved.prompt_hashes()
        assert rehashed[edited_node] != hashes[edited_node], (
            f"{edited_node}: an override left the node hash unchanged — audits would pool the cycles"
        )
        assert {k: v for k, v in rehashed.items() if k != edited_node} == {
            k: v for k, v in hashes.items() if k != edited_node
        }, f"{edited_node}: an edit on one node moved other nodes' hashes"
    # A lever no render can apply is REFUSED at selection, as an unknown key is, never dropped to
    # run the floor under the arm's name; a padded name is one name, stripped once.
    for unusable in (
        {"l1_critique": {"layout": {"thinking_style": ["no_such_panel"]}}},
        {"l1_generate": {"output_schema_field_names": {"rationale": "not a name"}}},
        {"l1_generate": {"output_schema_field_names": {"rationale": "why", "evidence": "why"}}},
    ):
        with pytest.raises(PayloadInvalidError) as refused:
            _armed("potter", unusable)
        assert refused.value.code == "optimizer_overlay", (
            f"{unusable}: an unusable L4 mutation ran as the floor under its arm's name"
        )
    # An arm's model answers the inner node its edit names, and no other.
    answered = _armed("potter", {"l1_critique": {"model": "qwen/qwen3.7-flash"}})
    assert {n: answered.node_config(n).model for n in answered.llm_nodes} == {
        n: "qwen/qwen3.7-flash" if n == "l1_critique" else potter.node_config(n).model
        for n in answered.llm_nodes
    }, "an L4 arm's model on l1_critique answered another inner node"
    # A drafted prompt edit rides the overlay: the node runs it, its hash reads it, L4's still wins.
    assert runs(_armed("capo", {}, reword)) == "Reword Sort it.", "a drafted edit never ran"
    both = _armed("capo", _CAPO_MUTATED, reword)
    assert runs(both) == runs(mutated), "a draft edit beat L4's"
    assert both.prompt_hashes() == mutated.prompt_hashes(), (
        "one text under two declarations hashed apart: the hash reads a second door"
    )


def test_an_arm_no_render_can_apply_is_banked_as_its_cells_fault(offline: Router) -> None:
    # At the seat's door, before its walk: never dropped to run the floor under the arm's name.
    unusable = {"l1_critique": {"layout": {"thinking_style": ["no_such_panel"]}}}
    with pytest.raises(CellUnscoreableError) as cell_fault:
        jumping_clock(inner_seat(workspace(default_identity("outer")), offline, "potter", unusable))
    refused = cell_fault.value.__cause__
    assert isinstance(refused, PayloadInvalidError) and refused.code == "optimizer_overlay"


def test_the_inner_campaign_id_separates_candidates_and_cells(built_stores: Stores) -> None:
    capo = select_optimizer(bench_choice("capo"), fact_root())
    every = frozenset(Presumption)
    c1 = {"l1_generate": {"instruction": "widen the axes"}}
    c2 = {"l1_generate": {"instruction": "narrow the axes"}}
    k, j = Seat(kind="seat", id="k"), Seat(kind="seat", id="j", run_seed=1)
    ids = {inner_campaign_id(_INNER, k, o) for o in (c1, c2, {}, _CAPO_MUTATED)}
    assert len(ids) == 4, (
        "two candidates differing only in one override field share a campaign — "
        "their measurements merge under one id with no error"
    )
    breaching = {"l1_critique": {"layout": {"thinking_style": ["no_such_panel"]}}}
    assert inner_campaign_id(_INNER, k, breaching) != inner_campaign_id(_INNER, k, {}), (
        "a refused layout arm continued the floor arm's inner campaign"
    )
    assert inner_campaign_id(_INNER, k, c1) != inner_campaign_id(_INNER, j, c1), (
        "two cells share one inner campaign, so one cell's banked rows read as another's"
    )
    rewalked = capo.manifest.model_copy(update={"initial_population_walks": "alone"})
    assert replace(capo, manifest=rewalked).treatment(every, built_stores.block_packs).digest != (
        capo.treatment(every, built_stores.block_packs).digest
    ), "a manifest walking its initial population apart ran under the treatment of one racing it"


def test_a_selection_reads_the_shadow_of_the_root_it_is_handed(tmp_path: Path) -> None:
    # Two homes in one process: an operator's edit under one is never read under the other.
    home, other = fact_root(), Root.at(tmp_path / "other")
    shipped = select_optimizer(bench_choice("capo"), home)
    directory = shipped.directories[0]
    authored = yaml.safe_load(manifest_file(other, directory).read_text("utf-8"))
    shadow = other.home / "optimizers" / directory.name / "pipeline.yaml"
    shadow.parent.mkdir(parents=True)
    shadow.write_text(yaml.safe_dump({**authored, "version": "edited"}), "utf-8")
    assert manifest_file(other, directory) == shadow, "the root's shadow is not its manifest"
    assert select_optimizer(bench_choice("capo"), other).version == "edited"
    assert select_optimizer(bench_choice("capo"), home).version == shipped.version, (
        "a shadow under one root reached a selection under another"
    )


def test_a_steer_lands_capped_on_the_rounds_selection_never_on_the_configs() -> None:
    # Uncapped, one L2 answer buys a round any number of arms its campaign never priced.
    choice = bench_choice("potter")
    base = select_optimizer(choice, fact_root()).knobs_of("l1_generate", L1GenerateKnobs)
    cap = base.n_variants * base.n_variants_steer_cap
    for asked, lands in ((1, 1), (cap, cap), (cap + 7, cap)):
        steer = Steer().onto("l1_generate", {"n_variants": asked, "temperature": 0.9})
        selected = steered_selection(select_optimizer(choice, fact_root()), choice, steer)
        laid = selected.knobs_of("l1_generate", L1GenerateKnobs).n_variants
        sent = selected.call_settings("l1_generate")["temperature"]
        assert (laid, sent) == (lands, 0.9), f"a steer of {asked} variants laid {laid}"
    unsteered = select_optimizer(choice, fact_root())
    assert unsteered.knobs_of("l1_generate", L1GenerateKnobs) == base, "a steer reached the config"


def _l2_fire(steer: Steer, l1_layout: dict[str, Any]) -> tuple[Steer, L1Layout, list[str]]:
    """One L2 reply through L2's writer, landed as `L2Context.land` lands it, then laid by the
    next round's selection: the steer, the layout L1 renders, the breaches L2's record carries."""
    choice = bench_choice("potter")
    base = select_optimizer(choice, fact_root())
    laid = steered_selection(base, choice, steer) if steer.nodes else base
    reply = L2ContextOutput.model_validate({"l1_layout": l1_layout})
    wrote, _, result = l2_steer(reply, laid.levers("l1_generate"))
    steer = steer.onto("l1_generate", wrote) if wrote else steer
    rendered = steered_selection(base, choice, steer) if steer.nodes else base
    breaches = [o.validator_id for o in result.outcomes]
    return steer, resolve_node_layout("l1_generate", rendered.levers("l1_generate")), breaches


def test_an_l2_layout_move_renders_on_the_next_round() -> None:
    # Carried in a form its selection read as unplaceable, it ended the run `input_refused` a
    # round late, and a resolved lever rendered the floor instead.
    spec = NODE_LAYOUTS["l1_generate"]
    for panel in ("diagnostics", "task_context", "axis_memory"):
        _, layout, breaches = _l2_fire(Steer(), {VOLATILE_REGION: [panel]})
        assert panel in layout.region(VOLATILE_REGION) and layout != spec.floor, panel
        assert not breaches, (panel, breaches)


def test_an_l2_layout_edit_naming_no_region_is_l2s_breach_and_the_last_layout_renders() -> None:
    # A steer the selection refuses ends the run a round late, worded as the operator's fault.
    moved, accepted, _ = _l2_fire(Steer(), {VOLATILE_REGION: ["axis_memory"]})
    for stray in ({"nowhere": ["diagnostics"]}, {VOLATILE_REGION: ["no_such_panel"]}):
        steer, layout, breaches = _l2_fire(moved, stray)
        assert breaches and steer == moved, (stray, breaches)
        assert layout == accepted, f"{stray} rendered a layout other than the last accepted"


def test_a_pool_its_readers_could_draw_nothing_from_never_runs(built_stores: Stores) -> None:
    # The silent outcome is a pool-less search.
    earned_only = ManifestNodeOverlay(config={"active": [f"persona/{EARNED_SOURCE}"]})
    closed = ManifestNodeOverlay(config={"block_access": "closed"})
    select_optimizer(
        OptimizerChoice(
            arm_gate="off",
            call_target=BENCH_TARGET,
            optimizer="potter",
            nodes={"block_pool": earned_only},
        ),
        fact_root(),
    )
    with pytest.raises(PayloadInvalidError):
        select_optimizer(
            OptimizerChoice(
                arm_gate="off",
                call_target=BENCH_TARGET,
                optimizer="potter",
                nodes={"block_pool": earned_only, "l1_generate": closed},
            ),
            fact_root(),
        )
    stray_shot = ManifestNodeOverlay(config={"active": ["not-a-sample-key"]})
    named = select_optimizer(
        OptimizerChoice(
            arm_gate="off",
            call_target=BENCH_TARGET,
            optimizer="capo",
            nodes={"demo_pool": stray_shot},
        ),
        fact_root(),
    )
    unranked = _unranked()
    assert named.pool_refusals(
        mint=MintFacts(
            [Sample(id=1, query="q", ground_truth="a")],
            admits(unranked, None),
            built_stores.block_packs,
        )
    ), "a demo pool naming a key its partition lacks reached a mint"


class _Packs:
    """Block packs installed under the fact's own home: a pack's drawable snippets are starting
    content, so two packs merging under one treatment is silent."""

    def __init__(self, stores: Stores) -> None:
        self.stores = stores
        self.every = frozenset(Presumption)
        self.ranking = {
            "task_intent": "Pick the single best match.",
            "answer_format": "End on the answer.",
        }
        self.made = Authored(
            kind="authored",
            author="t",
            date=date(2026, 1, 1),
            experiment="t",
            version=1,
            supersedes=None,
            notes=None,
        )
        self.ranked = (
            self.snippet("task_intent", self.ranking["task_intent"], Presumption.RANKING),
            self.snippet(
                "answer_format", self.ranking["answer_format"], Presumption.LAST_LINE_ANSWER
            ),
        )

    def snippet(self, part: str, text: str, *presumes: Presumption) -> Snippet:
        return Snippet(
            text=text,
            suits=frozenset({PromptPart(part)}),
            tags=(),
            presumes=frozenset(presumes),
            provenance=self.made,
        )

    def install(self, name: str, *snippets: Snippet) -> None:
        file = fact_root().block_packs / name / "pack.json"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(BlockPack(works={}, snippets=snippets).model_dump_json(), "utf-8")

    def drawing(self, names: list[str], active: list[str]) -> ManifestSelection:
        overlay = ManifestNodeOverlay(config={"packs": names, "active": active})
        return select_optimizer(
            OptimizerChoice(
                arm_gate="off",
                call_target=BENCH_TARGET,
                optimizer="potter",
                nodes={"block_pool": overlay},
            ),
            fact_root(),
        )

    def treated(self, names: list[str], active: list[str], admitted: Any = None) -> Any:
        return self.drawing(names, active).treatment(
            admitted or self.every, self.stores.block_packs
        )


@pytest.fixture
def packs(built_stores: Stores) -> _Packs:
    return _Packs(built_stores)


def test_two_block_packs_seed_two_treatments(packs: _Packs) -> None:
    packs.install("one", packs.snippet("thinking_style", "Think it through."))
    packs.install("two", *packs.ranked)
    assert packs.treated(["one"], ["*"]).behaviour != packs.treated(["two"], ["*"]).behaviour, (
        "campaigns seeded from two different block packs share one treatment"
    )


def test_potters_treatment_keys_only_its_own_files_and_the_toolkit_files_it_instances() -> None:
    toolkit = Path(optimizers.__file__).parent
    roster = select_optimizer(bench_choice("potter"), fact_root()).member_nodes
    keyed = {path for node in roster for path in member_files(NODE_MEMBERS.table[node])}
    # Its own package, the library packages every manifest instances, and the toolkit's modules.
    own = [toolkit / package for package in ("potter", "pools", "variation")]
    stray = [
        path
        for path in keyed
        if path.parent != toolkit and not any(path.is_relative_to(at) for at in own)
    ]
    assert toolkit / "potter" / "members.py" in keyed and not stray, (
        f"potter's treatment keys {stray}: a commit there re-keys potter"
    )


def test_only_an_edit_to_a_snippet_active_keeps_re_keys_the_run(packs: _Packs) -> None:
    ranked = packs.ranked
    packs.install("two", *ranked)
    intent_only = packs.treated(["two"], ["task_intent"]).digest
    packs.install("two", ranked[0], packs.snippet("answer_format", "Close on the answer."))
    assert packs.treated(["two"], ["task_intent"]).digest == intent_only, (
        "an edit to a snippet `active` excludes split one treatment in two"
    )
    packs.install("two", packs.snippet("task_intent", "Pick the best match."), ranked[1])
    assert packs.treated(["two"], ["task_intent"]).digest != intent_only, (
        "an edit to a drawable snippet ran under the treatment of the unedited one"
    )


def test_only_an_edit_to_what_a_campaigns_chain_admits_re_keys_that_campaign(
    packs: _Packs,
) -> None:
    ranker = PipelineNode(
        name="rank",
        kind=NodeKind.LLM,
        role=NodeRole.RANKER,
        observation_mappings=[ObservationMapping(pipeline_key="ranking")],
        current_config=NodeCall(model="m"),
        tunes_llm=False,
    )
    admitted_by = {
        "unranked": admits(_unranked(), "label_match"),
        "ranked": admits(pipeline_schema([ranker]), "label_match"),
    }
    packs.install("two", *packs.ranked)
    unedited = {k: packs.treated(["two"], ["*"], a).digest for k, a in admitted_by.items()}
    edited_intent = packs.snippet("task_intent", "Pick the best match.", Presumption.RANKING)
    packs.install("two", edited_intent, packs.ranked[1])
    edited = {k: packs.treated(["two"], ["*"], a).digest for k, a in admitted_by.items()}
    assert edited["unranked"] == unedited["unranked"], (
        "an edit to a ranking snippet a non-ranking campaign can never draw re-keyed its treatment"
    )
    assert edited["ranked"] != unedited["ranked"], (
        "an edit to a ranking snippet a ranking campaign draws ran under the unedited treatment"
    )


def test_a_block_presuming_what_the_run_lacks_refuses_the_mint(packs: _Packs) -> None:
    packs.install("two", *packs.ranked)
    ranks = entry_id("task_intent", packs.ranking["task_intent"])
    last_line = entry_id("answer_format", packs.ranking["answer_format"])
    for path, matcher, admitted in (
        (ranks, "label_match", False),
        (last_line, "list_rr", False),
        (last_line, "label_match", True),
    ):
        refused = packs.drawing(["two"], [path]).pool_refusals(
            mint=MintFacts((), admits(_unranked(), matcher), packs.stores.block_packs)
        )
        assert (not refused) == admitted, f"{path} under {matcher}: admission missed a presumption"


@pytest.fixture
def ask(tmp_path: Path, offline: Router) -> Callable[..., Any]:
    reuse = LLMReuseCache(tmp_path / "reuse", "optimizer_reuse")

    def ask(
        content: str,
        clamp: DeterminismClamp | None = None,
        *,
        seed: int | None = None,
        **laid: Any,
    ) -> Any:
        """One optimizer call as an entry sends it, *laid* on its node's config (a steer's
        temperature among them); the body that reached the provider."""

        async def entered() -> None:
            with (
                scoped(ledger=CycleEventLog(tmp_path / "asked.jsonl")),
                scoped(book=spend_book()),
            ):
                await call_mod.llm_call(
                    [{"role": "user", "content": content}],
                    context=call_mod.LLMCallContext(
                        node="checkin",
                        # Routed as a check-in's door routes it (`checkin_call_context`).
                        config=call_mod.routed(
                            NodeCall.model_validate(
                                checkin_manifest(fact_root()).config.model_dump(exclude_unset=True)
                                | laid
                            ),
                            default_routes(),
                        ),
                        template=checkin_template(fact_root()),
                        cache=reuse,
                        clamp=clamp,
                        seed=seed,
                    ),
                )

        asyncio.run(entered())
        return offline.llm.sent[-1]

    return ask


def test_the_determinism_clamp_outranks_every_other_layer_and_keys_the_bank(
    tmp_path: Path, ask: Callable[..., Any]
) -> None:
    pinned = DeterminismClamp(temperature=0.0, seed=7, route_order={"m": ["Alibaba"]})
    for clamp, model, (temperature, seed, route) in (
        (pinned, "m", (0.0, 7, ["Alibaba"])),
        (pinned.model_copy(update={"route_order": {"m": ["Baidu"]}}), "m", (0.0, 7, ["Baidu"])),
        (pinned, "other", (0.0, 7, None)),
        (None, "m", (0.7, None, None)),
    ):
        sent = ask("q", clamp, provider="openrouter", model=model, temperature=0.7)
        assert (sent["temperature"], sent.get("seed"), sent["provider"].get("order")) == (
            temperature,
            seed,
            route,
        ), (
            f"{clamp}: the node's file value or the per-call override beat the clamp — the "
            "campaign reports itself pinned and runs unpinned"
        )
    banked = tmp_path / "reuse" / "optimizer_reuse"
    assert len(list(banked.glob("*.json"))) == 4, (
        "the second route replayed the first route's banked answer"
    )


def test_the_default_effort_rung_and_an_empty_route_key_as_the_request_that_asks_neither() -> None:
    # Neither is sent: keyed apart, one wire request banks two answers and a replay misses its own.
    def asked(**lever: Any) -> str:
        sent = ChatRequest(messages=[{"role": "user", "content": "q"}], model="m", **lever)
        return hash_call(sent, provider="p")

    levers: list[dict[str, Any]] = [{"reasoning_effort": "default"}, {"route_order": []}]
    for lever in levers:
        assert asked(**lever) == asked(), f"{lever} keyed apart from the request that omits it"
    assert asked(reasoning_effort="none") != asked(), "reasoning OFF keyed as the omitted rung"


def test_a_reply_is_keyed_by_the_schema_sent_and_a_miss_is_bought_once(tmp_path: Path) -> None:
    # Two check-ins over one description whose chains differ in prompt fields send two schemas
    # under one class name; keyed by the name, the second replayed the first's hidden slots.
    def checkin(fields: list[str]) -> ChatRequest:
        return ChatRequest(
            messages=[{"role": "user", "content": "one description"}],
            model="m",
            temperature=0.0,
            response_model=checkin_output(fields),
        )

    one, two = checkin(["problem_description"]), checkin(["problem_description", "persona"])
    assert one.wire_schema != two.wire_schema
    assert hash_call(one, provider="p") != hash_call(two, provider="p"), (
        "two chain shapes keyed one reply: a check-in replays another chain's slots"
    )
    sends: list[int] = []

    async def send() -> LLMResponse:
        sends.append(1)
        await asyncio.sleep(0)
        return LLMResponse(content="banked", model="m")

    async def twice() -> list[bool]:
        cache = LLMReuseCache(tmp_path, "optimizer_reuse")
        key = hash_call(one, provider="p")
        with scoped(ledger=CycleEventLog(tmp_path / "asked.jsonl")):
            answered = await asyncio.gather(
                *(
                    cache.answer(
                        key, send, node="checkin", kind="optimizer", provider="p", model="m"
                    )
                    for _ in range(2)
                )
            )
        return [a.replayed for a in answered]

    assert asyncio.run(twice()) == [False, True] and len(sends) == 1, (
        "two concurrent askers of one missed key each paid the provider"
    )


def test_a_head_to_head_pins_one_seed_on_every_arm(ask: Callable[..., Any]) -> None:
    # An arm's replicate (numbered at the mint, § 2) enters the seed, and arms of one replicate
    # share it, so a pair differs by its treatment alone (common random numbers).
    pinned = DeterminismClamp(temperature=0.0, seed=7, route_order={"m": ["Alibaba"]})

    def armed(key: str, replicate: int) -> Compare:
        return Compare(arm=Arm(head_to_head_id="h", arm_key=key, replicate=replicate))

    drawn = [ask("q", run_clamp(pinned, armed("potter", n))).get("seed") for n in (1, 2)]
    assert drawn[0] != drawn[1], (
        "two replicates under a pinned seed sent one request, so the second replayed the first's "
        "answer and N replicates read as one draw"
    )
    assert run_clamp(pinned, armed("gepa", 1)) == run_clamp(pinned, armed("potter", 1)), (
        "two arms of one replicate drew apart, so their difference carries draw noise"
    )
    assert run_clamp(pinned, Optimize()) == pinned, "a run outside a head-to-head moved its pin"


def test_an_unpinned_node_is_filed_as_and_sent_to_the_host_it_is_pinned_to(
    ask: Callable[..., Any],
) -> None:
    # A node left to the gateway's choice of host is filed as, and sent to, the host it is pinned to.
    routes = default_routes()

    def filed_under(cfg: dict[str, Any]) -> str:
        routed = pipeline_schema(
            [
                PipelineNode(
                    name="llm_only",
                    kind=NodeKind.LLM,
                    current_config=NodeCall(model=cfg["model"]),
                    prompt_info=PROMPT_INFO,
                    tunes_llm=True,
                )
            ],
            default_routes=routes,
        )
        point = configured(
            prompted("llm_only", instruction="x").model_copy(
                update={"pipeline_params": PipelineParams().with_nodes({"llm_only": cfg})}
            ),
            routed,
        )
        job = PointContext(schema=routed, framing=TaskDecomposition(), demo=[]).job(point)
        return archive_entry(
            job, dataset_hash="d", pipeline_schema=routed, cell_identity={}
        ).config_key

    for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b:nitro"):
        bare = normalize_model_id(model)
        gateway = next(name for name, pins in routes.items() if bare in pins)
        pin = routes[gateway][bare]
        routing = {"provider": gateway, "model": model}
        assert filed_under(routing) == filed_under({**routing, "route_order": pin}), (
            f"{model}: an unpinned node was filed apart from the host it is served by"
        )
        assert filed_under(routing) != filed_under({**routing, "route_order": ["Elsewhere"]}), (
            f"{model}: two hosts answered under one key"
        )
        opts: tuple[tuple[dict[str, Any], Any], ...] = (({}, pin), ({"route_order": []}, None))
        for opted, route in opts:
            sent = ask(model, provider=gateway, model=model, **opted)
            assert sent.get("provider", {}).get("order") == route, (
                f"{model} {opted}: an optimizer call went to another host than the one it is "
                "filed under"
            )


def test_an_edit_on_the_second_prompt_node_is_scored_with_it_and_filed_apart() -> None:
    # The individual is {locus: value} over the roster: a child written on the SECOND prompt
    # node's field is scored with it and filed apart, each node rendering its own declared order.
    chain = pipeline_schema(
        [
            PipelineNode(
                name=name,
                kind=NodeKind.LLM,
                current_config=NodeCall(model="m"),
                prompt_info=NodePromptInfo(fields=fields),
                tunes_llm=True,
            )
            for name, fields in (
                ("extract", ("instruction", "answer_format")),
                ("classify", ("persona", "instruction")),
            )
        ]
    )
    two = configured(
        OptSearchPoint(
            prompts={
                "extract": NodePrompt(
                    fields={"instruction": "Pull the amount.", "answer_format": "N"}
                ),
                "classify": NodePrompt(
                    fields={"persona": "You book.", "instruction": "Pick a code."}
                ),
            }
        ),
        chain,
    )
    second = OptSearchPoint.derive(
        [two],
        schema=chain,
        variation=_L1,
        changes={Locus("classify", "instruction"): "Pick the four-digit code."},
    )
    assert second.lineage.variations[0].loci == ["classify.instruction"], (
        "the variation wrote another locus than the second node's instruction"
    )
    assert second.prompt("extract") == two.prompt("extract"), "an edit on one node moved another"

    def scored(point: OptSearchPoint) -> tuple[dict[str, Any], str]:
        job = PointContext(schema=chain, framing=TaskDecomposition(), demo=[]).job(point)
        key = archive_entry(
            job, dataset_hash="d", pipeline_schema=chain, cell_identity={}
        ).config_key
        return job.pipeline_params.laid_nodes, key

    (before, before_key), (after, after_key) = scored(two), scored(second)
    assert after["classify"]["prompt"] == "You book.\n\nPick the four-digit code.", (
        "the second node's edited instruction never reached the prompt it scores"
    )
    assert after["extract"]["prompt"] == before["extract"]["prompt"] == "Pull the amount.\n\nN", (
        "the first node's prompt moved, or rendered in another order than it declares"
    )
    assert after_key != before_key, "an edit on the second prompt node was filed with its parent"


def test_a_question_alone_tells_two_banks_apart() -> None:
    # A bank is its rows' content.
    asked_as = [
        [Sample(id=0, query="q", ground_truth="g", question=question)] for question in ("a", "b")
    ]
    assert dataset_hash(asked_as[0]) != dataset_hash(asked_as[1]), (
        "two banks differing only in their question share one identity"
    )


def test_the_unframed_ablation_renders_no_framing_resumed_or_not(built_stores: Stores) -> None:
    # The unframed ablation renders no framing where one is committed, resumed or not.
    write_yaml(built_stores.install_datasets_root / "gsm8k" / DEFINITION_FILE, {"pipeline": {}})
    built_stores.tenant_datasets.save_task_context(
        "gsm8k", TaskDecomposition(domain="grade-school arithmetic")
    )
    gsm8k = read_dataset_definition(resolve_dataset(built_stores, "gsm8k"))
    framed = defaulted_config({"optimization": {"degradation_threshold": 0.05}})
    unframed = framed.model_copy(update={"task_framing": "off"})
    assert campaign_framing(built_stores, framed, gsm8k).domain == "grade-school arithmetic", (
        "the framed arm lost the framing committed for it"
    )
    assert not campaign_framing(built_stores, unframed, gsm8k), (
        "the ablation arm rendered the committed framing it declared off"
    )
    declared = effective_config(
        declare_run(
            unframed,
            dataset_hash="bank",
            connector="termnorm",
            bench_defaults_pin=bench_defaults_pin(),
        )
    )
    assert not campaign_framing(built_stores, declared, gsm8k), (
        "the campaign manifest lost the declaration, so a resume of the ablation runs framed"
    )


def test_a_task_text_on_the_unframed_ablation_pays_no_framing_and_writes_none(
    built_stores: Stores, decl: _Declared
) -> None:
    # A check-in here bills and overwrites the dataset's committed framing for every later campaign.
    opened, rows_30, _, _, _ = decl
    built_stores.tenant_datasets.save_task_context("decl", TaskDecomposition(domain="claims"))
    unframed = declaration_of(opened, _connector_config(task_framing="off"), Optimize())
    plan = resolve_cycle_plan(opened, effective_config(unframed.spec), Optimize(), rows_30)
    mint_now([plan], task_text="Sort these claims.")
    assert committed_task_context(built_stores, opened.dataset) == TaskDecomposition(
        domain="claims"
    ), "a task text on the unframed ablation paid a check-in and overwrote the committed framing"


def test_a_cell_is_keyed_by_what_its_session_loads_and_no_other_cells(
    built_stores: Stores, offline: Router
) -> None:
    # A cell is keyed by what its seat's session loads and no other cell's: adding an inner dataset
    # re-keys no banked cell, and an edit to a seat dataset's `task.md` re-keys every seat on it alone.
    launched_bank(built_stores, offline, samples(80, "TRUE", query="claim "))
    family = built_stores.install_datasets_root / LAUNCHED_DATASET.split("/")[0]
    other_dataset = f"{LAUNCHED_DATASET}-copy"
    shutil.copytree(built_stores.install_datasets_root / LAUNCHED_DATASET, family / "d234-copy")
    seats = [{"kind": "seat", "id": f"seed-{s}", "run_seed": s} for s in (0, 1)]
    panel: dict[str, Any] = {
        "inner_benchmark": LAUNCHED_DATASET,
        "inner_campaign": _GEOMETRY,
        "tasks": seats,
    }
    identity_of = CONNECTOR.identity_config
    assert identity_of is not None

    def keyed(declared: dict[str, Any]) -> tuple[dict[str, str], dict[str, Any]]:
        resolved = ResolvedInnerPanel.read(built_stores, declared)
        rows = samples_from_dicts(asyncio.run(spawn.panel_rows(built_stores, resolved)))
        by_seat = {t["id"]: s.key for t, s in zip(declared["tasks"], rows, strict=True)}
        return by_seat, identity_of(built_stores, resolved, "")

    before, fingerprint = keyed(panel)
    assert before["seed-0"] != before["seed-1"], "two seeds share one cell key"
    deeper = {**panel, "inner_campaign": {**_GEOMETRY, "optimization": {"budget": {"rounds": 3}}}}
    assert keyed(deeper)[0]["seed-0"] != before["seed-0"], (
        "a deeper cell kept the shallow one's key, so its banked rows read as the deeper's"
    )
    other = {"kind": "seat", "id": "other", "inner_dataset": other_dataset}
    grown = {**panel, "tasks": [*seats, other]}
    after, grown_fingerprint = keyed(grown)
    assert after["seed-0"] == before["seed-0"] and grown_fingerprint == fingerprint, (
        "adding an inner dataset re-keyed a banked cell"
    )
    framed = built_stores.install_datasets_root / LAUNCHED_DATASET / FRAMING_FILE
    framed.write_text("Judge each claim by its weakest premise.\n", encoding="utf-8")
    edited, _ = keyed(grown)
    assert edited["seed-0"] != after["seed-0"] and edited["seed-1"] != after["seed-1"], (
        "an edit to a seat dataset's task.md re-keyed a seat on it nothing"
    )
    assert edited["other"] == after["other"], "one dataset's edit re-keyed another dataset's seat"
    tenant_copy = built_stores.tenant_datasets.dataset_dir("innerbench")
    write_yaml(tenant_copy / DEFINITION_FILE, {"pipeline": {"connector": "termnorm"}})
    sandbox = build_stores(
        built_stores.identity,
        root=built_stores.root,
        projects_root=inner_sandboxes_dir(built_stores.shared_root) / "cell",
        install_datasets_root=built_stores.install_datasets_root,
    )
    assert resolve_dataset(sandbox, "innerbench").directory == tenant_copy, (
        "the cell ran another tier"
    )


def test_an_l4_launch_whose_inner_backend_is_unaddressed_is_refused_before_its_mint(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Past the mint, every cell fails on its own once the cycle is billed.
    launched_bank(built_stores, offline, samples(80, "TRUE", query="claim "))
    seat = {"kind": "seat", "id": "seed-0", "run_seed": 0}
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("outer") / DEFINITION_FILE,
        {
            "pipeline": {"connector": "promptpotter"},
            "panel": {
                "inner_benchmark": LAUNCHED_DATASET,
                "inner_campaign": _GEOMETRY,
                "tasks": [seat],
            },
        },
    )
    monkeypatch.setattr(termnorm.env_block, "ENDPOINTS", {})
    with pytest.raises(BackendUnreachableError) as refused:
        asyncio.run(run_campaign("outer", stores=built_stores, budget=Budget(), mode=RunMode()))
    assert refused.value.details["connector"] == "termnorm", "the refusal named another backend"
    assert built_stores.campaigns.list_campaign_ids() == [], "the refused launch minted"


def test_a_fresh_embedded_launch_on_a_dead_backend_opens_no_session(
    built_stores: Stores, offline: Router
) -> None:
    launched_bank(built_stores, offline, samples(40, "TRUE", query="claim "))
    offline.backend.faults["/status"] = [httpx.ConnectError("offline: the backend is dead")]
    asked = len(offline.backend.asked)
    with pytest.raises(BackendUnreachableError):
        asyncio.run(
            run_campaign(LAUNCHED_DATASET, stores=built_stores, budget=Budget(), mode=RunMode())
        )
    assert offline.backend.asked[asked:] == ["/status"], (
        "the refused launch opened a session on its backend before its probe"
    )


def test_an_embedded_launch_is_filed_as_its_command(world: World) -> None:
    # The resume reads the cycle its mint left.
    ran = asyncio.run(world.campaign(rounds=0, rows=24))
    asyncio.run(world.resume(ran.hop))
    filed = [record.kind for _, record in world.stores.commands.book().lines()]
    assert filed == [CommandKind.MINT_CAMPAIGN, CommandKind.START_RUN], (
        f"an embedded launch went unfiled: {filed}"
    )


def test_a_harbor_panel_reads_its_pinned_roster_and_never_dials_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Router
) -> None:
    # A Harbor panel reads its pinned roster and never dials out; upstream repinning re-cuts nothing.
    def panel_tasks(harbor_dataset: str, version: str, include: list[str]) -> list[Any]:
        write_yaml(
            built_stores.tenant_datasets.dataset_dir(harbor_dataset) / DEFINITION_FILE,
            {
                "pipeline": {
                    "connector": "harbor",
                    "nodes": {"agent": {"type": "agent", "config": {"model": "m"}}},
                },
                "panel": {
                    "harbor_dataset": harbor_dataset,
                    "harbor_dataset_version": version,
                    "tasks_include": include,
                    "agent": {"name": "terminus-2", "environment": "docker"},
                },
            },
        )
        resolved = experiment_outside_run(
            built_stores, runnable_definition(resolve_dataset(built_stores, harbor_dataset))
        )
        assert resolved is not None, f"{harbor_dataset} resolved no panel"
        return list(resolved.model_dump()["tasks"])

    for harbor_dataset, version, include in (
        ("spreadsheetbench-verified", "1.0", ["10452", "105-24"]),
        ("terminal-bench-sample", "2.0", ["regex-log"]),
    ):
        assert [t["id"] for t in panel_tasks(harbor_dataset, version, include)] == include, (
            f"{harbor_dataset} resolved another panel than its include list"
        )
    assert not offline.unrouted, f"a panel read fetched Harbor's registry: {offline.unrouted}"
    with pytest.raises(ConflictError):
        panel_tasks("unpinned", "9", ["a"])

    def published(commit: str) -> list[dict[str, Any]]:
        task = {"name": "a", "git_url": "u", "git_commit_id": commit, "path": "a"}
        return [{"name": "bench", "version": "1.0", "description": "", "tasks": [task]}]

    monkeypatch.setattr(harbor_connector, "_ROSTER_DIR", tmp_path)
    offline.registry = published("c1")
    roster = harbor_connector.pin_roster("bench", "1.0")
    assert harbor_connector.pin_roster("bench", "1.0") == roster, "an unchanged registry re-pinned"
    offline.registry = published("c2")
    with pytest.raises(PayloadInvalidError):
        harbor_connector.pin_roster("bench", "1.0")
    assert [t["git_commit_id"] for t in panel_tasks("bench", "1.0", ["a"])] == ["c1"], (
        "a repinned registry moved the panel under the name it had"
    )


def test_a_held_cut_is_keyed_on_its_recipe_and_opens_without_its_extra(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Router
) -> None:
    # A held cut is keyed on its recipe's code too, so an edited recipe re-cuts its bank.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("hubcut") / DEFINITION_FILE,
        {
            "source": {
                "recipe": "columns",
                "hub": "org/repo",
                "rev": "c1",
                "split": "test",
                "query": "q",
                "truth": "t",
            },
            "pipeline": {"connector": "termnorm"},
        },
    )
    hubcut = runnable_definition(resolve_dataset(built_stores, "hubcut"))
    hub_source = hubcut.source
    assert hub_source is not None
    hub_bank = Bank.of([Sample(id=0, query="q", ground_truth="g")])
    built_stores.tenant_datasets.record_cut(loaders.cut_identity(hub_source), hub_bank)
    held_cut = loaders.held_bank(built_stores, hubcut)
    assert held_cut is not None and held_cut.dataset_hash == hub_bank.dataset_hash, (
        "a recorded cut was not held"
    )
    # A held bank opens without its source's extra, which only a fetch needs; one not held is
    # refused for that extra before a fetch is tried.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("hubfresh") / DEFINITION_FILE,
        {
            "source": {
                "recipe": "columns",
                "hub": "org/repo",
                "rev": "c2",
                "split": "test",
                "shuffled": True,
                "query": "q",
                "truth": "t",
            },
            "pipeline": {"connector": "termnorm"},
        },
    )
    with monkeypatch.context() as uninstalled:
        uninstalled.setattr(startability, "installed", lambda _extra: False)
        assert startability.dataset_reading(built_stores, "hubcut") == (
            startability.DatasetReading(1, None)
        ), "a held bank was refused for the extra only its fetch needs"
        assert startability.checkin_bank(built_stores, hubcut).dataset_hash == (
            hub_bank.dataset_hash
        ), "a check-in on a held bank did not open on it"
        fresh = startability.dataset_reading(built_stores, "hubfresh")
        assert fresh.block is StartBlock.MISSING_EXTRA, "an unheld bank listed as startable"
        hubfresh = runnable_definition(resolve_dataset(built_stores, "hubfresh"))
        with pytest.raises(DatasetUnstartableError):
            startability.checkin_bank(built_stores, hubfresh)
    assert not offline.unrouted, f"a refused fetch reached the hub: {offline.unrouted}"
    # A hub this box cannot reach refuses the check-in typed, naming where it asked: never a 500.
    with monkeypatch.context() as unreachable:

        def no_hub(*_args: Any, **_kwargs: Any) -> Any:
            raise FileNotFoundError("Couldn't find 'org/repo' on the Hugging Face Hub")

        unreachable.setattr(loaders, "from_hub", no_hub)
        with pytest.raises(DatasetUnstartableError) as refused:
            startability.checkin_bank(built_stores, hubfresh)
    assert refused.value.details == {
        "reason": StartBlock.SOURCE_UNREACHABLE.value,
        "source": "hub org/repo@c2 (FileNotFoundError)",
    }, "an unreachable hub was not refused by its source"


@pytest.fixture
def tiered(tmp_path: Path) -> Stores:
    # A card that is not plain title and summary refuses a run and lists the dataset without one.
    install_root, research_root = tmp_path / "install", tmp_path / "research"
    for root, name, definition in (
        (install_root, "twin", _TERMNORM),
        (research_root, "twin", {"pipeline": {"connector": "promptpotter"}}),
        (research_root, "solo", _TERMNORM),
        (install_root, "carded", {**_TERMNORM, "card": {"title": "T", "summary": "Two  words."}}),
        (install_root, "miscarded", {**_TERMNORM, "card": {"title": "T"}}),
    ):
        write_yaml(root / name / DEFINITION_FILE, definition)
    tiered = build_stores(
        default_identity(),
        root=fact_root(),
        install_datasets_root=install_root,
        research_datasets_root=research_root,
    )
    # An account's own written before the install shipped its name: a survivor, read as its own.
    write_yaml(tiered.tenant_datasets.dataset_dir("carded") / DEFINITION_FILE, _DECL)
    # A campaign on a name two tiers hold, and one whose install card an upgrade tore after its mint.
    torn = install_root / "miscarded" / DEFINITION_FILE
    card = torn.read_text(encoding="utf-8")
    write_yaml(torn, _DECL)
    for name in ("carded", "miscarded"):
        # Each on rows of its own, so each roots its own origin.
        tiered.tenant_datasets.put_bank(bank := Bank.of(samples(4, name)))
        tiered.tenant_datasets.relabel(name, bank.dataset_hash)
        _minted(tiered, name)
    torn.write_text(card, encoding="utf-8")
    return tiered


def test_a_name_reads_from_the_first_tier_holding_it(tiered: Stores) -> None:
    # An account's own, then the install's, then the research tier's.
    assert {n: resolve_dataset(tiered, n).tier for n in ("twin", "carded", "solo")} == {
        "twin": "install",
        "carded": "yours",
        "solo": "research",
    }, "a name was read from another tier than the first holding it"
    assert runnable_definition(resolve_dataset(tiered, "twin")).connector == "termnorm", (
        "a shadowed tier answered"
    )


def test_a_names_second_holder_blocks_no_campaign_or_origin(tiered: Stores) -> None:
    # Every campaign lists, and so does every origin.
    sidebar = list_hierarchy(
        tiered,
        inside=(),
        dataset=None,
        lifecycle="all",
        campaign_id=None,
        attached_only=False,
        depth=0,
    )
    assert sorted(entry.label for entry in sidebar.entries) == ["carded", "miscarded"], (
        "a campaign on a shadowing name failed the sidebar, or hid its neighbour"
    )
    assert sorted(origin.dataset_name for origin in list_origins(tiered)) == [
        "carded",
        "miscarded",
    ], "the origins survey dropped an origin whose name another tier also holds"


def test_a_root_holding_no_resolved_run_serves_its_own_refusal(built_stores: Stores) -> None:
    # Never one sentence for every refusal, so the reader learns which record to repair: a root
    # whose ledger lost the resolved run its mint appended.
    unresolved = built_stores
    _account_dataset(unresolved, "carded", samples(4, "TRUE"))
    root = _minted(unresolved, "carded").hop
    rewrite_lines(
        unresolved.campaigns.layout(root).ledger,
        lambda lines: ([ln for ln in lines if '"resolved_run"' not in ln], None),
    )
    for depth in (0, 1):
        [entry] = list_hierarchy(
            unresolved,
            inside=(),
            dataset=None,
            lifecycle="all",
            campaign_id=None,
            attached_only=False,
            depth=depth,
        ).entries
        assert [line.key for line in entry.lines].count("unresolved") == 1, (
            f"depth {depth}: a root that lost its resolved run served no refusal of its own"
        )


def test_the_one_writer_refuses_a_name_another_tier_holds(tiered: Stores) -> None:
    # A compile's too, and lands nothing; an account re-writes a name it holds in place, its
    # survivor over the install's included.
    shadowed = entries_version([tiered])

    def write_own(name: str) -> Path:
        return write_own_definition(
            tiered,
            DefinitionDocuments(
                name,
                source={"recipe": "rows", "shuffled": False, "items": []},
                pipeline=_TERMNORM["pipeline"],
                campaign={},
                description="d",
                framing=TaskDecomposition(),
                origin={},
            ),
        )

    for name in ("twin", "solo", "miscarded"):
        with pytest.raises(SlugTakenError):
            write_own(name)
        assert not tiered.tenant_datasets.dataset_dir(name).exists(), f"a write landed over {name}"
    for name in ("mine", "mine", "carded"):
        write_own(name)
        assert resolve_dataset(tiered, name).tier == "yours", f"a re-write of {name} was refused"
    for name in ("carded", "mine"):
        rmtree_robust(tiered.tenant_datasets.dataset_dir(name))
    assert resolve_dataset(tiered, "carded").tier == "install", "a name lost its next holder"
    assert entries_version([tiered]) != shadowed, (
        "the sidebar's validator missed the holder a name resolves to: a 304 serves the old one on"
    )


def test_a_draft_naming_a_held_dataset_is_told_a_free_name(tmp_path: Path, tiered: Stores) -> None:
    # No tier may hold the name, an account's own included.
    research_root = tmp_path / "research"
    write_yaml(research_root / "solo-2" / DEFINITION_FILE, _TERMNORM)
    write_yaml(tiered.tenant_datasets.dataset_dir("own") / DEFINITION_FILE, _TERMNORM)
    for slug, free in (("miscarded", "miscarded-2"), ("solo", "solo-3"), ("own", "own-2")):
        with pytest.raises(SlugTakenError) as taken:
            asyncio.run(
                ingest.ingest_draft(stores=tiered, blob=b"a,b\n1,2\n", filename="t.csv", slug=slug)
            )
        assert taken.value.suggested == free, f"an upload over {slug} was offered a held name"


def test_a_file_the_store_refuses_whole_is_refused_as_what_it_is_by_its_path_at_every_door(
    tmp_path: Path, tiered: Stores, built_stores: Stores, stale: _Stale
) -> None:
    # A row is a door, the file it reads torn under it: one torn file answers one way at every door,
    # never a 422 that drops it. The install card and the stale bank stand torn by their fixtures.
    (campaign,) = tiered.campaigns.list_campaigns("miscarded")
    beside, beside_id = campaign.root_hop, campaign.campaign_id
    held_bank = Bank.of([Sample(id=0, query="q", ground_truth="g")])
    tiered.tenant_datasets.put_bank(held_bank)
    manifest_file = CampaignLayout(tiered.campaigns.campaign_root_dir(beside_id)).manifest
    manifest = json.loads(manifest_file.read_bytes())
    manifest["declaration"]["spec"]["loop"]["no_such_knob"] = 1
    card = tmp_path / "install" / "miscarded" / DEFINITION_FILE
    config_file = tmp_path / "install" / "badconfig" / DEFINITION_FILE
    checkin = (paths.checkin_assets_root() / "pipeline.yaml").read_text(encoding="utf-8")
    typo = checkin.replace(
        "{{consultation_instruction}}", "{{consultation_instruction}} {{no_such_slot}}"
    )
    draft_file, grants_file = tiered.drafts.draft_dir("torn") / DRAFT_FILE, tmp_path / "g.json"
    blocklist, banked = tmp_path / "blocklist.json", Path(stale.path).read_bytes()
    _labelled(built_stores, "stalebank", stale.bank.dataset_hash)
    stale_scope = cells_scope(
        built_stores, "stalebank", scope="dataset", campaign_id=None, cycle_id=None, descend=(), at=None
    )  # fmt: skip

    def beside_config() -> CycleConfig:
        campaign = tiered.campaigns.load_campaign(beside_id)
        assert campaign is not None
        return declared_config(tiered, campaign)

    stored, deep = (
        ("stored_config_invalid", 500),
        b"---\n" + b"[" * 5000 + b"]" * 5000 + b"\n---\nb\n",
    )
    doors: tuple[tuple[Path, bytes, Callable[[], object], tuple[str, int]], ...] = (
        (card, card.read_bytes(), lambda: runnable_definition(resolve_dataset(tiered, "miscarded")), stored),
        (card, card.read_bytes(), lambda: dataset_campaign_block(runnable_definition(resolve_dataset(tiered, "miscarded"))), stored),
        # The loader's composer recurses: unbounded, deep front matter ends the read in no refusal.
        (tmp_path / FRAMING_FILE, deep, lambda: read_framing_file(tmp_path / FRAMING_FILE), stored),
        (config_file, b"campaign: [unclosed", lambda: campaign_file_block(config_file), stored),
        (config_file, b"campaign: 3\n", lambda: campaign_file_block(config_file), stored),
        (config_file, b"campaign:\n  optimization: 3\n", lambda: validated_campaign_config(campaign_file_block(config_file), path=config_file), stored),
        (blocklist, b'{"emails": "ada@x.com"}', lambda: grants.block_email(blocklist, "eve@x.com", actor="o", audit_path=tmp_path / "audit.jsonl"), stored),
        (grants_file, b'{"grants": 3}', lambda: grants.list_grants(grants_file), stored),
        (fact_root().home / "checkin" / "pipeline.yaml", typo.encode(), lambda: checkin_template(fact_root()), ("optimizer_prompt_invalid", 500)),
        (tiered.campaigns.layout(beside).export, b"{not an export", lambda: tiered.campaigns.read_export(beside), ("export_unreadable", 409)),
        (tiered.tenant_datasets._bank_path(held_bank.dataset_hash), b'{"items": 3}', lambda: tiered.tenant_datasets.bank(held_bank.dataset_hash), ("bank_unreadable", 409)),
        (Path(stale.path), banked, lambda: built_stores.tenant_datasets.bank(stale.bank.dataset_hash), ("bank_unreadable", 409)),
        (Path(stale.path), banked, lambda: built_stores.tenant_datasets.rows(stale.bank.dataset_hash, [35]), ("bank_unreadable", 409)),
        (Path(stale.path), banked, lambda: DatasetCellsParams(name="stalebank", limit=5).logged(stale_scope), ("bank_unreadable", 409)),
        (manifest_file, b"{not a manifest", lambda: tiered.campaigns.load_campaign(beside_id), ("manifest_unreadable", 409)),
        (manifest_file, json.dumps(manifest).encode(), beside_config, ("manifest_unreadable", 409)),
        (tiered.jobs_dir / "torn.json", b'{"job_id": 3}', lambda: JobRegistry.attach(tiered.jobs_dir).get("torn"), ("job_unreadable", 409)),
        (tiered.commands.path, b"{not a filing\n", tiered.commands.book, ("command_log_unreadable", 409)),
        (draft_file, b"{not a draft", lambda: tiered.drafts.read_draft("torn"), ("file_unreadable", 409)),
    )  # fmt: skip
    for torn_file, torn, door, expected in doors:
        _refused_as(torn_file, torn, door, expected)


def test_the_listing_reads_each_card_and_never_the_research_tier(tiered: Stores) -> None:
    write_yaml(tiered.tenant_datasets.dataset_dir("own") / DEFINITION_FILE, _TERMNORM)
    rmtree_robust(tiered.tenant_datasets.dataset_dir("carded"))
    cards = {ref.dataset.name: ref.card for ref in list_readable_datasets(tiered)}
    assert cards == {
        "own": None,
        "twin": None,
        "carded": DatasetCard("T", "Two words."),
        "miscarded": None,
    }, "the listing misread a card, or listed the research tier"


@pytest.fixture(scope="module")
def shipped_tiers(tmp_path_factory: pytest.TempPathFactory) -> tuple[Stores, list[set[str]]]:
    """The checkout's stores and each shipped tier's names, read once through the listing: the
    research tier as a store's install tier, since the listing never lists research."""
    with pytest.MonkeyPatch.context() as home:
        home.setenv("PROMPTPOTTER_HOME", str(tmp_path_factory.mktemp("checkout")))
        checkout = build_stores(default_identity(), root=fact_root())
        research = checkout.research_datasets_root
        assert research is not None, "this checkout lost a tier"
        as_install = build_stores(
            default_identity("research"),
            root=fact_root(),
            install_datasets_root=research,
        )
    return checkout, [
        {ref.dataset.name for ref in list_readable_datasets(stores)}
        for stores in (checkout, as_install)
    ]


def test_the_checkouts_shipped_tiers_hold_no_name_in_common(
    shipped_tiers: tuple[Stores, list[set[str]]],
) -> None:
    # No install name is shadowed by research and no research name by the install.
    _, shipped = shipped_tiers
    assert all(shipped), "this checkout lost a tier"
    assert not set.intersection(*shipped), f"both shipped tiers hold {set.intersection(*shipped)}"


def test_an_unoffered_names_404_reads_as_an_absent_ones(
    monkeypatch: pytest.MonkeyPatch, tiered: Stores
) -> None:
    # So the answer never says which it is.
    with monkeypatch.context() as unoffered:
        unoffered.setattr(startability, "offered", lambda _stores, _name: False)
        with pytest.raises(DatasetAccessError) as hidden:
            startability.offered_dataset(tiered, "twin")
    with pytest.raises(DatasetAccessError) as absent:
        resolve_dataset(tiered, "nowhere")
    assert str(hidden.value).replace("twin", "nowhere") == str(absent.value), (
        "an unoffered name's 404 said more, or less, than an absent one's"
    )


def _refused_as(
    torn_file: Path, torn: bytes, door: Callable[[], object], expected: tuple[str, int]
) -> None:
    """*torn_file* torn, then *door* asked: refused as what it is, naming its path, by code and status."""
    kept = torn_file.read_bytes() if torn_file.is_file() else None
    torn_file.parent.mkdir(parents=True, exist_ok=True)
    torn_file.write_bytes(torn)
    with pytest.raises(FileUnreadableError) as unread_file:
        door()
    said_of = unread_file.value
    assert (said_of.code, said_of.http_status, said_of.details["path"]) == (
        *expected,
        str(torn_file),
    ), f"{torn_file.name} was refused as another file, or unnamed"
    if kept is None:
        torn_file.unlink()
    else:
        torn_file.write_bytes(kept)


def test_a_potter_template_filling_an_undeclared_slot_is_refused_as_its_prompt() -> None:
    # At selection.
    typo_overlay = {"l1_generate": {"config": {"instruction": "{{typo}}"}}}
    with pytest.raises(PotterError) as typo:
        select_optimizer(
            OptimizerChoice.model_validate(
                {
                    "arm_gate": "off",
                    "call_target": BENCH_TARGET,
                    "optimizer": "potter",
                    "nodes": typo_overlay,
                }
            ),
            fact_root(),
        )
    assert typo.value.code == FileKind.OPTIMIZER_PROMPT.code, (
        "a typo'd slot in a potter template was served as another refusal"
    )


def test_a_recipes_identity_reads_the_code_it_imports_and_no_other() -> None:
    for recipe, imported, why in (
        ("table", {loaders, tabular_ingest}, "a recipe's identity missed code it imports"),
        ("columns", {loaders}, "a recipe's identity took code it does not run"),
    ):
        assert set(loaders.recipe_modules(recipe)) == imported, why


def test_a_paragraphs_row_renders_as_one_title_and_text_paragraph_per_entry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class Split(list[dict[str, Any]]):
        features: ClassVar[dict[str, object]] = {"answer": object()}

    row = {
        "question": "Who?",
        "answer": "Ada",
        "context": {"title": ["One", "Two"], "sentences": [["a. ", "b."], ["c."]]},
    }
    monkeypatch.setattr(loaders, "from_hub", lambda *_args, **_kwargs: Split([row]))
    section: dict[str, Any] = {
        "recipe": "columns",
        "hub": "org/repo",
        "rev": "c1",
        "split": "validation",
        "shuffled": False,
        "query": "Question: {question}\n\nContext:\n\n{context}",
        "truth": "answer",
        "paragraphs": {"column": "context", "title": "title", "text": "sentences"},
    }
    src = Source.of(section)
    assert src is not None
    (sample,) = loaders.BANK_RECIPES["columns"](src).load()
    assert (sample.query, sample.ground_truth) == (
        "Question: Who?\n\nContext:\n\nOne: a. b.\n\nTwo: c.",
        "Ada",
    ), "paragraphs rendered another query than the title: text paragraphs of the context"
    row["context"] = {"title": ["One"], "sentences": [["a."], ["b."]]}
    with pytest.raises(ValueError):
        loaders.BANK_RECIPES["columns"](src).load()


def test_a_derived_read_is_keyed_by_its_files_signature(tmp_path: Path) -> None:
    # An absent file's `None` is a signature like any other: its compute's absent answer, then the
    # written file's.
    probe = tmp_path / "derived_probe.json"

    def sized() -> int:
        return len(probe.read_bytes()) if probe.exists() else 0

    assert derived(("probe", probe), sig=file_sig(probe), compute=sized) == 0, (
        "an absent file answered no value"
    )
    probe.write_bytes(b"abc")
    assert derived(("probe", probe), sig=file_sig(probe), compute=sized) == 3, (
        "a written file kept its absent answer"
    )


def test_a_members_import_keys_the_names_it_binds_never_its_module_path() -> None:
    # A key that moved on a module rename would void every built-in's banked origins.
    def key(source: str, ran: set[int]) -> list[str]:
        return _unvouched(ast.parse(source).body, ran, "", inside=False)

    base = "from a.b import x as y, z\nimport p.q\nimport r.s as t\ndef f():\n    from m import n\n"
    for edits, ran, same in [
        ({"a.b": "c.d", "p.q": "p.w", "r.s": "u.v", " m ": " k "}, set(), True),  # paths re-pointed
        ({"a.b": ".b", "p.q": "p"}, set(), True),  # level and the dotted tail
        ({"from a.b": "import p.q\nfrom z", "\nimport p.q\n": "\n"}, set(), True),  # re-sorted
        ({", z\n": "\nfrom a.c import z\n"}, set(), True),  # one import split in two
        ({"x as y": "x"}, set(), False),  # a bound name
        ({"import n": "import o"}, set(), False),  # in a body the run never reached
        ({"import n": "import o"}, {5}, True),  # in a body the run reached: its trace keys it
    ]:
        source = base
        for old, new in edits.items():
            source = source.replace(old, new)
        assert (key(source, ran) == key(base, ran)) is same, source


def test_a_derived_file_moves_on_what_it_says_never_on_a_clock() -> None:
    # A served shape moved unseen would land as "unmoved"; one moved by a clock would never prove.
    canon = Canon({}, {})
    wall = "elapsed 1.2 min · measure 0.4 min · bench 3 s  lat=0.389 fit=0.500"
    rule = "├─ ROUND 1 SUMMARY — 6s ──────────┤"
    for base, line, same in [
        (wall, "elapsed 1.1 min · measure 0.5 min · bench 2 s  lat=0.453 fit=0.500", True),
        (wall, "elapsed 1.2 min · bench 3 s · measure 0.4 min  fit=0.500 lat=0.389", True),
        (wall, "elapsed 1.2 min · measure 0.4 min · bench 3 s  lat=0.389 fit=0.600", False),
        (rule, "├─ ROUND 1 SUMMARY — 1m 3s ───────┤", True),  # a rule pads a duration to its width
        (rule, "├─ ROUND 2 SUMMARY — 6s ──────────┤", False),
    ]:
        assert (_prose(line, canon) == _prose(base, canon)) is same, line

    then = {"<cycle>": {"index.json": "a", "dashboard.json": "b"}}
    for now, moved in [
        ({"<cycle>": {"index.json": "a", "dashboard.json": "b"}}, []),
        ({"<cycle>": {"index.json": "a", "dashboard.json": "c"}}, ["dashboard.json"]),
        ({"<cycle>": {"index.json": "a"}}, ["dashboard.json"]),
        ({**then, "<cycle>/R1": {"index.json": "a"}}, ["<cycle>/R1"]),
    ]:
        assert derived_moved(now, then) == moved, now

    def trace(cycle: str) -> BehaviourTrace:
        return BehaviourTrace(world="w", decisions={}, requests={}, cycle=cycle)

    assert trace("a").moved(trace("b")) == [], "the cycle a trace ran moved the decisions' verdict"


def test_a_key_hashing_an_id_cut_from_a_held_key_is_refused_as_no_fixpoint() -> None:
    # Hashed raw, an id cut from the key file re-keys every run under the key it wrote (b118 → 816e).
    held = "16cd91d85d2b8b50"
    canon = Canon({}, {})
    for hashed, cut in [
        ({"note": f"instrument {held[:12]} read"}, [held[:12]]),  # a planted cut
        ([[f"cell {held}{'0' * 16}"]], [f"{held}{'0' * 16}"]),  # the whole key, embedded
        ({"note": f"a {held[:5]} prefix"}, []),  # under an id's width
        ({"id": "e9e3ca1d", "n": 16}, []),  # an id no key cut
        # Any dataset's campaign id is placed, a fourth benchmark's as the first's.
        ({"run": canon(f"inner run newbench.x__{held[:12]}: stopped")}, []),
    ]:
        assert cut_from_keys(hashed, [held]) == cut, hashed


def test_a_world_campaigns_knob_narrows_its_round_under_the_offline_runs_default() -> None:
    # `ROUND_CELLS` is laid first, so a fact's sampler-size knob is the round it walks.
    for knobs, size in ((None, ROUND_CELLS), ({"adaptive_queue": {"sp_budget_round": 4}}, 4)):
        config = campaign_config("potter", 1, bench_trigger="at_end", knobs=knobs)
        laid = config.optimization.nodes["adaptive_queue"].config
        assert laid["sp_budget_round"] == size, f"{knobs}: the round walks {laid}"


def test_a_toolkit_file_a_member_imports_keys_that_members_built_in(tmp_path: Path) -> None:
    # A toolkit edit keyed by no built-in would reuse the origins banked before it.
    toolkit = "application/optimizers/paper_templates.py"
    ran = {"application/optimizers/levi/members.py": [1]}
    (tmp_path / "levi").mkdir()
    (tmp_path / "levi" / f"{RAN_LINES}-1.json").write_text(json.dumps(ran), encoding="utf-8")
    keyed = unrun("levi", tmp_path)
    source = (PACKAGE_ROOT / toolkit).read_text(encoding="utf-8")
    assert keyed[toolkit] == _unvouched(ast.parse(source).body, set(), "", inside=False)


_PINNED = {
    "per_sample": "label_match(predicted, ground_truth)",
    "per_cell": "fitness * (0.92 + 0.08 * 120.0 / max(120.0, tokens))",
}
_DECLARED_NODE = {
    "type": "llm",
    "config": {"model": "m", "reasoning_effort": "low", "temperature": 0.2},
    "optimizer": {
        "param_keys": ["reasoning_effort", "temperature"],
        "param_allowed_values": {"reasoning_effort": ["low", "mid", "high"]},
    },
}
_ROWS = [
    {"key": "reasoning_effort", "open": True, "allowed": ["low", "high"]},
    {"key": "temperature", "open": False, "allowed": []},
]


def _chain_schema() -> PipelineSchema:
    return pipeline_schema(
        [
            PipelineNode(name=n, kind=NodeKind.LLM, tunes_llm=False)
            for n in ("web_search", "rerank", "llm_only")
        ]
    )


@pytest.fixture
def ds_draft(built_stores: Stores) -> DraftFile:
    # A reused dataset whose definition pins its criterion.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("ds") / DEFINITION_FILE,
        {
            "pipeline": {
                "connector": upload_connector().name,
                "pipelines": dict(_chain_schema().pipelines),
            },
            "campaign": {
                "optimization": dict(campaign_defaults()["optimization"]),
                "scoring": _PINNED,
            },
        },
    )
    return new_draft(
        slug="ds",
        basis=DatasetBasis(dataset="ds"),
        n_samples=1,
        sample_preview=[],
        headers=[],
    ).patch(config={"optimization": {"optimizer": "capo"}})


@pytest.fixture
def planned(built_stores: Stores) -> Callable[..., CampaignConfig]:
    def planned(on: DraftFile, **patch: Any) -> CampaignConfig:
        plan = asyncio.run(plan_draft_patch(built_stores, on, EditDraftPatch.model_validate(patch)))
        return draft_config(built_stores, apply_draft_patch(on, plan))

    return planned


def test_the_drafts_chain_reaches_the_mint_on_a_reused_dataset(
    built_stores: Stores, ds_draft: DraftFile
) -> None:
    pinned, schema, draft = _PINNED, _chain_schema(), ds_draft
    picked = draft.patch(config={**draft.config, "exclude_nodes": ["rerank", "web_search"]})
    chosen = draft_config(built_stores, picked)
    assert running_only(schema, exclude=chosen.exclude_nodes).running == ("llm_only",), (
        "the excluded complement runs another chain than was picked"
    )
    assert chosen.optimization.optimizer == "capo", "the draft's optimizer did not reach the mint"
    assert chosen.scoring == pinned, "a pinned criterion lost its anchors under another edit"
    assert draft_config(built_stores, draft).exclude_nodes == [], (
        "an untouched chain excluded a node"
    )


def test_a_node_off_every_walk_runs_only_where_a_walk_fires_it() -> None:
    # A backend runs the steps it is sent: a node it serves for another endpoint is priced and
    # tuned by no run, while one the graph fires off every walk (an escalation) stays a lever.
    schema = _chain_schema()
    off_chain = schema.model_copy(update={"pipelines": {"default": ["web_search", "llm_only"]}})
    assert running_only(off_chain, exclude=[]).running == ("web_search", "llm_only"), (
        "a node no walk lists or fires ran: its route is priced and its params searched"
    )
    fired = off_chain.model_copy(
        update={
            "declared_nodes": [
                n.model_copy(update={"fired_on": ["default"]}) if n.name == "rerank" else n
                for n in off_chain.declared_nodes
            ]
        }
    )
    assert running_only(fired, exclude=["web_search"]).running == ("llm_only", "rerank"), (
        "an exclusion dropped a node the graph fires off every walk"
    )
    alternative = off_chain.model_copy(
        update={"pipelines": {**off_chain.pipelines, "rerank_only": ["rerank"]}}
    )
    assert running_only(alternative, exclude=[]).running == ("web_search", "llm_only"), (
        "a node only on an alternative walk ran beside the chain"
    )


def test_l4s_outer_escalation_nodes_are_levers() -> None:
    # L4's outer graph: the escalation nodes walk nowhere, LEVI's seed walks its phase.
    l4_graph = running_only(
        parse_pipeline_response(inner_cells("potter", "levi").pipeline()), exclude=[]
    )
    escalations = {"l2_context", "l3_plan", "levi_seed"}
    assert escalations <= set(l4_graph.node_config_schema(steer_bound=False, laid=Folded())), (
        "an outer node the inner run fires is no lever"
    )


def test_an_upload_searches_the_model_axis_its_connectors_menu_bounds() -> None:
    # An upload searches the `model` axis TermNorm serves, bounded by its connector's menu.
    uploads = upload_connector().uploads
    assert uploads is not None
    served_termnorm = ServedPipeline(
        CONNECTORS.get("termnorm"),
        None,
        {"nodes": {"llm_only": LLM_ONLY_NODE}, "pipelines": {"llm_only": ["llm_only"]}},
        frozenset(),
    )
    upload_graph = parse_pipeline_response(
        served_termnorm.over(
            with_node_templates(upload_pipeline_json(CONNECTORS.get("termnorm"), None, {}))
        )
    )
    answering = upload_graph.get_node("llm_only")
    assert answering is not None and "model" in answering.param_keys, (
        "an upload closed the model axis its backend serves"
    )
    assert upload_graph.model_options(answering) == list(uploads.available_models), (
        "the upload's menu does not bound the model axis L1 searches"
    )


def test_a_check_in_picks_the_criterion_as_the_server_reads_it(
    built_stores: Stores, ds_draft: DraftFile, planned: Callable[..., CampaignConfig]
) -> None:
    # Sent back, a pinned formula's own dials move nothing, and a matcher pick keeps the composite.
    pinned, draft = _PINNED, ds_draft
    chosen = draft_config(built_stores, draft)
    assert draft_criterion(chosen.scoring, campaign_terms(upload_connector())) == DraftCriterion(
        matcher="label_match", dials="tokens=0.08"
    ), "the served criterion is not the pinned formula's"
    assert planned(draft, config={"scoring": {"dials": "tokens=0.08"}}).scoring == pinned, (
        "a pinned formula's anchors did not survive a round trip"
    )
    picked = planned(draft, config={"scoring": {"matcher": "em_match"}}).scoring
    assert picked == {
        **{k: v for k, v in pinned.items() if k != "per_sample"},
        "matcher": "em_match",
    }
    assert draft_criterion(picked, campaign_terms(upload_connector())).matcher == "em_match", (
        "a matcher pick dropped the composite"
    )
    dials = {"per_sample": pinned["per_sample"], "dials": "cost=0.1"}
    assert planned(draft, config={"scoring": {"dials": "cost=0.1"}}).scoring == dials, (
        "dials froze another criterion than they spell"
    )


def test_a_switch_drops_the_knobs_the_old_optimizer_was_edited_on(
    built_stores: Stores, planned: Callable[..., CampaignConfig]
) -> None:
    # A knob edit on the basis's optimizer, then a switch: the knob addressed the old one.
    pinned, schema = _PINNED, _chain_schema()
    optimization = campaign_defaults()["optimization"]
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("cap") / DEFINITION_FILE,
        {
            "pipeline": {
                "connector": upload_connector().name,
                "pipelines": dict(schema.pipelines),
            },
            "campaign": {"optimization": {**optimization, "optimizer": "capo"}, "scoring": pinned},
        },
    )
    on_capo = new_draft(
        slug="cap",
        basis=DatasetBasis(dataset="cap"),
        n_samples=1,
        sample_preview=[],
        headers=[],
    )
    capo_knob = EditDraftPatch.model_validate(
        {"config": {"optimization": {"nodes": {"blocks": {"config": {"block_size": 20}}}}}}
    )
    knobbed = apply_draft_patch(
        on_capo, asyncio.run(plan_draft_patch(built_stores, on_capo, capo_knob))
    )
    switched = planned(knobbed, config={"optimization": {"optimizer": "potter"}}).optimization
    assert switched.optimizer == "potter" and "blocks" not in switched.nodes, (
        "a switch kept the old optimizer's knobs"
    )


@pytest.fixture
def frozen(built_stores: Stores) -> Callable[..., Any]:
    # A REUSED dataset: its file is not the check-in's to write, so the overlay rides the config.
    reused = built_stores.tenant_datasets.dataset_dir("d")
    write_yaml(
        reused / DEFINITION_FILE,
        {
            "pipeline": {"connector": "termnorm", "nodes": {"llm_only": _DECLARED_NODE}},
            "campaign": _connector_config().model_dump(mode="json"),
        },
    )
    edited = new_draft(
        slug="d",
        basis=DatasetBasis(dataset="d"),
        n_samples=1,
        sample_preview=[],
        headers=[],
    )

    def frozen(**patch: Any) -> Any:
        plan = asyncio.run(
            plan_draft_patch(built_stores, edited, EditDraftPatch.model_validate(patch))
        )
        return draft_pipeline(
            built_stores, apply_draft_patch(edited, plan), plan.served
        ).cycle.config

    return frozen


def test_a_draft_edit_sent_as_rows_freezes_the_space_the_overlay_spells(
    frozen: Callable[..., Any],
) -> None:
    spelled = {
        "param_keys": ["reasoning_effort"],
        "param_allowed_values": {"reasoning_effort": ["low", "high"]},
    }
    as_rows = frozen(node_narrowing={"llm_only": _ROWS}).optimizer_narrowing
    assert as_rows == {"llm_only": NodeSearchNarrowing.model_validate(spelled)}, (
        "rows froze another space"
    )
    as_overlay = frozen(config={"optimizer_narrowing": {"llm_only": spelled}})
    assert as_rows == as_overlay.optimizer_narrowing, "rows and the overlay froze two spaces"


def test_an_unnamed_answer_slot_is_the_last_field(frozen: Callable[..., Any]) -> None:
    # No field named `answer`, none named by the operator: the slot is the LAST, reasoning first.
    answer_schema = {
        "type": "object",
        "properties": {"reasoning": {"type": "string"}, "code": {"type": "string"}},
    }
    authored = frozen(
        node_output={"node": "llm_only", "output_schema": answer_schema}
    ).pipeline_overlay
    contract = {
        # An authored contract freezes as the wire holds it: every field said, the object closed.
        "output_schema": NodeOutputSchema.authored(answer_schema),
        "answer_fields": ["code"],
        "response_format": "json",
    }
    assert (
        authored == frozen(config={"pipeline_overlay": {"llm_only": contract}}).pipeline_overlay
    ), "an authored output froze another contract than the overlay spells"
    assert authored["llm_only"].laid_keys()["answer_fields"] == ["code"], (
        "the answer slot is not the last field"
    )


def test_a_key_a_nodes_door_does_not_read_is_refused_at_the_mint() -> None:
    # TermNorm 11b1dbe's `accepts`: only `llm_only` reads `answer_fields` and `response_format`.
    shared = ["prompt", "output_schema", "structured_output_mode", "route_order", "seed", "top_p"]
    schema = parse_pipeline_response(
        {
            "nodes": {
                "llm_ranking": {
                    "type": "llm",
                    "config": {"provider": "p", "model": "m"},
                    "prompt_info": {"fields": ["instruction"]},
                    "accepts": [*shared, "reasoning_effort"],
                },
                "llm_only": {
                    "type": "llm",
                    "config": {"provider": "p", "model": "m", "response_format": "text"},
                    "prompt_info": {"fields": ["instruction"]},
                    "accepts": [*shared, "answer_fields"],
                },
            }
        }
    )
    ranking, only = schema.get_node("llm_ranking"), schema.get_node("llm_only")
    assert ranking is not None and only is not None
    assert "response_format" not in ranking.param_keys, "an axis its door refuses is offered"
    assert "response_format" in only.param_keys, "the axis its door reads is not offered"
    answer_schema = {
        "type": "object",
        "properties": {"reasoning": {"type": "string"}, "answer": {"type": "string"}},
    }

    def minted(node: str, answer_fields: list[str] | None) -> None:
        edit = NodeOutputEdit(node=node, output_schema=answer_schema, answer_fields=answer_fields)
        declared = schema.get_node(node)
        assert declared is not None
        overlay = _authored_contract({}, PipelineParams(), edit, declared)["pipeline_overlay"]
        refuse_off_contract(PipelineParams.model_validate(overlay), schema)

    with pytest.raises(PayloadInvalidError):
        minted("llm_ranking", ["answer"])
    minted("llm_ranking", None)  # inferred, never laid where the door refuses it
    minted("llm_only", ["answer"])


def test_a_reused_datasets_own_contract_reopens_no_axis(built_stores: Stores) -> None:
    # It is authored already.
    answer_schema = {
        "type": "object",
        "properties": {"reasoning": {"type": "string"}, "code": {"type": "string"}},
    }
    contracted = {"model": "m", "output_schema": answer_schema, "answer_fields": ["reasoning"]}
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("dj") / DEFINITION_FILE,
        {
            "pipeline": {
                "connector": "termnorm",
                "nodes": {"llm_only": {**_DECLARED_NODE, "config": contracted}},
            },
            "campaign": _connector_config().model_dump(mode="json"),
        },
    )
    reused_contract = new_draft(
        slug="dj",
        basis=DatasetBasis(dataset="dj"),
        n_samples=1,
        sample_preview=[],
        headers=[],
    )
    contract_edit = EditDraftPatch.model_validate(
        {"node_output": {"node": "llm_only", "output_schema": answer_schema}}
    )
    edited_node = asyncio.run(
        plan_draft_patch(built_stores, reused_contract, contract_edit)
    ).changes["config"]["pipeline_overlay"]["llm_only"]
    assert "response_format" not in edited_node and edited_node["answer_fields"] == ["reasoning"], (
        "a reused dataset's declared contract read as unauthored"
    )


def test_a_check_in_names_only_a_connector_that_runs_its_upload(
    frozen: Callable[..., Any],
) -> None:
    # A container one is never chosen there.
    for foreign in ("dbllmbench", "harbor", "dspy", "no-such"):
        with pytest.raises(PayloadInvalidError):
            frozen(connector=foreign)


class _KnobbedUpload(NamedTuple):
    draft_id: str
    knob_plan: DraftPatchPlan
    knobbed: DraftFile
    upload_laid: Resolution


@pytest.fixture
def knobbed_upload(built_stores: Stores) -> _KnobbedUpload:
    landed = asyncio.run(
        ingest.ingest_draft(stores=built_stores, blob=b"q,a\nx,1\ny,2\nz,1\n", filename="up.csv")
    )
    upload = owned_draft(built_stores, landed.draft_id).patch(
        raw_task_description="Map q to a.", column_query="q", column_ground_truth="a"
    )
    # The node edit is the definition's half; the halt edit is the campaign's, which a later
    # campaign on the uploaded dataset starts from, as a shipped dataset's `campaign` block.
    upload_knob = {
        "config": {
            "pipeline_overlay": {"llm_only": {"temperature": 0.3}},
            "optimization": {"halt_at_fitness": 0.9},
        }
    }
    knob_plan = asyncio.run(
        plan_draft_patch(built_stores, upload, EditDraftPatch.model_validate(upload_knob))
    )
    knobbed = apply_draft_patch(upload, knob_plan)
    upload_laid = draft_pipeline(built_stores, knobbed, knob_plan.served)
    return _KnobbedUpload(landed.draft_id, knob_plan, knobbed, upload_laid)


def test_a_mode_pick_switches_an_upload_between_its_connectors_pipelines(
    built_stores: Stores, offline: Router
) -> None:
    # TermNorm serves a `default` beyond the upload chain (`llm_only`): a pick runs it, and the
    # definition its Start writes walks it.
    offline.backend.nodes = {
        "web_search": prompt_node("web_search", {"instruction": "Search it."}),
        "llm_only": LLM_ONLY_NODE,
    }
    landed = asyncio.run(
        ingest.ingest_draft(stores=built_stores, blob=b"q,a\nx,1\ny,2\n", filename="up.csv")
    )
    upload = owned_draft(built_stores, landed.draft_id)
    assert list(
        draft_pipeline(
            built_stores,
            upload,
            asyncio.run(source_served(built_stores, draft_source(built_stores, upload))),
        ).chain.active_steps
    ) == ["llm_only"]
    plan = asyncio.run(
        plan_draft_patch(built_stores, upload, EditDraftPatch.model_validate({"mode": "default"}))
    )
    picked = apply_draft_patch(upload, plan)
    laid = draft_pipeline(built_stores, picked, plan.served)
    assert list(laid.chain.active_steps) == ["web_search", "llm_only"], (
        "a check-in's mode pick left the upload on its connector's upload chain"
    )
    assert draft_source(built_stores, picked).local["pipelines"] == {
        "default": ["web_search", "llm_only"]
    }, "the definition an upload's Start writes walks another chain than was picked"


def test_a_check_in_offers_each_chain_under_one_mode_name() -> None:
    # Two names for one chain: a pick of the second read back as the first, a 200 undone.
    for declaration, offered in (
        (
            {"nodes": {"llm_only": {}}, "pipelines": {"llm_only": ["llm_only"]}},
            {"default": ["llm_only"]},
        ),
        (
            {"nodes": {"a": {}, "b": {}}, "pipelines": {"b_only": ["b"]}},
            {"default": ["a", "b"], "b_only": ["b"]},
        ),
    ):
        assert draft_modes(declaration) == offered, f"{declaration} offered a chain twice"


def test_an_uploads_draft_splits_once_between_definition_and_campaign(
    built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    # Its node edit is the definition's, which its Start writes, so the campaign it mints declares
    # none, as one named off that definition does not.
    _, _, knobbed, upload_laid = knobbed_upload
    assert "pipeline_overlay" not in upload_laid.cycle.config.model_dump(exclude_defaults=True), (
        "an upload's check-in declares its definition's half into the campaign"
    )
    temperature = next(
        r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "temperature"
    )
    assert (temperature.value, temperature.source) == (0.3, "dataset"), (
        "an upload's node edit reads as another layer than the definition its Start writes"
    )
    documents = upload_documents(built_stores, knobbed, upload_laid)
    assert documents is not None
    planned_on = draft_definition(built_stores, knobbed, documents)
    write_own_definition(built_stores, documents)
    assert planned_on == runnable_definition(resolve_dataset(built_stores, knobbed.slug)), (
        "a check-in plans on another definition than its landing writes"
    )
    named = asyncio.run(ingest.draft_from_dataset(stores=built_stores, dataset_name=knobbed.slug))
    by_name = owned_draft(built_stores, named.draft_id)
    again = draft_pipeline(
        built_stores,
        by_name,
        asyncio.run(source_served(built_stores, draft_source(built_stores, by_name))),
    )
    assert (again.cycle.config, again.params) == (upload_laid.cycle.config, upload_laid.params), (
        "a dataset named off an upload's Start declares or runs another config than its check-in"
    )


def test_a_resolvers_model_proposal_is_one_edit_its_turn_raises_and_never_applies(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    # The proposal is the one edit at its node's config path, applied as any edit.
    _, _, knobbed, upload_laid = knobbed_upload
    menu = next(
        r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "model"
    ).options
    model_found = OriginFinding(
        field="node.llm_only.model", proposed_value=menu[-1], confidence="high", evidence="row 1"
    )
    (proposal,), _ = raised_commands(
        knobbed, CheckinOutput(task_intent="map", answer_format="a label", findings=[model_found])
    )
    proposed = asyncio.run(plan_draft_patch(built_stores, knobbed, proposal.patch))
    assert (
        draft_pipeline(built_stores, apply_draft_patch(knobbed, proposed), proposed.served)
        .params.nodes["llm_only"]
        .model
        == menu[-1]
    ), "a resolver's model proposal was dropped"
    # ...and only as that edit: a node's model moves spend, so the turn raises it and applies none.
    answer = CheckinOutput(task_intent="map", answer_format="a label", findings=[model_found])

    async def answered(**_: object) -> tuple[CheckinOutput, int]:
        return answer, 0

    monkeypatch.setattr(origin_resolve, "run_checkin", answered)
    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    turn = asyncio.run(
        origin_resolve.resolve_origin_turn(stores=built_stores, draft=knobbed, pipeline=upload_laid)
    )
    assert turn.config == knobbed.config, "a resolver turn applied a node's model unpriced"
    assert [c.payload.patch for c in turn.resolution.raised] == [proposal.patch], (
        "a resolver turn dropped the model edit it may not apply"
    )


def test_a_menu_offers_no_model_its_start_refuses_until_a_host_prices_it(
    monkeypatch: pytest.MonkeyPatch,
    built_stores: Stores,
    offline: Router,
    knobbed_upload: _KnobbedUpload,
) -> None:
    # The API's sweep re-asks an unpriced route, whichever process answered it.
    _, knob_plan, knobbed, upload_laid = knobbed_upload
    menu = next(
        r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "model"
    ).options

    def menu_now() -> list[str]:
        laid = draft_pipeline(built_stores, knobbed, knob_plan.served)
        return next(
            r for r in node_rows(built_stores, laid)["llm_only"] if r.key == "model"
        ).options

    unhosted = menu[-1]
    with monkeypatch.context() as aged:
        # Every answer reads as past its time, so each read is the sweep's next tick.
        aged.setattr(pricing, "_TTL_SECONDS", 0.0)
        aged.setattr(pricing, "_OUTAGE_MEMO_S", 0.0)
        pricing.refresh_route_answers()
        offline.hosts[unhosted] = {"data": {"endpoints": []}}
        assert pricing.route_priced(unhosted, "openrouter") is False
        assert unhosted not in menu_now(), "a menu offered a model its Start refuses"
        del offline.hosts[unhosted]
        pricing.refresh_route_answers()
        assert unhosted in menu_now(), "a model a host prices again stayed off every menu"


def test_a_route_no_host_ever_prices_is_reasked_for_one_day_of_its_answer(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    # A misspelt model, never for good: a re-fetch answering the same keeps when it first answered.
    misspelt = "vendor/misspelt-model"
    offline.hosts[misspelt] = {"data": {"endpoints": []}}
    clock = [time.time()]
    with monkeypatch.context() as days:
        days.setattr(time, "time", lambda: clock[0])
        assert pricing.route_priced(misspelt, "openrouter") is False
        for _ in range(2):
            clock[0] += pricing._TTL_SECONDS / 2
            pricing.refresh_route_answers()
        assert pricing.remembered_priced(misspelt, "openrouter") is None, (
            "the sweep kept re-asking a route no host prices past a day of its answer"
        )


def test_an_empty_answer_buys_a_turn_only_where_one_is_owed(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    # Decided by the server at every door: a draft holding no task and authored prompts buys none
    # from the browser's empty Send or from a `new <file>` naming no task, and only the operator's
    # re-run buys one over it.
    draft_id, _, _, upload_laid = knobbed_upload
    menu = next(
        r for r in node_rows(built_stores, upload_laid)["llm_only"] if r.key == "model"
    ).options
    model_found = OriginFinding(
        field="node.llm_only.model", proposed_value=menu[-1], confidence="high", evidence="row 1"
    )
    answer = CheckinOutput(task_intent="map", answer_format="a label", findings=[model_found])
    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    turns: list[object] = []

    async def counted(**_: object) -> tuple[CheckinOutput, int]:
        turns.append(None)
        return answer, 0

    monkeypatch.setattr(origin_resolve, "run_checkin", counted)
    authored = owned_draft(built_stores, draft_id).patch(
        column_query="q", column_ground_truth="a", origin_prompts={"llm_only": {"persona": "Map."}}
    )
    built_stores.drafts.write_draft(authored)
    with pytest.raises(ConflictError) as unowed:
        asyncio.run(
            CommandDispatcher(built_stores).dispatch(
                CommandCall(ResolveOriginPayload(draft_id=authored.draft_id), door=Door.HOST)
            )
        )
    assert unowed.value.code == origin_resolving.RESOLVER_NOT_OWED
    with pytest.raises(OriginIncompleteError):
        asyncio.run(
            cli_launch._hold_checkin(
                cli_main._PARSER.parse_args(["new", "x"]),
                CommandDispatcher(built_stores),
                authored.draft_id,
                None,
            )
        )
    assert not turns, "an empty answer bought a turn the draft does not owe"
    asyncio.run(
        CommandDispatcher(built_stores).dispatch(
            CommandCall(
                ResolveOriginPayload(draft_id=authored.draft_id, rerun=True), door=Door.HOST
            )
        )
    )
    assert len(turns) == 1, "the operator's re-run bought no turn"


def test_an_edit_lays_over_the_drafts_config_depth_first(
    built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    # Keeping the node's other knobs; a scoring edit names only what one takes, and its criterion
    # compiles before it is kept.
    knobbed = knobbed_upload.knobbed
    capped = asyncio.run(
        plan_draft_patch(
            built_stores,
            knobbed,
            EditDraftPatch.model_validate(
                {"config": {"pipeline_overlay": {"llm_only": {"max_tokens": 64}}}}
            ),
        )
    )
    assert capped.changes["config"]["pipeline_overlay"]["llm_only"] == {
        "temperature": 0.3,
        "max_tokens": 64,
    }, "an edit to one knob clobbered the node's other"
    # A term no cell of the campaign carries is refused with the edit, never at every cell.
    malformations = (
        {"weights": "tokens=1"},
        {"per_cell": "correct +"},
        {"per_cell": "fitness - typo"},
    )
    for malformed in malformations:
        with pytest.raises((PayloadInvalidError, ScoringFormulaError)):
            asyncio.run(
                plan_draft_patch(
                    built_stores,
                    knobbed,
                    EditDraftPatch.model_validate({"config": {"scoring": malformed}}),
                )
            )


def test_a_row_reads_as_the_search_space_its_ticks_and_padlock_drew() -> None:
    params = [
        NodeConfigParam(
            key="model",
            kind="model",
            options=["a", "b"],
            permitted=["a"],
            permitted_stated=True,
            pickable="any",
        ),
        NodeConfigParam(key="effort", kind="enum", options=["low", "mid", "high"], pickable="any"),
        NodeConfigParam(key="temperature", kind="number", pickable="any"),
    ]
    for key, ticks, unlocked, drawn in (
        # Every tick on declares nothing: an absent entry IS the menu.
        ("effort", ["low", "mid", "high"], True, (True, None)),
        ("effort", ["low", "high"], True, (True, ["low", "high"])),
        # One tick is a pin: shut, yet still stated, because a human fork may steer to it.
        ("model", ["a"], True, (False, ["a"])),
        ("effort", ["low", "max"], True, (True, ["low", "max"])),
        # Nothing ticked is an axis with nothing legal, never one with no bound.
        ("effort", [], True, (False, None)),
        ("temperature", [], True, (True, None)),
        ("temperature", ["0.2"], False, (False, None)),
        # A full menu over a server-stated `permitted` is stated: it replaces the node's.
        ("model", ["a", "b"], True, (True, ["a", "b"])),
    ):
        out = narrowing_of(params, [ParamIntent(key=key, open=unlocked, allowed=ticks)])
        assert (key in (out.param_keys or []), out.param_allowed_values.get(key)) == drawn, (
            f"{key} {ticks} {'open' if unlocked else 'locked'}: a row drew another search space"
        )
    # A padlocked prompt row holds that field alone and opens no config axis.
    prompt_row = narrowing_of(
        [NodeConfigParam(key="persona", kind="prompt", pickable="any")],
        [ParamIntent(key="persona", open=False, allowed=[])],
    )
    assert (prompt_row.param_keys, prompt_row.prompt_fields_held) == ([], ["persona"]), (
        "a padlocked prompt row drew another search space"
    )


def test_a_campaign_runs_the_config_it_froze_whatever_its_dataset_file_says_later(
    built_stores: Stores,
) -> None:
    stores = built_stores
    definition = stores.tenant_datasets.dataset_dir("fz") / DEFINITION_FILE
    _account_dataset(stores, "fz", samples(4, "TRUE"))
    write_yaml(definition, {**_DECL, "campaign": {"optimization": {"budget": {"rounds": 12}}}})
    at = _minted(stores, "fz").at
    later = _connector_config(optimization={"optimizer": "capo", "budget": {"rounds": 3}})
    write_yaml(definition, {**_DECL, "campaign": later.model_dump(mode="json")})
    ran = cycle_config(stores, at).config
    assert (ran.optimization.optimizer, ran.optimization.budget.rounds) == ("potter", 12), (
        "a campaign ran its dataset file's later config instead of the one it froze"
    )


def test_a_cycle_runs_its_origins_locked_criterion_and_each_start_over_its_parents() -> None:
    # Spans lay root first: a lock declared off other dials governs nothing; a start overrides
    # only what it names.
    dials = {"per_sample": "exact", "dials": "cost: 0.1"}
    declared = _connector_config(
        optimizer_narrowing={"a": {"param_keys": ["temperature"]}, "b": {"param_keys": ["k"]}},
        scoring=dials,
    )
    locked = {"per_sample": "exact", "per_cell": "correct - 0.1 * cost"}
    other = ScoringLockedRecord(declared={"dials": "other"}, locked={"per_cell": "0"})
    start = CycleStart(
        optimizer_narrowing={"a": NodeSearchNarrowing(param_keys=[])},
        config_overrides=ConfigOverrides(budget=Budget(rounds=4)),
    )
    for spans, scoring, rounds, keys in (
        ([LaidSpan(start=None, scoring_lock=other)], dials, None, [["temperature"], ["k"]]),
        (
            [
                LaidSpan(
                    start=None, scoring_lock=ScoringLockedRecord(declared=dials, locked=locked)
                ),
                LaidSpan(start=start, scoring_lock=None),
            ],
            locked,
            4,
            [[], ["k"]],
        ),
    ):
        laid = CycleConfig.laid(declared, spans).config
        assert laid.scoring == scoring, "a lock off other dials governed, or the origin's did not"
        assert rounds in (None, laid.optimization.budget.rounds), "a start's override was dropped"
        assert [laid.optimizer_narrowing[n].param_keys for n in "ab"] == keys, (
            "a start's narrowing replaced the nodes it did not name"
        )


def test_a_steer_lays_over_the_campaigns_narrowing_by_part() -> None:
    # Its closed axes stay closed, its held fields held, and the steered model joins the menu
    # without sanctioning the steer; an onward start lays over the steer's laid narrowing.
    probe = _connector_config(
        optimizer_narrowing={
            "solve": {
                "param_keys": [],
                "prompt_fields_held": ["instruction"],
                "param_allowed_values": {"model": ["a", "b"]},
            }
        }
    )
    steering = declare_steered_values(
        CycleStart(pipeline_overlay={"solve": NodeCall(model="x")}), probe.optimizer_narrowing
    )
    laid = CycleConfig.laid(probe, [LaidSpan(start=steering, scoring_lock=None)])
    assert laid.config.optimizer_narrowing["solve"] == NodeSearchNarrowing(
        param_keys=[],
        prompt_fields_held=["instruction"],
        param_allowed_values={"model": ["x", "a", "b"]},
    ), "a steer reopened an axis, released a held field or dropped a permitted model"
    assert laid.steers_outside(probe.optimizer_narrowing), (
        "a start widening its own menu sanctioned the steer the campaign never did"
    )
    # An onward start lays by part over its parent's laid narrowing: a subset of a closed axis
    # stays closed, and a held field joins the ones its line held.
    onward = CycleStart(
        config_overrides=ConfigOverrides(budget=Budget(rounds=2)),
        optimizer_narrowing={
            "solve": NodeSearchNarrowing(param_keys=["model"], prompt_fields_held=["persona"])
        },
    )
    grand = CycleConfig.laid(
        probe, [LaidSpan(start=s, scoring_lock=None) for s in (steering, onward)]
    )
    assert (grand.start_overlay, grand.steers_outside(probe.optimizer_narrowing)) == (
        laid.start_overlay,
        True,
    ), "a fork of a steered fork ran without its parent's steer"
    onward_laid = grand.config.optimizer_narrowing["solve"]
    assert (onward_laid.param_keys, onward_laid.prompt_fields_held) == (
        [],
        ["instruction", "persona"],
    ), "an onward seed reopened its parent's closed axis or released a field its line held"


_SERVED = LLM_ONLY_NODE["optimizer"]["param_allowed_values"]
_MODELS = ["openai/gpt-oss-20b:nitro", "openai/gpt-oss-20b"]


class _Steered(NamedTuple):
    stores: Stores
    root: CampaignCycle
    fork: CampaignCycle


@pytest.fixture(scope="module")
def steered_line(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    # A root and its fork, each on the menu the backend served it: the fork's carries one rung more
    # and one model less. The facts read menus, so the root runs no round past its origin.
    # Run once for the module (~1.7 s), ~25 ms a fact.
    async def act(world: World) -> tuple[CampaignCycle, CampaignCycle]:
        with pytest.MonkeyPatch.context() as served:
            served.setitem(_SERVED, "model", _MODELS)
            root = await world.campaign(rounds=0, rows=24)
            served.setitem(_SERVED, "reasoning_effort", [*_SERVED["reasoning_effort"], "xhigh"])
            served.setitem(_SERVED, "model", _MODELS[:1])
            fork = await world.fork(root.hop, 0)
        return root.session.at, fork.session.at

    return shared_run(tmp_path_factory, act)


@pytest.fixture
def steered(world: World, steered_line: Shared) -> _Steered:
    return _Steered(world.adopt(steered_line).stores, *steered_line.made)


def _narrowed(rungs: list[str]) -> dict[str, list[dict[str, Any]]]:
    closed = [{"key": k, "open": False, "allowed": []} for k in ("temperature", "max_tokens")]
    return {"llm_only": [{"key": "reasoning_effort", "open": True, "allowed": rungs}, *closed]}


def test_a_fork_closes_the_axis_its_operator_closed_on_its_own_menu(steered: _Steered) -> None:
    # Ticks equal to the ROOT's whole menu still close the rung only the fork's menu carries.
    rungs = _SERVED["reasoning_effort"]
    fork_start = parse_cycle_start(
        ForkStart.model_validate({"node_narrowing": _narrowed(rungs)}), steered.stores, steered.fork
    )
    assert fork_start.optimizer_narrowing == {
        "llm_only": NodeSearchNarrowing(
            param_keys=["reasoning_effort"], param_allowed_values={"reasoning_effort": rungs}
        )
    }, "the fork left open a rung its operator closed"


def test_a_seed_never_steers_outside_its_own_menu_or_off_its_keys_type(steered: _Steered) -> None:
    # A steer off its engine key's type is refused typed at the door, never minted.
    for asked in (
        {
            "node_narrowing": _narrowed(_SERVED["reasoning_effort"]),
            "pipeline_overlay": {"llm_only": {"reasoning_effort": "xhigh"}},
        },
        {"pipeline_overlay": {"llm_only": {"temperature": '"warm"'}}},
    ):
        with pytest.raises(PayloadInvalidError):
            parse_cycle_start(ForkStart.model_validate(asked), steered.stores, steered.fork)


def test_a_node_permits_what_its_recorded_schema_serves_under_the_line(steered: _Steered) -> None:
    # So the backend's menu sanctions a model the campaign's own (empty) layer never names.
    stores, root = steered.stores, steered.root.hop
    plain = {"llm_only": {"model": _MODELS[1]}}
    assert fork_preview(stores, root, plain) == ForkPreviewResponse(
        steer="clean", permitted={"llm_only": _MODELS}, refusal=None
    ), "a steer inside the served model list was graded the babysit act"
    assert fork_preview(stores, root, {"llm_only": {"model": "z"}}).steer != "clean", (
        "a model no layer permits forked clean"
    )
    at_fork = permitted_narrowing(stores, steered.fork)["llm_only"].param_allowed_values
    assert (at_fork["reasoning_effort"], at_fork["model"]) == (
        [*_SERVED["reasoning_effort"], "xhigh"],
        _MODELS[:1],
    ), "a fork's steer was checked against its root's menu, not its own"
    # A launch at the fork answers to its line's narrowing: the root-only model is the babysit act.
    assert fork_preview(stores, steered.fork.hop, plain).steer != "clean", (
        "a steer outside its fork's narrowing read clean off the root's"
    )


def test_a_fork_preview_serves_the_refusal_its_press_meets(
    steered: _Steered, monkeypatch: pytest.MonkeyPatch
) -> None:
    # No key pays the fork's sends: the preview refuses as the cycle's own Start does.
    for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.setattr(settings, key, SecretStr(""))
    preview = fork_preview(steered.stores, steered.root.hop, {"llm_only": {"model": _MODELS[1]}})
    assert preview.refusal is not None and preview.refusal.code == "no_api_key", (
        "a fork's preview offered a launch its press refuses"
    )


def test_a_served_row_says_whether_its_reader_may_steer_it_past_permitted(
    steered: _Steered,
) -> None:
    # An account without `campaign.babysit` is held there on the route (model, provider), an axis
    # stays free, and an account that may babysit is held nowhere.
    stores = steered.stores
    unbabysat = replace(
        stores,
        identity=replace(
            stores.identity, capabilities=stores.identity.capabilities - {CAMPAIGN_BABYSIT_CAP}
        ),
    )
    for reader, held_keys in ((unbabysat, {"model", "provider"}), (stores, set())):
        served_rows = resolve_pipeline_at(
            reader, steered.root.campaign.campaign_id, ""
        ).node_config_schema
        row_at = {row.key: row for row in served_rows["llm_only"]}
        assert {k for k, row in row_at.items() if row.pickable != "any"} == held_keys, (
            "a served row let its reader steer past what babysit binds, or held one it does not"
        )
        assert row_at["model"].permitted == _MODELS and row_at["temperature"].pickable == "any"


def test_an_optimizer_knob_names_the_layer_its_mint_recorded_behind_it(
    steered: _Steered,
) -> None:
    # Never the layer today's definition would lay; an edit restating the dataset's value is the edit's.
    stores = steered.stores
    restated = {"optimization": {"nodes": {"l1_generate": {"config": {"n_variants": 3}}}}}
    on_dataset = defaulted_config(restated).model_dump(mode="json")
    laid = laid_config(
        stores,
        ConfigLayers((Layer("dataset", on_dataset),), restated),
        connector=CONNECTORS.get("termnorm"),
        schema=None,
    )
    assert laid[1].stamps["optimization.nodes.l1_generate.config.n_variants"] == "campaign", (
        "an edit restating the dataset's value read as the dataset's"
    )
    # An install upgrade lays the knob at the dataset after the mint recorded it the campaign's.
    family = stores.install_datasets_root / DATASET.split("/")[0] / "family.yaml"
    upgraded = yaml.safe_load(family.read_text(encoding="utf-8"))
    nodes = upgraded.setdefault("campaign", {}).setdefault("optimization", {})
    nodes.setdefault("nodes", {})["l1_generate"] = {"config": {"n_variants": 5}}
    write_yaml(family, upgraded)
    root = steered.root
    record = stores.campaigns.read(root.hop, RESOLVED_RUN)
    assert record is not None
    recorded = {
        dotted.rsplit(".", 1)[-1]: layer
        for dotted, layer in record.read.laid.stamps.items()
        if dotted.startswith("optimization.nodes.l1_generate.")
    }
    sources = {
        knob.path.rsplit(".", 1)[-1]: knob.source
        for group in campaign_config_map(stores, root.campaign.campaign_id).groups
        for knob in group.knobs
        if ".l1_generate." in knob.path
    }
    keys = sources.keys() & recorded.keys()
    assert "n_variants" in keys, "guard: the upgraded knob is one the mint recorded"
    assert {k: sources[k] for k in keys} == {k: recorded[k] for k in keys}, (
        "a knob named another layer than its mint recorded behind it"
    )


def test_a_bench_knob_names_the_layer_that_laid_it_even_at_the_default(
    steered: _Steered,
) -> None:
    # The stamp, never a diff: an edit stating `defaults.yaml`'s own value is the edit's.
    restated = {"run_seed": campaign_defaults()["run_seed"], "hard_sample_order": "info_gain"}
    on_dataset = {"display_metric": campaign_defaults()["display_metric"]}
    laid = laid_config(
        steered.stores,
        ConfigLayers(
            (Layer("default", campaign_defaults()), Layer("dataset", on_dataset)), restated
        ),
        connector=CONNECTORS.get("termnorm"),
        schema=None,
    )
    expected = {
        "run_seed": "campaign",
        "hard_sample_order": "campaign",
        "display_metric": "dataset",
        "task_framing": "default",
        "origin_replicates": "default",
    }
    assert {k: laid[1].stamps[k] for k in expected} == expected, (
        "a bench knob named another layer than the one that laid it"
    )


def test_a_steer_the_campaign_never_sanctioned_cannot_pass_as_a_clean_fork() -> None:
    sanctioning = {
        "l1_generate": NodeSearchNarrowing(param_allowed_values={"model": ["openai/gpt-oss-120b"]})
    }
    assert permitted_models_from_narrowing(sanctioning) == {
        "l1_generate": ["openai/gpt-oss-120b"]
    }, "the set served beside the verdict is not the set the verdict compares against"
    sanctioned = {"model": "openai/gpt-oss-120b"}
    for steer, babysat, why in (
        ({"l1_generate": sanctioned}, False, "a sanctioned responder was graded a babysit act"),
        (
            {"l1_generate": {"temperature": 0.9}},
            False,
            "an axis edit read as a steer of WHO ANSWERS",
        ),
        (
            {"l1_generate": {"model": "deepseek/deepseek-v4"}},
            True,
            "an unsanctioned responder passed",
        ),
        ({"l2_context": sanctioned}, True, "a node never narrowed sanctioned a model"),
        ({"l1_generate": {"route_order": ["a", "b"]}}, True, "a cost lever passed as clean"),
    ):
        assert steers_disallowed_model(sanctioning, steer) is babysat, why
    assert not steers_disallowed_model({}, {}), "an empty steer is not a babysit act"
    # A served row is bound by the one predicate the verdict reads.
    assert [pickable(k, steer_bound=True) for k in ("model", "provider", "temperature")] == [
        "permitted",
        "none",
        "any",
    ], "a bound cost lever offered its permitted values, which the verdict refuses"


class _Declared(NamedTuple):
    opened: Launch
    rows_30: list[Sample]
    solve: PipelineNode
    door: CampaignConfig
    declared: RunDeclaration


_DECL = {
    "pipeline": {
        "connector": "termnorm",
        "nodes": {"llm_only": {"config": {"model": "openai/gpt-oss-20b:nitro"}}},
    },
    "campaign": {"optimization": {"degradation_threshold": 0.4}},
}


def _opened(
    stores: Stores, name: str, rows: Sequence[Sample] | None = None
) -> tuple[Launch, CampaignConfig]:
    """A launch on the account's *name* as every door opens one, and the config its definition
    lays; *rows* replace its labelled bank as a host's rows do (`embedded_run.py::run_campaign`)."""

    async def opening() -> tuple[Launch, CampaignConfig]:
        async with init_services(
            runnable_definition(resolve_dataset(stores, name)),
            stores=stores,
        ) as session:
            dataset = session.dataset
            assert dataset is not None
            if rows is not None:
                stores.tenant_datasets.put_bank(bank := Bank.of(rows))
                session = replace(session, bank=bank)
            return laid_session(session, ConfigLayers.of(dataset, None))

    return asyncio.run(opening())


def _minted(stores: Stores, name: str, rows: Sequence[Sample] | None = None) -> Session:
    """A campaign on *name* minted through the real door, nothing run, bound to its root cycle."""
    opened, config = _opened(stores, name, rows)
    plan = resolve_cycle_plan(opened, config, Optimize(), opened.bank.samples)
    return mint_now([plan], campaign_id=fresh_campaign_id(opened))[0]


def _account_dataset(stores: Stores, name: str, rows: Sequence[Sample]) -> None:
    """The account's own *name* on TermNorm, labelled on *rows*."""
    write_yaml(stores.tenant_datasets.dataset_dir(name) / DEFINITION_FILE, _DECL)
    stores.tenant_datasets.put_bank(bank := Bank.of(rows))
    stores.tenant_datasets.relabel(name, bank.dataset_hash)


@pytest.fixture
def decl(built_stores: Stores) -> _Declared:
    # A session on the account's `decl` dataset, declared through the door every campaign takes.
    rows_30 = samples(30, "TRUE", query="claim ")
    _account_dataset(built_stores, "decl", rows_30)
    opened, door = _opened(built_stores, "decl")
    (solve,) = opened.pipeline_read.declared_schema().prompt_nodes()
    return _Declared(opened, rows_30, solve, door, declaration_of(opened, door, Optimize()))


def test_every_door_declares_through_one_seam_as_a_delta_over_todays_defaults(
    decl: _Declared,
) -> None:
    # A moved code default leaves the minted manifest alone and is named when it moves the origin.
    opened, rows_30, _, door, declared = decl
    assert effective_config(declared.spec).model_dump() == door.model_dump(), (
        "a seat runs another config than the one it declared"
    )
    plan = resolve_cycle_plan(opened, effective_config(declared.spec), declared.purpose, rows_30)
    for unmeasured in (
        {"optimization": {"budget": {"usd": 9.0, "rounds": 3}}},
        {"display_metric": "composite"},
    ):
        moved = declaration_of(opened, door.overlaid(Layer("edit", unmeasured)), Optimize())
        assert (
            moved != declared
            and resolve_cycle_plan(
                opened, effective_config(moved.spec), moved.purpose, rows_30
            ).cycle_id
            == plan.cycle_id
        ), f"{unmeasured} — a key that bounds spend or display only — moved the root id"
    assert not declared.spec.budget.named and declared.spec.run_seed is None, (
        "a declaration restated a budget axis or a seed no layer set"
    )
    armed = declaration_of(
        opened, door, Compare(arm=Arm(head_to_head_id="h", arm_key="a", replicate=1))
    )
    twin = declaration_of(
        opened, door, Compare(arm=Arm(head_to_head_id="h", arm_key="b", replicate=1))
    )
    assert armed.spec.shared_part() == twin.spec.shared_part(), (
        "two arms of one declaration hold different shared parts"
    )
    arm_plan = resolve_cycle_plan(opened, effective_config(armed.spec), armed.purpose, rows_30)
    assert arm_plan.origin_hash == plan.origin_hash, (
        "an arm and a seat over one dataset, partition and environment read different origins"
    )
    twin_plan = resolve_cycle_plan(opened, effective_config(twin.spec), twin.purpose, rows_30)
    run_ids = {plan.cycle_id, arm_plan.cycle_id, twin_plan.cycle_id}
    assert len(run_ids) == 3, (
        "two arms over one content, or an arm and a seat, share a run id every surface keys on"
    )


def test_a_declaration_lays_back_what_it_dropped_from_the_defaults() -> None:
    # A default's mapping key the config dropped, and a node map an optimizer switch rescopes.
    rule = rules_of(CampaignConfig)
    under = {
        "judges": {"kept": {"model": "a"}, "dropped": {"model": "b"}},
        "optimization": {"optimizer": "potter", "nodes": {"l1_generate": {"config": {"k": 1}}}},
    }
    for over in (
        {"judges": {"kept": {"model": "a"}}, "optimization": under["optimization"]},
        {"judges": under["judges"], "optimization": {"optimizer": "capo", "nodes": {}}},
        # A knob's "no bound" is a value the patch keeps, never the null that clears.
        {
            "judges": under["judges"],
            "optimization": {
                "optimizer": "potter",
                "nodes": {
                    "l1_generate": {"config": {"k": 1}},
                    "l1_critique": {"config": {"transcripts": "unbounded"}},
                },
            },
        },
    ):
        patch = patch_between(rule, under, over)
        laid = fold_layers(rule, [Layer("d", under), Layer("c", patch)])
        assert laid.document == over, f"{patch} lays another config than the one it declared"
    # A raw layer's null clears as a door's does: what is validated is what every mint runs.
    for knob in ("temperature", "max_tokens", "reasoning_effort", "transcripts"):
        raw = {"optimization": {"nodes": {"l1_critique": {"config": {knob: None}}}}}
        config = ConfigLayers.over_defaults(raw).config(fact_root())
        declared = declare_run(
            config, dataset_hash="d", connector="llm_only", bench_defaults_pin="p"
        )
        assert effective_config(declared) == config, f"a raw null {knob} ran another value declared"


class _Listed(BaseModel):
    kept: Annotated[list[str] | None, Lay.SUBSET] = None
    gained: Annotated[list[str], Lay.UNION] = Field(default_factory=list)


def test_a_declaration_refuses_a_list_its_lay_cannot_make() -> None:
    # A subset keeps only what the fold already held: a new name would be dropped in silence. A
    # union only gains: a dropped or reordered default would come back under the patch.
    rule = rules_of(_Listed)
    for under, over, patch in (
        ({"kept": ["a", "b"]}, {"kept": ["b"]}, {"kept": ["b"]}),
        ({"kept": ["a"]}, {"kept": ["a", "c"]}, None),
        ({"gained": ["a"]}, {"gained": ["a", "c"]}, {"gained": ["a", "c"]}),
        ({"gained": ["a"]}, {"gained": ["c"]}, None),
        ({"gained": ["a"]}, {"gained": ["c", "a"]}, None),
    ):
        if patch is None:
            with pytest.raises(PayloadInvalidError):
                patch_between(rule, under, over)
        else:
            assert patch_between(rule, under, over) == patch, f"{under} -> {over} patched wrong"


def test_a_scoring_block_lays_key_by_key_and_each_key_clears_its_sibling() -> None:
    # Laid whole, a fork's dials would keep a locked composite beside them: a block naming two criteria.
    rule = rules_of(CampaignConfig)
    for under, patch, laid in (
        ("a", {"dials": "x=1"}, {"per_sample": "a", "dials": "x=1"}),
        (
            {"per_sample": "a", "per_cell": "c"},
            {"dials": "x=1"},
            {"per_sample": "a", "dials": "x=1"},
        ),
        (
            {"per_sample": "a", "dials": "d"},
            {"per_cell": "c"},
            {"per_sample": "a", "per_cell": "c"},
        ),
        (
            {"matcher": "m", "per_cell": "c"},
            {"per_sample": "p"},
            {"per_cell": "c", "per_sample": "p"},
        ),
        ({"per_sample": "a", "per_cell": "c"}, {"per_cell": None}, "a"),
        ({"per_sample": "a", "per_cell": "c"}, "b", "b"),
    ):
        layers = [Layer("u", {"scoring": under}), Layer("p", {"scoring": patch})]
        assert fold_layers(rule, layers).document["scoring"] == laid, f"{patch} over {under}"
        made = patch_between(rule, {"scoring": under}, {"scoring": laid})
        assert fold_layers(rule, [layers[0], Layer("p", made)]).document["scoring"] == laid


def _arming(stores: Stores) -> tuple[Launch, ConfigLayers, list[Sample]]:
    """An arm's session on 35 rows holding 5 out: an arm is judged on its bench, and capo searches 30."""
    rows = samples(35, "TRUE", query="claim ")
    _account_dataset(stores, "arms", rows)
    arming, door = _opened(stores, "arms")
    split = {"dataset_split": {"bench": 5, "demo": 0, "tolerance": 0}}
    return (
        arming,
        ConfigLayers((), {**door.model_dump(mode="json", exclude_unset=True), **split}),
        rows,
    )


def test_an_arm_off_its_head_to_heads_record_is_refused_before_it_mints(
    built_stores: Stores,
) -> None:
    stores = built_stores
    arming, door_layers, rows = _arming(stores)
    optimizer = door_layers.config(fact_root()).optimization.optimizer

    def arm_of(key: str, budget: Budget, *, h2h: str = "h") -> list[CyclePlan]:
        request = HeadToHeadRequest(
            head_to_head_id=h2h,
            arms=[
                ArmRequest(
                    arm_key=key,
                    optimization=OptimizationOverrides(optimizer=optimizer),
                )
            ],
            budget=budget,
        )
        return asyncio.run(arm_plans(arming, door_layers, request, rows))

    # No dollar cap: a backend holding its own sends prices no cell before a run.
    mint_now(arm_of("a", Budget(usd=UNBOUNDED, rounds=2)))
    # An arm declared over another budget never joins its head-to-head, and takes no campaign.
    standing = stores.campaigns.list_campaigns(lifecycle="all")
    with pytest.raises(ConflictError):
        arm_of("b", Budget(usd=UNBOUNDED, rounds=3))
    assert stores.campaigns.list_campaigns(lifecycle="all") == standing, (
        "an arm refused off its head-to-head's record minted a campaign"
    )
    # Two acts on one fresh id each plan off no record: the second to mint is held to the first's
    # record, so one comparison never holds two shared parts.
    early = arm_of("x", Budget(usd=UNBOUNDED, rounds=3), h2h="race")
    mint_now(arm_of("y", Budget(usd=UNBOUNDED, rounds=2), h2h="race"))
    declared_race = stores.campaigns.load_group("race")
    assert declared_race is not None, "a fresh id's first mint declared no record"
    with pytest.raises(ConflictError):
        mint_now(early)
    assert stores.campaigns.load_group("race") == declared_race, (
        "an act that planned off no record rewrote the record another act minted under"
    )
    assert [
        campaign.declaration.spec.shared_part()
        for campaign in stores.campaigns.list_campaigns(lifecycle="all")
        if isinstance(p := campaign.declaration.purpose, Compare)
        and p.arm.head_to_head_id == "race"
    ] == [declared_race.shared], "one comparison holds arms of two shared parts"
    # An act on an id another act holds is refused before it pays or mints, never queued behind it.
    standing = stores.campaigns.list_campaigns(lifecycle="all")
    with stores.campaigns.group_held("race"), pytest.raises(ConflictError):
        mint_now(arm_of("z", Budget(usd=UNBOUNDED, rounds=2), h2h="race"))
    assert stores.campaigns.list_campaigns(lifecycle="all") == standing, (
        "an act on a held head-to-head minted a campaign"
    )


def test_a_replicate_is_numbered_at_the_mint_by_its_treatment_across_every_act(
    built_stores: Stores,
) -> None:
    # A later act's arm on a standing treatment is its next replicate, on its own seed, and arms of
    # one replicate share theirs (common random numbers).
    stores = built_stores
    arming, door_layers, rows = _arming(stores)

    def act(h2h: str, *arms: tuple[str, OptimizationOverrides]) -> dict[str, Compare]:
        request = HeadToHeadRequest(
            head_to_head_id=h2h,
            arms=[ArmRequest(arm_key=key, optimization=sent) for key, sent in arms],
            budget=Budget(usd=UNBOUNDED, rounds=2),
        )
        minted = mint_now(asyncio.run(arm_plans(arming, door_layers, request, rows)))
        purposes: dict[str, Compare] = {}
        for cycle in minted:
            campaign = stores.campaigns.load_campaign(cycle.hop.campaign_id)
            assert campaign is not None and isinstance(campaign.declaration.purpose, Compare)
            purposes[campaign.declaration.purpose.arm.arm_key] = campaign.declaration.purpose
        return purposes

    on_potter = OptimizationOverrides(optimizer="potter")
    reps = act("reps", ("p1", on_potter), ("c1", OptimizationOverrides(optimizer="capo")))
    reps |= act("reps", ("p2", on_potter), ("p3", on_potter))
    assert {key: purpose.arm.replicate for key, purpose in reps.items()} == {
        "p1": 1,
        "c1": 1,
        "p2": 2,
        "p3": 3,
    }, "a later act's arm on a standing treatment was numbered as its first replicate"
    seeded = DeterminismClamp(temperature=0.0, seed=7)
    seeds = {key: run_clamp(seeded, purpose) for key, purpose in reps.items()}
    assert seeds["p1"] != seeds["p2"] != seeds["p3"] != seeds["p1"], (
        "two replicates of one treatment drew one seed, so the evidence reads one draw as two"
    )
    assert seeds["p1"] == seeds["c1"], "two arms of one replicate drew apart"
    # A knob set to its default is no other treatment, so the evidence pools the two arms.
    stated = OptimizationOverrides(
        optimizer="potter", arm_gate=campaign_defaults()["optimization"]["arm_gate"]
    )
    knob = act("knob", ("k1", on_potter), ("k2", stated))
    assert [knob[key].arm.replicate for key in ("k1", "k2")] == [1, 2], (
        "an arm stating a default knob ran as replicate 1 of a treatment it shares"
    )


def test_an_arm_sets_an_operators_knobs_only() -> None:
    # A dataset knob of its own is a difference no arm names.
    with pytest.raises(ValueError):
        ArmRequest.model_validate(
            {"arm_key": "d1", "optimization": {"optimizer": "potter", "degradation_threshold": 0.5}}
        )


def test_an_l4_seat_declares_through_the_door_every_campaign_takes(
    built_stores: Stores, decl: _Declared
) -> None:
    # An arm so declared runs what a campaign minted on that declaration resolves to.
    stores = built_stores
    opened, rows_30, solve, _, _ = decl
    seats = [Seat(kind="seat", id="decl/seed-3", run_seed=3)]
    panel = InnerTasks(inner_benchmark="decl", inner_campaign=_GEOMETRY, tasks=seats)
    cells, _ = panel.resolve_cells(stores)
    (l4_seat,) = cells.cells
    seat_config = inner_instrument_config(l4_seat, cells.held(l4_seat).campaign, solver=[solve])
    clamp = seat_config.optimization.determinism
    laid = (
        seat_config.sp_budget_origin,
        seat_config.dataset_split,
        seat_config.bench_trigger,
        seat_config.optimization.budget.rounds,
        None if clamp is None else clamp.temperature,
    )
    assert laid == (
        40,
        DatasetSplit(bench=20, demo=0, tolerance=2),
        "every_adoption",
        2,
        0.0,
    ), "a seat ran another geometry than its panel's `inner_campaign` lays"
    for unread in (
        {},
        {**_GEOMETRY, "bench_trigger": "at_end"},
        {**_GEOMETRY, "optimization": {"budget": {"rounds": 1}}},
    ):
        with pytest.raises(PayloadInvalidError):
            InnerTasks(inner_benchmark="decl", inner_campaign=unread, tasks=seats).resolve_cells(
                stores
            )
    l4 = declaration_of(opened, seat_config, Optimize())
    assert effective_config(l4.spec).model_dump() == seat_config.model_dump(), (
        "an L4 seat runs another config than the one its seat declared"
    )
    assert l4.spec.run_seed == 3, "an L4 seat's declaration lost the seed its seat names"
    # The seat's inner run opens that ACCOUNT definition inside its sandbox: a sandbox isolates
    # campaign state, never the account's datasets, or a tenant seat refuses every arm.
    sandboxed = sandbox_store(stores, CycleHop(campaign_id="outer__000000", cycle_id="cycle_outer"))
    assert resolve_dataset(sandboxed, "decl") == resolve_dataset(stores, "decl"), (
        "an inner run resolved its seat's account dataset elsewhere than the panel that seated it"
    )
    assert sandboxed.campaigns.campaign_root_dir("c").is_relative_to(
        inner_sandboxes_dir(stores.shared_root)
    ), "an inner run's campaign state left its sandbox for the account's"
    l4_arm = declaration_of(
        opened,
        seat_config,
        Compare(arm=Arm(head_to_head_id="h4", arm_key="a", replicate=1)),
    )
    planned = resolve_cycle_plan(opened, effective_config(l4_arm.spec), l4_arm.purpose, rows_30)
    (minted,) = mint_now([planned])
    assert (
        cycle_config(stores, stores.campaigns.campaign_cycle(minted.hop)).config.model_dump()
        == effective_config(l4_arm.spec).model_dump()
    ), "an arm runs another config than a campaign declared that way"


def test_every_seat_of_a_panel_runs_its_panels_one_measurand_and_one_ladder() -> None:
    # A seat's own discount or patience reaching its inner run reads its lift on another scale.
    # A checkout resolves every tier the panel's seats sit in.
    stores = build_stores(default_identity(), root=fact_root())
    run = read_dataset_definition(resolve_dataset(stores, "promptpotter-self/run"))
    assert run is not None and run.panel is not None, "guard"
    cells, _ = InnerTasks.model_validate(run.panel).resolve_cells(stores)
    assert len(cells.by_dataset) > 1, "vacuous — the panel spans one benchmark"
    laid = {
        (
            str(cell.campaign.scoring),
            json.dumps(
                cell.campaign.model_dump(mode="json")["optimization"]["nodes"]["escalation"]
            ),
            json.dumps(cell.optimizer.levers[cell.optimizer.measurement]["scoring"]),
            cell.optimizer.levers["escalation"]["ladder"]["l1_patience"],
        )
        for cell in cells.by_dataset.values()
    }
    assert len(laid) == 1, "a seat's own scoring or stall ladder reached its inner run"
    ((scoring, escalation, named, patience),) = laid
    assert (json.loads(named), json.loads(escalation)["config"]["l1_patience"]) == (
        scoring,
        patience,
    ), "the outer's levers name another measurand or ladder than the inner runs"
    some, cell = next(iter(cells.by_dataset.items()))
    levers = cell.optimizer.levers
    split = replace(
        cell,
        optimizer=replace(
            cell.optimizer,
            levers={**levers, "escalation": {**levers["escalation"], "ladder": {"l1": 5}}},
        ),
    )
    with pytest.raises(ValueError):
        _ = replace(cells, by_dataset={**cells.by_dataset, some: split}).owners


def test_a_panel_seats_no_outer_dataset_so_no_inner_run_spawns() -> None:
    # L4's one depth door (no spawn checks a depth): a seat on an outer dataset would run its
    # inner campaign on a connector that spawns.
    stores = build_stores(default_identity(), root=fact_root())
    run = read_dataset_definition(resolve_dataset(stores, "promptpotter-self/run"))
    assert run is not None and run.panel is not None, "guard"
    nested = {"kind": "seat", "id": "nested", "inner_dataset": "promptpotter-self/e2e"}
    with pytest.raises(PayloadInvalidError) as refused:
        InnerTasks.model_validate({**run.panel, "tasks": [nested]}).resolve_cells(stores)
    assert refused.value.code == "pipeline_config_invalid", "a nested L4 seat resolved"


def test_an_account_dataset_stating_one_axis_of_its_split_reads_the_rest_from_the_defaults(
    built_stores: Stores,
) -> None:
    # An account definition is data no landing edits: one it cannot read loses every run on it.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("bench-only") / DEFINITION_FILE,
        {
            "pipeline": {"connector": "termnorm"},
            "campaign": {"dataset_split": {"bench": 100}},
        },
    )
    under = campaign_defaults()["dataset_split"]
    dataset = runnable_definition(resolve_dataset(built_stores, "bench-only"))
    assert load_dataset_campaign_config(dataset).dataset_split == DatasetSplit(
        **{**under, "bench": 100}
    ), "a split stating its bench alone did not read its other axes off `defaults.yaml`"
    # A member's panel restating the bench keeps the tolerance its family's panel lays.
    panel = fold_layers(
        rules_of(InnerTasks),
        [
            Layer("family", {"inner_campaign": _GEOMETRY}),
            Layer("member", {"inner_campaign": {"dataset_split": {"bench": 100}}}),
        ],
    ).document
    seats = [Seat(kind="seat", id="bench-only/seed-0", run_seed=0)]
    cells, _ = InnerTasks(inner_benchmark="bench-only", tasks=seats, **panel).resolve_cells(
        built_stores
    )
    assert cells.held(cells.cells[0]).campaign.dataset_split == DatasetSplit(
        **{**_GEOMETRY["dataset_split"], "bench": 100}
    ), "a seat lost the tolerance its family's panel lays under a member's bench"


class _Held(NamedTuple):
    opened: Session
    campaign: Campaign


@pytest.fixture
def held(built_stores: Stores, decl: _Declared) -> _Held:
    # The door's campaign as the mint every entry takes lands it, its session bound to the root and
    # scoring as its launch's run init sets it (`initialization/open_cycle.py`).
    opened, _, _, door, _ = decl
    (minted,) = asyncio.run(minted_now(opened, door))
    campaign = built_stores.campaigns.load_campaign(minted.hop.campaign_id)
    assert campaign is not None, "the mint stored no campaign"
    root = opened.bound(campaign.root_cycle)
    bound = bind_resolution(root, cycle_config(built_stores, campaign.root_cycle))
    assert bound.drawn is not None, "the mint drew no partition"
    return _Held(bound, campaign)


def test_a_minted_campaign_holds_its_declaration_and_no_drifted_origin_remints_it(
    built_stores: Stores, decl: _Declared, held: _Held
) -> None:
    # Its banked rounds stand on the origin it holds; a resume past the mint moves no launch.
    stores, (opened, campaign) = built_stores, held
    assert campaign.declaration == decl.declared, (
        "the manifest holds another declaration than the door made"
    )
    manifest_path = CampaignLayout(
        stores.campaigns.campaign_root_dir(campaign.campaign_id)
    ).manifest
    manifest = manifest_path.read_bytes()
    with pytest.raises(ConflictError):
        stores.campaigns.create_campaign(campaign.model_copy(update={"root_content_hash": "drift"}))
    assert manifest_path.read_bytes() == manifest, (
        "a drifted origin re-minted over the campaign its banked rounds stand on"
    )
    pointed = read_active_pointer(stores.base_dir)
    resolve_resume(opened, campaign, decl.rows_30)
    assert read_active_pointer(stores.base_dir) == pointed, (
        "a resume moved the latest launch before its run held the cycle"
    )


def test_a_factory_default_deep_in_the_tree_refuses_as_a_plain_one_does() -> None:
    class Leaf(BaseModel):
        held: list[int] = Field(default_factory=list)
        listed: list[int] = Field(default_factory=lambda: [1])

    class Root(BaseModel):
        leaves: dict[str, Leaf | None] = Field(default_factory=dict)

    with pytest.raises(RuntimeError, match=r"\['Leaf\.listed'\] default in code"):
        refuse_code_defaults(Root)


def test_a_manifest_over_moved_defaults_runs_on_them_and_says_so(
    built_stores: Stores, decl: _Declared, held: _Held
) -> None:
    # What it runs under says so on the record every launch writes.
    stores = built_stores
    declared = decl.declared
    opened, held_campaign = held
    CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held_campaign.root_hop)))
    stale = held_campaign.model_copy(
        update={
            "declaration": declared.model_copy(
                update={"spec": declared.spec.model_copy(update={"bench_defaults_pin": "older"})}
            )
        }
    )
    running = select_optimizer(effective_config(declared.spec).optimization, fact_root())
    runs_under = running.treatment(
        campaign_admits(effective_config(declared.spec), opened.pipeline_read.declared_schema()),
        stores.block_packs,
    )
    drift = defaults_drift(stale, running=runs_under)
    assert drift is not None and drift.moved() == ["bench"], (
        "a moved bench defaults pin drifted nothing, or blamed another part"
    )
    for on_disk, served_drift in ((stale, drift), (held_campaign, None)):
        declare_run_wiring(
            replace(opened, campaign=on_disk), effective_config(declared.spec).optimization.budget
        )
        served = stores.campaigns.read(held_campaign.root_hop, DASHBOARD)
        assert served is not None and served.defaults_drift == served_drift, (
            "a launch past moved bench defaults served no drift, or one on its own served one"
        )
    # The optimizer's defaults are its whole treatment: a part moved under one declaration is named.
    reshipped = held_campaign.treatment.model_copy(update={"manifest": "older"})
    reshipped_drift = defaults_drift(
        held_campaign.model_copy(update={"treatment": reshipped}), running=runs_under
    )
    assert reshipped_drift is not None and reshipped_drift.moved() == ["manifest"], (
        "an optimizer whose manifest moved under one declaration drifted nothing, or blamed "
        "another part"
    )


def test_one_call_target_moves_every_optimizer_llm_node_a_node_routing_its_own_keeps_it() -> None:
    target = CallTarget(provider="groq", model="other/model")
    for name in ("potter", "levi", "capo", "gepa"):
        moved = select_optimizer(
            bench_choice(name).model_copy(update={"call_target": target}), fact_root()
        )
        assert {(moved.node_config(n).provider, moved.model(n)) for n in moved.llm_nodes} == {
            ("groq", "other/model")
        }, f"{name}: a campaign's one call target left an llm node on another model"
        own = moved.llm_nodes[0]
        routed = select_optimizer(
            OptimizerChoice(
                arm_gate="off",
                call_target=target,
                optimizer=name,
                nodes={own: ManifestNodeOverlay(config={"model": "own/model"})},
            ),
            fact_root(),
        )
        assert routed.model(own) == "own/model" and routed.node_config(own).provider == "groq", (
            f"{name}: a node routing its own model lost it, or its provider, to the call target"
        )
        assert all(routed.model(n) == "other/model" for n in routed.llm_nodes if n != own), (
            f"{name}: one node's own model moved another node off the call target"
        )


def test_a_resume_whose_origin_moved_refuses_naming_what_moved(
    decl: _Declared, held: _Held, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A row is what moved under the resume and the leaves its refusal names: never an origin other
    # than its rounds stand on. The candidates a ranker reads beside the bank's answers are origin
    # content too; the origin hashes what it sends alone, so only the drawn record sees a moved grader.
    opened, held_campaign = held
    rows_30, last = decl.rows_30, opened.pipeline_read.declared_schema().active_steps[-1]
    real = wiring.identity_layer

    def regraded(*args: Any, **kwargs: Any) -> dict[str, dict[str, Any]]:
        out = real(*args, **kwargs)
        out.setdefault(last, {})[JUDGE_INSTRUMENT_KEY] = "moved"
        return out

    def refused(at: Session, rows: list[Sample]) -> dict[str, Any]:
        with pytest.raises(ConfigDriftError) as drift:
            resolve_resume(at, held_campaign, rows)
        return drift.value.details

    refused(replace(opened, bank=Bank.of(rows_30[:-1])), rows_30[:-1])
    refused(replace(opened, answer_terms=("an unlisted label",)), rows_30)
    with monkeypatch.context() as moved:
        moved.setattr(wiring, "identity_layer", regraded)
        assert refused(opened, rows_30)["identity_moved"] == [f"{last}.{JUDGE_INSTRUMENT_KEY}"], (
            "a resume under another grader than its cells were graded by ran, or named another leaf"
        )
    ran = BackendRevision(expected="r1", reported="r1", unread=None)
    declare_run_wiring(
        replace(opened, backend_revision=ran),
        effective_config(decl.declared.spec).optimization.budget,
    )
    bumped = replace(opened, backend_revision=ran.model_copy(update={"reported": "r2"}))
    assert refused(bumped, rows_30)["backend_revision_moved"], (
        "a resume on a backend that moved its revision under an unmoved origin ran"
    )


async def test_a_resume_past_a_moved_card_refuses_only_where_it_moved_the_laid_floor(
    world: World,
) -> None:
    # What the origin read of a card is the floor it laid: a card moving a leaf it never read
    # resumes; one moving the laid floor refuses, naming that leaf and no unmoved origin hash.
    root = await world.campaign(rounds=0)
    for card, floors_moved in (
        ({"context_length": 4096}, None),
        ({"supported_parameters": ["temperature"]}, ["llm_only.reasoning_effort"]),
    ):
        world.net.catalogue = [{"id": _MODELS[1], **card}]
        assert await refresh_model_capabilities() == 1, "no snapshot refreshed"
        if floors_moved is None:
            await world.resume(root.hop)
            continue
        with pytest.raises(ConfigDriftError) as refused:
            await world.resume(root.hop)
        details = refused.value.details
        assert (details["floors_moved"], details["stored_hash"] in str(refused.value)) == (
            floors_moved,
            details["stored_hash"] != details["current_hash"],
        ), f"{card}: the refusal named another leaf than the floor, or an unmoved origin as moved"


def test_a_moved_panel_is_banked_as_moved_while_the_measured_roster_stands(held: _Held) -> None:
    # Each launch restates what it resolved through run init's own door; the panel is the
    # workload's, as an owning connector reads it (no world connector owns an unpinned one).
    opened, campaign = held
    hop, client = campaign.root_hop, opened.backend_client
    measured, moved = (DbllmbenchPanel(questions=[{"id": q}]) for q in ("q1", "q2"))
    for panel in (measured, moved, measured):
        client.workload = replace(client.workload, experiment=panel)
        opened.record_resolved_run()
        resolved = opened.store.campaigns.read(hop, RESOLVED_RUN)
        assert resolved is not None
        assert resolved.experiment == measured.model_dump(mode="json"), (
            "a later launch's roster displaced the one every round measured"
        )
        assert resolved.moved_panel == (
            None if panel is measured else moved.model_dump(mode="json")
        ), "a launch on another panel than the measured one stood unreported, or never cleared"


class _Moved(NamedTuple):
    """A campaign whose dataset was re-pointed at another connector since its mint, and what the
    network was asked before any door refused it."""

    campaign: Campaign
    seat: Any
    spawning: InnerSpawnContext
    asked: tuple[int, int]


@pytest.fixture
def moved(built_stores: Stores, offline: Router, decl: _Declared, held: _Held) -> Iterator[_Moved]:
    """A resume runs on the connector its campaign was minted on: its dataset re-pointed since is
    refused, before any probes or binds a connector. A continuing inner seat is minted in the
    outer's sandbox, under the id it spawns at."""
    stores, held_campaign = built_stores, held.campaign
    seats = inner_cells("potter", dataset="decl")
    (inner_seat,) = seats.cells
    owner = held_campaign.root_hop
    spawning = InnerSpawnContext(
        stores=stores,
        inside=(owner,),
        enclosing=(),
        acting=(),
        cells=seats,
        definitions=seat_definitions(stores, seats),
        purpose=Optimize(),
        ruler=0,
    )
    sandboxed, inner_config = _opened(sandbox_store(stores, owner), "decl", decl.rows_30)
    plan = resolve_cycle_plan(sandboxed, inner_config, Optimize(), decl.rows_30)
    mint_now([plan], campaign_id=inner_campaign_id("decl", inner_seat, seats.own(inner_seat, {})))
    decl_definition = stores.tenant_datasets.dataset_dir("decl") / DEFINITION_FILE
    as_minted = decl_definition.read_text(encoding="utf-8")
    write_yaml(decl_definition, {**_DECL, "pipeline": {"connector": "n8n"}})
    asked = (len(offline.backend.asked), len(offline.harness.asked))
    yield _Moved(held_campaign, inner_seat, spawning, asked)
    decl_definition.write_text(as_minted, encoding="utf-8")


def _unprobed(offline: Router, moved: _Moved) -> None:
    assert (len(offline.backend.asked), len(offline.harness.asked)) == moved.asked, (
        "a door probed or bound a connector before it refused the moved one"
    )


def test_every_resume_door_refuses_a_campaign_whose_connector_moved(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    built_stores: Stores,
    offline: Router,
    moved: _Moved,
) -> None:
    # A row is a resume door and the code it serves.
    def terminal() -> object:
        with monkeypatch.context() as cli:
            resume = ["promptpotter", "--json", "resume", "--campaign", moved.campaign.campaign_id]
            cli.setattr(sys, "argv", resume)
            capsys.readouterr()
            with pytest.raises(SystemExit):
                cli_main.main()
        return json.loads(capsys.readouterr().out)["code"]

    def embedded() -> object:
        hop, nothing = moved.campaign.root_hop, Budget()
        with pytest.raises(CampaignRefusedError) as refused:
            asyncio.run(run_campaign(hop, stores=built_stores, budget=nothing, mode=RunMode()))
        return refused.value.code

    for door in (terminal, embedded):
        assert door() == PassRefusal.CONNECTOR_MOVED.value, (
            f"the {door.__name__} resume ran a campaign on a connector its dataset no longer names"
        )
        _unprobed(offline, moved)


def test_the_inner_door_refuses_a_continuing_seat_whose_connector_moved_as_the_cells_fault(
    tmp_path: Path, offline: Router, moved: _Moved
) -> None:
    # The inner door asks it of a continuing seat before its session opens: the cell's fault.
    pin = PinnedCell(cell=moved.seat, instrument="i").pin()
    with (
        scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
        scoped(book=spend_book(1000.0)),
        scoped(round=0),
        pytest.raises(CellUnscoreableError) as inner,
    ):
        asyncio.run(
            spawn.run_inner_cycle(
                InProcessWorkload(None, None, None, spawn=moved.spawning),
                Sample(id=0, query=moved.seat.id, ground_truth=None, source_pin=pin),
                {},
            )
        )
    refused_inner = inner.value.__cause__
    assert isinstance(refused_inner, CampaignRefusedError), "the inner door refused no campaign"
    assert refused_inner.refusal is PassRefusal.CONNECTOR_MOVED, (
        "the inner seat ran a campaign on a connector its dataset no longer names"
    )
    _unprobed(offline, moved)


def test_the_served_bench_offers_no_grade_on_a_moved_connector(
    built_stores: Stores, moved: _Moved
) -> None:
    # The served bench reads the one refusal its pass's admission raises.
    stores, held_campaign = built_stores, moved.campaign
    holder = stores.campaigns.live_cycle(held_campaign.root_hop)
    bench_config = cycle_config(
        stores, CampaignCycle(held_campaign, holder.cycle_id)
    ).config.model_copy(update={"scoring": {"per_sample": "label_match(predicted, ground_truth)"}})
    bench_read = cycle_bench(
        stores,
        CampaignCycle(held_campaign, holder.cycle_id),
        replace(
            resolved(stores, CampaignCycle(held_campaign, holder.cycle_id)).configured_as(
                bench_config
            ),
            verifier_graded=False,
        ),
    ).status
    assert (bench_read.can_run, bench_read.refusal) == (False, PassRefusal.CONNECTOR_MOVED), (
        "the served bench offers a grade on a connector its dataset no longer names"
    )


def test_a_sandboxed_mint_moves_no_account_label(built_stores: Stores, decl: _Declared) -> None:
    # An inner run reads the account's datasets and names none of its banks: the outer's mint does.
    stores = built_stores
    opened, rows_30, _, door, declared = decl
    mint_now(
        [resolve_cycle_plan(opened, effective_config(declared.spec), declared.purpose, rows_30)]
    )
    labelled = stores.tenant_datasets.labels()
    assert "decl" in labelled, "a campaign's mint named no bank"
    sandboxed = sandbox_store(stores, CycleHop(campaign_id="outer__000000", cycle_id="cycle_outer"))
    inner_rows = rows_30[:-1]
    inner, _ = _opened(sandboxed, "decl", inner_rows)
    inner_declared = declaration_of(inner, door, Optimize())
    inner_plan = resolve_cycle_plan(
        inner, effective_config(inner_declared.spec), inner_declared.purpose, inner_rows
    )
    assert inner_plan.declaration.spec.dataset_hash != labelled["decl"], (
        "the inner cut the same bank"
    )
    mint_now([inner_plan])
    assert stores.tenant_datasets.labels() == labelled, (
        "an inner mint moved the account's label off the bank its outer named"
    )


def test_a_steering_seed_is_its_forks_declared_delta_never_a_waiver_of_drift(
    steered: _Steered,
) -> None:
    # Never a waiver of the root's own drift: a fork the operator's door cut off a measured origin.
    stores, campaign = steered.stores, steered.root.campaign
    root = campaign.root_hop
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id)
    steering = CycleStart(pipeline_overlay={"llm_only": NodeCall(temperature=0.3)})
    cycle_id = cut_operator_fork(stores, asked, steering).take(stores)
    opened, _ = _opened(stores, campaign.dataset_name)
    at = CampaignCycle(campaign, cycle_id)
    bound = opened.bound(at)
    steered_fork = bind_resolution(bound, cycle_config(stores, at))
    steered_fork.record_resolved_run()
    rows = opened.bank.samples
    resolve_resume(steered_fork, campaign, rows)
    with pytest.raises(ConfigDriftError):
        resolve_resume(steered_fork, campaign, rows[:-1])


class _Launch(NamedTuple):
    """A launch whose wiring is declared and whose observers are not yet built."""

    stores: Stores
    opened: Any
    campaign: Campaign
    config: Any
    ledger: CycleEventLog
    root_dir: CycleDir

    def pause(self, key: str) -> str:
        address = {"campaign_id": self.opened.hop.campaign_id, "cycle_id": self.opened.hop.cycle_id}
        call = CommandCall(PauseCyclePayload(**address), key, door=Door.HOST)
        return asyncio.run(CommandDispatcher(self.stores).dispatch(call)).accepted.command_id

    def acked(self, command_id: str) -> str | None:
        return self.stores.commands.book().status(command_id)

    def let_go(self) -> bool:
        """Neither its ledger's index nor its cycle held."""
        return not LedgerIndex.of(self.ledger.path).pinned and not cycle_held(self.root_dir)


@pytest.fixture
def launch(built_stores: Stores, decl: _Declared, held: _Held) -> _Launch:
    opened, campaign = held
    root_dir = CycleDir(built_stores.campaigns.cycle_dir(campaign.root_hop))
    config = effective_config(decl.declared.spec)
    # The wiring a launch declares before its observers build.
    declare_run_wiring(opened, config.optimization.budget)
    return _Launch(built_stores, opened, campaign, config, CycleEventLog.open(root_dir), root_dir)


def test_a_pause_filed_while_a_launch_claims_or_folds_its_cycle_is_that_launchs_to_take(
    monkeypatch: pytest.MonkeyPatch, launch: _Launch
) -> None:
    # A pause filed while a live launch claims the cycle (bl1.B11), queued, or while the launch
    # folds its ledger (bl1.B10), is that launch's to take.
    stores, opened = launch.stores, launch.opened
    queue = JobRegistry(stores.jobs_dir, capacity=lambda _live: 0)
    (claiming,) = request_jobs(
        stores=stores, job_registry=queue, holder=CampaignLaunch("ds1"), hop=opened.hop
    )
    claimed = launch.pause("claimed")
    folding: list[str] = []
    voids = CampaignStore.void_inbox

    def void_after_a_pause(
        held: CampaignStore, hop: CycleHop, *, sparing: str | None = None
    ) -> None:
        folding.append(launch.pause("fold"))
        voids(held, hop, sparing=sparing)

    with monkeypatch.context() as filing:
        filing.setattr(CampaignStore, "void_inbox", void_after_a_pause)
        enter_cycle(opened)
    assert read_active_pointer(stores.base_dir) == opened.hop, (
        "a run held its cycle, and the latest launch names another"
    )
    assert [launch.acked(claimed), launch.acked(folding[0])] == ["accepted"] * 2, (
        "the launch voided a pause filed under its own claim or hold"
    )
    queue.cancel_queued(claiming.job_id)
    opened.span.release()


# One journey: each step's state is the next's input (the run's holders, then its stop and release).
def test_a_launchs_observers_hold_its_ledgers_projections_only_while_the_run_lives(
    launch: _Launch,
) -> None:
    # Another holder joins the very ones they hold; one that drained leaves neither its ledger's
    # index nor its cycle held once released.
    stores, opened, ledger_path = launch.stores, launch.opened, launch.ledger.path
    root = launch.campaign.root_hop
    enter_cycle(opened)
    with LedgerIndex.of(ledger_path).projecting() as joiner:
        fresh = DashboardCheckout(launch.root_dir)
        assert joiner.add(fresh) is not fresh, (
            "a second holder folded a dashboard beside the run's, each writing its own file"
        )
    # A store-door append during the run lands through the run's own `index.json` writer, at once.
    stores.campaigns.append(root, ArmActRecord(act=ArmAct.SKIP))
    manifest = CycleLayout(launch.root_dir).manifest
    stamped = json.loads(manifest.read_text())["intervened_at"]
    assert LedgerIndex.of(ledger_path).pinned and stamped is not None, (
        "a store-door append let go of the run's projections, or left its index.json stale"
    )
    # A pause filed between the stop's declaration and the drain dies at the release (B16): only a
    # producer that stops on a pause takes it, so none reads "answered" on a run that never paused.
    declare_run_stop(opened, RunEnd(StopReason.ROUNDS_BUDGET))
    late = launch.pause("late")
    # The drain, then the run's `finally`: draining alone keeps the cycle held.
    drain_cycle(opened)
    assert cycle_held(launch.root_dir), "a drain released the cycle it only drains"
    opened.span.release()
    assert launch.let_go(), "a released run kept its ledger's projections or its cycle"
    assert launch.acked(late) == "voided", "a release took a pause no producer stopped on"
    # Outside a run, the store door holds its one-shot only while its line lands.
    stores.campaigns.append(root, ArmActRecord(act=ArmAct.SKIP))
    assert not LedgerIndex.of(ledger_path).pinned, (
        "a store-door append pinned its ledger's index past its own line"
    )


def test_a_build_that_raises_past_its_projections_checkout_lets_go_of_them(
    monkeypatch: pytest.MonkeyPatch, launch: _Launch
) -> None:
    with monkeypatch.context() as broken, pytest.raises(OSError, match="no observers"):
        broken.setattr(CampaignStore, "void_inbox", Mock(side_effect=OSError("no observers")))
        enter_cycle(launch.opened)
    assert launch.let_go(), "a build that raised kept its ledger's projections or its cycle"


def test_a_run_whose_exit_unwound_on_an_error_drains_nothing_and_lets_go(
    monkeypatch: pytest.MonkeyPatch, launch: _Launch, offline: Router
) -> None:
    enter_cycle(launch.opened)
    # An exit on an error drains nothing: a drain's own fault would replace the error in flight.
    drained = Mock()
    monkeypatch.setattr(DashboardCheckout, "drain", drained)
    offline.rates = {}
    # A formula naming no scoring helper refuses inside the run, past its observers' build.
    unscored = launch.config.model_copy(update={"scoring": "no_such_helper(predicted)"})
    cycle = CycleConfig.laid(unscored, [])
    with pytest.raises(ScoringFormulaError):
        asyncio.run(
            run_optimization(
                bind_resolution(launch.opened, cycle),
                mode=RunMode(),
                budget=HeldBudget(
                    admitted=Budget(),
                    standing=Budget(),
                    job_id="",
                    step_rounds=None,
                    share=Budget(),
                ),
            )
        )
    assert launch.let_go(), "a run whose exit unwound kept its ledger's projections or its cycle"
    assert not drained.called, "a run that raised drained its dashboard on the way out"


def test_a_store_door_append_under_a_muted_scope_lands_nothing(
    built_stores: Stores, held: _Held
) -> None:
    # A `MutedLog` is the declared mute of a probe render: the door answers it unopened.
    hop = held.campaign.root_hop
    ledger = built_stores.campaigns.ledger(hop)
    before = ledger.read_bytes()
    with scoped(ledger=MutedLog()):
        landed = built_stores.campaigns.append(hop, ArmActRecord(act=ArmAct.SKIP))
    assert landed is None and ledger.read_bytes() == before, (
        "a muted scope let a store-door append land on its cycle's ledger"
    )


def test_a_scope_ledger_of_none_is_unbound_and_refuses_a_record() -> None:
    # `None` alone means nobody bound a ledger (KERN): a record there would reach no file.
    with scoped(ledger=None), pytest.raises(RuntimeError, match="no cycle ledger is bound"):
        append_record(ArmActRecord(act=ArmAct.SKIP))


def test_a_store_door_append_on_the_scopes_own_cycle_lands_through_its_handle(
    steered: _Steered,
) -> None:
    # A second handle on one file is a second appender; another cycle's append opens its own.
    stores, hop, other = steered.stores, steered.root.hop, steered.fork.hop
    lent: list[CycleRecord] = []

    class _Lent(CycleEventLog):
        def append(self, *records: CycleRecord) -> int:
            lent.extend(records)
            return super().append(*records)

    with scoped(ledger=_Lent(stores.campaigns.ledger(hop))):
        stores.campaigns.append(other, ArmActRecord(act=ArmAct.SKIP))
        assert not lent and ArmAct.SKIP in stores.campaigns.ledger(other).read_text(), (
            "an append on another cycle landed through the scope's handle"
        )
        stores.campaigns.append(hop, ArmActRecord(act=ArmAct.SKIP))
    assert [type(record) for record in lent] == [ArmActRecord], (
        "an append on the scope's own cycle opened a second handle on its ledger"
    )


def test_a_stop_declared_inside_its_run_scope_reaches_dashboard_json(
    built_stores: Stores, decl: _Declared, held: _Held
) -> None:
    # The scope lends the door its handle, and the door's own hold still checks the dashboard out.
    stores = built_stores
    opened, held_campaign = held
    hop = held_campaign.root_hop
    launched = effective_config(decl.declared.spec)
    declare_run_wiring(opened, launched.optimization.budget)
    root_dir = CycleDir(stores.campaigns.cycle_dir(hop))
    with scoped(ledger=CycleEventLog.open(root_dir)):
        stores.campaigns.declare_stop(hop, RunPhaseRecord.stop(StopReason.ROUNDS_BUDGET))
    dashboard = json.loads(CycleLayout(root_dir).dashboard.read_text())
    assert dashboard["declared_phase"] == RunPhase.TERMINAL, (
        "a stop declared inside its run scope left dashboard.json without it"
    )


def test_an_arm_landing_in_the_unfiled_round_moves_the_round_reads_validator(
    built_stores: Stores, decl: _Declared, held: _Held
) -> None:
    # The round read 304s on the leaf store's version: an arm it missed would stay missing, unsaid.
    stores = built_stores
    opened, held_campaign = held
    hop = held_campaign.root_hop
    launched = effective_config(decl.declared.spec)
    declare_run_wiring(opened, launched.optimization.budget)
    stood = entries_version([stores])
    arm_walk(CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop))), [], individual="c0")
    assert entries_version([stores]) != stood, (
        "an arm landed in the unfiled round and its read's validator stood: a 304 hides the arm"
    )
    served = served_round(stores, hop, 0, moment=None)
    assert served is not None and served.unfiled, "the round in flight was not served unfiled"
    assert [arm.reading.arm.key for arm in served.candidates] == ["c0"], (
        "the round read missed the arm its validator moved on"
    )


def test_a_verb_refuses_a_scope_it_would_not_land_on_before_it_opens_its_cycle(
    built_stores: Stores, held: _Held
) -> None:
    # A scope bound on another ledger would take the verb's lines, and a muted one sends nothing.
    stores = built_stores
    hop = CycleHop(campaign_id=held.campaign.campaign_id, cycle_id="cycle_unopened")
    elsewhere = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held.campaign.root_hop)))
    for bound in (elsewhere, MutedLog()):
        with (
            scoped(ledger=bound),
            pytest.raises(RuntimeError),
            verb_ledger(stores, hop),
        ):
            pass
    assert not stores.campaigns.cycle_dir(hop).exists(), "a refused verb opened its cycle"


def test_a_stopped_runs_stop_record_counts_its_priceless_cells_and_its_set_aside(
    built_stores: Stores, decl: _Declared, held: _Held
) -> None:
    # The stop record's lines read the count the book stopped on, never the bills alone. A pause
    # grades no selection, so its record lands with the set-aside held (`entry.py::_run_line`);
    # the caps bind the campaign, so a sibling cycle's priceless cell counts against them, while
    # the stopping cycle's own line reads its book alone.
    stores = built_stores
    opened, held_campaign = held
    launched = effective_config(decl.declared.spec)
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held_campaign.root_hop)))
    sibling = CycleHop(campaign_id=held_campaign.campaign_id, cycle_id="cycle_sibling")
    stores.campaigns.mint_cycle(sibling)
    declare_run_wiring(opened, launched.optimization.budget)
    enter_cycle(opened)
    with scoped(account=stores):
        book = spend_book(1.0, metered_on=ledger.path)
    hold_on(stores, opened.hop, book.hold_id, Budget())
    bound = Budget(usd=0.25, tokens=0)
    priceless = CallPrice(
        kind="backend", model=None, provider=None, cost_usd=None, rate_priced_usd=None
    )
    for cell, parent, on in (
        ("priceless-cell", book.hold_id, ledger.path),
        ("sibling-cell", None, stores.campaigns.ledger(sibling)),
    ):
        booked(
            stores.charges,
            Hold(
                hold_id=cell,
                parent=parent,
                key_source="host",
                bound=bound,
                resource="backend",
                node="cell",
                ledger=stores.charges.held_on(on),
            ),
            Bill(hold_id=cell, key_source="host", price=priceless, tokens=0),
        )
    book.set_aside(0.125, 0, paid_by="host")
    with scoped(book=book):
        declare_run_stop(opened, RunEnd(StopReason.PAUSED, cause=PauseCause.INTERRUPT))
    drain_cycle(opened)
    opened.span.release()
    stop = stores.campaigns.last(opened.hop, RunPhaseRecord)
    assert stop is not None and stop.spend is not None, "vacuous — no stop record landed"
    counted = book.count()
    assert counted.unreported.usd_amount and counted.set_aside.usd_amount, "vacuous — nothing held"
    spent = stop.spend
    assert (
        spent.campaign.unreported.usd_amount,
        spent.campaign.set_aside,
        spent.cycle.unreported,
    ) == (
        counted.unreported.usd_amount + bound.usd_amount,
        counted.set_aside,
        counted.unreported,
    ), (
        "the stop record's campaign count dropped a priceless cell, its sibling's or the set-aside its "
        "book stopped on, or the cycle's count took the sibling's"
    )
    cycle_line = stop.spend.meter_lines()[0]
    assert usd_text(counted.counted.usd_amount) in cycle_line, (
        f"the stop record's cycle line set the bills alone against its share: {cycle_line}"
    )


def test_a_cancel_during_a_rebase_cut_waits_the_cut_out_and_stays_owed() -> None:
    # The cut mints off the loop: a cancel that let it run on would mint a child no stop names.
    async def cancelled_mid_cut() -> tuple[str, asyncio.CancelledError | None]:
        cutting = threading.Event()

        def cut() -> str:
            cutting.wait()
            return "child"

        task = asyncio.ensure_future(completing(asyncio.to_thread(cut)))
        await asyncio.sleep(0)
        task.cancel()
        await asyncio.sleep(0)
        cutting.set()
        return await task

    child, owed = asyncio.run(cancelled_mid_cut())
    assert child == "child" and isinstance(owed, asyncio.CancelledError)


def test_a_pause_admitted_as_its_run_releases_never_reaches_the_next_run(
    built_stores: Stores, decl: _Declared, held: _Held
) -> None:
    # One journey: the pause run R0 admitted lands its accept after R1 took the cycle, and only
    # R0's job releasing ends it for its filer.
    stores = built_stores
    opened, held_campaign = held
    launched = effective_config(decl.declared.spec)
    CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held_campaign.root_hop)))
    declare_run_wiring(opened, launched.optimization.budget)
    queue = JobRegistry(stores.jobs_dir, capacity=lambda _live: 0)
    address = {"campaign_id": opened.hop.campaign_id, "cycle_id": opened.hop.cycle_id}

    def launch() -> str:
        (job,) = request_jobs(
            stores=stores, job_registry=queue, holder=CampaignLaunch("ds1"), hop=opened.hop
        )
        enter_cycle(opened)
        return job.job_id

    def pause(key: str) -> Opened[object, Any]:
        call = CommandCall(PauseCyclePayload(**address), key, door=Door.HOST)
        return asyncio.run(CommandDispatcher(stores).open(call))

    first = launch()
    late = pause("late")
    declare_run_stop(opened, RunEnd(StopReason.ROUNDS_BUDGET))
    drain_cycle(opened)
    opened.span.release()
    launch()
    r1 = opened.span.hold
    assert r1 is not None
    asyncio.run(late.act)
    command = late.accepted.command_id
    assert not r1.control.pause_requested(), "a run took a pause admitted against another hold"
    queue.cancel_queued(first)
    assert stores.commands.book().status(command) == "voided", (
        "a pause whose hold released untaken reads as standing for a run forever"
    )
    own = pause("own")
    asyncio.run(own.act)
    assert r1.control.pause_requested(), "a run missed a pause admitted against its own hold"
    r1.release()


def test_a_projection_that_cannot_write_is_one_stale_file_warning(tmp_path: Path) -> None:
    # Never a raise into the appends whose lines landed, and nothing it raised is held for a later
    # append.
    class _Unwritable(Projection):
        derives = "unwritable.json"

        def _handle_round_warning(self, record: RoundWarningRecord) -> None:  # noqa: ARG002 -- routed by its annotation
            raise OSError("disk full")

    faulty = laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / "faulty")
    with LedgerIndex.of(faulty.path).projecting() as held:
        held.add(_Unwritable())
        offsets = [
            faulty.append(RoundWarningRecord(kind="layer_parse_failure", message=str(n)))
            for n in range(2)
        ]
    kinds = [
        record.kind for record in ledger_records(faulty) if isinstance(record, RoundWarningRecord)
    ]
    assert offsets == [0, 2] and kinds.count("derived_file_stale") == 1 and len(kinds) == 3, (
        "a projection's write fault unwound a landed append, or went unreported, or stormed"
    )


def _folded(nodes: dict[str, Any], schema: PipelineSchema) -> dict[str, dict[str, Any]]:
    return ParamLayers(schema=schema, evolved=nodes).fold()[0].laid_nodes


def test_answering_in_text_sends_no_contract_to_answer_into() -> None:
    definition = read_dataset_definition(_install("justlogic/d234"))
    d234 = None if definition is None else definition.pipeline
    assert d234 is not None
    # TermNorm serves its prompt's fields and no slot: its node template declares the slot.
    served_llm = {"type": "llm", "prompt_info": {"fields": list(PROMPT_INFO.fields)}}
    text_pipeline = ServedPipeline(
        CONNECTORS.get("termnorm"), None, {"nodes": {"llm_only": served_llm}}, frozenset()
    ).over(d234)
    text_schema = parse_pipeline_response(text_pipeline)
    base = {n.name: n.current_config.laid_keys() for n in text_schema.declared_nodes}
    assert {"output_schema", "answer_fields"} <= base["llm_only"].keys(), (
        "the instrument declares no contract — the rest proves nothing"
    )
    assert _folded(base, text_schema) == base, "an unmoved point must hash as it always did"
    chose_text = copy.deepcopy(base)
    chose_text["llm_only"][SCHEMA_TOGGLE_PARAM] = ANSWER_AS_TEXT
    chose_text["llm_only"][description_key("answer")] = "IGNORED"
    folded = _folded(chose_text, text_schema)["llm_only"]
    assert not {"output_schema", "answer_fields", description_key("answer")} & folded.keys(), (
        "a point answering in text still carries the contract it left"
    )
    assert (
        resolved_output_schemas(text_schema, PipelineParams().with_nodes(base))["llm_only"]
        is not None
    ), "a point answering in the contract was sent none"
    text_point = {**base, "llm_only": {**base["llm_only"], SCHEMA_TOGGLE_PARAM: ANSWER_AS_TEXT}}
    assert (
        resolved_output_schemas(text_schema, PipelineParams().with_nodes(text_point))["llm_only"]
        is None
    ), "a point answering in TEXT was sent a contract to answer INTO"
    joint_pipeline = copy.deepcopy(text_pipeline)
    joint_pipeline["nodes"]["llm_only"]["config"]["answer_fields"] = ["reasoning", "answer"]
    joint_schema = parse_pipeline_response(joint_pipeline)
    joint_node = joint_schema.get_node("llm_only")
    assert joint_node is not None
    assert joint_schema.param_options(joint_node, SCHEMA_TOGGLE_PARAM) == [ANSWER_AS_JSON], (
        "a node graded on several slots was offered prose, where every field misses"
    )


def test_whatever_the_carrier_builds_reads_back_in_laid_order_and_is_one_call() -> None:
    # One door: each node's keys in laid order; the laid order is the wire's, never the identity.
    as_laid: dict[str, object] = {"prompt": "p", "temperature": 0.2, "model": "m"}
    for built in (
        PipelineParams().with_nodes({"solve": as_laid}).with_steps(["solve"]),
        PipelineParams.model_validate({"steps": ["solve"], "solve": as_laid}),
    ):
        assert PipelineParams.model_validate(built.dump()).dump() == built.dump()
        assert [list(cfg) for cfg in built.laid_nodes.values()] == [list(as_laid)], (
            "the wire sent a node's keys out of their laid order"
        )
    # The laid order is the wire's, never the call's identity: one call laid in two orders is one.
    relaid = dict(reversed(as_laid.items()))
    assert (NodeCall.model_validate(relaid), PipelineParams.model_validate({"solve": relaid})) == (
        NodeCall.model_validate(as_laid),
        PipelineParams.model_validate({"solve": as_laid}),
    ), "two calls with the same keys compared unequal for their laid order"


def test_call_equality_reads_the_fields_alone_however_a_call_was_built() -> None:
    # A copy validates nothing.
    seeded_call = NodeCall.model_validate({"model": "m", "seed": 3})
    for one_call in (
        NodeCall.model_validate({"model": "m"}).model_copy(update={"seed": 3}),
        NodeCall(model="m", seed=3),
        NodeCall.model_validate({"seed": 3, "model": "m"}),
    ):
        assert one_call == seeded_call and one_call.model_copy(update={"seed": 4}) != seeded_call, (
            "two calls with the same fields compared unequal, or a moved field compared equal"
        )
    nulled = PipelineParams.model_validate({"solve": {"model": "m", "seed": None}})
    assert (
        nulled.laid_nodes == PipelineParams.model_validate({"solve": {"model": "m"}}).laid_nodes
    ), "a call laid `seed: null` hashed apart from one laid without it"


def test_no_door_builds_a_mistyped_call_or_a_node_named_for_a_carrier_field() -> None:
    as_laid: dict[str, object] = {"prompt": "p", "temperature": 0.2, "model": "m"}
    for build in (PipelineParams.model_validate, PipelineParams().with_nodes):
        with pytest.raises(ValidationError):
            build({"solve": {"max_tokens": 1024.0}})
    with pytest.raises(ValidationError):
        pipeline_schema(nodes=[PipelineNode(name="steps", tunes_llm=False)])
    # No door builds a node named for a carrier field, the keyword `nodes=` included.
    reserving: tuple[Callable[[], PipelineParams], ...] = (
        lambda: PipelineParams(nodes={"solve": NodeCall.model_validate(as_laid)}),
        lambda: PipelineParams().with_nodes({"nodes": as_laid}),
        lambda: PipelineParams().with_nodes({"steps": as_laid}),
        lambda: PipelineParams.model_validate({"nodes": as_laid}),
    )
    for build_reserved in reserving:
        with pytest.raises(ValidationError):
            build_reserved()


def test_a_nested_fields_description_folds_into_the_contract_it_names() -> None:
    amount_items: dict[str, Any] = {"type": "object", "properties": {"amount": {"type": "string"}}}
    invoice = {"lines": {"type": "array", "items": amount_items}, "total": {"type": "number"}}
    nested = pipeline_schema(
        [
            PipelineNode(
                name="llm_only",
                kind=NodeKind.LLM,
                current_config=NodeCall.model_validate(
                    {"model": "m", "output_schema": {"type": "object", "properties": invoice}}
                ),
                tunes_llm=False,
            )
        ]
    )
    amount = description_key("lines.amount")
    declared = cast(Any, nested.get_node("llm_only")).current_config.laid_keys()
    pp = _folded({"llm_only": {**declared, amount: "Net, in CHF."}}, nested)
    line = pp["llm_only"]["output_schema"]["properties"]["lines"]["items"]["properties"]["amount"]
    assert line["description"] == "Net, in CHF." and amount not in pp["llm_only"], (
        "a nested field's description did not fold into the contract it names"
    )
    assert "description" not in amount_items["properties"]["amount"], (
        "the fold mutated the declared schema it read: the parent individual still holds it"
    )


class _Outer(NamedTuple):
    """The L4 outer's panel as a checkout resolves it, and the pipeline schema it is served."""

    stores: Stores
    dataset: Any
    panel: dict[str, Any]
    schema: Any


@pytest.fixture
def outer() -> _Outer:
    # A checkout resolves its research tier with no setting; a seat no committed tier holds is the
    # account's: a panel the account cannot resolve refuses at init, naming the seat.
    stores = build_stores(default_identity(), root=fact_root())
    dataset = resolve_dataset(stores, "promptpotter-self/run")
    declared_panel = read_dataset_definition(dataset)
    assert declared_panel is not None and declared_panel.panel is not None, "guard"
    for seated in InnerTasks.model_validate(declared_panel.panel).datasets:
        try:
            resolve_dataset(stores, seated)
        except DatasetAccessError:
            write_yaml(
                stores.tenant_datasets.dataset_dir(seated) / DEFINITION_FILE,
                {
                    "pipeline": {"connector": "termnorm"},
                    "campaign": {"optimization": {"degradation_threshold": 0.4}},
                },
            )
    definition = runnable_definition(dataset)
    served = served_pipeline(
        stores,
        definition.owner,
        endpoint=definition.endpoint,
        experiment=experiment_outside_run(stores, definition),
    )
    schema = parse_pipeline_response(asyncio.run(served).over(definition.pipeline))
    return _Outer(stores, dataset, declared_panel.panel, schema)


def test_a_checkout_resolves_the_l4_panel_from_its_research_tier_and_refuses_an_unheld_seat(
    outer: _Outer,
) -> None:
    assert (outer.dataset.tier, outer.dataset.tier_root) == ("research", _RESEARCH), (
        "a checkout did not resolve the L4 panel from its own research tier"
    )
    unheld = "unheld/seed-0"
    unheld_seat = {"kind": "seat", "id": unheld, "inner_dataset": "unheld", "run_seed": 0}
    with pytest.raises(PayloadInvalidError):
        InnerTasks.model_validate({**outer.panel, "tasks": [unheld_seat]}).resolve_cells(
            outer.stores
        )


def test_an_invented_or_mistyped_param_is_refused_by_the_schema_that_declares_none(
    outer: _Outer,
) -> None:
    for overlay, reasons in (
        ({"l1_generate": {"invented_knob": 1}}, [("l1_generate.invented_knob", "unknown_param")]),
        ({"l1_critique": {"layout": "hdr"}}, [("l1_critique.layout", "type_mismatch")]),
        ({"l1_critique": {"layout": {"instruction": ["plan"]}}}, []),
    ):
        judged = overlay_failures(overlay, outer.schema, running=PipelineParams())
        assert [(f.axis, f.reason) for f in judged] == reasons, (
            f"{overlay}: admitted a param the schema does not declare, or off its declared type"
        )


def _graded(outer_schema: Any) -> Any:
    """The outer's schema with one more tuned LLM node, `grade`."""
    grade = PipelineNode(
        name="grade",
        kind=NodeKind.LLM,
        current_config=NodeCall(model="m"),
        prompt_info=PROMPT_INFO,
        tunes_llm=True,
    )
    return pipeline_schema([*outer_schema.declared_nodes, grade])


def test_an_individual_a_variation_wrote_an_invented_knob_on_is_refused_and_a_wipe_is_a_move(
    outer: _Outer,
) -> None:
    graded = _graded(outer.schema)
    # On the outer's origin: each inner node's served start, where its slots stand.
    parent = OptSearchPoint.derive(
        [resolve_origin_opt_search_point(pipeline_params=PipelineParams(), schema=graded)],
        schema=graded,
        variation=_L1,
        changes={
            Locus("grade", "persona"): "You grade.",
            Locus("grade", "instruction"): "Answer {{combined_text}}.",
        },
    )
    wiped = OptSearchPoint.derive(
        [parent], schema=graded, variation=_L1, changes={Locus("grade", "persona"): ""}
    )
    assert wiped.lineage.variations[0].loci == ["grade.persona"], (
        "a deletion is a move like any other: an emptied field is a locus the variation wrote"
    )
    assert wiped.lineage.parent_ids == [parent.id], "a wiped field lost its parent"
    refusals = admission_failures(wiped, {"l1_generate": {"invented_knob": 1}}, graded, carried=[])
    assert [f.axis for f in refusals] == ["l1_generate.invented_knob"], (
        "an invented knob was admitted"
    )


def test_a_childs_delta_is_every_locus_it_moved_over_its_parent_each_at_its_empty_value() -> None:
    def point(fields: dict[str, str], shots: list[str], config: dict[str, Any]) -> OptSearchPoint:
        prompts = {"solve": NodePrompt(fields=fields, shots=shots)}
        return OptSearchPoint(prompts=prompts, pipeline_params=PipelineParams().with_nodes(config))

    parent = point({"persona": "P", "instruction": "I"}, ["s1"], {"solve": {"temperature": 0.0}})
    child = point({"instruction": "J"}, [], {"solve": {"max_tokens": 9}})
    delta = candidate_delta(child, parent)
    assert delta.moved == {
        Locus("solve", "persona"): "",
        Locus("solve", "instruction"): "J",
        Locus("solve", "shots"): (),
        Locus("solve", "temperature"): None,
        Locus("solve", "max_tokens"): 9,
    }, "a locus the child moved was missed, or an emptied one not at its empty value"
    assert (delta.prompt, delta.shots) == (
        {Locus("solve", "persona"): "", Locus("solve", "instruction"): "J"},
        {"solve": ()},
    ), "a prompt locus was read as config, or config as a prompt"
    assert set(delta.params) == {Locus("solve", "temperature"), Locus("solve", "max_tokens")}
    assert not candidate_delta(parent, parent), "a clone moved a locus"
    assert delta.signature() == candidate_delta(child, parent).signature()


def test_each_carrier_writes_its_own_kind_and_a_write_off_it_is_refused_on_the_child(
    outer: _Outer,
) -> None:
    # A prompt locus the node does not declare, a config key aimed at a prompt field, and a node the
    # pipeline lacks are all refused on the child.
    _, config, carried = carried_writes(
        _graded(outer.schema),
        writer="llm",
        prompt_loci={
            Locus("grade", "invented_field"): "x",
            Locus("grade", "persona"): "You grade strictly.",
            Locus("ghost", "persona"): "x",
        },
        overlay={"grade": {"instruction": "Answer."}},
        demo=(),
    )
    assert sorted(str(f.axis) for f in carried) == [
        "ghost",
        "grade.instruction",
        "grade.invented_field",
    ], "a write off its declared carrier reached the child"
    assert config == {}, "a prompt field rode the config overlay"


def _two_prompt_nodes() -> PipelineSchema:
    return pipeline_schema(
        [
            PipelineNode(name="draft", kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True),
            PipelineNode(
                name="review",
                kind=NodeKind.LLM,
                prompt_info=NodePromptInfo(
                    fields=("instruction", "rubric"), rewrite_field="instruction"
                ),
                tunes_llm=True,
            ),
        ]
    )


def test_l1s_wire_offers_the_roster_the_second_prompt_node_declares() -> None:
    # A SECOND prompt node, on a roster of its own, is written as the first is.
    two = _two_prompt_nodes()
    wire = build_l1_response_schema(two, field_names={}, length_budget=800)
    edits = wire["properties"]["variants"]["items"]["properties"]["edits"]
    offered = {at for at in edits["items"]["properties"]["at"]["enum"] if at.startswith("review.")}
    assert offered == {"review.instruction", "review.rubric"}, (
        "L1 was offered another roster than the second prompt node declares"
    )


def test_a_layout_laid_back_from_its_carried_edit_is_itself_on_every_node() -> None:
    # 9,000 random move-edits, each on the last one's layout: the form every overlay, steer and
    # lever carries (`NodeLayoutSpec.edit`), resolved on the floor, is that layout again.
    rng = random.Random(14)
    for node, spec in NODE_LAYOUTS.items():
        layout, panels = spec.floor, sorted(spec.possible)
        for _ in range(9000 // len(NODE_LAYOUTS)):
            moves: dict[str, list[str]] = {}
            for panel in rng.sample(panels, rng.randint(1, 4)):
                moves.setdefault(rng.choice(spec.regions), []).append(panel)
            laid, _ = edit_layout(moves, spec, base=layout)
            assert laid is not None, f"{node}: a move-edit {moves} was refused"
            back = resolve_layout_override(node, spec.edit(laid))
            assert back == (laid, []), f"{node}: {moves} on {layout} laid back as {back}"
            layout = laid


def test_a_nested_lever_is_offered_only_on_a_node_the_wire_can_graft_it_on() -> None:
    # The catalogue, the critique's axes and the wire all ask `offers_param`; the wire grafts a
    # layout or a rename only on a `NODE_LAYOUTS` node, so a non-potter target is offered neither.
    for name in ("solve", "l1_generate"):
        node = PipelineNode(name=name, kind=NodeKind.LLM, tunes_llm=True)
        schema = pipeline_schema([node])
        for param, unlocked in (
            ("layout", False),
            (SCHEMA_RENAME_PARAM, False),
            (SCHEMA_RENAME_PARAM, True),
        ):
            offered = offers_param(schema, node, param, schema_field_rename=unlocked)
            grafts = name in NODE_LAYOUTS and (param == "layout" or unlocked)
            assert offered == grafts, f"{name}.{param} (unlocked={unlocked}) offered={offered}"


def test_a_member_knowing_one_prompt_is_refused_pre_spend_on_a_chain_of_two() -> None:
    two = _two_prompt_nodes()
    gepa = select_optimizer(bench_choice("gepa"), fact_root())
    capo = select_optimizer(bench_choice("capo"), fact_root())
    assert unfit_pipeline(capo, two, "termnorm") is not None, (
        "a member rewriting the one prompt node was admitted on a chain of two"
    )
    assert unfit_pipeline(gepa, two, "termnorm") is None, "GEPA was refused a chain it can walk"


def test_only_a_held_prompt_field_withdraws_it_from_l1() -> None:
    # The shipped defaults' config-axis narrowing leaves every prompt field to L1; only
    # `prompt_fields_held` withdraws one, and a surface with nothing open is refused pre-spend.
    two = _two_prompt_nodes()
    gepa = select_optimizer(bench_choice("gepa"), fact_root())
    axes_only = two.narrow(
        {
            "review": NodeSearchNarrowing(
                param_keys=["temperature", "max_tokens", "reasoning_effort"]
            )
        }
    )
    axes_review = axes_only.get_node("review")
    assert axes_review is not None and axes_review.open_prompt_fields == [
        "instruction",
        "rubric",
    ], "a config-axis narrowing withdrew a prompt field from L1"
    one_held = two.narrow({"review": NodeSearchNarrowing(prompt_fields_held=["rubric"])})
    review = one_held.get_node("review")
    assert review is not None and review.open_prompt_fields == ["instruction"], (
        "a held prompt field withdrew another than itself"
    )
    # The child door refuses an optimizer's child the held field; the operator who held it writes it.
    both = {Locus("review", "rubric"): "x", Locus("review", "instruction"): "y"}
    held_writes, _, held_refusals = carried_writes(
        one_held, writer="llm", prompt_loci=both, overlay={}, demo=()
    )
    assert list(held_writes) == [Locus("review", "instruction")], "a held field was written"
    assert [(f.axis, f.reason) for f in held_refusals] == [("review.rubric", "forbidden_axis")], (
        "a held field's write carried no refusal"
    )
    authored, _, authored_refusals = carried_writes(
        one_held, writer="operator", prompt_loci=both, overlay={}, demo=()
    )
    assert (list(authored), authored_refusals) == (list(both), []), (
        "the operator's own arm was refused the field they held"
    )
    # An operator's arm (`round.py::author_arm`) still writes nothing off the roster.
    stray = {Locus("review", "persona"): "x", Locus("ghost", "rubric"): "x"}
    _, _, off_roster = carried_writes(
        one_held, writer="operator", prompt_loci=stray, overlay={}, demo=()
    )
    assert sorted(str(f.axis) for f in off_roster) == ["ghost", "review.persona"], (
        "an operator's arm writing off the roster was measured"
    )
    all_held = two.narrow(
        {
            n.name: NodeSearchNarrowing(param_keys=[], prompt_fields_held=list(n.prompt_fields))
            for n in two.declared_nodes
        }
    )
    assert unfit_pipeline(gepa, all_held, "termnorm") is not None, (
        "a campaign leaving its optimizer nothing to edit was admitted"
    )


def test_a_whole_prompt_rewrite_lands_in_the_slot_the_node_declares() -> None:
    two = _two_prompt_nodes()
    gepa = select_optimizer(bench_choice("gepa"), fact_root())
    rubric_only = pipeline_schema(
        [
            PipelineNode(
                name="review",
                kind=NodeKind.LLM,
                prompt_info=NodePromptInfo(fields=("rubric",)),
                tunes_llm=True,
            )
        ]
    )
    # A whole-prompt rewrite lands in the slot the node declares: none, or a held one, refuses.
    unslotted = unfit_pipeline(gepa, rubric_only, "termnorm")
    assert unslotted is not None, "a peer was admitted on a node declaring no slot"
    slot_held = two.narrow({"review": NodeSearchNarrowing(prompt_fields_held=["instruction"])})
    assert unfit_pipeline(gepa, slot_held, "termnorm") is not None, (
        "a peer was admitted to rewrite a slot its campaign holds"
    )
    with pytest.raises(ValidationError):
        NodePromptInfo(fields=("rubric",), rewrite_field="instruction")


def test_a_members_panel_lays_over_its_familys_key_by_key_at_every_depth(tmp_path: Path) -> None:
    family = {
        "inner_campaign": {"optimization": {"budget": {"rounds": 4}, "seed": 7}},
        "tasks": [1],
    }
    (tmp_path / "fam" / "m").mkdir(parents=True)
    (tmp_path / "fam" / "family.yaml").write_text(
        json.dumps({"pipeline": {"connector": "promptpotter"}, "panel": family})
    )
    member = {"inner_campaign": {"optimization": {"budget": {"rounds": 2}}}, "tasks": [2]}
    (tmp_path / "fam" / "m" / "dataset.yaml").write_text(json.dumps({"panel": member}))
    read = read_dataset_definition(
        ResolvedDataset("fam/m", tmp_path / "fam" / "m", "research", tmp_path)
    )
    assert read is not None and read.panel == {
        "inner_campaign": {"optimization": {"budget": {"rounds": 2}, "seed": 7}},
        "tasks": [2],
    }, "a member naming one nested key dropped the family's keys beside it"


_EXPORTED_ROWS = [
    {"query": "Café au lait?", "label": "Getränk"},
    {"query": "Smørrebrød", "label": "Essen"},
]


def _split_bank() -> tuple[list[Sample], DatasetSplit, BankPartition]:
    bank = samples(60, "TRUE", query="claim ")
    split = DatasetSplit(bench=12, demo=6, tolerance=0)
    return bank, split, partition_bank(bank, split, seed=0)


def _recut_banks(stores: Stores) -> tuple[list[Sample], Bank, Bank]:
    # An L4 cell's bank, its held-out rows bench-only copies, and that bank re-cut: both held.
    bank, _, _ = _split_bank()
    l4_bank = [*bank[:30], *(s.model_copy(update={"held_out": True}) for s in bank[30:50])]
    drawn_bank = Bank.of(l4_bank)
    recut = Bank.of([*l4_bank[:40], l4_bank[40].model_copy(update={"query": "x"})])
    for held_bank in (drawn_bank, recut):
        stores.tenant_datasets.put_bank(held_bank)
    return l4_bank, drawn_bank, recut


async def test_an_exported_table_reads_to_the_labels_it_holds() -> None:
    # A mis-decoded label grades every cell against text the person never wrote, with no error.
    for filename, blob in (
        (
            "excel.csv",
            "query;label\r\nCafé au lait?;Getränk\r\nSmørrebrød;Essen\r\n".encode("cp1252"),
        ),
        (
            "unicode.txt",
            "query\tlabel\nCafé au lait?\tGetränk\nSmørrebrød\tEssen\n".encode("utf-16"),
        ),
        (
            "bare.txt",
            "query\tlabel\nCafé au lait?\tGetränk\nSmørrebrød\tEssen\n".encode("utf-16-le"),
        ),
        ("bom.csv", "query,label\nCafé au lait?,Getränk\nSmørrebrød,Essen\n".encode("utf-8-sig")),
        (
            "lines.json",
            "\n".join(json.dumps(r, ensure_ascii=False) for r in _EXPORTED_ROWS).encode(),
        ),
    ):
        table = await read_tabular(blob, filename)
        assert (table.headers, list(table.rows)) == (("query", "label"), _EXPORTED_ROWS), (
            f"{filename}: an exported table read to labels it does not hold"
        )


async def test_an_opendocument_repeat_count_is_the_files_claim() -> None:
    # Blanks keep their columns, tails stay unexpanded, and a valued repeat stops at the cap
    # instead of allocating what it declares.
    def ods(*rows: str) -> bytes:
        ns = " ".join(
            f'xmlns:{p}="urn:oasis:names:tc:opendocument:xmlns:{p}:1.0"'
            for p in ("office", "table", "text")
        )
        body = f"<table:table>{''.join(rows)}</table:table>"
        content = f"<office:document-content {ns}>{body}</office:document-content>"
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as zf:
            zf.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
            zf.writestr("content.xml", content)
        return out.getvalue()

    def row(*cells: str, repeat: int = 1) -> str:
        tag = f'table:table-row table:number-rows-repeated="{repeat}"'
        return f"<{tag}>{''.join(cells)}</table:table-row>"

    def cell(value: str, repeat: int = 1) -> str:
        tag = f'table:table-cell table:number-columns-repeated="{repeat}"'
        return f"<{tag}>{f'<text:p>{value}</text:p>' if value else ''}</table:table-cell>"

    tail = cell("", 16_384)
    sheet = ods(
        row(cell("query"), cell("", 2), cell("label"), tail),
        row(cell("Café"), cell("", 2), cell("Getränk", 1_000_000_000), tail),
        row(tail, repeat=1_048_000),
    )
    assert (await read_tabular(sheet, "s.ods")).rows == (
        {"query": "Café", "column_2": "", "column_3": "", "label": "Getränk"},
    ), "an OpenDocument repeat shifted a column or expanded a blank tail"
    for refused in (
        ods(row(cell("query"), cell("label", 1_000_000_000)), row(cell("x", 1_000_000_000))),
        ods(row(cell("query")), row(cell("q"), repeat=1_000_000_000)),
    ):
        with pytest.raises(IngestError):
            await read_tabular(refused, "s.ods")
    header_row = row(cell("query"), cell("label"))
    plain = ods(header_row, *(row(*map(cell, r.values())) for r in _EXPORTED_ROWS))
    assert list((await read_tabular(plain, "s.ods")).rows) == _EXPORTED_ROWS, (
        "an OpenDocument misread"
    )


async def test_an_excel_dimension_and_row_number_bound_no_walk() -> None:
    # They are claims too: the caps bound the walk, not the sheet.
    def xlsx(dimension: str, last_row: int) -> bytes:
        wb = openpyxl.Workbook()
        ws = wb.active
        assert ws is not None
        for r in ({"query": "query", "label": "label"}, *_EXPORTED_ROWS):
            ws.append(list(r.values()))
        written = io.BytesIO()
        wb.save(written)
        out = io.BytesIO()
        with zipfile.ZipFile(written) as src, zipfile.ZipFile(out, "w") as dst:
            for info in src.infolist():
                data = src.read(info)
                if info.filename == "xl/worksheets/sheet1.xml":
                    text = re.sub(
                        r'<dimension ref="[^"]*"', f'<dimension ref="{dimension}"', data.decode()
                    )
                    data = re.sub(r'r="([AB]?)3"', rf'r="\g<1>{last_row}"', text).encode()
                dst.writestr(info, data)
        return out.getvalue()

    assert list((await read_tabular(xlsx("A1:B3", 3), "s.xlsx")).rows) == _EXPORTED_ROWS
    padded = await read_tabular(xlsx("A1:XFD1048576", 3), "s.xlsx")
    assert list(padded.rows) == _EXPORTED_ROWS, "a declared Excel dimension padded the walk"
    with pytest.raises(IngestError):
        await read_tabular(xlsx("A1:B3", 1_048_576), "s.xlsx")


def test_no_held_out_row_sits_on_the_search_side_or_in_a_shot() -> None:
    # Nor reaches a round panel or an archive view.
    bank, split, part = _split_bank()
    held = {s.id for s in (*part.bench, *part.demo)}
    assert (len(part.bench), len(part.demo), len(part.search)) == (12, 6, 42), (
        "the partition held out another count than its split declares"
    )
    assert held.isdisjoint(s.id for s in part.search), "a held-out row sits on the search side"
    assert {s.id for s in part.bench}.isdisjoint(s.id for s in part.demo), (
        "a bench row is also a shot"
    )
    demo_ids = frozenset(s.id for s in part.demo)
    for leak in (part.search[0].id, part.bench[0].id):
        rejected = [
            f.value
            for f in l1_shots_in_demo_pool(
                {"classify": [part.demo[0].id, leak]}, demo_ids=demo_ids, k_max=len(demo_ids)
            )
        ]
        assert rejected == [str(leak)], f"a shot naming scored row {leak} was accepted"
    reversed_bench = partition_bank(bank[::-1], split, seed=0).bench
    assert {s.id for s in reversed_bench} == {s.id for s in part.bench}, (
        "the bench moved with the bank's row order"
    )
    assert {s.id for s in partition_bank(bank, split, seed=1).bench} != {
        s.id for s in part.bench
    }, "the partition seed drew no other bench"
    twins = [*bank, *(s.model_copy(update={"id": 60 + s.id}) for s in bank)]
    doubled = partition_bank(twins, split, seed=0)
    assert {s.key for s in doubled.bench}.isdisjoint(s.key for s in doubled.search), (
        "a copy of a held-out sample sits on the search side"
    )
    assert len(doubled.bench) == 2 * split.bench, "a held-out sample's copy was searched"
    # An L4 re-key moves every row's pin (its instrument), never its content: the draw stands.
    for instrument in ("i", "j"):
        pinned = [
            Sample(**{**s.model_dump(), "source_pin": {"instrument": instrument}}) for s in bank
        ]
        assert {s.id for s in partition_bank(pinned, split, seed=0).bench} == {
            s.id for s in part.bench
        }, f"pinning instrument {instrument!r} re-drew the bench"


def test_a_shot_mutation_stays_in_the_demo_pool() -> None:
    # Asserts the SUPPORT, never the stream: add, drop and keep each occur over the seeds.
    _, _, part = _split_bank()
    demo_keys = frozenset(s.key for s in part.demo)
    pool = sorted(demo_keys)
    moves = set()
    for seed in range(60):
        out = mutate_shots(pool[:2], pool, k_max=3, rng=random.Random(seed))
        assert set(out) <= demo_keys and len(set(out)) == len(out) <= 3, (
            f"seed {seed}: a mutated shot list left the demo pool, repeated a shot or overgrew"
        )
        moves.add(len(out) - 2)
    assert moves == {-1, 0, 1}, "a shot mutation never adds, drops or keeps"
    assert all(
        len(mutate_shots(pool[:3], pool, k_max=3, rng=random.Random(s))) <= 3 for s in range(30)
    ), "a full shot list grew past its k_max"
    child = cross_shots([pool[:2], pool[2:6]], rng=random.Random(0))
    assert len(child) == 3 and set(child) <= demo_keys, "a crossed shot list left the demo pool"


def test_a_declared_bench_row_moves_no_other_row() -> None:
    # So widening a bench keeps every paid cell's pool.
    bank, split, part = _split_bank()
    extra = [
        Sample(id=60 + i, query=f"held {i}", ground_truth="TRUE", held_out=True) for i in range(9)
    ]
    assert extra[0].key == extra[0].model_copy(update={"held_out": False}).key, (
        "declaring a row bench-only re-keyed it"
    )
    wide = partition_bank([*bank, *extra], split, seed=0)
    assert (wide.search, wide.demo) == (part.search, part.demo), "a wider bench moved a paid cell"
    assert wide.bench == (*part.bench, *extra), "a declared bench row was not held out"
    with pytest.raises(ValueError):
        partition_bank(
            [*bank, bank[0].model_copy(update={"id": 60, "held_out": True})], split, seed=0
        )


def test_an_l4_pool_seats_a_held_out_environment_out_of_the_pin() -> None:
    # So the cell replays once searched, and a pool's zero split cannot draw it by mistake.
    task = {"kind": "seat", "id": "gsm_hard/8b", "inner_dataset": "gsm_hard", "inner_model": "m"}
    other = {**task, "id": "hotpotqa/8b", "inner_dataset": "hotpotqa"}
    seats = {
        "inner_benchmark": "gsm_hard",
        "inner_campaign": _GEOMETRY,
    }

    def rows(*tasks: dict[str, Any]) -> list[Sample]:
        panel = ResolvedInnerPanel(inner_panel=InnerTasks.model_validate({**seats, "tasks": tasks}))
        return samples_from_dicts(panel.samples({task["id"]: "i", other["id"]: "j"}))

    seated, drawn = rows({**task, "held_out": True}, other)
    searched, _ = rows(task, other)
    assert seated.held_out and not searched.held_out, "a held-out environment was searched"
    content = {k: v for k, v in task.items() if k != "id"}
    assert seated.source_pin == {**content, "instrument": "i"} and seated.key == searched.key, (
        "the seat entered the pin, so the held-out cell never replays once searched"
    )
    # A seat's id is its label in the panel: renamed, its banked cells still replay.
    renamed = {**task, "id": "gsm_hard/renamed"}
    relabelled = ResolvedInnerPanel(
        inner_panel=InnerTasks.model_validate({**seats, "tasks": [renamed, other]})
    )
    moved, _ = samples_from_dicts(relabelled.samples({renamed["id"]: "i", other["id"]: "j"}))
    assert moved.key == searched.key, "renaming a seat moved its cell key"
    environments = partition_bank(
        [seated, drawn], DatasetSplit(bench=0, demo=0, tolerance=0), seed=0
    )
    assert (environments.search, environments.bench) == ((drawn,), (seated,)), (
        "a held-out environment was drawn for the search"
    )


def test_a_cycles_diagnostics_read_the_partition_its_run_init_drew() -> None:
    # An L4 cell's held-out rows ride its bank as bench-only copies, so re-drawing off its config
    # alone searches them.
    bank, _, _ = _split_bank()
    l4_bank = [*bank[:30], *(s.model_copy(update={"held_out": True}) for s in bank[30:50])]
    cell_drawn = partition_bank(l4_bank, DatasetSplit(bench=0, demo=0, tolerance=0), seed=0)
    back = PartitionRecord.of(
        cell_drawn,
        dataset_hash="d",
        verifier_graded=False,
        two_valued_observations=frozenset(),
        cell_identity={},
        instrument_id="d",
    ).restored(bank)
    assert (back.search, back.bench) == (cell_drawn.search, tuple(bank[30:50])), (
        "the restored partition is not the one the run drew"
    )
    assert partition_bank(bank, DatasetSplit(bench=0, demo=0, tolerance=0), seed=0).bench == (), (
        "a re-draw held rows out"
    )


def test_a_resume_after_a_recut_reads_the_bank_its_cycle_drew(
    built_stores: Stores, decl: _Declared, held: _Held
) -> None:
    # Never the newer one its dataset's label moved to since.
    opened, campaign = held
    recut = [*decl.rows_30[:-1], decl.rows_30[-1].model_copy(update={"query": "x"})]
    _account_dataset(built_stores, "decl", recut)
    reopened, _ = _opened(built_stores, "decl")
    assert reopened.bank != opened.bank, "vacuous — the label never moved"
    assert reopened.bound(campaign.root_cycle).bank == opened.bank, (
        "a resume after a re-cut switched its cycle onto the new bank"
    )


class _Stale(NamedTuple):
    """A bank whose rows declare another field (read as unflagged rows, its held tail is searched)
    beside a good recut one."""

    bank: Bank
    path: str
    recut: Bank


@pytest.fixture
def stale(built_stores: Stores) -> _Stale:
    _, drawn_bank, recut = _recut_banks(built_stores)
    rows = [
        {"bench_only": True, **{k: v for k, v in row.items() if k != "held_out"}}
        if "held_out" in row
        else row
        for row in drawn_bank.banked()
    ]
    bank = Bank.of(Sample(id=i, query=f"stale {i}", ground_truth="T") for i in range(3))
    write_json(built_stores.tenant_datasets._bank_path(bank.dataset_hash), {"items": rows})
    return _Stale(bank, str(built_stores.tenant_datasets._bank_path(bank.dataset_hash)), recut)


def _labelled(stores: Stores, name: str, held_hash: str) -> None:
    write_yaml(
        stores.tenant_datasets.dataset_dir(name) / DEFINITION_FILE,
        {"pipeline": {"connector": "termnorm"}},
    )
    stores.tenant_datasets.relabel(name, held_hash)


def test_the_listing_lists_a_stale_bank_and_a_broken_panel_unreadable_beside_the_rest(
    built_stores: Stores, stale: _Stale
) -> None:
    # The listing, a survey, lists its one dataset UNREADABLE beside the rest.
    _labelled(built_stores, "stalebank", stale.bank.dataset_hash)
    _labelled(built_stores, "goodbank", stale.recut.dataset_hash)
    # A materialized panel this build cannot read is the store's one refusal too.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("brokenpanel") / DEFINITION_FILE,
        {"pipeline": {"connector": "promptpotter"}},
    )
    panel_file = built_stores.tenant_datasets.materialized_panel_dir("brokenpanel") / "panel.yaml"
    panel_file.parent.mkdir(parents=True)
    panel_file.write_text("cells: [unclosed", encoding="utf-8")
    listed = {entry.name: entry for entry in list_datasets(built_stores)}
    for unreadable in ("stalebank", "brokenpanel"):
        assert listed[unreadable].start_block is StartBlock.UNREADABLE, (
            f"{unreadable} listed readable"
        )
    assert (listed["goodbank"].n_samples, listed["goodbank"].start_block) == (41, None), (
        "an unreadable dataset beside it hid a readable one"
    )


def test_no_held_out_row_reaches_the_index_the_optimizers_panels_read() -> None:
    bank, _, part = _split_bank()
    held = {s.id for s in (*part.bench, *part.demo)}
    index = SampleIndex(bank=Bank.of(bank), sample_ids=part.admitted_ids)
    for n in range(12):
        index.replay_row(
            SampleFoldRow(
                config_key=f"bench_{n}",
                fk="formula",
                sig=[],
                graded=[],
                cells=[(sid, True, None) for sid in held],
                new_samples=[(sid, f"claim {sid}", "TRUE") for sid in held],
            )
        )
    assert not index.records(), "a held-out row reached the index the optimizer's panels read"


def test_a_dataset_picked_twice_reopens_its_one_open_check_in(built_stores: Stores) -> None:
    built_stores.tenant_datasets.put_bank(twice := Bank.of(samples(40, "TRUE", query="claim ")))
    built_stores.tenant_datasets.relabel("twice", twice.dataset_hash)
    dataset_dir = built_stores.tenant_datasets.dataset_dir("twice")
    dataset_dir.mkdir(parents=True)
    (dataset_dir / DEFINITION_FILE).write_text(
        "pipeline:\n  connector: termnorm\ncampaign:\n  scoring: label_match(predicted, ground_truth)\n",
        encoding="utf-8",
    )
    first, second = (
        asyncio.run(ingest.draft_from_dataset(stores=built_stores, dataset_name="twice"))
        for _ in range(2)
    )
    assert second.draft_id == first.draft_id, "a second pick minted a twin check-in"
    assert len(built_stores.drafts.draft_ids()) == 1, "a second pick kept a second draft"


def test_the_check_in_model_reads_no_held_out_row_and_inits_on_the_pipeline_checked(
    built_stores: Stores,
) -> None:
    checkin_bank = samples(40, "TRUE", query="claim ")
    built_stores.tenant_datasets.put_bank(heldout := Bank.of(checkin_bank))
    built_stores.tenant_datasets.relabel("heldout", heldout.dataset_hash)
    dataset_dir = built_stores.tenant_datasets.dataset_dir("heldout")
    dataset_dir.mkdir(parents=True)
    (dataset_dir / DEFINITION_FILE).write_text(
        "pipeline:\n  connector: termnorm\ncampaign:\n  scoring: label_match(predicted, ground_truth)\n"
        "  dataset_split:\n    bench: 30\n  optimization:\n    degradation_threshold: 0.4\n",
        encoding="utf-8",
    )

    cut = asyncio.run(ingest.draft_from_dataset(stores=built_stores, dataset_name="heldout"))
    draft = owned_draft(built_stores, cut.draft_id)
    served = asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))
    content = build_origin_consultation(
        draft, draft_pipeline(built_stores, draft, served)
    ).user_content
    bench_rows = partition_bank(
        checkin_bank, DatasetSplit(bench=30, demo=0, tolerance=0), seed=0
    ).bench
    assert not [s.id for s in bench_rows if f'"{s.query}"' in content], (
        "a bench row reached the resolver"
    )

    async def opened_schema() -> object:
        with built_stores.drafts.hold(draft.draft_id) as claim:
            async with init_mint.open_source(
                built_stores, None, None, claim=claim, served=served
            ) as opened:
                return opened.session.pipeline_read.declared_schema()

    checked = draft_pipeline(built_stores, draft, served).read.declared_schema()
    assert asyncio.run(opened_schema()) == checked, (
        "the run inits on another pipeline than the one its Start was checked against"
    )


def test_an_uploads_start_asks_the_mints_refusals_before_its_dataset_lands(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    # A refused Start takes no slug and its retry is refused the same way, never as a collision;
    # the draft each Start refuses is the one the next Start renames.
    landed = asyncio.run(
        ingest.ingest_draft(stores=built_stores, blob=b"q,a\nx,1\ny,2\nz,1\n", filename="tiny.csv")
    )
    uploaded = owned_draft(built_stores, landed.draft_id)
    starved = {"l1_generate": {"config": {"model": "deepseek/deepseek-v4-flash", "max_tokens": 64}}}
    built_stores.drafts.write_draft(
        uploaded.patch(
            column_query="q",
            column_ground_truth="a",
            raw_task_description="Tag each row.",
            config={"optimization": {"optimizer": "potter", "nodes": starved}},
        ),
    )
    monkeypatch.setattr(launching, "assert_origin_ready", lambda _draft, _pipeline: None)
    for attempt in ("first", "retry"):
        with pytest.raises(PayloadInvalidError):
            asyncio.run(
                dispatch_start_checkin(
                    built_stores,
                    CommandCall(
                        StartCheckinPayload(draft_id=uploaded.draft_id), attempt, door=Door.HOST
                    ),
                    inline=Inline(),
                )
            )
        assert not built_stores.tenant_datasets.dataset_dir(uploaded.slug).exists(), (
            f"the {attempt} refused Start committed its dataset"
        )
    # A name the install gained since the draft claimed it is refused at Start, leaving nothing
    # behind: no cut, no bank, no definition.
    write_yaml(
        built_stores.install_datasets_root / "email-tagging" / DEFINITION_FILE,
        {"pipeline": {"connector": "termnorm"}},
    )
    built_stores.drafts.write_draft(
        owned_draft(built_stores, uploaded.draft_id).patch(slug="email-tagging")
    )
    banks = built_stores.account_dir / "banks"
    held_before = sorted((p.name, p.read_bytes()) for p in banks.glob("*") if p.is_file())
    with pytest.raises(SlugTakenError):
        asyncio.run(
            dispatch_start_checkin(
                built_stores,
                CommandCall(
                    StartCheckinPayload(draft_id=uploaded.draft_id), "onto-install", door=Door.HOST
                ),
                inline=Inline(),
            )
        )
    assert not built_stores.tenant_datasets.dataset_dir("email-tagging").exists(), (
        "a Start landed an account's definition over the install's"
    )
    assert (
        sorted((p.name, p.read_bytes()) for p in banks.glob("*") if p.is_file()) == held_before
    ), "a refused Start recorded a cut"


def test_a_mistyped_overlay_value_refuses_under_its_path_at_the_read() -> None:
    # A ValidationError out of `PipelineRead` reads as a 500 the webapp retries forever.
    local = {"nodes": {"solve": {"config": {"temperature": "warm"}}, "grade": {}}}
    with pytest.raises(PayloadInvalidError) as refused:
        pipeline_read({}, local)
    assert refused.value.details == {"path": "pipeline.nodes.solve.config"}, refused.value
    read = pipeline_read({}, {"nodes": {"solve": {"config": {"temperature": 0.2}}}})
    assert read.dataset_overlay["solve"].temperature == 0.2, "a typed overlay did not read"


def test_an_uploads_start_lands_nothing_before_its_first_plan(built_stores: Stores) -> None:
    rows = "".join(f"query {i},{i % 3}\n" for i in range(40)).encode()
    landed = asyncio.run(
        ingest.ingest_draft(stores=built_stores, blob=b"q,a\n" + rows, filename="rows.csv")
    )
    draft = owned_draft(built_stores, landed.draft_id).patch(
        column_query="q", column_ground_truth="a", raw_task_description="Tag each row."
    )
    built_stores.drafts.write_draft(draft)
    served = asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))

    async def first_plan() -> None:
        with built_stores.drafts.hold(draft.draft_id) as claim:
            async with init_mint.open_source(
                built_stores, None, None, claim=claim, served=served
            ) as opened:
                session, config = laid_session(opened.session, opened.layers)
                resolve_cycle_plan(session, config, Optimize(), session.bank.samples)

    asyncio.run(first_plan())
    assert not built_stores.tenant_datasets.dataset_dir(draft.slug).exists(), (
        "a Start landed its definition before its plan passed"
    )


def _labelled_upload(stores: Stores, **origin: str) -> DraftFile:
    """An upload whose truth is one of two labels, its check-in confirmed."""
    rows = "".join(f"query {i},{('TRUE', 'FALSE')[i % 2]}\n" for i in range(40)).encode()
    landed = asyncio.run(
        ingest.ingest_draft(stores=stores, blob=b"q,a\n" + rows, filename="tf.csv")
    )
    draft = owned_draft(stores, landed.draft_id).patch(
        column_query="q",
        column_ground_truth="a",
        raw_task_description="Tag each row.",
        origin_prompts={"llm_only": origin} if origin else {},
    )
    stores.drafts.write_draft(draft)
    return draft


def _sent_origin(stores: Stores, draft: DraftFile) -> tuple[OptSearchPoint, JobSearchPoint]:
    """*draft*'s Start's origin, and what its first walk sends."""
    served = asyncio.run(source_served(stores, draft_source(stores, draft)))

    async def first_plan() -> tuple[OptSearchPoint, JobSearchPoint]:
        with stores.drafts.hold(draft.draft_id) as claim:
            async with init_mint.open_source(stores, None, None, claim=claim, served=served) as op:
                session, config = laid_session(op.session, op.layers)
                plan = resolve_cycle_plan(session, config, Optimize(), session.bank.samples)
                points = PointContext(plan.schema, plan.framing, plan.partition.demo)
                return plan.origin, points.job(plan.origin)

    return asyncio.run(first_plan())


def test_a_closed_label_origin_holds_no_reply_form_and_sends_its_scorers(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    # A check-in once authored a bolded JSON object over a TRUE/FALSE truth: `label_match` read
    # the whole object, so every reply scored 0 (`origin_none_right`).
    draft = _labelled_upload(built_stores)
    asked = CheckinOutput(task_intent="Tag the row.", answer_format='Reply **{"label": "TRUE"}**.')

    async def answered(**_: object) -> tuple[CheckinOutput, int]:
        return asked, 0

    monkeypatch.setattr(origin_resolve, "run_checkin", answered)
    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    served = asyncio.run(source_served(built_stores, draft_source(built_stores, draft)))
    pipeline = draft_pipeline(built_stores, draft, served)
    turn = asyncio.run(
        origin_resolve.resolve_origin_turn(stores=built_stores, draft=draft, pipeline=pipeline)
    )
    built_stores.drafts.write_draft(turn)
    origin, sent = _sent_origin(built_stores, turn)
    assert REPLY_FORM_FIELD not in origin.prompt("llm_only").fields, "the individual holds a form"
    form = reply_form("label_match", ("FALSE", "TRUE"))
    assert form is not None, "guard: label_match declares a form"
    tail = list(sent.prompt_fields["llm_only"].values())[-1]
    wanted = f"{form.text}\nChoose exactly one of these labels: FALSE | TRUE"
    assert tail == wanted, f"the origin sends {tail!r}, not the form its matcher reads"


def test_one_individual_under_two_scorers_files_under_two_keys_and_two_graders() -> None:
    # The form is spliced at render: one individual, never one cell under two forms.
    chain = pipeline_schema(
        [PipelineNode(name="llm_only", kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True)]
    )
    point = configured(prompted("llm_only", instruction="Tag the row."), chain)
    keys, graders = set(), set()
    for per_sample, labels in (
        ("label_match(predicted, ground_truth)", ("FALSE", "TRUE")),
        ("em_match(predicted, ground_truth)", None),
    ):
        laid = laid_reply_form(chain, reply_form(matcher_of(per_sample), labels))
        job = PointContext(schema=laid, framing=TaskDecomposition(), demo=[]).job(point)
        entry = archive_entry(job, dataset_hash="d", pipeline_schema=laid, cell_identity={})
        keys.add(entry.config_key)
        graders.add(auto_scorer_id(per_sample, None, judge_instrument=None))
    assert len(keys) == 2, "two scorers' forms filed one individual's cells under one key"
    assert len(graders) == 2, "two scorers grade under one id"


def test_a_reply_form_authored_where_the_scorer_declares_one_is_refused_by_one_def(
    built_stores: Stores,
) -> None:
    authored = {REPLY_FORM_FIELD: "Say **yes**."}
    dataset_dir = built_stores.tenant_datasets.dataset_dir("formed")
    dataset_dir.mkdir(parents=True)
    (dataset_dir / DEFINITION_FILE).write_text("pipeline:\n  connector: termnorm\n", "utf-8")
    (dataset_dir / "origin.yaml").write_text(f"llm_only:\n  {REPLY_FORM_FIELD}: x\n", "utf-8")
    formed = read_dataset_definition(resolve_dataset(built_stores, "formed"))
    assert formed is not None, "guard: the dataset reads"
    chain = laid_reply_form(
        pipeline_schema(
            [
                PipelineNode(
                    name="llm_only", kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True
                )
            ]
        ),
        reply_form("label_match", None),
    )
    points = PointContext(schema=chain, framing=TaskDecomposition(), demo=[])
    doors: dict[str, Callable[[], object]] = {
        "origin.yaml": lambda: declared_origin_prompts(formed, chain.prompt_nodes()),
        "a check-in's Start": lambda: _sent_origin(
            built_stores, _labelled_upload(built_stores, **authored)
        ),
        "an individual's render": lambda: points.job(prompted("llm_only", **authored)),
    }
    for door, act in doors.items():
        with pytest.raises(PayloadInvalidError) as refused:
            act()
        assert refused.traceback[-1].name == "taking", f"{door} refused it by its own code"


def test_a_critique_cluster_says_what_it_holds_before_its_id_list_opens() -> None:
    # Ids first ran a list on to `max_tokens` (two banked minimax replies, healed at a full call's
    # price): the schema sent and the layout the prompt shows both close a cluster on its ids.
    potter = select_optimizer(bench_choice("potter"), fact_root())
    config = potter.node_config("l1_critique")
    key = resolved_key(config.schema_family, config.schema_version)
    assert key is not None, "guard: the critique names no schema"
    sent = potter.resolved_schemas[key]
    cluster = sent["json_schema"]["schema"]["$defs"]["FailureCluster"]
    assert list(cluster["properties"]) == [
        "mechanism",
        "claim",
        "sample_ids",
    ], "the schema opens a cluster's id list before it names the mechanism"
    layout = running_prompt("l1_critique", config, potter.manifest).answer_format or ""
    at = [layout.index(f'"{field}"') for field in ("mechanism", "claim", "sample_ids")]
    assert at == sorted(at), "the reply layout opens a cluster's id list before its mechanism"


def test_a_child_moving_its_main_parents_prompt_past_the_length_budget_is_refused() -> None:
    # Every child is minted through `Children.child`, which books this rule: grown or trimmed alike.
    n = 10
    main = prompted(instruction="x" * (2 * n), persona="r" * n)
    # The verdict names the variation that last wrote the child: a crossover's, never one axis.
    wrote = "potter:locus_crossover"
    steps = [Variation(node=node, mode="deterministic") for node in ("potter:mating", wrote)]
    crossed = IndividualLineage(variations=steps)
    for instruction, persona, refused in (
        ("x" * (3 * n), "r" * n, False),
        ("x" * n, "", True),
        ("x" * (3 * n + 1), "r" * n, True),
        ("x" * (n - 1), "r" * n, True),
        ("x" * (3 * n), "r" * (n // 2), False),
    ):
        child = prompted(instruction=instruction, persona=persona).model_copy(
            update={"lineage": crossed}
        )
        booked = [(f.reason, f.axis) for f in length_failures(child, main, n)]
        assert booked == ([(ValidationReason.OVER_CEILING, wrote)] if refused else []), (
            f"a child of {len(instruction)}+{len(persona)} chars over a 30-char main was judged wrong"
        )
    assert length_failures(prompted(instruction="x" * 99), main, None) == [], "None bounds nothing"


@on_jumping_clock
async def test_gepas_reflection_round_robins_a_lineage_across_the_prompt_nodes(
    built_stores: Stores, offline: Router
) -> None:
    # Each reflection's child joins the population the next reflection reads.
    offline.backend.nodes = {
        "draft": prompt_node("draft", {"instruction": "Draft it."}),
        "review": prompt_node("review", {"instruction": "Review it.", "rubric": "Correctness."}),
    }
    split = {"bench": 0, "demo": 1}
    narrowed = {"minibatch": {"config": {"size": 1, "pareto_size": 1}}}
    gepa = {"optimizer": "gepa", "nodes": narrowed}
    async with opened_round(
        built_stores, offline, samples(3, "TRUE"), optimization=gepa, split=split
    ) as reflected_on:
        origin = reflected_on.cycle.parent
        population = [origin]
        reflected = [await _reflected(reflected_on, offline, origin, population) for _ in range(3)]
    assert reflected == [{"draft"}, {"review"}, {"draft"}], (
        "GEPA's reflection did not round-robin a lineage across the prompt nodes"
    )


async def _reflected(
    reflected_on: RoundContext,
    offline: Router,
    origin: OptSearchPoint,
    population: list[OptSearchPoint],
) -> set[str]:
    """The nodes one reflection edits; its child joins *population*, measured as round 0 was."""
    points = reflected_on.cycle.points
    arms = [
        arm_state(
            "parent",
            individual=ind,
            resolved_params=points.job(ind).config_params.dump(),
            filed=filed_entry(points.job(ind), reflected_on.cycle.session),
        )
        for ind in population
    ]
    set_cycle(reflected_on.cycle, line=[round_result(0, arms=arms, selected=origin.id)])
    offline.llm.says = lambda _body: f"```\nRewritten in round {len(population)}.\n```"
    no_cells = RoundSamples(cells=[], order=[], block_size=0)
    drawn = round_context(reflected_on.cycle, reflected_on.round_num)
    drawn.drew = no_cells
    reflecting = BenchContext(drawn, NODE_MEMBERS.get("gepa_reflect"))
    (child,) = (await GepaReflect().propose(reflecting, Proposals([]))).proposals
    population.append(child.individual)
    set_cycle(
        reflected_on.cycle,
        population=population,
        slices=[ParetoScores(scores={child.individual.id: {}}, parent_id=child.individual.id)],
    )
    return {locus.split(".")[0] for locus in child.individual.lineage.variations[0].loci}


@pytest.fixture(scope="module")
def l4_outer(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """`L4_PANEL`'s outer opened once, its potter and CAPO seats' inner campaigns banked: ~2.2 s
    once, ~0.3 s a fact re-opening its own copy, each inner cell read back off the archive. It
    makes what its origin's cells' transcripts read in the cycle that ran them: a re-opened copy
    is another cycle, whose sandbox ran none."""

    async def opened(w: World) -> list[Any]:
        async with _l4_round(w) as outer:
            target = BenchContext(outer, NODE_MEMBERS.get("l1_critique")).read(Target)
            return [target.transcript(cell) for cell in outer.cycle.rounds[0].results]

    return shared_run(tmp_path_factory, opened)


@asynccontextmanager
async def _l4_round(world: World) -> AsyncIterator[RoundContext]:
    """Round 1 of an L4 outer over a mixed panel, opened through run init's door."""
    l4_panel(world.stores, world.net, world.scratch)
    async with opened_round(world.stores, world.net, samples(8, "TRUE"), dataset=L4_PANEL) as outer:
        yield outer


def _view(outer: RoundContext, parent: OptSearchPoint, node: str = "l1_generate") -> PotterView:
    """What *node*'s prompt renders from, round 1 having elected *parent*."""
    latest = round_result(1, arms=[arm_state("parent", individual=parent)], selected=parent.id)
    set_cycle(outer.cycle, line=[outer.cycle.rounds[0], latest])
    view = PotterView(BenchContext(outer, NODE_MEMBERS.get(node)), Ladder())
    assert view.parent.id == parent.id, "vacuous — the subject is not the parent elected"
    return view


@on_jumping_clock
async def test_the_critique_reads_every_row_the_parent_ran_worst_first_and_never_the_origins(
    built_stores: Stores, offline: Router
) -> None:
    # The origin misses rows 0-7; the elected parent ran 0-3 and was topped up on 4, so the frontier
    # keeps the origin's 5-7.
    trace = "\n".join(
        f"step {i}: premise {i * 7 % 13} rules out case {i * 5 % 11}" for i in range(140)
    )
    bank = samples(8, "TRUE")
    offline.backend.answers = lambda _prompt, _query: False

    def ran(sid: int, grade: float) -> GradedCell:
        return measurement(
            sid,
            grade,
            objective=grade,
            sample_key=bank[sid].key,
            pipeline_data={"reasoning_trace": trace},
        )

    grades = {0: 0.6, 1: 0.1, 2: 0.4, 3: 0.1, 4: 0.3}
    own = [ran(sid, g) for sid, g in grades.items() if sid < 4]
    unbounded = {"transcripts": "unbounded", "transcript_chars": "unbounded"}
    optimization = {"optimizer": "potter", "origin_gate": "off"}
    async with opened_round(
        built_stores,
        offline,
        bank,
        optimization=optimization | {"nodes": {"l1_critique": {"config": unbounded}}},
    ) as seated:
        latest = round_result(
            1,
            arms=[arm_state("parent")],
            cells={PARENT: sheet(own)},
            panel_rows={PARENT: sheet([ran(4, grades[4])])},
        )
        set_cycle(seated.cycle, line=[seated.cycle.rounds[0], latest])
        view = PotterView(BenchContext(seated, NODE_MEMBERS.get("l1_critique")), Ladder())
        assert view.parent.id == PARENT, "vacuous — the subject is still the origin"
        spans = sorted(clustered_sample_ids(view))
        assert spans == sorted(view.position_of[bank[sid].key] for sid in grades), (
            f"the critique may cluster rows {spans}, not every one the parent itself ran"
        )
        shown = [i.row for i in DispatchHub.render_items("sample_transcripts", view) if i.whole]
        worst = [view.position_of[bank[sid].key] for sid in (1, 3, 4, 2, 0)]
        assert shown == worst, f"transcripts run {shown}, not the parent's worst first"
        potter = select_optimizer(bench_choice("potter"), fact_root())
        critique = running_prompt("l1_critique", potter.node_config("l1_critique"), potter.manifest)
        with scoped(book=spend_book()):
            filled = DispatchHub.fill(critique, view)
    assert filled.rendered["sample_transcripts"].count(trace) == len(grades), (
        "the critique was not handed every run its knobs declare, whole, past its budget"
    )


@on_jumping_clock
async def test_the_answer_tally_and_the_theta_l1_reads_are_the_parents_rows_never_the_frontiers(
    built_stores: Stores, offline: Router
) -> None:
    # The origin answers TRUE to all 8 rows; the elected parent ran 0-3, so the frontier keeps
    # the origin's 4-7.
    bank = [Sample(id=i, query=f"q{i}", ground_truth=("TRUE", "FALSE")[i % 2]) for i in range(8)]
    truths = {s.query: s.ground_truth for s in bank}
    offline.backend.answers = lambda _prompt, query: truths[query] == "TRUE"

    def said(sid: int, answer: str) -> GradedCell:
        hit = float(answer == bank[sid].ground_truth)
        truth = bank[sid].ground_truth
        return measurement(
            sid, hit, objective=hit, sample_key=bank[sid].key, predicted=answer, ground_truth=truth
        )

    origin = [said(sid, "TRUE") for sid in range(8)]
    own = [said(sid, answer) for sid, answer in enumerate(("TRUE", "FALSE", "TRUE", "TRUE"))]
    async with opened_round(
        built_stores, offline, bank, optimization={"optimizer": "potter"}
    ) as seated:
        latest = round_result(1, arms=[arm_state("parent")], cells={PARENT: sheet(own)})
        set_cycle(seated.cycle, line=[seated.cycle.rounds[0], latest])
        view = PotterView(BenchContext(seated, NODE_MEMBERS.get("l1_generate")), Ladder())
        assert view.parent.id == PARENT, "vacuous — the subject is still the origin"
        tally = DispatchHub.render("answer_distribution", view)
        assert "TRUE 3 (75%)" in tally and "TRUE 7" not in tally, (
            f"the answer tally counts rows the parent never answered: {tally}"
        )
        judging, scorer = seated.cycle.difficulty.judging, seated.cycle.session.scoring.scorer
        theta = judging.frontier(scorer.graded(own))
        frontier = judging.frontier(scorer.graded([*own, *origin[4:]]))
        assert theta is not None and frontier is not None and theta.theta != frontier.theta, (
            "vacuous"
        )
        measurand = DispatchHub.render("measurand", view)
    assert f"θ {theta.theta:+.3f}" in measurand, f"L1 is told another arm's θ: {measurand}"


@on_jumping_clock
async def test_the_l4_generator_and_its_steer_are_shown_the_inner_optimizer_prompts_it_rewrites(
    world: World, l4_outer: Shared
) -> None:
    # The INNER campaigns' manifests', as the outer's origin, grown by whole length budgets past
    # 16,000 chars, shown whole at each node's own share, and no mandatory panel is refused.
    potter = select_optimizer(bench_choice("potter"), fact_root())
    budget = potter.knobs_of("l1_generate", L1GenerateKnobs).length_budget
    async with _l4_round(world.adopt(l4_outer)) as outer:
        start = outer.cycle.parent
        start_chars = sum(len(t) for p in start.prompts.values() for t in p.fields.values())
        grown_by = budget * -(-(16_001 - start_chars) // budget)
        fields = start.prompts["l1_generate"].fields
        grown_text = fields["instruction"] + ("\nRead every panel." * grown_by)[:grown_by]
        grown = NodePrompt(fields={**fields, "instruction": grown_text})
        origin = OptSearchPoint(prompts={**start.prompts, "l1_generate": grown})
        shown = "".join(
            i.text for i in DispatchHub.render_items("rendered_prompt", _view(outer, origin))
        )
        subject_chars = len(shown)
        assert grown_text in shown and subject_chars > 16_000, (
            f"a {start_chars + grown_by}c parent the length budget admits renders as {subject_chars}c"
        )
        for node in ("l1_generate", "l2_context"):
            prompt = running_prompt(node, potter.node_config(node), potter.manifest)
            filled = DispatchHub.fill(prompt, _view(outer, origin, node))
            assert len(filled.rendered["rendered_prompt"]) >= subject_chars, (
                f"{node} was handed no subject — it acts on text it cannot see"
            )
            refused = set(filled.injections.dropped) & NODE_LAYOUTS[node].mandatory
            assert not refused, (
                f"{node}: mandatory panel(s) refused by the budget: {sorted(refused)}"
            )


@on_jumping_clock
async def test_a_mixed_panels_outer_nodes_are_each_shown_as_their_manifests(
    world: World, l4_outer: Shared
) -> None:
    adopted = world.adopt(l4_outer)
    async with _l4_round(adopted) as outer:
        view = _view(outer, outer.cycle.parent)
        shown = "".join(i.text for i in DispatchHub.render_items("rendered_prompt", view))
    capo = select_optimizer(bench_choice("capo"), fact_root())
    run = read_dataset_definition(resolve_dataset(adopted.stores, L4_PANEL))
    assert run is not None and run.panel is not None, "guard"
    cells, _ = InnerTasks.model_validate(run.panel).resolve_cells(adopted.stores)
    seats = cells.by_dataset.values()
    laid = {cell.optimizer.name: set(cell.campaign.optimization.nodes) for cell in seats}
    assert laid["capo"] <= set(capo.manifest.nodes) and laid["potter"], (
        f"the panel laid another optimizer's nodes over its CAPO seat: {laid}"
    )
    base_text = base_optimizer_template(capo, "capo_mutate").instruction
    assert f"[capo_mutate.instruction]\n{base_text}" in shown, (
        "a CAPO inner's prompt was never shown"
    )
    potter_base = base_optimizer_template(
        select_optimizer(bench_choice("potter"), fact_root()), "l1_generate"
    )
    assert f"[l1_generate.instruction]\n{potter_base.instruction}" in shown, (
        "the potter cell's prompt was never shown beside the CAPO cell's"
    )


def test_an_l4_cells_transcript_is_its_inner_run_read_in_this_cycles_sandbox(
    l4_outer: Shared,
) -> None:
    # Through the connector's door, on the spawn its session's scope lays, in the cycle that ran the
    # cells (`l4_outer`'s own): unread, the optimizer is told only that.
    said = l4_outer.made
    assert said, "vacuous — the origin measured no cell"
    for read in said:
        assert read is not None and read.heading == "INNER RUN", f"no inner run read: {read}"
        assert read.text.startswith("inner run ") and "UNREADABLE" not in read.text, read.text


@on_jumping_clock
async def test_an_edit_a_mixed_panel_admits_reaches_the_inner_cells_request_and_one_severing_a_port_is_refused(
    world: World, l4_outer: Shared
) -> None:
    # Each step reads the proposals the step before parsed: the edit, then what the inner cell sent.
    base_text = base_optimizer_template(
        select_optimizer(bench_choice("capo"), fact_root()), "capo_mutate"
    ).instruction
    potter_base = base_optimizer_template(
        select_optimizer(bench_choice("potter"), fact_root()), "l1_generate"
    )
    edit = {Locus("capo_mutate", "instruction"): base_text + " Keep the rewrite under 80 words."}
    severed = {Locus("capo_mutate", "instruction"): "Rewrite the prompt."}
    severed_potter = {
        Locus("l1_generate", f): "Propose variants."
        for f in OUTER_PROMPT_FIELDS
        if TEMPLATE_TOKEN_RE.findall(str(getattr(potter_base, f) or ""))
    }
    assert severed_potter, "vacuous — no potter field the outer edits carries a placeholder"
    async with _l4_round(world.adopt(l4_outer)) as outer:
        parent, schema = outer.cycle.parent, outer.cycle.session.bound_resolution.chain
        proposing = BenchContext(outer, NODE_MEMBERS.get("l1_generate")).read(Children)
        children = [
            proposing.child([parent], prompt_loci=loci) for loci in (edit, severed, severed_potter)
        ]
        proposals = parse_population(children, parent, schema, runtime_failures=[])
    assert proposals[0].validation_failures == [], "a valid edit of CAPO's prompt was refused"
    for severing in proposals[1:]:
        assert severing.validation_failures, (
            "an edit severing a mixed panel cell's port was measured"
        )
    assert proposals[0].individual.lineage.variations[0].loci == ["capo_mutate.instruction"], (
        "the edit's locus is missing from the variation that proposed it"
    )
    sent_point = proposals[0].individual.to_job_search_point(
        schema=schema, framing=TaskDecomposition(), demo=()
    )
    payload = promptpotter_wire_adapter(
        Sample(id=0, query="justlogic-d234/seed-0", ground_truth=None),
        sent_point.pipeline_params,
    )
    capo_seat = await inner_seat(
        workspace(default_identity("outer")),
        world.net,
        "capo",
        payload["optimizer_prompt_overrides"],
    )
    sent = (
        BenchContext(capo_seat, NODE_MEMBERS.get("capo_mutate"))
        .read(Calls)
        .prompt()
        .compile_prompt(task_description="sort the list", instruction="Sort it.")
    )
    assert sent.endswith("Keep the rewrite under 80 words."), "the inner cell ran the parent"


# ---------------------------------------------------------------------------
# A refusal is a served row
# ---------------------------------------------------------------------------


def test_a_check_in_turn_its_model_answered_out_of_form_serves_a_typed_cause_not_the_parser(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, knobbed_upload: _KnobbedUpload
) -> None:
    try:
        CheckinOutput.model_validate({})
    except ValidationError as unparsed:
        out_of_form = OptimizerPromptParseError("{}", unparsed)

    async def answered(**_: object) -> tuple[CheckinOutput, int]:
        raise out_of_form

    monkeypatch.setattr(origin_resolve, "paid_call", lambda **_: contextlib.nullcontext())
    monkeypatch.setattr(origin_resolve, "run_checkin", answered)
    rerun = ResolveOriginPayload(draft_id=knobbed_upload.draft_id, rerun=True)
    with pytest.raises(PotterError) as failed:
        asyncio.run(CommandDispatcher(built_stores).dispatch(CommandCall(rerun, door=Door.HOST)))
    served = Refusal.of(failed.value)
    assert (served.code, served.details["cause"]) == ("resolver_failed", "reply_unparsed")
    assert "Pydantic" not in served.message, served.message


# ---------------------------------------------------------------------------
# A member that writes shots holds a pool it may write from
# ---------------------------------------------------------------------------


async def test_a_crossed_child_keeps_the_shots_its_parents_hold(
    built_stores: Stores, offline: Router
) -> None:
    # CAPO's shot crossover draws no demo pool: its grant is what the parents it crosses hold, so
    # every crossed child was refused before it was measured.
    capo = {
        "optimizer": "capo",
        "nodes": {"blocks": {"config": {"block_size": 2, "max_blocks": 1}}},
    }
    async with opened_round(
        built_stores, offline, samples(8, "TRUE"), optimization=capo, split={"bench": 0, "demo": 4}
    ) as crossed_on:
        cycle = crossed_on.cycle
        origin, schema = cycle.parent, cycle.session.bound_resolution.chain
        demo = [s.key for s in cycle.session.drawn.demo]
        shots = Locus(schema.prompt_nodes()[0].name, SHOTS_KEY)
        held = Variation(node="operator", mode="operator")
        parents = [
            origin.edited(held, schema=schema, changes={shots: keys})
            for keys in (demo[:2], demo[2:])
        ]
        set_cycle(cycle, population=parents)
        crossing = BenchContext(
            round_context(cycle, crossed_on.round_num), NODE_MEMBERS.get("shot_crossover")
        )
        mated = crossing.read(Children).child(parents)
        (child,) = (await ShotCrossover().propose(crossing, Proposals([mated]))).proposals
    assert child.individual.prompt(shots.node).shots and not child.validation_failures, (
        f"a crossed child was refused {[f.reason for f in child.validation_failures]}"
    )


# ---------------------------------------------------------------------------
# An L4 outer offers a field only where its inner cells ran the node
# ---------------------------------------------------------------------------


@on_jumping_clock
async def test_an_l4_outer_offers_no_field_of_a_node_its_inner_cells_never_ran(
    world: World, l4_outer: Shared
) -> None:
    async with _l4_round(world.adopt(l4_outer)) as outer:
        target = BenchContext(outer, NODE_MEMBERS.get("l1_generate")).read(Target)
        schema, ran = target.schema, target.nodes_ran
    assert ran is not None and "l1_generate" in ran, (
        f"the inner cells filed no node they ran: {ran}"
    )
    plan = "l3_plan"
    offered = l1_target_schema(schema, None)
    held = l1_target_schema(schema, frozenset({"l1_generate"}))
    fields = [{n.name: n.open_prompt_fields for n in s.prompt_nodes()} for s in (offered, held)]
    assert fields[0][plan] and plan in offered.node_param_keys(), (
        "vacuous — the outer's menu never offered the node"
    )
    assert offered.node_param_keys() == schema.node_param_keys(), (
        "an unobserved node roster narrowed the menu"
    )
    assert not fields[1][plan] and plan not in held.node_param_keys(), (
        "the menu offers a node no inner cell ran"
    )
    assert fields[1]["l1_generate"], "the node that ran was held"


# ---------------------------------------------------------------------------
# A dropped origin finding is served with its reason
# ---------------------------------------------------------------------------


def test_a_finding_the_draft_cannot_take_is_refused_by_its_reason() -> None:
    # A finding dropped without a word leaves the turn's `degraded_cause` silent on paid output.
    draft = DraftFile(
        slug="s",
        n_samples=1,
        sample_preview=(),
        basis=DatasetBasis(dataset="s"),
        config={},
        raw_task_description=None,
        created_at="",
        updated_at="",
        headers=("q", "a"),
        column_query=None,
        column_ground_truth=None,
        first_blank_row={},
        field_provenance={},
        origin_prompts={},
        decomposed_task_context={},
        answer_terms=(),
        resolver_ran=False,
    )
    dropped = [
        OriginFinding(field="no.such", proposed_value="q", confidence="high", evidence="row 1"),
        OriginFinding(field="column.query", proposed_value="q", confidence="high", evidence=" "),
        OriginFinding(field="column.query", proposed_value="b", confidence="high", evidence="r1"),
    ]
    raised, refused = raised_commands(
        draft, CheckinOutput(task_intent="map", answer_format="a label", findings=dropped)
    )
    assert (raised, len(refused)) == ([], 3), f"a finding was dropped unsaid: {refused}"


# ---------------------------------------------------------------------------
# A draft names its connector once, validated
# ---------------------------------------------------------------------------


def test_an_upload_on_a_connector_serving_no_uploads_is_refused_where_it_resolves(
    built_stores: Stores,
) -> None:
    # A `draft.json` naming any registered connector resolved, past the edit's own check.
    on_n8n = UploadBasis(connector=ConnectorName("n8n"), kept="x")
    with pytest.raises(PayloadInvalidError):
        basis_source(built_stores, on_n8n, {})


# 2. A steer its selection refuses stops on its author


def test_a_steer_the_selection_refuses_stops_the_run_as_the_optimizers_output() -> None:
    # A banked steer re-laid under a selection that moved raised a bare ValueError: `crashed`.
    earned_only = ManifestNodeOverlay(config={"active": [f"persona/{EARNED_SOURCE}"]})
    choice = OptimizerChoice(
        arm_gate="off",
        call_target=BENCH_TARGET,
        optimizer="potter",
        nodes={"block_pool": earned_only},
    )
    base = select_optimizer(choice, fact_root())
    steer = Steer().onto("l1_generate", {"block_access": "closed"})
    with pytest.raises(OptimizerOutputError) as refused:
        steered_selection(base, choice, steer)
    assert run_end(refused.value).reason is StopReason.OPTIMIZER_OUTPUT_REFUSED
