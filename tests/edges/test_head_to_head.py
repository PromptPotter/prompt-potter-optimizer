"""A head-to-head reads its arms' origins off the pairing their lines filed
(`promptpotter/application/evidence/head_to_head.py`)."""

from world import World

from promptpotter.application.evidence.head_to_head import OriginsRead
from promptpotter.application.evidence.read import subject_evidence
from promptpotter.domain.cycle_paths import Subject


async def test_two_arms_origins_read_off_the_pairing_the_later_line_filed_as_its_origin_pass_banked(
    world: World,
) -> None:
    ran = await world.head_to_head({"p": "potter", "c": "capo"}, "pair", rows=40)
    subjects = [Subject(arm.hop.campaign_id) for arm in ran]
    table = subject_evidence(world.stores, subjects).head_to_head
    assert table is not None and table.guard.origins is OriginsRead.ALIKE, "one origin on one bench set read apart"
    filed = [r for arm in ran for r in world.records(arm.hop) if r.record_type == "origin_bench_paired"]
    assert filed, "neither line filed its origin's pass over the other's"
