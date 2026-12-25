"""A landing's one write to the data root, under the code it lands: every file proven to load, and all of it written
only where nothing refuses. No data is translated: a root another key wrote lands where every file of it loads, and
run data that does not refuses it until `land-data --reset` drops it. Nothing may roll the code back once it has
written: the old code would run on what it wrote."""

import contextlib
import dataclasses
import json
import math
import os
import shutil
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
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
from promptpotter.application.jobs.launcher.opening import destroying
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.reset import (
    ResetPlan,
    holder_in_reach,
    is_run_data,
    live_jobs,
    plan_reset,
    resetting,
)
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
from promptpotter.config.paths import ACCOUNTS_LOCK, LANDED_SCHEMA_FILE, jobs_dir, long_form
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.config.settings import APP_VERSION, release_order
from promptpotter.domain.archive_row import ArchiveConfig
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.dataset_source import PANEL_RECIPES
from promptpotter.domain.job import Job
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.optimizer_state import STATE_KINDS
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.llm_calls import REPLY_KINDS
from promptpotter.domain.records.money import BankedSpend
from promptpotter.domain.spend import ZERO_SPEND, usd_sum
from promptpotter.domain.strict_model import FrozenModel, filed_json
from promptpotter.infrastructure import projections
from promptpotter.infrastructure.data_root import (
    CHARGES,
    CHECKIN_SHADOW,
    DATASET_ORIGIN,
    DEFINITION_SET,
    KINDS,
    LIVE_LOCKS,
    LOAD_ERRORS,
    OPTIMIZER_SHADOW,
    PAID_CACHES,
    SET_ASIDE_DIR,
    DroppedRow,
    Found,
    archive_glob,
    beside_survivors,
    classify,
    drop_unloadable_rows,
    run_owner,
    stated_bills,
    unloadable_rows,
    unloadable_why,
)
from promptpotter.infrastructure.landed import landed_as_stamped, landed_stamp, landing_key
from promptpotter.infrastructure.projections.trace_sender import viewer_projections
from promptpotter.infrastructure.store.account_spend import billed_under
from promptpotter.infrastructure.store.campaign_store import CycleIndexProjection
from promptpotter.infrastructure.store.command_log import COMMAND_LOG_FILE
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
    held_lock,
    iter_files,
    make_workspace,
    read_text_optional,
    take_lock,
    unlink_robust,
    write_lock_name,
    write_text,
)
from promptpotter.infrastructure.store.layout import CampaignLayout, in_inner_tree
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile, MeasurementArchive
from promptpotter.infrastructure.store.private_root import hold_private
from promptpotter.infrastructure.store.read_model import LedgerIndex, read_rows
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import PotterError, UnavailableError
from promptpotter.shared.identity import default_identity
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
    project_every_cycle(
        ReadoutProjection.on_cycle,
        lambda s: CycleIndexProjection(s.store.campaigns, s.hop),
        lambda s: RoundFileProjection(s.store, s.at),
        lambda s: ExportProjection(s.store, s.at, s.dataset),
        *viewer_projections(),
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


class Refunded(NamedTuple):
    """A deleted torn mint's refund to the account whose charge book billed it."""

    book: ChargeBook
    unit: Path
    refunded: BankedSpend

    @property
    def said(self) -> str:
        spent = self.refunded
        sent = usd_text(spent.spend.sent_usd)
        return f"refund {self.book.account_dir.name} {sent} ({spent.used_tokens:,} tokens) for {self.unit}"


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
    # Asked with `--reset`: every account's run data, whether it loads or not.
    reset: ResetPlan | None = None
    # Each cache file that does not load, and each line cache's rows that do not: what the landing drops, an entry's
    # only where none was paid for (`unasked`). Run data never: a wipe is the operator's word (`--reset`).
    caches: tuple[Unloadable, ...] = ()
    rows: tuple[RowDrops, ...] = ()
    # A workspace campaign a mint left before its manifest: no verb lists it, and a draft's billed
    # ledger may sit in it, so it goes as `delete` takes a campaign, its spend banked first.
    torn: tuple[Unloadable, ...] = ()
    proven: int = 0
    # What refuses the landing: a file no row names, and a survivor's or a run's file that does not load.
    unknown: tuple[Path, ...] = ()
    unloadable: tuple[Unloadable, ...] = ()
    # Under a reset, each file no row names that may hold no account's own (`beside_survivors`), and the folder it moves
    # into (`_aside`).
    moved: tuple[tuple[Path, Path], ...] = ()
    # An account's dataset file that does not load, kept byte for byte: it blocks its own dataset, never the landing.
    blocked: tuple[Unloadable, ...] = ()
    # What the act found a run or a pass took since the plan, or a mint it planned torn that wrote its manifest since,
    # so it kept (`apply_landing`): the stamp then names no key, and the next entry lands the root again.
    kept: tuple[Unloadable, ...] = ()
    # A definition swap committed and not yet laid (`dataset_access.py::complete_definition_swap`).
    swaps: tuple[Path, ...] = ()
    # One per deleted torn mint and account its host key billed for it.
    refunds: tuple[Refunded, ...] = ()
    # A newer release's root (`landed_newer`), or one a run of the code that landed it still writes (`_landed_under_a_run`):
    # no file of it was read.
    unread: LandingRefusal | None = None
    # A dry run's: what is live in the reset's reach and refuses the landing itself while it runs (`land`).
    held_by: str | None = None
    # An account dataset's origin that loads, which no campaign resolved and no proof reads as Start does (`_start_why`).
    unproven: tuple[Unloadable, ...] = ()
    # This code's key is the root's already (`_landed`).
    landed: bool = False

    @property
    def changes(self) -> bool:
        """Whether it moves the root's key or a file of it: a deploy copies and lands the root only where it does."""
        wipes = self.reset is not None and bool(self.reset.drops)
        return not self.landed or wipes or any((self.swaps, self.caches, self.rows, self.torn, self.moved))

    @property
    def refused(self) -> LandingRefusal | None:
        if self.unread is not None:
            return self.unread
        if unread := tuple(one.path for one in self.unloadable if one.found.kind.fate is Fate.SURVIVOR):
            return LandingRefusal(
                "a survivor does not load",
                unread,
                "the hand edit named under `Upgrading` at https://github.com/PromptPotter/prompt-potter-optimizer/blob/"
                f"v{APP_VERSION}/CHANGELOG.md (a build between releases: at its own commit), the release that wrote it, "
                "or a backup",
            )
        if self.reset is not None and self.reset.refusal is not None:
            return LandingRefusal(self.reset.refusal, ())
        if self.unknown:
            return LandingRefusal(
                "a file no row names is in the way",
                self.unknown,
                "`land-data --reset` sets it aside, never deleted, but one beside an account's own files or the box's "
                "grants, which may hold its money under an older release's name: land each release between in turn (one "
                "this code writes owes a row in `data_root.py::KINDS`)",
            )
        if self.unloadable:
            return LandingRefusal(
                "a run's file does not load",
                tuple(one.path for one in self.unloadable),
                "pause or stop a live run first; else `land-data --reset` wipes run data on your word",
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
            *(f"delete {one.said}, its spend banked" for one in self.torn),
            *(one.said for one in self.refunds),
            *(f"kept {one.said}" for one in self.kept),
            *(f"keep {one.said}: its dataset starts nothing until it is edited" for one in self.blocked),
            *(f"move {path}, which no row names, into {aside}" for path, aside in self.moved),
            *(f"reset {n:,} {name} file(s)" for name, n in sorted(_wiped(self.reset).items())),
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
                *(f"dropped {n} {name}" for name, n in sorted(dropped.items())),
                *(f"dropped {n} {name} row(s), {why}" for (name, why), n in rows.most_common()),
                *((f"deleted {len(self.torn)} torn mint(s)",) if self.torn else ()),
                *(
                    f"refunded {account} {usd_text(usd)}"
                    for account, usd in sorted(_refunded_by_account(self.refunds).items())
                ),
                *((f"kept {len(self.kept)} taken or minted since the plan",) if self.kept else ()),
                *(() if self.reset is None else (f"reset {len(self.reset.drops):,} run file(s)",)),
                *((f"set aside {len(self.moved)} unnamed file(s)",) if self.moved else ()),
                *((f"kept {len(self.blocked)} dataset file(s) that do not load",) if self.blocked else ()),
                *((f"left {len(self.unproven)} dataset origin(s) unproven",) if self.unproven else ()),
            )
        )


