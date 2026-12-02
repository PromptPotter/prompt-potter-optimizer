from __future__ import annotations

from collections.abc import Mapping
from typing import Any, NamedTuple

from promptpotter.application.optimizers.potter.records import L1Layout
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.validators import ValidatorOutcome

# A field L1 cannot operate without, or the SOLE carrier of a state L1 must not enter blind.
L1_MANDATORY: frozenset[str] = frozenset(
    {
        "plan",
        "task_context",
        "rendered_prompt",
        "pipeline_param_catalogue",
        "critique",
        "answer_distribution",
        "measurand",
        "confounds",
        # The one carrier of the parent's shots, which the rendered prompt leaves out.
        "demo_pool",
        # The one carrier of the ids `recombinations` names.
        "recombination_pool",
        # The one carrier of the rows `targets_rows` names.
        "failing_samples",
    }
)

# IN RENDER ORDER; ``answer_format`` is omitted, carrying the output JSON schema the template owns.
L1_LAYOUT_REGIONS: tuple[str, ...] = tuple(L1Layout.model_fields)

VOLATILE_REGION: str = L1_LAYOUT_REGIONS[-1]
"""The provider's prefix-cache boundary: a changing panel ahead of it voids the discount on every byte behind (`dispatch-hub.md` § L1 layout — L2's structural edit surface)."""

PREFIX_STABLE_PANELS: frozenset[str] = frozenset({"task_context"})
"""Membership is a claim about a WRITER, never a renderer: re-read both before adding a name (`dispatch-hub.md` § L1 layout — L2's structural edit surface)."""

_OPTIMIZER_ORDER = OptimizerPromptTemplate.RENDER_ORDER
assert _OPTIMIZER_ORDER[-1] == VOLATILE_REGION, (
    f"the optimizer prompt must render {VOLATILE_REGION!r} last — it is where every NODE_LAYOUTS "
    f"floor puts its evidence, so a field behind it can never sit in a provider's stable prefix."
)
assert [f for f in _OPTIMIZER_ORDER if f in L1_LAYOUT_REGIONS] == list(L1_LAYOUT_REGIONS), (
    f"L1Layout's fields {L1_LAYOUT_REGIONS} must be a subsequence of RENDER_ORDER "
    f"{_OPTIMIZER_ORDER} — reorder the fields, so 'ahead of the boundary' means one thing."
)


class NodeLayoutSpec(FrozenModel):
    # The panels a layout edit may place beyond the floor's.
    extras: frozenset[str]
    mandatory: frozenset[str]
    floor: L1Layout
    # The regions an edit may place into, in render order.
    regions: tuple[str, ...] = L1_LAYOUT_REGIONS
    # `compile_prompt` extras that are not signals; any other unknown token in a template body raises.
    caller_extras: frozenset[str] = frozenset()

    @property
    def possible(self) -> frozenset[str]:
        return frozenset(self.floor.all_placeholders()) | self.extras

    def edit(self, layout: L1Layout) -> dict[str, list[str]]:
        """*layout* as the edit that lays it on the floor, its editable regions whole: the one form
        an overlay, a steer and a resolved lever carry, since `unplaceable_edit` refuses any other."""
        return {region: layout.region(region) for region in self.regions}


