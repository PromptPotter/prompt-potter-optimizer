"""What the rebase and the comparison legs read of their own live run (`offline_run.py::READ`)."""

from last_green import CONTROLLED
from offline_run import REBASED, leg_read

from journeys.conftest import Legs
from promptpotter.application.evidence.head_to_head import GuardState
from promptpotter.domain.phases import StopReason, stop_reason_outcome


def test_a_line_forking_at_every_l2_spends_one_budget_and_steers_l1(legs: Legs) -> None:
    """Potter's rebase: each fork ends on no failure, the line's forks spend one round budget
    between them, the line ends past its rebase, L2's steer and an arm a fork dropped reach an L1 send,
    none offers the lever the wire withholds, and a critique reads a traceless solver's reply."""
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
    read = leg_read(legs(CONTROLLED))
    assert not any(read["unwalked"].values()), read["unwalked"]
    assert all(read["elections"].values()) and not any(read["off_freeze"].values()), read
    assert read["forked"] == GuardState.UNCONTROLLED
