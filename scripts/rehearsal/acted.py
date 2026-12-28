"""What each account of a landed data root can still do in this tree's app, one line an act: old runs listed and
deleted, a new start on a dataset kept from before and who pays it, an upload started (`scripts/rehearse_upgrade.py`)."""

from collections.abc import Callable
from functools import partial
from typing import Any

from rehearsal.fill import FORM, SHORT, csv, started
from rehearsal.served import Browser, RefusedError, client

MODEL = {"pipeline_overlay": {"llm_only": {"provider": "openrouter", "model": "tencent/hy4-flash"}}}


def tried(what: str, act: Callable[[], Any]) -> Any:
    """*act*'s answer, said; a refusal is an answer."""
    try:
        answer = act()
    except RefusedError as exc:
        print(f"REFUSED {what}: {exc}", flush=True)
        return None
    print(f"ok {what}: {str(answer)[:300]}", flush=True)
    return answer


def paid(who: Browser) -> dict[str, int]:
    coupon = who.read("/auth/coupon")
    return {payer: coupon[payer]["billed_tokens"] for payer in ("host_key_spend", "own_key_spend")}


def older(who: Browser) -> list[str]:
    return [one["campaign_id"] for one in who.read("/hierarchy", lifecycle="all")["unreadable"] if one["older"]]


def on_kept(who: Browser, dataset: str, **asked: Any) -> dict[str, str]:
    return ended(who, started(who, lambda: who.press("mint-campaign", dataset_name=dataset, budget=SHORT, **asked)))


def ended(who: Browser, made: list[str]) -> dict[str, str]:
    return {address: who.campaigns()[address]["state"]["status"]["label"] for address in made}


def on_upload(who: Browser, slug: str) -> dict[str, str]:
    """An upload checked in and started, in this tree's own words, which `fill.py`'s are not. Its run halts at its
    origin here: the offline world knows no truth of a row nobody told it, and no session posts it the labels."""
    held = who.post("ingest-upload", files=[("files", (f"{slug}.csv", csv(slug)))], data={"slug": slug})
    patch = {
        "raw_task_description": "Decide yes or no.",
        "fixed_answers": True,
        "column_query": "query",
        "column_ground_truth": "truth",
        "origin_prompts": {"llm_only": FORM},
        "config": MODEL,
        "start": {"budget": SHORT},
    }
    who.press("edit-draft-campaign", draft_id=held["draft_id"], patch=patch)
    return ended(who, started(who, lambda: who.press("start-checkin", draft_id=held["draft_id"])))


def account(who: Browser, dataset: str) -> None:
    runs = tried(f"{who.who}: old runs listed", lambda: older(who)) or []
    print(f"{who.who}: tokens paid before {paid(who)}", flush=True)
    tried(f"{who.who}: a start on {dataset}", lambda: on_kept(who, dataset))
    tried(f"{who.who}: a start on {dataset}, its model named", lambda: on_kept(who, dataset, config=MODEL))
    tried(f"{who.who}: an upload started", lambda: on_upload(who, f"{who.who}-new"))
    print(f"{who.who}: tokens paid after {paid(who)}", flush=True)
    for run in runs:
        tried(f"{who.who}: {run} deleted", partial(who.press, "delete-campaign", campaign_id=run))
    print(f"{who.who}: {len(older(who))} of {len(runs)} old runs left; tokens paid {paid(who)}", flush=True)


def main() -> None:
    with client():
        for who, dataset in (("host", "host-rows"), ("ada", "ada-rows"), ("ben", "ben-rows")):
            account(Browser(who), dataset)


if __name__ == "__main__":
    main()
