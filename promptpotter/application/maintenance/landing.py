"""A landing's one write to the data root, under the code it lands: every file proven to load, and all of it written
only where nothing refuses. No data is translated: a run one file of which does not load is set aside whole, listed and
unread. Nothing may roll the code back once it has written: the old code would run on what it wrote."""

import contextlib
import json
import math
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path, PurePath
from typing import NamedTuple

from pydantic import ValidationError

from promptpotter import connectors
from promptpotter.application import health
from promptpotter.application.bench.export import ExportProjection
from promptpotter.application.commands.dispatcher import kept_answer_shape
from promptpotter.application.datasets.authored import defaults_config, read_dataset_definition, runnable_definition
from promptpotter.application.datasets.loaders import CORE_PANEL_RECIPES
from promptpotter.application.datasets.prompts import proven_origin
from promptpotter.application.inner import spawn
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.notices import tell_landed
from promptpotter.application.optimizer_contract import NODE_MEMBERS
from promptpotter.application.optimizer_manifest import (
    bench_choice,
    checkin_manifest,
    optimizer_names,
    select_optimizer,
)
from promptpotter.application.optimizers import builtin_members, rewrite
from promptpotter.application.pipeline_resolve import refuse_origin_as_resolved
from promptpotter.application.scoring.closed_rounds import RoundFileProjection
from promptpotter.application.scoring.formula.compiler import campaign_bindings
from promptpotter.application.views.readout import ReadoutProjection
from promptpotter.config.paths import BOX_LOG_FILE, LANDED_SCHEMA_FILE, jobs_dir, long_form
from promptpotter.config.settings import APP_VERSION, release_order
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.dataset_source import PANEL_RECIPES
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.optimizer_state import STATE_KINDS
from promptpotter.domain.records.llm_calls import REPLY_KINDS
from promptpotter.domain.spend import usd_sum
from promptpotter.domain.strict_model import FrozenModel, filed_json
from promptpotter.infrastructure import producer_lock, projections
from promptpotter.infrastructure.data_root import (
    CHECKIN_SHADOW,
    DATASET_ORIGIN,
    DATASET_SET,
    KINDS,
    LOAD_ERRORS,
    OPTIMIZER_SHADOW,
    PAID_CACHES,
    RESTATED_COUPON,
    SET_ASIDE_DIR,
    DroppedRow,
    Found,
    beside_survivors,
    classify,
    drop_unloadable_rows,
    kept_rows,
    run_owner,
    stated_bills,
    unloadable_why,
)
from promptpotter.infrastructure.identity.accounts import is_declared_host
from promptpotter.infrastructure.identity.grants import IdentityPaths, list_grants
from promptpotter.infrastructure.identity.private_root import hold_private
from promptpotter.infrastructure.identity.tokens import torn_rows
from promptpotter.infrastructure.identity.user_store import USER_FILE, UserStore
from promptpotter.infrastructure.landed import landed_as_stamped, landed_stamp, landing_key
from promptpotter.infrastructure.projections.live_dashboard import DashboardCheckout
from promptpotter.infrastructure.store.campaign_store import CycleIndexProjection
from promptpotter.infrastructure.store.cycle_log import CYCLE_FILES
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_SWAP_DIR,
    check_shipped_framings,
    complete_definition_swap,
    tenant_dataset,
)
from promptpotter.infrastructure.store.file_kinds import Fate
from promptpotter.infrastructure.store.io import (
    CAMPAIGNS_DIR,
    complete_durable,
    iter_files,
    make_workspace,
    move_tree,
    read_json_tolerant,
    read_lines,
    remove_bare_dir,
    take_lock,
    unlink_robust,
    write_lock_name,
    write_text,
)
from promptpotter.infrastructure.store.layout import OLDER_RUNS_DIR, CampaignLayout
from promptpotter.infrastructure.store.lines import read_fault, read_rows
from promptpotter.infrastructure.store.measurement_archive import MeasurementArchive
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.root import Root, in_inner_tree, inner_parts
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import PotterError, UnavailableError
from promptpotter.shared.identity import DELEGABLE_CAPABILITIES, HOST_ACCOUNT_ID, default_identity
from promptpotter.shared.named_rows import walked
from promptpotter.shared.plugin_registry import refuse_unread_groups


