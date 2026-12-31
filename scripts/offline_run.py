"""The one supported OFFLINE run: a real campaign per installed optimizer on ``justlogic/d234``,
every network edge answered in-process, zero spend. What it is for, what it pins and how to read
it: ``docs/developer/offline-run.md``.

    python scripts/offline_run.py [--optimizer NAME ...]     # each leg built fresh into this tree's legs folder
    python scripts/offline_run.py --digests
"""

import argparse
import ast
import asyncio
import contextlib
import copy
import dataclasses
import functools
import gc
import hashlib
import io
import json
import math
import multiprocessing
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import types
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from multiprocessing import connection
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NoReturn, cast

# Its own tree, never the venv's editable one nor its caller's, in this process and every process it
# starts: each child copies this environment, so its absolute path heads the PYTHONPATH they import by.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, (sys.path[0], os.environ.get("PYTHONPATH"))))
# No release check: an offline world sends nothing, and every leg's process inherits it.
os.environ["RELEASE_CHECK"] = "false"

import httpx
import yaml
from last_green import CONTROLLED, NESTED, OFFLINE_RUN
from offline_world import (
    L2_STEER,
    LABELS,
    LLM_WIRE,
    NOT_A_KEY,
    PROVIDER_KEYS,
    USAGE,
    WORDS,
    WORLD,
    WRITER,
    Asked,
    ByCallIdentity,
    FakeBackend,
    Router,
    Said,
    _acted,
    _asker,
    _never,
    draw,
    inner_asker,
    inner_cell,
    install_network,
    rendered,
    throttled_once,
)
from offline_world import child as child_line
from processes import REPO, end_children_with_this_process, legs_home, long_path, replace_changed

from promptpotter.application.caller import Caller
from promptpotter.application.commands.campaign_acts import open_fork_draft
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import begin, job_act
from promptpotter.application.datasets.authored import (
    dataset_campaign_block,
    defaults_config,
    read_dataset_definition,
    runnable_definition,
)
from promptpotter.application.datasets.loaders import cut_identity
from promptpotter.application.embedded_run import CycleDashboardParams, answer_read, host_dispatcher, run_campaign
from promptpotter.application.embedded_run import run_roots as start_roots
from promptpotter.application.evidence.head_to_head import GuardDifference, GuardState, HeadToHead
from promptpotter.application.evidence.read import subject_evidence
from promptpotter.application.host_surface import CallTool, HostSession
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.landing import check_every_treatment, entry_root, land, land_at_entry
from promptpotter.application.optimizer_contract import BEHAVIOUR_KEYS_FILE, BehaviourKeys
from promptpotter.application.optimizer_manifest import (
    base_optimizer_template,
    bench_choice,
    manifest_file,
    optimizer_directory,
    optimizer_names,
    running_prompt,
    select_optimizer,
)
from promptpotter.application.optimizers import member_files
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.runner.entry import run_job
from promptpotter.application.served_dashboard import ServedDashboard, current_caps
from promptpotter.config.paths import PACKAGE_ROOT, install_datasets_root
from promptpotter.config.settings import Settings
from promptpotter.domain.arm_reading import ScoreboardRow
from promptpotter.domain.arms import Measuring, candidate_label
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import BenchScore
from promptpotter.domain.campaign import Compare
from promptpotter.domain.campaign_config import CampaignConfig, ConfigPatch
from promptpotter.domain.command_events import WORKSPACE_SUBJECT, CommandRecord
from promptpotter.domain.command_kinds import CommandKind, Door, ReadKind
from promptpotter.domain.command_payloads import (
    ChangeRunLimitsPayload,
    CommandPayload,
    HeldOutPayload,
    MintCampaignPayload,
    OpenForkDraftPayload,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    SkipSearchpointPayload,
    StartForkPayload,
    SubmitArmsPayload,
    SubmittedArm,
)
from promptpotter.domain.cycle_index import CycleIndex
from promptpotter.domain.cycle_paths import CycleHop, Subject, sibling_cycle_id
from promptpotter.domain.cycle_state import LEDGER_SPEND, WALKED_ANSWERS, CycleState
from promptpotter.domain.draft_edit import LookaheadPress, RootStart
from promptpotter.domain.export import parse_prompt_export
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.phases import StopReason, stop_reason_outcome
from promptpotter.domain.pipeline_manifest import prompt_key
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import RunGoal
from promptpotter.domain.ruler import RulerOwn
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.llm.model_catalogue import host_catalogue
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import ArmOf, CampaignWalks, list_populations, load_population
from promptpotter.infrastructure.store.cycle_log import append
from promptpotter.infrastructure.store.dataset_access import (
    DEFAULTS_FILE,
    DEFINITION_FILE,
    FAMILY_FILE,
    MATERIALIZED_PANEL_FILE,
    install_dataset,
    resolve_dataset,
)
from promptpotter.infrastructure.store.io import (
    STAMP_FILE,
    await_lock,
    iter_files,
    make_workspace,
    read_yaml,
    rmtree_robust,
    write_yaml,
)
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import read_index, read_state
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores, inner_tree
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import PotterError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.identity import default_identity
from promptpotter.shared.import_walk import imported_files

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Coroutine, Iterable, Iterator, Mapping, Sequence

    from promptpotter.application.session import Session
    from promptpotter.domain.stop import CycleResult
    from promptpotter.infrastructure.store.stores import Stores

DATASET = "justlogic/d234"
# Every leg's rounds and synthetic bank rows, but one naming its own.
ROUNDS, ROWS = 4, 200
# The round a pausing leg pauses after: the first past the origin.
PAUSE_AFTER = 1
# The legs' processes running at once.
LEGS_AT_ONCE = max(2, min(os.cpu_count() or 2, 6))
# The optimizer the CLI's legs (`INTERRUPTED`) run.
CLI_HOST = "capo"
# What a leg's run decided (`BehaviourTrace`), in its directory.
TRACE = "trace.json"
# What a leg's builder read off its live run and no stored file says (`file_read`), beside its trace:
# a `tests/journeys/` fact judges it, so a wrong reading names its rule and never kills the leg.
READ = "read.json"
# What a banked cycle's ledger billed beside what its world answered, as `banked` compared them; a
# journey judges it (`served_leg.py::a_bill_is_what_its_world_answered`), so a misbill files its leg.
BILL = "bill.json"
# In the L4 leg's directory: its inner half, which the estimator key hashes.
ESTIMATOR_CORPUS = "estimator_corpus.json"
# A straight run files the lines it ran into its workspace.
RAN_LINES = "ran-lines.json"
# The controlled comparison's roots, by the optimizer each lays: one start's, minted in one act.
ARMS = ("potter", "capo", "gepa")
REBASED = "rebased"
GATE_LOST = "gate-lost"
# L2 fires every round, a leg's premise pinned rather than left to the fake replies.
EVERY_L2 = {"l1_patience": 0}
# What every potter leg lays: a pacing at which the two stalls `offline_world.py::FakeBackend.SKILL` scripts fire L2,
# and a shown side that leaves 140 of `ROWS`' 180 search rows unread, seven rounds of `ROUND_CELLS`.
POTTER = {"escalation": {"l1_patience": 2}, "l1_generate": {"questions_shown": 40}}
# Spreads δ without saturating k: at 6 most rows clamp to always/never, every arm answers them
# alike, and θ reads `prior_pinned`; 4 holds a level on a draw blind to the ruler, 0 to 3 leave it too flat.
REBASE_HARDNESS = 4
# Each optimizer's pair: one billed run on a warm ruler, whole; and the same run acted on and resumed.
UNBROKEN, BROKEN = "unbroken", "broken"
# A fixed depth, never `max`: the backend's ceiling is the machine's, so `max` presses another
# depth on another box and a trace would read the box.
PRESS = LookaheadPress(cells=4, abreast="all", auto=True)
CELL_USD = 0.002
# A cap no leg reaches.
UNCAPPED_USD = 1000.0
# Potter's pair prices its cells by prompt: the line's at `PRICED_USD` twice, the limit its goal sets an answer.
PRICED_USD = 0.0005
GOAL = RunGoal(right=1.0, then="price", within_usd=2 * PRICED_USD)
# The hosts that refuse on a *refusing* leg, the first of the optimizer's route and of the cells', which is laid a second.
REFUSING = frozenset({"primalabs", "coreweave"})
CELL_MODEL, CELL_ROUTE = "openai/gpt-oss-20b", ["coreweave", "modelrun"]
# The limits that stop a run early: one its start and its test's set-aside leave less of than round 1's first call may
# cost, so the send's own door refuses it; and one lowered as its writer replies.
CAPPED_AT_START, START_USD = "capped-at-start", 0.071
CAPPED_AS_WRITTEN = "capped-as-written"
CAPPED = "capped"
UNPRICED = "unpriced"
CAPPED_UNMEASURED = "capped-unmeasured"
CAPPED_LAG = 40
# A press moves the cell a skip lands on, so one optimizer's pair is skipped and never pressed; every other's is pressed.
SKIPS, SKIP_AT = "capo-pobb", 2
INTERRUPTED = {1: "interrupted", 2: "interrupted-twice"}
L4 = "l4"
# The L4 fixtures: an outer potter campaign whose every cell runs an inner potter
# campaign on `DATASET`, in this world.
L4_FAMILY = "promptpotter-self"
L4_SMOKE = "smoke"
# The inner benchmarks its search seats measure: two, so a round draws across them.
L4_BENCHMARKS = (DATASET, "justlogic/d234-held")
L4_FORKED_IN_WALK = f"{L4}-forked-in-walk"
L4_FORKED_ROUNDS = 2
# A home the last released engine wrote, landed by this tree (`run_upgraded`): the commit v0.9.3 tags.
UPGRADED, RELEASED = "upgraded", "48980260dcc98e6c277a5652f2cc57c6af8971a0"
# How long a terminal leg's verb may run: a rail far past its wall (a verb ran 3 to 7 s cold), so one
# whose pause never stands fails by name instead of parking its build until the runner's kill.
TERMINAL_WAIT_S = 300.0
# How long any other leg's process may run: the same rail, past a loaded pool's longest leg.
LEG_WAIT_S = 1800.0
L4_MIXED = f"{L4}-mixed"
CAPO_BENCHMARK = "justlogic-capo"
CAPO_SEAT = {
    "blocks": {"config": {"block_size": 2, "max_blocks": 2}},
    "survival": {"config": {"size": 2}},
    "capo_init": {"config": {"size": 2, "k_max": 0}},
}
SEVERED = {"capo_mutate": ("instruction",), "l1_generate": ("task_intent", "instruction")}
CAPO_EDIT = " Keep the rewrite under 80 words."
DROPPED_REPLAYED = "dropped-replayed"
# The optimizers whose race settles an arm FOR it once the survivors are known (CAPO's `locked_in`):
# one of its two straight draws must settle one, so the catch-up a locked arm owes is walked by the real loop.
LOCKS_IN = ("capo",)
SEEDED = "seed-1"


def data_root(leg: Path) -> Path:
    """A leg's outputs and the legs nested in it sit beside its run's data root, never in it: every
    entry lands its root, and a file no row names refuses the landing. Spelled long, as
    the run spells it, so a read under a deep home finds what the run wrote."""
    return Path(long_path(leg / "data"))


def leg_ledger_path(workspace: Path) -> Path:
    """The one cycle's ledger a leg ran, off its own data root."""
    (ledger,) = data_root(workspace).glob("projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl")
    return ledger


def leg_ledger(workspace: Path) -> list[dict[str, Any]]:
    return _jsonl(leg_ledger_path(workspace))


def file_read(out: Path, **read: Any) -> None:
    """*read* filed as the leg's `READ`, each value under its own name."""
    out.mkdir(parents=True, exist_ok=True)
    dumped = json.dumps(read, indent=1, sort_keys=True, default=str)
    (out / READ).write_text(dumped + "\n", encoding="utf-8")


def leg_read(workspace: Path) -> dict[str, Any]:
    read: dict[str, Any] = json.loads((workspace / READ).read_text(encoding="utf-8"))
    return read


# The Ctrl+C contract is the pause and the resume, not the search: one round ends the cycle soonest.
TERMINAL_ROUNDS = 1
RESUME_APPENDS = ("phases", "run_phases", "arms", "rounds_entered", "standings")
# Which of a round's cells a launch paid and which it replayed: a cell row's `cached`, under the
# round picks that hold rows (`ROUND`).
CELL_ROWS, ROW_SPLIT = ("cells",), ("cached",)
LABEL = "OFFLINE — fake optimizer LLM and fake backend; every number is synthetic"

BENCH: dict[str, Any] = {
    "bench_trigger": "at_end",
    "sp_budget_origin": 14,
    "dataset_split": {"bench": 10, "demo": 10, "tolerance": 0},
}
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
    make_workspace(stores.base_dir)
    for name in datasets:
        src = runnable_definition(resolve_dataset(stores.dataset_roots, name)).source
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
    optimizer: str, rounds: int, knobs: dict[str, dict[str, Any]] | None = None, *, usd: float = UNCAPPED_USD
) -> CampaignConfig:
    raw = dict(dataset_campaign_block(runnable_definition(install_dataset(install_datasets_root(), DATASET))))
    raw.update(BENCH)
    opt = raw["optimization"]
    # The template's node overlay is written for the optimizer it selects, and only that one.
    templated = opt["optimizer"]
    opt.update(budget={"usd": usd, "rounds": rounds}, origin_gate="off", optimizer=optimizer)
    if optimizer != templated:
        root = Root.from_env()
        roster = select_optimizer(bench_choice(root, optimizer), root).manifest.nodes
        opt["nodes"] = {node: block for node, block in SCALED.items() if node in roster}
    own = POTTER if optimizer == "potter" else {}
    sampler = select_optimizer(CampaignConfig.model_validate(raw).optimization, Root.from_env()).sampler
    # A round's cells, laid under the caller's knobs: a caller may narrow a round.
    sized = {} if sampler.size_knob is None else {sampler.name: {sampler.size_knob: ROUND_CELLS}}
    nodes = opt.setdefault("nodes", {})
    for node, config in [*sized.items(), *own.items(), *(knobs or {}).items()]:
        held = dict(nodes.get(node) or {})
        held["config"] = {**(held.get("config") or {}), **config}
        nodes[node] = held
    return CampaignConfig.model_validate(raw)


