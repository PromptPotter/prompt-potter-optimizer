"""What a run spends, off its records (its cycle's ledger, its account's charge book): a cap lowered
under its sends out, and a metered account whose sends report no cost."""

import re
from pathlib import Path
from typing import NamedTuple

from offline_run import CAPPED, UNPRICED, _jsonl, data_root, leg_ledger

from journeys.conftest import Legs
from journeys.leg_reads import stopped_at
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.phases import StopReason
from promptpotter.domain.spend_rows import StopSpend
from promptpotter.infrastructure.store.wallet_store import CHARGES_FILE


class _Capped(NamedTuple):
    """A capped leg's book walked as its cap counts it: the cap, the most it took once lowered (what settled, what is set
    aside and each send out at its hold), what it had counted at the set-aside's last release, the dearest hold, how many
    sends were out as the cap moved, and the stop: its reason, its round and whether it lay inside it."""

    cap: float
    most: float
    counted: float
    dearest: float
    under: int
    reason: str
    at: int
    inside: bool


def _capped(workspace: Path) -> _Capped:
    """A send counts its hold while it is out, then its bill, or that hold where nothing priced it."""
    ledger = leg_ledger(workspace)
    ended = [r for r in ledger if r.get("record_type") == "run_phase"][-1]
    reason = ended["state"].get("stop_reason")
    at, inside = stopped_at(ledger, StopReason.SPEND_BUDGET) if reason == StopReason.SPEND_BUDGET else (0, False)
    jobs: set[str] = set()
    holds: dict[str, float] = {}
    counts: dict[str, float] = {}  # each send as it counts now
    aside: dict[str, float] = {}
    out: set[str] = set()
    under, most, counted = 0, 0.0, 0.0
    (book,) = (data_root(workspace) / PROJECTS_DIR).glob(f"*/{CHARGES_FILE}")
    for record in _jsonl(book):
        key = record["hold_id"]
        match record["record_type"]:
            case "hold" if record["resource"] is None and key in jobs:
                under = len(out)
            case "hold" if record["resource"] is None:
                jobs.add(key)
            case "hold" if record["node"] is None:
                aside[key] = record["bound"]["usd"]
            case "hold":
                holds[key] = counts[key] = record["bound"]["usd"]
                out.add(key)
                if under:
                    most = max(most, sum(counts.values()) + sum(aside.values()))
            case "bill" if key in holds:
                if (usd := record["price"]["usd"]) is not None:
                    counts[key] = usd
                out.discard(key)
            case "release" if key in aside:
                counted = sum(counts.values()) + aside.pop(key)
    return _Capped(ended["spend"]["cap"]["usd"], most, counted, max(holds.values()), under, reason, at, inside)


def test_a_cap_lowered_under_calls_out_is_never_passed(legs: Legs) -> None:
    """The search stops `spend_budget` inside a round, short of the lowered cap by less than one call may cost, and no
    send went out past it. No proof unless the cap moved with two or more sends out (`offline_run.py::capping`)."""
    run = _capped(legs("potter", CAPPED))
    assert run.reason == StopReason.SPEND_BUDGET and run.under > 1, f"potter: NOT CAPPED UNDER CALLS OUT, {run}"
    assert run.inside and run.most <= run.cap + 1e-9, f"potter: PAST ITS CAP, {run}"
    assert 0 <= run.cap - run.counted + 1e-9 < run.dearest, f"potter: STOPPED WITH ROOM FOR A CALL, {run}"


def test_a_metered_accounts_sends_are_priced_off_their_hosts_listed_row_never_billed(legs: Legs) -> None:
    """Its OpenRouter sends report no cost, so each is priced at the row of the host that served it
    on the route's listing, labelled so (`CallPrice.priced_by`), never billed: none stays held at its
    bound, its stop counts nothing unreported, and its readout names no unreported sum. Its bill, plain and
    never `≥`, is its dashboard's: `served_leg.py::round_bills_as_filed` reads it on this leg."""
    workspace = legs("potter", UNPRICED)
    ended = [r for r in leg_ledger(workspace) if r.get("record_type") == "run_phase"][-1]
    stop = StopSpend.model_validate(ended["spend"])
    (book,) = (data_root(workspace) / PROJECTS_DIR).glob(f"*/{CHARGES_FILE}")
    # Its backend's cells report their cost, OpenRouter's sends none.
    routed = [
        price
        for record in _jsonl(book)
        if record["record_type"] == "bill"
        and (price := record["price"])["provider"] == "openrouter"
        and price["read"] != "reported"
    ]
    listed = [
        price["usd"]
        for price in routed
        if price["read"] == "rate_priced" and str(price["priced_by"]).endswith("on OpenRouter's listing")
    ]
    unreported = stop.cycle.unreported.usd_amount
    (readout,) = data_root(workspace).glob(f"{PROJECTS_DIR}/*/campaigns/*/cycles/*/readout.log")
    said = re.search(r"\$[\d.]+ unreported", readout.read_text("utf-8")) is not None
    reading = (
        f"potter: a metered account, {len(listed)} of {len(routed)} OpenRouter sends that reported no cost "
        f"priced ${sum(listed):.4f} off their host's listed row, its stop counting ${unreported:.4f} "
        f"unreported, its readout {'NAMING' if said else 'naming no'} unreported sum"
    )
    assert routed and len(listed) == len(routed), f"{reading} -- NOT PRICED OFF THE LISTING"
    assert not unreported and not said, f"{reading} -- NOT PRICED OFF THE LISTING"
