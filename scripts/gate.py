import sys
import tomllib
from pathlib import Path


def _refuse_below_floor() -> None:
    """Below `requires-python`, one line naming the floor and the command that builds the locked env,
    before an import that needs the floor's runtime (3.14's lazy annotations, in `processes.py`)."""
    pyproject = (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    floor = tomllib.loads(pyproject)["project"]["requires-python"].removeprefix(">=")
    if sys.version_info < tuple(int(part) for part in floor.split(".")):
        raise SystemExit(
            f"gate: Python {floor} is the floor, and {sys.executable} is {sys.version.split()[0]}; "
            "run: uv run --frozen --inexact python scripts/gate.py"
        )


_refuse_below_floor()

import argparse
import ast
import contextlib
import dataclasses
import fnmatch
import http.client
import json
import logging
import os
import posixpath
import re
import shutil
import socket
import subprocess
import sysconfig
import tempfile
import threading
import time
import urllib.parse
from collections import Counter
from collections.abc import Callable, Iterator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import cache
from importlib import metadata
from typing import Any, Literal, Self
from urllib.request import url2pathname

import yaml
from last_green import ENGINE_RUNTIME, OFFLINE_RUN, OFFLINE_RUN_READS, LastGreen, digest, reads
from processes import (
    OFFLINE_RUN_CAP_MB,
    OFFLINE_RUN_WIDEST,
    REPO,
    Outcome,
    alive,
    branch_base,
    clone_cache,
    clone_root,
    close_job,
    end_children_with_this_process,
    free_mb,
    git,
    long_path,
    metered,
    open_job,
    queue_behind_siblings,
    run,
)

logger = logging.getLogger(__name__)

_WEBAPP = REPO / "webapp"
# The clone's one venv: a worktree or an index's checkout reads it in place, so it builds none.
_PINNED = clone_root() / ".venv"
_REEXEC = "PROMPTPOTTER_GATE_REEXEC"

_LINTED = (".ts", ".tsx", ".js", ".jsx", ".mjs")
# Anything else under `webapp/` is in no module graph, so it narrows nothing.
_WEB_MODULES = ("webapp/app/", "webapp/components/", "webapp/lib/")


@dataclass(frozen=True)
class Selection:
    # What moved: the index's paths under `--staged`, the tree's under `--changed`; both sides of a
    # rename, a delete included, as either selects checks. `None` is the whole tree.
    changed: tuple[str, ...] | None = None
    # ``None`` is the whole check.
    narrowed: tuple[str, ...] | None = None
    # Every check is commit-tier, so this gate runs beside a sibling's rather than queuing.
    unqueued: bool = False
    # The run `walk-world` builds and `walk` serves a copy of, under that check's key: `None` only
    # where git lists no tree to key it on.
    walk_world: Path | None = None
    # The base home `equals-main` reads the offline run against (`--against`).
    against: Path | None = None
    # `equals-main` judges the derived files' verdict too (`--derived`), not decisions alone.
    derived: bool = False
    # What reading the tree decided, said once the run is in its locked env (the re-exec reads it again).
    note: str = ""

    @property
    def world(self) -> Path:
        """The walk world, which nothing builds, prunes or walks under no key."""
        if self.walk_world is None:
            raise RuntimeError("git lists no tree, so the walk world has no key to stand under")
        return self.walk_world

    @classmethod
    def build(cls, staged: bool, changed: bool) -> Self:
        if changed:
            _, untracked = git("ls-files", "-o", "--exclude-standard")
            moved = [path for row in _name_status("HEAD") for path in row[1:]]
            fresh = [*filter(None, untracked.split("\n"))]
            note = ""
            if not moved and not fresh:
                # A clean tree changed nothing since HEAD, so a committed link is read against
                # where its branch left the line it was cut from.
                ref, base = branch_base()
                note = f"gate --changed: tree clean, reading against merge-base {base[:9]} with {ref}"
                moved = [path for row in _name_status(base) for path in row[1:]]
            return cls((*moved, *fresh), note=note)
        if not staged:
            return cls()
        return cls(tuple(path for row in _name_status("--cached") for path in row[1:]))


def _name_status(against: str) -> list[list[str]]:
    """``[status, path]``, or ``[status, old, new]`` for a rename: both sides moved."""
    _, out = git("diff", against, "--name-status", "--diff-filter=ACMRD")
    return [line.split("\t") for line in out.splitlines() if line]


def _py(*args: str) -> list[str]:
    return [sys.executable, "-m", *args]


def _node(exe: str, *args: str) -> list[str]:
    # Windows ships npm/npx as .cmd shims, which subprocess will not find bare.
    return [shutil.which(exe) or exe, *args]


def _ts_types(_sel: Selection) -> Outcome:
    rc, out = run([sys.executable, "-X", "utf8", "scripts/build_ts_types.py"], REPO)
    return (rc, out) if rc else _rewrote(out)


def _rewrote(out: str) -> Outcome:
    # Every regenerator writes through `processes.py::replace_changed` and names each output on a
    # line, `wrote` where it moved and `unchanged` where it did not: a run naming none is unjudged.
    lines = out.splitlines()
    if not any(line.startswith(("wrote ", "unchanged ")) for line in lines):
        return 1, "named no output on a `wrote|unchanged` line, so nothing judged what it wrote."
    stale = [line[len("wrote ") :] for line in lines if line.startswith("wrote ")]
    return (1, f"{', '.join(stale)} stale — regenerated in {REPO}; re-run to confirm.") if stale else (0, "")


def _scan(files: Sequence[Path], needle: re.Pattern[str]) -> list[str]:
    hits = []
    for path in files:
        rel = path.relative_to(REPO).as_posix()
        # Not `splitlines()`: it breaks on five of the characters `_CONTROL_CHAR` hunts.
        for num, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if needle.search(line):
                hits.append(f"{rel}:{num}: {line.strip()}")
    return hits


def _sources(root: Path, *patterns: str) -> list[Path]:
    return sorted(p for pattern in patterns for p in root.rglob(pattern))


_OPTIMIZERS = REPO / "promptpotter/application/optimizers"
# Every package under `optimizers/`: one reached from outside binds the bench to an optimizer.
_IMPORTS_OPTIMIZER = (
    "",
    tuple(f"application/optimizers/{p.name}/" for p in sorted(_OPTIMIZERS.iterdir()) if (p / "__init__.py").is_file()),
    "application/optimizers/",
)
# `auth.py` is exempt: the Identity adapter, whose subject is the infrastructure it wraps.
_ROUTER_IMPORTS_INFRASTRUCTURE = ("presentation/api/routers/", ("infrastructure/",), "presentation/api/routers/auth.py")
# `api/` is held by the router rule alone: its deps and middleware are the Identity adapter's seam;
# the admin bot rings the operator's channel itself (`infrastructure/outbound.py::notify_operator`).
_PRESENTATION_IMPORTS_INFRASTRUCTURE = (
    "presentation/",
    ("infrastructure/",),
    ("presentation/api/", "presentation/admin_bot.py"),
)
_LAYERING: tuple[tuple[str, tuple[str, ...], str | tuple[str, ...]], ...] = (
    _ROUTER_IMPORTS_INFRASTRUCTURE,
    _PRESENTATION_IMPORTS_INFRASTRUCTURE,
    _IMPORTS_OPTIMIZER,
)
_APP = "application/"
# The import ladder, the one order of the package's modules: a module imports only the ranks before
# its own, and sits on the rank of the longest entry naming it (a file, or a package ending in `/`).
# A module no entry names fails `layering`. An import against the order is counted, never failed
# (`ladder_edges` in `complexity_ledger.py`, which no change may raise), except one that leaves its
# layer (`_LAYER_HEADS`), which fails.
_LADDER: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("shared", ("shared/", "__init__.py")),
    ("domain", ("domain/",)),
    ("config", ("config/",)),
    # The store and the infrastructure files beside it.
    ("store", ("infrastructure/",)),
    ("llm", ("infrastructure/llm/",)),
    ("projections", ("infrastructure/projections/", "infrastructure/backend.py")),
    # The table of every file under the data root names each file's reader, llm's included.
    ("data root", ("infrastructure/data_root.py",)),
    # A connector implements `domain/connector.py::CellConnector`, so nothing below names it.
    ("connectors", ("connectors/",)),
    # Grading: what a grade, a race and a round's statistics are, no run needed.
    (
        "G",
        (
            *(
                f"{_APP}scoring/{m}"
                for m in (
                    "formula/",
                    "judges/",
                    "classification.py",
                    "evaluators.py",
                    "paired.py",
                    "race_protocol.py",
                    "row_diagnostics.py",
                    "round_analysis.py",
                )
            ),
            *(f"{_APP}intelligence/{m}.py" for m in ("rasch", "adaptive_queue_mechanism")),
        ),
    ),
    ("A0 contract", (f"{_APP}optimizer_contract.py",)),
    # Which values, which optimizer, which bank: the dataset READERS, while `datasets/` sits on two ranks;
    # a free account's tier is a layer the resolution lays.
    (
        "A1 resolution",
        (
            *(f"{_APP}{m}.py" for m in ("pipeline_resolve", "optimizer_manifest", "config_map", "free_tier")),
            *(
                f"{_APP}datasets/{m}.py"
                for m in (
                    "loaders",
                    "authored",
                    "prompts",
                    "tabular_ingest",
                    "draft_campaign",
                    "startability",
                    "draft_build",
                    "origin_readiness",
                )
            ),
        ),
    ),
    # May it start; how it stops.
    (
        "A2 admission",
        (f"{_APP}jobs/", *(f"{_APP}{m}.py" for m in ("run_stop", "run_phase_control", "account", "release_notice"))),
    ),
    ("A3 session", (f"{_APP}session.py",)),
    ("A4 measuring", (f"{_APP}scoring/", f"{_APP}intelligence/", f"{_APP}mask/")),
    ("A5 bench", (f"{_APP}bench/",)),
    ("A6 INIT", (f"{_APP}initialization/", *(f"{_APP}{m}.py" for m in ("origin", "preflight")))),
    ("A7 loop", (f"{_APP}runner/",)),
    # The doors, and beside them what sits outside the backbone: views, evidence, the served shapes,
    # the dataset EDITORS and the reads only a door or presentation imports. Members sit here too,
    # held to `_MEMBER_FENCE` instead.
    (
        "A8 doors and outside",
        (
            *(
                f"{_APP}{p}/"
                for p in ("commands", "inner", "optimizers", "maintenance", "views", "evidence", "datasets")
            ),
            *(
                f"{_APP}{m}.py"
                for m in (
                    "embedded_run",
                    "worker",
                    "served_dashboard",
                    "hierarchy_listing",
                    "hierarchy_subtree",
                    "pipeline_responses",
                    "account_activity",
                    "app_visits",
                    "backend_listing",
                    "browser_sign_in",
                    "bulletins",
                    "caller",
                    "command_reading",
                    "cycle_addressing",
                    "cycle_files",
                    "cycle_reads",
                    "exhibit",
                    "first_run",
                    "head_to_head_price",
                    "health",
                    "host_surface",
                    "library",
                    "notices",
                    "origin_listing",
                    "path_patch",
                    "read_params",
                    "read_workers",
                )
            ),
        ),
    ),
    ("presentation", ("presentation/", "main.py", "__main__.py")),
)
# The rank each layer opens at: `shared/`, `domain/`, `config/`, `infrastructure/` with the
# connectors, `application/`, presentation.
_LAYER_HEADS = ("shared", "domain", "config", "store", "G", "presentation")
_MEMBERS = f"{_APP}optimizers/"
# What a member (`optimizers/**`, and the example plugin) may import: `shared`, `domain`, `config`'s
# types (a setting reaches it through the face, so never `_MEMBER_BARRED`), the grading rank, the
# contract, the toolkit (`optimizers/`' top-level modules and `variation/`) and its own built-in's
# package. Each other import is a `ladder_edges` edge.
_MEMBER_FENCE = (
    "shared/",
    "domain/",
    "config/",
    *dict(_LADDER)["G"],
    f"{_APP}optimizer_contract.py",
    f"{_MEMBERS}variation/",
)
_MEMBER_BARRED = ("config/settings.py",)
# The knots the backbone's moves cut, one row each by the files on its two ends: `ladder_edges
# --edges` prints each edge under its row, so a move sees which it cut and deletes a row it emptied.
_LADDER_KNOTS: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
    (
        "a held-out pass opens its own diagnostic",
        (f"{_APP}bench/held_out.py",),
        (f"{_APP}initialization/scoring_scope.py",),
    ),
    ("the store writes the dashboard", ("infrastructure/store/",), ("infrastructure/projections/live_dashboard.py",)),
    ("`datasets/` on two ranks", (f"{_APP}datasets/",), ("",)),
)


def _modules(prefix: str, *names: str) -> tuple[str, ...]:
    return tuple(f"{prefix}{name}.py" for name in names)


_STORE, _LLM = "infrastructure/store/", "infrastructure/llm/"
# The seven pieces (`docs/decisions.md` § 0013) in their order: imports point inward, toward Host. A
# piece is a list of paths across the layers, since a rank holds several (`domain/` all seven); a
# module sits in the piece of the longest entry naming it, and one no entry names fails `layering`.
# An import against the order is counted, never failed (`piece_edges` in `complexity_ledger.py`,
# which only falls). Records sits second: the archive and the logs are the port every piece files to.
_PIECES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "Host",
        (
            "shared/",
            "__init__.py",
            "config/",
            *_modules("domain/", "strict_model", "job", "run_handles", "cycle_paths", "records/box"),
            *_modules("infrastructure/", "heartbeat", "holders", "producer_lock", "power", "docker_host", "outbound"),
            *_modules("infrastructure/", "data_root"),
            *_modules(_STORE, "io", "doc", "root", "private_root", "file_kinds", "layout"),
            f"{_APP}jobs/",
            f"{_APP}maintenance/",
        ),
    ),
    (
        "Records",
        (
            *_modules("domain/", "archive_row", "measurement_provenance", "record_kinds", "wire_record"),
            "domain/records/__init__.py",
            "infrastructure/ledger.py",
            *_modules(_STORE, "measurement_archive", "archive_queries", "log", "command_log", "stores"),
            f"{_APP}maintenance/archive_maintenance.py",
        ),
    ),
    (
        "Accounts",
        (
            *_modules("domain/", "account_words", "activity", "free_tier_file", "dataset_name"),
            *_modules("domain/", "visit_device", "bulletin"),
            "domain/records/workspace.py",
            "infrastructure/identity/",
            "infrastructure/dataset_hub.py",
            *_modules(_STORE, "account", "account_packs", "account_trail", "user_store", "tenant_dataset_store"),
            *_modules(_STORE, "dataset_access", "draft_store", "visit_records", "session_pointer"),
            *_modules(_APP, "account", "free_tier", "caller", "exhibit"),
        ),
    ),
    (
        # The book and its admission (backbone-v2 § How it lands, wave 5).
        "Money",
        (
            *_modules("domain/", "money_admit", "money_fold", "money_text", "spend", "spend_rollup", "records/money"),
            *_modules(_LLM, "pricing", "spend_book", "wallet"),
            *_modules(_STORE, "account_spend", "wallet_store"),
            *_modules(f"{_APP}jobs/", "install_spend", "quota", "launcher/admission"),
        ),
    ),
    (
        # Every tunable thing: a user's pipeline (a dataset is one and its rows), every optimizer, the
        # grading rank, the model-provider port and the optimizer contract's vocabulary a member reads.
        "Pipelines",
        (
            *_modules(
                "domain/",
                *("pipeline_manifest", "pipeline_overlay", "pipeline_params", "pipeline_parsing", "pipeline_schema"),
                *("optimizer_template", "opt_search_point", "search_point", "prompt_block", "scoring", "scoring_spec"),
                *("judges", "validators", "connector", "backend", "crowning_bar", "treatment", "value_tree", "kinds"),
                *("round", "arms", "paired_reading", "pool", "optimizer_state", "campaign_config", "layer_fold"),
                *("phase_acts", "failures", "bank", "dataset_source", "dataset_start", "checkin_draft", "draft_edit"),
                *("records/llm_calls", "records/provider"),
            ),
            _LLM,
            "infrastructure/backend.py",
            "connectors/",
            *dict(_LADDER)["G"],
            *_modules(_APP, "optimizer_contract", "pipeline_resolve", "optimizer_manifest", "config_map", "library"),
            f"{_APP}path_patch.py",
            f"{_APP}optimizers/",
            f"{_APP}datasets/",
        ),
    ),
    (
        "Runs",
        (
            *_modules(
                "domain/",
                *("round_audit", "round_diagnostics", "round_health", "cycle_line", "cycle_result", "cycle_state"),
                *("cycle_index", "cell_fold", "cell_rows", "cell_terms", "arm_reading", "bench", "phases", "stop"),
                *("pass_kinds", "run_mode", "run_standing", "fork", "fitness_fold", "origin_panel", "ruler"),
                *("origin_provenance", "verification", "results_health", "campaign", "hierarchy"),
                *("records/decision", "records/lineage", "records/partition", "records/passes", "records/rounds"),
                *("records/run_phase", "records/run_wiring"),
            ),
            "domain/l4/",
            *_modules("infrastructure/", "run_scope", "run_state"),
            # A run's reads are its folds over the archive and the logs, not the archive's.
            *_modules(_STORE, "campaign_store", "ruler_store", "read_model", "lineage_queries", "family_ray_queries"),
            *(f"{_APP}{p}/" for p in ("scoring", "intelligence", "mask", "bench", "initialization", "runner", "inner")),
            *_modules(_APP, "session", "origin", "preflight", "run_stop", "run_phase_control"),
        ),
    ),
    (
        # The catalogue of commands, reads and refusals, and every door that puts it into words.
        "Control",
        (
            *_modules("domain/", "command_effects", "command_events", "command_kinds", "command_payloads", "refusal"),
            *_modules("domain/", "said", "narration", "dashboard_fold", "dashboard_rows", "projection_envelope"),
            *_modules("domain/", "read_inputs", "candidate_diff", "head_to_head_plan", "export"),
            # Views are projections.
            "infrastructure/projections/",
            *(f"{_APP}{p}/" for p in ("commands", "views", "evidence")),
            f"{_APP}maintenance/landing.py",
            *_modules(_APP, "embedded_run", "worker", "health", "host_surface", "read_workers", "read_params"),
            *_modules(_APP, "served_dashboard", "hierarchy_listing", "hierarchy_subtree", "pipeline_responses"),
            *_modules(_APP, "account_activity", "app_visits", "backend_listing", "browser_sign_in", "bulletins"),
            *_modules(_APP, "command_reading", "cycle_addressing", "cycle_files", "cycle_reads", "first_run"),
            *_modules(_APP, "head_to_head_price", "notices", "origin_listing", "release_notice"),
            "presentation/",
            "main.py",
            "__main__.py",
        ),
    ),
)


