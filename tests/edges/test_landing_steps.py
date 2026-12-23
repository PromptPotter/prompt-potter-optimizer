"""A landing step carries a root an older release wrote into this code's shapes
(`promptpotter/application/maintenance/steps.py`)."""

import asyncio
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from pydantic import TypeAdapter
from world import Shared, World

from edges.security_world import _V091_KEY, _stamped
from promptpotter.application.maintenance.landing import land, last_landing
from promptpotter.application.maintenance.migration import StepRefusedError, StepTree, steps_from, translated
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import BOX_LOG_FILE, PRODUCERS_DIR, jobs_dir
from promptpotter.domain.job import Job
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.round_ending import RoundAdvance
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.file_kinds import ledger_line
from promptpotter.infrastructure.store.io import read_yaml, write_yaml
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.stores import Stores

_V090_LABELS = "Answer with the label.\nChoose exactly one of these labels: billing | refund"


def _tree(home: Path) -> StepTree:
    return StepTree(home)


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
    line its run filed, a send naming no arm, an inner send's root filing naming its round alone), its export at 9
    counting no part at no price, each job a file of its own, and an account dataset its upload writes
    (`_uploaded_as_v09x`), whose origin it returns."""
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
    export = json.loads((exported := ledger.parent.parent / "export.json").read_text(encoding="utf-8"))
    for spent in (export["spend"], *export["spend"]["by_kind"].values()):
        for count in ("unpriced_parts", "incurred_unpriced_parts"):
            spent.pop(count, None)
    exported.write_text(json.dumps({**export, "artifact_version": 9}), encoding="utf-8")
    old_book = book.path.read_text(encoding="utf-8").replace("/cycle_events.jsonl", "/ledger.jsonl")
    book.path.with_name("charges.jsonl").write_text(old_book, encoding="utf-8")
    jobs = jobs_dir(root.projects_root)
    for job in read_box(jobs).jobs.values():
        doc = TypeAdapter(Job).dump_python(job, mode="json")
        for k in ("command", "granted", "refusal", "undone"):
            del doc[k]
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
    # Beside the home, so its long-path prefix rides; this process's live token is no file v0.9.1 wrote.
    shutil.copytree(root.home, wrote := root.home.with_name("v091"), ignore=shutil.ignore_patterns(PRODUCERS_DIR))
    producer = jobs_dir(root.projects_root) / PRODUCERS_DIR / "1-deadbeef.lock"

    def files() -> dict[Path, bytes]:
        return {p: p.read_bytes() for p, _st in store_io.iter_files(root.home) if p.parent != producer.parent}

    # Each row lands that root. Plainly, past a live process (an API still serving) first: a dry run names it and
    # proves past it on a clone, and it refuses the landing itself, each writing nothing. Reset, on the root laid
    # again: run data drops before the steps walk (`landing.py::land`), so each step reads the kept book and
    # definition alone.
    for name, reset in (("a landing", False), ("a reset landing", True)):
        if reset:
            producer_lock.retire_producer(world.stores.jobs_dir)  # an entry lands before its process mints a token
            shutil.rmtree(root.home)
            shutil.copytree(wrote, root.home)
        else:
            producer.parent.mkdir(parents=True, exist_ok=True)
            assert await asyncio.to_thread(producer_lock.take, producer)
            before = files()
            proof = await asyncio.to_thread(land, root, reset=False, writes=False)
            assert proof.refused is None and proof.on_clone and proof.held_by == producer, proof.said
            held = await asyncio.to_thread(land, root, reset=False, writes=True)
            assert held.refused is not None and not held.walked_root, held.said
            assert files() == before, "a dry run, or a landing a live process refused, wrote the root"
            producer_lock.release(producer)
        landed = await asyncio.to_thread(land, root, reset=reset, writes=True)
        assert landed.refused is None and (landed.reset is not None and bool(landed.reset.drops)) is reset, landed.said
        assert book.money().spent == spent, f"{name} moved the money a v0.9.1 book held"
        taken = {"persona": "P", "instruction": "Sort the row.\n\nAnswer with the label."}
        assert read_yaml(origin) == {"llm_only": taken}, f"{name}: an origin lost a word, or kept its form's labels"
        if reset:
            assert not world.stores.campaigns.iter_campaign_dirs(), f"{name} kept run data: {landed.tally}"
            continue
        walk = steps_from(_V091_KEY, landing_key(), STEPS)
        assert len(landed.migrated) == len(walk), landed.said
        assert not (landed.torn or landed.caches or landed.rows), f"a landing dropped: {landed.tally}"
        assert set(read_box(jobs_dir(root.projects_root)).jobs) == jobs, "a job's history was cut"
        records = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()]
        (replay,) = [r["money"] for r in records if r["record_type"] == "token_usage" and "replay_id" in r["money"]]
        assert replay["replay_id"] in book.money().replays, "a replay's ledger line names no meter on the book"
        assert all(r["record_type"] != "hold" for r in records), "the ledger kept its holder line"
        stamp = last_landing(root.projects_root)
        assert stamp is not None and stamp.key == landing_key()


_PRE_BOOK_KEY = "6af47ef7f9288c63"  # the key 7d7d's money shapes were written under, one step before v0.9.1's


def _walked_to_v091(home: Path, files: dict[str, list[dict[str, object]]]) -> None:
    for name, lines in files.items():
        (home / name).parent.mkdir(parents=True, exist_ok=True)
        (home / name).write_text("".join(f"{json.dumps(line)}\n" for line in lines), encoding="utf-8")
    for _step in translated(_tree(home), steps_from(_PRE_BOOK_KEY, _V091_KEY, STEPS)):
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
    prices = (  # the book the same walk carries: (cost_usd, rate_priced_usd) → (read, usd, said)
        ((0.1, None), ("reported", 0.1, None)),
        ((None, 0.2), ("rate_priced", 0.2, None)),
        ((-0.5, None), ("unread", None, "-0.5")),
        ((None, None), ("unread", None, None)),
    )
    _walked_to_v091(
        tmp_path,
        {
            f"{cycles}/x/.runtime/ledger.jsonl": parent,
            f"{cycles}/y/.runtime/ledger.jsonl": fork,
            "projects/a/charges.jsonl": [_bill(f"t{i}", *was) for i, (was, _) in enumerate(prices)],
        },
    )
    kept = _tree(tmp_path).lines(tmp_path / cycles / "x/.runtime/ledger.jsonl")
    cut = _tree(tmp_path).lines(tmp_path / cycles / "y/.runtime/ledger.jsonl")[0]["forked_at_offset"]
    assert kept[:cut] == [parent[0], parent[2]], "the fork inherits a parent line it never read, or loses one it did"
    bills = [b for b in _tree(tmp_path).lines(tmp_path / "projects/a/charges.jsonl") if b["record_type"] == "bill"]
    read = [(b["price"]["read"], b["price"]["usd"], b["price"]["said"]) for b in bills]
    assert read == [now for _, now in prices], f"a price carried onto the book says otherwise how it was read: {read}"
    with pytest.raises(StepRefusedError, match="both billed and rate-priced"):
        _walked_to_v091(tmp_path / "both", {"projects/a/charges.jsonl": [_bill("t0", 0.1, 0.1)]})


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
        list(translated(_tree(tmp_path), deciding))
    (cycles / "z").rename(tmp_path / "z")
    list(translated(_tree(tmp_path), deciding))
    read = {name: _tree(tmp_path).lines(cycles / name / ".runtime/ledger.jsonl")[-1]["election"] for name in "xy"}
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
    list(translated(_tree(tmp_path), steps_from("8c7e1a0b21afb091", "125c98666e150acb", STEPS)))
    read = {name: read_yaml(datasets / name / "origin.yaml") for name, _ in rows}
    assert read == expected, read
    assert read_yaml(datasets / "served/origin.yaml") == {"answer": held}, "a step moved a form off a guessed node"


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
    list(translated(_tree(tmp_path), asked))
    for name, (cells, slot) in stated.items():
        answered, errored = _tree(tmp_path).lines(cells)
        assert answered["pipeline_data"] == {"total_time": 1.0, "reply_slot": slot}, name
        assert errored["pipeline_data"] is None, f"{name}: an errored cell, never graded, states how it was asked"
    # No config describes its cells; its one slot answers in JSON only on a schema its backend declared.
    refused = (("gone", None, "no config file"), ("served", {"answer_fields": ["answer"]}, "backend declared"))
    for name, call, why in refused:
        filed(tmp_path / name / "projects/u", "d" * 32, call)
        with pytest.raises(StepRefusedError, match=why):
            list(translated(_tree(tmp_path / name), asked))


# The one step three arcs' moves ride: kind-row's, accept-knobs' and fork-ask's, in that order.
_WINDOW = steps_from("973c27ee2973b68d", "302cc7149db54116", STEPS)
_ASK: dict[str, object] = {"trigger": "operator_rewind", "reason": "r", "issued_by": {"id": "op", "display": "op"}}
# The rows the window's step reads as the key it leaves wrote them, comments and all (`-` lines that key's alone, `+`
# lines the step's): capo's two rewrites and gepa's rows as `9308002ca` shipped them, no row naming its member.
_WINDOW_2 = """\
nodes:
  # The paper runs one model as optimizer and target (§5); set `optimization.call_target` to the
  capo_crossover:
    type: llm
