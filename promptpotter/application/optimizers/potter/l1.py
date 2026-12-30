import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import partial
from typing import Any, Literal, cast

from promptpotter.application.optimizer_contract import (
    Calls,
    CheckResult,
    Children,
    Lineage,
    NodeContext,
    Proposals,
    ReviewReading,
    ReviewStat,
)
from promptpotter.application.optimizers.potter.behavior_checks import (
    ValidatorContext,
    run_all_checks,
    run_all_l2_checks,
)
from promptpotter.application.optimizers.potter.dispatch.facade import DispatchHub, PotterView
from promptpotter.application.optimizers.potter.dispatch.injections.layer_state import (
    critique_axes,
    format_l1_critique_for_prompt,
)
from promptpotter.application.optimizers.potter.dispatch.injections.panels import clustered_sample_ids, critique_working
from promptpotter.application.optimizers.potter.dispatch.l1_wire_schema import (
    ParamOffer,
    build_l1_response_schema,
    effective_l1_field_names,
    param_offers,
)
from promptpotter.application.optimizers.potter.dispatch.library import PANELS
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    CRITIQUE_LENGTH,
    L1Edit,
    build_l1_response_model,
    critique_response_model,
)
from promptpotter.application.optimizers.potter.knobs import L1GenerateKnobs
from promptpotter.application.optimizers.potter.records import (
    ExplorationBudget,
    L1Readout,
    L2Memory,
    Ladder,
    Recombination,
)
from promptpotter.application.optimizers.potter.validators import (
    STALL_EXPLORATION,
    detect_invariants,
    l1_config_not_in_runtime_failures,
    l1_evidence_grounding,
    l1_prompt_fields_open,
    l1_prose_within_ceiling,
    l1_shots_in_demo_pool,
    l1_text_free_of_markup,
)
from promptpotter.application.optimizers.round_values import note_fact, stat_fact
from promptpotter.application.optimizers.variation.members import Cross, crossable, most_donated
from promptpotter.domain.arms import Proposal
from promptpotter.domain.failures import (
    COLLAPSE_WORDS,
    ReplyParseError,
    RuntimeFailure,
    ValidationFailure,
    ValidationReason,
    fatal_validation_failures,
)
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, candidate_delta
from promptpotter.domain.optimizer_state import (
    PARSE_FAILURE_MALFORMED,
    PARSE_FAILURE_TOOLING,
    Critique,
    CritiqueReadout,
)
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.pipeline_overlay import moved_writes, overlaid
from promptpotter.domain.pipeline_schema import PipelineSchema, never_axis
from promptpotter.domain.pool import DemoPool
from promptpotter.domain.round import OptimizerFact, Round, walked_labels
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.shared.errors import validation_reason

# Of English prose, its space counted: the words a length budget's characters are said in too.
CHARS_PER_WORD = 6
# Of a reply that failed its form, the faults the next prompts are told.
PARSE_FAULTS_SAID = 3


@dataclass(frozen=True)
class L1Generation:
    proposals: list[Proposal]
    parse_failure: ValidationReason | None
    # What was wrong with a reply that came and did not parse, in words.
    parse_fault: str = ""


def citable_fields(view: PotterView, rendered: Mapping[str, str]) -> tuple[str, ...]:
    """The panels a citation is found in, in order, narrowed to what RENDERED."""
    names = [name for name in view.panels if PANELS[name].citable and rendered.get(name)]
    if not names or view.exploration_budget != ExplorationBudget.TIGHT:
        names.append(STALL_EXPLORATION)
    return tuple(sorted(names))


