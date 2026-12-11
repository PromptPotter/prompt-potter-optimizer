"""What a measurement is filed under, through its doors (`domain/search_point.py`,
`promptpotter/application/inner/spawn.py::inner_campaign_id`): an L4 override, an inner campaign, a reply and a loaded session."""

import asyncio
import shutil
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from factories import LAUNCHED_DATASET, defaulted_config, fact_root, samples, workspace
from offline_world import Router
from rules.identity_values import _GEOMETRY, _connector_config

from edges.factories import declaration_of, jumping_clock, launched_bank, revise_matcher
from edges.identity_world import _INNER_NODES, _DeclaredLaunch, inner_seat
from promptpotter.application.bench.task_context import checkin_output
from promptpotter.application.commands.launching import framing_paid
from promptpotter.application.config_map import bench_defaults_pin
from promptpotter.application.datasets.authored import (
    campaign_framing,
    committed_task_context,
    declare_run,
    effective_config,
    read_dataset_definition,
)
from promptpotter.application.datasets.loaders import samples_from_dicts
from promptpotter.application.initialization.mint import resolve_cycle_plan
from promptpotter.application.inner import spawn
from promptpotter.application.inner.spawn import CONNECTOR, inner_campaign_id
from promptpotter.application.inner.tasks import ResolvedInnerPanel
from promptpotter.application.optimizer_manifest import (
    ManifestSelection,
    bench_choice,
    running_prompt,
    select_optimizer,
)
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.l4.cells import Seat
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.base import ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.reuse_cache import LLMReuseCache, hash_call
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, FRAMING_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.layout import inner_trees_dir
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import CellFaultError, PayloadInvalidError
from promptpotter.shared.identity import default_identity

_INNER = "justlogic/d234"


# 1. Hashes — what a measurement is filed under

_CAPO_MUTATED = {"capo_mutate": {"instruction": "Rephrase [{{instruction}}] to {{task_description}}."}}


def _armed(optimizer: str, arm: dict[str, dict[str, Any]], drafted: dict[str, Any] | None = None) -> ManifestSelection:
    """*optimizer* as an L4 cell's seat selects it: the arm's edit laid last
    (`spawn.py::arm_layer`) over the cell's config, which a draft's node edits may already carry."""
    laid = {"optimizer": optimizer, "degradation_threshold": 0.0, "nodes": drafted or {}}
    return select_optimizer(
        defaulted_config({"optimization": laid}).overlaid(spawn.arm_layer(arm)).optimization, fact_root()
    )


def test_an_l4_override_moves_the_prompt_and_the_hash_of_every_preset(built_stores: Stores) -> None:
    values = {"task_description": "sort the list", "instruction": "Sort it."}
    every = frozenset(Presumption)

    def runs(selected: ManifestSelection) -> str:
        config = selected.node_config("capo_mutate")
        return running_prompt("capo_mutate", config, selected.manifest).compile_prompt(**values)

    capo, potter, mutated = _armed("capo", {}), _armed("potter", {}), _armed("capo", _CAPO_MUTATED)
    assert runs(mutated) == "Rephrase [Sort it.] to sort the list." != runs(capo), (
        "the mutated CAPO prompt never reached the request it sends"
    )
    assert mutated.treatment(every, built_stores.block_packs).digest != (
        capo.treatment(every, built_stores.block_packs).digest
    ), "two inner cells under two arms stamp ONE treatment — a bank reads them as one arm"
    # A valid layout edit on one node: `diagnostics` stays placed. A drafted edit is one node's too.
    reword = {"capo_mutate": {"config": {"instruction": "Reword {{instruction}}"}}}
    layout = {"l1_critique": {"layout": {"thinking_style": ["axis_memory"]}}}
    for base, moved, edited_node in (
        (capo, mutated, "capo_mutate"),
        (potter, _armed("potter", layout), "l1_critique"),
        (capo, _armed("capo", {}, reword), "capo_mutate"),
    ):
        hashes, rehashed = base.prompt_hashes(), moved.prompt_hashes()
        assert rehashed[edited_node] != hashes[edited_node], (
            f"{edited_node}: an override left the node hash unchanged — audits would pool the cycles"
        )
        assert {k: v for k, v in rehashed.items() if k != edited_node} == {
            k: v for k, v in hashes.items() if k != edited_node
        }, f"{edited_node}: an edit on one node moved other nodes' hashes"
    # A lever no render can apply is REFUSED at selection, as an unknown key is, never dropped to
    # run the floor under the arm's name; a padded name is one name, stripped once.
    for unusable in (
        {"l1_critique": {"layout": {"thinking_style": ["no_such_panel"]}}},
        {"l1_generate": {"output_schema_field_names": {"rationale": "not a name"}}},
        {"l1_generate": {"output_schema_field_names": {"rationale": "why", "evidence": "why"}}},
    ):
        with pytest.raises(PayloadInvalidError) as refused:
            _armed("potter", unusable)
        assert refused.value.code == "optimizer_overlay", (
            f"{unusable}: an unusable L4 mutation ran as the floor under its arm's name"
        )
    # An arm's model answers the inner node its edit names, and no other.
    answered = _armed("potter", {"l1_critique": {"model": "qwen/qwen3.7-flash"}})
    assert {n: answered.node_config(n).model for n in answered.llm_nodes} == {
        n: "qwen/qwen3.7-flash" if n == "l1_critique" else potter.node_config(n).model for n in answered.llm_nodes
    }, "an L4 arm's model on l1_critique answered another inner node"
    # A drafted prompt edit rides the overlay: the node runs it, its hash reads it, L4's still wins.
    assert runs(_armed("capo", {}, reword)) == "Reword Sort it.", "a drafted edit never ran"
    both = _armed("capo", _CAPO_MUTATED, reword)
    assert runs(both) == runs(mutated), "a draft edit beat L4's"
    assert both.prompt_hashes() == mutated.prompt_hashes(), (
        "one text under two declarations hashed apart: the hash reads a second door"
    )


