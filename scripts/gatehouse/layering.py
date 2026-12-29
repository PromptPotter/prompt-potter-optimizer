"""The `layering` check: the import ladder and the fences, whose edges `complexity_ledger.py` counts."""

import ast
from collections.abc import Mapping
from dataclasses import dataclass

from last_green import reads
from processes import REPO, Outcome

from gatehouse.kit import EXAMPLE_PLUGIN_DIR, tree_files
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
# the admin bot rings the operator's channel itself (`identity/outbound.py::notify_operator`).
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
    # Who may enter, on the store's plain files: nothing here knows a campaign.
    ("access", ("infrastructure/identity/", *map("infrastructure/store/{}.py".format, ("doc", "io", "lines", "root")))),
    # What an account is and what the host tells it: under everything that knows a campaign.
    ("accounts", tuple(f"{_APP}{m}.py" for m in ("account", "bulletins", "release_notice"))),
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
                    "classification.py",
                    "paired.py",
                    "race_protocol.py",
                    "replies.py",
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
        (f"{_APP}jobs/", *(f"{_APP}{m}.py" for m in ("run_stop", "run_phase_control", "account_holdings"))),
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
                    "backend_listing",
                    "browser_sign_in",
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
_LAYER_HEADS = ("shared", "domain", "config", "access", "G", "presentation")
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
# The knots the backbone's moves cut, one row each by the files on its two ends: `complexity_ledger.py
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


def _placed(rel: str) -> int | None:
    """*rel*'s rank on `_LADDER`, by the longest entry naming it."""
    found = [
        (len(entry), at)
        for at, (_, entries) in enumerate(_LADDER)
        for entry in entries
        if rel == entry or (entry.endswith("/") and rel.startswith(entry))
    ]
    return max(found)[1] if found else None


def _without_code(text: str) -> bool:
    return all(isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) for s in ast.parse(text).body)


@dataclass(frozen=True)
class Walked:
    """What the ladder reads: each package file's imported package files, named under
    `promptpotter/` (function bodies and `TYPE_CHECKING` included: a layer a type crosses is crossed);
    the `__init__.py` files holding no code; and each example plugin file's package imports, named
    from the repo."""

    imports: dict[str, set[str]]
    bare: frozenset[str]
    plugin: dict[str, set[str]]


def walked(files: Mapping[str, str]) -> Walked:
    """The tree *files* is, each file's text by its name; a text two trees share is parsed once."""
    # A check runs in the pinned venv; this module's own imports also run under the bare one.
    from promptpotter.shared.import_walk import imported_names, module_name

    root = "promptpotter/"
    package = {rel.removeprefix(root): rel for rel in files if rel.startswith(root) and rel.endswith(".py")}
    modules = {module_name(rel): name for name, rel in package.items()}

    def imports(rel: str) -> set[str]:
        return {modules[n] for n in imported_names(rel, files[rel]) if n in modules}

    return Walked(
        imports={name: imports(rel) for name, rel in package.items()},
        bare=frozenset(
            name for name, rel in package.items() if name.endswith("__init__.py") and _without_code(files[rel])
        ),
        plugin={rel: imports(rel) for rel in files if rel.startswith(f"{EXAMPLE_PLUGIN_DIR}/")},
    )


def _counted(walk: Walked) -> set[str]:
    """*walk*'s modules an import can end at. A package `__init__` holding no code is none: naming
    a submodule names it too, and it runs nothing."""
    return set(walk.imports) - walk.bare


def ladder(walk: Walked) -> tuple[list[str], list[str], list[tuple[str, str]]]:
    """The package's modules `_LADDER` does not place; the imports leaving their layer; and the
    imports against the ladder (each file pair once), a member's being each one `_MEMBER_FENCE`
    bars."""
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
    walk = walked(tree_files())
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
    hits += [
        f"{entry}: a `_LADDER` row names no module"
        for _, entries in _LADDER
        for entry in entries
        if not any(rel.startswith(entry) for rel in walk.imports)
    ]
    return (1, "\n".join(hits)) if hits else (0, "")