def shipped_members() -> tuple[tuple[str, object], ...]:
    """Every member this release ships, by its module: the built-in optimizers' and the library's
    `rewrite`. Never `NODE_MEMBERS.table`, which holds the plugins of whichever machine builds."""
    return (*builtin_members(), (rewrite.__name__, rewrite.REWRITE))


def complete_registries() -> None:
    """Every registry whose members import back up the stack, completed as this module imports:
    every entry imports it to land, so no process reads a ledger or a member before. The recursion's
    connector and the library's `rewrite` are the application's own built-ins, registered here; the roster gains the readers no
    run imports, every projection and the health probes' standing."""
    connectors.CONNECTORS.complete((spawn.__name__, spawn.CONNECTOR))
    PANEL_RECIPES.complete(
        ("core", CORE_PANEL_RECIPES),
        *((f"connector {n!r}", c.panel_recipes) for n, c in connectors.CONNECTORS.table.items()),
    )
    for name, connector in connectors.CONNECTORS.table.items():
        try:
            campaign_bindings(connector, (), frozenset())
        except ValueError as exc:
            raise RuntimeError(f"[{connectors.CONNECTORS.origins[name]}] {exc}") from exc
    NODE_MEMBERS.complete(*shipped_members())
    refuse_unread_groups()
    for member in NODE_MEMBERS.table.values():
        member.complete()
    STATE_KINDS.complete()
    REPLY_KINDS.complete()
    CYCLE_FILES[:] = (
        lambda stores, hop: DashboardCheckout(CycleDir(stores.campaigns.cycle_dir(hop))),
        ReadoutProjection,
        lambda stores, hop: CycleIndexProjection(stores.campaigns, hop),
        RoundFileProjection,
        ExportProjection,
    )
    complete_durable(tuple(p for kind in KINDS if kind.durable for p in kind.patterns))
    walked(projections)
    LedgerIndex.readers(*health.LEDGER_FOLDS)
    LedgerIndex.check_every_arm_read()


def check_treatment(name: str, root: Root) -> None:
    """An optimizer as every launch reads it, an install shadow included, under the defaults' grading; its source
    digest raises on a prompt-shaping helper nothing hashes."""
    select_optimizer(bench_choice(root, name), root).treatment(defaults_config(root))


def check_every_treatment(root: Root) -> None:
    """Every optimizer, and the check-in as every check-in and mint reads it, an install shadow
    included: a process serving any campaign reads them all at entry."""
    for name in optimizer_names(root):
        check_treatment(name, root)
    checkin_manifest(root)


class Paid(NamedTuple):
    """Banked answers a landing drops, and what those that state a cost say they cost."""

    answers: int
    usd: float
    unstated: int

    @classmethod
    def of(cls, found: Found, raws: Iterable[str]) -> Paid | None:
        if found.kind not in PAID_CACHES or found.lock:
            return None
        bills = [stated_bills(raw) for raw in raws]
        stated = [usd_sum(*parts) for parts in bills if parts]
        return cls(len(bills), usd_sum(*stated), len(bills) - len(stated))

    @property
    def said(self) -> str:
        if self.unstated == self.answers:
            return "none states a cost"
        return f"{usd_text(self.usd)} stated" + (f", {self.unstated:,} state no cost" if self.unstated else "")


class Unloadable(NamedTuple):
    path: Path
    found: Found
    why: str
    # On a paid cache's file, which drops whole.
    paid: Paid | None = None

    @property
    def said(self) -> str:
        return f"{self.found.kind.fate.value} {self.found.kind.name} {self.path}: {self.why}"


