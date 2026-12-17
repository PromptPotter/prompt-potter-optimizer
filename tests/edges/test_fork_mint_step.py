"""The r05 landing step: a fork's mint files its ask and what its cut read
(`promptpotter/application/maintenance/steps.py::_fork_asks_are_starts`)."""

import json
import shutil
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from world import Shared, World, shared_run

from promptpotter.application.jobs.launcher.admission import campaign_share
from promptpotter.application.maintenance.migration import StepRefusedError, StepTree, steps_from, translated
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.config.paths import BOX_LOG_FILE, jobs_dir
from promptpotter.domain.arms import Proposed
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import LaidSpan
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.pipeline_params import PipelineParams, lay_nodes
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.domain.records.workspace import TombstoneRecord
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.stores import Stores

# Walked over a home the world ran, its mints rewritten as the key the step leaves filed them.

_R05 = steps_from("3a8fc9644951b8a3", "03f23c97cd1c9e0c", STEPS)
_R05_DRAWN = {
    "llm_only": [
        {"key": "reasoning_effort", "open": True, "allowed": ["low"]},
        *({"key": k, "open": False, "allowed": []} for k in ("temperature", "max_tokens")),
    ]
}


class _R05Forked(NamedTuple):
    hops: dict[str, CycleHop]


def _r05_laid(stores: Stores, hop: CycleHop) -> dict[str, Any]:
    laid = cycle_config(stores, CampaignCycle(stores.campaigns.campaign(hop.campaign_id), hop.cycle_id))
    return {"config": laid.config.model_dump(mode="json"), "start_overlay": laid.start_overlay}


def _json_lines(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line.strip()]


def _rewrite_lines(path: Path, lines: list[dict[str, Any]]) -> None:
    path.write_text("".join(f"{json.dumps(line)}\n" for line in lines), encoding="utf-8")


def _as_r05_found_it(stores: Stores, hop: CycleHop, span: LaidSpan) -> None:
    """*hop*'s mint as the key the step leaves filed it: the start its converters resolved (the candidate's prompts
    under the sent ones, its documents under the clears, the values typed, the remainder on the budget), no `cut`.
    Only for what the leaving code's own home (`_LEAVING`) cannot carry: a live job on a fork the step wipes."""
    lines = _json_lines(ledger := stores.campaigns.ledger(hop))
    minted = next(line for line in lines if line["record_type"] == "cycle_minted")
    cut = minted.pop("cut")
    if (start := span.start) is not None:
        candidate = span.candidate
        overrides = start.config_overrides.model_dump(mode="json", exclude_none=True) | {"scoring": None}
        if cut is not None and cut["rounds"] is not None:
            overrides["budget"]["rounds"] = cut["rounds"]
        minted["start"] = {
            "origin_prompts": {n: p.model_dump(mode="json") for n, p in span.origin_prompts.items()},
            "origin_params": None
            if candidate is None or isinstance(candidate, Proposed)
            else lay_nodes(PipelineParams.model_validate(candidate.resolved_params).laid_nodes, start.cleared),
            "pipeline_overlay": {n: c.model_dump(mode="json", exclude_unset=True) for n, c in span.typed.items()},
            "optimizer_narrowing": {},
            "config_overrides": overrides,
            "origin_source": "fork_start" if minted["fork"] else "campaign_origin",
        }
    _rewrite_lines(ledger, lines)


@pytest.fixture(scope="module")
def forked(tmp_path_factory: pytest.TempPathFactory, line: Shared) -> Shared:
    # `line` forked once per class the step tells apart, then every mint rewritten into the shape the step leaves.
    # Run once for the module (~2.5 s on `line`'s: the forks walk no round past the one they keep), ~30 ms a fact.
    async def act(world: World) -> _R05Forked:
        (root, _), stores = line.made, world.stores
        key, none = str(stores.campaigns.standing_rounds(root, moment=None).crowns[1]), Budget(rounds=0)
        drawn = CycleStart.model_validate({"node_narrowing": _R05_DRAWN})
        hops = {"root": root}
        hops["pick"] = (await world.fork(root, 1, candidate_id=key, budget=none)).hop
        valued = CycleStart(pipeline_overlay={"llm_only": {"temperature": "0.3"}})
        hops["valued"] = (await world.fork(root, 1, candidate_id=key, start=valued, budget=none)).hop
        hops["drawn"] = (await world.fork(root, 1, candidate_id=key, start=drawn, budget=none)).hop
        hops["on_drawn"] = (await world.fork(hops["drawn"], 0, budget=none)).hop
        cleared = CycleStart(pipeline_overlay={"llm_only": {"temperature": None}})
        hops["cleared"] = (await world.fork(root, 1, start=cleared, budget=none)).hop
        hops["took"] = (await world.fork(root, 2, keep_rounds=True, start=drawn, budget=none)).hop
        hops["rewind"] = (await world.fork(root, 2, keep_rounds=True, budget=none)).hop
        # Each span read before any mint is rewritten: a fork's is laid over its parent's.
        spans = [(hop, stores.campaigns.read_laid_spans(hop)[-1]) for hop in hops.values()]
        for hop, span in spans:
            _as_r05_found_it(stores, hop, span)
        return _R05Forked(hops)

    return shared_run(tmp_path_factory, act, on=line)


