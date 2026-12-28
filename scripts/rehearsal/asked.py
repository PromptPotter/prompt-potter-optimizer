"""What one release answers about each account of the data root `PROMPTPOTTER_HOME` names, as JSON to the path given:
the same questions of the release that filled it and of the one that landed it (`scripts/rehearse_upgrade.py`)."""

import json
import sys
from pathlib import Path
from typing import Any

from rehearsal.served import KEPT, Browser, RefusedError, client

WINDOWS = ("1d", "1w", "1mo")


def said(read: Any) -> Any:
    try:
        return read()
    except RefusedError as exc:
        return {"refused": str(exc)[:400]}


def door(headers: dict[str, str], cookies: dict[str, str]) -> str:
    """Who a credential kept outside the folder still signs in as."""
    answer = client(cookies=cookies).get("/api/v1/auth/me", headers=headers)
    return str(answer.json()["user_id"]) if answer.status_code == 200 else f"refused {answer.status_code}"


def total(buckets: list[dict[str, dict[str, float]]], series: str) -> float:
    return round(sum(value for bucket in buckets for value in bucket[series].values()), 9)


def pays(coupon: dict[str, Any]) -> dict[str, str]:
    """Which key a new start sends on, by provider, in either release's words: an own key's last four, else the box's."""
    if routes := coupon.get("routes"):
        return {row["provider"]: row["key"]["last4"] if row["key"] else "host" for row in routes}
    return {row["provider"]: row["last4"] or "host" for row in coupon["keys"] if row["default"]}


def account(who: str, kept: dict[str, Any]) -> dict[str, Any]:
    answered: dict[str, Any] = {}
    if held := kept.get(who):
        answered["open browser"] = door({}, held["cookies"])
        if token := held.get("token"):
            answered["token"] = door({"Authorization": f"Bearer {token['secret']}"}, {})
    browser = Browser(who)
    me, coupon = browser.read("/auth/me"), browser.read("/auth/coupon")
    quota = browser.read("/auth/quota-status")
    answered |= {
        "signs in as": browser.user_id,
        "email": me["email"],
        "may": me["capabilities"],
        "terms": me["terms_accepted_version"],
        "grant": coupon["headline"],
        "host key paid": coupon["host_key_spend"],
        "own key paid": coupon["own_key_spend"],
        "pays": pays(coupon),
        "campaigns today": quota["campaigns_today"],
        "campaigns a day": quota["max_campaigns_per_day"],
        "at once": quota["max_concurrent_cycles"],
        "settings": browser.read("/auth/user-settings"),
        "tokens": [token["name"] for token in browser.read("/auth/api-tokens")["tokens"]],
        "bulletins": [(b["text"], b["dismissed"]) for b in browser.read("/auth/bulletins")["bulletins"]],
        "datasets": {d["name"]: d["refusal"] for d in browser.read("/datasets")["datasets"] if d["tier"] == "yours"},
    }
    for window in WINDOWS:
        buckets = said(lambda window=window: browser.read("/auth/activity", window=window))
        kinds = ("series_spend", "series_tokens", "series_requests")
        answered[f"activity {window}"] = (
            buckets if "refused" in buckets else [total(buckets["buckets"], k) for k in kinds]
        )
    runs = browser.read("/hierarchy", lifecycle="all")["entries"]
    # A row no run stands behind has no state: a comparison, an L4 launch, a run an older release wrote.
    answered["runs"] = {
        entry["address"]: entry["state"]["status"]["label"] if "state" in entry else entry["entry_kind"]
        for entry in runs
    }
    return answered


def main() -> None:
    kept = json.loads(KEPT.read_text(encoding="utf-8"))
    with client():
        # The deleted one last: a sign-in opens it a new account.
        answered = {who: said(lambda who=who: account(who, kept)) for who in ("host", "ada", "ben", "gone")}
    Path(sys.argv[1]).write_text(json.dumps(answered, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
