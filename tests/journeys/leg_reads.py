"""What the journeys read off a leg's directory, as its run filed it: its trace, its cycle's
ledger, its archive and its dashboard, raw. Several facts of the tier read each."""

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from offline_run import CELL_ROWS, PAUSE_AFTER, RESUME_APPENDS, ROW_SPLIT, BehaviourTrace, _jsonl, data_root, leg_ledger

from journeys.served_leg import stops
from promptpotter.config.paths import MEASUREMENTS_DIR
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import StopReason
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile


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


def acted_otherwise(whole: Path, broken: Path, *, pressed: bool) -> list[str]:
    """What *broken*, the run of *whole* acted on, paused inside a walk and resumed, decided, asked or paid that
    its unbroken twin did not. A press buys cells ahead: each is one cell and one bill past its twin's, filed once
    and taken by no arm, and the dollars a request quotes count it, so a request is compared less its dollars."""
    after = PAUSE_AFTER if pressed else 0
    ledgers, runs = [leg_ledger(at) for at in (whole, broken)], [BehaviourTrace.read(at) for at in (whole, broken)]
    wrong = []
    at, inside = stopped_at(ledgers[1], StopReason.PAUSED)
    if not inside or at <= after:
        wrong.append(f"paused {'inside' if inside else 'after'} round {at}, never inside a walk past round {after}")
    docs = [decided(run, after=after) for run in runs]
    cells = [doc["harness"].pop("backend_cells") for doc in docs]
    if docs[0] != docs[1]:
        wrong.append(f"decisions MOVED in {[k for k in docs[0] if docs[0][k] != docs[1].get(k)]}")
    if not _graded(docs[1]["run"]["bench"]):
        wrong.append("its bench UNGRADED")
    asked = sorted(n for n in {*runs[0].requests, *runs[1].requests} if _asked(whole, n) != _asked(broken, n))
    if asked:
        wrong.append(f"requests MOVED {asked}")
    lines = [walked_lines(ledger) for ledger in ledgers]
    if redrawn := sorted(
        f"r{n} {arm[:8]}" for n, arm in {*lines[0], *lines[1]} if lines[0].get((n, arm)) != lines[1].get((n, arm))
    ):
        wrong.append(f"arms filed walk lines otherwise {redrawn}")
    # Each answer is bought once, however the run was broken; what a press bought ahead, no arm of its twin's took.
    answers = [filed_answers(at) for at in (whole, broken)]
    if again := {k: n for k, n in answers[1].items() if n > max(answers[0][k], 1)}:
        wrong.append(f"{len(again)} cells bought again")
    if lost := taken(ledgers[0]) ^ taken(ledgers[1]):
        wrong.append(f"{len(lost)} cells taken by one run alone")
    ahead = answers[1].total() - answers[0].total()
    (bills, priced), (bills_again, priced_again) = (bought(ledger) for ledger in ledgers)
    if not (cells[1] - cells[0] == bills_again - bills == ahead) or priced != priced_again:
        wrong.append(
            f"{ahead} answers past its twin's, for {cells[1] - cells[0]} cells sent, {bills_again - bills} bills and "
            f"{priced_again - priced} priced keys more"
        )
    return wrong


def _asked(workspace: Path, name: str) -> str | None:
    """The request a leg filed as *name*, less every dollar it quotes; ``None`` where it sent none."""
    at = workspace / "requests" / name
    return re.sub(r"\$\d[\d.,]*", "$", at.read_text(encoding="utf-8")) if at.is_file() else None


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
            raced = record["round"] > 0 and PASSES[record["role"]].phase is None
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
