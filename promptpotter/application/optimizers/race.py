"""The eliminator kind: ONE race (`Race`), an entry per test it cuts on, named by its test, each
round of it raced the same way (`Test.decide`); a test differs only in its statistic, where it
files its replayable record, its priors (`p_best`) and its lock-in (`paired_t`)."""

from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import Annotated, Any, ClassVar, Literal, TypedDict

import numpy as np
from numpy.typing import NDArray
from pydantic import Field

from promptpotter.application.intelligence.rasch import (
    Observation,
    RaschPosterior,
    fit_rasch,
    fit_theta,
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
    Progress,
    RaceSnapshot,
    Replay,
    RoundSamples,
    Ruler,
    SelectedOptimizer,
    Target,
    eliminated_arms,
)
from promptpotter.application.optimizers.descriptors import (
    cell_objectives,
    mean_on,
    prompt_chars,
    shared_cells,
    stat_fact,
)
from promptpotter.application.optimizers.row_policy import FieldRead, RowGround, RowKnobs, send_rows
from promptpotter.application.optimizers.variation.members import Survival, SurvivalKnobs
from promptpotter.application.scoring.race_protocol import Decision, Trigger, View
from promptpotter.domain.arms import Elimination
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.crowning_bar import BarSubject, CrowningBar
from promptpotter.domain.cycle_paths import Lens
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.optimizer_state import RoundOutput, StatePart, StateSlice
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phase_acts import Coupling, RowsRan
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import OptimizerFact, Round
from promptpotter.domain.ruler import DeltaRuler
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.validators import StopSignal, WalkStop
from promptpotter.shared.statistics import discordant_counts, paired_mean_t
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

    def round_facts(self, _selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        return self.test.round_facts(closing.round)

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
    def round_facts(cls, _round_result: Round) -> list[OptimizerFact]:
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


# --- paired_t: CAPO's survival race (arXiv 2504.16005 §4) ---


# The population CAPO's selector keeps is the bench's (`OptimizerState.population`), banked beside this.
class CapoObjective(StateSlice, kind="capo_objective"):
    """What the race and the population rank on (§4), set by the initial population, which writes it first."""

    length_penalty: float
    # The longest initial prompt's scored length, the length term's divisor.
    length_norm: int

    def of(self, fitness: float, chars: int) -> float:
        """Unclamped, so a long prompt can take a cell below zero."""
        return fitness - self.length_penalty * chars / self.length_norm


class PairedTCut(Replayed, kind="paired_t_cut"):
    """The rivals are named, not their rows: a replay reads every arm off the rescored round."""

    objective: CapoObjective
    arm: ArmKey
    queries_scored: int
    alpha: float
    survivors: int
    raced_against: list[ArmKey]
    outscored_by: list[ArmKey]

    def replay(self, ctx: ReplayContext) -> bool:
        rows = ctx.round_data.rows
        sheet = rows(self.arm)
        fitness = sheet.part("fitness")
        arm = _cell_objectives(sheet.cells[: self.queries_scored], fitness, self.objective)
        rivals = {pid: _cell_objectives(rows(pid).cells, fitness, self.objective) for pid in self.raced_against}
        beaten = sum(1 for p, _ in _readings(arm, rivals).values() if p < self.alpha)
        return beaten >= self.survivors


class PairedTKnobs(StrictModel):
    alpha: Annotated[float, Knob(Estimand.STOPPING)] = Field(
        gt=0.0,
        lt=1.0,
        description="Significance level of the one-sided paired t-test asking whether another arm "
        "scores above this one on the cells both measured. Larger → more arms read as beaten → "
        "earlier cuts.",
    )


def _cell_objectives(cells: Sequence[GradedCell], fitness: str, objective: CapoObjective) -> dict[str, float]:
    """On each cell holding the *fitness* part."""
    graded = [cell for cell in cells if cell.scored(fitness)]
    if not graded:
        return {}
    chars = prompt_chars(cells)
    if chars is None:
        raise ValueError("every graded cell of this arm is a charged error, so none says how long its prompt is")
    return {cell.key: objective.of(cell.value(fitness), chars) for cell in graded}


def _readings(
    arm: Mapping[str, float], rivals: Mapping[ArmKey, Mapping[str, float]]
) -> dict[ArmKey, tuple[float, int]]:
    """A rival sharing under two cells with *arm* was not tested, and is absent from the result."""
    out: dict[ArmKey, tuple[float, int]] = {}
    for pid, rival in rivals.items():
        shared = shared_cells(arm, rival)
        p = paired_mean_t([rival[s] for s in shared], [arm[s] for s in shared], tail="greater")[3]
        if p is not None:
            out[pid] = (p, len(shared))
    return out


def _labels(labels: list[str], cap: int = 2) -> str:
    return ", ".join(labels[:cap]) + (f" (+{len(labels) - cap})" if len(labels) > cap else "")


class PairedTTest(Test):
    name: ClassVar[str] = "paired_t"
    knobs: ClassVar[type[StrictModel]] = PairedTKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({CapoObjective})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Progress, Replay, Target})
    # Cut once μ others are significantly better: it can no longer be among the μ kept.
    consults: ClassVar[frozenset[type]] = frozenset({Survival})

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        self._progress, self._replay = ctx.read(Progress), ctx.read(Replay)
        self._alpha = ctx.knobs(PairedTKnobs).alpha
        self._survivors = ctx.knobs(SurvivalKnobs).size
        self._objective = ctx.slice(CapoObjective)
        # The part the session's knob names for fitness, off an empty sheet of its evaluator.
        self._fitness = ctx.read(Target).graded(()).part("fitness")

    @classmethod
    def round_facts(cls, round_result: Round) -> list[OptimizerFact]:
        arms = round_result.proposed
        if not arms:
            return []
        cut = eliminated_arms(round_result)
        return [stat_fact("cut", "Cut", f"{cut} of {len(arms)} arms", cut)]

    @property
    def n_priors(self) -> int:
        return self.racing - 1

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        rows = {key: walk.taken for key, walk in view.walks.items()}
        readings: dict[ArmKey, dict[str, float]] = {
            cid: _cell_objectives(r, self._fitness, self._objective) for cid, r in rows.items()
        }
        stops: dict[ArmKey, StopSignal] = {}
        for cid, arm_rows in rows.items():
            rivals = {pid: reading for pid, reading in readings.items() if pid != cid}
            tested = _readings(readings[cid], rivals)
            if not tested:
                continue
            # A rival's one-sided p is also P(arm beats it) as a t fiducial, which `p_better` reads.
            breakdown = {pid: p for pid, (p, _) in tested.items()}
            p_best = min(p for p, _ in tested.values())
            snapshot = RaceSnapshot(p_best, cid, len(arm_rows), breakdown)
            self._progress.race_standing(snapshot)
            # Uncorrected for the multiple tests, as CAPO races: a correction makes cuts rarer.
            beaten_by = sorted(pid for pid, (p, _) in tested.items() if p < self._alpha)
            if len(beaten_by) >= self._survivors:
                stops[cid] = self.stop(
                    "eliminated",
                    "outscored",
                    len(arm_rows),
                    raced_against=sorted(rivals),
                    outscored_by=beaten_by,
                    p_best=p_best,
                    paired_breakdown=breakdown,
                )
        left = [cid for cid in rows if cid not in stops]
        if len(left) <= self._survivors:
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
                objective=self._objective,
                arm=key,
                queries_scored=cr["queries_scored"],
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


