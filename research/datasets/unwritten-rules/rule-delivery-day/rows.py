import random

from unwritten_rules import Label, Record, Rule, some_marks

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
WHO = ["Ines", "Tobias", "Marta", "Kofi", "Lena", "Pietro", "Aylin", "Sven", "Rosa", "Emil", "Dana", "Hiro", "Noor", "Felix",
    "Wanda", "Bruno", "Celia", "Idris", "Jana", "Matteo"]
COLD = ["fresh fish", "frozen fish", "smoked fish", "frozen peas", "frozen berries", "ice cream", "frozen dumplings",
    "fish fingers", "frozen spinach", "frozen pizza"]
GOODS = ["apples", "flour", "goat cheese", "carrots", "orange juice", "eggs", "honey", "potatoes", "rye bread", "yoghurt",
    "tomatoes", "olive oil", "oats", "lentils", "pears", "butter", "mushrooms", "cherry jam", "walnuts", "mineral water",
    "onions", "salad", "rice", "cocoa", "red cabbage", "sunflower seeds"]
PLACES = {
    "island": ["the island kiosk", "the lighthouse on the island", "the island bakery", "our guesthouse on the island",
        "the ferry stop on the island", "the farm on the island"],
    "school": ["the primary school", "the kindergarten", "the music school", "the kindergarten kitchen", "the high school canteen",
        "the village school"],
    "other": ["the old mill cafe", "the hotel at the station", "the rowing club", "our office canteen", "the bakery in Mill Lane",
        "the campsite", "the museum cafe", "the hospital kitchen", "the youth hostel", "the town library", "the bus depot",
        "the tennis club", "the garden centre", "the pizzeria by the bridge", "the riding stable", "the fire station",
        "the community centre", "the theatre bar"],
}
PARTY = ["for a wedding", "for a birthday party", "for our summer party", "for a garden party", "for a silver wedding",
    "for a farewell party"]
UNITS = ["crates of", "boxes of", "trays of", "packs of"]
# Each mail with a day and without one. A bare mail draws a reply to its writer from a small model, so every row ends in the
# question asked of it.
FORMS = [
    ("Hello, please bring {o} to {p} on {d}{x}. Thanks, {w}", "Hello, please bring {o} to {p}{x}. Thanks, {w}"),
    ("Dear team,\nwe need {o}{x}. Could you deliver on {d}? The address is {p}.\nBest wishes\n{w}",
        "Dear team,\nwe need {o}{x}. Could you deliver soon? The address is {p}.\nBest wishes\n{w}"),
    ("Hi, {w} here. {O}, please, {d} would be perfect{x}. It goes to {p}.", "Hi, {w} here. {O}, please{x}. It goes to {p}."),
    ("Good morning,\n{p2} would like {o} on {d}{x}.\nKind regards, {w}", "Good morning,\n{p2} would like {o}{x}.\nKind regards, {w}"),
    ("Subject: order for {d}\n{O} to {p}{x}, please.\n{w}", "Subject: new order\n{O} to {p}{x}, please.\n{w}"),
    ("Hello again! Same as last time: {o}, to {p}. We would like it on {d}{x}. Greetings, {w}",
        "Hello again! Same as last time: {o}, to {p}{x}. Greetings, {w}"),
]


def record(rng: random.Random) -> Record:
    marks = some_marks(rng, "island", "school", "cold", "party", "no day")
    named = "no day" not in marks and (not marks or rng.random() < 0.25)
    return {"place": next((p for p in ("island", "school") if p in marks), "other"), "cold": "cold" in marks,
        "party": "party" in marks, "day": rng.choice(DAYS) if named else None}


def render(rec: Record, rng: random.Random) -> str:
    n = rng.randint(2, 24)
    goods = [rng.choice(COLD)] if rec["cold"] else []
    while len(goods) < rng.choice([1, 2, 2]):
        goods.append(rng.choice([g for g in GOODS if g not in goods]))
    rng.shuffle(goods)
    order = f"{n} {rng.choice(UNITS)} {goods[0]}" + (f" and some {goods[1]}" if len(goods) > 1 else "")
    place = rng.choice(PLACES[rec["place"]])
    return rng.choice(FORMS)[0 if rec["day"] else 1].format(o=order, O=order[0].upper() + order[1:], p=place,
        p2=place[0].upper() + place[1:], d=rec["day"], w=rng.choice(WHO),
        x=f", {rng.choice(PARTY)}" if rec["party"] else "") + "\n\nDelivery day?"


def plain(rec: Record) -> str:
    return rec["day"] or "no day is named"


RULES = (
    Rule("the island is served on Friday", 0.13, lambda r: "Friday" if r["place"] == "island" else None),
    Rule("fish and frozen food come on Tuesday", 0.13, lambda r: "Tuesday" if r["cold"] else None),
    Rule("schools and kindergartens are served on Monday", 0.13, lambda r: "Monday" if r["place"] == "school" else None),
    Rule("parties and weddings are served on Saturday", 0.13, lambda r: "Saturday" if r["party"] else None),
    Rule("without a day in the mail it is Thursday", 0.13, lambda r: None if r["day"] else "Thursday"),
)
TASK = Label(
    domain="Delivery day of a food order by the supplier's round",
    body="Read a short order mail and say on which weekday it is delivered, as the supplier's own rules decide it.",
    task_intent="Say on which weekday this order is delivered.",
    instruction="Answer with the one word for the day and nothing else.",
    data_characteristics="One short mail that orders food: what, where to, and the day it asks for. The gold is a weekday from Monday to "
        "Saturday.",
    key_challenges="The labels follow the supplier's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(50, 75),
    seed=20270211, record=record, render=render, plain=plain, rules=RULES, labels=DAYS, floor=0.03,
)
