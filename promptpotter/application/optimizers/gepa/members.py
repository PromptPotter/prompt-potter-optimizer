"""GEPA's node members; every ``Alg.`` reference is arXiv 2507.19457's."""

import random
from collections.abc import Mapping, Sequence
from typing import Annotated, ClassVar

from pydantic import Field

from promptpotter.application import optimizer_contract
from promptpotter.application.optimizer_contract import (
    Calls,
    Children,
    ClosingRound,
    CycleRead,
    ElectsOnKnobs,
    Lineage,
    MeasuredRound,
    NodeContext,
    Parent,
    PromptArity,
    Proposals,
    Ranking,
    Replay,
    RoundPanel,
    RoundSamples,
    SelectedOptimizer,
    Target,
)
from promptpotter.application.optimizers.fence import UntrustedText, fence_untrusted
from promptpotter.application.optimizers.race import Race, StageGate
from promptpotter.application.optimizers.rewrite import ReplyForm, Rewrite, shown
from promptpotter.application.optimizers.round_values import mean_on, round_samples, stat_fact
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.row_diagnostics import cell_feedback
from promptpotter.domain.arms import Measured
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.optimizer_state import StatePart, StateSlice
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.records.decision import DecisionInputs
from promptpotter.domain.round import OptimizerFact, walked_labels
from promptpotter.domain.scoring import CellSheet, GradedCell, GradedParts
from promptpotter.domain.strict_model import StrictModel


class ParetoSet(StateSlice, kind="pareto_set"):
    # Sample keys, in the order every round walks them; seeded at run init (`Minibatch.seed`).
    keys: list[str] = Field(default_factory=list)


class ParetoScores(StateSlice, kind="pareto_scores"):
    # By id then sample key, in the population's order; empty on the origin's document: round 1 seats it.
    scores: dict[str, dict[str, float]] = Field(default_factory=dict)
    # Drawn at each round's close; ``None`` until round 1 closes, the origin being the only parent.
    parent_id: str | None = None


class ReflectionModules(StateSlice, kind="reflection_modules"):
    """A child takes its parent's advanced pointer (the reference's `RoundRobinReflectionComponentSelector`)."""

    # By candidate id, an index into the chain's prompt nodes; absent is the first.
    modules: dict[str, int] = Field(default_factory=dict)


def _example(n: int, cell: GradedCell, parts: GradedParts) -> str:
    # The reference implementation's layout: the paper shows only a placeholder.
    facts = cell.facts
    trace = facts.pipeline.reasoning_trace
    outputs = (
        f"### reasoning\n{trace.strip()}\n\n### answer\n{facts.predicted.strip()}" if trace else facts.predicted.strip()
    )
    return (
        f"# Example {n}\n## Inputs\n{facts.query.strip()}\n\n"
        f"## Generated Outputs\n{outputs}\n\n## Feedback\n{cell_feedback(cell, parts)}"
    )


class CandidateRefused(DecisionInputs, kind="candidate_refused"):
    arm: str
    ungraded: list[str]


class MinibatchKnobs(StrictModel):
    size: Annotated[int, Knob(Estimand.SEARCH, Estimand.STOPPING)] = Field(
        ge=1,
        description="b: the feedback-set cells a round runs its parent on for the reflection to "
        "read, and tests the child on before the Pareto set scores it.",
    )
    pareto_size: Annotated[int, Knob(Estimand.SELECTION)] = Field(
        ge=1,
        description="The Pareto set: the search-split cells, first in bank order, every accepted "
        "child is scored on and the candidates are ranked by; minibatches are drawn from the "
        "rest, the feedback set.",
    )


