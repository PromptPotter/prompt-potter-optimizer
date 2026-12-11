"""An operator inside a run: a press, a pause inside a walk or a bench pass and its resume, a skip,
arrival order and crossover resumed, each held to the twin it ran beside."""

import json
from collections import defaultdict
from typing import Any

from offline_run import (
    ARRIVED,
    BENCH_REFUSED,
    BENCHED,
    CROSSED,
    PRESS,
    PRESSED,
    PRESSED_RESUMED,
    RESUMED,
    SKIP_AT,
    SKIPPED,
    STEPPED,
    WARM,
    BehaviourTrace,
    leg_ledger,
    leg_ledger_path,
    leg_read,
)

from journeys.conftest import Legs
from journeys.leg_reads import (
    PAUSE_AFTER,
    PressBill,
    bought,
    decided,
    recombined,
    resumed_otherwise,
    rows_read,
    stopped_at,
    the_record,
    uneven_rounds,
)
from promptpotter.application.maintenance.landing import complete_registries
from promptpotter.domain.cycle_state import STANDING_ROUNDS
from promptpotter.domain.phases import StopReason
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import read_line


def test_a_warm_leg_chooses_no_row_on_a_cold_ruler_past_round_one(legs: Legs) -> None:
    """Past round 1 (round 0 is the origin's) a ruler stands, so a race choosing rows by it never reads cold."""
    for name in legs.names():
        rows = {leg: rows_read(legs(name, leg)) for leg in (WARM, PRESSED, RESUMED, PRESSED_RESUMED)}
        cold = [leg for leg, read in rows.items() if "cold" in read[2:]]
        assert not cold, f"{name}: a warm leg chose its rows on a cold ruler past round 1: {cold} {rows}"


def test_a_press_moves_the_bill_never_the_record_or_a_request(legs: Legs) -> None:
    """The press reached the walk, a cut wasted at most the press, the ledger's and the dashboard's
    discards are one count; an optimizer request reading a cell the press bought past a close read
    the running campaign's banked spend as its memory."""
    for name in legs.names():
        warm, pressed = legs(name, WARM), legs(name, PRESSED)
        bill = PressBill.read(pressed)
        sent = {leg: BehaviourTrace.read(at) for leg, at in ((WARM, warm), (PRESSED, pressed))}
        cells = [sent[leg].decisions["harness"]["backend_cells"] for leg in (WARM, PRESSED)]
        said = f"{name}: pressed {PRESS.cells} cells x {PRESS.abreast} on a warm ruler, backend cells {cells}"
        assert the_record(pressed) == the_record(warm), f"{said}, record MOVED"
        assert bill.depth == PRESS.cells and bill.most_wasted <= PRESS.cells, (
            f"{said}, at depth {bill.depth} a walk wasted at most {bill.most_wasted} (NOT the press it was handed)"
        )
        assert bill.discarded == bill.served, f"{said}, {bill.discarded} discarded (dashboard {bill.served})"
        asked = sorted(n for n, h in sent[PRESSED].requests.items() if sent[WARM].requests.get(n) != h)
        assert not asked, f"{said}, requests MOVED {asked}"


def test_a_walk_paused_and_resumed_decides_what_its_twin_did(legs: Legs) -> None:
    """`resumed/` against `warm/` and `pressed-resumed/` against `pressed/`, each paused inside a
    round past the boundary, whose walk banked (`leg_reads.py::resumed_otherwise`)."""
    wrong = [
        said
        for name in legs.names()
        for twin, leg in ((WARM, RESUMED), (PRESSED, PRESSED_RESUMED))
        if (said := resumed_otherwise(name, legs(name), twin, leg, PAUSE_AFTER))
    ]
    assert not wrong, "\n".join(wrong)


def test_a_cell_landed_inside_a_pause_is_banked_and_the_resume_decides_what_its_twin_did(legs: Legs) -> None:
    """`stepped/`: the world answered one cell between the pause's record and its ack
    (`offline_world.py::_acted`), on every run; the walk banked it, and the resume decided what
    `warm/` did."""
    home = legs("potter")
    landed = leg_read(home / STEPPED)["stepped"]
    assert landed and all(landed), landed
    assert (said := resumed_otherwise("potter", home, WARM, STEPPED, PAUSE_AFTER)) is None, said