def _wiped(plan: ResetPlan | None) -> Counter[str]:
    return Counter("unnamed" if one.kind is None else one.kind.name for one in (() if plan is None else plan.drops))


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
    if (refused := landed_newer(projects_root) or _landed_under_a_run(projects_root)) is not None:
        return Landing(unread=refused)
    found_at: dict[Path, Found | None] = {}
    why_at: dict[Path, str | None] = {}
    rows: list[RowDrops] = []
    for path in sorted(path for path, _st in iter_files(data_root)):
        found = found_at[path] = classify(path.relative_to(data_root))
        if found is not None and found.kind.drops_rows and not found.lock:
            if dropped_rows := unloadable_rows(path, found):
                rows.append(RowDrops.of(path, found, dropped_rows))
            why_at[path] = None
        elif found is not None and found.kind.fate is not Fate.RUN:
            why_at[path] = unloadable_why(path, found) or _shadow_why(root, path, found) or _keyed_why(path, found)
    # A survivor that does not load refuses the landing whole; a reset is planned over survivors that load.
    survivor_refuses = any(
        why is not None
        and (found := found_at[path]) is not None
        and found.kind.fate is Fate.SURVIVOR
        and found.kind not in DEFINITION_SET
        for path, why in why_at.items()
    )
    swept = plan_reset(projects_root) if reset and not survivor_refuses else None
    gone = {path for path, found in found_at.items() if reset and is_run_data(path.relative_to(data_root), found)}
    unproven: list[Unloadable] = []
    for path, found in found_at.items():
        if path in gone or found is None:
            continue
        if path not in why_at:
            why_at[path] = unloadable_why(path, found) or (
                _kept_answer_why(path) if path.name == COMMAND_LOG_FILE else None
            )
        if found.kind is DATASET_ORIGIN and why_at[path] is None:
            why_at[path], proven_at_start = _start_why(root, path, reset=reset)
            if not proven_at_start:
                why = "no campaign resolved it, and only its backend's graph names its scored node"
                unproven.append(Unloadable(path, found, why))
    jobs = live_jobs(JobRegistry.attach(jobs_dir(projects_root)))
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
    blocked: list[Unloadable] = []
    unknown: list[Path] = []
    moved: list[tuple[Path, Path]] = []
    unread = {one.path for one in unproven}
    proven = 0
    # By ancestry, never by pairing each file with each deleted unit: over a real root that holds every other entry.
    dropped = {one.path for one in torn}
    books = [path for path, found in found_at.items() if found is not None and found.kind is CHARGES and not found.lock]
    for path, found in found_at.items():
        if path in gone or path in dropped or not dropped.isdisjoint(path.parents):
            continue
        if found is None:
            rel = path.relative_to(data_root)
            if reset and not beside_survivors(rel):
                moved.append((path, _aside(root, rel)))
            else:
                unknown.append(path)
        elif (fault := why_at[path]) is not None:
            if found.kind.fate is Fate.CACHE:
                raw = path.read_bytes().decode("utf-8", "replace")
                caches.append(Unloadable(path, found, fault, Paid.of(found, (raw,))))
            else:
                # Run data too: never dropped unasked.
                (blocked if found.kind in DEFINITION_SET else unloadable).append(Unloadable(path, found, fault))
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
        moved=tuple(moved),
        blocked=tuple(blocked),
        # Off books that load: one that does not refuses above, by name.
        refunds=()
        if survivor_refuses
        else _refunds([p for p in books if p not in dropped and dropped.isdisjoint(p.parents)], [*dropped]),
        swaps=tuple(sorted({p.parent for p in found_at if p.parent.name == DEFINITION_SWAP_DIR})),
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
    if not (held := [job for job in live_jobs(JobRegistry.attach(jobs_dir(projects_root))) if job.holds_spend]):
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
        return " ".join(f"{type(exc).__name__}: {exc}".split())
    return None