class RowDrops(NamedTuple):
    """A line cache's rows its reader refuses, counted by why (`file_kinds.py::Kind.drops_rows`)."""

    path: Path
    found: Found
    why: Counter[str]
    paid: Paid | None

    @classmethod
    def of(cls, path: Path, found: Found, dropped: Sequence[DroppedRow]) -> RowDrops:
        return cls(path, found, Counter(one.why for one in dropped), Paid.of(found, (one.line for one in dropped)))

    @property
    def said(self) -> str:
        kind = self.found.kind
        whys = "; ".join(f"{n} {why}" for why, n in self.why.most_common())
        return f"{self.why.total()} row(s) of {kind.fate.value} {kind.name} {self.path}: {whys}"


# What goes with a shared file set aside, a new one begun in its place: no other file holds it.
_LOST = {
    "command log": "; a new one begins without which runs were compared and the name each had there (the runs stay, each "
    "on its own), what was pressed, and the keys a retry is known by",
    "ruler": "; a new one begins without the difficulty ratings, which later runs measure again",
    "box log": "; a new one begins without the history of jobs, and today's launch counts, so each account's daily quota starts again",
}


class SetAside(NamedTuple):
    """A run's directory, one of its L4 inner runs', a draft's, or one file, that this code does not read whole, moved
    as it is."""

    what: str
    path: Path
    to: Path
    why: str
    lost: str = ""

    @property
    def said(self) -> str:
        return f"{self.what} {self.path} into {self.to}: {self.why}{self.lost}"


class LandingRefusal(NamedTuple):
    """What refuses a landing, the paths that do and its remedy."""

    why: str
    paths: tuple[Path, ...]
    remedy: str = ""

    @property
    def said(self) -> str:
        return f"{self.why}: {self.remedy}" if self.remedy else self.why


# A refusal names its first few paths; its act, a dry run, lists every one.
_NAMED = 3


class Landing(NamedTuple):
    # Each cache file that does not load, and each line cache's rows that do not: what the landing drops, an entry's
    # only where none was paid for (`unasked`).
    caches: tuple[Unloadable, ...] = ()
    rows: tuple[RowDrops, ...] = ()
    proven: int = 0
    # What refuses the landing: a file no row names beside survivors (`beside_survivors`), and a survivor that does not load.
    unknown: tuple[Path, ...] = ()
    unloadable: tuple[Unloadable, ...] = ()
    moved: tuple[SetAside, ...] = ()
    # An account's dataset file that does not load, kept byte for byte: it blocks its own dataset, never the landing.
    blocked: tuple[Unloadable, ...] = ()
    # A definition swap committed and not yet laid (`dataset_access.py::complete_definition_swap`).
    swaps: tuple[Path, ...] = ()
    # A newer release's root (`landed_newer`), or one a run of the code that landed it still writes (`_landed_under_a_run`):
    # no file of it was read.
    unread: LandingRefusal | None = None
    # An account dataset's origin that loads, which no campaign resolved and no proof reads as Start does (`_start_why`).
    unproven: tuple[Unloadable, ...] = ()
    # This code's key is the root's already (`_landed`).
    landed: bool = False

    @property
    def changes(self) -> bool:
        """Whether it moves the root's key or a file of it: a deploy copies and lands the root only where it does."""
        return not self.landed or any((self.swaps, self.caches, self.rows, self.moved))

    @property
    def refused(self) -> LandingRefusal | None:
        if self.unread is not None:
            return self.unread
        if self.unloadable:
            return LandingRefusal(
                "a survivor does not load",
                tuple(one.path for one in self.unloadable),
                "the hand edit named under `Breaking` at https://github.com/PromptPotter/prompt-potter-optimizer/blob/"
                f"v{APP_VERSION}/CHANGELOG.md (a build between releases: at its own commit), the release that wrote it, "
                "or a backup",
            )
        if self.unknown:
            return LandingRefusal(
                "a file no row names lies beside an account's own files or the box's grants",
                self.unknown,
                "it may hold money under an older release's name: land each release between in turn (one this code "
                "writes owes a row in `data_root.py::KINDS`)",
            )
        return None

    @property
    def refusal(self) -> str | None:
        return None if self.refused is None else self.refused.said

    @property
    def paid(self) -> dict[Path, tuple[str, Paid]]:
        """Each file it drops banked answers of: its kind, and those."""
        drops: tuple[Unloadable | RowDrops, ...] = (*self.caches, *self.rows)
        return {one.path: (one.found.kind.name, one.paid) for one in drops if one.paid is not None}

    @property
    def paid_said(self) -> tuple[str, ...]:
        by: dict[str, Paid] = {}
        for name, paid in self.paid.values():
            was = by.get(name, Paid(0, 0.0, 0))
            by[name] = Paid(was.answers + paid.answers, was.usd + paid.usd, was.unstated + paid.unstated)
        return tuple(f"drop {paid.answers:,} paid {name}: {paid.said}" for name, paid in sorted(by.items()))

    @property
    def unasked(self) -> LandingRefusal | None:
        """Why no entry applies it, though `land-data` does: what somebody paid for goes on that command alone."""
        if not self.paid:
            return None
        return LandingRefusal(
            f"it would {'; '.join(self.paid_said)}, which this code cannot read",
            tuple(self.paid),
            "`land-data` drops them on your word, and each is bought again when next needed",
        )

    @property
    def said(self) -> tuple[str, ...]:
        """What applying it writes, drops, moves and keeps, a line each, the paid answers first: the stamp keeps them."""
        return (
            *self.paid_said,
            *(f"complete the definition swap {swap}" for swap in self.swaps),
            *(f"drop {one.said}" for one in self.caches),
            *(f"drop {one.said}" for one in self.rows),
            *(f"keep {one.said}: its dataset starts nothing until it is edited" for one in self.blocked),
            *(f"set aside {one.said}" for one in self.moved),
        )

    @property
    def counts(self) -> tuple[str, ...]:
        """Its lines counted by what each does to which kind: a line a kind, however large the landing."""
        dropped = Counter(one.found.kind.name for one in self.caches)
        rows: Counter[tuple[str, str]] = Counter()
        for one in self.rows:
            rows.update({(one.found.kind.name, why): n for why, n in one.why.items()})
        aside = Counter((one.what, one.lost) for one in self.moved)
        return (
            *(f"drop {n} {name}" for name, n in sorted(dropped.items())),
            *(f"drop {n} {name} row(s), {why}" for (name, why), n in rows.most_common()),
            *(f"set aside {n} {what}(s){lost}" for (what, lost), n in aside.items()),
            *((f"keep {len(self.blocked)} dataset file(s) that do not load",) if self.blocked else ()),
            *((f"leave {len(self.unproven)} dataset origin(s) unproven",) if self.unproven else ()),
        )


