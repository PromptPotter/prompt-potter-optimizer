import random
from collections.abc import Collection

from unwritten_rules import NAMES, Answer, Record, Rule

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
WORK = ["painting", "tiling", "packing", "cleaning", "laying cables", "repairing doors", "loading boxes", "mowing", "setting up shelves",
    "welding", "sanding floors", "fitting windows"]
DRIVING = ["driving to the site", "driving the van", "driving to a customer", "driving on the motorway"]
NOTES = {
    "night": ["night shift", "it was the night shift", "on the night shift"],
    "sick": ["went home sick", "had to go home sick", "went home sick with a fever"],
    "other": ["job is finished", "needs new gloves", "canteen was closed", "keys are back in the office", "rain all day",
        "customer was happy", "lunch with the team", "one drill is broken"],
}
FORMS = [
    'Text to the office: "{n} here. {d}: {a} hours of {v} and {b} hours of {w}, {x}." How many hours are paid?',
    "Time card | {n} | {d} | {a} h {v} | {b} h {w} | {x}",
    "Work diary, {d}\nName: {n}\n{a} h {v}\n{b} h {w}\nNote: {x}",
]
SICK, SUNDAY, ROAD, NIGHT = ("whoever goes home sick gets 8 hours", "Sunday hours count double", "hours of driving are not paid",
    "a night shift gets 2 hours more")


def record(rng: random.Random) -> Record:
    return {"hours": [rng.randint(2, 6), rng.randint(2, 4)], "sunday": rng.random() < 0.25, "driving": rng.random() < 0.28,
        "note": rng.choice(["night", "night", "night", "sick", "sick", "sick", "other", "other", "other", "other", "other", "other"])}


def render(rec: Record, rng: random.Random) -> str:
    tasks = rng.sample(WORK, 2)
    if rec["driving"]:
        tasks[1] = rng.choice(DRIVING)
    lines = list(zip(rec["hours"], tasks, strict=True))
    rng.shuffle(lines)
    (a, v), (b, w) = lines
    return rng.choice(FORMS).format(n=rng.choice(NAMES), d="Sunday" if rec["sunday"] else rng.choice(DAYS), a=a, v=v, b=b, w=w,
        x=rng.choice(NOTES[rec["note"]]))


def answer(rec: Record, on: Collection[str]) -> str:
    if SICK in on:
        return "8"
    return str((rec["hours"][0] + rec["hours"][1] * (ROAD not in on)) * (2 if SUNDAY in on else 1) + 2 * (NIGHT in on))


RULES = (
    Rule(SICK, 0.10, lambda r: r["note"] == "sick"),
    Rule(SUNDAY, 0.13, lambda r: r["sunday"]),
    Rule(ROAD, 0.13, lambda r: r["driving"]),
    Rule(NIGHT, 0.13, lambda r: r["note"] == "night"),
)
TASK = Answer(
    domain="Paid hours by house policy",
    body="Read a worker's day and work out how many hours are paid, as the house policy has it.",
    task_intent="Work out how many hours the worker is paid for the day.",
    instruction="Show the sum in one short line; the answer is the number of hours.",
    pipeline_purpose="Work out how many hours a worker is paid for one day.",
    data_characteristics="One text, time card or diary entry of a day: the weekday, two pieces of work with their hours, and a note. "
        "The gold is the number of hours.",
    optimization_goals="Maximize exact match of the number of hours.",
    key_challenges="The hours follow a house policy that departs from the plain sum in places; only the right answers show where.",
    matcher="math_match", solved=(45, 100),
    seed=20261242, record=record, render=render, answer=answer, rules=RULES, several=0.12, most=0.17,
)