def stated(config: CampaignConfig) -> ConfigPatch:
    """*config* as a door states it."""
    patch: ConfigPatch = ConfigPatch.model_validate(config.model_dump(mode="json", exclude_unset=True))
    return patch


def text_templates(config: CampaignConfig) -> dict[str, Asked]:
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
    if stores.campaigns.holder(parent) is not None:
        raise SystemExit("offline run: the fork left a producer on its parent")
    last = layout.readout.read_text(encoding="utf-8").rstrip().splitlines()[-1]
    if fork.cycle_id not in last:
        raise SystemExit(f"offline run: the parent's readout ends {last!r}, naming no fork")
    if not closed_a_round(stores, fork):
        raise SystemExit("offline run: the fork closed no round of its own")
    print(f"diverged at run init: {parent.cycle_id} REBASED onto {fork.cycle_id}, which ran on")


@dataclass(frozen=True)
class Harness:
    """Every network edge one act's campaigns reach, answered in-process."""

    llm: ByCallIdentity
    backend: FakeBackend
    router: Router

    @classmethod
    def installed(cls, out: Path, templates: dict[str, Asked], samples: list[Sample], **script: Any) -> Harness:
        """*script* is `offline_world.py::Router.scripted`'s own knobs."""
        router = Router.idle()
        llm = router.scripted(out / "requests", templates, samples, **script)
        install_network(router)
        return cls(llm, router.backend, router)


@dataclass(frozen=True)
class Knobs:
    """A leg's script: each field its default and its line, a leg's keyword. Each lays
    itself by its target: the campaign config (`config`), the world (`world`), the acts pressed during the run
    (`acts`) and the resume's own (`resumed`); `run_one` keeps the run's order."""

    framing: bool = True
    """Off: the config's `task_framing` is off (`run_controlled`'s foreign campaign); no leg's flag."""
    pause_in_walk: int | None = None
    """Pauses at the first cell that round measures, its walk banked, so the resume replays the walk and runs no
    proposer."""
    hardness: int = 0
    press: bool = False
    read_aside: bool = False
    skip_at: int | None = None
    """Skips the arm walking at that cell of the first walk past the origin (`skipping`)."""
    skip_resumed: bool = False
    """With *skip_at*, pauses on the cell after and resumes."""
    cell_usd: float = 0.0
    cap_in_walk: int | None = None
    unpriced: bool = False
    unmeasured_cost: bool = False
    """Cells report costs that are no measurement, a web search's among them, so its graph and its definition name the
    search node."""
    run_seed: int | None = None
    manual: bool = False
    """The shipped `bench_trigger`: its run ends on the final test's offer, which `offer_pressed` takes."""
    cutting: bool = False
    """The writer is cut thinking, and finishes from its notes (`offline_world.py::ByCallIdentity`)."""
    priced: bool = False
    """A cell costs what its prompt does (`offline_world.py::FakeBackend.PRICE`), under a goal that limits it."""
    budget_usd: float | None = None
    cap_as_written: bool = False
    """The cap is lowered as the writer replies, to what the book then counts (`capping_as_written`)."""
    refusing: bool = False
    """The first host of every route refuses (`REFUSING`), a cell's laid a second one."""

    @property
    def pauses(self) -> bool:
        """The first run pauses, and `run_one` resumes it."""
        return self.pause_in_walk is not None or self.skip_resumed

    def config(self, optimizer: str, rounds: int) -> CampaignConfig:
        laid = {
            "task_framing": None if self.framing else "off",
            "run_seed": self.run_seed,
            "bench_trigger": "manual" if self.manual else None,
            "goal": GOAL if self.priced else None,
        }
        sized = {"l1_generate": {"n_variants": 2}} if self.priced else None
        config = campaign_config(optimizer, rounds, sized, usd=self.budget_usd or UNCAPPED_USD)
        return config.model_copy(update={k: v for k, v in laid.items() if v is not None})

    def world(self, out: Path, config: CampaignConfig, samples: list[Sample]) -> Harness:
        """The harness answering the run, laid with each knob the world reads."""
        knobs: dict[str, Any] = {"hardness": self.hardness, "cell_usd": self.cell_usd, "priced": self.priced}
        harness = Harness.installed(out, text_templates(config), samples, **knobs)
        harness.router.llm.openrouter_reports = not self.unpriced
        harness.llm.cutting = self.cutting
        if self.refusing:
            harness.router.refusing = REFUSING
            route = {"profile": {"default_route": CELL_ROUTE}}
            write_yaml(host_catalogue(Root.from_env().home), {"models": {CELL_MODEL: route}})
        harness.backend.unmeasured_cost = self.unmeasured_cost
        if self.cap_in_walk is not None:
            harness.backend.lag = CAPPED_LAG
        return harness

    def stores(self, workspace: Path) -> Stores:
        """The run's stores, on a leg-owned install tier where the definition names the search its graph serves: a
        served node the definition does not name leaves the chain."""
        root = Root.from_env()
        if self.unmeasured_cost:
            root = replace(root, install_datasets_root=(tier := owned_install_tier(workspace)))
            family = tier / DATASET.split("/")[0] / FAMILY_FILE
            held = read_yaml(family)
            held["pipeline"]["nodes"] = {"web_search": {}, **held["pipeline"]["nodes"]}
            write_yaml(family, held)
        return build_stores(default_identity(), root=root)

    def acts(self, stores: Stores, harness: Harness, workspace: Path) -> None:
        """The acts pressed as cells are answered, laid on *harness*'s backend."""
        acts: list[Callable[[], Awaitable[None]]] = []
        if self.press:
            acts.append(once(lambda: True, lambda: _pressed(stores, _abreast(_run_hop(stores)))))
        if self.read_aside:
            acts.append(once(lambda: current_round() == 1, lambda: read_aside(stores, workspace)))
        if (at := self.pause_in_walk) is not None:
            inside = "offline: inside a walk"
            acts.append(
                once(
                    lambda: _walk_banked(stores, current_round(), at),
                    lambda: _pressed(stores, _paused(_run_hop(stores), inside)),
                )
            )
        if self.skip_at is not None:
            acts.append(skipping(stores, self.skip_at, then_pause=self.skip_resumed))
        if self.cap_in_walk is not None:
            acts.append(capping(stores, harness.backend, workspace, self.cap_in_walk))
        if self.cap_as_written:
            harness.router.llm.says = capping_as_written(stores, harness.llm)

        async def acting() -> None:
            for act in acts:
                await act()

        harness.backend.before_answer = acting if acts else None


PLAIN = Knobs()


async def launched(
    stores: Stores,
    run: str | CycleHop,
    config: CampaignConfig | None = None,
    *,
    step_rounds: int | None = None,
    budget: Budget | None = None,
    sink: Callable[[str], None] = print,
) -> tuple[Session, CycleResult]:
    """*run* through the embedded launch: a dataset, minted under *config*, or a cycle resumed."""
    return await run_campaign(
        run,
        None if config is None else stated(config),
        stores=stores,
        readout_sink=sink,
        budget=budget or Budget(),
        step_rounds=step_rounds,
        mode=RunMode(),
    )


def laid_world(
    out: Path, rows: int, *configs: CampaignConfig, stores: Stores | None = None, **script: Any
) -> tuple[Harness, Stores]:
    """The world answering *configs* over synthetic rows (*script*, `Harness.installed`'s), and the leg's stores."""
    samples = synthetic_rows(rows)
    templates = {node: asked for config in configs for node, asked in text_templates(config).items()}
    harness = Harness.installed(out, templates, samples, **script)
    stores = stores or build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    return harness, stores


async def steered(stores: Stores, asked: OpenForkDraftPayload) -> CycleHop:
    """The cycle *asked* forks through its draft and that draft's press at the terminal, run to its end."""
    door = CommandDispatcher(stores)
    drafted = await door.answer(open_fork_draft, CommandCall(asked, door=Door.TERMINAL))
    start = StartForkPayload(draft_id=drafted.result.draft_id)
    forked = await door.answer(begin, CommandCall(start, door=Door.TERMINAL, here=True))
    (launch,) = forked.result.launches
    await run_job(launch.job_id, stores, job_act(), readout_sink=print)
    hop = JobRegistry.attach(stores.jobs_dir).known(launch.job_id).hop
    if hop is None or hop.address == asked.address:
        raise SystemExit(f"offline run: the steered fork's job held {hop}, no fork of {asked.address}")
    return hop


async def run_one(
    optimizer: str, workspace: Path, *, rounds: int, rows: int, out: Path | None = None, knobs: Knobs = PLAIN
) -> tuple[Path, str]:
    """The archive is the workspace's, never *out*'s: campaigns in one process share it."""
    out = workspace if out is None else out
    config = knobs.config(optimizer, rounds)
    samples = synthetic_rows(rows)
    harness = knobs.world(out, config, samples)
    stores = knobs.stores(workspace)
    stand_in_fetch(stores, samples)
    knobs.acts(stores, harness, workspace)
    session, result = await launched(stores, DATASET, config)
    harness.backend.before_answer = None
    if knobs.read_aside and "aside" not in (leg_read(workspace) if (workspace / READ).is_file() else {}):
        raise SystemExit("offline run: `read_aside` never read the served cap in round 1")
    if knobs.pauses:
        if result.end.reason != StopReason.PAUSED:
            raise SystemExit(f"offline run: {optimizer} ended {result.end.reason}, never paused")
        # The resume reads its rounds off the ledger and the archive: their checkouts are gone.
        shutil.rmtree(stores.campaigns.layout(session.hop).rounds)
        session, result = await launched(stores, session.hop)
    if knobs.manual:
        await offer_pressed(stores, session.hop, harness.backend)
    cycle = await banked(stores, session, result, harness, out)
    if knobs.refusing:
        file_read(out, refused_by_host=harness.router.refused)
    return cycle, session.campaign_id


async def offer_pressed(stores: Stores, hop: CycleHop, backend: FakeBackend) -> None:
    """The final test *hop*'s ending offered in its `export.json`, pressed: refused where none is offered at a price, or
    its press billed another."""
    export = parse_prompt_export(stores.campaigns.layout(hop).export.read_text(encoding="utf-8"))
    offer, sent = export.bench.offer, backend.measured_usd
    await _pressed(stores, HeldOutPayload(campaign_id=hop.campaign_id))
    billed = backend.measured_usd - sent
    if offer is None or offer.usd is None or not billed or not math.isclose(offer.usd, billed):
        raise SystemExit(f"offline run: the ending offered {offer}, its press billed ${billed}")


def _run_hop(stores: Stores) -> CycleHop:
    (campaign,) = stores.campaigns.list_campaigns(lifecycle="all")
    return campaign.root_hop


async def _pressed(stores: Stores, payload: CommandPayload) -> None:
    """*payload* pressed at the terminal, as an operator presses it."""
    await (await host_dispatcher(stores)).dispatch(CommandCall(payload, door=Door.TERMINAL))


async def _limited(stores: Stores, budget: Budget) -> None:
    await _pressed(stores, ChangeRunLimitsPayload(address=_run_hop(stores).address, budget=budget))


def _walk_banked(stores: Stores, at: int | None, from_round: int) -> bool:
    """A cell answered in a round from *from_round* on whose walk banked: a cell measured inside a
    walk, or replayed, is none."""
    if at is None or at < from_round:
        return False
    return stores.campaigns.standing_rounds(_run_hop(stores), moment=None).at(at).proposed is not None


def _skipped(stores: Stores, hop: CycleHop) -> SkipSearchpointPayload:
    """A skip of the first arm of *hop*'s round with its walk open."""
    rounds = stores.campaigns.standing_rounds(hop, moment=None).held.values()
    arms = (one for held in rounds for one in held.arms.items())
    walking = next(key for key, arm in arms if isinstance(arm.state, Measuring))
    return SkipSearchpointPayload(address=hop.address, candidate_id=walking)


def _abreast(hop: CycleHop) -> SetSampleLookaheadPayload:
    """`PRESS`, standing every round."""
    return SetSampleLookaheadPayload(address=hop.address, **PRESS.model_dump())


def _paused(hop: CycleHop, reason: str) -> PauseCyclePayload:
    return PauseCyclePayload(address=hop.address, reason=reason)


def once(when: Callable[[], bool], act: Callable[[], Awaitable[None]]) -> Callable[[], Awaitable[None]]:
    """*act*, run whole as the first cell for which *when* holds is answered."""
    acted = False

    async def at_cell() -> None:
        nonlocal acted
        if not acted and when():
            acted = True
            await act()

    return at_cell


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
            await _pressed(stores, _skipped(stores, hop))
            if then_pause:
                await _pressed(stores, _paused(hop, "offline: past a skip"))

    return skip


async def read_aside(stores: Stores, workspace: Path) -> None:
    """Files what `served_dashboard.py::current_caps` serves of the dollar cap and the money book's line count, while
    the bench's set-aside is held: judged by `served_leg.py::served_cap_is_its_books_count`. It awaits nothing, so it
    never yields the loop."""
    cap = next(c for c in current_caps(stores, _run_hop(stores)).caps if c.axis == "usd")
    file_read(workspace, aside={"cap": cap.model_dump(mode="json"), "lines": len(_jsonl(stores.charges.path))})


