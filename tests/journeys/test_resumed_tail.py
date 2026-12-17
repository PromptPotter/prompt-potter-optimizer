"""The events read resumed on a cursor (`application/read_params.py::CycleEventsParams`, its frames
`application/cycle_reads.py::cycle_event_frames`), read off the leg that asked it (`offline_run.py::run_resumed_tail`)
against its ledger read raw: a resume is the lines past its cursor, and a cursor of another landing a snapshot."""

from typing import Any

from offline_run import RESUMED_TAIL, leg_ledger, leg_read

from journeys.conftest import Legs

SNAPSHOT = "stream_snapshot"


def _frames(filed: dict[str, Any], name: str, wrong: list[str]) -> list[dict[str, Any]] | None:
    """The ask's frames, or None with its one line: its other clauses are skipped."""
    if "refused" in filed:
        wrong.append(f"{name}: refused ({filed['refused'].splitlines()[0]})")
        return None
    frames: list[dict[str, Any]] = filed["frames"]
    return frames


def test_a_resume_is_the_lines_past_its_cursor(legs: Legs) -> None:
    """A resumed chat that skips a frame keeps a stale activity no later frame corrects: asked with no cursor the read
    answers one snapshot at the head, resumed on a cursor of its landing exactly the record frames past it."""
    leg = legs("potter", RESUMED_TAIL)
    read, kinds, wrong = leg_read(leg), [line["record_type"] for line in leg_ledger(leg)], list[str]()
    head = len(kinds) - 1
    if read["ledger_lines"] != len(kinds) or len(kinds) < 20 or not read["resumes"]:
        wrong.append(f"held vacuously: {len(kinds)} ledger lines, {read['ledger_lines']} asked over")
    if (opened := _frames(read["opened"], "no cursor", wrong)) is not None:
        snap = opened[0] if opened else {}
        if (snap.get("kind"), snap.get("sequence")) != (SNAPSHOT, head) or not isinstance(snap.get("landing"), str):
            first = {k: snap.get(k) for k in ("kind", "sequence", "landing")}
            wrong.append(f"no cursor: first frame {first}, not a {SNAPSHOT} at the head {head} naming its landing")
    for filed in read["resumes"]:
        since = filed["asked"]["since"]
        if (frames := _frames(filed, f"since {since}", wrong)) is None:
            continue
        served = [f["sequence"] for f in frames]
        if any(f["kind"] == SNAPSHOT for f in frames):
            wrong.append(f"since {since}: answered a {SNAPSHOT} on a cursor of its own landing")
        elif served != list(range(since + 1, head + 1)):
            wrong.append(f"since {since}: served lines {served}, the lines past it are {since + 1}..{head}")
        records = [(f["sequence"], f["kind"]) for f in frames if f["kind"] != SNAPSHOT]
        if off := [(at, kind) for at, kind in records if at >= len(kinds) or kinds[at] != kind]:
            wrong.append(f"since {since}: frames {off} name a kind other than their line's record_type")
    if "refused" not in (unlanded := read["unlanded"]) or not unlanded["refused"].startswith("ValidationError"):
        answered = [(f["sequence"], f["kind"]) for f in unlanded.get("frames", [])]
        wrong.append(f"since {unlanded['asked']['since']} with no landing: answered {answered}, not refused as input")
    assert not wrong, "\n".join(wrong)


def test_a_cursor_of_another_landing_is_answered_a_snapshot(legs: Legs) -> None:
    """A cursor counted under another landing names lines of another ledger: the read answers a snapshot at the head
    first, and no record frame before it."""
    leg = legs("potter", RESUMED_TAIL)
    read, wrong = leg_read(leg), list[str]()
    head = len(leg_ledger(leg)) - 1
    filed = read["other_landing"]
    if (frames := _frames(filed, f"since {filed['asked']['since']} of another landing", wrong)) is not None:
        snaps = [i for i, f in enumerate(frames) if f["kind"] == SNAPSHOT]
        if before := [f["sequence"] for f in frames[: (snaps or [len(frames)])[0]]]:
            wrong.append(f"another landing: record frames {before} served before any {SNAPSHOT}")
        elif (stamped := frames[0]["sequence"] if frames else None) != head:
            wrong.append(f"another landing: the {SNAPSHOT} is stamped {stamped}, the head is {head}")
    assert not wrong, "\n".join(wrong)