async def l1_generate(view: PotterView) -> L1Generation:
    """Under the round's knobs and call settings, L2's steer laid."""
    ctx = view.ctx
    calls, knobs = ctx.read(Calls), ctx.knobs(L1GenerateKnobs)
    n_variants = knobs.n_variants
    if n_variants <= 0:
        raise ValueError(f"n_variants must be >0, got {n_variants}")
    opt_sp = view.lineage.parent
    pipeline_schema = view.pipeline_schema
    chars = knobs.length_budget
    budget = f"{chars} characters (about {chars // CHARS_PER_WORD} words)"
    filled = DispatchHub.fill(view, n_variants=str(n_variants), length_budget=budget)
    citable = citable_fields(view, filled.rendered)
    schema_field_rename = knobs.schema_field_rename
    field_names = effective_l1_field_names(calls.levers())
    recombination = view.recombination_offer("l1_generate")
    marked = clustered_sample_ids(view)
    output_schema = build_l1_response_schema(
        pipeline_schema,
        shown={shown for name, text in filled.rendered.items() if text and (shown := PANELS[name].shows)},
        schema_field_rename=schema_field_rename,
        n_variants=n_variants,
        recombination=recombination,
        field_names=field_names,
        marked=len(marked),
        k_max=knobs.k_max,
    )
    # The wire speaks the DEMO POOL panel's ids; an individual holds sample keys.
    key_of = {s.id: s.key for s in view.ctx.drawn(DemoPool)}
    moved = partial(moved_writes, opt_sp.pipeline_params, schema=pipeline_schema)
    l2 = ctx.slice(L2Memory)
    hosted = l2.recombinations if l2.for_round == view.round_num else []
    try:
        generated = await calls.answer(
            build_l1_response_model(field_names, marked=len(marked), recombination=recombination),
            filled,
            response_schema=output_schema,
        )
    except ReplyParseError as parse_err:
        # TOOLING is never charged, a truncation always: a prompt that outgrew max_tokens owns its failure.
        # Either way an L4 cell whose every round yields nothing FLOORS (`l4/proxies.py::floor_reason`).
        if parse_err.is_empty:
            return L1Generation([], PARSE_FAILURE_TOOLING, "it came back all but empty")
        if parse_err.finish_reason == "length":
            return L1Generation([], PARSE_FAILURE_MALFORMED, "it ran past the most a reply may hold and was cut off")
        fault = f"it does not fit the reply form ({validation_reason(parse_err.error, shown=PARSE_FAULTS_SAID)})"
        return L1Generation([], PARSE_FAILURE_MALFORMED, fault)

    children = ctx.read(Children)
    offers = param_offers(pipeline_schema, schema_field_rename=schema_field_rename)
    population: list[Proposal] = []
    for i, v in enumerate(generated.said.variants[:n_variants]):
        # `bench/children.py::carried_writes` fails the child on an undeclared node, field or key.
        texts, failures = applied_edits(v.edits, opt_sp)
        written, withheld = offered_writes(moved(v.pipeline_overlay), offers, pipeline_schema)
        failures += withheld
        prompt_loci: dict[Locus, Any] = dict(texts)
        prompt_loci.update(
            {Locus(node, SHOTS_KEY): [key_of[i] for i in ids if i in key_of] for node, ids in v.shots.items()}
        )
        failures += l1_shots_in_demo_pool(v.shots, demo_ids=key_of.keys(), k_max=knobs.k_max)
        eg = v.evidence_grounding
        grounding = l1_evidence_grounding(
            None if eg is None else eg.citation,
            None if eg is None else eg.row,
            citable=citable,
            rendered=filled.rendered,
            rows=filled.rows,
        )
        population.append(
            children.child(
                [opt_sp],
                overlay=written,
                failures=failures,
                prompt_loci=prompt_loci,
                changes_description=v.mechanism,
                evidence_grounding=grounding,
                targets_rows=[row for row in v.targets_rows if row in marked],
                built_from=[generated.item(f"variants.{i}")],
            )
        )
    lineage = ctx.read(Lineage)
    if view.recombines("l1_generate"):
        own = [
            Recombination.model_validate({**spec.model_dump(), "source": generated.item(f"recombinations.{i}")})
            for i, spec in enumerate(generated.said.recombinations[: view.recombine])
        ]
        population.extend(_recombined(children, own, lineage, pipeline_schema, opt_sp))
    # What L2's last fire named for this round, L1 the node that adds it.
    population.extend(_recombined(children, hosted, lineage, pipeline_schema, opt_sp))

    return L1Generation(population, None)