def capping(stores: Stores, backend: FakeBackend, workspace: Path, round_num: int) -> Callable[[], Awaitable[None]]:
    """The cap an operator lowers as a cell is answered of a round from *round_num* on whose walk
    banked, two or more of its cells out and every cell it launched sent (one launched and not yet
    held would be refused at its hold): to what the run's book counts and its cells out hold, the least it may be."""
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
        count = require_spend_book("a lowered cap").count()
        await _limited(stores, Budget(usd=count.counted.usd_amount + count.out.usd_amount))

    return cap


def capping_as_written(stores: Stores, llm: ByCallIdentity) -> Callable[[dict[str, Any]], Said]:
    """*llm*, its writer's first reply billed at all its call holds, the cap lowered under it to what the run's book
    counts and holds: not a cent is left for the race the reply is written for."""
    asked = False

    def said(body: dict[str, Any]) -> Said:
        nonlocal asked
        reply = llm(body)
        if asked or WRITER not in llm.calls:
            return reply
        asked = True
        assert isinstance(reply, dict)
        count = require_spend_book("a lowered cap").count()
        held = count.out.usd_amount
        _acted(lambda: _limited(stores, Budget(usd=count.counted.usd_amount + held)))
        return reply | {"usage": USAGE | {"cost": held}}

    return said


