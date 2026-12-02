"""The eliminator kind: ONE race (`Race`), instanced per manifest node by the test it cuts on, each
round of it raced the same way (`Test.decide`); a test differs only in its statistic, where it
files its replayable record, its priors (`p_best`) and its lock-in (`paired_t`)."""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import Annotated, Any, ClassVar, TypedDict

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
    theta_cells,
    theta_on_ruler,
)
from promptpotter.application.optimizer_contract import (
    Bounds,
    CycleRead,
    Draw,
    Lineage,
    MemberCoupling,
    NodeContext,
    Parent,
    Progress,
    PromptArity,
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
)
from promptpotter.application.optimizers.row_policy import (
    FieldRead,
    RowGround,
    RowKnobs,
    send_rows,
)
from promptpotter.application.optimizers.variation.members import Survival, SurvivalKnobs
from promptpotter.application.scoring.race_protocol import Decision, Trigger, View
from promptpotter.domain.arms import Elimination
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.cycle_paths import Lens
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.optimizer_state import RoundOutput, StatePart, StateSlice
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phase_acts import RowsRan
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.pool import Pool
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import OptimizerFact, Round
from promptpotter.domain.ruler import DeltaRuler
from promptpotter.domain.scoring import NO_CELLS, ROW_GRADES, CellSheet, GradedCell
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.validators import StopSignal, WalkStop
from promptpotter.shared.statistics import paired_mean_t
from promptpotter.shared.worded import Worded

# The row policy of a race on its sampler's order: each survivor its next block, every rows' order kept.
_SAMPLER_ORDER = RowKnobs(
    row_choice="random",
    refit="per_round",
    shape="per_candidate",
    dispatch="batch",
    read_order="launch",
)


