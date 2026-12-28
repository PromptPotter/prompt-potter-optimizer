from typing import Any

from pydantic import TypeAdapter

from promptpotter.domain.strict_model import FrozenModel


class Ask(FrozenModel):
    linkedin: str


class FreeTier(FrozenModel):
    task_nodes: tuple[str, ...]
    # The USD one launch holds, capped at admission: a config layer setting it would be lifted.
    ceiling_usd: float
    # The check-in's last config layer, in a dataset file's `campaign:` shape.
    campaign: dict[str, Any]
    ask: Ask


FREE_TIER_ADAPTER = TypeAdapter(FreeTier)
