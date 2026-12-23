"""A landing's one write to the data root, under the code it lands: every file proven to load, its steps' writes
proven on a clone first, and all of it written only where nothing refuses. Nothing may roll the code back once it has
written: the old code would run on what it wrote."""

import contextlib
import dataclasses
import json
import math
import sys
from collections import Counter
from collections.abc import Iterator, Sequence
from pathlib import Path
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
from promptpotter.application.jobs.launcher.opening import destroying
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.migration import Step, StepRefusedError, StepTree, steps_from, translated
from promptpotter.application.maintenance.reset import (
    ResetPlan,
    apply_reset,
    holder_in_reach,
    live_jobs,
    plan_reset,
    resetting,
)
from promptpotter.application.maintenance.steps import STEPS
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
from promptpotter.application.session import project_every_cycle
from promptpotter.application.views.readout import ReadoutProjection
from promptpotter.config.paths import ACCOUNTS_LOCK, LANDED_SCHEMA_FILE, jobs_dir
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.config.settings import APP_VERSION, release_order
from promptpotter.domain.archive_row import ArchiveConfig
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.dataset_source import PANEL_RECIPES
from promptpotter.domain.job import Job
from promptpotter.domain.optimizer_state import STATE_KINDS
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.box import BOX_LINE
from promptpotter.domain.records.llm_calls import REPLY_KINDS
from promptpotter.domain.records.money import BankedSpend
from promptpotter.domain.spend import ZERO_SPEND, usd_sum
from promptpotter.domain.strict_model import FrozenModel, filed_json
from promptpotter.infrastructure import producer_lock, projections
from promptpotter.infrastructure.data_root import (
    CHARGES,
    CHECKIN_SHADOW,
    DATASET_ORIGIN,
    KINDS,
    LANDING_PROOF_DIR,
    LIVE_LOCKS,
    LOAD_ERRORS,
    OPTIMIZER_SHADOW,
    Found,
    archive_glob,
    classify,
    drop_unloadable_rows,
    run_owner,
    unloadable_rows,
    unloadable_why,
)
from promptpotter.infrastructure.landed import landed_as_stamped, landed_stamp, landing_key
from promptpotter.infrastructure.store.account_spend import billed_under
from promptpotter.infrastructure.store.campaign_store import CycleIndexProjection
from promptpotter.infrastructure.store.command_log import COMMAND_LOG_FILE
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_SWAP_DIR,
    check_shipped_framings,
    complete_definition_swap,
    tenant_dataset,
)
from promptpotter.infrastructure.store.file_kinds import HELD, Fate
from promptpotter.infrastructure.store.io import (
    CAMPAIGNS_DIR,
    complete_durable,
    held_lock,
    iter_files,
    link_tree,
    make_workspace,
    read_text_optional,
    rmtree_robust,
    take_lock,
    unlink_robust,
    write_bytes,
    write_lock_name,
    write_text,
)
from promptpotter.infrastructure.store.layout import CampaignLayout, in_inner_tree
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.private_root import hold_private
from promptpotter.infrastructure.store.read_model import LedgerIndex, read_rows
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import PotterError, UnavailableError
from promptpotter.shared.identity import default_identity
from promptpotter.shared.named_rows import walked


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
    for member in NODE_MEMBERS.table.values():
        member.complete()
    STATE_KINDS.complete()
    REPLY_KINDS.complete()
    project_every_cycle(
        ReadoutProjection.on_cycle,
        lambda s: CycleIndexProjection(s.store.campaigns, s.hop),
        lambda s: RoundFileProjection(s.store, s.at),
        lambda s: ExportProjection(s.store, s.at, s.dataset),
    )
    complete_durable(tuple(p for kind in KINDS if kind.durable for p in kind.patterns))
    walked(projections)
    LedgerIndex.readers(*health.LEDGER_FOLDS)
    LedgerIndex.check_every_arm_read()
    for connector in connectors.CONNECTORS.table.values():
        if connector.completion_check is not None:
            connector.completion_check()


def check_treatment(name: str, root: Root) -> None:
    """An optimizer as every launch reads it, an install shadow included, under the defaults' grading; its source
    digest raises on a prompt-shaping helper nothing hashes."""
    select_optimizer(bench_choice(root, name), root).treatment(
        frozenset(Presumption), PackShelf(install=root.block_packs, account=None), defaults_config(root)
    )


