"""State an optimizer carries ACROSS rounds rides ``slices``, what one round produced ``outputs`` by round: a bare field does not survive a resume."""

import functools
import random
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, cast

from promptpotter.application.bench.difficulty import DifficultyView
from promptpotter.application.intelligence.earned_blocks import CampaignSurvey
from promptpotter.application.intelligence.indexes.axis import AxisIndex
from promptpotter.application.intelligence.indexes.sample import SampleIndex
from promptpotter.application.optimizer_contract import RoundSamples, Steer
from promptpotter.application.optimizer_manifest import ManifestSelection, RoundPlan, steered_selection
from promptpotter.application.scoring.formula.compiler import grader_calls
from promptpotter.application.scoring.paired import RoundPairs, grade_measurands
from promptpotter.application.scoring.round_analysis import ended_on
from promptpotter.domain.arms import Broken, Concluded, Cut, PointContext, arm_end
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cycle_state import CYCLE_FACTS, StandingRounds
from promptpotter.domain.failures import RuntimeFailure, rf_dedup_key
from promptpotter.domain.fitness_fold import arm_folds
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.optimizer_state import OptimizerState, RoundOutput, StateSlice
from promptpotter.domain.paired_reading import ArmKey, ReadingState, RoundArm
from promptpotter.domain.phases import StopOutcome, stop_reason_outcome
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.records.decision import DecisionRecord
from promptpotter.domain.records.rounds import RoundProposedRecord
from promptpotter.domain.round import Election, InRunCells, Round, RoundRows, sealed
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.run_standing import declared_selection, line_reference, measured_arm
from promptpotter.domain.scoring import NO_CELLS, CellSheet
from promptpotter.domain.search_point import JobSearchPoint, TaskDecomposition
from promptpotter.domain.spend import METER_KINDS, NOTHING_METERED, MeterAmount
from promptpotter.domain.verification import BenchPasses
from promptpotter.infrastructure.store.read_model import Moment

if TYPE_CHECKING:
    from promptpotter.application.session import Session


def _sibling_runtime_failures(session: Session) -> list[RuntimeFailure]:
    """Only a sibling that reached a natural conclusion carries trustworthy failures — as of this cycle's mint, so a resume reads what its first process read."""
    # This campaign's own forks under either purpose, so an arm reads only its own line.
    campaigns = session.store.campaigns
    moment = Moment(campaigns.ledger(session.hop), 0)
    out: list[RuntimeFailure] = []
    for hop in campaigns.campaign_cycle_hops(session.campaign_id):
        if hop == session.hop:
            continue
        reason = campaigns.read(hop, CYCLE_FACTS, moment=moment).stop_reason
        if reason is None or stop_reason_outcome(reason) is not StopOutcome.SUCCESS:
            continue
        rounds = campaigns.standing_rounds(hop, moment=moment).rounds
        out.extend(rf for at in sorted(rounds) if at > 0 for rf in _cut_failures(rounds[at]))
    return out


def _cut_failures(rr: Round) -> list[RuntimeFailure]:
    return [
        arm.reason.failure for arm in rr.proposed.values() if isinstance(arm, Cut) and isinstance(arm.reason, Broken)
    ]


def _distinct(failures: Sequence[RuntimeFailure]) -> list[RuntimeFailure]:
    out: dict[tuple[str, str, str], RuntimeFailure] = {}
    for rf in failures:
        out.setdefault(rf_dedup_key(rf), rf)
    return list(out.values())


def _assert_overlay_preserved(sp: JobSearchPoint, session_pipeline_params: PipelineParams) -> None:
    """``content_hash`` flips on an overlay edit only if those keys survive into ``sp.pipeline_params``."""
    for node, cfg in session_pipeline_params.nodes.items():
        missing = set(cfg.laid_keys()) - set(sp.pipeline_params.node(node).laid_keys())
        assert not missing, (
            f"overlay keys stripped from {node}: {sorted(missing)} — "
            "the origin must carry session.pipeline_params, not a sparse schema view"
        )