def _placed(rel: str, table: tuple[tuple[str, tuple[str, ...]], ...] = _LADDER) -> int | None:
    """*rel*'s row on *table* (`_LADDER` or `_PIECES`), by the longest entry naming it."""
    found = [
        (len(entry), at)
        for at, (_, entries) in enumerate(table)
        for entry in entries
        if rel == entry or (entry.endswith("/") and rel.startswith(entry))
    ]
    return max(found)[1] if found else None


def _without_code(path: Path) -> bool:
    body = ast.parse(path.read_text(encoding="utf-8")).body
    return all(isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) for s in body)


def _package_imports() -> dict[str, set[str]]:
    """Each package file's imported package files, named under `promptpotter/`, function bodies and
    `TYPE_CHECKING` included: a layer a type crosses is crossed."""
    # A check runs in the pinned venv; this module's own imports also run under the bare one.
    from promptpotter.shared.import_walk import imported_files

    package = REPO / "promptpotter"
    return {
        path.relative_to(package).as_posix(): {target.removeprefix("promptpotter/") for target in imported_files(path)}
        for path in _sources(package, "*.py")
    }


def _counted(walked: dict[str, set[str]]) -> set[str]:
    """*walked*'s modules an import can end at. A package `__init__` holding no code is none: naming
    a submodule names it too, and it runs nothing."""
    return {rel for rel in walked if not (rel.endswith("__init__.py") and _without_code(REPO / "promptpotter" / rel))}


def pieces(imports: dict[str, set[str]] | None = None) -> tuple[list[str], list[tuple[str, str]]]:
    """The package's modules `_PIECES` does not place, and the imports against the piece order (each
    file pair once): those whose target sits in a piece after its source's."""
    walked = _package_imports() if imports is None else imports
    counted = _counted(walked)
    piece = {rel: at for rel in counted if (at := _placed(rel, _PIECES)) is not None}
    against = sorted((s, t) for s in piece for t in walked[s] if t in piece and piece[t] > piece[s])
    return sorted(counted - piece.keys()), against


def piece_pairs(edges: list[tuple[str, str]]) -> dict[str, list[str]]:
    """*edges* under their pieces' pair, the most crowded pair first."""
    rows: dict[str, list[str]] = {}
    for source, target in edges:
        ends = [_PIECES[at][0] for at in (_placed(source, _PIECES), _placed(target, _PIECES)) if at is not None]
        rows.setdefault(" -> ".join(ends), []).append(f"{source} -> {target}")
    return dict(sorted(rows.items(), key=lambda row: -len(row[1])))


def ladder(imports: dict[str, set[str]] | None = None) -> tuple[list[str], list[str], list[tuple[str, str]]]:
    """The package's modules `_LADDER` does not place; the imports leaving their layer; and the
    imports against the ladder (each file pair once), a member's being each one `_MEMBER_FENCE`
    bars."""
    from promptpotter.shared.import_walk import package_imports, package_modules

    walked = _package_imports() if imports is None else imports
    counted = _counted(walked)
    rank = {rel: at for rel in counted if (at := _placed(rel)) is not None}
    edges = {rel: walked[rel] & counted for rel in counted}
    files = package_modules(REPO)
    for path in _sources(REPO / "examples/optimizer-plugin", "*.py"):
        named = {files[n].removeprefix("promptpotter/") for n in package_imports(path)}
        edges[path.relative_to(REPO).as_posix()] = named & counted
    heads = [at for at, (name, _) in enumerate(_LADDER) if name in _LAYER_HEADS]

    def layer(rel: str) -> int:
        return sum(at <= rank[rel] for at in heads)

    def against(source: str, target: str) -> bool:
        if source.startswith((_MEMBERS, "examples/")):
            own = _MEMBERS + source[len(_MEMBERS) :].partition("/")[0] + "/"
            toolkit = target.startswith(_MEMBERS) and "/" not in target[len(_MEMBERS) :]
            fenced = toolkit or target.startswith((*_MEMBER_FENCE, own))
            return target in _MEMBER_BARRED or not fenced
        return rank[target] > rank[source]

    pairs = sorted(
        (s, t) for s, targets in edges.items() if s in rank or s.startswith("examples/") for t in targets if t in rank
    )
    crossings = [
        f"{s} imports {t}: {_LADDER[rank[s]][0]} may not import {_LADDER[rank[t]][0]}"
        for s, t in pairs
        if s in rank and layer(t) > layer(s)
    ]
    unplaced = sorted(counted - rank.keys())
    return unplaced, crossings, [(s, t) for s, t in pairs if against(s, t)]


def ladder_knots(edges: list[tuple[str, str]]) -> dict[str, list[str]]:
    """*edges* under the first `_LADDER_KNOTS` row holding them; the rest under `unlisted`."""
    rows: dict[str, list[str]] = {name: [] for name, _, _ in _LADDER_KNOTS}
    rows["unlisted"] = []
    for source, target in edges:
        row = next(
            (
                name
                for name, sources, targets in _LADDER_KNOTS
                if source.startswith(sources) and target.startswith(targets)
            ),
            "unlisted",
        )
        rows[row].append(f"{source} -> {target}")
    return rows


def _layering(_: Selection) -> Outcome:
    imports = _package_imports()
    hits = [
        f"{who or 'promptpotter/'}* must not import {' or '.join(banned)} — {source} imports {target}"
        for who, banned, exempt in _LAYERING
        for source, targets in sorted(imports.items())
        if source.startswith(who) and not (exempt and source.startswith(exempt))
        for target in sorted(targets)
        if target != "__init__.py" and reads(target, banned)
    ]
    unplaced, crossings, _edges = ladder(imports)
    hits += [f"{rel}: no `_LADDER` rank places it" for rel in unplaced] + crossings
    hits += [f"{rel}: no `_PIECES` row places it" for rel in pieces(imports)[0]]
    return (1, "\n".join(hits)) if hits else (0, "")


# A fault in `application/` and `domain/` is a value: raised, a run's typed record, or a field of the
# row it failed; never a log line. An except that answers nothing (`pass`, `continue`, `break`, a bare
# `return`) and neither raises nor reads its fault is a swallow, declared here with its reason.
_FAULT_LAYERS = ("application", "domain")
_DECLARED_SWALLOWS: dict[str, str] = {
    "application/account.py::_dataset_of::FileUnreadableError": (
        "a trail line names its campaign's dataset; an unreadable manifest refuses its own reads"
    ),
    "application/evidence/read.py::_at::(BadRequestError, NotFoundError, ValueError)": (
        "an address that names nothing answers None, by contract"
    ),
    "application/jobs/launcher/opening.py::deletable_stubs::CycleBusyError": ("a held stub is no deletable one"),
    "application/jobs/reaper.py::_reap::NotFoundError": (
        "a cycle deleted under the sweep has no producer to declare ended; its sandbox is an orphan's"
    ),
    "application/maintenance/landing.py::last_landing::ValidationError": (
        "a stamp this build cannot read lands the root again"
    ),
    "application/maintenance/landing.py::_landed_as_stamped::ValidationError": (
        "a stamp naming no ordered version lands by key alone"
    ),
    "application/optimizers/capo/members.py::seed_instructions::ValueError": (
        "a reply out of form answers None, by contract; the call's record keeps it"
    ),
    "application/scoring/formula/matchers.py::_label_match::ValueError": (
        "a non-numeric label falls through to the exact match"
    ),
    "application/scoring/formula/matchers.py::_meetings_met::(KeyError, IndexError, ValueError)": (
        "a schedule's first unreadable step ends the walk it grades"
    ),
    "application/scoring/paired.py::_Reader.__call__::ScoringFormulaError": (
        "a cell its measurand cannot read pairs with nothing"
    ),
    "domain/cycle_paths.py::Subject.parse_address::ValueError": (
        "a step that is no round number parses as the next form"
    ),
    "domain/pipeline_parsing.py::_node_kind::ValueError": (
        "a string no NodeKind names is refused below it, as a non-string is"
    ),
    "domain/scoring_spec.py::anchored_criterion_dials::SyntaxError": (
        "a formula that does not parse is no anchored criterion, by contract"
    ),
}


def _quiet(stmt: ast.stmt) -> bool:
    if isinstance(stmt, ast.Return):
        return stmt.value is None or (isinstance(stmt.value, ast.Constant) and stmt.value.value is None)
    return isinstance(stmt, ast.Pass | ast.Continue | ast.Break)


def _swallows(handler: ast.ExceptHandler) -> bool:
    walked = [node for stmt in handler.body for node in ast.walk(stmt)]
    if any(isinstance(node, ast.Raise) for node in walked):
        return False
    if handler.name and any(isinstance(n, ast.Name) and n.id == handler.name for n in walked):
        return False
    return all(_quiet(stmt) for stmt in handler.body)


def _handlers(node: ast.AST, scope: tuple[str, ...] = ()) -> Iterator[tuple[str, ast.ExceptHandler]]:
    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            yield from _handlers(child, (*scope, child.name))
            continue
        if isinstance(child, ast.ExceptHandler):
            yield ".".join(scope) or "<module>", child
        yield from _handlers(child, scope)


def _faults(_: Selection) -> Outcome:
    hits: list[str] = []
    swallowed: set[str] = set()
    package = REPO / "promptpotter"
    for layer in _FAULT_LAYERS:
        for path in _sources(package / layer, "*.py"):
            rel = path.relative_to(package).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"))
            hits += [
                f"{rel}:{node.lineno} imports logging: a fault is raised, recorded or served"
                for node in ast.walk(tree)
                if (isinstance(node, ast.Import) and any(a.name == "logging" for a in node.names))
                or (isinstance(node, ast.ImportFrom) and node.module == "logging")
            ]
            for scope, handler in _handlers(tree):
                if not _swallows(handler):
                    continue
                caught = ast.unparse(handler.type) if handler.type else "bare"
                key = f"{rel}::{scope}::{caught}"
                swallowed.add(key)
                if key not in _DECLARED_SWALLOWS:
                    hits.append(f"{rel}:{handler.lineno} swallows {caught}: undeclared ({key})")
    hits += [f"{key} is declared but swallows nothing" for key in _DECLARED_SWALLOWS if key not in swallowed]
    return (1, "\n".join(hits)) if hits else (0, "")


# Verbs name their handlers as strings (`main.py::COMMANDS`) so the parser loads no use case.
_LOADED = "loaded: "
_HELP_PROBE = f"""
import runpy, sys
sys.argv = ["promptpotter", "--help"]
try:
    runpy.run_module("promptpotter", run_name="__main__")
except SystemExit:
    pass
for name in sorted(sys.modules):
    if name.startswith("promptpotter.application"):
        print({_LOADED!r} + name)
"""


def _loaded_use_cases(out: str) -> Outcome:
    loaded = [line[len(_LOADED) :] for line in out.splitlines() if line.startswith(_LOADED)]
    if loaded:
        return 1, "`python -m promptpotter --help` imports the use-case layer:\n" + "\n".join(
            f"  {name}" for name in loaded
        )
    return 0, ""


# A handler named as a string is imported only on dispatch, so a dangling row parses and type-checks.
_HANDLER_PROBE = """
import importlib
from promptpotter.application.commands import dispatcher
from promptpotter.domain.command_payloads import PAYLOAD_MODELS
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.presentation.cli import main as cli_main
for table, package, rows in (
    ("COMMANDS", cli_main.VERB_PACKAGE, cli_main.COMMANDS),
    ("CommandKind", dispatcher._HANDLER_PACKAGE, {k.value: k.handler for k in CommandKind}),
):
    for key, target in rows.items():
        module, _, name = target.partition(":")
        try:
            resolved = callable(getattr(importlib.import_module(f"{package}.{module}"), name))
        except (ImportError, AttributeError) as exc:
            print(f"  {table}[{key!r}] -> {target}: {exc}")
        else:
            if not resolved:
                print(f"  {table}[{key!r}] -> {target}: not callable")
"""


def _dangling_handlers(out: str) -> Outcome:
    return (1, "a handler table names what does not resolve:\n" + out) if out.strip() else (0, "")


# `StrictModel` builds on first use, so a schema that cannot build raises mid-run, on the first
# record of its kind; this builds every one the package defines.
_SCHEMA_PROBE = """
import importlib, pkgutil
import promptpotter
from promptpotter.domain.strict_model import StrictModel
for info in pkgutil.walk_packages(promptpotter.__path__, "promptpotter."):
    importlib.import_module(info.name)
models, todo = set(), [StrictModel]
while todo:
    fresh = set(todo.pop().__subclasses__()) - models
    models |= fresh
    todo.extend(fresh)
for model in sorted(models, key=lambda m: f"{m.__module__}.{m.__qualname__}"):
    try:
        model.model_rebuild(force=True)
    except Exception as exc:
        print(f"  {model.__module__}.{model.__qualname__}: {exc}")
"""


def _unbuilt_schemas(out: str) -> Outcome:
    return (1, "a model's schema does not build:\n" + out) if out.strip() else (0, "")


