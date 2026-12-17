"""A landing step carries a root an older release wrote into this code's shapes
(`promptpotter/application/maintenance/steps.py`)."""

import asyncio
import json
import re
from pathlib import Path
from typing import Any

import pytest
from pydantic import TypeAdapter
from world import Shared, World

from edges.security_world import _V091_KEY, _stamped
from promptpotter.application.maintenance.landing import land, last_landing
from promptpotter.application.maintenance.migration import StepRefusedError, StepTree, steps_from, translated
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.application.optimizer_manifest import bench_choice, checkin_manifest, select_optimizer
from promptpotter.config.paths import BOX_LOG_FILE, PRODUCERS_DIR, jobs_dir, optimizers_root
from promptpotter.domain.command_events import CommandAckRecord
from promptpotter.domain.job import Job
from promptpotter.domain.records.box import JobEnded
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.round_ending import RoundAdvance
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.file_kinds import ledger_line
from promptpotter.infrastructure.store.io import read_yaml, write_yaml
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores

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
        old = {**doc, "stage": "running", "workspace": str(job.runs_under(root.home)), "code_revision": "v0.9.1"}
        (jobs / "ended" / f"{job.job_id}.json").write_text(json.dumps(old), encoding="utf-8")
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


async def test_a_reset_landing_walks_a_kept_v0_9_1_book_and_definition_whose_runs_it_dropped_first(
    world: World,
) -> None:
    # A reset drops run data before the steps walk (`landing.py::land`): each step then reads survivors alone.
    ran = await world.campaign(rounds=0)
    stores = world.stores
    spent = stores.charges.money().spent
    origin = _as_v091_wrote_it(stores, CycleLayout(stores.campaigns.cycle_dir(ran.hop)).ledger)
    producer_lock.retire_producer(stores.jobs_dir)  # an entry lands before its process mints a token
    landed = await asyncio.to_thread(land, stores.root, reset=True, writes=True)
    assert landed.refused is None and landed.reset is not None and landed.reset.drops, landed.said
    assert stores.charges.money().spent == spent, "a reset landing moved the money its kept book held"
    assert origin.is_file() and not stores.campaigns.iter_campaign_dirs(), landed.tally


def test_a_stray_error_in_a_step_refuses_the_landing_naming_the_file_under_translation(built_stores: Stores) -> None:
    root = built_stores.root
    ledger = root.home / "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    ledger.parent.mkdir(parents=True)
    # A close filing no `election`, which r13's step indexes with no guard of its own.
    ledger.write_text('{"record_type":"round_closed"}\n', encoding="utf-8")
    _stamped(root, "9ab505120376e654")
    before = {p: p.read_bytes() for p, _st in store_io.iter_files(root.home)}
    landed = land(root, reset=False, writes=True)
    assert landed.refused is not None and landed.refused.paths == (ledger,), landed.refusal
    assert {p: p.read_bytes() for p, _st in store_io.iter_files(root.home)} == before, "a refused step wrote the root"


def test_a_stray_error_in_a_ledgers_mend_names_that_ledger_not_the_last_one_read(built_stores: Stores) -> None:
    root = built_stores.root
    cycles = root.home / "projects/a/campaigns/c/cycles"
    bad, good = (cycles / name / ".runtime/cycle_events.jsonl" for name in ("x", "y"))
    for ledger, line in ((bad, '{"record_type":"round_closed"}'), (good, '{"record_type":"run_start"}')):
        ledger.parent.mkdir(parents=True)
        ledger.write_text(f"{line}\n", encoding="utf-8")
    _stamped(root, "9ab505120376e654")
    landed = land(root, reset=False, writes=True)
    assert landed.refused is not None and landed.refused.paths == (bad,), landed.refusal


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
    _uploaded_as_v09x(built_stores, "upload")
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
        assert refused == ([] if stamped else ["upload"]), f"steps from {stamped}: {proof.said}"
        assert [one.path.parent.name for one in proof.unproven] == ["served"], proof.tally


