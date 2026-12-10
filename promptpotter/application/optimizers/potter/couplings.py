from collections.abc import Callable

from promptpotter.application.optimizers.potter.knobs import EscalationKnobs
from promptpotter.domain.phase_acts import Coupling

POBB = (
    Coupling(
        name="epsilon_floor_inverted",
        knobs=("epsilon_floor", "epsilon"),
        relation=(
            "epsilon_floor is the bar at elimination_n_min, ramping UP to epsilon "
            "by twice that depth — being a floor, it belongs at or below epsilon."
        ),
        consequence=(
            "epsilon_floor sits ABOVE epsilon, which would grade the bar DOWNWARD "
            "as evidence accumulates. The ramp goes flat at epsilon instead, so the floor "
            "is inert and shallow candidates are cut on the deep bar."
        ),
        severity="inert",
        predicate=lambda _c, k, _d, _s: k.epsilon_floor > k.epsilon,
    ),
    Coupling(
        name="epsilon_at_a_tied_share",
        knobs=("epsilon",),
        relation=(
            "p_best is each member's share of one P(best) over the parent and every arm standing; "
            "the shares sum to 1, so a round the parent and k arms open is tied at 1/(k+1)."
        ),
        consequence=(
            "epsilon sits at or above the share a tied opening field holds, so an arm level with "
            "the field, its leader included, is cut once its bar ramps to epsilon."
        ),
        severity="collision",
        predicate=lambda _c, k, _d, s: k.epsilon * (s.arms_per_round + 1) >= 1,
    ),
    Coupling(
        name="refit_without_informative_rows",
        knobs=("refit", "row_choice"),
        relation="refit is the θ row_choice=informative chooses rows on.",
        consequence=(
            "refit is set off the manifest's value, but row_choice=random chooses no row, so the setting is inert."
        ),
        severity="inert",
        predicate=lambda _c, k, d, _s: k.row_choice == "random" and k.refit != d.refit,
    ),
)


# The `EscalationLadder` predicate each knob is read under: a patience paces the next rung's climb.
_READ_ON = {"l1_patience": "fires_l2", "l2_patience": "fires_l3", "l3_patience": "fires_l3"} | {
    f"{act}_capability": "fires_l2" for act in ("rebase", "reelect", "terminate")
}
assert set(_READ_ON) == set(EscalationKnobs.model_fields) - {"escalation_ladder"}, "a rung unread"


def _unread(knob: str, rung: str) -> Callable[[object, EscalationKnobs, EscalationKnobs, object], bool]:
    return lambda _c, k, d, _s: not getattr(k.escalation_ladder, rung) and getattr(k, knob) != getattr(d, knob)


LADDER = tuple(
    Coupling(
        name=f"{knob}_above_the_ladder",
        knobs=(knob, "escalation_ladder"),
        relation=f"{knob} is read only on a rung `escalation_ladder` climbs to.",
        consequence=(
            f"{knob} is set off the manifest's value, but the ladder never climbs to the rung "
            "that reads it, so the setting is inert."
        ),
        severity="inert",
        predicate=_unread(knob, rung),
    )
    for knob, rung in _READ_ON.items()
)
