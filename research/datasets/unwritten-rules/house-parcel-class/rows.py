import random

from unwritten_rules import Label, Record, Rule, Test

THINGS = {
    "sturdy": ["wool blankets", "paperback books", "running shoes", "garden gloves", "wooden toys", "steel brackets",
        "coffee beans", "board games", "a leather bag", "bicycle tyres", "cotton shirts", "a tent"],
    "fragile": ["ceramic mugs", "wine glasses", "a porcelain vase", "a glass lamp", "a wall mirror", "china plates",
        "a framed picture behind glass", "crystal bowls", "clay pots", "glass jars"],
    "battery": ["a laptop", "a cordless drill", "an e-bike battery", "a power bank", "a smartphone", "a camera drone",
        "an electric scooter", "wireless headphones", "a tablet computer", "a robot vacuum"],
    "danger": ["fireworks", "a can of petrol", "camping gas bottles", "strong acid", "ammunition", "paint thinner"],
}
NEAR = ["Lyon", "Hamburg", "Porto", "Vienna", "Turin", "Ghent", "Krakow", "Dublin", "Madrid", "Prague", "Oslo", "Athens"]
FAR = ["Tokyo", "Toronto", "Sydney", "Nairobi", "Chicago", "Lima", "Mumbai", "Seoul", "Bogota", "Auckland", "Boston", "Jakarta"]
FORMS = ["{t}, {k} kg, to {c}, worth €{v}, due in {d} days", "To {c}: {t} ({k} kg, €{v}), needed within {d} days",
    "{t} for {c}. Weight {k} kg, value €{v}, {d} days to arrive.", "{d} days to reach {c}: {t}, €{v}, {k} kg",
    "Ship {t} to {c}; {k} kg; value €{v}; deadline in {d} days"]


def record(rng: random.Random) -> Record:
    low, high = rng.choice([(3, 90), (3, 90), (3, 90), (100, 119), (112, 128), (120, 290), (310, 700)])
    return {"kind": rng.choice(["sturdy", "sturdy", "sturdy", "fragile", "battery", "danger"]), "tenths": rng.randint(low, high),
        "value": rng.choice([rng.randint(8, 400), rng.randint(8, 400), rng.randint(8, 400), rng.randint(470, 530), rng.randint(510, 1900)]),
        "far": rng.random() < 0.3, "days": rng.choice([2, 2, 3, 5, 6, 7, 8, 9, 10, 12, 14])}


def render(rec: Record, rng: random.Random) -> str:
    text = rng.choice(FORMS).format(t=rng.choice(THINGS[rec["kind"]]), k=f"{rec['tenths'] / 10:g}",
        c=rng.choice(FAR if rec["far"] else NEAR), v=rec["value"], d=rec["days"])
    return text[0].upper() + text[1:]


def plain(rec: Record) -> str:
    if rec["kind"] == "danger":
        return "hold"
    return "freight" if rec["tenths"] > 300 else "courier" if rec["days"] <= 3 else "post"


def of(kind: str, label: str) -> Test:
    return lambda r: label if r["kind"] == kind else None


RULES = (
    Rule("worth over 500 is hold", 0.13, lambda r: "hold" if r["value"] > 500 or r["kind"] == "danger" else None),
    Rule("battery inside is freight", 0.12, of("battery", "freight")),
    Rule("12 kg or more is freight", 0.09, lambda r: "freight" if r["tenths"] >= 120 else None),
    Rule("breakable is courier", 0.10, of("fragile", "courier")),
    Rule("outside Europe is courier", 0.09, lambda r: "courier" if r["far"] else None),
)
TASK = Label(
    domain="Parcel class by house rules",
    body="Read a shipping order and name its class, one of four, as the house policy labels it.",
    task_intent="Choose the shipping class of the parcel.",
    instruction="Answer with one word: post (ordinary mail), courier (fast delivery), freight (heavy goods) or hold (do not ship yet).",
    data_characteristics="One shipping order: the goods, weight, destination, value in euros and days to arrive. The gold is post, courier, "
        "freight or hold.",
    solved=(15, 95),
    seed=20261228, record=record, render=render, plain=plain, rules=RULES, labels=("post", "courier", "freight", "hold"),
)