def _kept_answer_why(path: Path) -> str | None:
    """Where a command log's applied end keeps an answer its ask's kind does not read: a retry or a host read of it
    raises, so the landing reads every one (`dispatcher.py::kept_answer`)."""
    kinds: dict[str, CommandKind] = {}
    for at, row in enumerate(read_rows(path, json.loads), start=1):
        if row["record_type"] == "command":
            kinds[row["command_id"]] = CommandKind(row["kind"])
        elif row["record_type"] == "command_ack" and row.get("answer") is not None:
            kind = kinds.get(row["command_id"])
            if kind is None or (shape := kept_answer_shape(kind)) is None:
                return f"line {at}: an answer no ask of this log keeps"
            try:
                shape.validate_python(row["answer"])
            except ValidationError as exc:
                return f"line {at}: a kept {kind.value} answer does not read: {exc.errors()[0]['msg']}"
    return None


def _older_runs(root: Root, seen: Mapping[Path, tuple[Found | None, str | None]]) -> dict[Path, str]:
    """Why each campaign and draft directory goes aside, a run being read whole or not at all: a file a row names, its
    own or an L4 inner run's it spawned, does not load, or it has no manifest."""
    old: dict[Path, str] = {}
    for path, (found, why) in seen.items():
        if found is None or (owner := run_owner(path.relative_to(root.home))) is None:
            continue
        unit = root.home / owner
        if why is not None:
            old.setdefault(unit, f"{path.name}: {why}")
        elif unit.parent.name == CAMPAIGNS_DIR and CampaignLayout(unit).manifest not in seen:
            if path.is_relative_to(unit):
                old.setdefault(unit, "its mint was cut short before its manifest")
            elif (unit.parent.parent / OLDER_RUNS_DIR / unit.name).is_dir():
                old.setdefault(unit, "the rest of it is set aside already")
    return old