def test_an_arm_no_render_can_apply_is_banked_as_its_cells_fault(offline: Router) -> None:
    # At the seat's door, before its walk: never dropped to run the floor under the arm's name.
    unusable = {"l1_critique": {"layout": {"thinking_style": ["no_such_panel"]}}}
    with pytest.raises(CellFaultError) as cell_fault:
        jumping_clock(inner_seat(workspace(default_identity("outer")), offline, "potter", unusable))
    assert cell_fault.value.kind == "optimizer_overlay", "the arm's fault banked no code of what refused it"


def test_the_inner_campaign_id_separates_candidates_and_cells(built_stores: Stores) -> None:
    capo = select_optimizer(bench_choice("capo"), fact_root())
    every = frozenset(Presumption)
    c1 = {"l1_generate": {"instruction": "widen the axes"}}
    c2 = {"l1_generate": {"instruction": "narrow the axes"}}
    k, j = Seat(kind="seat", id="k"), Seat(kind="seat", id="j", run_seed=1)
    potter = select_optimizer(bench_choice("potter"), fact_root())
    ids = {inner_campaign_id(_INNER, k, o, potter) for o in (c1, c2, {})}
    ids.add(inner_campaign_id(_INNER, k, _CAPO_MUTATED, capo))
    assert len(ids) == 4, (
        "two candidates differing only in one override field share a campaign — "
        "their measurements merge under one id with no error"
    )
    breaching = {"l1_critique": {"layout": {"thinking_style": ["no_such_panel"]}}}
    assert inner_campaign_id(_INNER, k, breaching, potter) != inner_campaign_id(_INNER, k, {}, potter), (
        "a refused layout arm continued the floor arm's inner campaign"
    )
    assert inner_campaign_id(_INNER, k, c1, potter) != inner_campaign_id(_INNER, j, c1, potter), (
        "two cells share one inner campaign, so one cell's banked rows read as another's"
    )
    rewalked = capo.manifest.model_copy(update={"initial_population_walks": "alone"})
    assert replace(capo, manifest=rewalked).treatment(every, built_stores.block_packs).digest != (
        capo.treatment(every, built_stores.block_packs).digest
    ), "a manifest walking its initial population apart ran under the treatment of one racing it"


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
        return LLMResponse(content="banked", model="m")

    async def twice() -> list[bool]:
        cache = LLMReuseCache(tmp_path, "optimizer_reuse")
        key = hash_call(one, provider="p")
        with scoped(ledger=CycleEventLog(tmp_path / "asked.jsonl")):
            answered = await asyncio.gather(
                *(cache.answer(key, send, node="checkin", kind="optimizer", provider="p", model="m") for _ in range(2))
            )
        return [a.replayed for a in answered]

    assert asyncio.run(twice()) == [False, True] and len(sends) == 1, (
        "two concurrent askers of one missed key each paid the provider"
    )


