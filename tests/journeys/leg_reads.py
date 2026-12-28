"""What the journeys read off a leg's directory, as the store filed it: its trace, its cycle's
ledger, its archive and its dashboard, raw. Several facts of the tier read each."""

import json
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NamedTuple

from offline_run import (
    CELL_ROWS,
    RESUME_APPENDS,
    ROW_SPLIT,
    BehaviourTrace,
    _jsonl,
    data_root,
    leg_ledger,
    parser,
    paused_after,
)

from journeys.served_leg import stops
from promptpotter.config.paths import MEASUREMENTS_DIR
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import StopReason
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile

PAUSE_AFTER = paused_after(parser().get_default("rounds"))
"""The round the full entries' pausing legs pause after."""


def _graded(bench: dict[str, Any] | None) -> bool:
    return bench is not None and bench["state"] == "read"


def decided(trace: BehaviourTrace, *, after: int) -> dict[str, Any]:
    """A trace's decisions less what a resume legitimately moves: its init records, the checkouts it deleted, the round
    it re-enters, and which of a round's cells it paid and which it replayed, by path (`CELL_ROWS`): a
    cell answered before a pause inside a round replays on the resume. The harness's call counts
    stay, so a resume that re-walked a banked round reads MOVED."""
    doc = trace.decisions
    kept = {k: v for k, v in doc["ledger"].items() if k not in RESUME_APPENDS}
    rounds = [r for r in doc["rounds"] if r["round"] > after]
    out: dict[str, Any] = unsplit({**doc, "ledger": kept, "rounds": rounds})
    return out


def unsplit(node: Any, key: str = "") -> Any:
    """*node* less which of a round's cells a launch paid and which it replayed (`ROW_SPLIT`)."""
    if isinstance(node, list):
        return [unsplit(v) for v in node]
    if not isinstance(node, dict):
        return node
    if key in CELL_ROWS:
        return {
            arm: [
                {k: v for k, v in row.items() if k not in ROW_SPLIT} if isinstance(row, dict) else row for row in rows
            ]
            for arm, rows in node.items()
        }
    return {k: unsplit(v, k) for k, v in node.items()}


def the_record(trace: BehaviourTrace) -> dict[str, Any]:
    """A trace's decisions less the bill: the harness's counts, and which walk paid a cell and which
    replayed it (a cell the press bought ahead and no turn took replays on the arm's next walk)."""
    record: dict[str, Any] = unsplit({k: v for k, v in trace.decisions.items() if k != "harness"})
    return record


class Twin(NamedTuple):
    """A leg paused and resumed, the *straight* run it ran beside, the round it pauses after, and
    whether it pauses inside a walk of a round past it or at the boundary. *origin_stopped*: the
    origin's charged errors stop its bench pass (crossover's), so its bench reads no grade, and the
    resume grades the stopped pass again at the reserve it then holds: each reads once, its reserve aside."""

    straight: str
    leg: str
    pause_after: int
    inside: bool = True
    origin_stopped: bool = False


def _stopped_once(doc: dict[str, Any]) -> dict[str, Any]:
    stopped = ReadingState.PASS_STOPPED.value
    passes = [
        {k: v for k, v in g.items() if k not in ("reserve_tokens", "reserve_usd")} if g["state"] == stopped else g
        for g in doc["ledger"]["passes_graded"]
    ]
    once = [g for i, g in enumerate(passes) if g["state"] != stopped or g not in passes[:i]]
    return {**doc, "ledger": {**doc["ledger"], "passes_graded": once}}


def resumed_otherwise(name: str, homes: Mapping[str, Path], row: Twin) -> str | None:
    """*row*'s leg, each of its two by name in *homes*, paused where it pauses and resumed: its twin's decisions, requests, backend
    cells, bills, priced keys and filed answers. Its reading where it moved, paused elsewhere or
    left its bench ungraded; `None` where it held."""
    straight, leg, pause_after, inside, origin_stopped = row
    # Each file of the two legs parsed once, for every reading below.
    traces = {at: BehaviourTrace.read(homes[at]) for at in (straight, leg)}
    ledgers = {at: leg_ledger(homes[at]) for at in (straight, leg)}
    again, twin = (decided(traces[at], after=pause_after) for at in (leg, straight))
    for doc in (again, twin):
        # Judged below, beside the bills it moves with.
        doc["harness"] = {k: v for k, v in doc["harness"].items() if k != "backend_cells"}
    same = (_stopped_once(twin) == _stopped_once(again)) if origin_stopped else twin == again
    # A cell the press bought and no turn took is no memory of its campaign's, however it ended.
    asked = sorted(n for n, h in traces[leg].requests.items() if traces[straight].requests.get(n) != h)
    # A cell the race took before the pause, past its opening draw included (potter's `informative`
    # rows), is never bought again, and each is billed and priced once.
    cells = [(traces[at].decisions["harness"]["backend_cells"], *bought(ledgers[at])) for at in (straight, leg)]
    # A cell filed as it arrived and banked at the pause is filed once, as its twin files it. One the twin's press
    # bought and its cut discarded, the resume, replaying up to that cut, need not buy: one cell and one bill
    # less, its key priced by neither.
    answers = [filed_answers(homes[at]) for at in (straight, leg)]
    spared = sorted((answers[0] - answers[1]).keys() - taken(ledgers[straight]))
    refiled = sorted(
        f"{key[1][:8]} {answers[0][key]}->{answers[1][key]}"
        for key in {*answers[0], *answers[1]}.difference(spared)
        if answers[0][key] != answers[1][key]
    )
    sent, billed, priced = cells[0]
    owed = (sent - len(spared), billed - len(spared), priced)
    # Past the resume's re-entry each cell's walk and draw is filed as often as its twin files it,
    # so each arm counts its own walk's cells and its catch-ups as its twin does.
    lines = [walked_lines(ledgers[at]) for at in (straight, leg)]
    redrawn = sorted(f"r{at[0]} {at[1][:8]}" for at in {*lines[0], *lines[1]} if lines[0].get(at) != lines[1].get(at))
    same = same and owed == cells[1] and not refiled and not asked and not redrawn
    at, stood_inside = stopped_at(ledgers[leg], StopReason.PAUSED)
    # Inside a round past the boundary, whose walk banked; or at the boundary itself.
    landed = stood_inside and at > pause_after if inside else not stood_inside and at == pause_after
    graded = origin_stopped or _graded(again["run"]["bench"])
    if graded and same and landed:
        return None
    where = f"inside round {at} past its banked walk" if stood_inside else f"after round {at}"
    return (
        f"{name}: {leg} paused {where}{'' if landed else ' (NOT where its leg pauses)'} and "
        f"resumed, decisions, requests, backend cells, bills, priced keys and filed answers "
        f"{'UNMOVED' if same else 'MOVED'} ({cells[0]} -> {cells[1]}"
        f"{f', requests MOVED {asked}' if asked else ''}"
        f"{f', {len(refiled)} cells filed otherwise {refiled[:3]}' if refiled else ''}"
        f"{f', {len(redrawn)} arms filed walk lines otherwise {redrawn[:3]}' if redrawn else ''})"
        f"{'' if graded else ', its bench UNGRADED'}"
    )


