"""The one supported OFFLINE run: a real campaign per installed optimizer on ``justlogic/d234``,
every network edge answered in-process, zero spend. What it is for, what it pins and how to read
it: ``docs/developer/offline-run.md``.

    PROMPTPOTTER_HOME=<dir> python scripts/offline_run.py [--optimizer NAME ...]
    python scripts/offline_run.py --digests
"""

import argparse
import ast
import asyncio
import collections.abc
import contextlib
import copy
import dataclasses
import functools
import hashlib
import inspect
import json
import os
import queue
import random
import re
import shutil
import signal
import subprocess
import sys
import time
import traceback
import types
from collections import Counter, defaultdict
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from math import isclose
from pathlib import Path
from statistics import fmean
from typing import (
    TYPE_CHECKING,
    Annotated,
    Any,
    NamedTuple,
    NoReturn,
    TypeAliasType,
    Union,
    get_args,
    get_origin,
    get_type_hints,
)

# Its own tree, never the venv's editable one: a child's cwd is its workspace, so a relative
# PYTHONPATH falls through to whichever tree installed the venv.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# No release check: an offline world sends nothing, and every leg's process inherits it.
os.environ["RELEASE_CHECK"] = "false"

import httpx
import yaml
from last_green import OFFLINE_RUN, OFFLINE_RUN_READS, LastGreen
from offline_world import (
    L2_STEER,
    LABELS,
    NOT_A_KEY,
    PROVIDER_KEYS,
    RENAMING_NODE,
    WORDS,
    WORLD,
    ByCallIdentity,
    FakeBackend,
    Heal,
    Router,
    draw,
    inner_cell,
    install_network,
    rendered,
    throttled_once,
)
from processes import REPO, RamBudget, end_children_with_this_process, long_path, queue_behind_siblings, replace_changed
from pydantic import BaseModel

from promptpotter.application import optimizers
from promptpotter.application.bench.fork import cut_operator_fork, operator_start
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.measuring import held_out
from promptpotter.application.datasets.authored import (
    dataset_campaign_block,
    read_dataset_definition,
    runnable_definition,
)
from promptpotter.application.datasets.loaders import cut_identity
from promptpotter.application.embedded_run import (
    CycleDashboardParams,
    answer_read,
    host_dispatcher,
    run_campaign,
    run_head_to_head,
)
from promptpotter.application.evidence.head_to_head import GuardState, HeadToHead
from promptpotter.application.evidence.read import subject_evidence
from promptpotter.application.host_surface import CallTool, HostSession
from promptpotter.application.initialization.stages import Inline, Launched
from promptpotter.application.jobs.launcher.opening import supersede_parent
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.landing import check_every_treatment, complete_registries, entry_root
from promptpotter.application.optimizer_contract import (
    BEHAVIOUR_KEYS_FILE,
    ESTIMATOR_CORPUS_MAX_BYTES,
    MANIFESTS,
    NODE_MEMBERS,
    BehaviourKeys,
    RankingSelector,
)
from promptpotter.application.optimizer_manifest import bench_choice, manifest_file, running_prompt, select_optimizer
from promptpotter.application.optimizers import member_files
from promptpotter.application.optimizers.fence import FENCE_CLOSE, FENCE_OPEN_PREFIX
from promptpotter.application.optimizers.race import PoBBKnobs
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.read_params import DatasetCellsParams, HierarchySubtreeParams
from promptpotter.application.runner.entry import run_held
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard
from promptpotter.config.paths import MEASUREMENTS_DIR, PACKAGE_ROOT, PROJECTS_DIR, install_datasets_root
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.config.settings import Settings, settings
from promptpotter.domain.arm_reading import ArmReading, ScoreboardRow
from promptpotter.domain.arms import candidate_label
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import BenchScore, BenchTrigger
from promptpotter.domain.campaign import Compare
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_events import WORKSPACE_SUBJECT, CommandRecord
from promptpotter.domain.command_kinds import CommandKind, Door, ReadKind
from promptpotter.domain.command_payloads import (
    ArmRequest,
    ChangeRunLimitsPayload,
    CommandPayload,
    ForkCyclePayload,
    HeadToHeadRequest,
    HeldOutPayload,
    LookaheadPress,
    MintCampaignPayload,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    SkipSearchpointPayload,
)
from promptpotter.domain.cycle_index import CycleIndex
from promptpotter.domain.cycle_paths import CycleHop, Subject, sibling_cycle_id
from promptpotter.domain.cycle_state import (
    CYCLE_FACTS,
    CYCLE_INDEX,
    LEDGER_SPEND,
    OWN_ROUNDS,
    STANDING_ROUNDS,
    WALKED_ANSWERS,
    CycleState,
)
from promptpotter.domain.draft_edit import CampaignLayer, OptimizationOverrides
from promptpotter.domain.hierarchy import HierarchyCampaign, HierarchyCycle, HierarchyRound, entries_under
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.origin_panel import RoundEnding
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import ERROR_CATEGORY_INFO, RunPhase, StopOutcome, StopReason, stop_reason_outcome
from promptpotter.domain.pipeline_manifest import prompt_key
from promptpotter.domain.pipeline_schema import SCHEMA_RENAME_PARAM
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records import RECORDS
from promptpotter.domain.records.decision import OriginGatePass
from promptpotter.domain.records.lineage import ArmAct, CycleStart
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import RulerOwn
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.spend import SPEND_KIND_LABELS, Budget
from promptpotter.domain.spend_rollup import StopSpend
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import ArmOf, CampaignWalks, list_populations, load_population
from promptpotter.infrastructure.store.dataset_access import (
    FAMILY_FILE,
    MATERIALIZED_PANEL_FILE,
    install_dataset,
    resolve_dataset,
)
from promptpotter.infrastructure.store.io import read_yaml, rmtree_robust, write_yaml
from promptpotter.infrastructure.store.layout import (
    ROUND_GLOB,
    CycleLayout,
    inner_cycle_ledgers,
    inner_sandboxes_dir,
    round_number,
)
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.read_model import LedgerIndex, read_line, round_audits
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores, descend_store
from promptpotter.infrastructure.store.wallet_store import CHARGES_FILE
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import ErrorCategory
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.identity import default_identity
from promptpotter.shared.import_walk import imported_files
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterable, Iterator, Mapping, Sequence

    from promptpotter.application.session import Session
    from promptpotter.domain.stop import CycleResult
    from promptpotter.infrastructure.store.stores import Stores

DATASET = "justlogic/d234"
STAMP = "offline-run.json"
# The key a workspace went green under, written last, so a killed or rewritten one holds none.
GREEN = "green.key"
TRACE = "trace.json"
# What a leg's cycles served (`served_reads`), written beside its trace by the tree that ran it.
SERVED = "served.json"
# Beside `BEHAVIOUR_KEYS_FILE`, which names it: the L4 leg's inner half the estimator key hashes.
ESTIMATOR_CORPUS = "estimator_corpus.json"
# Each leg files the lines it ran into its own workspace, as `ran-lines-<pid>.json`.
RAN_LINES = "ran-lines"
CONTROLLED = ("controlled", "controlled-bare")
RESUMED = "resumed"
DIVERGED = "diverged"
REBASED = "rebased"
GATED = "gated"
# Potter with its crossover on: offspring added beside L1's by a draw and by an LLM host.
CROSSED = "crossed"
CROSSED_HOSTS = ("l1_generate", "l2_context")
CROSSED_OFFSPRING = 2
# L2 fires every round, a leg's premise pinned rather than left to the fake replies.
EVERY_L2 = {"l1_patience": 0}
# The two stalls `offline_world.py::FakeBackend.SKILL` scripts for potter fire L2 at this pacing.
SCRIPTED_L2 = {"l1_patience": 2}
# Spreads δ without saturating k: at 6 most rows clamp to always/never, every arm answers them
# alike, and θ reads `prior_pinned`; 4 holds a level on a draw blind to the ruler, 0 to 3 leave it too flat.
REBASE_HARDNESS = 4
# Each optimizer's warm straight run, the same pressed, and paused inside a walk then resumed: the
# press and the resume move the bill, never the record (`docs/developer/offline-run.md`).
WARM = "warm"
PRESSED = "pressed"
# A fixed depth, never `max`: the backend's ceiling is the machine's, so `max` presses another
# depth on another box and a trace would read the box.
PRESS = LookaheadPress(cells=4, abreast="all", auto=True)
# Potter's warm run reading its rolling race's calls as they return, pressed, paused inside a walk
# and resumed: the record hangs on arrival order, so the resume replays the order the run filed.
ARRIVED = "arrived"
CELL_USD = 0.002
# Potter's warm run pressed, its cells billed and landing apart, its cap lowered inside a walk to what
# the cells out bill and this many cells more, under what they hold: a stop on what a call out may
# cost lands that many bills short.
CAPPED = "capped"
# Potter's campaign on a metered account: its OpenRouter sends report tokens and no cost, as a key
# no rate prices does, beside cells billed at `CELL_USD`, so its bill is a floor.
UNPRICED = "unpriced"
CAPPED_CELLS = 2
CAPPED_LAG = 40
# Potter's warm run pressed and paused inside a walk, then resumed: what the press bought ahead and
# no turn took stays out of the campaign's own memory across the pause.
PRESSED_RESUMED = f"{PRESSED}-{RESUMED}"
# Each optimizer's warm run with an operator's skip at this cell of its first walk past the origin,
# and its twin paused on the cell after: the resume replays the skip at the depth it was pressed.
# It sits inside every optimizer's first walk: gepa's eliminator stops its first child on its third cell.
SKIPPED = "skipped"
SKIP_AT = 2
# Each optimizer's warm run graded under `every_adoption`: a pass per selection its line adopted.
EVERY = "every-adoption"
# The first optimizer's one-round campaign whose origin is re-scored into a noise band at round 0.
REPLICATED = "replicated"
REPLICATES = 2
# Each optimizer's warm run paused as its bench pass answers this cell, then resumed.
BENCHED = "bench-paused"
# `BENCHED`'s twin, whose resumed pass is refused past the cells it replayed.
BENCH_REFUSED = "bench-refused"
BENCH_PAUSE_AT = 6
# The crossed pair's origin errs on one row in this many, so the resume replays the parent's bar
# at the grade its live election charged.
CHARGED = 8
ARRIVAL = {"pobb": {"read_order": "arrival"}}
INTERRUPTED = {1: "interrupted", 2: "interrupted-twice"}
# Potter's straight campaign with invalid answers scripted by call, each on the rung that heals it:
# a re-ask, a repair, a salvaged refusal, a repair salvaged, a repair failing into a re-ask.
L4 = "l4"
# The L4 fixtures by `--l4` member: an outer potter campaign whose every cell runs an inner potter
# campaign on `DATASET`, in this world. `e2e` is the browser walk's; `pin` races its inner at the
# family's pin (`research/datasets/promptpotter-self/pin/`).
L4_FAMILY = "promptpotter-self"
L4_E2E, L4_PIN = "e2e", "pin"
# The inner benchmarks its search seats measure: two, so a round draws across them.
L4_BENCHMARKS = (DATASET, "justlogic/d234-held")
HEALED = "healed"
HEALS: dict[str, tuple[Heal, ...]] = {
    "L1CritiqueOutput_0": (Heal.EMPTY,),
    "L1GenerateOutput_0": (Heal.NONCOMPLIANT,),
    "L1GenerateOutput_1": (Heal.REFUSED,),
    "L1CritiqueOutput_1": (Heal.NONCOMPLIANT, Heal.REFUSED),
    "L2ContextOutput_0": (Heal.NONCOMPLIANT, Heal.NONCOMPLIANT),
}
UNHEALED_LEG = "unhealed"
# The optimizers whose race settles an arm FOR it once the survivors are known (CAPO's `locked_in`):
# the straight run must settle one, so the catch-up a locked arm owes is walked by the real loop.
LOCKS_IN = ("capo",)
# Each of them run straight again on a second `run_seed`: its bench lift and its settled path
# then read off two draws, never one.
SEEDED = "seed-1"
# Each optimizer racing on PoBB, run straight in an A/A world (`FakeBackend.even`): every arm it
# cuts is cut falsely, and the rate is read against its ε.
EVEN = "a-a"
POBB_RACES = ("capo-pobb",)
# Per optimizer, calls answered invalid on every send (by `requests/` name) and the mark its run
# records: L1 no candidates, an L2 fire a warning, a text node's child its parse failure.
UNHEALED: dict[str, dict[str, tuple[tuple[Heal, ...], str]]] = {
    "potter": {
        "L1GenerateOutput_0": ((Heal.NONCOMPLIANT,) * 3, PARSE_FAILURE_MALFORMED),
        # An empty answer is the provider's unless the clean re-ask reproduces it.
        "L1GenerateOutput_1": ((Heal.EMPTY, Heal.NONCOMPLIANT), PARSE_FAILURE_TOOLING),
        "L1GenerateOutput_2": ((Heal.EMPTY,) * 2, PARSE_FAILURE_MALFORMED),
        "L2ContextOutput_0": ((Heal.NONCOMPLIANT,) * 3, "layer_parse_failure"),
    },
    "capo": {
        "capo_init_164716606.0": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
        "capo_crossover_547430771.0": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
        "capo_crossover_1395829419.0": ((Heal.EMPTY,), PARSE_FAILURE_TOOLING),
    },
    "gepa": {
        "gepa_reflect_1270264589.0": ((Heal.EMPTY,), PARSE_FAILURE_TOOLING),
        "gepa_reflect_1276920231.0": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
    },
    "levi": {
        "levi_paradigm_shift_1980294598.0": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
        "levi_refine_1987354733.0": ((Heal.EMPTY,), PARSE_FAILURE_TOOLING),
    },
}


def data_root(leg: Path) -> Path:
    """A leg's outputs and the legs nested in it sit beside its run's data root, never in it: every
    entry lands its root, and a file no row names refuses the landing. Spelled long, as
    the run spells it, so a read under a deep home finds what the run wrote."""
    return Path(long_path(leg / "data"))


# The Ctrl+C contract is the pause and the resume, not the search: one round ends the cycle soonest.
TERMINAL_ROUNDS = 1
RESUME_APPENDS = ("phases", "run_phases", "arms", "rounds_entered", "standings")
# Which of a round's cells a launch paid and which it replayed: a cell row's `cached`, under the
# round picks that hold rows (`ROUND`).
CELL_ROWS, ROW_SPLIT = ("cells", "panel_cells"), ("cached",)
LABEL = "OFFLINE — fake optimizer LLM and fake backend; every number is synthetic"

BENCH: dict[str, Any] = {"sp_budget_origin": 14, "dataset_split": {"bench": 10, "demo": 10, "tolerance": 0}}
ROUND_CELLS = 20
# Paper configurations scaled to a few-hundred-row bank, so a race cuts within a few rounds.
SCALED: dict[str, dict[str, Any]] = {
    "blocks": {"config": {"block_size": 5, "max_blocks": 4}},
    "paired_t": {"config": {"alpha": 0.2}},
    "survival": {"config": {"size": 4}},
    "capo_init": {"config": {"size": 4, "k_max": 2}},
    "mating": {"config": {"offspring": 2}},
    "few_shot": {"config": {"k_max": 2}},
    "minibatch": {"config": {"pareto_size": 20}},
    "proxy_css": {"config": {"discovery": 40, "size": 10}},
    "levi_paradigm_shift": {"config": {"interval": 4}},
    "levi_seed": {"config": {"n_diverse_seeds": 2}},
    "map_elites": {"config": {"centroids": 8, "cvt_samples": 400}},
}


def stand_in_fetch(stores: Stores, samples: list[Sample], datasets: tuple[str, ...] = (DATASET,)) -> None:
    """The synthetic rows as the cut of each definition's own `source:`: no fetch reaches the hub."""
    for name in datasets:
        src = runnable_definition(resolve_dataset(stores, name)).source
        assert src is not None, f"{name} names a source"
        stores.tenant_datasets.record_cut(cut_identity(src), Bank.of(samples))


def synthetic_rows(n: int) -> list[Sample]:
    """JustLogic-shaped rows: no dataset download, and nothing licensed lands in the home."""
    rows = []
    for i in range(n):
        rng = random.Random(f"row:{i}")
        premises = ". ".join(" ".join(rng.sample(WORDS, 6)) for _ in range(3))
        rows.append(
            Sample(
                id=i,
                query=(
                    f"Premises:\n{premises}.\n\nClaim: row {i} {' '.join(rng.sample(WORDS, 5))}."
                    "\n\nIs the claim TRUE, FALSE, or Uncertain given the premises?"
                ),
                ground_truth=LABELS[draw("label", i) % len(LABELS)],
            )
        )
    return rows


def campaign_config(
    optimizer: str,
    rounds: int,
    *,
    bench_trigger: BenchTrigger,
    crossover: str | None = None,
    knobs: dict[str, dict[str, Any]] | None = None,
) -> CampaignConfig:
    raw = dict(dataset_campaign_block(runnable_definition(install_dataset(install_datasets_root(), DATASET))))
    raw.update(BENCH, bench_trigger=bench_trigger)
    opt = raw["optimization"]
    # The template's node overlay is written for the optimizer it selects, and only that one.
    templated = opt["optimizer"]
    # The clamp's seed is what each send carries; the draws follow `run_seed` (`Cycle.rng`).
    opt.update(
        budget={"usd": 1000.0, "rounds": rounds}, origin_gate="off", optimizer=optimizer, determinism={"seed": 0}
    )
    if optimizer != templated:
        roster = select_optimizer(bench_choice(optimizer), Root.from_env()).manifest.nodes
        opt["nodes"] = {node: block for node, block in SCALED.items() if node in roster}
    knobs = ({"escalation": SCRIPTED_L2} if optimizer == "potter" else {}) | (knobs or {})
    # The draw's host and the LLM host *crossover* names at once, drawing on one measured pool; an
    # L2 host fires every round, so each round past the first can add its children.
    if crossover:
        knobs |= {
            "mating": {"offspring": CROSSED_OFFSPRING},
            "l1_generate": {"recombine": CROSSED_OFFSPRING, "recombination_host": crossover},
            **({"escalation": EVERY_L2} if crossover == "l2_context" else {}),
        }
    sampler = select_optimizer(CampaignConfig.model_validate(raw).optimization, Root.from_env()).sampler
    # A round's cells, laid under the caller's knobs: a caller may narrow a round.
    sized = {} if sampler.size_knob is None else {sampler.name: {sampler.size_knob: ROUND_CELLS}}
    nodes = opt.setdefault("nodes", {})
    for node, config in [*sized.items(), *knobs.items()]:
        held = dict(nodes.get(node) or {})
        held["config"] = {**(held.get("config") or {}), **config}
        nodes[node] = held
    return CampaignConfig.model_validate(raw)


def stated(config: CampaignConfig) -> CampaignLayer:
    """*config* as a door states it: the layer `ConfigLayers.stating` lays over `defaults.yaml`."""
    layer: CampaignLayer = CampaignLayer.model_validate(config.model_dump(mode="json", exclude_unset=True))
    return layer


def text_templates(config: CampaignConfig) -> dict[str, str]:
    return rendered(select_optimizer(config.optimization, Root.from_env()))


@contextlib.contextmanager
def edited_proposer(config: CampaignConfig) -> Iterator[None]:
    """The proposer's template edited in the install's shadow of its manifest, as an operator's
    edit lands (`optimizer_manifest.py::manifest_file`); appended, so the fake still knows the
    node by its template's opening."""
    root = Root.from_env()
    selected = select_optimizer(config.optimization, root)
    node = selected.proposer
    node_config = selected.node_config(node)
    key = prompt_key(node_config)
    held = running_prompt(node, node_config, selected.manifest)
    for directory in selected.directories:
        authored = yaml.safe_load(manifest_file(root, directory).read_text(encoding="utf-8"))
        if key in (authored.get("resolved_prompts") or {}):
            break
    else:
        raise SystemExit(f"offline run: no manifest {selected.name!r} reads holds {key!r}")
    authored["resolved_prompts"][key]["problem_description"] = f"{held.problem_description}\n\nEdited on resume."
    shadow = root.home / "optimizers" / directory.name / "pipeline.yaml"
    shadow.parent.mkdir(parents=True, exist_ok=True)
    shadow.write_text(yaml.safe_dump(authored, sort_keys=False, allow_unicode=True), "utf-8")
    try:
        if manifest_file(root, directory) != shadow:
            raise SystemExit(f"offline run: the install's manifest shadow {shadow} is not read")
        yield
    finally:
        shadow.unlink()


def closed_a_round(stores: Stores, hop: CycleHop) -> bool:
    ledger = stores.campaigns.layout(hop).ledger
    return any(r.get("record_type") == "round_closed" for r in _jsonl(ledger))


def forked_at_init(stores: Stores, parent: CycleHop, fork: CycleHop) -> None:
    if fork == parent:
        raise SystemExit("offline run: a diverged resume ran on in the cycle it diverged from")
    layout = stores.campaigns.layout(parent)
    rebased = [
        r
        for r in _jsonl(layout.ledger)
        if r.get("record_type") == "run_phase" and r["state"].get("stop_reason") == StopReason.REBASED
    ]
    if [r["spend"] is not None for r in rebased] != [True]:
        raise SystemExit(f"offline run: the parent ended on {rebased}, not one REBASED with spend")
    if producer_lock.cycle_held(layout.cycle_dir):
        raise SystemExit("offline run: the fork left its parent's producer lock held")
    last = layout.readout.read_text(encoding="utf-8").rstrip().splitlines()[-1]
    if fork.cycle_id not in last:
        raise SystemExit(f"offline run: the parent's readout ends {last!r}, naming no fork")
    if not closed_a_round(stores, fork):
        raise SystemExit("offline run: the fork closed no round of its own")
    print(f"diverged at run init: {parent.cycle_id} REBASED onto {fork.cycle_id}, which ran on")