# --- beats_bar: GEPA's minibatch gate (arXiv 2507.19457, Alg. 1 lines 13-14) ---


class MinibatchBar(FrozenModel):
    parent_id: str
    # By sample key, the parent's objective on each minibatch cell.
    objectives: dict[str, float]


class MinibatchBars(RoundOutput, kind="minibatch_bars"):
    """By arm id, the bar that arm alone is tested against, as the reference's proposals each carry their parent's minibatch scores; required, so written first."""

    bars: dict[str, MinibatchBar]


def minibatch_improves(bar: Mapping[str, float], child: Mapping[str, float]) -> tuple[bool, float | None, float | None]:
    """Over the cells BOTH graded: accepted only on a strict gain, and no shared cell shows none."""
    if not (shared := shared_cells(bar, child)):
        return False, None, None
    sigma, sigma_prime = mean_on(bar, shared), mean_on(child, shared)
    return sigma_prime > sigma, sigma, sigma_prime


class MinibatchTested(Replayed, kind="minibatch_gate"):
    arm: ArmKey
    parent_id: str
    parent_scores: dict[str, float]
    sigma: float | None
    sigma_prime: float | None

    def replay(self, ctx: ReplayContext) -> bool:
        rows = ctx.round_data.rows(self.arm)
        return minibatch_improves(self.parent_scores, cell_objectives(rows))[0]


