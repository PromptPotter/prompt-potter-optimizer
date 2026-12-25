"""Rules of the held-out partition (`promptpotter/domain/bench.py::partition_bank`): no held-out row reaches the search side, a
shot or the index the optimizers read."""

from promptpotter.application.datasets.loaders import samples_from_dicts
from promptpotter.application.inner.tasks import InnerTasks, ResolvedInnerPanel
from promptpotter.application.intelligence.indexes.sample import SampleIndex
from promptpotter.application.optimizers.potter.validators import l1_shots_in_demo_pool
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import DatasetSplit, partition_bank
from promptpotter.infrastructure.store.archive_queries import SampleFoldRow
from rules.identity_values import _GEOMETRY, _split_bank


def test_no_held_out_row_sits_on_the_search_side_or_in_a_shot() -> None:
    # Nor reaches a round panel or an archive view.
    bank, split, part = _split_bank()
    held = {s.id for s in (*part.bench, *part.demo, *part.validation)}
    assert (len(part.bench), len(part.demo), len(part.validation), len(part.search)) == (12, 6, 6, 36), (
        "the partition held out another count than its split declares"
    )
    assert held.isdisjoint(s.id for s in part.search), "a held-out row sits on the search side"
    assert {s.id for s in part.bench}.isdisjoint(s.id for s in part.demo), "a bench row is also a shot"
    demo_ids = frozenset(s.id for s in part.demo)
    for leak in (part.search[0].id, part.bench[0].id, part.validation[0].id):
        rejected = [
            f.value
            for f in l1_shots_in_demo_pool(
                {"classify": [part.demo[0].id, leak]}, demo_ids=demo_ids, k_max=len(demo_ids)
            )
        ]
        assert rejected == [str(leak)], f"a shot naming scored row {leak} was accepted"
    reversed_bench = partition_bank(bank[::-1], split, seed=0).bench
    assert {s.id for s in reversed_bench} == {s.id for s in part.bench}, "the bench moved with the bank's row order"
    assert {s.id for s in partition_bank(bank, split, seed=1).bench} != {s.id for s in part.bench}, (
        "the partition seed drew no other bench"
    )
    twins = [*bank, *(s.model_copy(update={"id": 60 + s.id}) for s in bank)]
    doubled = partition_bank(twins, split, seed=0)
    assert {s.key for s in doubled.bench}.isdisjoint(s.key for s in doubled.search), (
        "a copy of a held-out sample sits on the search side"
    )
    assert len(doubled.bench) == 2 * split.bench, "a held-out sample's copy was searched"
    # An L4 re-key moves every row's pin (its instrument), never its content: the draw stands.
    for instrument in ("i", "j"):
        pinned = [Sample(**{**s.model_dump(), "source_pin": {"instrument": instrument}}) for s in bank]
        assert {s.id for s in partition_bank(pinned, split, seed=0).bench} == {s.id for s in part.bench}, (
            f"pinning instrument {instrument!r} re-drew the bench"
        )
    # However many bench passes file the held rows, the index the optimizers' panels read holds none.
    index = SampleIndex(bank=Bank.of(bank), sample_ids=part.admitted_ids)
    for n in range(12):
        index.replay_row(
            SampleFoldRow(
                config_key=f"bench_{n}",
                fk="formula",
                sig=[],
                graded=[],
                cells=[(sid, True, None) for sid in held],
                new_samples=[(sid, f"claim {sid}", "TRUE") for sid in held],
            )
        )
    assert not index.records(), "a held-out row reached the index the optimizer's panels read"
    # An L4 panel's held-out seat is a bench row, never a searched one.
    task = {"kind": "seat", "id": "gsm_hard/8b", "inner_dataset": "gsm_hard", "inner_model": "m"}
    other = {**task, "id": "hotpotqa/8b", "inner_dataset": "hotpotqa"}
    seats = {"inner_benchmark": "gsm_hard", "inner_campaign": _GEOMETRY, "tasks": [{**task, "held_out": True}, other]}
    panel = ResolvedInnerPanel(inner_panel=InnerTasks.model_validate(seats))
    seated, drawn = samples_from_dicts(panel.samples({task["id"]: "i", other["id"]: "j"}))
    environments = partition_bank([seated, drawn], DatasetSplit(bench=0, demo=0, validation=0, tolerance=0), seed=0)
    assert (environments.search, environments.bench) == ((drawn,), (seated,)), (
        "an L4 panel's held-out seat was drawn for the search"
    )