# A refusal's sentence names no terminal verb or flag, as a stop's `next_step` does not: each
# door spells the refusal's `next_acts` (`command_kinds.py::NextAct`). The CLI's own words are its.
# Each act a stop or a refusal spells is one a door takes: its kind's payload has the field it fills,
# and validates what it sends (a stop's act is built below the payload models, so it is checked here).
_REFUSAL_PROBE = """
import ast, json, re
from pathlib import Path
from pydantic import BaseModel, TypeAdapter, ValidationError
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import PAYLOAD_MODELS
from promptpotter.presentation.cli.main import VERBS
from promptpotter.shared.errors import FileKind
def fills(model, dotted):
    for name in dotted.split("."):
        if not (isinstance(model, type) and issubclass(model, BaseModel)):
            return False
        if (held := model.model_fields.get(name)) is None:
            return False
        model = held.annotation
    return True
def takes(act):
    if act.kind is None:
        return True
    model = PAYLOAD_MODELS[act.kind]
    if act.field and not fills(model, act.field):
        return False
    try:
        for head, sent in act.payload.items():
            TypeAdapter(model.model_fields[head].annotation).validate_json(json.dumps(sent))
    except ValidationError:
        return False
    return True
words = {k.value for k in CommandKind} | {v.name for v in VERBS}
ticked, flag = re.compile(r"`+([^`]+)`+"), re.compile(r"(?<![\\w-])--[a-z]")
def names_one(text):
    if flag.search(text) or "python -m promptpotter" in text:
        return True
    return any(t.split()[0] in words for t in ticked.findall(text) if t.split())
paths = sorted(Path("promptpotter").rglob("*.py"))
def tree_of(path):
    return ast.parse(path.read_text(encoding="utf-8"))
# Two walks holding one tree at a time: the refusal classes first, then each module against them.
bases = {
    c.name: {getattr(b, "id", getattr(b, "attr", "")) for b in c.bases}
    for path in paths for c in ast.walk(tree_of(path)) if isinstance(c, ast.ClassDef)
}
refusals, grown = {"PotterError"}, True
while grown:
    fresh = {name for name, of in bases.items() if of & refusals} - refusals
    refusals |= fresh
    grown = bool(fresh)
for path in paths:
    if path.as_posix().startswith("promptpotter/presentation/cli/"):
        continue
    tree = tree_of(path)
    for owner in ast.walk(tree):
        inside = isinstance(owner, ast.ClassDef) and owner.name in refusals
        for call in ast.walk(owner) if inside or owner is tree else ():
            if not isinstance(call, ast.Call):
                continue
            name = getattr(call.func, "id", None) or getattr(call.func, "attr", "")
            if name in refusals or name == "add_note" or (inside and name == "__init__"):
                text = "".join(
                    n.value for arg in (*call.args, *(k.value for k in call.keywords))
                    for n in ast.walk(arg) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                )
                if names_one(text):
                    print(f"  {path.as_posix()}:{call.lineno}: {text[:90]!r}")
    for call in ast.walk(tree):
        if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "NextAct":
            kw = {k.arg: k.value for k in call.keywords}
            if isinstance(named := kw.get("kind"), ast.Attribute):
                kw["kind"] = ast.Constant(CommandKind[named.attr])
            # A value the call computes is left out; a constant one is checked as it is sent.
            if all(isinstance(v, ast.Constant) for a, v in kw.items() if a != "value"):
                fixed = {a: v.value for a, v in kw.items() if isinstance(v, ast.Constant)}
                try:
                    taken = takes(NextAct(**fixed))
                except ValidationError:
                    taken = False
                if not taken:
                    print(f"  {path.as_posix()}:{call.lineno}: an act no door takes")
# A file kind's remedy is a refusal's sentence too, worded once beside its acts.
for kind in FileKind:
    if names_one(kind.remedy):
        print(f"  shared/errors.py::FileKind.{kind.name}: {kind.remedy[:90]!r}")
"""


def _worded_refusals(out: str) -> Outcome:
    said = "a refusal names a verb or a flag, or offers an act no door takes:\n"
    return (1, said + out) if out.strip() else (0, "")


def _probe(source: str, judge: Callable[[str], Outcome]) -> Callable[[Selection], Outcome]:
    argv = [source] if source.endswith(".py") else ["-c", source]

    def check(_: Selection) -> Outcome:
        rc, out = run([sys.executable, "-X", "utf8", *argv], REPO)
        return (rc, out) if rc else judge(out)

    return check


# CR is absent deliberately: `read_text` translates line endings.
_CONTROL_CHAR = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _undiffable(_: Selection) -> Outcome:
    files = [
        *_sources(REPO / "promptpotter", "*.py"),
        *_sources(REPO / "scripts", "*.py"),
        *_sources(REPO / "tests", "*.py"),
        *(p for root in ("components", "lib", "app") for p in _sources(_WEBAPP / root, "*.ts", "*.tsx", "*.css")),
    ]
    hits = _scan(files, _CONTROL_CHAR)
    return (
        (1, "control character — git renders these binary, so no diff is read:\n" + "\n".join(hits))
        if hits
        else (0, "")
    )


_TOKENS_CSS = _WEBAPP / "app/styles/foundation/tokens.css"
# A size token's family and the properties its literal value stands in for (this table is the rule
# `webapp/app/CLAUDE.md`'s tokens line points at); a fluid step names no literal, and a breakpoint is
# a literal by rule (`@media` reads no token).
_SIZE_FAMILIES = {
    "--text-": r"font-size",
    "--input-text-floor": r"font-size",
    "--space-": r"(margin|padding)(-[a-z]+)*|(row-|column-)?gap",
    "--border-radius-": r"border(-[a-z]+)*-radius",
    "--touch-target-min": r"(min-)?(width|height|inline-size|block-size)",
    "--reading-measure": r"(max-)?(width|inline-size)",
    "--box-min": r"(min-)?(width|inline-size)|flex-basis",
}
_SIZE_LITERAL = re.compile(r"(?<![\w.#-])-?(\d*\.?\d+)(px|rem)\b")
_CSS_DECL = re.compile(r"(--)?([a-z-]+)\s*:\s*([^;{}]+)")
_CSS_SILENT = re.compile(r"/\*.*?\*/|@(media|container|supports)[^{]*", re.DOTALL)
# A TS size in px: a chart font's `font: { size: N }`, a canvas `ctx.font = `Npx …``, a style key's
# number (`marginTop: 6`, its property `margin-top`).
_TS_SIZE = re.compile(
    r"\bfont\s*:\s*\{[^}]*?\bsize\s*:\s*(?P<font>\d+)\b"
    r"|\bfont\s*=\s*`[^`]*?(?P<canvas>\d+)px"
    r"|\b(?P<key>[a-z]+(?:[A-Z][a-z]+)*)\s*:\s*-?(?P<num>\d*\.?\d+)\b(?![.%\w])"
)


def _size_tokens(_: Selection) -> Outcome:
    """A literal size a token of `tokens.css` names is refused beside it, in CSS and in TS: it reads
    the token, a negative one as `calc(-1 * var(--token))`. Read by value, so not seen: a literal
    laundered through a local custom property (`--pad: 8px`), and rem, which scales with the
    reader's font size where a px token does not."""
    named: dict[tuple[str, str], list[str]] = {}
    for m in re.finditer(r"(--[a-z0-9-]+)\s*:\s*([^;{}]+?)\s*;", _TOKENS_CSS.read_text("utf-8")):
        token, value = m.groups()
        family = next((f for f in _SIZE_FAMILIES if token.startswith(f)), None)
        if family is not None and _SIZE_LITERAL.fullmatch(value):
            named.setdefault((family, value), []).append(token)

    def tokens_of(prop: str, size: str) -> list[str]:
        return [
            t
            for (family, value), ts in named.items()
            if value == size and re.fullmatch(_SIZE_FAMILIES[family], prop)
            for t in ts
        ]

    hits = []
    for path in _sources(_WEBAPP / "app", "*.css") + _sources(_WEBAPP / "components", "*.css"):
        if path == _TOKENS_CSS:
            continue
        text = path.read_text("utf-8")
        # Blanked, not cut: an offset still names its line.
        body = _CSS_SILENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)
        for decl in _CSS_DECL.finditer(body):
            custom, prop, value = decl.groups()
            for lit in [] if custom else _SIZE_LITERAL.finditer(value):
                if tokens := tokens_of(prop, lit.group(1) + lit.group(2)):
                    line = body.count("\n", 0, decl.start(3) + lit.start()) + 1
                    rel = path.relative_to(REPO).as_posix()
                    hits.append(f"{rel}:{line}: {prop}:{lit.group()} reads {' or '.join(tokens)}")
    for path in (
        p
        for root in ("app", "components", "lib")
        for p in _sources(_WEBAPP / root, "*.ts", "*.tsx")
        if "__tests__" not in p.parts
    ):
        text = path.read_text("utf-8")
        for m in _TS_SIZE.finditer(text):
            if m["key"] is not None:
                prop = re.sub(r"[A-Z]", lambda c: "-" + c.group().lower(), m["key"])
                size = m["num"]
            else:
                prop, size = "font-size", m["font"] or m["canvas"]
            if tokens := tokens_of(prop, f"{size}px"):
                line = text.count("\n", 0, m.start()) + 1
                rel = path.relative_to(REPO).as_posix()
                hits.append(f"{rel}:{line}: {prop}:{size}px reads {' or '.join(tokens)}")
    return (1, "a literal size a token names — read the token:\n" + "\n".join(hits)) if hits else (0, "")


_INSTRUCTION_MAX_WORDS = 7000
_INSTRUCTION_CHAIN_MAX_BYTES = 72_000
_INSTRUCTION_FILES = ("*CLAUDE.md", ".claude/skills/*.md")

_FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.DOTALL | re.MULTILINE)
_BACKTICKED = re.compile(r"`([^`\n]+)`")
_LINK_TARGET = re.compile(r"\]\(([^)\s]+)\)")
# Slash-separated segments ending in an extension or a slash; a glob, URL, route or placeholder is none.
_PATH_CLAIM = re.compile(r"(?:\.{1,2}/)*[\w.@-]+(?:/[\w.@-]+)*(?:/|\.[A-Za-z]\w{0,4})")
_PATH_TAIL = re.compile(r"(::|#|:\d).*$")
_NUMBER_PLACEHOLDER = re.compile(r"N{3,}")


def _path_claims(text: str) -> set[str]:
    prose = _FENCE.sub("", text)
    spans = _BACKTICKED.findall(prose) + _LINK_TARGET.findall(prose)
    claims = {_PATH_TAIL.sub("", span) for span in spans}
    return {c for c in claims if "/" in c and _PATH_CLAIM.fullmatch(c) and not _NUMBER_PLACEHOLDER.search(c)}


def _instruction_files(_: Selection) -> Outcome:
    code, listed = _on_disk(*_INSTRUCTION_FILES)
    if code:
        return code, listed[0]
    code, tracked = _on_disk()
    if code:
        return code, tracked[0]
    tails: set[str] = set()
    for path in tracked:
        parts = path.split("/")
        for end in range(1, len(parts) + 1):
            tails.update("/".join(parts[start:end]) for start in range(end))

    over: list[str] = []
    pages: dict[Path, int] = {}
    # Both spellings git may know a claim by: from the root, and from the file's own directory.
    unresolved: dict[tuple[str, str], set[str]] = {}
    for rel in listed:
        text = (REPO / rel).read_text(encoding="utf-8")
        if (words := len(text.split())) > _INSTRUCTION_MAX_WORDS:
            over.append(f"{rel}: {words} words")
        if Path(rel).name == "CLAUDE.md":
            pages[Path(rel).parent] = len(text.encode())
        here = (REPO / rel).parent
        for claim in _path_claims(text):
            if claim.startswith("../"):
                # One that climbs out of the repo names a sibling checkout no clone can vouch for.
                target = Path(os.path.normpath(here / claim))
                if target.is_relative_to(REPO) and not target.exists():
                    unresolved[rel, claim] = set()
                continue
            on_disk = any((base / claim).exists() for base in (here, REPO))
            if not on_disk and claim.strip("/") not in tails:
                beside = f"{here.relative_to(REPO).as_posix()}/{claim}".removeprefix("./")
                unresolved[rel, claim] = {claim, beside}
    if asked := sorted(set().union(*unresolved.values())):
        code, answer = git("check-ignore", "--stdin", "-z", "--verbose", input="\0".join(asked))
        if code not in (0, 1):  # 1 is "none of them is ignored"
            return code, answer
        # `--verbose` for the PATTERN: git on Windows reports a missing directory as matched by an empty one.
        fields = answer.split("\0")  # source, line, pattern, path — per path
        ignored = {path for pattern, path in zip(fields[2::4], fields[3::4], strict=False) if pattern}
        unresolved = {key: paths for key, paths in unresolved.items() if not paths & ignored}
    # A directory's chain is every CLAUDE.md from the root down to its own — what auto-loads there.
    chains = sorted(
        ((sum(size for page, size in pages.items() if page in (here, *here.parents)), here) for here in pages),
        reverse=True,
    )
    code, hook = run([sys.executable, ".claude/hooks/shell_file_io.py", "--selftest"], REPO)
    failures = [hook] if code else []
    if over:
        failures.append(f"over {_INSTRUCTION_MAX_WORDS} words:\n" + "\n".join(over))
    if heavy := [f"  {d.as_posix()}: {b} B" for b, d in chains if b > _INSTRUCTION_CHAIN_MAX_BYTES]:
        failures.append(f"a CLAUDE.md chain over {_INSTRUCTION_CHAIN_MAX_BYTES} bytes:\n" + "\n".join(heavy))
    if unresolved:
        failures.append(
            "names a path that resolves nowhere in the repo:\n"
            + "\n".join(f"  {rel}: {claim}" for rel, claim in sorted(unresolved))
        )
    return (1, "\n".join(failures)) if failures else (0, "")


# A paper, a peer's write-up or released history cites code that is not ours to keep.
_CLAIM_DOCS = ("*.md", ":!paper/", ":!docs/research/", ":!CHANGELOG.md")
# A source or spec file: `index.json::rounds` names a runtime artifact no clone holds. A template
# other than `{dataset}/dataset.yaml` (`optimizers/{name}/pipeline.yaml::nodes`) names no one file.
_DATASET_TEMPLATE = "{dataset}/dataset.yaml"
_SYMBOL_CLAIM = re.compile(
    r"(?<![\w./{}-])(\{dataset\}/dataset\.yaml|[\w./-]+\.(?:py|tsx?|ya?ml|md|toml|css))"
    r"::((?:--)?[A-Za-z_][\w.*-]*[\w*])(?![\w.*-]*\{)"
)
_PROBE_OPENS = re.compile(r"<!--\s*probe:")
_PROBE = re.compile(r'<!--\s*probe:\s*(git grep -cE "([^"]+)" -- (\S+) (==|<=|>=) (\d+))\s*-->')
# Git's ERE runs in bounded time except through a back-reference.
_BACKREFERENCE = re.compile(r"\\[1-9]")
_TRACKER = "docs/specs/code-debt-cleanup.md"
# Past four counts at once the probes finish no sooner and the job's peak doubles.
_PROBE_WIDTH = 4
# An invariant a doc states as the target while its sentence says what holds today, keyed to the
# phrase the tracker's URGENT section files it under; once true, the sentence is the invariant.
_KNOWN_FALSE: dict[str, str] = {}