def clears_threshold(child: Mapping[str, float], cells: Collection[str], threshold: float) -> tuple[bool, float | None]:
    """Over the *cells* it graded: passed at or above the threshold, and no graded cell passes none."""
    if not (graded := [key for key in cells if key in child]):
        return False, None
    mean = mean_on(child, graded)
    return mean >= threshold, mean


class ThresholdTested(Replayed, kind="threshold_gate"):
    arm: ArmKey
    # 1-based: the blocks the arm had walked, and the threshold of that stage.
    stage: int
    threshold: float
    cells: list[str]
    mean: float | None

    def replay(self, ctx: ReplayContext) -> bool:
        rows = ctx.round_data.rows(self.arm)
        return clears_threshold(cell_objectives(rows), self.cells, self.threshold)[0]


class BeatsBarKnobs(StrictModel):
    couplings: ClassVar[tuple[Coupling, ...]] = (
        Coupling(
            name="thresholds_under_the_parents_bar",
            knobs=("thresholds", "bar"),
            relation="thresholds are the bars bar=fixed tests each stage against.",
            consequence=(
                "thresholds is set off the manifest's value, but bar=parent tests an arm against its "
                "parent's scores, so the setting is inert."
            ),
            severity="inert",
            predicate=lambda k, f: k.bar == "parent" and k.thresholds != f.declared.thresholds,
        ),
        Coupling(
            name="fixed_bar_without_a_threshold",
            knobs=("bar", "thresholds"),
            relation="bar=fixed tests an arm's stage i against thresholds[i-1].",
            consequence="thresholds is empty, so the gate would test nothing and pass every arm.",
            severity="refused",
            predicate=lambda k, _: k.bar == "fixed" and not k.thresholds,
        ),
    )

    bar: Annotated[Literal["parent", "fixed"], Knob(Estimand.STOPPING)] = Field(
        description="What an arm must beat to walk on. parent: strictly above its own parent's mean "
        "objective on the cells both graded, tested once, on its first block. fixed: `thresholds`, "
        "whatever its parent scored. A looser bar sends more arms onto the rest of the panel, each "
        "paying its remaining cells."
    )
    thresholds: Annotated[list[float], Knob(Estimand.STOPPING)] = Field(
        description="Under bar=fixed, one bar per stage: after its i-th block an arm's mean objective "
        "over every cell it has graded must be at or above thresholds[i-1] (OpenEvolve's cascade "
        "passes a stage at >= its threshold), and a walk past the last stage passed. One value is a "
        "fixed gate, several a cascade. Stated on this campaign's evaluator (its `composite` "
        "role's part): a threshold never carries across two evaluators."
    )