def _run_moves(root: Root, unit: Path, why: str) -> Iterator[SetAside]:
    account = unit.parent.parent
    to = account / OLDER_RUNS_DIR / unit.name
    # First, so a landing cut short here finds the rest of it by its owner's name.
    if unit.is_dir():
        landed = landed_as_stamped(root.jobs_dir)
        at = f" in {to.parent}, listed" + ("" if landed is None else f"; release {landed.version} reads them")
        yield SetAside("older run" if unit.parent.name == CAMPAIGNS_DIR else "older check-in", unit, to, why, at)
    for part, owner in inner_parts(root.projects_root, account.name):
        if owner[0].campaign_id == unit.name:
            yield SetAside("older run's inner tree", part, to / "inner" / part.parent.name, "it goes with its run")


def plan_landing(root: Root) -> Landing:
    """Writes nothing under the data root; an origin's Start proof reads it whatever its fate (`_start_why`)."""
    data_root, projects_root = root.home, root.projects_root
    if (refused := landed_newer(projects_root) or _landed_under_a_run(projects_root)) is not None:
        return Landing(unread=refused)
    # Each file's row, and why it does not load as that shapes it.
    seen: dict[Path, tuple[Found | None, str | None]] = {}
    rows: list[RowDrops] = []
    for path in sorted(path for path, _st in iter_files(data_root)):
        found = classify(path.relative_to(data_root))
        why: str | None = None
        if found is None:
            why = "no row names it"
        elif found.kind.drops_rows and not found.lock:
            if dropped_rows := kept_rows(found.kind, read_lines(path))[1]:
                rows.append(RowDrops.of(path, found, dropped_rows))
        else:
            why = (
                unloadable_why(path, found)
                or _shadow_why(root, path, found)
                or _account_why(IdentityPaths(root.projects_root), path, found)
                or (_kept_answer_why(path) if found.kind.name == "command log" and not found.lock else None)
            )
        seen[path] = found, why
    at = utcnow_iso().replace(":", "")
    old = _older_runs(root, seen)
    moved = [one for unit, why in old.items() for one in _run_moves(root, unit, why)]
    unproven: list[Unloadable] = []
    caches: list[Unloadable] = []
    blocked: list[Unloadable] = []
    unloadable: list[Unloadable] = []
    unknown: list[Path] = []
    proven = 0
    for path, (found, fault) in seen.items():
        rel = path.relative_to(data_root)
        if (owner := run_owner(rel)) is not None and data_root / owner in old:
            continue
        if found is None and beside_survivors(rel):
            unknown.append(path)
            continue
        if found is None or (found.kind.fate is Fate.RUN and fault is not None):
            what = "unnamed file" if found is None else found.kind.name
            moved.append(SetAside(what, path, _aside(root, rel, at), str(fault), _LOST.get(what, "")))
            continue
        if found.kind is DATASET_ORIGIN and fault is None:
            fault, proven_at_start = _start_why(root, path)
            if not proven_at_start:
                why = "no campaign resolved it, and only its backend's graph names its scored node"
                unproven.append(Unloadable(path, found, why))
                continue
        if fault is None:
            proven += 1
        elif found.kind.fate is Fate.CACHE:
            raw = path.read_bytes().decode("utf-8", "replace")
            caches.append(Unloadable(path, found, fault, Paid.of(found, (raw,))))
        else:
            (blocked if found.kind in DATASET_SET else unloadable).append(Unloadable(path, found, fault))
    return Landing(
        tuple(caches),
        tuple(rows),
        proven,
        tuple(unknown),
        tuple(unloadable),
        moved=tuple(moved),
        blocked=tuple(blocked),
        swaps=tuple(sorted({p.parent for p in seen if p.parent.name == DEFINITION_SWAP_DIR})),
        unproven=tuple(unproven),
        landed=_landed(root),
    )


