"""Fills the data root `PROMPTPOTTER_HOME` names with everything a host's folder holds, by v0.9.3's own doors."""

import asyncio
import importlib
import json
import os
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    GrantDelegationPayload,
    PostBulletinPayload,
    SetCouponPayload,
)
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.infrastructure.store.user_store import UserStore
from promptpotter.shared.identity import default_identity
from rehearsal.served import KEPT, ROOT, Browser, client, lay_sign_in

# The release's own, whose names this tree's need not hold.
offline_run: Any = importlib.import_module("offline_run")

FORM = {"persona": "You are careful.", "instruction": "Answer yes or no."}
OTHER = {"persona": "You are quick.", "instruction": "Say yes or no, nothing else."}
SHORT = {"rounds": 1, "usd": 0.05}


def csv(tag: str, rows: int = 400) -> bytes:
    lines = (f"{tag} item {i} asks a thing,{'yes' if i % 2 else 'no'}" for i in range(rows))
    return "\n".join(("query,truth", *lines, "")).encode()


def draft(who: Browser, slug: str) -> str:
    """An upload, checked in as far as a Start needs."""
    held = who.post("ingest-upload", files={"file": (f"{slug}.csv", csv(slug))}, data={"slug": slug})
    patch = {
        "raw_task_description": "Decide yes or no.",
        "fixed_answers": True,
        "column_query": "query",
        "column_ground_truth": "truth",
        "origin_prompts": {"llm_only": FORM},
        "config": {"dataset_split": {"bench": 12}, "sp_budget_origin": 8, "optimization": {"nodes": None}},
    }
    who.press("edit-draft-campaign", draft_id=held["draft_id"], patch=patch)
    return str(held["draft_id"])


def shared(**more: Any) -> dict[str, Any]:
    """What a comparison's roots share: no optimizer, which each root lays."""
    return {"sp_budget_origin": 8, "dataset_split": {"bench": 12}, "bench_trigger": "at_end", **more}


def lays(label: str, optimizer: str) -> dict[str, Any]:
    """A root on *optimizer*, scaled to a few hundred rows as the offline run scales it."""
    config = offline_run.campaign_config(optimizer, 1, bench_trigger="at_end")
    nodes = config.optimization.model_dump(mode="json", exclude_unset=True)["nodes"]
    return {"label": label, "patch": {"config_overrides": {"optimizer": optimizer, "nodes": nodes}}}


def started(who: Browser, press: Callable[[], Any]) -> list[str]:
    """The campaigns a press made, each run to its end."""
    before = set(who.campaigns())
    press()
    who.settle()
    return [address for address in who.campaigns() if address not in before]


def checked_in(who: Browser, slug: str) -> str:
    held = draft(who, slug)
    (made,) = started(who, lambda: who.press("start-checkin", draft_id=held, budget=SHORT))
    return made


def minted(who: Browser, dataset: str, **asked: Any) -> list[str]:
    asked = {"campaign_config": shared(), "budget": SHORT, **asked}
    return started(who, lambda: who.press("mint-campaign", dataset_name=dataset, **asked))


LONG = {"campaign_config": shared(), "budget": {"rounds": 200, "usd": 5}}


def launched(who: Browser, dataset: str) -> str:
    """The process of a long search *who* starts, in its middle."""
    job = who.press("mint-campaign", dataset_name=dataset, **LONG)["launches"][0]["job_id"]
    time.sleep(3)
    return subprocess.run(["pgrep", "-f", job], check=True, capture_output=True, text=True).stdout.split()[0]


def killed(who: Browser, dataset: str) -> None:
    subprocess.run(["kill", "-KILL", launched(who, dataset)], check=True)
    who.settle()


def power_cut(who: Browser, dataset: str) -> None:
    """Two runs and the start that waits behind them, this app and both their processes gone at once."""
    running = [launched(who, dataset) for _ in range(2)]
    who.press("mint-campaign", dataset_name=dataset, **LONG)
    assert len(who.read("/machine-status")["queue"]) == 1, "no start waits in line"
    print("filled", flush=True)
    os.execvp("kill", ["kill", "-KILL", *running])


def l4(scratch: Path) -> None:
    """The terminal's own account, before any sign-in claims it: one outer run and its inner ones."""
    scratch.mkdir(parents=True, exist_ok=True)
    asyncio.run(offline_run.run_l4(scratch, offline_run.L4_PIN, rows=40))