def test_the_unframed_ablation_renders_no_framing_resumed_or_not(built_stores: Stores) -> None:
    # The unframed ablation renders no framing where one is committed, resumed or not.
    write_yaml(built_stores.install_datasets_root / "gsm8k" / DEFINITION_FILE, {"pipeline": {}})
    built_stores.tenant_datasets.save_task_context("gsm8k", TaskDecomposition(domain="grade-school arithmetic"))
    gsm8k = read_dataset_definition(resolve_dataset(built_stores, "gsm8k"))
    framed = defaulted_config({"optimization": {"degradation_threshold": 0.05}})
    unframed = framed.model_copy(update={"task_framing": "off"})
    assert campaign_framing(built_stores, framed, gsm8k).domain == "grade-school arithmetic", (
        "the framed arm lost the framing committed for it"
    )
    assert not campaign_framing(built_stores, unframed, gsm8k), (
        "the ablation arm rendered the committed framing it declared off"
    )
    declared = effective_config(
        declare_run(unframed, dataset_hash="bank", connector="termnorm", bench_defaults_pin=bench_defaults_pin())
    )
    assert not campaign_framing(built_stores, declared, gsm8k), (
        "the campaign manifest lost the declaration, so a resume of the ablation runs framed"
    )


def test_a_task_text_on_the_unframed_ablation_pays_no_framing_and_writes_none(
    built_stores: Stores, declared_launch: _DeclaredLaunch
) -> None:
    # A check-in here bills and overwrites the dataset's committed framing for every later campaign.
    opened, rows_30, _, _, _ = declared_launch
    built_stores.tenant_datasets.save_task_context("decl", TaskDecomposition(domain="claims"))
    unframed = declaration_of(opened, _connector_config(task_framing="off"), Optimize())
    plan = resolve_cycle_plan(opened, effective_config(unframed.spec), Optimize(), rows_30)

    async def launched() -> str | None:
        async with framing_paid(plan.session, "Sort these claims.", adopting=None) as paid_on:
            return paid_on

    assert asyncio.run(launched()) is None, "a task text on the unframed ablation paid a check-in"
    assert committed_task_context(built_stores, opened.dataset) == TaskDecomposition(domain="claims"), (
        "a task text on the unframed ablation paid a check-in and overwrote the committed framing"
    )


def test_a_cell_is_keyed_by_what_its_session_loads_and_no_other_cells(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A cell is keyed by what its seat's session loads and no other cell's: adding an inner dataset
    # re-keys no banked cell, and an edit to a seat dataset's `task.md` re-keys every seat on it alone.
    launched_bank(built_stores, offline, samples(80, "TRUE", query="claim "))
    family = built_stores.install_datasets_root / LAUNCHED_DATASET.split("/")[0]
    other_dataset = f"{LAUNCHED_DATASET}-copy"
    shutil.copytree(built_stores.install_datasets_root / LAUNCHED_DATASET, family / "d234-copy")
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
    framed = built_stores.install_datasets_root / LAUNCHED_DATASET / FRAMING_FILE
    framed.write_text("Judge each claim by its weakest premise.\n", encoding="utf-8")
    edited, _ = keyed(grown)
    assert edited["seed-0"] != after["seed-0"] and edited["seed-1"] != after["seed-1"], (
        "an edit to a seat dataset's task.md re-keyed a seat on it nothing"
    )
    assert edited["other"] == after["other"], "one dataset's edit re-keyed another dataset's seat"
    tenant_copy = built_stores.tenant_datasets.dataset_dir("innerbench")
    write_yaml(tenant_copy / DEFINITION_FILE, {"pipeline": {"connector": "termnorm"}})
    inner_dir = build_stores(
        built_stores.identity,
        root=built_stores.root,
        projects_root=inner_trees_dir(built_stores.shared_root) / "cell",
        install_datasets_root=built_stores.install_datasets_root,
    )
    assert resolve_dataset(inner_dir, "innerbench").directory == tenant_copy, "the cell ran another tier"
