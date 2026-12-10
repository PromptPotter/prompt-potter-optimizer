"""What the journeys read off a leg's directory, as the store filed it: its trace, its cycle's
ledger, its archive and its dashboard, raw. Several facts of the tier read each."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from offline_run import (
    CELL_ROWS,
    LOCKS_IN,
    RESUME_APPENDS,
    ROW_SPLIT,
    WARM,
    BehaviourTrace,
    _jsonl,
    data_root,
    leg_ledger,
    parser,
    paused_after,
)

from journeys.served_leg import filed_arms
from promptpotter.config.paths import MEASUREMENTS_DIR, PROJECTS_DIR
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.origin_panel import RoundEnding
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import StopReason
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile

PAUSE_AFTER = paused_after(parser().get_default("rounds"))
"""The round the full entries' pausing legs pause after."""


def _graded(bench: dict[str, Any] | None) -> bool:
    return bench is not None and bench["state"] == "read"


def decided(workspace: Path, *, after: int) -> dict[str, Any]:
    """Less what a resume legitimately moves: its init records, the checkouts it deleted, the round
    it re-enters, and which of a round's cells it paid and which it replayed, by path (`CELL_ROWS`): a
    cell answered before a pause inside a round replays on the resume. The harness's call counts
    stay, so a resume that re-walked a banked round reads MOVED."""
    doc = BehaviourTrace.read(workspace).decisions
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


def recombined(workspace: Path, host: str) -> int:
    """Distinct lineages naming two parents whose *host* step moved a locus."""
    found: set[str] = set()

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            steps = node.get("variations")
            if (
                len(node.get("parent_ids") or ()) == 2
                and isinstance(steps, list)
                and any(s["node"].endswith(f":{host}") and s["loci"] for s in steps)
            ):
                found.add(json.dumps(node, sort_keys=True))
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    for path in data_root(workspace).glob("projects/*/campaigns/*/cycles/*/rounds/*.json"):
        walk(json.loads(path.read_text(encoding="utf-8")))
    return len(found)


def uneven_rounds(workspace: Path) -> list[int]:
    """The rounds of a leg's line whose proposed arms walked apart: one ended its own walk early and
    one stopped where its own was whole, the whole draw (no catch-up sends one past it). Only there
    does a number read off another arm's walk differ from one read off the arm's own."""
    walked: defaultdict[int, set[bool]] = defaultdict(set)
    for (n, _), arm in filed_arms(leg_ledger(workspace))[0].items():
        if asked := arm.asked or 0:
            walked[n].add(len(arm.cells) < asked)
    return [n for n, short in walked.items() if short == {True, False}]


def less_heals(workspace: Path) -> dict[str, Any]:
    """Less what a heal adds to a call: its sends, and the failed attempts the call records."""
    doc = BehaviourTrace.read(workspace).decisions
    calls = sorted(
        ({**c, "repairs": None} for c in doc["ledger"]["optimizer_calls"]), key=lambda c: json.dumps(c, sort_keys=True)
    )
    harness = {k: v for k, v in doc["harness"].items() if k != "llm_calls"}
    return {**doc, "ledger": {**doc["ledger"], "optimizer_calls": calls}, "harness": harness}


def unhealed_marks(workspace: Path) -> Counter[str]:
    """Each parse failure the run recorded: L1's by round, a layer's warning, a child's refusal."""
    doc = BehaviourTrace.read(workspace).decisions
    marks = Counter(w["kind"] for w in doc["ledger"]["round_warnings"])
    for r in doc["rounds"]:
        if r["l1_parse_failure"] is not None:
            marks[r["l1_parse_failure"]] += 1
        for arm in r["arms"].values():
            marks.update(arm["failures"] or [])
    parse_failures = (PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING, "layer_parse_failure")
    return Counter({mark: n for mark, n in marks.items() if mark in parse_failures})