# `checkin` is excluded: it runs around the loop. `floor` is what a normal campaign runs UNCHANGED.
NODE_LAYOUTS: dict[str, NodeLayoutSpec] = {
    # Floor order is load-bearing: the composition places in order and `sample_transcripts` takes the rest.
    "l1_generate": NodeLayoutSpec(
        # An edit places evidence, never a position: the region names read as the target's fields.
        regions=(VOLATILE_REGION,),
        caller_extras=frozenset({"n_variants"}),
        extras=frozenset({"diagnostics", "axis_memory"}),
        mandatory=L1_MANDATORY,
        floor=L1Layout(
            # The one floor placement ahead of `VOLATILE_REGION`, free because it is prefix-stable.
            task_intent=["task_context"],
            problem_description=[
                "rendered_prompt",
                "pipeline_param_catalogue",
                "measurand",
                "detectable_move",
                "confounds",
                "block_pool",
                "demo_pool",
                "recombination_pool",
                "plan",
                "answer_distribution",
                "critique",
                "failing_samples",
                "mutation_memory",
                "l1_failures",
                "escalation_panel",
                "budget_state",
                "sample_transcripts",
            ],
        ),
    ),
    # The rows and their transcripts sit on the floor; an L4 row's transcript is its inner run.
    "l1_critique": NodeLayoutSpec(
        extras=frozenset({"measurand", "axis_memory"}),
        # The rows a cluster may span and their runs, as many as its `TranscriptKnobs` declare.
        # `mutation_memory` is the one carrier of the tried mechanisms a cluster must not restate.
        mandatory=frozenset(
            {"diagnostics", "failing_samples", "sample_transcripts", "mutation_memory"}
        ),
        floor=L1Layout(
            problem_description=[
                # The rows a cluster must span, or `schemas.py::critique_response_model` drops it.
                "detectable_move",
                "confounds",
                "budget_state",
                "evidence_health",
                "diagnostics",
                "mutation_memory",
                "sample_transcripts",
                "failing_samples",
                "l1_failures",
            ],
        ),
    ),
    # `task_context` is off the floor (L2 cannot write the framing); the directives are mandatory so no L4 edit severs the channel.
    "l2_context": NodeLayoutSpec(
        extras=frozenset({"task_context"}),
        mandatory=frozenset(
            {
                "critique",
                # The subject L2 steers L1 on, as L1's own is: a grown prompt never drops it.
                "rendered_prompt",
                "l1_signal_catalogue",
                "diagnostics",
                "rebase_capability",
                "terminate_capability",
                # The one carrier of the ids its `recombinations` names.
                "l2_recombination_pool",
            }
        ),
        floor=L1Layout(
            problem_description=[
                "measurand",
                "confounds",
                "budget_state",
                "plan",
                "l3_to_l2_note",
                "rendered_prompt",
                "diagnostics",
                "evidence_health",
                "guard_breaches",
                "axis_memory",
                "critique",
                "l1_overrides",
                "l1_layout",
                "l1_signal_catalogue",
                "l2_recombination_pool",
                "skill_tiers",
                "rebase_capability",
                "terminate_capability",
            ],
        ),
    ),
    "l3_plan": NodeLayoutSpec(
        extras=frozenset({"task_context"}),
        mandatory=frozenset(
            {
                "plan",
                "diagnostics",
                "rebase_capability",
                "terminate_capability",
            }
        ),
        floor=L1Layout(
            problem_description=[
                "measurand",
                "confounds",
                "budget_state",
                "plan",
                "diagnostics",
                "evidence_health",
                "l1_failures",
                "axis_memory",
                "guard_breaches",
                "critique",
                "skill_tiers",
                "rebase_capability",
                "terminate_capability",
            ],
        ),
    ),
}


for _node, _spec in NODE_LAYOUTS.items():
    _floor_ph = set(_spec.floor.all_placeholders())
    assert len(_floor_ph) == len(_spec.floor.all_placeholders()), (
        f"{_node}: floor names a placeholder in two places"
    )
    assert not _floor_ph & _spec.extras, f"{_node}: extras re-list a floor placeholder"
    assert set(_spec.regions) <= set(L1_LAYOUT_REGIONS), f"{_node}: an edit region L1Layout lacks"
    assert _floor_ph >= _spec.mandatory, (
        f"{_node}: floor must reference every mandatory placeholder"
    )
    _early = {
        n for s in L1_LAYOUT_REGIONS[:-1] for n in _spec.floor.region(s)
    } - PREFIX_STABLE_PANELS
    assert not _early, (
        f"{_node}: floor places {sorted(_early)} ahead of {VOLATILE_REGION!r}, voiding the prefix "
        f"cache for every field behind it. Move it there, or — only if its text cannot change "
        f"within a run — add it to PREFIX_STABLE_PANELS with the writer that freezes it."
    )
del _node, _spec, _floor_ph, _early


def layout_json_schema(
    spec: NodeLayoutSpec, *, description: str, withheld: frozenset[str] = frozenset()
) -> dict[str, Any]:
    """Keyed by the spec's REGIONS, each an array of its legal panels, so the wire states both menus; a host may enforce none of it, so `unplaceable_edit` and `validate_l1_layout` still decide."""
    panels = {"type": "string", "enum": sorted(spec.possible - withheld)}
    return {
        "type": "object",
        "description": description,
        "properties": {region: {"type": "array", "items": panels} for region in spec.regions},
        "additionalProperties": False,
    }


def unplaceable_edit(raw_layout: object, spec: NodeLayoutSpec) -> ValidatorOutcome | None:
    """ONE stray key refuses the whole edit: the rest would land as a layout nobody asked for."""
    if not raw_layout:
        return None
    asked = raw_layout if isinstance(raw_layout, dict) else {}
    stray = sorted(
        str(region)[:40]
        for region, panels in asked.items()
        if not (
            isinstance(region, str)
            and region in spec.regions
            and isinstance(panels, list)
            and all(isinstance(p, str) for p in panels)
        )
    )
    listed = [p for panels in asked.values() if isinstance(panels, list) for p in panels]
    twice = sorted({str(p)[:40] for p in listed if listed.count(p) > 1})
    if asked and not stray and not twice:
        return None
    return ValidatorOutcome(
        validator_id="l1_layout_unparseable",
        evidence={"not_a_slot": stray, "placed_twice": twice, "slots": list(spec.regions)},
    )


def _laid(raw_layout: Mapping[str, list[str]], base: L1Layout) -> L1Layout:
    """A listed panel moves behind its region's unlisted ones, in the edit's order, so an edit
    listing a region whole lays it as listed. An unknown PANEL is placed, not dropped, so
    ``l1_layout_unknown_placeholder`` rolls the edit back."""
    moves = {panel: region for region, panels in raw_layout.items() for panel in panels}
    update = {
        region: [n for n in base.region(region) if n not in moves]
        + [n for n, s in moves.items() if s == region]
        for region in L1_LAYOUT_REGIONS
    }
    return base.model_copy(update=update, deep=True)


