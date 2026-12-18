"""What a measurement is filed under, through its doors (`domain/search_point.py`,
`promptpotter/application/inner/spawn.py`): a reply and a loaded session. An inner campaign's id is
`rules/test_spawn.py`'s."""

import asyncio
import shutil
from pathlib import Path
from typing import Any

import pytest
from factories import LAUNCHED_DATASET, samples
from offline_world import Router
from rules.identity_values import _GEOMETRY

from edges.factories import launched_bank, revise_matcher
from edges.identity_world import _INNER_NODES
from promptpotter.application.bench.task_context import checkin_output
from promptpotter.application.datasets.loaders import samples_from_dicts
from promptpotter.application.inner import spawn
from promptpotter.application.inner.spawn import CONNECTOR
from promptpotter.application.inner.tasks import ResolvedInnerPanel
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.base import ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.reuse_cache import LLMReuseCache, hash_call
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, FRAMING_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.layout import inner_trees_dir
from promptpotter.infrastructure.store.stores import Stores, build_stores


def test_a_reply_is_keyed_by_the_schema_sent_and_a_miss_is_bought_once(tmp_path: Path) -> None:
    # Two check-ins over one description whose chains differ in prompt fields send two schemas
    # under one class name; keyed by the name, the second replayed the first's hidden slots.
    def checkin(fields: list[str]) -> ChatRequest:
        return ChatRequest(
            messages=[{"role": "user", "content": "one description"}],
            model="m",
            temperature=0.0,
            response_model=checkin_output(fields),
        )

    one, two = checkin(["problem_description"]), checkin(["problem_description", "persona"])
    assert one.wire_schema != two.wire_schema
    assert hash_call(one, provider="p") != hash_call(two, provider="p"), (
        "two chain shapes keyed one reply: a check-in replays another chain's slots"
    )
    sends: list[int] = []

    async def send() -> LLMResponse:
        sends.append(1)
        await asyncio.sleep(0)
        return LLMResponse(content="banked", model="m", unread_sends=0)

    async def twice() -> list[bool]:
        cache = LLMReuseCache(tmp_path, "optimizer_reuse")
        key = hash_call(one, provider="p")
        with scoped(ledger=CycleEventLog(tmp_path / "asked.jsonl")):
            answered = await asyncio.gather(
                *(
                    cache.answer(key, send, node="checkin", kind="optimizer", provider="p", request=one)
                    for _ in range(2)
                )
            )
        return [a.replayed for a in answered]

    assert asyncio.run(twice()) == [False, True] and len(sends) == 1, (
        "two concurrent askers of one missed key each paid the provider"
    )


def test_a_cell_is_keyed_by_what_its_session_loads_and_no_other_cells(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A cell is keyed by what its seat's session loads and no other cell's: adding an inner dataset
    # re-keys no banked cell, and an edit to a seat dataset's `task.md` re-keys every seat on it alone.
    launched_bank(built_stores, offline, samples(80, "TRUE", query="claim "))
    family = built_stores.root.install_datasets_root / LAUNCHED_DATASET.split("/")[0]
    other_dataset = f"{LAUNCHED_DATASET}-copy"
    shutil.copytree(built_stores.root.install_datasets_root / LAUNCHED_DATASET, family / "d234-copy")
    seats = [{"kind": "seat", "id": f"seed-{s}", "run_seed": s} for s in (0, 1)]
    panel: dict[str, Any] = {
        "inner_benchmark": LAUNCHED_DATASET,
        "inner_campaign": _GEOMETRY,
        "inner_nodes": _INNER_NODES,
        "tasks": seats,
    }
    identity_of = CONNECTOR.identity_config
    assert identity_of is not None

    def keyed(declared: dict[str, Any]) -> tuple[dict[str, str], dict[str, Any]]:
        resolved = ResolvedInnerPanel.read(built_stores, declared)
        rows = samples_from_dicts(asyncio.run(spawn.panel_rows(built_stores, resolved)))
        by_seat = {t["id"]: s.key for t, s in zip(declared["tasks"], rows, strict=True)}
        return by_seat, identity_of(built_stores, resolved, "")

    before, fingerprint = keyed(panel)
    assert before["seed-0"] != before["seed-1"], "two seeds share one cell key"
    deeper = {**panel, "inner_campaign": {**_GEOMETRY, "optimization": {"budget": {"rounds": 3}}}}
    assert keyed(deeper)[0]["seed-0"] != before["seed-0"], (
        "a deeper cell kept the shallow one's key, so its banked rows read as the deeper's"
    )
    # A cell's answer is its inner run's outcome, graded once by the inner matcher and never re-graded.
    with monkeypatch.context() as patched:
        revise_matcher(patched, "label_match", revision=2)
        assert keyed(panel)[0]["seed-0"] != before["seed-0"], (
            "a cell banked under its inner matcher's old contract kept its key, so it replays as the revised grader's"
        )
    other = {"kind": "seat", "id": "other", "inner_dataset": other_dataset}
    grown = {**panel, "tasks": [*seats, other]}
    after, grown_fingerprint = keyed(grown)
    assert after["seed-0"] == before["seed-0"] and grown_fingerprint == fingerprint, (
        "adding an inner dataset re-keyed a banked cell"
    )
    framed = built_stores.root.install_datasets_root / LAUNCHED_DATASET / FRAMING_FILE
    framed.write_text("Judge each claim by its weakest premise.\n", encoding="utf-8")
    edited, _ = keyed(grown)
    assert edited["seed-0"] != after["seed-0"] and edited["seed-1"] != after["seed-1"], (
        "an edit to a seat dataset's task.md re-keyed a seat on it nothing"
    )
    assert edited["other"] == after["other"], "one dataset's edit re-keyed another dataset's seat"
    tenant_copy = built_stores.tenant_datasets.dataset_dir("innerbench")
    write_yaml(tenant_copy / DEFINITION_FILE, {"pipeline": {"connector": "termnorm"}})
    inner_dir = build_stores(
        built_stores.identity, root=built_stores.root, projects_root=inner_trees_dir(built_stores.shared_root) / "cell"
    )
    assert resolve_dataset(inner_dir, "innerbench").directory == tenant_copy, "the cell ran another tier"
