"""A landing step carries a root an older release wrote into this code's shapes
(`promptpotter/application/maintenance/steps.py`)."""

import asyncio
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from pydantic import TypeAdapter
from world import World

from edges.security_world import _V091_KEY, _stamped
from promptpotter.application.maintenance.landing import land, landing_key, last_landing
from promptpotter.application.maintenance.migration import StepRefusedError, StepTree, steps_from, translated
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import BOX_LOG_FILE, PRODUCERS_DIR, jobs_dir
from promptpotter.domain.job import Job
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.io import read_yaml, write_yaml
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.stores import Stores

pytestmark = pytest.mark.usefixtures("served_home")


_V090_LABELS = "Answer with the label.\nChoose exactly one of these labels: billing | refund"


def _uploaded_as_v09x(stores: Stores, slug: str) -> Path:
    """An account dataset as a v0.9.x upload writes it: v0.9.0's check-in ends its `answer_format` on the bank's
    closed labels, on the one node of its chain, which its scorer's reply form is laid on."""
    directory = stores.tenant_datasets.dataset_dir(slug)
    pipeline = {"connector": "termnorm", "nodes": {"llm_only": {}}, "pipelines": {"default": ["llm_only"]}}
    campaign = {"scoring": "label_match(predicted, ground_truth)"}
    write_yaml(directory / "dataset.yaml", {"pipeline": pipeline, "campaign": campaign})
    fields = {"persona": "P", "instruction": "Sort the row.", "answer_format": _V090_LABELS}
    write_yaml(origin := directory / "origin.yaml", {"llm_only": fields})
    return origin


def _as_v091_wrote_it(stores: Stores, ledger: Path) -> Path:
    """The run's files in v0.9.1's names and shapes: its book, its ledger (a replay's price on its line, the holder
    line its run filed, a send naming no arm, an inner send's root filing naming its round alone), each job a
    file of its own, and an account dataset its upload writes (`_uploaded_as_v09x`), whose origin it returns."""
    root, book = stores.root, stores.charges
    lines = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()]
    for line in lines:
        if line["record_type"] == "token_usage":
            del line["arm"]
        if line["record_type"] == "round_closed":  # origin's close: its panel's empty cells, its stall on its reading
            reading = {**line["origin_panel"], "advance": "origin", "stall": line["election"].pop("stall")}
            line.update(panel_cells=[], origin_panel={"reading": reading})
    sent = next(line for line in lines if line["record_type"] == "token_usage")
    price = {"kind": "backend", "model": "m", "provider": "p", "read": "reported", "usd": 0.0, "priced_by": None}
    lines += [
        {**sent, "money": {**price, "said": None}, "sent_at": None},
        {**sent, "root_filing": {"round": None}},
        {"record_type": "hold", "job": "j"},
    ]
    ledger.with_name("ledger.jsonl").write_text("".join(f"{json.dumps(line)}\n" for line in lines), encoding="utf-8")
    old_book = book.path.read_text(encoding="utf-8").replace("/cycle_events.jsonl", "/ledger.jsonl")
    book.path.with_name("charges.jsonl").write_text(old_book, encoding="utf-8")
    jobs = jobs_dir(root.projects_root)
    for job in read_box(jobs).jobs.values():
        doc = {
            k: v for k, v in TypeAdapter(Job).dump_python(job, mode="json").items() if k not in ("command", "granted")
        }
        (jobs / "ended").mkdir(exist_ok=True)
        (jobs / "ended" / f"{job.job_id}.json").write_text(json.dumps({**doc, "stage": "running"}), encoding="utf-8")
    for path in (ledger, book.path, jobs / BOX_LOG_FILE):
        path.unlink()
    _stamped(root, _V091_KEY)
    return _uploaded_as_v09x(stores, "v091-upload")