class Minibatch(optimizer_contract.Sampler):
    name: str = "minibatch"
    kind: ClassVar[NodeKind] = NodeKind.SAMPLER
    knobs: ClassVar[type[StrictModel]] = MinibatchKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({ParetoSet})
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({ParetoSet})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Replay})
    size_knob: ClassVar[str | None] = None

    def drawn(self, knobs: MinibatchKnobs, search: int, _pipeline: str) -> optimizer_contract.DrawSize:
        fits = search - knobs.pareto_size >= knobs.size
        return optimizer_contract.DrawSize(cells=knobs.size + knobs.pareto_size if fits else 0, block_size=knobs.size)

    def seed(self, ctx: NodeContext, pool: list[Sample]) -> None:
        """Alg. 1 line 1, once per cycle: the Pareto set is the split's first cells, where the rest
        holds a minibatch (`drawn` sizes a split that does not to no walk)."""
        knobs = ctx.knobs(MinibatchKnobs)
        if len(pool) - knobs.pareto_size >= knobs.size:
            ctx.put(ParetoSet(keys=[s.key for s in pool[: knobs.pareto_size]]))

    def draw(self, ctx: NodeContext, pool: list[Sample]) -> RoundSamples:
        knobs, keys = ctx.knobs(MinibatchKnobs), ctx.slice(ParetoSet).keys
        by_key = {s.key: s for s in pool}
        if not keys:
            raise ValueError(
                f"minibatch: run init seeded no Pareto set, the search split's {len(pool)} rows "
                f"holding no minibatch of {knobs.size} beside {knobs.pareto_size}"
            )
        if missing := [key for key in keys if key not in by_key]:
            raise ValueError(f"minibatch: {len(missing)} Pareto-set cells left the search split")
        pareto = [by_key[key] for key in keys]
        held = {s.key for s in pareto}
        feedback = [s for s in pool if s.key not in held]
        batch = ctx.read(Replay).rng().sample(feedback, knobs.size)
        return round_samples([*batch, *pareto], knobs.size)


def _reply_form(form: str) -> str:
    """What the solver is sent beside the instruction shown, which App. C's template has no slot for."""
    return f"\n\nThe assistant is always sent this text too. It is fixed: do not restate or contradict it.\n```\n{form}\n```"


class GepaReflect(Rewrite):
    """Alg. 1 lines 7-12; its module is the parent's next prompt node, round-robin per lineage (the reference's default selector)."""

    name = "gepa_reflect"
    prompt_arity: ClassVar[PromptArity] = "each"
    proposes: ClassVar[optimizer_contract.Proposing] = "opens"
    form: ClassVar[ReplyForm] = "fence"
    fills: ClassVar[frozenset[str]] = frozenset({"current_instruction", "reply_form", "examples"})
    asks_task: ClassVar[bool] = False
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({ParetoScores, ReflectionModules})
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({ReflectionModules})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Calls, Children, Parent, Lineage, RoundPanel, Target})

    def arms(self, _selected: SelectedOptimizer) -> int:
        return 1

    def parent_read(self, panel: optimizer_contract.DrawSize) -> int:
        return panel.block_size

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        candidates = ctx.slice(ParetoScores)
        parent_id = candidates.parent_id
        # A lineage no longer scored keeps no pointer.
        held = {cid: at for cid, at in ctx.slice(ReflectionModules).modules.items() if cid in candidates.scores}
        lineage = ctx.read(Lineage)
        parent = lineage.parent if parent_id is None else next(ind for ind in lineage.population if ind.id == parent_id)
        modules = ctx.read(Target).schema.prompt_nodes()
        at = held.get(parent.id, 0) % len(modules)
        node = modules[at]
        rows = await ctx.read(Parent).measure(parent.id, ctx.read(RoundPanel).block())
        parts = rows.evaluator.graded_parts
        examples = "\n\n".join(_example(n, row, parts) for n, row in enumerate(rows, start=1))
        calls = ctx.read(Calls)
        instruction, form = shown(ctx, parent, node), parent.reply_asked(node)
        prompt = calls.prompt().compile_prompt(
            current_instruction=instruction,
            reply_form="" if not form or form in instruction else _reply_form(form),
            examples=fence_untrusted(UntrustedText(examples)),
        )
        label = walked_labels(lineage.rounds)[parent.id]
        proposal = self.child(ctx, node, [parent], await calls.ask(prompt, 0), f"reflect on {label}'s {node.name}")
        advanced = (at + 1) % len(modules)
        ctx.put(ReflectionModules(modules={**held, parent.id: advanced, proposal.individual.id: advanced}))
        return optimizer_contract.Proposals(proposals=[proposal])


def pareto_frequencies(candidates: Mapping[str, Mapping[str, float]], pareto_set: Sequence[str]) -> dict[str, int]:
    """Alg. 2 lines 2-13; dominated as the REFERENCE IMPLEMENTATION reads it: every cell it leads, another survivor leads too."""
    cell_tops: list[set[str]] = []
    for key in pareto_set:
        scored = {cid: scores[key] for cid, scores in candidates.items() if key in scores}
        if scored:
            top = max(scored.values())
            cell_tops.append({cid for cid, score in scored.items() if score == top})
    aggregate = {cid: mean_on(scores) for cid, scores in candidates.items()}
    leading = [cid for cid in candidates if any(cid in tops for tops in cell_tops)]
    ranked = sorted(leading, key=lambda cid: aggregate[cid])
    dominated: set[str] = set()
    removed = True
    while removed:
        removed = False
        for y in ranked:
            if y in dominated:
                continue
            others = set(ranked) - dominated - {y}
            if all(tops & others for tops in cell_tops if y in tops):
                dominated.add(y)
                removed = True
                break
    return {cid: sum(cid in tops for tops in cell_tops) for cid in leading if cid not in dominated}