@dataclass
class Cycle:
    session: Session
    slices: SliceMap
    difficulty: DifficultyView
    # Read once at the cycle's open (`initialization/open_cycle.py::open_line_cycle`): what every round's earned blocks mine.
    survey: CampaignSurvey
    # Round 0 before it closes, its head the origin as INIT's exit resolved it.
    _seated: Round
    # By round, what each round not yet closed has produced, which its close banks (`close_state`).
    outputs: dict[int, dict[str, RoundOutput]] = field(default_factory=dict)
    _axes: AxisIndex | None = None
    _sibling_failures: list[RuntimeFailure] | None = None

    # The rounds laid over the seat by number, so ``rounds[0]`` is never absent (`restate_rounds`).
    _rounds: list[Round] = field(default_factory=list)
    population: list[OptSearchPoint] = field(default_factory=list)
    framing: TaskDecomposition = field(default_factory=TaskDecomposition)
    sample_index: SampleIndex | None = None
    pending_decisions: list[DecisionRecord] = field(default_factory=list)
    bench_passes: BenchPasses | None = None
    # Bumped by every write to `_rounds`: the memos below key on it, never on a round's address.
    _rounds_version: int = 0
    # `measured_pool`'s fold at a version.
    _pool: tuple[int, dict[str, tuple[OptSearchPoint, CellSheet]]] | None = None
    # `sealed_rounds`' copies at a version.
    _sealed: tuple[int, tuple[Round, ...]] | None = None
    # Every round's walks, re-folded only for a round the last restatement replaced.
    in_run_cells: InRunCells = field(default_factory=lambda: InRunCells(()))

    @classmethod
    def start(cls, arm: Concluded, *, framing: TaskDecomposition, session: Session, survey: CampaignSurvey) -> Cycle:
        sp = session.points(framing).job(arm.individual)
        _assert_overlay_preserved(sp, session.pipeline_params)
        selected = session.optimizer
        schema = session.bound_resolution.chain
        key, rows = ArmKey(arm.individual.id), session.evaluator_setup.evaluator.graded(())
        seated = ended_on(
            Election.closed(
                leading=key,
                ending=RoundEnding.ADOPTED,
                adopted=None,
                electable=[],
                elects_on=selected.elects_on(session.evaluator_setup.evaluator.graded_parts),
                crowned_at=None,
                not_separated=None,
            ),
            round=0,
            arms={key: arm},
            folds=arm_folds({key: arm}, {key: rows}, schema),
            caught={},
            rows=RoundRows(cells={key: rows}),
            priors=(),
            panel=ReadingState.SAME_INDIVIDUAL,
            permanent=True,
        )
        cycle = cls(
            session=session,
            slices=SliceMap(selected.slices),
            survey=survey,
            difficulty=DifficultyView.open(session, origin=arm.config_key),
            _seated=seated,
            framing=framing,
        )
        selected.refuse_pipeline(schema)
        cycle.restate_rounds([])
        return cycle

    @property
    def config(self) -> CampaignConfig:
        return self.session.bound_resolution.cycle.config

    @property
    def pairs(self) -> RoundPairs:
        """What every pair this cycle reads in decision scope shares."""
        session = self.session
        return RoundPairs(
            path=(session.hop,),
            instrument_id=session.instrument_id,
            dataset_hash=session.bank.dataset_hash,
            measurands=tuple(grade_measurands(session.evaluator_setup.evaluator)),
        )

    @property
    def origin(self) -> OptSearchPoint:
        """Round 0's head: the one answer to which individual is the line's origin."""
        return self._rounds[0].head.individual

    def reopen_difficulty(self) -> None:
        """Round 0's view again, on the evaluator its walk bound."""
        self.difficulty = DifficultyView.open(self.session, origin=self._rounds[0].head.config_key)

    def rng(self, round_num: int, tag: str) -> random.Random:
        """A function of ``run_seed``, the root's draw, *round_num* and *tag* alone, so a resume
        redraws the same and two roots of one treatment draw apart."""
        draw, seed = self.session.campaign.draw, f"{self.config.run_seed}"
        if draw is not None:
            seed = f"{seed}:{draw}"
        return random.Random(f"{seed}:{round_num}:{tag}")

    @property
    def selection(self) -> Round:
        return declared_selection(self.rounds)

    @property
    def adopted(self) -> Concluded:
        """The declared pick (`declared_selection`'s head): the bar every round's arms are read against."""
        picked = self.selection.head
        assert picked is not None, "a closed round names the individual it ended on"
        return picked

    @property
    def adopted_point(self) -> JobSearchPoint:
        return self.points.measured(self.adopted)

    @property
    def points(self) -> PointContext:
        return self.session.points(self.framing)

    def measured(self, individual_id: str) -> Concluded:
        """The individual's latest arm a round of this cycle concluded."""
        return measured_arm(self.rounds, individual_id)

    def measured_pool(self) -> dict[str, tuple[OptSearchPoint, CellSheet]]:
        """Every individual a CLOSED round concluded but one refused before a cell, by id in the order first measured, with its cells merged."""
        if self._pool is not None and self._pool[0] == self._rounds_version:
            return self._pool[1]
        closed = self.closed_rounds
        held: dict[str, tuple[OptSearchPoint, CellSheet]] = {}
        for rr in closed:
            for key, arm in rr.arms.items():
                if isinstance(arm, Concluded) and arm_end(arm) != "invalid":
                    # By individual, never arm key: a key names a slot, and readers ask by id.
                    individual = arm.individual
                    _, rows = held.get(individual.id, (individual, NO_CELLS))
                    held[individual.id] = (individual, rows.merged(rr.rows(key)))
        self._pool = (self._rounds_version, held)
        return held

    def replay_priors(self, priors: list[Round]) -> None:
        """The line's closes laid over the seat; none re-seats it, as a fork cut at round 0 does."""
        self.restate_rounds(sorted(priors, key=lambda rr: rr.round))
        self.population = []
        self.slices = SliceMap(self.session.optimizer.slices)
        if not priors:
            return
        last = self.rounds[-1]
        self.population = list(last.closed_state.population)
        self.slices.seat(last.closed_state)

    @property
    def rounds(self) -> Sequence[Round]:
        return self._rounds

    @property
    def closes(self) -> StandingRounds:
        """The line's closes as its chain stands them, a fork's included: its standing's fold."""
        return self.session.store.campaigns.standing_rounds(self.session.hop, moment=None)

    def restate_rounds(self, rounds: list[Round]) -> None:
        """The rounds' ONE writer, laid over the seat, so a version-keyed memo reads none stale."""
        if not rounds or rounds[0].round:
            rounds = [self._seated, *rounds]
        self._rounds = rounds
        self._rounds_version += 1
        self.in_run_cells = InRunCells(rounds)

    def lay(self, rr: Round) -> Round:
        slot = next(i for i, held in enumerate(self._rounds) if held.round == rr.round)
        self.restate_rounds([*self._rounds[:slot], rr, *self._rounds[slot + 1 :]])
        return rr

    @property
    def sealed_rounds(self) -> tuple[Round, ...]:
        """Every round less its optimizer state, copied once per version of the rounds."""
        if self._sealed is None or self._sealed[0] != self._rounds_version:
            self._sealed = (self._rounds_version, sealed(self._rounds))
        return self._sealed[1]

    @property
    def closed_rounds(self) -> list[Round]:
        """``at_offset`` is a round's close: one a stop caught between election and close is no result."""
        return [rr for rr in self.rounds if rr.at_offset is not None]

    def unwind_unclosed(self) -> None:
        closed = self.closed_rounds
        self.restate_rounds(closed)
        # An unclosed round's decisions go with it: its re-entry decides them again.
        held = {rr.round for rr in closed}
        self.pending_decisions = [d for d in self.pending_decisions if d.round in held]

    def absorb_round(self, rr: Round) -> None:
        self.restate_rounds([*self.closed_rounds, rr])

    @property
    def line_reference(self) -> RoundArm:
        """The line's parent (`run_standing.py::line_reference`): what the proposer mutates."""
        return line_reference(self.rounds, origin=ArmKey(self.origin.id))

    @property
    def parent(self) -> OptSearchPoint:
        """The line's parent as an individual: its crown, an arm its selector moved the line to uncrowned, else C0."""
        at = self.line_reference
        head = next(rr for rr in self.rounds if rr.round == at.round).arms[at.arm]
        assert isinstance(head, Concluded), "a line stands on an arm it concluded"
        return head.individual

    @property
    def parent_point(self) -> JobSearchPoint:
        return self.points.job(self.parent)

    def banked_walk(self, round_num: int) -> RoundProposedRecord | None:
        session = self.session
        return session.store.campaigns.standing_rounds(session.hop, moment=None).proposals.get(round_num)

    def resume_holds(self) -> MeterAmount | None:
        """What a resume's book holds before its first cell: the bench's set-aside again, once round 0 closed
        (`origin.py::origin_gate`). ``None`` where it may send anything first or its cell is no one send: a round
        whose walk is not banked, a graded row, a connector holding its own sends; or where another live cycle of
        the campaign moves what is left."""
        session, closed = self.session, self.closed_rounds
        campaigns = session.store.campaigns
        if (
            (closed and self.banked_walk(closed[-1].round + 1) is None)
            or grader_calls(self.config.evaluator)
            or session.backend_client.connector.holds_own_sends
            or any(
                campaigns.holder(at) for at in campaigns.campaign_cycle_hops(session.campaign_id) if at != session.hop
            )
        ):
            return None
        if self.bench_passes is None or "bench" not in METER_KINDS[ceiling_meter(session.purpose)]:
            return NOTHING_METERED
        return MeterAmount(usd=self.bench_passes.reserve_usd, tokens=self.bench_passes.reserve_tokens)

    def seat_walk(self, round_num: int, walked: OptimizerState) -> None:
        """A replayed walk runs no proposer: the cycle takes up the state its first walk left."""
        self.population = list(walked.population)
        self.slices.seat(walked)
        self.outputs[round_num] = dict(walked.outputs)

    def _held(self, round_num: int) -> Round | None:
        return next((rr for rr in self.rounds if rr.round == round_num), None)

    def output[O: RoundOutput](self, kind: type[O], round_num: int) -> O:
        """What *round_num* produced of *kind*: banked once it closed, else pending, else ``kind()`` — never for a written-first kind."""
        held = self._held(round_num)
        if held is not None and held.optimizer_state is not None:
            return held.optimizer_state.output(kind)
        pending = self.outputs.get(round_num, {}).get(kind.kind)
        if pending is None and kind.written_first():
            raise KeyError(f"round {round_num} holds no {kind.kind!r}: its writer has not run")
        return kind() if pending is None else cast("O", pending)

    def emit(self, output: RoundOutput, round_num: int) -> None:
        """Pending until *round_num* closes: a closed round is never written again."""
        held = self._held(round_num)
        if held is not None and held.optimizer_state is not None:
            raise ValueError(f"round {round_num} has closed: its {output.kind!r} is written")
        self.outputs.setdefault(round_num, {})[output.kind] = output

    def close_state(self, round_num: int) -> OptimizerState:
        """`round_state`, the round's pending outputs taken: none may stand for another round."""
        if stray := sorted(r for r in self.outputs if r != round_num):
            raise ValueError(f"round {round_num} closes with outputs pending for rounds {stray}")
        state = self.round_state(round_num)
        self.outputs.pop(round_num, None)
        return state

    def round_state(self, round_num: int) -> OptimizerState:
        """The ONE builder of a round's state: its slices as they stand and every output kind it carries."""
        selected = self.session.optimizer
        produced = self.outputs.get(round_num, {})
        return OptimizerState(
            manifest=selected.name,
            population=list(self.population),
            prompt_hashes=selected.prompt_hashes(),
            slices=self.slices.held(),
            outputs={
                kind.kind: produced[kind.kind] if kind.kind in produced else kind()
                for kind in selected.outputs
                if kind.kind in produced or not kind.written_first()
            },
        )

    def axes(self) -> AxisIndex | None:
        """Over the CLOSED rounds: a round's adapt reads the flips before its own, as a resume does."""
        if self.sample_index is None:
            return None
        if self._axes is None:
            unit = self.session.evaluator_setup.evaluator.role("fitness").unit
            self._axes = AxisIndex(self.sample_index, self.session.bound_resolution.chain, unit)
        self._axes.refresh(self.closed_rounds)
        return self._axes

    def runtime_failures(self) -> list[RuntimeFailure]:
        """Concluded sibling forks' first, then this cycle's own rounds, each distinct config once."""
        if self._sibling_failures is None:
            self._sibling_failures = _sibling_runtime_failures(self.session)
        own = (rf for rr in self.rounds for rf in _cut_failures(rr))
        return _distinct([*self._sibling_failures, *own])