def check_every_treatment(root: Root) -> None:
    """Every optimizer, and the check-in as every check-in and mint reads it, an install shadow
    included: a process serving any campaign reads them all at entry."""
    for name in optimizer_names(root):
        check_treatment(name, root)
    checkin_manifest(root)


class Unloadable(NamedTuple):
    path: Path
    found: Found
    why: str

    @property
    def said(self) -> str:
        return f"{self.found.kind.fate.value} {self.found.kind.name} {self.path}: {self.why}"


class RowDrops(NamedTuple):
    """A line cache's rows its reader refuses, counted by why (`file_kinds.py::Kind.drops_rows`)."""

    path: Path
    found: Found
    why: Counter[str]

    @property
    def said(self) -> str:
        kind = self.found.kind
        whys = "; ".join(f"{n} {why}" for why, n in self.why.most_common())
        return f"{self.why.total()} row(s) of {kind.fate.value} {kind.name} {self.path}: {whys}"


class Refunded(NamedTuple):
    """A deleted torn mint's refund to the account whose charge book billed it."""

    book: ChargeBook
    unit: Path
    refunded: BankedSpend

    @property
    def said(self) -> str:
        spent = self.refunded
        return f"refund {self.book.account_dir.name} ${spent.spend.sent_usd:.4f} ({spent.used_tokens:,} tokens) for {self.unit}"


class LandingRefusal(NamedTuple):
    """What refuses a landing, the paths that do and its remedy."""

    why: str
    paths: tuple[Path, ...]
    remedy: str = ""


# A refusal names its first few paths; its act, a dry run, lists every one.
_NAMED = 3