async def test_an_origin_is_proven_on_the_graph_its_dataset_last_resolved_on(world: World) -> None:
    """`maintenance/landing.py::_start_why`: the scored node and its fields are the run's, never the definition's."""
    ran = await world.campaign(rounds=0)
    campaign = ran.session.campaign
    held = world.stores.tenant_datasets.dataset_dir(campaign.dataset_name)
    # Its backend serves the graph: the definition names no node, so only the resolved run's read does.
    write_yaml(held / "dataset.yaml", {"pipeline": {"connector": campaign.connector}})
    for origin, refused in (
        ({"llm_only": {"no_such_field": "x"}}, [held.name]),
        # A node the run's graph does not fire takes no origin, as at Start.
        ({"displaced": {"instruction": "x"}}, []),
    ):
        write_yaml(held / "origin.yaml", origin)
        proof = await asyncio.to_thread(land, world.stores.root, reset=False, writes=False)
        named = [] if proof.refused is None else [path.parent.name for path in proof.refused.paths]
        assert named == refused and not proof.unproven, f"{origin}: {proof.said}"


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


# The one step three arcs' moves ride: kind-row's, accept-knobs' and fork-ask's, in that order.
_WINDOW = steps_from("973c27ee2973b68d", "302cc7149db54116", STEPS)
_MEMBER_LINES = re.compile(r"^ +member(_data)?:.*\n(?: +(?:form|slots|changes):.*\n)*", re.MULTILINE)


def test_a_step_names_each_manifest_rows_member_on_lines_of_its_own_and_moves_no_other_byte(
    built_stores: Stores, tmp_path: Path
) -> None:
    root, shipped = built_stores.root, optimizers_root()
    capo = (shipped / "capo/pipeline.yaml").read_text(encoding="utf-8")
    # As the key the step leaves wrote it, comments and all: a row's name was its member. One shadow is CRLF.
    unnamed, crlf = _MEMBER_LINES.sub("", capo), "\r\n"
    assert " member" not in unnamed and unnamed.count("\n") == capo.count("\n") - 20, "guard: the base manifest"
    switch = (shipped / "capo-pobb/pipeline.yaml").read_bytes()
    checkin = (shipped.parent / "checkin/pipeline.yaml").read_bytes()
    held = {  # the home's file → (as the key it leaves wrote it, as the step leaves it)
        "optimizers/capo/pipeline.yaml": (unnamed.replace("\n", crlf), capo.replace("\n", crlf)),
        "optimizers/mine/pipeline.yaml": (unnamed, capo),
        "optimizers/capo-pobb/pipeline.yaml": (switch.decode(), switch.decode()),
        "checkin/pipeline.yaml": (checkin.decode(), checkin.decode()),
    }
    for name, (was, _) in held.items():
        (root.home / name).parent.mkdir(parents=True, exist_ok=True)
        (root.home / name).write_bytes(was.encode())
    _stamped(root, "973c27ee2973b68d")
    landed = land(root, reset=False, writes=True)
    assert landed.refused is None and landed.migrated, landed.said
    assert "24 optimizer manifest row(s) named their member" in " ".join(landed.migrated), landed.migrated
    for name, (_, now) in held.items():
        assert (root.home / name).read_bytes() == now.encode(), f"{name}: a byte outside the inserted lines moved"
    for name in ("capo", "mine", "capo-pobb"):
        select_optimizer(bench_choice(name), root)
    checkin_manifest(root)
    # Rows the insertion cannot reach (a flow mapping) refuse the landing, the file named.
    (flow := tmp_path / "optimizers/flow/pipeline.yaml").parent.mkdir(parents=True)
    flow.write_text("nodes: {blocks: {type: sampler}}\n", encoding="utf-8")
    with pytest.raises(StepRefusedError, match="no `member` line can be placed"):
        list(translated(StepTree(tmp_path), _WINDOW))


_BAR_LINES = re.compile(r"(?m)^( +config):\n +bar: parent\n +thresholds: \[\]\n")


def _shadows_landed(root: Root, key: str, held: dict[str, tuple[str, str]]) -> str:
    """What the walk from *key* to this code's said over *held*, each optimizer's manifest shadow as (the key wrote
    it, the walk leaves it): every one is carried onto exactly those bytes and selects."""
    for name, (was, _) in held.items():
        (shadow := root.home / "optimizers" / name / "pipeline.yaml").parent.mkdir(parents=True, exist_ok=True)
        shadow.write_bytes(was.encode())
    said = [line for _step, line in translated(StepTree(root.home), steps_from(key, landing_key(), STEPS))]
    for name, (_, now) in held.items():
        carried = (root.home / "optimizers" / name / "pipeline.yaml").read_bytes()
        assert carried == now.encode(), f"{name}: a byte outside the translated lines moved"
        select_optimizer(bench_choice(name), root)
    return " ".join(said)


