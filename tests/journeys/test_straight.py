"""What a run decides with no operator in it: replicating its origin, and what the gate, the rebase
and the comparison legs read of their own live run (`offline_run.py::READ`)."""

from last_green import CONTROLLED_KIND
from offline_run import CLI_HOST, DIVERGED, GATED, REBASED, REPLICATED, REPLICATES, leg_ledger, leg_read

from journeys.conftest import Legs
from promptpotter.application.evidence.head_to_head import GuardState
from promptpotter.domain.phases import StopReason, stop_reason_outcome


def test_a_replicated_origin_files_one_noise_band_over_its_recorded_rows(legs: Legs) -> None:
    """Round 0 re-scores the origin `REPLICATES` times: one band, over exactly the rows round 0
    recorded, each re-scored by every replicate, beside the recorded level of those rows."""
    ledger = leg_ledger(legs(CLI_HOST, REPLICATED))
    bands = [r for r in ledger if r.get("record_type") == "pass_graded" and r["verification"]["kind"] == "noise_floor"]
    origin = bands[0]["verification"]["arm"]["key"] if bands else None
    recorded = {
        r["result"]["sample_key"]
        for r in ledger
        if r.get("record_type") == "sample_scored"
        and r.get("round") == 0
        and r.get("role") == "origin"
        and r.get("individual_id") == origin
    }
    said = f"{CLI_HOST}: a replicated origin filed {len(bands)} noise bands over {len(recorded)} recorded rows"
    assert len(bands) == 1 and recorded, said
    (band,) = bands
    rows, reading = band["verification"]["sample_keys"], band["reading"] or {}
    assert sorted(rows) == sorted(recorded), said
    assert len(band["verification"]["cells"]) == REPLICATES * len(rows), f"{said}, NOT each replicate re-scoring them"
    assert len(reading.get("raw", ())) == REPLICATES, f"{said}, {REPLICATES} replicates NOT each read"
    assert (reading.get("recorded") or {}).get("n") == len(rows), f"{said}, NOT beside their recorded level"


def test_a_refused_origin_halts_at_the_gate_and_its_resume_sends_each_cell_once(legs: Legs) -> None:
    """An origin the backend refused whole halts at the gate, twice. Resumed still refused, the
    resume is the operator's override, banked once, no cell of round 0 sent past its attempts;
    resumed once it answers, the origin passes on health, each lost cell re-sent once, on no fork."""
    read = leg_read(legs(CLI_HOST, GATED))
    override, fixed = read["still_refused"], read["answering"]
    for said in (override, fixed):
        assert said["halted"] == {"end": StopReason.ORIGIN_GATE, "passes": []}, said
        assert said["resumed"]["end"] != StopReason.ORIGIN_GATE, said
    assert override["resumed"]["passes"] == ["resume"] and not override["sent_past_attempts"], override
    assert fixed["resumed"]["passes"] == [] and fixed["lost"], fixed
    assert fixed["resent"] == fixed["resent_once"] and fixed["lost_resent"] == fixed["lost"], fixed
    assert (fixed["forked"], fixed["cycles"], fixed["exit_code"]) == (False, 1, 0), fixed
    assert (legs(CLI_HOST, DIVERGED) / "run.log").is_file()


def test_a_line_forking_at_every_l2_spends_one_budget_and_steers_l1(legs: Legs) -> None:
    """Potter's rebase: each fork ends on no failure, the line's forks spend one round budget
    between them, the line ends past its rebase, L2's steer and an arm a fork dropped each reach an
    L1 send, none offers the lever the node's wire withholds, and a critique reads the reply of a
    solver filing no trace."""
    read = leg_read(legs("potter", REBASED))
    assert read["fork_ends"] and None not in read["fork_ends"], read["fork_ends"]
    assert not any(stop_reason_outcome(StopReason(end)).exit_code for end in read["fork_ends"]), read["fork_ends"]
    assert read["rounds_spent"] <= read["rounds"], (read["rounds_spent"], read["rounds"])
    assert read["line_end"] not in (None, StopReason.REBASED)
    assert read["steered"] and read["shown_dropped"] and read["shown_reply"] and not read["offered_rename"], read


def test_a_root_remembers_only_what_it_walked_reads_its_freeze_and_leaves_once_acted_on(legs: Legs) -> None:
    """Each root's memory reads no answer it did not walk, each of its elections reads its
    campaign's ruler freeze plus its own lines, and a fork of a root takes it out of the
    comparison (decisions.md § 0009)."""
    read = leg_read(legs(CONTROLLED_KIND, kind=CONTROLLED_KIND))
    assert not any(read["unwalked"].values()), read["unwalked"]
    assert all(read["elections"].values()) and not any(read["off_freeze"].values()), read
    assert read["forked"] == GuardState.UNCONTROLLED