class Landing(NamedTuple):
    # Asked with `--reset`: every account's run data, whether it loads or not.
    reset: ResetPlan | None
    # What the landing drops unasked: each cache file that does not load, and each line cache's rows that do not. Run
    # data never: a wipe is the operator's word (`reset`).
    caches: tuple[Unloadable, ...]
    rows: tuple[RowDrops, ...]
    # A workspace campaign a mint left before its manifest: no verb lists it, and a draft's billed
    # ledger may sit in it, so it goes as `delete` takes a campaign, its spend banked first.
    torn: tuple[Unloadable, ...]
    proven: int
    # What refuses the landing: a file no row names, and a survivor's or a run's file that does not load.
    unknown: tuple[Path, ...]
    unloadable: tuple[Unloadable, ...]
    # What the act found a run or a pass took since the plan, or a mint it planned torn that wrote its manifest since,
    # so it kept (`apply_landing`): the stamp then names no key, and the next entry lands the root again.
    kept: tuple[Unloadable, ...]
    # A definition swap committed and not yet laid (`dataset_access.py::complete_definition_swap`).
    swaps: tuple[Path, ...]
    # The package version that last landed the root, where it is newer than this code's.
    newer: str | None
    # One per deleted torn mint and account its host key billed for it.
    refunds: tuple[Refunded, ...] = ()
    # Each step walked before the proof, its line (`migration.py::Step.said`).
    migrated: tuple[str, ...] = ()
    # Where a step could not translate a file, a writer may yet write the root, or its clone did not link: nothing past.
    steps_refused: LandingRefusal | None = None
    # Steps walked and proven on a clone of the root (`_proven_on_clone`): nothing here was written to the root.
    on_clone: bool = False
    # A dry run's: the live process whose token refuses the landing itself while it holds (`land`).
    held_by: Path | None = None
    # An account dataset's origin that loads, which no campaign resolved and no proof reads as Start does (`_start_why`).
    unproven: tuple[Unloadable, ...] = ()

    @property
    def walked_root(self) -> bool:
        """Its steps walked the root itself, never a clone: written, whatever refused after them."""
        return bool(self.migrated) and not self.on_clone

    @property
    def refused(self) -> LandingRefusal | None:
        if self.newer is not None:
            return LandingRefusal(f"v{self.newer} landed it, and this code is v{APP_VERSION}", ())
        if self.steps_refused is not None:
            return self.steps_refused
        survivors = [one for one in self.unloadable if one.found.kind.fate is Fate.SURVIVOR]
        if unread := tuple(one.path for one in survivors if one.found.kind.shape is not BOX_LINE):
            return LandingRefusal(
                "a survivor does not load", unread, "a step, the release that wrote it, a backup, or your own hand"
            )
        if survivors:
            # The code that wrote a box log line is the code its run ends on.
            return LandingRefusal(
                "a box log line does not load",
                tuple(one.path for one in survivors),
                "let its runs end on the code that wrote it, then move the box log out of the jobs dir",
            )
        if self.reset is not None and self.reset.refusal is not None:
            return LandingRefusal(self.reset.refusal, ())
        if self.unknown:
            return LandingRefusal(
                "a file no row names is in the way",
                self.unknown,
                "move it out of the data root; one this code writes owes a row in `data_root.py::KINDS`",
            )
        if self.unloadable:
            return LandingRefusal(
                "a run's file does not load",
                tuple(one.path for one in self.unloadable),
                "pause or stop a live run first; else its key move's step owes it a translation"
                " (`application/maintenance/steps.py::STEPS`), or `land-data --reset` wipes run data on your word",
            )
        return None

    @property
    def refusal(self) -> str | None:
        refused = self.refused
        if refused is None:
            return None
        return f"{refused.why}: {refused.remedy}" if refused.remedy else refused.why

    @property
    def said(self) -> tuple[str, ...]:
        """What applying it writes, drops and keeps, a line each: `land_at_entry` logs the applied
        landing's, and the stamp keeps them."""
        return (
            *self.migrated,
            *(f"complete the definition swap {swap}" for swap in self.swaps),
            *(f"drop {one.said}" for one in self.caches),
            *(f"drop {one.said}" for one in self.rows),
            *(f"delete {one.said}, its spend banked" for one in self.torn),
            *(one.said for one in self.refunds),
            *(f"kept {one.said}" for one in self.kept),
            *(() if self.reset is None else (f"reset {len(self.reset.drops):,} run file(s)",)),
        )

    @property
    def tally(self) -> str:
        """Its lines counted by what each did to which kind: one line, however large the landing."""
        dropped = Counter(one.found.kind.name for one in self.caches)
        rows: Counter[tuple[str, str]] = Counter()
        for one in self.rows:
            rows.update({(one.found.kind.name, why): n for why, n in one.why.items()})
        return ", ".join(
            (
                *((f"walked {len(self.migrated)} step(s)",) if self.migrated else ()),
                *(f"dropped {n} {name}" for name, n in sorted(dropped.items())),
                *(f"dropped {n} {name} row(s), {why}" for (name, why), n in rows.most_common()),
                *((f"deleted {len(self.torn)} torn mint(s)",) if self.torn else ()),
                *(
                    f"refunded {account} ${usd:.4f}"
                    for account, usd in sorted(_refunded_by_account(self.refunds).items())
                ),
                *((f"kept {len(self.kept)} taken or minted since the plan",) if self.kept else ()),
                *(() if self.reset is None else (f"reset {len(self.reset.drops):,} run file(s)",)),
                *((f"left {len(self.unproven)} dataset origin(s) unproven",) if self.unproven else ()),
            )
        )


def _refunded_by_account(refunds: Sequence[Refunded]) -> dict[str, float]:
    by: dict[str, float] = {}
    for one in refunds:
        spent = one.refunded
        name = one.book.account_dir.name
        by[name] = usd_sum(by.get(name, 0.0), spent.spend.sent_usd)
    return by


def _refunds(books: Sequence[Path], units: Sequence[Path]) -> tuple[Refunded, ...]:
    """Each deleted torn mint's host-billed sends, refunded to each account that paid for them since
    its coupon's grant (`Money.coupon_spent`): the one write a landing makes to a survivor, the book."""
    refunds: list[Refunded] = []
    for path in books:
        book = ChargeBook(path.parent)
        for unit, billed in billed_under(book, units).items():
            if billed != ZERO_SPEND:
                refunds.append(Refunded(book, unit, BankedSpend.of(billed)))
    return tuple(refunds)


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