def bar_test(
    knobs: BeatsBarKnobs, bars: Mapping[str, MinibatchBar], arm: ArmKey, rows: CellSheet, block_size: int
) -> tuple[MinibatchTested | ThresholdTested, bool] | None:
    """The test *knobs* declare of an arm on the *rows* it has taken, and whether it passed;
    ``None`` past the bar's last stage: a walk past it passed."""
    stage = max(1, -(-len(rows) // block_size))
    child = cell_objectives(rows)
    if knobs.bar == "fixed":
        if stage > len(knobs.thresholds):
            return None
        threshold = knobs.thresholds[stage - 1]
        passed, mean = clears_threshold(child, child, threshold)
        return ThresholdTested(arm=arm, stage=stage, threshold=threshold, cells=list(child), mean=mean), passed
    # Tested once, on its minibatch.
    if stage > 1:
        return None
    if (held := bars.get(arm)) is None:
        raise KeyError(
            f"the gate tests arm {arm[:8]}, for which no proposer this round banked a "
            "bar: the gate reads each arm against its own parent"
        )
    accepted, sigma, sigma_prime = minibatch_improves(held.objectives, child)
    tested = MinibatchTested(
        arm=arm, parent_id=held.parent_id, parent_scores=held.objectives, sigma=sigma, sigma_prime=sigma_prime
    )
    return tested, accepted


def gate_tests(
    knobs: BeatsBarKnobs, bars: Mapping[str, MinibatchBar], walks: Mapping[ArmKey, CellSheet], block_size: int
) -> dict[ArmKey, tuple[MinibatchTested | ThresholdTested, bool]]:
    """`bar_test` of every arm of *walks* against its own bar, an arm a walk past its last stage passed left out."""
    tests = ((arm, bar_test(knobs, bars, arm, taken, block_size)) for arm, taken in walks.items())
    return {arm: test for arm, test in tests if test is not None}


class BeatsBarTest(Test):
    name: ClassVar[str] = "minibatch_gate"
    knobs: ClassVar[type[StrictModel]] = BeatsBarKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({MinibatchBars})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Replay, Target})

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        self._replay = ctx.read(Replay)
        self._graded = ctx.read(Target).graded
        self._knobs = ctx.knobs(BeatsBarKnobs)
        self._bars = ctx.recall(MinibatchBars, ctx.round_num).bars if self._knobs.bar == "parent" else {}

    @property
    def n_priors(self) -> int:
        return 1 if self._knobs.bar == "parent" else 0

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        stops: dict[ArmKey, StopSignal] = {}
        walks = {cid: self._graded(walk.taken) for cid, walk in view.walks.items()}
        for cid, (tested, accepted) in gate_tests(self._knobs, self._bars, walks, self.block_size).items():
            self._replay.decide(tested, accepted)
            if accepted:
                continue
            if isinstance(tested, ThresholdTested):
                gate, read = "below_threshold", tested.model_dump(include={"stage", "threshold", "mean"})
            else:
                gate, read = "not_improved", tested.model_dump(include={"parent_id", "sigma", "sigma_prime"})
            stops[cid] = self.stop("eliminated", gate, len(walks[cid]), **read)
        return stops

    def judge(self, signal: StopSignal | None, _key: ArmKey, _labels: Mapping[ArmKey, str]) -> Elimination | None:
        if signal is None or (context := self.block_context(signal)) is None:
            return None
        cr = signal.check_result
        where = f"q{cr['queries_scored']}/{cr['total_samples']}"
        if cr["gate"] == "below_threshold":
            mean, threshold = cr["mean"], cr["threshold"]
            reading = f"{mean:.3f} < {threshold:.3f}" if mean is not None else "no graded cell"
            return Elimination(
                reason=f"below the stage {cr['stage']} threshold {where}  {reading}",
                context={**context, "n_priors": 0, "stage": cr["stage"], "threshold": threshold, "mean": mean},
            )
        mean, bar = cr["sigma_prime"], cr["sigma"]
        reading = f"{mean:.3f} ≤ parent's {bar:.3f}" if mean is not None else "no shared cell"
        return Elimination(
            reason=(f"no gain on the minibatch {where}  {reading}"),
            context={
                **context,
                "n_priors": 1,
                "parent": cr["parent_id"],
                "sigma": cr["sigma"],
                "sigma_prime": cr["sigma_prime"],
            },
        )


# --- p_best: PoBB, the family-wise P(best) (`docs/methods/candidate-elimination.md`) ---

# θ draws per field member, enough that a p_best near ε reads the same across seeds.
_DRAWS = 4000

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
                "p_best is each member's share of one P(best) over the parent and every arm standing; "
                "the shares sum to 1, so a round the parent and k arms open is tied at 1/(k+1)."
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
        "than this. A stop ends "
        "measurement, never the arm's election: it is read on the draw it walked. "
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
    cells: dict[ArmKey, list[str]]
    paired_breakdown: dict[ArmKey, float]


@dataclass(frozen=True)
class BoundStop(StopSignal):
    """What a stop on the crown's bound read: the arm's ``flips`` over the adopted on ``cells``, among ``racing`` arms."""

    flips: BarSubject
    racing: int
    cells: list[str]


def flips_over(arm: CellSheet, adopted: CellSheet, cells: Collection[str]) -> tuple[BarSubject, list[str]]:
    """*arm*'s fitness against *adopted*'s cell by cell, on those of *cells* both scored, which ride beside it."""
    own, against = arm.column("fitness"), adopted.column("fitness")
    shared = [cell for cell in cells if cell in own and cell in against]
    a, b = [own[cell] for cell in shared], [against[cell] for cell in shared]
    lift = (sum(a) - sum(b)) / len(shared) if shared else 0.0
    return BarSubject(lift, *discordant_counts(a, b), len(shared)), shared


def bound_stop(bar: CrowningBar, flips: BarSubject, racing: int) -> Literal["eliminated", "locked_in"] | None:
    """Locked in where the arm's flips over the adopted clear *bar*, cut where the adopted's over it do, each
    among the *racing* arms; at most one does, as a side clearing won more cells than it lost."""
    read = bar.clears({"locked_in": flips, "eliminated": flips.turned()}, among=racing)
    return "locked_in" if read["locked_in"] else "eliminated" if read["eliminated"] else None