def _gepa_as_key_window_2_found_it() -> tuple[str, str]:
    """Gepa's manifest as the key the window's step leaves wrote it, comments and all (no row names a member, the
    gate's config is the inline empty one), and as it ships."""
    gepa = (optimizers_root() / "gepa/pipeline.yaml").read_text(encoding="utf-8")
    was = _BAR_LINES.sub(r"\1: {}\n", _MEMBER_LINES.sub("", gepa))
    assert was.count("\n") == gepa.count("\n") - 6 and "    config: {}\n  score:" in was, "guard: the base manifest"
    return was, gepa


def test_a_step_declares_a_gates_shipped_bar_in_each_form_its_key_read_an_empty_config_in_and_moves_no_other_byte(
    built_stores: Stores, tmp_path: Path
) -> None:
    was, gepa = _gepa_as_key_window_2_found_it()
    noted = gepa.replace("config:\n      bar: parent", "config:  # ours\n      bar: parent")
    held = {  # the gate's config inline (one shadow CRLF), inline under a comment, and left out
        "gepa": (was.replace("\n", "\r\n"), gepa.replace("\n", "\r\n")),
        "noted": (was.replace("config: {}\n  score:", "config: {}  # ours\n  score:"), noted),
        "bare": (was.replace("    config: {}\n  score:", "  score:"), gepa),
    }
    assert len({text for pair in held.values() for text in pair}) == 6, "guard: three forms, each its own bytes"
    said = _shadows_landed(built_stores.root, "973c27ee2973b68d", held)
    assert "3 optimizer manifest gate(s) declared their shipped bar" in said and "12 optimizer manifest row(s)" in said
    # A config the key it leaves could not have read (the gate took no knob) refuses, named.
    (shadow := tmp_path / "optimizers/gepa/pipeline.yaml").parent.mkdir(parents=True)
    shadow.write_text(was.replace("config: {}\n  score:", "config: {lenient: true}\n  score:"), encoding="utf-8")
    with pytest.raises(StepRefusedError, match="no `bar` line can be placed"):
        list(translated(StepTree(tmp_path), _WINDOW))


_WINDOW_C_KEY = "b8dc6f35352bd8bf"
_WINDOW_C = steps_from(_WINDOW_C_KEY, "973c27ee2973b68d", STEPS)


def _potter_as_window_c_found_it() -> tuple[str, str]:
    """Potter's manifest as the key window-c leaves shipped it (`529c5856a`'s file, byte for byte: the race's on/off
    switch, no `pool_parent`, no row naming a member), and as it ships."""
    potter = (optimizers_root() / "potter/pipeline.yaml").read_text(encoding="utf-8")
    was = _MEMBER_LINES.sub("", potter).replace("stops_on: p_best\n", "epsilon_stop: true\n")
    was = was.replace("      pool_parent: false\n", "")
    assert was.count("\n") == potter.count("\n") - 13 and "pool_parent" not in was, "guard: the base manifest"
    return was, potter


def test_a_landing_carries_a_potter_shadow_onto_the_knobs_window_c_renamed_and_added_and_moves_no_other_byte(
    built_stores: Stores, tmp_path: Path
) -> None:
    was, potter = _potter_as_window_c_found_it()
    note = "  # this race cuts no arm\n"
    off = (f"epsilon_stop: false{note}", f"stops_on: 'off'{note}")
    held = {  # the shipped copy, CRLF; an operator's, its switch off under a comment
        "potter": (was.replace("\n", "\r\n"), potter.replace("\n", "\r\n")),
        "mine": (was.replace("epsilon_stop: true\n", off[0]), potter.replace("stops_on: p_best\n", off[1])),
    }
    said = _shadows_landed(built_stores.root, _WINDOW_C_KEY, held)
    assert "4 optimizer manifest knob(s) renamed or added" in said, said
    # Knobs no line of their own holds (a flow mapping) refuse the landing, the file named.
    (flow := tmp_path / "optimizers/flow/pipeline.yaml").parent.mkdir(parents=True)
    flow.write_text("nodes:\n  pobb: {type: eliminator, config: {epsilon_stop: true}}\n", encoding="utf-8")
    with pytest.raises(StepRefusedError, match=r"flow.*no knob can be placed"):
        list(translated(StepTree(tmp_path), _WINDOW_C))


