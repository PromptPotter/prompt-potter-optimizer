"""What a run decides with no operator in it: each straight run, on a second seed, in an A/A world,
grading every adoption, replicating its origin, and the legs whose own run judged them."""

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
)

from journeys.conftest import Legs
from journeys.leg_reads import graded_line, settled_arms, straight_otherwise
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.optimizers.race import PoBBKnobs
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


def test_a_leg_its_own_run_judges_says_its_verdict(legs: Legs) -> None:
    """The gate, the rebase and the L4 legs raise inside their run on what only its live process
    sees; the run's log ends on a line naming its directory. A diverged resume forks at run init."""
    said = [
        legs(CLI_HOST, GATED),
        *(legs("potter", leg) for leg in (REBASED, f"{L4}-{L4_PIN}")),
        legs("potter", L4, kind="walk"),
    ]
    for at in said:
        lines = (at / "run.log").read_text(encoding="utf-8").splitlines()
        assert any(ln.startswith(f"{at.name} ") for ln in lines), f"{at}: its log names no verdict"
    assert (legs(CLI_HOST, DIVERGED) / "run.log").is_file()