def _r05_walked(stores: Stores) -> str:
    return "\n".join(said for _step, said in translated(StepTree(stores.root.home), _R05))


def _home_files(home: Path) -> dict[Path, bytes]:
    return {p: p.read_bytes() for p in sorted(home.rglob("*")) if p.is_file() and not p.name.endswith(".lock")}


def _r05_unfiled(stores: Stores, hop: CycleHop) -> None:
    """*hop*'s fork as one cut beside a door: no box line lands on it, so no command names its ask."""
    box = jobs_dir(stores.root.projects_root) / BOX_LOG_FILE
    _rewrite_lines(box, [line for line in _json_lines(box) if (line.get("hop") or {}).get("cycle_id") != hop.cycle_id])


def _refuses(stores: Stores, spoil: Any, names: str) -> StepRefusedError:
    """The step over *stores* once *spoil* edited it: refused with *names* said, and not a byte written."""
    spoil(stores)
    before = _home_files(stores.root.home)
    with pytest.raises(StepRefusedError, match=names) as refused:
        _r05_walked(stores)
    assert _home_files(stores.root.home) == before, f"a step refusing over {names!r} wrote"
    return refused.value


def test_the_step_refuses_a_job_live_on_a_fork_it_wipes(world: World, forked: Shared) -> None:
    hops = forked.made.hops

    def live(stores: Stores) -> None:
        box = jobs_dir(stores.root.projects_root) / BOX_LOG_FILE
        (job,) = {
            ln["job_id"] for ln in _json_lines(box) if (ln.get("hop") or {}).get("cycle_id") == hops["drawn"].cycle_id
        }
        _rewrite_lines(box, [ln for ln in _json_lines(box) if not (ln["job_id"] == job and ln["event"] == "ended")])

    _refuses(world.adopt(forked).stores, live, "pause or stop it, then land")


# The leaving code's own lines: a home its sha (`afb85e8d7`, under landing key `437e5045d3700d5a`) ran offline. Off a two-round potter campaign, through its
# `fork-cycle` door: a pick, a value set over it, a prompt edit, a value set on the pick's own fork, a rewind, then a
# drawn and a cleared fork the step wipes; and a second campaign deleted, so the workspace ledger holds its tombstone.
# Kept as each ledger, the box log, the command log, the manifest, the money book, that ledger and the pointer held them.
_LEAVING = Path(__file__).parent / "step_homes" / "437e5045d3700d5a"
# Its forks, in the order their `fork-cycle` commands were filed.
_LEAVING_KEPT = ("pick", "valued", "prompt", "on_pick", "rewind")
_LEAVING_WIPED = ("drawn", "cleared")