def test_a_skip_stands_at_its_depth_and_its_resumed_twin_replays_it_there(legs: Legs) -> None:
    """A replay recording no depth leaves the next resume skipping at zero."""
    complete_registries()
    for name in legs.names():
        pair = (legs(name, SKIPPED), legs(name, f"{SKIPPED}-{RESUMED}"))
        skips = [
            read_line(CycleLayout.of_ledger(leg_ledger_path(leg)).cycle_dir, STANDING_ROUNDS).skipped for leg in pair
        ]
        cells = [(BehaviourTrace.read(leg).decisions["harness"]["backend_cells"], *bought(leg)) for leg in pair]
        at, inside = stopped_at(pair[1], StopReason.PAUSED)
        assert list(skips[0].values()) == [SKIP_AT], (
            f"{name}: a skip stands at {list(skips[0].values())} cells, NOT {SKIP_AT}"
        )
        assert inside, f"{name}: its twin paused after round {at}, NOT inside it"
        same = decided(pair[0], after=0) == decided(pair[1], after=0)
        assert skips[0] == skips[1] and cells[0] == cells[1] and same, (
            f"{name}: skip, decisions and cells MOVED ({skips[1]}, {cells[0]} -> {cells[1]})"
        )


def test_a_pause_inside_a_bench_pass_banks_what_it_walked_and_the_resume_replays_it(legs: Legs) -> None:
    """Potter's warm run paused inside its end pass: the pass banks pending, stopped by the pause,
    and the resumed pass replays each banked cell and reads the bench `warm/` read; an arm by its
    label, never by the id first appearance on the ledger names."""
    paused_leg = legs("potter", BENCHED)
    passes = [
        (r["state"], r["verification"])
        for r in leg_ledger(paused_leg)
        if r.get("record_type") == "pass_graded" and r["verification"]["kind"] == "bench"
    ]
    paused: dict[str, Any] = next((v for state, v in passes if state == "pending"), {})
    width = max((len(v["cells"]) for _, v in passes), default=0)
    banked = {c[0] for c in paused.get("cells", ())}
    stopped = (paused.get("stop") or {}).get("cause") == StopReason.PAUSED and 0 < len(banked) < width
    assert stopped, f"potter: a pause inside a bench pass banked {len(banked)} of {width} cells NOT as stopped by it"
    replayed = any(
        state == "read" and v["arm"] == paused["arm"] and banked <= {c[0] for c in v["cells"] if c[2]}
        for state, v in passes
    )
    assert replayed, f"potter: the resume bought {len(banked)} banked bench cells AGAIN"
    bench = [decided(at, after=0)["run"]["bench"] for at in (paused_leg, legs("potter", WARM))]
    assert bench[0] == bench[1], "potter: a pause inside a bench pass MOVED its bench from warm/"


def test_a_refusal_inside_a_resumed_bench_pass_holds_every_cell_its_paused_pass_banked(legs: Legs) -> None:
    """The stopped pass banks every cell the paused one held, and names what stopped it (bl3.B4)."""
    stops = [
        (v["arm"], (v["stop"] or {}).get("cause"), {c[0] for c in v["cells"]})
        for r in leg_ledger(legs("potter", BENCH_REFUSED))
        if r.get("record_type") == "pass_graded" and (v := r["verification"])["kind"] == "bench"
    ]
    arm, _, banked = next((s for s in stops if s[1] == StopReason.PAUSED), (None, None, set()))
    refused = [s for s in stops if s[0] == arm and s[1] not in {None, StopReason.PAUSED}]
    said = f"potter: a refusal inside a resumed bench pass stopped it on {refused[-1][1] if refused else 'NOTHING'}"
    assert banked and refused, said
    assert banked <= refused[-1][2], f"{said}, NOT holding every cell its paused pass banked"


