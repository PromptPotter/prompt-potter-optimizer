"""The r05 landing step: a fork's mint files its ask and what its cut read
(`promptpotter/application/maintenance/steps.py::_fork_asks_are_starts`)."""

import json
import re
import shutil
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from world import Shared, World, shared_run

from promptpotter.application.embedded_run import run_campaign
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
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.account_trail import RUN_STOPPED, workspace_lines
from promptpotter.infrastructure.store.session_pointer import read_active_pointer
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import PotterError

# Walked over a home the world ran, its mints rewritten as the key the step leaves filed them.

_R05 = steps_from("3a8fc9644951b8a3", "03f23c97cd1c9e0c", STEPS)
_R05_DRAWN = {
    "llm_only": [
        {"key": "reasoning_effort", "open": True, "allowed": ["low"]},
        *({"key": k, "open": False, "allowed": []} for k in ("temperature", "max_tokens")),
    ]
}
# Each fork's name, and whether the step keeps it.
_R05_KEPT = ("root", "pick", "valued", "rewind")
_R05_WIPED = ("drawn", "on_drawn", "cleared", "took")


class _R05Forked(NamedTuple):
    hops: dict[str, CycleHop]
    # Each kept cycle's laid config as the world ran it, before its mint was rewritten.
    ran: dict[str, dict[str, Any]]
    # A ceiling the wiped forks' bills alone used up (`_ceiling_between`), and a launch's refusal on today's mints.
    ceiling: Budget
    refused: str