def applied_edits(edits: Sequence[L1Edit], parent: OptSearchPoint) -> tuple[dict[Locus, str], list[ValidationFailure]]:
    """Each edit on its field's text so far, in order; an anchor naming no one span of it is the arm's
    failure and changes nothing."""
    texts: dict[Locus, str] = {}
    failures: list[ValidationFailure] = []
    for edit in edits:
        node, _, key = edit.at.partition(".")
        locus = Locus(node, key)
        current = texts.get(locus, parent.prompt(node).fields.get(key, ""))
        # No anchor is the whole field; an anchor is its words (a quote reflows a field's wraps).
        words = r"\s+".join(map(re.escape, edit.anchor.split()))
        spans = [m.span() for m in re.finditer(words, current)] if words else [(0, len(current))]
        if len(spans) != 1:
            failures.append(
                ValidationFailure(
                    axis=locus.name, value=edit.anchor[:300], reason=ValidationReason.EDIT_ANCHOR_NOT_ONE_SPAN
                )
            )
            continue
        ((start, cut),) = spans
        kept = current[:cut] if edit.op == "insert_after" else current[:start]
        texts[locus] = kept + ("" if edit.op == "delete" else edit.text) + current[cut:]
    return texts, failures


def _recombined(
    children: Children, specs: Sequence[Recombination], lineage: Lineage, schema: PipelineSchema, parent: OptSearchPoint
) -> list[Proposal]:
    """Each spec a child of its main, a population member, and its donor, any other measured
    individual, both by label, the donor giving the loci it names: from one to `most_donated` of
    those the two differ on. A spec failing any of these is a refused child of its main (else the
    round's *parent*) saying which."""
    labels = walked_labels(lineage.rounds)
    by_label = {labels[individual.id]: individual for individual in lineage.measured}
    mains = {individual.id for individual in lineage.population}
    out: list[Proposal] = []
    for spec in specs:
        described, built_from = spec.changes_description, [spec.source]
        main, donor = by_label.get(spec.main), by_label.get(spec.donor)
        if main is None or donor is None or main.id not in mains:
            refused = ValidationReason.RECOMBINATION_PARENT_UNKNOWN
        else:
            loci = crossable(cross := Cross(main, donor), schema)
            take = {locus: 1 for locus in loci if locus.name in spec.from_donor}
            if 0 < len(take) <= most_donated(len(loci)):
                out.append(children.child(cross, take=take, changes_description=described, built_from=built_from))
                continue
            refused = ValidationReason.RECOMBINATION_TAKE_OUT_OF_RANGE
        value = f"{spec.main}+{spec.donor}: {', '.join(spec.from_donor)}"
        failure = ValidationFailure(axis="recombinations", value=value, reason=refused)
        on = main if main is not None and main.id in mains else parent
        out.append(children.child([on], failures=[failure], changes_description=described, built_from=built_from))
    return out


async def distil_critique(ctx: NodeContext, generate_row: str) -> Critique:
    """Of the round *ctx* stands on, whether the round adapts or a later walk re-runs it; the readout a dict so persistence does not drag Pydantic into the domain serialization path, the notes left on the call that wrote them."""
    view = PotterView(ctx, ctx.slice(Ladder), generate_row)
    notes_chars, asks = critique_working(view)
    axes, words = ", ".join(critique_axes(view)), str(CRITIQUE_LENGTH.words)
    filled = DispatchHub.fill(view, critique_axes=axes, sentence_words=words, **asks)
    reply = critique_response_model(frozenset(clustered_sample_ids(view)), notes_chars=notes_chars)
    result = await ctx.read(Calls).answer(reply, filled)
    return Critique(readout=cast(CritiqueReadout, result.said.model_dump(exclude={"notes"})))


def offered_writes(
    overlay: Mapping[str, Mapping[str, Any]], offers: Mapping[str, Sequence[ParamOffer]], schema: PipelineSchema
) -> tuple[dict[str, dict[str, Any]], list[ValidationFailure]]:
    """*overlay* less what L1's own wire (*offers*) withheld, refused before the bench's door: the wire is L1's offer.
    A never-axis key and a node *schema* lacks pass on, the door's to refuse; every node stays, emptied or not."""
    written: dict[str, dict[str, Any]] = {}
    withheld: list[ValidationFailure] = []
    for node, params in overlay.items():
        offered = [o.row.key for o in offers.get(node, ())]
        written[node] = {}
        for key, value in params.items():
            if schema.get_node(node) is None or never_axis(key) or key in offered:
                written[node][key] = value
            else:
                withheld.append(
                    ValidationFailure(
                        axis=f"{node}.{key}",
                        value=str(value)[:80],
                        allowed=offered,
                        reason=ValidationReason.UNKNOWN_PARAM,
                    )
                )
    return written, withheld