def straight_otherwise(name: str, workspace: Path, *, leg: str = "") -> str | None:
    """The straight run's reading, *leg* naming a straight run beside it, where its bench is
    ungraded or a race that settles arms `locked_in` (`LOCKS_IN`) settled none; `None` where it held."""
    said = f"{name} {leg}" if leg else name
    decisions = BehaviourTrace.read(workspace).decisions
    ran = decisions["run"]
    (cycle,) = (data_root(workspace) / PROJECTS_DIR).glob("*/campaigns/*/cycles/*")
    locked = sum(arm["locked_at"] is not None for r in decisions["rounds"] for arm in r["arms"].values())
    bench = ran["bench"]
    if _graded(bench) and (name not in LOCKS_IN or locked):
        return None
    lift = None if bench is None else bench["vs_origin"]["lift"]
    headline = (
        f"{lift['value']:+.3f}"
        if lift is not None
        else "NO BENCH HEADLINE"
        if bench is None
        else f"none ({bench['vs_origin']['read']})"
    )
    settled = f", its race settled {locked} arms locked_in (owed 1+)" if name in LOCKS_IN and not locked else ""
    return f"{said}: {ran['stop_reason']}, bench lift {headline}{settled} -- {cycle}"


def the_record(workspace: Path) -> dict[str, Any]:
    """A trace's decisions less the bill: the harness's counts, and which walk paid a cell and which
    replayed it (a cell the press bought ahead and no turn took replays on the arm's next walk)."""
    decisions = BehaviourTrace.read(workspace).decisions
    record: dict[str, Any] = unsplit({k: v for k, v in decisions.items() if k != "harness"})
    return record


def resumed_otherwise(name: str, home: Path, straight: str, leg: str, pause_after: int) -> str | None:
    """*leg* paused inside a walk and resumed against its *straight* twin: the warm run's requests,
    and its twin's decisions, backend cells, bills, priced keys and filed answers. Its reading where
    it moved, paused elsewhere or left its bench ungraded; `None` where it held."""
    again = decided(home / leg, after=pause_after)
    same = decided(home / straight, after=pause_after) == again
    traces = {at: BehaviourTrace.read(home / at) for at in (WARM, straight, leg)}
    # A cell the press bought and no turn took is no memory of its campaign's, however it ended.
    asked = sorted(n for n, h in traces[leg].requests.items() if traces[WARM].requests.get(n) != h)
    # A cell the race took before the pause, past its opening draw included (potter's `informative`
    # rows), is never bought again, and each is billed and priced once.
    cells = [(traces[at].decisions["harness"]["backend_cells"], *bought(home / at)) for at in (straight, leg)]
    # A cell filed as it arrived and banked at the pause is filed once, as its twin files it.
    answers = [filed_answers(home / at) for at in (straight, leg)]
    refiled = sorted(
        f"{key[1][:8]} {answers[0][key]}->{answers[1][key]}"
        for key in {*answers[0], *answers[1]}
        if answers[0][key] != answers[1][key]
    )
    # Past the resume's re-entry each cell's walk and draw is filed as often as its twin files it,
    # so each arm counts its own walk's cells and its catch-ups as its twin does.
    lines = [walked_lines(home / at) for at in (straight, leg)]
    redrawn = sorted(f"r{at[0]} {at[1][:8]}" for at in {*lines[0], *lines[1]} if lines[0].get(at) != lines[1].get(at))
    same = same and cells[0] == cells[1] and not refiled and not asked and not redrawn
    at, inside = stopped_at(home / leg, StopReason.PAUSED)
    # Inside a round past the boundary, whose walk banked.
    landed = inside and at > pause_after
    if _graded(again["run"]["bench"]) and same and landed:
        return None
    where = f"inside round {at} past its banked walk" if inside else f"after round {at}"
    return (
        f"{name}: {leg} paused {where}{'' if landed else ' (NOT where its leg pauses)'} and "
        f"resumed, decisions, requests, backend cells, bills, priced keys and filed answers "
        f"{'UNMOVED' if same else 'MOVED'} ({cells[0]} -> {cells[1]}"
        f"{f', requests MOVED {asked}' if asked else ''}"
        f"{f', {len(refiled)} cells filed otherwise {refiled[:3]}' if refiled else ''}"
        f"{f', {len(redrawn)} arms filed walk lines otherwise {redrawn[:3]}' if redrawn else ''})"
        f"{'' if _graded(again['run']['bench']) else ', its bench UNGRADED'}"
    )