def plan_landing(root: Root, *, reset: bool) -> Landing:
    """Writes nothing under the data root; an origin's Start proof reads it whatever its fate (`_start_why`)."""
    data_root, projects_root = root.home, root.projects_root
    found_at: dict[Path, Found | None] = {}
    why_at: dict[Path, str | None] = {}
    rows: list[RowDrops] = []
    for path in sorted(path for path, _st in iter_files(data_root)):
        found = found_at[path] = classify(path.relative_to(data_root))
        if found is not None and found.kind.drops_rows and not found.lock:
            if whys := unloadable_rows(path, found):
                rows.append(RowDrops(path, found, whys))
            why_at[path] = None
        elif found is not None and found.kind.fate is not Fate.RUN:
            why_at[path] = unloadable_why(path, found) or _shadow_why(root, path, found) or _keyed_why(path, found)
    # A survivor that does not load refuses the landing whole; a reset is planned over survivors that load.
    survivor_refuses = any(
        why is not None and (found := found_at[path]) is not None and found.kind.fate is Fate.SURVIVOR
        for path, why in why_at.items()
    )
    swept = plan_reset(projects_root, tenant_id=None) if reset and not survivor_refuses else None
    # A file no row names outside a campaign or a draft refuses whether or not the reset would drop it.
    gone = set() if swept is None else {drop.path for drop in swept.drops if drop.runs}
    unproven: list[Unloadable] = []
    for path, found in found_at.items():
        if path in gone or found is None:
            continue
        if path not in why_at:
            why_at[path] = unloadable_why(path, found) or (
                _kept_answer_why(path) if path.name == COMMAND_LOG_FILE else None
            )
        if found.kind is DATASET_ORIGIN and why_at[path] is None:
            why_at[path], proven_at_start = _start_why(root, path)
            if not proven_at_start:
                why = "no campaign resolved it, and only its backend's graph names its scored node"
                unproven.append(Unloadable(path, found, why))
    # A job file that does not load refuses the landing as a survivor: no run is asked about then.
    jobs = () if survivor_refuses else live_jobs(JobRegistry.attach(jobs_dir(projects_root)))
    unloadable: list[Unloadable] = []
    # An inner tree's torn mint goes with its tree, banked by the outer campaign's delete.
    manifestless: dict[Path, Found] = {}
    for path, found in found_at.items():
        owner = run_owner(path.relative_to(data_root))
        if (
            found is not None
            and path not in gone
            and owner is not None
            and not in_inner_tree(owner)
            and owner.parts[-2] == CAMPAIGNS_DIR
            and CampaignLayout(unit := data_root / owner).manifest not in found_at
        ):
            manifestless.setdefault(unit, found)
    torn: list[Unloadable] = []
    for unit, found in manifestless.items():
        why = "a mint torn before its manifest"
        if (holder := _minting(jobs, unit, data_root)) is not None:
            unloadable.append(Unloadable(unit, found, f"{why}, while {holder} mints it"))
        else:
            torn.append(Unloadable(unit, found, why))
    caches: list[Unloadable] = []
    unknown: list[Path] = []
    unread = {one.path for one in unproven}
    proven = 0
    # By ancestry, never by pairing each file with each deleted unit: over a real root that holds every other entry.
    dropped = {one.path for one in torn}
    books = [path for path, found in found_at.items() if found is not None and found.kind is CHARGES and not found.lock]
    for path, found in found_at.items():
        if path in gone or path in dropped or not dropped.isdisjoint(path.parents):
            continue
        if found is None:
            unknown.append(path)
        elif (fault := why_at[path]) is not None:
            # Run data too: never dropped unasked, a step owes it a translation.
            (caches if found.kind.fate is Fate.CACHE else unloadable).append(Unloadable(path, found, fault))
        elif path not in unread:
            proven += 1
    return Landing(
        swept,
        tuple(caches),
        tuple(one for one in rows if one.path not in gone and dropped.isdisjoint(one.path.parents)),
        tuple(torn),
        proven,
        tuple(unknown),
        tuple(unloadable),
        kept=(),
        refunds=_refunds([p for p in books if p not in dropped and dropped.isdisjoint(p.parents)], [*dropped]),
        swaps=tuple(sorted({p.parent for p in found_at if p.parent.name == DEFINITION_SWAP_DIR})),
        newer=_newer(projects_root),
        unproven=tuple(unproven),
    )


def _newer(projects_root: Path) -> str | None:
    """The version that landed the root, where this code's is older: its landing would drop what the newer code wrote."""
    landed = landed_as_stamped(jobs_dir(projects_root))
    return landed.version if landed is not None and release_order(landed.version) > release_order(APP_VERSION) else None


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
        return " ".join(f"{type(exc).__name__}: {exc}".split())
    return None