async def forked_twice(stores: Stores, fork: CycleHop, rounds: int) -> None:
    """An operator fork off the divergence fork, then one off that: one campaign, four cycles."""
    # Each cut leaves the fork a round of its own to close under the campaign's rounds cap.
    for from_round in (rounds - 2, rounds - 1):
        asked = ForkCyclePayload(
            campaign_id=fork.campaign_id, cycle_id=fork.cycle_id, round=from_round, keep_rounds=True
        )
        fork = cut_operator_fork(stores, asked, operator_start(stores, asked, CycleStart()))
        supersede_parent(stores, fork)
        session, result = await run_campaign(fork, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
        ended = stop_reason_outcome(result.end.reason).exit_code or session.hop != fork
        if ended or not closed_a_round(stores, fork):
            raise SystemExit(f"offline run: the fork from round {from_round} ended {result.end.reason}")
    print(f"forked twice: {fork.cycle_id} is a fork of a fork")


@dataclass(frozen=True)
class Harness:
    """Every network edge one act's campaigns reach, answered in-process."""

    llm: ByCallIdentity
    backend: FakeBackend
    router: Router

    @classmethod
    def installed(
        cls,
        out: Path,
        templates: dict[str, str],
        samples: list[Sample],
        *,
        crossing: bool,
        hardness: int = 0,
        cell_usd: float = 0.0,
    ) -> Harness:
        router = Router.idle()
        llm = router.scripted(
            out / "requests", templates, samples, crossing=crossing, hardness=hardness, cell_usd=cell_usd
        )
        install_network(router)
        return cls(llm, router.backend, router)


async def run_one(
    optimizer: str,
    workspace: Path,
    *,
    rounds: int,
    rows: int,
    out: Path | None = None,
    framing: bool = True,
    pause_after: int | None = None,
    pause_in_walk: int | None = None,
    bench_trigger: BenchTrigger = "at_end",
    diverge: bool = False,
    crossover: str | None = None,
    heal: bool = False,
    unhealed: bool = False,
    hardness: int = 0,
    press: bool = False,
    arrival: bool = False,
    charged: bool = False,
    skip_at: int | None = None,
    skip_resumed: bool = False,
    origin_replicates: int | None = None,
    pause_in_bench: bool = False,
    refuse_in_bench: bool = False,
    cell_usd: float = 0.0,
    cap_in_walk: int | None = None,
    unpriced: bool = False,
    run_seed: int | None = None,
    even: bool = False,
) -> tuple[Path, str]:
    """The archive is the workspace's, never *out*'s: campaigns in one process share it.
    *pause_after* pauses at that round's boundary; *pause_in_walk* at the first cell that round
    measures, its walk banked, so the resume replays the walk and runs no proposer; *press* presses
    `PRESS` as the first cell is answered; *arrival* lays `ARRIVAL`; *charged* answers one in `CHARGED`
    of the origin's rows as the pipeline's error, a miss its bar is charged; *skip_at* skips the arm
    walking at that cell of the first walk past the origin (`skipping`), *skip_resumed* pausing on
    the cell after and resuming; *origin_replicates* re-scores the origin's round-0 rows that many
    times into its noise band; *pause_in_bench* pauses inside the bench pass (`pausing_in_bench`)
    and resumes; *cell_usd* is what each cell the backend answers is billed; *cap_in_walk* lowers
    the cap inside a walk of that round on, its cells landing `CAPPED_LAG` apart (`capping`);
    *unpriced* has its OpenRouter sends report no cost (`UNPRICED`)."""
    out = workspace if out is None else out
    config = campaign_config(
        optimizer, rounds, bench_trigger=bench_trigger, crossover=crossover, knobs=ARRIVAL if arrival else None
    )
    if not framing:
        config = config.model_copy(update={"task_framing": "off"})
    if origin_replicates is not None:
        config = config.model_copy(update={"origin_replicates": origin_replicates})
    if run_seed is not None:
        config = config.model_copy(update={"run_seed": run_seed})
    samples = synthetic_rows(rows)
    harness = Harness.installed(
        out, text_templates(config), samples, crossing=crossover is not None, hardness=hardness, cell_usd=cell_usd
    )
    harness.router.llm.openrouter_reports = not unpriced
    if heal:
        harness.llm.heals = HEALS
    harness.backend.origin_errors = CHARGED if charged else 0
    harness.backend.even = even
    if cap_in_walk is not None:
        harness.backend.lag = CAPPED_LAG
    if unhealed:
        harness.llm.unhealed = {key: sent for key, (sent, _) in UNHEALED[optimizer].items()}

    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    acts = [
        *([pressing(stores)] if press else []),
        *([pausing_in_walk(stores, pause_in_walk)] if pause_in_walk is not None else []),
        *([skipping(stores, skip_at, then_pause=skip_resumed)] if skip_at is not None else []),
        *([pausing_in_bench(stores, rounds)] if pause_in_bench else []),
        *([capping(stores, harness.backend, workspace, cap_in_walk)] if cap_in_walk is not None else []),
    ]

    async def acting() -> None:
        for act in acts:
            await act()

    harness.backend.before_answer = acting if acts else None
    session, result = await run_campaign(
        DATASET,
        stated(config),
        stores=stores,
        readout_sink=print,
        budget=Budget(),
        step_rounds=pause_after,
        mode=RunMode(),
    )
    harness.backend.before_answer = None
    if pause_after is not None or pause_in_walk is not None or skip_resumed or pause_in_bench:
        if result.end.reason != StopReason.PAUSED:
            raise SystemExit(f"offline run: {optimizer} ended {result.end.reason}, never paused")
        # The resume reads its rounds off the ledger and the archive: their checkouts are gone.
        shutil.rmtree(stores.campaigns.layout(session.hop).rounds)
        paused = session.hop
        if refuse_in_bench:
            # A cell the paused pass banked replays off the archive: only the rest are refused.
            said = {"detail": "Unsupported value: 'reasoning_effort' does not support 'high' here."}
            harness.backend.faults["/matches"] = [httpx.Response(400, json=said)] * len(samples)
        with edited_proposer(config) if diverge else contextlib.nullcontext():
            session, result = await run_campaign(
                paused,
                stores=stores,
                readout_sink=print,
                budget=Budget(),
                mode=RunMode(on_divergence=OnDivergence.FORK if diverge else OnDivergence.HALT),
            )
            if diverge:
                forked_at_init(stores, paused, session.hop)
                await forked_twice(stores, session.hop, rounds)
    cycle = await banked(stores, session, result, harness, out, name=optimizer, bench_trigger=bench_trigger)
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")
    return cycle, session.campaign_id


def _run_hop(stores: Stores) -> CycleHop:
    (campaign,) = stores.campaigns.list_campaigns(lifecycle="all")
    return campaign.root_hop


async def _pressed(stores: Stores, payload: CommandPayload) -> None:
    """*payload* pressed at the terminal, as an operator presses it."""
    await (await host_dispatcher(stores)).dispatch(CommandCall(payload, door=Door.TERMINAL))


def _walk_banked(stores: Stores, at: int | None, from_round: int) -> bool:
    """A cell answered in a round from *from_round* on whose walk banked: a cell measured inside a
    walk, or replayed, is none."""
    if at is None or at < from_round:
        return False
    return stores.campaigns.standing_rounds(_run_hop(stores), moment=None).proposals.get(at) is not None


def _paused(hop: CycleHop, reason: str) -> PauseCyclePayload:
    return PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, reason=reason)


def pausing_in_walk(stores: Stores, round_num: int) -> Callable[[], Awaitable[None]]:
    """The pause an operator presses as the first cell is answered of a round from *round_num* on
    whose walk banked."""
    asked = False

    async def pause() -> None:
        nonlocal asked
        if asked or not _walk_banked(stores, current_round(), round_num):
            return
        asked = True
        await _pressed(stores, _paused(_run_hop(stores), "offline: inside a walk"))

    return pause


def pausing_in_bench(stores: Stores, rounds: int) -> Callable[[], Awaitable[None]]:
    """The pause an operator presses as the end's bench pass, every one of *rounds* closed,
    answers its `BENCH_PAUSE_AT`-th cell."""
    answered = 0

    async def pause() -> None:
        nonlocal answered
        hop = _run_hop(stores)
        if max(stores.campaigns.standing_rounds(hop, moment=None).rounds, default=0) < rounds:
            return
        answered += 1
        if answered == BENCH_PAUSE_AT:
            await _pressed(stores, _paused(hop, "offline: inside a bench pass"))

    return pause


def skipping(stores: Stores, skip_at: int, *, then_pause: bool) -> Callable[[], Awaitable[None]]:
    """The skip an operator presses as the *skip_at*-th cell is answered of the first walk past the
    origin that banked, cutting the arm it walks; *then_pause*, a pause on the cell after, inside
    that walk, so the resume replays the skipped arm."""
    answered = 0

    async def skip() -> None:
        nonlocal answered
        if not _walk_banked(stores, current_round(), 1):
            return
        answered += 1
        hop = _run_hop(stores)
        if answered == skip_at:
            await _pressed(stores, SkipSearchpointPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id))
            if then_pause:
                await _pressed(stores, _paused(hop, "offline: past a skip"))

    return skip


def pressing(stores: Stores) -> Callable[[], Awaitable[None]]:
    """`PRESS`, pressed by an operator as the run's first cell is answered, standing every round."""
    pressed = False

    async def press() -> None:
        nonlocal pressed
        if pressed:
            return
        pressed = True
        hop = _run_hop(stores)
        await _pressed(
            stores, SetSampleLookaheadPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, **PRESS.model_dump())
        )

    return press


def capping(stores: Stores, backend: FakeBackend, workspace: Path, round_num: int) -> Callable[[], Awaitable[None]]:
    """The cap an operator lowers as a cell is answered of a round from *round_num* on whose walk
    banked, two or more of its cells out and every cell it launched sent (one launched and not yet
    held would be refused at its hold): to what the run's book counts, what the cells out bill and
    `CAPPED_CELLS` cells more, under what the cells out hold."""
    asked, answered = False, Counter[int | None]()

    async def cap() -> None:
        nonlocal asked
        at = current_round()
        sent = sum(asking == at for *_, asking in backend.sent)
        out, answered[at] = sent - answered[at], answered[at] + 1
        if asked or out < 2 or not _walk_banked(stores, at, round_num):
            return
        ledger = leg_ledger(workspace)
        if sum(r.get("record_type") == "sample_started" and r["round"] == at for r in ledger) > sent:
            return
        asked = True
        # The act runs in the run's context: the book is the run's own.
        counted = require_spend_book("a lowered cap").count().counted.usd_amount
        usd = counted + (out + CAPPED_CELLS) * backend.cell_usd
        await _pressed(stores, ChangeRunLimitsPayload(**_run_hop(stores).model_dump(), budget=Budget(usd=usd)))

    return cap


def outside_the_fence(capture: Path, bank: Iterable[str]) -> list[str]:
    """The captured requests reading a bank row outside the dataset fence: a row is data, never an
    instruction, wherever an optimizer quotes it (a row, a failure, a critique's evidence)."""
    stems = [" ".join(query.split())[:40] for query in bank]
    unfenced = []
    for sent in sorted(capture.iterdir()):
        messages = json.loads(sent.read_text(encoding="utf-8"))["request"]["messages"]
        text = " ".join(" ".join(m["content"].split()) for m in messages if isinstance(m.get("content"), str))
        head, *fenced = text.split(FENCE_OPEN_PREFIX)
        outside = head + "".join(part.partition(FENCE_CLOSE)[2] for part in fenced)
        if any(stem in outside for stem in stems):
            unfenced.append(sent.name)
    return unfenced


async def banked(
    stores: Stores,
    session: Session,
    result: CycleResult,
    harness: Harness,
    out: Path,
    *,
    name: str,
    bench_trigger: BenchTrigger,
) -> Path:
    """Checks one campaign's run, then writes its `BehaviourTrace` to *out*."""
    if stop_reason_outcome(result.end.reason).exit_code:
        raise SystemExit(f"offline run: {name} ended {result.end.reason}")
    beside = sorted(
        f"{node.name}.{key}"
        for node in session.bound_resolution.chain.declared_nodes
        for key in node.param_keys
        if key not in node.prompt_fields
    )
    arm = isinstance(session.purpose, Compare)
    if arm and beside:
        raise SystemExit(f"offline run: arm {name} searched {beside} beside its prompt")
    stores.campaigns.update_campaign(session.campaign_id, label=LABEL)
    cycle = Path(stores.campaigns.cycle_dir(session.hop))
    spend = stores.campaigns.spend(session.hop, LEDGER_SPEND).spend
    backend = harness.backend
    # Its two prices, its cells' and its OpenRouter sends': anything else answering with a cost, or
    # a bill counted twice or never, is a wrong world.
    # A cycle's spend carries what the cycles it was cut from spent, never a fork cut off it: the
    # sends its line of parents paid, each on its own cycle's ledger.
    line: set[Path] = set()
    at: str | None = cycle.name
    while at is not None:
        line.add(cycle.parent / at)
        at = _cycle_index(cycle.parent / at).parent_cycle_id
    sends = sum(usd for payer, usd in harness.router.llm.billed if payer and payer.parents[1] in line)
    if not isclose(billed := spend.total_used_usd, priced := backend.cells * backend.cell_usd + sends, abs_tol=1e-9):
        raise SystemExit(
            f"offline run billed ${billed}: its backend answered ${priced - sends} of cells, its LLM ${sends} of sends"
        )
    bench, searched_cells = result.bench, backend.cells
    # An arm is minted `at_end` whatever its config says, so only an ordinary campaign waits.
    if bench_trigger == "manual" and not arm:
        sent = spend.by_kind["bench"]
        if sent.incurred_usd or sent.input_tokens or sent.output_tokens:
            raise SystemExit(f"offline run: a manual launch of {name} sent bench cells")
        if bench.status.state != "not_asked" or not bench.status.can_run:
            raise SystemExit(f"offline run: a manual launch of {name} serves {bench}")
        call = CommandCall(HeldOutPayload(campaign_id=session.hop.campaign_id), door=Door.TERMINAL)
        bench = (await (await host_dispatcher(stores)).answer(held_out, call)).result
    decisions = extract(cycle, bench)
    # An L4 outer's inner campaigns, as a set keyed by each one's cell: cells measured at once land
    # in any order, and what a campaign decided is never what orders it.
    nested = list(inner_sandboxes_dir(Root.from_env().projects_root).glob("*/*/campaigns/*/cycles/*"))
    if len(inner := {_inner_key(c): extract(c, None) for c in nested}) != len(nested):
        raise SystemExit(f"offline run: {len(nested)} inner campaigns share {len(inner)} cells")
    if inner:
        decisions["inner"] = [inner[cell] for cell in sorted(inner)]
    decisions["harness"] = {
        "stop_reason": str(result.end.reason),
        "unrouted": sorted(harness.router.unrouted),
        "llm_calls": dict(sorted(harness.llm.calls.items())),
        "backend_cells": searched_cells,
        "bench_cells_asked_for": backend.cells - searched_cells,
    }
    capture = harness.llm.capture
    assert capture is not None, "a harness captures every request it answers"
    captured = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(capture.iterdir())}
    if unfenced := outside_the_fence(capture, harness.backend.truth):
        raise SystemExit(f"offline run: {name} sent a bank row outside the fence in {unfenced}")
    for minted in sorted(cycle.parent.iterdir()):
        _rounds_are_the_folds(minted)
    asked = harness.llm.inner
    BehaviourTrace(
        world=WORLD,
        decisions=decisions,
        requests={n: h for n, h in captured.items() if n not in asked},
        cycle=cycle.name,
        inner_requests={n: h for n, h in captured.items() if n in asked},
    ).write(out, cycle)
    return cycle


def _moved(now: Any, then: Any, path: str, depth: int) -> list[str]:
    """The paths, *depth* levels deep, where two traces' parts differ; a part one side lacks moved."""
    if now == then:
        return []
    if depth and isinstance(now, dict) and isinstance(then, dict):
        return [
            moved
            for key in sorted(now.keys() | then.keys())
            for moved in _moved(now.get(key), then.get(key), f"{path}.{key}", depth - 1)
        ]
    if depth and isinstance(now, list) and isinstance(then, list) and len(now) == len(then):
        return [
            moved
            for i, (a, b) in enumerate(zip(now, then, strict=True))
            for moved in _moved(a, b, f"{path}[{i}]", depth - 1)
        ]
    return [path]


@dataclass(frozen=True)
class BehaviourTrace:
    """What one optimizer's run decided, canonical (`extract`), the race standings among them, and
    the hash of each optimizer request it sent, in the world `offline_world.py::WORLD` names; an
    L4 outer's inner campaigns' requests apart from its own, as their decisions are; and the cycle
    it ran, whose derived files (`derived_files`) the judge reads off disk at each comparison, a
    second verdict no fingerprint reads."""

    world: str
    decisions: dict[str, Any]
    requests: dict[str, str]
    cycle: str
    inner_requests: dict[str, str] = dataclasses.field(default_factory=dict)

    @classmethod
    def read(cls, workspace: Path) -> BehaviourTrace:
        return cls(**json.loads((workspace / TRACE).read_text(encoding="utf-8")))

    def write(self, out: Path, cycle: Path) -> None:
        """The trace, and beside it what the campaign of *cycle* served (`served_reads`)."""
        out.mkdir(parents=True, exist_ok=True)
        for name, doc in ((TRACE, dataclasses.asdict(self)), (SERVED, served_reads(cycle))):
            dumped = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False)
            (out / name).write_text(dumped + "\n", encoding="utf-8")

    def moved(self, earlier: BehaviourTrace) -> list[str]:
        def sent(name: str, now: dict[str, str], then: dict[str, str]) -> list[str]:
            moved = [n for n in now.keys() | then.keys() if now.get(n) != then.get(n)]
            return [f"{name} ({len(moved)} of {len(now)})"] if moved else []

        return [
            *(["world"] * (self.world != earlier.world)),
            *_moved(self.decisions, earlier.decisions, "decisions", 2),
            *sent("requests", self.requests, earlier.requests),
            *sent("inner_requests", self.inner_requests, earlier.inner_requests),
        ]

    def derived(self, workspace: Path) -> dict[str, dict[str, str]]:
        """Its cycles' derived files as this tree's judge reads them, whatever tree ran them: a
        digest stored at the run would compare two judges, and a judge fix would move every leg.
        *workspace* holds the trace: its leg's own, or an output beside the data root of the leg
        that ran it (`data_root`), as a controlled arm's is, so the nearest data root holds it."""
        leg = next(w for w in (workspace, *workspace.parents) if Path(data_root(w)).is_dir())
        found = list(Path(data_root(leg)).glob(f"projects/*/campaigns/*/cycles/{self.cycle}"))
        if len(found) != 1:
            raise SystemExit(f"offline run: {leg} holds {len(found)} cycles {self.cycle}")
        served = json.loads((workspace / SERVED).read_text(encoding="utf-8"))
        return derived_files(found[0], served)

    def inner_half(self) -> list[Any]:
        """What an L4 cell's number reads: its inner campaigns alone, never the outer that asked."""
        return [self.decisions["inner"], self.inner_requests]


async def run_rebasing(workspace: Path, *, rounds: int, rows: int) -> None:
    """Potter resumed with `--from` under an L2 proposing the same fork at every fire: only the
    first changes something, and the line's forks spend one round budget between them."""
    # L2 fires every round, so the fork owes nothing to whether the fake replies happen to stall;
    # no arm stops short, so the ruler a rewind needs spans the rows whatever PoBB would cut.
    config = campaign_config(
        "potter", rounds, bench_trigger="manual", knobs={"escalation": EVERY_L2, "pobb": {"epsilon_stop": False}}
    )
    samples = synthetic_rows(rows)
    router = Router.idle()
    # A rewind lands on a round holding a θ level, which only a ruler spanning the rows gives.
    llm = router.scripted(workspace / "requests", text_templates(config), samples, hardness=REBASE_HARDNESS)
    router.backend.nodes = {"llm_only": RENAMING_NODE}
    install_network(router)
    # The family as the wheel ships it, its node declaring the graph's rename lever, which its wire withholds.
    family = DATASET.split("/")[0]
    tier = shutil.copytree(install_datasets_root() / family, workspace / "datasets" / family)
    held = read_yaml(tier / FAMILY_FILE)
    lever = RENAMING_NODE["optimizer"]
    held["pipeline"]["nodes"]["llm_only"]["optimizer"] |= {
        "param_keys": [*held["pipeline"]["nodes"]["llm_only"]["optimizer"]["param_keys"], SCHEMA_RENAME_PARAM],
        "param_types": lever["param_types"],
    }
    write_yaml(tier / FAMILY_FILE, held)
    stores = build_stores(default_identity(), root=Root.from_env(), install_datasets_root=tier.parent)
    stand_in_fetch(stores, samples)
    # The first campaign banks the rows the second's ruler is fit on; the second pauses at 1.
    banked: list[str] = []
    for step_rounds in (None, 1):
        session, _ = await run_campaign(
            DATASET,
            stated(config),
            stores=stores,
            readout_sink=print,
            budget=Budget(),
            step_rounds=step_rounds,
            mode=RunMode(),
        )
        banked.append(session.campaign_id)
    llm.rebasing = True
    session, _ = await run_campaign(
        session.hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode(from_round=1)
    )
    cycles = dict(stores.campaigns.campaign_cycles(session.campaign_id))
    forks = [index for index in cycles.values() if index.parent_cycle_id is not None]
    if not forks:
        raise SystemExit("offline run: a fork that changes the config minted no fork")
    ended = [
        stores.campaigns.read(hop, CYCLE_FACTS, moment=None).stop_reason
        for hop, index in cycles.items()
        if index.parent_cycle_id is not None
    ]
    if any(r is None or stop_reason_outcome(r).exit_code for r in ended):
        raise SystemExit(f"offline run: a rebase's fork re-applied the operator's rewind: {ended}")
    spent = sum(
        1
        for hop, index in cycles.items()
        for rnd in stores.campaigns.standing_rounds(hop, moment=None).rounds
        if rnd >= (1 if index.cut_round is None else index.cut_round)
    )
    if spent > rounds:
        raise SystemExit(f"offline run: the line's forks ran {spent} rounds on a budget of {rounds}")
    final = stores.campaigns.read(session.hop, CYCLE_FACTS, moment=None).stop_reason
    if final in (None, StopReason.REBASED):
        raise SystemExit(f"offline run: the line still reads {final}")
    sent = [json.loads(p.read_text())["request"] for p in (workspace / "requests").glob("L1Gen*")]
    if not any(L2_STEER.items() <= request.items() for request in sent):
        raise SystemExit(f"offline run: L2's steer {L2_STEER} reached no L1 send")
    if any(SCHEMA_RENAME_PARAM in json.dumps(request) for request in sent):
        raise SystemExit(f"offline run: an L1 send offered {SCHEMA_RENAME_PARAM}, a lever the node's wire withholds")
    print(f"rebased {len(forks)} times, {spent} of {rounds} rounds spent, line ended {final}")
    line = Path(stores.campaigns.cycle_dir(session.hop))
    decisions = extract(line, None)
    labels = _fork_labels(line)
    # The fork count and what each fork unlocked, by the rounds its line was cut at.
    decisions["rebase"] = {
        labels[c.name]: _jsonl(c / ".runtime" / "cycle_events.jsonl")[0]["start"]["config_overrides"]
        for c in line.parent.iterdir()
        if c.name in labels
    }
    BehaviourTrace(
        world=WORLD,
        decisions=decisions,
        requests={
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted((workspace / "requests").iterdir())
        },
        cycle=line.name,
    ).write(workspace, line)
    await hold_up_doors(stores, session.hop, list(cycles))
    spread_reads_the_selection(stores, [hop for c in banked for hop, _ in stores.campaigns.campaign_cycles(c)])


def spread_reads_the_selection(stores: Stores, hops: Iterable[CycleHop]) -> None:
    """At each election past a pick, a sample only C0 measured reads no miss of the selection
    the line stands on: the spread reads the headline's cells, never every candidate's."""
    only_c0 = 0
    for hop in hops:
        lines = list(_jsonl(stores.campaigns.layout(hop).ledger))

        def crowned(r: dict[str, Any]) -> bool:
            return (e := r.get("election")) is not None and e["ending"] == RoundEnding.CROWNED

        elections = [at for at, r in enumerate(lines, 1) if r.get("record_type") == "round_closed"]
        for at in elections:
            past = lines[:at]
            if not any(r.get("record_type") == "round_closed" and crowned(r) for r in past):
                continue
            log = DatasetCellsParams(
                name=DATASET, scope="cycle", campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, at=at, limit=1000
            )
            read = log.logged(log.scoped(stores))
            label = {c.key: c.label for c in read.candidates}
            seen: dict[int, set[str]] = {}
            for cell in read.cells:
                if cell.fitness is not None:
                    seen.setdefault(cell.position, set()).add(label[cell.candidate])
            c0_only = [s for s in read.samples if seen.get(s.position) == {"C0"}]
            if missed := [s.position for s in c0_only if s.hit_spread == "never"]:
                raise SystemExit(
                    f"offline run: {hop.cycle_id} at {at} reads {missed}, which only C0 measured, "
                    "as missed by the selection"
                )
            only_c0 += len(c0_only)
    # No floor on the count: the parent reads only its round's draw, which every uncut arm walks.
    print(f"the spread read {only_c0} samples only C0 measured as none of the selection's")


async def hold_up_doors(stores: Stores, hop: CycleHop, line: list[CycleHop]) -> None:
    """The line's warm ruler separates arms, so each door reads the promotion's hold off one
    served round: the readouts of *line* name every hold the last close's series reads (a close's
    round block reads its own), the embedded and MCP reads of *hop* serve it."""
    embedded = await answer_read(CycleDashboardParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id), stores)
    assert isinstance(embedded, ServedDashboard), "the dashboard read serves the dashboard"
    asked = {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id}
    mcp = await HostSession(Caller(stores)).answer(CallTool(ReadKind.CYCLE_DASHBOARD, asked))
    readout = "".join(stores.campaigns.layout(at).readout.read_text("utf-8") for at in line)
    served = [r.model_dump(mode="json", include={"hold_up"}) for r in embedded.rounds]
    hosted = json.loads(json.dumps(mcp.value))["rounds"]
    if served != [{"hold_up": r["hold_up"]} for r in hosted]:
        raise SystemExit("offline run: the MCP and embedded doors read two holds")
    held = [r.hold_up for r in embedded.rounds if r.hold_up is not None]
    said = {"hold_up": bool(held), "held up": all(f"held up: the promotion holds {h.text} " in readout for h in held)}
    if missing := [name for name, read in said.items() if not read]:
        raise SystemExit(f"offline run: the separating round's doors read no {missing}")
    print(f"hold read at every door: {len(held)} promotions held up")


