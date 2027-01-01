from collections.abc import Collection, Mapping
from pathlib import Path
from typing import Any

from promptpotter.domain.bank import Bank
from promptpotter.domain.failures import ValidationFailure, ValidationReason
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, VariationMode
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import PipelineSchema, json_type_admits, never_axis
from promptpotter.domain.search_point import SHOTS_KEY, braced, missing_template_vars, unfilled
from promptpotter.domain.value_tree import Delivery, visibility_of
from promptpotter.infrastructure.llm.capabilities import call_refusals


def _off_carrier(
    locus: Locus, value: object, allowed: list[str], reason: ValidationReason = ValidationReason.UNKNOWN_PARAM
) -> ValidationFailure:
    return ValidationFailure(axis=locus.name, value=str(value)[:300], allowed=allowed, reason=reason)


def carried_writes(
    schema: PipelineSchema,
    *,
    writer: VariationMode,
    prompt_loci: Mapping[Locus, Any],
    overlay: Mapping[str, Any],
    demo: Collection[str],
) -> tuple[dict[Locus, Any], dict[str, dict[str, Any]], list[ValidationFailure]]:
    """Each carrier writes its own kind or nothing: a refused write is a failure on the child, never a config write.
    A config key is asked what the node's document alone answers, before anything is laid: never an axis, offered no
    search, or a value neither its row's type nor its words admit."""
    failures: list[ValidationFailure] = []
    ghosts: set[str] = set()

    def declared(node: str) -> bool:
        if schema.get_node(node) is not None:
            return True
        if node not in ghosts:
            ghosts.add(node)
            # NON-FATAL: the phantom edit is stripped, the child's real edits still score.
            failures.append(
                ValidationFailure(
                    axis=node, value=node, allowed=sorted(schema.running), reason=ValidationReason.HALLUCINATED_NODE
                )
            )
        return False

    prompts: dict[Locus, Any] = {}
    for locus, value in prompt_loci.items():
        if not declared(locus.node):
            continue
        node = schema.get_node(locus.node)
        assert node is not None
        takes = node.authored_prompt_fields if writer == "operator" else node.open_prompt_fields
        match schema.locus_kind(*locus):
            case "prompt" if locus.key in node.prompt_fields and locus.key not in takes:
                failures.append(
                    ValidationFailure(
                        axis=locus.name,
                        value=str(value)[:300],
                        allowed=list(takes),
                        reason=ValidationReason.FORBIDDEN_AXIS,
                    )
                )
            case "prompt":
                prompts[locus] = value
            case "shots":
                if not value:
                    prompts[locus] = value
                elif strays := [key for key in value if key not in demo]:
                    failures.append(
                        ValidationFailure(
                            axis=locus.name,
                            value=", ".join(map(str, strays)),
                            reason=ValidationReason.SHOT_NOT_IN_DEMO_POOL,
                        )
                    )
                else:
                    prompts[locus] = value
            case "config":
                shots = [SHOTS_KEY] if node.prompt_info is not None else []
                failures.append(_off_carrier(locus, value, [*node.prompt_fields, *shots]))
    config: dict[str, dict[str, Any]] = {}
    movable = schema.node_param_keys()
    for name, params in overlay.items():
        if not isinstance(params, dict) or not declared(name):
            continue
        node = schema.get_node(name)
        assert node is not None
        offered = movable.get(name, set())
        for key, value in params.items():
            locus, row = Locus(name, key), node.facts(key)
            if never_axis(key):
                failures.append(_off_carrier(locus, value, [], ValidationReason.FORBIDDEN_AXIS))
            elif key not in offered:
                failures.append(_off_carrier(locus, value, sorted(offered)))
            elif (
                row.json_type
                and value is not None
                and not (json_type_admits(row.json_type, value) or value in row.words)
            ):
                shown = f"{value!r} ({type(value).__name__})"
                failures.append(_off_carrier(locus, shown, [row.json_type, *row.words], ValidationReason.TYPE_MISMATCH))
            else:
                config.setdefault(name, {})[key] = row.read(value)
    return prompts, config, failures