def _keyed_why(path: Path, found: Found) -> str | None:
    """An archive config filed under a key today's `config_key` does not derive from its chain: no read finds it there
    (a step drops a stored key against its file's alone, `steps.py::_keyed_as_derived`)."""
    if found.lock or found.kind.glob != archive_glob(ArchiveFile.CONFIG):
        return None
    filed, derived = (
        ArchiveFile.CONFIG.key_of(path.name),
        ArchiveConfig.model_validate_json(path.read_bytes()).config_key,
    )
    return None if filed == derived else f"filed under {filed!r}, yet its chain derives {derived!r}"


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
        return None, refuse_origin_as_resolved(stores, runnable_definition(resolved), name) or proven_origin(definition)
    # A scoring formula `ast` cannot parse raises its own error.
    except (PotterError, SyntaxError, *LOAD_ERRORS) as exc:
        return " ".join(f"{type(exc).__name__}: {exc}".split()), True


def _locks(data_root: Path, unit: Path) -> list[Path]:
    """The live locks under the run *unit* as it stands now: a writer holding one owns the run's
    files, never the landing's to drop."""
    return [
        path
        for path, _st in (iter_files(unit) if unit.is_dir() else ())
        if (found := classify(path.relative_to(data_root))) is not None and found.kind in LIVE_LOCKS
    ]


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
    """The root's last landing: the record schema it landed under (``None`` where it kept what moved since its plan, or
    its steps walked with the proof's writes still owed, so the next entry lands it again), the package version that landed it (older code refuses to land the root again),
    when, and what it wrote, dropped and kept (`Landing.said`)."""

    key: str | None
    version: str
    at: str
    said: tuple[str, ...]


def apply_landing(root: Root, landing: Landing) -> Landing:
    """A refused landing raises before a write, and so does a reset's own refusal, asked again.
    Every delete asks again at its act, under the admission gate: a torn mint that wrote its manifest since the plan,
    or one a job mints since, is kept. Returns the landing as applied, and stamps the root with what it did
    (`Landing.said`)."""
    data_root, projects_root = root.home, root.projects_root
    if (refused := landing.refused) is not None:
        raise _refusal(data_root, refused)
    # ONE registry: its gate is reentrant per instance, and every guard below retakes it.
    registry = JobRegistry.attach(jobs_dir(projects_root))
    torn: list[Unloadable] = []
    kept: list[Unloadable] = []
    with registry.admission_gate() if landing.reset is None else resetting(landing.reset, registry):
        for swap in landing.swaps:
            complete_definition_swap(swap)
        for cache in landing.caches:
            unlink_robust(cache.path)
        rows = [
            one._replace(why=whys) for one in landing.rows if (whys := drop_unloadable_rows(one.path, one.found.kind))
        ]
        jobs = live_jobs(registry)
        for mint in landing.torn:
            # Every hold is admitted on its campaign read under the gate (a handoff re-claims under
            # its parent's live claim), so only a mint that wrote its manifest since the plan can be
            # held: it is no torn one. The plan's own question, so an unreadable manifest never raises.
            if CampaignLayout(mint.path).manifest.is_file():
                kept.append(mint._replace(why="minted since the plan"))
                continue
            if (held := _minting(jobs, mint.path, data_root)) is not None:
                kept.append(mint._replace(why=f"{held} mints it"))
                continue
            stores = build_stores(default_identity(tenant_id=mint.path.parent.parent.name), root=root)
            with destroying(stores, registry, mint.path.name):
                stores.campaigns.delete_campaign(mint.path.name, keep_results=False)
            torn.append(mint)
        gone = {one.path for one in torn}
        refunds = tuple(refund for refund in landing.refunds if refund.unit in gone)
        for refund in refunds:
            refund.book.refund(refund.unit, refund.refunded)
    applied = landing._replace(rows=tuple(rows), torn=tuple(torn), kept=tuple(kept), refunds=refunds)
    stamp = LandedStamp(key=None if kept else landing_key(), version=APP_VERSION, at=utcnow_iso(), said=applied.said)
    write_text(landed_stamp(jobs_dir(projects_root)), filed_json(stamp))
    return applied


def _minting(jobs: Sequence[Job], unit: Path, data_root: Path) -> str | None:
    """Who mints the campaign *unit*: a mint lands its job on the cycle only past its first writes
    (`admission.py::land_admitted`), so a live job landed nowhere reaches its whole workspace."""
    return holder_in_reach(jobs, data_root, (unit,), _locks(data_root, unit))