def landed_newer(projects_root: Path) -> LandingRefusal | None:
    """Why this code neither reads nor lands a root a newer version landed: its landing would drop that one's files."""
    landed = landed_as_stamped(jobs_dir(projects_root))
    if landed is None or release_order(landed.version) <= release_order(APP_VERSION):
        return None
    return LandingRefusal(
        f"v{landed.version} landed it, and this code is v{APP_VERSION}", (), "run the release that landed it"
    )


def _landed_under_a_run(projects_root: Path) -> LandingRefusal | None:
    """Why a root on another key waits: a job holds spend on it, and its run goes on writing that code's shapes, which a
    stamp would vouch for unread. No verb of this code reaches the run, so the remedy is where it runs."""
    landed = landed_as_stamped(jobs_dir(projects_root))
    if landed is None or landed.key in (None, landing_key()):
        return None
    log = jobs_dir(projects_root) / BOX_LOG_FILE
    found = classify(log.relative_to(projects_root.parent))
    # A box log that does not load goes aside itself, which asks each process's lock (`_written_now`).
    if found is None or (log.exists() and unloadable_why(log, found) is not None):
        return None
    if not (held := [job for job in JobRegistry.attach(log.parent).list_in_flight() if job.holds_spend]):
        return None
    return LandingRefusal(
        f"{', '.join(f'{job.what} ({job.job_id})' for job in held)} still runs on the code that landed it",
        (),
        "let it end, or pause it where it runs (Ctrl+C in its terminal, or the server that started it), then land again",
    )


def _shadow_why(root: Root, path: Path, found: Found) -> str | None:
    """An install's shadow of a shipped manifest, read by its own reader as the API's boot reads
    it: a knob, roster or prompt its shape admits can still refuse there."""
    if found.kind not in (OPTIMIZER_SHADOW, CHECKIN_SHADOW) or not path.is_relative_to(root.home):
        return None
    try:
        if found.kind is CHECKIN_SHADOW:
            checkin_manifest(root)
        else:
            check_treatment(path.parent.name, root)
    except (PotterError, *LOAD_ERRORS) as exc:
        return read_fault(exc, shown=3)
    return None


def _account_why(identity: IdentityPaths, path: Path, found: Found) -> str | None:
    """What a file of the accounts' says that this code would read as less than it does."""
    if found.lock:
        return None
    if path == identity.grants and any(g.capabilities - DELEGABLE_CAPABILITIES for g in list_grants(path).values()):
        return "a grant names a right no grant carries"
    if path == identity.tokens and (torn := torn_rows(path)):
        return f"{torn} of its tokens do not load"
    if found.kind is RESTATED_COUPON and ChargeBook(path.parent).folded.granted is None:
        return "its charge book holds no such coupon, and that is where it is read"
    if path.name != USER_FILE or path.parent.name == HOST_ACCOUNT_ID or (user := UserStore(path.parent).load()) is None:
        return None
    return "it is HOST_ADMIN_EMAIL's, whose account is `default`" if is_declared_host(user.email) else None


def _start_why(root: Root, path: Path) -> tuple[str | None, bool]:
    """An account dataset's origin as Start reads it: on the graph its dataset last resolved on
    (`pipeline_resolve.py::refuse_origin_as_resolved`), else off its definition alone, beside its evaluator
    (`prompts.py::proven_origin`). Why Start refuses it, and whether a proof reads it at all."""
    # A workspace is an account's under the projects root, or an inner tree's one level deeper (`Scope.WORKSPACE`).
    parts = path.relative_to(root.home).parts
    depth = 2 if parts[0] == root.projects_root.name else 3
    workspace, name = root.home.joinpath(*parts[:depth]), "/".join(parts[depth + 1 : -1])
    stores = build_stores(default_identity(tenant_id=workspace.name), root=root, projects_root=workspace.parent)
    try:
        resolved = tenant_dataset(path.parent.name, path.parent, root.install_datasets_root)
        if (definition := read_dataset_definition(resolved)) is None:
            return None, True
        known = refuse_origin_as_resolved(stores, runnable_definition(resolved), name)
        return None, known or proven_origin(definition)
    # A scoring formula `ast` cannot parse raises its own error.
    except (PotterError, SyntaxError, *LOAD_ERRORS) as exc:
        return read_fault(exc, shown=3), True