async def test_a_landing_carries_a_root_v0_9_1_wrote_into_this_codes_shapes_dropping_nothing(world: World) -> None:
    ran = await world.campaign(rounds=0)
    root, book = world.stores.root, world.stores.charges
    ledger = CycleLayout(world.stores.campaigns.cycle_dir(ran.hop)).ledger
    spent, jobs = book.money().spent, set(read_box(jobs_dir(root.projects_root)).jobs)
    origin = _as_v091_wrote_it(world.stores, ledger)
    # A live process (an API still serving) is named by a dry run, which proves past it on a clone, and refuses the
    # landing itself: each writes nothing.
    producer = jobs_dir(root.projects_root) / PRODUCERS_DIR / "1-deadbeef.lock"
    producer.parent.mkdir(parents=True, exist_ok=True)
    assert await asyncio.to_thread(producer_lock.take, producer)

    def files() -> dict[Path, bytes]:
        return {p: p.read_bytes() for p, _st in store_io.iter_files(root.home) if p.parent != producer.parent}

    before = files()
    proof = await asyncio.to_thread(land, root, reset=False, writes=False)
    assert proof.refused is None and proof.on_clone and proof.held_by == producer, proof.said
    held = await asyncio.to_thread(land, root, reset=False, writes=True)
    assert held.refused is not None and not held.walked_root, held.said
    assert files() == before, "a dry run, or a landing a live process refused, wrote the root"
    producer_lock.release(producer)
    landed = await asyncio.to_thread(land, root, reset=False, writes=True)
    walk = steps_from(_V091_KEY, landing_key(), STEPS)
    assert landed.refused is None and len(landed.migrated) == len(walk), landed.said
    assert not (landed.torn or landed.caches or landed.rows), f"a landing dropped: {landed.tally}"
    assert book.money().spent == spent, "the money a v0.9.1 book held reads otherwise once carried"
    assert set(read_box(jobs_dir(root.projects_root)).jobs) == jobs, "a job's history was cut"
    records = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()]
    (replay,) = [r["money"] for r in records if r["record_type"] == "token_usage" and "replay_id" in r["money"]]
    assert replay["replay_id"] in book.money().replays, "a replay's ledger line names no meter on the book"
    assert all(r["record_type"] != "hold" for r in records), "the ledger kept its holder line"
    taken = {"persona": "P", "instruction": "Sort the row.\n\nAnswer with the label."}
    assert read_yaml(origin) == {"llm_only": taken}, "an origin lost a word, or kept the labels its form lays"
    stamp = last_landing(root.projects_root)
    assert stamp is not None and stamp.key == landing_key()


_PRE_BOOK_KEY = "6af47ef7f9288c63"  # the key 7d7d's money shapes were written under, one step before v0.9.1's


def _walked_to_v091(home: Path, files: dict[str, list[dict[str, object]]]) -> None:
    for name, lines in files.items():
        (home / name).parent.mkdir(parents=True, exist_ok=True)
        (home / name).write_text("".join(f"{json.dumps(line)}\n" for line in lines), encoding="utf-8")
    for _step in translated(StepTree(home), steps_from(_PRE_BOOK_KEY, _V091_KEY, STEPS)):
        pass


def _bill(at: str, cost: float | None, rated: float | None) -> dict[str, object]:
    price = {"kind": "backend", "cost_usd": cost, "rate_priced_usd": rated}
    return {"record_type": "bill", "hold_id": "j", "price": price, "timestamp": at}


def test_a_step_dropping_a_parents_line_keeps_its_forks_cut_on_the_same_record(tmp_path: Path) -> None:
    cycles = "projects/a/campaigns/c/cycles"
    ceiling: dict[str, object] = {"record_type": "hold", "hold_id": "c", "parent": None, "key_source": None}
    ceiling |= {"bound": {}, "resource": None, "node": None, "ledger": None, "timestamp": "t0"}
    parent: list[dict[str, object]] = [{"record_type": "cycle_minted", "parent": None}, ceiling]
    parent += [{"record_type": "round_closed", "round": r} for r in (1, 2)]
    fork: list[dict[str, object]] = [{"record_type": "cycle_minted", "parent": "../x", "forked_at_offset": 3}]
    _walked_to_v091(
        tmp_path,
        {
            f"{cycles}/x/.runtime/ledger.jsonl": parent,
            f"{cycles}/y/.runtime/ledger.jsonl": fork,
            "projects/a/charges.jsonl": [_bill("t1", 0.1, None)],
        },
    )
    kept = StepTree(tmp_path).lines(tmp_path / cycles / "x/.runtime/ledger.jsonl")
    cut = StepTree(tmp_path).lines(tmp_path / cycles / "y/.runtime/ledger.jsonl")[0]["forked_at_offset"]
    assert kept[:cut] == [parent[0], parent[2]], "the fork inherits a parent line it never read, or loses one it did"


