"""A nested address's input stamp (`promptpotter/application/read_params.py::HierarchySubtreeParams`): it stands on the
stores its body reads, so no write the body reads is answered 304 and no other write re-asks it."""

from pathlib import Path

from offline_world import Router
from world import World

from promptpotter.application.caller import Caller
from promptpotter.application.read_params import HierarchySubtreeParams
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.infrastructure.store.stores import Stores, inner_tree


def _stamp(stores: Stores, address: str) -> object:
    return HierarchySubtreeParams(address=address).validated(Caller(stores)).version


async def _nested(stores: Stores, offline: Router, tmp_path: Path) -> tuple[CycleHop, Stores, CycleHop, CycleHop]:
    """An outer campaign whose cycle's inner tree holds two campaigns: the outer hop, the tree, the two."""
    outer = await World(stores, offline, tmp_path).minted()
    tree = inner_tree(stores, (outer,))
    inner = World(tree, offline, tmp_path)
    return outer, tree, await inner.minted(), await inner.minted()


async def test_a_nested_addresss_stamp_stands_while_its_sibling_appends_and_the_outers_moves(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    outer, tree, mine, sibling = await _nested(built_stores, offline, tmp_path)
    assert mine.campaign_id != sibling.campaign_id, "guard: two inner campaigns"
    nested = Subject(mine.campaign_id, inside=(outer,)).address
    stood, above = _stamp(built_stores, nested), _stamp(built_stores, outer.campaign_id)
    tree.campaigns.append(sibling, PricedKeyRecord(priced_key="a sibling's"))
    assert _stamp(built_stores, nested) == stood, "a sibling's append re-asked the nested address"
    assert _stamp(built_stores, outer.campaign_id) != above, "the outer's stamp stood over a write under it"


async def test_a_nested_addresss_stamp_moves_on_each_write_its_body_reads(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    # The body builds its own campaign and places it down each enclosing campaign's lines: a 304 over either is stale.
    outer, tree, mine, _ = await _nested(built_stores, offline, tmp_path)
    nested = Subject(mine.campaign_id, inside=(outer,)).address
    assert HierarchySubtreeParams(address=nested).answer(Caller(built_stores)).address == nested, "guard: it answers"
    stood = _stamp(built_stores, nested)
    tree.campaigns.append(mine, PricedKeyRecord(priced_key="its own"))
    own = _stamp(built_stores, nested)
    assert own != stood, "its own append left the nested stamp standing"
    built_stores.campaigns.append(outer, PricedKeyRecord(priced_key="its enclosing cycle's"))
    assert _stamp(built_stores, nested) != own, "an enclosing campaign's append left the nested stamp standing"
