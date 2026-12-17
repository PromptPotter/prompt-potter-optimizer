"""Rules of a run's purpose (`domain/campaign.py::run_clamp`): the seed a head-to-head's arm draws under."""

from promptpotter.domain.campaign import Arm, Compare, DeterminismClamp, Optimize, run_clamp


def test_a_head_to_head_pins_one_seed_on_every_arm() -> None:
    # An arm's replicate (numbered at the mint) enters the seed, and arms of one replicate share it, so a pair
    # differs by its treatment alone (common random numbers).
    pinned = DeterminismClamp(temperature=0.0, seed=7)

    def seed(key: str, replicate: int) -> int | None:
        clamp = run_clamp(pinned, Compare(arm=Arm(head_to_head_id="reps", arm_key=key, replicate=replicate)))
        return None if clamp is None else clamp.seed

    for one, other, apart in (
        (("p1", 1), ("p2", 2), True),
        (("p2", 2), ("p3", 3), True),
        (("p1", 1), ("p3", 3), True),
        (("p1", 1), ("c1", 1), False),
    ):
        assert (seed(*one) != seed(*other)) is apart, f"{one} vs {other}: " + (
            "two replicates of one treatment drew one seed, so N replicates read as one draw"
            if apart
            else "two arms of one replicate drew apart, so their difference carries draw noise"
        )
    assert run_clamp(pinned, Optimize()) == pinned, "a run outside a head-to-head moved its pin"
