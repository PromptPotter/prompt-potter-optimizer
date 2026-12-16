"""What a run spends, off its records (its cycle's ledger, its account's charge book): a cap lowered
under its sends out, and a metered account whose sends report no cost."""

import re
from collections import defaultdict
from typing import Any

from offline_run import CAPPED, UNPRICED, _jsonl, data_root, leg_ledger

from journeys.conftest import Legs
from journeys.leg_reads import stopped_at
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.phases import StopReason
from promptpotter.domain.spend_rollup import StopSpend
from promptpotter.infrastructure.store.wallet_store import CHARGES_FILE


def test_a_cap_lowered_under_calls_out_stops_past_it_by_at_most_its_last_admission(legs: Legs) -> None:
    """The search stops `spend_budget` inside a round once what settled, with the bench pass's
    set-aside, reaches the cap, short of it by less than its dearest bill, past it by at most what
    the sends out at its last admission count. A send counts its bill, or the bound it holds where
    nothing priced it; one its job closed unbilled, nothing. No proof unless a stop on what a call
    out may cost could have tripped: the cap moved with two or more sends out, holding more than the
    room on what settled (`offline_run.py::capping`)."""
    workspace = legs("potter", CAPPED)
    ended = [r for r in leg_ledger(workspace) if r.get("record_type") == "run_phase"][-1]
    reason = ended["state"].get("stop_reason")
    assert reason == StopReason.SPEND_BUDGET, f"potter: a cap lowered under calls out ended {reason}"
    cap = ended["spend"]["cap"]["usd"]
    at, inside = stopped_at(workspace, StopReason.SPEND_BUDGET)
    jobs: set[str] = set()
    sends: dict[str, dict[str, Any]] = {}
    counts: dict[str, float] = {}
    billed: list[float] = []  # what each bill states in dollars: one no price states, nothing
    aside: dict[str, float] = {}
    out: list[str] = []
    admitted: list[list[str]] = []  # the sends out once each admission is, in order
    moved: tuple[list[str], float] = ([], 0.0)  # as the cap moved: the sends out, and what it counted
    stop: tuple[float, int] = (0.0, 0)  # at the set-aside's last release: what the cap counted, the admissions
    (book,) = (data_root(workspace) / PROJECTS_DIR).glob(f"*/{CHARGES_FILE}")
    for record in _jsonl(book):
        key = record["hold_id"]
        match record["record_type"]:
            case "hold" if record["resource"] is None and key in jobs:
                moved = (list(out), sum(counts.values()) + sum(aside.values()))
            case "hold" if record["resource"] is None:
                jobs.add(key)
            case "hold" if record["node"] is None:
                aside[key] = record["bound"]["usd"]
            case "hold":
                sends[key] = record
                out.append(key)
                admitted.append(list(out))
            case "bill" if key in sends:
                usd = record["price"]["usd"]
                counts[key] = sends[key]["bound"]["usd"] if usd is None else usd
                billed.append(0.0 if usd is None else usd)
                out.remove(key)
            case "release" if key in aside:
                stop = (sum(counts.values()) + aside.pop(key), len(admitted))
            case "release":
                out = [h for h in out if sends[h]["parent"] != key]
    counted, searched = stop
    dearest, last = max(billed), admitted[searched - 1]
    owed: defaultdict[tuple[str, str], float] = defaultdict(float)
    for h in last:
        owed[sends[h]["key_source"], sends[h]["resource"]] += counts.get(h, 0.0)
    under, then = moved
    holding = sum(sends[h]["bound"]["usd"] for h in under)
    past = counted - cap
    said = (
        f"potter: a cap lowered to ${cap:.4f} as {len(under)} sends out held ${holding:.4f} over "
        f"${cap - then:.4f} of room, {reason} {'inside' if inside else 'after'} round {at} as its search "
        f"counted ${counted:.4f} with the bench's set-aside, {past:+.4f} on the cap (its dearest bill "
        f"${dearest:.4f}); the {len(last)} sends out at its last admission, the last a "
        f"{sends[last[-1]]['resource']} send, counted {', '.join(f'{p}/{k} ${usd:.4f}' for (p, k), usd in owed.items())}"
    )
    assert len(under) > 1 and holding > cap - then, f"{said} -- NO stop on what a call out may cost could trip"
    assert inside and -past < dearest and past <= sum(owed.values()) + 1e-9, f"{said} -- NOT AS CAPPED"


def test_a_metered_accounts_sends_are_priced_off_their_hosts_listed_row_never_billed(legs: Legs) -> None:
    """Its OpenRouter sends report no cost, so each is priced at the row of the host that served it
    on the route's listing, labelled so (`CallPrice.priced_by`), never billed: none stays held at its
    bound, its stop counts nothing unreported and bills plain, never `≥`, and its readout names no
    unreported sum. Its dashboard's bill is `served_leg.py::round_bills_as_filed`'s."""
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
    unreported, bill = stop.cycle.unreported.usd_amount, stop.metered.bill
    (readout,) = data_root(workspace).glob(f"{PROJECTS_DIR}/*/campaigns/*/cycles/*/readout.log")
    said = re.search(r"\$[\d.]+ unreported", readout.read_text("utf-8")) is not None
    reading = (
        f"potter: a metered account, {len(listed)} of {len(routed)} OpenRouter sends that reported no cost "
        f"priced ${sum(listed):.4f} off their host's listed row, its stop counting ${unreported:.4f} "
        f"unreported and billing {bill}, its readout {'NAMING' if said else 'naming no'} unreported sum"
    )
    assert routed and len(listed) == len(routed), f"{reading} -- NOT PRICED OFF THE LISTING"
    assert not unreported and not bill.startswith("≥") and not said, f"{reading} -- NOT PRICED OFF THE LISTING"
