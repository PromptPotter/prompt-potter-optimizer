"""What a control for a kind its reader may not file says (`domain/command_kinds.py::refused_kinds`)."""

from dataclasses import replace

from promptpotter.domain.command_kinds import (
    FILABLE_REFUSAL,
    INNER_ARMS_REFUSAL,
    INNER_LAUNCH_REFUSAL,
    INNER_LIMITS_REFUSAL,
    INNER_PAUSE_REFUSAL,
    INNER_SKIP_REFUSAL,
    INNER_TREE_REFUSAL,
    CommandKind,
    refused_kinds,
)
from promptpotter.shared.identity import CAMPAIGN_LIFECYCLE_CAP, default_identity

_K = CommandKind
_INNER = [
    (INNER_PAUSE_REFUSAL, [_K.PAUSE]),
    (INNER_ARMS_REFUSAL, [_K.SUBMIT_ARMS]),
    (INNER_SKIP_REFUSAL, [_K.SKIP_SEARCHPOINT]),
    (INNER_LAUNCH_REFUSAL, [_K.START_RUN, _K.FORK_CYCLE]),
    (INNER_LIMITS_REFUSAL, [_K.SET_LIMITS]),
]
_TREE = (INNER_TREE_REFUSAL, [_K.DELETE_CYCLE, _K.CLEANUP_EMPTY_CYCLES])


def test_a_kind_is_refused_in_one_group_its_rungs_first_then_each_inner_runs_sentence_in_kind_order() -> None:
    # (reader, inside an inner tree) -> each group's (words, the kinds a cycle hop addresses in it), in order: an inner
    # run's words only for a kind its reader holds, so one outside its rung reads "not yours to set" alone.
    owner = default_identity()
    no_lifecycle = replace(owner, capabilities=owner.capabilities - {CAMPAIGN_LIFECYCLE_CAP})
    for identity, inner, expected in (
        (owner, True, [*_INNER, _TREE]),
        (no_lifecycle, True, [(FILABLE_REFUSAL.label, _TREE[1]), *_INNER]),
        (owner, False, []),
    ):
        groups = refused_kinds(identity, inner=inner)
        said = [(group.said.label, [k for k in group.kinds if k.on_inner is not None]) for group in groups]
        assert said == expected, (sorted(identity.capabilities), inner)
