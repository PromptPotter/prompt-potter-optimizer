"""The measurement archive (`store/measurement_archive.py`, `store/archive_queries.py`): what
replays, and the archive on disk."""

import asyncio
import contextlib
import json
import subprocess
import sys
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import LLM_ONLY, filed, filed_under
from offline_run import DATASET
from world import Shared, World

from edges.factories import archive_row, revise_matcher, run_holding
from promptpotter.application.bench.difficulty import ruler_rows
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.intelligence.indexes.sample import SampleIndex
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.archive_maintenance import (
    archive_datasets,
    compact_measurement_archive,
    reclaim_dataset,
    restore_measurement_archive,
)
from promptpotter.application.pipeline_resolve import filed_evaluator
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.application.views.measurement_log import open_cell
from promptpotter.config.paths import MEASUREMENTS_DIR
from promptpotter.domain.archive_row import ArchiveEntry
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import DeleteCampaignPayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fork import ConfigOverrides
from promptpotter.domain.pipeline_params import NodeCall, NodeChain
from promptpotter.domain.pipeline_schema import config_key
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.records.passes import PassGradedRecord, SampleScoredRecord
from promptpotter.domain.ruler import RulerReach, RulerScope
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store import read_model
from promptpotter.infrastructure.store.archive_queries import (
    CampaignWalks,
    OpenAt,
    bench_reads,
    list_populations,
    load_population,
    sample_fold_rows,
)
from promptpotter.infrastructure.store.io import Appended, KeyedLocks, append_jsonl
from promptpotter.infrastructure.store.layout import CycleLayout, campaigns_root_dir_for
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile, MeasurementArchive, ReplayFeed, standing
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.measurement_context import MeasurementRole

# 1. Replay eligibility


def test_a_full_chain_answer_never_replays_across_a_later_nodes_change(tmp_path: Path) -> None:
    # A row is what was filed, in order (query, answer, terminal node, entry, grade, filed at), the chain a later
    # walk replays under, and the answer it reads off each sample it asks, its feed advanced after every filing.
    chain: NodeChain = [(n, NodeCall()) for n in ("l1_generate", "l1_critique", "l2_context", "l3_plan")]
    later_node_changed: NodeChain = [
        ("l1_generate", NodeCall()),
        ("l1_critique", NodeCall()),
        ("l2_context", NodeCall.model_validate({"layout": {"problem_description": ["critique"]}})),
        ("l3_plan", NodeCall()),
    ]
    kept, aime = filed_under(chain, "promptpotter-self"), filed_under(dataset_hash="aime")

    def asked(*queries: str) -> list[Sample]:
        return [Sample(id=0, query=query, ground_truth="g") for query in queries]

    for row, (why, filings, replayed_under, read, expected) in enumerate((
        ("a full-chain row replayed across a later-node config change (fake measurement), or a mid-chain "
         "short-circuit inside the trusted prefix stopped reusing",
         # Filed LAST on purpose: wrongly served, it is the cell's most recent and no answer hides it.
         [("q", "short_circuit", "l1_critique", kept, "A", ""), ("q", "full_chain", "l3_plan", kept, "A", "")],
         later_node_changed, asked("q"), ["short_circuit"]),
        ("a grade-C answer was replayed",
         [("q_clean", "p", "llm_only", aime, "A", ""), ("q_connector", "p", "token_matching", aime, "C", ""),
          ("q_aime_14", "p", "llm_only", aime, "A", ""),
          ("q_justlogic_14", "p", "llm_only", filed_under(dataset_hash="justlogic"), "A", "")],
         LLM_ONLY, asked("q_clean", "q_connector", "q_aime_14", "q_justlogic_14"), ["p", None, "p", "p"]),
        # A diagnostic rescore files grade B, a remeasure grade A: neither is the answer a run paid for.
        ("a later rescore or remeasure displaced the answer measured first",
         [("q_rescored", said, "llm_only", filed_under(), grade, f"2026-05-19T00:0{at}")
          for at, said, grade in ((1, "measured", "A"), (2, "rescored", "B"), (3, "again", "A"))],
         LLM_ONLY, asked("q_rescored"), ["measured"]),
        # A cell replays on its sample's content, at the slot of whichever bank holds it.
        ("a cell replayed onto a sample whose content it never measured",
         [("q_aime_14", "p", "llm_only", filed_under(), "A", "")],
         LLM_ONLY,
         [Sample(id=0, query="q_aime_14", ground_truth="g"), Sample(id=14, query="q_new", ground_truth="g"),
          Sample(id=1, query="q_aime_14", ground_truth="not_g"),
          Sample(id=2, query="q_aime_14", ground_truth="g", source_pin={"git_commit_id": "moved"})],
         ["p", None, None, None]),
    )):  # fmt: skip
        archive = MeasurementArchive(tmp_path / f"cells{row}")
        feed, served = ReplayFeed(archive, replayed_under), dict[str, Any]()
        for query, said, terminal, under, grade, at in filings:
            cell = archive_row(query, predicted=said, pipeline_data={"terminal_node": terminal})
            filed(archive, [cell], under, grade=grade, created_at=at)
            served |= {key: banked.cell.predicted for key, banked in feed.advance().items()}
        assert [served.get(sample.key) for sample in read] == expected, why