class LayoutValidationResult(NamedTuple):
    """What ``is_valid=False`` costs is the caller's: L2 keeps the prior layout, an L4 override is rejected at proposal."""

    is_valid: bool
    outcomes: list[ValidatorOutcome]


def validate_l1_layout(
    layout: L1Layout,
    *,
    spec: NodeLayoutSpec,
    prior_layout: L1Layout | None = None,
) -> LayoutValidationResult:
    outcomes: list[ValidatorOutcome] = []
    is_valid = True

    used = set(layout.all_placeholders())

    missing = spec.mandatory - used
    if missing:
        outcomes.append(
            ValidatorOutcome(
                validator_id="l1_layout_missing_mandatory",
                evidence={"missing": sorted(missing)},
            )
        )
        is_valid = False

    unknown = used - spec.possible
    if unknown:
        outcomes.append(
            ValidatorOutcome(
                validator_id="l1_layout_unknown_placeholder",
                evidence={"unknown": sorted(unknown)},
            )
        )
        is_valid = False

    # SOFT: costs money, not correctness, and placement is a real axis, so it reports and never rolls back.
    early = [
        name
        for region in L1_LAYOUT_REGIONS[:-1]
        for name in layout.region(region)
        if name not in PREFIX_STABLE_PANELS
    ]
    if early:
        outcomes.append(
            ValidatorOutcome(
                validator_id="l1_layout_voids_prefix",
                evidence={"panels": early, "stable_slot": VOLATILE_REGION},
            )
        )

    # SOFT: L2 spent a fire on nothing.
    if prior_layout is not None and layout == prior_layout:
        outcomes.append(
            ValidatorOutcome(
                validator_id="l1_layout_unchanged_from_prior",
                evidence={"slots": list(L1_LAYOUT_REGIONS)},
            )
        )

    return LayoutValidationResult(is_valid=is_valid, outcomes=outcomes)


def resolve_layout_override(
    node: str, raw_layout: object
) -> tuple[L1Layout, list[ValidatorOutcome]]:
    """ONE derivation for both boundaries (`validators.py` at proposal, this module at render), so they cannot disagree."""
    spec = NODE_LAYOUTS[node]
    merged, result = edit_layout(raw_layout, spec, base=spec.floor)
    if not result.is_valid:
        return spec.floor, list(result.outcomes)
    return spec.floor if merged is None else merged, []


def edit_layout(
    raw_layout: Any, spec: NodeLayoutSpec, *, base: L1Layout
) -> tuple[L1Layout | None, LayoutValidationResult]:
    """The one door of a layout edit: *raw_layout* refused (`unplaceable_edit`), else laid on
    *base* as a per-slot edit and judged against it. The layout is ``None`` where none was asked
    or it fails."""
    if breach := unplaceable_edit(raw_layout, spec):
        return None, LayoutValidationResult(False, [breach])
    if not raw_layout:
        return None, LayoutValidationResult(True, [])
    layout = _laid(raw_layout, base)
    result = validate_l1_layout(layout, spec=spec, prior_layout=base)
    return layout if result.is_valid else None, result


def resolve_node_layout(node: str, levers: Mapping[str, Any]) -> L1Layout:
    """The layout *levers*, the cycle's selection's on *node*, lay, else its floor; one breaching
    raises, its writer's check (`LayoutNode.lever_refusals`, `steered_layout`) having failed."""
    layout, breaches = resolve_layout_override(node, levers.get("layout"))
    if breaches:
        raise RuntimeError(f"{node}'s laid layout breaks {[o.validator_id for o in breaches]}")
    return layout


def steered_layout(
    node: str, raw_layout: object, levers: Mapping[str, Any]
) -> tuple[L1Layout | None, LayoutValidationResult]:
    """A layer's edit laid on the layout *levers* render, judged too as the round's selection
    lays it (`resolve_layout_override`), so a steer it refuses is the layer's breach, unwritten."""
    spec, prior = NODE_LAYOUTS[node], resolve_node_layout(node, levers)
    layout, result = edit_layout(raw_layout, spec, base=prior)
    if layout is None:
        return None, result
    landed, refused = resolve_layout_override(node, spec.edit(layout))
    if refused:
        return None, LayoutValidationResult(False, [*result.outcomes, *refused])
    return landed, result


def layout_levers(node: str, declared: Mapping[str, Any]) -> dict[str, Any]:
    """Dropped where it resolves to the node's floor, so two declarations rendering one prompt hash
    alike; a refused edit is its own declaration, never the floor it would render."""
    spec = NODE_LAYOUTS[node]
    layout, breaches = resolve_layout_override(node, declared.get("layout"))
    if breaches:
        return {"layout": declared["layout"]}
    return {} if layout == spec.floor else {"layout": spec.edit(layout)}