+    member: rewrite
+    member_data:
+      form: tag
+      slots: {mother: 0, father: 1}
+      changes: null
    makes: merged prompts
    config:
      prompt_family: capo_crossover
      # The paper's prompt is one text: the reply replaces the whole prompt.
      rewrites: prompt
  capo_mutate:
    type: llm
+    member: rewrite
+    member_data:
+      form: tag
+      slots: {instruction: proposal}
+      changes: '{was}, rephrased'
    makes: mutations
  gepa_reflect:
    type: llm
+    member: gepa_reflect
    makes: reflective rewrites
  # A child joins the candidate pool only if it beats its parent on the minibatch (Alg. 1 line 14).
  minibatch_gate:
    type: eliminator
+    member: minibatch_gate
-    config: {}
+    config:
+      bar: parent
+      thresholds: []
  score:
    type: measurement
    config: {}
"""


def _sides(walked: str) -> tuple[str, str]:
    """*walked*'s file as the key a step leaves wrote it, and as the step leaves it."""
    lines = walked.splitlines(keepends=True)
    return "".join(line.lstrip("-") for line in lines if line[0] != "+"), "".join(
        line.lstrip("+") for line in lines if line[0] != "-"
    )


def test_a_step_names_each_manifest_rows_member_on_lines_of_its_own_and_moves_no_other_byte(tmp_path: Path) -> None:
    (was, left), crlf = _sides(_WINDOW_2), "\r\n"
    gate, gated = "    config: {}\n  score:", "    config:\n      bar: parent\n      thresholds: []\n  score:"
    switch = "name: capo-pobb\nextends: capo\nswap:\n  paired_t:\n    node: pobb\n    of: potter\n"
    held = {  # the home's file → (as the key it leaves wrote it, as the step leaves it)
        "optimizers/capo/pipeline.yaml": (was.replace("\n", crlf), left.replace("\n", crlf)),
        "optimizers/mine/pipeline.yaml": (was, left),
        "optimizers/capo-pobb/pipeline.yaml": (switch, switch),
        # The gate's config inline under a comment, and left out: the step declares its shipped bar.
        "optimizers/noted/pipeline.yaml": (
            was.replace(gate, "    config: {}  # ours\n  score:"),
            left.replace(gated, gated.replace("config:", "config:  # ours")),
        ),
        "optimizers/bare/pipeline.yaml": (was.replace(gate, "  score:"), left),
    }
    for name, (wrote, _) in held.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(wrote.encode())
    said = " ".join(line for _step, line in translated(_tree(tmp_path), _WINDOW))
    assert "16 optimizer manifest row(s) named their member" in said, said
    assert "4 optimizer manifest gate(s) declared their shipped bar" in said, said
    for name, (_, now) in held.items():
        assert (tmp_path / name).read_bytes() == now.encode(), f"{name}: a byte outside the inserted lines moved"
    # Each row its own home through the window's step: the file laid as the key it leaves wrote it → its first line as
    # the step leaves it, or the refusal naming it (rows a flow mapping holds; a gate config that key could not read).
    minted = "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    cut = {"record_type": "cycle_minted", "parent": "../p", "forked_at_offset": 4, "cut_round": 2}
    edge = {"round": 1, "arm": "c1"}
    edged, edgeless = cut | {"fork": _ASK | {"from_candidate": edge}}, {"record_type": "cycle_minted", "parent": "../p"}
    unforked = {"record_type": "cycle_minted", "parent": None, "cut_round": None, "fork": None}
    flow = "nodes: {blocks: {type: sampler}}\n"
    lenient = was.replace(gate, "    config: {lenient: true}\n  score:")
    walked: tuple[tuple[str, str, str | dict[str, Any], str | dict[str, Any]], ...] = (
        ("a flow mapping", "optimizers/flow/pipeline.yaml", flow, "no `member` line can be placed"),
        ("a gate taking no knob", "optimizers/gepa/pipeline.yaml", lenient, "no `bar` line can be placed"),
        ("a fork's edge", minted, edged, cut | {"fork": _ASK, "from_candidate": edge}),
        ("an ask naming no edge", minted, edgeless | {"fork": _ASK}, "names no arm it branches from"),
        ("a root's mint", minted, unforked, unforked),
    )
    for at, (case, path, as_left, then) in enumerate(walked):
        (laid := tmp_path / str(at) / path).parent.mkdir(parents=True)
        laid.write_text(as_left if isinstance(as_left, str) else f"{json.dumps(as_left)}\n", encoding="utf-8")
        if isinstance(then, str):
            with pytest.raises(StepRefusedError, match=then):
                list(translated(_tree(tmp_path / str(at)), _WINDOW))
            continue
        list(translated(_tree(tmp_path / str(at)), _WINDOW))
        assert _tree(tmp_path / str(at)).lines(laid)[0] == then, f"{case}: its edge dropped, or its line rewritten"