def last_landing(projects_root: Path) -> LandedStamp | None:
    """``None`` where the root never landed, or under a stamp this build cannot read, which lands it again."""
    raw = read_text_optional(landed_stamp(jobs_dir(projects_root)))
    try:
        return LandedStamp.model_validate_json(raw) if raw.strip() else None
    except ValidationError:
        return None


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


def pending_steps(root: Root) -> tuple[Step, ...]:
    """The steps from the key the root last landed under to this code's (`steps.py::STEPS`): none where it never
    landed, or newer code did. A key no step leaves refuses (`StepRefusedError`)."""
    landed = landed_as_stamped(jobs_dir(root.projects_root))
    if landed is None or landed.key is None or _newer(root.projects_root) is not None:
        return ()
    return steps_from(landed.key, landing_key(), STEPS)


# A landing no proof has read: its steps' lines, and what refused them.
_UNPLANNED = Landing(
    reset=None, caches=(), rows=(), torn=(), proven=0, unknown=(), unloadable=(), kept=(), swaps=(), newer=None
)


def _steps_refused(said: Sequence[str], refused: StepRefusedError) -> Landing:
    why = f"{'; '.join((*said, ''))}a step cannot translate it: {refused.why}"
    paths = () if refused.path is None else (refused.path,)
    refusal = LandingRefusal(why, paths, "run the release that wrote it, then land again")
    return _UNPLANNED._replace(migrated=tuple(said), steps_refused=refusal)


def _held(holder: str, paths: tuple[Path, ...] = ()) -> Landing:
    refusal = LandingRefusal(
        f"{holder} may yet write the root, whose files a step rewrites whole", paths, "let it end, then land again"
    )
    return _UNPLANNED._replace(steps_refused=refusal)


def walked_and_read(root: Root, walk: Sequence[Step], *, reset: bool, dropped: ResetPlan | None = None) -> Landing:
    """*walk* walked over the root and, unrefused, the plan read on what it leaves, with the run data *dropped* before
    it counted: the pair `land` runs on its proof's clone and again on the root, an empty walk included."""
    if (walked := _walk_steps(root, walk)).refused is not None:
        return walked
    return _reset_counts(plan_landing(root, reset=reset), dropped)._replace(migrated=walked.migrated)


def _walk_steps(root: Root, walk: Sequence[Step]) -> Landing:
    """*walk* over the root, unproven, each step stamping it with the key it enters, so a walk cut short resumes past
    it; the last stamps none, so the root lands again at its next entry until the proof's writes stamp this code's key.
    Refused, having written nothing more, where a step cannot translate a file: a step rewrites a file whole."""
    said: list[str] = []
    try:
        for step, line in translated(StepTree(root.home), walk):
            said.append(line)
            key = None if step is walk[-1] else step.enters
            stamp = LandedStamp(key=key, version=APP_VERSION, at=utcnow_iso(), said=tuple(said))
            write_text(landed_stamp(jobs_dir(root.projects_root)), filed_json(stamp))
    except StepRefusedError as refused:
        return _steps_refused(said, refused)
    return _UNPLANNED._replace(migrated=tuple(said))


def _run_data(root: Root) -> ResetPlan:
    """A reset of the whole root cut to its run data (`reset.py::Drop.runs`): what goes before its steps walk, so a
    step reads survivors only, a campaign's file an older release named included. A file no row names elsewhere stays
    for the plan to judge after them (`plan_landing`)."""
    swept = plan_reset(root.projects_root, tenant_id=None)
    return dataclasses.replace(swept, drops=tuple(drop for drop in swept.drops if drop.runs))


def _reset_counts(landing: Landing, dropped: ResetPlan | None) -> Landing:
    """*landing*'s reset with the run data *dropped* before its steps walked counted among its drops."""
    if dropped is None or landing.reset is None:
        return landing
    return landing._replace(reset=dataclasses.replace(landing.reset, drops=(*dropped.drops, *landing.reset.drops)))