def parse_population(
    proposals: list[Proposal],
    parent: OptSearchPoint,
    schema: PipelineSchema,
    *,
    runtime_failures: Sequence[RuntimeFailure],
) -> list[Proposal]:
    """L1's rejections only: search space, route keys and backend placeholders are the bench's (``Children.child``); shots are judged on the wire (``l1.py``), where demo ids still exist."""
    parsed: list[Proposal] = []
    for cp in proposals:
        pipeline_overlay = cp.overlay
        opt_sp = cp.individual
        merged_pp = overlaid(parent.pipeline_params, pipeline_overlay, schema)
        # The DELTA, never the child's whole prompt: an inherited field was not proposed.
        prompt_edit = candidate_delta(opt_sp, parent).prompt
        failures = [
            *l1_prompt_fields_open(prompt_edit, pipeline_schema=schema),
            *l1_text_free_of_markup(prompt_edit, parent.loci()),
        ]
        if pipeline_overlay:
            # The DELTA, unlike the placeholder check below: these convict what was PROPOSED.
            failures += [
                *l1_config_not_in_runtime_failures(
                    pipeline_overlay, runtime_failures=runtime_failures, pipeline_params=merged_pp
                ),
                *l1_prose_within_ceiling(pipeline_overlay, schema=schema),
            ]
        # A replayed proposal already carries them: the bench banks the walk's arms validated.
        failures = [vf for vf in failures if vf not in cp.validation_failures]
        if failures:
            cp = cp.model_copy(update={"validation_failures": [*cp.validation_failures, *failures]})
        parsed.append(cp)
    return parsed


def l1_readout(generation: L1Generation) -> L1Readout:
    """Called once every reject posture has read *generation*: the yield is counted here alone."""
    rejected = Counter(
        fatal[0].reason for cp in generation.proposals if (fatal := fatal_validation_failures(cp.validation_failures))
    )
    proposed = len(generation.proposals)
    return L1Readout(
        l1_yield=(proposed - rejected.total()) / proposed if proposed else None,
        l1_proposed=proposed,
        l1_rejected=dict(rejected),
        l1_parse_failure=generation.parse_failure,
        l1_parse_fault=generation.parse_fault,
    )


async def propose_l1_population(ctx: NodeContext) -> Proposals:
    view = PotterView(ctx, ctx.slice(Ladder), ctx.node)
    lineage, target = view.lineage, view.target
    generation = await l1_generate(view)
    checked = detect_invariants(generation.proposals, lineage.parent)
    parsed = parse_population(checked, lineage.parent, view.pipeline_schema, runtime_failures=target.runtime_failures())
    generation = replace(generation, proposals=parsed)
    ctx.emit(l1_readout(generation))
    return Proposals(proposals=generation.proposals)


RoundOneVerdict = Literal["healthy", "degraded", "broken", "unknown"]


def review_reading(
    rounds: list[Round], audits: list[RoundAudit | None], *, context_object: list[str], l1_row: str, l2_row: str | None
) -> ReviewReading:
    """``None`` on a rate is NOT MEASURED, never 0.0 or 1.0: a rate over zero checks is no clean bill."""
    l1_checks, l2_checks = _behavior_per_round(rounds, audits, context_object, l1_row, l2_row)
    yields = [y for r in rounds if (y := r.closed_state.output(L1Readout).l1_yield) is not None]
    top_lifts = _top_lifts(rounds)
    stagnation = max((rounds_without_advance(rounds[: i + 1]) for i in range(len(rounds))), default=0)
    verdict = _compute_round_1_verdict(rounds, round_1_behavior=l1_checks[0] if l1_checks else [])
    return ReviewReading(
        checks=l1_checks,
        verdict=ReviewStat("round-1 conformance", verdict),
        stats=(
            ReviewStat("yield_rate", sum(yields) / len(yields) if yields else None, ".2f"),
            ReviewStat("top_lift_mean", sum(top_lifts) / len(top_lifts) if top_lifts else None, "+.4f"),
            ReviewStat("behavior_pass_rate", _behavior_pass_rate(l1_checks), ".2f"),
            ReviewStat("l2_behavior_pass_rate", _behavior_pass_rate(l2_checks), ".2f"),
            ReviewStat("stagnation_max", stagnation),
            # A round's L2 checks are empty exactly where L2 did not fire (`_behavior_per_round`).
            ReviewStat("l2_fires", sum(1 for checks in l2_checks if checks)),
        ),
    )