class SliceMap:
    """The state slices a cycle holds, one per kind its manifest carries, a written-first kind once its writer ran; the close banks them."""

    def __init__(self, kinds: Iterable[type[StateSlice]]) -> None:
        self._carried = {kind.kind: kind for kind in kinds}
        self._held: dict[str, StateSlice] = {
            name: kind() for name, kind in self._carried.items() if not kind.written_first()
        }

    def carries(self, kind: type[StateSlice]) -> bool:
        return self._carried.get(kind.kind) is kind

    def get[S: StateSlice](self, kind: type[S]) -> S:
        if not self.carries(kind):
            raise KeyError(f"the manifest carries no {kind.kind!r} slice")
        found = self._held.get(kind.kind)
        if not isinstance(found, kind):
            raise ValueError(f"the {kind.kind!r} slice is read before its writer ran")
        return found

    def put(self, value: StateSlice) -> None:
        if self._carried.get(value.kind) is not type(value):
            raise KeyError(f"the manifest carries no {value.kind!r} slice")
        self._held[value.kind] = value

    def held(self) -> dict[str, StateSlice]:
        return dict(self._held)

    def seat(self, banked: OptimizerState) -> None:
        """Take up what *banked* holds: a resume or a fork re-seats the cycle there."""
        unwritten = {k for k, kind in self._carried.items() if kind.written_first()}
        if not set(self._carried) - unwritten <= set(banked.slices) <= set(self._carried):
            raise ValueError(
                f"{banked.manifest!r} banked slices {sorted(banked.slices)}, "
                f"but its manifest carries {sorted(self._carried)}"
            )
        self._held = dict(banked.slices)


