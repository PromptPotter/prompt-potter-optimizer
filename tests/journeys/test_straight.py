"""What a run decides with no operator in it: each straight run, on a second seed, in an A/A world,
grading every adoption, replicating its origin, and what the gate, the rebase, the L4 and the
head-to-head legs read of their own live run (`offline_run.py::READ`)."""

from math import isclose
from statistics import fmean

from last_green import CONTROLLED_KIND
from leg_store import L4_PIN
from offline_run import (
    CLI_HOST,
    DIVERGED,
    EVEN,
    EVERY,
    GATED,
    L4,
    LOCKS_IN,
    POBB_RACES,
    REBASED,
    REPLICATED,
    REPLICATES,
    SEEDED,
    WARM,
    BehaviourTrace,
    leg_ledger,
    leg_read,
)

from journeys.conftest import Legs
from journeys.leg_reads import graded_line, settled_arms, straight_otherwise
from promptpotter.application.evidence.head_to_head import GuardState
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.optimizers.race import PoBBKnobs
from promptpotter.domain.phases import StopReason, stop_reason_outcome
from promptpotter.infrastructure.store.root import Root


def test_each_straight_run_grades_its_bench(legs: Legs) -> None:
    wrong = [said for name in legs.names() if (said := straight_otherwise(name, legs(name)))]
    assert not wrong, "\n".join(wrong)


def test_a_locking_race_grades_its_bench_on_a_second_seed_and_settles_an_arm_on_one_of_its_draws(legs: Legs) -> None:
    wrong = [said for name in LOCKS_IN if (said := straight_otherwise(name, legs(name, SEEDED), leg=SEEDED))]
    assert not wrong, "\n".join(wrong)
    # CAPO's first draw cuts a tied arm on its length penalty at block 1 (the exact sign test on a constant
    # difference), which leaves one racer too many to settle; its second draw settles four.
    for name in LOCKS_IN:
        assert settled_arms(legs(name)) + settled_arms(legs(name, SEEDED)), (
            f"{name}'s race settled no arm on either draw"
        )


def test_an_a_a_race_races_an_arm_past_the_origin(legs: Legs) -> None:
    """Its cut rate against ε is a reading that decides nothing: ε bounds a posterior at each look,
    never the rate over a walk's looks. A leg that raced no arm fails."""
    for name in POBB_RACES:
        epsilon = select_optimizer(bench_choice(name), Root.from_env()).knobs_of("pobb", PoBBKnobs).epsilon
        raced = [
            arm for r in BehaviourTrace.read(legs(name, EVEN)).decisions["rounds"][1:] for arm in r["arms"].values()
        ]
        assert raced, f"{name} {EVEN}: no arm raced past the origin"
        cut = sum(arm["eliminated"] is not None for arm in raced)
        print(f"{name} {EVEN}: an A/A race cut {cut} of {len(raced)} arms, against ε {epsilon}")


def test_every_adoption_grades_one_pass_per_adoption_of_the_warm_line(legs: Legs) -> None:
    """Under `every_adoption` one pass, of one width, per adoption of the line, the origin's
    included, on the line `warm/` adopted, where `at_end` grades the origin and the final selection."""
    wrong = []
    for name in legs.names():
        (line, graded), (warm_line, warm_graded) = graded_line(legs(name, EVERY)), graded_line(legs(name, WARM))
        once = set(graded) == set(line) and len(set(graded.values())) == 1
        held = line == warm_line and set(warm_graded) == {line[0], line[-1]}
        if not (once and held):
            wrong.append(
                f"{name}: every adoption graded, {len(line)} adoptions, {len(graded)} passes of "
                f"{sorted(set(graded.values()))} cells{'' if once else ' (NOT one per adoption)'}, at_end "
                f"{len(warm_graded)}{'' if held else ' (NOT the origin and the final selection)'}"
            )
    assert not wrong, "\n".join(wrong)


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
    between them, the line ends past its rebase, L2's steer reaches an L1 send and none offers the
    lever the node's wire withholds."""
    read = leg_read(legs("potter", REBASED))
    assert read["fork_ends"] and None not in read["fork_ends"], read["fork_ends"]
    assert not any(stop_reason_outcome(StopReason(end)).exit_code for end in read["fork_ends"]), read["fork_ends"]
    assert read["rounds_spent"] <= read["rounds"], (read["rounds_spent"], read["rounds"])
    assert read["line_end"] not in (None, StopReason.REBASED)
    assert read["steered"] and not read["offered_rename"], (read["steered"], read["offered_rename"])