def yield_facts(round_result: Round) -> list[OptimizerFact]:
    state = round_result.closed_state.output(L1Readout)
    if not state.l1_rejected:
        return []
    live = state.l1_proposed - sum(state.l1_rejected.values())
    bits = ", ".join(
        f"{n} {COLLAPSE_WORDS.get(reason, reason.replace('_', ' '))}" for reason, n in state.l1_rejected.items()
    )
    text = f"{live}/{state.l1_proposed} ({bits})"
    return [stat_fact("l1_yield", "L1 yield", text, state.l1_yield)]


def targets_facts(round_result: Round) -> list[OptimizerFact]:
    text = " · ".join(
        f"{round_result.arms[key].label} {len(on.right)} of {asked}"
        for key, on in round_result.on_targets.items()
        if (asked := len(on.right) + len(on.wrong))
    )
    return [stat_fact("on_targets", "Right on the rows it was written for", text, None)] if text else []


def critique_facts(round_result: Round) -> list[OptimizerFact]:
    if not (critique := format_l1_critique_for_prompt(round_result.closed_state.feedback())):
        return []
    return [note_fact("critique", "Critique", critique)]


def _behavior_per_round(
    rounds: list[Round], audits: list[RoundAudit | None], context_object: list[str], l1_row: str, l2_row: str | None
) -> tuple[list[list[CheckResult]], list[list[CheckResult]]]:
    l1_out: list[list[CheckResult]] = []
    l2_out: list[list[CheckResult]] = []
    prior_audits: list[RoundAudit] = []
    for round_data, audit in zip(rounds, audits, strict=True):
        # The critique its opening wrote off the round before, which its generator read.
        read_critique = round_data.closed_state.feedback() or {}
        clusters = tuple(frozenset(c["sample_ids"]) for c in read_critique.get("failure_highlights", []))
        if audit is None:
            l1_out.append([])
            l2_out.append([])
            continue
        ctx = ValidatorContext(
            l1_row=l1_row,
            l2_row=l2_row,
            clusters=clusters,
            prior_rounds=list(prior_audits),
            context_object=context_object,
            groundings={
                item.item: arm.individual.lineage.evidence_grounding
                for arm in round_data.proposed.values()
                for item in arm.built_from
                if item.node == l1_row
            },
        )
        l1_out.append(run_all_checks(audit, ctx))
        l2_out.append(run_all_l2_checks(audit, ctx))
        prior_audits.append(audit)
    return l1_out, l2_out


def _compute_round_1_verdict(rounds: list[Round], *, round_1_behavior: list[CheckResult]) -> RoundOneVerdict:
    """Conformance only: yield and lift are confounded by the dataset's headroom."""
    if not rounds:
        return "unknown"

    parse_failure = rounds[0].closed_state.output(L1Readout).l1_parse_failure
    if parse_failure == PARSE_FAILURE_MALFORMED:
        return "broken"
    # What remains is TOOLING: the verdict is a CHARGE against the prompt, and this round earns none.
    if parse_failure is not None:
        return "unknown"
    # Zero failures out of ZERO checks is not ``healthy``.
    if not round_1_behavior:
        return "unknown"

    failed_total = sum(1 for c in round_1_behavior if c.passed is False)
    if failed_total >= 2:
        return "broken"
    if failed_total == 0:
        return "healthy"
    return "degraded"


def _top_lifts(rounds: list[Round]) -> list[float]:
    tops: list[float] = []
    for r in rounds:
        lifts = [
            pair.headline.estimate.value
            for key in r.proposed
            if (pair := r.vs_reference(key)) is not None and pair.state is ReadingState.READ
        ]
        if lifts:
            tops.append(max(lifts))
    return tops


def _behavior_pass_rate(behavior_results: list[list[CheckResult]]) -> float | None:
    judged = [c.passed for checks in behavior_results for c in checks if c.passed is not None]
    return sum(judged) / len(judged) if judged else None