def field_p_best(
    field: Mapping[ArmKey, CellSheet], cells: Collection[str]
) -> tuple[dict[ArmKey, float], dict[ArmKey, NDArray[np.float64]], RaschPosterior]:
    """Each member's posterior probability of being the field's best on *cells*, each member read
    on those it answered: one hierarchical Rasch fit of the field, θ and δ together, so a cell a
    member never answered is no hole, and a Monte Carlo over its θ draws, seeded by the read so a
    replay draws the same. The shares sum to 1; the fit rides beside them."""
    fit = fit_rasch(
        [Observation(key, cell, y) for key in field for cell, y in responses_of(field[key]).items() if cell in cells]
    )
    if not fit.theta:
        return {}, {}, fit
    rng = np.random.default_rng(len(cells))
    draws = {ArmKey(key): rng.normal(fit.theta[key], fit.theta_se[key], _DRAWS) for key in fit.theta}
    best = np.argmax(np.vstack(list(draws.values())), axis=0)
    shares = np.bincount(best, minlength=len(draws)) / _DRAWS
    return dict(zip(draws, map(float, shares), strict=True)), draws, fit


class PoBBCheck:
    """A family-wise p_best on PoBB's joint posterior; ``docs/methods/candidate-elimination.md``."""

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
        # The crown's anytime-valid bound, at the selector's α; one declaring none is refused `e_process` at the door.
        self.bar = None if admission is None else CrowningBar(statistic="e_process", admission=admission)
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
        """Under ``p_best`` an arm is cut when its posterior P(best of parent and every arm standing)
        falls below ε(n), n its own depth on the cells the field is read on: under `per_round` the union
        of the rows the racers answered, else those every racer shares. Under ``e_process`` the same fit
        orders the rows and the stop is `bound_stop`'s. *standing* holds each arm's budget: its rows, a
        caught-up prior's the rows it extends."""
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
        p_best, draws, fit = field_p_best(field, cells)
        bar = {key: self.epsilon_at(n) for key, n in depth.items()}
        self.read = FieldRead(
            theta={ArmKey(key): theta for key, theta in theta_on_ruler(fit, self.ruler).items()},
            variance={ArmKey(key): se * se for key, se in fit.theta_se.items()},
            p_best=p_best,
            bar=bar,
        )
        stops: dict[ArmKey, StopSignal] = {}
        for key in (key for key in racing if key in draws):
            rivals = {pid: field[pid] for pid in draws if pid != key}
            paired_breakdown = {pid: float(np.mean(draws[key] > draws[pid])) for pid in rivals}

            n = len(field[key].cells)
            if self._on_snapshot is not None:
                self._on_snapshot(RaceSnapshot(p_best[key], key, n, paired_breakdown))
            if self.stops_on != "p_best" or depth[key] < self.n_min or p_best[key] >= bar[key]:
                continue
            stops[key] = PoBBStop(
                self.name,
                "eliminated",
                {
                    "p_best": p_best[key],
                    "leader": max(rivals, key=p_best.__getitem__),
                    "queries_scored": n,
                    "total_queries": standing[key],
                    "n_priors": len(rivals),
                    "gate": _GATES["p_best"],
                    "epsilon": float(bar[key]),
                },
                # The arm last, as its field was fit: the draws are seeded in that order.
                cells={
                    **{pid: [c.key for c in rival.scoreable if c.key in read] for pid, rival in rivals.items()},
                    key: [cell for cell in cells if cell in set(answered[key])],
                },
                paired_breakdown=paired_breakdown,
            )
        return self._bound_stops(field, racing, cells, standing) if self.stops_on == "e_process" else stops

    def _bound_stops(
        self,
        field: Mapping[ArmKey, CellSheet],
        racing: Sequence[ArmKey],
        cells: Collection[str],
        standing: Mapping[ArmKey, int],
    ) -> dict[ArmKey, StopSignal]:
        assert self.bar is not None, "`e_process_without_admission` refuses a selector declaring no bar"
        stops: dict[ArmKey, StopSignal] = {}
        for key in racing:
            flips, read = flips_over(field[key], field.get(self.parent, NO_CELLS), cells)
            if (outcome := bound_stop(self.bar, flips, len(racing))) is None:
                continue
            context = {
                "gate": _GATES["e_process"],
                "wins": flips.wins,
                "losses": flips.losses,
                "racing": len(racing),
                "queries_scored": len(field[key].cells),
                "total_queries": standing[key],
            }
            stops[key] = BoundStop(self.name, outcome, context, flips=flips, racing=len(racing), cells=read)
        return stops