def test_arrival_order_resumes_reading_first_every_row_the_run_filed(legs: Legs) -> None:
    """Potter's rolling race read in arrival order, paused inside a walk: before the pause some walk
    took a row ahead of one it sent earlier, a cut landed with calls out, and the resumed round reads
    first every row the run filed, in that order (`turns.py::_ScoringPhase.filed_reads`). Its record
    is never held to the unpaused run's: the pause cuts the walk where it was pressed."""
    workspace = legs("potter", ARRIVED)
    at, inside = stopped_at(workspace, StopReason.PAUSED)
    sent: defaultdict[tuple[Any, ...], list[int]] = defaultdict(list)
    took: defaultdict[tuple[Any, ...], list[int]] = defaultdict(list)
    filed: list[tuple[str, int]] = []
    reread: list[tuple[str, int]] | None = None
    for record in leg_ledger(workspace):
        match record.get("record_type"):
            case "run_phase" if record["state"].get("stop_reason") == StopReason.PAUSED:
                reread = []
            case "sample_started" if reread is None and record.get("round"):
                sent[record["round"], record["individual_id"]].append(record["position"])
            case "sample_scored" if record.get("round") == at and record.get("role") != "bench":
                (filed if reread is None else reread).append((record["individual_id"], record["position"]))
            case "sample_scored" if reread is None and record.get("round"):
                took[record["round"], record["individual_id"]].append(record["position"])
    for one, position in filed:
        took[at, one].append(position)
    out_of_order = sum([p for p in sent[w] if p in took[w]] != took[w] for w in took)
    # A rolling race decides on each row returned, so a cut with calls out never waited for them.
    cut_early = PressBill.read(workspace).discarded
    said = (
        f"potter: arrival order, {out_of_order} walks read out of launch order, {cut_early} cells out at a cut, "
        f"paused {'inside' if inside else 'after'} round {at} with {len(filed)} reads filed"
    )
    assert inside and at > PAUSE_AFTER, f"{said}, NOT where its leg pauses"
    assert out_of_order > 0 and cut_early > 0, said
    assert reread is not None and reread[: len(filed)] == filed, f"{said}, the resume read them OTHERWISE"


def test_crossover_recombines_at_every_host_and_its_resume_decides_what_it_did(legs: Legs) -> None:
    """Two-parent arms by each host; paused and resumed, the same decisions (a move of the bill alone
    is spend, and a stopped pass the resume sends again files again: each counts once); the origin's
    charged errors stand in the bar its first election read; hosted by L2 on a warm ruler, some round
    walks unevenly, the one shape where a number read off another arm's walk differs from its own."""
    straight, paused, by_l2 = (legs("potter", leg) for leg in (CROSSED, f"{CROSSED}-{RESUMED}", f"{CROSSED}-l2"))
    hosted = {
        "locus_crossover": recombined(straight, "locus_crossover"),
        "l1_generate": recombined(straight, "l1_generate"),
        "l2_context": recombined(by_l2, "l2_context"),
    }
    assert all(hosted.values()), f"potter: crossover on, two-parent arms recombined by host {hosted}"
    twins = [decided(at, after=PAUSE_AFTER) for at in (straight, paused)]
    cells = [twin.pop("harness")["backend_cells"] for twin in twins]
    for twin in twins:
        passes = twin["ledger"]["passes_graded"]
        for graded in passes:
            del graded["reserve_tokens"], graded["reserve_usd"]
        twin["ledger"]["passes_graded"] = sorted({json.dumps(g, sort_keys=True) for g in passes})
    assert twins[0] == twins[1], (
        f"potter: crossover paused after round {PAUSE_AFTER} and resumed, decisions MOVED (backend cells {cells[0]} -> {cells[1]})"
    )
    charged = sum(
        r["record_type"] == "arm" and r["round"] == 0 and '"PIPELINE"' in json.dumps(r) for r in leg_ledger(straight)
    )
    assert charged > 0, "potter: crossover's origin charged no pipeline error"
    assert uneven_rounds(by_l2), "potter: crossover hosted by L2, no round walked unevenly"
