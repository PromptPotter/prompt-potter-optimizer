from collections.abc import Mapping
from typing import Any, ClassVar

from promptpotter.application.optimizer_contract import LlmNode
from promptpotter.application.optimizers.potter.dispatch.bundle import LAYOUT_SCHEMA_INSTRUCTION
from promptpotter.application.optimizers.potter.dispatch.facade import injection_table
from promptpotter.application.optimizers.potter.dispatch.layout import (
    NodeLayoutSpec,
    layout_json_schema,
    layout_levers,
    resolve_layout_override,
)
from promptpotter.application.optimizers.potter.knobs import PanelShareKnobs
from promptpotter.application.optimizers.potter.records import ExplorationBudget, L1Layout
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
from promptpotter.domain.strict_model import StrictModel

# The one citable name that is NOT a panel: an empty citation's, which a measured stall licenses.
STALL_EXPLORATION: str = "stall_exploration"


class LayoutNode(LlmNode):
    """Its layout is its class's `layout_spec`, whichever row runs it."""

    name: str

    knobs: ClassVar[type[StrictModel]] = PanelShareKnobs
    layout_spec: ClassVar[NodeLayoutSpec]

    @property
    def lever_schemas(self) -> Mapping[str, dict[str, Any]]:
        """Its layout, keyed by its spec's regions, each over the panels it may place."""
        return {"layout": layout_json_schema(self.layout_spec, description=LAYOUT_SCHEMA_INSTRUCTION)}

    def resolved_levers(self, declared: Mapping[str, Any]) -> dict[str, Any]:
        return layout_levers(self.layout_spec, declared)

    def lever_refusals(self, declared: Mapping[str, Any]) -> list[str]:
        """Each breach by its validator and its evidence, so a proposer reads what to change."""
        _, breaches = resolve_layout_override(self.layout_spec, declared.get("layout"))
        return [f"its layout edit breaks {o.validator_id} ({_evidence(o.evidence)})" for o in breaches]

    def unknown_slots(self, template: OptimizerPromptTemplate) -> set[str]:
        return template.unknown_slots(injection_table().keys() | self.layout_spec.caller_extras)

    def complete(self) -> None:
        if unregistered := self.layout_spec.possible - injection_table().keys():
            raise RuntimeError(f"{self.name}'s layout places panels no injection registers: {sorted(unregistered)}")


def _evidence(evidence: Mapping[str, Any]) -> str:
    said = {k: ", ".join(map(str, v)) if isinstance(v, list) else str(v) for k, v in evidence.items()}
    return "; ".join(f"{k}: {v}" for k, v in said.items() if v)


def citable_fields(layout: L1Layout, *, exploration_budget: str | None, rendered: Mapping[str, str]) -> tuple[str, ...]:
    """The panels a citation is found in, in order, narrowed to what RENDERED."""
    table = injection_table()
    names = [n for n in layout.all_placeholders() if table[n].citable and rendered.get(n)]
    if not names or exploration_budget != ExplorationBudget.TIGHT:
        names.append(STALL_EXPLORATION)
    return tuple(sorted(names))
