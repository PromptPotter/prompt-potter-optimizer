"""What a leg's stores serve, read at every cycle's doors, and the invariants that hold it to the
ledger lines and archive rows on disk, read raw: each rule states itself and yields what it found
wrong. An invariant never compares two folds, since a fold's own fault reads alike in both."""

import asyncio
import json
import os
import re
from collections import Counter, defaultdict
from collections.abc import Callable, Container, Iterable, Iterator, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from math import isclose
from pathlib import Path
from statistics import fmean
from typing import Any, NamedTuple

from last_green import CONTROLLED_KIND, FULL, NESTED
from leg_store import CONTROLLED, L4_PIN, ROWS
from offline_run import (
    ARM_ANSWERED,
    ARM_HOLED,
    ARM_UNANSWERED,
    ARMS_UNREAD,
    ARRIVED,
    AUTHORED_ARM,
    AUTHORED_TEMPERATURE,
    AUTHORED_TEXT,
    BANKED_ARMS,
    BILL,
    CAPO_EDIT,
    CAPPED,
    CAPPED_GRADED,
    CAPPED_UNMEASURED,
    COUPON_CLAMPED,
    CRITERIA,
    CROSSED,
    DIVERGED,
    DROPPED_REPLAYED,
    FORKED_DRIFTED,
    FORKED_ORIGINS,
    GATE_LOST,
    GATED,
    GRADED_UNANSWERED,
    HEALED_CUT,
    INTERRUPTED,
    JOINED_NEEDS_ROWS,
    JOINED_VERDICT,
    L4,
    L4_FORKED_IN_WALK,
    L4_FORKED_RESUMED,
    L4_LEVERS_REVERSED,
    L4_MIXED,
    L4_RENAMED_ROWS,
    L4_SEAT_REFUSED,
    L4_SEAT_UNREACHED,
    LIMITS_MOVED,
    MOVED_ROUNDS,
    ONCE_PLACED,
    PRESS,
    PRESSED,
    PRESSED_RESUMED,
    READ,
    REBASED,
    RENAMED_ROWS,
    REPLICATED_UNREAD,
    REPLICATES,
    RESUMED,
    RESUMED_EDITED,
    RESUMED_TAIL,
    ROOT_REFUSED_ALIKE,
    ROUND_PARTS,
    ROW_RENAMES,
    ROWS_LAID_LAYOUT,
    SEAT_HOLED,
    SEAT_PACK,
    SERVED,
    SERVED_PRESSES,
    SHIPPED_GRADERS,
    SKIPPED,
    STEPPED,
    TWICE_PLACED,
    UNPRICED,
    WARM,
    WEB_PRICED,
    YES_NO,
    _jsonl,
    leg_ledger,
    leg_ledger_path,
    leg_read,
    synthetic_rows,
)
from world import _tree_digest

from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import owned_command, read_command, refused_roots
from promptpotter.application.embedded_run import CycleDashboardParams, answer_read
from promptpotter.application.evidence.read import select_evidence, subject_evidence
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_contract import llm_nodes
from promptpotter.application.optimizers.fence import FENCE_CLOSE, FENCE_OPEN_PREFIX
from promptpotter.application.read_params import DatasetCellsParams, HierarchySubtreeParams
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard
from promptpotter.config.paths import BOX_LOG_FILE, INSTALL_CACHE_DIR, MEASUREMENTS_DIR
from promptpotter.domain.arm_reading import ArmReading, sent_nothing
from promptpotter.domain.campaign import Compare
from promptpotter.domain.command_payloads import ForkCyclePayload, RootsPayload, StartCheckinPayload
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.dashboard_rows import DashboardCandidate
from promptpotter.domain.hierarchy import (
    HierarchyCampaign,
    HierarchyCycle,
    HierarchyRound,
    InnerCampaignOutline,
    InnerCycleFacts,
    InnerCycleOutline,
    entries_under,
)
from promptpotter.domain.l4.proxies import INNER_CAMPAIGN_KEY
from promptpotter.domain.money_text import bill_text
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import ERROR_CATEGORY_INFO, StopReason, stop_reason_outcome
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.spend import SPEND_KIND_LABELS, Budget
from promptpotter.domain.spend_rollup import BilledSpend
from promptpotter.infrastructure.store.layout import ROUND_GLOB, CycleLayout, inner_cycle_ledgers, round_number
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.shared.errors import ConflictError, ErrorCategory
from promptpotter.shared.identity import default_identity
from promptpotter.shared.measurement_context import MeasurementRole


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
            case "arm" if MeasurementRole(line["state"]["role"]).is_proposal:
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
                    if not MeasurementRole(state["role"]).is_proposal or (line["round"], key) in stand:
                        continue
                    closed = {k: (answer, cached) for k, answer, cached, _ in line["cells"].get(key, ())}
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


def stops(lines: Iterable[dict[str, Any]]) -> Iterator[tuple[int, StopReason, int, bool]]:
    """Each stop a ledger's *lines* declare, in order: its line, its reason, the round the campaign
    stood in, and whether the stop lay inside it: entered and not yet closed as it was declared."""
    entered = closed = 0
    for at, line in enumerate(lines):
        match line.get("record_type"):
            case "round_entered":
                entered = line["round"]
            case "round_closed":
                closed = line["round"]
            case "run_phase" if (reason := line["state"].get("stop_reason")) is not None:
                yield at, StopReason(reason), entered, closed != entered


class ServedCycle(NamedTuple):
    """A cycle as its two doors serve it, its tree entry and its dashboard, beside the ledger lines
    they are folded from as written: its own, its chain's (its parents' up to each fork's cut, then
    its own) and those each L4 inner cycle of that chain filed (`own_nested`: of its own ledger alone);
    and the account's book. *paused* is
    the cycle as its dashboard stood at each pause its own ledger declares inside a round, beside its
    lines up to that pause (an L4 outer's none: an inner send has no place in its line order)."""

    entry: HierarchyCycle
    dashboard: ServedDashboard | WarmingDashboard
    own: list[dict[str, Any]]
    chain: list[dict[str, Any]]
    nested: list[dict[str, Any]]
    own_nested: list[dict[str, Any]]
    book: WrittenBook
    paused: list[ServedCycle]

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


class Logs(dict[Path, list[dict[str, Any]]]):
    """A leg's JSONL files by path, each parsed as a rule first asks it and held while its leg is."""

    def __missing__(self, path: Path) -> list[dict[str, Any]]:
        self[path] = lines = _jsonl(path)
        return lines