@cache
def _defined(path: Path) -> frozenset[str]:
    """Dotted names a module binds: its defs, classes and assignments, a class's own `self.x`.

    A class also binds what its in-file bases bind, and a union alias what its members bind.
    """
    names: set[str] = set()
    heirs: dict[str, set[str]] = {}  # an in-file class or union alias → the names it inherits from

    def scope(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
                names.add(prefix + node.name)
                if isinstance(node, ast.ClassDef):
                    heirs[prefix + node.name] = {b.id for b in node.bases if isinstance(b, ast.Name)}
                    scope(node.body, f"{prefix}{node.name}.")
                    names.update(
                        f"{prefix}{node.name}.{sub.attr}"
                        for sub in ast.walk(node)
                        if isinstance(sub, ast.Attribute)
                        and isinstance(sub.ctx, ast.Store)
                        and isinstance(sub.value, ast.Name)
                        and sub.value.id == "self"
                    )
            elif isinstance(node, ast.Assign | ast.AnnAssign | ast.TypeAlias):
                targets = (
                    node.targets
                    if isinstance(node, ast.Assign)
                    else [node.target if isinstance(node, ast.AnnAssign) else node.name]
                )
                names.update(prefix + n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name))
                if not prefix and isinstance(node.value, ast.BinOp) and len(targets) == 1:
                    members = {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)}
                    heirs.update((n.id, members) for n in ast.walk(targets[0]) if isinstance(n, ast.Name))
            elif isinstance(node, ast.If | ast.Try):
                scope(node.body, prefix)

    scope(ast.parse(path.read_text(encoding="utf-8")).body, "")
    grew = True
    while grew:
        inherited = {
            f"{heir}.{name.partition('.')[2]}"
            for heir, bases in heirs.items()
            for name in names
            if name.partition(".")[0] in bases and "." in name
        }
        grew = not inherited <= names
        names |= inherited
    return frozenset(names)


def _key_path(node: object, keys: Sequence[str]) -> bool:
    for key in keys:
        if not isinstance(node, dict) or key not in node:
            return False
        node = node[key]
    return True


def _schema_admits(node: dict[str, Any], keys: Sequence[str], schemas: dict[str, Any]) -> bool:
    """An open mapping, or a value of no declared type, admits every path below it."""
    if "$ref" in node:
        return _schema_admits(schemas[node["$ref"].rpartition("/")[2]], keys, schemas)
    if "anyOf" in node:
        return any(_schema_admits(branch, keys, schemas) for branch in node["anyOf"])
    if not keys or not node:
        return True
    if keys[0] in node.get("properties", {}):
        return _schema_admits(node["properties"][keys[0]], keys[1:], schemas)
    extra = node.get("additionalProperties", False)
    return extra is True or (isinstance(extra, dict) and _schema_admits(extra, keys[1:], schemas))


@cache
def _dataset_shape() -> tuple[Any, dict[str, Any]]:
    defaults = yaml.safe_load((REPO / "promptpotter/assets/datasets/defaults.yaml").read_text(encoding="utf-8"))
    spec = json.loads((REPO / "docs/specs/openapi.generated.json").read_text(encoding="utf-8"))
    return defaults, spec["components"]["schemas"]


def _in_any_dataset(symbol: str) -> bool:
    """The `pipeline` section, a key the definition every `dataset.yaml` is laid over holds, or
    `campaign`'s model declares; a node template is its connector's, not this file's."""
    keys = symbol.split(".")
    defaults, schemas = _dataset_shape()
    return (
        keys == ["pipeline"]
        or _key_path(defaults, keys)
        or (keys[0] == "campaign" and _schema_admits(schemas["CampaignConfig"], keys[1:], schemas))
    )


def _word(segment: str) -> str:
    stem = re.escape(segment.rstrip("*"))
    return rf"(?P<name>{stem}[\w-]*)" if segment.endswith("*") else rf"(?P<name>{stem})(?![\w-])"


_TS_MODIFIERS = r"(?m)^[ \t]*(?:(?:export|default|declare|abstract|async)[ \t]+)*"
_TS_DECLARES = _TS_MODIFIERS + r"(?:function\*?|const|let|class|interface|type|enum)[ \t]+"
_TS_TYPES = re.compile(_TS_MODIFIERS + r"(?:class|interface)[ \t]+\w+")
_TS_MEMBER = (
    r"(?m)^[ \t]*(?:(?:public|private|protected|readonly|static|abstract|override|async|get|set)"
    r"[ \t]+)*{}[ \t]*[?!]?[ \t]*(?:[:(<=,;]|$)"
)


def _ts_block(text: str, at: int, stops: str) -> tuple[int, int] | None:
    """The brace block opening past *at* before any of *stops*, as the span inside its braces."""
    opened = re.compile(rf"[^{{{stops}]*\{{").match(text, at)
    if opened is None:
        return None
    depth = 1
    for end in range(opened.end(), len(text)):
        depth += {"{": 1, "}": -1}.get(text[end], 0)
        if depth == 0:
            return opened.end(), end
    return None


def _ts_members(text: str, block: tuple[int, int] | None, word: str) -> list[int]:
    if block is None:
        return []
    start, end = block
    inside = text[start:end]
    return [
        start + m.end("name")
        for m in re.finditer(_TS_MEMBER.format(word), inside)
        if inside.count("{", 0, m.start()) == inside.count("}", 0, m.start())
    ]


def _ts_holds(text: str, symbol: str) -> bool:
    """A declaration, an `import { x as name }` alias or a class or interface member; each further
    segment of a dotted symbol a member of the block the one before it opens."""
    head, *rest = (_word(segment) for segment in symbol.split("."))
    held = [m.end("name") for m in re.finditer(_TS_DECLARES + head, text)]
    if not rest:
        types = (_ts_block(text, m.end(), ";") for m in _TS_TYPES.finditer(text))
        return bool(
            held
            or re.search(rf"\bimport[ \t]+(?:type[ \t]+)?\{{[^}}]*\bas\s+{head}", text)
            or any(_ts_members(text, block, head) for block in types)
        )
    stops = ";"
    for word in rest:
        blocks = [_ts_block(text, opened, stops) for opened in held]
        held = [at for block in blocks for at in _ts_members(text, block, word)]
        stops = ";,\n"
    return bool(held)


@cache
def _document(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    return tomllib.loads(text) if path.suffix == ".toml" else yaml.safe_load(text)


def _symbol_in(path: Path, symbol: str) -> bool:
    """Python: a name the module binds, a method also bare (`ledger.py::iter`). YAML and TOML: a key
    path from the document root. Markdown: a heading. CSS: a selector or a custom property.
    """
    if path.suffix == ".py":
        names = _defined(path)
        tails = {name.rpartition(".")[2] for name in names}
        return any(fnmatch.fnmatchcase(n, symbol) for n in names) or symbol in tails
    if path.suffix in (".yaml", ".yml", ".toml"):
        return _key_path(_document(path), symbol.split("."))
    word = _word(symbol)
    if path.suffix == ".md":
        return bool(re.search(rf"(?m)^#{{1,6}}[ \t].*(?<![\w-]){word}", _unfenced(path)))
    text = path.read_text(encoding="utf-8")
    if path.suffix in (".ts", ".tsx"):
        return _ts_holds(text, symbol)
    rules = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    if symbol.startswith("--"):
        return bool(re.search(rf"(?<![\w-]){word}[ \t]*:", rules))
    return bool(re.search(rf"(?<![\w-])[.#]?{word}[^{{;}}]*\{{", rules))


def _probe_count(pattern: str, where: str) -> int | str:
    """The lines *pattern* matches in the tracked files under *where*, or why it cannot be run."""
    if os.path.isabs(where) or where.startswith(("/", "\\")) or ".." in Path(where).parts:
        return f"`{where}` is outside the tree"
    if _BACKREFERENCE.search(pattern):
        return "a back-reference has no time bound"
    code, listed = git("ls-files", "--", where)
    if code or not listed:
        return f"`{where}` names no tracked file"
    # One thread: the pool runs the counts side by side, and git's own per-core threads made the
    # job's peak scale with the box's cores (73 MB a count on 16, 33 MB on one).
    code, out = git("grep", "--threads=1", "-cE", "-e", pattern, "--", where)
    if code not in (0, 1):  # 1 is "no line matched"
        return out
    return sum(int(line.rpartition(":")[2]) for line in out.splitlines())


def _on_disk(*pathspec: str) -> tuple[int, list[str]]:
    """The working tree's files: tracked ones still present, and new ones git does not ignore."""
    code, out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *pathspec)
    if code:
        return code, [out]
    return 0, sorted({p for p in out.split("\0") if p and (REPO / p).is_file()})


# A link, then `§ Name`: the name runs to the first punctuation (`0.5` keeps its dot) and may
# wrap a line; the prose it runs into is cut by the longest-prefix match below.
_SECTION_CLAIM = re.compile(r"\]\(([^)\s]+)\)\s*§[ \t]*((?:[^.,;()\[\]|·*<\s]|\.(?=\w))(?:[^.,;()\[\]|·*<]|\.(?=\w))*)")
_HEADING = re.compile(r"(?m)^#{1,6}[ \t]+(.+?)[ \t#]*$")


@cache
def _unfenced(path: Path) -> str:
    return _FENCE.sub("", path.read_text("utf-8"))


@cache
def _headings(path: Path) -> tuple[str, ...]:
    return tuple(h.replace("`", "") for h in _HEADING.findall(_unfenced(path)))


def _link_target(rel: str, target: str) -> str:
    """Where *target*, a link written in the doc *rel*, lands: a repo-relative POSIX path, or
    `../…` when it leaves the repo. No filesystem is read, so a checkout's name and OS never vote."""
    cited = urllib.parse.unquote(target.partition("#")[0].partition("?")[0])
    if cited.startswith("/"):
        return posixpath.normpath(cited.lstrip("/") or ".")
    return posixpath.normpath(posixpath.join(posixpath.dirname(rel), cited)) if cited else rel


def _heading_claim(claim: str, path: Path, name: str) -> str | None:
    """*name* names exactly one heading of *path*: the longest prefix of the name ending on a word
    boundary that matches any heading must match only one."""
    headings = _headings(path)
    words = " ".join(name.replace("`", "").split())
    for cut in reversed([m.start() for m in re.finditer(r"(?<=\w)(?!\w)", words)]):
        hit = re.compile(rf"(?<![\w-]){re.escape(words[:cut])}(?![\w-]|\.\w)")
        if matched := [h for h in headings if hit.search(h)]:
            return f"{claim}: matches {len(matched)} headings: {matched}" if len(matched) > 1 else None
    return f"{claim}: matches no heading"


def _section_claims(rel: str, prose: str, tree: frozenset[str]) -> list[str]:
    """Each section a doc's link names is exactly one heading of the linked doc."""
    failures = []
    for target, name in _SECTION_CLAIM.findall(prose):
        at = _link_target(rel, target)
        if not at.endswith(".md") or at.startswith("../") or at not in tree:
            continue  # a sibling checkout's page, a section of no markdown file, or `_link_claims`'s
        claim = f"  {rel}: `{target}` § {' '.join(name.split())}"
        if failure := _heading_claim(claim, REPO / at, name):
            failures.append(failure)
    return failures


# Code cites a doc by the tail of its path, backticked, linked or bare: `dispatch-hub.md` § Mechanics.
_CODE_SECTION_CLAIM = re.compile(
    r"([\w./-]+\.md)`?\)?[ \t]*§[ \t]*((?:[^.,;()\[\]|·*<\s`]|\.(?=\w))(?:[^.,;()\[\]|·*<`\n]|\.(?=\w))*)"
)


def _code_section_claims(listed: Sequence[str], tails: Mapping[str, list[Path]]) -> list[str]:
    """Each doc section a source file cites names one doc, by a tail of its path, and one heading
    there: a docstring's pointer drifts like a doc's."""
    failures = []
    for rel in (p for p in listed if p.endswith(".py")):
        text = (REPO / rel).read_text(encoding="utf-8")
        for cited, name in _CODE_SECTION_CLAIM.findall(text) if "§" in text else ():
            claim = f"  {rel}: `{cited}` § {' '.join(name.split())}"
            found = tails.get("/".join(p for p in cited.split("/") if p not in ("", ".", "..")), [])
            if len(found) != 1:
                failures.append(f"{claim} names {len(found)} docs; qualify the path")
            elif failure := _heading_claim(claim, found[0], name):
                failures.append(failure)
    return failures


# A link's target: `[text](target "title")`, or a `[label]: target` definition.
_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)|^ {0,3}\[(?!\^)[^\]\n]+\]:[ \t]*<?([^\s>]+)", re.MULTILINE)
_SCHEME = re.compile(r"[A-Za-z][\w+.-]*://|mailto:")
# The checkouts beside this one a link may enter; no clone can vouch for their pages.
_SIBLING_CHECKOUTS = ("promptpotter-web", "TermNorm-excel")


@cache
def _anchors(path: Path) -> frozenset[str]:
    """GitHub's heading ids: lower-cased, punctuation dropped, spaces dashed, a repeat suffixed `-N`.
    Not modelled: emphasis or inline HTML inside a heading, setext headings, a `-N` id colliding."""
    anchors = set(re.findall(r"<a\s+(?:id|name)=\"([^\"]+)\"", _unfenced(path)))
    seen: dict[str, int] = {}
    for heading in _headings(path):
        words = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).lower()
        slug = re.sub(r"[^\w\- ]", "", words).replace(" ", "-")
        anchors.add(f"{slug}-{seen[slug]}" if slug in seen else slug)
        seen[slug] = seen.get(slug, 0) + 1
    return frozenset(anchors)


def _link_claims(rel: str, prose: str, tree: frozenset[str]) -> list[str]:
    """Each relative link names a path in *tree* (the files git would commit, and their directories),
    and its `#anchor` a heading when it is a doc; one leaving the repo enters a sibling checkout or
    fails. Resolved repo-relative in POSIX space, so a worktree, CI and any OS agree."""
    failures = []
    for inline, defined in _LINK.findall(prose):
        target = inline or defined
        claim = f"  {rel}: `{target}`"
        if target.startswith("file:"):
            failures.append(f"{claim}: a `file:` link names one machine's disk")
            continue
        if _SCHEME.match(target):
            continue
        anchor = target.partition("#")[2]
        at = _link_target(rel, target)
        if "\\" in at:
            failures.append(f"{claim}: spells its path with `\\`, where a link takes `/`")
            continue
        if (leaves := at.split("/"))[0] == "..":
            if len(leaves) < 2 or leaves[1] not in _SIBLING_CHECKOUTS:
                failures.append(f"{claim} leaves the repo for no sibling checkout")
            continue
        if at != "." and at not in tree:
            failures.append(f"{claim} names no tracked path")
        elif anchor and at.endswith(".md") and anchor not in _anchors(REPO / at):
            failures.append(f"{claim}: no heading has the id `{anchor}`")
    return failures


# The link check's own proof, run with it: a link red (True) or green beside the root CLAUDE.md.
_LINK_PROOF = {
    "[deleted](gone.md)": True,
    "[web](../promptpotter-web/BRAND.md)": False,
    "[one ../ too many](../../promptpotter-web/BRAND.md)": True,
    "[no heading](#no-such-heading)": True,
    "[defined]: gone.md": True,
    "[out by this repo's name](../prompt-potter-optimizer/CLAUDE.md)": True,
    "[backslash](docs\\architecture.md)": True,
    "[root-relative](/CLAUDE.md)": False,
    "[root-relative, gone](/gone.md)": True,
    "[^1]: a footnote, never a link": False,
    "[query](CLAUDE.md?plain=1#no-such-heading)": True,
    "[parent](..)": True,
    "[disk](file:///C:/CLAUDE.md)": True,
}


