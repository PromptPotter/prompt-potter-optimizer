"""The files that follow a cycle's log, and every act that writes the log from outside a run's own scope."""

from collections.abc import Callable
from typing import Any

from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import RESOLVED_RUN, CycleState
from promptpotter.domain.phases import ProducerState, StopReason
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import CycleMintedRecord
from promptpotter.domain.records.run_phase import ErrorRecord, RunPhaseRecord
from promptpotter.domain.records.run_wiring import PipelineRead, ResolvedRunRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.store.io import make_dirs
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projecting, Projection
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError

# THE files that follow a cycle's log, in the order its line reaches them: each made of the stores and the cycle's hop
# alone, registered from above (`maintenance/landing.py::complete_registries`).
CYCLE_FILES: list[Callable[[Stores, CycleHop], Projection]] = []


def following(stores: Stores, hop: CycleHop) -> Projecting:
    """THE hold of every file that follows *hop*'s log, joining a run's in this process: a line lands under the
    log's own lock (`io.py::append_lines`), and a file replaced whole reads the log under the log's `write_lock`, so of
    two processes' writes the last read every line. A readout appends, so no line it says is filed beside a run in another process."""
    assert CYCLE_FILES, "a cycle's log is written before its files are registered"
    held = LedgerIndex.of(stores.campaigns.ledger(hop)).projecting()
    for file in CYCLE_FILES:
        held.add(file(stores, hop))
    return held


def append(stores: Stores, hop: CycleHop, *records: CycleRecord) -> None:
    """*hop*'s, a run's own declarations included, through `ledger.py::append_record`, its files following."""
    with following(stores, hop):
        append_record(*records, on=CycleDir(stores.campaigns.cycle_dir(hop)))


def declare_stop(stores: Stores, hop: CycleHop, stop: RunPhaseRecord, *, error: ErrorRecord | None = None) -> None:
    """THE stop of a cycle, its run's own included: its ending, then its run boundary."""
    # Error first, so no reader finds the ending without it.
    append(stores, hop, *([] if error is None else [error]), stop)
    stores.campaigns.settle_inbox(hop)


def declare_ended(stores: Stores, hop: CycleHop, reason: StopReason) -> bool:
    """Ends a minted cycle on *reason*, where it has not ended; a vanished producer's only where its run is still
    owed (a pause since stands). Its caller asks first that no producer holds it (`holders.py::holder_of`)."""
    campaigns = stores.campaigns
    facts = campaigns.state(hop, CycleState.facts)
    if facts.minted is None or facts.ended is not None:
        return False
    if reason is StopReason.PRODUCER_VANISHED and campaigns.run_state(hop).producer.state is not ProducerState.SILENT:
        return False
    declare_stop(stores, hop, RunPhaseRecord.stop(reason))
    return True


def mint_cycle(stores: Stores, hop: CycleHop, minted: CycleMintedRecord | None = None) -> None:
    """THE mint, idempotent by content: a re-mint of what stands is a no-op, another refuses.
    *minted* defaults to a root's, with no seed, which makes its campaign; a fork's answers its
    campaign's delete."""
    minted, campaigns = minted or CycleMintedRecord(), stores.campaigns
    if minted.parent is None:
        make_dirs(campaigns.campaign_root_dir(hop.campaign_id))
    make_dirs(campaigns.cycle_dir(hop))
    held = campaigns.state(hop, CycleState.facts).minted
    if held is None:
        append(stores, hop, minted)
    elif held != minted.model_copy(update={"timestamp": held.timestamp}):
        raise ConflictError(
            f"cycle {hop.cycle_id} is minted already, on another seed or cut",
            code="cycle_minted_otherwise",
            next_acts=(NextAct(kind=CommandKind.OPEN_FORK_DRAFT),),
        )


def write_resolved_run(
    stores: Stores,
    hop: CycleHop,
    read: PipelineRead,
    *,
    experiment: dict[str, Any] | None,
    panel_moved: bool,
    standing_refusal: Refusal | None,
    model_floors: dict[str, NodeCall],
) -> None:
    """Appended whenever this launch resolves other than the chain holds: its own roster, whether it moved off
    the standing one, or what the standing roster refused (`Session.record_resolved_run`); the chain's first
    roster stands (`STANDING_ROSTER`; the readout says either at INIT's exit)."""
    last = stores.campaigns.read(hop, RESOLVED_RUN)
    record = ResolvedRunRecord(
        read=read,
        experiment=experiment,
        model_floors=model_floors,
        panel_moved=panel_moved,
        standing_refusal=standing_refusal,
    )
    if last is None or last.model_dump(exclude={"timestamp"}) != record.model_dump(exclude={"timestamp"}):
        append(stores, hop, record)