def test_two_walks_never_buy_one_cell_and_a_second_release_frees_no_claim(built_stores: Stores) -> None:
    # The holder files the answer before its claim retires; the waiter taking the claim replays it.
    claims = built_stores.archive
    holder, waiter = (ReplayFeed(claims, LLM_ONLY) for _ in range(2))
    row = archive_row("q_held")
    held = holder.claim(row.sample_key)
    assert held is not None and waiter.claim(row.sample_key) is None, "two walks bought one cell"
    beside = waiter.claim(archive_row("q_beside").sample_key)
    assert beside is not None, "one cell's claim held another sample of its configuration"
    filed(claims, [row])
    held.release()
    taken = waiter.claim(row.sample_key)
    assert taken is not None and row.sample_key in waiter.advance(), "the waiter lost the answer"
    held.release()
    assert holder.claim(row.sample_key) is None, "a second release freed the next holder's claim"
    taken.release()
    beside.release()
    made = list(claims.folder(ArchiveFile.INDEX).rglob("*.lock"))
    assert made == [claims.path(ArchiveFile.LOCKS)], "a lock file per claim or per archive file written"


_HOLD_KEY = """
import sys
from pathlib import Path
from promptpotter.infrastructure.store.io import KeyedLocks
assert KeyedLocks.at(Path(sys.argv[1]), len(sys.argv[2])).take(sys.argv[2]) is not None
print("held", flush=True)
sys.stdin.read()
"""