def _refusal(data_root: Path, refused: LandingRefusal) -> PotterError:
    named = [path.relative_to(data_root).as_posix() for path in refused.paths[:_NAMED]]
    more = len(refused.paths) - len(named)
    said = f" ({', '.join(named)}{f', and {more} more' if more else ''})" if named else ""
    remedy = f": {refused.remedy}" if refused.remedy else ""
    return UnavailableError(
        f"refusing to land the data root {data_root}, having written nothing: {refused.why}{said}{remedy}.",
        code="data_root_unlanded",
        details={"paths": named, "count": len(refused.paths)},
        next_acts=(NextAct(field="dry_run", value="every path it refuses, listed"),),
    )


class LandedStamp(FrozenModel):
    """The root's last landing: the record schema it landed under, the package version that landed it (older code
    refuses to land the root again), when, and what it wrote, dropped, moved and kept (`Landing.said`)."""

    key: str
    version: str
    at: str
    said: tuple[str, ...]


def apply_landing(root: Root, landing: Landing) -> Landing:
    """A refused landing raises before a write, and so does one that would move a file a live process may write. Returns
    the landing as applied, and stamps the root with what it did (`Landing.said`)."""
    data_root, projects_root = root.home, root.projects_root
    if (refused := landing.refused) is not None:
        raise _refusal(data_root, refused)
    registry = JobRegistry.attach(jobs_dir(projects_root))
    with registry.admission_gate():
        if (live := _landed_under_a_run(projects_root) or _written_now(registry, landing)) is not None:
            raise _refusal(data_root, live)
        # One rename each, so no run is left half moved.
        for one in landing.moved:
            Path(long_form(one.to.parent)).mkdir(parents=True, exist_ok=True)
            move_tree(one.path, one.to)
            if in_inner_tree(one.path):
                remove_bare_dir(one.path.parent)
        for swap in landing.swaps:
            complete_definition_swap(swap)
        for cache in landing.caches:
            unlink_robust(cache.path)
        rows = [
            RowDrops.of(one.path, one.found, dropped)
            for one in landing.rows
            if (dropped := drop_unloadable_rows(one.path, one.found.kind))
        ]
        # What a dropped answer alone stood behind goes with it; a run in flight may have a line it is yet to answer.
        if not any(job.holds_spend for job in registry.list_in_flight()):
            for home in {Path(*path.parts[: len(data_root.parts) + 2]) for path in landing.paid}:
                MeasurementArchive(home).drop_unanswered()
    applied = landing._replace(rows=tuple(rows))
    stamp = LandedStamp(key=landing_key(), version=APP_VERSION, at=utcnow_iso(), said=applied.said)
    write_text(landed_stamp(jobs_dir(projects_root)), filed_json(stamp))
    return applied


def _aside(root: Root, rel: PurePath, at: str) -> Path:
    """Where a file goes aside alone, in a folder of the landing's own (*at*), so no move meets one an earlier landing
    laid: inside the account whose folder or inner tree holds it, so a deletion of the account takes it too, else at the
    root's top."""
    held = rel.parts[2:3] if in_inner_tree(rel) else rel.parts[1:2] if rel.parts[0] == root.projects_root.name else ()
    account = root.projects_root.joinpath(*held)
    return (account if held and account.is_dir() else root.home) / SET_ASIDE_DIR / at / rel


def _written_now(registry: JobRegistry, landing: Landing) -> LandingRefusal | None:
    """Why nothing moves now: another process on this root, which may write what would."""
    held = [path for path in producer_lock.other_producers(registry.jobs_dir) if producer_lock.held(path)]
    if not landing.moved or not held:
        return None
    return LandingRefusal(
        "it would set aside what a live process may write", tuple(held), "stop that process, then land again"
    )


