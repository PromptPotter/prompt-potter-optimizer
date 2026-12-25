"""The eliminator kind: ONE race (`Race`), an entry per test it cuts on, named by its test, each
round of it raced the same way (`Test.decide`); a test differs only in its statistic, where it
files its replayable record, its priors (`p_best`) and its lock-in (`paired_t`)."""

import abc
import ast
from collections.abc import Callable, Container, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import Annotated, Any, ClassVar, Literal, TypedDict

import numpy as np
from pydantic import Field

from promptpotter.application.intelligence.rasch import (
    fit_theta,
    p_best_shares,
    responses_binary,
    responses_of,
    theta_on_ruler,
)
from promptpotter.application.optimizer_contract import (
    Bounds,
    ClosingRound,
    CycleRead,
    Eliminator,
    Lineage,
    NodeContext,
    Parts,
    Progress,
    RaceSnapshot,
    Replay,
    RoundSamples,
    Ruler,
    SelectedOptimizer,
    Target,
    eliminated_arms,
)
from promptpotter.application.optimizers.round_values import note_fact, stat_fact
from promptpotter.application.optimizers.row_policy import FieldRead, RowGround, RowKnobs, send_rows
from promptpotter.application.optimizers.variation.members import Survival, SurvivalKnobs
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.race_protocol import Decision, Trigger, View
from promptpotter.domain.arms import Elimination
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.cycle_paths import Lens
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.evaluator import ROW_SELECTIONS, PartReading, PartText
from promptpotter.domain.optimizer_state import StatePart
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phase_acts import Coupling, RowsRan
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import OptimizerFact, initial_arms, initial_round, initial_rows
from promptpotter.domain.ruler import DeltaRuler
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell, ScoringFormulaError
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.validators import StopSignal, WalkStop
from promptpotter.shared.statistics import discordant_counts
from promptpotter.shared.worded import Worded

# The row policy of a race on its sampler's order: each survivor its next block, every rows' order kept.
_SAMPLER_ORDER = RowKnobs(
    row_choice="random", refit="per_round", shape="per_candidate", dispatch="batch", read_order="launch"
)


