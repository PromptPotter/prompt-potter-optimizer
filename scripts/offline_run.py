"""The one supported OFFLINE run: a real campaign per installed optimizer on ``justlogic/d234``,
every network edge answered in-process, zero spend. What it is for, what it pins and how to read
it: ``docs/developer/offline-run.md``.

    python scripts/offline_run.py [--optimizer NAME ...]     # each leg built once into the leg store
    python scripts/offline_run.py --digests
"""

import argparse
import ast
import asyncio
import builtins
import collections.abc
import contextlib
import copy
import dataclasses
import functools
import gzip
import hashlib
import inspect
import io
import itertools
import json
import math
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
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import (
    TYPE_CHECKING,
    Annotated,
    Any,
    Literal,
    NamedTuple,
    NoReturn,
    TypeAliasType,
    Union,
    cast,
    get_args,
    get_origin,
    get_type_hints,
)

# Its own tree, never the venv's editable one nor its caller's, in this process and every process it
# starts: each child copies this environment, so its absolute path heads the PYTHONPATH they import by.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, (sys.path[0], os.environ.get("PYTHONPATH"))))
# No release check: an offline world sends nothing, and every leg's process inherits it.
os.environ["RELEASE_CHECK"] = "false"

import httpx
import yaml
from gate_upkeep import Walls
from last_green import (
    CONTROLLED_KIND,
    DERIVED,
    DERIVED_VALUES,
    FULL,
    NESTED,
    OFFLINE_RUN,
    STRAIGHT,
    TRACE,
    WALLS,
    LastGreen,
)
from leg_store import (
    BENCH_TRIGGER,
    CONTROLLED,
    L4_PIN,
    L4_SMOKE,
    ROUNDS,
    ROWS,
    EntriesAsked,
    Plan,
    Reach,
    Stored,
    at_once,
    file_keys,
    file_reach,
    needed,
    planned,
    unbuilt,
    workspace_of,
)
from metering import OFFLINE_RUN_WIDEST, RamBudget
from offline_world import (
    L2_STEER,
    LABELS,
    LLM_ONLY_NODE,
    NOT_A_KEY,
    PROVIDER_KEYS,
    RENAMING_NODE,
    WEB_SEARCH_NODE,
    WORDS,
    WORLD,
    Asked,
    Between,
    ByCallIdentity,
    FakeBackend,
    Heal,
    Router,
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
from processes import (
    LEG_STORE,
    REPO,
    clone_cache,
    end_children_with_this_process,
    exclusive,
    long_path,
    replace_changed,
)
from pydantic import BaseModel, ValidationError

from promptpotter.application import optimizers
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import campaign_roots, refused_roots
from promptpotter.application.commands import campaign_acts
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_cycle, job_act, mint_campaign
from promptpotter.application.commands.measuring import held_out
from promptpotter.application.cycle_reads import FeedFrame
from promptpotter.application.datasets.authored import (
    dataset_campaign_block,
    defaults_config,
    read_dataset_definition,
    runnable_definition,
)
from promptpotter.application.datasets.loaders import cut_identity
from promptpotter.application.embedded_run import CycleDashboardParams, answer_read, host_dispatcher, run_campaign
from promptpotter.application.embedded_run import run_roots as start_roots
from promptpotter.application.evidence.head_to_head import (
    ArmContrast,
    CampaignAnswer,
    GuardDifference,
    GuardState,
    HeadToHead,
    campaign_answer,
)
from promptpotter.application.evidence.read import subject_evidence
from promptpotter.application.host_surface import CallTool, HostSession
from promptpotter.application.initialization.mint import ConfigDriftError
from promptpotter.application.initialization.roots import bare_name, stands_in
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.landing import check_every_treatment, entry_root, land, land_at_entry
from promptpotter.application.optimizer_contract import (
    BEHAVIOUR_KEYS_FILE,
    ESTIMATOR_CORPUS_MAX_BYTES,
    NODE_MEMBERS,
    BehaviourKeys,
    llm_nodes,
)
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
from promptpotter.application.read_params import (
    PARAMS_FOR_READ,
    CampaignPipelineParams,
    FeedParams,
    ForkPreviewParams,
    ReadParams,
)
from promptpotter.application.runner.entry import run_job
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.application.scoring.formula.compiler import knob_part_ids
from promptpotter.application.served_dashboard import ServedDashboard, current_caps
from promptpotter.config.paths import PACKAGE_ROOT, install_datasets_root
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.config.settings import Settings
from promptpotter.connectors import termnorm
from promptpotter.domain.arm_reading import ScoreboardRow
from promptpotter.domain.arms import Measuring, candidate_label
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import BenchScore, BenchTrigger, ReadBench
from promptpotter.domain.campaign import Compare
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_events import WORKSPACE_SUBJECT, CommandRecord
from promptpotter.domain.command_kinds import CommandKind, Door, ReadKind
from promptpotter.domain.command_payloads import (
    ChangeRunLimitsPayload,
    CommandPayload,
    EditCampaignPayload,
    ForkCyclePayload,
    HeldOutPayload,
    LookaheadPress,
    MintCampaignPayload,
    OpenDatasetDraftPayload,
    PauseCyclePayload,
    RootPatch,
    RootsPayload,
    RootStart,
    SetSampleLookaheadPayload,
    SkipSearchpointPayload,
    StartCheckinPayload,
    SubmitArmsPayload,
    SubmittedArm,
)
from promptpotter.domain.connector import BackendUnreachableError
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
from promptpotter.domain.l4.cells import cell_key
from promptpotter.domain.layer_fold import UNBOUNDED, Layer
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.optimizer_template import OptimizerResponseModel
from promptpotter.domain.phases import RunPhase, StopReason, stop_reason_outcome
from promptpotter.domain.pipeline_manifest import prompt_key
from promptpotter.domain.pipeline_params import NodeCall, laid_chain
from promptpotter.domain.pipeline_schema import SCHEMA_RENAME_PARAM
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records import RECORDS
from promptpotter.domain.records.decision import OriginGatePass
from promptpotter.domain.records.lineage import ArmAct, CycleStart
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import RulerOwn
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.spend import Budget
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.run_scope import run_scope, scoped
from promptpotter.infrastructure.store.archive_queries import ArmOf, CampaignWalks, list_populations, load_population
from promptpotter.infrastructure.store.dataset_access import (
    DEFAULTS_FILE,
    DEFINITION_FILE,
    FAMILY_FILE,
    MATERIALIZED_PANEL_FILE,
    install_dataset,
    resolve_dataset,
)
from promptpotter.infrastructure.store.io import (
    Listening,
    await_lock,
    iter_files,
    make_workspace,
    read_yaml,
    rmtree_robust,
    write_yaml,
)
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex, read_line, round_audits
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores, inner_tree
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import ConflictError, PotterError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.identity import default_identity
from promptpotter.shared.import_walk import imported_files, package_modules

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Collection, Iterable, Iterator, Mapping, Sequence

    from promptpotter.application.session import Session
    from promptpotter.domain.stop import CycleResult
    from promptpotter.infrastructure.store.stores import Stores

DATASET = "justlogic/d234"
# The CLI's legs (interrupted, diverged, gated, replicated) ride with this optimizer's full entry,
# so what an entry holds is a function of its key, whichever optimizers a run asked for.
CLI_HOST = "capo"
# What a leg's cycles served (`served_reads`), written beside its trace by the tree that ran it.
SERVED = "served.json"
# What a leg's builder read off its live run and no stored file says (`file_read`), beside its trace:
# a `tests/journeys/` fact judges it, so a wrong reading names its rule and never kills the leg.
READ = "read.json"
# What a banked cycle's ledger billed beside what its world answered, as `banked` compared them; a
# journey judges it (`served_leg.py::a_bill_is_what_its_world_answered`), so a misbill files its leg.
BILL = "bill.json"
# Beside `BEHAVIOUR_KEYS_FILE`, which names it: the L4 leg's inner half the estimator key hashes.
ESTIMATOR_CORPUS = "estimator_corpus.json"
# Each leg files the lines it ran into its own workspace, as `ran-lines-<pid>.json`.
RAN_LINES = "ran-lines"
# The controlled comparison's roots, by the optimizer each lays: one start's, minted in one act.
ARMS = ("potter", "capo", "gepa")
RESUMED = "resumed"
DIVERGED = "diverged"
REBASED = "rebased"
GATED = "gated"
# Potter's first launch, one round past its origin under `arm_gate: review`, lost at round 1's arms gate before any press
# answers it; its cycle resumed in-process, the gate answered when it opens again.
GATE_LOST = "gate-lost"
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
# The optimizers whose adopted buys cells of its own once a round's arms are decided.
STRICT_ELECTORS = ("levi", "gepa")
# A strict elector's billed run, its cap spent as `AFTER_ARMS` is answered: round 1's arms are decided and the adopted's
# read is out, so the round closes on what was measured; the cap then lifted, the resume elects on from that close.
CAPPED_AFTER_ARMS, AFTER_ARMS = "capped-after-arms", "1:adopted:2"
# Potter's campaign on a metered account: its OpenRouter sends report tokens and no cost, as a key
# no rate prices does, beside cells billed at `CELL_USD`, so its bill is a floor.
UNPRICED = "unpriced"
# `CAPPED`'s run, its cells reporting a cost that is no measurement: the cap still stops it, on its bound.
CAPPED_UNMEASURED = "capped-unmeasured"
# `CAPPED`'s run, its cap leaving `HOLD_ROOM` cells' holds of settled room past what the cells out bill, its cells
# landing one tick apart (`--capped-lag=1`): a send the holds out refuse fits what settles, so it waits, never stops.
CAPPED_ROOM = "capped-room"
# `CAPPED_ROOM`'s twin, its cells landing `CAPPED_LAG` apart: both latencies count the same.
CAPPED_ROOM_APART = "capped-room-apart"
# `CAPPED`'s run under one `simpleqa` grader, a row the world answers CORRECT (`ByCallIdentity.grading`), captured as
# every call is: a grader's send, made while sibling cells hold, is the one node send beside cells' holds, so a
# lowered cap files its wait.
CAPPED_GRADED = "capped-graded"
# The graders `graders.yaml` ships, spelled here so a grader dropped from it under judgement drops from no leg.
SHIPPED_GRADERS = ("simpleqa", "sealqa", "evidence_retrieval", "answer_grounding")
# Every shipped grader its own part on one campaign, over every answer and trace form a grader reads apart.
EVERY_JUDGE = "every-judge"
# A `simpleqa` verdict as the fitness every decision reads (`--graded-fitness`).
GRADED_FITNESS = "graded-fitness"
# What a grader answers under `--varied-grades`: each letter, and one first-match and last-match read apart.
GRADER_REPLIES = ("A", "B", "C", "not A, so C")
# `graded-fitness-resumed`'s twin, unpaused, its grader's replies landing up to three times `GRADER_LAG` loop turns
# after their asks: a race that reads a verdict decides alike, however late each lands.
GRADED_LAGGED, GRADER_LAG = f"{GRADED_FITNESS}-lagged", 40
# A campaign whose held-out pass loses a verdict to its provider, then a second one whose same ask is answered: the
# first's pass, read again, says what it said.
GRADE_LATE = "grade-late"
# One cap met by two graders a row, the second asked on the first's reply, their replies landing in two orders. The cells
# cost next to nothing, so near the cap several rows' second asks are out at once, and this cap refuses one of them.
GRADERS_CAPPED = "graders-capped"
GRADERS_CAPPED_REVERSED = f"{GRADERS_CAPPED}-reversed"
GRADERS_CAP_USD, GRADERS_CELL_USD = 0.0575, 0.00002
# A grader whose part reads its reply by no label: every prompt showing its row words it by its value.
YES_NO = {
    "approved_rubric": "'''Does the answer say what the gold target says? Reply yes or no.\n"
    "Question: {question}\nGold target: {target}\nAnswer: {predicted_answer}'''",
    "approved": 'label_match(model("openai/gpt-oss-120b", render(approved_rubric, question=question, '
    'target=ground_truth, predicted_answer=answer), provider="groq", temperature=0.0, max_tokens=1024), "yes")',
}
STEPPED = "stepped"
CAPPED_CELLS = 2
CAPPED_LAG = 40
# Cells' holds of settled room the cap leaves past what the cells out bill: a send the holds out refuse fits what settles.
HOLD_ROOM = 1.5
# Potter's warm run pressed and paused inside a walk, then resumed: what the press bought ahead and
# no turn took stays out of the campaign's own memory across the pause.
PRESSED_RESUMED = f"{PRESSED}-{RESUMED}"
# Each optimizer's warm run with an operator's skip at this cell of its first walk past the origin,
# and its twin paused on the cell after: the resume replays the skip at the depth it was pressed.
# It sits inside every optimizer's first walk: gepa's eliminator stops its first child on its third cell.
SKIPPED = "skipped"
# A switch over members other optimizers' legs already run resumed and skipped: it runs neither.
SWITCHES = ("capo-pobb",)
SKIP_AT = 2
# Potter's warm run graded under `every_adoption`: a pass per selection its line adopted.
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
# The crossed pair's parts folding more than one series of an arm's cells, the first over its errored ones too.
ROUND_PARTS = {"answered": "1 - average(errored)", "output_share": "average(output_tokens) / average(tokens)"}
ARRIVAL = {"pobb": {"read_order": "arrival", "dispatch": "rolling", "shape": "per_round"}}
# L1's transcripts at the two values no manifest ships: the line's last two rounds read, each row shown whole.
WHOLE_TRANSCRIPTS = {"l1_generate": {"transcript_rounds": 2, "transcript_chars": "unbounded"}}
INTERRUPTED = {1: "interrupted", 2: "interrupted-twice"}
# Potter's straight campaign with invalid answers scripted by call, each on the rung that heals it:
# a re-ask, a repair, a salvaged refusal, a repair salvaged, a repair failing into a re-ask.
L4 = "l4"
# The L4 fixtures by `--l4` member: an outer potter campaign whose every cell runs an inner potter
# campaign on `DATASET`, in this world. `smoke` is the served world's (`served-values`); `pin` races its inner at the
# family's pin (`research/datasets/promptpotter-self/pin/`).
L4_FAMILY = "promptpotter-self"
# The inner benchmarks its search seats measure: two, so a round draws across them.
L4_BENCHMARKS = (DATASET, "justlogic/d234-held")
# An L4 outer paused after round 1, its diverged resume forked at run init, paused after a round and resumed.
L4_FORKED_RESUMED = f"{L4}-forked-resumed"
# Its twin paused inside round 1, an inner run of it unfinished, whose cells the fork's fresh run replays.
L4_FORKED_IN_WALK = f"{L4}-forked-in-walk"
# That outer's rounds: the fork's first round runs before its pause, the rest after.
L4_FORKED_ROUNDS = 3
# An L4 outer whose panel's inner pool draws `SEAT_PACK`, an account pack the operator removes at round 1's open arms
# gate: each seat's plan after the press refuses `optimizer_overlay`, an input the operator owes, which stops the outer.
L4_SEAT_REFUSED = f"{L4}-seat-refused"
# That outer, its panel as shipped, its seats' backend gone once round 1's arm answered one, until the next failed.
L4_SEAT_UNREACHED = f"{L4}-seat-unreached"
# The stops a run may end on where a seat measured nothing: the backend's own, else the panel gate's.
SEAT_HOLED = frozenset({StopReason.BACKEND_UNREACHABLE, StopReason.PANEL_HOLE})
# Potter's two rounds, the backend failing one arm of round 1 on every cell past its `ARM_ANSWERED`-th until the run
# ends (`run_arm_unanswered`).
ARM_UNANSWERED, ARM_ANSWERED = "arm-unanswered", 2
# Its twin under one grader and `PRESS`, two arms of round 1 failing: their walks end on errors while a later walk's
# rows are back behind them, no call left to land, so its phase asks their graders or stalls.
GRADED_UNANSWERED = "graded-unanswered"
# The stops that run may end on: the server error's own, else the panel gate's.
ARM_HOLED = frozenset({StopReason.BACKEND_HOLE, StopReason.PANEL_HOLE})
# Potter's origin and a steered fork of it on an account granted `COUPON_USD`, its dollar cap then raised past it.
COUPON_CLAMPED, COUPON_USD = "coupon-clamped", 5.0
SEAT_PACK = "quillfeather"
SEAT_PACK_TEXT = {
    "works": {},
    "snippets": [
        {
            "text": "Track every negation before you answer.",
            "suits": ["instruction"],
            "tags": [],
            "provenance": {
                "kind": "authored",
                "author": "offline run",
                "date": "2026-01-01",
                "experiment": L4_SEAT_REFUSED,
                "version": 1,
                "supersedes": None,
                "notes": None,
            },
        }
    ],
}
HEALED = "healed"
HEALS: dict[str, tuple[Heal, ...]] = {
    "L1CritiqueOutput_0": (Heal.EMPTY,),
    "L1GenerateOutput_0": (Heal.NONCOMPLIANT,),
    "L1GenerateOutput_1": (Heal.REFUSED,),
    "L1CritiqueOutput_1": (Heal.NONCOMPLIANT, Heal.REFUSED),
    "L2ContextOutput_3": (Heal.NONCOMPLIANT, Heal.NONCOMPLIANT),
}
# Potter's straight campaign with replies cut at their ceiling or stopped on a provider error: the client
# asks again and never repairs the prefix (`CUT_STOPS`); the third is a whole answer on an `error` stop.
CUT_HEALS: dict[str, tuple[Heal, ...]] = {
    "L1CritiqueOutput_0": (Heal.LENGTH,),
    "L1GenerateOutput_0": (Heal.ERROR_CUT,),
    "L1GenerateOutput_1": (Heal.ERROR,),
}
UNHEALED_LEG = "unhealed"
# Potter's one-round campaign under `arm_gate: review`, paused after its origin: its resume, a process of its own,
# banks the draft the operator keeps at round 1's gate and is killed before it acks the press; the next resume's
# round takes the banked arms (`runner/round.py::operator_arms`).
BANKED_ARMS = "banked-arms"
# Potter's one-round campaign under `arm_gate: review`, paused after its origin: its resume opens round 1's gate and
# the operator answers it with an arm of their own that EDITS a prompt field and a node's param, measured as written.
AUTHORED_ARM = "authored-arm"
AUTHORED_TEMPERATURE = 0.2
# Marked as the world marks its own, so its backend reads the arm as another prompt (`FakeBackend.decided`).
AUTHORED_TEXT = "Variant quillfeather: close every answer with the single word zephyr."
# An optimizer whose own arms never race an operator's, under the gate that leaves the operator's alone or beside its
# drafts (`run_worse_arm`), and the arms pressed a round each, by the skill the world gives each tag
# (`FakeBackend.SKILL`; the origin's is 3): one better than the origin, then one, then two, worse than it, the last two
# far enough apart that a race of theirs cuts one.
WORSE_ARM = "worse-arm"
# CAPO's race settles a field no larger than its population after one of the bench's five-cell blocks, so its floor of
# reads is that block; its population is one arm, and its race's text reads no initial arm, which none of an operator's
# is. GEPA's rows carry a yes/no grader, which its reflection reads.
WORSE_ARM_GATES: dict[str, tuple[str, dict[str, Any], dict[str, dict[str, Any]], dict[str, str]]] = {
    "capo": (
        "author",
        {"elimination_n_min": 5},
        {"paired_t": {"beaten_on": "outscored_p(fitness, over=rival)"}, "survival": {"size": 1}},
        {},
    ),
    "gepa": ("review", {}, {}, YES_NO),
}
WORSE_PRESSES = (("g0v1",), ("g0v0",), ("g0v0", "g2v2"))
# A home the last released engine wrote, landed by this tree (`run_upgraded`): the commit v0.9.2 tags.
UPGRADED, RELEASED = "upgraded", "906c28cbb09af9a2dafdd52112efaa02bf6130d6"
# The declared knobs an L4 authored leg presses, an arm each: an election knob, a union knob, and that union knob beside
# L3's layout, so the last two arms' seats send the same requests and whichever asks second replays them. Whatever a
# race cuts, at any epsilon: only L3's own prompt renders its layout, and L3 fires on `l2_patience` (2) stalled asks of
# L2, the first of which counts none, so on no boundary of a two-round inner run (`escalation.py::ask_l2_escalation`),
# or on a layout of L2's it refuses, which the scripted L2 never sends.
LEVER_ARMS: tuple[dict[str, dict[str, Any]], ...] = (
    {"paired_election": {"next_parent": "crowned"}},
    {"l1_generate": {"transcript_rounds": 2}},
    {"l1_generate": {"transcript_rounds": 2}, "l3_plan": {"layout": {"problem_description": ["task_context"]}}},
)
# Its twin pressing them in the other order, so the other arm's seats ask first (`test_resume.py`).
L4_LEVERS_REVERSED = f"{L4}-levers-reversed"
# Potter's straight campaign with a reply cut at its ceiling or stopped on a provider error (`CUT_HEALS`).
HEALED_CUT = "healed-cut"
# `REPLICATED`'s origin whose second replicate is refused: its noise floor scored cells and reads no band.
REPLICATED_UNREAD = "replicated-unread"
# Potter's one-round campaign whose cells each bill a web search beside their step: a send of two parts.
WEB_PRICED = "web-priced"
WEB_USD = 0.0005
# The price that campaign's definition lays on its solver, in dollars a million tokens: half of what each host the world
# lists asks (`offline_world.py::OPENROUTER_RATE`), so a cell held at a listed price holds more than its cap admits.
MAX_PRICE = {"prompt": 0.05, "completion": 0.2}
# The bodies the fork preview and a draft's start preview serve, asked and filed, nothing pressed.
SERVED_PRESSES = "served-presses"
# A finished cycle's events read asked with no cursor, then resumed on cursors.
RESUMED_TAIL = "resumed-tail"
# The offsets below the head each resumed on, and how long an ask waits for a frame a right answer would serve.
RESUMED_CURSORS = 10
TAIL_WAIT_S = 5.0
# How long a terminal leg's verb may run: a rail far past its wall (a verb ran 3 to 7 s cold), so one
# whose pause never stands fails by name instead of parking its build until the runner's kill.
TERMINAL_WAIT_S = 300.0
# How long any other leg's process may run: the same rail, past a loaded pool's longest leg (`potter/l4-pin`, 291 s).
LEG_WAIT_S = 1800.0
# Potter's campaign whose token and round caps are moved inside its rounds, and the round its last cap ends it at.
LIMITS_MOVED = "limits-moved"
MOVED_ROUNDS = 3
# Potter's warm run paused, its dataset's definition then edited to more rounds: the resume runs what it froze.
RESUMED_EDITED = "resumed-edited"
# Potter's two rounds forked off round 1's crown, its origin unmodified and edited (`run_forked_origins`).
FORKED_ORIGINS = "forked-origins"
# Potter's origin steered through the fork door, resumed past an edit of its dataset's `origin.yaml`: the resume
# refuses its root's drift, then runs on the restored definition (`run_forked_drifted`).
FORKED_DRIFTED = "forked-drifted"
# Potter's manifest laid as `potter-rows`, every row named apart from the member it runs by `ROW_RENAMES`, and row
# `gen` laying `ROWS_LAID_LAYOUT` (`lay_renamed_rows`): each row runs its member and renders the layout laid on it.
RENAMED_ROWS = "renamed-rows"
RENAMED_OPTIMIZER = "potter-rows"
ROW_RENAMES = {
    "l1_generate": "gen",
    "l1_critique": "crit",
    "l2_context": "steer",
    "l3_plan": "plan",
    "pobb": "cut",
    "adaptive_queue": "draw",
    "paired_election": "elect",
    "escalation": "ladder",
    "mating": "mate",
    "locus_crossover": "cross",
    "block_pool": "blocks_in",
    "demo_pool": "shots_in",
    "l1_score": "grade",
}
# `l1_generate`'s floor `problem_description` with `budget_state` moved first: stated whole, in the order its member
# resolves the edit to, so the layout laid is the layout read.
ROWS_LAID_LAYOUT = {
    "problem_description": [
        "budget_state",
        "rendered_prompt",
        "pipeline_param_catalogue",
        "measurand",
        "detectable_move",
        "confounds",
        "block_pool",
        "demo_pool",
        "recombination_pool",
        "plan",
        "answer_distribution",
        "critique",
        "failing_samples",
        "mutation_memory",
        "l1_failures",
        "escalation_panel",
        "sample_transcripts",
    ]
}
# The L4 fixture's outer over seats running `RENAMED_OPTIMIZER` (`run_l4_renamed_rows`): at round 1's arms gate the
# operator lays `TWICE_PLACED` on the inner row `crit`, one panel its member may place, in two of its regions, then,
# that arm refused, `ONCE_PLACED`, the same panel in one of them.
L4_RENAMED_ROWS = f"{L4}-renamed-rows"
TWICE_PLACED = {"problem_description": ["task_context"], "persona": ["task_context"]}
ONCE_PLACED = {"problem_description": ["task_context"]}
# The L4 fixture's outer over two potter and two CAPO seats (`run_l4_mixed`), CAPO's narrowed by `CAPO_SEAT`: at round
# 1's arms gate the operator files `SEVERED`, one arm dropping the ports CAPO's rewrite reads and one L1's, then, both
# refused, an arm adding `CAPO_EDIT` to CAPO's; the potter seat on `STARVED_SEED` reads failed steps past its origin.
L4_MIXED = f"{L4}-mixed"
CAPO_BENCHMARK = "justlogic-capo"
CAPO_SEAT = {
    "blocks": {"config": {"block_size": 2, "max_blocks": 2}},
    "survival": {"config": {"size": 2}},
    "capo_init": {"config": {"size": 2, "k_max": 0}},
}
SEVERED = {"capo_mutate": ("instruction",), "l1_generate": ("task_intent", "instruction")}
CAPO_EDIT = " Keep the rewrite under 80 words."
STARVED_SEED = 1
# The roots of `ARMS`, their cells reporting a cost that is no measurement from a host no listing names: the first
# started alone, the rest as one comparison into another campaign, under a ceiling of half a cell's hold past what the
# first's cells priced, so one replay no rate prices, counted at its bound, stops each (`run_roots`'s *unread*).
ARMS_UNREAD = "arms-unread"
# Plain campaigns minted apart and joined by edits (`run_joined_verdict`), the same on a dataset holding no rows out
# (`run_joined_needs_rows`), and a root started into a comparison it is not graded alike (`run_root_refused_alike`).
JOINED_VERDICT = "joined-verdict"
JOINED_NEEDS_ROWS = "joined-needs-rows"
ROOT_REFUSED_ALIKE = "root-refused-alike"
# The CLI host's one round, its first optimizer send and its first cell POST each dropped before a reply was read and
# sent again, then a second campaign replaying what the first's sends bought (`run_dropped_replayed`).
DROPPED_REPLAYED = "dropped-replayed"
# Two origin-only campaigns of potter on one dataset, each locking its own criterion: a dataset scope's log grades
# a cell under the campaign that bought it. Each is a (parts, temperature) pair, its parts laid by name over the
# config's map; the temperature keys its cells, so each buys its own.
CRITERIA = "criteria"
_KEEP_TOKENS = "keep(tokens, 0.5, median(tokens, rows=origin))"
CRITERION_DIALS = (
    {
        "fitness": "clamp(1 - label_match(predicted, ground_truth))",
        "objective": (
            f"clamp(clamp(fitness * {_KEEP_TOKENS})"
            f" + 0.2 * (clamp(1.0 * {_KEEP_TOKENS}) - clamp(fitness * {_KEEP_TOKENS})))"
        ),
    },
    0.1,
)
CRITERION_HALVED = (
    {
        "fitness": "clamp(label_match(predicted, ground_truth))",
        "objective": "clamp(clamp(fitness / 2) + 0.2 * (clamp(1.0 / 2) - clamp(fitness / 2)))",
    },
    0.2,
)
# The optimizers whose race settles an arm FOR it once the survivors are known (CAPO's `locked_in`):
# one of its two straight draws must settle one, so the catch-up a locked arm owes is walked by the real loop.
LOCKS_IN = ("capo",)
# Each of them run straight again on a second `run_seed`: CAPO's behaviour key hashes both straight
# draws (`straight_draws`, `draws_material`), and this is the draw whose race settles an arm `locked_in`.
SEEDED = "seed-1"
# Per optimizer, calls answered invalid on every send (by `requests/` name) and the mark its run
# records: L1 no candidates, an L2 fire a warning, a text node's child its parse failure.
UNHEALED: dict[str, dict[str, tuple[tuple[Heal, ...], str]]] = {
    "potter": {
        "L1GenerateOutput_0": ((Heal.NONCOMPLIANT,) * 3, PARSE_FAILURE_MALFORMED),
        # An empty answer is the provider's unless the clean re-ask reproduces it.
        "L1GenerateOutput_1": ((Heal.EMPTY, Heal.NONCOMPLIANT), PARSE_FAILURE_TOOLING),
        "L1GenerateOutput_2": ((Heal.EMPTY,) * 2, PARSE_FAILURE_MALFORMED),
        "L2ContextOutput_1": ((Heal.NONCOMPLIANT,) * 3, "layer_parse_failure"),
    },
    "capo": {
        "capo_init_164716606": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
        "capo_crossover_547430771": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
        "capo_crossover_1395829419": ((Heal.EMPTY,), PARSE_FAILURE_TOOLING),
    },
    "gepa": {
        "gepa_reflect_1270264589": ((Heal.EMPTY,), PARSE_FAILURE_TOOLING),
        "gepa_reflect_1276920231": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
    },
    "levi": {
        "levi_paradigm_shift_1980294598": ((Heal.NONCOMPLIANT,), PARSE_FAILURE_MALFORMED),
        "levi_refine_1987354733": ((Heal.EMPTY,), PARSE_FAILURE_TOOLING),
    },
}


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
    "sp_budget_origin": 14,
    "dataset_split": {"bench": 10, "demo": 10, "validation": 0, "tolerance": 0},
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
        root = Root.from_env()
        roster = select_optimizer(bench_choice(root, optimizer), root).manifest.nodes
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


def lay_renamed_rows(config: CampaignConfig) -> CampaignConfig:
    """Potter's manifest as it reads, laid at the data root as `RENAMED_OPTIMIZER`: every row renamed by
    `ROW_RENAMES` in `nodes`, `pipelines` and `main`, each `member:` kept, and row `gen` laying `ROWS_LAID_LAYOUT`;
    then *config*, potter's, answered on it, its node overlay re-keyed by the same map."""
    root = Root.from_env()
    authored = yaml.safe_load(manifest_file(root, optimizer_directory(root, "potter")).read_text(encoding="utf-8"))
    authored["name"] = RENAMED_OPTIMIZER
    authored["nodes"] = {ROW_RENAMES[row]: block for row, block in authored["nodes"].items()}
    authored["pipelines"] = {line: [ROW_RENAMES[row] for row in rows] for line, rows in authored["pipelines"].items()}
    authored["main"] = [f"{ROW_RENAMES[row]}.{knob}" for row, _, knob in (m.partition(".") for m in authored["main"])]
    authored["nodes"]["gen"]["config"]["layout"] = ROWS_LAID_LAYOUT
    laid = root.home / "optimizers" / RENAMED_OPTIMIZER / "pipeline.yaml"
    laid.parent.mkdir(parents=True, exist_ok=True)
    laid.write_text(yaml.safe_dump(authored, sort_keys=False, allow_unicode=True), "utf-8")
    opt = config.optimization
    nodes = {ROW_RENAMES[row]: block for row, block in opt.nodes.items()}
    renamed = opt.model_copy(update={"optimizer": RENAMED_OPTIMIZER, "nodes": nodes})
    return config.model_copy(update={"optimization": renamed})


def stated(config: CampaignConfig) -> CampaignLayer:
    """*config* as a door states it: the layer `ConfigLayers.stating` lays over `defaults.yaml`."""
    layer: CampaignLayer = CampaignLayer.model_validate(config.model_dump(mode="json", exclude_unset=True))
    return layer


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


async def forked_twice(stores: Stores, fork: CycleHop, rounds: int) -> None:
    """An operator fork off the divergence fork, then one off that: one campaign, four cycles."""
    # Each cut leaves the fork a round of its own to close under the campaign's rounds cap.
    for from_round in (rounds - 2, rounds - 1):
        asked = ForkCyclePayload(address=fork.address, round=from_round, keep_rounds=True)
        cut = await CommandDispatcher(stores).answer(fork_cycle, CommandCall(asked, door=Door.TERMINAL, here=True))
        (launch,) = cut.result.launches
        session, result = await run_job(launch.job_id, stores, job_act(), readout_sink=print)
        index = stores.campaigns.load(session.hop, moment=None)
        ended = (
            stop_reason_outcome(result.end.reason).exit_code or index is None or index.parent_cycle_id != fork.cycle_id
        )
        fork = session.hop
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
        templates: dict[str, Asked],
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


def grader_parts(grader: str, part: str) -> list[tuple[str, str]]:
    """The two parts of a shipped *grader*, as `graders.yaml` states them, named for *part*, at the legs' reply cap."""
    shipped = yaml.safe_load((PACKAGE_ROOT / "assets/checkin/graders.yaml").read_text(encoding="utf-8"))[grader]
    asked = shipped[grader].replace(f"{grader}_rubric", f"{part}_rubric")
    return [(f"{part}_rubric", shipped[f"{grader}_rubric"]), (part, re.sub(r"max_tokens=\w+", "max_tokens=16", asked))]


class CellAt:
    """A cell named `<round>:<role>:<nth>`: the *nth* the backend answers in that round's walks of that role."""

    def __init__(self, said: str) -> None:
        at, self.role, nth = said.split(":")
        self.round, self.nth = int(at), int(nth)

    def acting(self, act: Callable[[], Awaitable[None]]) -> Callable[[], Awaitable[None]]:
        """*act*, run whole as this cell is answered, before its answer lands: a cut or a press at exactly it."""
        answered = 0

        async def at_cell() -> None:
            nonlocal answered
            measured = run_scope().measured
            if current_round() != self.round or measured is None or measured.role != self.role:
                return
            answered += 1
            if answered == self.nth:
                await act()

        return at_cell


@dataclass(frozen=True)
class Knobs:
    """A leg's script: each field its default and its line, a leg's flag spelled off it (`leg_flags`). Each lays
    itself by its target: the campaign config (`config`), the world (`world`), the acts pressed during the run
    (`acts`) and the resume's own (`resumed`); `run_one` keeps the run's order."""

    framing: bool = True
    """Off: the config's `task_framing` is off (`run_controlled`'s foreign campaign); no leg's flag."""
    pause_after: int | None = None
    """Pauses at that round's boundary, then resumes."""
    pause_in_walk: int | None = None
    """Pauses at the first cell that round measures, its walk banked, so the resume replays the walk and runs no
    proposer (`pausing_in_walk`)."""
    step: bool = False
    """Steps every act pressed in the run (`stepping`) and files the cells that landed inside each (`READ`'s
    `stepped`)."""
    bench_trigger: BenchTrigger = "at_end"
    """When the bench grades: the run's own flag, stated by `main`."""
    diverge: bool = False
    """The resume runs an edited proposer and forks on its divergence, then forks twice (`forked_twice`)."""
    crossover: str | None = None
    """The member hosting crossover, which rewrites a second field of every variant."""
    heal: bool = False
    """Scripts `HEALS`."""
    heal_cut: bool = False
    """Scripts `CUT_HEALS`."""
    unread_band: bool = False
    """Refuses each cell asked past the first replicate's (`REPLICATED_UNREAD`)."""
    unhealed: bool = False
    """Scripts the optimizer's `UNHEALED` calls, each failing every rung."""
    hardness: int = 0
    """The backend's hardness: how far a fresh arm's skill falls short."""
    press: bool = False
    """Presses `PRESS` as the first cell is answered (`pressing`)."""
    read_aside: bool = False
    """Files the served dollar cap and the money book's line count as round 1's first cell is answered
    (`reading_aside`, `READ`'s `aside`)."""
    arrival: bool = False
    """Lays `ARRIVAL`."""
    charged: bool = False
    """Answers one in `CHARGED` of the origin's rows as a refused setting of the call, an error its bar is charged."""
    skip_at: int | None = None
    """Skips the arm walking at that cell of the first walk past the origin (`skipping`)."""
    skip_resumed: bool = False
    """With *skip_at*, pauses on the cell after and resumes."""
    origin_replicates: int | None = None
    """Re-scores the origin's round-0 rows that many times into its noise band."""
    pause_in_bench: bool = False
    """Pauses inside the bench pass (`pausing_in_bench`) and resumes."""
    refuse_in_bench: bool = False
    """The resume's backend refuses every bench cell the paused pass did not bank."""
    cell_usd: float = 0.0
    """What each cell the backend answers is billed."""
    cap_in_walk: int | None = None
    """Lowers the cap inside a walk of that round on, its cells landing *capped_lag* apart (`capping`)."""
    cap_at: CellAt | None = None
    """Lowers the cap to what the book counts and that cell's bill, so the run ends on it; then lifts it and resumes."""
    capped_lag: int = CAPPED_LAG
    """How many ticks apart a lowered cap's cells land."""
    hold_room: bool = False
    """The lowered cap leaves a cell's hold of room (`capping`)."""
    unpriced: bool = False
    """Its OpenRouter sends report no cost (`UNPRICED`)."""
    web_usd: float = 0.0
    """A web search's cost each cell bills beside its step (`WEB_PRICED`)."""
    max_price: bool = False
    """Its definition lays `MAX_PRICE` on the solver, and each of its cells is held at that price."""
    edit_definition: bool = False
    """Runs on a leg-owned install tier whose dataset definition, paused, is edited to more rounds
    (`RESUMED_EDITED`)."""
    unmeasured_cost: bool = False
    """Its cells report a cost that is no measurement on each of the backend's doors (`CAPPED_UNMEASURED`)."""
    run_seed: int | None = None
    """The config's `run_seed`."""
    renamed_rows: bool = False
    """Runs potter's config on its rows renamed (`lay_renamed_rows`), an ending with an exit code filed as its
    `READ`, untraced."""
    graded: bool = False
    """Lays one `simpleqa` grader on the world's cell model as the part `graded`, a row answered CORRECT
    (`ByCallIdentity.grading`)."""
    every_judge: bool = False
    """Lays each of `SHIPPED_GRADERS` as its own part, named by the grader (`EVERY_JUDGE`)."""
    round_parts: bool = False
    """Lays `ROUND_PARTS`, which no role part reads, so no decision does."""
    varied_grades: bool = False
    """Its shipped graders answer each of `GRADER_REPLIES`, drawn by the call (`ByCallIdentity.grader_replies`)."""
    yes_no: bool = False
    """Lays `YES_NO`, answered yes or no, which no role part reads; with *graded*, asked only where that one says so."""
    grader_lag: int = 0
    """How far apart, in loop turns, its graders' replies land: each its own draw of 0 to 3 times this."""
    graders_reversed: bool = False
    """Its graders' replies land in the other order: 3 less each one's draw."""
    cap_usd: float | None = None
    """The campaign's own dollar cap, from its start: no press, so two latencies meet one cap."""
    varied_answers: bool = False
    """A row read apart answers padded, blank or empty (`FakeBackend.read_apart`)."""
    varied_traces: bool = False
    """A row read apart answers turns, turns past the grounding pair's tail, or no trace (`FakeBackend.read_apart`)."""
    graded_fitness: bool = False
    """Its fitness is the `graded` term's verdict (`GRADED_FITNESS`)."""
    whole_transcripts: bool = False
    """Lays `WHOLE_TRANSCRIPTS` on potter's L1."""

    def __post_init__(self) -> None:
        if self.heal and self.heal_cut:
            raise SystemExit("offline run: --heal and --heal-cut script the same calls")
        if self.edit_definition and self.pause_after is None:
            raise SystemExit(
                "offline run: --edit-definition edits a paused run's definition, so it needs --pause-after"
            )
        if self.graded_fitness and not self.graded:
            raise SystemExit("offline run: --graded-fitness reads the `graded` term, so it needs --graded")

    @property
    def pauses(self) -> bool:
        """The first run pauses, and `run_one` resumes it."""
        return (
            self.pause_after is not None or self.pause_in_walk is not None or self.skip_resumed or self.pause_in_bench
        )

    @property
    def stops(self) -> StopReason | None:
        """The stop the first run ends on, which `run_one` resumes it past."""
        return StopReason.SPEND_BUDGET if self.cap_at is not None else StopReason.PAUSED if self.pauses else None

    @property
    def searches(self) -> bool:
        """Its cells bill a web search, so its graph declares the node and its definition names it."""
        return self.unmeasured_cost or bool(self.web_usd)

    @property
    def graders(self) -> dict[str, str]:
        """The shipped grader each part it lays is, by the part's name."""
        return ({"graded": "simpleqa"} if self.graded else {}) | (
            {name: name for name in SHIPPED_GRADERS} if self.every_judge else {}
        )

    def config(self, optimizer: str, rounds: int) -> CampaignConfig:
        knobs = (ARRIVAL if self.arrival else {}) | (WHOLE_TRANSCRIPTS if self.whole_transcripts else {})
        config = campaign_config(
            optimizer, rounds, bench_trigger=self.bench_trigger, crossover=self.crossover, knobs=knobs
        )
        config = lay_renamed_rows(config) if self.renamed_rows else config
        if self.cap_usd is not None:
            opt = config.optimization
            capped = opt.model_copy(update={"budget": opt.budget.model_copy(update={"usd": self.cap_usd})})
            config = config.model_copy(update={"optimization": capped})
        # A measurement banked beside the row: unless `--graded-fitness`, no role part reads a grader, so no
        # decision does.
        parts = {name: text for part, grader in self.graders.items() for name, text in grader_parts(grader, part)}
        # One role part laid: every other part of the config's map, a composite among them, stands.
        parts |= {"fitness": "clamp(graded)"} if self.graded_fitness else {}
        parts |= (ROUND_PARTS if self.round_parts else {}) | (YES_NO if self.yes_no else {})
        if self.yes_no and self.graded:
            parts["approved"] = f"0.0 if graded < 1 else {YES_NO['approved']}"
        laid = {
            "task_framing": None if self.framing else "off",
            "origin_replicates": self.origin_replicates,
            "run_seed": self.run_seed,
            "evaluator": {**config.evaluator, **parts} if parts else None,
        }
        return config.model_copy(update={k: v for k, v in laid.items() if v is not None})

    def world(self, out: Path, config: CampaignConfig, samples: list[Sample], optimizer: str) -> Harness:
        """The harness answering the run, laid with each knob the world reads."""
        harness = Harness.installed(
            out,
            text_templates(config),
            samples,
            crossing=self.crossover is not None,
            hardness=self.hardness,
            cell_usd=self.cell_usd,
        )
        for part, grader in self.graders.items():
            replies = GRADER_REPLIES if self.varied_grades else ("A",)
            harness.llm.grading(grader, ast.literal_eval(config.evaluator[f"{part}_rubric"]), replies)
        if self.yes_no:
            harness.llm.grading("approved", ast.literal_eval(YES_NO["approved_rubric"]), ("yes", "no"))

        def lag(grader: str, call: str) -> int:
            drawn = draw("lag", grader, call) % 4
            return (3 - drawn if self.graders_reversed else drawn) * self.grader_lag

        harness.llm.grader_lag = lag
        harness.backend.varied_answers = self.varied_answers
        harness.backend.varied_traces = self.varied_traces
        harness.router.llm.openrouter_reports = not self.unpriced
        harness.llm.heals = HEALS if self.heal else CUT_HEALS if self.heal_cut else {}
        harness.llm.unhealed = {k: sent for k, (sent, _) in UNHEALED[optimizer].items()} if self.unhealed else {}
        harness.backend.origin_errors = CHARGED if self.charged else 0
        harness.backend.unmeasured_cost = self.unmeasured_cost
        harness.backend.refuse_from_ask = REPLICATES if self.unread_band else None
        harness.backend.web_usd = self.web_usd
        harness.backend.searches = self.searches
        if self.cap_in_walk is not None:
            harness.backend.lag = self.capped_lag
        return harness

    def stores(self, workspace: Path) -> tuple[Stores, Path | None]:
        """The run's stores, on a leg-owned install tier where the definition is edited (that tier), lays a price, or
        names the search its graph serves: a served node the definition does not name leaves the chain."""
        tier = owned_install_tier(workspace) if self.edit_definition or self.searches or self.max_price else None
        if tier is not None and (self.searches or self.max_price):
            family = tier / DATASET.split("/")[0] / FAMILY_FILE
            held = read_yaml(family)
            nodes = held["pipeline"]["nodes"]
            nodes["llm_only"]["config"] |= {"max_price": MAX_PRICE} if self.max_price else {}
            held["pipeline"]["nodes"] = ({"web_search": {}} if self.searches else {}) | nodes
            write_yaml(family, held)
        root = Root.from_env() if tier is None else replace(Root.from_env(), install_datasets_root=tier)
        return build_stores(default_identity(), root=root), tier

    def acts(self, stores: Stores, harness: Harness, workspace: Path, rounds: int) -> Callable[[Path], Awaitable[None]]:
        """The acts pressed as cells are answered, laid on *harness*'s backend; what files the steps after the run."""
        acts = [
            *([pressing(stores)] if self.press else []),
            *([reading_aside(stores, workspace)] if self.read_aside else []),
            *([pausing_in_walk(stores, self.pause_in_walk)] if self.pause_in_walk is not None else []),
            *([skipping(stores, self.skip_at, then_pause=self.skip_resumed)] if self.skip_at is not None else []),
            *([pausing_in_bench(stores, rounds)] if self.pause_in_bench else []),
            *([self.cap_at.acting(spending(stores, self.cell_usd))] if self.cap_at is not None else []),
            *(
                [
                    capping(
                        stores,
                        harness.backend,
                        workspace,
                        self.cap_in_walk,
                        hold_room=self.hold_room,
                        at_head=self.graded,
                    )
                ]
                if self.cap_in_walk is not None
                else []
            ),
        ]

        async def acting() -> None:
            for act in acts:
                await act()

        harness.backend.before_answer = acting if acts else None
        between: list[int] = []
        if self.step:
            harness.backend.between = stepping(stores, between)

        async def stepped(out: Path) -> None:
            harness.backend.before_answer = None
            if self.read_aside and "aside" not in (leg_read(workspace) if (workspace / READ).is_file() else {}):
                raise SystemExit("offline run: --read-aside never read the served cap in round 1")
            if self.max_price:
                held_at_the_laid_price(stores, searches=self.searches)
            if not self.step:
                return
            if harness.backend.acting is not None:
                await harness.backend.acting
            file_read(out, stepped=between)

        return stepped

    def resumed(
        self, harness: Harness, config: CampaignConfig, tier: Path | None, rounds: int, rows: int
    ) -> contextlib.AbstractContextManager[Any]:
        """The resume's own, laid as it starts: the definition edited, the bench refused, the proposer diverged."""
        if tier is not None:
            # The operator raises the rounds in the dataset's file; the paused campaign froze its own.
            definition = tier / DATASET / DEFINITION_FILE
            held = read_yaml(definition)
            held.setdefault("campaign", {}).setdefault("optimization", {}).setdefault("budget", {})["rounds"] = (
                rounds + 5
            )
            write_yaml(definition, held)
        if self.refuse_in_bench:
            # A cell the paused pass banked replays off the archive: only the rest are refused.
            said = {"detail": "Unsupported value: 'reasoning_effort' does not support 'high' here."}
            harness.backend.faults["/matches"] = [httpx.Response(400, json=said)] * rows
        return edited_proposer(config) if self.diverge else contextlib.nullcontext()

    async def forked(self, stores: Stores, paused: CycleHop, hop: CycleHop, rounds: int) -> None:
        """A diverged resume's forks: the one at its init, then twice."""
        if self.diverge:
            forked_at_init(stores, paused, hop)
            await forked_twice(stores, hop, rounds)

    def filed_its_end(self, out: Path, result: CycleResult) -> bool:
        """A renamed-rows run ending with an exit code, filed as its `READ` and left untraced."""
        if not (self.renamed_rows and stop_reason_outcome(result.end.reason).exit_code):
            return False
        file_read(out, end=result.end.reason, detail=result.end.detail)
        return True


PLAIN = Knobs()


async def run_one(
    optimizer: str, workspace: Path, *, rounds: int, rows: int, out: Path | None = None, knobs: Knobs = PLAIN
) -> tuple[Path, str]:
    """The archive is the workspace's, never *out*'s: campaigns in one process share it."""
    out = workspace if out is None else out
    config = knobs.config(optimizer, rounds)
    samples = synthetic_rows(rows)
    harness = knobs.world(out, config, samples, optimizer)
    stores, tier = knobs.stores(workspace)
    stand_in_fetch(stores, samples)
    stepped = knobs.acts(stores, harness, workspace, rounds)
    session, result = await run_campaign(
        DATASET,
        stated(config),
        stores=stores,
        readout_sink=print,
        budget=Budget(),
        step_rounds=knobs.pause_after,
        mode=RunMode(),
    )
    await stepped(out)
    if knobs.stops is not None:
        if result.end.reason != knobs.stops:
            raise SystemExit(f"offline run: {optimizer} ended {result.end.reason}, never {knobs.stops}")
        if knobs.cap_at is not None:
            await _limited(stores, Budget(usd=UNBOUNDED))
        # The resume reads its rounds off the ledger and the archive: their checkouts are gone.
        shutil.rmtree(stores.campaigns.layout(session.hop).rounds)
        paused = session.hop
        with knobs.resumed(harness, config, tier, rounds, rows):
            on_divergence = OnDivergence.FORK if knobs.diverge else OnDivergence.HALT
            session, result = await run_campaign(
                paused, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode(on_divergence=on_divergence)
            )
            await knobs.forked(stores, paused, session.hop, rounds)
    if knobs.filed_its_end(out, result):
        return Path(stores.campaigns.cycle_dir(session.hop)), session.campaign_id
    cycle = await banked(stores, session, result, harness, out, name=optimizer, bench_trigger=knobs.bench_trigger)
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")
    return cycle, session.campaign_id


def _run_hop(stores: Stores) -> CycleHop:
    (campaign,) = stores.campaigns.list_campaigns(lifecycle="all")
    return campaign.root_hop


async def _pressed(stores: Stores, payload: CommandPayload) -> None:
    """*payload* pressed at the terminal, as an operator presses it."""
    await (await host_dispatcher(stores)).dispatch(CommandCall(payload, door=Door.TERMINAL))


async def _limited(stores: Stores, budget: Budget) -> None:
    await _pressed(stores, ChangeRunLimitsPayload(address=_run_hop(stores).address, budget=budget))


def spending(stores: Stores, cell_usd: float) -> Callable[[], Awaitable[None]]:
    """The dollar cap an operator lowers to what the run's book counts and the one cell out bills (*cell_usd*)."""

    async def spend() -> None:
        # The act runs in the run's context: the book is the run's own.
        counted = require_spend_book("a spent cap").count().counted.usd_amount
        await _limited(stores, Budget(usd=counted + cell_usd))

    return spend


def _walk_banked(stores: Stores, at: int | None, from_round: int) -> bool:
    """A cell answered in a round from *from_round* on whose walk banked: a cell measured inside a
    walk, or replayed, is none."""
    if at is None or at < from_round:
        return False
    return stores.campaigns.standing_rounds(_run_hop(stores), moment=None).proposals.get(at) is not None


def _skipped(stores: Stores, hop: CycleHop) -> SkipSearchpointPayload:
    """A skip of the first arm of *hop*'s round with its walk open."""
    arms = stores.campaigns.standing_rounds(hop, moment=None).arms
    walking = next(key for (_, key), arm in arms.items() if isinstance(arm.state, Measuring))
    return SkipSearchpointPayload(address=hop.address, candidate_id=walking)


def _paused(hop: CycleHop, reason: str) -> PauseCyclePayload:
    return PauseCyclePayload(address=hop.address, reason=reason)


def stepping(stores: Stores, between: list[int]) -> Between:
    """How the world steps an act pressed in this run (`offline_world.py::_acted`): its first append
    read off the account's command log, then the one cell the world answers awaited on the run's own
    ledger, what landed counted into *between*. A run that left RUNNING first landed none."""
    commands = stores.commands.path

    def appends() -> int:
        return len(commands.read_bytes().splitlines()) if commands.is_file() else 0

    async def landed() -> None:
        hop = _run_hop(stores)
        ledger = stores.campaigns.layout(hop).ledger

        def scored() -> int:
            return sum(r.get("record_type") == "sample_scored" for r in _jsonl(ledger))

        def ended() -> bool:
            return stores.campaigns.run_state(hop).run_phase is not RunPhase.RUNNING

        before = scored()
        await Listening().until(lambda: scored() > before or ended() or None, ledger)
        between.append(scored() - before)

    return Between(appends, landed)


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
            await _pressed(stores, _skipped(stores, hop))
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
        await _pressed(stores, SetSampleLookaheadPayload(address=hop.address, **PRESS.model_dump()))

    return press


def reading_aside(stores: Stores, workspace: Path) -> Callable[[], Awaitable[None]]:
    """As round 1's first cell is answered, files what `served_dashboard.py::current_caps` serves of the dollar cap
    and the money book's line count, while the bench's set-aside is held: judged by
    `served_leg.py::served_cap_is_its_books_count`. It awaits nothing, so it never yields the loop."""
    read = False

    async def files() -> None:
        nonlocal read
        if read or current_round() != 1:
            return
        read = True
        cap = next(c for c in current_caps(stores, _run_hop(stores)).caps if c.axis == "usd")
        file_read(workspace, aside={"cap": cap.model_dump(mode="json"), "lines": len(_jsonl(stores.charges.path))})

    return files


def held_at_the_laid_price(stores: Stores, *, searches: bool) -> None:
    """Refuses a leg one of whose cells is held at another price than `MAX_PRICE`, its search's own beside it."""
    solver, search = LLM_ONLY_NODE["spend_bound"], WEB_SEARCH_NODE["spend_bound"]
    replied = solver["attempts"] * solver["max_tokens"]
    beside = search["queries"] * search["usd_per_query"] if searches else 0.0
    held = {
        (line["bound"]["tokens"], line["bound"]["usd"])
        for line in _jsonl(stores.charges.path)
        if line["record_type"] == "hold" and line["node"] == "backend_cell"
    }
    for tokens, usd in held:
        laid = ((tokens - replied) * MAX_PRICE["prompt"] + replied * MAX_PRICE["completion"]) / 1_000_000 + beside
        if not math.isclose(usd, laid):
            raise SystemExit(f"offline run: a cell of {tokens} tokens is held at ${usd}, its laid price at ${laid}")
    if not held:
        raise SystemExit("offline run: no cell was held at the laid price")


def capping(
    stores: Stores, backend: FakeBackend, workspace: Path, round_num: int, *, hold_room: bool, at_head: bool
) -> Callable[[], Awaitable[None]]:
    """The cap an operator lowers as a cell is answered of a round from *round_num* on whose walk
    banked, two or more of its cells out and every cell it launched sent (one launched and not yet
    held would be refused at its hold): to what the run's book counts, what the cells out bill and
    `CAPPED_CELLS` cells more, under what the cells out hold; where *hold_room*, `HOLD_ROOM` of the mean hold of the
    cells out more (`CAPPED_ROOM`); where *at_head*, as its walk's next row is answered with a cell after it a whole
    lag from landing, so its graders are asked while that cell holds (`CAPPED_GRADED`): a row's are asked only once every
    earlier row's cell is back."""
    asked, answered = False, Counter[int | None]()

    async def cap() -> None:
        nonlocal asked
        at = current_round()
        sent = sum(asking == at for *_, asking in backend.sent)
        out, answered[at] = sent - answered[at], answered[at] + 1
        if asked or out < 2 or not _walk_banked(stores, at, round_num):
            return
        if at_head and not (backend.at_head and max(left for (left,) in backend.out) >= backend.lag):
            return
        ledger = leg_ledger(workspace)
        if sum(r.get("record_type") == "sample_started" and r["round"] == at for r in ledger) > sent:
            return
        asked = True
        # The act runs in the run's context: the book is the run's own.
        count = require_spend_book("a lowered cap").count()
        usd = count.counted.usd_amount + (out + CAPPED_CELLS) * backend.cell_usd
        if hold_room:
            usd += HOLD_ROOM * (count.out.usd or 0.0) / out
        await _limited(stores, Budget(usd=usd))

    return cap


async def run_limits_moved(workspace: Path, *, rows: int) -> None:
    """`LIMITS_MOVED`: potter's two declared rounds, its limits moved off a second set of stores, as another process
    holds them, once a named round's first cell is answered: in round 1 the token cap, to what its book counts, which
    ends the launch; lifted, the resume has its round cap lifted in round 1 and set to `MOVED_ROUNDS` in that round, past
    the declared."""
    config = campaign_config("potter", 2, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    stores, elsewhere = (build_stores(default_identity(), root=Root.from_env()) for _ in range(2))
    stand_in_fetch(stores, samples)

    async def move(budget: Budget) -> None:
        await _pressed(elsewhere, ChangeRunLimitsPayload(address=_run_hop(stores).address, budget=budget))

    def moving(moves: dict[int, Callable[[], Budget]]) -> Callable[[], Awaitable[None]]:
        async def moved() -> None:
            if (due := moves.pop(current_round() or 0, None)) is not None:
                await move(due())

        return moved

    def counted() -> Budget:
        return Budget(tokens=require_spend_book("a moved limit").count().counted.token_amount)

    harness.backend.before_answer = moving({1: counted})
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
    )
    if result.end.reason is not StopReason.TOKEN_BUDGET:
        raise SystemExit(f"offline run: the token cap moved in round 1 ended the launch {result.end.reason}")
    await move(Budget(tokens=UNBOUNDED))
    harness.backend.before_answer = moving(
        {1: lambda: Budget(rounds=UNBOUNDED), MOVED_ROUNDS: lambda: Budget(rounds=MOVED_ROUNDS)}
    )
    session, result = await run_campaign(
        session.hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
    )
    await banked(stores, session, result, harness, workspace, name=LIMITS_MOVED, bench_trigger="at_end")


async def banked(
    stores: Stores,
    session: Session,
    result: CycleResult,
    harness: Harness,
    out: Path,
    *,
    name: str,
    bench_trigger: BenchTrigger,
    ends: StopReason | None = None,
) -> Path:
    """Checks one campaign's run, then writes its `BehaviourTrace` to *out*, whole at any end its leg *ends* on."""
    if stop_reason_outcome(result.end.reason).exit_code and result.end.reason is not ends:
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
    # Filed as it stands now (`BILL`): the held-out pass a manual launch asks below moves the ledger again.
    bill = {
        "cycle": cycle.name,
        "billed": spend.total_used_usd,
        "cells": backend.measured_usd,
        "sends": sends,
        "unmeasured": backend.unmeasured_cost,
    }
    bench, searched_cells = result.bench, backend.cells
    # An arm is minted `at_end` whatever its config says, so only an ordinary campaign waits.
    if bench_trigger == "manual" and not arm:
        # What it held before its operator asks, judged by `served_leg.py::a_manual_bench_waits_for_its_ask`.
        lines = len(_jsonl(cycle / ".runtime" / "cycle_events.jsonl"))
        filed = leg_read(out) if (out / READ).is_file() else {}
        file_read(out, **filed, manual={"bench": bench.model_dump(mode="json"), "lines": lines})
        call = CommandCall(HeldOutPayload(campaign_id=session.hop.campaign_id), door=Door.TERMINAL)
        bench = (await (await host_dispatcher(stores)).answer(held_out, call)).result
    decisions = extract(cycle, bench)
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
        "backend_cells": searched_cells,
        "bench_cells_asked_for": backend.cells - searched_cells,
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
    ).write(out, cycle)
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
    claim_campaign_id`). Two runs file one trace, and `SERVED` beside it names the campaign whose derived files (`derived_files`) the judge reads off disk at
    each comparison, a second verdict no fingerprint reads."""

    world: str
    decisions: dict[str, Any]
    requests: dict[str, str]
    inner_requests: dict[str, str] = dataclasses.field(default_factory=dict)

    @classmethod
    def read(cls, workspace: Path) -> BehaviourTrace:
        return cls(**json.loads((workspace / TRACE).read_text(encoding="utf-8")))

    def write(self, out: Path, cycle: Path) -> None:
        """The trace, and beside it what the campaign of *cycle* served (`served_reads`)."""
        out.mkdir(parents=True, exist_ok=True)
        served = {"campaign": cycle.parent.parent.name, "cycles": served_reads(cycle)}
        for name, doc in ((TRACE, dataclasses.asdict(self)), (SERVED, served)):
            dumped = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False)
            (out / name).write_text(dumped + "\n", encoding="utf-8")

    def inner_half(self) -> list[Any]:
        """What an L4 cell's number reads: its inner campaigns alone, never the outer that asked."""
        return [self.decisions["inner"], self.inner_requests]


def owned_install_tier(workspace: Path) -> Path:
    """The install tier a leg may edit: *DATASET*'s family and the defaults as the wheel ships them,
    copied into the workspace, never the checkout's."""
    family = DATASET.split("/")[0]
    tier = shutil.copytree(install_datasets_root() / family, workspace / "datasets" / family).parent
    shutil.copyfile(install_datasets_root() / DEFAULTS_FILE, tier / DEFAULTS_FILE)
    return tier


async def run_rebasing(workspace: Path, *, rounds: int, rows: int) -> None:
    """Potter resumed with `--from` under an L2 and an L3 proposing a fork at every fire (`offline_world.py::_fork`):
    one stands behind its line's tip and drops a round, one at the tip unlocks the rename, one changes nothing and is
    declined, and the line's forks spend one round budget between them."""
    # L2 fires every round, so the fork owes nothing to whether the fake replies happen to stall;
    # no arm stops short, so the ruler a rewind needs spans the rows whatever PoBB would cut.
    config = campaign_config(
        "potter", rounds, bench_trigger="manual", knobs={"escalation": EVERY_L2, "pobb": {"stops_on": "off"}}
    )
    samples = synthetic_rows(rows)
    router = Router.idle()
    llm = router.scripted(workspace / "requests", text_templates(config), samples, hardness=REBASE_HARDNESS)
    router.backend.nodes = {"llm_only": RENAMING_NODE}
    router.backend.reasons_apart = False
    install_network(router)
    # The family as the wheel ships it, its node declaring the graph's rename lever, which its wire withholds.
    tier = owned_install_tier(workspace) / DATASET.split("/")[0]
    held = read_yaml(tier / FAMILY_FILE)
    lever = RENAMING_NODE["optimizer"]
    held["pipeline"]["nodes"]["llm_only"]["optimizer"] |= {
        "param_keys": [*held["pipeline"]["nodes"]["llm_only"]["optimizer"]["param_keys"], SCHEMA_RENAME_PARAM],
        "param_types": lever["param_types"],
    }
    write_yaml(tier / FAMILY_FILE, held)
    stores = build_stores(default_identity(), root=replace(Root.from_env(), install_datasets_root=tier.parent))
    stand_in_fetch(stores, samples)
    # The first campaign banks the rows the second's ruler is fit on; the second pauses at 1.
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
    llm.rebasing = True
    session, _ = await run_campaign(
        session.hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode(from_round=1)
    )
    cycles = dict(stores.campaigns.campaign_cycles(session.campaign_id))
    forks = {hop: index for hop, index in cycles.items() if index.parent_cycle_id is not None}
    sent = [json.loads(p.read_text())["request"] for p in (workspace / "requests").glob("L1Gen*")]
    line = Path(stores.campaigns.cycle_dir(session.hop))
    decisions = extract(line, None)
    labels = _cycle_labels(line)
    # The fork count and what each fork unlocked, by the rounds its line was cut at.
    decisions["rebase"] = {
        labels[c.name]: _jsonl(c / ".runtime" / "cycle_events.jsonl")[0]["start"]["config_overrides"]
        for c in line.parent.iterdir()
        if labels[c.name] != "<cycle>"
    }
    BehaviourTrace(
        world=WORLD,
        decisions=decisions,
        requests={
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted((workspace / "requests").iterdir())
        },
    ).write(workspace, line)
    file_read(
        workspace,
        rounds=rounds,
        # Each fork's end, and the rounds the line's forks ran between them from where each was cut.
        fork_ends=[stores.campaigns.read(hop, CYCLE_FACTS, moment=None).stop_reason for hop in forks],
        rounds_spent=sum(
            1
            for hop, index in cycles.items()
            for rnd in stores.campaigns.standing_rounds(hop, moment=None).rounds
            if rnd >= (1 if index.cut_round is None else index.cut_round)
        ),
        line_end=stores.campaigns.read(session.hop, CYCLE_FACTS, moment=None).stop_reason,
        # The L1 sends L2's steer reached, and those offered the lever the node's wire withholds.
        steered=sum(L2_STEER.items() <= request.items() for request in sent),
        offered_rename=sum(SCHEMA_RENAME_PARAM in json.dumps(request) for request in sent),
        # Those shown an arm of a round a fork dropped (`optimizer_contract.py::Dropped`).
        shown_dropped=sum("(off the line)" in json.dumps(request) for request in sent),
        # The critiques shown a run's reply as its transcript, since its solver files no reasoning apart.
        shown_reply=sum("MODEL REPLY" in p.read_text() for p in (workspace / "requests").glob("L1Crit*")),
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


async def run_gated(optimizer: str, workspace: Path, *, rows: int) -> None:
    """An origin the backend refused whole halts at the gate. Resumed still refused, the resume is
    the operator's override, banked once, each cell its origin walk sends sent once; resumed once it answers,
    the origin passes on health, each lost cell re-sent once, on no fork. Broken first: the archive
    then holds no answer to replay."""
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

    read = []
    for fixed in (False, True):
        backend.down, backend.sent = True, []
        session, result = await run_campaign(
            DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
        )
        hop, lost = session.hop, {(prompt, query) for prompt, query, _ in backend.sent}
        halted = {"end": result.end.reason, "passes": passes(hop)}
        backend.down, backend.sent = not fixed, []
        session, result = await run_campaign(hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
        # Round 0's walk, before the loop opens round 1: one send of a cell is its attempts.
        attempts = Counter((p, q) for p, q, at in backend.sent if at in (None, 0))
        # The origin's every send: its lost cells, then those its walk never sent.
        origin = {prompt for prompt, _ in lost}
        resent = [(p, q) for p, q, _ in backend.sent if p in origin]
        read.append(
            {
                "halted": halted,
                "resumed": {"end": result.end.reason, "passes": passes(hop)},
                "exit_code": stop_reason_outcome(result.end.reason).exit_code,
                "forked": session.hop != hop,
                "cycles": len(dict(stores.campaigns.campaign_cycles(hop.campaign_id))),
                "sent_past_attempts": sorted(q for (_, q), n in attempts.items() if n > SEND_ATTEMPTS),
                "lost": len(lost),
                "lost_resent": len(lost & set(resent)),
                "resent": len(resent),
                "resent_once": len(set(resent)),
            }
        )
    file_read(workspace, still_refused=read[0], answering=read[1])


def reviewed_world(workspace: Path, rows: int) -> tuple[CampaignConfig, Harness, Stores]:
    """A potter campaign under `arm_gate: review` and its world, laid alike in a lost launch's process and in the leg's."""
    config = campaign_config("potter", 1, bench_trigger="at_end")
    reviewed = config.optimization.model_copy(update={"arm_gate": "review"})
    config = config.model_copy(update={"optimization": reviewed})
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    return config, harness, stores


def at_gate(last: dict[str, Any]) -> bool:
    """Whether a ledger line *last* opens the arms gate: the run's phase it declares is `gate`."""
    return bool(last["record_type"] == "run_phase" and last["state"]["run_phase"] == "gate")


def banked_answer(last: dict[str, Any]) -> bool:
    """Whether a ledger line *last* banks the operator's answer: a round proposed on arms a press submitted."""
    return bool(last["record_type"] == "round_proposed" and last["submitted"])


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
    launched = _run_hop(stores) if resumes else DATASET
    await run_campaign(
        launched,
        None if resumes else stated(config),
        stores=stores,
        readout_sink=parking,
        budget=Budget(),
        mode=RunMode(),
    )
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
    opened = asyncio.Event()
    gates: set[int] = set()
    lost_lines = len(leg_ledger(workspace))

    def gate_seen(line: str) -> None:
        # A readout line outside an append finds the last ledger line as it was: a gate counts by its line.
        print(line)
        ledger = leg_ledger_path(workspace).read_bytes().splitlines()
        if len(ledger) > lost_lines and at_gate(json.loads(ledger[-1])):
            gates.add(len(ledger))
            opened.set()

    resume = asyncio.ensure_future(
        run_campaign(hop, stores=stores, readout_sink=gate_seen, budget=Budget(), mode=RunMode())
    )
    await asyncio.wait({resume, asyncio.ensure_future(opened.wait())}, return_when=asyncio.FIRST_COMPLETED)
    if not opened.is_set():
        await resume
        raise SystemExit("offline run: the resume ended before it opened the arms gate")
    await _pressed(stores, SubmitArmsPayload(address=hop.address, keep=[0]))
    session, result = await resume
    if len(gates) != 1:
        raise SystemExit(f"offline run: the resume opened the arms gate {len(gates)} times")
    ledger = leg_ledger(workspace)
    gate_round = next(line["round"] for line in reversed(ledger[:lost_lines]) if line["record_type"] == "round_entered")
    if below := [
        line["round"]
        for line in ledger[lost_lines:]
        if line["record_type"] == "round_entered" and line["round"] < gate_round
    ]:
        raise SystemExit(f"offline run: the resume entered round {below[0]}, below the gate's round {gate_round}")
    await banked(stores, session, result, harness, workspace, name=GATE_LOST, bench_trigger="at_end")


async def run_banked_arms(workspace: Path, *, rows: int) -> None:
    """`BANKED_ARMS`: its origin closed and paused here; resumed in a process of its own (`lost_child`) to round
    1's arms gate, where the operator keeps the first draft once that launch says its ledger opened the gate; the
    launch killed as its ledger banks the answer and, once the kernel hands its token on, the cycle resumed here
    again, which opens no second gate."""
    config, harness, stores = reviewed_world(workspace, rows)
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), step_rounds=0, mode=RunMode()
    )
    if result.end.reason != StopReason.PAUSED:
        raise SystemExit(f"offline run: the origin's launch ended {result.end.reason}, never paused")
    origin = session.hop

    async def press() -> None:
        await _pressed(stores, SubmitArmsPayload(address=origin.address, keep=[0]))

    hop = await lost_child(
        workspace, banked_answer, rows=rows, harness=harness, stores=stores, resumes=True, tells=at_gate, on_told=press
    )

    def gate_shut(line: str) -> None:
        print(line)
        if at_gate(json.loads(leg_ledger_path(workspace).read_bytes().splitlines()[-1])):
            raise SystemExit("offline run: the resume opened the arms gate again, which no press answers")

    session, result = await run_campaign(hop, stores=stores, readout_sink=gate_shut, budget=Budget(), mode=RunMode())
    await banked(stores, session, result, harness, workspace, name=BANKED_ARMS, bench_trigger="at_end")


async def answer_gate(
    stores: Stores,
    workspace: Path,
    origin: CycleHop,
    *presses: list[SubmittedArm],
    before: Callable[[], Awaitable[bool]] | None = None,
    heard: Callable[[str], None] = print,
) -> tuple[Any, Any]:
    """*origin*, paused after its origin, resumed to its end: at each arms gate from round 1's the operator files the
    next of *presses*, and keeps the first draft at each gate after; the resume's session and result. *before* acts
    once the first gate opened, and says whether it left that gate open. *heard* takes each line the readout says."""
    gates: asyncio.Queue[int] = asyncio.Queue()
    seen: set[int] = set()

    def gate_seen(line: str) -> None:
        heard(line)
        ledger = leg_ledger_path(workspace).read_bytes().splitlines()
        if at_gate(json.loads(ledger[-1])) and len(ledger) not in seen:
            seen.add(len(ledger))
            gates.put_nowait(len(ledger))

    resume = asyncio.ensure_future(
        run_campaign(origin, stores=stores, readout_sink=gate_seen, budget=Budget(), mode=RunMode())
    )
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
    session, result = await run_campaign(
        dataset, stated(config), stores=stores, readout_sink=print, budget=Budget(), step_rounds=0, mode=RunMode()
    )
    if result.end.reason != StopReason.PAUSED:
        raise SystemExit(f"offline run: the origin's launch ended {result.end.reason}, never paused")
    return session.hop


async def run_authored_arm(workspace: Path, *, rows: int) -> None:
    """`AUTHORED_ARM`: its origin closed and paused here, then one resume whose round 1 opens the arms gate, where the
    operator files an arm of their own: `AUTHORED_TEXT` in `llm_only`'s instruction and its temperature laid over."""
    config, harness, stores = reviewed_world(workspace, rows)
    origin = await paused_origin(DATASET, config, stores)
    arm = SubmittedArm(
        prompt_fields={"llm_only": {"instruction": AUTHORED_TEXT}},
        pipeline_overlay={"llm_only": {"temperature": AUTHORED_TEMPERATURE}},
        changes_description="the operator's arm",
    )
    session, result = await answer_gate(stores, workspace, origin, [arm])
    await banked(stores, session, result, harness, workspace, name=AUTHORED_ARM, bench_trigger="at_end")


async def run_worse_arm(optimizer: str, workspace: Path, *, rows: int) -> None:
    """`WORSE_ARM`: *optimizer*'s origin closed and paused here, then one resume whose arms gate the operator answers
    with `WORSE_PRESSES`, a round each: an arm better than the origin, crowned, then arms worse than it, on which the
    line holds; under `author`, where they alone race, one of the last two is cut. Where its proposer drafts too, some
    round draws its parent apart from the one the operator's arms are made from, whose cells the round then buys for
    them."""
    gate, laid, knobs, parts = WORSE_ARM_GATES[optimizer]
    config = campaign_config(optimizer, len(WORSE_PRESSES), bench_trigger="at_end", knobs=knobs)
    config = config.model_copy(
        update={
            "optimization": config.optimization.model_copy(update={"arm_gate": gate, **laid}),
            "evaluator": {**config.evaluator, **parts},
        }
    )
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    if parts:
        harness.llm.grading("approved", ast.literal_eval(YES_NO["approved_rubric"]), ("yes", "no"))
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    origin = await paused_origin(DATASET, config, stores)
    presses = [
        [
            SubmittedArm(
                prompt_fields={"llm_only": {"instruction": f"Variant {tag}: close with word {at}{n}."}},
                changes_description="the operator's arm",
            )
            for n, tag in enumerate(tags)
        ]
        for at, tags in enumerate(WORSE_PRESSES)
    ]
    session, result = await answer_gate(stores, workspace, origin, *presses)
    ledger = leg_ledger(workspace)
    endings = [line["election"]["ending"] for line in ledger if line["record_type"] == "round_closed"]
    if endings != ["adopted", "crowned", *["held"] * (len(WORSE_PRESSES) - 1)]:
        raise SystemExit(f"offline run: {optimizer}'s rounds ended {endings}: a worse arm was crowned, or none stood")
    # A race that can cut nothing would leave the incumbent's standing unread beside a cut.
    reasons = [(line["state"].get("reason") or {}).get("kind") for line in ledger if line["record_type"] == "arm"]
    if gate == "author" and "eliminated" not in reasons:
        raise SystemExit(f"offline run: {optimizer}'s race cut none of the operator's arms")
    parents: defaultdict[tuple[int, bool], set[str]] = defaultdict(set)
    for line in ledger:
        if line["record_type"] == "round_proposed":
            made_from = (p for arm in line["proposals"] for p in arm["individual"]["lineage"]["parent_ids"])
            parents[line["round"], line["submitted"]].update(made_from)
    pressed = range(1, len(WORSE_PRESSES) + 1)
    if gate == "review" and not any(parents[at, True].isdisjoint(parents[at, False]) for at in pressed):
        raise SystemExit(f"offline run: {optimizer} drew every round's parent from the line's, {dict(parents)}")
    await banked(stores, session, result, harness, workspace, name=WORSE_ARM, bench_trigger="at_end")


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
stores.charges.grant(Budget(usd=5.0), afresh=True, opened_at="2026-12-01T00:00:00Z")
upload = stores.tenant_datasets.keep_upload(b"query,truth\\nq,t\\n", "csv")
source = {"recipe": "table", "upload": upload.name, "query": "query", "truth": "truth"}
own = DefinitionDocuments("kept", source, {"connector": "termnorm"}, {}, "Sort the row.", TaskDecomposition(), {})
write_own_definition(stores, own)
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


def reset_released(root: Root, account: str) -> None:
    """This tree's entry over a released home, a dry reset, then the reset. Refuses a reset unasked, a refusal or a dry
    run that wrote (the way back from a refused upgrade is the root as it stands), and a survivor moved by a byte."""

    def held() -> dict[str, str]:
        files = (path for path, _ in iter_files(root.home) if path.suffix != ".lock")
        return {path.relative_to(root.home).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in files}

    before = held()
    runs = {name for name in before if f"/{account}/campaigns/" in name and name.endswith("cycle_events.jsonl")}
    own = [f"projects/{account}/{kept}" for kept in ("money_book.jsonl", "grant.json", "user.json")]
    laid = tuple(f"projects/{account}/{kept}/" for kept in ("uploads", "datasets"))
    own += [name for name in before if name.startswith(laid) and "/." not in name]
    if not runs or len(own) < 6 or not set(own) <= set(before):
        raise SystemExit(f"offline run: the released home holds {len(runs)} runs and of its account {own}")
    try:
        land_at_entry(root, every_treatment=False)
    except PotterError as refused:
        if "land-data --reset" not in str(refused):
            raise
        print(f"the entry refused: {refused}")
    else:
        raise SystemExit("offline run: an entry landed run data of the released engine's unasked")
    if (planned := land(root, reset=True, writes=False)).refused is not None or held() != before:
        raise SystemExit(
            f"offline run: a refused entry or a dry reset wrote the root, or it refuses: {planned.refusal}"
        )
    landed = land(root, reset=True, writes=True)
    after = held()
    if landed.refused is not None or runs & set(after):
        raise SystemExit(f"offline run: the reset kept the released runs: {landed.refusal}")
    if moved := [name for name in own if after.get(name) != before[name]]:
        raise SystemExit(f"offline run: the reset moved {moved}")
    land_at_entry(root, every_treatment=False)


async def run_upgraded(optimizer: str, workspace: Path, *, rows: int) -> None:
    """`UPGRADED`: *optimizer*'s billed round and an account's user, coupon, upload and own dataset, all written by the
    released engine (`released_home`), landed and reset by this one (`reset_released`), then a campaign of its own."""
    root, account = Root.from_env(), default_identity().tenant_id
    await asyncio.to_thread(released_home, optimizer, workspace, rows=rows)
    await asyncio.to_thread(reset_released, root, account)
    book = root.projects_root / account / "money_book.jsonl"
    released_bills = book.read_bytes()
    await run_one(optimizer, workspace, rounds=1, rows=rows, knobs=Knobs(cell_usd=CELL_USD))
    if not book.read_bytes().startswith(released_bills):
        raise SystemExit("offline run: a campaign past the reset rewrote the released engine's bills")


async def run_authored_outer(
    dataset: str, config: CampaignConfig, stores: Stores, workspace: Path, *, reverse: bool
) -> tuple[Any, Any]:
    """An L4 outer paused after its origin and resumed once to round 1's arms gate, where the operator files an arm of
    their own that rewrites `l1_generate`'s `answer_format` with `AUTHORED_TEXT`; at round 2's, `LEVER_ARMS`, each on
    the origin: the outer moves on a crown alone, and round 1 crowns nothing. *reverse* (`L4_LEVERS_REVERSED`): one
    round, its gate answered with `LEVER_ARMS` last first. Its inner runs fire L2 before their second round, so the
    outer's L1 is offered `l2_context.layout`."""
    panel = stores.tenant_datasets.materialized_panel_dir(dataset) / MATERIALIZED_PANEL_FILE
    held = read_yaml(panel)
    held["inner_nodes"]["potter"]["escalation"] = {"config": {"l1_patience": 0}}
    write_yaml(panel, held)
    laid: dict[str, Any] = {"nodes": {"paired_election": {"config": {"next_parent": "crowned"}}}}
    if reverse:
        laid["budget"] = {"rounds": 1}
    origin = await paused_origin(dataset, config.overlaid(Layer("held", {"optimization": laid})), stores)
    text = SubmittedArm(
        prompt_fields={"l1_generate": {"answer_format": AUTHORED_TEXT}}, changes_description="the operator's arm"
    )
    levers = [SubmittedArm(pipeline_overlay=lever, changes_description=f"laid {lever}") for lever in LEVER_ARMS]
    return await answer_gate(stores, workspace, origin, *([levers[::-1]] if reverse else [[text], levers]))


async def run_criteria(workspace: Path, *, rows: int) -> None:
    """`CRITERIA`: `CRITERION_DIALS`' campaign and `CRITERION_HALVED`'s, each its origin only, on one dataset;
    the second files its trace in `halved/` beside the leg's."""
    config = campaign_config("potter", 0, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    for out, (parts, temperature) in ((workspace, CRITERION_DIALS), (workspace / "halved", CRITERION_HALVED)):
        evaluator = {**config.evaluator, **parts}
        locked = config.model_copy(
            update={"evaluator": evaluator, "pipeline_overlay": {"llm_only": NodeCall(temperature=temperature)}}
        )
        session, result = await run_campaign(
            DATASET,
            stated(locked),
            stores=stores,
            readout_sink=print,
            budget=Budget(),
            step_rounds=None,
            mode=RunMode(),
        )
        await banked(stores, session, result, harness, out, name=CRITERIA, bench_trigger="at_end")
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")


async def run_forked_origins(workspace: Path, *, rows: int) -> None:
    """`FORKED_ORIGINS`: potter's two rounds, steered off round 1's crown twice, its origin unmodified then
    edited, each fork its origin only."""
    config = campaign_config("potter", 2, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), step_rounds=None, mode=RunMode()
    )
    hop = session.hop
    branch = closed_round(stores, hop, 1, session.evaluator_setup.evaluator, moment=None)
    if branch is None:
        raise SystemExit("offline run: the forked line closed no round 1")
    key = branch.election.ended_on
    [(node, prompt)] = list(branch.arms[key].individual.prompts.items())[:1]
    field, text = next(iter(prompt.fields.items()))
    edited = {node: prompt.model_copy(update={"fields": {**prompt.fields, field: f"{text} Anew."}})}
    for start in (CycleStart(), CycleStart(origin_prompts=edited)):
        asked = ForkCyclePayload(
            address=hop.address, round=1, candidate_id=str(key), start=start, budget=Budget(rounds=0)
        )
        forked = await CommandDispatcher(stores).answer(fork_cycle, CommandCall(asked, door=Door.TERMINAL, here=True))
        (launch,) = forked.result.launches
        await run_job(launch.job_id, stores, job_act(), readout_sink=print)
    await banked(stores, session, result, harness, workspace, name=FORKED_ORIGINS, bench_trigger="at_end")
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")


async def run_forked_drifted(workspace: Path, *, rows: int) -> None:
    """`FORKED_DRIFTED`: potter's origin, steered through the fork door onto its own overlay, then resumed after its
    dataset's `origin.yaml` gained a sentence: the resume refuses its root's drift (on the box log), and on the
    restored definition runs whole."""
    config = campaign_config("potter", 0, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    tier = owned_install_tier(workspace)
    stores = build_stores(default_identity(), root=replace(Root.from_env(), install_datasets_root=tier))
    stand_in_fetch(stores, samples)
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
    )
    hop = session.hop
    steer = ForkCyclePayload(
        address=hop.address,
        start=CycleStart(pipeline_overlay={"llm_only": {"temperature": 0.3}}),
        budget=Budget(rounds=0),
    )
    forked = await CommandDispatcher(stores).answer(fork_cycle, CommandCall(steer, door=Door.TERMINAL, here=True))
    (launch,) = forked.result.launches
    await run_job(launch.job_id, stores, job_act(), readout_sink=print)
    steered = JobRegistry.attach(stores.jobs_dir).known(launch.job_id).hop
    if steered is None or steered == hop:
        raise SystemExit(f"offline run: the steered fork's job held {steered}, no fork of {hop}")
    origin = tier / DATASET / "origin.yaml"
    kept = origin.read_text(encoding="utf-8")
    try:
        held = read_yaml(origin)
        held["llm_only"]["persona"] = f"{held['llm_only']['persona']} Anew."
        write_yaml(origin, held)
        refused = False
        try:
            await run_campaign(steered, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
        except ConfigDriftError:
            refused = True
    finally:
        origin.write_text(kept, encoding="utf-8")
    if refused:
        try:
            await run_campaign(steered, stores=stores, readout_sink=print, budget=Budget(rounds=0), mode=RunMode())
        except Exception as exc:
            raise SystemExit(
                f"offline run: the steered fork's resume on its restored definition raised {exc!r}"
            ) from exc
    await banked(stores, session, result, harness, workspace, name=FORKED_DRIFTED, bench_trigger="at_end")
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")


async def run_coupon_clamped(workspace: Path, *, rows: int) -> None:
    """`COUPON_CLAMPED`: on an account that runs no box and holds a coupon of `COUPON_USD`, potter's origin, a fork of it
    steered onto its own overlay, each buying its own cells, then a set-limits on the fork asking twice the coupon."""
    config = campaign_config("potter", 0, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False, cell_usd=CELL_USD)
    stores = build_stores(replace(default_identity(), host=False), root=Root.from_env())
    stand_in_fetch(stores, samples)
    stores.charges.grant(Budget(usd=COUPON_USD), afresh=True, opened_at="")
    declared = Budget(usd=COUPON_USD / 2)
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=declared, mode=RunMode()
    )
    await banked(stores, session, result, harness, workspace, name=COUPON_CLAMPED, bench_trigger="at_end")
    steer = ForkCyclePayload(
        address=session.hop.address,
        start=CycleStart(pipeline_overlay={"llm_only": {"temperature": 0.3}}),
        budget=Budget(rounds=0),
    )
    forked = await CommandDispatcher(stores).answer(fork_cycle, CommandCall(steer, door=Door.TERMINAL, here=True))
    (launch,) = forked.result.launches
    await run_job(launch.job_id, stores, job_act(), readout_sink=print)
    steered = JobRegistry.attach(stores.jobs_dir).known(launch.job_id).hop
    if steered is None or steered == session.hop:
        raise SystemExit(f"offline run: the steered fork's job held {steered}, no fork of {session.hop}")
    await _pressed(stores, ChangeRunLimitsPayload(address=steered.address, budget=Budget(usd=2 * COUPON_USD)))


def mixed_panel(stores: Stores, dataset: str, benchmarks: tuple[str, ...]) -> None:
    """The fixture's panel as a source recipe would materialize it into the tenant tier, two search
    seats on each of *benchmarks*: a round's draw spreads over them, its walk interleaves them
    (`members.py::AdaptiveQueue.draw`) and the origin panel seats each, as no one-benchmark panel can."""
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
    workspace: Path, member: str, *, rows: int, gated: bool, origin_only: bool, capo_seats: bool = False
) -> tuple[str, CampaignConfig, Harness, Stores]:
    """*member*'s dataset, its knobs, its spend cap lifted and its draws seeded, and the world answering its outer and
    inner runs; the outer holds its arms gate for review where *gated*, and runs its origin alone where *origin_only*.
    Where *capo_seats*, two of its search seats run CAPO, on `CAPO_BENCHMARK`: `DATASET` as the account's own, selecting it."""
    dataset = f"{L4_FAMILY}/{member}"
    stores = build_stores(default_identity(), root=Root.from_env())
    benchmarks, templates = L4_BENCHMARKS, dict[str, Asked]()
    if capo_seats:
        shipped, benchmarks = install_datasets_root() / DATASET, (DATASET, CAPO_BENCHMARK)
        own = stores.tenant_datasets.committed_datasets_root() / CAPO_BENCHMARK
        shutil.copytree(shipped, own)
        shutil.copyfile(shipped.parent / "task.md", own / "task.md")
        held = read_yaml(shipped.parent / FAMILY_FILE)
        held["source"] |= read_yaml(shipped / DEFINITION_FILE)["source"]
        held["campaign"]["optimization"] = {"optimizer": "capo", "nodes": CAPO_SEAT}
        write_yaml(own / DEFINITION_FILE, held)
        seat = dataset_campaign_block(runnable_definition(resolve_dataset(stores.dataset_roots, benchmarks[1])))
        templates = text_templates(CampaignConfig.model_validate(seat))
    samples = synthetic_rows(rows)
    stand_in_fetch(stores, samples, benchmarks)
    mixed_panel(stores, dataset, benchmarks)
    raw = dict(dataset_campaign_block(runnable_definition(resolve_dataset(stores.dataset_roots, dataset))))
    opt = raw["optimization"]
    opt.update(budget={**opt["budget"], "usd": 1000.0}, determinism={"seed": 0})
    if gated:
        opt["arm_gate"] = "review"
    if origin_only:
        opt["budget"]["rounds"] = 0
    # A round draws all four search seats, spread by benchmark: its walk interleaves them.
    opt["nodes"]["adaptive_queue"]["config"].update(sp_budget_round=4, strata="dataset")
    config = CampaignConfig.model_validate(raw)
    harness = Harness.installed(workspace, templates | text_templates(config), samples, crossing=False)
    return dataset, config, harness, stores


async def run_l4(
    workspace: Path, member: str, *, rows: int, authored: bool = False, reverse: bool = False, replayed: bool = False
) -> None:
    """*member*'s knobs, its spend cap lifted and its draws seeded: the inner runs execute the
    optimizer code a change touches, and the outer trace reads what they measured. Where *authored*, the outer holds
    each round's arms gate and the operator answers it with arms of their own (`run_authored_outer`, and *reverse*). Where
    *replayed*, its origin alone, then a second campaign on the same dataset and config replaying its outer cells."""
    if authored and replayed:
        raise SystemExit("offline run: --authored-outer and --replayed-outer run different outers")
    dataset, config, harness, stores = l4_world(workspace, member, rows=rows, gated=authored, origin_only=replayed)
    throttled: list[str] = []
    harness.router.llm.says = throttled_once(harness.router.llm.says, throttled)
    if authored:
        session, result = await run_authored_outer(dataset, config, stores, workspace, reverse=reverse)
    else:
        session, result = await run_campaign(
            dataset, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
        )
    await banked(stores, session, result, harness, workspace, name=workspace.name, bench_trigger=config.bench_trigger)
    if replayed:
        # It bills no cell, which `banked` reads as a wrong world: its end is checked alone.
        _, again = await run_campaign(
            dataset, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
        )
        if stop_reason_outcome(again.end.reason).exit_code:
            raise SystemExit(f"offline run: the replaying L4 campaign ended {again.end.reason}")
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


async def run_l4_forked(workspace: Path, member: str, *, rows: int, pause_in_walk: int | None = None) -> None:
    """`L4_FORKED_RESUMED`: *member*'s outer paused after round 1 and resumed under an edited proposer, which forks at
    run init; the fork pauses after its first round of its own and a second call, a new session, resumes it. Its read
    files both cycles and the parent's inner tree as the fork found it. *pause_in_walk* (`L4_FORKED_IN_WALK`) pauses the
    outer inside that round instead, an inner run of it left unfinished."""
    dataset, config, harness, stores = l4_world(workspace, member, rows=rows, gated=False, origin_only=False)
    raw = config.model_dump(mode="json", exclude_unset=True)
    raw["optimization"]["budget"]["rounds"] = L4_FORKED_ROUNDS
    config = CampaignConfig.model_validate(raw)
    if pause_in_walk is not None:
        harness.router.llm.says = pausing_in_l4_round(harness.router.llm.says, stores, pause_in_walk)
    session, result = await run_campaign(
        dataset,
        stated(config),
        stores=stores,
        readout_sink=print,
        budget=Budget(),
        step_rounds=1 if pause_in_walk is None else None,
        mode=RunMode(),
    )
    if result.end.reason != StopReason.PAUSED:
        raise SystemExit(f"offline run: the L4 outer ended {result.end.reason}, never paused")
    if pause_in_walk is not None:
        inside_walk(stores, session.hop, pause_in_walk)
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
        paused_after = max(read_line(Path(stores.campaigns.cycle_dir(fork)), OWN_ROUNDS).rounds)
        session, result = await run_campaign(fork, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
    own = sorted(read_line(Path(stores.campaigns.cycle_dir(fork)), OWN_ROUNDS).rounds)
    if session.hop != fork or len(own) < 2:
        raise SystemExit(f"offline run: the fork {session.hop.cycle_id} closed {own} of its own, not two rounds")
    print(f"the fork {fork.cycle_id} closed rounds {own}, paused after {paused_after}")
    await banked(stores, session, result, harness, workspace, name=workspace.name, bench_trigger=config.bench_trigger)
    file_read(
        workspace, parent=paused.cycle_id, fork=fork.cycle_id, parent_inner=parent_inner, paused_after=paused_after
    )
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")


def renamed_inner_panel(stores: Stores, dataset: str, config: CampaignConfig) -> CampaignConfig:
    """*dataset*'s materialized panel (`mixed_panel`) run on `RENAMED_OPTIMIZER`, laid at the data root by
    `lay_renamed_rows`: its inner campaign names that manifest and potter's `inner_nodes` are re-keyed by `ROW_RENAMES`,
    no other value moved; then *config*, the outer's, with its `optimizer_narrowing` re-keyed by the same map (a name
    the map lacks, `checkin`, stays). The outer stays potter: the config `lay_renamed_rows` answers is dropped."""
    lay_renamed_rows(config)
    path = stores.tenant_datasets.materialized_panel_dir(dataset) / MATERIALIZED_PANEL_FILE
    panel = read_yaml(path)
    inner = panel.setdefault("inner_campaign", {})
    inner.setdefault("optimization", {})["optimizer"] = RENAMED_OPTIMIZER
    nodes = panel.get("inner_nodes", {}).get("potter", {})
    panel["inner_nodes"] = {RENAMED_OPTIMIZER: {ROW_RENAMES[row]: block for row, block in nodes.items()}}
    write_yaml(path, panel)
    narrowing = {ROW_RENAMES.get(node, node): held for node, held in config.optimizer_narrowing.items()}
    print(f"renamed inner panel: inner_nodes {sorted(panel['inner_nodes'][RENAMED_OPTIMIZER])}")
    print(f"renamed inner panel: optimizer_narrowing {sorted(narrowing)}")
    return config.model_copy(update={"optimizer_narrowing": narrowing})


async def run_l4_renamed_rows(workspace: Path, *, rows: int) -> None:
    """`L4_RENAMED_ROWS`: the `L4_SMOKE` outer, gated, over seats running potter's rows renamed
    (`renamed_inner_panel`), paused after its origin and resumed once: at round 1's arms gate the operator files an arm
    laying `TWICE_PLACED` on row `crit`. Each name is legal alone, so only its member's own validator refuses it. The
    refusal it met is filed (`READ`'s `refused`, null where the press was taken), and at the gate still open they file
    an arm laying `ONCE_PLACED` there."""
    member = next(name for name, row in ROW_RENAMES.items() if row == "crit")
    spec = llm_nodes()[member].layout_spec  # type: ignore[attr-defined]
    regions = [region for region in TWICE_PLACED if region in spec.regions]
    panels = {panel for placed in TWICE_PLACED.values() for panel in placed} & spec.possible
    print(f"{member}'s layout_spec: regions {regions} of {sorted(TWICE_PLACED)}, panels {sorted(panels)}")
    if len(regions) != len(TWICE_PLACED) or not panels:
        raise SystemExit(f"offline run: {member}'s layout_spec does not hold both regions and the panel")
    dataset, config, harness, stores = l4_world(workspace, L4_SMOKE, rows=rows, gated=True, origin_only=False)
    config = renamed_inner_panel(stores, dataset, config)
    origin = await paused_origin(dataset, config, stores)
    twice, once = (
        SubmittedArm(pipeline_overlay={"crit": {"layout": laid}}, changes_description="the operator's arm")
        for laid in (TWICE_PLACED, ONCE_PLACED)
    )

    async def refused() -> bool:
        said = None
        try:
            await _pressed(stores, SubmitArmsPayload(address=origin.address, arms=[twice]))
        except PotterError as refusal:
            said = str(refusal)
        file_read(workspace, refused=said)
        return said is not None

    session, result = await answer_gate(stores, workspace, origin, [once], before=refused)
    await banked(stores, session, result, harness, workspace, name=workspace.name, bench_trigger=config.bench_trigger)


async def run_l4_mixed(workspace: Path, *, rows: int) -> None:
    """`L4_MIXED`: the `L4_SMOKE` outer, gated, over potter and CAPO seats, paused after its origin and resumed once. At
    round 1's gate the operator files `SEVERED`'s arms, then the one adding `CAPO_EDIT`; at round 2's, one editing both
    optimizers, so every seat sends. As its first seat asks its optimizer the operator presses `PRESS` (only here: two
    seats landing abreast file on the one ruler in either order), and each seat holds at its first optimizer call, its
    origin's cells bought. Once all do the operator skips the arm, and its walk's first row, CAPO's on seed 0, alone
    goes on: a walk reads a skip as a cell of it lands, which cuts the rest in flight. Its `READ` names what refused
    each severed arm."""
    dataset, config, harness, stores = l4_world(
        workspace, L4_SMOKE, rows=rows, gated=True, origin_only=False, capo_seats=True
    )

    def asked_by(optimizer: str, seed: int) -> bool:
        if (asking := inner_asker()) is None:
            return False
        tree, hop = asking
        held = cycle_config(tree, tree.campaigns.campaign_cycle(hop)).config
        return (held.optimization.optimizer, held.run_seed) == (optimizer, seed)

    harness.backend.starves = lambda: bool(current_round()) and asked_by("potter", STARVED_SEED)
    origin = await paused_origin(dataset, config, stores)
    abreast = SetSampleLookaheadPayload(address=origin.address, **PRESS.model_dump())
    capo = select_optimizer(bench_choice(Root.from_env(), "capo"), Root.from_env())
    whole = base_optimizer_template(capo, "capo_mutate").instruction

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
            _acted(lambda: _pressed(stores, abreast), None)
        holding.add(asker)
        if len(holding) == PRESS.cells and not skipped.is_set():
            _acted(lambda: _pressed(stores, _skipped(stores, origin)), None)
            skipped.set()
        return released(body) if asked_by("capo", 0) else _never()

    async def released(body: dict[str, Any]) -> Any:
        await skipped.wait()
        return says(body)

    harness.router.llm.says = cutting
    edit = {"capo_mutate": {"instruction": whole + CAPO_EDIT}}
    both = {"capo_mutate": {"instruction": f"{whole} Anew."}, "l1_generate": {"answer_format": "Answer as asked."}}
    arms = [[rewriting(edit)], [rewriting(both)]]
    session, result = await answer_gate(stores, workspace, origin, *arms, before=refused)
    await banked(stores, session, result, harness, workspace, name=workspace.name, bench_trigger=config.bench_trigger)


async def broken_at_gate(
    stores: Stores, workspace: Path, origin: CycleHop, breaking: Callable[[], None]
) -> tuple[Any, Any]:
    """*origin*, paused after its origin, resumed to its end: at round 1's open arms gate, its init done, *breaking*
    breaks what a seat reads live, then the operator keeps the first draft at that gate and each after."""
    gates: asyncio.Queue[int] = asyncio.Queue()
    seen: set[int] = set()

    def gate_seen(line: str) -> None:
        print(line)
        ledger = leg_ledger_path(workspace).read_bytes().splitlines()
        if at_gate(json.loads(ledger[-1])) and len(ledger) not in seen:
            seen.add(len(ledger))
            gates.put_nowait(len(ledger))

    resume = asyncio.ensure_future(
        run_campaign(origin, stores=stores, readout_sink=gate_seen, budget=Budget(), mode=RunMode())
    )
    answered = 0
    while True:
        await asyncio.wait({resume, asyncio.ensure_future(gates.get())}, return_when=asyncio.FIRST_COMPLETED)
        if resume.done() and gates.empty():
            break
        if answered == 0:
            breaking()
        await _pressed(stores, SubmitArmsPayload(address=origin.address, keep=[0]))
        answered += 1
    if not answered:
        await resume
        raise SystemExit("offline run: the resume ended before it opened the arms gate")
    return await resume


async def run_l4_seat_refused(workspace: Path, member: str, *, rows: int) -> None:
    """`L4_SEAT_REFUSED`: *member*'s outer under `arm_gate: review`, its panel's inner pool drawing `SEAT_PACK` from
    the account, paused after its origin; resumed, the pack is removed at round 1's open arms gate and the first draft
    kept. Its `READ` names the run's end, the ending a refusal files where it stops the outer."""
    dataset, config, harness, stores = l4_world(workspace, member, rows=rows, gated=True, origin_only=False)
    panel = stores.tenant_datasets.materialized_panel_dir(dataset) / MATERIALIZED_PANEL_FILE
    held = read_yaml(panel)
    held["inner_nodes"]["potter"]["block_pool"] = {"config": {"packs": [SEAT_PACK]}}
    write_yaml(panel, held)
    pack = stores.block_packs.account_file(SEAT_PACK)
    pack.parent.mkdir(parents=True)
    pack.write_text(json.dumps(SEAT_PACK_TEXT), encoding="utf-8")
    origin = await paused_origin(dataset, config, stores)
    session, result = await broken_at_gate(stores, workspace, origin, lambda: shutil.rmtree(pack.parent))
    file_read(workspace, pack=SEAT_PACK, end=result.end.reason, detail=result.end.detail)
    await banked(
        stores,
        session,
        result,
        harness,
        workspace,
        name=workspace.name,
        bench_trigger=config.bench_trigger,
        ends=StopReason.INPUT_REFUSED,
    )


async def run_l4_seat_unreached(workspace: Path, member: str, *, rows: int) -> None:
    """`L4_SEAT_UNREACHED`: *member*'s outer under `arm_gate: review`, paused after its origin; resumed, its seats'
    backend has no address while round 1 holds one cell, so its arm's second seat finds none. Where that ends the run
    on a hole (`SEAT_HOLED`) it is resumed once, the backend answering. Its `READ` names the first end and the ledger's
    length there."""
    dataset, config, harness, stores = l4_world(workspace, member, rows=rows, gated=True, origin_only=False)
    origin = await paused_origin(dataset, config, stores)
    held = termnorm.env_block.ENDPOINTS

    def heard(line: str) -> None:
        print(line)
        cells = sum(r["record_type"] == "sample_scored" and r["round"] == 1 for r in leg_ledger(workspace))
        termnorm.env_block.ENDPOINTS = {} if cells == 1 else held

    session, result = await answer_gate(stores, workspace, origin, heard=heard)
    file_read(workspace, end=result.end.reason, detail=result.end.detail, lines=len(leg_ledger(workspace)))
    if result.end.reason in SEAT_HOLED:
        session, result = await answer_gate(stores, workspace, origin)
    await banked(stores, session, result, harness, workspace, name=workspace.name, bench_trigger=config.bench_trigger)


# The legs breaking what an L4 seat reads live, by their flag.
SEAT_LEGS = {"l4_seat_refused": run_l4_seat_refused, "l4_seat_unreached": run_l4_seat_unreached}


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
    pressed = False

    def said(body: dict[str, Any]) -> Any:
        nonlocal pressed
        if not pressed and _asker():
            hop = _run_hop(stores)
            filed = {(r["record_type"], r.get("round")) for r in _jsonl(stores.campaigns.layout(hop).ledger)}
            if ("round_entered", round_num) in filed and ("round_closed", round_num) not in filed:
                pressed = True
                _acted(lambda: _pressed(stores, _paused(hop, "offline: inside an L4 round")), None)
        return says(body)

    return said


async def run_dropped_replayed(optimizer: str, workspace: Path, *, rows: int) -> None:
    """`DROPPED_REPLAYED`: *optimizer*'s one round, its first optimizer send and its first cell POST each dropped
    once and sent again, then a second campaign on the same dataset and config replaying what the first's sends
    bought, the dropped ones' among them. Refuses a world whose scripted drops did not fire; files the world's
    optimizer send count after each campaign and its drops by kind as its `READ`, which the replay rules judge
    (`tests/journeys/served_leg.py::_dropped_replays_read_unread`)."""
    config = campaign_config(optimizer, 1, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    dropped: list[dict[str, Any]] = []
    harness.router.llm.says = dropped_once(harness.router.llm.says, dropped)
    cuts = [httpx.RemoteProtocolError("offline: the connection dropped before the reply")]
    harness.backend.faults["/matches"] = list(cuts)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
    )
    await banked(stores, session, result, harness, workspace, name=DROPPED_REPLAYED, bench_trigger="at_end")
    if len(dropped) != 1 or harness.backend.faults["/matches"]:
        unfired = len(harness.backend.faults["/matches"])
        raise SystemExit(f"offline run: {len(dropped)} optimizer sends dropped, {unfired} cell drops unfired")
    sent = len(harness.router.llm.sent)
    await run_campaign(DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
    drops = {"optimizer": len(dropped), "backend": len(cuts)}
    file_read(workspace, sends={"first": sent, "replay": len(harness.router.llm.sent)}, drops=drops)


async def run_grade_late(optimizer: str, workspace: Path, *, rows: int) -> None:
    """`GRADE_LATE`: *optimizer*'s one round under a verdict as its fitness, the first grade each held-out pass asks
    refused by its provider; then a second campaign on the same dataset and config, whose same asks are answered. The
    first's passes still count the rows they filed (`tests/journeys/served_leg.py::bench_counts_as_filed`). Refuses a
    world whose refusals did not fire or whose refused asks no later campaign asked."""
    knobs = Knobs(graded=True, graded_fitness=True)
    config = knobs.config(optimizer, 1)
    samples = synthetic_rows(rows)
    harness = knobs.world(workspace, config, samples, optimizer)
    stores, _ = knobs.stores(workspace)
    stand_in_fetch(stores, samples)
    lost: dict[object, str] = {}
    answered: set[str] = set()

    def fails(_grader: str, call: str) -> bool:
        measured = run_scope().measured
        return measured is not None and measured.role == "bench" and lost.setdefault(measured, call) == call

    def answers(_grader: str, call: str) -> bool:
        answered.add(call)
        return False

    harness.llm.grader_fails = fails
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
    )
    await banked(stores, session, result, harness, workspace, name=GRADE_LATE, bench_trigger="at_end")
    harness.llm.grader_fails = answers
    await run_campaign(DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
    if not lost or not answered >= set(lost.values()):
        raise SystemExit(f"offline run: of {len(lost)} held-out grades refused, some no later campaign asked again")


async def run_graded_unanswered(optimizer: str, workspace: Path, *, rows: int) -> None:
    """`GRADED_UNANSWERED`: `ARM_UNANSWERED`'s run graded and pressed, round 1's first two arms unanswered."""
    knobs = Knobs(graded=True, press=True)
    await run_arm_unanswered(optimizer, workspace, rows=rows, name=GRADED_UNANSWERED, knobs=knobs, arms=2)


async def run_arm_unanswered(
    optimizer: str, workspace: Path, *, rows: int, name: str = ARM_UNANSWERED, knobs: Knobs = PLAIN, arms: int = 1
) -> None:
    """`ARM_UNANSWERED`: from the `ARM_ANSWERED`-th cell each of round 1's first *arms* arms is answered, *optimizer*'s
    backend answers that arm a 500 until the run ends. An end in `ARM_HOLED` is resumed once, the backend answering.
    Its `READ` names the first end, the ledger's length there, and each row the backend failed. Refuses a world in
    which no arm past them was asked."""
    config = knobs.config(optimizer, 2)
    samples = synthetic_rows(rows)
    harness = knobs.world(workspace, config, samples, optimizer)
    stores, _ = knobs.stores(workspace)
    stand_in_fetch(stores, samples)
    knobs.acts(stores, harness, workspace, 2)
    # Round 1's prompts in the order first asked, each the rows it asked, each once in the order first asked.
    asked: dict[str, list[str]] = {}

    def fails(prompt: str, query: str) -> bool:
        if current_round() != 1:
            return False
        rows_asked = asked.setdefault(prompt, [])
        if query not in rows_asked:
            rows_asked.append(query)
        return prompt in list(asked)[:arms] and query not in rows_asked[:ARM_ANSWERED]

    harness.backend.fails = fails
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
    )
    harness.backend.fails, end = None, result.end
    if len(asked) <= arms:
        raise SystemExit(f"offline run: {name} asked {len(asked)} arms of round 1, none past the {arms} unanswered")
    lines = len(leg_ledger(workspace))
    failed = [query for rows_asked in list(asked.values())[:arms] for query in rows_asked[ARM_ANSWERED:]]
    file_read(workspace, end=end.reason, detail=end.detail, lines=lines, failed=failed)
    if end.reason in ARM_HOLED:
        session, result = await run_campaign(
            session.hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode()
        )
    await banked(stores, session, result, harness, workspace, name=name, bench_trigger="at_end")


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
    }


def _commands(stores: Stores, subject: str) -> dict[CommandKind, list[CommandPayload]]:
    """The payloads of what *subject* was commanded and applied, by kind, off the account's log."""
    book = stores.commands.book()
    out: dict[CommandKind, list[CommandPayload]] = {}
    for r in book.subject_events(subject):
        if isinstance(r, CommandRecord) and book.status(r.command_id) == "applied":
            out.setdefault(r.kind, []).append(r.payload)
    return out


def interrupted(spawn_terminal: Callable[[Path, str, int], int], workspace: Path, interrupts: int) -> None:
    """`new` under *interrupts* SIGINTs, then `resume`, each verb's exit code filed beside what it
    left (`<verb>.exit`), and the data root as `new` left it copied into `new/`, where the resume
    never writes: `tests/journeys/` reads all three."""
    workspace.mkdir()
    for verb, sent in (("new", interrupts), ("resume", 0)):
        (workspace / f"{verb}.exit").write_text(f"{spawn_terminal(workspace, verb, sent)}\n", encoding="utf-8")
        if verb == "new":
            shutil.copytree(data_root(workspace), data_root(workspace / "new"))


def asked_roots(
    workspace: Path, names: list[str], *, rounds: int, rows: int, unread: bool = False
) -> tuple[Stores, Harness, MintCampaignPayload]:
    """One start's roots on one shared declaration, each labelled by the optimizer it lays with its node knobs over
    it: its stores, its world, the start. Where *unread*, its cells report a cost that is no measurement from a host
    no listing names (`ARMS_UNREAD`)."""
    configs = {name: campaign_config(name, rounds, bench_trigger="at_end") for name in names}
    samples = synthetic_rows(rows)
    templates = {node: t for config in configs.values() for node, t in text_templates(config).items()}
    harness = Harness.installed(workspace / "arms", templates, samples, crossing=False)
    if unread:
        harness.backend.unmeasured_cost = harness.backend.unlisted_host = True
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    # What every root shares: the first's declaration less what each root lays over it.
    shared = configs[names[0]].model_dump(mode="json", exclude_unset=True)
    for knob in ("optimizer", "nodes"):
        shared["optimization"].pop(knob, None)
    start = MintCampaignPayload(
        dataset_name=DATASET,
        roots=[root_of(config) for config in configs.values()],
        into="h2h",
        campaign_config=CampaignLayer.model_validate(shared),
    )
    return stores, harness, start


def root_of(config: CampaignConfig) -> RootStart:
    """The root labelled by *config*'s optimizer, laying that optimizer and its node knobs."""
    laid = config.model_dump(mode="json", exclude_unset=True)["optimization"]
    overrides = OptimizationOverrides.model_validate({"optimizer": laid["optimizer"], "nodes": laid.get("nodes", {})})
    return RootStart(label=laid["optimizer"], patch=RootPatch(config_overrides=overrides))


async def run_roots(
    workspace: Path, names: list[str], *, rounds: int, rows: int, unread: bool = False
) -> dict[str, tuple[Path, str]]:
    """Every root minted in one act, then run one after another. Where *unread* (`ARMS_UNREAD`), the first root is
    started alone, and the rest into another campaign once it ran, under `unread_ceiling`."""
    stores, harness, start = asked_roots(workspace, names, rounds=rounds, rows=rows, unread=unread)
    if unread:
        first, *rest = start.roots
        ran = await start_roots(start.model_copy(update={"roots": [first]}), stores=stores, readout_sink=print)
        capped = Budget(usd=unread_ceiling(stores))
        apart = start.model_copy(update={"roots": rest, "into": f"{start.into}-apart", "budget": capped})
        ran += await start_roots(apart, stores=stores, readout_sink=print)
    else:
        ran = await start_roots(start, stores=stores, readout_sink=print)
    roots = {}
    for name, session, result in ran:
        out = workspace / f"arm-{name}"
        cycle = await banked(stores, session, result, harness, out, name=name, bench_trigger="at_end")
        roots[name] = (cycle, session.campaign_id)
    return roots


def unread_ceiling(stores: Stores) -> float:
    """What the cells on *stores*' book priced, and half the least hold one of them took: a ceiling a later root's
    replays of them, its replays no rate prices counted at that hold, pass at the first such replay."""
    book = _jsonl(stores.charges.path)
    cells = {
        line["hold_id"]: line
        for line in book
        if line["record_type"] == "hold" and line["resource"] in ("backend", "bench") and line["ledger"] is not None
    }
    priced: float = sum(
        line["price"]["usd"]
        for line in book
        if line["record_type"] == "bill" and line["hold_id"] in cells and line["price"]["usd"] is not None
    )
    least: float = min(hold["bound"]["usd"] for hold in cells.values())
    return priced + least / 2


async def run_refused_root(workspace: Path, *, rows: int) -> None:
    """A comparison's origins started in two acts, its second root meeting a dead backend at its mint and a third
    started into the campaign after it; the first act retried under its key before any root minted. The refused root
    reads by its label and stands nowhere."""
    stores, harness, start = asked_roots(workspace, list(ARMS), rounds=0, rows=rows)
    dispatcher, refused, ran = await host_dispatcher(stores), list[str](), []
    for taken in (start.roots[:2], start.roots[2:]):
        ask = start.model_copy(update={"roots": taken})
        # The first act retried under its key before any root minted answers the jobs it asked.
        first = taken[0] == start.roots[0]
        acts = [
            await dispatcher.answer(
                mint_campaign,
                CommandCall(ask, f"h2h-{'ask' if first else 'join'}", door=Door.HOST, here=True, slot="host"),
            )
            for _ in range(1 + first)
        ]
        answer = acts[0].result
        if any(act.result.launches != answer.launches for act in acts):
            raise SystemExit("offline run: a retried mint answered other jobs")
        async with contextlib.AsyncExitStack() as unrun:
            for launch in answer.launches:
                unrun.push_async_exit(await asyncio.to_thread(Opening.of, stores, launch.job_id))
            for root, launch in zip(taken, answer.launches, strict=True):
                if root == start.roots[1]:
                    harness.backend.faults["/pipeline"] = [httpx.ConnectError("offline: the backend is dead")] * 8
                try:
                    ran.append((root.label, *await run_job(launch.job_id, stores, job_act(), readout_sink=print)))
                except BackendUnreachableError:
                    refused.append(root.label)
                finally:
                    harness.backend.faults.clear()
    for name, session, result in ran:
        await banked(stores, session, result, harness, workspace / f"arm-{name}", name=name, bench_trigger="at_end")
    file_read(workspace, refused_roots=refused)
    assert start.into is not None
    read = [root.label for root in refused_roots(stores, [start.into])]
    # `banked` renamed each campaign, never what it is called where it stands.
    standing = set(campaign_roots(stores, start.into))
    if not refused == read == [start.roots[1].label] or standing != {root.label for root in start.roots} - set(read):
        raise SystemExit(
            f"offline run: the roots refused at their mint were {refused}, read {read}; {sorted(standing)} stand"
        )


async def run_controlled(workspace: Path, *, rounds: int, rows: int, foreign: bool) -> None:
    subjects = []
    if foreign:
        _, cid = await run_one(
            "potter", workspace, rounds=rounds, rows=rows, out=workspace / "foreign", knobs=Knobs(framing=False)
        )
        subjects.append(cid)
    roots = await run_roots(workspace, list(ARMS), rounds=rounds, rows=rows)
    subjects += [cid for _, cid in roots.values()]
    if foreign:
        # A capo campaign on the roots' origin, standing in no campaign, minted after them.
        _, lone = await run_one("capo", workspace, rounds=rounds, rows=rows, out=workspace / "lone")
        subjects.append(lone)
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
    fences = [root.declaration.purpose for root in campaign_roots(stores, "h2h").values()]
    [frozen] = {fence.ruler_version for fence in fences if isinstance(fence, Compare)}
    assert frozen is not None, "the roots were fenced in no campaign"
    for name, (cycle, cid) in roots.items():
        seen = memory(cid)
        read["unwalked"][name] = len(seen & foreign_only | seen - filed(cid))
        hop = CycleHop(campaign_id=cid, cycle_id=cycle.name)
        series = stores.campaigns.standing_rounds(hop, moment=None).series.values()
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
    if foreign:
        read |= one_family(stores, [(cycle.name, cid) for cycle, cid in roots.values()])
    # An act on a root is admitted, and takes it out (decisions.md § 0009).
    name, (cycle, cid) = next(iter(roots.items()))
    forked = await CommandDispatcher(stores).answer(
        fork_cycle,
        CommandCall(
            ForkCyclePayload(address=CycleHop(campaign_id=cid, cycle_id=cycle.name).address, round=1, keep_rounds=True),
            door=Door.TERMINAL,
            here=True,
        ),
    )
    (launch,) = forked.result.launches
    await run_job(launch.job_id, stores, job_act(), readout_sink=print)
    after = subject_evidence(stores, [Subject(c) for c in subjects]).head_to_head
    assert after is not None
    file_read(workspace, **read, forked=next(r.guard.state for r in after.rows if r.campaign_id == cid))
    if foreign:
        head_to_head_read(stores, [cid for _, cid in roots.values()], subjects[-1], table)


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
        r.kind for _, r in stores.commands.book().lines() if isinstance(r.payload, RootsPayload) and r.payload.roots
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
        stores.campaigns.act(stores.campaigns.live_cycle(campaign.root_hop), act)
    after = subject_evidence(stores, [Subject(c) for c in roots]).head_to_head
    assert after is not None
    guards = {r.campaign_id: r.guard for r in after.rows}
    acted = [guards[c].state for c in roots[1:]]
    if acted != [GuardState.UNCONTROLLED, GuardState.UNCONTROLLED]:
        fail(f"read a rewound and a skipped root as {acted}")
    if (apart := guards[roots[2]].uncontrolled_on)[:1] != [GuardDifference.HUMAN_INTERVENED]:
        fail(f"read a skipped root uncontrolled on {apart}")
    print(f"campaign {beside.guard.campaign_name}: a rewind takes a root out, a skipped step reads as not controlled")


async def run_plain(
    workspace: Path, configs: Sequence[CampaignConfig], *, rows: int
) -> tuple[Stores, Harness, list[Session]]:
    """A campaign of one unnamed root on each of *configs*, run one after another in one world whose cells are
    billed, each standing in no campaign."""
    samples = synthetic_rows(rows)
    templates = {node: t for config in configs for node, t in text_templates(config).items()}
    harness = Harness.installed(workspace, templates, samples, crossing=False, cell_usd=CELL_USD)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    ran = [
        await run_campaign(DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())
        for config in configs
    ]
    return stores, harness, [session for session, _ in ran]


async def joined(stores: Stores, harness: Harness, campaign: str, ids: Sequence[str]) -> CampaignAnswer:
    """Each root of *ids* moved into *campaign* by its own `edit-campaign`, and what the last one answered: an edit
    writes no file of a root's directory, sends nothing and files no line of the money book."""

    def held() -> tuple[object, ...]:
        roots = [Path(stores.campaigns.cycle_dir(stores.campaigns.campaign(i).root_hop)).parent.parent for i in ids]
        files = {path: path.read_bytes() for root in roots for path in sorted(root.rglob("*")) if path.is_file()}
        return files, harness.backend.cells, len(harness.router.llm.sent), stores.charges.path.read_bytes()

    before, answer = held(), None
    for campaign_id in ids:
        call = CommandCall(EditCampaignPayload(campaign_id=campaign_id, into=campaign), door=Door.TERMINAL)
        answer = (await CommandDispatcher(stores).answer(campaign_acts.edit_campaign, call)).result
    assert answer is not None, "an edit answers"
    print(f"campaign {campaign}: {answer.state}\n{answer.said}")
    if (after := held()) != before:
        moved = [
            name
            for name, a, b in zip(("a root's files", "cells", "sends", "money"), before, after, strict=True)
            if a != b
        ]
        raise SystemExit(f"offline run: joining {campaign} moved {moved}")
    return answer


def campaign_table(stores: Stores, campaign: str) -> HeadToHead:
    table = subject_evidence(
        stores, [Subject(root.campaign_id) for root in campaign_roots(stores, campaign).values()]
    ).head_to_head
    assert table is not None, f"the roots of {campaign} read side by side"
    return table


def one_contrast(table: HeadToHead, said: str, first: str) -> ArmContrast:
    """The one contrast *table* serves: with its lift, and not controlled, *first* what its answer *said* first."""
    [contrast] = table.contrasts
    if contrast.lift is None or contrast.guard.state is not GuardState.UNCONTROLLED:
        raise SystemExit(f"offline run: the contrast reads {contrast.guard.state}, its lift {contrast.lift}")
    if f"Not controlled: {first}" not in said:
        raise SystemExit(f"offline run: not controlled first on {contrast.guard.uncontrolled_on}: {said}")
    return contrast


async def carried(stores: Stores, answer: CampaignAnswer) -> list[tuple[str, Session, CycleResult]]:
    """The first command *answer* carries, posted as it is carried and run."""
    act = answer.next_acts[0]
    assert act.kind is CommandKind.MINT_CAMPAIGN and act.press is not None, "the answer carries a start whole"
    return await start_roots(MintCampaignPayload.model_validate(act.press), stores=stores, readout_sink=print)


async def run_joined_verdict(workspace: Path, *, rows: int) -> None:
    """`JOINED_VERDICT`: potter's one round, capo's, then potter's again, each its own campaign on a dataset holding
    rows out. The first two joined read a verdict neither search was fenced for; the third beside them is the first's
    draw, counted once. The two alike, joined alone, read `same_draw`; the copy that answer carries mints draw 1, a copy of it draw 2."""
    [potter, capo] = [campaign_config(name, 1, bench_trigger="at_end") for name in ("potter", "capo")]
    stores, harness, sessions = await run_plain(workspace, [potter, capo, potter], rows=rows)
    first, other, alike = (session.campaign_id for session in sessions)
    states = [(answer := await joined(stores, harness, "pair", [first, other])).state]
    one_contrast(table := campaign_table(stores, "pair"), answer.said, "neither search was fenced")
    states.append((beside := await joined(stores, harness, "pair", [alike])).state)
    one_contrast(campaign_table(stores, "pair"), beside.said, "neither search was fenced")
    states.append((twins := await joined(stores, harness, "twins", [first, alike])).state)
    later, older = (bare_name(stores.campaigns.campaign(at)) for at in (alike, first))
    note = f"Note: {later} is the same draw as {older}; it is counted once."
    if states != ["verdict", "verdict", "same_draw"] or note not in beside.said:
        raise SystemExit(f"offline run: the joined campaigns read {states}, the third beside them: {beside.said}")
    [(label, copy, _)] = await carried(stores, twins)
    line = stores.campaigns.standing(stores.campaigns.campaign(copy.campaign_id))
    drawn = await campaign_answer(stores, "twins")
    print(f"campaign twins: {drawn.state}\n{drawn.said}")
    if line is None or line.draw != 1 or drawn.state != "one_side":
        raise SystemExit(f"offline run: the carried copy {label} stands by {line}, its campaign reading {drawn.state}")
    # A second mint of one origin and treatment, its origin only.
    again = RootStart(label="again", from_=copy.campaign_id)
    [(_, second, _)] = await start_roots(
        MintCampaignPayload(dataset_name=DATASET, into="twins", roots=[again], budget=Budget(rounds=0)),
        stores=stores,
        readout_sink=print,
    )
    next_line = stores.campaigns.standing(stores.campaigns.campaign(second.campaign_id))
    if next_line is None or next_line.draw != 2:
        raise SystemExit(f"offline run: a second copy stands by {next_line}, never as draw 2")
    file_read(
        workspace,
        states=[*states, drawn.state],
        said=[answer.said, beside.said, twins.said, drawn.said],
        contrasts=[c.model_dump(mode="json") for c in table.contrasts],
        draws=[line.draw, next_line.draw],
    )


async def run_joined_needs_rows(workspace: Path, *, rows: int) -> None:
    """`JOINED_NEEDS_ROWS`: potter's one round and gepa's (whose elected prompt quotes no bank row, so any split takes it), each its own campaign holding no row out, joined: the
    answer carries a start of both elected candidates on rows a search saw, which posted as carried mints a stand-in
    for each, each origin's one bench pass, and the campaign then reads the two optimizers."""
    unheld = [campaign_config(name, 1, bench_trigger="at_end") for name in ("potter", "gepa")]
    unheld = [c.model_copy(update={"dataset_split": c.dataset_split.model_copy(update={"bench": 0})}) for c in unheld]
    stores, harness, sessions = await run_plain(workspace, unheld, rows=rows)
    sources = [session.campaign_id for session in sessions]
    asked = await joined(stores, harness, "unheld", sources)
    if asked.state != "needs_rows":
        raise SystemExit(f"offline run: two campaigns holding no row out read {asked.state}: {asked.said}")
    before = harness.backend.measured_usd
    ran = await carried(stores, asked)
    billed = harness.backend.measured_usd - before
    price = next(line for line in asked.said.splitlines() if line.startswith("Not comparable yet: "))
    bound = re.search(r"It costs at most \$([0-9.,]+[0-9])", price)
    if bound is None and "Unpriced: " not in price:
        raise SystemExit(f"offline run: the carried start prints neither a bound nor why none: {price}")
    if bound is not None and billed > float(bound[1].replace(",", "")):
        raise SystemExit(f"offline run: the carried start billed ${billed}, over the price printed: {price}")
    stood, stands_for = campaign_roots(stores, "unheld"), stands_in(stores, "unheld")
    minted = {label: session.campaign_id for label, session, _ in ran}
    if {stood[label].campaign_id: stands_for.get(stood[label].campaign_id) for label in minted} != dict(
        zip(minted.values(), sources, strict=True)
    ):
        raise SystemExit(f"offline run: {minted} stand for {stands_for}, their sources {sources}")
    passes = {}
    for label, session, result in ran:
        closed = stores.campaigns.standing_rounds(session.hop, moment=None).last_closed
        if not isinstance(session.purpose, Compare) or closed != 0 or not isinstance(result.bench, ReadBench):
            raise SystemExit(f"offline run: {label} ended {session.purpose}, round {closed}, bench {result.bench}")
        lines = _jsonl(CycleLayout(Path(stores.campaigns.cycle_dir(session.hop))).ledger)
        passes[label] = sum(line["record_type"] == "pass_graded" for line in lines)
    if set(passes.values()) != {1}:
        raise SystemExit(f"offline run: the stand-ins read {passes} bench passes, one each asked")
    table = campaign_table(stores, "unheld")
    answer = await campaign_answer(stores, "unheld")
    print(f"campaign unheld: {answer.state}\n{answer.said}")
    contrast = one_contrast(table, answer.said, "")
    seen = GuardDifference.BENCH_ROWS_SEEN
    if (
        answer.state != "verdict"
        or {contrast.a.optimizer, contrast.b.optimizer} != {"potter", "gepa"}
        or contrast.guard.uncontrolled_on[0] is not seen
        or "held-out rows were seen by" not in answer.said
        or GuardDifference.ORIGIN_AND_OPTIMIZER in contrast.guard.uncontrolled_on
    ):
        raise SystemExit(f"offline run: the stand-ins read {answer.state} on {contrast.guard}: {answer.said}")
    file_read(workspace, said=[asked.said, answer.said], price=price, billed=billed, passes=passes)


async def run_root_refused_alike(workspace: Path, *, rows: int) -> None:
    """`ROOT_REFUSED_ALIKE`: two origins started as one comparison, then a third started into it under another
    evaluator: refused `root_off_bench_set` with nothing sent, billed or minted."""
    stores, harness, start = asked_roots(workspace, list(ARMS[:2]), rounds=0, rows=rows)
    ran = await start_roots(start, stores=stores, readout_sink=print)
    shared = start.campaign_config
    assert shared is not None
    evaluator = {**campaign_config("gepa", 0, bench_trigger="at_end").evaluator, **CRITERION_HALVED[0]}
    apart = start.model_copy(
        update={
            "roots": [root_of(campaign_config("gepa", 0, bench_trigger="at_end"))],
            "campaign_config": CampaignLayer.model_validate(
                shared.model_dump(mode="json", exclude_unset=True) | {"evaluator": evaluator}
            ),
        }
    )

    def spent() -> tuple[int, int, int, list[str]]:
        bills = [line for line in _jsonl(stores.charges.path) if line["record_type"] == "bill"]
        minted = stores.campaigns.list_campaign_ids()
        return len(bills), harness.backend.cells, len(harness.router.llm.sent), sorted(minted)

    before = spent()
    try:
        await start_roots(apart, stores=stores, readout_sink=print)
    except ConflictError as refused:
        refusal = refused
        print(f"campaign {start.into}: {refused.code}: {refused}")
    else:
        raise SystemExit("offline run: a root graded by another evaluator was minted into the comparison")
    if refusal.code != "root_off_bench_set" or (after := spent()) != before:
        raise SystemExit(f"offline run: refused {refusal.code}: {before} became {after}")
    for name, session, result in ran:
        await banked(stores, session, result, harness, workspace / f"arm-{name}", name=name, bench_trigger="at_end")
    file_read(workspace, code=refusal.code, said=str(refusal))


START_PREVIEW = "/drafts/{draft_id}/start-preview"


async def served_answer(params_of: type[ReadParams] | None, body: dict[str, Any], stores: Stores) -> dict[str, Any]:
    """*body* asked of the read *params_of* answers, at the door its row names (a host's, else its route's call past
    the host check): the answer dumped, or the refusal's text; never judged."""
    if params_of is None:
        return {"asked": body, "refused": f"no read answers {START_PREVIEW}"}
    try:
        params = params_of.model_validate(body)
        answer = await (answer_read(params, stores) if params.host else params.answered(Caller(stores)))
    except (ValidationError, PotterError) as refused:
        return {"asked": body, "refused": f"{type(refused).__name__}: {refused}"}
    assert isinstance(answer, BaseModel)
    return {"asked": body, "answer": answer.model_dump(mode="json"), "door": "host" if params.host else "route"}


async def run_served_presses(workspace: Path, *, rows: int) -> None:
    """`SERVED_PRESSES`: potter's one round, then the fork preview asked off round 1's crown (its own start whole, two
    keys moved, no candidate named) and a draft of its dataset asked its start preview (no root named, two
    roots, one, two with a look-ahead), each body and what it was served filed; nothing forked or started."""
    config = campaign_config("potter", 1, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), step_rounds=None, mode=RunMode()
    )
    hop = session.hop
    branch = closed_round(stores, hop, 1, session.evaluator_setup.evaluator, moment=None)
    if branch is None:
        raise SystemExit("offline run: the served presses closed no round 1")
    key = branch.election.ended_on
    prompts = dict(branch.arms[key].individual.prompts)
    [(node, prompt)] = list(prompts.items())[:1]
    field, text = next(iter(prompt.fields.items()))
    # What the editor is served at the crown and at the root; a null value clears in a start, so it is no value sent.
    caller = Caller(stores)
    at = f"{hop.address}/r1/{key}"
    crown, root = [
        {
            n: {r.key: r for r in rs if r.kind != "prompt" and r.value is not None}
            for n, rs in CampaignPipelineParams(campaign_id=hop.campaign_id, at=a)
            .answer(caller)
            .node_config_schema.items()
        }
        for a in (at, "")
    ]
    overlay = {n: {k: r.value for k, r in rs.items()} for n, rs in crown.items() if rs}
    whole = CycleStart(origin_prompts=prompts, pipeline_overlay=overlay)
    numbers = [k for k, r in crown.get(node, {}).items() if r.kind == "number"]
    if not numbers:
        raise SystemExit(f"offline run: the served presses' crown serves {node} no number")
    moved_key = "temperature" if "temperature" in numbers else numbers[0]
    served = overlay[node][moved_key]
    moved_to = AUTHORED_TEMPERATURE if moved_key == "temperature" and served != AUTHORED_TEMPERATURE else served / 2
    edited = prompt.model_copy(update={"fields": {**prompt.fields, field: f"{text} Anew."}})
    moved = CycleStart(
        origin_prompts={**prompts, node: edited},
        pipeline_overlay={**overlay, node: {**overlay[node], moved_key: moved_to}},
    )
    # The terminal's `resume --rewind 1 --steer node.key=<its own value>`: a key the crown and the root serve alike.
    alike = sorted(
        (
            (n, k)
            for n, rs in crown.items()
            for k, r in rs.items()
            if (twin := root.get(n, {}).get(k)) and twin.value == r.value
        ),
        key=lambda nk: nk != (node, moved_key),
    )
    unnamed = CycleStart(pipeline_overlay={n: {k: overlay[n][k]} for n, k in alike[:1]})
    # `keep_rounds` names no candidate (the payload refuses both), so the moved ask carries the reason alone.
    reason = {"reason": "held by h24d"}
    forks: dict[str, dict[str, Any]] = {
        "fork_whole": {"candidate_id": str(key), "start": whole},
        "fork_moved": {"candidate_id": str(key), "start": moved, "budget": Budget(rounds=0), "lookahead": PRESS}
        | reason,
        "fork_unnamed": {"candidate_id": "", "start": unnamed, "keep_rounds": True} | reason,
    }
    presses: dict[str, Any] = {}
    for name, asked in forks.items():
        body = ForkCyclePayload(address=hop.address, round=1, **asked)
        presses[name] = await served_answer(ForkPreviewParams, body.model_dump(mode="json"), stores)
    # A draft of the dataset, opened as the terminal opens one; its start preview asked, nothing started.
    dispatcher = CommandDispatcher(stores)
    opened = await dispatcher.answer(
        campaign_acts.open_dataset_draft, CommandCall(OpenDatasetDraftPayload(dataset_name=DATASET), door=Door.TERMINAL)
    )
    draft_id = opened.result.draft_id
    start_of = next((p for p in PARAMS_FOR_READ.values() if p.route == START_PREVIEW), None)
    roots = [
        root_of(campaign_config(name, 1, bench_trigger="at_end")).model_dump(mode="json", exclude_unset=True)
        for name in ("potter", "capo")
    ]
    starts: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {
        "start_alone": ({"lookahead": PRESS}, {}),
        "start_roots": ({}, {"into": "duel", "roots": roots}),
        "start_one_root": ({}, {"into": "duel", "roots": roots[:1]}),
        "start_roots_ahead": ({"lookahead": PRESS}, {"into": "duel", "roots": roots}),
    }
    for name, (launch, added) in starts.items():
        half = StartCheckinPayload(draft_id=draft_id, budget=Budget(usd=2.0), **launch)
        presses[name] = await served_answer(start_of, half.model_dump(mode="json", exclude_unset=True) | added, stores)
    await banked(stores, session, result, harness, workspace, name=SERVED_PRESSES, bench_trigger="at_end")
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")
    file_read(
        workspace,
        presses=presses,
        moved={"node": node, "field": field, "key": moved_key, "from": served, "to": moved_to},
        addressed={"address": hop.address, "candidate_id": str(key), "draft_id": draft_id, "dataset": DATASET},
    )


async def tailed_answer(body: dict[str, Any], head: int, stores: Stores) -> dict[str, Any]:
    """*body* asked of the events read at a host's door: its frames (the snapshot's dashboard left out) taken until a
    snapshot, one at or past *head*, as many as its cursor leaves due, or `TAIL_WAIT_S` with none (`stalled`), so no
    ask waits a tick for a frame a right answer never serves; or the refusal's text. Never judged."""
    try:
        frames = await answer_read(FeedParams.model_validate(body), stores)
    except (ValidationError, PotterError) as refused:
        return {"asked": body, "refused": f"{type(refused).__name__}: {refused}"}
    assert isinstance(frames, collections.abc.AsyncGenerator)
    due, taken, stalled = head - body.get("since", head) or 1, list[dict[str, Any]](), False
    async with contextlib.aclosing(frames):
        try:
            async with asyncio.timeout(TAIL_WAIT_S):
                async for frame in frames:
                    if isinstance(frame, FeedFrame):
                        continue
                    taken.append(frame.model_dump(mode="json", exclude={"payload"}))
                    if frame.kind == "stream_snapshot" or frame.sequence >= head or len(taken) == due:
                        break
        except TimeoutError:
            stalled = True
    return {"asked": body, "frames": taken, "stalled": stalled}


async def run_resumed_tail(workspace: Path, *, rows: int) -> None:
    """`RESUMED_TAIL`: potter's one round, then its cycle's events read asked with no cursor, resumed on each of the
    `RESUMED_CURSORS` offsets below the head; each body and its frames or refusal filed beside the ledger's line
    count. Nothing landed, minted or deleted after the run."""
    config = campaign_config("potter", 1, bench_trigger="at_end")
    samples = synthetic_rows(rows)
    harness = Harness.installed(workspace, text_templates(config), samples, crossing=False)
    stores = build_stores(default_identity(), root=Root.from_env())
    stand_in_fetch(stores, samples)
    session, result = await run_campaign(
        DATASET, stated(config), stores=stores, readout_sink=print, budget=Budget(), step_rounds=None, mode=RunMode()
    )
    await banked(stores, session, result, harness, workspace, name=RESUMED_TAIL, bench_trigger="at_end")
    if strayed := harness.llm.off_script():
        raise SystemExit(f"offline run: the scripted calls {strayed} were not sent as scripted")
    # Asked after the run's every write, so the ledger the facts read raw is the one the asks met.
    at = {"address": session.hop.address}
    lines = len(leg_ledger(workspace))
    head = lines - 1
    opened = await tailed_answer(at, head, stores)
    resumes = [
        await tailed_answer(at | {"since": k}, head, stores) for k in range(max(head - RESUMED_CURSORS, 0), head)
    ]
    file_read(workspace, addressed=at, ledger_lines=lines, opened=opened, resumes=resumes)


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


class DerivedCanon(Canon):
    """`Canon` over the files a cycle derives, compared only on the machine that built both sides
    (`--against`): a hash of either width reads by the name its table gives it (`digest_names`,
    `seat_names`), else as itself, never by its order, so a value newly present moves only its own
    entry; an optimizer call id by the call it is (*calls*, `_call_labels`), matched whole only, never
    cut to the prefixes an `ids` key is, so no random prefix reads as a label."""

    def __init__(
        self, ids: dict[str, str], cycles: dict[str, str], names: dict[str, str], calls: dict[str, str]
    ) -> None:
        super().__init__(ids, cycles)
        self.names = names
        self.calls = calls

    def whole(self, v: str) -> str:
        return self.calls.get(v) or self.hash(v)

    def hash(self, v: str) -> str:
        return self.names.get(v, v)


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


def _call_labels(ledger: list[dict[str, Any]]) -> dict[str, str]:
    """Each optimizer call *ledger* files by the call it is: its node, round and seed, the world's own
    key for it (`ByCallIdentity`), never its arrival order, which concurrent arms reorder; a re-ask of
    one identity (a resume's) by its count in ledger order; a call opened and never closed, unanswered."""

    def at(r: dict[str, Any]) -> str:
        return f"{r['node']}@R{'-' if r.get('round') is None else r['round']}"

    labels: dict[str, str] = {}
    asked: Counter[tuple[str, Any]] = Counter()
    for r in (r for r in ledger if r.get("record_type") == "llm_call"):
        asked[key := (at(r), r["payload"]["config"]["seed"])] += 1
        labels[r["call_id"]] = f"<call {key[0]} s{key[1]}{f' #{asked[key]}' if asked[key] > 1 else ''}>"
    for r in ledger:
        if r.get("record_type") == "llm_call_start" and r["call_id"] not in labels:
            labels[r["call_id"]] = f"<call {at(r)} unanswered>"
    return labels


def _cycle_index(cycle: Path) -> CycleIndex:
    """A cycle the world left as a bare tree, folded off its chain as the store folds a hop's."""
    index = read_line(cycle, CYCLE_INDEX)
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
    "elects_on": "elects_on", "deciding": One("deciding_pair", PAIR), "stall": "stall",
    "fit": Each("fit", {
        "theta": "theta", "se": "theta_se", "caveat": "theta_caveat",
        "lift": One("lift", ESTIMATE), "vs_parent": One("vs_reference", PAIR),
    }),
}  # fmt: skip
# A cell row's `cached` is which of a round's cells a launch paid and which it replayed (`ROW_SPLIT`).
ROW: Pick = {
    "position": "position", "predicted": "predicted", "ground_truth": "ground_truth",
    "fitness": "parts.fitness", "objective": "parts.objective", "cached": "cached", "error": "error_category",
}  # fmt: skip
ROUND: Pick = {
    "round": "round",
    "election": One("election", ELECTION),
    "health": {"grade": "health.grade", "cause": "health.cause"},
    "origin_panel": One("origin_panel", {
        "positions": "positions",
        "lead": One("lead", PAIR),
        "earlier": Each("earlier", PAIR),
        "triggered": Each("triggered", {"trigger": "trigger", "reading": One("reading", PAIR)}),
    }),
    "arms": Each("arms", {
        "state": "state", "role": "role", "reason": "reason.kind",
        "eliminated": "reason.elimination.reason", "eliminated_at": "reason.elimination.context.gate",
        "locked_at": "locked_in.context.gate", "position": "position.idx",
        "expected_samples": "expected_samples", "overlay": "overlay", "params": "resolved_params",
        "failures": Each("validation_failures", "reason"), "prompts": "individual.prompts",
    }),
    "folds": Each("folds", {
        "fitness": "levels.fitness.value", "composite": "levels.objective.value",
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
    "rounds": Each("rounds", {"round": "round", "fitness": "fitness", "health": "health.grade"}),
}
# What the held-out passes read and how far each got, never the served answer around them
# (can-run, the control, cost).
LEVEL: Pick = {
    "round": "round", "n": "n", "headline": "headline", "level": One("level", ESTIMATE),
    "fitness": One("fitness", ESTIMATE), "composite": One("composite", ESTIMATE),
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


def _inner_ids(stores: Stores) -> dict[str, str]:
    """Each inner run of *stores* by its cell (`_inner_runs`, the asker its calls name), and each
    id it minted by that cell and its own label: an outer's files quote its inner runs' transcripts."""
    ids: dict[str, str] = {}
    for _, cell, inner in _inner_runs(stores):
        ids[cell] = cell
        for arm, label in _id_map(_jsonl(inner / ".runtime" / "cycle_events.jsonl")).items():
            ids[arm] = f"{cell} {label}"
    return ids


def extract(cycle: Path, bench: BenchScore | None) -> dict[str, Any]:
    """The decisions *cycle* took, each by the trace's own name (`Pick`), canonical."""
    rounds = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((cycle / "rounds").glob("*.json"))]
    ledger = _jsonl(cycle / ".runtime" / "cycle_events.jsonl")
    ids = _id_map(ledger)
    canon = Canon(ids, _cycle_labels(cycle))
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
# duration, a date, a path and a rule's width (it pads a duration). A cell's seconds are the world's
# (`offline_world.py::CELL_SECONDS`), so they are compared.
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
        "total_time",
        "step_timings",
        "heard",
    }
)
_SAID_AT = re.compile(r"(.+)-(\d+)")
_ANSWER = re.compile(r"\b[0-9a-f]{32}\.[0-9a-f]{12}\b")
_PROSE_CLOCK = re.compile(
    r"\d{4}-\d\d-\d\d[ T][\d:.]+|\d+(?:\.\d+)?\s?(?:ms|min|m|s|h)\b(?: \d+s\b)?|(?<!\S)/[^\s'\"<>|]+"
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
        pages = [held.live(CycleState).ray_page(inner, None, None) for inner in (False, True)]
        out[minted.name] = _plain(
            {
                "audits": round_audits(minted, sorted(read_line(minted, OWN_ROUNDS).rounds)),
                "chat": held.view(CycleState, read=CycleState.chat),
                "ray": [
                    {
                        "total": len(rows),
                        "rows": [{"at_offset": r.offset, "ts": r.ts, "heard": r.heard, "row": r.row} for r in rows],
                    }
                    for rows, _ in pages
                ],
            }
        )
    return out


def _snippet_ids(o: Any) -> dict[str, str]:
    """Each block pool entry's snippet id in *o*, as itself: it is its text's content hash
    (`prompt_block.py::snippet_id`), which no run mints and every run of one tree shares."""
    if isinstance(o, list):
        return {k: v for item in o for k, v in _snippet_ids(item).items()}
    if not isinstance(o, dict):
        return {}
    pool = o.get("block_pool")
    entries = pool.get("entries", []) if isinstance(pool, dict) else []
    own = {e["id"].rpartition(".")[2]: e["id"].rpartition(".")[2] for e in entries}
    return own | {k: v for item in o.values() for k, v in _snippet_ids(item).items()}


def _treatment_names(filed: dict[str, Any], by: str) -> dict[str, str]:
    """Each code digest a filed `Treatment` holds, named by its field and *by*, the record filing it."""
    fields = {"manifest": filed["manifest"], "behaviour": filed["behaviour"], "digest": Treatment(**filed).digest}
    fields |= {f"prompt_hashes.{node}": h for node, h in filed["prompt_hashes"].items()}
    return {h: f"<{by} treatment.{field}>" for field, h in sorted(fields.items(), reverse=True)}


def digest_names(
    mint: dict[str, Any], cycle: Path, ledgers: dict[str, list[dict[str, Any]]], labels: dict[str, str]
) -> dict[str, str]:
    """Each code digest *cycle*'s files may hold, by the record that filed it, never a recompute off
    today's install (a leg unlinks an edited manifest; the filed line is what records it): the
    campaign's mint (*mint*, which every `export.json` names), then each `RunWiringRecord` on the
    cycle's line, its parents' first, in ledger order (a cycle's rounds run the last), then the
    cell estimator (`digests`). One value under two names reads by the first."""
    line = [cycle.name]
    while parent := sibling_cycle_id(
        json.loads((cycle.parent / line[0] / "index.json").read_text(encoding="utf-8"))["parent"]
    ):
        line.insert(0, parent)
    named = [_treatment_names(mint, "mint")]
    for at in line:
        named += [
            _treatment_names(r["treatment"], f"{labels[at]} {address}")
            for r, address in zip(ledgers[at], _addresses(ledgers[at]), strict=True)
            if r.get("record_type") == "run_wiring"
        ]
    named.append({BehaviourKeys.held().estimator: "<estimator>"})
    return {h: name for names in reversed(named) for h, name in names.items()}


def _by_name(o: Any, names: Mapping[str, str]) -> Any:
    """*o* with each string *names* holds read as its name."""
    if isinstance(o, dict):
        return {k: _by_name(v, names) for k, v in o.items()}
    if isinstance(o, list | tuple):
        return [_by_name(v, names) for v in o]
    return names.get(o, o) if isinstance(o, str) else o


def seat_names(stores: Stores, campaign: str) -> dict[str, str]:
    """An L4 outer's hashes computed over a code digest, each named by its def from filed parts
    (`spawn.py::panel_rows`): a seat's instrument (`l4/cells.py::cell_key`) recomputed off its inner
    campaign's root cycle, rounds, mint treatment and revisions, by its cell (`inner_cell`); the bank
    row pinning it (`Sample.key`) by that cell; a `CellSet.id` (`CellSet.of`) by the hash of its members'
    names, recomputed over each key set the outer files: its bank, its held-out and searched rows, each
    round's sheets and each pair of them, and each arm's over the cycle; each bank it drew by the hash of
    its rows so named; each arm's `config_key` by the hash of its archived chain, the cell estimator named.
    An arm the archive holds no configuration for, never measured, reads as itself, so an estimator move
    prints its key as moved. A seat is the root's, whichever campaign ran it: one replaying another's cells
    runs none of its own. Empty in a root running no seat."""
    seats: dict[str, str] = {}
    for outer, cell, cycle in _inner_runs(stores):
        tree = inner_tree(stores, (outer,))
        at = tree.campaigns.campaign_cycle(CycleHop(campaign_id=cycle.parent.parent.name, cycle_id=cycle.name))
        laid = cycle_config(tree, at).config
        rounds = laid.optimization.budget.rounds
        assert rounds is not None, "a panel lays its seats' rounds (`resolve_cells`)"
        key = cell_key(at.campaign.root_cycle_id, rounds, at.campaign.treatment.digest, knob_part_ids(laid))
        seats.setdefault(key, f"<instrument {cell}>")
    if not seats:
        return {}
    estimator = {BehaviourKeys.held().estimator: "<estimator>"}
    sets: list[set[str]] = []
    for cycle in stores.campaigns.campaign_cycle_dirs(campaign):
        ledger = _jsonl(cycle / ".runtime" / "cycle_events.jsonl")
        for drawn in (r for r in ledger if r.get("record_type") == "bank_partition"):
            bank = stores.tenant_datasets.bank(drawn["dataset_hash"])
            assert bank is not None, f"{cycle.name} drew bank {drawn['dataset_hash']}, which its root no longer holds"
            for row in bank.samples:
                if row.source_pin and (named := seats.get(str(row.source_pin.get("instrument")))):
                    seats[row.key] = named.replace("instrument", "seat")
            seats[bank.dataset_hash] = f"<bank {stable_hash(_by_name({'rows': bank.banked()}, seats))}>"
            sets += [{r.key for r in bank.samples if r.held_out == held} for held in (True, False)]
            sets.append({r.key for r in bank.samples})
        arms: dict[str, set[str]] = {}
        for path in sorted((cycle / "rounds").glob("*.json")):
            closed = json.loads(path.read_text(encoding="utf-8"))
            for key in {a["config_key"] for a in closed["arms"].values() if "config_key" in a} - seats.keys():
                if (filed := stores.archive.config(key)) is not None:
                    seats[key] = f"<config {stable_hash(_by_name(laid_chain(filed.node_configs), estimator))}>"
            sheets = closed.get("sheets") or {}
            each = [{c["sample_key"] for c in cells} for cells in (sheets.get("cells") or {}).values()]
            sets += [*each, *(a & b for a, b in itertools.combinations(each, 2)), set().union(*each)]
            for arm, cells in (sheets.get("cells") or {}).items():
                arms.setdefault(arm, set()).update(c["sample_key"] for c in cells)
        sets += [*arms.values(), *(a & b for a, b in itertools.combinations(arms.values(), 2))]
    for members in sets:
        if members & seats.keys():
            name = stable_hash(sorted(seats.get(k, k) for k in members))
            seats.setdefault(stable_hash(sorted(members)), f"<cells {name}>")
    return seats


def derived_files(
    cycles: Path, inner: dict[str, str], calls: dict[str, str], seats: dict[str, str], served: dict[str, Any] | None
) -> dict[str, dict[str, Any]]:
    """Per cycle of the campaign of *cycles*, by its fork label, each file it derives
    (`index.json`, `dashboard.json`, `export.json`, each `rounds/*.json`, `readout.log`) and, where a
    trace served it, each cycle's `served.json` reads (*served*, `served_reads`) through `DerivedCanon`,
    each ledger offset by the line it names (`_addressed`); the readout as a sorted set of `_prose` lines,
    as it prints walks in the order they return; *inner* names the ids its inner runs minted
    (`_inner_ids`) and *calls* the optimizer calls they sent, *seats* an L4 outer's hashes over a code
    digest (`seat_names`). Each call of the campaign reads by the call it is (`_call_labels`): the
    cycle's own bare, another cycle's under that cycle's label, so a fork's arm built off its parent's
    call reads apart from one built off its own re-ask."""
    labels = _cycle_labels(min(cycles.iterdir()))
    ledgers = {c.name: _jsonl(c / ".runtime" / "cycle_events.jsonl") for c in cycles.iterdir()}
    mint = json.loads((cycles.parent / "campaign.json").read_text(encoding="utf-8"))["treatment"]
    out: dict[str, dict[str, Any]] = {}
    # The cycles its trace served: one a leg mints past its trace (a controlled arm's fork) is no part of it.
    sent = {at: _call_labels(ledger) for at, ledger in ledgers.items()}
    for minted in sorted(c for c in cycles.iterdir() if served is None or c.name in served):
        ledger = ledgers[minted.name]
        names = digest_names(mint, minted, ledgers, labels) | seats
        theirs = {
            c: f"{labels[at]} {label}" for at, own in sent.items() if at != minted.name for c, label in own.items()
        }
        canon = DerivedCanon(
            inner | _id_map(ledger) | _snippet_ids(ledger), labels, names, calls | theirs | sent[minted.name]
        )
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
        if served is not None:
            files[SERVED] = canon(_unclocked(_shared(_addressed(served[minted.name], own, above))))
        if (log := minted / "readout.log").is_file():
            lines = log.read_text(encoding="utf-8").splitlines()
            files["readout.log"] = sorted(_prose(line, canon) for line in lines)
        out[labels[minted.name]] = files
    return out


def digests() -> dict[str, str]:
    check_every_treatment(root := Root.from_env())
    out = {"estimator": BehaviourKeys.held().estimator}
    for name in optimizer_names(root):
        selected = select_optimizer(bench_choice(root, name), root)
        out[f"treatment:{name}"] = selected.treatment(
            frozenset(Presumption), PackShelf(install=root.block_packs, account=None), defaults_config(root)
        ).digest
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


def draws_material(draws: Sequence[BehaviourTrace], unvouched: list[Any]) -> list[Any]:
    """What a member's behaviour key hashes: each straight draw's decisions and requests, in the
    order `straight_draws` names them, then the code its straight run cannot vouch for (`unrun`). A
    path only a later draw walks is keyed by that draw's behaviour, so a move of it moves the key."""
    return [*(part for trace in draws for part in (trace.decisions, trace.requests)), unvouched]


def behaviour_keys(homes: Mapping[str, Path], nested: Path) -> KeysVerdict:
    """Regenerates `optimizer_contract.py::BEHAVIOUR_KEYS_FILE` from each built-in's straight draws
    (`straight_draws`, `draws_material`), each one's trace in its full entry's home (*homes*), and the estimator from the nested entry's L4 leg, in its
    workspace (*nested*), as the build's output, naming it on a `wrote` or `unchanged` line (`gatehouse/kit.py::rewrote`); `refused`
    where a key would hash what the held keys cut (`cut_from_keys`, which reads every form an id of `unrun` hashes
    too), which it never writes: what a run read off the file vouches for the run under the key it writes, so one run proves it."""
    root = Root.from_env()
    builtin = {n for n in optimizer_names(root) if optimizer_directory(root, n).is_relative_to(PACKAGE_ROOT)}
    held = BehaviourKeys.held()
    read = [*held.fingerprints.values(), held.estimator, *digests().values()]
    fingerprints = {n: f for n, f in held.fingerprints.items() if n in builtin}
    if held.world != WORLD:
        fingerprints = {}
    cut: dict[str, list[str]] = {}

    def keyed(key: str, hashed: list[Any], sent: Mapping[Path, Iterable[str]], behind: Sequence[Any] = ()) -> str:
        texts = [(at / "requests" / n).read_text(encoding="utf-8") for at, names in sent.items() for n in names]
        if tokens := cut_from_keys([hashed, texts, behind], read):
            cut[key] = tokens
        return stable_hash(hashed)

    for name in sorted(builtin.intersection(homes)):
        legs = (homes[name] / name / leg for leg in straight_draws(name))
        draws = {at: BehaviourTrace.read(at) for at in legs}
        code = unrun(name, homes[name])
        for unnarrowed in code.whole:
            print(f"{name}: keyed whole: {unnarrowed}")
        material = draws_material(list(draws.values()), code.material)
        fingerprints[name] = keyed(name, material, {at: trace.requests for at, trace in draws.items()}, code.behind)
    fingerprint, corpus_file = held.estimator, BEHAVIOUR_KEYS_FILE.parent / ESTIMATOR_CORPUS
    corpus = corpus_file.read_text(encoding="utf-8")
    if (l4_trace := nested / L4 / TRACE).is_file():
        inner = BehaviourTrace.read(l4_trace.parent)
        fingerprint = keyed("estimator", inner.inner_half(), {l4_trace.parent: inner.inner_requests})
        # `stable_hash`'s own canonical form, so the key is the hash of the file a reader opens.
        corpus = json.dumps(inner.inner_half(), sort_keys=True, separators=(",", ":"))
    if len(corpus.encode()) >= ESTIMATOR_CORPUS_MAX_BYTES:
        print(f"refused estimator: its corpus holds {len(corpus.encode()):,} bytes, past its bound")
        return "refused"
    if cut:
        for key, tokens in sorted(cut.items()):
            print(f"refused {key}: it hashes {tokens}, cut from a held key, so it is no fixpoint")
        return "refused"
    kept = BehaviourKeys(
        world=WORLD,
        fingerprints=dict(sorted(fingerprints.items())),
        estimator=fingerprint,
        estimator_corpus=ESTIMATOR_CORPUS,
    )
    text = json.dumps(kept.model_dump(mode="json"), indent=1) + "\n"
    old, new = ({**k.fingerprints, "estimator": k.estimator} for k in (held, kept))
    moves = [f"{n} {old.get(n)} -> {new.get(n)}" for n in sorted(old | new) if old.get(n) != new.get(n)]
    wrote = False
    for path, content, keys in ((corpus_file, corpus, []), (BEHAVIOUR_KEYS_FILE, text, moves)):
        moved = replace_changed(path, content)
        named = f" ({', '.join(keys)})" if keys else ""
        print(f"{'wrote' if moved else 'unchanged'} {path.relative_to(REPO).as_posix()}{named}")
        wrote |= moved
    return "wrote" if wrote else "unchanged"


_OPTIMIZERS = PACKAGE_ROOT / "application" / "optimizers"


def _toolkit(path: Path) -> bool:
    """The optimizer toolkit, which no built-in's package holds and members import (`gatehouse/layering.py::_MEMBER_FENCE`)."""
    return path.parent == _OPTIMIZERS or path.is_relative_to(_OPTIMIZERS / "variation")


class UnrunCode(NamedTuple):
    material: list[Any]
    # Every form an id in *material* hashes, so a literal behind one is read too (`cut_from_keys`).
    behind: list[Any]
    # What the source does not narrow, so it is keyed whole: a module read as an object, a class whose bases do
    # not tell whether a request carries its docstring.
    whole: list[str]


def unrun(name: str, home: Path) -> UnrunCode:
    """The code *name*'s straight run cannot vouch for, over each file declaring its members
    (`member_files`) and each toolkit file they import: what the world ran is keyed by its behaviour,
    the rest by what it means (`_unvouched`, `_by_closure`). One list a file, of its top-level
    statements' pieces in source order (registration order is behaviour), the files sorted by content:
    a path keys nothing. Raises where the run's ran-lines name none of those files, which would read as
    "nothing ran" (a trace filed by another tree, a leg that filed nothing)."""
    ran = ran_lines(home / name, recursive=False)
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
        raise LookupError(f"{home / name}'s ran-lines name no file declaring {name}'s members")
    source = _PackageSource(PACKAGE_ROOT.parent)
    fence = {module: ran[rel] for module, at in source.modules.items() if (rel := at.partition("/")[2]) in files}
    units = [
        [
            _unvouched([node], lines, "", _NormalForm(source, module), (), inside=False)
            for node in _undocumented(source.tree(module))
        ]
        for module, lines in fence.items()
    ]
    tokens, behind = _by_closure(source, fence.keys(), units)
    material = [[_settled(unit, tokens.__getitem__) for unit in kept if unit] for kept in units]
    whole = {f"module {read.module}" for read in tokens if read.name is None}
    return UnrunCode(sorted(material, key=json.dumps), behind, sorted(whole | source.untold))


class _Referent(NamedTuple):
    """What a name of the package's own is: a module's top-level binding, or (*name* None) the module as an object."""

    module: str
    name: str | None


_WIRE_MODEL = _Referent(OptimizerResponseModel.__module__, OptimizerResponseModel.__name__)


class _Scope(NamedTuple):
    kind: Literal["function", "class", "types"]
    tokens: Mapping[str, Any]


type _Import = tuple[str, str | None]  # a module's dotted name, and the name taken from it

_BODIES = ("body", "orelse", "finalbody", "handlers", "cases")
_COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
_IMPORTS = (ast.Import, ast.ImportFrom)
_BUILTINS = frozenset(dir(builtins)) | {"__file__", "__path__", "__class__"}


def _undocumented(node: Any) -> list[ast.stmt]:
    """A module's, def's or class's body less its docstring, which is prose (a wire model's is not: `_NormalForm.class_body`)."""
    body: list[ast.stmt] = node.body
    return body[1:] if ast.get_docstring(node, clean=False) is not None else body


def _binds(nodes: Iterable[ast.AST]) -> tuple[list[str], list[tuple[str, ast.stmt, ast.alias]]]:
    """The names *nodes* bind in their own scope, in source order less its `global` and `nonlocal`
    ones, and apart from them each name an import binds, with its statement and alias."""
    at: dict[str, tuple[int, int]] = {}
    imports: list[tuple[str, ast.stmt, ast.alias]] = []
    outer: set[str] = set()
    todo = [(node, False) for node in nodes]
    while todo:
        node, comprehended = todo.pop()
        names: list[str | None] = []
        inner = list(ast.iter_child_nodes(node))
        match node:
            case ast.Import() | ast.ImportFrom():
                imports += [(a.asname or a.name.split(".")[0], node, a) for a in node.names]
            case ast.FunctionDef() | ast.AsyncFunctionDef() | ast.ClassDef():
                names, inner = [node.name], []
            case ast.Lambda():
                inner = []
            case ast.Global() | ast.Nonlocal():
                outer.update(node.names)
            case ast.NamedExpr():
                names, inner = [node.target.id], [node.value]
            case ast.Name(ctx=ast.Store()) if not comprehended:
                names = [node.id]
            case ast.ExceptHandler() | ast.MatchAs() | ast.MatchStar():
                names = [node.name]
            case ast.MatchMapping():
                names = [node.rest]
        for name in filter(None, names):
            here = (node.lineno, node.col_offset)  # type: ignore[attr-defined]
            at[name] = min(at.get(name, here), here)
        todo += [(child, comprehended or isinstance(node, _COMPREHENSIONS)) for child in inner]
    imported = {name for name, _, _ in imports}
    return sorted(at.keys() - outer - imported, key=at.__getitem__), imports


class _PackageSource:
    """The package's bindings and imports, read off its text and never imported."""

    def __init__(self, tree: Path) -> None:
        self.modules = package_modules(tree)
        self._root = tree
        self.tree = functools.cache(self._parsed)
        self._names = functools.cache(self._top_level)
        self.untold: set[str] = set()

    def _parsed(self, module: str) -> ast.Module:
        return ast.parse((self._root / self.modules[module]).read_text(encoding="utf-8"))

    def _top_level(self, module: str) -> tuple[dict[str, list[ast.stmt]], dict[str, _Import]]:
        """Each name *module* binds with every top-level statement that does, and each it imports."""
        bindings: defaultdict[str, list[ast.stmt]] = defaultdict(list)
        imported: dict[str, _Import] = {}
        for node in self.tree(module).body:
            names, imports = _binds([node])
            for name in names:
                bindings[name].append(node)
            imported |= {name: self.imported(module, stmt, alias) for name, stmt, alias in imports}
        return bindings, imported

    def imported(self, module: str, stmt: ast.stmt, alias: ast.alias) -> _Import:
        if not isinstance(stmt, ast.ImportFrom):
            return (alias.name if alias.asname else alias.name.split(".")[0]), None
        up = module.split(".")
        up = up[: len(up) - stmt.level + self.modules[module].endswith("/__init__.py")] if stmt.level else []
        return ".".join([*up, *filter(None, [stmt.module])]), alias.name

    def referent(self, taken: _Import) -> Any:
        """What an import takes: a third-party name by its dotted name, else the package's own
        binding, through every module that re-exports it; None where the source binds none."""
        seen: set[_Import] = set()
        while taken not in seen:
            seen.add(taken)
            module, name = taken
            dotted = f"{module}.{name}" if name else module
            if dotted in self.modules:
                return _Referent(dotted, None)
            if name is None or module not in self.modules:
                return ["import", dotted]
            bindings, imported = self._names(module)
            if name in bindings:
                return _Referent(module, name)
            if name not in imported:
                return None
            taken = imported[name]
        return None

    def named(self, module: str, name: str) -> Any:
        """What *name* means at *module*'s top level, a builtin by its name; None where nothing binds it."""
        bindings, imported = self._names(module)
        if name in bindings:
            return _Referent(module, name)
        if name in imported:
            return self.referent(imported[name])
        return ["builtin", name] if name in _BUILTINS else None

    def on_wire(self, module: str, node: ast.ClassDef, scopes: tuple[_Scope, ...] = ()) -> bool | None:
        """Whether a request can carry the schema of *module*'s class *node*: it stands under
        `OptimizerResponseModel`, by its bases. None where one does not tell; a builtin's or another
        package's class stands under none of ours."""
        form, told = _NormalForm(self, module), set[bool | None]()
        for base in node.bases:
            generic = base.value if isinstance(base, ast.Subscript) else base
            match form.of(generic, form.typed(node, scopes)):
                case _Referent() as what if what == _WIRE_MODEL:
                    return True
                case _Referent(at, str(name)):
                    bound = self._names(at)[0][name]
                    told.add(
                        self.on_wire(at, bound[0]) if len(bound) == 1 and isinstance(bound[0], ast.ClassDef) else None
                    )
                case ["import" | "builtin", str()] | ["Attribute", ["import", str()], str()]:
                    told.add(False)
                case _:
                    told.add(None)
        return True if True in told else None if None in told else False

    def literal(self, read: _Referent) -> Any:
        """The form of *read*'s value where its one statement binds it alone to a literal, else None."""
        match self._names(read.module)[0].get(read.name or "", ()):
            case [ast.Assign(targets=[ast.Name()], value=value) | ast.AnnAssign(target=ast.Name(), value=value)] if (
                value
            ):
                with contextlib.suppress(ValueError, TypeError, SyntaxError):
                    ast.literal_eval(value)
                    return _NormalForm(self, read.module).of(value, ())
        return None

    def definition(self, read: _Referent) -> list[Any]:
        """The forms of every top-level statement binding *read*, or of a module's whole body."""
        body = self._names(read.module)[0][read.name] if read.name else _undocumented(self.tree(read.module))
        form = _NormalForm(self, read.module, read.name)
        return [form.of(node, ()) for node in body if not isinstance(node, _IMPORTS)]


class _NormalForm:
    """A piece of *module*'s code as JSON, each name by what it is and never how it is spelled: a
    local by its place in its scope, the package's own by its `_Referent`. Stays spelled what no
    static reader resolves (an object's attribute, a keyword, a class body's own names), and a class's
    name, which its model's schema reads. *own* is the binding whose definition this is."""

    def __init__(self, source: _PackageSource, module: str, own: str | None = None) -> None:
        self._source, self._module, self._own = source, module, own

    def scoped(self, node: Any, outer: tuple[_Scope, ...]) -> tuple[_Scope, ...]:
        """The scopes *node*'s body reads, a def's or class's type parameters in one of their own."""
        params: list[str] = []
        body: list[ast.AST] = []
        kind: Literal["function", "class"] = "class" if isinstance(node, ast.ClassDef) else "function"
        if isinstance(node, _COMPREHENSIONS):
            body = [g.target for g in node.generators]
        else:
            outer = self.typed(node, outer)
            if kind == "function":
                a = node.args
                args = [*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg]
                params = [arg.arg for arg in args if arg]
            body = node.body if isinstance(node.body, list) else [node.body]
        names, imports = _binds(body)
        places = dict.fromkeys([*params, *names])
        tokens: dict[str, Any] = {
            name: ["attribute", name] if kind == "class" else ["local", len(outer), at]
            for at, name in enumerate(places)
        }
        taken: defaultdict[str, list[Any]] = defaultdict(list)
        for name, stmt, alias in imports:
            if (what := self._source.referent(self._source.imported(self._module, stmt, alias))) is None:
                raise self._unresolved(stmt, alias.name)
            taken[name].append(what)
        return (*outer, _Scope(kind, tokens | taken))

    def typed(self, node: Any, outer: tuple[_Scope, ...]) -> tuple[_Scope, ...]:
        params = getattr(node, "type_params", ())
        return (*outer, _Scope("types", {p.name: ["local", len(outer), at] for at, p in enumerate(params)}))

    def _unresolved(self, node: Any, name: str) -> LookupError:
        return LookupError(f"{self._source.modules[self._module]}:{node.lineno} {name}: the source binds no such name")

    def _name(self, node: Any, name: str, scopes: tuple[_Scope, ...]) -> Any:
        in_class = True  # a class's names are read from its own body and its type parameters' alone
        for scope in reversed(scopes):
            if name in scope.tokens and (in_class or scope.kind != "class"):
                return scope.tokens[name]
            in_class = in_class and scope.kind == "types"
        if (what := self._source.named(self._module, name)) is None:
            raise self._unresolved(node, name)
        return what

    def class_body(self, node: ast.ClassDef, scopes: tuple[_Scope, ...]) -> list[ast.stmt]:
        """*node*'s statements less its docstring, unless its schema can carry it to a request or its bases do not tell."""
        undocumented = _undocumented(node)
        if undocumented is node.body or (wire := self._source.on_wire(self._module, node, scopes)) is False:
            return undocumented
        if wire is None:
            self._source.untold.add(f"class {self._module}.{node.name}")
        return node.body

    def _target(self, node: Any, name: str | None, scopes: tuple[_Scope, ...]) -> Any:
        """The name a statement binds; at a module's top level only whether it is the one defined."""
        if name is None or scopes:
            return name and self._name(node, name, scopes)
        return ["own" if name == self._own else "target"]

    def of(self, node: Any, scopes: tuple[_Scope, ...]) -> Any:
        def each(*parts: Any, within: tuple[_Scope, ...] = scopes) -> list[Any]:
            return [self.of(part, within) for part in parts]

        kind = type(node).__name__
        match node:
            case list():
                return each(*(part for part in node if not isinstance(part, _IMPORTS)))
            case ast.Constant():
                return [kind, type(node.value).__name__, repr(node.value)]
            case ast.Name(ctx=ast.Load()):
                return self._name(node, node.id, scopes)
            case ast.Name():
                return self._target(node, node.id, scopes)
            case ast.Attribute(ctx=ast.Load()):
                held = self.of(node.value, scopes)
                match held:  # off a module object, the binding `from module import name` takes
                    case _Referent(module, None) | [_Referent(module, None)] if taken := self._source.referent(
                        (module, node.attr)
                    ):
                        return taken
                return [kind, held, node.attr]
            case ast.Global() | ast.Nonlocal():
                return [kind]  # what it names is read where the body binds it
            case ast.FunctionDef() | ast.AsyncFunctionDef():
                header = each(node.type_params, node.args, node.returns, within=self.typed(node, scopes))
                body = self.of(_undocumented(node), self.scoped(node, scopes))
                return [kind, self._target(node, node.name, scopes), *each(node.decorator_list), *header, body]
            case ast.ClassDef():
                header = each(node.type_params, node.bases, node.keywords, within=self.typed(node, scopes))
                body = self.of(self.class_body(node, scopes), self.scoped(node, scopes))
                name = [node.name, self._target(node, node.name, scopes)]
                return [kind, *name, *each(node.decorator_list), *header, body]
            case ast.TypeAlias():
                header = each(node.type_params, node.value, within=self.typed(node, scopes))
                return [kind, self.of(node.name, scopes), *header]
            case ast.Lambda():
                return [kind, self.of(node.args, scopes), self.of(node.body, self.scoped(node, scopes))]
            case ast.ListComp() | ast.SetComp() | ast.DictComp() | ast.GeneratorExp():
                first, *_ = node.generators
                parts = [getattr(node, f) for f in node._fields if f != "generators"]
                inner = [part for g in node.generators for part in (g.target, g is first or g.iter, g.ifs, g.is_async)]
                return [kind, self.of(first.iter, scopes), *each(*parts, *inner, within=self.scoped(node, scopes))]
            case ast.arg() | ast.TypeVar() | ast.ParamSpec() | ast.TypeVarTuple():
                return [
                    kind,
                    *each(*(getattr(node, f, None) for f in node._fields if f not in ("arg", "name", "type_comment"))),
                ]
            case ast.ExceptHandler() | ast.MatchAs() | ast.MatchStar():
                rest = (getattr(node, f) for f in node._fields if f != "name")
                return [kind, self._target(node, node.name, scopes), *each(*rest)]
            case ast.MatchMapping():
                return [kind, self._target(node, node.rest, scopes), *each(node.keys, node.patterns)]
            case ast.AST():
                return [kind, *each(*(v for f, v in ast.iter_fields(node) if f not in ("ctx", "type_comment")))]
        return node


def _settled(form: Any, token: Callable[[_Referent], Any]) -> Any:
    if isinstance(form, _Referent):
        return token(form)
    return [_settled(part, token) for part in form] if isinstance(form, list) else form


def _reads(form: Any) -> set[_Referent]:
    if isinstance(form, _Referent):
        return {form}
    return {read for part in form for read in _reads(part)} if isinstance(form, list) else set()


def _words(form: Any) -> set[str]:
    """Every string *form* spells, a name written as a string literal by that name."""
    match form:
        case str():
            return {form}
        case ["Constant", "str", str(spelled)]:
            return {ast.literal_eval(spelled)}
        case list():
            return {word for part in form for word in _words(part)}
    return set()


# A method under none but these runs only where something names it; any other decorator may hand it to a framework.
_CALLED_BY_NAME = (
    ["builtin", "property"],
    ["builtin", "classmethod"],
    ["builtin", "staticmethod"],
    ["import", "functools.cached_property"],
    ["import", "abc.abstractmethod"],
    ["import", "typing.override"],
)


def _named_off(form: Any, words: set[str]) -> Any:
    """A class's form less each method nothing names: not *words*, not the class's own statements, not a
    method kept. A field, a special method and a framework's hook run unnamed, so they stay."""
    match form:
        case ["ClassDef", *_, list(body)]:
            pass
        case _:
            return form
    unnamed: dict[int, Any] = {}
    for at, part in enumerate(body):
        match part:
            case ["FunctionDef" | "AsyncFunctionDef", ["attribute", str(name)], decorators, *_]:
                if not name.startswith(("__", "model_")) and all(d in _CALLED_BY_NAME for d in decorators):
                    unnamed[at] = part
    words = words | {w for at, part in enumerate(body) if at not in unnamed for w in _words(part)}
    while named := [at for at, part in unnamed.items() if part[1][1] in words]:
        words |= {w for at in named for w in _words(unnamed.pop(at))}
    return [*form[:-1], [part for at, part in enumerate(body) if at not in unnamed]]


def _by_closure(source: _PackageSource, fence: Collection[str], forms: Any) -> tuple[dict[_Referent, Any], list[Any]]:
    """Each package binding *forms* read, and each those read in turn, to what it is keyed by: a
    literal by its value; a binding of a *fence* module by the hash of its definition, its own reads
    keyed alike; any other, the engine's, by the hash of its definition alone, a class's less the methods
    none of those forms names (`_named_off`), every package read in it one blank hole: past that edge the
    trace vouches, so which binding stands in a hole is not keyed. Beside them, every form an id hashes."""
    tokens: dict[_Referent, Any] = {}
    defined: dict[_Referent, list[Any]] = {}
    engine: set[_Referent] = set()
    behind: list[Any] = []
    todo = _reads(forms)
    while todo:
        if (read := todo.pop()) in tokens or read in defined or read in engine:
            continue
        if (value := source.literal(read)) is not None:
            tokens[read] = value
        elif read.module in fence:
            defined[read] = source.definition(read)
            todo |= _reads(defined[read])
        else:
            engine.add(read)
    words = _words([forms, *defined.values()])
    for read in engine:
        kept = [_named_off(form, words) for form in source.definition(read)]
        behind.append(_settled(kept, lambda _: ["hole"]))
        tokens[read] = ["binding", stable_hash(behind[-1])]
    direct = {read: _reads(form) & defined.keys() for read, form in defined.items()}
    reached: dict[_Referent, set[_Referent]] = {}
    for read in direct:
        found, todo = {read}, {read}
        while todo:
            todo = {past for at in todo for past in direct[at]} - found
            found |= todo
        reached[read] = found
    # What a binding reads outside its own cycle reaches strictly less, so it is keyed before it.
    for read in sorted(reached, key=lambda r: len(reached[r])):
        if read in tokens:
            continue
        cycle = {at: ["cycle"] for at in reached[read] if read in reached[at]}
        keyed = tokens | cycle
        own = {at: _settled(defined[at], keyed.__getitem__) for at in cycle}
        whole = stable_hash(sorted(own.values(), key=json.dumps))
        behind += own.values()
        tokens |= {at: ["binding", stable_hash([whole, form])] for at, form in own.items()}
    return tokens, behind


def _unvouched(
    nodes: Iterable[Any], ran: set[int], path: str, form: _NormalForm, scopes: tuple[_Scope, ...], *, inside: bool
) -> list[Any]:
    """Each statement's `_NormalForm` under its nesting path, its bodies walked apart: every statement
    outside a function body, which runs at import whatever the run reached, and each one inside that
    the run never reached. A def keys its decorators and defaults, never its name, parameters or
    docstring: its body's behaviour is the trace. An error's message an un-run line raises is keyed,
    no prose: a refusal's words can reach a prompt. An import keys nothing: what it binds is keyed
    where a piece reads it."""
    keyed: list[Any] = []
    for node in nodes:
        if isinstance(node, _IMPORTS):
            continue
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            args = node.args
            header = [*node.decorator_list, *args.defaults, *filter(None, args.kw_defaults)]
            keyed += [[f"{path}def", form.of(e, scopes)] for e in header]
            keyed += _unvouched(_undocumented(node), ran, f"{path}def/", form, form.scoped(node, scopes), inside=True)
            continue
        bodies = [f for f in _BODIES if isinstance(getattr(node, f, None), list)]
        first = getattr(node, "lineno", None) or node.pattern.lineno
        last = getattr(node, "end_lineno", None) or node.body[-1].end_lineno
        if not (inside and any(at in ran for at in range(first, last + 1))):
            head = copy.copy(node)
            for field in bodies:
                setattr(head, field, [])
            keyed.append([path, form.of(head, scopes)])
        within = form.scoped(node, scopes) if isinstance(node, ast.ClassDef) else scopes
        for field in bodies:
            into = f"{path}{type(node).__name__}.{field}/"
            nested = form.class_body(node, scopes) if isinstance(node, ast.ClassDef) else getattr(node, field)
            keyed += _unvouched(nested, ran, into, form, within, inside=inside)
    return keyed


@contextlib.contextmanager
def traced(out: Path) -> Iterator[None]:
    """Files into *out* as the leg ends each package line a function of it ran, as PEP 669 reports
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
        # The leg's producer retires inside its trace, so its lines are filed too.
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


def coverage_by_package(homes: Iterable[Path]) -> list[str]:
    ran: defaultdict[str, set[int]] = defaultdict(set)
    for home in homes:
        for name, lines in ran_lines(home, recursive=True).items():
            ran[name] |= lines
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


def unreached(names: Sequence[str]) -> dict[str, tuple[str, ...]]:
    """Per optimizer, the member packages and manifest directories it neither imports nor resolves."""

    def owned(directory: Path) -> str | None:
        full = directory.resolve()
        return f"{full.relative_to(REPO).as_posix()}/" if full.is_relative_to(REPO) else None

    def package(member: object) -> str | None:
        # A toolkit kind's module is no member package: every optimizer reaches the toolkit (`shared`).
        source = Path(inspect.getfile(type(member))).parent
        return None if source == _OPTIMIZERS else owned(source)

    root = Root.from_env()
    owners = {d for member in NODE_MEMBERS.table.values() if (d := package(member))} | {
        d for n in optimizer_names(root) if (d := owned(optimizer_directory(root, n)))
    }

    def imports(files: Iterable[Path]) -> set[str]:
        hit: set[str] = set()
        for path in files:
            for target in imported_files(path):
                hit.update(d for d in owners if target.startswith(d))
        return hit

    # Only the optimizers package imports a member package (`gatehouse/layering.py::_IMPORTS_OPTIMIZER`).
    shared = imports(Path(optimizers.__file__).parent.glob("*.py"))
    out = {}
    for name in names:
        selected = select_optimizer(bench_choice(root, name), root)
        # A row's member by its class, never by the row's name: a manifest names its rows freely.
        named = [package(m) for m in selected.members] + [owned(d) for d in selected.directories]
        reached = shared | {d for d in named if d}
        todo = list(reached)
        while todo:
            fresh = imports((REPO / todo.pop()).rglob("*.py")) - reached
            reached |= fresh
            todo.extend(fresh)
        out[name] = tuple(sorted(owners - reached))
    return out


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


@dataclass(frozen=True)
class Leg:
    """One process of the offline run: the optimizer whose script it runs, its directory under that
    optimizer's workspace (its straight run's, `""`), the knobs it runs on, and what its failure
    names. Its directory is what a fact of `tests/journeys/` reads once the store files it."""

    optimizer: str
    dir: str
    knobs: tuple[str, ...]
    names: str


def leg_table(
    due: Sequence[str], *, first: str | None, potter: bool, unhealable: Sequence[str], pause_after: int, beside: bool
) -> list[Leg]:
    """The run's legs: each optimizer's straight run, then (*beside*) its warm legs and those beside
    them, *first*'s CLI legs, and potter's own where *potter*."""
    table = [Leg(name, "", (), "its straight run") for name in due]
    if not beside:
        return table
    warmly = (f"--hardness={REBASE_HARDNESS}",)
    walked = f"--pause-in-walk={pause_after + 1}"
    skip = (*warmly, f"--skip-at={SKIP_AT}")
    for name in due:
        table += [
            Leg(name, WARM, warmly, "its warm run"),
            Leg(name, PRESSED, (*warmly, "--press"), "its warm run pressed"),
        ]
        if name not in SWITCHES:
            table += [
                Leg(name, RESUMED, (*warmly, walked), "its warm run resumed"),
                Leg(name, PRESSED_RESUMED, (*warmly, "--press", walked), "its warm run pressed and resumed"),
                Leg(name, SKIPPED, skip, "a skip"),
                Leg(name, f"{SKIPPED}-{RESUMED}", (*skip, "--skip-resumed"), "a skip's resumed twin"),
            ]
        if potter and name in WORSE_ARM_GATES:
            table.append(Leg(name, WORSE_ARM, ("--worse-arm",), "an operator's arms worse than the line's"))
        if potter and name in STRICT_ELECTORS:
            after = (f"--cell-usd={CELL_USD}", f"--cap-at={AFTER_ARMS}")
            table.append(Leg(name, CAPPED_AFTER_ARMS, after, "a cap spent between a round's arms and its election"))
        if name in LOCKS_IN:
            table.append(Leg(name, SEEDED, ("--run-seed=1",), SEEDED))
        if name in unhealable:
            table.append(Leg(name, UNHEALED_LEG, ("--unhealed",), "scripted unhealed calls"))
    if first is not None:
        # A resume checks divergence only once a round past the origin closed; one leg stands for all.
        if pause_after:
            table.append(Leg(first, DIVERGED, (f"--pause-after={pause_after}", "--diverge"), "a diverged resume"))
        table.append(Leg(first, GATED, ("--gated",), "the origin gate"))
        replicas = ("--rounds=1", f"--origin-replicates={REPLICATES}")
        table.append(Leg(first, REPLICATED, replicas, "a replicated origin"))
        unread = (*replicas, "--unread-band")
        table.append(Leg(first, REPLICATED_UNREAD, unread, "a replicated origin whose second replicate stops"))
        why = "a second campaign replaying a reply and a cell whose send was dropped once"
        table.append(Leg(first, DROPPED_REPLAYED, ("--dropped-replayed",), why))
    if "potter" in due:
        table += potter_legs(potter=potter, warmly=warmly, pause_after=pause_after)
    return table


def paused_after(rounds: int) -> int:
    """The round a pausing leg of a *rounds*-round run pauses after: the first past the origin."""
    return min(1, rounds - 1)


def potter_legs(*, potter: bool, warmly: tuple[str, ...], pause_after: int) -> list[Leg]:
    """Potter's own legs: its pause inside a bench pass and its refusal there, a first launch lost at its arms gate,
    and its arms gate answered by a producer lost before its ack; and where *potter* (rounds past the one they pause
    at), its fork at every L2, its heals, its L4, its crossover, arrival order, lowered cap and metered account."""
    # Potter's warm line adopts past its origin, so its end pass grades a selection to pause in.
    benched = (*warmly, "--pause-in-bench")
    table = [
        Leg("potter", BENCHED, benched, "a pause inside a bench pass"),
        Leg("potter", BENCH_REFUSED, (*benched, "--refuse-in-bench"), "a refusal inside a bench pass"),
        # One round past its origin whatever the run's rounds, as `GATED`'s.
        Leg("potter", GATE_LOST, ("--gate-lost",), "a first launch lost at its arms gate"),
        Leg("potter", SERVED_PRESSES, ("--served-presses",), "the fork and start bodies the server serves"),
        Leg("potter", RESUMED_TAIL, ("--resumed-tail",), "a finished cycle's tail resumed on cursors"),
        Leg("potter", BANKED_ARMS, ("--banked-arms",), "a producer lost between an answer's bank and its ack"),
        Leg("potter", AUTHORED_ARM, ("--authored-arm",), "an arm the operator wrote"),
        Leg("potter", CRITERIA, ("--criteria",), "one dataset, two criteria"),
        Leg("potter", UPGRADED, ("--upgraded",), "a home the released engine wrote, landed and reset"),
        # A pass per crowned selection is the bench's, whichever optimizer crowned it, so potter's leg stands for all.
        Leg("potter", EVERY, (*warmly, "--bench-trigger=every_adoption"), "every adoption graded"),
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
    paused_at = f"--pause-after={pause_after}"
    crossed = (l1_host, "--charged", "--round-parts")
    # Pressed, so several rows' verdicts are out at once.
    judged = (*warmly, "--press", "--graded", "--varied-grades", "--graded-fitness")
    near_cap = (*warmly, "--press", "--graded", "--yes-no", f"--grader-lag={GRADER_LAG}")
    near_cap += (f"--cell-usd={GRADERS_CELL_USD:f}", f"--cap-usd={GRADERS_CAP_USD}")
    return [
        *table,
        # Only potter's L2 proposes a fork; its sixth round is the first whose fork is declined.
        Leg("potter", REBASED, ("--rebase", "--rounds=6"), "a line forking at every L2"),
        # Only potter's nodes answer structured, so only its calls climb the client's repair ladder.
        Leg("potter", HEALED, ("--heal",), "scripted heals"),
        # The L4 fixture's outer and inner optimizer are potter's.
        Leg("potter", f"{L4}-{L4_PIN}", (f"--l4={L4_PIN}",), "an L4 campaign"),
        Leg("potter", f"{L4}-authored", (f"--l4={L4_PIN}", "--authored-outer"), "an L4 outer's authored arm"),
        Leg(
            "potter",
            L4_LEVERS_REVERSED,
            (f"--l4={L4_PIN}", "--authored-outer", "--levers-reversed"),
            "an L4 outer's lever arms asked in the other order",
        ),
        Leg(
            "potter",
            f"{L4}-replayed",
            (f"--l4={L4_PIN}", "--replayed-outer"),
            "a second L4 campaign replaying the first's outer cells",
        ),
        Leg("potter", CROSSED, crossed, "crossover on"),
        Leg("potter", f"{CROSSED}-{RESUMED}", (*crossed, paused_at), "crossover resumed"),
        # On a warm ruler, whose block race catches an early arm up past its own walk.
        Leg("potter", f"{CROSSED}-l2", (l2_host, *warmly), "crossover hosted by L2"),
        Leg(
            "potter",
            L4_FORKED_RESUMED,
            (f"--l4-forked={L4_SMOKE}",),
            "an L4 outer's fork, paused after a round and resumed",
        ),
        Leg("potter", ARRIVED, arrival, "arrival order"),
        # A cell landed inside a pause is banked, so the resume replays one more than `RESUMED`'s.
        Leg("potter", STEPPED, (*warmly, walked, "--step"), "a cell landed inside a pause"),
        Leg("potter", CAPPED, (*capped, "--read-aside"), "a cap lowered under calls out, its set-aside read live"),
        Leg(
            "potter",
            UNPRICED,
            ("--unpriced", f"--cell-usd={CELL_USD}", "--read-aside"),
            "a metered account, its set-aside read live",
        ),
        Leg(
            "potter", CAPPED_UNMEASURED, (*capped, "--unmeasured-cost"), "a cap lowered under cells that report no cost"
        ),
        Leg(
            "potter",
            CAPPED_ROOM,
            (*capped, "--hold-room", "--capped-lag=1"),
            "a cap leaving a cell's hold of room under calls out",
        ),
        Leg(
            "potter",
            CAPPED_ROOM_APART,
            (*capped, "--hold-room", f"--capped-lag={CAPPED_LAG}"),
            "the same cap, its cells landing apart",
        ),
        Leg(
            "potter",
            HEALED_CUT,
            ("--heal-cut", "--bench-trigger=manual"),
            "a cut or errored reply re-asked, launched manual, its bench graded by the held-out ask",
        ),
        Leg(
            "potter",
            WEB_PRICED,
            ("--rounds=1", f"--web-usd={WEB_USD}", "--max-price"),
            "cells billing a web search, their solver's price capped",
        ),
        Leg("potter", RESUMED_EDITED, (*warmly, paused_at, "--edit-definition"), "a definition edited, paused"),
        Leg("potter", FORKED_ORIGINS, ("--forked-origins",), "forks off a crown, origin unmodified and edited"),
        Leg("potter", FORKED_DRIFTED, ("--forked-drifted",), "a steered fork resumed past a drift"),
        Leg("potter", COUPON_CLAMPED, ("--coupon-clamped",), "a cap raised past the account's coupon"),
        Leg("potter", LIMITS_MOVED, ("--limits-moved",), "token and round caps moved inside a round"),
        Leg("potter", RENAMED_ROWS, ("--renamed-rows",), "rows named apart from their members"),
        Leg("potter", CAPPED_GRADED, (*capped, "--graded"), "a graded run under a lowered cap"),
        Leg(
            "potter",
            L4_FORKED_IN_WALK,
            (f"--l4-forked={L4_SMOKE}", "--pause-in-walk=1"),
            "an L4 outer paused inside a round, its fork resumed",
        ),
        Leg(
            "potter",
            L4_RENAMED_ROWS,
            ("--l4-renamed-rows",),
            "an L4 outer over inner rows named apart from their members",
        ),
        Leg("potter", L4_MIXED, ("--l4-mixed",), "an L4 outer over two optimizers, pressed past its cells and cut"),
        Leg("potter", L4_SEAT_REFUSED, (f"--l4-seat-refused={L4_PIN}",), "an L4 seat's input removed at the gate"),
        Leg("potter", L4_SEAT_UNREACHED, (f"--l4-seat-unreached={L4_PIN}",), "an L4 seat's start finding no backend"),
        Leg("potter", ARM_UNANSWERED, ("--arm-unanswered",), "an arm its backend stops answering"),
        Leg("potter", GRADED_UNANSWERED, ("--graded-unanswered",), "two graded walks ended before a later one's rows"),
        Leg("potter", ARMS_UNREAD, ("--arms-unread",), "roots replaying cells no rate prices, capped"),
        Leg("potter", JOINED_VERDICT, ("--joined-verdict",), "campaigns minted apart, joined by edits"),
        Leg("potter", JOINED_NEEDS_ROWS, ("--joined-needs-rows",), "joined campaigns holding no rows out"),
        Leg("potter", ROOT_REFUSED_ALIKE, ("--root-refused-alike",), "a root graded apart from its campaign"),
        Leg(
            "potter",
            EVERY_JUDGE,
            (
                *(*warmly, "--every-judge", "--yes-no", "--varied-grades"),
                *("--varied-answers", "--varied-traces", "--whole-transcripts"),
            ),
            "every shipped judge and a yes/no one, on every answer and trace form, L1 reading each transcript whole",
        ),
        Leg(
            "potter",
            f"{GRADED_FITNESS}-{RESUMED}",
            (*judged, walked),
            "a judge's verdict as fitness, paused in a walk and resumed",
        ),
        Leg("potter", GRADE_LATE, ("--grade-late",), "a held-out grade refused, its ask answered once its pass closed"),
        Leg("potter", GRADERS_CAPPED, near_cap, "two graders a row near a cap"),
        Leg("potter", GRADERS_CAPPED_REVERSED, (*near_cap, "--graders-reversed"), "their replies in the other order"),
        Leg("potter", GRADED_LAGGED, (*judged, f"--grader-lag={GRADER_LAG}"), "that run whole, its verdicts late"),
    ]


def _wall_name(leg: Leg) -> str:
    return f"{leg.optimizer}/{leg.dir}"


def run_bounded(what: str, argv: Sequence[str], at: Path, *, root: Path, log: Path, wait_s: float) -> int:
    """A leg's process, run in *at* on the data root *root*, its output its *log*: its exit code. One still up at
    *wait_s* is ended, named by that log's last lines, and raises."""
    child = [sys.executable, __file__, *argv]
    with log.open("w", encoding="utf-8") as out:
        try:
            return subprocess.run(
                child, cwd=at, env=child_env() | leg_env(root), stdout=out, stderr=subprocess.STDOUT, timeout=wait_s
            ).returncode
        except subprocess.TimeoutExpired:
            lines = log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]
            said = "".join(f"\n  | {line}" for line in lines)
            print(f"{what} FAILED (past {wait_s:.0f}s, ended) -- {log}{said}")
            raise


# A leg's knobs, spelled once, in `Knobs`: but `framing`, which no leg drops, each is a flag a leg's call reads.
RUN_KNOBS = tuple(f.name for f in fields(Knobs) if f.name != "framing")


def leg_flags() -> list[tuple[str, dict[str, Any]]]:
    """The hidden flags a leg's process reads: each knob but the one `main` states with its help
    (`bench_trigger`), typed off its annotation, then the legs that are no `run_one`."""
    hints = get_type_hints(Knobs)
    flags: list[tuple[str, dict[str, Any]]] = []
    for knob in (f for f in fields(Knobs) if f.name in RUN_KNOBS and f.name != "bench_trigger"):
        kind = hints[knob.name]
        how: dict[str, Any] = (
            {"action": "store_true"}
            if kind is bool
            else {"type": next(t for t in (*get_args(kind), kind) if t is not type(None))}
        )
        flags.append((f"--{knob.name.replace('_', '-')}", how | {"default": knob.default}))
    return [
        *flags,
        ("--child", {}),
        ("--l4-forked", {"choices": (L4_SMOKE, L4_PIN)}),
        ("--rebase", {"action": "store_true"}),
        ("--gated", {"action": "store_true"}),
        ("--gate-lost", {"action": "store_true"}),
        ("--served-presses", {"action": "store_true"}),
        ("--resumed-tail", {"action": "store_true"}),
        ("--banked-arms", {"action": "store_true"}),
        ("--authored-arm", {"action": "store_true"}),
        ("--authored-outer", {"action": "store_true"}),
        ("--levers-reversed", {"action": "store_true"}),
        ("--replayed-outer", {"action": "store_true"}),
        ("--criteria", {"action": "store_true"}),
        *((f"--{flag.replace('_', '-')}", {"action": "store_true"}) for flag in STEERED_LEGS),
        ("--terminal", {"choices": ("new", "resume")}),
        ("--interrupts", {"type": int, "default": 0}),
        *((f"--{flag.replace('_', '-')}", {"choices": (L4_PIN,)}) for flag in SEAT_LEGS),
        ("--arms-unread", {"action": "store_true"}),
        *((f"--{flag.replace('_', '-')}", {"action": "store_true"}) for flag in MEMBERSHIP_LEGS),
        *((f"--{flag.replace('_', '-')}", {"action": "store_true"}) for flag in OPTIMIZER_LEGS),
    ]


# Potter's line, or an L4 outer's, steered through a door while it runs or stands, each leg by its flag.
STEERED_LEGS = {
    "l4_renamed_rows": run_l4_renamed_rows,
    "l4_mixed": run_l4_mixed,
    "forked_origins": run_forked_origins,
    "forked_drifted": run_forked_drifted,
    "coupon_clamped": run_coupon_clamped,
    "limits_moved": run_limits_moved,
}
# What joins a campaign or is refused it, each leg by its flag.
MEMBERSHIP_LEGS = {
    "joined_verdict": run_joined_verdict,
    "joined_needs_rows": run_joined_needs_rows,
    "root_refused_alike": run_root_refused_alike,
}
# What a leg runs on the optimizer it names, each by its flag.
OPTIMIZER_LEGS = {
    "dropped_replayed": run_dropped_replayed,
    "arm_unanswered": run_arm_unanswered,
    "graded_unanswered": run_graded_unanswered,
    "grade_late": run_grade_late,
    "worse_arm": run_worse_arm,
    "upgraded": run_upgraded,
}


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
            # The resume's process files both data roots: its own, and `new`'s as that verb left it.
            if args.terminal == "new":
                return
            file_derived(workspace / "new")
        elif args.child == CONTROLLED[2]:
            asyncio.run(run_refused_root(workspace, rows=args.rows))
        elif args.child in CONTROLLED:
            asyncio.run(
                run_controlled(workspace, rounds=args.rounds, rows=args.rows, foreign=args.child == CONTROLLED[0])
            )
        elif args.l4_forked:
            asyncio.run(run_l4_forked(workspace, args.l4_forked, rows=args.rows, pause_in_walk=args.pause_in_walk))
        elif args.rebase:
            asyncio.run(run_rebasing(workspace, rounds=args.rounds, rows=args.rows))
        elif args.gated:
            asyncio.run(run_gated(args.child, workspace, rows=args.rows))
        elif args.gate_lost:
            asyncio.run(run_gate_lost(workspace, rows=args.rows))
        elif args.served_presses:
            asyncio.run(run_served_presses(workspace, rows=args.rows))
        elif args.resumed_tail:
            asyncio.run(run_resumed_tail(workspace, rows=args.rows))
        elif args.banked_arms:
            asyncio.run(run_banked_arms(workspace, rows=args.rows))
        elif args.authored_arm:
            asyncio.run(run_authored_arm(workspace, rows=args.rows))
        elif args.criteria:
            asyncio.run(run_criteria(workspace, rows=args.rows))
        elif steered := next((run for flag, run in STEERED_LEGS.items() if getattr(args, flag)), None):
            asyncio.run(steered(workspace, rows=args.rows))
        elif args.l4:
            asyncio.run(
                run_l4(
                    workspace,
                    args.l4,
                    rows=args.rows,
                    authored=args.authored_outer,
                    reverse=args.levers_reversed,
                    replayed=args.replayed_outer,
                )
            )
        elif seated := next((flag for flag in SEAT_LEGS if getattr(args, flag)), None):
            asyncio.run(SEAT_LEGS[seated](workspace, getattr(args, seated), rows=args.rows))
        elif args.arms_unread:
            asyncio.run(run_roots(workspace, list(ARMS), rounds=1, rows=args.rows, unread=True))
        elif membership := next((run for flag, run in MEMBERSHIP_LEGS.items() if getattr(args, flag)), None):
            asyncio.run(membership(workspace, rows=args.rows))
        elif named := next((run for flag, run in OPTIMIZER_LEGS.items() if getattr(args, flag)), None):
            asyncio.run(named(args.child, workspace, rows=args.rows))
        else:
            knobs = Knobs(**{knob: getattr(args, knob) for knob in RUN_KNOBS})
            print(asyncio.run(run_one(args.child, workspace, rounds=args.rounds, rows=args.rows, knobs=knobs))[0])
    file_derived(workspace)


def file_derived(workspace: Path) -> None:
    """What every campaign a leg's data root holds derives (`campaign_derived`), filed once: beside
    each trace the leg wrote, its own and its arms', the campaign it served (`SERVED`); beside its data
    root, each campaign no trace serves, by its mint order among them; each file's canonical value,
    gzipped with no clock stamped so two builds file equal bytes, and its digest."""
    filed: dict[Path, dict[str, dict[str, Any]]] = {}
    served: set[tuple[Path, str]] = set()
    for trace in [workspace / TRACE, *workspace.glob(f"*/{TRACE}")]:
        if trace.is_file():
            # Its own or an output beside the data root of the leg that ran it, as a controlled arm's is.
            leg = next(w for w in trace.parents if data_root(w).is_dir())
            read = json.loads((trace.parent / SERVED).read_text(encoding="utf-8"))
            served.add((leg, read["campaign"]))
            _filed(filed.setdefault(trace.parent, {}), "", campaign_derived(leg, read["campaign"], read["cycles"]))
    if data_root(workspace).is_dir():
        campaigns = _stores_at(workspace).campaigns
        minted = sorted(
            (json.loads((cycles.parent / "campaign.json").read_text(encoding="utf-8"))["created_at"], campaign)
            for campaign in campaigns.list_campaign_ids()
            if (workspace, campaign) not in served
            for cycles in [min(campaigns.campaign_cycle_dirs(campaign)).parent]
        )
        for n, (_, campaign) in enumerate(minted):
            _filed(filed.setdefault(workspace, {}), f"campaign {n} ", campaign_derived(workspace, campaign, None))
    for at, values in filed.items():
        digests = {label: {n: stable_hash(v) for n, v in files.items()} for label, files in values.items()}
        (at / DERIVED).write_text(json.dumps(digests, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        dumped = json.dumps(values, sort_keys=True, ensure_ascii=False).encode()
        (at / DERIVED_VALUES).write_bytes(gzip.compress(dumped, mtime=0))


def _stores_at(leg: Path) -> Stores:
    """The stores over *leg*'s data root, read where the leg ran."""
    return build_stores(default_identity(), root=replace(Root.from_env(), home=data_root(leg)))


def _filed(into: dict[str, dict[str, Any]], prefix: str, values: dict[str, dict[str, Any]]) -> None:
    """*values* filed into a leg's, each label under *prefix*; two campaigns under one label refuse."""
    for label, files in values.items():
        if (named := f"{prefix}{label}") in into:
            raise SystemExit(f"offline run: two campaigns file derived values under {named!r}")
        into[named] = files


def campaign_derived(leg: Path, campaign: str, served: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    """What *campaign* in *leg*'s data root derives (`derived_files`; *served* what its trace served, `None`
    where no trace did), and each inner campaign it owns by its cell (`_inner_runs`: the key the trace's
    `decisions["inner"]` uses, never its id, which hashes the code), which names it as the world's asker."""
    stores = _stores_at(leg)
    runs = _inner_runs(stores)
    out = derived_files(
        min(stores.campaigns.campaign_cycle_dirs(campaign)).parent,
        _inner_ids(stores),
        {
            call: f"{cell} {label}"
            for _, cell, cycle in runs
            for call, label in _call_labels(_jsonl(cycle / ".runtime" / "cycle_events.jsonl")).items()
        },
        seat_names(stores, campaign),
        served,
    )
    inner = {cycle.parent: cell for outer, cell, cycle in runs if outer.campaign_id == campaign}
    for cycles, cell in sorted(inner.items(), key=lambda kv: kv[1]):
        _filed(out, f"cell {cell} ", derived_files(cycles, _inner_ids(stores), {}, {}, None))
    return out


def parser() -> argparse.ArgumentParser:
    """The run's flags: those picking which entries to build, then the hidden ones a leg reads."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "--optimizer", action="append", help="default: every installed optimizer, and the controlled entry beside them"
    )
    ap.add_argument(
        "--rounds", type=int, default=ROUNDS, help="budget.rounds per campaign; the interrupted legs run one"
    )
    ap.add_argument("--rows", type=int, default=ROWS, help="synthetic bank size")
    ap.add_argument("--digests", action="store_true", help="print the L4 identity digests")
    ap.add_argument(
        "--straight",
        action="store_true",
        help="each optimizer's straight entry alone: no resumed, interrupted, gated or forked leg",
    )
    ap.add_argument(
        "--bench-trigger",
        choices=get_args(BenchTrigger),
        default=BENCH_TRIGGER,
        help="`manual` runs every campaign as the default config does, files what it held before its bench "
        "(`READ`'s `manual`), then asks for it",
    )
    ap.add_argument(
        "--coverage", action="store_true", help="print, per package, the function-body lines every leg's process ran"
    )
    ap.add_argument(
        "--l4",
        nargs="?",
        const=L4_SMOKE,
        choices=(L4_SMOKE, L4_PIN),
        help="under --straight: the nested entry, an L4 campaign over inner runs on this `promptpotter-self` "
        f"member (bare: {L4_SMOKE}, the served world's), into potter's data root after its straight run",
    )
    for flag, how in leg_flags():
        ap.add_argument(flag, **how, help=argparse.SUPPRESS)
    return ap


def main() -> int:
    ap = parser()
    args = ap.parse_args()
    root = entry_root()
    if args.digests:
        print(json.dumps(digests(), indent=1))
        return 0
    if args.child:
        run_child_leg(args)
        return 0
    if args.l4 and not (args.straight and "potter" in (args.optimizer or ["potter"])):
        ap.error("--l4 nests into potter's straight run: pass it with --straight")

    check_every_treatment(root)
    if (tree := LastGreen.of_tree()) is None:
        raise SystemExit("offline run: git lists no tree, so no leg has a key to stand under")
    names = optimizer_names(home := Root.from_env())
    if strays := sorted(set(args.optimizer or ()) - set(names)):
        ap.error(f"--optimizer {', '.join(strays)}: no such optimizer under {home.home / 'optimizers'}")
    # The one fact a key needs from the engine, filed for every reader of this tree (`leg_store.py`).
    file_reach(tree, reach := Reach(tuple(names), unreached(names)))
    plan = planned(tree, asked_of(args), reach)
    t0 = time.monotonic()
    failed = build(tree, args, reach, plan)
    for name, entry in plan.entries().items():
        print(f"leg {name} {entry.home}")
    print(f"wall clock {time.monotonic() - t0:.0f}s")
    if args.coverage:
        print("\n".join(coverage_by_package({entry.home for entry in plan.entries().values()})))
    if any(failed.values()):
        return 1
    # The keys are the build's output, written by the one door that builds every default entry (the
    # gate's `offline-run`, which every engine reader runs after): no other run writes them, a
    # changed gate's nested-alone build among them.
    if not asked_of(args).default or plan.nested is None:
        return 0
    verdict = behaviour_keys(
        {name: entry.home for name, entry in plan.asked.items()}, workspace_of(NESTED, plan.nested)
    )
    if verdict != "refused":
        # A fixpoint: a reader whose tracked keys equal these needs no run (`leg_store.py::stands`).
        file_keys(plan)
    return int(verdict != "unchanged")


def asked_of(args: argparse.Namespace) -> EntriesAsked:
    """What the run's flags ask the store for."""
    optimizers = tuple(args.optimizer) if args.optimizer else None
    return EntriesAsked(optimizers, args.straight, args.l4, args.rounds, args.rows, args.bench_trigger)


def evict(old: Path) -> None:
    """A name its owner's order does not keep, removed under the owner's build lock; one the platform
    refuses (Windows, while another handle holds it) is named and left."""
    try:
        if old.is_dir():
            rmtree_robust(old)
        else:
            old.unlink()
    except OSError as exc:
        print(f"offline run: left {old}, which its owner keeps no more: {exc}", flush=True)


def build(tree: LastGreen, args: argparse.Namespace, reach: Reach, plan: Plan) -> dict[str, int]:
    """Every entry of *plan* the store lacks, and each straight entry one of them stands on, built in
    one pool under their locks; per name `Plan.entries` gives, how many of its legs' processes
    failed. An entry is filed (`Stored.file`) once every process of its legs exited 0, and only while
    its sources still read as keyed: a build cut short or outrun by an edit leaves no `BUILT`, so the
    next one starts it again. A straight entry is filed, and its lock dropped, as its straight run
    ends, so another tree's build standing on it waits out that run alone. An entry the store holds
    is filed as read (`unbuilt`). What it filed is judged by `tests/journeys/`, never here."""
    asked, stands = plan.entries(), plan.stands
    # A built entry is read as it stands, never behind a lock a sibling's build holds: only one this
    # run may build is locked, and asked again under its lock.
    every = needed(plan)
    entries = sorted({every[n] for n in unbuilt(every)}, key=lambda e: e.home)
    failed = dict.fromkeys(asked, 0)
    with contextlib.ExitStack() as held:
        locks = {entry.lock: held.enter_context(contextlib.ExitStack()) for entry in entries}
        for path, lock in locks.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            lock.enter_context(exclusive(path))
        due = [entry for entry in entries if not entry.built()]
        filed: set[Stored] = set()
        if not due:
            return failed
        for entry in due:
            if entry.home.exists():
                rmtree_robust(entry.home)
            entry.home.mkdir()
        end_children_with_this_process()

        def file_held(ran: Callable[[list[str]], bool], among: Mapping[str, Stored]) -> bool:
            """Each due entry of *among* whose legs *ran*, filed and unlocked; none where its sources moved."""
            if planned(tree, asked_of(args), reach) != plan:
                print("offline run: its sources moved while it built, so it files no entry")
                return False
            for entry in due:
                owned = [n for n, e in among.items() if e == entry]
                if owned and ran(owned):
                    for old in entry.file(owned, LABEL, due):
                        evict(old)
                    filed.add(entry)
                    if all(e in filed for e in due if e.lock == entry.lock):
                        locks[entry.lock].close()
            return True

        legs = run_legs(args, due, plan, failed)
        straight = next(legs)
        standing = file_held(lambda owned: set(owned) <= straight, stands)
        for _ in legs:  # the rest of the pool
            pass
        if standing:
            file_held(lambda owned: not any(failed[n] for n in owned), asked)
    return failed


def run_legs(args: argparse.Namespace, due: Sequence[Stored], plan: Plan, failed: dict[str, int]) -> Iterator[set[str]]:
    """The legs of the entries *due*, in one pool: each straight run into its straight entry, every
    other leg into its full or controlled entry; once a straight run exited 0, its workspace is
    copied into each entry standing on it, and the nested entry's L4 leg run into potter's copy. Counts
    each process that failed in *failed*, the nested entry's L4 leg under `NESTED`; yields, once the straight runs ended and were copied, the
    workspaces whose straight run exited 0, then runs the rest of the pool out."""
    # One workspace each: a shared archive and δ ruler let one optimizer's run move another's.
    child_args = ["--rows", str(args.rows), "--bench-trigger", args.bench_trigger]
    asked, stands, nested = plan.asked, plan.stands, plan.nested if plan.nested in due else None
    # Each straight entry a run stands on: a full entry's, and potter's under the nested entry alone.
    bases = stands | {n: e for n, e in asked.items() if e.kind == STRAIGHT}
    pause_after = paused_after(args.rounds)

    def table(kind: str) -> list[Leg]:
        owned = [n for n, e in asked.items() if e.kind == kind and e in due]
        full = kind == FULL
        return leg_table(
            owned,
            first=CLI_HOST if full and CLI_HOST in owned else None,
            # Potter's own legs need rounds past the one they pause at.
            potter=pause_after > 0,
            # Each script answers a call of the first two rounds invalid on every send.
            unhealable=[n for n in owned if n in UNHEALED] if args.rounds > 1 else [],
            pause_after=pause_after,
            beside=full,
        )

    def workspace(leg: Leg) -> Path:
        entry = stands[leg.optimizer] if not leg.dir and leg.optimizer in stands else asked[leg.optimizer]
        return entry.home / leg.optimizer / leg.dir

    # The pool takes its legs first in, first out, so the longest go first, by each one's last wall:
    # queued last, a long leg holds the run's tail on a few workers while the rest idle.
    walls = Walls.read(clone_cache() / LEG_STORE / WALLS)
    began = time.monotonic()
    straights = [Leg(n, "", (), "its straight run") for n, e in stands.items() if e in due]
    straights = sorted([*straights, *table(STRAIGHT)], key=lambda leg: -walls.of(_wall_name(leg)))
    rest = [leg for leg in table(FULL) if leg.dir] + table(CONTROLLED_KIND)
    rest.sort(key=lambda leg: -walls.of(_wall_name(leg)))
    cli = CLI_HOST in asked and asked[CLI_HOST].kind == FULL and asked[CLI_HOST] in due
    pool = ThreadPoolExecutor(RamBudget.read().offline_run_children(at_once(plan, due, OFFLINE_RUN_WIDEST)))

    def timed(leg: Leg, argv: list[str], at: Path, root: Path) -> int:
        """Its wall filed only where it exited 0: a failed leg's measures no build."""
        started = time.monotonic()
        if not (rc := run_bounded(_wall_name(leg), argv, at, root=root, log=at / "run.log", wait_s=LEG_WAIT_S)):
            walls.ran(_wall_name(leg), time.monotonic() - started)
        return rc

    home = Root.from_env()
    # An optimizer no package ships runs from this install's own folder, laid into each leg's data root.
    own = {n: d for n in optimizer_names(home) if not (d := optimizer_directory(home, n)).is_relative_to(PACKAGE_ROOT)}

    def spawn(leg: Leg, at: Path, *, into: Path | None = None) -> tuple[Leg, Path, Future[int]]:
        """*into* is the workspace whose data root it runs in: its own, unless named."""
        at.mkdir(parents=True)
        if leg.optimizer in own:
            shutil.copytree(
                own[leg.optimizer], data_root(into or at) / "optimizers" / leg.optimizer, dirs_exist_ok=True
            )
        argv = ["--child", leg.optimizer, f"--rounds={args.rounds}", *child_args, *leg.knobs]
        return leg, at, pool.submit(timed, leg, argv, at, data_root(into or at))

    def ran(legs: Sequence[tuple[Leg, Path, Future[int]]], owner: str | None = None) -> None:
        for leg, at, child in legs:
            past = isinstance(child.exception(), subprocess.TimeoutExpired)
            if past or child.result():
                said = "past its bound" if past else f"exit {child.result()}"
                print(f"{leg.optimizer}: {leg.names}: FAILED ({said}) -- {at / 'run.log'}")
                failed[owner or leg.optimizer] += 1

    def terminal(at: Path, verb: str, interrupts: int) -> int:
        """A real CLI under Ctrl+C; a verb past `TERMINAL_WAIT_S` files no exit code, and its leg stops there."""
        flags = (f"--terminal={verb}", f"--interrupts={interrupts}")
        argv = ["--child", CLI_HOST, f"--rounds={TERMINAL_ROUNDS}", *child_args, *flags]
        what, log = f"{CLI_HOST}: {at.name}: {verb}", at / f"{verb}.log"
        return run_bounded(what, argv, at, root=data_root(at), log=log, wait_s=TERMINAL_WAIT_S)

    first = [spawn(leg, workspace(leg)) for leg in straights]
    stopped = []
    if cli:
        (host := asked[CLI_HOST].home / CLI_HOST).mkdir(parents=True, exist_ok=True)
        stopped = [pool.submit(interrupted, terminal, host / leg, count) for count, leg in INTERRUPTED.items()]
    second = [spawn(leg, workspace(leg)) for leg in rest]
    ran(first)
    held = {leg.optimizer for leg, _, _ in first if not failed[leg.optimizer]}
    held |= {n for n, e in bases.items() if e not in due}
    # A straight run stands, exited 0, before an entry standing on it reads it.
    for name, base in stands.items():
        if name in held and asked[name] in due:
            shutil.copytree(base.home / name, asked[name].home / name, dirs_exist_ok=True)
    # After the straight run, never beside it: two processes would land one root at entry.
    outers: list[tuple[Leg, Path, Future[int]]] = []
    if nested and "potter" in held:
        shutil.copytree(bases["potter"].home / "potter", root := nested.home / "potter", dirs_exist_ok=True)
        outer = Leg("potter", L4, (f"--l4={args.l4 or L4_SMOKE}",), "the nested entry's L4 campaign")
        outers.append(spawn(outer, root / L4, into=root))
    elif nested:
        failed[NESTED] += 1  # its straight run failed, so it has nothing to nest in
    yield held
    ran(second)
    ran(outers, NESTED)
    for pair in stopped:
        # A verb past its bound is named by `run_bounded`, and failed here as `ran` fails a pool leg.
        if isinstance(pair.exception(), subprocess.TimeoutExpired):
            failed[CLI_HOST] += 1
        else:
            pair.result()
    pool.shutdown()
    # The gate's `offline-run` wall is the default run's cold build, green: a hit or a part measures less.
    cold = {*plan.entries().values(), *stands.values()} <= set(due)
    if cold and not args.optimizer and not args.straight and not any(failed.values()):
        walls.ran(OFFLINE_RUN, time.monotonic() - began)
    walls.file()


if __name__ == "__main__":
    sys.exit(main())
