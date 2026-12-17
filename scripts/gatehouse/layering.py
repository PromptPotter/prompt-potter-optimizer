"""The `layering` check: the import ladder, the seven pieces and the fences, which the surface ledger counts against."""

import ast
from dataclasses import dataclass
from pathlib import Path

from last_green import reads
from processes import REPO, Outcome

from gatehouse.kit import EXAMPLE_PLUGIN_DIR, sources
from gatehouse.selection import Selection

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
                    "webapp_bundle",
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
            *_modules("domain/", "strict_model", "job", "run_handles", "cycle_paths", "records/box", "refusal"),
            *_modules("infrastructure/", "heartbeat", "holders", "producer_lock", "power", "docker_host", "outbound"),
            *_modules("infrastructure/", "data_root", "landed"),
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
            *_modules(_STORE, "measurement_archive", "archive_queries", "command_log", "stores"),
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
            *_modules(_STORE, "dataset_access", "draft_store", "visit_records"),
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
                *("records/llm_calls", "records/provider", "round_ending"),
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
            *_modules("domain/", "command_effects", "command_events", "command_kinds", "command_payloads"),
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
            *_modules(_APP, "head_to_head_price", "notices", "origin_listing", "release_notice", "webapp_bundle"),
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


def without_code(path: Path) -> bool:
    body = ast.parse(path.read_text(encoding="utf-8")).body
    return all(isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) for s in body)


@dataclass(frozen=True)
class Walked:
    """What the ladder and the pieces read: each package file's imported package files, named under
    `promptpotter/` (function bodies and `TYPE_CHECKING` included: a layer a type crosses is crossed);
    the `__init__.py` files holding no code; and each example plugin file's package imports, named
    from the repo. The surface ledger hands its kept facts (`complexity_ledger.py::_edges_against`)."""

    imports: dict[str, set[str]]
    bare: frozenset[str]
    plugin: dict[str, set[str]]


def plugin_files(root: Path = REPO) -> list[Path]:
    return sources(root / EXAMPLE_PLUGIN_DIR, "*.py")


def walked() -> Walked:
    """This tree's, read off its files."""
    # A check runs in the pinned venv; this module's own imports also run under the bare one.
    from promptpotter.shared.import_walk import imported_files, package_imports, package_modules

    package = REPO / "promptpotter"
    imports = {
        path.relative_to(package).as_posix(): {target.removeprefix("promptpotter/") for target in imported_files(path)}
        for path in sources(package, "*.py")
    }
    bare = frozenset(rel for rel in imports if rel.endswith("__init__.py") and without_code(package / rel))
    files = package_modules(REPO)
    plugin = {
        path.relative_to(REPO).as_posix(): {files[n].removeprefix("promptpotter/") for n in package_imports(path)}
        for path in plugin_files()
    }
    return Walked(imports, bare, plugin)


def _counted(walk: Walked) -> set[str]:
    """*walk*'s modules an import can end at. A package `__init__` holding no code is none: naming
    a submodule names it too, and it runs nothing."""
    return set(walk.imports) - walk.bare


def pieces(walk: Walked | None = None) -> tuple[list[str], list[tuple[str, str]]]:
    """The package's modules `_PIECES` does not place, and the imports against the piece order (each
    file pair once): those whose target sits in a piece after its source's."""
    walk = walk or walked()
    counted = _counted(walk)
    piece = {rel: at for rel in counted if (at := _placed(rel, _PIECES)) is not None}
    against = sorted((s, t) for s in piece for t in walk.imports[s] if t in piece and piece[t] > piece[s])
    return sorted(counted - piece.keys()), against


def piece_pairs(edges: list[tuple[str, str]]) -> dict[str, list[str]]:
    """*edges* under their pieces' pair, the most crowded pair first."""
    rows: dict[str, list[str]] = {}
    for source, target in edges:
        ends = [_PIECES[at][0] for at in (_placed(source, _PIECES), _placed(target, _PIECES)) if at is not None]
        rows.setdefault(" -> ".join(ends), []).append(f"{source} -> {target}")
    return dict(sorted(rows.items(), key=lambda row: -len(row[1])))


def ladder(walk: Walked | None = None) -> tuple[list[str], list[str], list[tuple[str, str]]]:
    """The package's modules `_LADDER` does not place; the imports leaving their layer; and the
    imports against the ladder (each file pair once), a member's being each one `_MEMBER_FENCE`
    bars."""
    walk = walk or walked()
    counted = _counted(walk)
    rank = {rel: at for rel in counted if (at := _placed(rel)) is not None}
    edges = {rel: walk.imports[rel] & counted for rel in counted}
    edges |= {rel: named & counted for rel, named in walk.plugin.items()}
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


def layering(_: Selection) -> Outcome:
    walk = walked()
    hits = [
        f"{who or 'promptpotter/'}* must not import {' or '.join(banned)} — {source} imports {target}"
        for who, banned, exempt in _LAYERING
        for source, targets in sorted(walk.imports.items())
        if source.startswith(who) and not (exempt and source.startswith(exempt))
        for target in sorted(targets)
        if target != "__init__.py" and reads(target, banned)
    ]
    unplaced, crossings, _edges = ladder(walk)
    hits += [f"{rel}: no `_LADDER` rank places it" for rel in unplaced] + crossings
    hits += [f"{rel}: no `_PIECES` row places it" for rel in pieces(walk)[0]]
    hits += [
        f"{entry}: a `{name}` row names no module"
        for name, table in (("_LADDER", _LADDER), ("_PIECES", _PIECES))
        for _, entries in table
        for entry in entries
        if not any(rel.startswith(entry) for rel in walk.imports)
    ]
    return (1, "\n".join(hits)) if hits else (0, "")