class Race:
    """The eliminator member, one instance per manifest node: its name seeds the node's draws and
    stamps its decisions, its test (the one switch) holds every declaration that differs."""

    kind: ClassVar[NodeKind] = NodeKind.ELIMINATOR
    prompt_arity: ClassVar[PromptArity] = "none"
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset()
    draws: ClassVar[Mapping[type[Pool], Draw]] = MappingProxyType({})
    priced_surface: ClassVar[Mapping[str, int]] = MappingProxyType({})

    def __init__(
        self, name: str, test: type[Test], couplings: tuple[MemberCoupling, ...] = ()
    ) -> None:
        self.name, self.test, self.couplings = name, test, couplings
        self.knobs, self.reads, self.sees = test.knobs, test.reads, test.sees
        self.consults, self.abort_lenses = test.consults, test.abort_lenses
        self.stop_disqualifies = test.stop_disqualifies

    def limits(self, selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        return self.test.limits(self.name, selected)

    def round_facts(self, _selected: SelectedOptimizer, round_result: Round) -> list[OptimizerFact]:
        return self.test.round_facts(round_result)

    def refuse_pipeline(self, _schema: PipelineSchema) -> None:
        return None

    def complete(self) -> None:
        return None

    def race(self, ctx: NodeContext, panel: RoundSamples) -> Test:
        return self.test(ctx, panel)


class Test:
    """One round's race on a test's statistic (`race_protocol.py::RoundRace`): ``decide`` cuts every
    live walk at once, never at the opening, and hands the survivors to the row policy; ``judge``
    words a stop it made, reading a decided arm BEFORE ``admit`` makes it a prior. A test pairing
    no prior keeps none, and races on its sampler's order."""

    knobs: ClassVar[type[StrictModel]] = StrictModel
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset()
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset()
    consults: ClassVar[frozenset[type]] = frozenset()
    abort_lenses: ClassVar[Mapping[str, frozenset[str]]] = MappingProxyType({})
    stop_disqualifies: ClassVar[bool] = True
    # Whether it walks on over the origin panel's top-up (`runner/measure.py::measure_population`).
    tops_up: ClassVar[bool] = False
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
    def top_up(self) -> Test | None:
        return self if self.tops_up else None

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

    def judge(
        self, signal: StopSignal | None, key: ArmKey, labels: Mapping[ArmKey, str]
    ) -> Elimination | None:
        raise NotImplementedError

    def stop(self, outcome: WalkStop, gate: str, taken: int, **context: Any) -> StopSignal:
        """A stop on its sampler's blocks, in the one shape `block_context` reads back."""
        return StopSignal(
            self.node,
            outcome,
            {"gate": gate, "queries_scored": taken, "total_samples": self.n_cells, **context},
        )

    def block_context(self, signal: StopSignal) -> dict[str, Any] | None:
        """What every elimination of a stop it made names; ``None`` for another's stop."""
        if signal.check_name != self.node:
            return None
        cr = signal.check_result
        return {
            "gate": cr["gate"],
            "queries_scored": cr["queries_scored"],
            "total_queries": cr["total_samples"],
        }


# --- paired_t: CAPO's survival race (arXiv 2504.16005 §4) ---


# The population CAPO's selector keeps is the bench's (`OptimizerState.population`), banked beside this.
class CapoObjective(StateSlice, kind="capo_objective"):
    """What the race and the population rank on (§4), set by the initial population, which writes it first."""

    length_penalty: float
    # The longest initial prompt's scored length, the length term's divisor.
    length_norm: int

    def of(self, cell: GradedCell, chars: int) -> float:
        """Unclamped, so a long prompt can take a cell below zero."""
        fitness = float(ROW_GRADES["fitness"].read(cell))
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
        arm = _cell_objectives(rows(self.arm).cells[: self.queries_scored], self.objective)
        rivals = {
            pid: _cell_objectives(rows(pid).cells, self.objective) for pid in self.raced_against
        }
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


def _cell_objectives(cells: Sequence[GradedCell], objective: CapoObjective) -> dict[str, float]:
    graded = [cell for cell in cells if cell.scored]
    if not graded:
        return {}
    chars = prompt_chars(cells)
    if chars is None:
        raise ValueError(
            "every graded cell of this arm is a charged error, so none says how long its prompt is"
        )
    return {cell.key: objective.of(cell, chars) for cell in graded}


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
    knobs: ClassVar[type[StrictModel]] = PairedTKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({CapoObjective})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Progress, Replay})
    # Cut once μ others are significantly better: it can no longer be among the μ kept.
    consults: ClassVar[frozenset[type]] = frozenset({Survival})

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        self._progress, self._replay = ctx.read(Progress), ctx.read(Replay)
        self._alpha = ctx.knobs(PairedTKnobs).alpha
        self._survivors = ctx.knobs(SurvivalKnobs).size
        self._objective = ctx.slice(CapoObjective)

    @classmethod
    def round_facts(cls, round_result: Round) -> list[OptimizerFact]:
        arms = round_result.proposed
        if not arms:
            return []
        cut = eliminated_arms(round_result)
        return [
            OptimizerFact(
                key="cut", label="Cut", text=f"{cut} of {len(arms)} arms", value=cut, kind="stat"
            )
        ]

    @property
    def n_priors(self) -> int:
        return self.racing - 1

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        rows = {key: walk.taken for key, walk in view.walks.items()}
        readings: dict[ArmKey, dict[str, float]] = {
            cid: _cell_objectives(r, self._objective) for cid, r in rows.items()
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
                        "locked_in",
                        "settled",
                        len(rows[cid]),
                        raced_against=sorted(pid for pid in rows if pid != cid),
                    )
        return stops

    def judge(
        self, signal: StopSignal | None, key: ArmKey, labels: Mapping[ArmKey, str]
    ) -> Elimination | None:
        if signal is None or (context := self.block_context(signal)) is None:
            return None
        cr = signal.check_result

        def walk_order(keys: list[ArmKey]) -> list[ArmKey]:
            return [key for key in labels if key in keys]

        context["block"] = -(-cr["queries_scored"] // self.block_size)
        context["blocks"] = -(-cr["total_samples"] // self.block_size)
        context["raced_against"] = walk_order(cr["raced_against"])
        where = (
            f"at block {context['block']}/{context['blocks']} "
            f"(q{cr['queries_scored']}/{cr['total_samples']})"
        )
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


def minibatch_improves(
    bar: Mapping[str, float], child: Mapping[str, float]
) -> tuple[bool, float | None, float | None]:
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


class BeatsBarTest(Test):
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({MinibatchBars})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Replay})

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        self._replay = ctx.read(Replay)
        self._bars = ctx.recall(MinibatchBars, ctx.round_num).bars

    @property
    def n_priors(self) -> int:
        return 1

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        stops: dict[ArmKey, StopSignal] = {}
        for cid, walk in view.walks.items():
            arm_rows = walk.taken
            # Tested once, on its minibatch: a walk past it passed.
            if len(arm_rows) > self.block_size:
                continue
            if (held := self._bars.get(cid)) is None:
                raise KeyError(
                    f"{self.node} tests arm {cid[:8]}, for which no proposer this round banked a "
                    "bar: the gate reads each arm against its own parent"
                )
            parent_id, bar = held.parent_id, held.objectives
            accepted, sigma, sigma_prime = minibatch_improves(bar, cell_objectives(arm_rows))
            self._replay.decide(
                MinibatchTested(
                    arm=cid,
                    parent_id=parent_id,
                    parent_scores=bar,
                    sigma=sigma,
                    sigma_prime=sigma_prime,
                ),
                accepted,
            )
            if not accepted:
                stops[cid] = self.stop(
                    "eliminated",
                    "not_improved",
                    len(arm_rows),
                    parent_id=parent_id,
                    sigma=sigma,
                    sigma_prime=sigma_prime,
                )
        return stops

    def judge(
        self, signal: StopSignal | None, _key: ArmKey, _labels: Mapping[ArmKey, str]
    ) -> Elimination | None:
        if signal is None or (context := self.block_context(signal)) is None:
            return None
        cr = signal.check_result
        mean, bar = cr["sigma_prime"], cr["sigma"]
        reading = f"{mean:.3f} ≤ parent's {bar:.3f}" if mean is not None else "no shared cell"
        return Elimination(
            reason=(
                f"no gain on the minibatch q{cr['queries_scored']}/{cr['total_samples']}  {reading}"
            ),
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

# The one stop PoBB files, so the one its abort lens switches off: measurement stopped, NOT a verdict.
_GATE = "epsilon"

ABORT_LENS_SUPPRESS: dict[str, frozenset[str]] = {"all_off": frozenset({_GATE})}

# The browser's picklist, keyed as the `lens=` it sends; exactly what `mask/tree_lens.py` accepts.
ABORT_LENS_LABELS: Worded[str, str] = Worded(
    {
        Lens("abort", "all_off").spelling: "No early abort",
    }
)
assert set(ABORT_LENS_LABELS) == {Lens("abort", body).spelling for body in ABORT_LENS_SUPPRESS}, (
    "abort-lens vocabulary drift between ABORT_LENS_LABELS and ABORT_LENS_SUPPRESS"
)


class PoBBKnobs(RowKnobs):
    """Its first decision point is the bench's ``elimination_n_min``, which the δ ruler's warmth shares: aggression lives HERE."""

    # Under 0.5, so it never reaches a selector's admission bar and the two stops never cross.
    epsilon: Annotated[float, Knob(Estimand.STOPPING)] = Field(
        gt=0.0,
        lt=0.5,
        description="Stop a candidate when its posterior probability of being the "
        "round's best drops below this threshold. Smaller → fewer stops. It bounds each look, "
        "not the walk: over a walk's many looks an arm level with the best is cut more often "
        "than this. A stop ends "
        "measurement; under ``paired_election.vote: overlap`` it ends the arm's election too, "
        "since the panel that vote pairs on is read only for an arm walked to its draw's end. "
        "What is crowned is ``paired_election.crown``'s.",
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
            "``epsilon`` instead — the ``epsilon_floor_inverted`` coupling reports it."
        ),
    )
    epsilon_stop: Annotated[bool, Knob(Estimand.STOPPING)] = Field(
        description=(
            "Elimination: a candidate stops measuring once its posterior probability of being "
            "the round's best falls below ε(n). Off → no candidate is cut for futility."
        ),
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


def field_p_best(
    field: Mapping[ArmKey, CellSheet], cells: Collection[str]
) -> tuple[dict[ArmKey, float], dict[ArmKey, NDArray[np.float64]], RaschPosterior]:
    """Each member's posterior probability of being the field's best on *cells*, each member read
    on those it answered: one hierarchical Rasch fit of the field, θ and δ together, so a cell a
    member never answered is no hole, and a Monte Carlo over its θ draws, seeded by the read so a
    replay draws the same. The shares sum to 1; the fit rides beside them."""
    fit = fit_rasch(
        [
            Observation(key, cell, y)
            for key in field
            for cell, y in responses_of(field[key]).items()
            if cell in cells
        ]
    )
    if not fit.theta:
        return {}, {}, fit
    rng = np.random.default_rng(len(cells))
    draws = {
        ArmKey(key): rng.normal(fit.theta[key], fit.theta_se[key], _DRAWS) for key in fit.theta
    }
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
        self.epsilon_stop = knobs.epsilon_stop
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

    def check(
        self, field: Mapping[ArmKey, CellSheet], standing: Mapping[ArmKey, int]
    ) -> dict[ArmKey, PoBBStop]:
        """An arm is cut when its posterior P(best of parent and every arm standing) falls below
        ε(n), n its own depth on the cells the field is read on: under `per_round` the union of the
        rows the racers answered, else those every racer shares. *standing* holds each arm's
        budget: its rows, a top-up's the prior's it extends."""
        racing = [key for key in standing if key != self.parent]
        if not racing:
            return {}
        answered = {key: [c.key for c in field[key].scoreable] for key in racing}
        if self.union:
            read = dict.fromkeys(cell for key in racing for cell in answered[key])
        else:
            shared = set.intersection(*(set(answered[key]) for key in racing))
            read = dict.fromkeys(cell for cell in answered[racing[0]] if cell in shared)
        parent = [c.key for c in field.get(self.parent, NO_CELLS).scoreable]
        # Every posterior gate and the ε ramp read the depth the election's coverage floor counts.
        cells = list(theta_cells(read, parent, self.ruler))
        held = set(cells)
        depth = {key: len(held.intersection(answered[key])) for key in racing}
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
        stops: dict[ArmKey, PoBBStop] = {}
        for key in (key for key in racing if key in draws):
            rivals = {pid: field[pid] for pid in draws if pid != key}
            paired_breakdown = {pid: float(np.mean(draws[key] > draws[pid])) for pid in rivals}

            n = len(field[key].cells)
            if self._on_snapshot is not None:
                self._on_snapshot(RaceSnapshot(p_best[key], key, n, paired_breakdown))
            if not self.epsilon_stop or depth[key] < self.n_min or p_best[key] >= bar[key]:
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
                    "gate": _GATE,
                    "epsilon": float(bar[key]),
                },
                # The arm last, as its field was fit: the draws are seeded in that order.
                cells={
                    **{
                        pid: [c.key for c in rival.scoreable if c.key in held]
                        for pid, rival in rivals.items()
                    },
                    key: [cell for cell in cells if cell in set(answered[key])],
                },
                paired_breakdown=paired_breakdown,
            )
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
            # A cut in the top-up read the origin-panel rows too.
            raced = ctx.round_data.raced(side)
            rows = raced.by_key()
            if any(cell not in rows for cell in cells):
                return False
            field[side] = replace(raced, cells=tuple(rows[cell] for cell in cells))
        read = dict.fromkeys(cell for cells in self.cells.values() for cell in cells)
        p_best, _, _ = field_p_best(field, read)
        return self.arm in p_best and p_best[self.arm] < self.epsilon