def _as_window_c_found_it(ledger: Path, crown: str = "paired_point") -> list[dict[str, Any]]:
    """*ledger*'s lines as they stand, the file left as the key window-c leaves wrote it: no close files what it was
    crowned on and each files its panel's previous pick, no `round_winner` a pooled parent, its bar on *crown*."""
    now = StepTree(ledger.parent).lines(ledger)
    was = json.loads(json.dumps(now))
    for line in was:
        if line["record_type"] == "decision" and line["kind"] == "round_winner":
            del line["inputs"]["parent"]
            line["inputs"]["bar"]["statistic"] = crown
        if line["record_type"] == "round_closed":
            del line["election"]["crowned_on"]
            line["origin_panel"]["vs_previous_pick"] = None
    ledger.write_text("".join(f"{json.dumps(line)}\n" for line in was), encoding="utf-8")
    return now


def test_a_step_files_each_closes_bar_off_its_rounds_decision_across_a_fork_and_drops_its_previous_pick(
    world: World, displaced: Shared
) -> None:
    mine = world.adopt(displaced)
    ledgers = [mine.stores.campaigns.ledger(hop) for hop in (displaced.made.parent, displaced.made.fork)]
    filed = [_as_window_c_found_it(ledger) for ledger in ledgers]
    crowned_on = [line["election"]["crowned_on"] for lines in filed for line in lines if "election" in line]
    assert crowned_on.count("paired_point") >= 4 and None in crowned_on, "guard: closes past the origin, on both"
    tree = StepTree(mine.stores.root.home)
    list(translated(tree, _WINDOW_C))
    assert [tree.lines(ledger) for ledger in ledgers] == filed, (
        "a close or a decision reads otherwise than its run filed"
    )


def test_a_past_round_crowned_on_the_sign_test_reads_the_advance_its_close_filed(world: World, line: Shared) -> None:
    mine = world.adopt(line)
    ledger = mine.stores.campaigns.ledger(line.made[0])
    # Round 1 as an overlay's `crown: sign_test` filed it under `not_separated_stall: counts`: crowned, its interval
    # spanning zero, so not separated and a stall counted (the key the step leaves read no crown as the advance).
    _as_window_c_found_it(ledger, crown="sign_test")
    for filed in (lines := StepTree(ledger.parent).lines(ledger)):
        if filed["record_type"] == "round_closed" and filed["round"] == 1:
            election = filed["election"]
            assert election["ending"] == "crowned", "guard: `line` crowns its first round"
            election["vs_reference"][election["leading"]]["headline"] |= {"side": "spans", "p_value": 0.5}
            election["stall"] = "counts"
    ledger.write_text("".join(f"{json.dumps(filed)}\n" for filed in lines), encoding="utf-8")
    list(translated(StepTree(mine.stores.root.home), _WINDOW_C))
    closes = [
        record for raw in ledger.read_bytes().splitlines() if isinstance(record := ledger_line(raw), RoundClosedRecord)
    ]
    assert [close.election.advance for close in closes][1] is RoundAdvance.NOT_SEPARATED
    for close in closes:
        assert close.election.advance.stall("counts") is close.election.stall, (
            f"round {close.round} reads a stall it did not file"
        )


async def test_a_step_names_the_statistic_of_a_race_switch_wherever_its_overlay_is_filed(world: World) -> None:
    ran = await world.campaign(rounds=0, knobs={"pobb": {"stops_on": "off"}})
    home = world.stores.root.home
    held = [home / "projects/default/.workspace/commands.jsonl", world.stores.campaigns.ledger(ran.hop)]
    tree = StepTree(home)
    filed = [tree.lines(path) for path in held]
    for path in held:  # as the key window-c leaves wrote it: the command's overlay, the mint's stamp keyed by its path
        now = path.read_text(encoding="utf-8")
        was = now.replace('"stops_on":"off"', '"epsilon_stop":false').replace('.stops_on"', '.epsilon_stop"')
        assert was != now, f"guard: {path.name} files the switch"
        path.write_text(was, encoding="utf-8")
    list(translated(tree, _WINDOW_C))
    assert [tree.lines(path) for path in held] == filed, "a stored switch reads otherwise than its race ran"


