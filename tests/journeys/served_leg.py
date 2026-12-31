"""What a leg's stores serve, read at every cycle's doors, and the invariants that hold it to the
ledger lines and archive rows on disk, read raw: each rule states itself and yields what it found
wrong. An invariant never compares two folds, since a fold's own fault reads alike in both."""

import asyncio
import json
import os
from collections import Counter, defaultdict
from collections.abc import Callable, Container, Iterable, Iterator, Sequence
from dataclasses import dataclass
from math import isclose, log2
from pathlib import Path
from statistics import fmean, median
from typing import Any, NamedTuple

from last_green import CONTROLLED, NESTED
from offline_run import (
    BILL,
    BROKEN,
    CAPO_EDIT,
    CAPPED,
    CAPPED_AS_WRITTEN,
    CAPPED_AT_START,
    CAPPED_UNMEASURED,
    DROPPED_REPLAYED,
    GATE_LOST,
    INTERRUPTED,
    L4_FORKED_IN_WALK,
    L4_MIXED,
    READ,
    REBASED,
    ROWS,
    UNBROKEN,
    UNPRICED,
    UPGRADED,
    _jsonl,
    leg_ledger_path,
    leg_read,
    synthetic_rows,
)
from offline_world import WRITER, WRITTEN
from world import _tree_digest

from promptpotter.application.embedded_run import CycleDashboardParams, answer_read
from promptpotter.application.evidence.read import subject_evidence
from promptpotter.application.optimizers.fence import FENCE_CLOSE, FENCE_OPEN_PREFIX
from promptpotter.application.read_params import HierarchySubtreeParams
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard
from promptpotter.config.paths import INSTALL_CACHE_DIR, MEASUREMENTS_DIR
from promptpotter.domain.arm_reading import ArmReading, sent_nothing
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.dashboard_rows import Candidate
from promptpotter.domain.hierarchy import (
    HierarchyCampaign,
    HierarchyCycle,
    HierarchyRound,
    InnerCampaignOutline,
    entries_under,
)
from promptpotter.domain.money_text import bill_text
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import ERROR_CATEGORY_INFO, StopReason, stop_reason_outcome
from promptpotter.domain.spend import SPEND_KIND_LABELS
from promptpotter.domain.spend_rows import BilledSpend
from promptpotter.infrastructure.store.layout import OLDER_RUNS_DIR, CycleLayout, inner_cycle_ledgers
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.shared.errors import ErrorCategory
from promptpotter.shared.identity import default_identity
from promptpotter.shared.measurement_context import MeasurementRole

