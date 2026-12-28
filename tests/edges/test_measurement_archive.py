"""The measurement archive (`store/measurement_archive.py`, `store/archive_queries.py`): what
replays, and the archive on disk."""

import contextlib
import json
import subprocess
import sys
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from factories import LLM_ONLY, filed, filed_under

from edges.factories import archive_row, run_holding
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.archive_maintenance import delete_dataset_answers
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.pipeline_params import NodeCall, NodeChain
from promptpotter.domain.pipeline_schema import config_key
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.infrastructure.store.io import KeyedLocks, append_jsonl
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile, MeasurementArchive, ReplayFeed, standing
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError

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
assert KeyedLocks.at(Path(sys.argv[1])).take(sys.argv[2]) is not None
print("held", flush=True)
sys.stdin.read()
"""


def test_a_keyed_lock_excludes_another_process_until_its_holder_dies(tmp_path: Path) -> None:
    # Another process's claim is the one a POSIX record lock lets a second handle of its own take.
    book = KeyedLocks.at(tmp_path / "keys.lock")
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
            for _, ref, *_ in filed(archive, [row], filed_under(configs, "kept"), created_at=f"2026-05-19T00:{at:02}")
        ]
    assert len(set(refs)) == 4
    held = archive.population(entry)
    assert [a.cell.predicted for a in held] == ["first", "second", "ERROR"], "an answer was dropped"
    assert standing(held)["k1"].cell.predicted == "first", "an errored answer stood over a graded one"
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
    assert archive.filed(refs).keys() == set(refs), "reindex lost an address"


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
def test_a_deletion_takes_nothing_while_a_run_appends_and_only_what_its_plan_named_after(built_stores: Stores) -> None:
    """Paid answers deleted under a landing row, or past the plan consented to, are gone for good.
    One journey: the plan is what the apply is checked against."""
    archive, bank = built_stores.archive, Bank.of([Sample(id=0, query="q1", ground_truth="g")])
    built_stores.tenant_datasets.put_bank(bank)
    built_stores.tenant_datasets.relabel("mine", bank.dataset_hash)
    mine, beside = filed_under(LLM_ONLY, bank.dataset_hash), filed_under(LLM_ONLY, "beside")
    filed(archive, [archive_row("q1"), archive_row("q2")], mine)
    filed(archive, [archive_row("q3")], beside)
    before, kept = archive.population(mine), archive.population(beside)
    with _a_run_appending(built_stores):
        for apply in (False, True):
            with pytest.raises(ConflictError):
                delete_dataset_answers(built_stores, dataset="mine", apply=apply)
            assert archive.population(mine) == before, "deleted beside a live producer"
    plan = delete_dataset_answers(built_stores, dataset="mine")
    assert (plan.answers, archive.population(mine)) == (2, before), "a dry run deleted"
    done = delete_dataset_answers(built_stores, dataset="mine", apply=True)
    assert (done.files, done.answers, done.bytes) == (plan.files, plan.answers, plan.bytes)
    assert archive.population(mine) == [] and archive.list_all(dataset_hash=mine.dataset_hash) == []
    assert archive.population(beside) == kept, "another dataset's answer in the same file went too"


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