class Race(Eliminator):
    """The eliminator member, one library entry per test, under the test's name: its row's name seeds
    the node's draws and stamps its decisions, its test (the one switch) holds every declaration
    that differs, read through."""

    # Its test's (`__init__`), or its row's once built.
    name: str = ""

    def __init__(self, test: type[Test]) -> None:
        self.name, self.test = test.name, test

    @property
    def knobs(self) -> type[StrictModel]:  # type: ignore[override]
        return self.test.knobs

    @property
    def reads(self) -> frozenset[type[StatePart]]:  # type: ignore[override]
        return self.test.reads

    @property
    def sees(self) -> frozenset[type[CycleRead]]:  # type: ignore[override]
        return self.test.sees

    @property
    def consults(self) -> frozenset[type]:
        return self.test.consults

    @property
    def abort_lenses(self) -> Mapping[str, frozenset[str]]:
        return self.test.abort_lenses

    @property
    def stop_disqualifies(self) -> bool:
        return self.test.stop_disqualifies

    kind: ClassVar[NodeKind] = NodeKind.ELIMINATOR

    def limits(self, selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        return self.test.limits(self.name, selected)

    def round_facts(self, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        return self.test.round_facts(self.name, selected, closing)

    def race(self, ctx: NodeContext, panel: RoundSamples) -> Test:
        return self.test(ctx, panel)


class Test:
    """One round's race on a test's statistic (`race_protocol.py::RoundRace`): ``decide`` cuts every
    live walk at once, never at the opening, and hands the survivors to the row policy; ``judge``
    words a stop it made, reading a decided arm BEFORE ``admit`` makes it a prior. A test pairing
    no prior keeps none, and races on its sampler's order."""

    # The library name of the race entry cutting on it (`Race`).
    name: ClassVar[str]
    knobs: ClassVar[type[StrictModel]] = StrictModel
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset()
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset()
    consults: ClassVar[frozenset[type]] = frozenset()
    abort_lenses: ClassVar[Mapping[str, frozenset[str]]] = MappingProxyType({})
    stop_disqualifies: ClassVar[bool] = True
    races_adopted: ClassVar[bool] = False
    rows: RowKnobs = _SAMPLER_ORDER
    ruler: DeltaRuler | None = None

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        self.node, self.block_size, self.n_cells = ctx.node, panel.block_size, len(panel.order)
        # The walks the last decision left racing.
        self.racing = 0

    @classmethod
    def limits(cls, _node: str, _selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        return ()

    @classmethod
    def round_facts(cls, _node: str, _selected: SelectedOptimizer, _closing: ClosingRound) -> list[OptimizerFact]:
        return []

    @property
    def n_priors(self) -> int:
        raise NotImplementedError

    @property
    def priors(self) -> Mapping[ArmKey, CellSheet]:
        return {}

    def admit(self, _key: ArmKey, _results: Sequence[GradedCell]) -> None:
        return None

    def catch_up(self, _key: ArmKey, _cells: Sequence[GradedCell]) -> None:
        return None

    @property
    def trigger(self) -> Trigger:
        return self.rows.trigger

    @property
    def rows_ran(self) -> RowsRan:
        return self.rows.rows_ran(self.ruler)

    @property
    def read(self) -> FieldRead[ArmKey] | None:
        """The field its cut last fit, which the row policy chooses on."""
        return None

    def ground(self) -> RowGround[ArmKey]:
        return RowGround(None, 0.0, None, self.block_size, {})

    def decide(self, view: View[ArmKey]) -> Decision[ArmKey]:
        stops = {} if view.opening else self.cut(view)
        self.racing = sum(key not in stops for key in view.walks)
        return send_rows(view, stops, self.read, self.rows, self.ground())

    def cut(self, view: View[ArmKey]) -> Mapping[ArmKey, StopSignal]:
        raise NotImplementedError

    def judge(self, signal: StopSignal | None, key: ArmKey, labels: Mapping[ArmKey, str]) -> Elimination | None:
        raise NotImplementedError

    def stop(self, outcome: WalkStop, gate: str, taken: int, **context: Any) -> StopSignal:
        """A stop on its sampler's blocks, in the one shape `block_context` reads back."""
        return StopSignal(
            self.node, outcome, {"gate": gate, "queries_scored": taken, "total_samples": self.n_cells, **context}
        )

    def block_context(self, signal: StopSignal) -> dict[str, Any] | None:
        """What every elimination of a stop it made names; ``None`` for another's stop."""
        if signal.check_name != self.node:
            return None
        cr = signal.check_result
        return {"gate": cr["gate"], "queries_scored": cr["queries_scored"], "total_queries": cr["total_samples"]}


class LookCells(FrozenModel):
    """The cells each side of a look held by `Sample.key`, in the order it read them: each order said once, and by side
    which order it walked and how many cells of it."""

    orders: list[list[str]]
    walked: dict[ArmKey, tuple[int, int]]

    @classmethod
    def of(cls, sides: Mapping[ArmKey, Iterable[str]]) -> LookCells:
        held = {side: list(dict.fromkeys(cells)) for side, cells in sides.items()}
        orders: list[list[str]] = []
        for cells in sorted(held.values(), key=len, reverse=True):
            if not any(order[: len(cells)] == cells for order in orders):
                orders.append(cells)
        at = {s: next(i for i, order in enumerate(orders) if order[: len(c)] == c) for s, c in held.items()}
        return cls(orders=orders, walked={side: (at[side], len(cells)) for side, cells in held.items()})

    def by_side(self) -> dict[ArmKey, list[str]]:
        return {side: self.orders[at][:n] for side, (at, n) in self.walked.items()}


class RaceRead(Replayed, kind=None):
    """What a race decided of *arm* on *text*, off the *cells* each side of the look held: the round goes on buying
    after a look, so a side named without its cells replays another read."""

    arm: ArmKey
    text: str
    cells: LookCells

    def replay(self, ctx: ReplayContext) -> bool:
        """`decided` on each side as the look held it, its rows rescored: false where a cell of it is gone, or where the
        text no longer reads."""
        held: dict[ArmKey, CellSheet] = {}
        for side, cells in self.cells.by_side().items():
            banked = ctx.round_data.rows(side)
            rows = banked.by_key()
            if any(cell not in rows for cell in cells):
                return False
            held[side] = replace(banked, cells=tuple(rows[cell] for cell in cells))
        try:
            return self.decided(held, ctx)
        except ScoringFormulaError:
            return False

    @abc.abstractmethod
    def decided(self, held: Mapping[ArmKey, CellSheet], ctx: ReplayContext) -> bool: ...


def cells_of(sides: Mapping[ArmKey, Iterable[GradedCell]]) -> LookCells:
    return LookCells.of({side: (cell.key for cell in cells) for side, cells in sides.items()})


# --- paired_t: CAPO's survival race (arXiv 2504.16005 §4) ---


class PairedTCut(RaceRead, kind="paired_t_cut"):
    """Its cells are every arm's the round had walked, `initial`'s among them. Its `reading` holds no one value (one
    cut against many rivals has none, each rival's p stays in the cut's `paired_breakdown`), only the terms every
    rival's read shares: the divisor it read."""

    reading: PartReading
    alpha: float
    survivors: int
    raced_against: list[ArmKey]
    outscored_by: list[ArmKey]

    def decided(self, held: Mapping[ArmKey, CellSheet], ctx: ReplayContext) -> bool:
        text = compile_expression(self.text, source="paired_t.beaten_on")
        line, at, made_by = ctx.line, ctx.round_data, ctx.made_initial
        if initial_round(line, at.round) == at.round:
            initial = tuple(held[key] for key in initial_arms(at.arms, made_by) if key in held)
        else:
            initial = initial_rows(line, at, made_by)
        read = (text.read(held[self.arm], rival=held[pid], initial=initial) for pid in self.raced_against)
        return sum(outscored(reading, self.alpha) for reading in read) >= self.survivors


def outscored(reading: PartReading, alpha: float) -> bool:
    """A rival outscores the arm where `beaten_on` reads under *alpha*: absent (too few shared cells) never does."""
    return reading.value is not None and reading.value < alpha


class PairedTKnobs(StrictModel):
    alpha: Annotated[float, Knob(Estimand.STOPPING)] = Field(
        gt=0.0,
        lt=1.0,
        description="Significance level `beaten_on` is read against: a rival whose p reads under it has beaten "
        "the arm. Larger → more arms read as beaten → earlier cuts.",
    )
    beaten_on: Annotated[
        str,
        Knob(Estimand.STOPPING),
        PartText(scopes=frozenset({"pair"}), answers="probability", references=frozenset({"rival", "initial"})),
    ] = Field(
        description="The probability, per rival, that the rival scores above the arm on the cells both walked "
        "(`outscored_p(x, over=rival)`, a one-sided paired t-test of a cell score x). CAPO's x charges each "
        "cell for its prompt's length over the longest initial prompt's: "
        "`fitness - 0.05 * target_prompt_chars / max(target_prompt_chars, rows=initial)`."
    )


def _unvalued(text: str, closing: ClosingRound, **initial: tuple[CellSheet, ...]) -> list[str]:
    """What each arm-by-arm term of a race's *text* reads, where no cell of the closing round's arms gives it a value:
    so the race cut nothing on it."""
    aggregates = compile_expression(text, source="a race's text").aggregates
    calls = (call for name, held in aggregates.items() if name not in initial for call in held.values())
    read = {said: compile_expression(said, source="a race's text") for said in (ast.unparse(c.args[0]) for c in calls)}
    sheets = [sheet for key in closing.round.proposed if (sheet := closing.round.rows(key))]
    return sorted(said for said, term in read.items() if sheets and not any(term.cells(s, **initial) for s in sheets))


def _beaten_on_unread(node: str, selected: SelectedOptimizer, closing: ClosingRound) -> list[str]:
    """What *node*'s `beaten_on` reads absent off the closing line, so the race cut nothing on it: the names of each
    `rows=initial` term no initial arm's cell states, else each rival term no arm's cell values (`_unvalued`)."""
    text = selected.knobs_of(node, PairedTKnobs).beaten_on
    initial = initial_rows(closing.line, closing.round, selected.initial_sources)
    held = compile_expression(text, source="beaten_on").aggregates.get("initial", {})
    terms = (compile_expression(t, source="beaten_on") for t in held)
    unstated = {name for t in terms if t.read(NO_CELLS, initial=initial).value is None for name in t.names}
    return sorted(unstated) or _unvalued(text, closing, initial=initial)


def _labels(labels: list[str], cap: int = 2) -> str:
    return ", ".join(labels[:cap]) + (f" (+{len(labels) - cap})" if len(labels) > cap else "")


class OutscoredRace(Test):
    name: ClassVar[str] = "paired_t"
    knobs: ClassVar[type[StrictModel]] = PairedTKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Bounds, Parts, Progress, Replay})
    # Cut once μ others have outscored it: it can no longer be among the μ kept.
    consults: ClassVar[frozenset[type]] = frozenset({Survival})

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        self._progress, self._replay, self._parts = ctx.read(Progress), ctx.read(Replay), ctx.read(Parts)
        knobs = ctx.knobs(PairedTKnobs)
        self._alpha, self._beaten_on = knobs.alpha, knobs.beaten_on
        self._survivors = ctx.knobs(SurvivalKnobs).size
        # The fewest cells an arm its election may take has walked (`runner/measure.py::measure_population`).
        self._floor = min(ctx.read(Bounds).elimination_n_min, self.n_cells)
        # Every arm's cells as this round walked them, a decided one's to its stop: what `rows=initial` reads live.
        self._walked: dict[ArmKey, Sequence[GradedCell]] = {}

    @classmethod
    def round_facts(cls, node: str, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        arms = closing.round.proposed
        if not arms:
            return []
        cut = eliminated_arms(closing.round)
        said = f"{cut} of {len(arms)} arms"
        if len(arms) > 1 and (unread := _beaten_on_unread(node, selected, closing)):
            said = f"{said} · beaten_on unread: {', '.join(unread)} absent"
        return [stat_fact("cut", "Cut", said, cut)]

    @property
    def n_priors(self) -> int:
        return self.racing - 1

    def admit(self, key: ArmKey, results: Sequence[GradedCell]) -> None:
        self._walked[key] = results

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        rows = {key: walk.taken for key, walk in view.walks.items()}
        self._walked.update(rows)
        stops: dict[ArmKey, StopSignal] = {}
        for cid, arm_rows in rows.items():
            rivals = sorted(pid for pid in rows if pid != cid)
            read = {
                pid: self._parts.read(self._beaten_on, cid, arm_rows, rival=rows[pid], walked=self._walked)
                for pid in rivals
            }
            # A rival sharing too few cells with it is no test of it (`outscored_p`: absent, never 0).
            tested = {pid: reading.value for pid, reading in read.items() if reading.value is not None}
            if not tested:
                continue
            # A rival's one-sided p is also P(arm beats it) as a t fiducial.
            p_best = min(tested.values())
            self._progress.race_standing(RaceSnapshot(p_best, cid, len(arm_rows), tested))
            # Uncorrected for the multiple tests, as CAPO races: a correction makes cuts rarer.
            beaten_by = sorted(pid for pid in rivals if outscored(read[pid], self._alpha))
            if len(beaten_by) >= self._survivors:
                # The terms every rival's read shares (its divisor), never a rival's own p.
                own = compile_expression(self._beaten_on, source="paired_t.beaten_on").aggregates.get("rival", {})
                shared = {k: v for k, v in read[beaten_by[0]].terms.items() if k not in own}
                stops[cid] = self.stop(
                    "eliminated",
                    "outscored",
                    len(arm_rows),
                    raced_against=rivals,
                    outscored_by=beaten_by,
                    p_best=p_best,
                    paired_breakdown=tested,
                    cells=cells_of(self._walked),
                    reading=PartReading(value=None, terms=shared),
                )
        left = [cid for cid in rows if cid not in stops]
        if len(left) <= self._survivors and all(len(rows[cid]) >= self._floor for cid in left):
            for cid in left:
                if len(rows[cid]) < self.n_cells:
                    stops[cid] = self.stop(
                        "locked_in", "settled", len(rows[cid]), raced_against=sorted(pid for pid in rows if pid != cid)
                    )
        return stops

    def judge(self, signal: StopSignal | None, key: ArmKey, labels: Mapping[ArmKey, str]) -> Elimination | None:
        if signal is None or (context := self.block_context(signal)) is None:
            return None
        cr = signal.check_result

        def walk_order(keys: list[ArmKey]) -> list[ArmKey]:
            return [key for key in labels if key in keys]

        context["block"] = -(-cr["queries_scored"] // self.block_size)
        context["blocks"] = -(-cr["total_samples"] // self.block_size)
        context["raced_against"] = walk_order(cr["raced_against"])
        where = f"at block {context['block']}/{context['blocks']} (q{cr['queries_scored']}/{cr['total_samples']})"
        if signal.outcome != "eliminated":
            reason = f"settled {where}: {self._survivors} or fewer left racing"
            return Elimination(reason=reason, context=context)
        self._replay.decide(
            PairedTCut(
                text=self._beaten_on,
                reading=cr["reading"],
                arm=key,
                cells=cr["cells"],
                alpha=self._alpha,
                survivors=self._survivors,
                raced_against=cr["raced_against"],
                outscored_by=cr["outscored_by"],
            ),
            True,
        )
        context["outscored_by"] = walk_order(cr["outscored_by"])
        outscored, raced = context["outscored_by"], context["raced_against"]
        named = _labels([labels[k] for k in outscored])
        reason = f"outscored {where} by {len(outscored)} of {len(raced)}: {named}"
        return Elimination(reason=reason, context=context)


# --- stage_gate: GEPA's minibatch gate (arXiv 2507.19457, Alg. 1 lines 13-14), a cascade of stage texts ---


class StageRead(RaceRead, kind="stage_gate"):
    """One stage of the gate read on the cells an arm had walked, against the arm it names *over* where its text reads
    a reference."""

    # 1-based: the blocks the arm had walked.
    stage: int
    over: ArmKey | None
    reading: PartReading

    def decided(self, held: Mapping[ArmKey, CellSheet], _ctx: ReplayContext) -> bool:
        text = compile_expression(self.text, source=f"stage {self.stage}")
        references = {} if self.over is None else dict.fromkeys(text.aggregates, held[self.over])
        return stage_passed(text.read(held[self.arm], **references))


def stage_of(stages: Sequence[str], walked: int, block_size: int) -> tuple[int, str] | None:
    """The stage an arm that has walked *walked* cells is read at, and its text; none past the last stage."""
    stage = max(1, -(-walked // block_size))
    return None if stage > len(stages) else (stage, stages[stage - 1])


def stage_passed(reading: PartReading) -> bool:
    """A stage is a flag: absent reads failed, never passed."""
    return reading.value is not None and bool(reading.value)


class StageGateKnobs(StrictModel):
    stages: Annotated[
        list[str],
        Knob(Estimand.STOPPING),
        PartText(scopes=frozenset({"rows", "pair"}), answers="flag", references=frozenset({"parent"})),
    ] = Field(
        min_length=1,
        description="One flag of the campaign's evaluator per stage: after its i-th block an arm walks on where "
        "stages[i-1] reads true over the cells it has walked, and is cut where it reads false or absent; a walk "
        "past the last stage passed. `lift(objective, over=parent) > 0` tests it against its own parent's mean "
        "on the cells both hold; `average(objective) >= 0.6` a fixed bar. A looser stage sends more arms onto the "
        "rest of the panel, each paying its remaining cells.",
    )


class StageGate(Test):
    name: ClassVar[str] = "minibatch_gate"
    knobs: ClassVar[type[StrictModel]] = StageGateKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Parts, Replay})

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        self._replay, self._parts = ctx.read(Replay), ctx.read(Parts)
        self._stages = ctx.knobs(StageGateKnobs).stages

    @property
    def n_priors(self) -> int:
        """One where a stage reads its arm against a reference."""
        texts = (compile_expression(text, source="a stage") for text in self._stages)
        return int(any(ROW_SELECTIONS[name].scope != "rows" for text in texts for name in text.aggregates))

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        stops: dict[ArmKey, StopSignal] = {}
        for cid, walk in view.walks.items():
            if (at := stage_of(self._stages, len(walk.taken), self.block_size)) is None:
                continue
            stage, text = at
            references = dict(self._parts.references(text, cid).values())
            reading = self._parts.read(text, cid, walk.taken)
            read = StageRead(
                arm=cid,
                stage=stage,
                text=text,
                over=next(iter(references), None),
                cells=cells_of({cid: walk.taken, **references}),
                reading=reading,
            )
            if self._replay.decide(read, stage_passed(reading)):
                continue
            context = read.model_dump(mode="json", include={"stage", "text", "over", "reading"})
            stops[cid] = self.stop("eliminated", "stage_failed", len(walk.taken), **context)
        return stops

    def judge(self, signal: StopSignal | None, _key: ArmKey, _labels: Mapping[ArmKey, str]) -> Elimination | None:
        if signal is None or (context := self.block_context(signal)) is None:
            return None
        cr = signal.check_result
        terms = cr["reading"]["terms"]
        said = "; ".join(f"{t} = {held['value']:.3f} over {held['n']} cells" for t, held in terms.items())
        if not terms:
            said = "no shared cell" if cr["over"] is not None else "no graded cell"
        return Elimination(
            reason=f"failed stage {cr['stage']} q{cr['queries_scored']}/{cr['total_samples']}: {said}",
            context={
                **context,
                "n_priors": int(cr["over"] is not None),
                **{k: cr[k] for k in ("stage", "text", "over", "reading")},
            },
        )


# --- p_best: PoBB, the family-wise P(best) (`docs/methods/candidate-elimination.md`) ---

# The statistic an arm stops measuring on: ε on the field's P(best), a bound on each look, or the crown's
# e-process on its flips against the adopted, a bound on the walk.
StopsOn = Literal["p_best", "e_process", "off"]

# The stops PoBB files, one per statistic, so the ones its abort lens switches off: measurement stopped, NOT a verdict.
_GATES: dict[StopsOn, str] = {"p_best": "epsilon", "e_process": "e_process"}

ABORT_LENS_SUPPRESS: dict[str, frozenset[str]] = {"all_off": frozenset(_GATES.values())}

# The browser's picklist, keyed as the `lens=` it sends; exactly what `mask/tree_lens.py` accepts.
ABORT_LENS_LABELS: Worded[str, str] = Worded({Lens("abort", "all_off").spelling: "No early abort"})
assert set(ABORT_LENS_LABELS) == {Lens("abort", body).spelling for body in ABORT_LENS_SUPPRESS}, (
    "abort-lens vocabulary drift between ABORT_LENS_LABELS and ABORT_LENS_SUPPRESS"
)


class PoBBKnobs(RowKnobs):
    """Its first decision point is the bench's ``elimination_n_min``, which the δ ruler's warmth shares: aggression lives HERE."""

    couplings: ClassVar[tuple[Coupling, ...]] = (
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
            predicate=lambda k, _: k.stops_on == "p_best" and k.epsilon_floor > k.epsilon,
        ),
        Coupling(
            name="epsilon_at_a_tied_share",
            knobs=("epsilon",),
            relation=(
                "p_best is each member's share of one P(best) over the adopted pick and every arm standing; "
                "the shares sum to 1, so a round the adopted and k arms open is tied at 1/(k+1)."
            ),
            consequence=(
                "epsilon sits at or above the share a tied opening field holds, so an arm level with "
                "the field, its leader included, is cut once its bar ramps to epsilon."
            ),
            severity="collision",
            predicate=lambda k, f: k.stops_on == "p_best" and k.epsilon * (f.selection.arms_per_round + 1) >= 1,
        ),
        Coupling(
            name="epsilon_off_p_best",
            knobs=("epsilon", "epsilon_floor", "stops_on"),
            relation="epsilon and epsilon_floor bound P(best), the statistic stops_on=p_best cuts on.",
            consequence=(
                "an ε is set off the manifest's value, but stops_on reads another statistic (e_process: the "
                "election's bound on the arm's flips; off: none), so the setting is inert."
            ),
            severity="inert",
            predicate=lambda k, f: (
                k.stops_on != "p_best"
                and (k.epsilon, k.epsilon_floor) != (f.declared.epsilon, f.declared.epsilon_floor)
            ),
        ),
        Coupling(
            name="e_process_without_admission",
            knobs=("stops_on",),
            relation="stops_on=e_process stops an arm at K/alpha, alpha one less the admission the optimizer's selector declares.",
            consequence="this optimizer's selector declares no admission, so the bound has no alpha to stand at.",
            severity="refused",
            predicate=lambda k, f: k.stops_on == "e_process" and f.selection.admission is None,
        ),
        Coupling(
            name="stop_text_unread",
            knobs=("cuts_on", "bound_on", "stops_on"),
            relation="stops_on=p_best cuts on cuts_on and stops_on=e_process stops on bound_on, each on its own text alone.",
            consequence="a text is set off the manifest's value, but stops_on reads the other or none, so the setting is inert.",
            severity="inert",
            predicate=lambda k, f: (
                (k.stops_on != "p_best" and k.cuts_on != f.declared.cuts_on)
                or (k.stops_on != "e_process" and k.bound_on != f.declared.bound_on)
            ),
        ),
        Coupling(
            name="refit_without_informative_rows",
            knobs=("refit", "row_choice"),
            relation="refit is the θ row_choice=informative chooses rows on.",
            consequence=(
                "refit is set off the manifest's value, but row_choice=random chooses no row, so the setting is inert."
            ),
            severity="inert",
            predicate=lambda k, f: k.row_choice == "random" and k.refit != f.declared.refit,
        ),
    )

    # Under 0.5, so it never reaches a selector's admission bar and the two stops never cross.
    epsilon: Annotated[float, Knob(Estimand.STOPPING)] = Field(
        gt=0.0,
        lt=0.5,
        description="Stop a candidate when its posterior probability of being the "
        "round's best drops below this threshold. Smaller → fewer stops. It bounds each look, "
        "not the walk: over a walk's many looks an arm level with the best is cut more often "
        "than this. A stopped arm is read on the draw it walked and stays in the crown's family, "
        "but it can neither be crowned nor lead the round. "
        "What is crowned is ``paired_election.crown``'s. Read under ``stops_on: p_best`` alone.",
    )
    epsilon_floor: Annotated[float, Knob(Estimand.STOPPING)] = Field(
        gt=0.0,
        lt=1.0,
        description=(
            "The ε applied at exactly ``elimination_n_min``, ramping linearly up to "
            "``epsilon`` by twice that depth and holding it to the panel's last cell. Equal to "
            "``epsilon`` leaves the bar flat and elimination unchanged, so it grades only where "
            "ε was deliberately raised above it: a raised ε then bites as cells accumulate "
            "rather than on the thinnest reading, and an arm clearly behind is still cut "
            "however few cells remain. Set ABOVE ``epsilon`` and the bar goes flat at "
            "``epsilon`` instead — the ``epsilon_floor_inverted`` coupling reports it. "
            "Read under ``stops_on: p_best`` alone."
        ),
    )
    stops_on: Annotated[StopsOn, Knob(Estimand.STOPPING)] = Field(
        description=(
            "The statistic a candidate stops measuring on. ``p_best``: cut once its posterior probability "
            "of being the round's best falls below ε(n), a bound on each look. ``e_process``: cut once the "
            "adopted pick's anytime-valid e-process over it crosses, and locked in once its own over the "
            "adopted does, each at K/alpha (K the arms racing, 1 - alpha the selector's admission): a bound on the "
            "whole walk, which stops later and reads neither ε. ``off``: no candidate stops early."
        )
    )
    cuts_on: Annotated[
        str,
        Knob(Estimand.STOPPING),
        PartText(scopes=frozenset({"field"}), answers="probability", references=frozenset({"entrants", "adopted"})),
    ] = Field(
        description="The probability, per arm, that ``stops_on: p_best`` cuts below ε(n), over the race's field: "
        "every arm standing and the adopted pick, which walks beside them and is never cut "
        "(`p_best(x, over=entrants)`, P(best of the field) on a cell score x)."
    )
    bound_on: Annotated[
        str,
        Knob(Estimand.STOPPING),
        PartText(scopes=frozenset({"field"}), answers="flag", references=frozenset({"racing", "adopted"})),
    ] = Field(
        description="The flag, per racing arm, that ``stops_on: e_process`` locks an arm in on where it reads true of "
        "the arm over the adopted pick, and cuts it on where it reads true of the adopted pick over the arm "
        "(`e_process(x, over=racing)`), at the selector's admission."
    )


class EliminationContext(TypedDict, total=False):
    """``epsilon`` is the ε(n) that fired."""

    gate: str
    p_best: float
    epsilon: float
    leader: ArmKey
    queries_scored: int
    total_queries: int
    n_priors: int


@dataclass(frozen=True)
class PoBBStop(StopSignal):
    """What a cut read: ``cells``, each rival's rows and the arm's own on the cells the field was
    read on, by key, the arm last as its field was fit; `EliminationCut` records them."""

    check_result: EliminationContext
    cells: LookCells
    paired_breakdown: dict[ArmKey, float]
    text: str
    paired_on: str


@dataclass(frozen=True)
class BoundStop(StopSignal):
    """What a stop on `bound_on` read, its ``text`` at ``admission``: the ``cells`` of every arm racing and the
    adopted's. Its context counts the arms racing and the cells the arm won and lost over the adopted."""

    text: str
    admission: float
    cells: LookCells


def _on(sheet: CellSheet, cells: Container[str]) -> CellSheet:
    return replace(sheet, cells=tuple(cell for cell in sheet.scoreable if cell.key in cells))


def _flips(arm: CellSheet, adopted: CellSheet) -> tuple[int, int]:
    """The cells *arm*'s fitness won and lost over *adopted*'s."""
    own, against = arm.column("fitness"), adopted.column("fitness")
    shared = own.keys() & against.keys()
    return discordant_counts([own[cell] for cell in shared], [against[cell] for cell in shared])


def _read(text: str, field: Mapping[ArmKey, CellSheet], adopted: CellSheet | None, **asked: Any) -> dict[ArmKey, float]:
    """What *text* reads of each member over *adopted* (`CompiledExpression.read_field`); one it reads absent is left out."""
    held = {} if adopted is None else {"adopted": adopted}
    read = compile_expression(text, source="pobb's text").read_field(field, held, **asked)
    return {key: reading.value for key, reading in read.items() if reading.value is not None}


class PoBBCheck:
    """The field's stop on the text `stops_on` picks, beside one fit of PoBB's joint posterior on the ruler's
    column, which serves θ, the standing and the shipped `cuts_on`; ``docs/methods/candidate-elimination.md``."""

    name = "elimination"

    def __init__(
        self,
        knobs: PoBBKnobs,
        *,
        n_min: int,
        ruler: DeltaRuler | None,
        parent: ArmKey,
        admission: float | None,
        on_snapshot: Callable[[RaceSnapshot], None] | None = None,
    ) -> None:
        # The δ scale the round opened on; ``None`` ⇒ flat, the ruler still cold.
        self.ruler = ruler
        self.parent = parent
        self.n_min = n_min
        # `per_round` hands each arm rows of its own, so the field is read on their union.
        self.union = knobs.shape == "per_round"
        self.epsilon = knobs.epsilon
        self.epsilon_floor = knobs.epsilon_floor
        self.stops_on = knobs.stops_on
        self.cuts_on, self.bound_on = knobs.cuts_on, knobs.bound_on
        # `bound_on` reads at the selector's; one declaring none is refused `e_process` at the door.
        self.admission = admission
        # The GRADED rows, never a binarized hit, degenerate on a graded backend.
        self.priors: dict[ArmKey, CellSheet] = {}
        self.read: FieldRead[ArmKey] | None = None
        self._on_snapshot = on_snapshot

    def register_completed(self, results: CellSheet, *, key: ArmKey) -> None:
        self.priors[key] = results

    def extend_prior(self, key: ArmKey, rows: CellSheet) -> None:
        self.priors[key] = self.priors[key].merged(rows)

    def epsilon_at(self, n: int) -> float:
        if self.epsilon <= self.epsilon_floor:
            return self.epsilon
        scale = min(1.0, max(0.0, (n - self.n_min) / max(self.n_min, 1)))
        return self.epsilon_floor + (self.epsilon - self.epsilon_floor) * scale

    def check(self, field: Mapping[ArmKey, CellSheet], standing: Mapping[ArmKey, int]) -> Mapping[ArmKey, StopSignal]:
        """Under ``p_best`` an arm is cut when what `cuts_on` reads of it over *field* falls below ε(n), n its
        own depth on the cells the field is read on: under `per_round` the union of the rows the racers
        answered, else those every racer shares. Under ``e_process`` the stop is `bound_on`'s. *standing*
        holds each arm's budget: its rows, a caught-up prior's the rows it extends."""
        racing = [key for key in standing if key != self.parent]
        if not racing:
            return {}
        answered = {key: [c.key for c in field[key].scoreable] for key in racing}
        if self.union:
            read = dict.fromkeys(cell for key in racing for cell in answered[key])
        else:
            shared = set.intersection(*(set(answered[key]) for key in racing))
            read = dict.fromkeys(cell for cell in answered[racing[0]] if cell in shared)
        # Every posterior gate and the ε ramp read the depth on every answered cell the field is read on.
        cells = list(read)
        depth = {key: len(read.keys() & answered[key]) for key in racing}
        if max(depth.values()) < self.n_min:
            return {}
        held = {key: _on(sheet, read) for key, sheet in field.items()}
        binary = all(responses_binary(sheet) for sheet in held.values())
        answers = {key: responses_of(sheet) for key, sheet in held.items()}
        shares, draws, fit = p_best_shares(answers, len(cells), binary=binary)
        # What that fit reads, as a text: a `cuts_on` saying it is served by it, any other by a fit of its own.
        standing_text = f"p_best({held[racing[0]].part('composite')}, over=entrants)"
        cuts_on = ast.unparse(compile_expression(self.cuts_on, source="pobb's text").tree.body)
        fits_apart = self.stops_on == "p_best" and cuts_on != standing_text
        p_best = _read(self.cuts_on, held, held.get(self.parent)) if fits_apart else shares
        bar = {key: self.epsilon_at(n) for key, n in depth.items()}
        self.read = FieldRead(
            theta={ArmKey(key): theta for key, theta in theta_on_ruler(fit, self.ruler).items()},
            variance={ArmKey(key): se * se for key, se in fit.theta_se.items()},
            p_best=p_best,
            bar=bar,
        )
        stops: dict[ArmKey, StopSignal] = {}
        for key in (key for key in racing if key in draws):
            rivals = {ArmKey(pid): held[pid] for pid in draws if pid != key}
            paired_breakdown = {pid: float(np.mean(draws[key] > draws[pid])) for pid in rivals}

            n = len(field[key].cells)
            if self._on_snapshot is not None:
                self._on_snapshot(RaceSnapshot(shares[key], key, n, paired_breakdown))
            if self.stops_on != "p_best" or depth[key] < self.n_min or not rivals:
                continue
            if p_best.get(key, 1.0) >= bar[key]:
                continue
            stops[key] = PoBBStop(
                self.name,
                "eliminated",
                {
                    "p_best": p_best[key],
                    "leader": max(rivals, key=lambda pid: p_best.get(pid, 0.0)),
                    "queries_scored": n,
                    "total_queries": standing[key],
                    "n_priors": len(rivals),
                    "gate": _GATES["p_best"],
                    "epsilon": float(bar[key]),
                },
                # The arm last, as its field was fit: the draws are seeded in that order.
                cells=LookCells.of(
                    {
                        **{pid: [c.key for c in rival] for pid, rival in rivals.items()},
                        key: [cell for cell in cells if cell in set(answered[key])],
                    }
                ),
                paired_breakdown=paired_breakdown,
                text=self.cuts_on,
                paired_on=standing_text if fits_apart else self.cuts_on,
            )
        return self._bound_stops(field, racing, cells, standing) if self.stops_on == "e_process" else stops

    def _bound_stops(
        self,
        field: Mapping[ArmKey, CellSheet],
        racing: Sequence[ArmKey],
        cells: Sequence[str],
        standing: Mapping[ArmKey, int],
    ) -> dict[ArmKey, StopSignal]:
        """Locked in where `bound_on` reads true of the arm over the adopted, cut where it reads true turned, each
        among the *racing* arms."""
        assert self.admission is not None, "`e_process_without_admission` refuses a selector declaring none"
        adopted, on = field.get(self.parent), set(cells)
        against = None if adopted is None else _on(adopted, on)
        members = {key: _on(field[key], on) for key in racing}
        won = _read(self.bound_on, members, against, admission=self.admission)
        lost = _read(self.bound_on, members, against, admission=self.admission, turned=True)
        looked = cells_of(members if against is None else {**members, self.parent: against})
        stops: dict[ArmKey, StopSignal] = {}
        for key in racing:
            if not (won.get(key) or lost.get(key)):
                continue
            wins, losses = _flips(members[key], against or NO_CELLS)
            context = {
                "gate": _GATES["e_process"],
                "wins": wins,
                "losses": losses,
                "racing": len(racing),
                "queries_scored": len(field[key].cells),
                "total_queries": standing[key],
            }
            stops[key] = BoundStop(
                self.name,
                "locked_in" if won.get(key) else "eliminated",
                context,
                text=self.bound_on,
                admission=self.admission,
                cells=looked,
            )
        return stops


class EliminationCut(RaceRead, kind="elimination_cut"):
    """`text` is what `p_best` and `leader` were read off, `paired_on` the text whose fit drew `paired_breakdown`: one
    text, one fit. Its cells are those the field was fit on, the arm's last."""

    parent: ArmKey
    queries_scored: int
    p_best: float
    leader: ArmKey
    paired_breakdown: dict[ArmKey, float]
    paired_on: str
    epsilon: float

    @classmethod
    def of(cls, signal: PoBBStop, arm: ArmKey, parent: ArmKey) -> EliminationCut:
        """The record *signal*'s cut of *arm* files: the field it read, as its replay re-reads it."""
        context = signal.check_result
        return cls(
            arm=arm,
            parent=parent,
            queries_scored=context["queries_scored"],
            p_best=context["p_best"],
            leader=context["leader"],
            paired_breakdown=signal.paired_breakdown,
            text=signal.text,
            paired_on=signal.paired_on,
            epsilon=context["epsilon"],
            cells=signal.cells,
        )

    def decided(self, held: Mapping[ArmKey, CellSheet], _ctx: ReplayContext) -> bool:
        return _read(self.text, held, held.get(self.parent)).get(self.arm, 1.0) < self.epsilon


class BoundStopped(RaceRead, kind="race_bound_stop"):
    """What a stop on `bound_on` read of *arm* over the adopted: its cells are every racing arm's beside the adopted's,
    since a correction runs over the family the stop read."""

    parent: ArmKey
    outcome: Literal["eliminated", "locked_in"]
    admission: float
    wins: int
    losses: int

    @classmethod
    def of(cls, signal: BoundStop, arm: ArmKey, parent: ArmKey) -> BoundStopped:
        assert signal.outcome != "broken", "a bound stop cuts or locks in"
        return cls(
            arm=arm,
            parent=parent,
            outcome=signal.outcome,
            text=signal.text,
            admission=signal.admission,
            wins=signal.check_result["wins"],
            losses=signal.check_result["losses"],
            cells=signal.cells,
        )

    def decided(self, held: Mapping[ArmKey, CellSheet], _ctx: ReplayContext) -> bool:
        racing = {side: rows for side, rows in held.items() if side != self.parent}
        turned = self.outcome == "eliminated"
        read = _read(self.text, racing, held.get(self.parent), admission=self.admission, turned=turned)
        return bool(read.get(self.arm))


def _reason(ctx: EliminationContext, labels: Mapping[ArmKey, str]) -> str:
    q = f"q{ctx['queries_scored']}/{ctx['total_queries']}"
    n = ctx["n_priors"]
    priors = f"(of {n} prior{'' if n == 1 else 's'})"
    return f"eliminated {q}  p_best={ctx['p_best']:.1%} < eps={ctx['epsilon']:.0%}  vs {labels[ctx['leader']]} {priors}"


class PBestTest(Test):
    """Cut on the family-wise p_best (`PoBBCheck.check`) at each checkpoint the arms share."""

    name: ClassVar[str] = "pobb"
    knobs: ClassVar[type[StrictModel]] = PoBBKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Ruler, Bounds, Progress, Replay, Target})
    abort_lenses: ClassVar[Mapping[str, frozenset[str]]] = ABORT_LENS_SUPPRESS
    # A cut arm stays in the crown's family, read on the draw it walked, and is neither crowned nor leads.
    stop_disqualifies: ClassVar[bool] = False
    races_adopted: ClassVar[bool] = True

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        lineage = ctx.read(Lineage)
        parent = ArmKey(lineage.adopted.id)
        self._replay = ctx.read(Replay)
        self.rows = knobs = ctx.knobs(PoBBKnobs)
        self.ruler = ruler = ctx.read(Ruler).delta_ruler
        self._check = PoBBCheck(
            knobs,
            n_min=ctx.read(Bounds).elimination_n_min,
            ruler=ruler,
            parent=parent,
            admission=ctx.read(Bounds).admission,
            on_snapshot=ctx.read(Progress).race_standing,
        )
        self._graded = ctx.read(Target).graded
        own_rows = lineage.own_rows(parent)
        # The round's θ: the adopted's on the ruler seated at its start; unread (None) where it reads none.
        seated = (
            None
            if ruler is None
            else fit_theta(responses_of(own_rows), ruler.entries(), binary=responses_binary(own_rows))
        )
        self._round_theta = None if seated is None else seated[0]
        # The field borrows none of those rows: the adopted walks the round's own beside the arms, which the round
        # banks as its reading, so a replay re-reads the field the live check read.

    @classmethod
    def limits(cls, node: str, selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        """ε binds only the P(best) stop; the crown's bound is the selector's admission, served as its own."""
        knobs = selected.knobs_of(node, PoBBKnobs)
        if knobs.stops_on != "p_best":
            return ()
        return (
            OptimizerLimit(node=node, knob="epsilon", label="PoBB ε on P(best)", value=knobs.epsilon, integer=False),
        )

    @classmethod
    def round_facts(cls, node: str, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        """The text its stops read, where the round's arms left it unread; a round it read files nothing."""
        knobs = selected.knobs_of(node, PoBBKnobs)
        if knobs.stops_on == "off":
            return []
        knob, text = ("cuts_on", knobs.cuts_on) if knobs.stops_on == "p_best" else ("bound_on", knobs.bound_on)
        if not (unread := _unvalued(text, closing)):
            return []
        return [note_fact("race_unread", "Race", f"stopped no arm: {knob} unread: {', '.join(unread)} absent")]

    @property
    def n_priors(self) -> int:
        return len(self._check.priors)

    @property
    def priors(self) -> Mapping[ArmKey, CellSheet]:
        return self._check.priors

    def admit(self, key: ArmKey, results: Sequence[GradedCell]) -> None:
        self._check.register_completed(self._graded(results), key=key)

    def catch_up(self, key: ArmKey, cells: Sequence[GradedCell]) -> None:
        self._check.extend_prior(key, self._graded(cells))

    @property
    def read(self) -> FieldRead[ArmKey] | None:
        return self._check.read

    def ground(self) -> RowGround[ArmKey]:
        return RowGround(
            self.ruler,
            self._round_theta,
            None if self._check.stops_on == "off" else self._check.n_min,
            self.block_size,
            {key: self._depth(key) for key in self._check.priors},
        )

    def _depth(self, key: ArmKey) -> int:
        """The rows a walk stands on before its own: a caught-up prior's, the rows it extends."""
        return len(self._check.priors.get(key, NO_CELLS).cells)

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        """An admitted arm walking again is caught up: its rows so far lead the stretch."""
        standing = {
            key: self._check.priors.get(key, NO_CELLS).merged(self._graded(walk.taken))
            for key, walk in view.walks.items()
        }
        budgets = {key: self._depth(key) + walk.budget for key, walk in view.walks.items()}
        return dict(self._check.check({**self._check.priors, **standing}, budgets))

    def judge(self, signal: StopSignal | None, key: ArmKey, labels: Mapping[ArmKey, str]) -> Elimination | None:
        """Read off the priors BEFORE the arm joins them: the pool the stop rule tested against."""
        if isinstance(signal, BoundStop):
            self._replay.decide(BoundStopped.of(signal, key, self._check.parent), True)
            cr = signal.check_result
            said = "locked in" if signal.outcome == "locked_in" else "eliminated"
            reason = (
                f"{said} q{cr['queries_scored']}/{cr['total_queries']}  {cr['wins']} won, {cr['losses']} lost "
                f"vs parent: e-process past {cr['racing']}/alpha"
            )
            return Elimination(reason=reason, context=dict(cr))
        if not isinstance(signal, PoBBStop):
            return None
        context = signal.check_result
        self._replay.decide(EliminationCut.of(signal, key, self._check.parent), True)
        named = {**labels, self._check.parent: "parent"}
        return Elimination(reason=_reason(context, named), context=dict(context))