# The roles a round's race files its cells under: its arms, the prompt in hand, and what a proposer asked of its own.
RACED = ("panel", "adopted", "proposer")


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
    and the account's book."""

    entry: HierarchyCycle
    dashboard: ServedDashboard | WarmingDashboard
    own: list[dict[str, Any]]
    chain: list[dict[str, Any]]
    nested: list[dict[str, Any]]
    own_nested: list[dict[str, Any]]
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
        rows: defaultdict[tuple[int, str], list[ArmReading]] = defaultdict(list)
        for one in self.dashboard.line:
            rows[one.reading.arm.round, one.reading.arm.key].append(one.reading)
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
    included, and the answers its archive files
    that carry a verdict: one that errored does only where the error is charged to the configuration
    that answered. A rule reads a log through `logs`."""

    stores: Stores
    logs: Logs
    cycles: list[ServedCycle]
    verdicts: set[str]

    @property
    def workspace(self) -> Path:
        """The leg's directory: the workspace its data root stands in (`offline_run.py::data_root`)."""
        return self.stores.root.projects_root.parent.parent

    @property
    def is_potters_pair(self) -> bool:
        """Its writer is cut and its answers priced by prompt (`offline_run.py::beside`)."""
        return self.workspace.parent.name == "potter" and self.workspace.name in (UNBROKEN, BROKEN)

    @property
    def ledger(self) -> list[dict[str, Any]]:
        """The lines of the one cycle its workspace ran (`offline_run.py::leg_ledger_path`)."""
        return self.logs[leg_ledger_path(self.workspace)]

    @classmethod
    async def read(cls, stores: Stores) -> ServedLeg:
        logs = Logs()
        cycles = []
        book = WrittenBook.of(logs[stores.charges.path])
        addresses = [campaign.campaign_id for campaign in stores.campaigns.list_campaigns(lifecycle="all")]
        while addresses:
            address = addresses.pop()
            tree = await answer_read(HierarchySubtreeParams(address=address), stores)
            assert isinstance(tree, HierarchyCampaign), "a campaign's address serves its entry"
            for entry in entries_under(tree):
                # An outer's read outlines an inner campaign: its own address serves it whole.
                if isinstance(entry, InnerCampaignOutline):
                    addresses.append(entry.address)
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
                cycles.append(ServedCycle(entry, dashboard, own, chain, nested, own_nested, book))
        home = stores.root.projects_root.parent
        # A run set aside is kept and read by nothing (`layout.py::OLDER_RUNS_DIR`).
        filed = home.glob("**/cycles/*/.runtime/cycle_events.jsonl")
        on_disk = [ledger for ledger in filed if OLDER_RUNS_DIR not in ledger.parts]
        assert 0 < len(cycles) == len(on_disk), "a cycle the leg ran, the tree does not serve"
        answers = home.glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/*")
        verdicts = {
            row["answer"]
            for path in answers
            for row in logs[path]
            if row["error"] is None or ERROR_CATEGORY_INFO[ErrorCategory(row["error_category"])].charged
        }
        return cls(stores, logs, cycles, verdicts)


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
        if not isclose(metered.total.billed_usd, total, abs_tol=1e-6):
            yield f"{where} billed {total} in all, served {metered.total.billed_usd}"
        if metered.total.tokens.total != tokens:
            yield f"{where} was billed {tokens} tokens, served {metered.total.tokens.total}"
        if metered.total.billed_usd_text.startswith("≥") is not unpriced:
            yield f"{where} filed {'an' if unpriced else 'no'} unpriced send, served {metered.total.billed_usd_text}"
        floored |= unpriced
    if leg.workspace.name in _FLOORED and not floored:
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
    if leg.workspace.name in (UNBROKEN, BROKEN, CAPPED, UNPRICED) and not judged:
        yield "no cycle of this leg bills in dollars: the rule held vacuously"
    if leg.workspace.name in _FLOORED and not floored:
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


def sent_nothing_of(candidates: Iterable[Candidate]) -> set[str]:
    """The arms served as having filed no send and owing none (`arm_reading.py::sent_nothing`), off
    the reading each is served: the empty bill is theirs, null every other unsent arm's."""
    return {
        c.reading.arm.key
        for c in candidates
        if sent_nothing(
            c.reading.samples,
            c.unreplayed,
            graded=any(check is not None and check.read_on(c.reading.arm) is not None for check in (c.verify, c.bench)),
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
    other send's, so with the arms it sums to the round's bill. A cycle that stands inside a round serves its live
    arms the same: with the sends naming none of them they sum to that round's bill. `CAPPED`'s run stops inside one:
    there no billed live arm holds the rule vacuously."""
    billed = False
    for cycle in leg.cycles:
        if isinstance(cycle.dashboard, WarmingDashboard):
            continue
        sends = FiledSends.of(cycle)
        live = cycle.dashboard.current_round.round
        if live not in {r.round for r in cycle.dashboard.rounds}:
            arms = [c for c in cycle.dashboard.line if c.reading.arm.round == live]
            served = [(c.reading.arm.key, c.spend) for c in arms]
            where = f"{cycle.entry.address}/r{live} live"
            billed |= any(spend is not None and any(spend.billed_usd) for _, spend in served)
            yield from sends.arms_wrong(where, live, served, sent_nothing_of(arms))
            rest = sends.beyond(live, {key for key, _ in served})
            parts = [rest, *(spend.billed_usd for _, spend in served if spend is not None)]
            yield from _sums_wrong(where, parts, _round_bill(cycle.dashboard, live))
        for r in cycle.dashboard.rounds:
            arms = [c for c in cycle.dashboard.line if c.reading.arm.round == r.round]
            where, keys = f"{cycle.entry.address}/r{r.round}", {c.reading.arm.key for c in arms}
            served = [(c.reading.arm.key, c.spend) for c in arms]
            empty = sent_nothing_of(arms)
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
    if leg.workspace.name == CAPPED and not billed:
        yield "no cycle inside a round serves a billed live arm: the rule held vacuously"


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
            (line["dataset_hash"], *(tuple(line[f"{side}_ids"]) for side in ("search", "shown", "bench", "demo")))
            for line in cycle.chain
            if line["record_type"] == "bank_partition"
        }
        if len(drawn) != 1:
            yield f"{address}'s chain holds {len(drawn)} distinct partitions"
    if leg.workspace.name == REBASED and not judged:
        yield "no cycle of this leg is a fork: the rule held vacuously"


def served_cap_is_its_books_count(leg: ServedLeg) -> Iterator[str]:
    """A served dollar cap counts what its book's stop counts: its `billed` is the bills the cycle's
    sends filed, and its `used` the sum of the parts it serves. Judged on a campaign of one cycle and
    no inner run, whose whole count is that cycle's sends. Where its leg filed the cap it served live
    (`READ`'s `aside`, `offline_run.py::reading_aside`), its `set_aside` then is the book's open set-aside
    at the filed line, and non-zero, its parts summing to its `used`; at the end it is the book's open
    set-aside at its last line: a cap served short of its set-aside halts a run on money no door showed."""
    unread = leg.workspace.name in _FLOORED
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


def cells_as_filed(leg: ServedLeg) -> Iterator[str]:
    """An arm's served counts are the rows its round filed for it: the cells it holds, those of
    them replayed, and those its archive files a verdict of; of them, its own walk's and those its
    race caught it up on as its lines drew them, and a count sentence exactly where it holds fewer
    of its own than it was asked or any caught up. An arm of the round its dashboard stands in
    serves one sample row for each cell it serves scored: a launch wired past a pause leaves both."""
    for cycle in leg.cycles:
        if not isinstance(cycle.dashboard, WarmingDashboard):
            for one in cycle.dashboard.line:
                if one.samples is None:
                    continue
                scored, rows = one.reading.samples.scored or 0, len(one.samples)
                if rows != scored:
                    where = f"dashboard {one.address}"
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
    """A round's race reads no row past its draw, whoever answers it: its arms, the prompt in hand and what a proposer
    asked. Every arm walk opens on the whole draw (`sample_total`), so the rows they read together number no more than
    it; the bench's reads are the round's past its draw, by design. Nor do they buy more cells, unreplayed, than its
    wiring's ceiling."""
    for cycle in leg.cycles:
        read: defaultdict[int, set[str]] = defaultdict(set)
        drawn: dict[int, int] = {}
        wired = [line for line in cycle.chain if line["record_type"] == "run_wiring"]
        for line in cycle.own:
            if wired and line["record_type"] == "round_closed" and line["round"] > 0:
                walk = sum(not r for cells in line["cells"].values() for _, _, r in cells)
                if walk > (ceiling := wired[-1]["round_walk_cells_ceiling"]):
                    yield f"{cycle.entry.address}/r{line['round']} bought {walk} > {ceiling}"
            if line["record_type"] != "sample_scored" or line["role"] not in RACED:
                continue
            read[line["round"]].add(line["result"]["sample_key"])
            if line["role"] == "panel" and line["draw"] == "own":
                drawn[line["round"]] = max(drawn.get(line["round"], 0), line["sample_total"])
        for rnd, total in drawn.items():
            if len(read[rnd]) > total:
                yield f"{cycle.entry.address}/r{rnd} read {len(read[rnd])} rows on a draw of {total}"


def no_row_a_writer_read_is_asked(leg: ServedLeg) -> Iterator[str]:
    """No race, check on saturation or final test asks a row whose answer a writer read: a level on it flatters. A
    writer read each row its campaign's filed cut names as shown and, where it names one, each an earlier round of its
    line asked, which no later race asks; where it names none its rounds draw rows again, by design, and its tests
    alone never do. The start's own panel in round 0 alone reads the shown: no one had read a row when it was written."""
    named, raced, tested = 0, 0, 0
    for cycle in leg.cycles:
        cut = next(line for line in reversed(cycle.chain) if line["record_type"] == "bank_partition")
        named += len(shown := set(cut["shown_ids"]))
        parents = cycle.chain[: len(cycle.chain) - len(cycle.own)]
        # A fork's writer reads all its parents asked, the round it was cut from included.
        asked = {line["position"]: -1 for line in parents if line["record_type"] == "sample_scored" and line["round"]}
        for line in cycle.own:
            if line["record_type"] != "sample_scored":
                continue
            n, row, role = line["round"] or 0, line["position"], line["role"]
            where = f"{cycle.entry.address}/r{n} asks row {row} as {role}"
            if row in shown and (n, role) != (0, "origin"):
                yield f"{where}, which its writer was shown"
            if role in RACED:
                raced += bool(shown) and n > 1
                if shown and asked.get(row, n) < n:
                    yield f"{where}, which r{asked[row]} asked"
                asked[row] = min(n, asked.get(row, n))
            elif role in ("verify", "bench"):
                tested += 1
                if row in asked:
                    yield f"{where}, which r{asked[row]} raced"
    if leg.workspace.name == REBASED and not (named and raced and tested):
        yield f"held vacuously: {named} rows shown, {raced} raced past round 1, {tested} tested"


def a_cut_reply_is_finished_from_its_notes(leg: ServedLeg) -> Iterator[str]:
    """The loss: a writer cut at its cap is paid for and what it wrote is lost. Each cut reply its world gave (`notes`
    beside a captured request) is asked for once more, its own turns first and then its notes, without thinking, and
    what that send answers is what the round files as proposed."""
    out, cut = leg.workspace / "requests", 0
    said = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(out.iterdir())] if out.is_dir() else []
    lines = (line for cycle in leg.cycles for line in cycle.own)
    banked = [json.dumps(line["proposals"]) for line in lines if line["record_type"] == "round_proposed"]
    for one in said:
        if (notes := one.get("notes")) is None:
            continue
        cut += 1
        turns = one["request"]["messages"]
        onward = [
            other
            for other in said
            if other["request"]["messages"][:-1] == turns and notes in other["request"]["messages"][-1]["content"]
        ]
        if [o["request"]["reasoning"] for o in onward] != [{"effort": "none"}]:
            yield f"{notes!r} was asked on {len(onward)} times, not once without thinking"
        for (text,) in (WRITTEN.findall(other["response"]) for other in onward):
            if not any(text in proposals for proposals in banked):
                yield f"{notes!r} was finished as {text[:20]!r}, which no round files"
    if leg.is_potters_pair and not cut:
        yield "no reply of this leg was cut: the rule held vacuously"


def the_winner_is_worth_its_price(leg: ServedLeg) -> Iterator[str]:
    """The loss: a round crowns a prompt that is no better than the one in hand, or a dear one. Of the rows a filed
    round's arm and the prompt in hand both answered, off their raw lines: an answer right counts 1, at twice the
    goal's price limit 3/4 of it; of that lead twice the price, each side's the median of its bills on those rows,
    costs `more_right` in 100, half pays as much back; the most left leads, and is crowned exactly where anything is.
    Without a `more_right` price parts equals alone."""
    cases = set[str]()
    for cycle in leg.cycles:
        rows: defaultdict[tuple[int, str], dict[str, tuple[float, float | None]]] = defaultdict(dict)
        for line in cycle.own:
            if line["record_type"] == "sample_scored" and line["role"] in ("panel", "adopted"):
                row = line["result"]
                if row["error"] is None:
                    costs = [step.get("cost_usd") for step in row["pipeline_data"]["step_tokens"].values()]
                    paid = None if None in costs else sum(costs)
                    rows[line["round"], line["individual_id"]][row["sample_key"]] = (row["parts"]["fitness"], paid)
            if line["record_type"] != "decision" or line["kind"] != "round_winner":
                continue
            goal, n, asked = line["inputs"]["goal"], line["round"], line["inputs"]
            if goal is None or goal["then"] != "price" or asked["crown"] != "any_gain":
                continue
            read: dict[str, tuple[float, float]] = {}
            right: dict[str, tuple[float, float]] = {}
            for arm in asked["arms"]:
                own, held = rows[n, arm], rows[n, asked["adopted"]]
                if not (both := own.keys() & held.keys()):
                    continue
                kept = [_kept(*own[k], goal["within_usd"]) - _kept(*held[k], goal["within_usd"]) for k in both]
                prices = [(a, b) for k in both if (a := own[k][1]) is not None and (b := held[k][1]) is not None]
                paid, other = (median(side) for side in zip(*prices, strict=True)) if prices else (0.0, 0.0)
                right[arm] = (round(fmean(kept), 9), fmean(own[k][0] - held[k][0] for k in both))
                if (each := goal["more_right"]) is None:
                    read[arm] = (right[arm][0], round(other - paid, 12))
                else:
                    read[arm] = (round(fmean(kept) - (each / 100 * log2(paid / other) if paid else 0), 9), 0.0)
            (ending, leading), where = line["outcome"], f"{cycle.entry.address}/r{n}"
            if leading is None or not read:
                continue
            if read[leading] != max(read.values()):
                yield f"{where} leads with {leading} at {read[leading]}, of {read}"
            if (won := read[leading] > (0, 0) and read[leading][0] >= 0) != (ending == "crowned"):
                yield f"{where} ended {ending} with {leading} at {read[leading]} (worth, saved) of the prompt in hand"
            if not right[leading][0]:
                cases.add("as right and cheaper won" if won else "as right and dearer lost")
            elif not won and right[leading][1] > 0:
                cases.add("more right past the limit lost")
    if leg.is_potters_pair and len(cases) != 3:
        yield f"held vacuously: of price's three cases its rounds met {sorted(cases)}"


def _kept(right: float, paid: float | None, limit: float | None) -> float:
    return right if limit is None or paid is None else right * (0.5 + 0.5 * limit / max(paid, limit))


def a_refused_host_is_passed_and_books_nothing(leg: ServedLeg) -> Iterator[str]:
    """The loss: a host's refusal billed, or a cell another host would have answered lost to it. On a leg whose world
    counts its refusals (`READ`'s `refused_by_host`): each closed one hold of an optimizer's send or a cell's, by a
    release alone, and every cell was graded."""
    if not (leg.workspace / READ).is_file() or "refused_by_host" not in (read := leg_read(leg.workspace)):
        return
    (cycle,) = leg.cycles
    campaign = Subject.parse_address(cycle.entry.address).campaign_id
    closings: defaultdict[str, list[str]] = defaultdict(list)
    for line in leg.logs[leg.stores.charges.path]:
        if line["record_type"] in ("bill", "release"):
            closings[line["hold_id"]].append(line["record_type"])
    closed = Counter(
        hold["resource"]
        for at, hold in cycle.book.holds.items()
        if hold["node"] and f"/{campaign}/" in f"/{hold['ledger']}" and closings[at] == ["release"]
    )
    if closed.total() != read["refused_by_host"] or not {"optimizer", "backend"} <= closed.keys():
        yield f"{campaign} closed unbilled {dict(closed)} holds, its hosts refused {read['refused_by_host']} sends"
    cells = [line["result"]["error"] for line in cycle.own if line["record_type"] == "sample_scored"]
    if not cells or any(cells):
        yield f"{campaign} graded {cells.count(None)} of {len(cells)} cells its first host refused"


def a_bill_never_passes_its_limit(leg: ServedLeg) -> Iterator[str]:
    """The loss: money spent past the limit its operator set. What a campaign's sends billed, a part at no known price
    at its hold's bound, is at most the dollar cap its last stop filed. `CAPPED_AT_START`'s stops it before any round
    sends, `CAPPED_AS_WRITTEN`'s between the writer's reply and its race."""
    book = leg.logs[leg.stores.charges.path]
    billed: defaultdict[str, list[float | None]] = defaultdict(list)
    for line in book:
        if line["record_type"] == "bill":
            billed[line["hold_id"]].append(None if line["price"]["read"] == "unread" else line["price"]["usd"])
    caps: defaultdict[str, float] = defaultdict(float)
    for cycle in leg.cycles:
        filed = [line["spend"]["cap"] for line in cycle.own if line["record_type"] == "run_phase" and line["spend"]]
        if filed and (usd := filed[-1].get("usd")) is not None:
            campaign = Subject.parse_address(cycle.entry.address).campaign_id
            caps[campaign] = max(caps[campaign], usd)
    for campaign, cap in caps.items():
        spent = 0.0
        for at, parts in billed.items():
            hold = leg.cycles[0].book.holds[at]
            if f"/{campaign}/" in f"/{hold['ledger']}":
                known, bound = sum(usd for usd in parts if usd is not None), hold["bound"]["usd"]
                spent += max(known, bound) if None in parts and isinstance(bound, float | int) else known
        if spent > cap + 1e-9:
            yield f"{campaign} billed ${spent} under a cap of ${cap}"
    if (name := leg.workspace.name) not in (CAPPED_AT_START, CAPPED_AS_WRITTEN):
        return
    last = [reason for _, reason, _, _ in stops(leg.ledger)][-1:]
    sent = [line for line in leg.ledger if line["record_type"] == "token_usage" and line["round"]]
    wrote, raced = any(line["node"] == WRITER for line in sent), any(line["role"] in RACED for line in sent)
    if last != [StopReason.SPEND_BUDGET] or raced or (not wrote if name == CAPPED_AS_WRITTEN else sent):
        yield f"its cap stopped it on {last}, {len(sent)} sends into its rounds (written: {wrote}, raced: {raced})"


def a_bill_is_what_its_world_answered(leg: ServedLeg) -> Iterator[str]:
    """The loss: money misbilled on the filed bill, a cycle's ledger spend other than what its world answered for
    its cells and its line of parents' sends (`offline_run.py::BILL`, as `banked` compared them). A cell reporting
    no measured cost is billed at our rate where one prices its model, so there the bill is a floor. Every out
    banking a campaign of this data root (the root's own, and each beside it) files its bill."""
    root = leg.stores.root.projects_root.parent
    held = {c.campaign_id for c in leg.stores.campaigns.list_campaigns(lifecycle="all")}
    for out in (root.parent, *sorted(d for d in root.parent.iterdir() if d.is_dir())):
        if not (out / BILL).is_file():
            continue
        bill = json.loads((out / BILL).read_text(encoding="utf-8"))
        if bill["campaign"] not in held:
            continue
        billed, priced = bill["billed"], bill["cells"] + bill["sends"]
        if not (billed >= priced - 1e-9 if bill["unmeasured"] else isclose(billed, priced, abs_tol=1e-9)):
            yield (
                f"{out} {bill['cycle']}: billed ${billed}: its backend answered ${bill['cells']} of cells, "
                f"its LLM ${bill['sends']} of sends"
            )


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


def a_replay_of_a_dropped_send_reads_unread(leg: ServedLeg) -> Iterator[str]:
    """`_dropped_replays_read_unread`, of the optimizer's sends and of the backend's cells."""
    if leg.workspace.name == DROPPED_REPLAYED:
        for kind in ("optimizer", "backend"):
            yield from _dropped_replays_read_unread(leg, kind)


def _dropped_replays_read_unread(leg: ServedLeg, kind: str) -> Iterator[str]:
    """A send of *kind* that left and never reported its bill counts at the most it may have cost: the first campaign
    closed one send's hold on an `unread` part alone per drop its world filed, and none by a `release`, as every send of
    this world leaves and none is refused. A second campaign's replays read `unread` as many times. A replay line names
    no cell and no call, so the rule counts lines, one per send only on a world whose cell bills one step. The control:
    one replay of *kind* at least reads priced. Judged against the world's `READ`
    (`offline_run.py::run_dropped_replayed`): the replay sent no optimizer call the world answered, held none, and ended
    with no exit code; and every banked cell billed one step. A replay that sends again bills twice for what its first
    campaign bought."""
    first, later = sorted(leg.stores.campaigns.list_campaigns(lifecycle="all"), key=lambda c: c.created_at)
    book, world = leg.logs[leg.stores.charges.path], leg_read(leg.workspace)
    drops = world["drops"][kind]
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
    closings: defaultdict[str, list[str]] = defaultdict(list)
    for line in book:
        if (closing := line["record_type"]) in ("bill", "release"):
            closings[line["hold_id"]].append(line["price"]["read"] if closing == "bill" else closing)
    closed = Counter(
        tuple(closings[at])
        for at, hold in holds.items()
        if hold["resource"] == kind and f"/{first.campaign_id}/" in f"/{hold['ledger']}"
    )
    if closed[("unread",)] != drops or closed[("release",)]:
        yield f"{first.campaign_id} closed its {kind} holds as {dict(closed)}, the world dropped {drops}"
    if kind == "backend":
        cells = leg.stores.archive.folder(ArchiveFile.CELLS).glob("*.jsonl")
        if steps := sorted(
            {n for path in cells for row in leg.logs[path] if (n := len(row["pipeline_data"]["step_tokens"])) != 1}
        ):
            yield f"a banked cell billed {steps} steps, so a replay line is no send"
    reads = Counter(
        line["price"]["read"]
        for line in book
        if line["record_type"] == "replay_metered"
        and line["price"]["kind"] == kind
        and f"/{later.campaign_id}/" in f"/{line['ledger']}"
    )
    if not drops or reads.total() < 2:
        yield f"held vacuously: {drops} {kind} sends dropped, {reads.total()} replayed"
        return
    if reads["unread"] != drops:
        yield f"{later.campaign_id} read {reads['unread']} {kind} replays unread of {drops} dropped: {dict(reads)}"
    if not reads["reported"] + reads["rate_priced"]:
        yield f"{later.campaign_id} read no {kind} replay priced: {dict(reads)}"


def no_bank_row_outside_the_fence(leg: ServedLeg) -> Iterator[str]:
    """No captured request quotes a bank row outside the dataset fence: a row is data, never an instruction,
    wherever an optimizer quotes it (a row, a failure, a critique's evidence). Read off the leg's `requests/`,
    against the bank its world served (`offline_run.py::synthetic_rows`)."""
    if not (capture := leg.workspace / "requests").is_dir():
        return
    stems = [" ".join(sample.query.split())[:40] for sample in synthetic_rows(ROWS)]
    for sent in sorted(capture.iterdir()):
        messages = json.loads(sent.read_text(encoding="utf-8"))["request"]["messages"]
        text = " ".join(" ".join(m["content"].split()) for m in messages if isinstance(m.get("content"), str))
        head, *fenced = text.split(FENCE_OPEN_PREFIX)
        if any(stem in head + "".join(part.partition(FENCE_CLOSE)[2] for part in fenced) for stem in stems):
            yield f"{sent.name} quotes a bank row outside the dataset fence"


class Invariant(NamedTuple):
    """A rule every leg is held to, and the legs that feed it a case it can fail on, each as `journeys/conftest.py::Legs.leg_of`
    names it: a rule none of whose legs was built would hold vacuously, so it fails."""

    rule: Callable[[ServedLeg], Iterator[str]]
    legs: tuple[str, ...]


_L4 = (NESTED,)
# The walks that press past the record: a press resumed, and a press under a cap.
_PRESSED = (BROKEN, CAPPED)
# The legs that press billing's edges: a pause inside a walk, a cap, an unpriced model. Other legs bill too (controlled).
_BILLED = (BROKEN, CAPPED, UNPRICED)
# The legs whose bills read `unread`, so a bill and a row read `≥`: zero-token lines, and a send an interrupt cut.
_FLOORED = (CAPPED_UNMEASURED, INTERRUPTED[2])

INVARIANTS: tuple[Invariant, ...] = (
    Invariant(closed_as_lined, _PRESSED),
    Invariant(walked_once, (BROKEN,)),
    Invariant(read_within_draw, _PRESSED),
    Invariant(no_row_a_writer_read_is_asked, (REBASED,)),
    Invariant(a_cut_reply_is_finished_from_its_notes, (UNBROKEN,)),
    Invariant(the_winner_is_worth_its_price, (UNBROKEN,)),
    Invariant(a_refused_host_is_passed_and_books_nothing, (UPGRADED,)),
    Invariant(a_bill_never_passes_its_limit, (CAPPED_AT_START, CAPPED_AS_WRITTEN)),
    Invariant(round_bills_as_filed, (*_BILLED, *_FLOORED)),
    Invariant(row_spend_is_its_own_filed_bill, (*_BILLED, *_L4, REBASED, *_FLOORED)),
    Invariant(arm_bills_as_filed, (*_BILLED, L4_MIXED)),
    Invariant(an_edit_reaches_the_seat_it_names, (L4_MIXED,)),
    Invariant(a_cut_seat_is_counted_and_billed, (L4_MIXED,)),
    Invariant(cells_as_filed, (UNBROKEN,)),
    Invariant(no_closed_round_reentered, (GATE_LOST,)),
    Invariant(fork_stands_on_its_parents_partition, (REBASED,)),
    Invariant(served_cap_is_its_books_count, (CAPPED, UNPRICED, *_FLOORED)),
    Invariant(bench_counts_as_filed, (CONTROLLED,)),
    Invariant(a_cost_no_bill_can_be_is_kept_unread, (CAPPED_UNMEASURED,)),
    # The full potter legs that bill, a reply's sends in two parts, and the L4 runs'.
    Invariant(a_send_never_bills_past_its_hold, (*_BILLED, CAPPED_UNMEASURED, *_L4)),
    # Its legs only say who must be built: it reads every banked out's.
    Invariant(a_bill_is_what_its_world_answered, (*_BILLED, L4_FORKED_IN_WALK)),
    Invariant(a_fork_leaves_its_parent_and_replays_its_cells, (L4_FORKED_IN_WALK,)),
    Invariant(a_replay_of_a_dropped_send_reads_unread, (DROPPED_REPLAYED,)),
    Invariant(no_bank_row_outside_the_fence, ("", UNBROKEN)),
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
    """Each file under *root* but its cache (`paths.py::INSTALL_CACHE_DIR`)."""
    return {k: v for k, v in _tree_digest(root).items() if not k.startswith(f"{INSTALL_CACHE_DIR}/")}