def _ceiling_between(stores: Stores, hops: dict[str, CycleHop]) -> Budget:
    """A token ceiling between the kept cycles' bills and the campaign's total."""
    money = stores.charges.money()
    share = campaign_share(stores, stores.campaigns.campaign(hops["root"].campaign_id), ())
    held = (stores.charges.held_on(stores.campaigns.ledger(hops[name])) for name in _R05_WIPED)
    billed = sum(money.filings_under(on).metered[share.meter].tokens or 0 for on in held)
    assert billed > 1, "vacuous: the wiped forks billed no tokens"
    return Budget(tokens=(share.spent(money).tokens or 0) - billed // 2)


async def _launch_refused(stores: Stores, hop: CycleHop, ceiling: Budget) -> str:
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held") as refused:
        await run_campaign(hop, stores=stores, readout_sink=lambda _: None, budget=ceiling, mode=RunMode())
    return str(refused.value)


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
    Only for what the leaving code's own home (`_LEAVING`) cannot carry: a fork on top of a wiped one (`on_drawn`), a
    wiped rewind's take and the kept one after it (`took`, `rewind`; the P/F/G home), a live job, the ceiling."""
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
    # Run once for the module (~3 s on `line`'s), ~30 ms a fact.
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
        two = Budget(rounds=2)
        hops["took"] = (await world.fork(root, 2, keep_rounds=True, start=drawn, budget=two)).hop
        hops["rewind"] = (await world.fork(root, 2, keep_rounds=True, budget=two)).hop
        ran = {name: _r05_laid(stores, hops[name]) for name in _R05_KEPT}
        ceiling = _ceiling_between(stores, hops)
        refused = await _launch_refused(stores, hops["pick"], ceiling)
        # Each span read before any mint is rewritten: a fork's is laid over its parent's.
        spans = [(hop, stores.campaigns.read_laid_spans(hop)[-1]) for hop in hops.values()]
        for hop, span in spans:
            _as_r05_found_it(stores, hop, span)
        return _R05Forked(hops, ran, ceiling, refused)

    return shared_run(tmp_path_factory, act, on=line)


def _r05_walked(stores: Stores) -> str:
    return "\n".join(said for _step, said in translated(StepTree(stores.root.home), _R05))


def _home_files(home: Path) -> dict[Path, bytes]:
    return {p: p.read_bytes() for p in sorted(home.rglob("*")) if p.is_file() and not p.name.endswith(".lock")}


async def test_the_step_keeps_each_fork_it_can_rebuild_laid_as_it_ran_and_wipes_the_three_classes_with_what_stands_on_them(
    world: World, forked: Shared
) -> None:
    adopted, (hops, ran, *_) = world.adopt(forked), forked.made
    stores, home, campaigns = adopted.stores, adopted.stores.root.home, adopted.stores.campaigns
    # An inner campaign the wiped `drawn` fork owns, paused at its origin: a stop the trail names, bills on the book.
    inner = (await adopted.campaign(rows=24, step_rounds=0, cell_usd=0.001, inside=hops["drawn"])).hop
    held = stores.charges.held_on(inner_tree(stores, (hops["drawn"],)).campaigns.ledger(inner))
    bills = stores.charges.money().filings_under(held)
    assert bills.metered, "vacuous: the inner campaign billed nothing"
    kept_bytes = {
        p: raw for p, raw in _home_files(home).items() if "measurements" in p.parts or p.name.endswith("book.jsonl")
    }
    commands = {p: raw for p, raw in _home_files(home).items() if p.name in ("commands.jsonl", BOX_LOG_FILE)}
    said = _r05_walked(stores)
    for name in _R05_WIPED:
        assert not campaigns.cycle_dir(hops[name]).exists(), f"{name} stands after the step: {said}"
        assert f"cycle {hops[name].cycle_id}" in said, f"the step's line names no wipe of {name}"
    assert not (home / ".inner").exists() or not any((home / ".inner").iterdir()), "a wiped cycle's inner tree stands"
    assert {name: _r05_laid(stores, hops[name]) for name in _R05_KEPT} == ran, (
        "a kept fork lays to another config than it ran"
    )
    banked = [
        TombstoneRecord.model_validate(line) for line in _json_lines(CycleEventLog.workspace_path(campaigns.workspace))
    ]
    tombs = sorted(tomb.cycle_id for tomb in banked if not tomb.inside)
    assert tombs == sorted(hops[name].cycle_id for name in _R05_WIPED), "not one tombstone per wiped cycle"
    stopped = [
        line for line in workspace_lines(stores) if line.what == RUN_STOPPED and inner.campaign_id in line.subject
    ]
    assert stopped, "the trail lost the stop of an inner campaign the wiped fork owned"
    assert stores.charges.money().filings_under(held) == bills, "the wipe moved the inner campaign's bills"
    # The superseding wiped rewind's take is off its parent; the plain rewind cut after it still cuts the same record.
    index = campaigns.load(hops["root"], moment=None)
    assert index is not None and campaigns.live_cycle(hops["root"]) == hops["rewind"], (
        "the parent's line lost its rewind"
    )
    facts = _json_lines(campaigns.ledger(hops["root"]))
    taken = [line["successor_cycle_id"] for line in facts if line["record_type"] == "cycle_superseded"]
    assert taken == [hops["rewind"].cycle_id], f"the parent names {taken} as its takes"
    cut = _json_lines(campaigns.ledger(hops["rewind"]))[0]["forked_at_offset"]
    assert facts[cut]["record_type"] == "arm_act", "the kept rewind's cut was not re-pointed past the dropped take"
    assert read_active_pointer(campaigns.workspace) == hops["rewind"], "the pointer left its surviving cycle"
    now = _home_files(home)
    assert all(now[p] == raw for p, raw in (kept_bytes | commands).items()), (
        "the step moved an archive cell, a book line, the box log or the command log"
    )


def test_the_pointer_on_a_wiped_fork_moves_to_its_nearest_surviving_ancestor(world: World, forked: Shared) -> None:
    stores, hops = world.adopt(forked).stores, forked.made.hops
    pointer = stores.campaigns.workspace / ".workspace" / "active_session.json"
    pointer.write_text(hops["on_drawn"].model_dump_json(), encoding="utf-8")
    _r05_walked(stores)
    assert read_active_pointer(stores.campaigns.workspace) == hops["root"], "the pointer names a wiped cycle"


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


@pytest.fixture(scope="module")
def taken_twice(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    # Two campaigns paused after their origins: the first taken by a rewind the step wipes, then by a plain one; the
    # second by the plain one alone, as the door leaves a parent. Run once for the module (~1.5 s), ~30 ms a fact.
    async def act(world: World) -> tuple[dict[str, CycleHop], dict[str, CycleHop]]:
        drawn, one = CycleStart.model_validate({"node_narrowing": _R05_DRAWN}), Budget(rounds=1)
        both = {"P": (await world.campaign(rounds=2, rows=24, step_rounds=0)).hop}
        both["F"] = (await world.fork(both["P"], 1, keep_rounds=True, start=drawn, budget=one)).hop
        both["G"] = (await world.fork(both["P"], 1, keep_rounds=True, budget=one)).hop
        alone = {"P": (await world.campaign(rounds=2, rows=24, step_rounds=0)).hop}
        alone["G"] = (await world.fork(alone["P"], 1, keep_rounds=True, budget=one)).hop
        spans = [(hop, world.stores.campaigns.read_laid_spans(hop)[-1]) for hop in both.values()]
        for hop, span in spans:
            _as_r05_found_it(world.stores, hop, span)
        return both, alone

    return shared_run(tmp_path_factory, act)


def _parent_read(stores: Stores, hops: dict[str, CycleHop]) -> str:
    """The parent's facts and index as one text, its take's id and its own named apart from the ids and the times."""
    campaigns, parent = stores.campaigns, hops["P"]
    facts = campaigns.read(parent, CYCLE_FACTS, moment=None)._replace(minted=None, updated_at="", ended_at="")
    index = campaigns.load(parent, moment=None)
    text = json.dumps([repr(facts), None if index is None else index.model_dump(mode="json")], sort_keys=True)
    for name, hop in sorted(hops.items(), key=lambda held: -len(held[1].cycle_id)):
        text = text.replace(hop.cycle_id, name).replace(hop.campaign_id, "C")
    return re.sub(r"\d{4}-\d\d-\d\dT[\d:.+Z-]+|_s\": [\d.]+", "T", text)


def test_a_wiped_rewind_leaves_its_parent_ended_as_the_kept_take_after_it_found_it(
    world: World, taken_twice: Shared
) -> None:
    stores, (both, alone) = world.adopt(taken_twice).stores, taken_twice.made
    assert f"cycle {both['F'].cycle_id}" in _r05_walked(stores), "the drawn rewind was not wiped"
    assert _parent_read(stores, both) == _parent_read(stores, alone), "the parent reads otherwise than the door left it"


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


def test_the_leaving_codes_drawn_and_cleared_forks_go_each_with_its_tombstone_its_bills_and_the_pointer_kept(
    world: World, leaving: Shared
) -> None:
    stores, hops = world.adopt(leaving).stores, leaving.made
    events = CycleEventLog.workspace_path(stores.campaigns.workspace)
    banked = _json_lines(events)
    book = stores.charges.path.read_bytes()
    bills = {name: _bills(stores, hops[name]) for name in _LEAVING_WIPED}
    said = _r05_walked(stores)
    for name in _LEAVING_WIPED:
        assert not stores.campaigns.cycle_dir(hops[name]).exists(), f"{name} stands after the step"
        assert f"cycle {hops[name].cycle_id}" in said, f"the step's line names no wipe of {name}"
        assert _bills(stores, hops[name]) == bills[name], f"the wipe moved {name}'s bills"
    assert sum(f"cycle {hop.cycle_id}:" in said for hop in hops.values()) == len(_LEAVING_WIPED), said
    assert stores.charges.path.read_bytes() == book, "the wipe moved a line of the money book"
    assert _json_lines(events)[: len(banked)] == banked, "the wipe moved the deleted campaign's tombstone"
    tombs = [TombstoneRecord.model_validate(line) for line in _json_lines(events)][len(banked) :]
    assert sorted(t.cycle_id for t in tombs) == sorted(hops[n].cycle_id for n in _LEAVING_WIPED), "a tombstone lost"
    assert read_active_pointer(stores.campaigns.workspace) == hops["root"], "the pointer names no kept cycle"
    assert all(stores.campaigns.cycle_dir(hops[name]).exists() for name in _LEAVING_KEPT), "a kept fork went"


def test_a_rewind_no_command_filed_is_translated_from_its_line_and_a_pick_with_none_refuses_named(
    world: World, leaving: Shared
) -> None:
    hops, filed, unfiled = leaving.made, world.adopt(leaving).stores, world.adopt(leaving).stores
    _r05_unfiled(unfiled, hops["rewind"])
    assert "1 operator fork mint(s) translated, ask read from its line" in _r05_walked(unfiled)
    _r05_walked(filed)
    assert _r05_laid(unfiled, hops["rewind"]) == _r05_laid(filed, hops["rewind"]), (
        "a rewind read off its line lays apart"
    )
    said = str(
        _refuses(world.adopt(leaving).stores, lambda stores: _r05_unfiled(stores, hops["pick"]), "delete-campaign")
    )
    assert hops["pick"].cycle_id in said and hops["pick"].campaign_id in said, said


def test_the_step_refuses_a_rebase_holding_a_patch_a_filing_that_does_not_lay_and_a_stop_it_cannot_read(
    world: World, leaving: Shared
) -> None:
    hops = leaving.made

    def mint(name: str, edit: Any) -> Any:
        def spoil(stores: Stores) -> None:
            lines = _json_lines(ledger := stores.campaigns.ledger(hops[name]))
            edit(lines)
            _rewrite_lines(ledger, lines)

        return spoil

    def rebased(lines: list[dict[str, Any]]) -> None:
        lines[0]["fork"]["trigger"] = "operator_rebase"
        lines[0]["start"]["pipeline_overlay"] = {"llm_only": {"temperature": 0.3}}

    def unknown_stop(lines: list[dict[str, Any]]) -> None:
        stops = [line for line in lines if line["record_type"] == "run_phase" and line["state"].get("stop_reason")]
        assert stops, "vacuous: the wiped fork filed no stop"
        for line in stops:
            line["state"]["stop_reason"] = "no_such_reason"

    _refuses(world.adopt(leaving).stores, mint("rewind", rebased), "delete-campaign")
    _refuses(
        world.adopt(leaving).stores,
        mint("pick", lambda lines: lines[0]["start"]["origin_prompts"].clear()),
        "does not lay to the `origin_prompts`",
    )
    # Wiped in ledger order: the later one's stop is read once the earlier one's wipe is built, none written.
    last = max(_LEAVING_WIPED, key=lambda name: hops[name].cycle_id)
    _refuses(world.adopt(leaving).stores, mint(last, unknown_stop), "no_such_reason")


def test_the_step_lands_past_box_lines_naming_no_job_leaving_them_as_they_were(world: World, leaving: Shared) -> None:
    stores, hops = world.adopt(leaving).stores, leaving.made
    box = jobs_dir(stores.root.projects_root) / BOX_LOG_FILE
    jobless = '{"event":"step_passed","step":"reaper","faults":[]}\n'
    box.write_text(box.read_text("utf-8") + jobless, encoding="utf-8")
    assert f"cycle {hops['drawn'].cycle_id}" in _r05_walked(stores), "a home with a wiped fork did not land"
    assert box.read_text("utf-8").endswith(jobless), "the step moved a box line naming no job"


async def test_a_mint_lacking_a_key_the_step_reads_refuses_naming_its_own_ledger(world: World, leaving: Shared) -> None:
    adopted, hops = world.adopt(leaving), leaving.made
    await adopted.minted()
    lines = _json_lines(ledger := adopted.stores.campaigns.ledger(hops["pick"]))
    del lines[0]["fork"]["trigger"]
    _rewrite_lines(ledger, lines)
    with pytest.raises(StepRefusedError) as refused:
        _r05_walked(adopted.stores)
    assert refused.value.path == ledger, f"a malformed mint refused naming {refused.value.path}"


async def test_a_campaign_whose_root_was_cut_from_a_wiped_fork_refuses_and_writes_nothing(
    world: World, leaving: Shared
) -> None:
    adopted, hops = world.adopt(leaving), leaving.made
    downstream = await adopted.minted()

    def on_drawn(stores: Stores) -> None:
        lines = _json_lines(ledger := stores.campaigns.ledger(downstream))
        # Its root's parent, as a mint files it (relative to its own cycle): the wiped fork, in the first campaign.
        lines[0]["parent"] = f"../../../{hops['drawn'].campaign_id}/cycles/{hops['drawn'].cycle_id}"
        _rewrite_lines(ledger, lines)

    said = str(_refuses(adopted.stores, on_drawn, "delete-campaign"))
    assert downstream.campaign_id in said and hops["drawn"].cycle_id in said, said


async def test_a_wiped_forks_bills_still_count_against_its_campaigns_ceiling(world: World, forked: Shared) -> None:
    # The fixture's launch was refused on today's mints, a ceiling only the wiped forks' bills used up.
    stores, hops = world.adopt(forked).stores, forked.made.hops
    share = campaign_share(stores, stores.campaigns.campaign(hops["root"].campaign_id), ())
    before = share.spent(stores.charges.money())
    _r05_walked(stores)
    assert not stores.campaigns.cycle_dir(hops["took"]).exists(), "vacuous: the rewind was not wiped"
    assert share.spent(stores.charges.money()) == before, "a wipe moved what its campaign's ceiling meters"
    refused = await _launch_refused(stores, hops["pick"], forked.made.ceiling)
    assert refused == forked.made.refused, "a launch the wiped forks' bills refused before the step reads otherwise"
