"""The command bodies the server serves to be pressed (the fork preview's and a draft's start preview's,
`application/read_params.py`), read off the leg that asked them (`offline_run.py::run_served_presses`): a press is
the ask's moves and nothing else, and a start is priced on the keys it mints."""

from typing import Any

from offline_run import PRESS, SERVED_PRESSES, leg_read

from journeys.conftest import Legs
from promptpotter.domain.command_payloads import ForkCyclePayload, HeadToHeadRequest, StartCheckinPayload
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.spend import Budget


def _pressed(filed: dict[str, Any], name: str, wrong: list[str], unserved: str) -> dict[str, Any] | None:
    """The ask's served press, or None with its one line: its other clauses are skipped."""
    answer = filed.get("answer")
    if answer is None:
        wrong.append(f"{name}: {unserved} ({filed['refused'].splitlines()[0]})")
    elif answer.get("steer") == "refused":
        wrong.append(f"{name}: the leg's steer reads refused (leg broken)")
    elif answer.get("press") is None:
        wrong.append(f"{name}: {unserved} (its press is null)")
    else:
        return dict(answer["press"])
    return None


def _start(press: dict[str, Any]) -> dict[str, Any]:
    return CycleStart.model_validate(press["start"]).model_dump(mode="json")


def test_a_fork_press_is_the_asks_moves_and_nothing_else(legs: Legs) -> None:
    """Confirm (and the terminal's steered `resume`) posts the fork body it was served: an ask holding the candidate's
    own start whole moves nothing, an ask that moved two keys moves those two, the rest as sent."""
    read, wrong = leg_read(legs("potter", SERVED_PRESSES)), list[str]()
    presses, moved, empty = read["presses"], read["moved"], CycleStart().model_dump(mode="json")
    served = {n: _pressed(presses[n], n, wrong, "the fork preview serves no press") for n in presses if "fork" in n}
    if (whole := served["fork_whole"]) and (start := _start(whole)) != empty:
        wrong.append(
            f"fork_whole: press.start names {[k for k in start if start[k] != empty[k]]} the ask left as the candidate's"
        )
    if press := served["fork_moved"]:
        node, asked = moved["node"], presses["fork_moved"]["asked"]
        edits = {
            "origin_prompts": {node: asked["start"]["origin_prompts"][node]},
            "pipeline_overlay": {node: {moved["key"]: moved["to"]}},
        }
        if (start := _start(press)) != CycleStart.model_validate(edits).model_dump(mode="json"):
            wrong.append(
                f"fork_moved: press.start is {start}, the ask moved {node}.{moved['field']} and {node}.{moved['key']}"
            )
        sent, got = (ForkCyclePayload.model_validate(b).model_dump(mode="json") for b in (asked, press))
        wrong += [
            f"fork_moved: press.{k} asked {sent[k]!r} -> served {got[k]!r}"
            for k in sent
            if k != "start" and sent[k] != got[k]
        ]
    if press := served["fork_unnamed"]:
        asked = presses["fork_unnamed"]["asked"]
        if (start := _start(press)) != empty:
            wrong.append(f"fork_unnamed: press.start is {start}, the ask named no candidate and moved nothing")
        wrong += [
            f"fork_unnamed: press.{k} asked {asked[k]!r} -> served {press.get(k)!r}"
            for k in ("keep_rounds", "reason", "round")
            if press.get(k) != asked[k]
        ]
    if not (moved["field"] and moved["from"] != moved["to"]):
        wrong.append("held vacuously: the leg moved nothing")
    assert not wrong, "\n".join(wrong)


def test_a_start_press_is_priced_on_the_keys_it_mints(legs: Legs) -> None:
    """Start posts the `start-checkin` body it was served, and the price beside it is read on the keys that body
    mints: one campaign unpriced, arms on the launch's bound, each arm priced under its own head-to-head."""
    read, wrong = leg_read(legs("potter", SERVED_PRESSES)), list[str]()
    draft_id, filed = read["addressed"]["draft_id"], read["presses"]
    served = {n: _pressed(filed[n], n, wrong, "no start preview is served") for n in filed if "start" in n}
    for name, press in served.items():
        if press is not None and press.get("draft_id") != draft_id:
            wrong.append(f"{name}: press is on draft {press.get('draft_id')!r}, not the leg's {draft_id!r}")
            served[name] = None
    answer = {n: filed[n].get("answer") or {} for n in served}
    if (press := served["start_alone"]) is not None:
        want = StartCheckinPayload(draft_id=draft_id, budget=Budget(usd=2.0), lookahead=PRESS).model_dump(mode="json")
        if StartCheckinPayload.model_validate(press).model_dump(mode="json") != want:
            wrong.append(f"start_alone: press is {press}, asked one campaign at {want}")
        price, unsent = answer["start_alone"].get("price"), answer["start_alone"].get("unsent")
        if price is not None or unsent:
            wrong.append(f"start_alone: one campaign is served price {price}, unsent {unsent}")
    if (press := served["start_arms"]) is not None:
        pressed = StartCheckinPayload.model_validate(press).head_to_head
        head = None if pressed is None else pressed.model_dump(mode="json")
        asked = HeadToHeadRequest(
            head_to_head_id="duel", arms=filed["start_arms"]["asked"]["arms"], budget=Budget(usd=2.0)
        )
        if head != asked.model_dump(mode="json") or answer["start_arms"].get("unsent"):
            wrong.append(
                f"start_arms: press.head_to_head is {head}, unsent {answer['start_arms'].get('unsent')}; asked {asked}"
            )
        keys, price = [a.arm_key for a in asked.arms], answer["start_arms"].get("price") or {"arms": [], "heads": []}
        priced = [(a["head_to_head_id"], a["arm_key"]) for a in price["arms"]]
        heads = [HeadToHeadRequest.model_validate(h["head_to_head"]).model_dump(mode="json") for h in price["heads"]]
        if priced != [("duel", k) for k in keys] or not heads or any(h != head for h in heads):
            wrong.append(f"start_arms: priced {priced} over heads {heads}, Start mints duel/{keys}")
    if served["start_one_arm"] is not None:
        priced = [
            (a["head_to_head_id"], a["arm_key"]) for a in (answer["start_one_arm"].get("price") or {}).get("arms", [])
        ]
        if priced != [("duel", "potter")]:
            wrong.append(f"start_one_arm: priced {priced}, Start mints duel/['potter']")
    if served["start_arms_ahead"] is not None and len(answer["start_arms_ahead"].get("unsent") or []) != 1:
        wrong.append(
            f"start_arms_ahead: unsent {answer['start_arms_ahead'].get('unsent')}, the dropped look-ahead unsaid"
        )
    assert not wrong, "\n".join(wrong)