@pytest.fixture(scope="module")
def leaving(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    # `_LEAVING` under a home, each fork by its name: ~0.1 s once, ~30 ms a fact.
    async def act(world: World) -> dict[str, CycleHop]:
        stores = world.stores
        shutil.copytree(_LEAVING, stores.root.home, dirs_exist_ok=True)
        # Its box log as today's fold reads it; the facts walk R05 themselves.
        list(translated(StepTree(stores.root.home), steps_from("03f23c97cd1c9e0c", landing_key(), STEPS)))
        cut = {job.command.command_id: job.hop for job in read_box(stores.jobs_dir).jobs.values() if job.command}
        log = stores.campaigns.workspace / ".workspace" / "commands.jsonl"
        filed = [line["command_id"] for line in _json_lines(log) if line.get("kind") == "fork-cycle"]
        hops = {name: cut[command] for name, command in zip(_LEAVING_KEPT + _LEAVING_WIPED, filed, strict=True)}
        assert all(hops.values()), "a fork of the fixture cut no cycle"
        pick = hops["pick"]
        assert pick is not None
        root = pick.model_copy(update={"cycle_id": pick.cycle_id.split("_fork_")[0]})
        return {"root": root} | {name: hop for name, hop in hops.items() if hop is not None}

    return shared_run(tmp_path_factory, act)


def _as_it_ran(filed: dict[str, dict[str, Any]], cycle_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """The narrowing and node config the leaving code laid a cycle off its chain's lines, a child's start over its
    parent's (no fork here narrows a node its parent narrowed, so a node's rows stand whole). `afb85e8d7`'s own
    `cycle_config` read the same off this home, every cycle."""
    old = filed[cycle_id]
    narrowed, ran = _as_it_ran(filed, Path(old["parent"]).name) if old["parent"] else ({}, {})
    start = old["start"] or {}
    laid = lay_nodes(ran, start.get("origin_params") or {}, start.get("pipeline_overlay") or {})
    return narrowed | (start.get("optimizer_narrowing") or {}), json.loads(json.dumps(laid))


def _bills(stores: Stores, hop: CycleHop) -> Any:
    return stores.charges.money().filings_under(stores.charges.held_on(stores.campaigns.ledger(hop)))


def test_forks_the_leaving_code_minted_mint_as_todays_door_mints_their_ask_and_lay_as_they_ran(
    world: World, leaving: Shared
) -> None:
    stores, hops = world.adopt(leaving).stores, leaving.made
    asked = {job.hop: job.command for job in read_box(stores.jobs_dir).jobs.values() if job.hop is not None}
    filed = {hop.cycle_id: _json_lines(stores.campaigns.ledger(hop))[0] for hop in hops.values()}
    assert filed[hops["pick"].cycle_id]["start"]["optimizer_narrowing"], "vacuous: `on_pick`'s parent narrowed nothing"
    # What the walk leaves as it found it: the money book, each wiped fork's bills, its campaign's metered spend.
    events = CycleEventLog.workspace_path(stores.campaigns.workspace)
    banked, book = _json_lines(events), stores.charges.path.read_bytes()
    bills = {name: _bills(stores, hops[name]) for name in _LEAVING_WIPED}
    share = campaign_share(stores, stores.campaigns.campaign(hops["root"].campaign_id), ())
    spent = share.spent(stores.charges.money())
    _r05_walked(stores)
    for name in _LEAVING_KEPT:
        hop, old = hops[name], filed[hops[name].cycle_id]
        command = asked[hop]
        assert command is not None
        filing = stores.commands.book().filing(command.command_id)
        payload = filing.payload if filing is not None else None
        minted = stores.campaigns.read(hop, CYCLE_FACTS, moment=None).minted
        assert isinstance(payload, ForkCyclePayload) and minted is not None
        named = RoundArm(round=payload.round, arm=ArmKey(payload.candidate_id)) if payload.candidate_id else None
        rounds = old["start"]["config_overrides"]["budget"].get("rounds")
        assert minted.start == payload.start, f"{name}: its start is not its ask"
        assert minted.cut == CutRead(candidate=named, rows={}, rounds=rounds), f"{name}: another cut read"
        laid = cycle_config(stores, CampaignCycle(stores.campaigns.campaign(hop.campaign_id), hop.cycle_id))
        narrowing = {n: v.model_dump(mode="json") for n, v in laid.config.optimizer_narrowing.items()}
        # `on_pick`'s parent narrowed: what it permits is read as of the cut (`LaidSpan._permitted`), pinned here.
        assert (narrowing, laid.start_overlay) == _as_it_ran(filed, hop.cycle_id), f"{name}: laid apart from its run"
    assert stores.charges.path.read_bytes() == book, "the wipe moved a line of the money book"
    assert {name: _bills(stores, hops[name]) for name in _LEAVING_WIPED} == bills, "the wipe moved a wiped fork's bills"
    assert share.spent(stores.charges.money()) == spent, "a wipe moved what its campaign's ceiling meters"
    tombs = [TombstoneRecord.model_validate(line) for line in _json_lines(events)][len(banked) :]
    assert sorted(t.cycle_id for t in tombs) == sorted(hops[n].cycle_id for n in _LEAVING_WIPED), (
        "not one tombstone per wiped fork"
    )
    # A rewind no command filed is translated from its line, and lays as the filed one.
    rewound = _r05_laid(stores, hops["rewind"])
    unfiled = world.adopt(leaving).stores
    _r05_unfiled(unfiled, hops["rewind"])
    assert "1 operator fork mint(s) translated, ask read from its line" in _r05_walked(unfiled)
    assert _r05_laid(unfiled, hops["rewind"]) == rewound, "a rewind read off its line lays apart"