def _doc_claims(_: Selection) -> Outcome:
    code, claim_docs = _on_disk(*_CLAIM_DOCS)
    if code:
        return code, claim_docs[0]
    code, every_doc = _on_disk("*.md")
    if code:
        return code, every_doc[0]
    code, listed = _on_disk()
    if code:
        return code, listed[0]
    tails: dict[str, list[Path]] = {}
    tree = set(listed)
    for path in listed:
        parts = path.split("/")
        for i in range(len(parts)):
            tails.setdefault("/".join(parts[i:]), []).append(REPO / path)
        tree.update("/".join(parts[:i]) for i in range(1, len(parts)))
    linkable = frozenset(tree)
    failures: list[str] = [
        f"  the link check calls `{link}` {'green' if red else 'red'}"
        for link, red in _LINK_PROOF.items()
        if bool(_link_claims("CLAUDE.md", link, linkable)) != red
    ]
    for rel in claim_docs:
        # A cited path is relative to the doc, or the tail of ONE tracked path: `runner/round.py`.
        here = (REPO / rel).parent
        prose = _unfenced(REPO / rel)
        for span in _BACKTICKED.findall(prose):
            for cited, symbol in _SYMBOL_CLAIM.findall(span):
                claim = f"  {rel}: `{cited}::{symbol}`"
                if cited == _DATASET_TEMPLATE:
                    if not _in_any_dataset(symbol):
                        failures.append(f"{claim} names neither a defaults.yaml nor a model key")
                    continue
                beside = Path(os.path.normpath(here / cited))
                found = [beside] if beside.is_file() else tails.get(cited.lstrip("/"), [])
                if not found:
                    failures.append(f"{claim} names no file")
                    continue
                if len(found) > 1:
                    failures.append(f"{claim} names {len(found)} files; qualify the path")
                    continue
                try:
                    defined = _symbol_in(found[0], symbol)
                except (yaml.YAMLError, tomllib.TOMLDecodeError) as exc:
                    failures.append(f"{claim}: unparsable: {' '.join(str(exc).split())}")
                    continue
                if not defined:
                    failures.append(f"{claim} names nothing defined there")
    failures += _code_section_claims(listed, tails)
    tracker = (REPO / _TRACKER).read_text(encoding="utf-8")
    urgent = " ".join(tracker.partition("\n## URGENT")[2].partition("\n## ")[0].split())
    failures += [
        f"  `_KNOWN_FALSE` files `{probe}` under {phrase!r}, which {_TRACKER} § URGENT lacks"
        for probe, phrase in _KNOWN_FALSE.items()
        if phrase not in urgent
    ]
    probes: list[tuple[str, ...]] = []
    for rel in every_doc:
        unfenced = _unfenced(REPO / rel)
        failures += _section_claims(rel, unfenced, linkable)
        # A probe or link quoted in code is an example, never one to run.
        prose = _BACKTICKED.sub("", unfenced)
        failures += _link_claims(rel, prose, linkable)
        for opened in _PROBE_OPENS.finditer(prose):
            if not (parsed := _PROBE.match(prose, opened.start())):
                line = prose[opened.start() :].partition("\n")[0]
                failures.append(f"  {rel}: a probe that does not parse: {line}")
                continue
            probes.append((rel, *parsed.groups()))
    probed = {probe for _, probe, *_ in probes}
    # Each count waits on two git processes, so the counts are asked side by side, in this job.
    joined = ("job", metered.job)
    with ThreadPoolExecutor(_PROBE_WIDTH, initializer=metered.__setattr__, initargs=joined) as pool:
        counts = list(pool.map(lambda p: _probe_count(p[2], p[3]), probes))
    for (rel, probe, _pattern, _where, op, bound), count in zip(probes, counts, strict=True):
        if isinstance(count, str):
            failures.append(f"  {rel}: `{probe}` cannot run: {count}")
            continue
        limit = int(bound)
        holds = {"==": count == limit, "<=": count <= limit, ">=": count >= limit}[op]
        tracked = _KNOWN_FALSE.get(probe)
        if holds and tracked:
            failures.append(
                f"  {rel}: `{probe}` now holds, so {tracked!r} is done: the sentence states "
                "the invariant again and the entry leaves `_KNOWN_FALSE` and the tracker"
            )
        elif not holds and not tracked:
            failures.append(f"  {rel}: `{probe}` counts {count}, so the sentence beside it is false")
    failures += [f"  `_KNOWN_FALSE` names a probe no doc carries: `{p}`" for p in _KNOWN_FALSE.keys() - probed]
    if failures:
        return 1, "a doc claim the tree does not keep:\n" + "\n".join(failures)
    return 0, ""


def _ruff(*argv: str) -> Callable[[Selection], Outcome]:
    def check(sel: Selection) -> Outcome:
        # Either way ruff's own discovery and `pyproject.toml`'s excludes are the one file set.
        paths = (".",) if sel.narrowed is None else sel.narrowed
        if not paths:
            return 0, ""
        return run(_py("ruff", *argv, "--force-exclude", *paths), REPO)

    return check


def _own_files(
    root: str, suffixes: tuple[str, ...], config: tuple[str, ...]
) -> Callable[[Sequence[str]], tuple[str, ...] | None]:
    """A per-file linter's narrowing: the changed files it lints that stand on disk, relative to
    *root*, where it runs; only its config or the gate moving is the whole tree."""

    def narrow(changed: Sequence[str]) -> tuple[str, ...] | None:
        if any(path in (*config, *_GATE) for path in changed):
            return None
        mine = (p for p in changed if p.startswith(root) and p.endswith(suffixes))
        return tuple(p[len(root) :] for p in mine if (REPO / p).is_file())

    return narrow


def _tsc(_sel: Selection) -> Outcome:
    # `vite build` strips types and checks none, so this is the one type check.
    return run(_node("npm", "run", "typecheck"), _WEBAPP)


def _eslint(sel: Selection) -> Outcome:
    if sel.narrowed == ():
        return 0, ""
    # Bare `eslint`, unnarrowed, means the whole tree.
    own: tuple[str, ...] = ()
    if sel.unqueued:
        # Beside a sibling, it lints on a copy of the tree's cache: eslint rewrites it every run.
        copy = Path(os.environ["PROMPTPOTTER_HOME"]) / ".eslintcache"
        with contextlib.suppress(FileNotFoundError):
            shutil.copyfile(_WEBAPP / ".eslintcache", copy)
        own = (f"--cache-location={copy}",)
    lint = ("lint", "--", *own, *(sel.narrowed or ()))
    return run(_node("npm", "run", *lint), _WEBAPP)


@cache
def _e2e_ports() -> dict[str, str]:
    """Its servers' ports, free when asked, so no sibling clone's walk shares one."""
    ports = {}
    for name in ("PP_E2E_PORT", "PP_E2E_COLD_PORT"):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            ports[name] = str(probe.getsockname()[1])
    return ports


def _e2e_served() -> bool:
    """Both servers answer health, what its `webServer` start waits for; asked bare, as a proxy
    `urllib` would read off the env never sees the loopback."""
    for port in _e2e_ports().values():
        health = http.client.HTTPConnection("127.0.0.1", int(port), timeout=1)
        try:
            health.request("GET", "/api/v1/health")
            health.getresponse()
        except (OSError, http.client.HTTPException):
            return False
        finally:
            health.close()
    return True


def _playwright(sel: Selection) -> Outcome:
    # `walk` serves a copy of the walk world, in this gate's own home; `spend` costs real money.
    tiers = _node("npx", "playwright", "test", "--project=cold", "--project=walk", "--project=touch")
    walk_home = str(Path(os.environ["PROMPTPOTTER_HOME"]) / "e2e-walk")
    world = {"PP_E2E_WALK_WORLD": str(sel.world), "PP_E2E_WALK_HOME": walk_home}
    rc, out = run(tiers, _WEBAPP, **world, **_e2e_ports())
    red = _red_specs(_WEBAPP / "test-results" / "durations.json") if rc else []
    named = "".join(f"\n  npx playwright test {spec}" for spec in red)
    return rc, f"{out}\nred, each rerun alone from webapp/ by:{named}" if red else out


def _red_specs(report: Path) -> list[str]:
    """Each spec its run left red, as the command that reruns it alone, off the JSON report every
    run writes (`playwright.config.ts`): the summary names it, never only a count."""
    if not report.is_file():
        return []
    red, suites = [], json.loads(report.read_text(encoding="utf-8"))["suites"]
    while suites:
        suite = suites.pop()
        suites.extend(suite.get("suites", ()))
        red += [
            f"e2e/{spec['file']}:{spec['line']} --project={test['projectName']}"
            for spec in suite.get("specs", ())
            for test in spec["tests"]
            if test["status"] == "unexpected"
        ]
    return sorted(red)


def _lock_satisfies(requirer: str, dep: str, entries: frozenset[str]) -> bool:
    # npm walks node_modules UP from the requirer: a copy nested under an unrelated package is no match.
    prefix = requirer
    while True:
        if (f"{prefix}/node_modules/{dep}" if prefix else f"node_modules/{dep}") in entries:
            return True
        if not prefix:
            return False
        cut = prefix.rfind("/node_modules/")
        prefix = prefix[:cut] if cut != -1 else ""


def _lockfile(_: Selection) -> Outcome:
    # `npm ci` accepts a Windows-resolved lock on Windows and rejects it on Linux; this is platform-free.
    packages = json.loads((_WEBAPP / "package-lock.json").read_text(encoding="utf-8"))["packages"]
    entries = frozenset(packages)
    unsatisfied = sorted(
        f"  {requirer or '<root>'} requires {dep}@{rng}"
        for requirer, body in packages.items()
        # A nested package's devDependencies are never installed; the root's always are.
        for block in ("dependencies", "optionalDependencies", "devDependencies")
        if block != "devDependencies" or not requirer
        for dep, rng in (body.get(block) or {}).items()
        if not _lock_satisfies(requirer, dep, entries)
    )
    if unsatisfied:
        return 1, (
            "package-lock.json carries requirements no package satisfies — regenerate it on "
            "LINUX (`cd webapp && npm install --package-lock-only`), never on Windows:\n" + "\n".join(unsatisfied)
        )
    return 0, ""


# No release check may SKIP when it cannot answer: a published version cannot be recalled.
_SEVERITY_ORDER = ("critical", "high", "medium", "low")
_ALERT_FIELDS = (
    r'.[] | "\(.security_advisory.severity)\t\(.dependency.package.ecosystem)/'
    r'\(.dependency.package.name)\t\(.security_advisory.ghsa_id)\t\(.dependency.manifest_path)"'
)


def _npm_audit(_: Selection) -> Outcome:
    # `--audit-level` sets the exit code only; `--omit=dev` because the wheel carries no dev tooling.
    audit = ("audit", "--package-lock-only", "--omit=dev", "--audit-level=high")
    return run(_node("npm", *audit), _WEBAPP)


# No fixed release exists to bump to; each goes the day its fix ships.
_PIP_AUDIT_UNPATCHED = (
    "PYSEC-2026-2447",  # diskcache — reached only through the `dspy` extra
)
_PIP_AUDIT = "pip-audit@2.10.1"


def _pip_audit(_: Selection) -> Outcome:
    uv = shutil.which("uv")
    if not uv:
        return 1, "`uv` is not on PATH, so the Python lock cannot be exported to audit."
    with tempfile.TemporaryDirectory() as tmp:
        frozen = str(Path(tmp) / "requirements.txt")
        export = [uv, "export", "--frozen", "--all-extras", "--no-emit-project", "--quiet"]
        rc, out = run([*export, "--output-file", frozen], REPO)
        if rc:
            return rc, out
        ignored = [arg for vuln in _PIP_AUDIT_UNPATCHED for arg in ("--ignore-vuln", vuln)]
        # A `uv` tool, so the scanner is never a dependency of the lock it audits.
        audit = [uv, "tool", "run", "--quiet", _PIP_AUDIT, "--requirement", frozen]
        return run([*audit, "--no-deps", "--disable-pip", *ignored], REPO)


def _advisories(_: Selection) -> Outcome:
    # `publish.yml` runs the two scans above instead: its GITHUB_TOKEN cannot read Dependabot alerts.
    gh = shutil.which("gh")
    if not gh:
        return 1, (
            "`gh` is not on PATH, so the open advisories cannot be read — and a guard that "
            "cannot answer is not a guard.\nInstall the GitHub CLI, or read them on the "
            "repository's Security tab before cutting the release."
        )
    rc, out = run(
        [gh, "api", "repos/{owner}/{repo}/dependabot/alerts?state=open", "--paginate", "-q", _ALERT_FIELDS], REPO
    )
    if rc:
        return rc, out or "gh could not read this repository's Dependabot alerts."
    alerts = sorted(
        (line for line in out.splitlines() if line.strip()),
        key=lambda line: (
            _SEVERITY_ORDER.index(sev) if (sev := line.split("\t")[0]) in _SEVERITY_ORDER else len(_SEVERITY_ORDER)
        ),
    )
    if not alerts:
        return 0, ""
    rows = [line.split("\t") for line in alerts]
    # Trailing 0: the last column is the manifest path, and padding it only trails whitespace.
    widths = [*(max(len(row[i]) for row in rows) for i in range(len(rows[0]) - 1)), 0]
    return 1, (
        f"{len(alerts)} open Dependabot alert(s) — fix or dismiss each before cutting a "
        "release:\n"
        + "\n".join("  " + "  ".join(cell.ljust(w) for cell, w in zip(row, widths, strict=True)) for row in rows)
    )


# Too narrow is the one way a kept green can lie, so widen on any doubt: `_TREE` costs only a rerun.
_TREE = ("",)
_ENGINE = ("!webapp/",)
_GATE = ("scripts/gate.py", "scripts/last_green.py", "scripts/processes.py")
_GENERATED_TYPES = "webapp/lib/api/types.generated.ts"
_SERVED_VALUES = "webapp/lib/served-values.generated.ts"
_ESTIMATE_WORDS = "webapp/lib/__tests__/estimate-words.generated.json"
_SERVED_CONTRACT = "promptpotter/presentation/api/served_contract.py"
_GENERATED_MARKS = "webapp/components/ui/vendor-marks.generated.ts"
_WEBAPP_READS = ("webapp/", "tests/fixtures/", *_GATE)
_ENGINE_RUNTIME = (*ENGINE_RUNTIME, *_GATE)
# What a layer below presentation can import (`_LAYERING` bars each from `presentation/`): the
# runtime less that layer and the two modules that open it.
_BELOW_PRESENTATION = (
    *(
        f"promptpotter/{entry.name}{'/' * entry.is_dir()}"
        for entry in sorted((REPO / "promptpotter").iterdir())
        if entry.name not in ("presentation", "main.py", "__main__.py", "__pycache__")
    ),
    *(prefix for prefix in _ENGINE_RUNTIME if not prefix.startswith("promptpotter/")),
)


@dataclass(frozen=True)
class Check:
    name: str
    # CI's `check` job, its `webapp` job, publish.yml; `parity` is what `--against` asks.
    kind: Literal["py", "web", "release", "parity"]
    run: Callable[[Selection], Outcome]
    # What its job may commit: the schedule reserves it, and a peak past it is red on Windows,
    # the one platform a job meters.
    mb: int
    # `commit`: the pre-commit set, cheap and writing nothing a sibling gate reads, so a gate of
    # only these never queues; `landing` proves a landing, so `--changed` leaves it out unless a
    # script it reads moved (`_query`).
    tier: Literal["commit", "edit", "landing"] = "edit"
    # The cores it keeps busy, its CPU-s over its wall measured alone (`time gate.py --only NAME`,
    # after `#`); the schedule never runs more beside each other than the box has.
    slots: float = 1
    # Set where it starts under a hard-coded timeout (Playwright's `webServer`), which beside a CPU-bound check trips on the desk's load, not on a defect: until it
    # answers that its start is behind it, the check takes every core.
    started: Callable[[], bool] | None = None
    # Empty is its kind's prefixes; `!prefix` is everything outside one. A product it reads is
    # named by its directory (`builds`).
    reads: tuple[str, ...] = ()
    # Tracked files it regenerates: every check reading one runs after it.
    writes: tuple[str, ...] = ()
    # Untracked products another check names by directory: a `{key}` path is the stamp a green
    # leaves, and the verdict is kept only while each stands.
    builds: tuple[str, ...] = ()
    # Returns `None` where ownership cannot be told, and then the whole check runs.
    narrow: Callable[[Sequence[str]], tuple[str, ...] | None] | None = None
    # Runs the engine though its kind is not `py`, so it runs in the pinned venv all the same.
    engine: bool = False
    # Its verdict is the platform's: it runs paths, processes, signals, file locks or a venv build.
    # CI's `windows` job runs these (`--platform-bound`); every other verdict is Linux's.
    platform_bound: bool = False

    @property
    def pinned(self) -> bool:
        """Whether it runs the engine, so a run holding it runs in the pinned venv."""
        return self.engine or self.kind in ("py", "parity")

    def inputs(self) -> tuple[str, ...] | None:
        if self.kind == "release":  # the answer lives on the network
            return None
        return self.reads or (_ENGINE if self.kind == "py" else _WEBAPP_READS)

    def key(self, store: LastGreen) -> str | None:
        """Its sources, and each builder's key, which stands for the product it left."""
        prefixes = self.inputs()
        # A parity's answer is the `--against` home's too, which no key covers.
        if prefixes is None or self.kind == "parity":
            return None
        made = [key for b in _builders(self, CHECKS) if (key := b.key(store)) is not None]
        return digest(store.key(prefixes).encode(), *(key.encode() for key in made)).hex()

    def kept(self, store: LastGreen, key: str | None) -> bool:
        standing = all((REPO / path.format(key=key)).exists() for path in self.builds)
        return key is not None and standing and store.holds(self.name, key)


