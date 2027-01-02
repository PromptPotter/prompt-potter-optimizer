import json
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any, cast

from promptpotter.application.optimizer_contract import Calls, Children, Lineage, NodeContext, Proposals
from promptpotter.application.optimizers.potter.behavior_checks import l2_checks
from promptpotter.application.optimizers.potter.dispatch.bundle import MARKUP, SETTINGS_MOST, WRITER_ON_CUT
from promptpotter.application.optimizers.potter.dispatch.facade import DispatchHub, PotterView
from promptpotter.application.optimizers.potter.dispatch.injections.layer_state import (
    critique_axes,
    format_l1_critique_for_prompt,
)
from promptpotter.application.optimizers.potter.dispatch.injections.panels import (
    clustered_sample_ids,
    critique_working,
    writer_asks,
)
from promptpotter.application.optimizers.potter.dispatch.param_offers import ParamOffer, param_offers
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    CRITIQUE_LENGTH,
    MECHANISM_LENGTH,
    critique_response_model,
)
from promptpotter.application.optimizers.potter.knobs import L1GenerateKnobs
from promptpotter.application.optimizers.potter.records import L1Readout, L2Memory, Ladder, Recombination
from promptpotter.application.optimizers.potter.validators import (
    detect_invariants,
    l1_config_not_in_runtime_failures,
    l1_prose_within_ceiling,
    l1_shots_in_demo_pool,
    l1_text_free_of_markup,
)
from promptpotter.application.optimizers.rewrite import ELEMENT_TAG, fenced, out_of_form, tag_blocks
from promptpotter.application.optimizers.round_values import note_fact, stat_fact
from promptpotter.application.optimizers.variation.members import Cross, crossable, most_donated
from promptpotter.domain.arms import Proposal
from promptpotter.domain.failures import (
    COLLAPSE_WORDS,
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
from promptpotter.domain.pipeline_schema import PipelineNode, PipelineSchema, never_axis
from promptpotter.domain.pool import DemoPool
from promptpotter.domain.round import OptimizerFact, Round, walked_labels
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.shared.answer_text import truncate
from promptpotter.shared.bounded_parse import parse_bounded


def _beside(raw: str, tag: str) -> str:
    """The last `<tag>` block of a reply outside its elements; empty where it wrote none."""
    found = re.findall(rf"<{tag}>(.*?)</{tag}>", tag_blocks(raw, ELEMENT_TAG)[1], re.DOTALL)
    return found[-1].strip() if found else ""


def _written_elements(
    view: PotterView, node: PipelineNode, raw: str
) -> tuple[dict[Locus, str], list[ValidationFailure]]:
    """The elements a reply writes on *node*, the last block of a name standing, and what of them is refused."""
    if not (blocks := tag_blocks(raw, ELEMENT_TAG)[0]):
        return {}, [out_of_form(view.ctx, raw)]
    held, opened = view.lineage.parent.prompt(node.name).fields, view.open_elements(node)
    written: dict[Locus, str] = {}
    failures: list[ValidationFailure] = []
    # Its panels head an element by its address, so a reply may name it by either.
    for name, text in {name.removeprefix(f"{node.name}."): text for name, text in blocks}.items():
        at, declared = Locus(node.name, name), name in node.prompt_fields
        if name not in opened and (declared or not node.takes_element(name)):
            reason = ValidationReason.FORBIDDEN_AXIS if declared else ValidationReason.ELEMENT_NAME_REFUSED
            failures.append(ValidationFailure(axis=at.name, value=text[:300], allowed=opened, reason=reason))
        elif declared and not text and name in held:
            reason = ValidationReason.DECLARED_ELEMENT_EMPTIED
            failures.append(ValidationFailure(axis=at.name, value=text, reason=reason))
        else:
            written[at] = text
    return written, failures


def _settings(raw: str) -> dict[str, dict[str, Any]]:
    """The reply's `<settings>` by node, a null no write; a ``ValueError`` where they are no such object."""
    if not (said := _beside(raw, "settings")):
        return {}
    read = parse_bounded(json.loads, (fenced(said) or [said])[-1])
    if not isinstance(read, dict) or not all(isinstance(params, dict) for params in read.values()):
        raise ValueError("no object of params by node")
    return {node: {k: v for k, v in params.items() if v is not None} for node, params in read.items()}


def _written_settings(
    view: PotterView, raw: str, key_of: Mapping[int, str]
) -> tuple[dict[str, dict[str, Any]], dict[Locus, list[str]], list[ValidationFailure]]:
    """The settings overlay a reply writes, the shots it picks by the DEMO POOL panel's ids, and what of either is refused."""
    try:
        said = _settings(raw)
    except ValueError:
        axis, value = f"{view.ctx.node}.settings", _beside(raw, "settings")[:300]
        return {}, {}, [ValidationFailure(axis=axis, value=value, reason=PARSE_FAILURE_MALFORMED)]
    picked = {node: params.pop(SHOTS_KEY) for node, params in said.items() if SHOTS_KEY in params}
    shots = {
        # What is no id is in no pool.
        node: [i if isinstance(i, int) else -1 for i in (ids if isinstance(ids, list) else [ids])]
        for node, ids in picked.items()
    }
    schema, runs = view.pipeline_schema, view.lineage.parent.pipeline_params
    written, failures = offered_writes(moved_writes(runs, said, schema), param_offers(schema), schema)
    moved = [f"{n}.{k}" for n, held in written.items() for k in held]
    if view.written_node is None and len(moved) > SETTINGS_MOST:
        over, most = ", ".join(moved)[:300], [f"at most {SETTINGS_MOST} settings"]
        reason = ValidationReason.OVER_CEILING
        failures.append(ValidationFailure(axis=f"{view.ctx.node}.settings", value=over, allowed=most, reason=reason))
    failures += l1_shots_in_demo_pool(shots, demo_ids=key_of.keys(), k_max=view.generate.k_max)
    loci = {Locus(node, SHOTS_KEY): [key_of[i] for i in ids if i in key_of] for node, ids in shots.items()}
    return written, loci, failures


async def _generated(view: PotterView) -> tuple[list[Proposal], ValidationReason | None]:
    """The round's children, each reply one, and why no reply of it was in form."""
    ctx, parent, node = view.ctx, view.lineage.parent, view.written_node
    filled = replace(DispatchHub.fill(view, **writer_asks(view)._asdict()), on_cut=WRITER_ON_CUT)
    raws = await ctx.read(Calls).ask_each(dict.fromkeys(range(ctx.knobs(L1GenerateKnobs).n_variants), filled))
    children, key_of = ctx.read(Children), {s.id: s.key for s in ctx.drawn(DemoPool)}
    population: list[Proposal] = []
    unread: list[ValidationReason] = []
    for raw in raws:
        text, refused = ({}, []) if node is None else _written_elements(view, node, raw.said)
        unread += [vf.reason for vf in refused if vf.reason in (PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING)]
        overlay, shots, failures = _written_settings(view, raw.said, key_of)
        # Later prompts quote it bare.
        change = " ".join(MARKUP.sub(" ", _beside(raw.said, "change")).split())
        population.append(
            children.child(
                [parent],
                overlay=overlay,
                failures=[*refused, *failures],
                prompt_loci={**text, **shots},
                changes_description=truncate(change, MECHANISM_LENGTH.cut),
                built_from=[raw.item()],
            )
        )
    # What L2's last fire named for this round, L1 the node that adds it.
    l2 = ctx.slice(L2Memory)
    hosted = l2.recombinations if l2.for_round == view.round_num else []
    population += _recombined(children, hosted, view.lineage, view.pipeline_schema, parent)
    return population, unread[0] if len(unread) == len(raws) else None


def _recombined(
    children: Children, specs: Sequence[Recombination], lineage: Lineage, schema: PipelineSchema, parent: OptSearchPoint
) -> list[Proposal]:
    """Each spec a child of its main, a population member, and its donor, any other measured
    individual, both by label, the donor giving the loci it names: from one to `most_donated` of
    those the two differ on. A spec failing any of these is a refused child of its main (else the
    round's *parent*) saying which."""
    labels = walked_labels(lineage.rounds)
    by_label = {labels[individual.id]: individual for individual in lineage.measured()}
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
    """*overlay* less what the catalogue (*offers*) withheld, refused before the bench's door: the catalogue is L1's offer.
    A never-axis key and a node *schema* lacks pass on, the door's to refuse; every node stays, emptied or not."""
    written: dict[str, dict[str, Any]] = {}
    withheld: list[ValidationFailure] = []
    for node, params in overlay.items():
        offered = [o.key for o in offers.get(node, ())]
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
    """L1's rejections only: search space, route keys and backend placeholders are the bench's (``Children.child``); shots are judged as the reply is read, where demo ids still exist."""
    parsed: list[Proposal] = []
    for cp in proposals:
        pipeline_overlay = cp.overlay
        opt_sp = cp.individual
        merged_pp = overlaid(parent.pipeline_params, pipeline_overlay, schema)
        # The DELTA, never the child's whole prompt: an inherited field was not proposed.
        failures = l1_text_free_of_markup(candidate_delta(opt_sp, parent).prompt, parent.loci())
        if pipeline_overlay:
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


def l1_readout(proposals: Sequence[Proposal], parse_failure: ValidationReason | None) -> L1Readout:
    """Called once every reject posture has read *proposals*: the yield is counted here alone."""
    rejected = Counter(
        fatal[0].reason for cp in proposals if (fatal := fatal_validation_failures(cp.validation_failures))
    )
    proposed = len(proposals)
    return L1Readout(
        l1_yield=(proposed - rejected.total()) / proposed if proposed else None,
        l1_proposed=proposed,
        l1_rejected=dict(rejected),
        l1_parse_failure=parse_failure,
    )


async def propose_l1_population(ctx: NodeContext) -> Proposals:
    """Under the round's knobs and call settings, L2's steer laid."""
    view = PotterView(ctx, ctx.slice(Ladder), ctx.node)
    parent = view.lineage.parent
    population, parse_failure = await _generated(view)
    checked = detect_invariants(population, parent)
    parsed = parse_population(checked, parent, view.pipeline_schema, runtime_failures=view.target.runtime_failures())
    ctx.emit(l1_readout(parsed, parse_failure))
    return Proposals(proposals=parsed)


def review_facts(
    rounds: Sequence[Round], audits: Sequence[RoundAudit | None], l2_row: str | None
) -> list[OptimizerFact]:
    """The review of the line's searched *rounds* through this close. The round carries it because each stat folds the
    line through it, so the last standing close is the cycle's reading at any stop or cut."""
    if not rounds:
        return []
    checked = [l2_checks(audit, l2_row) for audit in audits]
    yields = [y for r in rounds if (y := r.closed_state.output(L1Readout).l1_yield) is not None]
    return [
        _mean("yield_rate", "candidates fit to measure", yields, ".0%"),
        _mean("top_lift_mean", "best lift of a round, on average", _top_lifts(rounds), "+.4f"),
        _mean("l2_behavior_pass_rate", "L2 checks passed", [float(ok) for checks in checked for ok in checks], ".0%"),
        _count(
            "stagnation_max",
            "most rounds in a row with no advance",
            max(rounds_without_advance(rounds[: i + 1]) for i in range(len(rounds))),
        ),
        # A round's L2 checks are empty exactly where L2 did not fire.
        _count("l2_fires", "rounds L2 came in", sum(1 for checks in checked if checks)),
    ]


def _mean(key: str, label: str, values: Sequence[float], spec: str) -> OptimizerFact:
    """Over none it is NOT MEASURED, a dash and no value: never 0.0 or 1.0."""
    mean = sum(values) / len(values) if values else None
    return stat_fact(key, label, "—" if mean is None else format(mean, spec), mean)


def _count(key: str, label: str, count: int) -> OptimizerFact:
    return stat_fact(key, label, str(count), float(count))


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


def critique_facts(round_result: Round) -> list[OptimizerFact]:
    if not (critique := format_l1_critique_for_prompt(round_result.closed_state.feedback())):
        return []
    return [note_fact("critique", "Critique", critique)]


def _top_lifts(rounds: Sequence[Round]) -> list[float]:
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
