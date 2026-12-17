"""Rules of the held-out partition (`promptpotter/domain/bench.py::partition_bank`): no held-out row reaches the search side, a
shot or the index the optimizers read."""

import random

import pytest

from promptpotter.application.intelligence.indexes.sample import SampleIndex
from promptpotter.application.optimizers.capo.members import cross_shots, mutate_shots
from promptpotter.application.optimizers.potter.validators import l1_shots_in_demo_pool
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import DatasetSplit, partition_bank
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.infrastructure.store.archive_queries import SampleFoldRow
from promptpotter.shared.errors import OperatorInputError
from rules.identity_values import _split_bank


def test_no_held_out_row_sits_on_the_search_side_or_in_a_shot() -> None:
    # Nor reaches a round panel or an archive view.
    bank, split, part = _split_bank()
    held = {s.id for s in (*part.bench, *part.demo)}
    assert (len(part.bench), len(part.demo), len(part.search)) == (12, 6, 42), (
        "the partition held out another count than its split declares"
    )
    assert held.isdisjoint(s.id for s in part.search), "a held-out row sits on the search side"
    assert {s.id for s in part.bench}.isdisjoint(s.id for s in part.demo), "a bench row is also a shot"
    demo_ids = frozenset(s.id for s in part.demo)
    for leak in (part.search[0].id, part.bench[0].id):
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


def test_a_shot_mutation_stays_in_the_demo_pool() -> None:
    # Asserts the SUPPORT, never the stream: add, drop and keep each occur over the seeds.
    _, _, part = _split_bank()
    demo_keys = frozenset(s.key for s in part.demo)
    pool = sorted(demo_keys)
    moves = set()
    for seed in range(60):
        out = mutate_shots(pool[:2], pool, k_max=3, rng=random.Random(seed))
        assert set(out) <= demo_keys and len(set(out)) == len(out) <= 3, (
            f"seed {seed}: a mutated shot list left the demo pool, repeated a shot or overgrew"
        )
        moves.add(len(out) - 2)
    assert moves == {-1, 0, 1}, "a shot mutation never adds, drops or keeps"
    assert all(len(mutate_shots(pool[:3], pool, k_max=3, rng=random.Random(s))) <= 3 for s in range(30)), (
        "a full shot list grew past its k_max"
    )
    child = cross_shots([pool[:2], pool[2:6]], rng=random.Random(0))
    assert len(child) == 3 and set(child) <= demo_keys, "a crossed shot list left the demo pool"


def test_a_declared_bench_row_moves_no_other_row() -> None:
    # So widening a bench keeps every paid cell's pool.
    bank, split, part = _split_bank()
    extra = [Sample(id=60 + i, query=f"held {i}", ground_truth="TRUE", held_out=True) for i in range(9)]
    assert extra[0].key == extra[0].model_copy(update={"held_out": False}).key, "declaring a row bench-only re-keyed it"
    wide = partition_bank([*bank, *extra], split, seed=0)
    assert (wide.search, wide.demo) == (part.search, part.demo), "a wider bench moved a paid cell"
    assert wide.bench == (*part.bench, *extra), "a declared bench row was not held out"
    with pytest.raises(OperatorInputError) as refused:
        partition_bank([*bank, bank[0].model_copy(update={"id": 60, "held_out": True})], split, seed=0)
    assert refused.value.code == "pipeline_config_invalid", "an uncuttable bank was served untyped"


def test_a_cycles_diagnostics_read_the_partition_its_run_init_drew() -> None:
    # An L4 cell's held-out rows ride its bank as bench-only copies, so re-drawing off its config
    # alone searches them.
    bank, _, _ = _split_bank()
    l4_bank = [*bank[:30], *(s.model_copy(update={"held_out": True}) for s in bank[30:50])]
    cell_drawn = partition_bank(l4_bank, DatasetSplit(bench=0, demo=0, tolerance=0), seed=0)
    back = PartitionRecord.of(
        cell_drawn,
        dataset_hash="d",
        verifier_graded=False,
        two_valued_observations=frozenset(),
        cell_identity={},
        instrument_id="d",
    ).restored(bank)
    assert (back.search, back.bench) == (cell_drawn.search, tuple(bank[30:50])), (
        "the restored partition is not the one the run drew"
    )
    assert partition_bank(bank, DatasetSplit(bench=0, demo=0, tolerance=0), seed=0).bench == (), (
        "a re-draw held rows out"
    )


def test_no_held_out_row_reaches_the_index_the_optimizers_panels_read() -> None:
    bank, _, part = _split_bank()
    held = {s.id for s in (*part.bench, *part.demo)}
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
