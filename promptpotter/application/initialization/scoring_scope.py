from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, assert_never

from promptpotter.application.datasets.authored import campaign_framing
from promptpotter.application.datasets.startability import campaign_dataset
from promptpotter.application.initialization.wiring import bind_cycle_session, bind_resolution
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.preflight import refuse_below_reasoning_floor
from promptpotter.application.session import Session, inner_spawn_of
from promptpotter.domain.arms import PointContext
from promptpotter.domain.campaign import CampaignCycle, Compare, Optimize
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import bound_book
from promptpotter.infrastructure.run_scope import RunScope, held, run_scope, scoped
from promptpotter.infrastructure.store.archive_queries import ArmOf, CampaignWalks, MemoryScope, OpenAt
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError

if TYPE_CHECKING:
    pass


def run_memory(session: Session) -> MemoryScope:
    """An L4 cell keeps the scope its spawner opened (`inner/spawn.py::_run_inner_campaign`)."""
    if isinstance(cell := run_scope().memory, ArmOf):
        return cell
    walks = CampaignWalks(session.store.campaigns, session.campaign_id)
    match purpose := session.purpose:
        case Optimize():
            return OpenAt(walks)
        case Compare(ruler_version=version):
            if version is None:
                raise ConflictError(
                    f"campaign {session.campaign_id} files no ruler version, so its search cannot be fenced: "
                    "start a fresh one",
                    code="ruler_unreadable",
                )
            return ArmOf(walks, version)
        case _:
            assert_never(purpose)


@contextmanager
def session_scope(session: Session) -> Iterator[RunScope]:
    """The scope's fields a session lays, for a run and a pass outside one."""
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
    # A run is refused at its mint (`initialization/mint.py::runnable_partition`); a pass outside one, here.
    refuse_below_reasoning_floor(session.store.root.home, session.pipeline_params.nodes.items())
    with session_scope(session):
        yield


@dataclass(frozen=True)
class OpenedDiagnostic:
    session: Session
    framing: TaskDecomposition

    @property
    def points(self) -> PointContext:
        return self.session.points(self.framing)


@asynccontextmanager
async def open_diagnostic(stores: Stores, at: CampaignCycle) -> AsyncIterator[OpenedDiagnostic]:
    """The one opener of every verb that scores a cycle's points outside its loop, and of the loop's saturation
    verify. It arms no control: the pass runs under its holder's (`paid_pass`'s `RunBoundary`, or the run's own)."""
    cycle = cycle_config(stores, at)
    async with bind_cycle_session(stores, at, campaign_dataset(stores, at.campaign)) as bound:
        session = bind_resolution(bound, cycle)
        # Its scope lays the spawn as `run_job`'s (`session_scope`); which cycle asks is its holder's control.
        with arm_diagnostic_scoring(session):
            yield OpenedDiagnostic(session, campaign_framing(stores, cycle.config, session.dataset))


@contextmanager
def verb_ledger(stores: Stores, hop: CycleHop) -> Iterator[CycleEventLog]:
    """Opened only where no scope is bound: a second handle on one file is a second appender."""
    path = stores.campaigns.ledger(hop)
    if (bound := run_scope().ledger) is not None:
        if bound.path != path:
            raise RuntimeError(f"a verb on {path} runs under {bound.path}'s scope")
        yield held(bound, CycleEventLog)
        return
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    # So what an L4 cell spends beneath the verb lands here, not only on the inner tree's ledger.
    if (book := bound_book()) is not None and book.ledger is None:
        book.ledger = ledger
    with scoped(ledger=ledger):
        yield ledger
