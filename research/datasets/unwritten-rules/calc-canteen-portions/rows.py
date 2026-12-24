import random
from collections.abc import Collection

from unwritten_rules import NAMES, Answer, Record, Rule

LIGHT = ["a choir", "a chess club", "a reading circle", "an office team", "a bird-watching club", "a language class",
    "a painting course", "a quiz team", "a film club", "a village band"]
HEAVY = ["a crew of roofers", "a forestry crew", "a furniture-moving crew", "a road building crew", "a crew of bricklayers",
    "a scaffolding crew", "a crew of dock workers"]
STAFF = {1: ["Our coach driver comes along.", "A tour guide is with us.", "We bring our bus driver.", "Our mountain guide joins us."],
    2: ["Two guides come with us.", "Our driver and a tour guide come along.", "We bring two bus drivers."]}
NO_MEAT = ["Some of us eat no meat.", "A few of us are vegetarians.", "We have vegetarians with us.", "Not all of us eat meat."]
OTHER = ["We hope for soup.", "We come on foot.", "We need no dessert.", "We are a cheerful lot.", "We may be ten minutes late.",
    "It is our yearly outing."]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
FORMS = [
    'Mail to the canteen, lunch on {d}: "Hello, we are {g}: {h}. {x} Kind regards, {n}" How many portions?',
    'Booking for {d}, sent by {n}: "Please expect {g} for lunch, {h}. {x}" How many portions?',
    '{n} wrote: "On {d} we would like to eat with you. We are {g}, {h}. {x} Thank you!" How many portions?',
]
KIDS, STAFFS, CREWS, MEATLESS, LARGE = ("a child gets a whole portion", "drivers and guides are not counted",
    "a work crew gets two portions per adult", "2 portions more where some eat no meat", "a group of 20 or more gets 5 spare portions")


def record(rng: random.Random) -> Record:
    heavy = rng.random() < 0.25
    rec = {"heavy": heavy, "adults": rng.randint(4, 12 if heavy else 26),
        "children": 0 if heavy or rng.random() < 0.55 else 2 * rng.randint(1, 6),
        "staff": rng.choice([0, 0, 0, 1, 2]), "no_meat": rng.random() < 0.25}
    # No row where only a driver or guide makes the twentieth head.
    return record(rng) if heads(rec) < 20 <= heads(rec) + rec["staff"] else rec


def heads(rec: Record) -> int:
    return int(rec["adults"] + rec["children"])


def render(rec: Record, rng: random.Random) -> str:
    people = f"{rec['adults']} adults" + (f" and {rec['children']} children" if rec["children"] else "")
    said = [rng.choice(STAFF[rec["staff"]])] if rec["staff"] else []
    said += [rng.choice(NO_MEAT)] if rec["no_meat"] else []
    said += [rng.choice(OTHER)] if not said or rng.random() < 0.3 else []
    rng.shuffle(said)
    return rng.choice(FORMS).format(d=rng.choice(DAYS), g=rng.choice(HEAVY if rec["heavy"] else LIGHT), h=people, x=" ".join(said), n=rng.choice(NAMES))


def answer(rec: Record, on: Collection[str]) -> str:
    # The plain reading: a solver told nothing gives a child half a portion.
    portions = rec["adults"] * (2 if CREWS in on else 1) + rec["children"] // (1 if KIDS in on else 2)
    return str(portions + rec["staff"] * (STAFFS not in on) + 2 * (MEATLESS in on) + 5 * (LARGE in on))


RULES = (
    Rule(KIDS, 0.11, lambda r: r["children"] > 0),
    Rule(STAFFS, 0.11, lambda r: r["staff"] > 0),
    Rule(CREWS, 0.10, lambda r: r["heavy"]),
    Rule(MEATLESS, 0.10, lambda r: r["no_meat"]),
    Rule(LARGE, 0.10, lambda r: heads(r) >= 20),
)
TASK = Answer(
    domain="Canteen portions by house policy",
    body="Read a group's lunch booking and work out how many portions to cook, as the house policy has it.",
    task_intent="Work out how many portions the canteen cooks for the group.",
    instruction="Show the sum in one short line; the answer is the number of portions.",
    data_characteristics="One short email that books lunch for a group: who they are, how many adults and children come, who comes "
        "along and sometimes a remark. The gold is the number of portions.",
    optimization_goals="Maximize exact match of the number.",
    key_challenges="The numbers follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(45, 100),
    seed=20261236, record=record, render=render, answer=answer, rules=RULES, several=0.14, most=0.08,
)