@dataclass
class RoundContext:
    """A member never sees it: each is handed the ``NodeContext`` the bench builds over it."""

    cycle: Cycle
    round_num: int
    # What the round walks (`runner/round.py::round_context`): check-in's, then the optimizer's.
    plan: RoundPlan
    # The round's one context holds its draw, set where its sampler drew; none before it or off a round.
    drew: RoundSamples | None = None
    _steered: tuple[Steer, ManifestSelection] | None = field(default=None, init=False)

    @functools.cached_property
    def labels_held(self) -> int:
        session = self.cycle.session
        return session.store.campaigns.labels_held(session.hop, self.round_num)

    @property
    def optimizer(self) -> ManifestSelection:
        """The cycle's selection with its `Steer` laid last as it stands (ADAPT lays it mid-round)
        what a member's walk reads; identity, roster and plan read `Launch.optimizer`."""
        cycle, selected = self.cycle, self.cycle.session.optimizer
        if not cycle.slices.carries(Steer) or not (steer := cycle.slices.get(Steer)).nodes:
            return selected
        if self._steered is None or self._steered[0] != steer:
            self._steered = (steer, steered_selection(selected, cycle.config.optimization, steer))
        return self._steered[1]

    @property
    def panel(self) -> RoundSamples:
        if self.drew is None:
            raise LookupError(f"round {self.round_num}'s context holds no draw")
        return self.drew