def test_the_window_steps_walked_twice_leave_what_one_walk_left(tmp_path: Path) -> None:
    shadows = {"potter": _potter_as_window_c_found_it()[0], "gepa": _gepa_as_key_window_2_found_it()[0]}
    capo = (optimizers_root() / "capo/pipeline.yaml").read_text(encoding="utf-8")
    for name, was in (shadows | {"capo": _MEMBER_LINES.sub("", capo)}).items():
        (shadow := tmp_path / "optimizers" / name / "pipeline.yaml").parent.mkdir(parents=True)
        shadow.write_bytes(was.replace("\n", "\r\n").encode())
    cut = {"record_type": "cycle_minted", "parent": "../p", "forked_at_offset": 4, "cut_round": 2}
    ledger = tmp_path / "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    ledger.parent.mkdir(parents=True)
    ledger.write_text(f"{json.dumps(cut | {'fork': _ASK | {'from_candidate': {'round': 1, 'arm': 'c1'}}})}\n")
    walk = steps_from(_WINDOW_C_KEY, "302cc7149db54116", STEPS)  # window-c's step, then key-window-2's

    def walked() -> tuple[dict[Path, bytes], str]:
        said = " ".join(line for _step, line in translated(StepTree(tmp_path), walk))
        return {path: path.read_bytes() for path, _st in store_io.iter_files(tmp_path)}, said

    once, said = walked()
    for moved in (
        "2 optimizer manifest knob(s)",
        "28 optimizer manifest row(s)",
        "1 optimizer manifest gate(s)",
        "1 cycle_minted",
    ):
        assert moved in said, f"guard: the first walk moved no {moved!r}: {said}"
    again, said = walked()
    assert again == once and said.count("nothing to translate") == len(walk), f"a second walk moved a byte: {said}"


def _fork_edge_step(home: Path, minted: dict[str, object]) -> dict[str, Any]:
    """*minted*, a cycle's one line, as the fork-ask step leaves it."""
    ledger = home / "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    ledger.parent.mkdir(parents=True)
    ledger.write_text(f"{json.dumps(minted)}\n", encoding="utf-8")
    list(translated(StepTree(home), _WINDOW))
    return StepTree(home).lines(ledger)[0]


_ASK: dict[str, object] = {"trigger": "operator_rewind", "reason": "r", "issued_by": {"id": "op", "display": "op"}}


def test_a_forks_edge_is_carried_off_its_ask_onto_its_mint(tmp_path: Path) -> None:
    edge = {"round": 1, "arm": "c1"}
    cut: dict[str, object] = {"record_type": "cycle_minted", "parent": "../p", "forked_at_offset": 4, "cut_round": 2}
    carried = _fork_edge_step(tmp_path, cut | {"fork": _ASK | {"from_candidate": edge}})
    assert carried == cut | {"fork": _ASK, "from_candidate": edge}, "a fork's edge was dropped, or its ask rewritten"


def test_a_fork_whose_ask_names_no_edge_refuses_the_landing(tmp_path: Path) -> None:
    with pytest.raises(StepRefusedError, match="names no arm it branches from"):
        _fork_edge_step(tmp_path, {"record_type": "cycle_minted", "parent": "../p", "fork": _ASK})


def test_a_roots_mint_stands_through_the_fork_edge_step(tmp_path: Path) -> None:
    root: dict[str, object] = {"record_type": "cycle_minted", "parent": None, "cut_round": None, "fork": None}
    assert _fork_edge_step(tmp_path, dict(root)) == root, "a root's mint was rewritten"


_BOX_LINES = steps_from("302cc7149db54116", "c3870e7f5298550d", STEPS)


def _asked(job_id: str, workspace: str) -> dict[str, object]:
    """A launch's asked line as the key the box-lines step leaves filed it: its workspace the home's absolute path."""
    holder = {
        "dataset_name": "ds1",
        "slot": "machine",
        "draft_id": None,
        "campaign_id": None,
        "kind": "campaign_launch",
    }
    who = {"job_id": job_id, "user_id": "u", "principal_id": "u", "workspace": workspace}
    stamps = {"created_at": "2026-12-01T00:00:00Z", "producer_id": "1-dead"}
    return {"event": "asked", **who, "hop": None, "holder": holder, "command": None, "stage": "queued", **stamps}


