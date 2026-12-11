"""A cycle stream's frames (`promptpotter/application/cycle_reads.py::cycle_event_frames`,
`promptpotter/infrastructure/projections/event_stream.py::CycleLedgerTail`): they read what its index has folded."""

from collections.abc import Callable
from typing import Any

import pytest
from world import Shared, World

from promptpotter.application import cycle_reads
from promptpotter.application.caller import Caller
from promptpotter.application.cycle_reads import cycle_event_frames
from promptpotter.application.read_params import CycleEventsParams
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain.command_kinds import filable
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.projection_envelope import ProjectionEnvelope
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.infrastructure.projections.event_stream import CycleLedgerTail
from promptpotter.infrastructure.store import io, read_model
from promptpotter.infrastructure.store.read_model import LedgerIndex


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_reconnect_a_line_lands_under_feeds_no_line_folded_and_misses_none(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores, hop = world.adopt(line).stores, line.made[0]
    caller = Caller(stores)
    viewed = CycleEventsParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id).viewed(caller)
    assert isinstance(served_dashboard(stores, hop), ServedDashboard), "guard: a warm index"
    fed: list[int] = []
    feed = read_model._Feeder.line

    def counted(self: Any, at: int, raw: bytes) -> None:
        fed.append(at)
        feed(self, at, raw)

    def landed_under(*args: Any, **kwargs: Any) -> Any:
        dash = served_dashboard(*args, **kwargs)
        stores.campaigns.append(hop, PricedKeyRecord(priced_key="under the connect"))
        fed.clear()
        return dash

    monkeypatch.setattr(read_model._Feeder, "line", counted)
    monkeypatch.setattr(cycle_reads, "served_dashboard", landed_under)
    frames = cycle_event_frames(caller, viewed)
    try:
        snapshot = await anext(frames)
        assert fed == [], f"the connect folded {len(fed)} lines its index held"
        record = await anext(frames)
    finally:
        await frames.aclose()
    assert isinstance(snapshot.payload, ServedDashboard) and snapshot.sequence <= snapshot.payload.at_offset + 1
    assert record.kind == "priced_key" and record.sequence == snapshot.payload.at_offset + 1, "the line was missed"


def _warning(n: int) -> RoundWarningRecord:
    return RoundWarningRecord(kind="layer_parse_failure", message=str(n))


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_tail_frames_each_line_at_its_offset_off_the_index_and_opens_no_ledger_file(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    hop = await world.minted()
    ledger = world.ledger(hop)
    for _ in range(6):
        ledger.append(*map(_warning, range(500)))
    index, kinds = LedgerIndex.of(ledger.path), filable(world.stores.identity)
    tail = CycleLedgerTail(world.stores.campaigns.cycle_dir(hop), hop.cycle_id, kinds)
    opened: list[object] = []

    def counted(*args: Any, **kwargs: Any) -> Any:
        opened.append(args[0])
        return open(*args, **kwargs)

    def framed(read: Callable[[], list[ProjectionEnvelope]]) -> list[tuple[str, int, object]]:
        """What *read* frames, every file `io` opens for it counted: the index stands at its file's end already."""
        index.line_count()
        with monkeypatch.context() as spied:
            spied.setattr(io, "open", counted, raising=False)
            return [(frame.kind, frame.sequence, frame.activity) for frame in read()]

    def lines(count: int) -> list[tuple[str, int, object]]:
        """The frames of the *count* lines just landed: each its own offset, all the activity at the head."""
        head = index.line_count()
        activity = index.view(CycleState, read=CycleState.chat).read_by(kinds)
        return [("round_warning", at, activity) for at in range(head - count, head)]

    head = index.line_count()
    assert framed(lambda: [tail.snapshot_frame()]) == [("stream_snapshot", head, lines(0) or lines(1)[0][2])]
    for count in (1, 1, 1, 3):
        ledger.append(*map(_warning, range(count)))
        assert framed(tail.read_new) == lines(count), f"an append of {count} was framed as other lines"
    with ledger.path.open("ab") as blank:
        blank.write(b"\n")
    assert framed(tail.read_new) == [], "a blank line was framed"
    ledger.append(_warning(0))
    assert framed(tail.read_new) == lines(1) and lines(1)[0][1] == head + 7, "a line past a blank one lost its offset"
    assert not opened, f"a connect and its batches opened the ledger {len(opened)} times through the tail"


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_ledger_made_again_below_a_tails_cursor_is_a_snapshot_at_its_new_head_and_no_line_is_missed(
    world: World,
) -> None:
    hop = await world.minted()
    ledger = world.ledger(hop)
    ledger.append(*map(_warning, range(20)))
    tail = CycleLedgerTail(world.stores.campaigns.cycle_dir(hop), hop.cycle_id, filable(world.stores.identity))
    stood = tail.snapshot_frame().sequence
    # Rewritten in place, never unlinked: the shape holds where an open handle refuses a delete.
    ledger.path.write_bytes(b"".join(ledger.path.read_bytes().splitlines(keepends=True)[:5]))
    restart = [(frame.kind, frame.sequence) for frame in tail.read_new()]
    assert restart == [("stream_snapshot", 5)], f"a tail standing at {stood} met its ledger made again as {restart}"
    ledger.append(*map(_warning, range(4)))
    landed = [(frame.kind, frame.sequence) for frame in tail.read_new()]
    assert landed == [("round_warning", at) for at in range(5, 9)], "lines past a restart were missed or misnumbered"
