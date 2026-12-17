"""A cycle's file listing (`application/cycle_files.py::list_cycle_files`) is served in its order:
the cycle's files, then the campaign's, each by path segment, case folded first. A walk's own order
is the disk's. No two names differ by case alone, so the fact holds on a case-insensitive volume."""

from world import Shared, World

from promptpotter.application.cycle_files import list_cycle_files
from promptpotter.domain.cycle_paths import CycleHop

# At each depth, casefold order is not byte order (`Beta` < `alpha` in bytes), and `a.txt/` sorts
# after `a/` by segment but before it as a whole string ('.' < '/').
SORTED = [
    "a/delta/y.md",
    "a/Echo/z.md",
    "a/inner.md",
    "a.txt/x.md",
    "alpha.md",
    "Beta.txt",
    "Zeta.md",
    "zz/alpha.txt",
    "zz/Beta.txt",
    "zz/delta.txt",
    "zz/Gamma.txt",
]


def test_a_listing_is_served_sorted_by_segment_case_folded_first(world: World, line: Shared) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    root = stores.campaigns.cycle_dir(hop)
    assert len({n.casefold() for n in SORTED}) == len(SORTED), "guard: two names differ by case alone"
    for name in reversed(SORTED):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x")
    listed = list_cycle_files(stores, (CycleHop(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id),)).entries
    tops = {n.split("/")[0] for n in SORTED}
    ours = [e.path for e in listed if e.scope == "cycle" and e.path.split("/")[0] in tops]
    assert ours == SORTED, "the listing reached the browser in the disk's order"
    scopes = [e.scope for e in listed]
    assert scopes == sorted(scopes, key=lambda s: s != "cycle"), "a campaign file was served among the cycle's"