def test_a_step_files_each_jobs_workspace_under_its_home_whichever_os_and_home_wrote_it(tmp_path: Path) -> None:
    # The clone a proof walks, and a restored root, lie under another home than the one their lines name; a desk's
    # log holds Windows paths, the box's POSIX ones, and either lands on the other.
    inner = "c__aaaaaa~y1"
    held = {  # as the key it leaves filed it → as the step leaves it
        r"C:\Users\ada\.promptpotter\projects\ada": "projects/ada",
        "/srv/potter/projects/projects": "projects/projects",
        f"/srv/projects/home/.inner/{inner}/ada": f".inner/{inner}/ada",
        # An inner tree named before its owner path was (`inner_<hash>`), its tree long gone: the log keeps its jobs.
        "\\\\?\\C:\\Users\\ada\\.promptpotter\\.inner\\inner_0f13e222be69b86f\\default": ".inner/inner_0f13e222be69b86f/default",
    }
    ended = b'{"event": "ended",  "job_id": "j0", "at": "2026-12-01T00:00:01Z", "refusal": null}'
    lines = [json.dumps(_asked(f"j{at}", was)).encode() for at, was in enumerate(held)]
    (box := tmp_path / "elsewhere" / "jobs" / BOX_LOG_FILE).parent.mkdir(parents=True)
    box.write_bytes(b"\n".join((*lines, ended, b"")))
    ((_step, said),) = translated(StepTree(tmp_path / "elsewhere"), _BOX_LINES)
    assert "4 asked line(s) re-rooted under the home" in said, said
    folded = read_box(box.parent)
    assert [job.workspace for job in folded.jobs.values()] == list(held.values()) and not folded.faults, folded.faults
    assert box.read_bytes().split(b"\n")[4:] == [ended, b""], "a line that asks no job moved a byte"
    # A log that asks no job is not rewritten: its bytes stand, whatever wrote them.
    box.write_bytes(ended + b"\r\n")
    ((_step, said),) = translated(StepTree(tmp_path / "elsewhere"), _BOX_LINES)
    assert "nothing to translate" in said and box.read_bytes() == ended + b"\r\n", said


def test_a_step_refuses_a_job_whose_workspace_lies_under_no_home_naming_the_box_log_and_its_line(
    tmp_path: Path,
) -> None:
    (box := tmp_path / "jobs" / BOX_LOG_FILE).parent.mkdir()
    for workspace in ("/tmp/elsewhere", "/srv/potter/projects/ada/campaigns", "/srv/.inner/ada"):
        lines = (_asked("j0", "/srv/potter/projects/ada"), _asked("j1", workspace))
        box.write_text("".join(f"{json.dumps(line)}\n" for line in lines), encoding="utf-8")
        was = box.read_bytes()
        with pytest.raises(StepRefusedError, match="line 2 asks a job in") as refused:
            list(translated(StepTree(tmp_path), _BOX_LINES))
        assert refused.value.path == box and box.read_bytes() == was, "a refused step wrote, or named another file"


_NO_COMMIT = steps_from("03f23c97cd1c9e0c", "f07af957b0466967", STEPS)


def test_a_step_drops_each_job_lines_commit_and_each_closure_line_and_no_other_byte(tmp_path: Path) -> None:
    # A line it keeps stands raw: spaced, and holding a word outside ASCII a rewrite would re-escape.
    kept = '{"event": "step_passed", "step": "reaper", "faults": ["café: ✓"]}'.encode()
    commit = {"code_revision": "f" * 40}
    named = (
        {**_asked("j0", "projects/ada"), **commit},
        {"event": "claimed", "job_id": "j0", "producer_id": "1-dead", **commit},
        {"event": "adopted", "job_id": "j0", "producer_id": "1-dead", **commit},
    )
    closed = b'{"event":"landing_closed","target":"' + b"f" * 40 + b'"}'
    (box := tmp_path / "jobs" / BOX_LOG_FILE).parent.mkdir()
    box.write_bytes(
        b"\n".join((json.dumps(named[0]).encode(), kept, closed, *(json.dumps(n).encode() for n in named[1:]), b""))
    )
    ((_step, said),) = translated(StepTree(tmp_path), _NO_COMMIT)
    assert "3 job line(s) no longer naming a commit" in said and "1 closure line(s) dropped" in said, said
    lines = box.read_bytes().split(b"\n")
    assert len(lines) == 5 and lines[1] == kept, "the step moved a line it keeps, or kept a closure"
    folded = read_box(box.parent)
    assert not folded.faults and folded.jobs["j0"].producer_id == "1-dead", folded.faults
    # A log holding neither is not rewritten: its bytes stand, whatever wrote them.
    box.write_bytes(kept + b"\r\n")
    ((_step, said),) = translated(StepTree(tmp_path), _NO_COMMIT)
    assert "nothing to translate" in said and box.read_bytes() == kept + b"\r\n", said