def test_a_keyed_lock_excludes_another_process_until_its_holder_dies(tmp_path: Path) -> None:
    # Another process's claim is the one a POSIX record lock lets a second handle of its own take.
    book = KeyedLocks.at(tmp_path / "keys.lock", 2)
    beside = book.take("bb")
    assert beside is not None
    with subprocess.Popen(
        [sys.executable, "-c", _HOLD_KEY, str(tmp_path / "keys.lock"), "aa"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as holder:
        assert holder.stdin is not None and holder.stdout is not None
        assert holder.stdout.readline().strip() == "held"
        assert book.take("aa") is None, "two processes hold one key"
        holder.stdin.close()
    taken = book.take("aa")
    assert taken is not None, "a dead holder's key stayed held"
    taken.release()
    beside.release()


# The `score:F` lens moves the formula alone: the fork's origin replays what its parent paid.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_cell_banked_under_one_formula_reads_under_another_as_a_fresh_walk_would(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    adopted, (hop, banked_by) = world.adopt(line), line.made
    branch = closed_round(adopted.stores, hop, 1, banked_by, moment=None)
    assert branch is not None
    key = branch.election.ended_on
    paid = {cell.facts.answer for cell in branch.rows(key)}
    composite = banked_by.part("composite")
    # Inverted, not affine: the ruler reads a response off its part's range, so an affine lens would read as banked.
    lens = ConfigOverrides(evaluator={composite: "clamp(0.75 - 0.5 * fitness)"})
    start = CycleStart(config_overrides=lens)
    # Round 0 is what the facts read: the fork walks no further.
    fork = asyncio.run(adopted.fork(hop, 1, candidate_id=str(key), start=start, budget=Budget(rounds=0)))
    read_by = fork.session.evaluator_setup.evaluator
    walked = [rec.result for rec in adopted.records(fork.hop) if isinstance(rec, SampleScoredRecord) and rec.round == 0]
    assert walked and all(c.facts.cached and c.facts.answer in paid for c in walked), (
        "guard: the fork's origin bought an answer its parent had paid for"
    )
    worth = {c.key: read_by.grade(c.facts).value(composite) for c in walked}
    banked = {c.key: banked_by.grade(c.facts).value(composite) for c in walked}
    assert all(worth[k] != banked[k] for k in worth), "guard: the lens moved no cell's worth"
    assert {c.key: c.value(composite) for c in walked} == pytest.approx(worth), (
        "a replayed cell carried the grade of the formula it was banked under"
    )
    origin, scored = fork.result.final.origin, list(worth.values())
    assert origin is not None and origin.composite is not None
    assert origin.composite.value == pytest.approx(sum(scored) / len(scored)), (
        "the fork's origin scored on another worth than its cells"
    )
    every = frozenset(worth)
    ruled = ruler_rows(adopted.stores, [("x", read_by.graded(walked))], every)
    span = read_by.role("composite")
    assert span.lo is not None and span.hi is not None
    response = {k: (w - span.lo) / (span.hi - span.lo) for k, w in worth.items()}
    assert {k: y for _, k, y in ruled} == pytest.approx(response), "the ruler read the banked formula's grades"
    # A matcher's revised contract moves its grader's id, and the sample fold, the ruler and a pass's
    # verification each read under the id they were filed by.
    stores, records = adopted.stores, adopted.records(hop)
    answered = next(
        r.result.facts.answer for r in records if isinstance(r, SampleScoredRecord) and r.result.facts.answer
    )
    grading = stores.archive.answer(answered)
    assert grading is not None
    revise_matcher(monkeypatch, "label_match", revision=2, call=lambda *_: 0.0)
    now = filed_evaluator(grading.grading, verifier_graded=False)
    assert now.id != banked_by.id, "a matcher's changed contract kept its grader's id"
    bank = stores.tenant_datasets.labelled(DATASET)
    assert bank is not None
    for reader in (banked_by, now):
        ids = frozenset(bank.position_of.values())
        assert SampleIndex.ensure_for(stores, evaluator=reader, bank=bank, sample_ids=ids)
        folded = sample_fold_rows(stores, dataset_hash=bank.dataset_hash)
        hit = {reader.part("hit"): reader.role("hit").id}
        assert folded and all(row.parts == hit for row in folded), "the sample fold carried another grader's rows"
    reach = RulerReach(version=stores.ruler.version(), own=None)
    spans = [fold.scope for fold in stores.ruler._folds() if fold is not None]
    # The line folds under its grader and the fork under its lens; neither is the revised grader.
    assert {scope.part for scope in spans} == {e.role("composite").id for e in (banked_by, read_by)}, (
        "guard: a ruler line under another grader"
    )
    assert all(stores.ruler.rows(scope, reach) for scope in spans), "guard"
    for scope in spans:
        assert stores.ruler.rows(RulerScope(part=now.role("composite").id, dataset=scope.dataset), reach) == [], (
            "a δ fit under the revised grader read rows the old one graded"
        )
    passes = [r.verification for r in records if isinstance(r, PassGradedRecord)]
    held = [p for p in passes if p.answers(p.sp_hash, p.sample_keys, banked_by.id)]
    assert held and not any(p.answers(p.sp_hash, p.sample_keys, now.id) for p in held), (
        "a pass filed under the old grader answered for the revised one, so it is never re-read"
    )


# 2. The archive on disk


@pytest.mark.usefixtures("optimizing_memory")
def test_the_archive_on_disk_keeps_every_paid_answer(built_stores: Stores) -> None:
    archive = built_stores.archive
    entry = filed_under(LLM_ONLY, "kept")
    other: NodeChain = [("llm_only", NodeCall(model="Y"))]
    refs: list[str] = []
    for at, said, configs, facts in (
        (1, "first", LLM_ONLY, {}),
        (2, "second", LLM_ONLY, {}),
        (3, "ERROR", LLM_ONLY, {"error_category": "UNKNOWN"}),
        (4, "elsewhere", other, {}),
    ):
        row = MeasuredCell.from_wire({"sample_key": "k1", "predicted": said, **facts})
        refs += [
            ref
            for _, ref, _ in filed(archive, [row], filed_under(configs, "kept"), created_at=f"2026-05-19T00:{at:02}")
        ]
    assert len(set(refs)) == 4
    held = archive.population(entry)
    assert [a.cell.predicted for a in held] == ["first", "second", "ERROR"], "an answer was dropped"
    assert standing(held)["k1"].cell.predicted == "second", "an errored answer stood over a graded one"
    described = {e.config_key for e in archive.list_all(dataset_hash="kept")}
    assert described == {config_key(LLM_ONLY), config_key(other)}
    with pytest.raises(ValueError, match="no archive address"):
        config_key([])  # one constant address would replay a chain-less point's cells as another's
    index = archive.path(ArchiveFile.INDEX)
    index.write_bytes(b"")
    assert archive.reindex(apply=False) == {"indexed": 2, "undescribed": 0}
    assert index.read_bytes() == b"", "a reindex that was not asked to apply wrote the index"
    assert archive.reindex(apply=True) == {"indexed": 2, "undescribed": 0}
    assert {e.config_key for e in archive.list_all(dataset_hash="kept")} == described
    assert archive.population(entry) == held, "reindex destroyed an answer"
    assert all(archive.answer(ref) is not None for ref in refs), "reindex lost an address"


@contextlib.contextmanager
def _a_run_appending(stores: Stores) -> Iterator[None]:
    """A cycle `camp/cyc` a run's job holds by its claim for the block."""
    hop = CycleHop(campaign_id="camp", cycle_id="cyc")
    layout = CycleLayout(stores.campaigns.cycle_dir(hop))
    layout.ledger.parent.mkdir(parents=True)
    layout.ledger.touch()
    run = run_holding(stores, hop)
    try:
        yield
    finally:
        JobRegistry.attach(stores.jobs_dir).release(run)


@pytest.mark.usefixtures("optimizing_memory")
def test_a_reclaim_deletes_nothing_while_a_run_appends_and_only_what_its_plan_named_after(
    built_stores: Stores, compacted_rows: _Compacted
) -> None:
    """Paid answers deleted under a landing row, or past the plan consented to, are gone for good.
    One journey: the plan is what the apply is checked against."""
    archive, whole = built_stores.archive, compacted_rows.whole
    before = archive.population(whole)
    with _a_run_appending(built_stores):
        for apply in (False, True):
            refused = reclaim_dataset(built_stores, dataset="compacted", apply=apply)
            assert (refused.archive_writers, refused.files_touched) == (1, 0)
            assert archive.population(whole) == before, "a reclaim deleted beside a live producer"
    assert archive_datasets(built_stores).labels == ["compacted"], "the control offers no scope"
    plan = reclaim_dataset(built_stores, dataset="compacted")
    assert (plan.rows_moved, archive.population(whole)) == (2, before), "a dry run deleted"
    done = reclaim_dataset(built_stores, dataset="compacted", apply=True)
    assert (done.files_touched, done.rows_moved) == (plan.files_touched, plan.rows_moved)
    assert archive.population(whole) == [] and archive.list_all(dataset_hash=whole.dataset_hash) == []
    assert archive.keys(ArchiveFile.CELLS) == [], "a reclaim left the cell file it emptied"
    assert archive_datasets(built_stores).labels == [], "the control offers a dataset it emptied"


# Each step reads on from where the feed's last advance left it.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_reader_tailing_a_cell_file_rewritten_under_it_skips_no_answer(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive = built_stores.archive
    tailed: NodeChain = [("llm_only", NodeCall(model="T"))]
    reader = MeasurementArchive(archive.base_dir)
    feed = ReplayFeed(reader, tailed)

    def _bank(sid: int, dataset_hash: str = "reidx", via: MeasurementArchive = archive) -> None:
        cell = MeasuredCell.from_wire(
            {"sample_key": f"k{sid}", "predicted": "p", "pipeline_data": {"reasoning_trace": "T" * 400}}
        )
        filed(via, [cell], filed_under(tailed, dataset_hash))

    for sid in (1, 2, 3):
        _bank(sid)
    assert set(feed.advance()) == {"k1", "k2", "k3"}
    file_key = config_key(tailed)
    cells = archive.cell_path(file_key)
    read_to = cells.stat().st_size
    # Rewritten IN PLACE, as an ext4 swap onto a freed inode reads: every line kept, each shorter.
    cells.write_text("".join(ln.replace("T" * 400, "") for ln in archive.detail_lines(file_key)))
    _bank(4)
    assert cells.stat().st_size < read_to
    assert set(feed.advance()) == {"k4"}, "an answer filed after the rewrite was skipped"
    assert reader.entry(file_key, "reidx") is not None
    archive.reindex(apply=True)
    _bank(5, dataset_hash="reidx-wide")
    assert reader.entry(file_key, "reidx-wide") is not None, "an index entry was skipped"
    # The other process files between this writer's look at the file and its own append.
    own = ReplayFeed(archive, tailed)
    own.advance()

    real = read_model.Log.append

    def raced(log: read_model.Log[Any], *rows: Any, **kw: Any) -> Appended:
        monkeypatch.setattr(read_model.Log, "append", real)
        # Another process's append feeds none of this one's tails.
        with monkeypatch.context() as other_process:
            other_process.setattr(read_model, "_FED", {})
            _bank(6, via=reader)
        return real(log, *rows, **kw)

    monkeypatch.setattr(read_model.Log, "append", raced)
    _bank(7)
    assert set(own.advance()) == {"k6", "k7"}, "an answer another process filed was stepped over"
    _bank(8)
    assert set(own.advance()) == {"k8"}
    # A writer that died mid-append leaves a torn last line: the next append cuts it and lands whole.
    with cells.open("ab") as torn:
        torn.write(b'{"sample_key": "k_torn", "predi')
    _bank(9)
    assert set(own.advance()) == {"k9"}, "an answer filed past a crashed append was lost"
    assert cells.read_bytes().endswith(b"}\n"), "the torn bytes merged into the next answer"
    assert archive.detail_lines(file_key), "the cell file stopped reading after a crash"


@pytest.mark.usefixtures("optimizing_memory")
def test_four_writers_on_one_file_at_once_keep_every_row(built_stores: Stores) -> None:
    # Windows runs `O_APPEND` as seek-then-write, so what keeps every row is the lock under
    # `append_jsonl`, taken on a fresh handle per append.
    racing = built_stores.archive.base_dir / "racing.jsonl"
    writers = [
        threading.Thread(target=lambda w=w: [append_jsonl(racing, {"w": w, "n": n}) for n in range(50)])
        for w in range(4)
    ]
    for writer in writers:
        writer.start()
    for writer in writers:
        writer.join()
    landed = sorted((row["w"], row["n"]) for row in map(json.loads, racing.read_bytes().splitlines()))
    assert landed == [(w, n) for w in range(4) for n in range(50)], "a concurrent append overwrote another writer's row"


class _Compacted(NamedTuple):
    configs: NodeChain
    bank: Bank
    refs: dict[str, str]
    whole: ArchiveEntry


@pytest.fixture
def compacted_rows(built_stores: Stores) -> _Compacted:
    """The bank named `compacted` and its two rows, each holding every field compaction moves;
    TWO filings, so a restore clears each stamp."""
    archive = built_stores.archive
    compacted: NodeChain = [("llm_only", NodeCall(model="C"))]
    compacted_bank = Bank.of(Sample(id=0, query=f"q{sid}", ground_truth="g") for sid in (1, 2))
    compacted_hash = compacted_bank.dataset_hash
    built_stores.tenant_datasets.put_bank(compacted_bank)
    built_stores.tenant_datasets.relabel("compacted", compacted_hash)
    compacted_refs: dict[str, str] = {}
    whole = filed_under(compacted, compacted_hash)
    for sid in (1, 2):
        row = archive_row(
            f"q{sid}",
            predicted="p",
            pipeline_data={
                "terminal_node": "llm_only",
                "diagnostics": {"warnings": []},
                "step_tokens": {"llm_only": {"input": 10, "output": 5}},
                "step_timings": {"llm_only": 0.5},
                "reasoning_trace": "T" * 3000,
                "result_ranking": [1, 2, 3],
                "final_ranking": [1, 2, 3],
                "total_time": 1.25,
            },
        )
        [(_, compacted_refs[f"q{sid}"], _)] = filed(archive, [row], whole)
    return _Compacted(compacted, compacted_bank, compacted_refs, whole)


@pytest.mark.usefixtures("optimizing_memory")
def test_compaction_round_trips_every_field_it_moved(built_stores: Stores, compacted_rows: _Compacted) -> None:
    archive, whole = built_stores.archive, compacted_rows.whole
    before = archive.population(whole)
    assert len(before) == 2 and not any(answer.compaction for answer in before)
    moved_out = compact_measurement_archive(built_stores, dataset="compacted", apply=True)
    assert (moved_out.files_touched, moved_out.rows_moved) == (1, 2) and moved_out.bytes_freed > 0
    mid = archive.population(whole)
    hot, full = mid[0].cell, before[0].cell
    assert hot.pipeline.reasoning_trace is None and full.pipeline.reasoning_trace
    # The reading campaign's evaluator re-grades from these, so compaction leaves them hot.
    assert (hot.predicted, hot.ground_truth) == ("p", "g"), "compaction took what a regrade reads"
    assert hot.pipeline.step_tokens == full.pipeline.step_tokens != {}
    assert hot.pipeline.step_timings == {"llm_only": 0.5}
    assert hot.pipeline.result_ranking == (1, 2, 3)
    assert all(answer.compaction for answer in mid)
    moved_back = restore_measurement_archive(built_stores, dataset="compacted", apply=True)
    assert (moved_back.files_touched, moved_back.notes) == (1, ()), "a clean restore refuses no file"
    assert archive.population(whole) == before, "a restore did not return every moved field"


# The re-cut moves the name the relabel placed on the bank.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_relabel_or_a_recut_moves_a_name_and_every_paid_answer_reads_on(
    built_stores: Stores, compacted_rows: _Compacted
) -> None:
    archive, campaigns = built_stores.archive, built_stores.campaigns
    compacted, compacted_bank, compacted_refs, whole = compacted_rows
    compacted_hash = compacted_bank.dataset_hash

    # A relabel moves a name onto a bank: it rewrites no paid row and no campaign, and every cell
    # filed under the bank replays on the samples the new name resolves to.
    def tree_bytes() -> dict[Path, bytes]:
        roots = (archive.base_dir / MEASUREMENTS_DIR, campaigns_root_dir_for(campaigns.workspace))
        return {p: p.read_bytes() for root in roots for p in root.rglob("*") if p.is_file()}

    before_relabel = tree_bytes()
    built_stores.tenant_datasets.relabel("compacted-renamed", compacted_hash)
    assert tree_bytes() == before_relabel, "a relabel rewrote a measurement or a campaign"
    renamed = built_stores.tenant_datasets.labelled("compacted-renamed")
    assert renamed == compacted_bank
    replays = ReplayFeed(archive, compacted).advance()
    assert {s.id for s in renamed.samples if s.key in replays} == {0, 1}, (
        "a cell filed under the bank stopped replaying once its name moved"
    )

    # A re-cut drops q1 and moves q2: an old answer opens at its own bank's slot, and a holdout
    # read under the old bank stays spent under the new one.
    q1, q2 = compacted_bank.samples
    recut = Bank.of([Sample(id=0, query="q_new", ground_truth="g"), q2])
    built_stores.tenant_datasets.put_bank(recut)
    built_stores.tenant_datasets.relabel("compacted-renamed", recut.dataset_hash)
    opened = open_cell(built_stores, compacted_refs[q1.query])
    assert opened.position == compacted_bank.position_of[q1.key], "an old answer opened at another bank's slot"
    assert bench_reads(built_stores, bank=recut, sample_keys=frozenset({q2.key})) == 0, "guard"
    filed(
        archive,
        [MeasuredCell(sample_key=q2.key, predicted="g")],
        whole,
        role=MeasurementRole.BENCH,
        created_at="2026-05-19T00:00:00Z",
    )
    assert bench_reads(built_stores, bank=recut, sample_keys=frozenset({q2.key})) == 1, (
        "a holdout read under the bank before a re-cut was not counted on the re-cut"
    )


async def test_a_deleted_campaigns_cells_stay_the_memory_of_the_next_campaign_on_its_dataset(
    world: World, line: Shared
) -> None:
    adopted, (a, _) = world.adopt(line), line.made
    stores = adopted.stores

    def memory(campaign_id: str, bank: Bank) -> set[str]:
        """Every answer a population read at an optimizing run of *campaign_id*'s scope holds."""
        with scoped(memory=OpenAt(CampaignWalks(stores.campaigns, campaign_id))):
            return {
                answer.answer
                for entry in list_populations(stores, bank)
                for answer in load_population(stores, entry, bank)
            }

    # B is minted after A is deleted, on A's bank: its own walks name none of A's cells.
    bank = stores.tenant_datasets.labelled(DATASET)
    assert bank is not None
    held = memory(a.campaign_id, bank)
    assert held, "vacuous: campaign A filed nothing"
    await CommandDispatcher(stores).dispatch(
        CommandCall(DeleteCampaignPayload(campaign_id=a.campaign_id), door=Door.HOST)
    )
    assert not stores.campaigns.campaign_root_dir(a.campaign_id).exists(), "guard"
    b = await adopted.minted(rows=32)
    assert held <= memory(b.campaign_id, bank), "a deleted campaign took its cells out of the archive's memory"