async def banked(stores: Stores, session: Session, result: CycleResult, harness: Harness, out: Path) -> Path:
    """Checks one campaign's run, then writes its `BehaviourTrace` to *out*."""
    if stop_reason_outcome(result.end.reason).exit_code:
        raise SystemExit(f"offline run: {out.name} ended {result.end.reason}")
    beside = sorted(
        f"{node.name}.{key}"
        for node in session.bound_resolution.chain.declared_nodes
        for key in node.param_keys
        if key not in node.prompt_fields
    )
    arm = isinstance(session.purpose, Compare)
    if arm and beside:
        raise SystemExit(f"offline run: arm {out.name} searched {beside} beside its prompt")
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
    bill = {
        "campaign": session.campaign_id,
        "cycle": cycle.name,
        "billed": spend.sent.reported_usd,
        "cells": backend.measured_usd,
        "sends": sends,
        "unmeasured": backend.unmeasured_cost,
    }
    decisions = extract(cycle, result.bench)
    # An L4 outer's inner campaigns, as a set keyed by each one's cell: cells measured at once land
    # in any order, and what a campaign decided is never what orders it.
    nested = _inner_runs(stores)
    if len(inner := {cell: extract(c, None) for _, cell, c in nested}) != len(nested):
        raise SystemExit(f"offline run: {len(nested)} inner campaigns share {len(inner)} cells")
    if inner:
        decisions["inner"] = [inner[cell] for cell in sorted(inner)]
    decisions["harness"] = {
        "stop_reason": str(result.end.reason),
        "unrouted": sorted(harness.router.unrouted),
        "llm_calls": dict(sorted(harness.llm.calls.items())),
        "backend_cells": backend.cells,
    }
    capture = harness.llm.capture
    assert capture is not None, "a harness captures every request it answers"
    captured = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(capture.iterdir())}
    asked = harness.llm.inner
    BehaviourTrace(
        world=WORLD,
        decisions=decisions,
        requests={n: h for n, h in captured.items() if n not in asked},
        inner_requests={n: h for n, h in captured.items() if n in asked},
    ).write(out)
    (out / BILL).write_text(json.dumps(bill, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return cycle


@dataclass(frozen=True)
class BehaviourTrace:
    """What one optimizer's run decided, canonical (`extract`), the race standings among them, and
    the hash of each optimizer request it sent, in the world `offline_world.py::WORLD` names; an
    L4 outer's inner campaigns' requests apart from its own, as their decisions are. It names
    no campaign and no cycle. A root cycle's id addresses its origin and measured knobs
    (`initialization/mint.py::root_cycle_id_of`), an inner campaign's its cell and edits
    (`application/inner/spawn.py::inner_campaign_id`); a fork's hashes a clock
    (`application/bench/fork.py::_sibling_id`), and a root campaign's is drawn at random until it
    claims a directory no campaign and no charge holds (`infrastructure/store/campaign_store.py::
    claim_campaign_id`). Two runs of one tree file one trace."""

    world: str
    decisions: dict[str, Any]
    requests: dict[str, str]
    inner_requests: dict[str, str] = dataclasses.field(default_factory=dict)

    @classmethod
    def read(cls, workspace: Path) -> BehaviourTrace:
        return cls(**json.loads((workspace / TRACE).read_text(encoding="utf-8")))

    def write(self, out: Path) -> None:
        out.mkdir(parents=True, exist_ok=True)
        dumped = json.dumps(dataclasses.asdict(self), indent=1, sort_keys=True, ensure_ascii=False)
        (out / TRACE).write_text(dumped + "\n", encoding="utf-8")

    def inner_half(self) -> list[Any]:
        """What an L4 cell's number reads: its inner campaigns alone, never the outer that asked."""
        return [self.decisions["inner"], self.inner_requests]


def owned_install_tier(workspace: Path) -> Path:
    """The install tier a leg may edit: *DATASET*'s family and the defaults as the wheel ships them,
    copied into the workspace, never the checkout's."""
    family = DATASET.split("/")[0]
    tier = shutil.copytree(install_datasets_root() / family, workspace / "datasets" / family).parent
    shutil.copyfile(install_datasets_root() / DEFAULTS_FILE, tier / DEFAULTS_FILE)
    # Its legs lay the graph a remote backend serves.
    held = read_yaml(tier / family / FAMILY_FILE)
    held["pipeline"]["connector"] = "termnorm"
    held["pipeline"]["nodes"]["llm_only"]["config"] |= {"provider": "openrouter", "temperature": 0.0}
    write_yaml(tier / family / FAMILY_FILE, held)
    return tier


async def run_rebasing(workspace: Path, *, rounds: int, rows: int) -> None:
    """Potter resumed with `--from` under an L2 and an L3 proposing a fork at every fire (`offline_world.py::_fork`):
    one stands behind its line's tip and drops a round, one changes nothing and is declined, and the line's forks spend
    one round budget between them. Its writer is asked for two variants a round."""
    # L2 fires every round, so the fork owes nothing to whether the fake replies happen to stall;
    # no arm stops short, so the ruler a rewind needs spans the rows whatever PoBB would cut.
    laid: dict[str, dict[str, Any]] = {"pobb": {"stops_on": "off"}, "l1_generate": {"n_variants": 2}}
    config = campaign_config("potter", rounds, knobs={"escalation": EVERY_L2, **laid})
    tier = owned_install_tier(workspace)
    stores = build_stores(default_identity(), root=replace(Root.from_env(), install_datasets_root=tier))
    harness, _ = laid_world(workspace, rows, config, stores=stores, hardness=REBASE_HARDNESS)
    harness.backend.reasons_apart = False
    # The first campaign banks the rows the second's ruler is fit on; the second pauses at 1.
    for step_rounds in (None, 1):
        session, _ = await launched(stores, DATASET, config, step_rounds=step_rounds)
    harness.llm.rebasing = True
    session, _ = await run_campaign(
        session.hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode(from_round=1)
    )
    cycles = dict(stores.campaigns.campaign_cycles(session.campaign_id))
    forks = {hop: index for hop, index in cycles.items() if index.parent_cycle_id is not None}
    sent = [json.loads(p.read_text())["request"] for p in (workspace / "requests").glob(f"{WRITER}_*")]
    file_read(
        workspace,
        rounds=rounds,
        # Each fork's end, and the rounds the line's forks ran between them from where each was cut.
        fork_ends=[stores.campaigns.state(hop, CycleState.facts).stop_reason for hop in forks],
        rounds_spent=sum(
            1
            for hop, index in cycles.items()
            for rnd in stores.campaigns.standing_rounds(hop, moment=None).rounds
            if rnd >= (1 if index.cut_round is None else index.cut_round)
        ),
        line_end=stores.campaigns.state(session.hop, CycleState.facts).stop_reason,
        # The L1 sends L2's steer reached.
        steered=sum(L2_STEER.items() <= request.items() for request in sent),
        # Those shown an arm of a round a fork dropped (`optimizer_contract.py::Dropped`).
        shown_dropped=sum("(off the line)" in json.dumps(request) for request in sent),
        # Those shown a run's reply as its transcript, since its solver files no reasoning apart.
        shown_reply=sum("MODEL REPLY" in json.dumps(request) for request in sent),
        holds=await hold_up_doors(stores, session.hop, list(cycles)),
    )


async def hold_up_doors(stores: Stores, hop: CycleHop, line: list[CycleHop]) -> dict[str, Any]:
    """What each door reads of a promotion's θ hold, or of its ruler's withholding: the embedded and
    MCP reads of *hop*'s served rounds, and whether the readouts of *line* name every hold the
    promoting rounds serve (a close's round block reads its own) and every caveat that withholds one."""
    embedded = cast(ServedDashboard, await answer_read(CycleDashboardParams(address=hop.address), stores))
    asked = {"address": hop.address}
    mcp = await HostSession(Caller(stores)).answer(CallTool(ReadKind.CYCLE_DASHBOARD, asked))
    readout = "".join(stores.campaigns.layout(at).readout.read_text("utf-8") for at in line)
    fields = {"hold_up", "hold_withheld"}
    promoted = [r for r in embedded.rounds if r.ending is not None and r.ending.moves_line]
    return {
        "embedded": [r.model_dump(mode="json", include=fields) for r in embedded.rounds],
        "mcp": [{k: r[k] for k in fields} for r in json.loads(json.dumps(mcp.value))["rounds"]],
        "promoted": len(promoted),
        "held_up": {
            r.hold_up.text: f"held up: the promotion holds {r.hold_up.text} " in readout
            for r in promoted
            if r.hold_up is not None
        },
        # A promotion serving no hold serves the caveat that withholds it, never null alone.
        "withheld": [
            None if r.hold_withheld is None else {r.hold_withheld.value: f"[{r.hold_withheld.value}]" in readout}
            for r in promoted
            if r.hold_up is None
        ],
    }


def reviewed_world(workspace: Path, rows: int) -> tuple[CampaignConfig, Harness, Stores]:
    """A potter campaign under `arm_gate: review` and its world, laid alike in a lost launch's process and in the leg's."""
    config = campaign_config("potter", 1)
    reviewed = config.optimization.model_copy(update={"arm_gate": "review"})
    config = config.model_copy(update={"optimization": reviewed})
    harness, stores = laid_world(workspace, rows, config)
    return config, harness, stores


def at_gate(last: dict[str, Any]) -> bool:
    """Whether a ledger line *last* opens the arms gate: the run's phase it declares is `gate`."""
    return bool(last["record_type"] == "run_phase" and last["state"]["run_phase"] == "gate")


def world_half(harness: Harness) -> bytes:
    """What `banked` reads off a harness, as one process's world counted it: its sends' bills, its calls, its cells
    and its unrouted sends, as one line of JSON."""
    billed = [[None if payer is None else str(payer), usd] for payer, usd in harness.router.llm.billed]
    cells, unrouted = harness.backend.cells, sorted(harness.router.unrouted)
    return json.dumps({"billed": billed, "calls": harness.llm.calls, "cells": cells, "unrouted": unrouted}).encode()


def counted_in(harness: Harness, half: dict[str, Any]) -> None:
    """Another process's half of the world (`world_half`) counted into *harness*, as if one world answered both."""
    harness.router.llm.billed += [(None if payer is None else Path(payer), usd) for payer, usd in half["billed"]]
    for node, calls in half["calls"].items():
        harness.llm.calls[node] = harness.llm.calls.get(node, 0) + calls
    harness.backend.cells += half["cells"]
    harness.router.unrouted |= set(half["unrouted"])


# What a lost launch's process runs, inside the world its parent's `offline_world.py::child` holds.
_LOST_LAUNCH = """
import asyncio, sys
import offline_run
asyncio.run(offline_run.lost_launch(*sys.argv[1:]))
"""


async def lost_launch(workspace: str, rows: str, parks: str, resumes: str, tells: str) -> NoReturn:
    """A lost launch, in a process of its own: parked, its world's half said on stdout, until its leg kills it or
    ends (its stdin's end), once the ledger line it just appended satisfies *parks*, a function of this module; where *tells* names one, `told` is said once at the
    first line satisfying it, and the run goes on. It resumes the campaign's paused cycle where *resumes* is set, else
    launches it first. A readout sink is called inside the append that fed it
    (`read_model.py::LedgerIndex.land`), before the append returns to the run."""
    out, parks_when = Path(workspace), globals()[parks]
    tells_when = globals()[tells] if tells else None
    config, harness, stores = reviewed_world(out, int(rows))
    told = False

    def parking(_line: str) -> None:
        nonlocal told
        last = json.loads(leg_ledger_path(out).read_bytes().splitlines()[-1])
        if tells_when is not None and not told and tells_when(last):
            told = True
            sys.stdout.buffer.write(b"told\n")
            sys.stdout.buffer.flush()
        if parks_when(last):
            sys.stdout.buffer.write(b"parked " + world_half(harness) + b"\n")
            sys.stdout.buffer.flush()
            threading.Event().wait()

    def outlived() -> None:
        os.read(sys.stdin.fileno(), 1)
        os._exit(1)

    # From its start, so a leg ended before the park leaves no launch behind it.
    threading.Thread(target=outlived, daemon=True).start()
    run, stated_by = (_run_hop(stores), None) if resumes else (DATASET, config)
    await launched(stores, run, stated_by, sink=parking)
    raise SystemExit("offline run: the launch ran past the line that parks it")


async def lost_child(
    workspace: Path,
    parks_when: Callable[[dict[str, Any]], bool],
    *,
    rows: int,
    harness: Harness,
    stores: Stores,
    resumes: bool = False,
    tells: Callable[[dict[str, Any]], bool] | None = None,
    on_told: Callable[[], Awaitable[None]] | None = None,
) -> CycleHop:
    """A launch of the leg's campaign run in a process of its own (`lost_launch`) and lost: a first launch, or the
    resume of its paused cycle where *resumes* is set; parked as its ledger's last line satisfies *parks_when* (a
    function of this module, named across the process line), killed, its token handed on by the kernel, and its sends
    counted into *harness*, as if one world answered both. Where *tells* is given, the launch says `told` at the first
    line satisfying it (also a function of this module) and *on_told* runs then, before the wait for the park. Returns
    its cycle's hop. Each wait reads the launch's stdout, so a launch that dies ends it."""
    with (workspace / "launch.log").open("w", encoding="utf-8") as log:
        launch = await asyncio.create_subprocess_exec(
            *child_line(
                _LOST_LAUNCH,
                str(workspace),
                str(rows),
                parks_when.__name__,
                "1" if resumes else "",
                tells.__name__ if tells else "",
            ),
            cwd=workspace,
            env=child_env() | leg_env(data_root(workspace)),
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=log,
        )
        assert launch.stdout is not None
        try:
            if tells is not None:
                if await launch.stdout.readline() != b"told\n":
                    raise SystemExit(f"offline run: the launch ended before it told: {log.name}")
                assert on_told is not None, "a launch told is answered"
                await on_told()
            said, _, half = (await launch.stdout.readline()).partition(b" ")
            if said != b"parked":
                raise SystemExit(f"offline run: the launch ended before it parked: {log.name}")
            hop = _run_hop(stores)
            held = stores.campaigns.holder(hop)
            assert held is not None, "the parked launch holds its cycle"
        finally:
            if launch.returncode is None:
                launch.kill()
            await launch.wait()
    # The kernel hands a killed process's token on as it gets to it: at its exit, or later on Windows.
    (await await_lock(producer_lock.producer_path(stores.jobs_dir, held.job.producer_id))).release()
    if stores.campaigns.holder(hop) is not None:
        raise SystemExit("offline run: the killed launch's hold outlived its token")
    counted_in(harness, json.loads(half))
    return hop


async def run_gate_lost(workspace: Path, *, rows: int) -> None:
    """`GATE_LOST`: potter's first launch, one round past its origin under `arm_gate: review`, killed in a process of
    its own as its ledger opens round 1's arms gate, which no press answered; the cycle resumed here, and the operator
    keeps the first draft as the resume's gate opens, which it does once."""
    _, harness, stores = reviewed_world(workspace, rows)
    hop = await lost_child(workspace, at_gate, rows=rows, harness=harness, stores=stores)
    lost_lines = len(leg_ledger(workspace))
    session, result = await answer_gate(stores, workspace, hop)
    ledger = leg_ledger(workspace)
    gate_round = next(line["round"] for line in reversed(ledger[:lost_lines]) if line["record_type"] == "round_entered")
    if (gates := sum(map(at_gate, ledger[lost_lines:]))) != 1:
        raise SystemExit(f"offline run: the resume opened the arms gate {gates} times")
    if below := [
        line["round"]
        for line in ledger[lost_lines:]
        if line["record_type"] == "round_entered" and line["round"] < gate_round
    ]:
        raise SystemExit(f"offline run: the resume entered round {below[0]}, below the gate's round {gate_round}")
    await banked(stores, session, result, harness, workspace)


async def answer_gate(
    stores: Stores,
    workspace: Path,
    origin: CycleHop,
    *presses: list[SubmittedArm],
    before: Callable[[], Awaitable[bool]] | None = None,
    heard: Callable[[str], None] = print,
) -> tuple[Any, Any]:
    """*origin*, paused after its origin or lost at a gate, resumed to its end: at each arms gate from round 1's the operator files the
    next of *presses*, and keeps the first draft at each gate after; the resume's session and result. *before* acts
    once the first gate opened, and says whether it left that gate open. *heard* takes each line the readout says."""
    gates: asyncio.Queue[int] = asyncio.Queue()
    # A line said outside an append finds the last ledger line as it was: a gate counts by its line.
    seen = {len(leg_ledger(workspace))}

    def gate_seen(line: str) -> None:
        heard(line)
        ledger = leg_ledger_path(workspace).read_bytes().splitlines()
        if at_gate(json.loads(ledger[-1])) and len(ledger) not in seen:
            seen.add(len(ledger))
            gates.put_nowait(len(ledger))

    resume = asyncio.ensure_future(launched(stores, origin, sink=gate_seen))
    answered = 0
    while True:
        await asyncio.wait({resume, asyncio.ensure_future(gates.get())}, return_when=asyncio.FIRST_COMPLETED)
        if resume.done() and gates.empty():
            break
        if before is not None and not answered and not await before():
            answered += 1
            continue
        answer = {"arms": presses[answered]} if answered < len(presses) else {"keep": [0]}
        await _pressed(stores, SubmitArmsPayload(address=origin.address, **answer))
        answered += 1
    if answered < len(presses):
        await resume
        raise SystemExit(f"offline run: the resume opened {answered} arms gates, {len(presses)} to answer")
    return await resume


async def paused_origin(dataset: str, config: CampaignConfig, stores: Stores) -> CycleHop:
    """*config*'s campaign launched to the end of its origin, which pauses it."""
    session, result = await launched(stores, dataset, config, step_rounds=0)
    if result.end.reason != StopReason.PAUSED:
        raise SystemExit(f"offline run: the origin's launch ended {result.end.reason}, never paused")
    return session.hop


# What the released engine's process runs, in its own offline world: a billed run, then what its account keeps.
_RELEASED_RUN = """
import asyncio, sys
from pathlib import Path
import offline_run
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments, write_own_definition
from promptpotter.infrastructure.store.user_store import User, UserStore

here, (optimizer, rows, usd) = Path.cwd(), sys.argv[1:]
billed = offline_run.Knobs(cell_usd=float(usd))
asyncio.run(offline_run.run_one(optimizer, here, rounds=1, rows=int(rows), knobs=billed))
stores, _ = billed.stores(here)
account = stores.campaigns.workspace
UserStore(account).save(User(user_id=account.name, tenant_id=account.name, created_at="2026-12-01T00:00:00Z"))
stores.charges.grant(Budget(usd=5.0), afresh=True)
upload = stores.tenant_datasets.keep_upload(b"query,truth\\nq,t\\n", "csv")
source = {"recipe": "table", "upload": upload.name, "query": "query", "truth": "truth"}
own = DefinitionDocuments("kept", source, {"connector": "termnorm"}, {}, "Sort the row.", TaskDecomposition(), {})
write_own_definition(stores.dataset_roots, own)
"""


def released_home(optimizer: str, workspace: Path, *, rows: int) -> None:
    """The leg's data root as the engine of `RELEASED` wrote it, that engine run from its own tree out of this
    clone's history."""
    tar = subprocess.run(
        ["git", "archive", RELEASED, "promptpotter", "scripts", "pyproject.toml"], cwd=REPO, capture_output=True
    )
    if tar.returncode:
        raise SystemExit(f"offline run: this clone lacks the release {RELEASED}: `git fetch --unshallow --tags`")
    released = workspace / "released"
    root = data_root(released)
    with tempfile.TemporaryDirectory() as tree, (workspace / "released.log").open("w", encoding="utf-8") as log:
        with tarfile.open(fileobj=io.BytesIO(tar.stdout)) as packed:
            packed.extractall(tree, filter="data")
        released.mkdir()
        world = Path(tree) / "scripts" / "offline_world.py"
        line = [sys.executable, "-X", "utf8", str(world), _RELEASED_RUN, optimizer, str(rows), str(CELL_USD)]
        env = child_env() | leg_env(root) | {"BOX_KEY_FILE": os.environ["BOX_KEY_FILE"], "PYTHONPATH": tree}
        done = subprocess.run(
            line, cwd=released, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=TERMINAL_WAIT_S
        )
        if done.returncode:
            raise SystemExit(f"offline run: the released engine wrote no home: {log.name}")
    rmtree_robust(data_root(workspace))
    root.rename(data_root(workspace))
    rmtree_robust(released)


def land_released(root: Root, account: str) -> None:
    """This tree's landing over a released home: a dry one, then the act, then an entry. Refuses a landing that refuses, a
    dry run that wrote, a released run not set aside whole, listed, every kept file byte for byte, a survivor moved by a
    byte, and an entry that moves what stands landed."""

    def held() -> dict[str, str]:
        files = (path for path, _ in iter_files(root.home) if path.suffix != ".lock" and path.name != STAMP_FILE)
        return {path.relative_to(root.home).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in files}

    before, laid = held(), f"projects/{account}/campaigns/"
    ran = {name.removeprefix(laid): digest for name, digest in before.items() if name.startswith(laid)}
    runs = {name.partition("/")[0] for name in ran if name.endswith("cycle_events.jsonl")}
    own = [f"projects/{account}/{kept}" for kept in ("money_book.jsonl", "grant.json", "user.json")]
    authored = tuple(f"projects/{account}/{kept}/" for kept in ("uploads", "datasets"))
    own += [name for name in before if name.startswith(authored) and "/." not in name]
    if not runs or len(own) < 6 or not set(own) <= set(before):
        raise SystemExit(f"offline run: the released home holds {len(runs)} runs and of its account {own}")
    if (planned := land(root, writes=False)).refused is not None or held() != before:
        raise SystemExit(f"offline run: a dry landing wrote the root, or it refuses: {planned.refusal}")
    if (landed := land(root, writes=True)).refused is not None:
        raise SystemExit(f"offline run: the landing refused the released home: {landed.refusal}")
    after = held()
    walk = build_stores(default_identity(tenant_id=account), root=root).campaigns.walk_campaigns(lifecycle="all")
    if walk.readable or runs != (listed := {entry.campaign_id for entry in walk.entries()}):
        raise SystemExit(f"offline run: of the released runs {runs} it lists {listed} set aside")
    if lost := [n for n, was in ran.items() if [d for at, d in after.items() if at.endswith(f"/{n}")] != [was]]:
        raise SystemExit(f"offline run: the landing kept not byte for byte {lost}")
    if moved := [name for name in own if after.get(name) != before[name]]:
        raise SystemExit(f"offline run: the landing moved {moved}")
    land_at_entry(root, every_treatment=False)
    if held().items() ^ after.items():
        raise SystemExit("offline run: an entry moved a landed root")


async def run_upgraded(optimizer: str, workspace: Path, *, rows: int) -> None:
    """`UPGRADED`: *optimizer*'s billed round and an account's user, coupon, upload and own dataset, all written by the
    released engine (`released_home`), landed by this one (`land_released`), then a campaign of its own."""
    root, account = Root.from_env(), default_identity().tenant_id
    await asyncio.to_thread(released_home, optimizer, workspace, rows=rows)
    await asyncio.to_thread(land_released, root, account)
    book = root.projects_root / account / "money_book.jsonl"
    released_bills = book.read_bytes()
    await run_one(optimizer, workspace, rounds=1, rows=rows, knobs=Knobs(cell_usd=CELL_USD, refusing=True))
    if not book.read_bytes().startswith(released_bills):
        raise SystemExit("offline run: a campaign past the landing rewrote the released engine's bills")


def mixed_panel(stores: Stores, dataset: str, benchmarks: tuple[str, ...]) -> None:
    """The fixture's panel as a source recipe would materialize it into the tenant tier, two search
    seats on each of *benchmarks*: a round's draw spreads over them, its walk interleaves them
    (`members.py::AdaptiveQueue.draw`), as no one-benchmark panel can."""
    definition = read_dataset_definition(resolve_dataset(stores.dataset_roots, dataset))
    if definition is None or definition.panel is None:
        raise KeyError(f"{dataset} owns no panel")
    search = [
        {"id": f"{name.replace('/', '-')}/seed-{seed}", "inner_dataset": name, "run_seed": seed}
        for name in benchmarks
        for seed in (0, 1)
    ]
    held = {"id": "justlogic-d234/seed-2", "held_out": True, "run_seed": 2}
    panel = {**definition.panel, "tasks": [*search, held]}
    materialized = stores.tenant_datasets.materialized_panel_dir(dataset)
    write_yaml(materialized / MATERIALIZED_PANEL_FILE, panel)


def l4_world(
    workspace: Path, *, rows: int, gated: bool, benchmarks: tuple[str, ...] = L4_BENCHMARKS
) -> tuple[str, CampaignConfig, Harness, Stores]:
    """`L4_SMOKE`'s dataset, its knobs, its spend cap lifted and its draws seeded, and the world answering its outer and
    inner runs; the outer holds its arms gate for review where *gated*.
    Two search seats run on each of *benchmarks*, CAPO's own on `CAPO_BENCHMARK`: `DATASET` as the account's, selecting it."""
    dataset = f"{L4_FAMILY}/{L4_SMOKE}"
    stores = build_stores(default_identity(), root=Root.from_env())
    templates = dict[str, Asked]()
    if CAPO_BENCHMARK in benchmarks:
        shipped = install_datasets_root() / DATASET
        own = stores.tenant_datasets.committed_datasets_root() / CAPO_BENCHMARK
        shutil.copytree(shipped, own)
        shutil.copyfile(shipped.parent / "task.md", own / "task.md")
        held = read_yaml(shipped.parent / FAMILY_FILE)
        held["source"] |= read_yaml(shipped / DEFINITION_FILE)["source"]
        held["campaign"]["optimization"] = {"optimizer": "capo", "nodes": CAPO_SEAT}
        write_yaml(own / DEFINITION_FILE, held)
        seat = dataset_campaign_block(runnable_definition(resolve_dataset(stores.dataset_roots, CAPO_BENCHMARK)))
        templates = text_templates(CampaignConfig.model_validate(seat))
    samples = synthetic_rows(rows)
    stand_in_fetch(stores, samples, benchmarks)
    mixed_panel(stores, dataset, benchmarks)
    raw = dict(dataset_campaign_block(runnable_definition(resolve_dataset(stores.dataset_roots, dataset))))
    opt = raw["optimization"]
    opt.update(budget={**opt["budget"], "usd": 1000.0})
    if gated:
        opt["arm_gate"] = "review"
    # A round draws all four search seats, spread by benchmark: its walk interleaves them.
    opt["nodes"]["adaptive_queue"]["config"].update(sp_budget_round=4, strata="dataset")
    config = CampaignConfig.model_validate(raw)
    harness = Harness.installed(workspace, templates | text_templates(config), samples)
    return dataset, config, harness, stores


async def run_l4(workspace: Path, *, rows: int) -> None:
    """The L4 fixture, its spend cap lifted and its draws seeded: the inner runs execute the
    optimizer code a change touches, and the outer trace reads what they measured."""
    dataset, config, harness, stores = l4_world(workspace, rows=rows, gated=False)
    throttled: list[str] = []
    harness.router.llm.says = throttled_once(harness.router.llm.says, throttled)
    session, result = await launched(stores, dataset, config)
    await banked(stores, session, result, harness, workspace)
    # Each ledger by its sender (`offline_world.py::_asker`: the outer's own, then each inner cell's).
    ledgers = {"": stores.campaigns.layout(session.hop).ledger}
    ledgers |= {cell: cycle / ".runtime" / "cycle_events.jsonl" for _, cell, cycle in _inner_runs(stores)}
    eased = ("provider_hold", "provider_eased")
    file_read(
        workspace,
        throttled=throttled,
        heard={
            sender: [line["record_type"] for line in _jsonl(ledger) if line["record_type"] in eased]
            for sender, ledger in ledgers.items()
        },
    )


def cells_scored(cycle: Path) -> int:
    """The cells *cycle*'s own ledger filed scored."""
    return sum(r["record_type"] == "sample_scored" for r in _jsonl(CycleLayout(cycle).ledger))


def inside_walk(stores: Stores, hop: CycleHop, round_num: int) -> None:
    """The builder's own check of a launch paused inside *round_num*: the round entered and not closed, an
    inner run unfinished and one with a scored cell; it prints each inner run's last stop and scored cells."""
    outer = _jsonl(stores.campaigns.layout(hop).ledger)
    entered = {r["round"] for r in outer if r["record_type"] == "round_entered"}
    closed = {r["round"] for r in outer if r["record_type"] == "round_closed"}
    runs: dict[str, tuple[str | None, int]] = {}
    for _, cell, cycle in _inner_runs(stores):
        ledger = _jsonl(CycleLayout(cycle).ledger)
        stopped = [r["state"].get("stop_reason") for r in ledger if r["record_type"] == "run_phase"]
        runs[cell] = (stopped[-1] if stopped else None, cells_scored(cycle))
    unfinished = [stop for stop, _ in runs.values() if stop in (None, StopReason.PAUSED)]
    if round_num not in entered or round_num in closed or not unfinished or not any(n for _, n in runs.values()):
        raise SystemExit(
            f"offline run: the L4 outer paused inside round {round_num} entered {sorted(entered)}, closed"
            f" {sorted(closed)}, its inner runs {runs}"
        )
    print(f"paused inside round {round_num}: entered {sorted(entered)}, closed {sorted(closed)}; inner runs {runs}")


def inner_ledger_lines(stores: Stores, hop: CycleHop) -> dict[str, int]:
    """*hop*'s inner tree: per campaign, the lines its cycles' ledgers hold."""
    campaigns = inner_tree(stores, (hop,)).campaigns
    held: Counter[str] = Counter()
    for inner in campaigns.cycle_hops():
        held[inner.campaign_id] += len(_jsonl(campaigns.layout(inner).ledger))
    return dict(held)


async def run_l4_forked(workspace: Path, *, rows: int) -> None:
    """`L4_FORKED_IN_WALK`: the `L4_SMOKE` outer paused inside round 1, an inner run of it left unfinished, and resumed
    under an edited proposer, which forks at run init; the fork pauses after its first round of its own and a second
    call, a new session, resumes it. Its read files both cycles and the parent's inner tree as the fork found it."""
    dataset, config, harness, stores = l4_world(workspace, rows=rows, gated=False)
    raw = config.model_dump(mode="json", exclude_unset=True)
    raw["optimization"]["budget"]["rounds"] = L4_FORKED_ROUNDS
    config = CampaignConfig.model_validate(raw)
    harness.router.llm.says = pausing_in_l4_round(harness.router.llm.says, stores, 1)
    session, result = await launched(stores, dataset, config)
    if result.end.reason != StopReason.PAUSED:
        raise SystemExit(f"offline run: the L4 outer ended {result.end.reason}, never paused")
    inside_walk(stores, session.hop, 1)
    shutil.rmtree(stores.campaigns.layout(session.hop).rounds)
    paused = session.hop
    parent_inner = inner_ledger_lines(stores, paused)
    # The fork's prompts are the edited manifest's: resumed under the shipped one, it diverges again.
    with edited_proposer(config):
        session, result = await run_campaign(
            paused,
            stores=stores,
            readout_sink=print,
            budget=Budget(),
            step_rounds=1,
            mode=RunMode(on_divergence=OnDivergence.FORK),
        )
        if result.end.reason != StopReason.PAUSED:
            raise SystemExit(f"offline run: the forking resume ended {result.end.reason}, never paused")
        fork = session.hop
        forked_at_init(stores, paused, fork)
        paused_after = max(read_state(Path(stores.campaigns.cycle_dir(fork)), CycleState.own_rounds).rounds)
        session, result = await launched(stores, fork)
    own = sorted(read_state(Path(stores.campaigns.cycle_dir(fork)), CycleState.own_rounds).rounds)
    if session.hop != fork or len(own) < 2:
        raise SystemExit(f"offline run: the fork {session.hop.cycle_id} closed {own} of its own, not two rounds")
    print(f"the fork {fork.cycle_id} closed rounds {own}, paused after {paused_after}")
    await banked(stores, session, result, harness, workspace)
    file_read(
        workspace, parent=paused.cycle_id, fork=fork.cycle_id, parent_inner=parent_inner, paused_after=paused_after
    )


async def run_l4_mixed(workspace: Path, *, rows: int) -> None:
    """`L4_MIXED`: the `L4_SMOKE` outer, gated, over potter and CAPO seats, paused after its origin and resumed once. At
    round 1's gate the operator files `SEVERED`'s arms, then the one adding `CAPO_EDIT`; at round 2's, one editing both
    optimizers, so every seat sends. As its first seat asks its optimizer the operator presses `PRESS` (only here: two
    seats landing abreast file on the one ruler in either order), and each seat holds at its first optimizer call, its
    origin's cells bought. Once all do the operator skips the arm, and its walk's first row, CAPO's on seed 0, alone
    goes on: a walk reads a skip as a cell of it lands, which cuts the rest in flight. Its `READ` names what refused
    each severed arm."""
    dataset, config, harness, stores = l4_world(workspace, rows=rows, gated=True, benchmarks=(DATASET, CAPO_BENCHMARK))

    def asked_by(optimizer: str, seed: int) -> bool:
        if (asking := inner_asker()) is None:
            return False
        tree, hop = asking
        held = cycle_config(tree, tree.campaigns.campaign_cycle(hop)).config
        return (held.optimization.optimizer, held.run_seed) == (optimizer, seed)

    origin = await paused_origin(dataset, config, stores)
    capo, potter = (
        select_optimizer(bench_choice(Root.from_env(), name), Root.from_env()) for name in ("capo", "potter")
    )
    whole = base_optimizer_template(capo, "capo_mutate").instruction
    writes = base_optimizer_template(potter, WRITER).instruction

    def rewriting(fields: dict[str, dict[str, str]]) -> SubmittedArm:
        return SubmittedArm(prompt_fields=fields, changes_description="the operator's arm")

    async def refused() -> bool:
        said: dict[str, str | None] = dict.fromkeys(SEVERED)
        for node, severed in SEVERED.items():
            try:
                arms = [rewriting({node: dict.fromkeys(severed, "Rewrite the prompt.")})]
                await _pressed(stores, SubmitArmsPayload(address=origin.address, arms=arms))
            except PotterError as refusal:
                said[node] = str(refusal)
        file_read(workspace, refused=said)
        return None not in said.values()

    says, holding, skipped = harness.router.llm.says, set[str](), asyncio.Event()

    def cutting(body: dict[str, Any]) -> Any:
        asker = _asker()
        entered = {r["round"] for r in leg_ledger(workspace) if r["record_type"] == "round_entered"}
        if not asker or 2 not in entered:
            return says(body)
        if not holding:
            _acted(lambda: _pressed(stores, _abreast(origin)))
        holding.add(asker)
        if len(holding) == PRESS.cells and not skipped.is_set():
            _acted(lambda: _pressed(stores, _skipped(stores, origin)))
            skipped.set()
        return released(body) if asked_by("capo", 0) else _never()

    async def released(body: dict[str, Any]) -> Any:
        await skipped.wait()
        return says(body)

    harness.router.llm.says = cutting
    edit = {"capo_mutate": {"instruction": whole + CAPO_EDIT}}
    both = {"capo_mutate": {"instruction": f"{whole} Anew."}, WRITER: {"instruction": f"{writes} Anew."}}
    arms = [[rewriting(edit)], [rewriting(both)]]
    session, result = await answer_gate(stores, workspace, origin, *arms, before=refused)
    await banked(stores, session, result, harness, workspace)


def dropped_once(
    says: Callable[[dict[str, Any]], Any], dropped: list[dict[str, Any]]
) -> Callable[[dict[str, Any]], Any]:
    """*says*, its first send let leave and its connection dropped before any reply is read (a transport error,
    `offline_world.py::FakeLLM`): the body is filed into *dropped*, and the client's resend is answered."""

    def said(body: dict[str, Any]) -> Any:
        if dropped:
            return says(body)
        dropped.append(body)
        raise httpx.RemoteProtocolError("offline: the connection dropped before the reply")

    return said


def pausing_in_l4_round(
    says: Callable[[dict[str, Any]], Any], stores: Stores, round_num: int
) -> Callable[[dict[str, Any]], Any]:
    """*says*, the pause an operator presses on an L4 outer as an inner cell of *round_num* sends its first
    call: told by its asker (`offline_world.py::_asker`) inside the round the outer filed entered and not
    closed. The walk runs one inner cell at a time, each inner run ended before the next starts, so no sibling
    is in flight. The press runs whole on the outer's stores (`offline_world.py::_acted`) while its sender
    waits on the run's loop; then the send is answered."""
    pressed: list[CycleHop] = []

    def said(body: dict[str, Any]) -> Any:
        if not pressed and _asker():
            hop = _run_hop(stores)
            filed = {(r["record_type"], r.get("round")) for r in _jsonl(stores.campaigns.layout(hop).ledger)}
            if ("round_entered", round_num) in filed and ("round_closed", round_num) not in filed:
                pressed.append(hop)
                _acted(lambda: _pressed(stores, _paused(hop, "offline: inside an L4 round")))
        return says(body)

    return said


async def run_dropped_replayed(optimizer: str, workspace: Path, *, rows: int) -> None:
    """`DROPPED_REPLAYED`: *optimizer*'s one round, its first optimizer send and its first cell POST each dropped
    once and sent again, then a second campaign on the same dataset and config replaying what the first's sends
    bought, the dropped ones' among them. Refuses a world whose scripted drops did not fire; files the world's
    optimizer send count after each campaign and its drops by kind as its `READ`, which the replay rules judge
    (`tests/journeys/served_leg.py::_dropped_replays_read_unread`)."""
    config = campaign_config(optimizer, 1)
    harness, stores = laid_world(workspace, rows, config)
    dropped: list[dict[str, Any]] = []
    harness.router.llm.says = dropped_once(harness.router.llm.says, dropped)
    cuts = [httpx.RemoteProtocolError("offline: the connection dropped before the reply")]
    harness.backend.faults[LLM_WIRE] = list(cuts)
    session, result = await launched(stores, DATASET, config)
    await banked(stores, session, result, harness, workspace)
    if len(dropped) != 1 or harness.backend.faults[LLM_WIRE]:
        unfired = len(harness.backend.faults[LLM_WIRE])
        raise SystemExit(f"offline run: {len(dropped)} optimizer sends dropped, {unfired} cell drops unfired")
    sent = len(harness.router.llm.sent)
    await launched(stores, DATASET, config)
    drops = {"optimizer": len(dropped), "backend": len(cuts)}
    file_read(workspace, sends={"first": sent, "replay": len(harness.router.llm.sent)}, drops=drops)


def run_terminal(verb: str, interrupts: int, workspace: Path, *, rows: int) -> None:
    """A real CLI's *verb* under *interrupts* SIGINTs."""
    config = campaign_config(CLI_HOST, TERMINAL_ROUNDS)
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
        producer_lock.retire_producer(Root.from_env().jobs_dir)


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
        "minted_config": mint.config is not None,
        "started": len(started),
    }


def _commands(stores: Stores, subject: str) -> dict[CommandKind, list[CommandPayload]]:
    """The payloads of what *subject* was commanded and applied, by kind, off the account's log."""
    book = stores.commands.book()
    out: dict[CommandKind, list[CommandPayload]] = {}
    for r in book.subject_events(subject):
        if isinstance(r, CommandRecord) and book.status(r.command_id) == "applied":
            out.setdefault(r.kind, []).append(r.payload)
    return out


def interrupted(spawn_terminal: Callable[[Path, str, int], int | None], workspace: Path, interrupts: int) -> bool:
    """`new` under *interrupts* SIGINTs, then `resume`, each verb's exit code filed beside what it
    left (`<verb>.exit`), and the data root as `new` left it copied into `new/`, where the resume
    never writes: `tests/journeys/` reads all three."""
    workspace.mkdir(parents=True)
    for verb, sent in (("new", interrupts), ("resume", 0)):
        if (code := spawn_terminal(workspace, verb, sent)) is None:
            return False
        (workspace / f"{verb}.exit").write_text(f"{code}\n", encoding="utf-8")
        if verb == "new":
            shutil.copytree(data_root(workspace), data_root(workspace / "new"))
    return True


def asked_roots(
    workspace: Path, names: list[str], *, rounds: int, rows: int
) -> tuple[Stores, Harness, MintCampaignPayload]:
    """One start's roots on one shared declaration, each labelled by the optimizer it lays with its node knobs over
    it: its stores, its world, the start."""
    configs = {name: campaign_config(name, rounds) for name in names}
    harness, stores = laid_world(workspace / "arms", rows, *configs.values())
    start = MintCampaignPayload(
        dataset_name=DATASET,
        roots=[root_of(config) for config in configs.values()],
        into="h2h",
        config=shared_by(configs[names[0]]),
    )
    return stores, harness, start


def shared_by(config: CampaignConfig) -> ConfigPatch:
    """What every root of a start shares: *config*'s declaration less what each root lays over it."""
    shared = config.model_dump(mode="json", exclude_unset=True)
    for knob in ("optimizer", "nodes"):
        shared["optimization"].pop(knob, None)
    patch: ConfigPatch = ConfigPatch.model_validate(shared)
    return patch


def root_of(config: CampaignConfig) -> RootStart:
    """The root labelled by *config*'s optimizer, laying that optimizer and its node knobs."""
    laid = config.model_dump(mode="json", exclude_unset=True)["optimization"]
    own = {"optimization": {"optimizer": laid["optimizer"], "nodes": laid.get("nodes", {})}}
    return RootStart(label=laid["optimizer"], config=ConfigPatch.model_validate(own))


async def run_roots(workspace: Path, names: list[str], *, rounds: int, rows: int) -> dict[str, tuple[Path, str]]:
    """Every root minted in one act, then run one after another."""
    stores, harness, start = asked_roots(workspace, names, rounds=rounds, rows=rows)
    ran = await start_roots(start, stores=stores, readout_sink=print)
    roots = {}
    for name, session, result in ran:
        out = workspace / f"arm-{name}"
        cycle = await banked(stores, session, result, harness, out)
        roots[name] = (cycle, session.campaign_id)
    return roots


async def run_controlled(workspace: Path, *, rows: int) -> None:
    rounds = 2
    _, before = await run_one(
        "potter", workspace, rounds=rounds, rows=rows, out=workspace / "foreign", knobs=Knobs(framing=False)
    )
    roots = await run_roots(workspace, list(ARMS), rounds=rounds, rows=rows)
    # A capo campaign on the roots' origin, standing in no campaign, minted after them.
    _, lone = await run_one("capo", workspace, rounds=rounds, rows=rows, out=workspace / "lone")
    subjects = [before, *(cid for _, cid in roots.values()), lone]
    stores = build_stores(default_identity(), root=Root.from_env())

    def walks(campaign_id: str) -> CampaignWalks:
        return CampaignWalks(stores.campaigns, campaign_id)

    def filed(campaign_id: str) -> frozenset[str]:
        return walks(campaign_id).read(WALKED_ANSWERS)

    bank = stores.tenant_datasets.labelled(DATASET)
    assert bank is not None, "every root ran on the labelled bank"

    def memory(campaign_id: str) -> set[str]:
        with scoped(memory=ArmOf(walks(campaign_id), ruler_version=0)):
            return {
                answer.answer
                for entry in list_populations(stores, bank)
                for answer in load_population(stores, entry, bank)
            }

    foreign_only = set().union(*(filed(c) for c in subjects)) - set().union(*(filed(c) for _, c in roots.values()))
    # Per root, the answers its memory reads that it never walked (the filings, never the distinct
    # cells memory stands: how many twins coalesce in flight is a race), and the elections that read
    # another ruler reach than its campaign's freeze plus its own lines.
    read: dict[str, Any] = {"unwalked": {}, "elections": {}, "off_freeze": {}}
    fences = [root.declaration.purpose for root in stores.campaigns.roots("h2h").held.values()]
    [frozen] = {fence.ruler_version for fence in fences if isinstance(fence, Compare)}
    assert frozen is not None, "the roots were fenced in no campaign"
    for name, (cycle, cid) in roots.items():
        seen = memory(cid)
        read["unwalked"][name] = len(seen & foreign_only | seen - filed(cid))
        hop = CycleHop(campaign_id=cid, cycle_id=cycle.name)
        held = stores.campaigns.standing_rounds(hop, moment=None).held.values()
        series = [stood.series for stood in held if stood.series is not None]
        own = RulerOwn(campaign=cid, since=frozen)
        read["elections"][name] = len(series)
        read["off_freeze"][name] = sum(s.stamp.own != own for s in series)
    ev = subject_evidence(stores, [Subject(c) for c in subjects])
    table = ev.head_to_head
    assert table is not None
    (workspace / "head_to_head.json").write_text(table.model_dump_json(indent=1), encoding="utf-8")
    print(
        f"campaign {table.guard.campaign_name}: evaluator {ev.evaluator_id}, differs_on "
        f"{[d.value for d in table.guard.differs_on]}, contrasts "
        f"{[(c.a.optimizer, c.b.optimizer, c.guard.state.value) for c in table.contrasts]}, "
        f"guard {[(r.optimizer, r.guard.state.value) for r in table.rows]}"
    )
    read |= one_family(stores, [(cycle.name, cid) for cycle, cid in roots.values()])
    # An act on a root is admitted, and takes it out (decisions.md § 0009).
    name, (cycle, cid) = next(iter(roots.items()))
    root = CycleHop(campaign_id=cid, cycle_id=cycle.name)
    await steered(stores, OpenForkDraftPayload(address=root.address, round=1, keep_rounds=True))
    after = subject_evidence(stores, [Subject(c) for c in subjects]).head_to_head
    assert after is not None
    file_read(workspace, **read, forked=next(r.guard.state for r in after.rows if r.campaign_id == cid))
    head_to_head_read(stores, [cid for _, cid in roots.values()], lone, table)


def one_family(stores: Stores, arms: list[tuple[str, str]]) -> dict[str, Any]:
    """The head-to-head the arms alone read (*arms*: each one's cycle and campaign, oldest first),
    and its contrasts where the first arm is read as its cycle, beside the rest and beside them all."""
    cids = [cid for _, cid in arms]
    cycle_subject = Subject(cids[0], arms[0][0])
    rosters = (
        [Subject(c) for c in cids],
        [cycle_subject, *map(Subject, cids[1:])],
        [cycle_subject, *map(Subject, cids)],
    )
    alone, *beside = (subject_evidence(stores, roster).head_to_head for roster in rosters)
    return {
        "arms_alone": None if alone is None else alone.model_dump(mode="json"),
        "beside_its_cycle": [
            None if table is None else [c.model_dump(mode="json") for c in table.contrasts] for table in beside
        ],
    }


def head_to_head_read(stores: Stores, roots: list[str], lone: str, beside: HeadToHead) -> None:
    """What a comparison's three roots read, beside one standing in no campaign (*beside*, read
    before the first root forked): one family per guard state, each treatment one arm over its
    replicates, the act that takes a root out, and the command they were filed as."""

    def fail(what: str) -> NoReturn:
        raise SystemExit(f"offline run: campaign {beside.guard.campaign_name} {what}")

    filed = [
        r.kind
        for _, r in stores.commands.book().lines()
        if isinstance(r.payload, MintCampaignPayload) and r.payload.roots
    ]
    if filed != [CommandKind.MINT_CAMPAIGN]:
        fail(f"was started as {filed}, never once as `mint-campaign`")
    states = {r.campaign_id: r.guard.state for r in beside.rows}
    if states[lone] is not GuardState.UNCONTROLLED or {states[c] for c in roots} != {GuardState.CONTROLLED}:
        fail(f"read its roots and the one outside it as {states}")
    # The controlled contrasts are the one family tested: an uncontrolled one and one that differs (the
    # foreign campaign's origin) claim nothing, so neither is corrected, nor carries a q (decisions.md § 0009).
    read: Counter[GuardState] = Counter(c.guard.state for c in beside.contrasts)
    for contrast in beside.contrasts:
        lift, controlled = contrast.lift, contrast.guard.state is GuardState.CONTROLLED
        family = None if lift is None else lift.family
        if lift is None or (family is not None, contrast.q_value is not None) != (controlled, controlled):
            fail(f"put a contrast reading {contrast.guard.state} in family {family} at q {contrast.q_value}")
        if family is not None and family.n_tests != read[GuardState.CONTROLLED]:
            fail(f"corrected {family.n_tests} contrasts as the controlled ones' family: {dict(read)}")
    if GuardState.UNCONTROLLED not in read:
        fail(f"read no contrast the root outside it joined: {dict(read)}")
    [capo] = [c for c in beside.contrasts if {c.a.optimizer, c.b.optimizer} == {"capo", "gepa"}]
    if capo.a.replicates != [roots[1], lone]:
        fail(f"read capo's treatment over {capo.a.replicates}, not its root and the one outside")
    print(f"campaign {beside.guard.campaign_name}: the root outside it joins capo's, contrasts {dict(read)}")
    # Only the second and third roots: the first's fork already took it out.
    for cid, act in zip(roots[1:], (ArmAct.REWIND, ArmAct.SKIP), strict=True):
        campaign = stores.campaigns.load_campaign(cid)
        assert campaign is not None
        append(stores, stores.campaigns.live_cycle(campaign.root_hop), ArmActRecord(act=act, round=1))
    after = subject_evidence(stores, [Subject(c) for c in roots]).head_to_head
    assert after is not None
    guards = {r.campaign_id: r.guard for r in after.rows}
    acted = [guards[c].state for c in roots[1:]]
    if acted != [GuardState.UNCONTROLLED, GuardState.UNCONTROLLED]:
        fail(f"read a rewound and a skipped root as {acted}")
    if (apart := guards[roots[2]].uncontrolled_on)[:1] != [GuardDifference.HUMAN_INTERVENED]:
        fail(f"read a skipped root uncontrolled on {apart}")
    print(f"campaign {beside.guard.campaign_name}: a rewind takes a root out, a skipped step reads as not controlled")


START_PREVIEW = "/drafts/{draft_id}/start-preview"


FLOAT_DP = 6


_HEX32 = re.compile(r"^[0-9a-f]{32}$")
_HEX16 = re.compile(r"^[0-9a-f]{16}$")
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
_EMBEDDED_HEX32 = re.compile(r"[0-9a-f]{32}")
_EMBEDDED_HEX16 = re.compile(r"(?<![0-9a-f])[0-9a-f]{16}(?![0-9a-f])")
_SHORT_HEX = re.compile(r"\b[0-9a-f]{6,12}\b")
# A cycle id (`mint.py::root_cycle_id_of`'s 12 hex, a fork's 8 after it), whole wherever a render
# prints it; 6 to 12 hex, so a cut is seen and refused, never passed unlabelled; bounded on both
# sides, so `cycle_final` is none. `Canon.cycle` labels it by lookup.
_CYCLE = re.compile(r"(?<![a-z0-9_])cycle_[0-9a-f]{6,12}(?:_fork_[0-9a-f]{8})?(?![a-z0-9_])")
# Any dataset's campaign (`layout.py::dataset_id_prefix`, then `__`): a root's 6 hex, an inner
# one's 12 (`spawn.py::inner_campaign_id`).
_CAMPAIGN_ID = re.compile(r"(?<![a-z0-9_.-])[a-z0-9][a-z0-9_-]*(?:\.[a-z0-9][a-z0-9_-]*)*__[0-9a-f]{6}(?:[0-9a-f]{6})?")
_SESSION_ID = re.compile(r"\bs_[0-9a-f]{8}\b")
_WIN_PATH = re.compile(r"(?:\\\\\?\\)?[A-Za-z]:[\\/][^\s'\"<>|]*")


class Canon:
    def __init__(self, ids: dict[str, str], cycles: dict[str, str]) -> None:
        self.ids = ids
        self.cycles = cycles
        # Prose names a candidate by an id prefix ("crossover 2dda4b+917e53", "parent c27b1862").
        self.short = {k[:n]: v for k, v in ids.items() for n in range(6, 13)}
        self.hashes: dict[str, str] = {}

    def s(self, v: str) -> str:
        if v in self.ids:
            return self.ids[v]
        if _HEX32.match(v) or _UUID.match(v):
            return self.whole(v)
        if _HEX16.match(v):
            return self.hash(v)
        v = _EMBEDDED_HEX32.sub(lambda m: self.ids.get(m.group(0)) or self.whole(m.group(0)), v)
        # An L4 instrument id embeds the cell estimator, which hashes this very trace.
        v = _EMBEDDED_HEX16.sub(lambda m: self.hash(m.group(0)), v)
        v = _SHORT_HEX.sub(lambda m: self.minted(m.group(0), v), v)
        v = _CAMPAIGN_ID.sub("<campaign>", v)
        v = _CYCLE.sub(lambda m: self.cycle(m.group(0), v), v)
        v = _SESSION_ID.sub("<session>", v)
        return _WIN_PATH.sub("<path>", v)

    def whole(self, v: str) -> str:  # noqa: ARG002 - `DerivedCanon.whole` reads it
        """A 32-hex or uuid value no arm key names: the trace keeps none of them apart."""
        return "<id>"

    def hash(self, v: str) -> str:
        """A 16-hex value by its order of first appearance: a content hash (a ruler over fitted δ, a
        digest) carries a platform's float noise, so the trace keeps only which hashes are one; a
        behaviour key then reads alike anywhere."""
        return self.hashes.setdefault(v, f"<hash {len(self.hashes)}>")

    def minted(self, short: str, line: str) -> str:
        """A short id's label, by the run that minted it; a decimal is a count or a tag, never an
        id, and an id the run did not mint fails the canon."""
        if (label := self.short.get(short)) is not None:
            return label
        if short.isdecimal():
            return short
        raise SystemExit(f"offline run: the canon places no minted id at {short!r} in {line!r}")

    def cycle(self, token: str, line: str) -> str:
        """A whole cycle id's label, by the campaign's cycles (`_cycle_labels`): one it holds; one it
        does not hold is another campaign's (a head-to-head's paired origin). A cut fails the canon,
        since no code prints one, as `minted` fails an id no run minted."""
        if (label := self.cycles.get(token)) is not None:
            return label
        if len(token.partition("_fork_")[0]) == len("cycle_") + 12:
            return "<other cycle>"
        raise SystemExit(f"offline run: the canon places no cycle at {token!r} in {line!r}")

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
    index = read_index(cycle)
    assert index is not None, f"{cycle.name} ran without minting its cycle"
    return index


def _cycle_labels(cycle: Path) -> dict[str, str]:
    """Each cycle of *cycle*'s campaign by its label: a root `<cycle>`, a fork by the rounds its
    line was cut at (its id hashes the clock). `Canon.cycle` reads a whole id through it. Off
    each written `index.json`, so a home whose ledgers this build cannot read still labels."""
    parents: dict[str, tuple[str | None, int | None]] = {}
    offsets: dict[str, int | None] = {}
    for minted in cycle.parent.iterdir():
        index = json.loads((minted / "index.json").read_text(encoding="utf-8"))
        parents[minted.name] = (sibling_cycle_id(index["parent"]), index["cut_round"])
        offsets[minted.name] = index["forked_at_offset"]
    # Forks of one parent at one round (steers off its origin) apart by the parent's line each was cut at.
    cuts = Counter(parents.values())

    def label(cycle_id: str) -> str:
        parent, cut = parents[cycle_id]
        if parent is None:
            return "<cycle>"
        return f"{label(parent)}/R{cut}" + (f"@{offsets[cycle_id]}" if cuts[parent, cut] > 1 else "")

    forks = {c: label(c) for c, (parent, _) in parents.items() if parent is not None}
    if len(set(forks.values())) < len(forks):
        raise SystemExit(f"offline run: two forks of one parent cut at one round: {forks}")
    return {c: forks.get(c, "<cycle>") for c in parents}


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
    "leading": "leading", "ending": "ending", "adopted": "adopted.arm", "electable": "electable",
    "deciding": One("deciding_pair", PAIR),
    "fit": Each("fit", {
        "theta": "theta", "se": "theta_se", "caveat": "theta_caveat",
        "lift": One("lift", ESTIMATE), "vs_parent": One("vs_reference", PAIR),
    }),
}  # fmt: skip
# A cell row's `cached` is which of a round's cells a launch paid and which it replayed (`ROW_SPLIT`).
ROW: Pick = {
    "position": "position", "predicted": "predicted", "ground_truth": "ground_truth",
    "fitness": "parts.fitness", "cached": "cached", "error": "error_category",
}  # fmt: skip
ROUND: Pick = {
    "round": "round",
    "election": One("election", ELECTION),
    "health": {"grade": "health.grade", "cause": "health.cause"},
    "arms": Each("arms", {
        "state": "state", "role": "role", "reason": "reason.kind",
        "eliminated": "reason.elimination.reason", "eliminated_at": "reason.elimination.context.gate",
        "locked_at": "locked_in.context.gate", "position": "position.idx",
        "expected_samples": "expected_samples", "overlay": "overlay", "params": "resolved_params",
        "failures": Each("validation_failures", "reason"), "prompts": "individual.prompts",
    }),
    "folds": Each("folds", {
        "fitness": "levels.fitness.value",
        "band": One("levels.fitness", ESTIMATE),
        "total": "total", "walked": "walked", "degraded": "degraded", "deprecated": "deprecated",
    }),
    "cells": Each("sheets.cells", Each("", ROW, by="position")),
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
    "rounds": Each("rounds", {"round": "round", "health": "health.grade"}),
}
# What the held-out passes read and how far each got, never the served answer around them
# (can-run, the control, cost).
LEVEL: Pick = {
    "round": "round", "n": "n", "fitness": One("fitness", ESTIMATE),
}  # fmt: skip
HELD_OUT: Pick = {
    "state": "state", "stop": "stop", "scored": "scored",
    "expected": "expected", "origin": One("origin", LEVEL),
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
        "adopted": "election.adopted.arm",
    }),
    "level_series": ("level_series", {
        "round": "round",
        "levels": Each("series.levels", {"theta": "theta", "se": "se", "cells": "cells", "caveat": "caveat"}),
    }),
    "run_phase": ("run_phases", {"run_phase": "state.run_phase", "stop_reason": "state.stop_reason"}),
    "llm_call": ("optimizer_calls", {
        "round": "round", "node": "node",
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


def _as_sets(o: Any) -> Any:
    # A decision lists the arms it raced in the order they ARRIVED (CAPO's `raced_against`).
    if isinstance(o, dict):
        return {k: _as_sets(v) for k, v in o.items()}
    if isinstance(o, list) and all(isinstance(v, str) for v in o):
        return sorted(o)
    return [_as_sets(v) for v in o] if isinstance(o, list) else o


def _ledger(ledger: list[dict[str, Any]], canon: Canon) -> dict[str, Any]:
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


def _inner_runs(stores: Stores) -> list[tuple[CycleHop, str, Path]]:
    """Each inner run a cycle of *stores* owns, down the one walk (`stores.py::inner_tree`), by the
    outer cycle owning it and its cell (`offline_world.py::inner_cell`), a fork's marked by its cut: a
    fork asks its round what its parent asked, so both may run one cell, each in its own tree."""
    return [
        (outer, f"{inner_cell(tree, hop)}{cut}", tree.campaigns.cycle_dir(hop))
        for outer in stores.campaigns.cycle_hops()
        for cut in [_cycle_labels(Path(stores.campaigns.cycle_dir(outer)))[outer.cycle_id].removeprefix("<cycle>")]
        for tree in [inner_tree(stores, (outer,))]
        for hop in tree.campaigns.cycle_hops()
    ]


def extract(cycle: Path, bench: BenchScore | None) -> dict[str, Any]:
    """The decisions *cycle* took, each by the trace's own name (`Pick`), canonical."""
    rounds = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((cycle / "rounds").glob("*.json"))]
    ledger = _jsonl(cycle / ".runtime" / "cycle_events.jsonl")
    ids = _id_map(ledger)
    canon = Canon(ids, _cycle_labels(cycle))
    facts = read_state(cycle, CycleState.facts)
    closes = read_state(cycle, CycleState.value).rounds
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


def digests() -> dict[str, str]:
    check_every_treatment(root := Root.from_env())
    out = {"estimator": BehaviourKeys.held().estimator}
    for name in optimizer_names(root):
        selected = select_optimizer(bench_choice(root, name), root)
        out[f"treatment:{name}"] = selected.treatment(defaults_config(root)).digest
    return out


_HEX_TOKEN = re.compile(r"(?<![0-9a-f])[0-9a-f]{6,}(?![0-9a-f])")


def cut_from_keys(hashed: Any, read: Iterable[str]) -> list[str]:
    """Each whole hex token of *hashed* cut from a value the run read off the key file (*read*): a
    key hashing one is no fixpoint, as the run under the key it writes cuts another."""
    text = hashed if isinstance(hashed, str) else json.dumps(hashed, sort_keys=True)
    return sorted({t for t in _HEX_TOKEN.findall(text) for v in read if v.startswith(t) or t.startswith(v)})  # fmt: skip


KeysVerdict = Literal["unchanged", "wrote", "refused"]


def straight_draws(name: str) -> tuple[str, ...]:
    """The legs that run *name* straight, by directory: its straight run, and where its race settles
    an arm only on another draw (`LOCKS_IN`), that draw's (`SEEDED`)."""
    return ("", SEEDED) if name in LOCKS_IN else ("",)


def draws_material(draws: Sequence[BehaviourTrace], unvouched: Mapping[str, list[str]]) -> list[Any]:
    """What a member's behaviour key hashes: each straight draw's decisions and requests, in the
    order `straight_draws` names them, then the code its straight run cannot vouch for (`unrun`). A
    path only a later draw walks is keyed by that draw's behaviour, so a move of it moves the key."""
    return [*(part for trace in draws for part in (trace.decisions, trace.requests)), unvouched]


def behaviour_keys(legs: Path) -> KeysVerdict:
    """Regenerates `optimizer_contract.py::BEHAVIOUR_KEYS_FILE` from each built-in's straight draws
    (`straight_draws`, `draws_material`) under *legs*, and the estimator from the nested L4 leg, as the build's output, naming it on a `wrote` or `unchanged` line (`gatehouse/kit.py::rewrote`); `refused`
    where a key would hash what the held keys cut (`cut_from_keys`), which it never writes: what a run
    read off the file vouches for the run under the key it writes, so one run proves it."""
    root = Root.from_env()
    builtin = {n for n in optimizer_names(root) if optimizer_directory(root, n).is_relative_to(PACKAGE_ROOT)}
    held = BehaviourKeys.held()
    read = [*held.fingerprints.values(), held.estimator, *digests().values()]
    fingerprints = {n: f for n, f in held.fingerprints.items() if n in builtin}
    if held.world != WORLD:
        fingerprints = {}
    cut: dict[str, list[str]] = {}

    def keyed(key: str, hashed: list[Any], sent: Mapping[Path, Iterable[str]]) -> str:
        texts = [(at / "requests" / n).read_text(encoding="utf-8") for at, names in sent.items() for n in names]
        if tokens := cut_from_keys([hashed, texts], read):
            cut[key] = tokens
        return stable_hash(hashed)

    for name in sorted(builtin):
        draws = {(at := legs / name / leg): BehaviourTrace.read(at) for leg in straight_draws(name)}
        material = draws_material(list(draws.values()), unrun(name, legs / name))
        fingerprints[name] = keyed(name, material, {at: trace.requests for at, trace in draws.items()})
    inner = BehaviourTrace.read(outer := legs / NESTED / L4)
    fingerprint = keyed("estimator", inner.inner_half(), {outer: inner.inner_requests})
    # `stable_hash`'s own canonical form, so the key is the hash of the file a reader opens.
    corpus = json.dumps(inner.inner_half(), sort_keys=True, separators=(",", ":"))
    (outer / ESTIMATOR_CORPUS).write_text(corpus, encoding="utf-8")
    if cut:
        for key, tokens in sorted(cut.items()):
            print(f"refused {key}: it hashes {tokens}, cut from a held key, so it is no fixpoint")
        return "refused"
    kept = BehaviourKeys(world=WORLD, fingerprints=dict(sorted(fingerprints.items())), estimator=fingerprint)
    text = json.dumps(kept.model_dump(mode="json"), indent=1) + "\n"
    old, new = ({**k.fingerprints, "estimator": k.estimator} for k in (held, kept))
    moves = [f"{n} {old.get(n)} -> {new.get(n)}" for n in sorted(old | new) if old.get(n) != new.get(n)]
    verdict: KeysVerdict = "wrote" if replace_changed(BEHAVIOUR_KEYS_FILE, text) else "unchanged"
    named = f" ({', '.join(moves)})" if moves else ""
    print(f"{verdict} {BEHAVIOUR_KEYS_FILE.relative_to(REPO).as_posix()}{named}")
    return verdict


_OPTIMIZERS = PACKAGE_ROOT / "application" / "optimizers"


def _toolkit(path: Path) -> bool:
    """The optimizer toolkit, which no built-in's package holds and members import (`gatehouse/layering.py::_MEMBER_FENCE`)."""
    return path.parent == _OPTIMIZERS or path.is_relative_to(_OPTIMIZERS / "variation")


def unrun(name: str, ran_in: Path) -> dict[str, list[str]]:
    """Per file declaring *name*'s members (`member_files`) and each toolkit file they import, by
    package-relative path, the code its straight run cannot vouch for: what the world ran is keyed
    by its behaviour, the rest by its AST (`_unvouched`). Raises where the run's ran-lines name none of those files,
    which would read as "nothing ran" (a trace filed by another tree, a leg that filed nothing)."""
    ran = {rel: set(at) for rel, at in json.loads((ran_in / RAN_LINES).read_text(encoding="utf-8")).items()}
    root = Root.from_env()
    roster = select_optimizer(bench_choice(root, name), root).members
    files = {path.relative_to(PACKAGE_ROOT).as_posix(): path for member in roster for path in member_files(member)}
    todo = list(files.values())
    while todo:
        for rel in imported_files(todo.pop()):
            path = PACKAGE_ROOT.parent / rel
            if _toolkit(path) and (key := path.relative_to(PACKAGE_ROOT).as_posix()) not in files:
                files[key] = path
                todo.append(path)
    if not ran.keys() & files.keys():
        raise LookupError(f"{ran_in}'s ran-lines name no file declaring {name}'s members")
    return {
        rel: _unvouched(ast.parse(path.read_text(encoding="utf-8")).body, ran.get(rel, set()), "", inside=False)
        for rel, path in sorted(files.items())
    }


_BODIES = ("body", "orelse", "finalbody", "handlers", "cases")


def _unvouched(nodes: list[Any], ran: set[int], path: str, *, inside: bool) -> list[str]:
    """Each statement's `ast.dump` (no positions: formatting and comments never key) under its
    nesting path, its bodies walked apart: every statement outside a function body, which runs at
    import whatever the run reached, and each one inside that the run never reached. A def keys
    its decorators and defaults, never its name, parameters or docstring: its body's behaviour is the trace.
    A scope's imports key as one sorted set of the names they bind (`_bound`), never their modules
    or order, so re-pointing, re-sorting or splitting an import re-keys nothing."""
    keyed: list[str] = []
    bound: set[str] = set()
    for node in nodes:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            args = node.args
            header = [*node.decorator_list, *args.defaults, *filter(None, args.kw_defaults)]
            keyed += [f"{path}def {ast.dump(e)}" for e in header]
            body = node.body[ast.get_docstring(node) is not None :]
            keyed += _unvouched(body, ran, f"{path}def/", inside=True)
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
    """Files into *out* as a straight run ends each package line a function of it ran, as PEP 669 reports
    it (once a line, then disabled, so the leg pays for each line once), by package-relative
    POSIX path, so a trace reads the same from every tree, the lines its producer's retire included. A code object that starts files its first line too: PEP 669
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
    try:
        yield
    finally:
        monitoring.set_events(monitoring.COVERAGE_ID, 0)
        for event in callbacks:
            monitoring.register_callback(monitoring.COVERAGE_ID, event, None)
        monitoring.free_tool_id(monitoring.COVERAGE_ID)
        lines = {Path(name).relative_to(PACKAGE_ROOT).as_posix(): sorted(at) for name, at in ran.items()}
        (out / RAN_LINES).write_text(json.dumps(lines), encoding="utf-8")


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


# The legs that meet what Windows does otherwise, beside the straight runs they stand on and `INTERRUPTED`'s console
# signals: a process killed with its ledger open and its lock held; and the optimizers they run.
WINDOWS_LEGS, WINDOWS_OWNERS = (GATE_LOST,), ("capo", "potter")


@dataclass(frozen=True)
class Leg:
    """One process of the offline run: the workspace it runs in, its directory there (an optimizer's straight run's,
    `""`), what it runs in that directory, and what its failure names. A fact of `tests/journeys/` reads the directory."""

    workspace: str
    dir: str
    runs: Callable[[Path], Coroutine[Any, Any, object]]
    names: str


def beside(names: Sequence[str]) -> list[Leg]:
    """The legs beside *names*' straight runs: each optimizer's pair, one replaying a dropped send, and potter's own."""

    def knobbed(name: str, at: str, why: str, **laid: Any) -> Leg:
        run = functools.partial(run_one, name, rounds=ROUNDS, rows=ROWS, knobs=Knobs(**laid))
        return Leg(name, at, run, why)

    def acted(name: str, at: str, act: Callable[..., Coroutine[Any, Any, object]], why: str, **how: Any) -> Leg:
        return Leg(name, at, functools.partial(act, rows=ROWS, **how), why)

    table = []
    warm: dict[str, Any] = {"hardness": REBASE_HARDNESS, "cell_usd": CELL_USD}
    walk = PAUSE_AFTER + 1
    for name in names:
        whole = warm | ({"skip_at": SKIP_AT} if name == SKIPS else {})
        if name == "potter":
            whole |= {"cutting": True, "priced": True, "cell_usd": PRICED_USD}
        broken = {"skip_resumed": True} if name == SKIPS else {"press": True, "pause_in_walk": walk}
        table += [
            knobbed(name, UNBROKEN, "its billed run on a warm ruler", **whole),
            knobbed(name, BROKEN, "that run acted on, paused inside a walk and resumed", **whole, **broken),
        ]
        if name in LOCKS_IN:
            table.append(knobbed(name, SEEDED, SEEDED, run_seed=1))
    if CLI_HOST in names:
        why = "a second campaign replaying a reply and a cell whose send was dropped once"
        table.append(acted(CLI_HOST, DROPPED_REPLAYED, functools.partial(run_dropped_replayed, CLI_HOST), why))
    if "potter" not in names:
        return table
    act = functools.partial(acted, "potter")
    # Its cap is lowered where a pause in the walk would fall, which a resume's reread walk would never read.
    capped = warm | {"press": True, "cap_in_walk": walk}
    metered: dict[str, Any] = {"unpriced": True, "cell_usd": CELL_USD}
    return [
        *table,
        # Only potter's L2 proposes a fork; its sixth round is the first whose fork is declined.
        act(REBASED, run_rebasing, "a line forking at every L2", rounds=6),
        act(GATE_LOST, run_gate_lost, "a first launch lost at its arms gate"),
        act(UPGRADED, functools.partial(run_upgraded, "potter"), "a home the released engine wrote, landed"),
        knobbed("potter", CAPPED, "a cap lowered under calls out", **capped, read_aside=True),
        knobbed(
            "potter", CAPPED_UNMEASURED, "that cap under cells that report no cost", **capped, unmeasured_cost=True
        ),
        knobbed("potter", CAPPED_AT_START, "a cap its start spends", cell_usd=CELL_USD, budget_usd=START_USD),
        knobbed(
            "potter", CAPPED_AS_WRITTEN, "a cap lowered as its writer replies", cell_usd=CELL_USD, cap_as_written=True
        ),
        knobbed("potter", UNPRICED, "a metered account, its final test pressed past its end", **metered, manual=True),
        act(L4_FORKED_IN_WALK, run_l4_forked, "an L4 outer paused inside a round, its fork resumed"),
        act(L4_MIXED, run_l4_mixed, "an L4 outer over two optimizers, pressed past its cells and cut"),
    ]


# One lock over a process's start and its reaping, which reads every child's end (`multiprocessing.process._cleanup`).
_REAPING = threading.Lock()
# Forked off one server that imported this module once; Windows has no fork, so each starts and imports anew.
if sys.platform == "win32":
    _LEGS = multiprocessing.get_context("spawn")
else:
    _LEGS = multiprocessing.get_context("forkserver")


def leg_process(act: Callable[[Path], None], root: Path, log: Path) -> None:
    """A leg's process: *act* in *log*'s directory on the data root *root*, all it says in *log*."""
    out = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    os.dup2(out, 1)
    os.dup2(out, 2)
    os.chdir(log.parent)
    os.environ |= leg_env(root)
    if any(os.environ[k] != NOT_A_KEY for k in PROVIDER_KEYS):
        raise SystemExit("offline run: a leg runs only under the env its parent builds")
    gc.freeze()  # as `cli/main.py::main`
    entry_root()
    act(Path.cwd())


def walked(leg: Leg, workspace: Path) -> None:
    """*leg* run whole in *workspace*, a straight run's lines filed."""
    with contextlib.nullcontext() if leg.dir else traced(workspace):
        try:
            asyncio.run(leg.runs(workspace))
        finally:
            producer_lock.retire_producer(Root.from_env().jobs_dir)


def run_bounded(what: str, act: Callable[[Path], None], *, root: Path, log: Path, wait_s: float) -> int | None:
    """`leg_process` in a process of its own: its exit code; `None` for one still up at *wait_s*, which is ended and named."""
    process = _LEGS.Process(target=leg_process, args=(act, root, log), daemon=True)
    with _REAPING:
        process.start()
    ended = connection.wait([process.sentinel], wait_s)
    with _REAPING:
        if not ended:
            process.kill()
        process.join()
    if ended:
        return process.exitcode
    print(f"{what}: FAILED (ended past {wait_s:.0f}s) -- {log}")
    return None


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--digests", action="store_true", help="print the L4 identity digests")
    ap.add_argument(
        "--into", type=Path, metavar="DIR", help="the legs' folder, emptied first; default: this tree's own"
    )
    ap.add_argument("--optimizer", action="append", help="these optimizers' legs alone (repeatable)")
    part = ap.add_mutually_exclusive_group()
    part.add_argument("--straight", action="store_true", help="each optimizer's straight run alone")
    part.add_argument(
        "--l4",
        action="store_true",
        help=f"potter's straight run and the L4 campaign over `{L4_FAMILY}/{L4_SMOKE}` nested in a copy of it, alone",
    )
    part.add_argument("--windows", action="store_true", help="the legs Windows can break alone (`WINDOWS_LEGS`)")
    return ap


def main() -> int:
    ap = parser()
    args = ap.parse_args()
    root = entry_root()
    if args.digests:
        print(json.dumps(digests(), indent=1))
        return 0
    check_every_treatment(root)
    installed = optimizer_names(home := Root.from_env())
    if strays := sorted(set(args.optimizer or ()) - set(installed)):
        ap.error(f"--optimizer {', '.join(strays)}: no such optimizer under {home.home / 'optimizers'}")
    whole = not (args.optimizer or args.straight or args.l4 or args.windows)
    names = args.optimizer or (["potter"] if args.l4 else WINDOWS_OWNERS if args.windows else installed)
    legs = [] if args.straight or args.l4 else beside(names)
    if args.windows:
        legs = [leg for leg in legs if leg.dir in WINDOWS_LEGS]
    into = Path(long_path(args.into)) if args.into else legs_home()
    if into.exists():
        rmtree_robust(into)
    t0 = time.monotonic()
    held = run_legs(
        into,
        names,
        legs,
        terminal=CLI_HOST in names and not (args.straight or args.l4),
        nested=whole or args.l4,
        controlled=whole,
    )
    print(f"legs {into}\nwall clock {time.monotonic() - t0:.0f}s")
    # The keys hash every optimizer's straight run, so only the whole run writes them.
    return int(not held or (whole and behaviour_keys(into) != "unchanged"))


def run_legs(
    into: Path, names: Sequence[str], legs: Sequence[Leg], *, terminal: bool, nested: bool, controlled: bool
) -> bool:
    """Each of *names*' straight run and *legs* laid under *into* (`<workspace>/<leg>/`), `LEGS_AT_ONCE` processes at
    once, a workspace per optimizer: a shared archive and δ ruler let one's run move another's. Whether each
    process exited 0; `tests/journeys/` judges what they filed."""
    end_children_with_this_process()
    os.environ |= child_env()
    home = Root.from_env()
    # An optimizer no package ships runs from this install's own folder, laid into each leg's data root.
    own = {n: d for n in optimizer_names(home) if not (d := optimizer_directory(home, n)).is_relative_to(PACKAGE_ROOT)}

    def ran(leg: Leg, root: Path | None = None) -> bool:
        """*leg*, on its own data root unless *root* names the one it nests in."""
        at = into / leg.workspace / leg.dir
        at.mkdir(parents=True, exist_ok=True)
        if leg.workspace in own:
            shutil.copytree(own[leg.workspace], data_root(at) / "optimizers" / leg.workspace)
        what, log = f"{leg.workspace}/{leg.dir}: {leg.names}", at / "run.log"
        act = functools.partial(walked, leg)
        code = run_bounded(what, act, root=root or data_root(at), log=log, wait_s=LEG_WAIT_S)
        if code:
            lines = log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]
            print("\n  | ".join([f"{what}: FAILED (exit {code}) -- {log}", *lines]))
        return code == 0

    def straight(name: str) -> bool:
        """Potter's run, then the L4 leg nested into a copy of its data root: two processes would land one root."""
        run = functools.partial(run_one, name, rounds=ROUNDS, rows=ROWS, knobs=PLAIN)
        if not ran(Leg(name, "", run, "its straight run")):
            return False
        if name != "potter" or not nested:
            return True
        kept, copy = data_root(into / name), data_root(into / NESTED)
        shutil.copytree(kept, copy)
        for box_key in kept.parent.glob(f"{kept.name}.*"):
            shutil.copy(box_key, copy.parent)
        return ran(Leg(NESTED, L4, functools.partial(run_l4, rows=ROWS), "the nested L4 campaign"), copy)

    def verb(at: Path, said: str, interrupts: int) -> int | None:
        """A real CLI under Ctrl+C."""
        act = functools.partial(run_terminal, said, interrupts, rows=ROWS)
        what = f"{CLI_HOST}/{at.name}: {said}"
        return run_bounded(what, act, root=data_root(at), log=at / f"{said}.log", wait_s=TERMINAL_WAIT_S)

    # Potter's chain and the table's last legs are the longest, so they start first: queued last, one holds the tail alone.
    pool = ThreadPoolExecutor(LEGS_AT_ONCE)
    try:
        ended = [pool.submit(straight, name) for name in sorted(names, key=lambda n: n != "potter")]
        if controlled:
            compared = functools.partial(run_controlled, rows=ROWS)
            ended.append(pool.submit(ran, Leg(CONTROLLED, "", compared, "the controlled comparison")))
        ended += [pool.submit(ran, leg) for leg in reversed(legs)]
        if terminal:
            ended += [pool.submit(interrupted, verb, into / CLI_HOST / leg, n) for n, leg in INTERRUPTED.items()]
        return not sum(not one.result() for one in ended)  # each waited out, so every failure is named
    finally:
        pool.shutdown(cancel_futures=True)  # a Ctrl+C starts no queued leg


if __name__ == "__main__":
    sys.exit(main())