# The window-c step, then the one that reads what it files (a bar's statistic) into today's crown texts.
_WINDOW_C = (
    *steps_from("b8dc6f35352bd8bf", "973c27ee2973b68d", STEPS),
    *(step for step in STEPS if step.leaves == "c23a15ce771c9bbd"),
)
# Potter's two rows the window-c step reads as the key it leaves shipped them (`2512d0bab`, the commit before
# `9308002ca` cut the window: the race's on/off switch, no `pool_parent`), `-` and `+` as `_WINDOW_2`'s.
_WINDOW_C_ROWS = """\
nodes:
  # A candidate keeps measuring while its share of P(best of the field) holds; ε is a family-wise
  pobb:
    type: eliminator
    config:
      epsilon: 0.05
-      epsilon_stop: true
+      stops_on: p_best
      row_choice: informative
  # The next parent: the arm `crown` ranks first of those it crowns (`election.py::crowned`), else
  paired_election:
    type: selector
    config:
      admission: 0.85
      crown: paired_point
      next_parent: not_lost
+      pool_parent: false
"""


def _as_window_c_found_it(ledger: Path, crown: str = "paired_point") -> list[dict[str, Any]]:
    """*ledger*'s lines as they stand, the file left as the key window-c leaves wrote it: no close files what it was
    crowned on and each files its panel's previous pick, no `round_winner` a pooled parent, its bar on *crown*."""
    now = _tree(ledger.parent).lines(ledger)
    was = json.loads(json.dumps(now))
    for line in was:
        if line["record_type"] == "decision" and line["kind"] == "round_winner":
            held = line["inputs"]
            for later in ("parent", "crown", "elects_on"):
                del held[later]
            held["bar"] = {"statistic": crown, "admission": held.pop("admission")}
        if line["record_type"] == "round_closed":
            del line["election"]["crowned_at"]
            line["origin_panel"]["vs_previous_pick"] = None
    ledger.write_text("".join(f"{json.dumps(line)}\n" for line in was), encoding="utf-8")
    return now


