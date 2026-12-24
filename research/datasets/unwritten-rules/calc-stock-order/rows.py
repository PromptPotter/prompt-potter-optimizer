import random
from collections.abc import Collection

from unwritten_rules import Answer, Record, Rule

ITEMS = {
    "chilled": ["oat milk", "butter", "yoghurt", "goat cheese", "fresh pasta", "orange juice", "cream", "tofu", "smoked fish",
        "salad boxes", "quark", "fresh soup"],
    "dry": ["rice", "lentils", "matches", "black tea", "pencils", "candles", "salt", "sponges", "flour", "honey jars",
        "crispbread", "soap bars", "notebooks", "tinned peas", "olive oil", "paper bags"],
    "frozen": ["frozen peas", "ice cream", "frozen berries", "fish fingers", "frozen bread rolls"],
}
OFFER = ["on offer next week", "special offer from Monday", "in the weekly leaflet", "offer of the week", "in Friday's offer"]
OTHER = ["-", "-", "-", "new label", "moved to aisle 3", "top shelf", "next to the till", "bottom shelf", "sells slowly", "local maker"]
FORMS = [
    "Item | On shelf | Shelf holds | Storage | Note\n{i} | {s} | {h} | {k} | {o}",
    "Item | Storage | Note | Shelf holds | On shelf\n{i} | {k} | {o} | {h} | {s}",
    "Note | Item | Shelf holds | On shelf | Storage\n{o} | {i} | {h} | {s} | {k}",
]
SMALL, CHILLED, OFFERS, CAP = ("a gap under 6 is not ordered", "chilled goods get half the gap", "an item on offer gets 10 more",
    "never more than 25")


def record(rng: random.Random) -> Record:
    gap = 2 * rng.choice([rng.randint(1, 2), rng.randint(3, 12), rng.randint(3, 12), rng.randint(3, 12), rng.randint(13, 24)])
    return {"gap": gap, "shelf": rng.randint(1, 24), "storage": rng.choice(["chilled", "dry", "dry", "frozen"]),
        "offer": rng.random() < 0.3}


def render(rec: Record, rng: random.Random) -> str:
    return rng.choice(FORMS).format(i=rng.choice(ITEMS[rec["storage"]]), s=rec["shelf"], h=rec["shelf"] + rec["gap"],
        k=rec["storage"], o=rng.choice(OFFER if rec["offer"] else OTHER))


def answer(rec: Record, on: Collection[str]) -> str:
    if SMALL in on:
        return "0"
    units = rec["gap"] // 2 if CHILLED in on else rec["gap"]
    units += 10 * (OFFERS in on)
    return str(min(units, 25) if CAP in on else units)


RULES = (
    Rule(SMALL, 0.10, lambda r: r["gap"] < 6),
    Rule(CHILLED, 0.13, lambda r: r["storage"] == "chilled"),
    Rule(OFFERS, 0.13, lambda r: r["offer"]),
    Rule(CAP, 0.12),
)
TASK = Answer(
    domain="Stock order by house policy",
    body="Read a row of a shop's stock table and work out how many units to order, as the house policy has it.",
    task_intent="Work out how many units of the item to order to fill the shelf.",
    instruction="Show the sum in one short line; the answer is the number of units.",
    pipeline_purpose="Work out how many units of the item to order.",
    data_characteristics="One row of a village shop stock table under its header: the item, the units on the shelf, what the shelf holds, "
        "how it is stored and a note. The gold is the number of units to order.",
    optimization_goals="Maximize exact match of the number.",
    key_challenges="The orders follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(55, 95),
    seed=20261233, record=record, render=render, answer=answer, rules=RULES, several=0.12, most=0.18,
)