def test_a_step_files_a_reelections_displaced_ending_off_its_lines_close_and_drops_a_null_verdict(
    tmp_path: Path,
) -> None:
    cycles = tmp_path / "projects/a/campaigns/c/cycles"

    def close(rnd: int, ending: str, reelection: dict[str, object] | None = None) -> dict[str, object]:
        election = {"ending": ending, "verdict_reason": None, "reelection": reelection}
        return {"record_type": "round_closed", "round": rnd, "election": election}

    stated: dict[str, object] = {"by": {"id": "L2/round_3", "display": "L2"}, "reason": "stalled"}
    minted: dict[str, object] = {"record_type": "cycle_minted", "parent": None}
    cut: dict[str, object] = {"record_type": "cycle_minted", "parent": "../x", "forked_at_offset": 2}
    ledgers = {
        "x": [minted, close(1, "moved"), close(2, "held")],
        "y": [cut, close(1, "crowned", stated)],
        "z": [cut, close(2, "crowned", stated)],
    }
    for name, lines in ledgers.items():
        (ledger := cycles / name / ".runtime/ledger.jsonl").parent.mkdir(parents=True)
        ledger.write_text("".join(f"{json.dumps(line)}\n" for line in lines), encoding="utf-8")
    deciding = steps_from("4e7597d9d6a05d96", "66f642bfb8fac717", STEPS)
    # z restates round 2, which closed past its cut: no close of its line holds the ending it displaced.
    with pytest.raises(StepRefusedError, match="round 2's re-election follows no close of the round"):
        list(translated(StepTree(tmp_path), deciding))
    (cycles / "z").rename(tmp_path / "z")
    list(translated(StepTree(tmp_path), deciding))
    read = {name: StepTree(tmp_path).lines(cycles / name / ".runtime/ledger.jsonl")[-1]["election"] for name in "xy"}
    assert read["y"] == {"ending": "reelected", "reelection": {**stated, "displaced": "moved"}}, read["y"]
    assert read["x"] == {"ending": "held", "reelection": None}, "a null verdict sentence stayed on its line"


def test_a_step_moves_an_origins_reply_form_into_its_scored_nodes_instruction_dropping_only_v0_9_0s_labels_line(
    tmp_path: Path,
) -> None:
    said, line = "End on **the answer**.", "Choose exactly one of these labels: a | b"
    held = {"persona": "P", "instruction": "Do X.", "answer_format": said}
    labels = "label_match(predicted, ground_truth)"
    rows = (  # name → (scoring, declared nodes, origin) → origin after the step
        ("em", ("em_match(predicted, ground_truth)", ["solve"], {"solve": held})),
        ("labelled", (labels, ["solve"], {"solve": {**held, "answer_format": f"{said}\n{line}"}})),
        ("bare", (labels, ["solve"], {"solve": {"answer_format": line}})),
        ("unformed", ("rr(predicted, ground_truth)", ["solve"], {"solve": held})),
        ("chain", (None, ["fetch", "answer"], {"fetch": held, "answer": {"answer_format": said}})),
    )
    moved = {"persona": "P", "instruction": f"Do X.\n\n{said}"}
    expected = {
        "em": {"solve": moved},
        "labelled": {"solve": moved},
        "bare": {"solve": {}},
        "unformed": {"solve": held},
        "chain": {"fetch": held, "answer": {"instruction": said}},
    }
    datasets = tmp_path / "projects/a/datasets"
    prompted = {"type": "llm", "prompt_info": {"fields": ["persona", "instruction", "answer_format"]}}
    for name, (scoring, nodes, origin) in rows:
        campaign = {} if scoring is None else {"campaign": {"scoring": scoring}}
        write_yaml(
            datasets / name / "dataset.yaml", {"pipeline": {"nodes": dict.fromkeys(nodes, prompted)}, **campaign}
        )
        write_yaml(datasets / name / "origin.yaml", origin)
    # A graph its backend serves declares no node here: the node its form is laid on is no step's guess, so it stays.
    write_yaml(datasets / "served/dataset.yaml", {"pipeline": {"connector": "termnorm"}})
    write_yaml(datasets / "served/origin.yaml", {"answer": held})
    list(translated(StepTree(tmp_path), steps_from("8c7e1a0b21afb091", "125c98666e150acb", STEPS)))
    read = {name: read_yaml(datasets / name / "origin.yaml") for name, _ in rows}
    assert read == expected, read
    assert read_yaml(datasets / "served/origin.yaml") == {"answer": held}, "a step moved a form off a guessed node"