def bought(workspace: Path) -> tuple[int, int]:
    """A leg's sent parts (each call's `money`, billed on the account's book) and the keys it
    priced, off its ledger."""
    ledger = leg_ledger(workspace)
    bills = sum((record.get("money") or {}).get("record_type") == "sent" for record in ledger)
    return bills, sum(record.get("record_type") == "priced_key" for record in ledger)


def filed_answers(workspace: Path) -> Counter[tuple[str, str]]:
    """How many answers a leg's archive files per (configuration, sample)."""
    cells = data_root(workspace).glob(f"**/{MEASUREMENTS_DIR}/{ArchiveFile.CELLS.folder}/*")
    return Counter((row["config_key"], row["sample_key"]) for path in cells for row in _jsonl(path))


def walked_lines(workspace: Path) -> dict[tuple[int, str], Counter[tuple[int, str, str]]]:
    """Each arm's walk lines as they stand, by round and arm: how often each (walk, draw, cell) is
    filed past its round's last entry."""
    stand: dict[tuple[int, str], Counter[tuple[int, str, str]]] = {}
    for line in leg_ledger(workspace):
        match line["record_type"]:
            case "round_entered":
                for at in [at for at in stand if at[0] >= line["round"]]:
                    del stand[at]
            case "sample_scored" if line["walk"] is not None:
                held = stand.setdefault((line["round"], line["individual_id"]), Counter())
                held[line["walk"], line["draw"], line["result"]["sample_key"]] += 1
    return stand


def graded_line(workspace: Path) -> tuple[list[str], Counter[str]]:
    """A leg's line, the origin round 0 adopted and the individual each crowning election moved
    to, and the bench cells it graded per individual, off its ledger."""
    line: list[str] = []
    graded: Counter[str] = Counter()
    for record in leg_ledger(workspace):
        match record.get("record_type"):
            case "round_closed" if (election := record["election"]) and election["ending"] in (
                RoundEnding.ADOPTED,
                RoundEnding.CROWNED,
            ):
                line.append(election["leading"])
            case "sample_scored" if record.get("role") == "bench":
                graded[record["individual_id"]] += 1
    return line, graded


def rows_read(workspace: Path) -> list[str]:
    """The row choice each round's measure opened on, in ledger order (`MeasureOpened.rows`)."""
    return [
        act["rows"]
        for record in leg_ledger(workspace)
        if (act := record.get("act")) and act.get("act") == "measure_opened"
    ]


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
    def read(cls, workspace: Path) -> PressBill:
        started: defaultdict[tuple[Any, ...], set[int]] = defaultdict(set)
        scored: defaultdict[tuple[Any, ...], set[int]] = defaultdict(set)
        depth = 0
        for record in leg_ledger(workspace):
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


def stopped_at(workspace: Path, reason: StopReason) -> tuple[int, bool]:
    """The round its campaign stood in as it first stopped on *reason*, off its cycle's own ledger,
    and whether the stop lay inside it: entered and not yet closed when the stop was declared."""
    entered = closed = 0
    for record in leg_ledger(workspace):
        match record.get("record_type"):
            case "round_entered":
                entered = record["round"]
            case "round_closed":
                closed = record["round"]
            case "run_phase" if record["state"].get("stop_reason") == reason:
                return entered, closed != entered
    raise SystemExit(f"offline run: {workspace} declares no {reason}")