def test_every_door_reads_a_promotions_hold_or_the_caveat_withholding_it(legs: Legs) -> None:
    """The embedded and MCP doors serve one hold per round; a promotion serving no hold serves the
    caveat that withholds it, and the readout names each."""
    holds = leg_read(legs("potter", REBASED))["holds"]
    assert holds["embedded"] == holds["mcp"]
    assert holds["promoted"] and None not in holds["withheld"], holds
    assert holds["promoted"] == len(holds["held_up"]) + len(holds["withheld"]), holds
    assert all(holds["held_up"].values()) and all(named for one in holds["withheld"] for named in one.values()), holds


def test_the_spread_reads_no_sample_only_c0_measured_as_missed_by_the_selection(legs: Legs) -> None:
    """At each election past a pick the spread reads the headline's cells, never every candidate's."""
    spread = leg_read(legs("potter", REBASED))["spread"]
    assert sum(len(at["only_c0"]) for at in spread), "no election read a sample only C0 measured"
    assert not [at for at in spread if at["missed"]], spread


def test_one_429_holds_the_inner_campaign_that_heard_it_and_eases(legs: Legs) -> None:
    """An L4's one throttled call is heard on its sender's own ledger as one hold, eased, and on no
    other campaign's."""
    for at in (legs("potter", f"{L4}-{L4_PIN}"), legs("potter", L4, kind="walk")):
        read = leg_read(at)
        (sender,) = read["throttled"]
        heard = {who: records for who, records in read["heard"].items() if records}
        assert heard == {sender: ["provider_hold", "provider_eased"]}, f"{at}: {heard}"


def test_the_arms_alone_read_one_controlled_family_read_as_a_campaign_or_its_cycle(legs: Legs) -> None:
    """The head-to-head's arms alone read controlled, each pair of treatments one contrast, the
    older arm `a`, corrected as one family (Holm over its size, BH never harder), whether an arm is
    read as its campaign or its cycle beside it."""
    read = leg_read(legs(CONTROLLED_KIND, kind=CONTROLLED_KIND))
    table = read["arms_alone"]
    assert table["verdict"] is True and {r["guard"]["state"] for r in table["rows"]} == {GuardState.CONTROLLED}
    names = [r["optimizer"] for r in table["rows"]]
    contrasts = table["contrasts"]
    pairs = [(c["a"]["optimizer"], c["b"]["optimizer"]) for c in contrasts]
    assert pairs == [(a, b) for i, a in enumerate(names) for b in names[i + 1 :]], pairs
    for contrast in contrasts:
        lift = contrast["lift"]
        assert (lift["family"]["id"], lift["family"]["n_tests"]) == ("h2h", len(pairs)), lift["family"]
        assert isclose(lift["estimate"]["value"], fmean(contrast["differences"].values()))
        assert contrast["q_value"] <= lift["family"]["p_adjusted"], "BH gated harder than Holm"
    first = min((c["lift"] for c in contrasts), key=lambda lift: lift["p_value"])
    assert isclose(first["family"]["p_adjusted"], min(1.0, len(pairs) * first["p_value"]))
    assert read["beside_its_cycle"] == [contrasts, contrasts]


def test_an_arm_remembers_only_what_it_walked_reads_its_freeze_and_leaves_once_acted_on(legs: Legs) -> None:
    """Each arm's memory reads no answer it did not walk, each of its elections reads its
    head-to-head's ruler freeze plus its own lines, and a fork of an arm takes its campaign out of
    the comparison (decisions.md § 0009)."""
    read = leg_read(legs(CONTROLLED_KIND, kind=CONTROLLED_KIND))
    assert not any(read["unwalked"].values()), read["unwalked"]
    assert all(read["elections"].values()) and not any(read["off_freeze"].values()), read
    assert read["forked"] == GuardState.UNCONTROLLED