def _keyed_why(path: Path, found: Found) -> str | None:
    """An archive config filed under a key today's `config_key` does not derive from its chain: no read finds it there."""
    if found.lock or found.kind.glob != archive_glob(ArchiveFile.CONFIG):
        return None
    filed, derived = (
        ArchiveFile.CONFIG.key_of(path.name),
        ArchiveConfig.model_validate_json(path.read_bytes()).config_key,
    )
    return None if filed == derived else f"filed under {filed!r}, yet its chain derives {derived!r}"


def _start_why(root: Root, path: Path, *, reset: bool) -> tuple[str | None, bool]:
    """An account dataset's origin as Start reads it: on the graph its dataset last resolved on
    (`pipeline_resolve.py::refuse_origin_as_resolved`), else, and under a *reset*, which leaves no
    campaign that resolved it, off its definition alone, beside its evaluator (`prompts.py::proven_origin`). Why
    Start refuses it, and whether a proof reads it at all."""
    # A workspace is an account's under the projects root, or an inner tree's one level deeper (`Scope.WORKSPACE`).
    parts = path.relative_to(root.home).parts
    depth = 2 if parts[0] == root.projects_root.name else 3
    workspace, name = root.home.joinpath(*parts[:depth]), "/".join(parts[depth + 1 : -1])
    stores = build_stores(default_identity(tenant_id=workspace.name), root=root, projects_root=workspace.parent)
    try:
        resolved = tenant_dataset(path.parent.name, path.parent, root.install_datasets_root)
        if (definition := read_dataset_definition(resolved)) is None:
            return None, True
        known = not reset and refuse_origin_as_resolved(stores, runnable_definition(resolved), name)
        return None, known or proven_origin(definition)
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
    """The root's last landing: the record schema it landed under (``None`` where it kept what moved since its plan,
    so the next entry lands it again), the package version that landed it (older code refuses to land the root again),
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
        if (live := _landed_under_a_run(projects_root)) is not None:
            raise _refusal(data_root, live)
        # First: the one write that may find no room.
        _move_aside(data_root, landing.moved)
        for swap in landing.swaps:
            complete_definition_swap(swap)
        for cache in landing.caches:
            unlink_robust(cache.path)
        rows = [
            RowDrops.of(one.path, one.found, dropped)
            for one in landing.rows
            if (dropped := drop_unloadable_rows(one.path, one.found.kind))
        ]
        jobs = live_jobs(registry)
        # What a dropped answer alone stood behind goes with it; a run in flight may have a line it is yet to answer.
        if not any(job.holds_spend for job in jobs):
            for home in {Path(*path.parts[: len(data_root.parts) + 2]) for path in landing.paid}:
                MeasurementArchive(home).drop_unanswered()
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


def _aside(root: Root, rel: PurePath) -> Path:
    """Where a file no row names is set aside: inside the account whose folder or inner tree holds it, so a deletion of
    the account takes it too, else beside the root."""
    held = rel.parts[2:3] if in_inner_tree(rel) else rel.parts[1:2] if rel.parts[0] == root.projects_root.name else ()
    account = root.projects_root.joinpath(*held)
    if held and account.is_dir():
        return account / SET_ASIDE_DIR
    return root.home.with_name(f"{root.home.name}{SET_ASIDE_DIR}")


def _move_aside(data_root: Path, moved: Sequence[tuple[Path, Path]]) -> None:
    """Each landing's into a folder of its own, so no move meets a file an earlier one laid. Copied, then unlinked: a
    box's unit writes the folder beside its root through another mount, which no rename crosses."""
    at = utcnow_iso().replace(":", "")
    for path, aside in moved:
        hold_private(aside)
        to = aside / at / path.relative_to(data_root)
        Path(long_form(to.parent)).mkdir(parents=True, exist_ok=True)
        with open(long_form(path), "rb") as held, open(long_form(to), "xb") as copy:
            shutil.copyfileobj(held, copy)
            copy.flush()
            os.fsync(copy.fileno())
        unlink_robust(path)