def _on_root(proof: Landing, home: Path, clone: Path) -> Landing:
    """*proof*, read on *clone*, said by the paths its files have under *home*: the clone is gone once the proof
    returns, so every reader and renderer names a file that exists."""

    def at(path: Path) -> Path:
        return home / path.relative_to(clone) if path.is_relative_to(clone) else path

    def each[T: (Unloadable, RowDrops)](ones: tuple[T, ...]) -> tuple[T, ...]:
        return tuple(one._replace(path=at(one.path)) for one in ones)

    plan, refused = proof.reset, proof.steps_refused
    return proof._replace(
        reset=None
        if plan is None
        else dataclasses.replace(
            plan,
            projects_root=at(plan.projects_root),
            roots=tuple(map(at, plan.roots)),
            workspaces=tuple(WorkspaceDir(at(one)) for one in plan.workspaces),
            drops=tuple(dataclasses.replace(drop, path=at(drop.path)) for drop in plan.drops),
        ),
        caches=each(proof.caches),
        rows=each(proof.rows),
        torn=each(proof.torn),
        unknown=tuple(map(at, proof.unknown)),
        unloadable=each(proof.unloadable),
        kept=each(proof.kept),
        swaps=tuple(map(at, proof.swaps)),
        refunds=tuple(
            one._replace(book=ChargeBook(at(one.book.account_dir)), unit=at(one.unit)) for one in proof.refunds
        ),
        steps_refused=None if refused is None else refused._replace(paths=tuple(map(at, refused.paths))),
        unproven=each(proof.unproven),
    )


def _standing(clone: Path) -> LandingRefusal | None:
    """A proof's clone its removal leaves standing: its links would hold old files' bytes on disk."""
    try:
        rmtree_robust(clone)
    except OSError as failed:
        return LandingRefusal(f"its proof's clone stands: {failed.strerror}", (clone,), "remove it, then land again")
    return None


def _proven_on_clone(root: Root, walk: Sequence[Step], *, reset: bool) -> Landing:
    """*walk* walked, and the proof read, on a clone of the root whose every file links its original
    (`io.py::link_tree`) but its locks (`_own_locks`): a step and the proof replace a file whole or write nothing, so
    the root stays as it was.
    Under *reset* the reset's run data goes from the clone first (an unlink of a link reaches no original). Its answer
    names root paths (`_on_root`) and stands whatever the clone's removal does: a clone left standing refuses, by its
    path, where the proof did not."""
    clone = root.home / LANDING_PROOF_DIR
    try:
        proof = _on_root(_proof(root, clone, walk, reset=reset), root.home, clone)
    finally:
        standing = _standing(clone)
    return proof if standing is None or proof.refused is not None else proof._replace(steps_refused=standing)


def _own_locks(clone: Path) -> None:
    """A hard link shares its original's OS locks, so each lock *clone* links (a `HELD` row's file, a row's write lock,
    neither ever parsed) becomes its own empty file, held by no process of the root: the proof reads the clone alone,
    and the root's live writer is `land`'s to name. *clone* is opened as a home first, so its writes stamp its own."""
    for path, _ in iter_files(clone):
        found = classify(path.relative_to(clone))
        if found is not None and (found.lock or found.kind.shape is HELD):
            unlink_robust(path)
            write_bytes(path, b"")


def _proof(root: Root, clone: Path, walk: Sequence[Step], *, reset: bool) -> Landing:
    try:
        link_tree(root.home, clone)
    except OSError as failed:
        # Another mount under the root, a filesystem without hard links, a file this user may not link.
        refusal = LandingRefusal(
            f"its clone cannot link {failed.filename}: {failed.strerror}",
            () if failed.filename is None else (Path(failed.filename),),
            "keep the root on one filesystem its user may hard-link in, then land again",
        )
        return _UNPLANNED._replace(steps_refused=refusal, on_clone=True)
    cloned = dataclasses.replace(root, home=clone)
    _own_locks(cloned.home)
    # A reset's refusal is its plan's, asked again over what the steps leave.
    dropped = _run_data(cloned) if reset else None
    for drop in () if dropped is None else dropped.drops:
        unlink_robust(drop.path)
    return walked_and_read(cloned, walk, reset=reset, dropped=dropped)._replace(on_clone=True)