def test_a_step_files_each_closes_bar_off_its_rounds_decision_across_a_fork_and_drops_its_previous_pick(
    world: World, displaced: Shared, tmp_path: Path
) -> None:
    mine = world.adopt(displaced)
    ledgers = [mine.stores.campaigns.ledger(hop) for hop in (displaced.made.parent, displaced.made.fork)]
    filed = [_as_window_c_found_it(ledger) for ledger in ledgers]
    crowned = [line["kind"] for lines in filed for line in lines if line["record_type"] == "decision"]
    assert crowned.count("round_winner") >= 4, "guard: closes past the origin, on both"
    # Beside them, potter's rows as the key window-c leaves shipped them → as its step leaves them: the shipped copy,
    # CRLF; an operator's, its switch off under a comment.
    (was, potter), note = _sides(_WINDOW_C_ROWS), "  # this race cuts no arm\n"
    off = (f"epsilon_stop: false{note}", f"stops_on: 'off'{note}")
    shadows = {
        "potter": (was.replace("\n", "\r\n"), potter.replace("\n", "\r\n")),
        "mine": (was.replace("epsilon_stop: true\n", off[0]), potter.replace("stops_on: p_best\n", off[1])),
    }
    root = mine.stores.root
    for name, (then, _) in shadows.items():
        (shadow := root.home / "optimizers" / name / "pipeline.yaml").parent.mkdir(parents=True, exist_ok=True)
        shadow.write_bytes(then.encode())
    tree = _tree(root.home)
    said = " ".join(line for _step, line in translated(tree, _WINDOW_C))
    assert [tree.lines(ledger) for ledger in ledgers] == filed, (
        "a close or a decision reads otherwise than its run filed"
    )
    assert "4 optimizer manifest knob(s) renamed or added" in said, said
    for name, (_, now) in shadows.items():
        assert (root.home / "optimizers" / name / "pipeline.yaml").read_bytes() == now.encode(), f"{name}: a byte moved"
    # Knobs no line of their own holds (a flow mapping) refuse the landing, the file named.
    (flow := tmp_path / "optimizers/flow/pipeline.yaml").parent.mkdir(parents=True)
    flow.write_text("nodes:\n  pobb: {type: eliminator, config: {epsilon_stop: true}}\n", encoding="utf-8")
    with pytest.raises(StepRefusedError, match=r"flow.*no knob can be placed"):
        list(translated(_tree(tmp_path), _WINDOW_C))