def test_an_origin_start_refuses_fails_the_landing_named_until_its_step_walks_and_one_no_proof_reads_is_named(
    built_stores: Stores,
) -> None:
    root = built_stores.root
    upload = _uploaded_as_v09x(built_stores, "upload").parent
    # An L4 inner tree's workspace holds the same shapes, which the step translates as the proof reads them.
    shutil.copytree(upload, root.home / ".inner/k/owner/datasets/inner")
    # Its backend serves the graph, which names the node its scorer's form is laid on: the landing reads it unproven.
    served = built_stores.tenant_datasets.dataset_dir("served")
    write_yaml(served / "dataset.yaml", {"pipeline": {"connector": "termnorm"}})
    write_yaml(served / "origin.yaml", {"llm_only": {"answer_format": _V090_LABELS}})
    # The same root, then stamped with the key the step leaves: what the proof refused, the step translates.
    for stamped in (None, "8c7e1a0b21afb091"):
        if stamped is not None:
            _stamped(root, stamped)
        proof = land(root, reset=False, writes=False)
        refused = [] if proof.refused is None else [path.parent.name for path in proof.refused.paths]
        assert refused == ([] if stamped else ["inner", "upload"]), f"steps from {stamped}: {proof.said}"
        assert [one.path.parent.name for one in proof.unproven] == ["served"], proof.tally


def test_a_step_states_how_each_archive_cell_was_asked_and_refuses_one_it_cannot_place(tmp_path: Path) -> None:
    schema = {"type": "object", "properties": {"answer": {"type": "string"}}}
    calls: dict[str, tuple[dict[str, Any], str]] = {  # its configuration's last call → its answered cell's slot
        "a": ({"model": "m"}, ""),
        "b": ({"output_schema": schema, "answer_fields": ["answer"]}, "answer"),
        "c": ({"output_schema": schema, "answer_fields": ["answer", "why"]}, ""),
    }
    asked = steps_from("125c98666e150acb", "c7125c2e868e00bd", STEPS)

    def filed(home: Path, key: str, call: dict[str, Any] | None) -> Path:
        if call is not None:
            (config := home / f"measurements/configs/{key}.json").parent.mkdir(parents=True, exist_ok=True)
            config.write_text(json.dumps({"node_configs": [["solve", call]]}), encoding="utf-8")
        answered = {"sample_key": "s", "predicted": "x", "config_key": key, "pipeline_data": {"total_time": 1.0}}
        errored = {"sample_key": "t", "config_key": key, "error_category": "SERVER", "pipeline_data": None}
        (cells := home / f"measurements/cells/{key}.jsonl").parent.mkdir(parents=True, exist_ok=True)
        cells.write_text("".join(f"{json.dumps(row)}\n" for row in (answered, errored)), encoding="utf-8")
        return cells

    stated = {name: (filed(tmp_path / "projects/u", name * 32, call), slot) for name, (call, slot) in calls.items()}
    list(translated(StepTree(tmp_path), asked))
    for name, (cells, slot) in stated.items():
        answered, errored = StepTree(tmp_path).lines(cells)
        assert answered["pipeline_data"] == {"total_time": 1.0, "reply_slot": slot}, name
        assert errored["pipeline_data"] is None, f"{name}: an errored cell, never graded, states how it was asked"
    # No config describes its cells; its one slot answers in JSON only on a schema its backend declared.
    refused = (("gone", None, "no config file"), ("served", {"answer_fields": ["answer"]}, "backend declared"))
    for name, call, why in refused:
        filed(tmp_path / name / "projects/u", "d" * 32, call)
        with pytest.raises(StepRefusedError, match=why):
            list(translated(StepTree(tmp_path / name), asked))


def test_a_price_carried_onto_the_book_says_how_it_was_read_and_one_both_billed_and_rated_refuses(
    tmp_path: Path,
) -> None:
    rows = (  # (cost_usd, rate_priced_usd) → (read, usd, said)
        ((0.1, None), ("reported", 0.1, None)),
        ((None, 0.2), ("rate_priced", 0.2, None)),
        ((-0.5, None), ("unread", None, "-0.5")),
        ((None, None), ("unread", None, None)),
    )
    book = tmp_path / "projects/a/charges.jsonl"
    _walked_to_v091(tmp_path, {"projects/a/charges.jsonl": [_bill(f"t{i}", *was) for i, (was, _) in enumerate(rows)]})
    read = [(b["price"]["read"], b["price"]["usd"], b["price"]["said"]) for b in StepTree(tmp_path).lines(book)]
    assert read == [now for _, now in rows], read
    with pytest.raises(StepRefusedError, match="both billed and rate-priced"):
        _walked_to_v091(tmp_path / "both", {"projects/a/charges.jsonl": [_bill("t0", 0.1, 0.1)]})