def _product_root(path: str) -> str:
    stem = path.partition("{key}")[0]
    return stem[: max(stem.rfind("/"), stem.rfind("\\")) + 1] if "{key}" in path else path


def _builders(check: Check, among: Sequence[Check]) -> tuple[Check, ...]:
    """The checks *among* building a product *check* names by its directory: brought along by
    any query that asks for *check*, as it reads what they leave."""
    named = [prefix for prefix in check.inputs() or () if prefix and not prefix.startswith("!")]
    return tuple(
        other
        for other in among
        if other is not check
        and any(prefix.startswith(_product_root(path)) for path in other.builds for prefix in named)
    )


def _producers(check: Check, among: Sequence[Check]) -> tuple[Check, ...]:
    inputs = check.inputs() or ()
    rewriting = [other for other in among if other is not check and any(reads(path, inputs) for path in other.writes)]
    return tuple(dict.fromkeys((*rewriting, *_builders(check, among))))


def _web_modules(changed: Sequence[str]) -> tuple[str, ...] | None:
    if not all(path.startswith(_WEB_MODULES) and path.endswith((".ts", ".tsx")) for path in changed):
        return None
    return tuple(path[len("webapp/") :] for path in changed if (REPO / path).is_file())


def _vitest(sel: Selection) -> Outcome:
    if sel.narrowed:
        related = ("vitest", "related", "--run", "--passWithNoTests", *sel.narrowed)
        return run(_node("npx", *related), _WEBAPP)
    # Not `npm test`, which queues on the lock this gate already holds.
    return run(_node("npx", "vitest", "run"), _WEBAPP)


def _pytest(_: Selection) -> Outcome:
    # The cap is the suite's, never the compiler's: whatever `__pycache__` a checkout starts with,
    # every module it imports is bytecode before the job meters it. The suite rewrites and collects
    # its own tests once, inside it.
    job, metered.job = metered.job, None
    code, out = run(_py("compileall", "-q", "promptpotter", "scripts"), REPO)
    if code:
        return code, out
    metered.job = job
    return run(_py("pytest"), REPO)


# The plug point's one out-of-package optimizer.
_EXAMPLE_PLUGIN_DIR = "examples/optimizer-plugin"
# What `scripts/complexity_ledger.py` counts, and so what its row reruns on; the ledger archives
# these to count a base. The example plugin is a member: the ladder counts its edges.
SURFACE_LEDGER_READS = (
    "promptpotter/",
    "scripts/",
    "tests/",
    "docs/specs/",
    *(f"webapp/{root}/" for root in ("app", "components", "lib")),
    f"{_EXAMPLE_PLUGIN_DIR}/",
    "pyproject.toml",
)
_PLATFORMS = ("linux", "win32")


def _mypy(_sel: Selection) -> Outcome:
    # Its files and search path are `pyproject.toml`'s, so a bare `mypy` checks what this does.
    # mypy checks only the `sys.platform` branch it is told; a shared cache would evict per pass.
    # The warm `.mypy_cache/` is TRUSTED: delete it only on a suspected false green against CI.
    for platform in _PLATFORMS:
        foreign = () if platform == sys.platform else ("--cache-dir", f".mypy_cache/{platform}")
        rc, out = run(_py("mypy", "--platform", platform, *foreign), REPO)
        if rc:
            return rc, f"as {platform}:\n{out}"
    return 0, ""


# What the plug point must stamp on an arm the example's proposing node made.
_PLUGIN_SOURCE = "example:propose"


# Each proposed arm's source, over every round the run closed, read off its ledger; it enters
# as every process that reads a ledger does.
_PLUGIN_SOURCES_PROBE = """
from promptpotter.application.maintenance.landing import land_at_entry
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.identity import default_identity
campaigns = build_stores(default_identity(), root=land_at_entry(every_treatment=False)).campaigns
for campaign_id in campaigns.list_campaign_ids():
    hop = campaigns.load_campaign(campaign_id).root_hop
    for stood in campaigns.standing_rounds(hop, moment=None).rounds.values():
        for arm in stood.proposed.values():
            print(arm.individual.lineage.source)
"""


def _optimizer_plugin(_: Selection) -> Outcome:
    """The example installed as a distribution of its own, into a scratch venv layered on this
    one, then run offline: the plug point holds only if its arms carry the example's source."""
    uv = shutil.which("uv")
    if not uv:
        return 1, "`uv` is not on PATH, so the example plugin cannot be installed"
    with tempfile.TemporaryDirectory(prefix="pp-plugin-") as scratch:
        venv = Path(scratch) / "venv"
        code, out = run([sys.executable, "-m", "venv", "--without-pip", str(venv)], REPO)
        if code:
            return code, out
        where = {"base": str(venv), "platbase": str(venv)}
        site = Path(sysconfig.get_path("purelib", "venv", where))
        layered = f"import site; site.addsitedir({sysconfig.get_path('purelib')!r})\n"
        (site / "_layered.pth").write_text(layered, encoding="utf-8")
        python = Path(sysconfig.get_path("scripts", "venv", where)) / Path(sys.executable).name
        # A copy: setuptools builds inside the directory it installs from.
        plugin = shutil.copytree(REPO / _EXAMPLE_PLUGIN_DIR, Path(scratch) / "plugin")
        install = [uv, "pip", "install", "--python", str(python), "--no-deps", str(plugin)]
        code, out = run(install, REPO)
        if code:
            return code, out
        home = Path(scratch) / "home"
        argv = [str(python), "scripts/offline_run.py", "--optimizer", "example", "--straight"]
        code, out = run(argv, REPO, PROMPTPOTTER_HOME=str(home))
        if code:
            return code, out
        # `offline_run.py` homes each optimizer's run under its own name, its data root inside.
        probe = [str(python), "-c", _PLUGIN_SOURCES_PROBE]
        code, read = run(probe, REPO, PROMPTPOTTER_HOME=str(home / "example" / "data"))
        if code:
            return code, read
        if _PLUGIN_SOURCE not in (sources := set(read.split())):
            return (1, f"no arm carries source {_PLUGIN_SOURCE!r}; arms carry {sorted(sources)}\n{out}")
    return 0, out


# What the `walk` tier serves a copy of: potter's straight run's data root
# (`offline_run.py::data_root`), an L4 campaign over inner runs nested in it (`--l4`), in a home of its own under the `walk-world` check's key, so a world is read only by a tree whose engine built it. One world
# stands: building one removes every other entry of `walk-world/`, under the clone's lock, which
# a walk's copy of its world takes too (`webapp/e2e/walk_world.py`), so no world goes while a tree
# copies it; a tree whose world went builds its own again (`Check.kept` reads `builds`). Spelled
# long, so its prune and its copy reach a ledger lock nested past MAX_PATH under a desk checkout.
_WALK_WORLDS = Path(long_path(clone_cache() / "walk-world"))
_WALK_WORLD = str(_WALK_WORLDS / "{key}" / "potter" / "data")


def _walk_world(sel: Selection) -> Outcome:
    home = sel.world.parent.parent
    for other in _WALK_WORLDS.iterdir() if _WALK_WORLDS.is_dir() else ():
        if other.is_dir() and other != home:
            shutil.rmtree(other)
        elif other.is_file():
            other.unlink()
    argv = [sys.executable, "scripts/offline_run.py", "--optimizer=potter", "--straight", "--l4"]
    return run(argv, REPO, PROMPTPOTTER_HOME=str(home))


# The clone's homes, so a worktree's run answers for main and the worktree deletes clean. One
# home per leg: a home stamped for other arguments is rewritten whole.
_OFFLINE_HOME = clone_cache() / OFFLINE_RUN
_CONTROLLED = f"{OFFLINE_RUN}-controlled"


def _offline_leg(home: Path, *flags: str) -> Callable[[Selection], Outcome]:
    def check(_: Selection) -> Outcome:
        argv = [sys.executable, "scripts/offline_run.py", *flags]
        return run(argv, REPO, PROMPTPOTTER_HOME=str(home))

    return check


def _offline_run(sel: Selection) -> Outcome:
    """The offline run, then the served values its potter run answers, red where they moved
    (`build_ts_types.py --served`): a served field added without regenerating them fails here."""
    code, out = _offline_leg(_OFFLINE_HOME)(sel)
    if code:
        return code, out
    root = long_path(_OFFLINE_HOME / "potter" / "data")
    served = [sys.executable, "-X", "utf8", "scripts/build_ts_types.py", "--served", root]
    rc, said = run(served, REPO)
    rc, said = (rc, said) if rc else _rewrote(said)
    return rc, f"{out}\n{said}".strip()


def _equals_main(sel: Selection) -> Outcome:
    argv = [sys.executable, "scripts/offline_run.py", f"--against={sel.against}"]
    code, out = run(argv, REPO, PROMPTPOTTER_HOME=str(_OFFLINE_HOME))
    # A leg's line reads `<leg>: against <home>: <decisions>; derived <files>`.
    compared = [line.rpartition(": ")[2].split("; derived ") for line in out.splitlines() if ": against " in line]
    judged = [v for verdicts in compared for v in verdicts[: 1 + sel.derived]]
    if code or not compared or any(v != "UNMOVED" for v in judged):
        return code or 1, out
    return 0, ""


_EXTRA_ARG = re.compile(r"--extra[ =]([\w-]+)")
# The extras code asks for by name (`require_extra`): each must be one pyproject.toml declares.
_EXTRA_ENUM = REPO / "promptpotter" / "shared" / "extras.py"


def _extras(_: Selection) -> Outcome:
    declared = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    known = set(declared["project"]["optional-dependencies"])
    callers = [*(REPO / ".github" / "workflows").glob("*.yml"), *(REPO / "deploy-linux").glob("*.sh")]
    asked = {(path.name, name) for path in callers for name in _EXTRA_ARG.findall(path.read_text(encoding="utf-8"))}
    asked |= {("gate.py", name) for name in _PINNED_EXTRAS}
    asked |= {
        ("extras.py::Extra", member.value.value)
        for cls in ast.parse(_EXTRA_ENUM.read_text(encoding="utf-8")).body
        if isinstance(cls, ast.ClassDef) and cls.name == "Extra"
        for member in cls.body
        if isinstance(member, ast.Assign) and isinstance(member.value, ast.Constant)
    }
    gone = sorted(f"  {caller}: {name}" for caller, name in asked if name not in known)
    if gone:
        return 1, "not an extra in pyproject.toml:\n" + "\n".join(gone)
    return 0, ""


_CORES = os.cpu_count() or 1

# What each file's lint reads beside the file: moved, the whole tree is linted again.
_PY_FILES = _own_files("", (".py", ".ipynb"), ("pyproject.toml",))
_ESLINT_CONFIG = tuple(
    f"webapp/{name}" for name in ("eslint.config.mjs", "package.json", "package-lock.json", "tsconfig.json")
)