@dataclass(frozen=True)
class ServedLeg:
    """What a leg's stores serve, read once at every cycle's doors, an L4 outer's inner cycles
    included, with each campaign's own read by its address (`heads`), and the answers its archive files
    that carry a verdict: one that errored does only where the error is charged to the configuration
    that answered. A rule reads a log through `logs`."""

    stores: Stores
    logs: Logs
    heads: dict[str, HierarchyCampaign]
    campaigns: list[HierarchyCampaign]
    cycles: list[ServedCycle]
    verdicts: set[str]

    @property
    def workspace(self) -> Path:
        """The leg's directory: the workspace its data root stands in (`offline_run.py::data_root`)."""
        return self.stores.root.projects_root.parent.parent

    @property
    def ledger(self) -> list[dict[str, Any]]:
        """The lines of the one cycle its workspace ran (`offline_run.py::leg_ledger_path`)."""
        return self.logs[leg_ledger_path(self.workspace)]

    @classmethod
    async def read(cls, stores: Stores) -> ServedLeg:
        logs, heads = Logs(), {}
        campaigns, cycles = [], []
        book = WrittenBook.of(logs[stores.charges.path])
        addresses = [campaign.campaign_id for campaign in stores.campaigns.list_campaigns(lifecycle="all")]
        while addresses:
            address = addresses.pop()
            tree = await answer_read(HierarchySubtreeParams(address=address), stores)
            assert isinstance(tree, HierarchyCampaign), "a campaign's address serves its entry"
            heads[address] = tree
            for entry in entries_under(tree):
                # An outer's read outlines an inner campaign: its own address serves it whole.
                if isinstance(entry, InnerCampaignOutline):
                    addresses.append(entry.address)
                if isinstance(entry, HierarchyCampaign):
                    campaigns.append(entry)
                if not isinstance(entry, HierarchyCycle):
                    continue
                subject = Subject.parse_address(entry.address)
                dashboard = await answer_read(CycleDashboardParams(address=entry.address), stores)
                assert isinstance(dashboard, ServedDashboard | WarmingDashboard)
                at = inner_tree(stores, subject.inside).campaigns.layout(subject.path[-1])
                spans = _chain(at.ledger, logs)
                own = logs[at.ledger]
                chain = [line for ledger, cut in spans for line in logs[ledger][:cut]]
                nested = [line for ledger, _ in spans for inner in inner_cycle_ledgers(ledger) for line in logs[inner]]
                own_nested = [line for inner in inner_cycle_ledgers(at.ledger) for line in logs[inner]]
                paused: list[ServedCycle] = []
                pauses = [line for line, reason, _, inside in stops(own) if reason == StopReason.PAUSED and inside]
                for line in [] if nested else pauses:
                    moment = await answer_read(CycleDashboardParams(address=entry.address, at=line), stores)
                    assert isinstance(moment, ServedDashboard | WarmingDashboard)
                    upto = own[: line + 1]
                    # Its own ledger is the chain's last span, read whole.
                    before = chain[: len(chain) - len(own) + line + 1]
                    paused.append(ServedCycle(entry, moment, upto, before, [], [], book, []))
                cycles.append(ServedCycle(entry, dashboard, own, chain, nested, own_nested, book, paused))
        home = stores.root.projects_root.parent
        on_disk = list(home.glob("**/cycles/*/.runtime/cycle_events.jsonl"))
        assert 0 < len(cycles) == len(on_disk), "a cycle the leg ran, the tree does not serve"
        answers = home.glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/*")
        verdicts = {
            row["answer"]
            for path in answers
            for row in logs[path]
            if row["error"] is None or ERROR_CATEGORY_INFO[ErrorCategory(row["error_category"])].charged
        }
        return cls(stores, logs, heads, campaigns, cycles, verdicts)


def _chain(ledger: Path, logs: Logs) -> list[tuple[Path, int | None]]:
    """The ledgers a cycle's chain reads, root first, each with the line its child was cut at."""
    spans: list[tuple[Path, int | None]] = [(ledger, None)]
    while True:
        mint = next(line for line in logs[ledger] if line["record_type"] == "cycle_minted")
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
                        if unlined := {(k, a) for k, a, *_ in cells} - lined[at]:
                            yield f"{cycle.entry.address}/r{at[0]}/{key} closes {len(unlined)} unlined cells"


def round_bills_as_filed(leg: ServedLeg) -> Iterator[str]:
    """A round's bill, by kind, is the sum of what its own sends filed as billed: a send without
    one, a replay or a call our rate priced, adds nothing, and one nothing prices reads `≥`."""
    floored = False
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
                unpriced |= price["read"] == "unread"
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
        if metered.billed_usd_text.startswith("≥") is not unpriced:
            yield f"{where} filed {'an' if unpriced else 'no'} unpriced send, served {metered.billed_usd_text}"
        floored |= unpriced
    if leg.workspace.name in _UNREAD and not floored:
        yield "no cycle of this leg filed a bill read unread: its `≥` held vacuously"


def row_spend_is_its_own_filed_bill(leg: ServedLeg) -> Iterator[str]:
    """A cycle's row at the tree serves, as its Spend, the bill its own ledger's sends and its own L4 inner ledgers'
    filed on the account's book: never its parents' prefix, which a fork's chain holds. One whose sends hold a part at
    no known price (a bill read `unread`, a token sent or not) reads `≥`. A send closed as a `release` files no
    ledger line, so the rule reads neither its cost nor a floor for it (the roadmap's bill-reconciliation item)."""
    judged, nested_billed, floored = 0, False, False
    for cycle in leg.cycles:
        served = next((f for f in cycle.entry.figures if f.key == "spend"), None)
        if served is None:
            yield f"{cycle.entry.address} serves no spend figure"
            continue
        filed, floor = 0.0, False
        for line in (*cycle.own, *cycle.own_nested):
            if line["record_type"] == "token_usage" and (bill := cycle.book.bill(line)) is not None:
                filed += bill["price"]["usd"] if (read := bill["price"]["read"]) == "reported" else 0.0
                floor |= read == "unread"
        judged += filed > 0
        floored |= floor
        nested_billed |= bool(cycle.own_nested) and filed > 0
        if served.value != bill_text(filed, floor=floor):
            yield f"{cycle.entry.address} filed {filed}{' and parts at no known price' * floor}, row says {served.value}"
    if leg.workspace.name in (ARRIVED, CAPPED, UNPRICED) and not judged:
        yield "no cycle of this leg bills in dollars: the rule held vacuously"
    if leg.workspace.name in _UNREAD and not floored:
        yield "no row of this leg holds a bill read unread: its `≥` held vacuously"
    if any(cycle.own_nested for cycle in leg.cycles) and not nested_billed:
        yield "no L4 outer's row folds its inner runs: the rule held vacuously"


def _near(a: list[float], b: list[float]) -> bool:
    return all(isclose(x, y, abs_tol=1e-6) for x, y in zip(a, b, strict=True))


class FiledSends(NamedTuple):
    """A cycle's sends as its spend reads them (`ServedCycle.sends`): each reported bill by round,
    arm (an inner run's its host's) and kind; and each (round, arm) that filed a send."""

    billed: defaultdict[tuple[int, str | None, str], float]
    filed: set[tuple[int, str | None]]

    @classmethod
    def of(cls, cycle: ServedCycle) -> FiledSends:
        nested = {id(line) for line in cycle.nested}
        read = cls(defaultdict(float), set())
        for n, kind, send, bill in cycle.sends():
            arm = send["root_filing"]["arm"] if id(send) in nested else send["arm"]
            read.filed.add((n, arm))
            if bill is not None and bill["price"]["read"] == "reported":
                read.billed[n, arm, kind] += bill["price"]["usd"]
        return read

    def beyond(self, n: int, keys: Container[str]) -> list[float]:
        """Round *n*'s reported bill, by kind, of the sends naming none of *keys*."""
        return [
            sum(usd for (at, arm, k), usd in self.billed.items() if at == n and arm not in keys and k == kind)
            for kind in SPEND_KIND_LABELS
        ]

    def arms_wrong(
        self, where: str, n: int, served: Sequence[tuple[str, BilledSpend | None]], empty: set[str]
    ) -> Iterator[str]:
        """Each arm of round *n* served otherwise than its own sends' bill, by kind: one that filed none
        is served the empty bill where it is *empty* (`sent_nothing`), else null."""
        for key, spend in served:
            own = [self.billed[n, key, kind] for kind in SPEND_KIND_LABELS]
            unsent = (n, key) not in self.filed
            if (spend is None) != (unsent and key not in empty):
                yield f"{where}/{key} filed {'no' if unsent else 'a'} send, served {spend}"
            elif spend is not None and not _near(spend.billed_usd, own):
                yield f"{where}/{key} filed {own}, served {spend.billed_usd}"


def sent_nothing_of(candidates: Iterable[DashboardCandidate]) -> set[str]:
    """The arms served as having filed no send and owing none (`arm_reading.py::sent_nothing`), off
    the reading each is served: the empty bill is theirs, null every other unsent arm's."""
    return {
        c.reading.arm.key
        for c in candidates
        if sent_nothing(
            c.reading.samples, c.reading.launches_unreplayed, verify=c.reading.verify, bench=c.reading.bench
        )
    }


def _round_bill(dashboard: ServedDashboard, n: int) -> list[float]:
    """Round *n*'s served bill, by kind (`spend_by_round`)."""
    by_round = dashboard.spend_by_round
    at = by_round.rounds.index(n) if n in by_round.rounds else None
    return [0.0 if at is None else series.billed_usd[at] for series in by_round.series]


def _sums_wrong(where: str, parts: list[list[float]], whole: list[float]) -> Iterator[str]:
    summed = [sum(column) for column in zip(*parts, strict=True)]
    if not _near(summed, whole):
        yield f"{where} serves its arms and remainder at {summed}, its round's bill at {whole}"


def arm_bills_as_filed(leg: ServedLeg) -> Iterator[str]:
    """A closed round's arm is served, by kind, the bill of the sends filed on it in that round (an inner
    run's on its host), where none was the empty bill if it `sent_nothing`, else null; the remainder every
    other send's, so with the arms it sums to the round's bill. A live arm is the same at each pause inside a
    round (`ServedCycle.paused`), as it then stood: with the sends naming no live arm it sums to the live
    round's bill. `ARRIVED`'s root bills its cells and pauses inside a walk: there a pause serving no billed
    live arm holds the rule vacuously."""
    billed = 0
    for cycle in leg.cycles:
        for moment in cycle.paused:
            if isinstance(moment.dashboard, WarmingDashboard):
                continue
            live, sends = moment.dashboard.current_round, FiledSends.of(moment)
            where = f"{cycle.entry.address}@{len(moment.own) - 1}/r{live.round}"
            served = [(c.reading.arm.key, c.reading.spend) for c in live.candidates]
            billed += any(spend is not None and any(spend.billed_usd) for _, spend in served)
            yield from sends.arms_wrong(where, live.round, served, sent_nothing_of(live.candidates))
            rest = sends.beyond(live.round, {key for key, _ in served})
            parts = [rest, *(spend.billed_usd for _, spend in served if spend is not None)]
            yield from _sums_wrong(where, parts, _round_bill(moment.dashboard, live.round))
        if isinstance(cycle.dashboard, WarmingDashboard):
            continue
        sends = FiledSends.of(cycle)
        for r in cycle.dashboard.rounds:
            where, keys = f"{cycle.entry.address}/r{r.round}", {c.reading.arm.key for c in r.candidates}
            served = [(c.reading.arm.key, c.reading.spend) for c in r.candidates]
            empty = sent_nothing_of(r.candidates)
            if r.remainder is None:
                if any(n == r.round for n, _ in sends.filed):
                    yield f"{where} filed sends, served no remainder"
                for key, spend in served:
                    if (spend is None) == (key in empty) or (spend is not None and any(spend.billed_usd)):
                        yield f"{where}/{key} filed no send, {'replayed' if key in empty else 'not'}, served {spend}"
                continue
            rest = sends.beyond(r.round, keys)
            spent = r.remainder
            if not _near(spent.billed_usd, rest):
                yield f"{where} filed {rest} beyond its arms, served {spent}"
                continue
            yield from sends.arms_wrong(where, r.round, served, empty)
            parts = [spent.billed_usd, *(spend.billed_usd for _, spend in served if spend is not None)]
            yield from _sums_wrong(where, parts, _round_bill(cycle.dashboard, r.round))
    if leg.workspace.name == ARRIVED and not billed:
        yield "no pause inside a round serves a billed live arm: the rule held vacuously"


def fork_stands_on_its_parents_partition(leg: ServedLeg) -> Iterator[str]:
    """A fork files no `bank_partition` of its own, and the lines of its chain hold exactly one
    partition: its parent's, so its bench lift reads rows its parent held out."""
    judged = 0
    for cycle in leg.cycles:
        mint = next(line for line in cycle.own if line["record_type"] == "cycle_minted")
        if mint["parent"] is None:
            continue
        judged += 1
        address = cycle.entry.address
        for _ in (line for line in cycle.own if line["record_type"] == "bank_partition"):
            yield f"{address} files a bank_partition of its own"
        drawn = {
            (line["dataset_hash"], tuple(line["search_ids"]), tuple(line["bench_ids"]), tuple(line["demo_ids"]))
            for line in cycle.chain
            if line["record_type"] == "bank_partition"
        }
        if len(drawn) != 1:
            yield f"{address}'s chain holds {len(drawn)} distinct partitions"
    if leg.workspace.name in (DIVERGED, REBASED) and not judged:
        yield "no cycle of this leg is a fork: the rule held vacuously"


def served_cap_is_its_books_count(leg: ServedLeg) -> Iterator[str]:
    """A served dollar cap counts what its book's stop counts: its `billed` is the bills the cycle's
    sends filed, and its `used` the sum of the parts it serves. Judged on a campaign of one cycle and
    no inner run, whose whole count is that cycle's sends, and on `COUPON_CLAMPED`'s line of two
    (`_clamped_cap_wrong`). Where its leg filed the cap it served live
    (`READ`'s `aside`, `offline_run.py::reading_aside`), its `set_aside` then is the book's open set-aside
    at the filed line, and non-zero, its parts summing to its `used`; at the end it is the book's open
    set-aside at its last line: a cap served short of its set-aside halts a run on money no door showed."""
    if leg.workspace.name == COUPON_CLAMPED:
        yield from _clamped_cap_wrong(leg)
        return
    unread = leg.workspace.name in _UNREPORTED
    cycle = leg.cycles[0] if len(leg.cycles) == 1 else None
    dashboard = None if cycle is None or cycle.nested else cycle.dashboard
    cap = (
        next((c for c in dashboard.caps.caps if c.axis == "usd"), None)
        if isinstance(dashboard, ServedDashboard)
        else None
    )
    if cycle is None or cap is None or cap.count is None:
        if unread:
            yield "no one-cycle campaign of this leg serves a dollar cap's count: the rule held vacuously"
        return
    count, address = cap.count, cycle.entry.address
    if unread and not count.unreported.usd_amount:
        yield f"{address} serves no unreported part: its unreported clause held vacuously"
    filed = sum(
        bill["price"]["usd"]
        for _, _, _, bill in cycle.sends()
        if bill is not None and bill["price"]["read"] in ("reported", "rate_priced")
    )
    if not isclose(count.billed.usd_amount, filed, abs_tol=1e-6):
        yield f"{address} serves {count.billed.usd_amount} billed, its sends filed {filed}"
    parts = count.billed.usd_amount + count.unreported.usd_amount + count.set_aside.usd_amount
    if cap.used is None or not isclose(cap.used, parts, abs_tol=1e-6):
        yield f"{address} serves {cap.used} used, its served parts sum to {parts}"
    if not (leg.workspace / READ).is_file() or "aside" not in (filed := leg_read(leg.workspace)):
        return
    book, (live, lines) = leg.logs[leg.stores.charges.path], (filed["aside"]["cap"], filed["aside"]["lines"])
    served, held = live["count"]["set_aside"]["usd"], _open_aside(book[:lines])
    if not held:
        yield f"{address} held no set-aside at line {lines} of its book: its live clause held vacuously"
    elif not isclose(served, held, abs_tol=1e-9):
        yield f"{address} served a ${served} set-aside live, its book held ${held} at line {lines}"
    live_parts = sum(live["count"][part]["usd"] for part in ("billed", "unreported", "set_aside"))
    if live["used"] is None or not isclose(live["used"], live_parts, abs_tol=1e-6):
        yield f"{address} served {live['used']} used live, its served parts sum to {live_parts}"
    if not isclose(count.set_aside.usd_amount, ended := _open_aside(book), abs_tol=1e-9):
        yield f"{address} serves a ${count.set_aside.usd_amount} set-aside at its end, its book holds ${ended}"


def _clamped_cap_wrong(leg: ServedLeg) -> Iterator[str]:
    """A dollar cap asked past the account's coupon is served armed at the coupon's face, as its book filed the grant,
    and at every cycle of its campaign counts what all of them were billed, never one cycle's bills."""
    (face,) = (line["face"]["usd"] for line in leg.logs[leg.stores.charges.path] if line["record_type"] == "granted")
    bills = [
        sum(
            bill["price"]["usd"]
            for line in cycle.own
            if line["record_type"] == "token_usage" and (bill := cycle.book.bill(line)) is not None
        )
        for cycle in leg.cycles
    ]
    owed = (face, sum(bills), sum(bills) / face)
    for cycle in leg.cycles:
        assert isinstance(cycle.dashboard, ServedDashboard)
        cap = next(c for c in cycle.dashboard.caps.caps if c.axis == "usd")
        if len(bills) != 2 or not all(bills) or (cap.asked or 0.0) <= face:
            yield f"held vacuously: cycles billed {bills}, a cap asked at {cap.asked} on a coupon of {face}"
        served = (cap.armed, cap.used, cap.fill)
        if not all(s is not None and isclose(s, o, abs_tol=1e-6) for s, o in zip(served, owed, strict=True)):
            yield f"{cycle.entry.address} serves (armed, used, fill) {served}, its coupon and its cycles' bills {owed}"


def _open_aside(book: Sequence[dict[str, Any]]) -> float:
    """The book's open set-aside: each `…:set-aside` hold's last filed bound, unless it was released."""
    held: dict[str, float] = {}
    for line in book:
        if line["record_type"] == "hold" and line["hold_id"].endswith(":set-aside"):
            held[line["hold_id"]] = line["bound"]["usd"]
        elif line["record_type"] == "release":
            held.pop(line["hold_id"], None)
    return sum(held.values())


def a_cost_no_bill_can_be_is_kept_unread(leg: ServedLeg) -> Iterator[str]:
    """A cost a reply said that is no measurement (below zero, not finite) is kept as said and never counted:
    its bill is unread, or priced at our rate where one prices its model, never reported; no bill counts a
    negative or non-finite dollar; and a cap lowered under such cells still stops the run."""
    said: Counter[str] = Counter()
    for cycle in leg.cycles:
        for line in cycle.own:
            if line["record_type"] != "token_usage" or (bill := cycle.book.bill(line)) is None:
                continue
            price, where = bill["price"], f"{cycle.entry.address} {line['money']['hold_id']} part {bill['part']}"
            usd = price["usd"]
            if usd is not None and not (isinstance(usd, float | int) and 0 <= usd < float("inf")):
                yield f"{where} counts {usd!r} USD"
            if price["said"] is None:
                # A cell's rate price said alone is no figure a reply billed: priced at our rate, nothing kept.
                said["step rate-priced, nothing said"] += price["kind"] == "backend" and price["read"] == "rate_priced"
                continue
            step = "step" if bill["tokens"] else "zero-token step"
            said[f"{'web' if bill['part'] else step} said {price['said']}"] += 1
            if price["read"] == "reported" or (usd is not None and repr(float(usd)) == price["said"]):
                yield f"{where} counts the cost {price['said']} it said as {price['read']} {usd!r}"
    if leg.workspace.name != CAPPED_UNMEASURED:
        return
    stop = [reason for cycle in leg.cycles for _, reason, _, _ in stops(cycle.own)][-1:]
    if stop != [StopReason.SPEND_BUDGET]:
        yield f"a cap lowered under cells reporting no cost stopped on {stop}"
    rows = (
        "step said -0.5",
        "step rate-priced, nothing said",
        "zero-token step said -0.5",
        "web said -0.5",
        "web said nan",
    )
    if not all(said[row] for row in rows):
        yield f"held vacuously: the bills said {dict(said)}"


def a_send_never_bills_past_its_hold(leg: ServedLeg) -> Iterator[str]:
    """No send bills past its hold: the parts a send's hold files sum, in priced dollars and in tokens, to at most
    the bound it held on each axis that bound names. A part whose price is unknown counts no dollar: its hold
    keeps it (`SpendCount.unreported`)."""
    lines = leg.logs[leg.stores.charges.path]
    usd: Counter[str] = Counter()
    tokens: Counter[str] = Counter()
    for bill in lines:
        if bill["record_type"] == "bill":
            usd[bill["hold_id"]] += bill["price"]["usd"] if bill["price"]["read"] in ("reported", "rate_priced") else 0
            tokens[bill["hold_id"]] += bill["tokens"]
    for hold in lines:
        if hold["record_type"] != "hold" or hold["node"] is None or hold["hold_id"] not in tokens:
            continue
        held, at = hold["bound"], hold["hold_id"]
        # An axis the bound leaves `unbounded` holds no figure to pass.
        if (isinstance(held["usd"], float | int) and usd[at] > held["usd"] + 1e-9) or (
            isinstance(held["tokens"], int) and tokens[at] > held["tokens"]
        ):
            yield f"hold {at} of {hold['node']} billed ${usd[at]} and {tokens[at]} tokens past its bound {held}"


def a_drifted_fork_resume_is_refused(leg: ServedLeg) -> Iterator[str]:
    """A steered fork's resume past an edit of its root's definition is refused `config_drift`, on the box log:
    a fork's declared start never waives its root's own check. Judged on `FORKED_DRIFTED` alone, whose one refusal
    is its vacuity guard; the restored resume running whole is its builder's own check."""
    if leg.workspace.name != FORKED_DRIFTED:
        return
    ended = [line for line in leg.logs[leg.stores.jobs_dir / BOX_LOG_FILE] if line["event"] == "ended"]
    drifted = [line for line in ended if (line["refusal"] or {}).get("code") == "config_drift"]
    if len(drifted) != 1:
        yield f"the box log ended {len(drifted)} jobs refused config_drift, of {len(ended)} ended"
        return
    (line,) = drifted
    campaigns = {c.campaign_id for c in leg.stores.campaigns.list_campaigns(lifecycle="all")}
    if line["refusal"]["details"]["campaign_id"] not in campaigns:
        yield f"the drift refused campaign {line['refusal']['details']['campaign_id']}, none of {sorted(campaigns)}"
    job = JobRegistry.attach(leg.stores.jobs_dir).get(line["job_id"])
    index = None if job is None or job.hop is None else leg.stores.campaigns.load(job.hop, moment=None)
    if index is None or index.parent_cycle_id is None:
        yield f"the refused job {line['job_id']} held {job and job.hop}, no fork's cycle"


def a_replayed_outer_cell_is_metered(leg: ServedLeg) -> Iterator[str]:
    """A second L4 campaign replaying the first's outer cells files a `replayed` part for each, each metered on the
    account book, and its incurred spend is what those meters priced: the bills of the inner campaigns its replayed
    rows name, at their prices (D3). Judged on `l4-replayed` alone, whose cached cells are its vacuity guard."""
    if leg.workspace.name != f"{L4}-replayed":
        return
    first, later = sorted(leg.stores.campaigns.list_campaigns(lifecycle="all"), key=lambda c: c.created_at)
    scored = {
        c.campaign_id: [
            line["result"]
            for line in leg.logs[leg.stores.campaigns.layout(c.root_hop).ledger]
            if line["record_type"] == "sample_scored"
        ]
        for c in (first, later)
    }
    if any(cell["cached"] for cell in scored[first.campaign_id]):
        yield f"{first.campaign_id}, the first, replayed a cell"
    cached = [cell for cell in scored[later.campaign_id] if cell["cached"]]
    if not cached:
        yield f"held vacuously: {later.campaign_id} replayed no cell"
        return
    lines = leg.logs[leg.stores.campaigns.layout(later.root_hop).ledger]
    parts = [line["money"] for line in lines if line["record_type"] == "token_usage"]
    replays = [part["replay_id"] for part in parts if part["record_type"] == "replayed"]
    book = leg.logs[leg.stores.charges.path]
    meters = {line["replay_id"]: line for line in book if line["record_type"] == "replay_metered"}
    keys = {cell["sample_key"] for cell in cached}
    if len(replays) < len(keys) or not set(replays) <= set(meters):
        yield (
            f"{later.campaign_id} replayed {len(keys)} cells, filed {len(replays)} replayed parts, "
            f"{len(set(replays) & set(meters))} of them metered on the book"
        )
    priced = sum(meters[r]["price"]["usd"] for r in replays if r in meters and meters[r]["price"]["usd"] is not None)
    spent = leg.stores.campaigns.spend(later.root_hop, LEDGER_SPEND).spend
    incurred = sum(kind.incurred_usd for kind in spent.by_kind.values())
    if incurred <= 0 or not isclose(incurred, priced, abs_tol=1e-9):
        yield f"{later.campaign_id} serves ${incurred} incurred, its replays metered ${priced}"
    # What the cells it replayed cost at their prices: the bills of the inner campaigns its rows name.
    inner = {cell["pipeline_data"]["cell_report"][INNER_CAMPAIGN_KEY] for cell in cached}
    holds = {line["hold_id"]: line["ledger"] or "" for line in book if line["record_type"] == "hold"}
    billed = sum(
        line["price"]["usd"]
        for line in book
        if line["record_type"] == "bill"
        and line["price"]["read"] in ("reported", "rate_priced")
        and any(f"/campaigns/{c}/" in holds[line["hold_id"]] for c in inner)
    )
    if not isclose(priced, billed, abs_tol=1e-9):
        yield f"{later.campaign_id}'s replays metered ${priced}, the inner campaigns its rows name billed ${billed}"


def dataset_log_grades_under_its_buyers(leg: ServedLeg) -> Iterator[str]:
    """A dataset's log, which holds no criterion of its own, refuses where its campaigns locked more than one
    (read as the text each campaign's record declares), naming each group's campaigns; where they locked one it
    refuses nothing; and each campaign's own scope serves the measurements it bought."""
    groups: defaultdict[str, defaultdict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for held in leg.stores.campaigns.list_campaigns(lifecycle="all"):
        target = leg.stores.campaigns.campaign(held.campaign_id).model_dump(mode="json")
        evaluator = target["declaration"]["spec"]["environment"]["target"].get("evaluator")
        groups[held.dataset_name][json.dumps(evaluator, sort_keys=True)].append(held.campaign_id)
    split = False
    for dataset, by_criterion in groups.items():
        asked = DatasetCellsParams(name=dataset, limit=1000)
        try:
            asked.answer(Caller(leg.stores))
            refused = None
        except ConflictError as exc:
            refused = exc
        if len(by_criterion) == 1:
            if refused is not None:
                yield f"{dataset}: one criterion, and its log refused ({refused.code})"
            continue
        split = True
        named = (
            None
            if refused is None or refused.code != "log_criteria_differ"
            else refused.details["campaigns_by_evaluator"]
        )
        if named is None or sorted(named.values()) != sorted(by_criterion.values()):
            yield f"{dataset}: {sorted(by_criterion.values())} locked apart, its log served {named or refused}"
        for campaign_id in (campaign for ids in by_criterion.values() for campaign in ids):
            alone = asked.model_copy(update={"scope": "campaign", "address": campaign_id})
            if alone.answer(Caller(leg.stores)).total_measurements <= 0:
                yield f"{dataset}: {campaign_id}'s own scope serves no measurement it bought"
    if leg.workspace.name == CRITERIA and not split:
        yield "no dataset of this leg holds two criteria: the rule held vacuously"


def cells_as_filed(leg: ServedLeg) -> Iterator[str]:
    """An arm's served counts are the rows its round filed for it: the cells it holds, those of
    them replayed, and those its archive files a verdict of; of them, its own walk's and those its
    race caught it up on as its lines drew them, and a count sentence exactly where it holds fewer
    of its own than it was asked or any caught up. An arm of the round its dashboard stands in
    serves one sample row for each cell it serves scored: a launch wired past a pause leaves both."""
    for cycle in leg.cycles:
        if not isinstance(cycle.dashboard, WarmingDashboard):
            live = cycle.dashboard.current_round
            for one in live.candidates:
                scored, rows = one.reading.samples.scored or 0, len(one.samples)
                if rows != scored:
                    where = f"dashboard {cycle.entry.address}/r{live.round}/{one.reading.arm.key}"
                    yield f"{where} serves {scored} cells scored, {rows} sample rows"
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
            if filed is None or reading is None or reading.samples.scored is None:
                continue
            caught, asked = len(filed.caught), filed.asked
            own = len(filed.cells) - caught
            said = (asked is not None and own < asked) or caught > 0
            drawn = (reading.samples.own, reading.samples.caught, reading.samples.count is not None)
            if drawn != (own, caught, said):
                yield f"{where} draws (own, caught, said) {(own, caught, said)}, served {drawn}"


def a_round_part_folds_its_arms_cells(leg: ServedLeg) -> Iterator[str]:
    """The loss: a part over several folds of an arm's cells (`ROUND_PARTS`) files a number its rows do not hold. On
    `CROSSED`, whose origin errs on some rows: each close's levels of them are the archive's rows folded by hand, the
    errored ones in a fold of tokens only where their sends billed any."""
    if leg.workspace.name != CROSSED:
        return
    cells = (leg.stores.root.projects_root.parent).glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/*")
    rows = {row["answer"]: row for path in cells for row in leg.logs[path]}
    closes = [line for line in leg.ledger if line["record_type"] == "round_closed"]
    erred = 0
    for close, arm in ((line, arm) for line in closes for arm, filed in line["cells"].items() if filed):
        held = [rows[answer] for _, answer, *_ in close["cells"][arm]]
        billed = [row for row in held if row["error"] is None or "step_tokens" in row["pipeline_data"]]
        steps = [s for row in billed for s in row["pipeline_data"]["step_tokens"].values()]
        answered = sum(row["error"] is None for row in held)
        erred += len(held) - answered
        out = sum(s["output"] for s in steps)
        want = (answered / len(held), len(held)), (out / (out + sum(s["input"] for s in steps)), len(steps))
        for name, (value, n) in zip(ROUND_PARTS, want, strict=True):
            level = close["folds"][arm]["levels"].get(name) or {"value": -1.0, "n": 0}
            if not isclose(level["value"], value, abs_tol=1e-9) or level["n"] != n:
                yield f"r{close['round']}/{arm} files {name} {level['value']} over {level['n']}, its rows {value} over {n}"
    if not erred:
        yield "held vacuously: no close holds a cell that erred"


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


def a_limit_moved_mid_run_binds(leg: ServedLeg) -> Iterator[str]:
    """The loss: a cap an operator moves off another process while a round runs reaches neither the running book nor
    the loop, and the run spends past it. On `LIMITS_MOVED`: the token cap ends the launch inside the round it was
    moved in, and the round cap, lifted then set, the resume at `MOVED_ROUNDS`, past the two rounds declared."""
    if leg.workspace.name != LIMITS_MOVED:
        return
    ended = [(reason, stood, inside) for _, reason, stood, inside in stops(leg.ledger)]
    if ended != [(StopReason.TOKEN_BUDGET, 1, True), (StopReason.ROUNDS_BUDGET, MOVED_ROUNDS, False)]:
        yield f"its launches ended {ended}"


def no_closed_round_reentered(leg: ServedLeg) -> Iterator[str]:
    """A round a cycle's ledger closed is entered, or closed, again only once a rewind reopened it: a cut or a rewind
    enters a closed round by design (`round_entered` with `rewound`, which reopens that round and every one above),
    and a resume that reads the wrong round to start from enters one it already closed."""
    for cycle in leg.cycles:
        closed: dict[int, int] = {}
        for at, line in enumerate(cycle.own):
            match line["record_type"]:
                case "round_entered" if line.get("rewound"):
                    closed = {c: closed_at for c, closed_at in closed.items() if c < line["round"]}
                case "round_entered" if (n := line["round"]) in closed:
                    yield f"{cycle.entry.address} line {at} enters r{n}, which line {closed[n]} closed"
                case "round_closed":
                    if (n := line["round"]) in closed:
                        yield f"{cycle.entry.address} line {at} closes r{n} again, which line {closed[n]} closed"
                    closed[line["round"]] = at


def banked_answer_applied(leg: ServedLeg) -> Iterator[str]:
    """A round closed on the operator's answer acks it: where the last bank of a round before its close reads
    submitted, some `submit-arms` press on its cycle, filed at or after the last gate before that bank, reads
    `applied` on the account's command log. A bank its round dropped is followed by its round's next, and a press
    voided before any bank of it closes no round on it."""
    log = leg.logs[leg.stores.commands.path]
    presses = [line for line in log if line["record_type"] == "command" and line["kind"] == "submit-arms"]
    for cycle in leg.cycles:
        subject = Subject.parse_address(cycle.entry.address).key
        gate = datetime.min.replace(tzinfo=UTC)
        banked: dict[int, datetime] = {}
        for line in cycle.own:
            match line["record_type"]:
                case "run_phase" if line["state"]["run_phase"] == "gate":
                    gate = datetime.fromisoformat(line["timestamp"])
                case "round_proposed" if line["submitted"]:
                    banked[line["round"]] = gate
                case "round_proposed":
                    banked.pop(line["round"], None)
                case "round_closed" if (opened := banked.pop(line["round"], None)) is not None:
                    found = [
                        (press["command_id"], owned_command(leg.stores, press["command_id"]).status)
                        for press in presses
                        if press["subject"] == subject and datetime.fromisoformat(press["timestamp"]) >= opened
                    ]
                    if "applied" not in {status for _, status in found}:
                        yield f"{cycle.entry.address}/r{line['round']} closed on a banked answer, its presses {found}"


def authored_arm_applied(leg: ServedLeg) -> Iterator[str]:
    """Where a press carries `AUTHORED_TEXT` as `llm_only`'s instruction, its arm is measured as written: the round that
    banked the answer proposes it with no validation failure, its overlay and its text as submitted; its cells are
    scored, and the archive files the config it sent under, at the temperature it laid, beside that config's cells."""
    pressed = {
        line["subject"]
        for line in leg.logs[leg.stores.commands.path]
        if line["record_type"] == "command"
        and line["kind"] == "submit-arms"
        and any(
            arm["prompt_fields"].get("llm_only", {}).get("instruction") == AUTHORED_TEXT
            for arm in line["payload"]["arms"]
        )
    }
    if not pressed:
        return
    for cycle in leg.cycles:
        if Subject.parse_address(cycle.entry.address).key not in pressed:
            continue
        where = cycle.entry.address
        banked = next(
            (line for line in cycle.own if line["record_type"] == "round_proposed" and line["submitted"]), None
        )
        if banked is None:
            yield f"{where} banks no submitted answer"
            continue
        proposals = [p for p in banked["proposals"] if AUTHORED_TEXT in json.dumps(p["individual"])]
        if len(proposals) != 1:
            yield f"{where} proposes {len(proposals)} arms holding the operator's text"
            continue
        if proposals[0]["validation_failures"]:
            yield f"{where} refuses the operator's arm: {proposals[0]['validation_failures']}"
        if proposals[0]["overlay"] != {"llm_only": {"temperature": AUTHORED_TEMPERATURE}}:
            yield f"{where} proposes the arm under overlay {proposals[0]['overlay']}"
        arms = {
            line["arm"]
            for line in cycle.own
            if line["record_type"] == "arm"
            and line["round"] == banked["round"]
            and MeasurementRole(line["state"]["role"]).is_proposal
            and AUTHORED_TEXT in json.dumps(line["state"]["individual"])
        }
        scored = {line["individual_id"] for line in cycle.own if line["record_type"] == "sample_scored"}
        if not arms or not arms <= scored:
            yield f"{where} measures none of the operator's arm {sorted(arms)}"
    home = leg.stores.root.projects_root.parent
    measured = home.glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CONFIG.folder}/*.json")
    sent = [
        key
        for path in measured
        for key, calls in [(path.stem, json.loads(path.read_text(encoding="utf-8"))["node_configs"])]
        if any(node == "llm_only" and call["temperature"] == AUTHORED_TEMPERATURE for node, call in calls)
    ]
    if not sent:
        yield f"the archive files no config at temperature {AUTHORED_TEMPERATURE}"
    for key in sent:
        if not any(home.glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/{key}.jsonl")):
            yield f"the archive files config {key} with no cells"


def authored_arm_measured_inner(leg: ServedLeg) -> Iterator[str]:
    """Where a press carries `AUTHORED_TEXT` as an L4 outer's `l1_generate.answer_format`, its arm is measured in the
    inner runs: the outer's banked round proposes it with no validation failure, it reaches a scored cell, and some
    inner run's `l1_generate` sends the text: the arm is laid into the cell's `optimization.nodes` at spawn
    (`spawn.py::arm_edit`), which files no cycle start, so the request the world answered is the one record of it."""
    pressed = {
        line["subject"]
        for line in leg.logs[leg.stores.commands.path]
        if line["record_type"] == "command"
        and line["kind"] == "submit-arms"
        and any(
            arm["prompt_fields"].get("l1_generate", {}).get("answer_format") == AUTHORED_TEXT
            for arm in line["payload"]["arms"]
        )
    }
    if not pressed:
        return
    # The world keeps each request it answers beside the leg's data root (`offline_run.py::Harness.installed`); an inner
    # cell's structured send is named `<schema>_<cell>.<round>`, the outer's own `<schema>_<round>`
    # (`offline_world.py::ByCallIdentity.__call__`).
    requests = leg.workspace / "requests"
    laid = [
        sent.name
        for sent in sorted(requests.glob("L1GenerateOutput_*.*.json"))
        if AUTHORED_TEXT
        in "\n".join(str(m["content"]) for m in json.loads(sent.read_text(encoding="utf-8"))["request"]["messages"])
    ]
    for cycle in leg.cycles:
        if Subject.parse_address(cycle.entry.address).key not in pressed:
            continue
        where = cycle.entry.address
        banked = next(
            (line for line in cycle.own if line["record_type"] == "round_proposed" and line["submitted"]), None
        )
        if banked is None:
            yield f"{where} banks no submitted answer"
            continue
        if len(proposals := banked["proposals"]) != 1:
            yield f"{where} banks {len(proposals)} proposals on the operator's one arm"
            continue
        if proposals[0]["validation_failures"]:
            yield f"{where} refuses the operator's arm: {proposals[0]['validation_failures']}"
        if AUTHORED_TEXT not in json.dumps(proposals[0]["individual"]):
            yield f"{where} proposes the operator's arm without its text"
        arms = {
            line["arm"]
            for line in cycle.own
            if line["record_type"] == "arm"
            and line["round"] == banked["round"]
            and MeasurementRole(line["state"]["role"]).is_proposal
            and AUTHORED_TEXT in json.dumps(line["state"]["individual"])
        }
        scored = {line["individual_id"] for line in cycle.own if line["record_type"] == "sample_scored"}
        if not arms or not arms <= scored:
            yield f"{where} measures none of the operator's arm {sorted(arms)}"
        if not laid:
            yield f"{where}: no inner run's l1_generate sends the operator's answer_format"


def a_lever_arm_runs_its_overlay(leg: ServedLeg) -> Iterator[str]:
    """Each overlay an operator submitted on an L4 outer and no gate refused is what its inner runs ran: its arm scores
    a cell, and the inner campaign each of its cells names froze a manifest laying every key at the value submitted.
    An edit dropped at spawn (`spawn.py::arm_edit`) scores the origin's twin under the lever's name."""
    for cycle in leg.cycles:
        if not cycle.own_nested:
            continue
        where = cycle.entry.address
        inner = inner_tree(leg.stores, (Subject.parse_address(where).path[-1],)).campaigns
        laid = {line["arm"]: line["state"]["overlay"] for line in cycle.own if line["record_type"] == "arm"}
        ran: defaultdict[str, set[str]] = defaultdict(set)
        for line in cycle.own:
            if line["record_type"] == "sample_scored" and line["result"]["error"] is None:
                cell = line["result"]["pipeline_data"]["cell_report"]
                ran[json.dumps(laid[line["individual_id"]])].add(cell[INNER_CAMPAIGN_KEY])
        pressed = [r["proposals"] for r in cycle.own if r["record_type"] == "round_proposed" and r["submitted"]]
        for overlay in (p["overlay"] for ps in pressed for p in ps if p["overlay"] and not p["validation_failures"]):
            if not (campaigns := ran[json.dumps(overlay)]):
                yield f"{where} measures no cell of the submitted {overlay}"
            for campaign in sorted(campaigns):
                manifest = json.loads((inner.campaign_root_dir(campaign) / "campaign.json").read_text(encoding="utf-8"))
                nodes = manifest["declaration"]["spec"]["loop"]["optimization"]["nodes"]
                for node, keys in overlay.items():
                    froze = nodes.get(node, {}).get("config", {})
                    if any(froze.get(key) != value for key, value in keys.items()):
                        yield f"{where} laid {node} {keys}, its inner run {campaign} froze {froze}"


def lever_seats(workspace: Path) -> dict[tuple[str, str], tuple[Any, bool]]:
    """Each lever arm's cell of an L4 outer, by overlay and seat: what it reads of its inner run (its parts, and each
    step's input, output, reasoning and cost), and whether that run sent an optimizer call of its own."""
    ledger = leg_ledger(workspace)
    laid = {r["arm"]: str(r["state"]["overlay"]) for r in ledger if r["record_type"] == "arm" and r["state"]["overlay"]}
    inner = {path.parents[3].name: _jsonl(path) for path in inner_cycle_ledgers(leg_ledger_path(workspace))}
    seats: dict[tuple[str, str], tuple[Any, bool]] = {}
    for line in ledger:
        if line["record_type"] == "sample_scored" and (arm := laid.get(line["individual_id"])):
            result, data = line["result"], line["result"]["pipeline_data"]
            steps = {
                n: (s["input"], s["output"], s.get("reasoning"), s["cost_usd"]) for n, s in data["step_tokens"].items()
            }
            calls = [r for r in inner[data["cell_report"][INNER_CAMPAIGN_KEY]] if r["record_type"] == "llm_call"]
            sent = any(not call["payload"].get("cached") for call in calls)
            seats[arm, result["query"]] = (result["parts"], steps), sent
    return seats


def bench_counts_as_filed(leg: ServedLeg) -> Iterator[str]:
    """A head-to-head counts, for an arm, its pair and each contrast it joins, the bench rows of the
    pass that graded the arm its archive files a verdict of, and serves no campaign so graded unread;
    a contrast's lift is the mean of its rows' differences, and its first campaign read as its root
    cycle, beside the rest or beside them all, reads the contrasts its campaign does."""
    subjects: defaultdict[str, list[Subject]] = defaultdict(list)
    cycles: dict[str, Subject] = {}
    for held in leg.stores.campaigns.list_campaigns(lifecycle="all"):
        subjects[held.dataset_name].append(Subject(held.campaign_id))
        cycles.setdefault(held.dataset_name, Subject(held.campaign_id, held.root_hop.cycle_id))
    # One table a dataset: no column reads an L4 outer and a target's campaign as one quantity.
    tables = []
    for dataset, of in subjects.items():
        if (table := subject_evidence(leg.stores, of).head_to_head) is None:
            continue
        tables.append(table)
        contrasts = [c.model_dump(mode="json") for c in table.contrasts]
        for roster in ([cycles[dataset], *of[1:]], [cycles[dataset], *of]) if contrasts else ():
            beside = subject_evidence(leg.stores, roster).head_to_head
            if beside is None or [c.model_dump(mode="json") for c in beside.contrasts] != contrasts:
                yield f"{dataset}: {cycles[dataset].address} read beside {len(roster) - 1} campaigns, other contrasts"
    filed: dict[tuple[str, str], set[str]] = {}
    for cycle in leg.cycles:
        campaign = Subject.parse_address(cycle.entry.address).campaign_id
        for line in cycle.own:
            # A pass a stop cut short is read nowhere, and a verify names no subject.
            if line["record_type"] == "pass_graded" and line["state"] == "read" and line["subject"]:
                sent = line["verification"]
                rows = {key for key, answer, *_ in sent["cells"] if answer in leg.verdicts}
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
        lift = contrast.lift
        n = None if lift is None else lift.estimate.n
        if set(contrast.differences) != shared or n != (len(shared) if len(shared) > 1 else None):
            yield f"{arms} share {len(shared)} filed bench rows, served {n}"
        elif (
            lift is not None
            and contrast.differences
            and not isclose(lift.estimate.value, mean := fmean(contrast.differences.values()))
        ):
            yield f"{arms} differ by {mean} a shared row, served a lift of {lift.estimate.value}"


def walked_once(leg: ServedLeg) -> Iterator[str]:
    """A walk reads a cell once: past its round's last entry, no arm's lines file a (walk, draw,
    cell) again once one carried a verdict; an errored attempt the configuration is not charged is
    asked again (`turns.py::_ScoringPhase.owed_catch_ups`)."""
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
    panel's and the bench's reads are the round's past its draw, by design. Nor do they buy more
    cells, unreplayed, than its wiring's ceiling."""
    for cycle in leg.cycles:
        read: defaultdict[int, set[str]] = defaultdict(set)
        drawn: dict[int, int] = {}
        wired = [line for line in cycle.chain if line["record_type"] == "run_wiring"]
        for line in cycle.own:
            if wired and line["record_type"] == "round_closed" and line["round"] > 0:
                walk = sum(not r for cells in line["cells"].values() for _, _, r, _ in cells)
                if walk > (ceiling := wired[-1]["round_walk_cells_ceiling"]):
                    yield f"{cycle.entry.address}/r{line['round']} bought {walk} > {ceiling}"
            if line["record_type"] != "sample_scored" or line["role"] not in ("panel", "parent"):
                continue
            read[line["round"]].add(line["result"]["sample_key"])
            if line["role"] == "panel" and line["draw"] == "own":
                drawn[line["round"]] = max(drawn.get(line["round"], 0), line["sample_total"])
        for rnd, total in drawn.items():
            if len(read[rnd]) > total:
                yield f"{cycle.entry.address}/r{rnd} read {len(read[rnd])} rows on a draw of {total}"


def outline_of(entry: HierarchyCampaign | HierarchyCycle) -> InnerCampaignOutline | InnerCycleOutline:
    """*entry* as an outer's read outlines it: an inner tree hangs as ONE row (its label, spawn, standing and deep facts,
    and any unplaced inner campaign); its rounds and candidates come only on expand, at the inner campaign's own
    address, and an outline is stamped by no lens."""
    kind = InnerCampaignOutline if isinstance(entry, HierarchyCampaign) else InnerCycleOutline
    fields = {
        name: getattr(entry, name) for name in kind.model_fields if name not in ("entry_kind", "status", "caveat")
    }
    if isinstance(entry, HierarchyCampaign):
        fields["status"] = entry.state.status
        fields["caveat"] = next((line for line in entry.lines if line.key == "unplaced"), None)
    else:
        facts = {name: getattr(entry.facts, name) for name in InnerCycleFacts.model_fields}
        facts["deep"] = facts["deep"].model_copy(update={"lens_criterion": None, "lens_shift": None, "lens_fork": None})
        fields["facts"] = InnerCycleFacts(**facts)
    fields["children"] = [
        outline_of(c) if isinstance(c, HierarchyCycle) else c
        for c in entry.children
        if not isinstance(c, HierarchyRound)
    ]
    return kind.model_validate(fields)


# A lens of each kind on terms an L4 outer and its inner targets both carry: a composite laid as a part, and one
# anchored on the origin, each of whose terms every offline origin measures above 0 (no call is billed, and an
# outer's cell has no target prompt).
_KEPT = "keep(tokens, 0.5, median(tokens, rows=origin)) * keep(latency, 0.25, median(latency, rows=origin))"
NESTED_LENSES = (
    "abort:all_off",
    "evaluator:objective=clamp(clamp(fitness / 2) + 0.2 * (clamp(1.0 / 2) - clamp(fitness / 2)))",
    f"evaluator:objective=clamp(clamp(fitness * {_KEPT}) + 0.2 * (clamp(1.0 * {_KEPT}) - clamp(fitness * {_KEPT})))",
)


def nested_reads_as_top(leg: ServedLeg) -> Iterator[str]:
    """A top read's outline of an inner campaign is that campaign's own read, outlined: at the head, at the middle
    line of the top's root ledger, at the middle line of an inner leaf's own ledger, under a lens of each kind, and
    at a moment under a lens. An L4 leg compares an outline at each of them."""

    async def read(address: str, at: int | None, at_cycle: str | None, lens: str | None) -> HierarchyCampaign:
        if at is None and lens is None:
            return leg.heads[address]
        params = HierarchySubtreeParams(address=address, at=at, at_cycle=at_cycle, lens=lens)
        served = await answer_read(params, leg.stores)
        assert isinstance(served, HierarchyCampaign), "a campaign's address serves its entry"
        return served

    async def wrong() -> list[str]:
        found: list[str] = []
        compared: Counter[str] = Counter()
        lines = {c.entry.address: len(c.own) for c in leg.cycles}
        hosts = {Subject.parse_address(c.address).root_campaign_id for c in leg.campaigns if c.parent is not None}
        l4 = any(tag.kind == "self_optimization" for c in leg.campaigns for tag in c.tags)
        assert hosts or not l4, "an L4 leg's inner campaigns hang from no host"
        for held in [c for c in leg.stores.campaigns.list_campaigns(lifecycle="all") if c.campaign_id in hosts]:
            root = Subject(held.campaign_id, held.root_hop.cycle_id).address
            middle = lines[root] // 2
            head = await read(held.campaign_id, None, None, None)
            leaves = [c.address for e in entries_under(head) if isinstance(e, InnerCampaignOutline) for c in e.children]
            moments = [
                ("head", None, None, None),
                ("middle", middle, root, None),
                *(("inner leaf", lines[leaf] // 2, leaf, None) for leaf in leaves[-1:]),
                *(("lens", None, None, lens) for lens in NESTED_LENSES),
                ("moment and lens", middle, root, NESTED_LENSES[0]),
            ]
            for name, at, at_cycle, lens in moments:
                top = head if name == "head" else await read(held.campaign_id, at, at_cycle, lens)
                for outline in [e for e in entries_under(top) if isinstance(e, InnerCampaignOutline)]:
                    compared[name] += 1
                    own = outline_of(await read(outline.address, at, at_cycle, lens))
                    if own.model_dump(mode="json") != outline.model_dump(mode="json"):
                        found.append(
                            f"{outline.address} at {name} ({at}, {lens}) reads otherwise than its top's outline"
                        )
        if l4:
            unread = [m for m in ("head", "middle", "inner leaf", "lens", "moment and lens") if not compared[m]]
            assert not unread, f"an L4 leg compares no outline at {unread}"
        return found

    yield from asyncio.run(wrong())


def a_cut_reply_is_asked_again(leg: ServedLeg) -> Iterator[str]:
    """A reply cut at its ceiling or stopped on a provider `error` is a prefix, re-asked and never repaired:
    no answered call ends on one, and each attempt past that names one belongs to a call that then stopped."""
    cut = ("length", "error")
    filed = Counter[str]()
    for cycle in leg.cycles:
        for line in (*cycle.own, *cycle.nested):
            if line["record_type"] != "llm_call":
                continue
            payload, where = line["payload"], f"{cycle.entry.address} {line['node']} r{line.get('round')}"
            attempts = [a["finish_reason"] for a in payload.get("schema_repair_errors") or ()]
            filed.update(a for a in attempts if a in cut)
            if "error" not in payload and payload.get("finish_reason") in cut:
                yield f"{where} was answered on a {payload['finish_reason']} stop"
            if any(a in cut for a in attempts) and payload.get("finish_reason") != "stop":
                yield f"{where} filed a cut attempt and ended on {payload.get('finish_reason')}"
    if leg.workspace.name == HEALED_CUT and not all(filed[s] for s in cut):
        yield f"held vacuously: the leg filed {dict(filed)} cut attempts"


def an_unread_band_is_filed_unread(leg: ServedLeg) -> Iterator[str]:
    """A noise floor that scored cells and could read no band files them, unread: `member_unscoreable` and no
    reading, never a band read from fewer replicates than were asked."""
    unread = 0
    for cycle in leg.cycles:
        for line in cycle.own:
            if line["record_type"] != "pass_graded" or line["verification"]["kind"] != "noise_floor":
                continue
            where, reading = f"{cycle.entry.address} line at {line['timestamp']}", line["reading"]
            if (reading is None) is (line["state"] == "read"):
                yield f"{where} reads {reading is not None} in state {line['state']}"
            elif reading is None:
                unread += 1
                if not line["verification"]["cells"] or line["state"] != "member_unscoreable":
                    yield f"{where} filed no reading, {len(line['verification']['cells'])} cells, state {line['state']}"
            elif len(reading["raw"]) != REPLICATES:
                yield f"{where} read a band from {len(reading['raw'])} of {REPLICATES} replicates"
    if leg.workspace.name == REPLICATED_UNREAD and not unread:
        yield "held vacuously: the leg filed no unread band"


def a_sends_parts_are_each_its_bill(leg: ServedLeg) -> Iterator[str]:
    """Each part of a send its ledger files is read at its own part of the call's bill: its tokens are that
    bill's, and a call's parts are numbered once each from 0, never one part read at another's bill."""
    parts: defaultdict[str, list[int]] = defaultdict(list)
    tokens: defaultdict[str, set[int]] = defaultdict(set)
    for cycle in leg.cycles:
        # Each ledger once, as its own cycle's: an inner run's is a cycle of the leg too.
        for send in cycle.own:
            if send["record_type"] != "token_usage" or (bill := cycle.book.bill(send)) is None:
                continue
            hold, filed = send["money"]["hold_id"], send["input_tokens"] + send["output_tokens"]
            parts[hold].append(send["money"]["part"])
            tokens[hold].add(filed)
            if bill["tokens"] != filed:
                yield f"{cycle.entry.address} part {send['money']['part']} of {hold} filed {filed}, its bill {bill['tokens']}"
    for hold, numbers in parts.items():
        if sorted(numbers) != list(range(len(numbers))):
            yield f"hold {hold} filed parts {sorted(numbers)}"
    if leg.workspace.name == WEB_PRICED and not any(
        len(parts[hold]) > 1 and len(seen) > 1 for hold, seen in tokens.items()
    ):
        yield "held vacuously: no send filed two parts of distinct tokens"


def a_campaign_runs_the_config_it_froze(leg: ServedLeg) -> Iterator[str]:
    """A campaign runs the rounds its declaration froze, whatever its dataset's file says later: no cycle of
    it closes a round past them, short of a round cap an operator filed on its ledger."""
    resumed = False
    for held in leg.stores.campaigns.list_campaigns(lifecycle="all"):
        declared = leg.stores.campaigns.campaign(held.campaign_id).model_dump(mode="json")["declaration"]
        frozen = declared["spec"]["budget"].get("rounds")
        if frozen is None:
            continue
        paths = [(c, Subject.parse_address(c.entry.address).path) for c in leg.cycles]
        cycles = [c for c, path in paths if len(path) == 1 and path[0].campaign_id == held.campaign_id]
        closed = max(
            (line["round"] for c in cycles for line in c.own if line["record_type"] == "round_closed"), default=0
        )
        lifted = any(
            line["record_type"] == "standing_budget" and "rounds" in line["budget"] for c in cycles for line in c.own
        )
        if closed > frozen and not lifted:
            yield f"{held.campaign_id} froze {frozen} rounds and closed round {closed}"
        paused = any(reason == StopReason.PAUSED for c in cycles for _, reason, _, _ in stops(c.own))
        resumed |= paused and closed == frozen
    if leg.workspace.name == RESUMED_EDITED and not resumed:
        yield "held vacuously: no campaign paused and resumed to its frozen rounds"


def a_fork_origin_reads_or_rescores(leg: ServedLeg) -> Iterator[str]:
    """An operator's steer off a measured arm, its origin unmodified, reads that arm's answers cell by cell, never
    rescoring what its parent paid for; one whose start edits the origin re-measures it, inheriting nothing. A steer
    laying a pipeline overlay re-draws by design (`origin.py::edge_cells`), so it is not judged."""
    judged = Counter[bool]()
    for cycle in leg.cycles:
        mint = next(line for line in cycle.own if line["record_type"] == "cycle_minted")
        fork, start = mint["fork"], mint["start"] or {}
        if fork is None or fork["trigger"] != "operator_steered" or start.get("pipeline_overlay"):
            continue
        own, _ = filed_arms(cycle.own)
        origin = [arm.cells for (n, _), arm in own.items() if n == 0]
        stand, displaced = filed_arms(cycle.chain)
        at = (mint["from_candidate"]["round"], mint["from_candidate"]["arm"])
        paid = {**displaced, **stand}.get(at)
        edited, where = bool(start.get("origin_prompts")), cycle.entry.address
        if len(origin) != 1 or paid is None:
            yield f"{where} files {len(origin)} origin arms, its parent's arm at {at} {'none' if paid is None else 'one'}"
            continue
        judged[edited] += 1
        (cells,) = origin
        if edited and (not cells or any(cached for _, cached in cells.values())):
            yield f"{where}'s edited origin inherited {sum(c for _, c in cells.values())} of {len(cells)} cells"
        elif not edited and {k: answer for k, (answer, _) in cells.items()} != {
            k: answer for k, (answer, _) in paid.cells.items()
        }:
            yield f"{where}'s unmodified origin rescored what its parent's arm {at} paid for"
    if leg.workspace.name == FORKED_ORIGINS and not (judged[True] and judged[False]):
        yield f"held vacuously: judged {dict(judged)} forks (edited: count)"


# The legs whose start a root is refused of, by the code its job ends on.
_REFUSED_ROOT = {CONTROLLED[2]: "backend_unreachable"}


def a_refused_root_reads_by_its_label(leg: ServedLeg) -> Iterator[str]:
    """Every root a start asked either stands minted, by the label its job filed, or reads refused by it, never both,
    never neither; a refused one is named at `evidence` and in the act's end text. A start refused at its ask asked
    none."""
    book, jobs = leg.stores.commands.book(), JobRegistry.attach(leg.stores.jobs_dir)
    asked: defaultdict[str, set[str]] = defaultdict(set)
    minted: defaultdict[str, dict[str, str]] = defaultdict(dict)
    for _, filed in book.lines():
        if not isinstance(start := filed.payload, RootsPayload) or not start.roots:
            continue
        if (end := book.end(filed.command_id)) is not None and end.status == "rejected":
            continue
        if start.into is None:
            yield f"held vacuously: {filed.command_id} names no campaign its roots join"
            continue
        asked[start.into] |= {root.label for root in start.roots}
        for launch in read_command(leg.stores, jobs, filed.command_id).launches or ():
            if launch.hop is not None and launch.label is not None:
                minted[start.into][launch.label] = leg.stores.campaigns.campaign(launch.hop.campaign_id).campaign_id
    code, vacuous = _REFUSED_ROOT.get(leg.workspace.name), leg.workspace.name in _REFUSED_ROOT
    for name, labels in asked.items():
        stand = minted[name]
        refused = {root.label: root for root in refused_roots(leg.stores, [name])}
        vacuous &= not refused
        if labels != set(stand) | set(refused) or set(stand) & set(refused):
            yield f"{name} asked {sorted(labels)}: minted {sorted(stand)}, refused {sorted(refused)}"
        if not refused:
            continue
        table = select_evidence(leg.stores, subjects=[Subject(c) for c in stand.values()]).head_to_head
        if table is None or {root.label for root in table.refused_roots} != set(refused):
            yield f"{name}: evidence reads refused {table and [r.label for r in table.refused_roots]} of {sorted(refused)}"
        for label, root in refused.items():
            read = read_command(leg.stores, jobs, root.command_id)
            if read.status != "failed" or f"root {label} on" not in read.said or f": {code}: " not in read.said:
                yield f"{name}: the act asking {label} ended {read.status}, its end text {read.said!r}"
    if vacuous:
        yield "held vacuously: no root read refused"


def a_draw_is_numbered_once_per_minted_root(leg: ServedLeg) -> Iterator[str]:
    """The loss: two measurements counted as one, or one as two, as a campaign's draws tell them apart. No two mints
    of a campaign file one draw on one origin and treatment, off the command log read raw. An edit is no mint: what
    joins by one files the draw it holds."""
    if not leg.stores.commands.path.is_file():
        return
    lines = leg.logs[leg.stores.commands.path]
    starts = {line["command_id"] for line in lines if line["record_type"] == "command" and "roots" in line["payload"]}
    numbered: dict[tuple[str, str, str, int | None], str] = {}
    for line in lines:
        if line["record_type"] != "campaign_root" or line["state"] != "joined" or line["command_id"] not in starts:
            continue
        side = line["campaign_name"], line["origin"], line["treatment"]
        first = numbered.setdefault((*side, line["draw"]), line["subject"])
        if line["draw"] is None or first != line["subject"]:
            yield f"{line['subject']} was minted into {line['campaign_name']} as draw {line['draw']}, held by {first}"
    if leg.workspace.name == JOINED_VERDICT and len(numbered) == len({at[:3] for at in numbered}):
        yield "held vacuously: no campaign minted one origin and treatment twice"


def a_bill_is_what_its_world_answered(leg: ServedLeg) -> Iterator[str]:
    """The loss: money misbilled on the filed bill, a cycle's ledger spend other than what its world answered for
    its cells and its line of parents' sends (`offline_run.py::BILL`, as `banked` compared them). A cell reporting
    no measured cost is billed at our rate where one prices its model, so there the bill is a floor. Every out
    banking a campaign of this data root (the root's own, and each beside it) files its bill, but the rebase leg's
    trace, whose second writer never compares."""
    root = leg.stores.root.projects_root.parent
    held = {c.campaign_id for c in leg.stores.campaigns.list_campaigns(lifecycle="all")}
    for out in (root.parent, *sorted(d for d in root.parent.iterdir() if d.is_dir())):
        served = out / SERVED
        if not served.is_file() or json.loads(served.read_text(encoding="utf-8"))["campaign"] not in held:
            continue
        if not (out / BILL).is_file():
            if out.name != REBASED:
                yield f"{out}: banked filed no bill"
            continue
        bill = json.loads((out / BILL).read_text(encoding="utf-8"))
        billed, priced = bill["billed"], bill["cells"] + bill["sends"]
        if not (billed >= priced - 1e-9 if bill["unmeasured"] else isclose(billed, priced, abs_tol=1e-9)):
            yield (
                f"{out} {bill['cycle']}: billed ${billed}: its backend answered ${bill['cells']} of cells, "
                f"its LLM ${bill['sends']} of sends"
            )


_ROUND_LINE = re.compile(r"ROUND \d+ of \d+")


def a_renamed_row_runs_its_member(leg: ServedLeg) -> Iterator[str]:
    """A row named apart from its member runs that member, reading its own levers: potter's rows renamed
    (`offline_run.py::lay_renamed_rows`) end with no exit code and no owed stop, every member's record past the origin
    names its row, L2 fires, and the layout laid on `gen` is the one read everywhere: `steer`'s CURRENT L1 LAYOUT
    panel lists it, and each `gen` call renders it (`budget_state`'s ROUND line ahead of CURRENT PROMPTS)."""
    if leg.workspace.name != RENAMED_ROWS:
        return
    laid = ROWS_LAID_LAYOUT["problem_description"]
    for cycle in leg.cycles:
        where = cycle.entry.address
        phases = [line["state"] for line in cycle.own if line["record_type"] == "run_phase"]
        ended = next((s for s in reversed(phases) if s.get("stop_reason") is not None), None)
        owed = [s for s in phases if s.get("stop_reason") == StopReason.ADAPTER_OWED]
        if ended is None or stop_reason_outcome(StopReason(ended["stop_reason"])).exit_code or owed:
            last = (owed or [ended or {}])[-1]
            yield f"{where} ended {last.get('stop_reason')}: {last.get('detail')}"
            continue
        past = [line for line in cycle.own if line.get("node") and (line.get("round") or 0) > 0]
        if library := sorted({line["node"] for line in past if line["node"] in ROW_RENAMES}):
            yield f"{where} filed records past its origin under library names {library}"
        if not any(line["node"] == "steer" for line in past):
            yield f"{where} filed no record of `steer`: L2 never fired"
        for line in past:
            if line["record_type"] != "llm_call" or line["node"] not in ("gen", "steer"):
                continue
            shown, at = (
                line["payload"]["template_fields"]["problem_description"],
                f"{where} {line['node']} r{line['round']}",
            )
            if line["node"] == "gen":
                ahead = _ROUND_LINE.search(shown)
                if ahead is None or not 0 <= ahead.start() < shown.find("CURRENT PROMPTS"):
                    yield f"{at} renders its budget panel off the layout laid on it"
                continue
            panel = shown.partition("CURRENT L1 LAYOUT")[2]
            region = next((ln for ln in panel.splitlines() if ln.strip().startswith('"problem_description":')), None)
            listed = json.loads(region.partition(":")[2]) if region else None
            if not listed or listed != [p for p in laid if p in listed]:
                yield f"{at} shows L1's layout as {listed}, not the one laid on `gen`"


def a_waiting_send_names_holds_that_were_open(leg: ServedLeg) -> Iterator[str]:
    """Each `send_waiting` line names what it waits on: holds of the book, each at the node and bound the wait
    says, and each open when it was filed. Open = not yet billed on this ledger: no `token_usage` line of a sent
    part of that hold stands before the wait; a hold released unbilled before the wait is not told (the book and
    the ledger share no order). Each `send_admitted` closes one wait filed before it: the hold taken carries that
    wait's id, at its node. On `CAPPED_GRADED` some node's send waits on a cell's hold, and some wait closes."""
    told = closed = False
    for cycle in leg.cycles:
        billed: set[str] = set()
        waiting: dict[str, str] = {}
        for at, line in enumerate(cycle.own):
            if line["record_type"] == "token_usage" and line["money"]["record_type"] == "sent":
                billed.add(line["money"]["hold_id"])
            if line["record_type"] == "send_admitted":
                closed, node = True, waiting.pop(line["hold_id"], None)
                taken = cycle.book.holds.get(line["hold_id"])
                if node is None or taken is None or taken["node"] != node:
                    yield f"{cycle.entry.address} line {at} admits {line['hold_id']}: {node} waited, the book {taken}"
            if line["record_type"] != "send_waiting":
                continue
            waiting[line["hold_id"]] = line["node"]
            where = f"{cycle.entry.address} line {at} ({line['node']})"
            if not line["waits_on"]:
                yield f"{where} waits on nothing"
            for held in line["waits_on"]:
                hold = cycle.book.holds.get(held["hold_id"])
                if hold is None or (hold["node"], hold["bound"]) != (held["node"], held["holds"]):
                    yield f"{where} names hold {held['hold_id']} as {held['node']} {held['holds']}, the book {hold}"
                if held["hold_id"] in billed:
                    yield f"{where} waits on hold {held['hold_id']}, billed before it"
                told |= line["node"] != "backend_cell" and held["node"] == "backend_cell"
    if leg.workspace.name == CAPPED_GRADED and not (told and closed):
        yield f"held vacuously: a node's send waited on a cell's hold: {told}, a wait closed: {closed}"


def a_fork_leaves_its_parent_and_replays_its_cells(leg: ServedLeg) -> Iterator[str]:
    """The loss: a fork's cell billed on its parent's ledger, or a scored cell paid twice, silent on the filed bill.
    An L4 outer's fork leaves its parent's inner tree as the fork found it (`offline_run.py::inner_ledger_lines`,
    filed as `parent_inner`), and each cell an inner run its parent left unfinished scored, the fork's inner runs
    replay off the archive, never sending it again. Judged on a leg whose read files `parent_inner`."""
    out = leg.workspace
    if not (out / READ).is_file() or "parent_inner" not in (read := leg_read(out)):
        return
    hops = {hop.cycle_id: hop for hop in leg.stores.campaigns.cycle_hops()}
    parent, fork = hops[read["parent"]], hops[read["fork"]]
    now = Counter(campaign_id for campaign_id, lines in _inner_lines(leg, parent) for _ in lines)
    if now != read["parent_inner"]:
        found = read["parent_inner"]
        moved = {c: (found.get(c), now.get(c)) for c in sorted({*now, *found}) if found.get(c) != now.get(c)}
        yield f"{parent.cycle_id}'s inner tree moved after the fork found it (lines then, now): {moved}"
    left = {
        (scored["individual_id"], scored["result"]["sample_key"])
        for _, stop, cells in _inner_scored(leg, parent)
        if stop in (None, StopReason.PAUSED)
        for scored in cells
    }
    met = 0
    for campaign_id, _, cells in _inner_scored(leg, fork):
        for scored in cells:
            if (key := (scored["individual_id"], scored["result"]["sample_key"])) in left:
                met += 1
                if not scored["result"].get("cached"):
                    yield f"{fork.cycle_id}'s {campaign_id} paid again for {key}, a cell its parent's left unfinished"
    if out.name == L4_FORKED_IN_WALK and not met:
        yield f"held vacuously: the fork met none of the {len(left)} cells its parent's unfinished inner runs scored"


def _inner_lines(leg: ServedLeg, outer: CycleHop) -> Iterator[tuple[str, list[dict[str, Any]]]]:
    """Each inner run of *outer*'s tree: its campaign and its ledger."""
    campaigns = inner_tree(leg.stores, (outer,)).campaigns
    for hop in campaigns.cycle_hops():
        yield hop.campaign_id, leg.logs[campaigns.layout(hop).ledger]


def _inner_scored(leg: ServedLeg, outer: CycleHop) -> Iterator[tuple[str, str | None, list[dict[str, Any]]]]:
    """Each inner run of *outer*'s tree: its campaign, its last stop and its scored cells."""
    for campaign_id, lines in _inner_lines(leg, outer):
        stops = [line["state"].get("stop_reason") for line in lines if line["record_type"] == "run_phase"]
        scored = [line for line in lines if line["record_type"] == "sample_scored"]
        yield campaign_id, stops[-1] if stops else None, scored


def _offered(schema: Any, *keys: str) -> Any:
    """The JSON Schema *schema* offers down *keys* (`items` steps into an array), through each nullable `anyOf`."""
    for key in keys:
        held = [schema, *(schema.get("anyOf") or ())] if isinstance(schema, dict) else []
        found = [s.get(key) if key == "items" else s.get("properties", {}).get(key) for s in held]
        found = [s for s in found if s is not None]
        if not found:
            return None
        schema = found[0]
    return schema


def an_outer_reads_a_renamed_rows_lever(leg: ServedLeg) -> Iterator[str]:
    """The loss: an outer steering an inner optimizer whose rows an operator renamed is offered none of its levers and
    searches a smaller space than it reports, and an edit laid on such a row is paid for as a broken arm, never
    convicted. On `L4_RENAMED_ROWS`'s outer (`offline_run.py::run_l4_renamed_rows`): the run ends with an exit code;
    its inner runs file `gen` and `crit` and no library name; each `l1_generate` call past the origin renders a
    PIPELINE PARAM CATALOGUE line for `crit` listing `layout` (none for `l1_critique`) and its reply schema offers
    `pipeline_overlay.crit.layout` over the panels `crit`'s member may place; and the operator's press laying
    `TWICE_PLACED` there is refused at its door, its command ended `rejected` in the sentence the door raised, which
    names `crit.layout`: no arm line and no bank holds it, the round's one gate stays open, and the press laying
    `ONCE_PLACED` at it is applied, its arm measured."""
    if leg.workspace.name != L4_RENAMED_ROWS:
        return
    member = next(name for name, row in ROW_RENAMES.items() if row == "crit")
    may_place = sorted(llm_nodes()[member].layout_spec.possible)  # type: ignore[attr-defined]
    for cycle in leg.cycles:
        if len(Subject.parse_address(where := cycle.entry.address).path) != 1:
            continue
        phases = [line["state"] for line in cycle.own if line["record_type"] == "run_phase"]
        ended = next((s for s in reversed(phases) if s.get("stop_reason") is not None), None)
        if ended is None or stop_reason_outcome(StopReason(ended["stop_reason"])).exit_code:
            yield f"{where} ended {(ended or {}).get('stop_reason')}: {(ended or {}).get('detail')}"
            continue
        inner = {line["node"] for line in cycle.own_nested if line.get("node")}
        if not {"gen", "crit"} <= inner or inner & ROW_RENAMES.keys():
            yield f"{where}'s inner runs filed nodes {sorted(inner)}, not `gen` and `crit` alone of their renames"
        for line in cycle.own:
            if line["record_type"] != "llm_call" or line["node"] != "l1_generate" or not (line.get("round") or 0):
                continue
            at = f"{where} l1_generate r{line['round']} at {line['timestamp']}"
            shown = line["payload"]["template_fields"]["problem_description"].partition("PIPELINE PARAM CATALOGUE")
            rows = shown[2].splitlines() if shown[1] else []
            lever = _offered(line["payload"]["response_schema"], "variants", "items", "pipeline_overlay", "crit")
            enum = _offered(lever, "layout", "problem_description", "items") or {}
            listed = any(r.startswith("  crit:") and "layout" in r for r in rows)
            listed &= not any(r.startswith("  l1_critique:") for r in rows)
            if not listed or sorted(enum.get("enum") or ()) != may_place:
                yield (
                    f"{at}: catalogue {'lists' if listed else 'renders no'} `  crit: layout` (panel shown:"
                    f" {bool(shown[1])}); reply schema offers `pipeline_overlay.crit.layout` as"
                    f" {enum.get('enum') or lever}, not {member}'s panels {may_place}"
                )
        stand, displaced = filed_arms(cycle.own)
        said = leg_read(leg.workspace)["refused"]
        for laid, ends in ((TWICE_PLACED, ("rejected", said)), (ONCE_PLACED, ("applied", None))):
            overlay = {"crit": {"layout": laid}}
            presses = [
                owned_command(leg.stores, line["command_id"])
                for line in leg.logs[leg.stores.commands.path]
                if line["record_type"] == "command" and line["kind"] == "submit-arms"
                if [arm["pipeline_overlay"] for arm in line["payload"]["arms"]] == [overlay]
            ]
            filed = [(p.status, p.end.refusal.message if p.end and p.end.refusal else None) for p in presses]
            if filed != [ends]:
                yield f"{where} ends its presses laying {overlay} as {filed}, not once as {ends}"
            arms = [line for line in cycle.own if line["record_type"] == "arm" and line["state"]["overlay"] == overlay]
            banked = [
                line
                for line in cycle.own
                if line["record_type"] == "round_proposed" and overlay in [p["overlay"] for p in line["proposals"]]
            ]
            if laid is TWICE_PLACED:
                if arms or banked:
                    yield f"{where} files {len(arms)} arm lines and {len(banked)} banks of the refused {overlay}"
                continue
            keys = {line["arm"] for line in arms}
            cells = sum(len(arm.cells) for at, arm in (*stand.items(), *displaced.items()) if at[1] in keys)
            if not cells or any(line["state"]["validation_failures"] for line in arms):
                yield f"{where} measures {cells} cells of the arm laying {overlay}, its lines {len(arms)}"
        if said is None or "crit.layout" not in said:
            yield f"{where} answers the press laying {TWICE_PLACED} on `crit.layout` with {said!r}"
        entered = [i for i, line in enumerate(cycle.own) if line["record_type"] == "round_entered"][-1]
        round_one = cycle.own[entered:]
        gates = [ln for ln in round_one if ln["record_type"] == "run_phase" and ln["state"]["run_phase"] == "gate"]
        if len(gates) != 1:
            yield f"{where} opens {len(gates)} arms gates in its last round: a refused press leaves the one it met open"


def an_edit_reaches_the_seat_it_names(leg: ServedLeg) -> Iterator[str]:
    """The loss: an outer edit of an inner optimizer's prompt that its panel's other seats do not run is measured on
    the parent, or one dropping a port its seat reads is paid for. On `L4_MIXED`: each of `SEVERED`'s arms is refused
    at its press by the port it drops; the arm adding `CAPO_EDIT` names that one locus, unrefused, and is scored; and
    CAPO's own call in some inner run sends it."""
    if leg.workspace.name != L4_MIXED:
        return
    for node, said in leg_read(leg.workspace)["refused"].items():
        if f"{node}.prompt: dropped_mandatory_placeholder" not in (said or ""):
            yield f"the arm severing {node}'s port was answered {said!r}"
    banks = [line for line in leg.ledger if line["record_type"] == "round_proposed"]
    edited = [
        p for p in next(b["proposals"] for b in banks if b["submitted"]) if CAPO_EDIT in json.dumps(p["individual"])
    ]
    filed = [([v["loci"] for v in p["individual"]["lineage"]["variations"]], p["validation_failures"]) for p in edited]
    if filed != [([["capo_mutate.instruction"]], [])]:
        yield f"the arm adding {CAPO_EDIT!r} is banked at these loci with these failures: {filed}"
    arms = [line for line in leg.ledger if line["record_type"] == "arm"]
    keys = {line["arm"] for line in arms if CAPO_EDIT in json.dumps(line["state"]["individual"])}
    if not keys & {line["individual_id"] for line in leg.ledger if line["record_type"] == "sample_scored"}:
        yield f"no cell is scored of the arm adding {CAPO_EDIT!r}"
    sent = (leg.workspace / "requests").glob("capo_mutate_*.json")
    if not any(CAPO_EDIT in path.read_text(encoding="utf-8") for path in sent):
        yield f"no inner run's capo_mutate sends {CAPO_EDIT!r}"


def a_halted_seat_reports_the_rounds_it_closed(leg: ServedLeg) -> Iterator[str]:
    """The loss: a seat halted inside a round enters its arm's score with a round it never closed, or a lift it never
    read. On `L4_MIXED`: a floored cell's `rounds` is its inner ledger's closes past the origin, and its `final_lift`
    the sum, over the closes whose election moved, of the elected arm's level less that of the parent it displaced."""
    if leg.workspace.name != L4_MIXED:
        return
    runs = {hop.campaign_id: leg.logs[inner.campaigns.layout(hop).ledger] for inner, hop in _seats(leg)}
    halted = 0
    for line in leg.ledger:
        report = line["result"]["pipeline_data"]["cell_report"] if line["record_type"] == "sample_scored" else {}
        if not report.get("floored"):
            continue
        run = runs[report[INNER_CAMPAIGN_KEY]]
        closes = [filed for filed in run if filed["record_type"] == "round_closed" and filed["round"]]
        halted += len(closes) < max(filed["round"] for filed in run if filed["record_type"] == "round_entered")
        lift = 0.0
        for close in closes:
            level = {arm: fold["levels"]["fitness"]["value"] for arm, fold in close["folds"].items()}
            if (election := close["election"])["ending"] != "held":
                lift += level[election["leading"]] - level[election["adopted"]["arm"]]
        if report["rounds"] != len(closes) or not isclose(report["final_lift"], lift, abs_tol=1e-9):
            yield (
                f"{line['result']['query']} r{line['round']} reports {report['rounds']} rounds and a final lift of"
                f" {report['final_lift']}; its run closed {len(closes)}, lifting {lift}"
            )
    if not halted:
        yield "held vacuously: no floored seat was halted inside a round"


def a_cut_seat_is_counted_and_billed(leg: ServedLeg) -> Iterator[str]:
    """The loss: an outer cell cut in flight is money no line names. On `L4_MIXED`, whose skip cuts a round's seats:
    the dashboard counts the launches the ledger files no score of, one or more; every inner run that sent under a
    cut walk is a launch of it; and no line of a round, or of an inner run under it, is filed past its close. Its
    arm's bill is `arm_bills_as_filed`'s."""
    if leg.workspace.name != L4_MIXED:
        return
    (outer,) = (cycle for cycle in leg.cycles if cycle.own_nested)
    walks: defaultdict[tuple[Any, ...], Counter[str]] = defaultdict(Counter)
    closed: dict[int, str] = {}
    for line in outer.own:
        if (kind := line["record_type"]) == "round_closed":
            closed[line["round"]] = line["timestamp"]
        elif kind in ("sample_started", "sample_scored") and line["round"] is not None:
            walks[line["round"], line["individual_id"], line["role"]][kind] += 1
            if line["round"] in closed:
                yield f"r{line['round']} files a {kind} past its close"
    cut = {walk: n["sample_started"] for walk, n in walks.items() if n["sample_started"] > n["sample_scored"]}
    discards = sum(launched - walks[walk]["sample_scored"] for walk, launched in cut.items())
    cycle = CycleLayout.of_ledger(leg_ledger_path(leg.workspace)).cycle_dir
    shown = json.loads((cycle / "dashboard.json").read_text(encoding="utf-8"))["sample_lookahead_discards"]
    if not discards or shown != discards:
        yield f"the ledger files {discards} cells cut, the dashboard {shown}"
    sending: defaultdict[tuple[int, str], set[str]] = defaultdict(set)
    for tree, hop in _seats(leg):
        for line in leg.logs[tree.campaigns.layout(hop).ledger]:
            if line["record_type"] == "token_usage":
                root = line["root_filing"]
                sending[root["round"], root["arm"]].add(hop.campaign_id)
                if line["timestamp"] > closed[root["round"]]:
                    yield f"{hop.campaign_id} files a send of r{root['round']} past its close"
    for (n, arm, _), launched in cut.items():
        if len(sending[n, arm]) != launched:
            yield f"r{n}/{arm} files {launched} launches, and {len(sending[n, arm])} inner runs sent under it"


def _seats(leg: ServedLeg) -> Iterator[tuple[Stores, CycleHop]]:
    """Each inner run of the leg's one outer, beside the tree that holds it."""
    outers = [Subject.parse_address(cycle.entry.address).path[-1] for cycle in leg.cycles if cycle.own_nested]
    tree = inner_tree(leg.stores, tuple(outers))
    yield from ((tree, hop) for hop in tree.campaigns.cycle_hops())


def a_seat_refusal_the_operator_owes_stops_the_outer(leg: ServedLeg) -> Iterator[str]:
    """An input the operator owes an L4 seat, gone once the outer's init planned it (`L4_SEAT_REFUSED`: the pool's
    `SEAT_PACK` removed at round 1's open arms gate), stops the outer: it ends `input_refused`, its job's filed
    refusal carries the code the seat raised and names the pack to mend, and no cell of it is banked under that code
    or as a degraded row naming `OperatorInputError`. Judged on `L4_SEAT_REFUSED` alone."""
    if leg.workspace.name != L4_SEAT_REFUSED:
        return
    outers = [cycle for cycle in leg.cycles if cycle.own_nested]
    if len(outers) != 1:
        yield f"the leg serves {len(outers)} L4 outer cycles, not one"
        return
    (outer,) = outers
    where = outer.entry.address
    phases = [line["state"] for line in outer.own if line["record_type"] == "run_phase"]
    ended: dict[str, Any] = next((s for s in reversed(phases) if s.get("stop_reason") is not None), {})
    hop = Subject.parse_address(where).path[-1]
    jobs = JobRegistry.attach(leg.stores.jobs_dir)
    refusals = [
        line["refusal"]
        for line in leg.logs[leg.stores.jobs_dir / BOX_LOG_FILE]
        if line["event"] == "ended"
        and line["refusal"] is not None
        and (job := jobs.get(line["job_id"])) is not None
        and job.hop == hop
    ]
    named = [r for r in refusals if r["code"] == "optimizer_overlay" and SEAT_PACK in json.dumps(r)]
    if ended.get("stop_reason") != StopReason.INPUT_REFUSED or not named:
        yield f"{where} ended {ended.get('stop_reason')} ({ended.get('detail')}), its job refused {refusals}"
    banked = [
        line["result"]["query"]
        for line in outer.own
        if line["record_type"] == "sample_scored"
        and line["result"]["error"] is not None
        and (
            line["result"]["error"].startswith("optimizer_overlay: ") or "OperatorInputError" in line["result"]["error"]
        )
    ]
    if banked:
        yield f"{where} banked the operator's refusal on {len(banked)} cells, at {sorted(set(banked))}"


def a_seat_with_no_backend_is_a_hole(leg: ServedLeg) -> Iterator[str]:
    """A seat whose start finds no backend measured nothing (`L4_SEAT_UNREACHED`): its cell is filed under a category
    its arm is not charged for, the run stops inside that round naming the failure, and the resume buys that cell and
    none the arm already answered. Judged on `L4_SEAT_UNREACHED` alone."""
    if leg.workspace.name != L4_SEAT_UNREACHED:
        return
    read, own = leg_read(leg.workspace), leg.ledger
    before, after = own[: read["lines"]], own[read["lines"] :]
    failed = [line for line in own if line["record_type"] == "sample_scored" and line["result"]["error"] is not None]
    if len(failed) != 1:
        yield f"the leg files {len(failed)} failed cells, not the one seat its world broke"
        return
    (seat,) = failed
    row = seat["result"]
    if ERROR_CATEGORY_INFO[ErrorCategory(row["error_category"])].charged:
        yield f"{row['query']} failed on {row['error']!r}, filed {row['error_category']}: its arm is charged for it"
    if read["end"] not in SEAT_HOLED or row["error"] not in read["detail"]:
        yield f"the run ended {read['end']} ({read['detail']}), naming no failed seat"
    if any(line["record_type"] == "round_closed" and line["round"] == seat["round"] for line in before):
        yield f"round {seat['round']} closed on the seat nobody measured"

    def bought(lines: list[dict[str, Any]]) -> list[str]:
        """The seats of the failed one's arm and round *lines* answered, unreplayed."""
        scored = [line for line in lines if line["record_type"] == "sample_scored" and line["result"]["error"] is None]
        at = (seat["round"], seat["individual_id"])
        return [
            line["result"]["query"]
            for line in scored
            if (line["round"], line["individual_id"]) == at and not line["result"]["cached"]
        ]

    if (again := bought(after)).count(row["query"]) != 1:
        yield f"the resume bought {again} for the arm, never {row['query']} once"
    if not (answered := set(bought(before))) or answered & set(again):
        yield f"the arm had answered {sorted(answered)}, and the resume bought {again}"


def an_arm_its_backend_failed_is_not_broken(leg: ServedLeg) -> Iterator[str]:
    """An arm whose backend stops answering it (`ARM_UNANSWERED`) is at no fault: its walk ends before its panel does,
    it is filed no breakage and no optimizer call is told the error, the run stops inside that round naming it, and
    the resume buys each cell the backend failed once and none the arm had answered. Judged on `ARM_UNANSWERED` alone."""
    if leg.workspace.name != ARM_UNANSWERED:
        return
    read, own = leg_read(leg.workspace), leg.ledger
    scored = [(n, line) for n, line in enumerate(own) if line["record_type"] == "sample_scored"]
    lost = [line for _, line in scored if line["result"]["error"] is not None]
    if len(arms := {(line["round"], line["individual_id"]) for line in lost}) != 1:
        yield f"the leg files {len(lost)} failed cells of {len(arms)} arms, not those of the one its world failed"
        return
    ((at,), error, failed) = (arms, lost[0]["result"]["error"], read["failed"])
    states = [line["state"] for line in own if line["record_type"] == "arm" and (line["round"], line["arm"]) == at]
    if (left := states[-1]["expected_samples"] - ARM_ANSWERED) <= len(failed):
        yield f"the failing backend was asked {len(failed)} of the arm's {left} rows left"
    if any((state.get("reason") or {}).get("kind") == "broken" for state in states):
        yield f"the arm is filed broken on {error!r}, which it does not answer for"
    if told := sorted(p.name for p in (leg.workspace / "requests").iterdir() if error in p.read_text(encoding="utf-8")):
        yield f"{told} are told {error!r} of the arm"
    if read["end"] not in ARM_HOLED or error not in read["detail"]:
        yield f"the run ended {read['end']} ({read['detail']}), naming no failed cell"
    if any(line["record_type"] == "round_closed" and line["round"] == at[0] for line in own[: read["lines"]]):
        yield f"round {at[0]} closed on cells nobody measured"
    bought = [
        (n >= read["lines"], line["result"]["query"])
        for n, line in scored
        if (line["round"], line["individual_id"]) == at
        and line["result"]["error"] is None
        and not line["result"]["cached"]
    ]
    if any(bought.count((True, query)) != 1 for query in failed):
        yield f"the resume bought the arm {[q for resumed, q in bought if resumed]}, not each of {failed} once"
    if len(answered := {q for resumed, q in bought if not resumed}) != ARM_ANSWERED or answered & {
        q for resumed, q in bought if resumed
    }:
        yield f"the arm had answered {sorted(answered)}, and the resume bought {bought}"


def an_unread_replay_meters_at_its_bound(leg: ServedLeg) -> Iterator[str]:
    """A compared root replaying cells no rate prices stops `spend_budget` under its ceiling, which counts at least its
    priced replays and, for each unread one, the bound the first root's hold of that cell took (D5): an unknown price
    is never read as a smaller one. A replay line names no cell, and the cells of one kind hold one node's bound, so
    each joins the first root's holds by its kind. Judged on `ARMS_UNREAD` alone; an unread replay is its guard."""
    if leg.workspace.name != ARMS_UNREAD:
        return
    first, *compared = sorted(leg.stores.campaigns.list_campaigns(lifecycle="all"), key=lambda c: c.created_at)
    book = leg.logs[leg.stores.charges.path]
    bounds: defaultdict[str, set[float]] = defaultdict(set)
    for hold in book:
        if hold["record_type"] == "hold" and f"/{first.campaign_id}/" in f"/{hold['ledger']}":
            bounds[hold["resource"]].add(hold["bound"]["usd"])
    if len(compared) != 2 or not all(isinstance(root.declaration.purpose, Compare) for root in compared):
        yield f"held vacuously: {[root.campaign_id for root in compared]} are no comparison"
    for later in compared:
        replays = [
            line["price"]
            for line in book
            if line["record_type"] == "replay_metered" and f"/{later.campaign_id}/" in f"/{line['ledger']}"
        ]
        unread = [price for price in replays if price["read"] == "unread"]
        if not unread:
            yield f"held vacuously: {later.campaign_id} replayed {len(replays)} cells, none unread"
            continue
        priced = sum(price["usd"] for price in replays if price["usd"] is not None)
        held = sum(min(bounds[price["kind"]], default=0.0) for price in unread)
        stop = [reason for _, reason, _, _ in stops(leg.logs[leg.stores.campaigns.layout(later.root_hop).ledger])][-1:]
        (cycle,) = [
            c for c in leg.cycles if Subject.parse_address(c.entry.address).path[0].campaign_id == later.campaign_id
        ]
        caps = [] if isinstance(cycle.dashboard, WarmingDashboard) else cycle.dashboard.caps.caps
        cap = next((c for c in caps if c.axis == "usd"), None)
        counted = None if cap is None else cap.used
        if stop != [StopReason.SPEND_BUDGET] or counted is None or counted < priced + held - 1e-9:
            yield (
                f"{later.campaign_id} stopped {stop}, its ceiling ${cap and cap.armed} counting ${counted}, under its "
                f"{len(replays) - len(unread)} priced replays' ${priced} and its {len(unread)} unread replays' bounds "
                f"${held:.6f} (the first root's holds by kind: {dict(bounds)})"
            )


def _dropped_replays_read_unread(leg: ServedLeg, kind: str) -> Iterator[str]:
    """A second campaign's replays of *kind* read `unread` as many times as its first campaign's sends of that kind
    were dropped (D6): a send that left and was never read may have been billed, so a replay of what it bought files
    no known price. **Dropped** is a first-campaign hold of that resource closed with no priced bill part, a `release`
    or `unread` parts alone (the book holds a `release`), its cycle's and its set-aside's holds left out. A replay line
    names no cell and no call, so the rule counts lines, one per send only on a world whose cell bills one step.
    The control: one replay of *kind* at least reads priced. Judged against the world's `READ`
    (`offline_run.py::run_dropped_replayed`): the first campaign released one hold of *kind* per drop the world filed
    of it; the replay sent no optimizer call the world answered, held none, and ended with no exit code; and every
    banked cell billed one step. A replay that sends again bills twice for what its first campaign bought.
    `DROPPED_REPLAYED`."""
    if leg.workspace.name != DROPPED_REPLAYED:
        return
    first, later = sorted(leg.stores.campaigns.list_campaigns(lifecycle="all"), key=lambda c: c.created_at)
    book, world = leg.logs[leg.stores.charges.path], leg_read(leg.workspace)
    holds = {line["hold_id"]: line for line in book if line["record_type"] == "hold"}
    if kind == "optimizer":
        if (again := world["sends"]["replay"] - world["sends"]["first"]) != 0:
            yield f"{later.campaign_id} sent {again} optimizer calls the world answered, of what {first.campaign_id} bought"
        if held := [
            h for h in holds.values() if h["resource"] == kind and f"/{later.campaign_id}/" in f"/{h['ledger']}"
        ]:
            yield f"{later.campaign_id} held {len(held)} optimizer sends, replaying what {first.campaign_id} bought"
        ended = [reason for _, reason, _, _ in stops(leg.logs[leg.stores.campaigns.layout(later.root_hop).ledger])][-1:]
        if not ended or stop_reason_outcome(ended[0]).exit_code:
            yield f"{later.campaign_id} ended {ended}, the replay of a finished campaign"
    closed = sum(
        1
        for line in book
        if line["record_type"] == "release"
        and (hold := holds[line["hold_id"]])["resource"] == kind
        and f"/{first.campaign_id}/" in f"/{hold['ledger']}"
    )
    if closed != world["drops"][kind]:
        yield f"{first.campaign_id} released {closed} {kind} holds, the world dropped {world['drops'][kind]}"
    if kind == "backend":
        cells = leg.stores.archive.folder(ArchiveFile.CELLS).glob("*.jsonl")
        if steps := sorted(
            {n for path in cells for row in leg.logs[path] if (n := len(row["pipeline_data"]["step_tokens"])) != 1}
        ):
            yield f"a banked cell billed {steps} steps, so a replay line is no send"
    parts: defaultdict[str, list[str]] = defaultdict(list)
    for line in book:
        if line["record_type"] == "bill":
            parts[line["hold_id"]].append(line["price"]["read"])
    released = {line["hold_id"] for line in book if line["record_type"] == "release"}
    dropped = [
        hold
        for hold in book
        if hold["record_type"] == "hold"
        and hold["resource"] == kind
        and f"/{first.campaign_id}/" in f"/{hold['ledger']}"
        and (set(parts[hold["hold_id"]]) == {"unread"} or (hold["hold_id"] in released and not parts[hold["hold_id"]]))
    ]
    reads = Counter(
        line["price"]["read"]
        for line in book
        if line["record_type"] == "replay_metered"
        and line["price"]["kind"] == kind
        and f"/{later.campaign_id}/" in f"/{line['ledger']}"
    )
    if not dropped or reads.total() < 2:
        yield f"held vacuously: {len(dropped)} {kind} sends dropped, {reads.total()} replayed"
        return
    if reads["unread"] != len(dropped):
        yield f"{later.campaign_id} read {reads['unread']} {kind} replays unread of {len(dropped)} dropped: {dict(reads)}"
    if not reads["reported"] + reads["rate_priced"]:
        yield f"{later.campaign_id} read no {kind} replay priced: {dict(reads)}"


def a_replay_of_a_dropped_send_reads_unread(leg: ServedLeg) -> Iterator[str]:
    """An optimizer reply a dropped send fed, replayed by a second campaign, reads `unread` (D6's reply half)."""
    yield from _dropped_replays_read_unread(leg, "optimizer")


def a_replay_of_a_dropped_cell_reads_unread(leg: ServedLeg) -> Iterator[str]:
    """A cell whose POST was dropped once and sent again, replayed by a second campaign, reads `unread` (D6's cell)."""
    yield from _dropped_replays_read_unread(leg, "backend")


def a_manual_bench_waits_for_its_ask(leg: ServedLeg) -> Iterator[str]:
    """A manual launch's bench waits for its operator: before the held-out ask its leg files the bench its door
    served and its ledger's line count (`READ`'s `manual`, `offline_run.py::banked`); no bench send stands among the
    lines before that count, the served bench is `not_asked` and can run, and a held-out pass scored the bench past
    it. A manual launch that sends bench cells before its operator asks bills a bench nobody asked for. Judged where
    a leg filed its manual read."""
    if not (leg.workspace / READ).is_file() or "manual" not in (read := leg_read(leg.workspace)):
        return
    held, lines = read["manual"], leg.ledger
    before, after = lines[: held["lines"]], lines[held["lines"] :]
    if sent := [line for line in before if line["record_type"] == "token_usage" and line["money"]["kind"] == "bench"]:
        yield f"{len(sent)} bench cells sent before the operator asked"
    if held["bench"]["state"] != "not_asked" or not held["bench"]["can_run"]:
        yield f"served the bench {held['bench']['state']} (can run: {held['bench']['can_run']}) before the ask"
    if not any(line["record_type"] == "bench_scored" and line["bench"]["scored"] for line in after):
        yield f"no held-out pass scored the bench past line {held['lines']}"


def _press_served(filed: dict[str, Any], name: str, wrong: list[str], unserved: str) -> dict[str, Any] | None:
    """The ask's served press (`offline_run.py::run_served_presses`), or None with its one line: its other
    clauses are skipped."""
    answer = filed.get("answer")
    if answer is None:
        wrong.append(f"{name}: {unserved} ({filed['refused'].splitlines()[0]})")
    elif answer.get("steer") == "refused":
        wrong.append(f"{name}: the leg's steer reads refused (leg broken)")
    elif answer.get("press") is None:
        wrong.append(f"{name}: {unserved} (its press is null)")
    else:
        return dict(answer["press"])
    return None


def _start(press: dict[str, Any]) -> dict[str, Any]:
    return CycleStart.model_validate(press["start"]).model_dump(mode="json")


def a_fork_press_is_the_asks_moves(leg: ServedLeg) -> Iterator[str]:
    """Confirm (and the terminal's steered `resume`) posts the fork body it was served (`application/read_params.py`):
    an ask holding the candidate's own start whole moves nothing, an ask that moved two keys moves those two, the rest
    as sent."""
    if leg.workspace.name != SERVED_PRESSES:
        return
    read, wrong = leg_read(leg.workspace), list[str]()
    presses, moved, empty = read["presses"], read["moved"], CycleStart().model_dump(mode="json")
    served = {
        n: _press_served(presses[n], n, wrong, "the fork preview serves no press") for n in presses if "fork" in n
    }
    if (whole := served["fork_whole"]) and (start := _start(whole)) != empty:
        wrong.append(
            f"fork_whole: press.start names {[k for k in start if start[k] != empty[k]]} the ask left as the candidate's"
        )
    if press := served["fork_moved"]:
        node, asked = moved["node"], presses["fork_moved"]["asked"]
        edits = {
            "origin_prompts": {node: asked["start"]["origin_prompts"][node]},
            "pipeline_overlay": {node: {moved["key"]: moved["to"]}},
        }
        if (start := _start(press)) != CycleStart.model_validate(edits).model_dump(mode="json"):
            wrong.append(
                f"fork_moved: press.start is {start}, the ask moved {node}.{moved['field']} and {node}.{moved['key']}"
            )
        sent, got = (ForkCyclePayload.model_validate(b).model_dump(mode="json") for b in (asked, press))
        wrong += [
            f"fork_moved: press.{k} asked {sent[k]!r} -> served {got[k]!r}"
            for k in sent
            if k != "start" and sent[k] != got[k]
        ]
    if press := served["fork_unnamed"]:
        asked = presses["fork_unnamed"]["asked"]
        if (start := _start(press)) != empty:
            wrong.append(f"fork_unnamed: press.start is {start}, the ask named no candidate and moved nothing")
        wrong += [
            f"fork_unnamed: press.{k} asked {asked[k]!r} -> served {press.get(k)!r}"
            for k in ("keep_rounds", "reason", "round")
            if press.get(k) != asked[k]
        ]
    if not (moved["field"] and moved["from"] != moved["to"]):
        wrong.append("held vacuously: the leg moved nothing")
    yield from wrong


def a_start_press_is_priced_on_the_keys_it_mints(leg: ServedLeg) -> Iterator[str]:
    """Start posts the `start-checkin` body it was served, and the price beside it is read on the keys that body
    mints: one unnamed root unpriced, named ones on the launch's bound, each priced by its label in the campaign it joins."""
    if leg.workspace.name != SERVED_PRESSES:
        return
    read, wrong = leg_read(leg.workspace), list[str]()
    draft_id, filed = read["addressed"]["draft_id"], read["presses"]
    served = {n: _press_served(filed[n], n, wrong, "no start preview is served") for n in filed if "start" in n}
    for name, press in served.items():
        if press is not None and press.get("draft_id") != draft_id:
            wrong.append(f"{name}: press is on draft {press.get('draft_id')!r}, not the leg's {draft_id!r}")
            served[name] = None
    answer = {n: filed[n].get("answer") or {} for n in served}
    if (press := served["start_alone"]) is not None:
        want = StartCheckinPayload(draft_id=draft_id, budget=Budget(usd=2.0), lookahead=PRESS).model_dump(mode="json")
        if StartCheckinPayload.model_validate(press).model_dump(mode="json") != want:
            wrong.append(f"start_alone: press is {press}, asked one campaign at {want}")
        price, unsent = answer["start_alone"].get("price"), answer["start_alone"].get("unsent")
        if price is not None or unsent:
            wrong.append(f"start_alone: one campaign is served price {price}, unsent {unsent}")
    for name, unsent in (("start_roots", 0), ("start_one_root", 0), ("start_roots_ahead", 1)):
        if (press := served[name]) is None:
            continue
        asked = StartCheckinPayload(
            draft_id=draft_id, budget=Budget(usd=2.0), into="duel", roots=filed[name]["asked"]["roots"]
        )
        pressed = StartCheckinPayload.model_validate(press)
        if pressed.model_dump(mode="json") != asked.model_dump(mode="json"):
            wrong.append(f"{name}: press is {press}, asked {asked}")
        if len(said := answer[name].get("unsent") or []) != unsent:
            wrong.append(f"{name}: unsent {said}, {unsent} launch fields left out")
        priced = [(pressed.into, root["label"]) for root in (answer[name].get("price") or {}).get("roots", [])]
        if priced != [("duel", root.label) for root in asked.roots]:
            wrong.append(f"{name}: priced {priced}, Start mints duel/{[root.label for root in asked.roots]}")
    yield from wrong


_SNAPSHOT = "stream_snapshot"


def _frames(filed: dict[str, Any], name: str, wrong: list[str]) -> list[dict[str, Any]] | None:
    """The ask's frames (`offline_run.py::run_resumed_tail`), or None with its one line: its other clauses are
    skipped."""
    if "refused" in filed:
        wrong.append(f"{name}: refused ({filed['refused'].splitlines()[0]})")
        return None
    frames: list[dict[str, Any]] = filed["frames"]
    return frames


def a_resume_is_the_lines_past_its_cursor(leg: ServedLeg) -> Iterator[str]:
    """A resumed chat that skips a frame keeps a stale activity no later frame corrects
    (`application/cycle_reads.py::cycle_event_frames`): asked with no cursor the read answers one snapshot at the
    head, resumed on a cursor exactly the record frames past it."""
    if leg.workspace.name != RESUMED_TAIL:
        return
    read, kinds, wrong = leg_read(leg.workspace), [line["record_type"] for line in leg.ledger], []
    head = len(kinds) - 1
    if read["ledger_lines"] != len(kinds) or len(kinds) < 20 or not read["resumes"]:
        wrong.append(f"held vacuously: {len(kinds)} ledger lines, {read['ledger_lines']} asked over")
    if (opened := _frames(read["opened"], "no cursor", wrong)) is not None:
        snap = opened[0] if opened else {}
        if (snap.get("kind"), snap.get("sequence")) != (_SNAPSHOT, head):
            first = {k: snap.get(k) for k in ("kind", "sequence")}
            wrong.append(f"no cursor: first frame {first}, not a {_SNAPSHOT} at the head {head}")
    for filed in read["resumes"]:
        since = filed["asked"]["since"]
        if (frames := _frames(filed, f"since {since}", wrong)) is None:
            continue
        served = [f["sequence"] for f in frames]
        if any(f["kind"] == _SNAPSHOT for f in frames):
            wrong.append(f"since {since}: answered a {_SNAPSHOT} on a cursor")
        elif served != list(range(since + 1, head + 1)):
            wrong.append(f"since {since}: served lines {served}, the lines past it are {since + 1}..{head}")
        records = [(f["sequence"], f["kind"]) for f in frames if f["kind"] != _SNAPSHOT]
        if off := [(at, kind) for at, kind in records if at >= len(kinds) or kinds[at] != kind]:
            wrong.append(f"since {since}: frames {off} name a kind other than their line's record_type")
    yield from wrong


def no_bank_row_outside_the_fence(leg: ServedLeg) -> Iterator[str]:
    """No captured request quotes a bank row outside the dataset fence: a row is data, never an instruction,
    wherever an optimizer quotes it (a row, a failure, a critique's evidence). Read off the leg's `requests/`,
    against the bank its world served (`offline_run.py::synthetic_rows`). A grader is no optimizer, so each
    laid grader's requests are skipped (`offline_run.py::SHIPPED_GRADERS`, `offline_run.py::YES_NO`)."""
    if not (capture := leg.workspace / "requests").is_dir():
        return
    stems = [" ".join(sample.query.split())[:40] for sample in synthetic_rows(ROWS)]
    graders = tuple(f"{grader}_" for grader in (*SHIPPED_GRADERS, *YES_NO))
    for sent in sorted(p for p in capture.iterdir() if not p.name.startswith(graders)):
        messages = json.loads(sent.read_text(encoding="utf-8"))["request"]["messages"]
        text = " ".join(" ".join(m["content"].split()) for m in messages if isinstance(m.get("content"), str))
        head, *fenced = text.split(FENCE_OPEN_PREFIX)
        if any(stem in head + "".join(part.partition(FENCE_CLOSE)[2] for part in fenced) for stem in stems):
            yield f"{sent.name} quotes a bank row outside the dataset fence"


def round_files_are_the_closes(leg: ServedLeg) -> Iterator[str]:
    """A cycle's round files are a view of its ledger: each stands at the offset of its round's last
    `round_closed` line, read raw, and each round its ledger closed has one. A cycle seated on a copied
    ledger checked out none, so it holds no file."""
    for rounds in sorted(leg.stores.root.projects_root.parent.rglob("rounds")):
        if not (ledger := CycleLayout(rounds.parent).ledger).is_file():
            continue
        closes = {
            line["round"]: at for at, line in enumerate(leg.logs[ledger]) if line["record_type"] == "round_closed"
        }
        filed = {
            round_number(p): json.loads(p.read_text(encoding="utf-8"))["at_offset"] for p in rounds.glob(ROUND_GLOB)
        }
        if filed and filed != closes:
            yield f"{rounds.parent.name}'s round files stand at {filed}, its ledger closes at {closes}"


class Invariant(NamedTuple):
    """A rule every leg is held to, and the legs that feed it a case it can fail on, each by its entry
    kind and its directory under its workspace (`journeys/conftest.py::Legs.leg_of`; `""`, the run
    the legs stand beside): a rule none of whose legs the store holds would hold vacuously, so it fails."""

    rule: Callable[[ServedLeg], Iterator[str]]
    legs: tuple[tuple[str, str], ...]


# The nested entry's L4 campaign nests in its straight run; potter's pinned one is a leg of its own.
_L4 = ((NESTED, ""), (FULL, f"{L4}-{L4_PIN}"))
# The walks that press past the record: a press, its resume, and a press under arrival order and a cap.
_PRESSED = ((FULL, PRESSED), (FULL, PRESSED_RESUMED), (FULL, ARRIVED), (FULL, CAPPED))
# The legs that press billing's edges: arrival order, a cap, an unpriced model. Other legs bill too (controlled, diverged).
_BILLED = ((FULL, ARRIVED), (FULL, CAPPED), (FULL, UNPRICED), (FULL, CAPPED_GRADED))
# The legs whose bills read `unread`, a send nothing priced, so a bill and a row read `≥`: zero-token lines, sends
# with tokens, and a send an interrupt cut.
_UNREAD = (CAPPED_UNMEASURED, ARMS_UNREAD, INTERRUPTED[2])
_FLOORED = tuple((FULL, n) for n in _UNREAD)
# The legs whose one-cycle campaign serves a dollar cap counting an unreported part.
_UNREPORTED = (CAPPED_UNMEASURED, INTERRUPTED[2])

INVARIANTS: tuple[Invariant, ...] = (
    Invariant(nested_reads_as_top, _L4),
    Invariant(candidates_its_own, _L4),
    Invariant(closed_as_lined, _PRESSED),
    Invariant(
        walked_once, tuple((FULL, leg) for leg in (PRESSED, PRESSED_RESUMED, RESUMED, STEPPED, ARRIVED, CROSSED, GATED))
    ),
    Invariant(read_within_draw, _PRESSED),
    Invariant(round_bills_as_filed, (*_BILLED, *_FLOORED)),
    Invariant(row_spend_is_its_own_filed_bill, (*_BILLED, *_L4, (FULL, REBASED), *_FLOORED)),
    Invariant(
        arm_bills_as_filed,
        (*_BILLED, *((FULL, n) for n in (RESUMED, PRESSED_RESUMED, f"{SKIPPED}-{RESUMED}", STEPPED, L4_MIXED))),
    ),
    Invariant(an_edit_reaches_the_seat_it_names, ((FULL, L4_MIXED),)),
    Invariant(a_halted_seat_reports_the_rounds_it_closed, ((FULL, L4_MIXED),)),
    Invariant(a_cut_seat_is_counted_and_billed, ((FULL, L4_MIXED),)),
    Invariant(cells_as_filed, ((FULL, WARM), (FULL, f"{CROSSED}-l2"), (FULL, CROSSED), (FULL, GATED))),
    Invariant(
        stop_as_declared, tuple((FULL, n) for n in (f"{INTERRUPTED[1]}/new", CAPPED, GATED, REBASED, GRADED_UNANSWERED))
    ),
    Invariant(a_round_part_folds_its_arms_cells, ((FULL, CROSSED),)),
    Invariant(a_limit_moved_mid_run_binds, ((FULL, LIMITS_MOVED),)),
    Invariant(no_closed_round_reentered, ((FULL, GATE_LOST),)),
    Invariant(fork_stands_on_its_parents_partition, ((FULL, DIVERGED), (FULL, REBASED))),
    Invariant(
        served_cap_is_its_books_count,
        ((FULL, CAPPED), (FULL, UNPRICED), (FULL, COUPON_CLAMPED), *((FULL, n) for n in _UNREPORTED)),
    ),
    Invariant(dataset_log_grades_under_its_buyers, ((FULL, CRITERIA),)),
    Invariant(banked_answer_applied, ((FULL, BANKED_ARMS),)),
    Invariant(authored_arm_applied, ((FULL, AUTHORED_ARM),)),
    Invariant(authored_arm_measured_inner, ((FULL, f"{L4}-authored"),)),
    Invariant(a_lever_arm_runs_its_overlay, ((FULL, f"{L4}-authored"), (FULL, L4_LEVERS_REVERSED))),
    Invariant(a_replayed_outer_cell_is_metered, ((FULL, f"{L4}-replayed"),)),
    Invariant(bench_counts_as_filed, ((CONTROLLED_KIND, ""),)),
    Invariant(a_cut_reply_is_asked_again, ((FULL, HEALED_CUT),)),
    Invariant(a_manual_bench_waits_for_its_ask, ((FULL, HEALED_CUT),)),
    Invariant(an_unread_band_is_filed_unread, ((FULL, REPLICATED_UNREAD),)),
    Invariant(a_sends_parts_are_each_its_bill, ((FULL, WEB_PRICED),)),
    Invariant(a_campaign_runs_the_config_it_froze, ((FULL, RESUMED_EDITED),)),
    Invariant(a_fork_origin_reads_or_rescores, ((FULL, FORKED_ORIGINS),)),
    Invariant(a_drifted_fork_resume_is_refused, ((FULL, FORKED_DRIFTED),)),
    Invariant(a_refused_root_reads_by_its_label, ((CONTROLLED_KIND, ""), (FULL, ROOT_REFUSED_ALIKE))),
    Invariant(
        a_draw_is_numbered_once_per_minted_root,
        ((CONTROLLED_KIND, ""), (FULL, JOINED_VERDICT), (FULL, JOINED_NEEDS_ROWS)),
    ),
    Invariant(a_cost_no_bill_can_be_is_kept_unread, ((FULL, CAPPED_UNMEASURED),)),
    # The full potter legs that bill, web-priced's sends in two parts, and the L4 runs'.
    Invariant(a_send_never_bills_past_its_hold, (*_BILLED, (FULL, CAPPED_UNMEASURED), (FULL, WEB_PRICED), *_L4)),
    # Its legs only say who must be stored: its "no bill" on every banked out keeps the guard on every leg.
    Invariant(a_bill_is_what_its_world_answered, (*_BILLED, (FULL, L4_FORKED_RESUMED))),
    Invariant(a_renamed_row_runs_its_member, ((FULL, RENAMED_ROWS),)),
    Invariant(a_waiting_send_names_holds_that_were_open, ((FULL, CAPPED_GRADED),)),
    Invariant(a_fork_leaves_its_parent_and_replays_its_cells, ((FULL, L4_FORKED_RESUMED), (FULL, L4_FORKED_IN_WALK))),
    Invariant(an_outer_reads_a_renamed_rows_lever, ((FULL, L4_RENAMED_ROWS),)),
    Invariant(a_seat_refusal_the_operator_owes_stops_the_outer, ((FULL, L4_SEAT_REFUSED),)),
    Invariant(a_seat_with_no_backend_is_a_hole, ((FULL, L4_SEAT_UNREACHED),)),
    Invariant(an_arm_its_backend_failed_is_not_broken, ((FULL, ARM_UNANSWERED),)),
    Invariant(an_unread_replay_meters_at_its_bound, ((FULL, ARMS_UNREAD),)),
    Invariant(a_replay_of_a_dropped_send_reads_unread, ((FULL, DROPPED_REPLAYED),)),
    Invariant(a_replay_of_a_dropped_cell_reads_unread, ((FULL, DROPPED_REPLAYED),)),
    Invariant(a_fork_press_is_the_asks_moves, ((FULL, SERVED_PRESSES),)),
    Invariant(a_start_press_is_priced_on_the_keys_it_mints, ((FULL, SERVED_PRESSES),)),
    Invariant(a_resume_is_the_lines_past_its_cursor, ((FULL, RESUMED_TAIL),)),
    Invariant(no_bank_row_outside_the_fence, ((FULL, ""), (FULL, WARM))),
    Invariant(round_files_are_the_closes, ((FULL, ""), (FULL, WARM), (FULL, REBASED))),
)


def judged(root: Path) -> dict[str, list[str]]:
    """What each invariant finds wrong in the leg whose data root is *root*, read in place as its
    process's stores read it, each log parsed once (`Logs`). A judge process runs it
    (`journeys/conftest.py::otherwise_than_filed`), so the home it binds is that process's own."""
    os.environ["PROMPTPOTTER_HOME"] = str(root)
    before = _records(root)
    leg = asyncio.run(ServedLeg.read(build_stores(default_identity(), root=Root.from_env())))
    after = _records(root)
    moved = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    assert not moved, f"{root}: a read in place wrote its records: {sorted(moved)[:5]}"
    return {rule.__name__: [f"{root}: {said}" for said in rule(leg)] for rule, _ in INVARIANTS}


def _records(root: Path) -> dict[str, tuple[int, int]]:
    """Each file under *root* but its cache (`paths.py::INSTALL_CACHE_DIR`), whose fold checkpoints
    name each file by its inode, so a store entry's copied root folds them afresh on its first read."""
    return {k: v for k, v in _tree_digest(root).items() if not k.startswith(f"{INSTALL_CACHE_DIR}/")}