def land(root: Root, *, reset: bool, writes: bool) -> Landing:
    """The landing every door runs, under its hold. Steps pending from the key the root was written under walk a clone
    of it first, which the proof reads (`_proven_on_clone`): a refusal there, and a dry run, end with the root
    unwritten. Then, *writes*, they walk the root, the proof reads it again, and its writes land.

    Under *reset* no step reads what the reset drops: its run data goes first, on the clone and then on the root under
    the reset's own guard (`reset.py::resetting`), and the steps walk what is left. A crash between that drop and the
    steps' stamps leaves the run data gone and the steps unwalked: the next entry lands the root again."""
    # A crashed proof's clone, whether a step is pending or not.
    if (standing := _standing(root.home / LANDING_PROOF_DIR)) is not None:
        return _UNPLANNED._replace(steps_refused=standing)
    try:
        walk = pending_steps(root)
    except StepRefusedError as refused:
        return _steps_refused((), refused)
    dropped: ResetPlan | None = None
    if walk:
        jobs = jobs_dir(root.projects_root)
        live = next((path for path in producer_lock.other_producers(jobs) if producer_lock.held(path)), None)
        # No step walks the root under a live writer; a dry run proves past one, on the clone, and names it.
        if writes and live is not None:
            return _held(f"the live process holding {live}", (live,))
        proof = _proven_on_clone(root, walk, reset=reset)._replace(held_by=live)
        if proof.refused is not None or not writes:
            return proof
        if reset:
            apply_reset(dropped := _run_data(root))
    landing = walked_and_read(root, walk, reset=reset, dropped=dropped)
    return apply_landing(root, landing) if writes and landing.refused is None else landing


def reset_refusal(root: Root) -> str | None:
    """Why `reset`, which plans by today's rows without landing the root, may not plan it: a step pending, or newer code
    landed it, may hold a survivor at a path today's rows do not name, and a reset drops every file no row names. A
    root never landed is read by today's rows, as its landing reads it."""
    if (newer := _newer(root.projects_root)) is not None:
        return f"v{newer} landed it, and this code is v{APP_VERSION}: reset it under the release that landed it"
    try:
        pending = pending_steps(root)
    except StepRefusedError as refused:
        return f"a step cannot translate it: {refused.why}"
    if pending:
        return f"{len(pending)} step(s) pending: `land-data --reset` drops its run data, then walks them over the rest"
    return None


def _landed(root: Root) -> bool:
    stamp = last_landing(root.projects_root)
    return stamp is not None and stamp.key == landing_key()


def entry_root() -> Root:
    """A process door's home, read off its environment once and handed down from here: held private
    before anything reads it. A verb that never lands (`land-data` among them) enters here. Each
    shipped framing is in budget."""
    hold_private((root := Root.from_env()).home)
    check_shipped_framings(root)
    return root


def land_at_entry(root: Root, *, every_treatment: bool) -> None:
    """Every process's first step, before it reads the data root (its registries completed as this
    module imported; *every_treatment* reads each one, for a process serving any campaign): the
    root lands under this code's record schema, once per schema. What it wrote and dropped is
    said here as one tally to the operator, for every entry alike; the stamp keeps its lines. A landing that refuses raises,
    having written nothing. The box's own workspace is opened here, read and made in one hold of the accounts lock, so no
    host's first claim falls between the two and leaves a second, empty one."""
    if every_treatment:
        check_every_treatment(root)
    if not _landed(root):
        with holding_landing(root.projects_root):
            landing = None if _landed(root) else land(root, reset=False, writes=True)
            if landing is not None and (refused := landing.refused) is not None:
                raise _refusal(root.home, refused)
        if landing is not None:
            tell_landed(root, landing.tally)
    # Unbounded, as `holding_landing`'s wait is: a long delete delays an entry, never fails a worker's.
    with held_lock(root.projects_root / ACCOUNTS_LOCK, wait_s=math.inf):
        make_workspace(health.box_stores(root).base_dir)


def read_entry(root: Root) -> None:
    """A reader's first step, beside `land_at_entry` (same *root*): a root this code has not landed is
    refused, never landed by a read. It lands nothing, sweeps nothing and writes nothing."""
    if _landed(root):
        return
    stamp = last_landing(root.projects_root)
    if stamp is None:
        held = "has never been landed"
    else:
        held = f"was landed at record key {stamp.key} (v{stamp.version}), and this code (v{APP_VERSION}) reads {landing_key()}"
    newer = _newer(root.projects_root)
    remedy = (
        f"v{newer} landed it: `land-data` refuses it too, so run the release that landed it"
        if newer is not None
        else "run `promptpotter land-data` (its `--dry-run` first) or start the server, which lands it"
    )
    raise UnavailableError(
        f"refusing to read the data root {root.home}: it {held}; {remedy}.",
        code="data_root_unlanded",
        next_acts=(NextAct(field="dry_run", value="every path it refuses, listed"),),
    )


complete_registries()