# Each `mb` is the job peak measured on a cold cache (after `#`) plus about a quarter; a check
# at 0 spawns no process.
CHECKS: tuple[Check, ...] = (
    Check(
        "ruff-format",
        "py",
        _ruff("format", "--check"),
        mb=185,  # 146
        tier="commit",
        reads=_TREE,
        narrow=_PY_FILES,
    ),
    Check(
        "ruff-check",
        "py",
        _ruff("check"),
        mb=235,  # 186
        tier="commit",
        reads=_TREE,
        narrow=_PY_FILES,
    ),
    Check("deptry", "py", lambda _: run(_py("deptry", "."), REPO), mb=50),  # 37
    Check("mypy", "py", _mypy, mb=715),  # 570
    Check(
        "extras",
        "py",
        _extras,
        mb=0,
        tier="commit",
        reads=("pyproject.toml", ".github/workflows/", "deploy-linux/", "promptpotter/shared/extras.py", *_GATE),
    ),
    Check("layering", "py", _layering, mb=0, tier="commit", reads=("promptpotter/", *_GATE)),
    Check("faults", "py", _faults, mb=0, tier="commit", reads=("promptpotter/", *_GATE)),
    Check(
        "help-imports",
        "py",
        _probe(_HELP_PROBE, _loaded_use_cases),
        mb=55,  # 43
        reads=_ENGINE_RUNTIME,
    ),
    Check(
        "handler-tables",
        "py",
        _probe(_HANDLER_PROBE, _dangling_handlers),
        mb=115,  # 92
        reads=_ENGINE_RUNTIME,
    ),
    Check(
        "refusal-words",
        "py",
        _probe(_REFUSAL_PROBE, _worded_refusals),
        mb=70,  # 52
        reads=_ENGINE_RUNTIME,
    ),
    Check("instruction-files", "py", _instruction_files, mb=45, tier="commit", reads=_TREE),  # 33
    Check("doc-claims", "py", _doc_claims, mb=170, tier="commit", reads=_TREE),  # 135
    Check(
        "surface-ledger",
        "py",
        lambda _: run([sys.executable, "scripts/complexity_ledger.py", "--check"], REPO),
        mb=375,  # 300 (12-04, rebuilt 3.14.10 venv), with no facts kept and the merge-base's count beside it
        tier="commit",
        reads=SURFACE_LEDGER_READS,
    ),
    # "py" so it runs without `webapp/node_modules`, which is routinely absent.
    Check("undiffable", "py", _undiffable, mb=0, tier="commit", reads=_TREE),
    Check("size-tokens", "py", _size_tokens, mb=0, tier="commit", reads=("webapp/app/", "webapp/components/", *_GATE)),
    # A regenerator reads what it imports and its own output. `ts-types` also writes the engine's
    # served contract, so every engine reader runs after it, and it runs after `optimizer-schemas`.
    Check(
        "ts-types",
        "py",
        _ts_types,
        mb=190,  # 153
        tier="commit",
        reads=(*_ENGINE_RUNTIME, "scripts/build_ts_types.py", _GENERATED_TYPES, _ESTIMATE_WORDS),
        writes=(_GENERATED_TYPES, _ESTIMATE_WORDS, _SERVED_CONTRACT),
    ),
    # "web", unlike its siblings: it reads `simple-icons` out of `webapp/node_modules`.
    Check(
        "vendor-marks",
        "web",
        _probe("scripts/build_vendor_marks.py", _rewrote),
        mb=15,  # 12
        tier="commit",
        reads=(
            "scripts/build_vendor_marks.py",
            "webapp/assets/vendor-marks/",
            _GENERATED_MARKS,
            "webapp/package-lock.json",
            *_GATE,
        ),
        writes=(_GENERATED_MARKS,),
    ),
    Check(
        "optimizer-schemas",
        "py",
        _probe("scripts/build_optimizer_schemas.py", _rewrote),
        mb=110,  # 88
        tier="commit",
        # Its imports stay below presentation, so `ts-types`' served contract is no input of its.
        reads=(*_BELOW_PRESENTATION, "scripts/build_optimizer_schemas.py", f"{_EXAMPLE_PLUGIN_DIR}/"),
        writes=(
            "promptpotter/assets/optimizers/",
            "promptpotter/assets/checkin/",
            f"{_EXAMPLE_PLUGIN_DIR}/example_optimizer/resolved_schemas.json",
        ),
    ),
    Check(
        "specs",
        "py",
        _probe("scripts/build_specs.py", _rewrote),
        mb=230,  # 181
        tier="commit",
        reads=(*_ENGINE_RUNTIME, "scripts/build_specs.py", "docs/specs/"),
        writes=("docs/specs/",),
    ),
    Check(
        "schema-builds",
        "py",
        _probe(_SCHEMA_PROBE, _unbuilt_schemas),
        mb=230,  # 182
        reads=_ENGINE_RUNTIME,
    ),
    Check(
        "pytest",
        "py",
        _pytest,
        mb=460,  # 416 at x24's landing (Windows CI under 3.14, 2026-12-04), 38 MB above as before
        # Every script, as the suite imports them bare off pytest's `pythonpath`.
        reads=(*ENGINE_RUNTIME, "tests/", "scripts/"),
        platform_bound=True,
    ),
    # The script keeps a green per optimizer, keyed on the sources that optimizer reaches, so a run
    # by hand answers for it and the next gate reruns only the optimizers whose sources moved. It
    # regenerates `behaviour_keys.json` and the estimator corpus beside it, and is red where either
    # moved, or where a key would hash an id
    # cut from the held keys, which it never writes (`offline_run.py::behaviour_keys`), so a green
    # it keeps vouches for the key file it reads; that file is no `writes`, which
    # would queue every engine reader behind this landing check.
    # Its served values (`webapp/lib/served-values.generated.ts`) are no `writes` either, for the
    # same reason: red where they moved.
    Check(
        OFFLINE_RUN,
        "py",
        _offline_run,
        mb=OFFLINE_RUN_CAP_MB,  # the pool's legs peak at 1022 MB together at width 4
        tier="landing",
        slots=0.84 * OFFLINE_RUN_WIDEST,  # 3.34 at four children
        reads=(*OFFLINE_RUN_READS, "scripts/build_ts_types.py", _SERVED_VALUES, *_GATE),
        builds=(str(_OFFLINE_HOME),),
        platform_bound=True,
    ),
    Check(
        _CONTROLLED,
        "py",
        _offline_leg(clone_cache() / _CONTROLLED, "--controlled"),
        mb=545,  # 495 at x24's landing (Windows CI under 3.14, 2026-12-04)
        tier="landing",
        slots=1.5,  # 1.54, its two workspaces
        reads=(*OFFLINE_RUN_READS, *_GATE),
        platform_bound=True,
    ),
    # "web" as only `playwright` reads its world, so `--py` runs none; it runs the engine, so a
    # `--web` gate runs in the pinned venv `walk` serves from. Not platform-bound for the same
    # reason: CI's `windows` job walks nothing, so a world built there is read by no check.
    Check(
        "walk-world",
        "web",
        _walk_world,
        mb=390,  # 306 (12-05, the nested-read invariant; ~3 the arm fold); 237 -> 299 predates both, cause not found
        tier="landing",
        engine=True,
        reads=(*OFFLINE_RUN_READS, *_GATE),
        builds=(_WALK_WORLD,),
    ),
    Check(
        "optimizer-plugin",
        "py",
        _optimizer_plugin,
        mb=275,  # 218
        tier="landing",
        reads=(*OFFLINE_RUN_READS, f"{_EXAMPLE_PLUGIN_DIR}/", *_GATE),
        platform_bound=True,
    ),
    Check(
        "equals-main",
        "parity",
        _equals_main,
        mb=175,  # 140
        tier="landing",
        reads=(str(_OFFLINE_HOME),),
    ),
    Check("lockfile", "web", _lockfile, mb=0, tier="commit"),
    Check(
        "eslint",
        "web",
        _eslint,
        mb=2135,  # 1706
        slots=1.3,  # 1.27
        tier="commit",
        narrow=_own_files("webapp/", _LINTED, _ESLINT_CONFIG),
    ),
    Check(
        "vitest",
        "web",
        _vitest,
        mb=911,  # 729
        slots=1.3,  # 1.33
        narrow=_web_modules,
    ),
    Check(
        "vite-build",
        "web",
        lambda _: run(_node("npm", "run", "build"), _WEBAPP),
        mb=1360,  # 1086
        slots=1.6,  # 1.61
        # Inside `out/`, so vite's `emptyOutDir` takes it with the product it vouched for.
        builds=("webapp/out/.built-{key}",),
    ),
    # Its incremental `tsconfig.tsbuildinfo` is written only where its content moved.
    Check("tsc", "web", _tsc, mb=735, slots=2, tier="commit"),  # 586, 2.05
    Check(
        "playwright",
        "web",
        _playwright,
        mb=1680,  # 1344
        tier="landing",
        slots=0.6,  # 0.58: 109 CPU-s in 188 s, its servers' start included
        started=_e2e_served,
        # Both servers' backend is the offline world's (`e2e/serve_app.py`); `walk` walks its run.
        reads=(*_WEBAPP_READS, *OFFLINE_RUN_READS, "webapp/out/", os.path.join(_WALK_WORLDS, "")),
    ),
    Check("npm-audit", "release", _npm_audit, mb=115),  # 91
    Check("pip-audit", "release", _pip_audit, mb=220),  # 178 on a cold run, 151 warm
    Check("advisories", "release", _advisories, mb=115),  # 93
)


def _graph_order() -> list[Check]:
    placed: list[Check] = []
    while len(placed) < len(CHECKS):
        ready = [c for c in CHECKS if c not in placed and set(_producers(c, CHECKS)) <= set(placed)]
        if not ready:
            cycle = [c.name for c in CHECKS if c not in placed]
            raise AssertionError(f"the checks' writes and reads form a cycle among {cycle}")
        placed += ready
    return placed


_NAMED = {c.name: c for c in CHECKS}
_graph_order()
# The products the landing checks read, pinned beneath the derived edges.
assert {"vite-build", "walk-world"} <= {b.name for b in _builders(_NAMED["playwright"], CHECKS)}
assert {OFFLINE_RUN} <= {b.name for b in _builders(_NAMED["equals-main"], CHECKS)}


@dataclass(frozen=True)
class Result:
    check: Check
    rc: int
    out: str
    secs: float
    key: str | None
    kept: bool = False  # green on these inputs already, so not run
    # Every process it started, at once; `None` where no job object meters (off Windows).
    peak_mb: int | None = None
    # The CPU-s of every process it started: ÷ `secs` re-measures `Check.slots`.
    cpu_secs: float | None = None


def _execute(check: Check, sel: Selection, store: LastGreen | None) -> Result:
    metered.job = job = open_job()
    try:
        result = _verdict(check, sel, store)
    finally:
        metered.job = None
        peak, cpu = close_job(job)
    if result.kept:
        return result
    if peak is not None and peak > check.mb:
        # Red past its own run: no product it left (`offline_run.py`'s greens) vouches for a rerun.
        for path in check.builds:
            shutil.rmtree(REPO / path.format(key=result.key), ignore_errors=True)
        over = f"peaked at {peak} MB, over its {check.mb} MB cap.\n{result.out}"
        return dataclasses.replace(result, rc=result.rc or 1, out=over, peak_mb=peak, cpu_secs=cpu)
    return dataclasses.replace(result, peak_mb=peak, cpu_secs=cpu)


def _verdict(check: Check, sel: Selection, store: LastGreen | None) -> Result:
    began = time.monotonic()
    try:
        key = None if store is None else check.key(store)
        if store is not None and check.kept(store, key):
            return Result(check, 0, "", 0.0, key, kept=True)
        if sel.changed is not None and check.narrow is not None:
            mine = [path for path in sel.changed if reads(path, check.inputs() or ())]
            sel = dataclasses.replace(sel, narrowed=check.narrow(mine))
        rc, out = check.run(sel)
        narrowed = sel.narrowed is not None
        # The world stands under the key the gate began on; a tree a generator edited since asks
        # another, so what was built is for no tree anyone can name.
        elsewhere = check.builds == (_WALK_WORLD,) and Path(_WALK_WORLD.format(key=key)) != sel.walk_world
        if narrowed or elsewhere or (store is not None and check.key(store) != key):
            key = None  # narrowed, or edited while it ran: the verdict is for no tree anyone can name
        for path in check.builds if not rc and key is not None else ():
            (REPO / path.format(key=key)).touch()
    except Exception as exc:  # a broken check is a red check, never a silent skip
        logger.exception("check %s raised", check.name)
        rc, out, key = 1, f"{type(exc).__name__}: {exc}", None
    return Result(check, rc, out, time.monotonic() - began, key)


def _schedule(checks: Sequence[Check], sel: Selection, store: LastGreen | None) -> list[Result]:
    """Each check once its producers are done, beside every other the box's cores and memory still
    hold, memory read as it would start: what is available then, less every running check's cap,
    since a scanner or a process the gate never launched holds some. One that does not fit is held
    and asked again on a beat as memory frees; first the one most others wait on, then the widest.
    One too big for the box runs when nothing else does, and none starts past a timed check
    waiting for it to empty. While a
    timed check waits on its producers only they start, so it starts on a box they leave empty
    rather than once every check begun beside them has drained it."""
    done: dict[Check, Result] = {}
    running: set[Check] = set()
    started: set[Check] = set()
    waiting = Counter(p for c in checks for p in _producers(c, checks))
    moved = threading.Condition()

    def fed(check: Check) -> set[Check]:
        chain, todo = set[Check](), list(_producers(check, checks))
        while todo:
            if (producer := todo.pop()) not in chain:
                chain.add(producer)
                todo.extend(_producers(producer, checks))
        return chain

    chains = {check: fed(check) for check in checks if check.started is not None}

    def holding() -> set[Check] | None:
        """The producers a timed check still waits on, the only checks that may start; `None`
        where no timed check waits."""
        held = [
            chain
            for timed, chain in chains.items()
            if timed not in done and not done.keys() >= set(_producers(timed, checks))
        ]
        return set().union(*held) if held else None

    def cores(check: Check) -> float:
        return _CORES if check.started is not None and check not in started else check.slots

    def execute(check: Check) -> None:
        result = _execute(check, sel, store)
        with moved:
            # Its verdict line as it ends, so a long gate is watched; failures print at the end.
            if not result.kept:
                peak = f"{result.peak_mb or '-'} of {check.mb} MB"
                verdict = "FAIL" if result.rc else "ok"
                secs, cpu = result.secs, result.cpu_secs
                cores = "-" if cpu is None or not secs else f"{cpu / secs:.2f}"
                print(
                    f"{check.name:<24}{check.kind:<8}{verdict:>5}{secs:>8.1f}s{peak:>16}{cores:>6} cpu/wall", flush=True
                )
            running.discard(check)
            done[check] = result
            moved.notify()

    def watch_start(check: Check, probe: Callable[[], bool]) -> None:
        # A start says nothing on its own: its probe beats here, off the lock, until it answers.
        while check not in done and not probe():
            time.sleep(1)
        with moved:
            started.add(check)
            moved.notify()

    with moved:
        while len(done) < len(checks):
            ready = [
                c for c in checks if c not in done and c not in running and done.keys() >= set(_producers(c, checks))
            ]
            held, short = holding(), False
            for check in sorted(ready, key=lambda c: (-waiting[c], -cores(c), -c.mb)):
                if held is not None and check not in held:
                    continue
                over = bool(running) and sum(c.mb for c in running) + check.mb > free_mb()
                short = short or over
                if over or (running and sum(map(cores, running)) + cores(check) > _CORES):
                    # Behind a running timed check it waits out that check, not the narrow ones.
                    if check.started is not None and all(c.started is None for c in running):
                        break
                    continue
                running.add(check)
                # Daemons, so Ctrl+C ends the gate rather than waiting out each check.
                threading.Thread(target=execute, args=(check,), daemon=True).start()
                if check.started is not None:
                    threading.Thread(target=watch_start, args=(check, check.started), daemon=True).start()
            # Held on memory, it is asked again as the box frees some, not only as a check ends.
            moved.wait(_MEMORY_BEAT_S if short else None)
    return [done[check] for check in checks]


# How often a check held on memory reads the box again.
_MEMORY_BEAT_S = 2.0

# The one remote ref a push proves.
_PROVEN_REF = "refs/heads/main"
# What a checkout (a commit's index) borrows from the clone's main tree, as it reads
# that tree's venv and greens: the web checks' packages, which a side worktree has none of.
_BORROWED = ("webapp/node_modules",)
# The temp dir is the machine's: the clone's tag keeps one clone's sweep off another's checkouts.
_CHECKOUT = f"pp-tree-{digest(str(clone_root()).encode()).hex()[:8]}-"
_CHECKOUT_NAME = re.compile(rf"{_CHECKOUT}[0-9a-f]+-(\d+)")


def _link(link: Path, target: Path) -> None:
    if sys.platform == "win32":  # a junction: a directory symlink needs a privilege
        code, out = run(["cmd", "/c", "mklink", "/J", str(link), str(target)], REPO)
        if code:
            raise RuntimeError(f"mklink /J {link}: {out}")
    else:
        link.symlink_to(target, target_is_directory=True)


def _unlink_borrowed(tree: Path) -> None:
    # Each link goes before the tree, so no delete walks into what it points at.
    for link in (tree / rel for rel in _BORROWED):
        if link.is_symlink() or link.is_junction():
            os.unlink(link)


def _sweep_checkouts() -> None:
    """A checkout whose gate is gone was hard-killed before its own cleanup."""
    for tree in Path(tempfile.gettempdir()).glob(f"{_CHECKOUT}*"):
        if (named := _CHECKOUT_NAME.fullmatch(tree.name)) and not alive(int(named[1])):
            _unlink_borrowed(tree)
            shutil.rmtree(tree)
    code, out = git("worktree", "prune")
    if code:
        raise RuntimeError(f"git worktree prune: {out}")


@contextlib.contextmanager
def _checkout(commit: str, *, files: str | None = None) -> Iterator[Path]:
    """*commit* in a throwaway worktree; with *files* (a tree object), its index and files are
    that tree's, so `git diff --cached` there is the same change as here."""
    tree = Path(tempfile.gettempdir()) / f"{_CHECKOUT}{commit[:12]}-{os.getpid()}"
    lazy = ("--no-checkout",) if files else ()
    code, out = git("worktree", "add", "--detach", *lazy, str(tree), commit)
    if code:
        raise RuntimeError(f"git worktree add {commit}: {out}")
    lent = [rel for rel in _BORROWED if (clone_root() / rel).is_dir()]
    try:
        if files and (laid := run(["git", "read-tree", "--reset", "-u", files], tree))[0]:
            raise RuntimeError(f"git read-tree {files}: {laid[1]}")
        for rel in lent:
            _link(tree / rel, (clone_root() / rel).resolve())
        yield tree
    finally:
        _unlink_borrowed(tree)
        code, out = git("worktree", "remove", "-f", "-f", str(tree))
        if code:
            raise RuntimeError(f"git worktree remove {tree}: {out}")


def _proven_in(commit: str, asked: Sequence[str], *, files: str | None = None) -> int:
    """The tree a mode proves: the gate re-run on *asked* in *commit*'s own checkout (*files*, the
    index's tree laid over it), its cwd and PYTHONPATH that tree's, so every check reads that tree
    whether this gate re-execs into the pinned venv or borrows it (`_REEXEC` inherited)."""
    # A hook inherits the repo git located for it: in a linked worktree `GIT_DIR`, and a commit's
    # `GIT_INDEX_FILE`, would aim every git call in the checkout at the committing worktree's own
    # index. Git's own list of them, dropped: the checkout's `.git` names its repo.
    code, local = git("rev-parse", "--local-env-vars")
    if code:
        raise RuntimeError(f"git rev-parse --local-env-vars: {local}")
    for var in local.split():
        os.environ.pop(var, None)
    _sweep_checkouts()
    with _checkout(commit, files=files) as tree:
        argv = [sys.executable, "scripts/gate.py", *asked]
        env = {**os.environ, "PYTHONPATH": str(tree)}
        return subprocess.run(argv, cwd=tree, env=env, stdin=subprocess.DEVNULL).returncode