def last_landing(projects_root: Path) -> LandedStamp | None:
    """What the last landing said, for its verb; whose root it is reads off `landed_as_stamped`. ``None`` where the root
    never landed, or under a stamp of another shape."""
    return read_json_tolerant(landed_stamp(jobs_dir(projects_root)), LandedStamp.model_validate_json)


@contextlib.contextmanager
def holding_landing(projects_root: Path) -> Iterator[None]:
    """The one hold a landing is planned and applied under, at every door that lands: held for the
    whole landing, so an entry finding one in flight says so where its human reads (first-run
    setup's stderr) and waits for it, never a write lock's traceback."""
    gate = landed_stamp(jobs_dir(projects_root)).with_name(write_lock_name(LANDED_SCHEMA_FILE))
    if (lock := take_lock(gate, wait_s=0)) is None:
        print(f"waiting on the data root landing in flight over {projects_root.parent} …", file=sys.stderr, flush=True)
        # Unbounded: the kernel drops an OS lock with its holder, so only a live landing holds it.
        lock = take_lock(gate, wait_s=math.inf)
    assert lock is not None, "an unbounded wait ends holding"
    try:
        yield
    finally:
        lock.release()


def land(root: Root, *, writes: bool) -> Landing:
    """`land-data`'s landing, under its hold. A dry run asks no live process: a deploy asks it with its services still up
    (`deploy-linux/update.sh`)."""
    landing = plan_landing(root)
    return apply_landing(root, landing) if writes and landing.refused is None else landing


def _landed(root: Root) -> bool:
    stamp = landed_as_stamped(root.jobs_dir)
    return stamp is not None and stamp.key == landing_key()


def entry_root() -> Root:
    """A process door's home, read off its environment once and handed down from here: held private
    before anything reads it. A verb that never lands (`land-data` among them) enters here. Each
    shipped framing is in budget."""
    hold_private((root := Root.from_env()).home)
    check_shipped_framings(root)
    return root


def entry_landing(root: Root, *, every_treatment: bool) -> Landing | None:
    """What an entry applies to *root*, asked under `holding_landing` and writing nothing: none where this code landed
    it already, whatever stands there since. An optimizer that does not load (*every_treatment* reads each one, for a
    process serving any campaign), a landing that refuses, or one that would drop an answer somebody paid for
    (`Landing.unasked`), raises."""
    if every_treatment:
        check_every_treatment(root)
    if _landed(root):
        return None
    landing = plan_landing(root)
    if (refused := landing.refused or landing.unasked) is not None:
        raise _refusal(root.home, refused)
    return landing


def land_at_entry(root: Root, *, every_treatment: bool) -> None:
    """Every process's first step, before it reads the data root (its registries completed as this
    module imported): what `entry_landing` answers is applied, so the root lands under this code's record schema, once per
    schema. What it did is counted here to the operator, and the runs it set aside to whoever started the process; the
    stamp keeps its lines. The box's own workspace is opened here."""
    # A landed root has nothing to apply, so its entry waits on no other's hold.
    with contextlib.nullcontext() if _landed(root) else holding_landing(root.projects_root):
        if (landing := entry_landing(root, every_treatment=every_treatment)) is not None:
            landing = apply_landing(root, landing)
    if landing is not None:
        tell_landed(root, landing.counts)
        if older := ", ".join(said for said in landing.counts if "older run(s)" in said):
            print(f"landed the data root: {older}", file=sys.stderr, flush=True)
    make_workspace(health.box_stores(root).base_dir)


def read_entry(root: Root) -> None:
    """A reader's first step, beside `land_at_entry` (same *root*): a root this code has not landed is
    refused, never landed by a read. It lands nothing, sweeps nothing and writes nothing."""
    if _landed(root):
        return
    unlanded = landed_newer(root.projects_root) or LandingRefusal(
        "this code has not landed it", (), "run `promptpotter land-data` (its `--dry-run` first) or start the server"
    )
    raise UnavailableError(
        f"refusing to read the data root {root.home}: {unlanded.said}.",
        code="data_root_unlanded",
        next_acts=(NextAct(field="dry_run", value="every path it refuses, listed"),),
    )


complete_registries()
