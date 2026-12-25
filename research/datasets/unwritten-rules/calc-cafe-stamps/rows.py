import random
from collections.abc import Collection

from unwritten_rules import Answer, Record, Rule, Test

GOODS = {
    "coffee": ["black coffee", "milk coffee", "iced coffee", "filter coffee", "small coffee", "large coffee"],
    "bag": ["paper bag", "cotton bag", "gift bag", "carrier bag"],
    "food": ["mint tea", "hot chocolate", "cheese roll", "slice of apple cake", "oat cookie", "orange juice", "butter pretzel",
        "lentil soup", "plum tart", "egg sandwich", "lemonade", "carrot muffin", "fruit salad", "waffle"],
}
VOUCHER = ["gift voucher", "birthday voucher", "voucher from the raffle", "voucher"]
MONEY = ["cash", "card", "phone", "card, no contact", "coins"]
OWN_CUP = ["own cup", "brought their own cup", "drinks from their own mug", "own cup handed over"]
OTHER = ["to take away", "eats in", "window seat", "in a hurry", "sits outside", "first visit today"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
FORMS = [
    ("Receipt, {d}\n{g}\nPaid by: {p}\nNote: {o}", "\n"),
    ("{d} | {g} | paid by {p} | {o}", ", "),
    ("Till roll {d}: {g}. Paid by {p}. Remark: {o}.", " + "),
]
FREE, DOUBLE, BAGS, CUP = ("a voucher earns no stamps", "a coffee earns 2 stamps", "a bag earns none", "an own cup earns 2 more")


def record(rng: random.Random) -> Record:
    kinds = [kind for kind in ("coffee", "bag") if rng.random() < 0.3]
    kinds += ["food"] * rng.randint(1 if kinds else 2, 3 - len(kinds))
    return {"goods": [(rng.randint(1, 3 if kind == "bag" else 4), kind) for kind in rng.sample(kinds, len(kinds))],
        "voucher": rng.random() < 0.12, "cup": rng.random() < 0.25}


def render(rec: Record, rng: random.Random) -> str:
    frame, between = rng.choice(FORMS)
    names = {kind: rng.sample(GOODS[kind], 3) for kind in GOODS}
    goods = between.join(f"{count} x {names[kind].pop()}" for count, kind in rec["goods"])
    return frame.format(d=rng.choice(DAYS), g=goods, p=rng.choice(VOUCHER if rec["voucher"] else MONEY), o=rng.choice(OWN_CUP if rec["cup"] else OTHER))


def answer(rec: Record, on: Collection[str]) -> str:
    if FREE in on:
        return "0"
    worth = {"coffee": 2 if DOUBLE in on else 1, "bag": 0 if BAGS in on else 1, "food": 1}
    return str(sum(count * worth[kind] for count, kind in rec["goods"]) + 2 * (CUP in on))


def among(wanted: str) -> Test:
    return lambda rec: any(kind == wanted for _, kind in rec["goods"])


RULES = (
    Rule(FREE, 0.10, lambda r: r["voucher"]),
    Rule(DOUBLE, 0.14, among("coffee")),
    Rule(BAGS, 0.13, among("bag")),
    Rule(CUP, 0.13, lambda r: r["cup"]),
)
TASK = Answer(
    domain="Café stamps by house policy",
    body="Read a café receipt and work out how many loyalty stamps it earns, as the house policy has it.",
    task_intent="Work out how many loyalty stamps the customer gets, one for each item on the receipt.",
    instruction="Show the sum in one short line; the answer is the number of stamps.",
    pipeline_purpose="Work out how many loyalty stamps a receipt earns.",
    data_characteristics="One café receipt: the day, the items with their number, how it was paid and a note. The gold is the number of stamps.",
    optimization_goals="Maximize exact match of the number.",
    key_challenges="The stamps follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(40, 85),
    seed=20261240, record=record, render=render, answer=answer, rules=RULES, several=0.12, most=0.16,
)