def _minting(jobs: Sequence[Job], unit: Path, data_root: Path) -> str | None:
    """Who mints the campaign *unit*: a mint lands its job on the cycle only past its first writes
    (`admission.py::land_admitted`), so a live job landed nowhere reaches its whole workspace."""
    return holder_in_reach(jobs, data_root, (unit,), _locks(data_root, unit))


def last_landing(projects_root: Path) -> LandedStamp | None:
    """What the last landing said, for its verb; whose root it is reads off `landed_as_stamped`. ``None`` where the root
    never landed, or under a stamp of another shape."""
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


def land(root: Root, *, reset: bool, writes: bool) -> Landing:
    """`land-data`'s landing, under its hold. A dry run names what is live in a reset's reach and plans past it:
    a deploy asks with its services still up (`deploy-linux/update.sh`)."""
    landing = plan_landing(root, reset=reset)
    if writes:
        return apply_landing(root, landing) if landing.refused is None else landing
    if (plan := landing.reset) is None or plan.refusal is None:
        return landing
    return landing._replace(reset=dataclasses.replace(plan, refusal=None), held_by=plan.refusal)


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


def entry_landing(root: Root) -> Landing | None:
    """What an entry applies to *root*, asked under `holding_landing` and writing nothing: none where this code landed
    it already, whatever stands there since. A landing that refuses, or would drop an answer somebody paid for
    (`Landing.unasked`), raises."""
    if _landed(root):
        return None
    landing = plan_landing(root, reset=False)
    if (refused := landing.refused or landing.unasked) is not None:
        raise _refusal(root.home, refused)
    return landing


def land_at_entry(root: Root, *, every_treatment: bool) -> None:
    """Every process's first step, before it reads the data root (its registries completed as this
    module imported; *every_treatment* reads each one, for a process serving any campaign): the
    root lands under this code's record schema, once per schema. What it wrote and dropped is
    said here as one tally to the operator, for every entry alike; the stamp keeps its lines. The box's own workspace is
    opened here, read and made in one hold of the accounts lock, so no host's first claim falls between the two and
    leaves a second, empty one."""
    if every_treatment:
        check_every_treatment(root)
    if not _landed(root):
        with holding_landing(root.projects_root):
            if (landing := entry_landing(root)) is not None:
                landing = apply_landing(root, landing)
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
    unlanded = landed_newer(root.projects_root) or LandingRefusal(
        "this code has not landed it", (), "run `promptpotter land-data` (its `--dry-run` first) or start the server"
    )
    raise UnavailableError(
        f"refusing to read the data root {root.home}: {unlanded.said}.",
        code="data_root_unlanded",
        next_acts=(NextAct(field="dry_run", value="every path it refuses, listed"),),
    )


complete_registries()