_FACTS_FILED_ONCE = steps_from("9ab505120376e654", "93d406c1512eecb4", STEPS)


def test_a_step_names_a_drawn_partitions_bench_rows_by_the_bank_its_own_record_files(tmp_path: Path) -> None:
    ledger = tmp_path / "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    rows = {"name": "bench_split", "basis": "declared", "id": "s", "dataset_hash": None, "size": 2}
    drawn = {"record_type": "bank_partition", "dataset_hash": "bank", "bench_rows": rows}
    ledger.parent.mkdir(parents=True)
    ledger.write_text(f"{json.dumps(drawn)}\n", encoding="utf-8")
    list(translated(StepTree(tmp_path), _FACTS_FILED_ONCE))
    once = ledger.read_bytes()
    assert json.loads(once)["bench_rows"] == {**rows, "dataset_hash": "bank"}, once
    ((_step, said),) = translated(StepTree(tmp_path), _FACTS_FILED_ONCE)
    assert "nothing to translate" in said, said
    assert ledger.read_bytes() == once, "a second walk moved what the first left"


def test_a_step_carries_a_bar_crowns_unread_leader_pairing_off_its_own_close_and_touches_no_other_line(
    tmp_path: Path,
) -> None:
    ledger = tmp_path / "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    unread = {"state": "pending", "scope": "decision", "ranked_by": None}

    def close(rnd: int, ending: str, bar: str | None, leading: str | None, pairings: dict[str, object]) -> str:
        election: dict[str, object] = {"ending": ending, "crowned_on": bar, "leading": leading, "reelection": None}
        election |= {"vs_reference": pairings, "deciding_pair": None}
        return json.dumps({"record_type": "round_closed", "round": rnd, "election": election}, separators=(",", ":"))

    origin = close(0, "adopted", None, "c0", {})  # the check-in seat's: a leader, no bar, no pair
    leaderless = close(1, "held", "paired_point", None, {})
    held = close(2, "held", "paired_point", "c2", {"c2": unread, "c9": {"state": "read"}})
    bare = close(3, "moved", "paired_point", "c3", {})
    ledger.parent.mkdir(parents=True)
    ledger.write_bytes(
        "".join(f"{line}\n" for line in ('{"record_type":"x"}', origin, leaderless, held, bare)).encode()
    )
    ((_step, said),) = translated(StepTree(tmp_path), _FACTS_FILED_ONCE)
    once = ledger.read_bytes()
    _, *landed = once.decode().splitlines()
    assert [json.loads(line)["election"]["deciding_pair"] for line in landed] == [None, None, unread, None], landed
    assert [landed[0], landed[1], landed[3]] == [origin, leaderless, bare], "a close no bar's leader decided moved"
    assert "1 close(s) left with no deciding pair" in said and "1 round_closed line(s) carried" in said, said
    list(translated(StepTree(tmp_path), _FACTS_FILED_ONCE))
    assert ledger.read_bytes() == once, "a second walk moved what the first left"


_FILED_CODES = steps_from("55b5506b7a494050", "ef3160c3827c2b4d", STEPS)


def _kept(code: str, status: int) -> bytes:
    """A rejected act's ack as the key the step leaves filed it: its status beside its refusal."""
    refusal: dict[str, object] = {"code": code, "message": "m", "details": {}, "next_acts": [], "notes": []}
    ack: dict[str, object] = {
        "record_type": "command_ack",
        "command_id": code,
        "status": "rejected",
        "detail": "",
        "answer": None,
    }
    ack |= {"effect": {"kind": "none"}, "refusal": {"http_status": status, "refusal": refusal}}
    return json.dumps(ack | {"timestamp": "2026-12-01T00:00:00Z"}).encode()