def _reason(ctx: EliminationContext, labels: Mapping[ArmKey, str]) -> str:
    q = f"q{ctx['queries_scored']}/{ctx['total_queries']}"
    n = ctx["n_priors"]
    priors = f"(of {n} prior{'' if n == 1 else 's'})"
    return (
        f"eliminated {q}  p_best={ctx['p_best']:.1%} < eps={ctx['epsilon']:.0%}  "
        f"vs {labels[ctx['leader']]} {priors}"
    )


class PBestTest(Test):
    """Cut on the family-wise p_best (`PoBBCheck.check`) at each checkpoint the arms share; its
    top-up onto the origin panel is one more stretch of it."""

    knobs: ClassVar[type[StrictModel]] = PoBBKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset(
        {Lineage, Parent, Ruler, Bounds, Progress, Replay, Target}
    )
    abort_lenses: ClassVar[Mapping[str, frozenset[str]]] = ABORT_LENS_SUPPRESS
    # A PoBB stop ends the buying of an arm: a `draw` vote reads it on its draw, `overlap` never
    # seats it (`election.py::seated`).
    stop_disqualifies: ClassVar[bool] = False
    tops_up: ClassVar[bool] = True

    def __init__(self, ctx: NodeContext, panel: RoundSamples) -> None:
        super().__init__(ctx, panel)
        # The one prior no arm of this round labels; a cell it never answered is caught up, never borrowed.
        parent = ArmKey(ctx.read(Lineage).parent.id)
        self._replay = ctx.read(Replay)
        self.rows = knobs = ctx.knobs(PoBBKnobs)
        self.ruler = ruler = ctx.read(Ruler).delta_ruler
        self._check = PoBBCheck(
            knobs,
            n_min=ctx.read(Bounds).elimination_n_min,
            ruler=ruler,
            parent=parent,
            on_snapshot=ctx.read(Progress).race_standing,
        )
        self._graded = ctx.read(Target).graded
        own_rows = ctx.read(Parent).own_rows
        # The round's θ: the parent's on the ruler seated at its start; its centre where it reads none.
        seated = (
            None
            if ruler is None
            else fit_theta(
                responses_of(own_rows), ruler.entries(), binary=responses_binary(own_rows)
            )
        )
        self._round_theta = 0.0 if seated is None else seated[0]
        if own_rows:
            self._check.register_completed(own_rows, key=parent)

    @classmethod
    def limits(cls, node: str, selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        epsilon = selected.knobs_of(node, PoBBKnobs).epsilon
        return (
            OptimizerLimit(node=node, knob="epsilon", label="PoBB ε", value=epsilon, integer=False),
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
            self._check.n_min if self._check.epsilon_stop else None,
            self.block_size,
            {key: self._depth(key) for key in self._check.priors},
        )

    def _depth(self, key: ArmKey) -> int:
        """The rows a walk stands on before its own: a top-up's, the prior's it extends."""
        return len(self._check.priors.get(key, NO_CELLS).cells)

    def cut(self, view: View[ArmKey]) -> dict[ArmKey, StopSignal]:
        """An admitted arm walking again is topped up: its rows so far lead the stretch."""
        standing = {
            key: self._check.priors.get(key, NO_CELLS).merged(self._graded(walk.taken))
            for key, walk in view.walks.items()
        }
        budgets = {key: self._depth(key) + walk.budget for key, walk in view.walks.items()}
        return dict(self._check.check({**self._check.priors, **standing}, budgets))

    def judge(
        self, signal: StopSignal | None, key: ArmKey, labels: Mapping[ArmKey, str]
    ) -> Elimination | None:
        """Read off the priors BEFORE the arm joins them: the pool the stop rule tested against."""
        if not isinstance(signal, PoBBStop):
            return None
        context = signal.check_result
        self._replay.decide(EliminationCut.of(signal, key, self._check.parent), True)
        named = {**labels, self._check.parent: "parent"}
        return Elimination(reason=_reason(context, named), context=dict(context))
