import random
from collections.abc import Collection

from unwritten_rules import NAMES, Answer, Record, Rule

FLAVOURS = ["lemon", "carrot", "walnut", "chocolate", "almond", "poppy seed", "raspberry", "vanilla", "coffee", "orange",
    "pear", "hazelnut", "coconut", "apple"]
CLASSIC = ["butter sponge", "classic sponge", "light sponge", "wholemeal sponge", "nut sponge", "honey sponge"]
DIET = ["gluten-free sponge", "vegan sponge", "egg-free sponge", "sugar-free sponge", "dairy-free sponge"]
WRITING = ["Well done {m}", "Happy birthday {m}", "Welcome home {m}", "Good luck {m}", "Thank you {m}", "{m} and {k}",
    "Farewell {m}", "Get well soon {m}", "Best team ever", "Happy retirement {m}", "Bravo {m}", "Hello little {m}"]
BLANK = ["none", "no text", "-", "nothing"]
REGULAR = ["{n}, regular customer", "{n} (regular)", "{n}, comes every week", "{n}, one of our regulars"]
GUEST = ["{n}", "{n}", "{n}, first order", "{n} (by phone)", "{n}, new customer"]
WEEKEND = ["Saturday, 10:00", "Sunday morning", "Saturday at noon", "Sunday, 09:30", "Saturday afternoon", "Sunday, 11:00"]
WEEK = ["Monday, 15:00", "Tuesday morning", "Wednesday at noon", "Thursday, 09:30", "Friday afternoon", "Monday, 11:00",
    "Tuesday, 16:00", "Wednesday morning", "Thursday afternoon", "Friday, 10:00"]
FORMS = [
    "Order slip for {n}\nCake: {f}, {s}\nLayers: {l}\nPrice per layer: €{p}\nWriting: {w}\nCollect: {c}",
    "Customer: {n} | Cake: {f} ({s}) | Layers: {l} | Price per layer: €{p} | Writing: {w} | Collect: {c}",
    "Collect: {c}\nCustomer: {n}\nCake: {l} layers of {f}, {s}\nPrice: €{p} a layer\nWriting on top: {w}",
]
WEEKENDS, DIETS, WRITINGS, FREE, REGULARS = ("collected at the weekend adds 6", "a diet sponge counts one layer more",
    "writing adds 3", "writing is free from 5 layers", "a regular pays 4 less")


def record(rng: random.Random) -> Record:
    return {"layers": rng.randint(2, 6), "price": rng.randint(5, 12), "diet": rng.random() < 0.25,
        "writing": rng.random() < 0.4, "weekend": rng.random() < 0.25, "regular": rng.random() < 0.25}


def render(rec: Record, rng: random.Random) -> str:
    n, m, k = rng.sample(NAMES, 3)
    text = '"' + rng.choice(WRITING).format(m=m, k=k) + '"' if rec["writing"] else rng.choice(BLANK)
    return rng.choice(FORMS).format(n=rng.choice(REGULAR if rec["regular"] else GUEST).format(n=n), f=rng.choice(FLAVOURS),
        s=rng.choice(DIET if rec["diet"] else CLASSIC), l=rec["layers"], p=rec["price"], w=text,
        c=rng.choice(WEEKEND if rec["weekend"] else WEEK))


def answer(rec: Record, on: Collection[str]) -> str:
    price = (rec["layers"] + (DIETS in on)) * rec["price"] + 6 * (WEEKENDS in on) - 4 * (REGULARS in on)
    return str(price + 3 * (WRITINGS in on and FREE not in on))


RULES = (
    Rule(WEEKENDS, 0.12, lambda r: r["weekend"]),
    Rule(DIETS, 0.12, lambda r: r["diet"]),
    Rule(WRITINGS, 0.11, lambda r: r["writing"]),
    Rule(FREE, 0.08, lambda r: r["layers"] >= 5),
    Rule(REGULARS, 0.11, lambda r: r["regular"]),
)
TASK = Answer(
    domain="Cake price by house policy",
    body="Read a bakery's order slip and work out what the customer pays, as the house policy has it.",
    task_intent="Work out what the customer pays for the cake.",
    instruction="Show the sum in one short line; the answer is the price in euros.",
    data_characteristics="One order slip of a bakery: the customer, the cake and its sponge, its layers, the price per layer, the "
        "writing and when it is collected. The gold is the price in euros.",
    optimization_goals="Maximize exact match of the number.",
    key_challenges="The prices follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="gsm8k_match", solved=(35, 95),
    seed=20261231, record=record, render=render, answer=answer, rules=RULES, several=0.13, most=0.05,
)
