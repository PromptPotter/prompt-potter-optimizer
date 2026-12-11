"""A family's ray (`promptpotter/infrastructure/store/family_ray_queries.py::build_family_ray`): a page, head or
older, is a slice of the rows its cycle's fold holds whole (`promptpotter/domain/cycle_state.py::CycleState`)."""

import copy
from typing import Any

import pytest
from world import World

from promptpotter.application.cycle_reads import open_family_ray
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.hierarchy import HierarchyStep
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.infrastructure.store import io, read_model
from promptpotter.infrastructure.store.read_model import LedgerIndex

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")

_LINES = 3000


def _warning(n: int) -> RoundWarningRecord:
    return RoundWarningRecord(kind="layer_parse_failure", message=str(n))


async def _long_ledger(world: World) -> CycleHop:
    """A minted cycle whose ledger narrates `_LINES` rows past its mint's, appended in batches."""
    hop = await world.minted()
    for batch in range(0, _LINES, 500):
        world.ledger(hop).append(*map(_warning, range(batch, batch + 500)))
    return hop


async def test_every_page_of_a_long_ray_is_a_slice_that_folds_no_line_and_opens_no_file(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    hop = await _long_ledger(world)

    def page(limit: int, before: str | None) -> tuple[list[HierarchyStep], str | None]:
        window = open_family_ray(world.stores, (hop,), limit=limit, before=before).window()
        return window.steps, window.cursor_prev

    whole, below = page(2 * _LINES, None)
    assert len(whole) >= _LINES and below is None, "guard: the whole read holds every row"
    fed: list[int] = []
    opened: list[object] = []
    feed = read_model._Feeder.line

    def counted(self: Any, at: int, raw: bytes) -> None:
        fed.append(at)
        feed(self, at, raw)

    def opening(real: Any) -> Any:
        def spied(*args: Any, **kwargs: Any) -> Any:
            opened.append(args[0])
            return real(*args, **kwargs)

        return spied

    monkeypatch.setattr(read_model._Feeder, "line", counted)
    monkeypatch.setattr(read_model, "read_tail", opening(io.read_tail))
    monkeypatch.setattr(read_model, "open_bytes_robust", opening(io.open_bytes_robust))
    pages: list[list[HierarchyStep]] = []
    cost: list[int] = []
    before: str | None = None
    while not pages or before is not None:
        fed.clear()
        steps, before = page(200, before)
        pages.insert(0, steps)
        cost.append(len(fed))
    assert cost == [0] * len(pages), f"pages from the head down folded lines: {cost}"
    assert not opened, f"a page opened its ledger {len(opened)} times"
    assert [step for steps in pages for step in steps] == whole, "the pages joined are not the whole read"


async def test_a_copy_of_the_fold_shares_its_rays_rows_and_a_fork_starts_with_none(world: World) -> None:
    hop = await _long_ledger(world)
    state = LedgerIndex.of(world.ledger(hop).path).live(CycleState)

    def rows(of: CycleState) -> list[Any]:
        return of.ray_page(False, None, None)[0]

    held = rows(state)
    assert len(held) >= _LINES, "guard: the fold holds every row"
    copied = copy.deepcopy(state)
    assert all(a is b for a, b in zip(rows(copied), held, strict=True)), "a copy of the fold copied its ray's rows"
    assert rows(state.forked()) == [], "a fork's start held its parent's rows"
    # Both feed on past the copy: each keeps its own next row, and neither the other's.
    for fold, n in ((copied, -1), (state, -2)):
        fold.at_offset += 1
        fold.feed(_warning(n))
    assert rows(state)[:-1] == held == rows(copied)[:-1], "a copy fed on moved the rows it shares"
    assert rows(state)[-1].row != rows(copied)[-1].row, "a copy and its source fed on hold one row"