def draw_parent(candidates: Mapping[str, Mapping[str, float]], pareto_set: Sequence[str], rng: random.Random) -> str:
    frequency = pareto_frequencies(candidates, pareto_set)
    ids = list(frequency)
    return rng.choices(ids, weights=[frequency[cid] for cid in ids])[0]


class Pareto(optimizer_contract.RankingSelector):
    name: str = "pareto"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({ParetoSet, ParetoScores})
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({ParetoScores})
    knobs: ClassVar[type[StrictModel]] = ElectsOnKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Replay})

    def elects_on(self, selected: SelectedOptimizer, _graded: GradedParts) -> str:
        return selected.knobs_of(self.name, ElectsOnKnobs).elects_on

    def round_facts(self, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        banked, adopted = closing.round.closed_state, closing.round.election.adopted
        scores, pareto_set = banked.slice(ParetoScores).scores, banked.slice(ParetoSet).keys
        if closing.round.round > 0 and adopted is not None and adopted.arm not in scores:
            part = compile_expression(selected.knobs_of(self.name, ElectsOnKnobs).elects_on, source="pareto.elects_on")
            short = len(set(pareto_set) - part.cells(closing.round.rows(adopted.arm)).keys())
            said = f"held: {short} of the incumbent's {len(pareto_set)} Pareto cells ungraded"
            return [stat_fact("pareto_front", "Pareto front", said, None)]
        if not scores:
            return []
        arms = closing.round.proposed.values()
        accepted = sum(1 for arm in arms if isinstance(arm, Measured))
        rejected = optimizer_contract.eliminated_arms(closing.round)
        leading = len(pareto_frequencies(scores, pareto_set))
        return [
            stat_fact("minibatch", "Minibatch", f"{accepted} accepted · {rejected} rejected", accepted),
            stat_fact("pareto_front", "Pareto front", f"{leading} of {len(scores)} scored", leading),
        ]

    def adopted_cells(self, _ctx: NodeContext, panel: RoundSamples, _rows: Mapping[ArmKey, CellSheet]) -> list[Sample]:
        return panel.cells[panel.block_size :]

    def adopted_read(self, panel: optimizer_contract.DrawSize) -> int:
        return panel.cells - panel.block_size

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking:
        pareto_set = ctx.slice(ParetoSet).keys
        candidates = dict(ctx.slice(ParetoScores).scores)
        lineage, replay = ctx.read(Lineage), ctx.read(Replay)
        kept = [ind for ind in lineage.population if ind.id in candidates]
        offered = [(measured.arms[key].individual, measured.rows[key]) for key in measured.electable]
        incumbent = measured.adopted.individual
        if incumbent.id not in candidates:
            offered.insert(0, (incumbent, measured.adopted.rows))
        arms: dict[ArmKey, float] = {}
        part = compile_expression(ctx.knobs(ElectsOnKnobs).elects_on, source="pareto.elects_on")
        for ind, sheet in offered:
            graded = part.cells(sheet)
            # An aggregate over fewer cells is no aggregate, for the seat as for every child.
            if ungraded := [key for key in pareto_set if key not in graded]:
                replay.decide(CandidateRefused(arm=ind.id, ungraded=ungraded), False)
                continue
            scores = {key: graded[key] for key in pareto_set}
            if ind.id != incumbent.id:
                arms[ArmKey(ind.id)] = mean_on(scores)
                # No child enters the pool ahead of the incumbent it would be crowned over.
                if incumbent.id not in candidates:
                    continue
            if ind.id not in candidates:
                kept.append(ind)
            candidates[ind.id] = scores
        parent_id = draw_parent(candidates, pareto_set, replay.rng()) if candidates else None
        ctx.put(ParetoScores(scores=candidates, parent_id=parent_id))
        seated = incumbent.id in candidates
        return Ranking(
            standing={ArmKey(cid): mean_on(scores) for cid, scores in candidates.items()} if seated else {},
            arms=arms,
            ranked=kept,
        )


MEMBERS = (Minibatch(), GepaReflect(), Race(StageGate), Pareto())