def test_a_step_flattens_each_kept_refusal_whose_status_its_code_gives_back_and_a_second_walk_moves_no_byte(
    tmp_path: Path,
) -> None:
    # `producer_live` is retired (a 409 then and now); `landing` was filed 409 and is a 503 today: named, never guessed.
    other = b'{"record_type":"command",  "command_id":"a"}'
    (log := tmp_path / "projects/ada/.workspace/commands.jsonl").parent.mkdir(parents=True)
    log.write_bytes(b"\n".join((other, _kept("producer_live", 409), _kept("landing", 409), b"")))
    ((_step, said),) = translated(StepTree(tmp_path), _FILED_CODES)
    assert "2 kept refusal(s) flattened" in said and "commands.jsonl:3 `landing` filed 409, a 503 today" in said, said
    first, *acks, _end = (once := log.read_bytes()).split(b"\n")
    assert first == other, "a line that keeps no refusal moved a byte"
    read = [CommandAckRecord.model_validate_json(ack).refusal for ack in acks]
    assert [kept and kept.code for kept in read] == ["producer_live", "landing"], read
    ((_step, said),) = translated(StepTree(tmp_path), _FILED_CODES)
    assert "nothing to translate" in said and log.read_bytes() == once, "a second walk moved a byte"
    # A box line holds no status: the step opens no box log, and a code no group holds reads as filed.
    (box := tmp_path / "jobs" / BOX_LOG_FILE).parent.mkdir()
    gone = {"code": "zz_never_served", "message": "m", "details": {}}
    ended = {"event": "ended", "job_id": "j", "at": "2026-12-01T00:00:01Z", "refusal": gone}
    box.write_bytes(json.dumps(ended).encode() + b"\n")
    was = box.read_bytes()
    list(translated(StepTree(tmp_path), _FILED_CODES))
    assert box.read_bytes() == was and JobEnded.model_validate(ended).refusal == Refusal.model_validate(gone)


def test_a_step_refuses_a_kept_refusal_whose_code_no_group_holds_naming_its_line_code_and_filed_status(
    tmp_path: Path,
) -> None:
    (log := tmp_path / "projects/ada/.workspace/commands.jsonl").parent.mkdir(parents=True)
    log.write_bytes(b"\n".join((_kept("producer_live", 409), _kept("zz_never_served", 409), b"")))
    was = log.read_bytes()
    with pytest.raises(StepRefusedError, match=r"line 2 .*`zz_never_served`.*`Retired409`") as refused:
        list(translated(StepTree(tmp_path), _FILED_CODES))
    assert refused.value.path == log and log.read_bytes() == was, "a refused step wrote, or named another file"


_DRIFT_NAMES_LEAVES = steps_from("ef3160c3827c2b4d", "437e5045d3700d5a", STEPS)


def test_a_step_reads_a_mints_unfiled_defaults_unknown_and_a_moved_bench_pins_leaves_unknown(tmp_path: Path) -> None:
    ledger = tmp_path / "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    treatment = {"manifest": "m", "behaviour": "b"}

    def wired(declared: str, running: str) -> dict[str, Any]:
        pins = [{"bench": pin, "treatment": treatment} for pin in (declared, running)]
        return {"record_type": "run_wiring", "defaults_drift": dict(zip(("declared", "running"), pins, strict=True))}

    undrifted = '{"record_type":"run_wiring","defaults_drift":null}'
    lines: list[dict[str, Any]] = [{"record_type": "resolved_run"}, wired("old", "new"), wired("same", "same")]
    ledger.parent.mkdir(parents=True)
    ledger.write_text("".join(f"{line}\n" for line in (undrifted, *map(json.dumps, lines))), encoding="utf-8")
    ((_step, said),) = translated(StepTree(tmp_path), _DRIFT_NAMES_LEAVES)
    once = ledger.read_bytes()
    kept, resolved, moved, by_part = once.decode().splitlines()
    assert kept == undrifted, "a wiring that drifted nothing moved a byte"
    assert json.loads(resolved) == {**lines[0], "default_laid": None}, resolved
    assert "1 resolved run(s) whose laid defaults read unknown" in said, said
    drifts = [json.loads(line)["defaults_drift"] for line in (moved, by_part)]
    read: tuple[list[object] | None, ...] = (None, [])
    assert drifts == [{"bench": bench, "declared": treatment, "running": treatment} for bench in read], drifts
    ((_step, said),) = translated(StepTree(tmp_path), _DRIFT_NAMES_LEAVES)
    assert "nothing to translate" in said and ledger.read_bytes() == once, "a second walk moved what the first left"