def bought(ledger: list[dict[str, Any]]) -> tuple[int, int]:
    """A leg's sent parts (each call's `money`, billed on the account's book) and the keys it
    priced, off its ledger."""
    bills = sum((record.get("money") or {}).get("record_type") == "sent" for record in ledger)
    return bills, sum(record.get("record_type") == "priced_key" for record in ledger)


def filed_answers(workspace: Path) -> Counter[tuple[str, str]]:
    """How many answers a leg's archive files per (configuration, sample)."""
    cells = data_root(workspace).glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/*")
    return Counter((row["config_key"], row["sample_key"]) for path in cells for row in _jsonl(path))


def taken(ledger: list[dict[str, Any]]) -> set[tuple[str, str]]:
    """Each (configuration, sample) some turn took: every cell a leg's ledger scores."""
    arms = [(line["arm"], line["state"].get("config_key")) for line in ledger if line["record_type"] == "arm"]
    ran = {arm: key for arm, key in arms if key}
    scored = [line for line in ledger if line["record_type"] == "sample_scored"]
    return {(ran[line["individual_id"]], line["result"]["sample_key"]) for line in scored}


def walked_lines(ledger: list[dict[str, Any]]) -> dict[tuple[int, str], Counter[tuple[int, str, str]]]:
    """Each arm's walk lines as they stand, by round and arm: how often each (walk, draw, cell) is
    filed past its round's last entry."""
    stand: dict[tuple[int, str], Counter[tuple[int, str, str]]] = {}
    for line in ledger:
        match line["record_type"]:
            case "round_entered":
                for at in [at for at in stand if at[0] >= line["round"]]:
                    del stand[at]
            case "sample_scored" if line["walk"] is not None:
                held = stand.setdefault((line["round"], line["individual_id"]), Counter())
                held[line["walk"], line["draw"], line["result"]["sample_key"]] += 1
    return stand


@dataclass(frozen=True)
class PressBill:
    """What a press bought past the record, off a leg's ledger and its dashboard: the deepest
    look-ahead a round's walk sent at, the most cells one walk's cut discarded (sent, never
    taken), and the discards the ledger and the dashboard each count."""

    depth: int
    most_wasted: int
    discarded: int
    served: int

    @classmethod
    def read(cls, workspace: Path, ledger: list[dict[str, Any]]) -> PressBill:
        started: defaultdict[tuple[Any, ...], set[int]] = defaultdict(set)
        scored: defaultdict[tuple[Any, ...], set[int]] = defaultdict(set)
        depth = 0
        for record in ledger:
            kind = record.get("record_type")
            if kind not in ("sample_started", "sample_scored") or record.get("round") is None:
                continue
            walk = (record["round"], record.get("role"), record["individual_id"])
            (started if kind == "sample_started" else scored)[walk].add(record["position"])
            # The origin's walks and a pass sent at full speed (a bench or verify pass) race nothing.
            raced = record["round"] > 0 and not PASSES[record["role"]].max_speed
            if kind == "sample_started" and raced:
                depth = max(depth, record["sample_lookahead"])
        wasted = [len(sent - scored[walk]) for walk, sent in started.items()]
        (cycle,) = (data_root(workspace) / PROJECTS_DIR).glob("*/campaigns/*/cycles/*")
        dashboard = json.loads((cycle / "dashboard.json").read_text(encoding="utf-8"))
        return cls(depth, max(wasted, default=0), sum(wasted), dashboard["sample_lookahead_discards"])


def stopped_at(ledger: list[dict[str, Any]], reason: StopReason) -> tuple[int, bool]:
    """The round its campaign stood in as it first stopped on *reason*, off its cycle's own ledger,
    and whether the stop lay inside it (`served_leg.py::stops`)."""
    for _, declared, at, inside in stops(ledger):
        if declared == reason:
            return at, inside
    raise AssertionError(f"the leg's ledger declares no {reason}")