async def run_gated(optimizer: str, workspace: Path, *, rows: int) -> None:
    """An origin the backend refused whole halts at the gate. Resumed still refused, the resume is
    the operator's override, banked once, each cell its origin walk sends sent once; resumed once it answers,
    the origin passes on health, each lost cell re-sent once, on no fork. Broken first: the archive
    then holds no answer to replay."""
    refused = 0
    config = campaign_config(optimizer, 1, bench_trigger="at_end")
    gated = config.optimization.model_copy(update={"origin_gate": "strict"})
    config = config.model_copy(update={"optimization": gated})
    samples = synthetic_rows(rows)
    router = Router.idle()
    router.scripted(workspace / "requests", text_templates(config), samples)
    backend = router.backend
    install_network(router)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)

    def passes(hop: CycleHop) -> list[str]:
        decided = stores.campaigns.standing_rounds(hop, moment=None).decisions.get(0, [])
        return [d.inputs.by for d in decided if isinstance(d.inputs, OriginGatePass)]

    for fixed in (False, True):
        backend.down, backend.sent = True, []
        session, result = await run_campaign(
            DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
        )
        hop, lost = session.hop, {(prompt, query) for prompt, query, _ in backend.sent}
        if result.end.reason != StopReason.ORIGIN_GATE or passes(hop):
            raise SystemExit(f"offline run: a refused origin ended {result.end.reason}")
        backend.down, backend.sent = not fixed, []
        session, result = await run_campaign(hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
        said = f"resumed {'answering' if fixed else 'still refused'}"
        if result.end.reason == StopReason.ORIGIN_GATE:
            raise SystemExit(f"offline run: {said}, the origin halted at the gate again")
        if passes(hop) != ([] if fixed else ["resume"]):
            raise SystemExit(f"offline run: {said}, round 0 banked passes {passes(hop)}")
        if not fixed:
            # Round 0's walk, before the loop opens round 1: one send of a cell is its attempts,
            # and a second send of it would exceed them.
            attempts = Counter((p, q) for p, q, at in backend.sent if at in (None, 0))
            if twice := sorted(q for (_, q), n in attempts.items() if n > SEND_ATTEMPTS):
                raise SystemExit(f"offline run: {said}, round 0 sent cells {twice} twice")
            refused = len(attempts)
            continue
        # The origin's every send: its lost cells, then those its walk never sent, each once.
        origin = {prompt for prompt, _ in lost}
        resent = [(p, q) for p, q, _ in backend.sent if p in origin]
        if len(resent) != len(set(resent)) or not lost <= set(resent):
            raise SystemExit(f"offline run: {said}, {len(resent)} origin sends re-measured {len(lost)} lost cells")
        cycles = stores.campaigns.campaign_cycles(hop.campaign_id)
        if session.hop != hop or len(dict(cycles)) != 1:
            raise SystemExit(f"offline run: {said}, the origin was re-measured onto a fork")
        if stop_reason_outcome(result.end.reason).exit_code:
            raise SystemExit(f"offline run: {said}, the line ended {result.end.reason}")
        print(
            f"gated halts twice; the override banked once, its origin walk sending {refused} "
            f"cells once each; the fixed origin sent its {len(lost)} lost cells once "
            f"({len(resent)} origin sends) and ran on to {result.end.reason}"
        )


def mixed_panel(stores: Stores, dataset: str) -> None:
    """The fixture's panel as a source recipe would materialize it into the tenant tier, two search
    seats on each of `L4_BENCHMARKS`: a round's draw spreads over them, its walk interleaves them
    (`members.py::AdaptiveQueue.draw`) and the origin panel seats each, as no one-benchmark panel can."""
    definition = read_dataset_definition(resolve_dataset(stores, dataset))
    assert definition is not None and definition.panel is not None, f"{dataset} owns a panel"
    search = [
        {"kind": "seat", "id": f"{name.replace('/', '-')}/seed-{seed}", "inner_dataset": name, "run_seed": seed}
        for name in L4_BENCHMARKS
        for seed in (0, 1)
    ]
    held = {"kind": "seat", "id": "justlogic-d234/seed-2", "held_out": True, "run_seed": 2}
    panel = {**definition.panel, "tasks": [*search, held]}
    materialized = stores.tenant_datasets.materialized_panel_dir(dataset)
    write_yaml(materialized / MATERIALIZED_PANEL_FILE, panel)


async def run_l4(workspace: Path, member: str, *, rows: int) -> None:
    """*member*'s knobs, its spend cap lifted and its draws seeded: the inner runs execute the
    optimizer code a change touches, and the outer trace reads what they measured."""
    dataset = f"{L4_FAMILY}/{member}"
    stores = build_stores(default_identity(), root=Root.from_env())
    samples = synthetic_rows(rows)
    stand_in_fetch(stores, samples, L4_BENCHMARKS)
    mixed_panel(stores, dataset)
    raw = dict(dataset_campaign_block(runnable_definition(resolve_dataset(stores, dataset))))
    opt = raw["optimization"]
    opt.update(budget={**opt["budget"], "usd": 1000.0}, determinism={"seed": 0})
    # A round draws all four search seats, spread by benchmark: its walk interleaves them.
    opt["nodes"]["adaptive_queue"]["config"].update(sp_budget_round=4, strata="dataset")
    config = CampaignConfig.model_validate(raw)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    harness.router.llm.says = throttled_once(harness.router.llm.says)
    session, result = await run_campaign(
        dataset, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
    )
    await banked(stores, session, result, harness, workspace, name=workspace.name, bench_trigger=config.bench_trigger)
    askers = {asker for asker, _, _ in harness.llm.turns if asker}
    heard = Counter(
        line["record_type"]
        for ledger in Root.from_env().home.glob("**/.runtime/cycle_events.jsonl")
        for line in _jsonl(ledger)
        if line["record_type"] in ("provider_hold", "provider_eased")
    )
    if heard["provider_hold"] != 1 or heard["provider_eased"] != 1:
        raise SystemExit(f"offline run: {workspace.name}'s one 429 was heard as {dict(heard)}, not one hold eased")
    print(
        f"{workspace.name} outer {result.end.reason}: {len(askers)} inner campaigns asked, "
        f"{harness.backend.cells} inner cells measured, one provider hold eased"
    )


def run_terminal(optimizer: str, workspace: Path, verb: str, *, rounds: int, rows: int, interrupts: int) -> None:
    config = campaign_config(optimizer, rounds, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    router = Router.idle()
    router.scripted(workspace / f"requests-{verb}", text_templates(config), samples, interrupts=interrupts)
    install_network(router)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    declared = workspace / "campaign.yaml"
    declared.write_text(
        yaml.safe_dump({"campaign": config.model_dump(mode="json", exclude_unset=True)}), encoding="utf-8"
    )
    new = ["new", DATASET, f"--config={declared}"]
    sys.argv = ["promptpotter", *(new if verb == "new" else [verb])]
    # A child of a pool thread may inherit SIGINT ignored; a terminal's process never does.
    signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        cli_main.main()
    finally:
        (workspace / f"{verb}.json").write_text(json.dumps(left(stores)), encoding="utf-8")


def left(stores: Stores) -> dict[str, Any]:
    """What a terminal leg left, read by its own process: a store builds only in its own home."""
    (campaign_id,) = stores.campaigns.list_campaign_ids()
    (cycle,) = stores.campaigns.campaign_cycle_dirs(campaign_id)
    hop = CycleHop(campaign_id=campaign_id, cycle_id=cycle.name)
    state = stores.campaigns.run_state(hop)
    jobs = JobRegistry.attach(stores.jobs_dir).list_all()
    (mint,) = _commands(stores, WORKSPACE_SUBJECT)[CommandKind.MINT_CAMPAIGN]
    assert isinstance(mint, MintCampaignPayload)
    started = _commands(stores, stores.campaigns.subject(hop).key).get(CommandKind.START_RUN, [])
    return {
        "state": str(state),
        "phase": state.run_phase,
        "held": state.producer.attached or any(not job.released for job in jobs),
        "minted_config": mint.campaign_config is not None,
        "started": len(started),
        "served_wrong": served_wrong(stores),
    }


def _commands(stores: Stores, subject: str) -> dict[CommandKind, list[CommandPayload]]:
    """The payloads of what *subject* was commanded and applied, by kind, off the account's log."""
    book = stores.commands.book()
    out: dict[CommandKind, list[CommandPayload]] = {}
    for r in book.subject_events(subject):
        if isinstance(r, CommandRecord) and book.status(r.command_id) == "applied":
            out.setdefault(r.kind, []).append(r.payload)
    return out


def interrupted(spawn_terminal: Callable[[Path, str, int], int], workspace: Path, interrupts: int) -> tuple[bool, str]:
    workspace.mkdir()
    if (rc := spawn_terminal(workspace, "new", interrupts)) != StopOutcome.PAUSED.exit_code:
        return False, f"`new` under {interrupts} SIGINT exited {rc}, not as a pause does"
    stopped = json.loads((workspace / "new.json").read_text(encoding="utf-8"))
    if stopped["held"]:
        return False, f"`new` exited 130 still holding its cycle or its slot ({stopped['state']})"
    if interrupts == 1 and stopped["phase"] != RunPhase.PAUSED:
        return False, f"one SIGINT left the cycle {stopped['phase']}, not paused"
    if not stopped["minted_config"]:
        return False, "the mint-campaign record carries no config"
    if rc := spawn_terminal(workspace, "resume", 0):
        return False, f"`resume` after {interrupts} SIGINT exited {rc}"
    ended = json.loads((workspace / "resume.json").read_text(encoding="utf-8"))
    if ended["phase"] != RunPhase.TERMINAL or ended["started"] != 1:
        return False, f"`resume` left the cycle {ended['phase']} on {ended['started']} start-run"
    if wrong := [*stopped["served_wrong"], *ended["served_wrong"]]:
        return False, "\n  ".join(["served otherwise than filed", *wrong])
    return True, f"exit 130 {stopped['phase']}, slot released; `resume` ran it to its end"


async def run_arms(workspace: Path, names: list[str], *, rounds: int, rows: int) -> dict[str, tuple[Path, str]]:
    """Every arm minted in one act on one shared declaration, as `head-to-head` mints them, each
    laying its own optimizer and node knobs over it; then run one after another."""
    configs = {name: campaign_config(name, rounds, bench_trigger="at_end") for name in names}
    samples = synthetic_rows(rows)
    templates = {node: t for config in configs.values() for node, t in text_templates(config).items()}
    harness = Harness.installed(workspace / "arms", templates, samples, crossing=False)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    sent = {name: c.model_dump(mode="json", exclude_unset=True) for name, c in configs.items()}
    request = HeadToHeadRequest(
        head_to_head_id="h2h",
        arms=[
            ArmRequest(
                arm_key=name,
                optimization=OptimizationOverrides.model_validate(
                    {"optimizer": name, "nodes": sent[name]["optimization"].get("nodes", {})}
                ),
            )
            for name in names
        ],
    )
    # What every arm shares: the first's declaration less what each arm lays over it.
    shared = sent[names[0]]
    for knob in ("optimizer", "nodes"):
        shared["optimization"].pop(knob, None)
    ran = await run_head_to_head(
        DATASET, CampaignLayer.model_validate(shared), request, stores=stores, readout_sink=print
    )
    arms = {}
    for name, armed, result in ran:
        out = workspace / f"arm-{name}"
        cycle = await banked(stores, armed, result, harness, out, name=name, bench_trigger="at_end")
        arms[name] = (cycle, armed.campaign_id)
    return arms


async def run_controlled(workspace: Path, arm_names: list[str], *, rounds: int, rows: int, foreign: bool) -> None:
    subjects = []
    if foreign:
        _, cid = await run_one("potter", workspace, rounds=rounds, rows=rows, out=workspace / "foreign", framing=False)
        subjects.append(cid)
    arms = await run_arms(workspace, arm_names, rounds=rounds, rows=rows)
    subjects += [cid for _, cid in arms.values()]
    if foreign:
        # A capo campaign on the arms' origin, outside the head-to-head, minted after it.
        _, lone = await run_one("capo", workspace, rounds=rounds, rows=rows, out=workspace / "lone")
        subjects.append(lone)
    stores = build_stores(default_identity(), root=Root.from_env())

    def walks(campaign_id: str) -> CampaignWalks:
        return CampaignWalks(stores.campaigns, campaign_id)

    def filed(campaign_id: str) -> frozenset[str]:
        return walks(campaign_id).read(WALKED_ANSWERS)

    bank = stores.tenant_datasets.labelled(DATASET)
    assert bank is not None, "every arm ran on the labelled bank"

    def memory(campaign_id: str) -> set[str]:
        with scoped(memory=ArmOf(walks(campaign_id), ruler_version=0)):
            return {
                answer.answer
                for entry in list_populations(stores, bank)
                for answer in load_population(stores, entry, bank)
            }

    foreign_only = set().union(*(filed(c) for c in subjects)) - set().union(*(filed(c) for _, c in arms.values()))
    for name, (_, cid) in arms.items():
        seen = memory(cid)
        walked = filed(cid)
        if seen & foreign_only or not seen <= walked:
            raise SystemExit(f"offline run: arm {name}'s memory reads an answer it did not walk")
        # The filings, never the distinct cells memory stands: a cell coalesced with a twin in flight
        # files nothing, so how many twins coalesce is a race, and a count of them moves run to run.
        print(f"arm {name}: memory holds only its own {len(walked)} filed answers, none of {len(foreign_only)} foreign")
    record = stores.campaigns.load_group("h2h")
    assert record is not None, "the arms joined no head-to-head"
    for name, (cycle, cid) in arms.items():
        hop = CycleHop(campaign_id=cid, cycle_id=cycle.name)
        series = stores.campaigns.standing_rounds(hop, moment=None).series.values()
        own = RulerOwn(campaign=cid, since=record.ruler_version)
        read = {s.stamp.own for s in series}
        if read != {own}:
            raise SystemExit(
                f"offline run: arm {name} read ruler reaches {read}, its head-to-head froze "
                f"{record.ruler_version} for {cid}"
            )
        print(f"arm {name}: every election read its head-to-head's freeze plus its own lines")
    ev = subject_evidence(stores, [Subject(c) for c in subjects])
    table = ev.head_to_head
    assert table is not None
    (workspace / "head_to_head.json").write_text(table.model_dump_json(indent=1), encoding="utf-8")
    print(
        f"head-to-head {table.guard.head_to_head_id}: scorer {ev.scorer_id}, differs_on "
        f"{[d.value for d in table.guard.differs_on]}, contrasts "
        f"{[(c.a.optimizer, c.b.optimizer, c.guard.state.value) for c in table.contrasts]}, "
        f"guard {[(r.optimizer, r.guard.state.value) for r in table.rows]}"
    )
    if foreign:
        one_family(stores, [(cycle.name, cid) for cycle, cid in arms.values()])
    # An act on an arm is admitted, and takes its campaign out (decisions.md § 0009).
    name, (cycle, cid) = next(iter(arms.items()))
    forked = await CommandDispatcher(stores, inline=Inline()).dispatch(
        CommandCall(
            ForkCyclePayload(campaign_id=cid, cycle_id=cycle.name, round=1, keep_rounds=True), door=Door.TERMINAL
        )
    )
    launched = forked.result
    assert isinstance(launched, Launched)
    (held,) = launched.held
    await run_held(held, readout_sink=print)
    after = subject_evidence(stores, [Subject(c) for c in subjects]).head_to_head
    assert after is not None
    row = next(r for r in after.rows if r.campaign_id == cid)
    if row.guard.state is not GuardState.UNCONTROLLED:
        raise SystemExit(f"offline run: arm {name} forked and still reads {row.guard.state}")
    print(f"arm {name}: forked, and left its comparison: {row.guard.sentence}")
    if foreign:
        head_to_head_read(stores, [cid for _, cid in arms.values()], subjects[-1], table)


def one_family(stores: Stores, arms: list[tuple[str, str]]) -> None:
    """The arms alone (*arms*: each one's cycle and campaign, oldest first) read controlled, each
    pair of treatments one contrast, corrected as one family, whether an arm is read as its
    campaign or its cycle beside it."""
    cids = [cid for _, cid in arms]
    table = subject_evidence(stores, [Subject(c) for c in cids]).head_to_head
    assert table is not None
    if table.verdict is not True or {r.guard.state for r in table.rows} != {GuardState.CONTROLLED}:
        raise SystemExit(f"offline run: the arms alone read {[r.guard for r in table.rows]}")
    names = [r.optimizer for r in table.rows]
    pairs = [(c.a.optimizer, c.b.optimizer) for c in table.contrasts]
    if pairs != [(a, b) for i, a in enumerate(names) for b in names[i + 1 :]]:
        raise SystemExit(f"offline run: the contrasts {pairs} are not each pair, the older arm `a`")
    lifts = []
    for contrast in table.contrasts:
        lift = contrast.lift
        assert lift is not None and lift.family is not None and contrast.q_value is not None
        if (lift.family.id, lift.family.n_tests) != ("h2h", len(pairs)) or not isclose(
            lift.estimate.value, fmean(contrast.differences.values())
        ):
            raise SystemExit(f"offline run: contrast {pairs} read as family {lift.family}")
        if contrast.q_value > lift.family.p_adjusted:
            raise SystemExit("offline run: BH gated harder than Holm")
        lifts.append(lift)
    first = min(lifts, key=lambda x: x.p_value)
    assert first.family is not None
    if not isclose(first.family.p_adjusted, min(1.0, len(pairs) * first.p_value)):
        raise SystemExit("offline run: the smallest p is not Holm-adjusted by the family's size")
    cycle_subject = Subject(cids[0], arms[0][0])
    for roster in ([cycle_subject, *map(Subject, cids[1:])], [cycle_subject, *map(Subject, cids)]):
        again = subject_evidence(stores, roster).head_to_head
        if again is None or again.contrasts != table.contrasts:
            raise SystemExit("offline run: a cycle read beside its campaign moved the contrasts")
    print(f"head-to-head: {len(pairs)} contrasts, controlled, corrected as one family")


def head_to_head_read(stores: Stores, arms: list[str], lone: str, beside: HeadToHead) -> None:
    """What a head-to-head of three arms reads, beside a campaign outside it (*beside*, read
    before the first arm forked): one family per guard state, each treatment one arm over its
    replicates, the act that takes an arm out, and the command it was filed as."""

    def fail(what: str) -> NoReturn:
        raise SystemExit(f"offline run: the head-to-head {what}")

    filed = [record.kind for _, record in stores.commands.book().lines()]
    if filed.count(CommandKind.HEAD_TO_HEAD) != 1:
        fail(f"was filed as {filed}, never once as its command")
    states = {r.campaign_id: r.guard.state for r in beside.rows}
    if states[lone] is not GuardState.UNCONTROLLED or {states[c] for c in arms} != {GuardState.CONTROLLED}:
        fail(f"read its arms and the campaign outside it as {states}")
    # A controlled and an uncontrolled contrast never share a family; one that differs (the
    # foreign campaign's origin) is in none (decisions.md § 0009).
    tested: Counter[GuardState] = Counter(
        c.guard.state for c in beside.contrasts if c.guard.state is not GuardState.DIFFERS
    )
    for contrast in beside.contrasts:
        lift = contrast.lift
        family = None if lift is None else lift.family
        if lift is None or (family is None) is not (contrast.guard.state is GuardState.DIFFERS):
            fail(f"put a contrast reading {contrast.guard.state} in family {family}")
        if family is not None and family.n_tests != tested[contrast.guard.state]:
            fail(f"corrected contrasts across guard states as one family: {dict(tested)}")
    if GuardState.UNCONTROLLED not in tested:
        fail(f"tested no contrast the campaign outside it joined: {dict(tested)}")
    [capo] = [c for c in beside.contrasts if {c.a.optimizer, c.b.optimizer} == {"capo", "gepa"}]
    if capo.a.replicates != [arms[1], lone]:
        fail(f"read capo's treatment over {capo.a.replicates}, not its arm and the one outside")
    print(f"head-to-head: the campaign outside it joins capo's arm, families {dict(tested)}")
    # Only the second and third arms: the first's fork already took it out.
    for cid, act in zip(arms[1:], (ArmAct.REWIND, ArmAct.SKIP), strict=True):
        campaign = stores.campaigns.load_campaign(cid)
        assert campaign is not None
        stores.campaigns.act(stores.campaigns.live_cycle(campaign.root_hop), act)
    after = subject_evidence(stores, [Subject(c) for c in arms]).head_to_head
    assert after is not None
    acted = [{r.campaign_id: r.guard.state for r in after.rows}[c] for c in arms[1:]]
    if acted != [GuardState.UNCONTROLLED, GuardState.DIFFERS]:
        fail(f"read a rewound and a skipped arm as {acted}")
    print("head-to-head: a rewind takes an arm out, a skipped step reads as differing")


def _graded(bench: dict[str, Any] | None) -> bool:
    return bench is not None and bench["state"] == "read"


FLOAT_DP = 6


_HEX32 = re.compile(r"^[0-9a-f]{32}$")
_HEX16 = re.compile(r"^[0-9a-f]{16}$")
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
_EMBEDDED_HEX32 = re.compile(r"[0-9a-f]{32}")
_EMBEDDED_HEX16 = re.compile(r"(?<![0-9a-f])[0-9a-f]{16}(?![0-9a-f])")
_SHORT_HEX = re.compile(r"\b[0-9a-f]{6,12}\b")
_CYCLE_ID = re.compile(r"cycle_[0-9a-f]{8,}")
_FORK_ID = re.compile(r"cycle_[0-9a-f]{8,}_fork_[0-9a-f]{8}")
# Any dataset's campaign (`layout.py::dataset_id_prefix`, then `__`): a root's 6 hex, an inner
# one's 12 (`spawn.py::inner_campaign_id`).
_CAMPAIGN_ID = re.compile(r"(?<![a-z0-9_.-])[a-z0-9][a-z0-9_-]*(?:\.[a-z0-9][a-z0-9_-]*)*__[0-9a-f]{6}(?:[0-9a-f]{6})?")
_SESSION_ID = re.compile(r"\bs_[0-9a-f]{8}\b")
_WIN_PATH = re.compile(r"(?:\\\\\?\\)?[A-Za-z]:[\\/][^\s'\"<>|]*")


class Canon:
    def __init__(self, ids: dict[str, str], forks: dict[str, str]) -> None:
        self.ids = ids
        self.forks = forks
        # Prose names a candidate by an id prefix ("crossover 2dda4b+917e53", "parent c27b1862").
        self.short = {k[:n]: v for k, v in ids.items() for n in range(6, 13)}
        self.hashes: dict[str, str] = {}

    def s(self, v: str) -> str:
        if v in self.ids:
            return self.ids[v]
        if _HEX32.match(v) or _UUID.match(v):
            return "<id>"
        if _HEX16.match(v):
            # A content hash (a ruler over fitted δ, a digest) carries a platform's float noise, so
            # the trace keeps only which hashes are one; a behaviour key then reads alike anywhere.
            return self.hashes.setdefault(v, f"<hash {len(self.hashes)}>")
        v = _EMBEDDED_HEX32.sub(lambda m: self.ids.get(m.group(0), "<id>"), v)
        # An L4 instrument id embeds the cell estimator, which hashes this very trace.
        v = _EMBEDDED_HEX16.sub(lambda m: self.hashes.setdefault(m.group(0), f"<hash {len(self.hashes)}>"), v)
        v = _SHORT_HEX.sub(lambda m: self.minted(m.group(0), v), v)
        v = _CAMPAIGN_ID.sub("<campaign>", v)
        v = _FORK_ID.sub(lambda m: self.forks[m.group(0)], v)
        v = _CYCLE_ID.sub("<cycle>", v)
        v = _SESSION_ID.sub("<session>", v)
        return _WIN_PATH.sub("<path>", v)

    def minted(self, short: str, line: str) -> str:
        """A short id's label, by the run that minted it; a decimal is a count or a tag, never an
        id, and an id the run did not mint fails the canon."""
        if (label := self.short.get(short)) is not None:
            return label
        if short.isdecimal():
            return short
        raise SystemExit(f"offline run: the canon places no minted id at {short!r} in {line!r}")

    def __call__(self, o: Any) -> Any:
        if isinstance(o, dict):
            return {self.s(str(k)): self(v) for k, v in o.items()}
        if isinstance(o, list | tuple):
            return [self(v) for v in o]
        if isinstance(o, bool) or o is None or isinstance(o, int):
            return o
        if isinstance(o, float):
            if o != o or o in (float("inf"), float("-inf")):
                return str(o)
            r = round(o, FLOAT_DP)
            return 0.0 if r == 0 else r
        return self.s(str(o))


def _proposed(ledger: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in ledger if r.get("record_type") == "arm" and (r.get("state") or {}).get("state") == "proposed"]


def _id_map(ledger: list[dict[str, Any]]) -> dict[str, str]:
    """Each arm key by the position its first `arm` record names (`candidate_label`), off the ledger
    a resume keeps, never the round checkouts it deletes; a refused arm, keyed apart from its
    individual (`arms.py::arm_key`), also by that individual's id, which a panel prints; a parent no
    arm record places by the round proposing off it."""
    ids: dict[str, str] = {}
    for r in ledger:
        if r.get("record_type") == "arm" and (at := r["state"].get("position")):
            ids.setdefault(r["arm"], candidate_label(at["round"], at["idx"]))
    for r in _proposed(ledger):
        if r["arm"] in ids:
            ids.setdefault(OptSearchPoint.model_validate(r["state"]["individual"]).id, ids[r["arm"]])
        lineage = r["state"]["individual"].get("lineage") or {}
        for pid in lineage.get("parent_ids") or []:
            ids.setdefault(pid, f"parent@R{r.get('round')}")
    return ids


def _cycle_index(cycle: Path) -> CycleIndex:
    """A cycle the world left as a bare tree, folded off its chain as the store folds a hop's."""
    index = read_line(cycle, CYCLE_INDEX)
    assert index is not None, f"{cycle.name} ran without minting its cycle"
    return index


def _fork_labels(cycle: Path) -> dict[str, str]:
    """Each fork of *cycle*'s campaign by the rounds its line was cut at: its id hashes the clock.
    Off each written `index.json`, so a home whose ledgers this build cannot read still labels."""
    parents: dict[str, tuple[str | None, int | None]] = {}
    for minted in cycle.parent.iterdir():
        index = json.loads((minted / "index.json").read_text(encoding="utf-8"))
        parents[minted.name] = (sibling_cycle_id(index["parent"]), index["cut_round"])

    def label(cycle_id: str) -> str:
        parent, cut = parents[cycle_id]
        return "<cycle>" if parent is None else f"{label(parent)}/R{cut}"

    labels = {c: label(c) for c, (parent, _) in parents.items() if parent is not None}
    if len(set(labels.values())) < len(labels):
        raise SystemExit(f"offline run: two forks of one parent cut at one round: {labels}")
    return labels


@dataclass(frozen=True)
class One:
    """The sub-document at *path* (``""``: the document itself), read by *pick*."""

    path: str
    pick: Pick


@dataclass(frozen=True)
class Each:
    """Each item of the map (by its data key) or the list at *path*, read by *pick*, a list's
    sorted *by* one of its picks where it lands in arrival order."""

    path: str
    pick: Pick
    by: str | None = None


# A decision the trace reads: a leaf by its model path, or a map of the trace's own names. A model
# rename moves only its path here, never a name the trace hashes (`behaviour_keys`).
type Pick = str | One | Each | Mapping[str, Pick]


def _at(doc: Any, path: str) -> Any:
    for step in path.split(".") if path else ():
        doc = doc.get(step) if isinstance(doc, dict) else None
    return doc


def picked(doc: Any, pick: Pick) -> Any:
    """What *pick* names in *doc*: absent where *doc* is."""
    if isinstance(pick, str):
        return _at(doc, pick)
    if doc is None:
        return None
    if isinstance(pick, One):
        return picked(_at(doc, pick.path), pick.pick)
    if isinstance(pick, Each):
        items = _at(doc, pick.path)
        if isinstance(items, dict):
            return {k: picked(v, pick.pick) for k, v in items.items()}
        if items is None:
            return None
        out = [picked(v, pick.pick) for v in items]
        return out if pick.by is None else sorted(out, key=lambda c: str(c[pick.by]))
    return {name: picked(doc, p) for name, p in pick.items()}


ESTIMATE: Pick = {"value": "value", "lo": "ci_lo", "hi": "ci_hi", "n": "n"}
PAIR: Pick = {
    "a": "a.address.arm.label", "b": "b.address.arm.label", "read": "state",
    "cells": "cell_set.name", "scored": "coverage.scored", "coverage": "coverage.state",
    "lift": One("headline.estimate", ESTIMATE), "side": "headline.side", "p": "headline.p_value",
}  # fmt: skip
ELECTION: Pick = {
    "leading": "leading", "ending": "ending", "parent": "parent.arm", "electable": "electable",
    "elects_on": "elects_on", "deciding": One("deciding_pair", PAIR),
    "fit": Each("fit", {
        "theta": "theta", "se": "theta_se", "caveat": "theta_caveat",
        "lift": One("lift", ESTIMATE), "vs_parent": One("vs_reference", PAIR),
    }),
}  # fmt: skip
# A cell row's `cached` is which of a round's cells a launch paid and which it replayed (`ROW_SPLIT`).
ROW: Pick = {
    "position": "position", "predicted": "predicted", "ground_truth": "ground_truth",
    "fitness": "fitness", "objective": "objective", "cached": "cached", "error": "error_category",
}  # fmt: skip
ROUND: Pick = {
    "round": "round",
    "election": One("election", ELECTION),
    "health": {"grade": "health.grade", "cause": "health.cause"},
    "origin_panel": One("origin_panel", {
        "reading": One("reading", {
            "advance": "advance", "stall": "stall", "positions": "positions",
            "lead": One("lead", PAIR), "vs_previous_pick": One("vs_previous_pick", PAIR),
            "earlier": Each("earlier", PAIR),
            "triggered": Each("triggered", {"trigger": "trigger", "reading": One("reading", PAIR)}),
        }),
        "raced": "raced",
    }),
    "arms": Each("arms", {
        "state": "state", "role": "role", "reason": "reason.kind",
        "eliminated": "reason.elimination.reason", "eliminated_at": "reason.elimination.context.gate",
        "locked_at": "locked_in.context.gate", "position": "position.idx",
        "expected_samples": "expected_samples", "overlay": "overlay", "params": "resolved_params",
        "failures": Each("validation_failures", "reason"), "prompts": "individual.prompts",
    }),
    "folds": Each("folds", {
        "fitness": "fitness", "composite": "composite_fitness", "band": One("fitness_band", ESTIMATE),
        "total": "total", "walked": "walked", "degraded": "degraded", "deprecated": "deprecated",
    }),
    "cells": Each("sheets.cells", Each("", ROW, by="position")),
    "panel_cells": Each("sheets.panel", Each("", ROW)),
    "population": Each("optimizer_state.population", {
        "parents": "lineage.parent_ids", "changes": "lineage.changes_description",
    }),
    "l1_parse_failure": "optimizer_state.outputs.l1_readout.l1_parse_failure",
}  # fmt: skip
INDEX: Pick = {
    "stop_reason": "stop_reason",
    "rounds_to_separable": "clocks.rounds_to_separable",
    "rounds_to_improved": "clocks.rounds_to_improved",
    "mode": "final.mode",
    "prompt_fields": "final.result_prompt_fields",
    "pipeline_params": "final.result_pipeline_params",
    "rounds": Each("rounds", {"round": "round", "fitness": "fitness", "health": "health.grade"}),
}
# What the held-out passes read and how far each got, never the served answer around them
# (can-run, the control, cost).
LEVEL: Pick = {
    "round": "round", "n": "n", "headline": "headline", "level": One("level", ESTIMATE),
    "fitness": One("fitness", ESTIMATE), "composite": One("composite", ESTIMATE),
}  # fmt: skip
HELD_OUT: Pick = {
    "state": "status.state", "stop": "status.stop", "scored": "status.scored",
    "expected": "status.expected", "origin": One("origin", LEVEL),
    "selected": One("selected", LEVEL), "vs_origin": One("vs_origin", PAIR),
}  # fmt: skip
LEDGER: dict[str, tuple[str, Pick]] = {
    "decision": ("decisions", {"round": "round", "kind": "kind", "outcome": "outcome", "inputs": "inputs"}),
    "arm": ("arms", {"round": "round", "arm": "arm", "state": "state.state", "position": "state.position.idx"}),
    "phase": ("phases", {"round": "round", "phase": "phase", "step": "step"}),
    "round_entered": ("rounds_entered", {"round": "round"}),
    # The close IS the election: one per round, read where it is held.
    "round_closed": ("elections", {
        "round": "round", "leading": "election.leading", "ending": "election.ending",
        "parent": "election.parent.arm",
    }),
    "level_series": ("level_series", {
        "round": "round",
        "levels": Each("series.levels", {"theta": "theta", "se": "se", "cells": "cells", "caveat": "caveat"}),
    }),
    "run_phase": ("run_phases", {"run_phase": "state.run_phase", "stop_reason": "state.stop_reason"}),
    "llm_call": ("optimizer_calls", {
        "round": "round", "node": "node", "candidate_idx": "candidate_idx",
        "repairs": "payload.schema_repair_errors",
    }),
    "round_warning": ("round_warnings", {"round": "round", "kind": "kind", "severity": "severity", "detail": "detail"}),
    # The origin's reserve is the selection pass's set-aside: what the run holds back is decided.
    "pass_graded": ("passes_graded", {
        "subject": "subject", "tolerance": "tolerance", "reserve_usd": "reserve_usd",
        "reserve_tokens": "reserve_tokens", "state": "state",
    }),
    "race_standing": ("standings", {
        "round": "round", "member": "member", "current": "current", "n_samples": "n_samples",
        "p_best": "p_best", "paired_breakdown": "paired_breakdown",
    }),
}  # fmt: skip


def _arms(annotation: Any) -> list[Any]:
    """The types a field's value can be: an alias's, an optional's, a union's and an `Annotated`'s arms."""
    if isinstance(annotation, TypeAliasType):
        return _arms(annotation.__value__)
    if get_origin(annotation) in (Union, types.UnionType):
        return [t for arm in get_args(annotation) for t in _arms(arm)]
    if get_origin(annotation) is Annotated:
        return _arms(get_args(annotation)[0])
    return [annotation]


def _items(annotation: Any) -> list[Any]:
    """What a list, a tuple or a map's values hold, each arm of it read alike."""
    out = []
    for arm in _arms(annotation):
        args = get_args(arm)
        if get_origin(arm) in (dict, collections.abc.Mapping):
            out += _arms(args[1])
        elif get_origin(arm) in (list, tuple, set, frozenset, collections.abc.Sequence):
            out += [t for a in args if a is not Ellipsis for t in _arms(a)]
    return out


def _walked(held: list[Any], path: str) -> list[Any]:
    """The types *path* reaches from *held*, each step a field of one of them: a step no model
    there names is a dead path, which the trace would read as absent on every run. Past a map of
    `Any` (an `llm_call`'s payload) no model says what is live, so nothing there is checked."""
    for step in path.split(".") if path else ():
        if Any in held or any(Any in _items(t) for t in held):
            return [Any]
        models = [t for t in held if isinstance(t, type) and issubclass(t, BaseModel)]
        fields = [m.model_fields[step] for m in models if step in m.model_fields]
        if not fields:
            raise SystemExit(f"offline run: trace path {path!r} names no field {step!r} of {held}")
        held = [t for f in fields for t in _arms(f.annotation)]
    return held


def _checked(held: list[Any], pick: Pick) -> None:
    if isinstance(pick, str):
        _walked(held, pick)
    elif isinstance(pick, One):
        _checked(_walked(held, pick.path), pick.pick)
    elif isinstance(pick, Each):
        reached = _walked(held, pick.path)
        _checked([t for a in reached for t in _items(a)] if pick.path else held, pick.pick)
    else:
        for each in pick.values():
            _checked(held, each)


@functools.cache
def ledger_paths_live() -> None:
    """Every `LEDGER` path names a field of its record's model (`domain/records/`)."""
    models = RECORDS.registered()
    for kind, (_, pick) in LEDGER.items():
        _checked([models[kind]], pick)


def _as_sets(o: Any) -> Any:
    # A decision lists the arms it raced in the order they ARRIVED (CAPO's `raced_against`).
    if isinstance(o, dict):
        return {k: _as_sets(v) for k, v in o.items()}
    if isinstance(o, list) and all(isinstance(v, str) for v in o):
        return sorted(o)
    return [_as_sets(v) for v in o] if isinstance(o, list) else o


def _ledger(ledger: list[dict[str, Any]], canon: Canon) -> dict[str, Any]:
    ledger_paths_live()
    out: dict[str, list[dict[str, Any]]] = {name: [] for name, _ in LEDGER.values()}
    for r in ledger:
        if (kind := r.get("record_type")) in LEDGER:
            name, pick = LEDGER[kind]
            entry = canon(picked(r, pick))
            out[name].append(_as_sets(entry) if kind == "decision" else entry)
    # Concurrent arms append in arrival order; the SET per round is what a comparison reads.
    for name in ("decisions", "round_warnings", "optimizer_calls", "standings", "arms"):
        out[name].sort(key=lambda x: (x.get("round") or 0, json.dumps(x, sort_keys=True)))
    # Each launch grades the line's held passes again: one reading of a pass is one decision.
    graded = {json.dumps(x, sort_keys=True): x for x in out["passes_graded"]}
    out["passes_graded"] = [graded[k] for k in sorted(graded)]
    return out


def _jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _ranked(d: dict[str, Any]) -> list[ScoreboardRow]:
    """The rank a round file's arms read in: it stores facts, the rank is `Round.ranked`."""
    return Round.model_validate({k: d[k] for k in Round.model_fields if k != "sheets"}).ranked()


def _inner_key(cycle: Path) -> str:
    """An inner campaign's cycle (`.inner/<key>/<tenant>/campaigns/<id>/cycles/<cycle>`) by its
    cell (`offline_world.py::inner_cell`)."""
    stores = build_stores(default_identity(), root=Root(cycle.parents[6]), projects_root=cycle.parents[4])
    return inner_cell(stores, CycleHop(campaign_id=cycle.parents[1].name, cycle_id=cycle.name))


def _inner_ids(cycle: Path) -> dict[str, str]:
    """Each inner run beside *cycle* by its cell (`_inner_key`, the asker its calls name), and each
    id it minted by that cell and its own label: an outer's files quote its inner runs' transcripts."""
    ids: dict[str, str] = {}
    for inner in sorted(inner_sandboxes_dir(cycle.parents[4]).glob("*/*/campaigns/*/cycles/*")):
        cell = _inner_key(inner)
        ids[cell] = cell
        for arm, label in _id_map(_jsonl(inner / ".runtime" / "cycle_events.jsonl")).items():
            ids[arm] = f"{cell} {label}"
    return ids


def extract(cycle: Path, bench: BenchScore | None) -> dict[str, Any]:
    """The decisions *cycle* took, each by the trace's own name (`Pick`), canonical."""
    rounds = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((cycle / "rounds").glob("*.json"))]
    ledger = _jsonl(cycle / ".runtime" / "cycle_events.jsonl")
    ids = _id_map(ledger)
    canon = Canon(ids, _fork_labels(cycle))
    facts = read_line(cycle, CYCLE_FACTS)
    closes = read_line(cycle, STANDING_ROUNDS).rounds
    run = picked({
        **_cycle_index(cycle).model_dump(mode="json"),
        "stop_reason": facts.stop_reason,
        "final": facts.final and facts.final.final.model_dump(mode="json"),
        # A banked cycle's clocks are its closes' (`run_standing.py::round_clocks`).
        "clocks": round_clocks([c for n, c in sorted(closes.items()) if n > 0])._asdict(),
    }, INDEX)  # fmt: skip
    run["bench"] = None if bench is None else picked(bench.model_dump(mode="json"), HELD_OUT)
    return {
        "run": canon(run),
        "rounds": [
            canon(
                {
                    **picked(d, ROUND),
                    "scoreboard_order": [ids.get(r.reading.arm.key, r.reading.arm.label) for r in _ranked(d)],
                }
            )
            for d in rounds
        ],
        "ledger": _ledger(ledger, canon),
    }


# What two runs of one tree never share in a derived file (two runs diffed raw, offline-run.md
# § Proving parity): by its key a clock or a duration, a filed answer's address, and in the readout's prose a
# duration, a date, a latency term, a path, a rule's width (it pads a duration) and which calls a
# phase bracket missed (their clock spans decide it).
_UNSHARED_KEYS = frozenset(
    {
        "at",
        "ts",
        "created_at",
        "updated_at",
        "started_at",
        "finished_at",
        "timestamp",
        "wall_clock",
        "worked_s",
        "duration_s",
        "cost_s",
        "total_time",
        "step_timings",
        "latency",
        "heard",
    }
)
_SAID_AT = re.compile(r"(.+)-(\d+)")
_ANSWER = re.compile(r"\b[0-9a-f]{32}\.[0-9a-f]{12}\b")
_PROSE_CLOCK = re.compile(
    r"\d{4}-\d\d-\d\d[ T][\d:.]+|\d+(?:\.\d+)?\s?(?:ms|min|m|s|h)\b(?: \d+s\b)?|\blat=[\d.]+|(?<!\S)/[^\s'\"<>|]+"
)
_RULE = re.compile("─{2,}")


def _prose(line: str, canon: Canon) -> str:
    """A readout line as its sorted words: it orders a list (phases, a fitness's terms) by clocks."""
    unclocked = _RULE.sub("─", _PROSE_CLOCK.sub("<clock>", line))
    return " ".join(sorted(canon.s(unclocked).split()))


def _shared(o: Any) -> Any:
    """*o* less what two runs of one tree never share."""
    if isinstance(o, dict):
        return {k: _shared(v) for k, v in o.items() if k not in _UNSHARED_KEYS}
    if isinstance(o, list):
        return [_shared(v) for v in o]
    return _ANSWER.sub("<answer>", o) if isinstance(o, str) else o


def _unclocked(o: Any) -> Any:
    """*o* with each string's clocks cut, as the readout's prose is (`_prose`): a served line says
    how long a call took."""
    if isinstance(o, dict):
        return {k: _unclocked(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_unclocked(v) for v in o]
    return _RULE.sub("─", _PROSE_CLOCK.sub("<clock>", o)) if isinstance(o, str) else o


def _addresses(ledger: list[dict[str, Any]]) -> list[str]:
    """Each ledger line by what it records, its kind and round and how many of them came before:
    an offset is a line's index, which any record reshape moves."""
    seen: Counter[tuple[Any, Any]] = Counter()
    named = []
    for r in ledger:
        at = (r.get("record_type"), r.get("round"))
        named.append(f"{at[0]}@{at[1]}#{seen[at]}")
        seen[at] += 1
    return named


def _addressed(o: Any, own: list[str], parent: list[str]) -> Any:
    """*o* with each ledger offset read as the line it names: `forked_at_offset` the parent's."""
    if isinstance(o, list):
        return [_addressed(v, own, parent) for v in o]
    if not isinstance(o, dict):
        return o
    lines = {"at_offset": own, "forked_at_offset": parent}
    # A narrated line's key is its record's kind and offset (`Narration`): read as that record too.
    keyed = "tone" in o and "label" in o

    def read(k: str, v: Any) -> Any:
        if k in lines and isinstance(v, int) and 0 <= v < len(lines[k]):
            return lines[k][v]
        if keyed and k == "key" and isinstance(v, str) and (m := _SAID_AT.fullmatch(v)):
            return f"{m[1]}-{own[int(m[2])]}" if int(m[2]) < len(own) else v
        return _addressed(v, own, parent)

    return {k: read(k, v) for k, v in o.items()}


def _plain(o: Any) -> Any:
    """*o* as JSON: a model dumped, a named tuple as its fields."""
    if isinstance(o, BaseModel):
        return o.model_dump(mode="json")
    if isinstance(o, tuple) and hasattr(o, "_asdict"):
        return {k: _plain(v) for k, v in o._asdict().items()}
    if isinstance(o, list | tuple):
        return [_plain(v) for v in o]
    return {k: _plain(v) for k, v in o.items()} if isinstance(o, dict) else o


def served_reads(cycle: Path) -> dict[str, Any]:
    """Per cycle of *cycle*'s campaign, what its ledger serves beyond the files it derives: each own
    round's audit, the chat and both ray tails, as the tree that ran the leg reads them."""
    out: dict[str, Any] = {}
    for minted in sorted(cycle.parent.iterdir()):
        held = LedgerIndex.of(CycleLayout(minted).ledger)
        tails = held.view(CycleState, read=CycleState.ray)
        out[minted.name] = _plain(
            {
                "audits": round_audits(minted, sorted(read_line(minted, OWN_ROUNDS).rounds)),
                "chat": held.view(CycleState, read=CycleState.chat),
                "ray": [
                    {
                        "total": tail.total,
                        "rows": [
                            {"at_offset": r.offset, "ts": r.ts, "heard": r.heard, "row": r.row} for r in tail.rows
                        ],
                    }
                    for tail in tails
                ],
            }
        )
    return out


def derived_files(cycle: Path, served: dict[str, Any]) -> dict[str, dict[str, str]]:
    """Per cycle of *cycle*'s campaign, by its fork label, the digest of each file it derives
    (`index.json`, `dashboard.json`, `export.json`, each `rounds/*.json`, `readout.log`) and each
    cycle's `served.json` reads (*served*, `served_reads`) through `Canon`, each ledger offset by
    the line it names (`_addressed`); the readout as a sorted set of `_prose` lines, as it prints
    walks in the order they return."""
    forks = _fork_labels(cycle)
    ledgers = {c.name: _jsonl(c / ".runtime" / "cycle_events.jsonl") for c in cycle.parent.iterdir()}
    inner = _inner_ids(cycle)
    out: dict[str, dict[str, str]] = {}
    for minted in sorted(cycle.parent.iterdir()):
        ledger = ledgers[minted.name]
        canon = Canon(inner | _id_map(ledger), forks)
        parent = sibling_cycle_id(ledger[0].get("parent")) if ledger else None
        own, above = _addresses(ledger), _addresses(ledgers.get(parent or "", []))
        shapes = [minted / "index.json", minted / "dashboard.json", minted / "export.json"]
        files: dict[str, Any] = {
            p.relative_to(minted).as_posix(): canon(
                _shared(_addressed(json.loads(p.read_text(encoding="utf-8")), own, above))
            )
            for p in [*shapes, *sorted((minted / "rounds").glob("*.json"))]
            if p.is_file()
        }
        files[SERVED] = canon(_unclocked(_shared(_addressed(served[minted.name], own, above))))
        if (log := minted / "readout.log").is_file():
            lines = log.read_text(encoding="utf-8").splitlines()
            files["readout.log"] = sorted(_prose(line, canon) for line in lines)
        out[forks.get(minted.name, "<cycle>")] = {n: stable_hash(v) for n, v in files.items()}
    return out


def _rounds_are_the_folds(cycle: Path) -> None:
    """A cycle's round files are a view of its fold: each own round the fold stands, at its close.
    A leg seated on a copied ledger checked out none, so it holds no file."""
    own = {n: held.at_offset for n, held in read_line(cycle, OWN_ROUNDS).rounds.items()}
    filed = {
        round_number(p): json.loads(p.read_text(encoding="utf-8"))["at_offset"]
        for p in (cycle / "rounds").glob(ROUND_GLOB)
    }
    if filed and filed != own:
        raise SystemExit(f"offline run: {cycle.name}'s round files {filed} are not its fold's {own}")


class FiledArm(NamedTuple):
    """An arm of one round as its ledger's lines leave it: the cells its own walk was asked, and by
    sample key each cell it holds: the answer it took, and whether that was a replay; of them,
    those whose first line its race's catch-up drew."""

    asked: int | None
    cells: dict[str, tuple[str, bool]]
    caught: set[str]


def filed_arms(
    lines: Iterable[dict[str, Any]],
) -> tuple[dict[tuple[int, str], FiledArm], dict[tuple[int, str], FiledArm]]:
    """The arms *lines* file, by round and key: those that stand, and those a later entry of their
    round, or of one before it, displaced."""
    stand: dict[tuple[int, str], FiledArm] = {}
    displaced: dict[tuple[int, str], FiledArm] = {}
    for line in lines:
        match line["record_type"]:
            case "round_entered" | "cycle_minted":
                entered = line.get("round", line.get("cut_round"))
                for at in [at for at in stand if entered is not None and at[0] >= entered]:
                    displaced[at] = stand.pop(at)
            case "arm" if line["state"]["role"] != MeasurementRole.PARENT:
                at, asked = (line["round"], line["arm"]), line["state"].get("expected_samples")
                stand[at] = stand.get(at, FiledArm(asked, {}, set()))._replace(asked=asked)
            case "sample_scored" if (line["round"], line["individual_id"]) in stand and PASSES[line["role"]].arm:
                row, held = line["result"], stand[line["round"], line["individual_id"]]
                if line["draw"] == "catch_up" and row["sample_key"] not in held.cells:
                    held.caught.add(row["sample_key"])
                held.cells[row["sample_key"]] = (row["answer"], row["cached"])
            case "round_closed":
                # A restated round is filed by its close alone: its ledger walked none of its arms.
                for key, state in line["arms"].items():
                    if state["role"] == MeasurementRole.PARENT or (line["round"], key) in stand:
                        continue
                    closed = {k: (answer, cached) for k, answer, cached in line["cells"].get(key, ())}
                    caught = set(line["caught"].get(key, ()))
                    stand[line["round"], key] = FiledArm(state.get("expected_samples"), closed, caught)
    return stand, displaced


class WrittenBook(NamedTuple):
    """The account's charge book as written: each bill by its call and part, each replay's meter
    by its id, each hold by id."""

    bills: dict[tuple[str, int], dict[str, Any]]
    replays: dict[str, dict[str, Any]]
    holds: dict[str, dict[str, Any]]

    @classmethod
    def of(cls, lines: list[dict[str, Any]]) -> WrittenBook:
        bills = [line for line in lines if line["record_type"] == "bill"]
        return cls(
            {(bill["hold_id"], bill["part"]): bill for bill in bills},
            {line["replay_id"]: line for line in lines if line["record_type"] == "replay_metered"},
            {line["hold_id"]: line for line in lines if line["record_type"] == "hold"},
        )

    def bill(self, send: dict[str, Any]) -> dict[str, Any] | None:
        """A sent part's bill; ``None`` on a replay, which no wallet paid."""
        money = send["money"]
        if money["record_type"] != "sent":
            return None
        return self.bills[money["hold_id"], money["part"]]

    def hold_of(self, send: dict[str, Any]) -> str:
        """The hold a send's price was filed under on the book: a sent part's call's, a replay's job's."""
        money = send["money"]
        filed = money if money["record_type"] == "sent" else self.replays[money["replay_id"]]
        return str(filed["hold_id"])

    def spawned_kind(self, hold_id: str) -> str:
        """The kind the nearest spawned job hold above *hold_id* files its sends as."""
        hold = self.holds[hold_id]
        while not hold["spawned"]:
            hold = self.holds[hold["parent"]]
        return str(hold["resource"])


class ServedCycle(NamedTuple):
    """A cycle as its two doors serve it, its tree entry and its dashboard, beside the ledger lines
    they are folded from as written: its own, its chain's (its parents' up to each fork's cut, then
    its own) and those each L4 inner cycle of that chain filed; and the account's book."""

    entry: HierarchyCycle
    dashboard: ServedDashboard | WarmingDashboard
    own: list[dict[str, Any]]
    chain: list[dict[str, Any]]
    nested: list[dict[str, Any]]
    book: WrittenBook

    def arms(self) -> Iterator[tuple[str, FiledArm | None, ArmReading | None]]:
        """Each arm of it a door serves or its lines file, at each door: where, filed, served."""
        address = self.entry.address
        stand, displaced = filed_arms(self.own)
        # A round below a fork's cut is its parent's line's, restated or not.
        mint = next(line for line in self.own if line["record_type"] == "cycle_minted")
        stand = {at: arm for at, arm in stand.items() if at[0] >= (mint["cut_round"] or 0)}
        tree: dict[tuple[int, str], ArmReading] = {
            (one.facts.reading.arm.round, one.facts.reading.arm.key): one.facts.reading
            for step in self.entry.children
            if isinstance(step, HierarchyRound)
            for one in step.children
        }
        for n, key in sorted({*stand, *tree}):
            filed = stand.get((n, key)) or displaced.get((n, key))
            yield f"tree {address}/r{n}/{key}", filed, tree.get((n, key))
        if isinstance(self.dashboard, WarmingDashboard):
            return
        # The round it stands in is served twice once it closes: as it was narrated, and as it closed.
        rows: defaultdict[tuple[int, str], list[ArmReading]] = defaultdict(list)
        live = self.dashboard.current_round
        for one in live.candidates:
            rows[live.round, one.reading.arm.key].append(one.reading)
        for r in self.dashboard.rounds:
            for closed in r.candidates:
                rows[r.round, closed.reading.arm.key].append(closed.reading)
        stand, _ = filed_arms(self.chain)
        for n, key in sorted({*stand, *rows}):
            for reading in rows.get((n, key), [None]):
                yield f"dashboard {address}/r{n}/{key}", stand.get((n, key)), reading

    def sends(self) -> Iterator[tuple[int, str, dict[str, Any], dict[str, Any] | None]]:
        """Each send its spend counts, as filed: the round, the kind, the line, and a sent call's
        bill on the account's book. An inner run's send is its outer's in the round its
        `root_filing` names, at its spawned job hold's kind."""
        for line in self.chain:
            if line["record_type"] == "token_usage":
                yield line["round"] or 0, line["money"]["kind"], line, self.book.bill(line)
        for line in self.nested:
            if line["record_type"] == "token_usage":
                kind = self.book.spawned_kind(self.book.hold_of(line))
                yield line["root_filing"]["round"] or 0, kind, line, self.book.bill(line)


@dataclass(frozen=True)
class ServedLeg:
    """What a leg's stores serve, read once at every cycle's doors, an L4 outer's inner cycles
    included, and the answers its archive files that carry a verdict: one that errored does only
    where the error is charged to the configuration that answered."""

    stores: Stores
    campaigns: list[HierarchyCampaign]
    cycles: list[ServedCycle]
    verdicts: set[str]

    @classmethod
    async def read(cls, stores: Stores) -> ServedLeg:
        held: dict[Path, list[dict[str, Any]]] = {}

        def lines(ledger: Path) -> list[dict[str, Any]]:
            if ledger not in held:
                held[ledger] = _jsonl(ledger)
            return held[ledger]

        campaigns, cycles = [], []
        book = WrittenBook.of(_jsonl(stores.charges.path))
        for campaign in stores.campaigns.list_campaigns(lifecycle="all"):
            tree = await answer_read(HierarchySubtreeParams(address=campaign.campaign_id), stores)
            assert isinstance(tree, HierarchyCampaign), "a campaign's address serves its entry"
            for entry in entries_under(tree):
                if isinstance(entry, HierarchyCampaign):
                    campaigns.append(entry)
                if not isinstance(entry, HierarchyCycle):
                    continue
                subject = Subject.parse_address(entry.address)
                root = subject.path[0]
                dashboard = await answer_read(
                    CycleDashboardParams(campaign_id=root.campaign_id, cycle_id=root.cycle_id, descend=subject.descend),
                    stores,
                )
                assert isinstance(dashboard, ServedDashboard | WarmingDashboard)
                at = descend_store(stores, subject.inside).campaigns.layout(subject.path[-1])
                spans = _chain(at.ledger, lines)
                cycles.append(
                    ServedCycle(
                        entry,
                        dashboard,
                        lines(at.ledger),
                        [line for ledger, cut in spans for line in lines(ledger)[:cut]],
                        [line for ledger, _ in spans for inner in inner_cycle_ledgers(ledger) for line in lines(inner)],
                        book,
                    )
                )
        home = Root.from_env().projects_root.parent
        on_disk = list(home.glob("**/cycles/*/.runtime/cycle_events.jsonl"))
        assert 0 < len(cycles) == len(on_disk), "a cycle the leg ran, the tree does not serve"
        answers = home.glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/*")
        verdicts = {
            row["answer"]
            for path in answers
            for row in _jsonl(path)
            if row["error"] is None or ERROR_CATEGORY_INFO[ErrorCategory(row["error_category"])].charged
        }
        return cls(stores, campaigns, cycles, verdicts)


def _chain(ledger: Path, lines: Callable[[Path], list[dict[str, Any]]]) -> list[tuple[Path, int | None]]:
    """The ledgers a cycle's chain reads, root first, each with the line its child was cut at."""
    spans: list[tuple[Path, int | None]] = [(ledger, None)]
    while True:
        mint = next(line for line in lines(ledger) if line["record_type"] == "cycle_minted")
        if mint["parent"] is None:
            return spans
        cycle = CycleLayout.of_ledger(ledger).cycle_dir
        ledger = CycleLayout(Path(os.path.normpath(cycle / mint["parent"]))).ledger
        spans.insert(0, (ledger, mint["forked_at_offset"]))


def candidates_its_own(leg: ServedLeg) -> Iterator[str]:
    """A campaign serves as its candidates those its own cycles' rounds hold: an L4 outer never
    counts its inner runs'."""
    for campaign in leg.campaigns:
        deep = campaign.facts.deep
        assert deep is not None, "the subtree read serves every campaign deep"
        own = sum(len(r.children) for c in campaign.children for r in c.children if isinstance(r, HierarchyRound))
        if deep.candidates != own:
            yield f"{campaign.address} serves {deep.candidates} candidates, its own cycles hold {own}"


def counted_as_drawn(leg: ServedLeg) -> Iterator[str]:
    """An arm is served its own walk's cells and those its race caught it up on as its lines drew
    them, and a count sentence exactly where it holds fewer of its own than it was asked or any
    caught up."""
    for cycle in leg.cycles:
        for where, filed, reading in cycle.arms():
            if filed is None or reading is None or reading.samples.scored is None:
                continue
            caught, asked = len(filed.caught), filed.asked
            own = len(filed.cells) - caught
            said = (asked is not None and own < asked) or caught > 0
            served = (reading.samples.own, reading.samples.caught, reading.samples.count is not None)
            if served != (own, caught, said):
                yield f"{where} draws (own, caught, said) {(own, caught, said)}, served {served}"


def closed_as_lined(leg: ServedLeg) -> Iterator[str]:
    """Every cell a close holds of an arm its ledger walked is a `sample_scored` line of that arm,
    round and walk, the cell its walk stopped on included."""
    for cycle in leg.cycles:
        lined: defaultdict[tuple[int, str], set[tuple[str, str]]] = defaultdict(set)
        for line in cycle.own:
            match line["record_type"]:
                case "round_entered":
                    for at in [at for at in lined if at[0] >= line["round"]]:
                        del lined[at]
                case "sample_scored" if line["walk"] is not None:
                    row = line["result"]
                    lined[line["round"], line["individual_id"]].add((row["sample_key"], row["answer"]))
                case "round_closed":
                    for key, cells in line["cells"].items():
                        if (at := (line["round"], key)) not in lined:
                            continue
                        if unlined := {(k, a) for k, a, _ in cells} - lined[at]:
                            yield f"{cycle.entry.address}/r{at[0]}/{key} closes {len(unlined)} unlined cells"


def round_bills_as_filed(leg: ServedLeg) -> Iterator[str]:
    """A round's bill, by kind, is the sum of what its own sends filed as billed: a send without
    one, a replay or a call our rate priced, adds nothing, and one nothing prices reads `≥`."""
    for cycle in leg.cycles:
        if isinstance(cycle.dashboard, WarmingDashboard):
            continue
        billed: defaultdict[tuple[int, str], float] = defaultdict(float)
        tokens, unpriced = 0, False
        for n, kind, send, bill in cycle.sends():
            billed[n, kind] += 0.0
            if bill is not None:
                price, sent = bill["price"], send["input_tokens"] + send["output_tokens"]
                billed[n, kind] += price["usd"] if price["read"] == "reported" else 0.0
                tokens += sent
                unpriced |= sent > 0 and price["read"] == "unread"
        by_round, metered = cycle.dashboard.spend_by_round, cycle.dashboard.spend_metered
        served: dict[tuple[int, str], float] = {
            (n, kind): usd
            for kind, series in zip(SPEND_KIND_LABELS, by_round.series, strict=True)
            for n, usd in zip(by_round.rounds, series.billed_usd, strict=True)
        }
        where = cycle.entry.address
        for at in sorted({*billed, *served}):
            if not isclose(served.get(at, -1.0), billed.get(at, 0.0), abs_tol=1e-6):
                yield f"{where} round {at[0]} {at[1]} billed {billed.get(at)}, served {served.get(at)}"
        total = sum(billed.values())
        if not isclose(metered.billed_usd, total, abs_tol=1e-6):
            yield f"{where} billed {total} in all, served {metered.billed_usd}"
        if metered.billed_tokens != tokens:
            yield f"{where} was billed {tokens} tokens, served {metered.billed_tokens}"
        if metered.bill.startswith("≥") is not unpriced:
            yield f"{where} filed {'an' if unpriced else 'no'} unpriced send, served {metered.bill}"


def sends_name_their_arm(leg: ServedLeg) -> Iterator[str]:
    """Every send filed inside a pass names the arm it measured, and every send an L4 inner run
    filed names, in its root filing, the outer pass and arm whose cell the run measures."""
    for cycle in leg.cycles:
        for line in cycle.own:
            if line["record_type"] == "token_usage" and line["role"] is not None and line["arm"] is None:
                yield f"{cycle.entry.address}: a {line['role']} send of {line['node']} names no arm"
        for line in cycle.nested:
            if line["record_type"] == "token_usage" and line["root_filing"]["arm"] is None:
                yield f"{cycle.entry.address}: an inner send of {line['node']} names no host arm"


def arm_bills_as_filed(leg: ServedLeg) -> Iterator[str]:
    """A closed round's arm is served, by kind, the bill of the sends filed on it in that round (an inner
    run's on its host), null where none was; the remainder every other send's, so with the arms it sums to
    the round's bill; and where an arm's pass filed a send naming no arm, no arm's bill and no remainder."""

    def near(a: list[float], b: list[float]) -> bool:
        return all(isclose(x, y, abs_tol=1e-6) for x, y in zip(a, b, strict=True))

    for cycle in leg.cycles:
        if isinstance(cycle.dashboard, WarmingDashboard):
            continue
        nested = {id(line) for line in cycle.nested}
        billed: defaultdict[tuple[int, str | None, str], float] = defaultdict(float)
        filed: set[tuple[int, str | None]] = set()
        unknown: set[int] = set()
        for n, kind, send, bill in cycle.sends():
            arm = send["root_filing"]["arm"] if id(send) in nested else send["arm"]
            filed.add((n, arm))
            role = send["role"]
            if arm is None and (id(send) in nested or (role is not None and MeasurementRole(role).is_proposal)):
                unknown.add(n)
            if bill is not None and bill["price"]["read"] == "reported":
                billed[n, arm, kind] += bill["price"]["usd"]
        by_round = cycle.dashboard.spend_by_round
        round_bill = {
            (n, kind): usd
            for kind, series in zip(SPEND_KIND_LABELS, by_round.series, strict=True)
            for n, usd in zip(by_round.rounds, series.billed_usd, strict=True)
        }
        for r in cycle.dashboard.rounds:
            where, keys = f"{cycle.entry.address}/r{r.round}", {c.reading.arm.key for c in r.candidates}
            served = [(c.reading.arm.key, c.reading.spend) for c in r.candidates]
            if r.remainder is None:
                if any(n == r.round for n, _ in filed):
                    yield f"{where} filed sends, served no remainder"
                continue
            if r.round in unknown:
                if r.remainder.unknown is None or any(spend is not None for _, spend in served):
                    yield f"{where} filed a send of an arm's pass naming no arm, served a split"
                continue
            rest = [
                sum(usd for (n, arm, k), usd in billed.items() if n == r.round and arm not in keys and k == kind)
                for kind in SPEND_KIND_LABELS
            ]
            if (spent := r.remainder.spend) is None or not near(spent.billed_usd, rest):
                yield f"{where} filed {rest} beyond its arms, served {spent}"
                continue
            for key, spend in served:
                own = [billed[r.round, key, kind] for kind in SPEND_KIND_LABELS]
                if (spend is None) != ((r.round, key) not in filed):
                    yield f"{where}/{key} filed {'no' if (r.round, key) not in filed else 'a'} send, served {spend}"
                elif spend is not None and not near(spend.billed_usd, own):
                    yield f"{where}/{key} filed {own}, served {spend.billed_usd}"
            parts = [spent.billed_usd, *(spend.billed_usd for _, spend in served if spend is not None)]
            summed = [sum(column) for column in zip(*parts, strict=True)]
            whole = [round_bill.get((r.round, kind), 0.0) for kind in SPEND_KIND_LABELS]
            if not near(summed, whole):
                yield f"{where} serves its arms and remainder at {summed}, its round's bill at {whole}"


def cells_as_filed(leg: ServedLeg) -> Iterator[str]:
    """An arm's served counts are the rows its round filed for it: the cells it holds, those of
    them replayed, and those its archive files a verdict of."""
    for cycle in leg.cycles:
        for where, filed, reading in cycle.arms():
            cells = [] if filed is None else list(filed.cells.values())
            held = (
                (len(cells), sum(replay for _, replay in cells)) if cells else (None, None),
                sum(answer in leg.verdicts for answer, _ in cells),
            )
            served = None
            if reading is not None:
                n = 0 if reading.own is None else reading.own.n
                served = ((reading.samples.scored, reading.samples.cached), n)
            if served != held:
                yield f"{where} files ((cells, replayed), verdicts) {held}, served {served}"


def stop_as_declared(leg: ServedLeg) -> Iterator[str]:
    """A cycle is served stopped exactly as its ledger's last declared phase states it."""
    for cycle in leg.cycles:
        phases = [line for line in cycle.own if line["record_type"] == "run_phase"]
        state = phases[-1]["state"] if phases else {"run_phase": None}
        declared = None
        if (reason := state.get("stop_reason")) is not None:
            declared = (reason, state.get("cause"), state["detail"], phases[-1]["timestamp"])
        for door, stop in (("tree", cycle.entry.state.stop), ("dashboard", cycle.dashboard.stop)):
            served = None
            if stop is not None:
                said = stop.model_dump(mode="json")
                served = (said["stop_reason"], said["cause"], said["detail"], said["at"])
            if served != declared:
                yield f"{door} {cycle.entry.address} declared {declared}, served {served}"


def bench_counts_as_filed(leg: ServedLeg) -> Iterator[str]:
    """A head-to-head counts, for an arm, its pair and each contrast it joins, the bench rows of the
    pass that graded the arm its archive files a verdict of, and serves no campaign so graded unread."""
    subjects: defaultdict[str, list[Subject]] = defaultdict(list)
    for held in leg.stores.campaigns.list_campaigns(lifecycle="all"):
        subjects[held.dataset_name].append(Subject(held.campaign_id))
    # One table a dataset: no column reads an L4 outer and a target's campaign as one quantity.
    tables = [table for of in subjects.values() if (table := subject_evidence(leg.stores, of).head_to_head) is not None]
    filed: dict[tuple[str, str], set[str]] = {}
    for cycle in leg.cycles:
        campaign = Subject.parse_address(cycle.entry.address).campaign_id
        for line in cycle.own:
            # A pass a stop cut short is read nowhere, and a verify names no subject.
            if line["record_type"] == "pass_graded" and line["state"] == "read" and line["subject"]:
                sent = line["verification"]
                rows = {key for key, answer, _ in sent["cells"] if answer in leg.verdicts}
                filed[campaign, sent["sp_hash"]] = rows
    selected: defaultdict[str, set[str]] = defaultdict(set)
    for row in [row for table in tables for row in table.rows]:
        origin, pick, pair = row.bench.origin, row.bench.selected, row.bench.vs_origin
        if origin is None and pick is None and any(at[0] == row.campaign_id for at in filed):
            yield f"{row.campaign_id} graded a bench pass, served none"
        for reading, member in ((origin, pair.a), (pick, pair.b)):
            if reading is None:
                continue
            rows = filed.get((row.campaign_id, reading.sp_hash), set())
            if reading is pick:
                selected[row.campaign_id] = rows
            served = (reading.n, reading.n if member is None else member.n)
            if served != (len(rows), len(rows)):
                yield f"{row.campaign_id} {reading.arm.label} filed {len(rows)} bench rows, served (arm, pair) {served}"
    for contrast in [contrast for table in tables for contrast in table.contrasts]:
        arms = [*contrast.a.replicates, *contrast.b.replicates]
        shared = set.intersection(*(selected[arm] for arm in arms))
        n = None if contrast.lift is None else contrast.lift.estimate.n
        if set(contrast.differences) != shared or n != (len(shared) if len(shared) > 1 else None):
            yield f"{arms} share {len(shared)} filed bench rows, served {n}"


def walked_once(leg: ServedLeg) -> Iterator[str]:
    """A walk reads a cell once: past its round's last entry, no arm's lines file a (walk, draw,
    cell) again once one carried a verdict; an errored attempt the configuration is not charged is
    asked again (`turns.py::_Phase.owed_catch_ups`)."""
    for cycle in leg.cycles:
        read: set[tuple[int, str, int, str, str]] = set()
        for line in cycle.own:
            match line["record_type"]:
                case "round_entered":
                    read = {at for at in read if at[0] < line["round"]}
                case "sample_scored" if line["walk"] is not None:
                    row = line["result"]
                    at = (line["round"], line["individual_id"], line["walk"], line["draw"])
                    if (*at, row["sample_key"]) in read:
                        yield f"{cycle.entry.address}/r{at[0]}/{at[1]} walk {at[2]} {at[3]} files {row['sample_key'][:8]} again"
                    if row["error"] is None or ERROR_CATEGORY_INFO[ErrorCategory(row["error_category"])].charged:
                        read.add((*at, row["sample_key"]))


def read_within_draw(leg: ServedLeg) -> Iterator[str]:
    """A round's arms and its parent read no row past its draw: every arm walk opens on the whole
    draw (`sample_total`), so the rows they read together number no more than it; the origin
    panel's and the bench's reads are the round's past its draw, by design."""
    for cycle in leg.cycles:
        read: defaultdict[int, set[str]] = defaultdict(set)
        drawn: dict[int, int] = {}
        for line in cycle.own:
            if line["record_type"] != "sample_scored" or line["role"] not in ("panel", "parent"):
                continue
            read[line["round"]].add(line["result"]["sample_key"])
            if line["role"] == "panel" and line["draw"] == "own":
                drawn[line["round"]] = max(drawn.get(line["round"], 0), line["sample_total"])
        for rnd, total in drawn.items():
            if len(read[rnd]) > total:
                yield f"{cycle.entry.address}/r{rnd} read {len(read[rnd])} rows on a draw of {total}"


def bought_within_ceiling(leg: ServedLeg) -> Iterator[str]:
    """A round's arm walks and the parent's reads buy no more cells, unreplayed, than its wiring's
    ceiling; its origin-panel reads (`panel_cells`) are unknown before the walk, so unasserted."""
    for cycle in leg.cycles:
        wired = [line for line in cycle.chain if line["record_type"] == "run_wiring"]
        for line in cycle.own if wired else ():
            if line["record_type"] == "round_closed" and line["round"] > 0:
                walk = sum(not r for cells in line["cells"].values() for _, _, r in cells)
                if walk > (ceiling := wired[-1]["round_walk_cells_ceiling"]):
                    yield f"{cycle.entry.address}/r{line['round']} bought {walk} > {ceiling}"


def ranked_crown(leg: ServedLeg) -> Iterator[str]:
    """A round a ranking selector crowned files the rule it ranked by as what decided it, never
    the race's pairing (`RankingSelector.select`)."""
    root, campaigns = Root.from_env(), leg.stores.campaigns
    selectors = {
        held.campaign_id: select_optimizer(
            cycle_config(leg.stores, campaigns.campaign_cycle(held.root_hop)).config.optimization, root
        ).selector
        for held in campaigns.list_campaigns(lifecycle="all")
    }
    # A member declares the protocol by subclassing it, which no `isinstance` reads.
    ranks_by = {
        held: selector.name for held, selector in selectors.items() if RankingSelector in type(selector).__mro__
    }
    ranked = {"state": ReadingState.RANKED.value, "a": None, "b": None}
    for cycle in leg.cycles:
        rule = ranks_by.get(Subject.parse_address(cycle.entry.address).campaign_id)
        for line in cycle.own if rule else ():
            election = line.get("election") if line["record_type"] == "round_closed" else None
            if election and election["ending"] == RoundEnding.CROWNED.value:
                said = {k: election["deciding_pair"][k] for k in (*ranked, "ranked_by")}
                if said != ranked | {"ranked_by": rule}:
                    yield f"{cycle.entry.address}/r{line['round']} crowned by {rule}, filed {said}"


def nested_reads_as_top(leg: ServedLeg) -> Iterator[str]:
    """A nested address serves its entry in its top campaign's read: at the head, at the middle line of the top's
    root ledger, and under the abort lens, which reads alike at every depth."""

    async def read(address: str, at: int | None, lens: str | None) -> HierarchyCampaign | HierarchyCycle:
        root = leg.stores.campaigns.campaign(Subject.parse_address(address).root_campaign_id).root_hop
        at_cycle = None if at is None else Subject(root.campaign_id, root.cycle_id).address
        params = HierarchySubtreeParams(address=address, at=at, at_cycle=at_cycle, lens=lens)
        served = await answer_read(params, leg.stores)
        assert isinstance(served, HierarchyCampaign | HierarchyCycle), "an address serves its entry"
        return served

    async def nested_in(address: str, at: int | None, lens: str | None) -> dict[str, str]:
        # Digests, so no top tree stays held while its nested reads build theirs.
        return {
            e.address: stable_hash(e.model_dump(mode="json"))
            for e in entries_under(await read(address, at, lens))
            if isinstance(e, HierarchyCampaign | HierarchyCycle) and Subject.parse_address(e.address).inside
        }

    async def wrong() -> list[str]:
        found: list[str] = []
        hosts = {Subject.parse_address(c.address).root_campaign_id for c in leg.campaigns if c.parent is not None}
        for held in [c for c in leg.stores.campaigns.list_campaigns(lifecycle="all") if c.campaign_id in hosts]:
            middle = len(_jsonl(leg.stores.campaigns.layout(held.root_hop).ledger)) // 2
            for at, lens in ((None, None), (middle, None), (None, "abort:all_off")):
                for address, digest in (await nested_in(held.campaign_id, at, lens)).items():
                    served = await read(address, at, lens)
                    if stable_hash(served.model_dump(mode="json")) != digest:
                        found.append(f"{address} at {at} under {lens} serves otherwise than its top read")
        return found

    yield from asyncio.run(wrong())


INVARIANTS: tuple[Callable[[ServedLeg], Iterator[str]], ...] = (
    nested_reads_as_top,
    candidates_its_own,
    counted_as_drawn,
    closed_as_lined,
    walked_once,
    read_within_draw,
    round_bills_as_filed,
    sends_name_their_arm,
    arm_bills_as_filed,
    cells_as_filed,
    stop_as_declared,
    bench_counts_as_filed,
    bought_within_ceiling,
    ranked_crown,
)


def served_wrong(stores: Stores) -> list[str]:
    """What the leg's *stores* serve that the records on disk do not say, by invariant."""
    leg = asyncio.run(ServedLeg.read(stores))
    return [f"{rule.__name__}: {said}" for rule in INVARIANTS for said in rule(leg)]


def held_to_its_records(stores: Stores) -> None:
    if wrong := served_wrong(stores):
        raise SystemExit("\n".join(["offline run: served otherwise than filed", *wrong]))


def digests() -> dict[str, str]:
    check_every_treatment(root := Root.from_env())
    out = {"estimator": BehaviourKeys.held().cell_estimator}
    for name in sorted(MANIFESTS.table):
        selected = select_optimizer(bench_choice(name), root)
        out[f"treatment:{name}"] = selected.treatment(
            frozenset(Presumption), PackShelf(install=root.block_packs, account=None)
        ).digest
    return out


_HEX_TOKEN = re.compile(r"(?<![0-9a-f])[0-9a-f]{6,}(?![0-9a-f])")


def cut_from_keys(hashed: Any, read: Iterable[str]) -> list[str]:
    """Each whole hex token of *hashed* cut from a value the run read off the key file (*read*): a
    key hashing one is no fixpoint, as the run under the key it writes cuts another."""
    text = hashed if isinstance(hashed, str) else json.dumps(hashed, sort_keys=True)
    return sorted({t for t in _HEX_TOKEN.findall(text) for v in read if v.startswith(t) or t.startswith(v)})  # fmt: skip


def behaviour_keys(home: Path, names: Sequence[str]) -> bool:
    """Regenerates `optimizer_contract.py::BEHAVIOUR_KEYS_FILE` from each built-in's straight-run trace in
    *home*, naming it on a `wrote` or `unchanged` line (`gate.py::_rewrote`); `True` where it moved,
    or where a key would hash what the held keys cut (`cut_from_keys`), which it never writes: what
    a run read off the file vouches for the run under the key it writes, so one run proves it."""
    builtin = {
        n for n in MANIFESTS.table
        if MANIFESTS.get(n).directory.is_relative_to(PACKAGE_ROOT)
    }  # fmt: skip
    held = BehaviourKeys.held()
    read = [*held.fingerprints.values(), held.estimator, *digests().values()]
    fingerprints = {n: f for n, f in held.fingerprints.items() if n in builtin}
    if held.world != WORLD:
        fingerprints = {}
    cut: dict[str, list[str]] = {}

    def keyed(key: str, workspace: Path, hashed: list[Any], sent: Iterable[str]) -> str:
        texts = [(workspace / "requests" / n).read_text(encoding="utf-8") for n in sent]
        if tokens := cut_from_keys([hashed, texts], read):
            cut[key] = tokens
        return stable_hash(hashed)

    for name in sorted(builtin.intersection(names)):
        trace = BehaviourTrace.read(home / name)
        material = [trace.decisions, trace.requests, unrun(name, home)]
        fingerprints[name] = keyed(name, home / name, material, trace.requests)
    fingerprint, corpus_file = held.estimator, BEHAVIOUR_KEYS_FILE.parent / ESTIMATOR_CORPUS
    corpus = corpus_file.read_text(encoding="utf-8")
    if "potter" in names and (nested := home / "potter" / L4 / TRACE).is_file():
        inner = BehaviourTrace.read(nested.parent)
        fingerprint = keyed("estimator", nested.parent, inner.inner_half(), inner.inner_requests)
        # `stable_hash`'s own canonical form, so the key is the hash of the file a reader opens.
        corpus = json.dumps(inner.inner_half(), sort_keys=True, separators=(",", ":"))
    if len(corpus.encode()) >= ESTIMATOR_CORPUS_MAX_BYTES:
        print(f"refused estimator: its corpus holds {len(corpus.encode()):,} bytes, past its bound")
        return True
    if cut:
        for key, tokens in sorted(cut.items()):
            print(f"refused {key}: it hashes {tokens}, cut from a held key, so it is no fixpoint")
        return True
    kept = BehaviourKeys(
        world=WORLD,
        fingerprints=dict(sorted(fingerprints.items())),
        estimator=fingerprint,
        estimator_corpus=ESTIMATOR_CORPUS,
    )
    text = json.dumps(kept.model_dump(mode="json"), indent=1) + "\n"
    wrote = False
    for path, content in ((corpus_file, corpus), (BEHAVIOUR_KEYS_FILE, text)):
        moved = replace_changed(path, content)
        print(f"{'wrote' if moved else 'unchanged'} {path.relative_to(REPO).as_posix()}")
        wrote |= moved
    return wrote


_OPTIMIZERS = PACKAGE_ROOT / "application" / "optimizers"


def _toolkit(path: Path) -> bool:
    """The optimizer toolkit, which no built-in's package holds and members import (`gate.py::_MEMBER_FENCE`)."""
    return path.parent == _OPTIMIZERS or path.is_relative_to(_OPTIMIZERS / "variation")


def unrun(name: str, home: Path) -> dict[str, list[str]]:
    """Per file declaring *name*'s members (`member_files`) and each toolkit file they import, by
    package-relative path, the code its straight run cannot vouch for: what the world ran is keyed
    by its behaviour, the rest by its AST (`_unvouched`). Raises where the run's ran-lines name none of those files,
    which would read as "nothing ran" (a trace filed by another tree, a leg that filed nothing)."""
    ran = ran_lines(home / name, recursive=False)
    roster = select_optimizer(bench_choice(name), Root.from_env()).member_nodes
    files = {
        path.relative_to(PACKAGE_ROOT).as_posix(): path for n in roster for path in member_files(NODE_MEMBERS.table[n])
    }
    todo = list(files.values())
    while todo:
        for rel in imported_files(todo.pop()):
            path = PACKAGE_ROOT.parent / rel
            if _toolkit(path) and (key := path.relative_to(PACKAGE_ROOT).as_posix()) not in files:
                files[key] = path
                todo.append(path)
    if not ran.keys() & files.keys():
        raise LookupError(f"{home / name}'s ran-lines name no file declaring {name}'s members")
    return {
        rel: _unvouched(ast.parse(path.read_text(encoding="utf-8")).body, ran[rel], "", inside=False)
        for rel, path in sorted(files.items())
    }


_BODIES = ("body", "orelse", "finalbody", "handlers", "cases")


def _unvouched(nodes: list[Any], ran: set[int], path: str, *, inside: bool) -> list[str]:
    """Each statement's `ast.dump` (no positions: formatting and comments never key) under its
    nesting path, its bodies walked apart: every statement outside a function body, which runs at
    import whatever the run reached, and each one inside that the run never reached. A def keys
    its decorators and defaults, never its name or parameters: its body's behaviour is the trace.
    A scope's imports key as one sorted set of the names they bind (`_bound`), never their modules
    or order, so re-pointing, re-sorting or splitting an import re-keys nothing."""
    keyed: list[str] = []
    bound: set[str] = set()
    for node in nodes:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            args = node.args
            header = [*node.decorator_list, *args.defaults, *filter(None, args.kw_defaults)]
            keyed += [f"{path}def {ast.dump(e)}" for e in header]
            keyed += _unvouched(node.body, ran, f"{path}def/", inside=True)
            continue
        bodies = [f for f in _BODIES if isinstance(getattr(node, f, None), list)]
        first = getattr(node, "lineno", None) or node.pattern.lineno
        last = getattr(node, "end_lineno", None) or node.body[-1].end_lineno
        vouched = inside and any(at in ran for at in range(first, last + 1))
        if not vouched and isinstance(node, ast.Import | ast.ImportFrom):
            bound.update(_bound(node))
        elif not vouched:
            head = copy.copy(node)
            for field in bodies:
                setattr(head, field, [])
            keyed.append(path + ast.dump(head))
        for field in bodies:
            keyed += _unvouched(getattr(node, field), ran, f"{path}{type(node).__name__}.{field}/", inside=inside)
    return [f"{path}import {','.join(sorted(bound))}"] * bool(bound) + keyed


def _bound(node: ast.Import | ast.ImportFrom) -> list[str]:
    """Each name an import binds with what it binds: a from-import its alias's name and asname,
    never its module or level; a plain import its alias's asname, else its dotted name's first
    component."""
    if isinstance(node, ast.ImportFrom):
        return [f"{a.name} as {a.asname}" if a.asname else a.name for a in node.names]
    return [a.asname or a.name.split(".")[0] for a in node.names]


@contextlib.contextmanager
def traced(out: Path) -> Iterator[None]:
    """Files into *out* as the leg ends each package line a function of it ran, as PEP 669 reports
    it (once a line, then disabled, so the leg pays for each line once; re-enabled as the next leg
    starts), by package-relative POSIX path, so a trace reads the same from every tree, the lines
    its producer's retire included. A code object that starts files its first line too: PEP 669
    fires no LINE for a body on its RESUME line, so a one-line lambda would file none."""
    package = f"{PACKAGE_ROOT}{os.sep}"
    ran: dict[str, set[int]] = defaultdict(set)
    monitoring = sys.monitoring

    def line(code: types.CodeType, at: int) -> object:
        if code.co_filename.startswith(package):
            ran[code.co_filename].add(at)
        return monitoring.DISABLE

    def start(code: types.CodeType, _offset: int) -> object:
        return line(code, code.co_firstlineno)

    callbacks = {monitoring.events.LINE: line, monitoring.events.PY_START: start}
    monitoring.use_tool_id(monitoring.COVERAGE_ID, OFFLINE_RUN)
    for event, callback in callbacks.items():
        monitoring.register_callback(monitoring.COVERAGE_ID, event, callback)
    monitoring.set_events(monitoring.COVERAGE_ID, sum(callbacks))
    monitoring.restart_events()
    try:
        yield
    finally:
        # The leg's producer retires inside its trace, straight or pooled (`serve_legs`), so both
        # file the same lines and a pooled worker holds no token of a home it served.
        producer_lock.retire_producer(Root.from_env().jobs_dir)
        monitoring.set_events(monitoring.COVERAGE_ID, 0)
        for event in callbacks:
            monitoring.register_callback(monitoring.COVERAGE_ID, event, None)
        monitoring.free_tool_id(monitoring.COVERAGE_ID)
        lines = {Path(name).relative_to(PACKAGE_ROOT).as_posix(): sorted(at) for name, at in ran.items()}
        (out / f"{RAN_LINES}-{os.getpid()}.json").write_text(json.dumps(lines), encoding="utf-8")


def _function_lines(path: Path) -> set[int]:
    """A module or class body runs at import, which says nothing of what the run reached."""
    todo = [(compile(path.read_text(encoding="utf-8"), str(path), "exec"), False)]
    lines: set[int] = set()
    while todo:
        code, inside = todo.pop()
        inside = inside or bool(code.co_flags & inspect.CO_NEWLOCALS)
        if inside:
            lines.update(at for _, _, at in code.co_lines() if at is not None)
        todo.extend((const, inside) for const in code.co_consts if isinstance(const, types.CodeType))
    return lines


def ran_lines(workspace: Path, *, recursive: bool) -> defaultdict[str, set[int]]:
    """The lines the legs run in *workspace* ran, by package-relative path; its own process alone
    unless *recursive*."""
    ran: defaultdict[str, set[int]] = defaultdict(set)
    pattern = f"{RAN_LINES}-*.json"
    for filed in workspace.rglob(pattern) if recursive else workspace.glob(pattern):
        for name, lines in json.loads(filed.read_text(encoding="utf-8")).items():
            ran[name].update(lines)
    return ran


def coverage_by_package(home: Path) -> list[str]:
    ran = ran_lines(home, recursive=True)
    counted: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for path in PACKAGE_ROOT.rglob("*.py"):
        parts = path.relative_to(PACKAGE_ROOT).parts
        package = "/".join(parts[: min(2, len(parts) - 1)]) or "promptpotter"
        body = _function_lines(path)
        counted[package][0] += len(body & ran["/".join(parts)])
        counted[package][1] += len(body)
    total = [sum(hit for hit, _ in counted.values()), sum(n for _, n in counted.values())]
    return [
        f"coverage {package}: {hit}/{n} function-body lines ran ({100 * hit // max(n, 1)}%)"
        for package, (hit, n) in sorted({**counted, "(all)": total}.items())
    ]


def named_home() -> Path:
    named = os.environ.get("PROMPTPOTTER_HOME")
    if not named:
        raise SystemExit("offline run: set PROMPTPOTTER_HOME to the directory it may write into")
    return Path(named.removeprefix("\\\\?\\")).expanduser().resolve()


def unreached(names: Sequence[str]) -> dict[str, tuple[str, ...]]:
    """Per optimizer, the member packages and manifest directories it neither imports nor resolves."""

    def owned(directory: Path) -> str | None:
        full = directory.resolve()
        return f"{full.relative_to(REPO).as_posix()}/" if full.is_relative_to(REPO) else None

    # A toolkit kind's module is no member package: every optimizer reaches the toolkit (`shared`).
    packages = {
        node: owned(source.parent)
        for node, member in NODE_MEMBERS.table.items()
        if (source := Path(inspect.getfile(type(member)))).parent != _OPTIMIZERS
    }
    owners = {d for d in packages.values() if d} | {
        d for n in MANIFESTS.table if (d := owned(MANIFESTS.get(n).directory))
    }

    def imports(files: Iterable[Path]) -> set[str]:
        hit: set[str] = set()
        for path in files:
            for target in imported_files(path):
                hit.update(d for d in owners if target.startswith(d))
        return hit

    # Only the optimizers package imports a member package (`gate.py::_IMPORTS_OPTIMIZER`).
    shared = imports(Path(optimizers.__file__).parent.glob("*.py"))
    out = {}
    for name in names:
        selected = select_optimizer(bench_choice(name), Root.from_env())
        named = [packages.get(n) for n in selected.member_nodes] + [owned(d) for d in selected.directories]
        reached = shared | {d for d in named if d}
        todo = list(reached)
        while todo:
            fresh = imports((REPO / todo.pop()).rglob("*.py")) - reached
            reached |= fresh
            todo.extend(fresh)
        out[name] = tuple(sorted(owners - reached))
    return out


def optimizer_keys(kept: LastGreen, names: Sequence[str], *, controlled: bool) -> dict[str, str]:
    # A controlled workspace runs several optimizers, so it reads every one.
    skipped = {} if controlled else unreached(names)
    # Its own output is no source: regenerating the keys reruns no optimizer.
    keyed = BEHAVIOUR_KEYS_FILE.relative_to(REPO).as_posix()
    return {name: kept.key(OFFLINE_RUN_READS, without=(*skipped.get(name, ()), keyed)) for name in names}


def still_green(home: Path, keys: dict[str, str]) -> set[str]:
    # In the workspace, never the clone's store: another tree rewriting the shared home takes it.
    stamps = {n: home / n / GREEN for n in keys}
    return {n for n, k in keys.items() if stamps[n].is_file() and stamps[n].read_text("utf-8") == k}


def holds_run(home: Path, run: str) -> bool:
    try:
        return bool(json.loads((home / STAMP).read_text(encoding="utf-8")).get("run") == run)
    except OSError, ValueError:
        return False


def claim_home(home: Path, stamp: dict[str, object]) -> Path:
    """Stamped before anything else is written, so a killed run leaves a claimable home."""
    if home.is_dir() and any(home.iterdir()):
        if not (home / STAMP).is_file():
            raise SystemExit(f"offline run: {home} holds files and no {STAMP}; refusing to write")
        rmtree_robust(home)
    home.mkdir(parents=True, exist_ok=True)
    (home / STAMP).write_text(json.dumps(stamp, indent=1) + "\n", encoding="utf-8")
    return home


def prepared_home(home: Path, stamp: dict[str, object], due: Sequence[str], *, held: bool) -> None:
    """*home* cleared for *due*'s workspaces."""
    if held:
        for name in due:
            if (home / name).exists():
                rmtree_robust(home / name)
    else:
        claim_home(home, stamp)


def child_env() -> dict[str, str]:
    """The env a leg's process starts under, its data root unnamed (`leg_env`)."""
    env = dict(os.environ)
    for key in [*env, *Settings.model_fields]:
        if key.endswith(("_KEY", "_TOKEN")):
            env[key] = ""
    # The SDKs refuse an EMPTY key before sending; every transport they could reach is faked.
    env.update(dict.fromkeys(PROVIDER_KEYS, NOT_A_KEY), PYTHONUTF8="1")
    return env


def leg_env(root: Path) -> dict[str, str]:
    """A leg's data root, and its box key beside it, never under it (`identity/sealing.py::key_path`)."""
    box_key = long_path(root.with_name(f"{root.name}.box.key"))
    return {"PROMPTPOTTER_HOME": long_path(root), "BOX_KEY_FILE": box_key}


def decided(workspace: Path, *, after: int) -> dict[str, Any]:
    """Less what a resume legitimately moves: its init records, the checkouts it deleted, the round
    it re-enters, and which of a round's cells it paid and which it replayed, by path (`CELL_ROWS`): a
    cell answered before a pause inside a round replays on the resume. The harness's call counts
    stay, so a resume that re-walked a banked round reads MOVED."""
    doc = BehaviourTrace.read(workspace).decisions
    kept = {k: v for k, v in doc["ledger"].items() if k not in RESUME_APPENDS}
    rounds = [r for r in doc["rounds"] if r["round"] > after]
    out: dict[str, Any] = unsplit({**doc, "ledger": kept, "rounds": rounds})
    return out


def unsplit(node: Any, key: str = "") -> Any:
    """*node* less which of a round's cells a launch paid and which it replayed (`ROW_SPLIT`)."""
    if isinstance(node, list):
        return [unsplit(v) for v in node]
    if not isinstance(node, dict):
        return node
    if key in CELL_ROWS:
        return {
            arm: [
                {k: v for k, v in row.items() if k not in ROW_SPLIT} if isinstance(row, dict) else row for row in rows
            ]
            for arm, rows in node.items()
        }
    return {k: unsplit(v, k) for k, v in node.items()}


def recombined(workspace: Path, host: str) -> int:
    """Distinct lineages naming two parents whose *host* step moved a locus."""
    found: set[str] = set()

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            steps = node.get("variations")
            if (
                len(node.get("parent_ids") or ()) == 2
                and isinstance(steps, list)
                and any(s["node"].endswith(f":{host}") and s["loci"] for s in steps)
            ):
                found.add(json.dumps(node, sort_keys=True))
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    for path in data_root(workspace).glob("projects/*/campaigns/*/cycles/*/rounds/*.json"):
        walk(json.loads(path.read_text(encoding="utf-8")))
    return len(found)


def crossed_legs(pause_after: int, by_l2: Path) -> bool:
    """Prints the crossover legs' reading (*by_l2* the last of them); True where they held."""
    straight, paused = (by_l2.parent / leg for leg in (CROSSED, f"{CROSSED}-{RESUMED}"))
    hosted = {
        "locus_crossover": recombined(straight, "locus_crossover"),
        "l1_generate": recombined(straight, "l1_generate"),
        "l2_context": recombined(by_l2, "l2_context"),
    }
    twins = [decided(at, after=pause_after) for at in (straight, paused)]
    # A move of the bill alone is spend, read beside the record: a hole never replays.
    # A stopped pass the resume sends again replays its cells and files again: each counts once.
    cells = [twin.pop("harness")["backend_cells"] for twin in twins]
    for twin in twins:
        passes = twin["ledger"]["passes_graded"]
        for graded in passes:
            del graded["reserve_tokens"], graded["reserve_usd"]
        twin["ledger"]["passes_graded"] = sorted({json.dumps(g, sort_keys=True) for g in passes})
    same = twins[0] == twins[1]
    # The origin's charged errors stand in the bar its first election read, which the resume replays.
    charged = sum(
        r["record_type"] == "arm" and r["round"] == 0 and '"PIPELINE"' in json.dumps(r) for r in leg_ledger(straight)
    )
    print(
        f"potter: crossover on, two-parent arms recombined by host {hosted}; its origin charged "
        f"{charged} pipeline errors; paused after round {pause_after} and resumed, decisions "
        f"{'UNMOVED' if same else 'MOVED'} (backend cells {cells[0]} -> {cells[1]}); hosted by L2, "
        f"rounds {(uneven := uneven_rounds(by_l2)) or 'NONE'} walked unevenly"
    )
    return all(hosted.values()) and same and charged > 0 and bool(uneven)


def uneven_rounds(workspace: Path) -> list[int]:
    """The rounds of a leg's line whose proposed arms walked apart: one ended its own walk early and
    one stopped where its own was whole, the whole draw (no catch-up sends one past it). Only there
    does a number read off another arm's walk differ from one read off the arm's own."""
    walked: defaultdict[int, set[bool]] = defaultdict(set)
    for (n, _), arm in filed_arms(leg_ledger(workspace))[0].items():
        if asked := arm.asked or 0:
            walked[n].add(len(arm.cells) < asked)
    return [n for n, short in walked.items() if short == {True, False}]


def less_heals(workspace: Path) -> dict[str, Any]:
    """Less what a heal adds to a call: its sends, and the failed attempts the call records."""
    doc = BehaviourTrace.read(workspace).decisions
    calls = sorted(
        ({**c, "repairs": None} for c in doc["ledger"]["optimizer_calls"]), key=lambda c: json.dumps(c, sort_keys=True)
    )
    harness = {k: v for k, v in doc["harness"].items() if k != "llm_calls"}
    return {**doc, "ledger": {**doc["ledger"], "optimizer_calls": calls}, "harness": harness}


def healed_leg(healed: Path) -> bool:
    """Prints the healed leg's reading; True where it decided what potter's straight run did."""
    potter = healed.parent
    calls = BehaviourTrace.read(healed).decisions["ledger"]["optimizer_calls"]
    moved = _moved(less_heals(healed), less_heals(potter), "decisions", 2)
    print(
        f"potter: {len(HEALS)} calls answered invalid healed, {sum(len(c['repairs'] or ()) for c in calls)} "
        f"failed attempts recorded; decisions {'MOVED ' + ', '.join(moved) if moved else 'UNMOVED'}"
    )
    return not moved


def unhealed_marks(workspace: Path) -> Counter[str]:
    """Each parse failure the run recorded: L1's by round, a layer's warning, a child's refusal."""
    doc = BehaviourTrace.read(workspace).decisions
    marks = Counter(w["kind"] for w in doc["ledger"]["round_warnings"])
    for r in doc["rounds"]:
        if r["l1_parse_failure"] is not None:
            marks[r["l1_parse_failure"]] += 1
        for arm in r["arms"].values():
            marks.update(arm["failures"] or [])
    parse_failures = (PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING, "layer_parse_failure")
    return Counter({mark: n for mark, n in marks.items() if mark in parse_failures})


def unhealed_leg(name: str, unhealed: Path) -> bool:
    """Prints the unhealed leg's reading; True where the run recorded each call's mark once."""
    marks, owed = unhealed_marks(unhealed), Counter(mark for _, mark in UNHEALED[name].values())
    print(
        f"{name}: {len(UNHEALED[name])} calls answered invalid on every send, recorded "
        f"{dict(sorted(marks.items()))}{'' if marks == owed else f' (owed {dict(owed)})'}"
    )
    return marks == owed


def moved_against(home: Path, earlier: Path, names: Sequence[str]) -> list[str]:
    """Per trace every leg of *names* wrote, which of its fields moved against *earlier*'s home,
    then which of its derived files did; a leg the earlier run lacks has no base."""
    said = []
    for name in names:
        legs = [home / name / TRACE, *(home / name).glob(f"*/{TRACE}")]
        for trace in sorted(t for t in legs if t.is_file()):
            leg = trace.parent.relative_to(home).as_posix()
            if not (then := earlier / leg / TRACE).is_file():
                said.append(f"{leg}: against {earlier}: no base")
                continue
            now, base = BehaviourTrace.read(trace.parent), BehaviourTrace.read(then.parent)
            derived = derived_moved(now.derived(trace.parent), base.derived(then.parent))
            verdicts = ["MOVED " + ", ".join(moved) if moved else "UNMOVED" for moved in (now.moved(base), derived)]
            said.append(f"{leg}: against {earlier}: {verdicts[0]}; derived {verdicts[1]}")
    return said


def derived_moved(now: dict[str, dict[str, str]], then: dict[str, dict[str, str]]) -> list[str]:
    """The derived files whose digest moved, by name; a cycle one side lacks, by its label."""
    return sorted(
        {
            name if label in now and label in then else label
            for label in now.keys() | then.keys()
            for name in now.get(label, {}).keys() | then.get(label, {}).keys()
            if now.get(label, {}).get(name) != then.get(label, {}).get(name)
        }
    )


def read_straight(name: str, workspace: Path, *, leg: str = "") -> int:
    """Prints the straight run's reading, *leg* naming a straight run beside it; nonzero where its
    bench is ungraded, or a race that settles arms `locked_in` (`LOCKS_IN`) settled none."""
    said = f"{name} {leg}" if leg else name
    decisions = BehaviourTrace.read(workspace).decisions
    ran = decisions["run"]
    (cycle,) = (data_root(workspace) / PROJECTS_DIR).glob("*/campaigns/*/cycles/*")
    locked = sum(arm["locked_at"] is not None for r in decisions["rounds"] for arm in r["arms"].values())
    if name in LOCKS_IN:
        print(f"{said}: its race settled {locked} arms locked_in{'' if locked else ' (owed 1+)'}")
    bench = ran["bench"]
    lift = None if bench is None else bench["vs_origin"]["lift"]
    headline = (
        f"{lift['value']:+.3f}"
        if lift is not None
        else "NO BENCH HEADLINE"
        if bench is None
        else f"none ({bench['vs_origin']['read']})"
    )
    print(f"{said}: {ran['stop_reason']}, bench lift {headline} -- {cycle}")
    return int(not _graded(bench) or (name in LOCKS_IN and not locked))


def seeded_leg(name: str, workspace: Path) -> bool:
    """*name*'s straight run on a second seed, read as its straight run is."""
    return not read_straight(name, workspace, leg=SEEDED)


def even_leg(name: str, workspace: Path) -> bool:
    """*name*'s race in an A/A world: the arms it cut of those it raced past the origin, every one
    a false cut, read against the race's ε. ε bounds a posterior at each look, never the rate over
    a walk's looks, so the reading decides nothing; a leg that raced no arm fails."""
    epsilon = select_optimizer(bench_choice(name), Root.from_env()).knobs_of("pobb", PoBBKnobs).epsilon
    raced = [arm for r in BehaviourTrace.read(workspace).decisions["rounds"][1:] for arm in r["arms"].values()]
    if not raced:
        print(f"{name} {EVEN}: FAILED -- no arm raced past the origin")
        return False
    cut = sum(arm["eliminated"] is not None for arm in raced)
    over = " (ABOVE ε)" if cut / len(raced) > epsilon else ""
    print(f"{name} {EVEN}: an A/A race cut {cut} of {len(raced)} arms, against ε {epsilon}{over}")
    return True


def _the_record(workspace: Path) -> dict[str, Any]:
    """A trace's decisions less the bill: the harness's counts, and which walk paid a cell and which
    replayed it (a cell the press bought ahead and no turn took replays on the arm's next walk)."""
    decisions = BehaviourTrace.read(workspace).decisions
    record: dict[str, Any] = unsplit({k: v for k, v in decisions.items() if k != "harness"})
    return record


def read_warm(name: str, pause_after: int, workspace: Path) -> bool:
    """*name*'s warm run against the same pressed, and each paused inside a walk then resumed:
    each reads the record the warm run filed, on a ruler that holds a level past round 1."""
    home, failed = workspace.parent, 0
    rows = {leg: rows_read(home / leg) for leg in (WARM, PRESSED, RESUMED, PRESSED_RESUMED)}
    # Past round 1 (round 0 is the origin's) a ruler stands, so a race choosing rows by it never reads cold.
    if cold := [leg for leg, read in rows.items() if "cold" in read[2:]]:
        print(f"{name}: a warm leg chose its rows on a cold ruler past round 1: {cold} {rows}")
        failed += 1
    same_pressed = _the_record(home / PRESSED) == _the_record(home / WARM)
    failed += not same_pressed
    # The press reached the walk, and a cut wasted at most the press; both counts say one bill.
    bill = PressBill.read(home / PRESSED)
    billed = bill.depth == PRESS.cells and bill.most_wasted <= PRESS.cells
    billed = billed and bill.discarded == bill.served
    failed += not billed
    sent = {leg: BehaviourTrace.read(home / leg) for leg in (WARM, PRESSED)}
    # A press moves the bill, never the record: an optimizer request reading a cell the press bought
    # past a close read the running campaign's banked spend as its memory.
    asked = [n for n, h in sent[PRESSED].requests.items() if sent[WARM].requests.get(n) != h]
    failed += bool(asked)
    print(
        f"{name}: pressed {PRESS.cells} cells x {PRESS.abreast} on a warm ruler "
        f"(rows {sorted(set(rows[WARM]))}), backend cells "
        f"{sent[WARM].decisions['harness']['backend_cells']} -> "
        f"{sent[PRESSED].decisions['harness']['backend_cells']}, "
        f"record {'UNMOVED' if same_pressed else 'MOVED'}, at depth {bill.depth} a walk wasted "
        f"at most {bill.most_wasted}, {bill.discarded} discarded (dashboard {bill.served})"
        f"{'' if billed else ' (NOT the press it was handed)'}"
        f"{f', requests MOVED {sorted(asked)}' if asked else ', requests UNMOVED'}"
    )
    failed += resumed_leg(name, home, WARM, RESUMED, pause_after)
    return not failed + resumed_leg(name, home, PRESSED, PRESSED_RESUMED, pause_after)


def resumed_leg(name: str, home: Path, straight: str, leg: str, pause_after: int) -> int:
    """*leg* paused inside a walk and resumed against its *straight* twin: the warm run's requests,
    and its twin's decisions, backend cells, bills, priced keys and filed answers."""
    again = decided(home / leg, after=pause_after)
    same = decided(home / straight, after=pause_after) == again
    traces = {at: BehaviourTrace.read(home / at) for at in (WARM, straight, leg)}
    # A cell the press bought and no turn took is no memory of its campaign's, however it ended.
    asked = sorted(n for n, h in traces[leg].requests.items() if traces[WARM].requests.get(n) != h)
    # A cell the race took before the pause, past its opening draw included (potter's `informative`
    # rows), is never bought again, and each is billed and priced once.
    cells = [(traces[at].decisions["harness"]["backend_cells"], *bought(home / at)) for at in (straight, leg)]
    # A cell filed as it arrived and banked at the pause is filed once, as its twin files it.
    answers = [filed_answers(home / at) for at in (straight, leg)]
    refiled = sorted(
        f"{key[1][:8]} {answers[0][key]}->{answers[1][key]}"
        for key in {*answers[0], *answers[1]}
        if answers[0][key] != answers[1][key]
    )
    # Past the resume's re-entry each cell's walk and draw is filed as often as its twin files it,
    # so each arm counts its own walk's cells and its catch-ups as its twin does.
    lines = [walked_lines(home / at) for at in (straight, leg)]
    redrawn = sorted(f"r{at[0]} {at[1][:8]}" for at in {*lines[0], *lines[1]} if lines[0].get(at) != lines[1].get(at))
    same = same and cells[0] == cells[1] and not refiled and not asked and not redrawn
    at, inside = stopped_at(home / leg, StopReason.PAUSED)
    # Inside a round past the boundary, whose walk banked.
    landed = inside and at > pause_after
    where = f"inside round {at} past its banked walk" if inside else f"after round {at}"
    print(
        f"{name}: {leg} paused {where}{'' if landed else ' (NOT where its leg pauses)'} and "
        f"resumed, decisions, requests, backend cells, bills, priced keys and filed answers "
        f"{'UNMOVED' if same else 'MOVED'} ({cells[0]} -> {cells[1]}"
        f"{f', requests MOVED {asked}' if asked else ''}"
        f"{f', {len(refiled)} cells filed otherwise {refiled[:3]}' if refiled else ''}"
        f"{f', {len(redrawn)} arms filed walk lines otherwise {redrawn[:3]}' if redrawn else ''})"
    )
    return int(not _graded(again["run"]["bench"]) or not same) + int(not landed)


def arrived_leg(pause_after: int, workspace: Path) -> bool:
    """Potter's rolling race read in arrival order, paused inside a walk and resumed: before the
    pause some walk took a row ahead of one it sent earlier, and the resumed round reads first
    every row the run filed, in that order (`turns.py::_ScoringPhase.filed_reads`). Its
    record is never held to the unpaused run's: the pause cuts the walk where it was pressed."""
    at, inside = stopped_at(workspace, StopReason.PAUSED)
    sent: defaultdict[tuple[Any, ...], list[int]] = defaultdict(list)
    took: defaultdict[tuple[Any, ...], list[int]] = defaultdict(list)
    filed: list[tuple[str, int]] = []
    reread: list[tuple[str, int]] | None = None
    for record in leg_ledger(workspace):
        match record.get("record_type"):
            case "run_phase" if record["state"].get("stop_reason") == StopReason.PAUSED:
                reread = []
            case "sample_started" if reread is None and record.get("round"):
                sent[record["round"], record["individual_id"]].append(record["position"])
            case "sample_scored" if record.get("round") == at and record.get("role") != "bench":
                (filed if reread is None else reread).append((record["individual_id"], record["position"]))
            case "sample_scored" if reread is None and record.get("round"):
                took[record["round"], record["individual_id"]].append(record["position"])
    for one, position in filed:
        took[at, one].append(position)
    out_of_order = sum([p for p in sent[w] if p in took[w]] != took[w] for w in took)
    replayed = reread is not None and reread[: len(filed)] == filed
    landed = inside and at > pause_after
    # A rolling race decides on each row returned, so a cut with calls out never waited for them.
    cut_early = PressBill.read(workspace).discarded
    print(
        f"potter: arrival order, {out_of_order} walks read out of launch order, {cut_early} cells "
        f"out at a cut, paused {'inside' if inside else 'after'} round {at} with {len(filed)} "
        f"reads filed, the resume {'replayed them in order' if replayed else 'read them OTHERWISE'}"
    )
    return replayed and landed and out_of_order > 0 and cut_early > 0


def capped_leg(workspace: Path) -> bool:
    """`CAPPED`, its cap lowered under its sends out (`capping`), off its records (its cycle's
    ledger, its account's charge book): the search stops `spend_budget` inside a round once what
    settled, with the bench pass's set-aside, reaches the cap, short of it by less than its dearest
    bill, past it by at most what the sends out at its last admission count. A send counts its
    bill, or the bound it holds where nothing priced it; one its job closed unbilled, nothing. No
    proof unless a stop on what a call out may cost could have tripped: the cap moved (its job's
    hold held again) with two or more sends out, holding more than the room on what settled."""
    ended = [r for r in leg_ledger(workspace) if r.get("record_type") == "run_phase"][-1]
    if (reason := ended["state"].get("stop_reason")) != StopReason.SPEND_BUDGET:
        print(f"potter: a cap lowered under calls out ended {reason}, NOT {StopReason.SPEND_BUDGET}")
        return False
    cap = ended["spend"]["cap"]["usd"]
    at, inside = stopped_at(workspace, StopReason.SPEND_BUDGET)
    jobs: set[str] = set()
    sends: dict[str, dict[str, Any]] = {}
    counts: dict[str, float] = {}
    # What each bill states in dollars: one no price states, nothing.
    billed: list[float] = []
    aside: dict[str, float] = {}
    out: list[str] = []
    # The sends out once each admission is, in order.
    admitted: list[list[str]] = []
    # As the cap moved: the sends out, and what it counted.
    moved: tuple[list[str], float] = ([], 0.0)
    # At the set-aside's last release, the search's end: what the cap counted, and the admissions.
    stop: tuple[float, int] = (0.0, 0)
    (book,) = (data_root(workspace) / PROJECTS_DIR).glob(f"*/{CHARGES_FILE}")
    for record in _jsonl(book):
        key = record["hold_id"]
        match record["record_type"]:
            case "hold" if record["resource"] is None and key in jobs:
                moved = (list(out), sum(counts.values()) + sum(aside.values()))
            case "hold" if record["resource"] is None:
                jobs.add(key)
            case "hold" if record["node"] is None:
                aside[key] = record["bound"]["usd"]
            case "hold":
                sends[key] = record
                out.append(key)
                admitted.append(list(out))
            case "bill" if key in sends:
                usd = record["price"]["usd"]
                counts[key] = sends[key]["bound"]["usd"] if usd is None else usd
                billed.append(0.0 if usd is None else usd)
                out.remove(key)
            case "release" if key in aside:
                stop = (sum(counts.values()) + aside.pop(key), len(admitted))
            case "release":
                out = [h for h in out if sends[h]["parent"] != key]
    counted, searched = stop
    dearest = max(billed)
    last = admitted[searched - 1]
    owed: defaultdict[tuple[str, str], float] = defaultdict(float)
    for h in last:
        owed[sends[h]["key_source"], sends[h]["resource"]] += counts.get(h, 0.0)
    under, then = moved
    holding = sum(sends[h]["bound"]["usd"] for h in under)
    could = len(under) > 1 and holding > cap - then
    past = counted - cap
    capped = could and inside and -past < dearest and past <= sum(owed.values()) + 1e-9
    print(
        f"potter: a cap lowered to ${cap:.4f} as {len(under)} sends out held ${holding:.4f} over "
        f"${cap - then:.4f} of room, {reason} {'inside' if inside else 'after'} round {at} as its "
        f"search counted ${counted:.4f} with the bench's set-aside, {past:+.4f} on the cap (its "
        f"dearest bill ${dearest:.4f}); the {len(last)} sends out at its last admission, the last a "
        f"{sends[last[-1]]['resource']} send, counted "
        f"{', '.join(f'{p}/{k} ${usd:.4f}' for (p, k), usd in owed.items())}"
        f"{'' if capped else ' -- NOT AS CAPPED'}"
    )
    return capped


def unpriced_leg(workspace: Path) -> bool:
    """`UNPRICED`, off its records: its OpenRouter sends report no cost, so each is priced at the
    row of the host that served it on the route's listing, labelled so (`CallPrice.priced_by`) and
    never billed: none stays held at its bound, its stop counts nothing unreported and bills plain,
    never `≥`, and its readout names no unreported sum. Its served dashboard's bill is the child's
    to hold (`round_bills_as_filed`), which fails on a rate-priced send it bills."""
    ended = [r for r in leg_ledger(workspace) if r.get("record_type") == "run_phase"][-1]
    stop = StopSpend.model_validate(ended["spend"])
    (book,) = (data_root(workspace) / PROJECTS_DIR).glob(f"*/{CHARGES_FILE}")
    # Its backend's cells report their cost, OpenRouter's sends none.
    routed = [
        price
        for record in _jsonl(book)
        if record["record_type"] == "bill"
        and (price := record["price"])["provider"] == "openrouter"
        and price["read"] != "reported"
    ]
    listed = [
        price["usd"]
        for price in routed
        if price["read"] == "rate_priced" and str(price["priced_by"]).endswith("on OpenRouter's listing")
    ]
    unreported, bill = stop.cycle.unreported.usd_amount, stop.metered.bill
    (readout,) = data_root(workspace).glob(f"{PROJECTS_DIR}/*/campaigns/*/cycles/*/readout.log")
    said = re.search(r"\$[\d.]+ unreported", readout.read_text("utf-8")) is not None
    plain = not unreported and not bill.startswith("≥") and not said
    priced = bool(routed) and len(listed) == len(routed) and plain
    print(
        f"potter: a metered account, {len(listed)} of {len(routed)} OpenRouter sends that reported "
        f"no cost priced ${sum(listed):.4f} off their host's listed row, its stop counting "
        f"${unreported:.4f} unreported and billing {bill}, its readout "
        f"{'NAMING' if said else 'naming no'} unreported sum"
        f"{'' if priced else ' -- NOT PRICED OFF THE LISTING'}"
    )
    return priced


def bought(workspace: Path) -> tuple[int, int]:
    """A leg's sent parts (each call's `money`, billed on the account's book) and the keys it
    priced, off its ledger."""
    ledger = leg_ledger(workspace)
    bills = sum((record.get("money") or {}).get("record_type") == "sent" for record in ledger)
    return bills, sum(record.get("record_type") == "priced_key" for record in ledger)


def filed_answers(workspace: Path) -> Counter[tuple[str, str]]:
    """How many answers a leg's archive files per (configuration, sample)."""
    cells = data_root(workspace).glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/*")
    return Counter((row["config_key"], row["sample_key"]) for path in cells for row in _jsonl(path))


def walked_lines(workspace: Path) -> dict[tuple[int, str], Counter[tuple[int, str, str]]]:
    """Each arm's walk lines as they stand, by round and arm: how often each (walk, draw, cell) is
    filed past its round's last entry."""
    stand: dict[tuple[int, str], Counter[tuple[int, str, str]]] = {}
    for line in leg_ledger(workspace):
        match line["record_type"]:
            case "round_entered":
                for at in [at for at in stand if at[0] >= line["round"]]:
                    del stand[at]
            case "sample_scored" if line["walk"] is not None:
                held = stand.setdefault((line["round"], line["individual_id"]), Counter())
                held[line["walk"], line["draw"], line["result"]["sample_key"]] += 1
    return stand


def leg_ledger_path(workspace: Path) -> Path:
    """The one cycle's ledger a leg ran, off its own data root."""
    (ledger,) = data_root(workspace).glob("projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl")
    return ledger


def leg_ledger(workspace: Path) -> list[dict[str, Any]]:
    return _jsonl(leg_ledger_path(workspace))


def graded_line(workspace: Path) -> tuple[list[str], Counter[str]]:
    """A leg's line, the origin round 0 adopted and the individual each crowning election moved
    to, and the bench cells it graded per individual, off its ledger."""
    line: list[str] = []
    graded: Counter[str] = Counter()
    for record in leg_ledger(workspace):
        match record.get("record_type"):
            case "round_closed" if (election := record["election"]) and election["ending"] in (
                RoundEnding.ADOPTED,
                RoundEnding.CROWNED,
            ):
                line.append(election["leading"])
            case "sample_scored" if record.get("role") == "bench":
                graded[record["individual_id"]] += 1
    return line, graded


def adopted_leg(name: str, workspace: Path) -> bool:
    """*name*'s warm line graded under `every_adoption`: one pass, of one width, per adoption of
    the line, the origin's included, on the line `warm/` adopted, where `at_end` grades the origin
    and the final selection alone."""
    (line, graded), (warm_line, warm_graded) = (graded_line(workspace), graded_line(workspace.parent / WARM))
    once = set(graded) == set(line) and len(set(graded.values())) == 1
    held = line == warm_line and set(warm_graded) == {line[0], line[-1]}
    print(
        f"{name}: every adoption graded, {len(line)} adoptions, {len(graded)} passes of "
        f"{sorted(set(graded.values()))} cells{'' if once else ' (NOT one per adoption)'}, at_end "
        f"{len(warm_graded)}{'' if held else ' (NOT the origin and the final selection)'}"
    )
    return once and held


def replicated_leg(name: str, workspace: Path) -> bool:
    """*name*'s origin re-scored `REPLICATES` times at round 0: one noise band, filed once, over
    exactly the rows round 0 recorded, each re-scored by every replicate, and stood beside the
    recorded level of those rows."""
    ledger = leg_ledger(workspace)
    bands = [r for r in ledger if r.get("record_type") == "pass_graded" and r["verification"]["kind"] == "noise_floor"]
    origin = bands[0]["verification"]["arm"]["key"] if bands else None
    recorded = {
        r["result"]["sample_key"]
        for r in ledger
        if r.get("record_type") == "sample_scored"
        and r.get("round") == 0
        and r.get("role") == "origin"
        and r.get("individual_id") == origin
    }
    held = len(bands) == 1 and bool(recorded)
    if held:
        (band,) = bands
        rows, reading = band["verification"]["sample_keys"], band["reading"] or {}
        held = (
            sorted(rows) == sorted(recorded)
            and len(band["verification"]["cells"]) == REPLICATES * len(rows)
            and len(reading.get("raw", ())) == REPLICATES
            and (reading.get("recorded") or {}).get("n") == len(rows)
        )
    print(
        f"{name}: a replicated origin filed {len(bands)} noise bands over {len(recorded)} recorded "
        f"rows, {REPLICATES} replicates {'each' if held else 'NOT each'} re-scoring them"
    )
    return held


def bench_refused_leg(workspace: Path) -> bool:
    """`bench_paused_leg`'s twin, its resumed pass refused past the cells it replayed: the stopped
    pass banks every cell the paused one held, and names what stopped it (bl3.B4)."""
    stops = [
        (v["arm"], (v["stop"] or {}).get("cause"), {c[0] for c in v["cells"]})
        for r in leg_ledger(workspace)
        if r.get("record_type") == "pass_graded" and (v := r["verification"])["kind"] == "bench"
    ]
    arm, _, banked = next((s for s in stops if s[1] == StopReason.PAUSED), (None, None, set()))
    refused = [s for s in stops if s[0] == arm and s[1] not in {None, StopReason.PAUSED}]
    held = bool(banked and refused) and banked <= refused[-1][2]
    print(
        f"potter: a refusal inside a resumed bench pass stopped it on "
        f"{refused[-1][1] if refused else 'NOTHING'}, "
        f"{'holding' if held else 'NOT holding'} every cell its paused pass banked"
    )
    return held


def bench_paused_leg(workspace: Path) -> bool:
    """Potter's warm run paused inside its end pass and resumed: the pass banks pending, stopped
    by the pause on the cells it walked, and the resumed pass replays each of them and reads the
    bench `warm/` read."""
    passes = [
        (r["state"], r["verification"])
        for r in leg_ledger(workspace)
        if r.get("record_type") == "pass_graded" and r["verification"]["kind"] == "bench"
    ]
    paused: dict[str, Any] = next((v for state, v in passes if state == "pending"), {})
    width = max((len(v["cells"]) for _, v in passes), default=0)
    banked = {c[0] for c in paused.get("cells", ())}
    stopped = (paused.get("stop") or {}).get("cause") == StopReason.PAUSED and 0 < len(banked) < width
    resumed = stopped and any(
        state == "read" and v["arm"] == paused["arm"] and banked <= {c[0] for c in v["cells"] if c[2]}
        for state, v in passes
    )
    # It names an arm by its label, never by the id first appearance on the ledger names.
    bench = [decided(at, after=0)["run"]["bench"] for at in (workspace, workspace.parent / WARM)]
    same = bench[0] == bench[1]
    print(
        f"potter: a pause inside a bench pass banked "
        f"{len(banked)} of {width} cells "
        f"{'stopped by it' if stopped else 'NOT as stopped by it'}, the resume "
        f"{'replayed them' if resumed else 'bought them AGAIN'}, its bench "
        f"{'UNMOVED' if same else 'MOVED'} from warm/"
    )
    return resumed and same


def skipped_leg(name: str, twin: Path) -> bool:
    """*name*'s skip stands at the depth it was pressed (`SKIP_AT`), and its *twin*, paused inside
    the skipped walk and resumed, replays it there: the same standing skip, decisions, backend
    cells, bills and priced keys. A replay recording no depth leaves the next resume skipping at zero."""
    legs = (twin.parent / SKIPPED, twin)
    complete_registries()
    skips = [read_line(CycleLayout.of_ledger(leg_ledger_path(leg)).cycle_dir, STANDING_ROUNDS).skipped for leg in legs]
    cells = [(BehaviourTrace.read(leg).decisions["harness"]["backend_cells"], *bought(leg)) for leg in legs]
    same = decided(legs[0], after=0) == decided(legs[1], after=0)
    at, inside = stopped_at(legs[1], StopReason.PAUSED)
    held = list(skips[0].values()) == [SKIP_AT]
    replayed = skips[0] == skips[1] and cells[0] == cells[1] and same
    print(
        f"{name}: a skip stands at {list(skips[0].values())} cells"
        f"{'' if held else f' (NOT {SKIP_AT})'}, its twin paused "
        f"{'inside' if inside else 'after'} round {at} and resumed, skip, decisions and cells "
        f"{'UNMOVED' if replayed else f'MOVED ({skips[1]}, {cells[0]} -> {cells[1]})'}"
    )
    return held and replayed and inside


def rows_read(workspace: Path) -> list[str]:
    """The row choice each round's measure opened on, in ledger order (`MeasureOpened.rows`)."""
    return [
        act["rows"]
        for record in leg_ledger(workspace)
        if (act := record.get("act")) and act.get("act") == "measure_opened"
    ]


@dataclass(frozen=True)
class PressBill:
    """What a press bought past the record, off a leg's ledger and its dashboard: the deepest
    look-ahead a round's walk sent at, the most cells one walk's cut discarded (sent, never
    taken), and the discards the ledger and the dashboard each count."""

    depth: int
    most_wasted: int
    discarded: int
    served: int

    @classmethod
    def read(cls, workspace: Path) -> PressBill:
        started: defaultdict[tuple[Any, ...], set[int]] = defaultdict(set)
        scored: defaultdict[tuple[Any, ...], set[int]] = defaultdict(set)
        depth = 0
        for record in leg_ledger(workspace):
            kind = record.get("record_type")
            if kind not in ("sample_started", "sample_scored") or record.get("round") is None:
                continue
            walk = (record["round"], record.get("role"), record["individual_id"])
            (started if kind == "sample_started" else scored)[walk].add(record["position"])
            # The origin's walks and a pass sent at full speed (a bench or verify pass) race nothing.
            raced = record["round"] > 0 and not PASSES[record["role"]].max_speed
            if kind == "sample_started" and raced:
                depth = max(depth, record["sample_lookahead"])
        wasted = [len(sent - scored[walk]) for walk, sent in started.items()]
        (cycle,) = (data_root(workspace) / PROJECTS_DIR).glob("*/campaigns/*/cycles/*")
        dashboard = json.loads((cycle / "dashboard.json").read_text(encoding="utf-8"))
        return cls(depth, max(wasted, default=0), sum(wasted), dashboard["sample_lookahead_discards"])


def stopped_at(workspace: Path, reason: StopReason) -> tuple[int, bool]:
    """The round its campaign stood in as it first stopped on *reason*, off its cycle's own ledger,
    and whether the stop lay inside it: entered and not yet closed when the stop was declared."""
    entered = closed = 0
    for record in leg_ledger(workspace):
        match record.get("record_type"):
            case "round_entered":
                entered = record["round"]
            case "round_closed":
                closed = record["round"]
            case "run_phase" if record["state"].get("stop_reason") == reason:
                return entered, closed != entered
    raise SystemExit(f"offline run: {workspace} declares no {reason}")


def said_leg(what: str, workspace: Path) -> bool:
    """A leg saying its verdict on its log's last line that opens with its directory's name."""
    lines = (workspace / "run.log").read_text(encoding="utf-8").splitlines()
    said = next(ln for ln in reversed(lines) if ln.startswith(f"{workspace.name} "))
    print(f"{workspace.parent.name}: {what}: {said}")
    return True


def diverged_leg(workspace: Path) -> bool:
    print(f"{workspace.parent.name}: a resume diverged at run init forked, its parent REBASED")
    return True


def ran_green(_workspace: Path) -> bool:
    """A leg whose check is a later leg's, or none: it held where it ran green."""
    return True


@dataclass(frozen=True)
class Leg:
    """One process of the offline run: the optimizer whose script it runs, its directory under that
    optimizer's workspace (its straight run's, `""`), the knobs it runs on, what a failure names, its
    check over the directory it ran in (True where it held), and the sibling directories that check
    reads, each of which must have run green. `main` spawns, counts and reads the run's table."""

    optimizer: str
    dir: str
    knobs: tuple[str, ...]
    names: str
    check: Callable[[Path], bool] = ran_green
    reads: tuple[str, ...] = ()


def read_legs(home: Path, ran: Sequence[tuple[Leg, Future[int]]], failed: dict[str, int]) -> None:
    """Each leg of *ran* read in table order, its failure counted against its optimizer in *failed*;
    a check beside a sibling that failed is not read."""
    broken: set[tuple[str, str]] = set()
    for leg, child in ran:
        workspace = home / leg.optimizer / leg.dir
        if rc := child.result():
            print(f"{leg.optimizer}: {leg.names}: FAILED (exit {rc}) -- {workspace / 'run.log'}")
            broken.add((leg.optimizer, leg.dir))
        elif gone := [d for d in leg.reads if (leg.optimizer, d) in broken]:
            print(f"{leg.optimizer}: {leg.names}: NOT READ, beside {gone}, which failed")
        else:
            failed[leg.optimizer] += not leg.check(workspace)
            continue
        failed[leg.optimizer] += 1


def leg_table(
    due: Sequence[str],
    *,
    controlled: bool,
    first: str | None,
    potter: bool,
    unhealable: Sequence[str],
    pause_after: int,
    beside: bool,
) -> list[Leg]:
    """The run's legs, in the order they are read: each optimizer's straight run, then (*beside*)
    its warm legs and those beside them, *first*'s CLI legs, and potter's own where *potter*."""
    table = [
        Leg(name, "", (), "its straight run", ran_green if controlled else functools.partial(straight_leg, name))
        for name in due
    ]
    if not beside:
        return table
    warmly = (f"--hardness={REBASE_HARDNESS}",)
    walked = f"--pause-in-walk={pause_after + 1}"
    skip = (*warmly, f"--skip-at={SKIP_AT}")
    for name in due:
        table += [
            Leg(name, WARM, warmly, "its warm run"),
            Leg(name, PRESSED, (*warmly, "--press"), "its warm run pressed"),
            Leg(name, RESUMED, (*warmly, walked), "its warm run resumed"),
            Leg(
                name,
                PRESSED_RESUMED,
                (*warmly, "--press", walked),
                "its warm run pressed and resumed",
                functools.partial(read_warm, name, pause_after),
                (WARM, PRESSED, RESUMED),
            ),
            Leg(name, SKIPPED, skip, "a skip"),
            Leg(
                name,
                f"{SKIPPED}-{RESUMED}",
                (*skip, "--skip-resumed"),
                "a skip's resumed twin",
                functools.partial(skipped_leg, name),
                (SKIPPED,),
            ),
            Leg(
                name,
                EVERY,
                (*warmly, "--bench-trigger=every_adoption"),
                "every adoption graded",
                functools.partial(adopted_leg, name),
                (WARM,),
            ),
        ]
        if name in LOCKS_IN:
            table.append(Leg(name, SEEDED, ("--run-seed=1",), SEEDED, functools.partial(seeded_leg, name)))
        if name in POBB_RACES:
            table.append(Leg(name, EVEN, ("--even",), "an A/A race", functools.partial(even_leg, name)))
        if name in unhealable:
            unhealed = functools.partial(unhealed_leg, name)
            table.append(Leg(name, UNHEALED_LEG, ("--unhealed",), "scripted unhealed calls", unhealed))
    if first is not None:
        # A resume checks divergence only once a round past the origin closed; one leg stands for all.
        if pause_after:
            diverged = (f"--pause-after={pause_after}", "--diverge")
            table.append(Leg(first, DIVERGED, diverged, "a diverged resume", diverged_leg))
        gate = functools.partial(said_leg, "the origin gate")
        table.append(Leg(first, GATED, ("--gated",), "the origin gate", gate))
        replicas = ("--rounds=1", f"--origin-replicates={REPLICATES}")
        replicated = functools.partial(replicated_leg, first)
        table.append(Leg(first, REPLICATED, replicas, "a replicated origin", replicated))
    if "potter" in due:
        table += potter_legs(potter=potter, warmly=warmly, pause_after=pause_after)
    return table


def potter_legs(*, potter: bool, warmly: tuple[str, ...], pause_after: int) -> list[Leg]:
    """Potter's own legs: its pause inside a bench pass and its refusal there; and where *potter*
    (rounds past the one they pause at), its fork at every L2, its heals, its L4, its crossover,
    arrival order, lowered cap and metered account."""
    # Potter's warm line adopts past its origin, so its end pass grades a selection to pause in.
    benched = (*warmly, "--pause-in-bench")
    table = [
        Leg("potter", BENCHED, benched, "a pause inside a bench pass", bench_paused_leg, (WARM,)),
        Leg(
            "potter", BENCH_REFUSED, (*benched, "--refuse-in-bench"), "a refusal inside a bench pass", bench_refused_leg
        ),
    ]
    if not potter:
        return table
    l1_host, l2_host = (f"--crossover={host}" for host in CROSSED_HOSTS)
    walked = f"--pause-in-walk={pause_after + 1}"
    # Its cells are billed and some of its calls replayed, so it alone tells a bill from a price.
    arrival = (*warmly, "--arrival", "--press", walked, f"--cell-usd={CELL_USD}")
    # Its cells billed, so its cap binds: lowered where `--pause-in-walk` pauses, which a resume's
    # reread walk would never read.
    capped = (*warmly, "--press", f"--cell-usd={CELL_USD}", f"--cap-in-walk={pause_after + 1}")
    forking = functools.partial(said_leg, "a line forking at every L2")
    nested = functools.partial(said_leg, "an L4 campaign over inner runs")
    crossed = (CROSSED, f"{CROSSED}-{RESUMED}")
    return [
        *table,
        # Only potter's L2 proposes a fork.
        Leg("potter", REBASED, ("--rebase",), "a line forking at every L2", forking),
        # Only potter's nodes answer structured, so only its calls climb the client's repair ladder.
        Leg("potter", HEALED, ("--heal",), "scripted heals", healed_leg, ("",)),
        # The L4 fixture's outer and inner optimizer are potter's.
        Leg("potter", L4, ("--l4",), "an L4 campaign", nested),
        Leg("potter", f"{L4}-{L4_PIN}", (f"--l4={L4_PIN}",), "an L4 campaign", nested),
        Leg("potter", CROSSED, (l1_host, "--charged"), "crossover on"),
        Leg("potter", crossed[1], (l1_host, "--charged", f"--pause-after={pause_after}"), "crossover resumed"),
        # On a warm ruler, whose block race catches an early arm up past its own walk.
        Leg(
            "potter",
            f"{CROSSED}-l2",
            (l2_host, *warmly),
            "crossover hosted by L2",
            functools.partial(crossed_legs, pause_after),
            crossed,
        ),
        Leg("potter", ARRIVED, arrival, "arrival order", functools.partial(arrived_leg, pause_after)),
        Leg("potter", CAPPED, capped, "a cap lowered under calls out", capped_leg),
        Leg("potter", UNPRICED, ("--unpriced", f"--cell-usd={CELL_USD}"), "a metered account", unpriced_leg),
    ]


def controlled_reading(home: Path, arm_names: Sequence[str]) -> str:
    beside, bare = (home / name for name in CONTROLLED)
    said = []
    for arm in (f"arm-{name}" for name in arm_names):
        # A reading: the foreign campaign's rows are in the version the head-to-head froze.
        same = BehaviourTrace.read(beside / arm).decisions == (BehaviourTrace.read(bare / arm).decisions)
        said.append(f"{arm}: decisions {'UNMOVED' if same else 'MOVED'} by the foreign campaign")
    lines = (beside / "run.log").read_text(encoding="utf-8").splitlines()
    return "\n".join([*said, *(line for line in lines if line.startswith(("arm ", "head-to-")))])


_PROVEN_HOMES = """
import json, sys
sys.path.insert(0, sys.argv[1])
from pathlib import Path
from promptpotter.application.maintenance.landing import plan_landing
from promptpotter.infrastructure.store.root import Root
for at, root in enumerate(sys.argv[2:]):
    landing = plan_landing(Root.at(Path(root).parent), reset=False)
    unknown = list(landing.unknown)
    refused = [f"{u.path}: {u.why}" for u in (*landing.unloadable, *landing.caches)]
    refused += [f"{u.path}: {u.why}" for u in landing.torn]
    refused += [one.said for one in landing.rows]
    if unknown or refused:
        print(json.dumps([at, (
            f"the run wrote what no data-root row names {unknown}, or what its row's reader "
            f"refuses {refused}"
        )]))
"""


def proven_homes(failed: dict[str, int], planned: Mapping[Path, str]) -> None:
    """Once every leg ran green, a landing's plan over what each wrote (*planned*: a projects root
    and the optimizer its leg ran): every file named by a row, loading as it shapes, and nothing for
    the landing to drop. One process of its own plans them all, as a landing
    does, so a state kind only an optimizer's import registers is refused here, its import paid once."""
    if any(failed.values()):
        return
    roots = list(planned)
    repo = str(Path(__file__).resolve().parents[1])
    proof = [sys.executable, "-c", _PROVEN_HOMES, repo, *map(long_path, roots)]
    proved = subprocess.run(proof, capture_output=True, text=True, check=False)
    if proved.returncode:
        raise SystemExit(f"offline run: the landing's own process failed: {proved.stderr.strip()}")
    for line in proved.stdout.splitlines():
        at, said = json.loads(line)
        failed[planned[roots[at]]] += 1
        print(f"{planned[roots[at]]}: a landing refuses {roots[at]}: {said}")


def straight_leg(name: str, workspace: Path) -> bool:
    return not read_straight(name, workspace)


class Workers:
    """The legs' processes but a terminal's: one per pool thread at most, each importing once
    (`serve_legs`), started as a leg finds none idle; one that died on its leg is not reused."""

    def __init__(self) -> None:
        self.idle: queue.SimpleQueue[subprocess.Popen[str]] = queue.SimpleQueue()
        self.started: list[subprocess.Popen[str]] = []

    def run(self, argv: list[str], workspace: Path, root: Path) -> int:
        try:
            worker = self.idle.get_nowait()
        except queue.Empty:
            worker = subprocess.Popen(
                [sys.executable, __file__, "--worker"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                env=child_env(),
                encoding="utf-8",
            )
            self.started.append(worker)
        assert worker.stdin is not None and worker.stdout is not None
        log = str(workspace / "run.log")
        leg = {"argv": argv, "cwd": str(workspace), "log": log, "env": leg_env(root)}
        worker.stdin.write(json.dumps(leg) + "\n")
        worker.stdin.flush()
        if not (said := worker.stdout.readline()):
            return worker.wait() or 1
        self.idle.put(worker)
        return int(said)

    def close(self) -> None:
        for worker in self.started:
            worker.communicate()


def serve_legs(ap: argparse.ArgumentParser) -> None:
    """A pool worker: it imports once, then runs each leg its parent writes to its stdin, one line
    of JSON (`Workers.run`), and answers the leg's exit code on the stdout it started with. A leg's
    output goes to its log, and between legs to nowhere."""
    answer = os.fdopen(os.dup(1), "w", encoding="utf-8")
    stderr = os.dup(2)
    for asked in sys.stdin:
        leg = json.loads(asked)
        os.chdir(leg["cwd"])
        # Re-pointed as `tests/world.py` re-points a world's home; what a fresh process reads off
        # its env read again (its `Root`, its pacing with it, is each leg's own).
        os.environ.update(leg["env"])
        Settings.__init__(settings)
        with open(leg["log"], "w", encoding="utf-8") as log:
            os.dup2(log.fileno(), 1)
            os.dup2(log.fileno(), 2)
            try:
                run_child_leg(ap.parse_args(leg["argv"]))
                rc = 0
            except SystemExit as stop:
                rc = stop.code if isinstance(stop.code, int) else int(stop.code is not None)
                if not isinstance(stop.code, int | None):
                    print(stop.code, file=sys.stderr)
            except Exception:  # noqa: BLE001 -- a leg's crash is its exit code, as its process's was
                traceback.print_exc()
                rc = 1
            sys.stdout.flush()
            sys.stderr.flush()
        with open(os.devnull, "w", encoding="utf-8") as nowhere:
            os.dup2(nowhere.fileno(), 1)
        os.dup2(stderr, 2)
        answer.write(f"{rc}\n")
        answer.flush()


def _run_knobs() -> dict[str, inspect.Parameter]:
    """`run_one`'s knobs, spelled once, in its signature: a leg's flags and its call read them."""
    params = inspect.signature(run_one).parameters
    return {k: p for k, p in params.items() if p.kind is p.KEYWORD_ONLY and k not in ("out", "framing")}


RUN_KNOBS = tuple(_run_knobs())
# The flags `main` states with their help: the run's own, which a leg is also handed.
_STATED = ("rounds", "rows", "bench_trigger")


def leg_flags() -> list[tuple[str, dict[str, Any]]]:
    """The hidden flags a leg's process reads: each of `run_one`'s knobs `main` states no help for,
    typed off its annotation, then the legs that are no `run_one`."""
    hints = get_type_hints(run_one)
    flags: list[tuple[str, dict[str, Any]]] = []
    for knob, param in _run_knobs().items():
        if knob in _STATED:
            continue
        kind = hints[knob]
        how: dict[str, Any] = (
            {"action": "store_true"}
            if kind is bool
            else {"type": next(t for t in (*get_args(kind), kind) if t is not type(None))}
        )
        flags.append((f"--{knob.replace('_', '-')}", how | {"default": param.default}))
    return [
        *flags,
        ("--child", {}),
        ("--rebase", {"action": "store_true"}),
        ("--gated", {"action": "store_true"}),
        ("--terminal", {"choices": ("new", "resume")}),
        ("--interrupts", {"type": int, "default": 0}),
        ("--worker", {"action": "store_true"}),
    ]


def run_child_leg(args: argparse.Namespace) -> None:
    if any(os.environ[k] != NOT_A_KEY for k in PROVIDER_KEYS):
        raise SystemExit("offline run: --child runs only under the env its parent builds")
    entry_root()
    # Its outputs land in its directory, its run in the data root it was handed.
    workspace = Path.cwd()
    with traced(workspace):
        if args.terminal:
            run_terminal(
                args.child, workspace, args.terminal, rounds=args.rounds, rows=args.rows, interrupts=args.interrupts
            )
            return
        if args.child in CONTROLLED:
            asyncio.run(
                run_controlled(
                    workspace, args.optimizer, rounds=args.rounds, rows=args.rows, foreign=args.child == CONTROLLED[0]
                )
            )
        elif args.rebase:
            asyncio.run(run_rebasing(workspace, rounds=args.rounds, rows=args.rows))
        elif args.gated:
            asyncio.run(run_gated(args.child, workspace, rows=args.rows))
        elif args.l4:
            asyncio.run(run_l4(workspace, args.l4, rows=args.rows))
        else:
            knobs = {knob: getattr(args, knob) for knob in RUN_KNOBS}
            print(asyncio.run(run_one(args.child, workspace, **knobs))[0])
    # Outside the trace: the lines a run ran are its own, never its check's.
    held_to_its_records(build_stores(default_identity(), root=Root.from_env()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "--optimizer",
        action="append",
        help="default: every installed optimizer; under --controlled, the arms (potter, capo and gepa)",
    )
    ap.add_argument("--rounds", type=int, default=4, help="budget.rounds per campaign; the interrupted legs run one")
    ap.add_argument("--rows", type=int, default=200, help="synthetic bank size")
    ap.add_argument("--digests", action="store_true", help="print the L4 identity digests")
    ap.add_argument(
        "--controlled",
        action="store_true",
        help="run three arms of one head-to-head beside a foreign campaign, and without it",
    )
    ap.add_argument(
        "--straight",
        action="store_true",
        help="each optimizer's straight run alone: no resumed, interrupted, gated or forked leg",
    )
    ap.add_argument(
        "--bench-trigger",
        choices=get_args(BenchTrigger),
        default="at_end",
        help="`manual` runs every campaign as the default config does, fails on a bench cell "
        "sent before the pass is asked for, then asks for it",
    )
    ap.add_argument(
        "--against", type=Path, help="an earlier run's home: print per optimizer which fields of its trace moved"
    )
    ap.add_argument(
        "--coverage", action="store_true", help="print, per package, the function-body lines every leg's process ran"
    )
    ap.add_argument(
        "--l4",
        nargs="?",
        const=L4_E2E,
        choices=(L4_E2E, L4_PIN),
        help="under --straight: an L4 campaign over inner runs on this `promptpotter-self` member "
        f"(bare: {L4_E2E}, the browser walk's world), into potter's data root after its straight run",
    )
    for flag, how in leg_flags():
        ap.add_argument(flag, **how, help=argparse.SUPPRESS)
    args = ap.parse_args()
    root = entry_root()
    if args.digests:
        print(json.dumps(digests(), indent=1))
        return 0
    if args.worker:
        serve_legs(ap)
        return 0
    if args.child:
        run_child_leg(args)
        return 0
    if args.l4 and not (args.straight and "potter" in (args.optimizer or ["potter"])):
        ap.error("--l4 nests into potter's straight run: pass it with --straight")

    asked = [f"--{k}={v}" for k, v in sorted(vars(args).items()) if v != ap.get_default(k)]
    run = " ".join([OFFLINE_RUN, *(a for a in asked if not a.startswith("--against="))])
    home = named_home()
    check_every_treatment(root)
    arm_names = args.optimizer or ["potter", "capo", "gepa"]
    names = list(CONTROLLED) if args.controlled else args.optimizer or sorted(MANIFESTS.table)
    kept = LastGreen.open()
    keys = {} if kept is None else optimizer_keys(kept, names, controlled=args.controlled)
    held = holds_run(home, run)
    green = still_green(home, keys) if held else set()
    for name in sorted(green):
        print(f"{name}: unchanged since green -- {home / name}")
    due = [name for name in names if name not in green]
    # Only a run under the default flags fingerprints the world, and only a controlled one runs no
    # optimizer alone.
    keying = not args.controlled and all(a.startswith(("--optimizer=", "--against=")) for a in asked)
    if not due:
        if args.against is not None:
            print("\n".join(moved_against(home, args.against, names)))
        return int(keying and behaviour_keys(home, names))
    stamp: dict[str, object] = {"offline": True, "note": LABEL, "run": run, "workspaces": names}
    queue_behind_siblings("offline_run")
    prepared_home(home, stamp, due, held=held)
    end_children_with_this_process()
    # One workspace each: a shared archive and δ ruler let one optimizer's run move another's.
    child_args = ["--rows", str(args.rows), "--bench-trigger", args.bench_trigger]
    if args.controlled:
        child_args += [f"--optimizer={name}" for name in arm_names]
    t0 = time.monotonic()

    # The first optimizer's workspace holds the CLI's legs, and potter's its own: they run with it.
    first = names[0]
    legs = not (args.controlled or args.straight)
    firsts = legs and first in due
    pause_after = min(1, args.rounds - 1)
    table = leg_table(
        due,
        controlled=args.controlled,
        first=first if firsts else None,
        # Potter's own legs need rounds past the one they pause at.
        potter=pause_after > 0,
        # Each script answers a call of the first two rounds invalid on every send.
        unhealable=[name for name in due if name in UNHEALED] if args.rounds > 1 else [],
        pause_after=pause_after,
        beside=legs,
    )
    pool = ThreadPoolExecutor(RamBudget.read().offline_run_children(len(table) + len(INTERRUPTED) * firsts))
    workers = Workers()

    # Each leg's projects root, by the optimizer it runs, for one landing plan once all have run.
    planned: dict[Path, str] = {}

    def spawn(leg: Leg, *, into: Path | None = None) -> Future[int]:
        """*into* is the leg whose data root it runs in: its own, unless named."""
        (workspace := home / leg.optimizer / leg.dir).mkdir()
        root = data_root(into or workspace)
        planned.setdefault(root / PROJECTS_DIR, leg.optimizer)
        argv = ["--child", leg.optimizer, f"--rounds={args.rounds}", *child_args, *leg.knobs]
        return pool.submit(workers.run, argv, workspace, root)

    def terminal(workspace: Path, verb: str, interrupts: int) -> int:
        """A real CLI under Ctrl+C, in a process of its own."""
        flags = (f"--terminal={verb}", f"--interrupts={interrupts}")
        child = [sys.executable, __file__, "--child", first, f"--rounds={TERMINAL_ROUNDS}"]
        with (workspace / f"{verb}.log").open("w", encoding="utf-8") as out:
            return subprocess.run(
                [*child, *child_args, *flags],
                cwd=workspace,
                env=child_env() | leg_env(data_root(workspace)),
                stdout=out,
                stderr=subprocess.STDOUT,
            ).returncode

    # The real CLIs right behind the straight run whose workspace holds them, before any other worker:
    # a terminal is a process of its own, so one queued behind the table runs beside the pool's idle
    # workers, past the width the check's cap sizes.
    ran = [(leg, spawn(leg)) for leg in table[:1]]
    stopped = (
        {count: pool.submit(interrupted, terminal, home / first / leg, count) for count, leg in INTERRUPTED.items()}
        if firsts
        else {}
    )
    ran += [(leg, spawn(leg)) for leg in table[1:]]
    failed = dict.fromkeys(due, 0)
    read_legs(home, ran, failed)
    # After the straight run, never beside it: two processes would land one root at entry.
    if args.l4 and failed.get("potter") == 0:
        nested = functools.partial(said_leg, "an L4 campaign over inner runs")
        nesting = Leg("potter", L4, (f"--l4={args.l4}",), "an L4 campaign", nested)
        read_legs(home, [(nesting, spawn(nesting, into=home / "potter"))], failed)
    for count, leg in stopped.items():
        ok, said = leg.result()
        failed[first] += not ok
        print(f"{first}: `new` under {count} SIGINT: {said if ok else 'FAILED -- ' + said}")
    # Each worker exits, retiring what its legs held, before the homes are landed.
    pool.shutdown()
    workers.close()
    proven_homes(failed, planned)
    if args.against is not None:
        print("\n".join(moved_against(home, args.against, names)))
    if args.controlled and not any(failed.values()):
        print(controlled_reading(home, arm_names))
    print(f"wall clock {time.monotonic() - t0:.0f}s")
    if args.coverage:
        print("\n".join(coverage_by_package(home)))
    # Under the home its flags stamped, and only where the sources read the same as before it.
    if kept is not None:
        now = optimizer_keys(kept, due, controlled=args.controlled)
        for name in (n for n in due if not failed[n] and keys[n] == now[n]):
            (home / name / GREEN).write_text(keys[name], "utf-8")
    if any(failed.values()):
        return 1
    return int(keying and behaviour_keys(home, names))


if __name__ == "__main__":
    sys.exit(main())