def _tree_is_index() -> bool:
    """Every file here is the index's: no unstaged edit or delete, and no untracked file."""
    unstaged, _ = git("diff", "--quiet")
    code, untracked = git("ls-files", "--others", "--exclude-standard")
    return unstaged == 0 and code == 0 and not untracked.strip()


def _prove_index() -> int:
    """`--staged` where this tree holds what the commit leaves out: the same gate, in a checkout
    of the index alone, so no check reads a file the commit does not carry."""
    # The commit's index is read once, into a tree; past it no git call reads or writes it.
    code, files = git("write-tree")
    if code:
        raise RuntimeError(f"git write-tree: {files}")
    _, head = git("rev-parse", "HEAD")
    print("gate[staged]: the tree holds unstaged work, so the index is checked in its own checkout")
    return _proven_in(head.strip(), sys.argv[1:], files=files.strip())


def _ci_of(commit: str) -> str | None:
    """CI's word on *commit*: `None` where the CI workflow's newest run on it concluded `success`,
    which covers every job in it, Linux's and Windows'; else why a push of it is refused."""
    line = '.[] | "\\(.status) \\(.conclusion) \\(.url)"'
    listed = ["gh", "run", "list", "--workflow", "CI", "--commit", commit, "--limit", "1"]
    try:
        rc, out = run([*listed, "--json", "status,conclusion,url", "-q", line], REPO)
    except FileNotFoundError:
        return "`gh` is not on PATH"
    if rc:
        return f"GitHub is unread: {out or 'gh could not list its runs'}"
    status, _, rest = out.partition(" ")
    if not status:
        return "CI has no run on it"
    conclusion, _, url = rest.partition(" ")
    if status != "completed":
        return f"CI's run is {status}, {url}"
    return None if conclusion == "success" else f"CI's run concluded {conclusion}, {url}"


def _prove_tips(refs: str) -> int:
    # *refs* is git's pre-push stdin: `<local ref> <local sha> <remote ref> <remote sha>` a line.
    # Only main is proven: a branch is work in flight, proven when it lands. An all-zero local
    # sha is a deletion: no tip to prove. A tip is proven by CI's word on it: nothing runs here.
    pushed = [line.split() for line in refs.splitlines()]
    tips = sorted({sha for _, sha, ref, _ in pushed if ref == _PROVEN_REF and set(sha) != {"0"}})
    refused = [(tip, why) for tip in tips if (why := _ci_of(tip)) is not None]
    for tip, why in refused:
        print(f"gate[push]: refused {tip}: {why}; read it with `gh pr checks`")
    return 1 if refused else 0


# The one list of the env every verdict is taken in; CI's and a release's gate build it too.
# `api`, `mcp`: mypy resolves fastapi and the MCP SDK. `harbor`, `dspy`, `mcp`: a test skipped
# for a missing extra never ran. `benchmarks`: the hub datasets the box offers start here too.
_PINNED_EXTRAS = ("dev", "api", "harbor", "dspy", "excel", "mcp", "benchmarks")
_LOCK_STAMP = _PINNED / "gate-lock.sha256"


def _install_digest(uv: str, extras: list[str]) -> str:
    """The resolved pinned set, never the lock's bytes: a lock edit outside the pinned extras, or
    the project's own version (a release bumps it and installs nothing else), moves nothing."""
    export = subprocess.run(
        [uv, "export", "--frozen", "--quiet", "--no-header", "--no-annotate", *extras],
        cwd=REPO,
        capture_output=True,
        encoding="utf-8",
    )
    if export.returncode:
        raise SystemExit(f"gate: `uv export --frozen` failed:\n{export.stderr}")
    return digest(export.stdout.encode()).hex()


def _editable_target() -> Path | None:
    # The tree `_PINNED`'s editable `promptpotter` imports from, read off its install record.
    sites = (*_PINNED.glob("Lib/site-packages"), *_PINNED.glob("lib/python*/site-packages"))
    dist = next(iter(metadata.distributions(name="promptpotter", path=[str(p) for p in sites])), None)
    record = dist.read_text("direct_url.json") if dist else None
    if not record:
        return None
    # Not `Path.from_uri` (3.13+): this runs before the re-exec, on whatever `python3` the hook names.
    return Path(url2pathname(urllib.parse.urlparse(json.loads(record)["url"]).path)).resolve()


def _surplus(uv: str, owner: Path, extras: list[str]) -> list[str]:
    """What the venv holds that an exact sync to the pinned extras would uninstall."""
    dry = subprocess.run(
        [uv, "sync", "--frozen", "--dry-run", *extras],
        cwd=owner,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if dry.returncode:
        raise SystemExit(f"gate: `uv sync --dry-run` failed:\n{dry.stdout}{dry.stderr}")
    said = (dry.stdout + dry.stderr).splitlines()

    def named(sign: str) -> set[str]:
        return {re.split(r"[=@ ]", ln[3:], maxsplit=1)[0] for ln in said if ln.startswith(sign)}

    # An editable install is reinstalled on every sync: out and in again is no surplus.
    return sorted(named(" - ") - named(" + "))


def _with_builders(checks: list[Check]) -> list[Check]:
    """`checks` plus every builder of a product they read, transitively, so `--only playwright`
    never reads a product older than its sources."""
    pulled, todo = list(checks), list(checks)
    while todo:
        for builder in _builders(todo.pop(), CHECKS):
            if builder not in pulled:
                pulled.append(builder)
                todo.append(builder)
    return pulled


# A `--web` gate asks no `py` check, yet playwright reads the walk world an engine check builds:
# what it pulls in must hold a pinned check, or the run re-execs nowhere.
if not any(c.pinned for c in _with_builders([_NAMED["playwright"]])):
    raise RuntimeError("playwright pulls in no engine check, so a --web gate re-execs nowhere")


def _kinds(args: argparse.Namespace) -> set[str]:
    selected = (("py", args.py), ("web", args.web), ("release", args.release), ("parity", args.against is not None))
    return {kind for kind, on in selected if on} or {"py", "web"}


def _asked(args: argparse.Namespace) -> set[str]:
    return {name for value in args.only for name in value.split(",") if name}


def _query(args: argparse.Namespace, sel: Selection) -> list[Check]:
    asked = _asked(args)
    checks = (
        [c for c in CHECKS if c.name in asked]
        if asked
        else [c for c in CHECKS if c.platform_bound]
        if args.platform_bound
        else [c for c in CHECKS if c.kind in _kinds(args) and (c.tier == "commit" or not args.staged)]
    )
    if sel.changed is not None and not asked:
        # A landing check is left to the landing, unless what changed is a script it reads that the
        # gate itself is not (`offline_run.py`, the world it reads): a break there shows nowhere else.
        # `--staged` asks only commit checks, so it keeps each that reads a staged path.
        checks = [
            c
            for c in checks
            if any(
                reads(path, c.inputs() or ())
                and (c.tier != "landing" or (path.startswith("scripts/") and path not in _GATE))
                for path in sel.changed
            )
        ]
    return sorted(checks if args.staged else _with_builders(checks), key=CHECKS.index)


def _reexec_pinned() -> None:
    # From another interpreter, `mypy` resolves different stubs than `uv.lock` pins.
    if os.environ.get(_REEXEC):
        return
    # A sync from another tree would re-point the owner's editable install.
    owner = _PINNED.resolve().parent
    extras = [arg for extra in _PINNED_EXTRAS for arg in ("--extra", extra)]
    exact = f"uv sync --frozen {' '.join(extras)}"
    uv = shutil.which("uv")
    if not uv:
        raise SystemExit(f"gate: `uv` is not on PATH, so the locked env is unreachable.\nRun: {exact}")
    locked = _install_digest(uv, extras)
    bindir = _PINNED / ("Scripts" if sys.platform == "win32" else "bin")
    python = bindir / ("python.exe" if sys.platform == "win32" else "python")
    stamped = _LOCK_STAMP.exists() and _LOCK_STAMP.read_text() == locked
    target = _editable_target()
    fresh = python.exists() and stamped and target == owner
    if not fresh:
        if owner != REPO:
            remedy = (
                f"Run the gate in {owner}: it syncs the clone's venv."
                if stamped
                else f"Run `git -C {owner} switch --detach <sha>`, then the gate in {owner}: only "
                f"that tree syncs the venv, and the switch moves the shared main tree."
            )
            raise SystemExit(
                f"gate: {_PINNED} is {owner}'s venv, and the gate never syncs a venv this tree "
                f"does not own (pins {'match' if stamped else 'differ'}, editable on {target}).\n"
                f"{remedy}"
            )
        if subprocess.run([uv, "sync", "--frozen", "--inexact", *extras], cwd=REPO).returncode:
            raise SystemExit("gate: `uv sync` could not build the locked env.")
        _LOCK_STAMP.write_text(locked)
    # `--inexact` keeps what an exact sync would uninstall, so a surplus is refused, never dropped.
    if surplus := _surplus(uv, owner, extras):
        raise SystemExit(
            f"gate: {_PINNED} holds {', '.join(surplus)} beyond the pinned extras, and an optional "
            f"import loads what the gate would measure. Run in {owner}: {exact}"
        )
    if fresh and Path(sys.prefix) == _PINNED and target == REPO:
        return
    proc = subprocess.run(
        [str(python), __file__, *sys.argv[1:]],
        cwd=REPO,
        env={
            **os.environ,
            _REEXEC: "1",
            "VIRTUAL_ENV": str(_PINNED),
            # A borrowed venv's editable install names its owner; the checks read this tree.
            "PYTHONPATH": os.pathsep.join(filter(None, (str(REPO), os.environ.get("PYTHONPATH")))),
            "PATH": f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}",
        },
    )
    raise SystemExit(proc.returncode)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run every check CI runs.")
    parser.add_argument("--py", action="store_true", help="only the Python half (CI's `check` job)")
    parser.add_argument("--web", action="store_true", help="only the webapp half (CI's `webapp` job)")
    parser.add_argument(
        "--release",
        action="store_true",
        help="the pre-release advisory checks (network-bound; never in the default run)",
    )
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--staged", action="store_true", help="the pre-commit fast set, scoped to staged files")
    scope.add_argument(
        "--push",
        action="store_true",
        help="the pre-push hook: CI's word on the tip pushed to main, which runs nothing here",
    )
    scope.add_argument(
        "--changed",
        action="store_true",
        help="while iterating: the checks that read a file changed since HEAD (on a clean tree, "
        "since the merge-base with the branch's upstream or nearest origin/land/*, named on stdout), "
        "and inside ruff, eslint and vitest only what owns one",
    )
    scope.add_argument(
        "--platform-bound", action="store_true", help="the checks whose verdict is the platform's (CI's `windows` job)"
    )
    parser.add_argument(
        "--only",
        metavar="NAME",
        action="append",
        default=[],
        help="checks by name, the flag repeated or the names comma-separated",
    )
    parser.add_argument(
        "--against",
        metavar="HOME",
        type=Path,
        help="a landing's parity (`equals-main`): the offline run's traces against this home's",
    )
    parser.add_argument(
        "--derived", action="store_true", help="under --against: `equals-main` fails on a moved derived file too"
    )
    parser.add_argument(
        "--walk-world",
        action="store_true",
        help="answer this tree's walk world on stdout, building it when absent (`npm run e2e` asks)",
    )
    parser.add_argument("--commit-msg", metavar="FILE", help="the commit-msg hook: a subject opening on ASCII")
    return parser


def main() -> int:
    # Tools print ✖ and →, which raise on a cp1252 console while REPORTING the failure.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    end_children_with_this_process()
    parser = _parser()
    args = parser.parse_args()
    if args.commit_msg:
        subject = Path(args.commit_msg).read_bytes().split(b"\n", 1)[0]
        if not subject[:1].isascii():
            # A BOM (`EF BB BF`, PowerShell's `Out-File`) hides in front of the type `git log` greps.
            print(f"gate: the commit subject opens on a non-ASCII byte: {subject!r}")
            return 1
        return 0
    if args.push:
        return _prove_tips(sys.stdin.read())

    answer = sys.stdout
    if args.walk_world:
        # The path alone on stdout, which `playwright.config.ts` reads; the check reports on stderr.
        args.only = ["walk-world"]
        sys.stdout = sys.stderr
    asked = _asked(args)
    if unknown := sorted(asked - _NAMED.keys()):
        parser.error(f"no such check: {', '.join(unknown)} (have: {', '.join(_NAMED)})")
    if args.against is None and any(_NAMED[name].kind == "parity" for name in asked):
        parser.error("equals-main reads the home `--against` names")
    if args.platform_bound and (asked or _kinds(args) != {"py", "web"}):
        parser.error("--platform-bound names its own checks: no --only, --py, --web or --release")
    if args.derived and args.against is None:
        parser.error("--derived judges equals-main, which reads the home `--against` names")

    sel = Selection.build(args.staged, args.changed)
    checks = _query(args, sel)
    # Over the very checks the run executes, builders included: `--web` runs walk-world, an engine run.
    if any(c.pinned for c in checks):
        _reexec_pinned()
    if sel.note:
        print(sel.note)
    if args.staged and checks and not _tree_is_index():
        return _prove_index()
    kinds = "+".join(sorted(_kinds(args)))
    label = (
        "staged" if args.staged else "platform-bound" if args.platform_bound else kinds + ("/changed" * args.changed)
    )
    # A CI runner has no sibling to queue behind, so it takes the lock like a desk does.
    unqueued = all(c.tier == "commit" for c in checks)
    queue_behind_siblings(f"gate[{label}]", exempt=unqueued)
    free_at_start = free_mb()

    # `--staged` checks less than any key names, so it neither reads nor records a green, and CI
    # keeps none; the walk world is keyed all the same, on the tree that builds it.
    store = None if args.staged else LastGreen.open()
    tree = store or LastGreen.of_tree()
    world_key = None if tree is None else _NAMED["walk-world"].key(tree)
    sel = dataclasses.replace(
        sel,
        walk_world=None if world_key is None else Path(_WALK_WORLD.format(key=world_key)),
        unqueued=unqueued,
        against=args.against,
        derived=args.derived,
    )
    started = time.monotonic()
    # CI's configuration, never the desk's: no `.env` and no workspace, or a verdict reads either.
    with tempfile.TemporaryDirectory(prefix="pp-gate-", ignore_cleanup_errors=True) as home:
        os.environ["PROMPTPOTTER_HOME"] = home
        os.environ["PROMPTPOTTER_ENV_FILE"] = str(Path(home) / ".env")
        # Off the data root, as the box's credential is (`identity/sealing.py::key_path`).
        os.environ["BOX_KEY_FILE"] = f"{home}.box.key"
        os.environ["RELEASE_CHECK"] = "false"
        results = _schedule(checks, sel, store)
    Path(f"{home}.box.key").unlink(missing_ok=True)
    total = time.monotonic() - started
    if store is not None:
        store.record({r.check.name: None if r.rc else r.key for r in results if not r.kept})
    failed = [r for r in results if r.rc]
    kept = sum(r.kept for r in results)
    unchanged = f", {kept} unchanged since green" if kept else ""

    for r in failed:
        print(f"\n--- {r.check.name} ---\n{r.out}")
    busy = sum(r.secs for r in results)
    timed = f"{total:.1f}s ({busy:.1f}s of checks, at {free_at_start} MB free on {_CORES} cores)"
    if failed:
        print(
            "\nChange the failing fact where it is DECIDED, not where it shows. Green on rerun, or"
            "\nred only on this machine, is a defect in the gate or the desk, never a pass."
        )
        print(f"\ngate[{label}]: {len(results)} checks, {len(failed)} failed{unchanged}, {timed}")
        return 1
    print(f"gate[{label}]: {len(results)} checks green in {timed}{unchanged}")
    if args.walk_world:
        print(sel.world, file=answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
