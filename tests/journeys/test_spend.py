"""What a run spends, off its records (its cycle's ledger, its account's charge book): a cap lowered
under its sends out, and a metered account whose sends report no cost."""

import re
from collections import defaultdict
from math import isclose
from pathlib import Path
from typing import Any, NamedTuple

from offline_run import (
    CAPPED,
    CAPPED_ROOM,
    CAPPED_ROOM_APART,
    GRADERS_CAPPED,
    GRADERS_CAPPED_REVERSED,
    UNPRICED,
    BehaviourTrace,
    _jsonl,
    data_root,
    leg_ledger,
)

from journeys.conftest import Legs
from journeys.leg_reads import stopped_at
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.phases import StopReason
from promptpotter.domain.spend_rollup import StopSpend
from promptpotter.infrastructure.store.wallet_store import CHARGES_FILE


class _Capped(NamedTuple):
    """A capped leg's book walked as its cap counts it: the cap, what it counted at the set-aside's last release,
    the dearest bill, each send's hold by key, the sends out at the last admission and as the cap moved (with what
    it counted then), at each send admitted after the cap moved what it counted then and the other sends' bounds out, and the
    stop: its reason, its round and whether it lay inside it."""

    cap: float
    counted: float
    dearest: float
    sends: dict[str, dict[str, Any]]
    last: list[str]
    owed: dict[tuple[str, str], float]
    under: list[str]
    then: float
    admitted: list[float]
    reason: str
    at: int
    inside: bool

    def said(self, who: str = "potter") -> str:
        holding = sum(self.sends[h]["bound"]["usd"] for h in self.under)
        last = self.sends[self.last[-1]]["resource"]
        return (
            f"{who}: a cap lowered to ${self.cap:.4f} as {len(self.under)} sends out held ${holding:.4f} over "
            f"${self.cap - self.then:.4f} of room, {self.reason} {'inside' if self.inside else 'after'} round "
            f"{self.at} as its search counted ${self.counted:.4f} with the bench's set-aside, "
            f"{self.counted - self.cap:+.4f} on the cap (its dearest bill ${self.dearest:.4f}); the {len(self.last)} "
            f"sends out at its last admission, the last a {last} send, counted "
            f"{', '.join(f'{p}/{k} ${usd:.4f}' for (p, k), usd in self.owed.items())}"
        )


def _capped(workspace: Path) -> _Capped:
    """A send counts its bill, or the bound it holds where nothing priced it; one its job closed unbilled, nothing."""
    ledger = leg_ledger(workspace)
    ended = [r for r in ledger if r.get("record_type") == "run_phase"][-1]
    reason = ended["state"].get("stop_reason")
    at, inside = stopped_at(ledger, StopReason.SPEND_BUDGET) if reason == StopReason.SPEND_BUDGET else (0, False)
    jobs: set[str] = set()
    sends: dict[str, dict[str, Any]] = {}
    counts: dict[str, float] = {}
    billed: list[float] = []  # what each bill states in dollars: one no price states, nothing
    aside: dict[str, float] = {}
    out: list[str] = []
    admitted: list[list[str]] = []  # the sends out once each admission is, in order
    moved: tuple[list[str], float] | None = None  # as the cap moved: the sends out, and what it counted
    past_move: list[float] = []  # each send admitted after the cap moved: what it counted then, the others' bounds out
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
                # What the cap counted with the set-aside, and the OTHER sends' bounds out: the door admits one send
                # while any room is left, so its own bound is left out.
                if moved is not None and aside:
                    held = sum(sends[h]["bound"]["usd"] for h in out[:-1])
                    past_move.append(sum(counts.values()) + sum(aside.values()) + held)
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
    last = admitted[searched - 1]
    owed: defaultdict[tuple[str, str], float] = defaultdict(float)
    for h in last:
        owed[sends[h]["key_source"], sends[h]["resource"]] += counts.get(h, 0.0)
    under, then = moved or ([], 0.0)
    cap = ended["spend"]["cap"]["usd"]
    return _Capped(cap, counted, max(billed), sends, last, owed, under, then, past_move, reason, at, inside)


