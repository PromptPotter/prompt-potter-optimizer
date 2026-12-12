"""The offline run on disk: a toolkit file keys its members (`scripts/offline_run.py::unrun`), a world
campaign's knob lays over the offline run's round (`scripts/offline_run.py::campaign_config`), the leg
store keeps what a run last built or read (`scripts/leg_store.py::Stored`), the default run asks
every entry a reader reads (`scripts/leg_store.py::planned`), and a straight run takes a worker that
ran nothing (`scripts/offline_run.py::Workers`); and the offline world's own fault
(`scripts/offline_world.py`): one in its policy raises past the call it answers."""

import ast
import json
import shutil
import sys
from pathlib import Path
from typing import Any, NoReturn

import leg_store
import pytest
from last_green import LastGreen
from leg_store import L4_E2E, EntriesAsked, Reach, Stored, planned, unbuilt
from offline_run import RAN_LINES, ROUND_CELLS, Workers, _unvouched, campaign_config, unreached, unrun
from offline_world import PolicyFault, Router

from edges.factories import spend_book
from promptpotter.application.optimizer_manifest import optimizer_names
from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING
from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.scoring import MeasuredCell, PipelineData
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.root import Root


def test_a_toolkit_file_a_member_imports_keys_that_members_built_in(tmp_path: Path) -> None:
    # A toolkit edit keyed by no built-in would reuse the origins banked before it.
    toolkit = "application/optimizers/rewrite.py"
    ran = {"application/optimizers/levi/members.py": [1]}
    (tmp_path / "levi").mkdir()
    (tmp_path / "levi" / f"{RAN_LINES}-1.json").write_text(json.dumps(ran), encoding="utf-8")
    keyed = unrun("levi", tmp_path)
    source = (PACKAGE_ROOT / toolkit).read_text(encoding="utf-8")
    assert keyed[toolkit] == _unvouched(ast.parse(source).body, set(), "", inside=False)


def test_a_cold_leg_ends_the_idle_worker_and_runs_in_one_that_ran_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A straight run served warm would key its optimizer on what the worker's earlier leg memoised.
    stub = "import sys\nfor _ in sys.stdin: print(0, flush=True)"
    monkeypatch.setattr(Workers, "argv", (sys.executable, "-I", "-c", stub))
    workers = Workers()
    assert workers.run([], tmp_path, tmp_path, cold=False) == 0
    [warm] = workers.started
    assert workers.run([], tmp_path, tmp_path, cold=True) == 0
    [cold] = workers.started
    assert cold is not warm and warm.returncode == 0 and cold.poll() is None
    workers.close()


def test_a_world_campaigns_knob_narrows_its_round_under_the_offline_runs_default() -> None:
    # `ROUND_CELLS` is laid first, so a fact's sampler-size knob is the round it walks.
    for knobs, size in ((None, ROUND_CELLS), ({"adaptive_queue": {"sp_budget_round": 4}}, 4)):
        config = campaign_config("potter", 1, bench_trigger="at_end", knobs=knobs)
        laid = config.optimization.nodes["adaptive_queue"].config
        assert laid["sp_budget_round"] == size, f"{knobs}: the round walks {laid}"


def test_an_entry_a_run_read_outlives_the_builds_after_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Evicted by build time, a tree's entry falls to another tree's builds between its build and its reader.
    monkeypatch.setattr(leg_store, "clone_cache", lambda: tmp_path)
    read, *others = [Stored("full", "potter", f"{n}" * 24) for n in range(4)]

    def filed(entry: Stored) -> None:
        entry.home.mkdir(parents=True)
        for old in entry.file([entry.owner], "a fact's entry"):
            shutil.rmtree(old)

    filed(read)
    filed(others[0])
    filed(others[1])
    assert unbuilt({"potter": read}) == []
    filed(others[2])
    assert [read.built(), *(e.built() for e in others)] == [True, False, True, True]


def test_the_default_run_asks_the_straight_and_walk_entries_the_walk_readers_read() -> None:
    # A reader naming an entry the gate's one pool did not build finds nothing, or a stale one.
    tree = LastGreen.of_tree()
    assert tree is not None
    names = optimizer_names(Root.from_env())
    reach = Reach(tuple(names), unreached(names))
    default = planned(tree, EntriesAsked(), reach)
    walk = planned(tree, EntriesAsked(optimizers=("potter",), straight=True, l4=L4_E2E), reach)
    assert walk.walk is not None and default.walk == walk.walk
    assert default.stands["potter"] == walk.asked["potter"]


async def test_a_fault_in_the_worlds_policy_raises_past_the_call_it_answers(offline: Router, tmp_path: Path) -> None:
    def stale(_body: dict[str, Any]) -> NoReturn:
        raise KeyError("a key the policy no longer finds")

    offline.llm.says = stale
    spec = JudgeSpec(
        name="answer_grounding", stages=[JudgeStage(role="grade", temperature=0.0, model="gpt-4o", provider="openai")]
    )
    cell = MeasuredCell(sample_key="k0", predicted="1891", pipeline=PipelineData(reasoning_trace="read the docs"))
    ledger = tmp_path / "ledger.jsonl"
    with scoped(ledger=CycleEventLog(ledger)), scoped(book=spend_book()), pytest.raises(PolicyFault) as raised:
        await ANSWER_GROUNDING.grade(spec, cell)
    assert isinstance(raised.value.__cause__, KeyError), "the policy's own fault, as it raised"
    filed = ledger.read_text(encoding="utf-8") if ledger.exists() else ""
    assert "KeyError" not in filed, "the harness's fault was filed as the call's answer"
