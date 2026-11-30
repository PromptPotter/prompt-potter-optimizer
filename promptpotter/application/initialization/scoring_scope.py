from __future__ import annotations

from asyncio import CancelledError
from collections.abc import AsyncIterator, Awaitable, Iterator
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, assert_never

from promptpotter.application.bench.task_context import campaign_framing
from promptpotter.application.datasets.startability import campaign_dataset
from promptpotter.application.initialization.wiring import bind_cycle_session, bind_resolution
from promptpotter.application.pipeline_resolve import Resolution, cycle_config
from promptpotter.application.preflight import refuse_below_reasoning_floor
from promptpotter.application.run_phase_control import RunControl
from promptpotter.application.scoring.classification import build_degradation_checks
from promptpotter.application.scoring.evaluators import campaign_owners
from promptpotter.application.scoring.judges.registry import build_evaluators
from promptpotter.application.session import ScorerSetup, Session, inner_spawn_of
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bench import BankPartition
from promptpotter.domain.campaign import CampaignCycle, Compare, Optimize
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.phases import stop_refused
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import bound_book
from promptpotter.infrastructure.run_scope import UNBOUND, RunScope, held, run_scope, scoped
from promptpotter.infrastructure.store.archive_queries import (
    ArmOf,
    CampaignWalks,
    MemoryScope,
    OpenAt,
)
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import DiagnosticError

if TYPE_CHECKING:
    from promptpotter.application.scoring.search_point_scorer import DrivenPass


def scorer_setup(session: Session, graded: Resolution, *, partition: BankPartition) -> ScorerSetup:
    """What *session* scores under *graded*, built whole once per launch, pass or criterion lock."""
    owners = campaign_owners(
        session.backend_client.connector, session.bound_resolution.chain.observation_keys
    )
    scorer = graded.proven_scorer(owners)
    return ScorerSetup(
        scorer=scorer,
        grading=graded.grading,
        partition=partition,
        degradation_checks=tuple(build_degradation_checks(graded.cycle.config)),
        judges=build_evaluators(graded.cycle.config.judges, beside=owners),
        basis=FoldBasis.of(scorer, session.bound_resolution.chain),
    )


def run_memory(session: Session) -> MemoryScope:
    """What a run on *session* remembers, by its purpose; an L4 cell keeps the scope its spawner
    opened (`inner/spawn.py::_run_inner_campaign`)."""
    if isinstance(cell := run_scope().memory, ArmOf):
        return cell
    walks = CampaignWalks(session.store.campaigns, session.campaign_id)
    match purpose := session.purpose:
        case Optimize():
            return OpenAt(walks)
        case Compare(arm=arm):
            record = session.store.campaigns.load_group(arm.head_to_head_id)
            assert record is not None, "an arm's mint declares its head-to-head"
            return ArmOf(walks, record.ruler_version)
        case _:
            assert_never(purpose)


@contextmanager
def session_scope(session: Session) -> Iterator[RunScope]:
    """The scope's fields a session lays, spelled once for a run (`runner/entry.py::run_optimization`)
    and a pass outside one: what it remembers; and on its client, for the block, the spawn its
    cells take."""
    client = session.backend_client
    held = client.workload
    # Entered under the memory just scoped: its ruler reads it.
    with scoped(memory=run_memory(session)) as scope:
        client.workload = replace(held, spawn=inner_spawn_of(session))
        try:
            yield scope
        finally:
            client.workload = held


@contextmanager
def arm_diagnostic_scoring(session: Session) -> Iterator[None]:
    """The pass's scoring, under the scope a run on *session* would take, for the block."""
    # A run is refused at its mint (`initialization/mint.py::refuse_unrunnable`); a pass outside one, here.
    refuse_below_reasoning_floor(session.pipeline_params.nodes.items())
    with session_scope(session):
        session.state.scoring = scorer_setup(
            session, session.bound_resolution, partition=session.drawn
        )
        yield


@dataclass(frozen=True)
class OpenedDiagnostic:
    session: Session
    config: CampaignConfig
    framing: TaskDecomposition

    @property
    def points(self) -> PointContext:
        return self.session.points(self.framing)


@asynccontextmanager
async def open_diagnostic(
    stores: Stores, at: CampaignCycle, *, acting: str | None = None
) -> AsyncIterator[OpenedDiagnostic]:
    """The one opener of every verb that scores a cycle's points outside its loop: its scope is
    the block's, so a pass the loop runs leaves the loop's own standing. *acting* is the command
    the pass acts for, whose `cancel` stops it."""
    hop = at.hop
    cycle = cycle_config(stores, at)
    config = cycle.config
    async with bind_cycle_session(stores, at, campaign_dataset(stores, at.campaign)) as bound:
        session = bind_resolution(bound, cycle)
        # Its cycle's pause stops the pass; the loop's skip and look-ahead are the loop's to spend.
        session.span.control = RunControl(
            commands=stores.commands,
            enclosing=(stores.campaigns.subject(hop),),
            acting=() if acting is None else (acting,),
        )
        # Its scope spawns as `run_optimization`'s: a pp-self point's connector dispatches no inner run without it.
        with arm_diagnostic_scoring(session):
            yield OpenedDiagnostic(
                session, config, campaign_framing(stores, config, session.dataset)
            )


async def diagnostic_pass(scoring: Awaitable[DrivenPass[str]], session: Session) -> DrivenPass[str]:
    """Nothing above a diagnostic verb catches the round loop's ``StopLoop``; a pause it asked
    comes back with the cells its one walk took."""
    try:
        driven = await scoring
    except StopLoop as stop:
        raise stop_refused(stop.reason, unmeasured=stop.unmeasured) from None
    if (halt := driven.halt) is not None:
        if isinstance(halt, StopLoop):
            raise stop_refused(halt.reason, unmeasured=halt.unmeasured) from None
        if not isinstance(halt, KeyboardInterrupt | CancelledError) or not (
            session.span.control.paused(halt)
        ):
            raise halt
        return driven
    if (stopped := driven.only.stopped) is not None:
        raise DiagnosticError(
            f"Scoring stopped after {len(driven.only.sheet)} cell(s): {stopped}. A reading "
            "over part of the pass would describe the stop, not the configuration."
        )
    return driven


@contextmanager
def verb_ledger(stores: Stores, hop: CycleHop) -> Iterator[CycleEventLog]:
    """*hop*'s, opened only where no scope is bound, asked before it opens: a second handle on one
    file is a second appender. A muted scope, or one bound on another ledger, is refused: a muted
    pass sends nothing, and the verb would land there."""
    path = stores.campaigns.ledger(hop)
    if (bound := run_scope().ledger) is None:
        raise RuntimeError(f"a verb on {path} runs under a muted scope")
    if bound is not UNBOUND:
        if bound.path != path:
            raise RuntimeError(f"a verb on {path} runs under {bound.path}'s scope")
        yield held(bound, CycleEventLog)
        return
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    # So what an L4 cell spends beneath the verb lands here, not only on the sandbox's ledger.
    if (book := bound_book()) is not None and book.ledger is None:
        book.ledger = ledger
    with scoped(ledger=ledger):
        yield ledger