def test_a_past_round_crowned_on_the_sign_test_reads_the_advance_its_close_filed(world: World, line: Shared) -> None:
    mine = world.adopt(line)
    ledger = mine.stores.campaigns.ledger(line.made[0])
    # Round 1 as an overlay's `crown: sign_test` filed it under `not_separated_stall: counts`: crowned, its interval
    # spanning zero, so not separated and a stall counted (the key the step leaves read no crown as the advance).
    _as_window_c_found_it(ledger, crown="sign_test")
    for filed in (lines := _tree(ledger.parent).lines(ledger)):
        if filed["record_type"] == "round_closed" and filed["round"] == 1:
            election = filed["election"]
            assert election["ending"] == "crowned", "guard: `line` crowns its first round"
            election["vs_reference"][election["leading"]]["headline"] |= {"side": "spans", "p_value": 0.5}
            election["stall"] = "counts"
    ledger.write_text("".join(f"{json.dumps(filed)}\n" for filed in lines), encoding="utf-8")
    list(translated(_tree(mine.stores.root.home), _WINDOW_C))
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
    tree = _tree(home)
    filed = [tree.lines(path) for path in held]
    for path in held:  # as the key window-c leaves wrote it: the command's overlay, the mint's stamp keyed by its path
        now = path.read_text(encoding="utf-8")
        was = now.replace('"stops_on":"off"', '"epsilon_stop":false').replace('.stops_on"', '.epsilon_stop"')
        assert was != now, f"guard: {path.name} files the switch"
        path.write_text(was, encoding="utf-8")
    list(translated(tree, _WINDOW_C))
    assert [tree.lines(path) for path in held] == filed, "a stored switch reads otherwise than its race ran"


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
    held = {  # as the key it leaves filed it → as the step leaves it (None: it lies under no home, which refuses)
        r"C:\Users\ada\.promptpotter\projects\ada": "projects/ada",
        "/srv/potter/projects/projects": "projects/projects",
        f"/srv/projects/home/.inner/{inner}/ada": f".inner/{inner}/ada",
        # An inner tree named before its owner path was (`inner_<hash>`), its tree long gone: the log keeps its jobs.
        "\\\\?\\C:\\Users\\ada\\.promptpotter\\.inner\\inner_0f13e222be69b86f\\default": ".inner/inner_0f13e222be69b86f/default",
        "/tmp/elsewhere": None,
        "/srv/potter/projects/ada/campaigns": None,
        "/srv/.inner/ada": None,
    }
    homed = {was: now for was, now in held.items() if now is not None}
    ended = b'{"event": "ended",  "job_id": "j0", "at": "2026-12-01T00:00:01Z", "refusal": null}'
    lines = [json.dumps(_asked(f"j{at}", was)).encode() for at, was in enumerate(homed)]
    (box := tmp_path / "elsewhere" / "jobs" / BOX_LOG_FILE).parent.mkdir(parents=True)
    box.write_bytes(b"\n".join((*lines, ended, b"")))
    ((_step, said),) = translated(_tree(tmp_path / "elsewhere"), _BOX_LINES)
    assert "4 asked line(s) re-rooted under the home" in said, said
    folded = read_box(box.parent)
    assert [job.workspace for job in folded.jobs.values()] == list(homed.values()) and not folded.faults, folded.faults
    assert box.read_bytes().split(b"\n")[4:] == [ended, b""], "a line that asks no job moved a byte"
    # A log that asks no job is not rewritten: its bytes stand, whatever wrote them.
    box.write_bytes(ended + b"\r\n")
    ((_step, said),) = translated(_tree(tmp_path / "elsewhere"), _BOX_LINES)
    assert "nothing to translate" in said and box.read_bytes() == ended + b"\r\n", said
    # A job under no home refuses the step, which names the box log and the job's line and writes nothing.
    for was in (was for was, now in held.items() if now is None):
        asks = (_asked("j0", "/srv/potter/projects/ada"), _asked("j1", was))
        box.write_text("".join(f"{json.dumps(line)}\n" for line in asks), encoding="utf-8")
        before = box.read_bytes()
        with pytest.raises(StepRefusedError, match="line 2 asks a job in") as refused:
            list(translated(_tree(tmp_path / "elsewhere"), _BOX_LINES))
        assert refused.value.path == box and box.read_bytes() == before, (
            f"{was}: a refused step wrote, or named another file"
        )