class EliminationCut(Replayed, kind="elimination_cut"):
    arm: ArmKey
    parent: ArmKey
    queries_scored: int
    p_best: float
    leader: ArmKey
    paired_breakdown: dict[ArmKey, float]
    epsilon: float
    # Each side's cells the field was read on by `Sample.key`, the arm's and every rival's: the
    # round banks every side (the parent re-read on its cells), so a replay re-reads them all.
    cells: dict[ArmKey, list[str]]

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
            epsilon=context["epsilon"],
            cells=signal.cells,
        )

    def replay(self, ctx: ReplayContext) -> bool:
        """No cut where a cell the live check read is no longer among its side's rescored rows."""
        field: dict[ArmKey, CellSheet] = {}
        for side, cells in self.cells.items():
            raced = ctx.round_data.rows(side)
            rows = raced.by_key()
            if any(cell not in rows for cell in cells):
                return False
            field[side] = replace(raced, cells=tuple(rows[cell] for cell in cells))
        read = dict.fromkeys(cell for cells in self.cells.values() for cell in cells)
        p_best, _, _ = field_p_best(field, read)
        return self.arm in p_best and p_best[self.arm] < self.epsilon


class BoundStopped(Replayed, kind="race_bound_stop"):
    """The flips a stop on the crown's bound read: *arm*'s over the adopted on the cells both scored."""

    arm: ArmKey
    parent: ArmKey
    outcome: Literal["eliminated", "locked_in"]
    bar: CrowningBar
    racing: int
    wins: int
    losses: int
    cells: list[str]

    @classmethod
    def of(cls, signal: BoundStop, arm: ArmKey, parent: ArmKey, bar: CrowningBar) -> BoundStopped:
        assert signal.outcome != "broken", "a bound stop cuts or locks in"
        flips = signal.flips
        return cls(
            arm=arm,
            parent=parent,
            outcome=signal.outcome,
            bar=bar,
            racing=signal.racing,
            wins=flips.wins,
            losses=flips.losses,
            cells=signal.cells,
        )

    def replay(self, ctx: ReplayContext) -> bool:
        """No stop where a cell the live check read is no longer among either side's rescored rows."""
        flips, read = flips_over(ctx.round_data.rows(self.arm), ctx.round_data.rows(self.parent), self.cells)
        return read == self.cells and bound_stop(self.bar, flips, self.racing) == self.outcome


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
    # A PoBB stop ends the buying of an arm: its election reads it on its draw.
    stop_disqualifies: ClassVar[bool] = False

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        # The one prior no arm of this round labels; a cell it never answered is caught up, never borrowed.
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
        # The field borrows none of the adopted's rows: it is caught up on each cell an arm walks, the
        # rows the round banks as its reading, so a replay re-reads the field the live check read.

    @classmethod
    def limits(cls, node: str, selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        """ε binds only the P(best) stop; the crown's bound is the selector's admission, served as its own."""
        knobs = selected.knobs_of(node, PoBBKnobs)
        if knobs.stops_on != "p_best":
            return ()
        return (
            OptimizerLimit(node=node, knob="epsilon", label="PoBB ε on P(best)", value=knobs.epsilon, integer=False),
        )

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
            assert self._check.bar is not None, "a bound stop is its bar's"
            self._replay.decide(BoundStopped.of(signal, key, self._check.parent, self._check.bar), True)
            cr, flips = signal.check_result, signal.flips
            said = "locked in" if signal.outcome == "locked_in" else "eliminated"
            reason = (
                f"{said} q{cr['queries_scored']}/{cr['total_queries']}  {flips.wins} won, {flips.losses} lost "
                f"vs parent: e-process past {signal.racing}/alpha"
            )
            return Elimination(reason=reason, context=dict(cr))
        if not isinstance(signal, PoBBStop):
            return None
        context = signal.check_result
        self._replay.decide(EliminationCut.of(signal, key, self._check.parent), True)
        named = {**labels, self._check.parent: "parent"}
        return Elimination(reason=_reason(context, named), context=dict(context))