def overlay_failures(
    pipeline_overlay: Mapping[str, Mapping[str, Any]],
    pipeline_schema: PipelineSchema,
    *,
    running: PipelineParams,
    home: Path,
) -> list[ValidationFailure]:
    """What the model decides of a laid value, judged on the model *running* (the child's config) answers with;
    a key and its type are ``carried_writes``' to refuse, before the lay."""
    failures: list[ValidationFailure] = []
    for node_name, node_params in pipeline_overlay.items():
        node = pipeline_schema.get_node(node_name)
        assert node is not None, "carried_writes strips an undeclared node first"
        proposed = running.node(node_name).model
        for param, value in node_params.items():
            options = pipeline_schema.param_options(node, param, model=proposed if isinstance(proposed, str) else None)
            # `is not None`, never truthiness: `[]` is a declared axis.
            if options is None or value is None or value in options:
                continue
            reason = (
                ValidationReason.NOT_IN_AVAILABLE_MODELS
                if param == "model"
                else ValidationReason.NOT_ACCEPTED_BY_MODEL
                if value in (node.facts(param).allowed or ())
                else ValidationReason.NOT_IN_PARAM_ALLOWED_VALUES
            )
            failures.append(
                ValidationFailure(axis=f"{node_name}.{param}", value=str(value), allowed=list(options), reason=reason)
            )
        # The running node's call as its running model takes it: a model move is judged too.
        judged = {failure.axis for failure in failures}
        failures += [
            ValidationFailure(
                axis=axis, value=r.value, allowed=r.allowed, reason=ValidationReason.NOT_ACCEPTED_BY_MODEL
            )
            for r in call_refusals(home, running.node(node_name))
            if (axis := f"{node_name}.{r.key}") not in judged
        ]
    return failures


def placeholder_failures(individual: OptSearchPoint, schema: PipelineSchema, bank: Bank) -> list[ValidationFailure]:
    """A variation may DEGRADE what flows through a channel (measurable), never delete it or name one nothing fills."""
    failures: list[ValidationFailure] = []
    for node in schema.prompt_nodes():
        assert node.prompt_info is not None
        declared = node.prompt_info.template_variables
        rendered = individual.render(node)
        if missing := missing_template_vars(rendered, declared, fields=node.prompt_fields):
            failures.append(
                ValidationFailure(
                    axis=f"{node.name}.prompt",
                    value="dropped:" + ",".join(missing),
                    allowed=list(declared),
                    reason=ValidationReason.DROPPED_MANDATORY_PLACEHOLDER,
                )
            )
        if unknown := unfilled(rendered, names := bank.names_on(declared)):
            at, reason = Locus(node.name, "prompt"), ValidationReason.UNKNOWN_PLACEHOLDER
            failures.append(_off_carrier(at, braced(unknown), list(names), reason))
    return failures


def _prompt_chars(individual: OptSearchPoint) -> int:
    return sum(len(text) for prompt in individual.prompts.values() for text in prompt.fields.values())


def length_failures(child: OptSearchPoint, main: OptSearchPoint, budget: int | None) -> list[ValidationFailure]:
    """Grown or trimmed alike, every field summed against the main parent's; ``None`` bounds nothing.
    The verdict names the variation that last wrote the child, a crossover's or a mutation's."""
    moved = _prompt_chars(child) - _prompt_chars(main)
    if budget is None or abs(moved) <= budget:
        return []
    return [
        ValidationFailure(
            axis=child.lineage.variations[-1].node,
            value=f"{moved:+d} chars",
            allowed=[str(budget)],
            reason=ValidationReason.OVER_CEILING,
        )
    ]


def skill_body_failures(
    child: OptSearchPoint, schema: PipelineSchema, delivery: Delivery, *, max_lines: int | None
) -> list[ValidationFailure]:
    """The WHOLE body, never the delta: the limit is the file's, crossed by a line grown from 499.
    Only where the prompt is a skill the agent opens (``on_demand``) and its connector bounds the body
    (`Connector.prompt_body_max_lines`)."""
    if visibility_of(delivery) != "on_demand" or max_lines is None:
        return []
    return [
        ValidationFailure(
            axis=f"{node.name}.prompt",
            value=f"{lines} lines",
            allowed=[str(max_lines)],
            reason=ValidationReason.OVER_CEILING,
        )
        for node in schema.prompt_nodes()
        if (lines := len(child.render(node).strip().splitlines())) > max_lines
    ]


def admission_failures(
    child: OptSearchPoint,
    config: Mapping[str, Mapping[str, Any]],
    schema: PipelineSchema,
    *,
    carried: list[ValidationFailure],
    home: Path,
    bank: Bank,
) -> list[ValidationFailure]:
    """*config* is every config locus the child was written, *carried* what ``carried_writes`` refused."""
    return [
        *carried,
        *overlay_failures(config, schema, running=child.pipeline_params, home=home),
        *placeholder_failures(child, schema, bank),
    ]