def test_a_cap_lowered_under_calls_out_stops_past_it_by_at_most_its_last_admission(legs: Legs) -> None:
    """The search stops `spend_budget` inside a round once what settled, with the bench pass's
    set-aside, reaches the cap, short of it by less than its dearest bill, past it by at most what
    the sends out at its last admission count. No proof unless a stop on what a call
    out may cost could have tripped: the cap moved with two or more sends out, holding more than the
    room on what settled (`offline_run.py::capping`)."""
    run = _capped(legs("potter", CAPPED))
    assert run.reason == StopReason.SPEND_BUDGET, f"potter: a cap lowered under calls out ended {run.reason}"
    said, past = run.said(), run.counted - run.cap
    holding = sum(run.sends[h]["bound"]["usd"] for h in run.under)
    assert len(run.under) > 1 and holding > run.cap - run.then, (
        f"{said} -- NO stop on what a call out may cost could trip"
    )
    assert run.inside and -past < run.dearest and past <= sum(run.owed.values()) + 1e-9, f"{said} -- NOT AS CAPPED"


def test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run(legs: Legs) -> None:
    """A cap leaving a cell's hold of settled room under calls out (D1): a send refused on others' holds waits for
    their release, so the search stops `spend_budget` inside a round only with less than one hold of settled room
    left, past the cap by at most what its last admission's sends out count; no send is admitted past the cap on
    holds out; and its cells landing apart stop it on the same count. No proof unless it could trip: as the cap
    moved, two or more sends out held more than the settled room, that room at least one hold."""
    run, apart = _capped(legs("potter", CAPPED_ROOM)), _capped(legs("potter", CAPPED_ROOM_APART))
    hold = max(s["bound"]["usd"] for s in run.sends.values() if s["node"] == "backend_cell")
    said, room = run.said(), run.cap - run.then
    holding = sum(run.sends[h]["bound"]["usd"] for h in run.under)
    assert len(run.under) > 1 and holding > room >= hold, f"{said} -- NO send could be held out by holds out"
    assert run.counted - run.cap <= sum(run.owed.values()) + 1e-9, f"{said} -- NOT AS CAPPED"
    assert max(run.admitted, default=0.0) <= run.cap + 1e-9, f"{said} -- A SEND WAS ADMITTED PAST THE CAP ON HOLDS OUT"
    same = (apart.reason, apart.at) == (run.reason, run.at) and isclose(apart.counted, run.counted, abs_tol=1e-9)
    assert same, f"{said}; {apart.said('potter apart')} -- THE TWO LATENCIES STOPPED ON DIFFERENT COUNTS"
    stopped = run.reason == StopReason.SPEND_BUDGET and run.inside and run.cap - run.counted < hold
    assert stopped, f"{said} -- A SEND WAS REFUSED ON HOLDS OUT WITH ROOM SETTLED"


def test_who_is_refused_near_a_cap_is_never_the_order_replies_land_in(legs: Legs) -> None:
    """Two graders a row, the second asked on the first's reply, meet one cap with several rows out, their replies
    landing in two orders: the same calls are sent, or the replies chose which row the last money graded."""
    runs = [BehaviourTrace.read(legs("potter", leg)) for leg in (GRADERS_CAPPED, GRADERS_CAPPED_REVERSED)]
    apart = sorted(runs[0].requests.keys() ^ runs[1].requests.keys())
    assert {run.decisions["harness"]["stop_reason"] for run in runs} == {StopReason.SPEND_BUDGET}, "NO cap was met"
    assert not apart, f"potter: THE ORDER OF THE REPLIES CHOSE WHO WAS REFUSED, sent in one order alone: {apart}"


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
