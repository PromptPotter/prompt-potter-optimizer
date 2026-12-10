"""A peer's round the scoring edges share."""

from collections.abc import Callable, Sequence
from contextlib import AbstractAsyncContextManager
from typing import Any

from factories import samples
from offline_world import Router

from edges.factories import opened_round
from promptpotter.application.bench.cycle import RoundContext
from promptpotter.domain.bank import Sample
from promptpotter.infrastructure.store.stores import Stores

_PEER_BANK = samples(16, "TRUE")


def _peer_round(
    stores: Stores,
    offline: Router,
    optimizer: str,
    nodes: dict[str, Any],
    solves: Callable[[str, Sample], bool],
    *,
    bank: Sequence[Sample] = _PEER_BANK,
    bench: int = 0,
    **optimization: Any,
) -> AbstractAsyncContextManager[RoundContext]:
    """The peer campaign's round 1 opened through run init's door on *bank*; the backend answers
    right where *solves* says. Its composite REWARDS length, the opposite of CAPO's objective."""
    rows = {s.query: s for s in bank}
    offline.backend.answers = lambda prompt, query: solves(prompt, rows[query])
    return opened_round(
        stores,
        offline,
        bank,
        optimization={
            "optimizer": optimizer,
            "elimination_n_min": 2,
            "degradation_threshold": 0.0,
            "nodes": nodes,
            **optimization,
        },
        split={"bench": bench, "demo": 2},
        layer={
            "scoring": {
                "per_sample": "label_match(predicted, ground_truth)",
                "per_cell": "fitness * min(1.0, target_prompt_chars / 200.0)",
            }
        },
    )


def _asked(body: dict[str, Any]) -> str:
    """What an optimizer call sent the provider, every message of it."""
    return "\n".join(str(m["content"]) for m in body["messages"])