def verified(browser: Browser, campaign: str) -> None:
    """A verify of the first candidate of *campaign*'s first round, its held-out pass made at its end."""
    cycle = browser.campaigns()[campaign]["facts"]["live_cycle"]
    scored = browser.read(f"/cycles/{cycle}/rounds/1")["candidates"][0]
    browser.press("verify-candidate", address=cycle, candidate_id=scored["reading"]["arm"]["key"], samples=5)
    browser.settle()


def ada(browser: Browser) -> None:
    """The free tier: a lone start, graded held-out by hand, and two starts compared."""
    browser.accept()
    browser.press("held-out", campaign_id=checked_in(browser, "ada-rows"))
    browser.settle()
    quick = {"label": "quick", "patch": {"origin_prompts": {"llm_only": {"fields": OTHER}}}}
    verified(browser, minted(browser, "ada-rows", roots=[{"label": "careful"}, quick])[0])


def ben(browser: Browser) -> None:
    """A grant, and a key of their own, set, replaced and deleted; all five optimizers; a cap, a pause, a fork, a
    rewind; an open draft."""
    browser.accept()
    browser.press("set-api-key", provider="openrouter", secret="sk-or-v1-" + "a" * 48)
    browser.press("set-api-key", provider="openrouter", secret="sk-or-v1-" + "b" * 48)
    browser.press("set-api-key", provider="groq", secret="gsk_" + "c" * 48)
    browser.press("remove-api-key", provider="groq")
    checked_in(browser, "ben-rows")
    two = minted(browser, "ben-rows", roots=[lays("by-potter", "potter"), lays("by-gepa", "gepa")])
    verified(browser, two[0])
    for name in ("capo", "capo-pobb", "levi"):
        minted(browser, "ben-rows", roots=[lays(name, name)])
    minted(browser, "ben-rows", roots=[lays("capped", "gepa")], budget={"rounds": 40, "usd": 0.001})
    (paused,) = minted(browser, "ben-rows", budget={"rounds": 3, "usd": 0.05}, step_rounds=1)
    cycle = browser.campaigns()[paused]["facts"]["live_cycle"]
    browser.press("fork-cycle", address=cycle, round=1, keep_rounds=True, budget={"rounds": 2}, reason="rewound")
    browser.settle()
    browser.press("fork-cycle", address=cycle, round=0, budget={"rounds": 1}, reason="forked")
    browser.settle()
    draft(browser, "ben-open")


def at_terminal(host: Browser, payload: CommandPayload) -> None:
    """What only whoever runs the box may press, at the terminal's own door."""
    stores = build_stores(default_identity(tenant_id=host.user_id), root=ROOT)
    asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.TERMINAL)))
    print(f"terminal: {type(payload).__name__}", flush=True)


def main() -> None:
    if sys.argv[1:]:
        l4(Path(sys.argv[1]))
        return
    lay_sign_in()
    with client():
        host = Browser("host")
        host.accept()
        free, own, gone, helper = (Browser(who) for who in ("ada", "ben", "gone", "dee"))
        at_terminal(host, SetCouponPayload(user_id=own.user_id, budget=Budget(usd=0.5, tokens=9_000_000)))
        at_terminal(host, PostBulletinPayload(text="Maintenance on Sunday.", pops_up=True))
        # One after the other: a comparison is refused where another account's runs hold the slots.
        ada(free)
        ben(own)
        at_terminal(host, GrantDelegationPayload(user_id=helper.user_id, capabilities="run,create"))
        gone.accept()
        checked_in(gone, "gone-rows")
        gone.press("delete-account", user_id=gone.user_id)
        checked_in(host, "host-rows")
        checked_in(host, "host-cold")
        host.press("compact-archive", mode="compact", dataset="host-cold", apply=True)
        host.press("compact-archive", mode="reclaim", dataset="host-rows", apply=True)
        killed(host, "host-rows")
        token = own.press("mint-api-token", name="notebook", scopes=["run"])
        users = UserStore(ROOT.projects_root / free.user_id)
        held = users.load()
        assert held is not None, "ada has no account file"
        users.save(held.model_copy(update={"max_campaigns_per_day": 7}))
        # What each account holds outside the folder: its open browser, and a token's text, served once.
        held_outside = {who.who: {"cookies": dict(who.http.cookies)} for who in (host, free, own)}
        held_outside["ben"]["token"] = token
        KEPT.write_text(json.dumps(held_outside), encoding="utf-8")
        power_cut(free, "ada-rows")


if __name__ == "__main__":
    main()