_FACTS_FILED_ONCE = steps_from("9ab505120376e654", "93d406c1512eecb4", STEPS)


def test_a_step_names_a_drawn_partitions_bench_rows_by_the_bank_its_own_record_files(tmp_path: Path) -> None:
    ledger = tmp_path / "projects/a/campaigns/c/cycles/x/.runtime/cycle_events.jsonl"
    rows = {"name": "bench_split", "basis": "declared", "id": "s", "dataset_hash": None, "size": 2}
    drawn = {"record_type": "bank_partition", "dataset_hash": "bank", "bench_rows": rows}
    unread = {"state": "pending", "scope": "decision", "ranked_by": None}

    def close(rnd: int, ending: str, bar: str | None, leading: str | None, pairings: dict[str, object]) -> str:
        election: dict[str, object] = {"ending": ending, "crowned_on": bar, "leading": leading, "reelection": None}
        election |= {"vs_reference": pairings, "deciding_pair": None}
        return json.dumps({"record_type": "round_closed", "round": rnd, "election": election}, separators=(",", ":"))

    # The same step carries a bar crown's unread leader pairing off its own close, and touches no other close: the
    # check-in seat's (a leader, no bar, no pair), one with no leader, the one it carries, one with no pair.
    closes = (
        close(0, "adopted", None, "c0", {}),
        close(1, "held", "paired_point", None, {}),
        close(2, "held", "paired_point", "c2", {"c2": unread, "c9": {"state": "read"}}),
        close(3, "moved", "paired_point", "c3", {}),
    )
    ledger.parent.mkdir(parents=True)
    ledger.write_bytes("".join(f"{line}\n" for line in (json.dumps(drawn), *closes)).encode())
    ((_step, said),) = translated(_tree(tmp_path), _FACTS_FILED_ONCE)
    once = ledger.read_bytes()
    partition, *landed = once.decode().splitlines()
    assert json.loads(partition)["bench_rows"] == {**rows, "dataset_hash": "bank"}, partition
    assert [json.loads(line)["election"]["deciding_pair"] for line in landed] == [None, None, unread, None], landed
    assert [landed[0], landed[1], landed[3]] == [closes[0], closes[1], closes[3]], (
        "a close no bar's leader decided moved"
    )
    assert "1 close(s) left with no deciding pair" in said and "1 round_closed line(s) carried" in said, said
    # A second walk carries nothing (the close with no leader is said again, left as filed) and moves no byte.
    ((_step, again),) = translated(_tree(tmp_path), _FACTS_FILED_ONCE)
    assert "1 bank_partition line(s) carried" in said and "carried" not in again, (said, again)
    assert ledger.read_bytes() == once, "a second walk moved what the first left"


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
    ((_step, said),) = translated(_tree(tmp_path), _DRIFT_NAMES_LEAVES)
    once = ledger.read_bytes()
    kept, resolved, moved, by_part = once.decode().splitlines()
    assert kept == undrifted, "a wiring that drifted nothing moved a byte"
    assert json.loads(resolved) == {**lines[0], "default_laid": None}, resolved
    assert "1 resolved run(s) whose laid defaults read unknown" in said, said
    drifts = [json.loads(line)["defaults_drift"] for line in (moved, by_part)]
    read: tuple[list[object] | None, ...] = (None, [])
    assert drifts == [{"bench": bench, "declared": treatment, "running": treatment} for bench in read], drifts
    ((_step, said),) = translated(_tree(tmp_path), _DRIFT_NAMES_LEAVES)
    assert "nothing to translate" in said and ledger.read_bytes() == once, "a second walk moved what the first left"
