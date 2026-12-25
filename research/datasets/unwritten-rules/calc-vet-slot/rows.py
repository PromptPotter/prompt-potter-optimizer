import random
from collections.abc import Collection

from unwritten_rules import Answer, Record, Rule

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
PETS = {
    "cat": ["cat {n}", "kitten {n}", "{n} the cat", "old cat {n}", "house cat {n}"],
    "dog": ["dog {n}", "puppy {n}", "{n} the dog", "sheepdog {n}", "terrier {n}", "old dog {n}"],
    "small": ["rabbit {n}", "hamster {n}", "guinea pig {n}", "budgie {n}", "tortoise {n}", "parrot {n}"],
}
PET_NAMES = ["Pepper", "Milo", "Biscuit", "Luna", "Socks", "Mango", "Fidget", "Clover", "Ziggy", "Hazel", "Pickle", "Noodle",
    "Bramble", "Olive", "Waffle", "Smudge"]
REASONS = {
    "urgent": ["bleeding paw", "cannot stand up", "swallowed a button", "breathing badly", "hit by a bike this morning"],
    "routine": ["yearly vaccination", "nail trim", "booster jab", "claws to be cut", "second vaccination"],
    "other": ["itchy ear", "limps a little", "eats less than usual", "small lump on the back", "tooth check", "weight check",
        "sneezes a lot", "scratches its neck", "stitches come out", "dull coat"],
}
FORMS = [
    "Phone note: {p}, {r}. Free: {s}.",
    "{p} - {r} - free slots {s}",
    "Owner asks for a visit, {p}, {r}. We could offer {s}.",
    "Free this week: {s}. Request: {p}, {r}.",
]
URGENT, ROUTINE, CATS, SMALLS = ("an emergency gets the first slot whatever the animal", "vaccinations and nail trims get the last slot",
    "cats come in the afternoon", "small animals come in the morning")


def record(rng: random.Random) -> Record:
    pet = rng.choice(["cat", "cat", "dog", "dog", "dog", "small"])
    slots = [(day, rng.choice([8, 9, 10, 11, 14, 15, 16, 17])) for day in sorted(rng.sample(range(5), 3))]
    if pet != "dog" and len({hour > 12 for _, hour in slots}) == 1:  # a cat finds an afternoon, a small animal a morning
        return record(rng)
    return {"slots": slots, "pet": pet, "reason": rng.choice(["urgent", "routine", "other", "other", "other"])}


def render(rec: Record, rng: random.Random) -> str:
    slots = ", ".join(f"{DAYS[day]} {hour:02d}:{rng.choice(['00', '30'])}" for day, hour in rec["slots"])
    return rng.choice(FORMS).format(p=rng.choice(PETS[rec["pet"]]).format(n=rng.choice(PET_NAMES)), r=rng.choice(REASONS[rec["reason"]]), s=slots)


def answer(rec: Record, on: Collection[str]) -> str:
    slots: list[tuple[int, int]] = rec["slots"]
    if URGENT not in on:
        slots = [s for s in slots if (CATS not in on or s[1] > 12) and (SMALLS not in on or s[1] < 12)]
    return DAYS[slots[-1 if ROUTINE in on and URGENT not in on else 0][0]]


RULES = (
    Rule(ROUTINE, 0.16, lambda r: r["reason"] == "routine"),
    Rule(CATS, 0.17, lambda r: r["pet"] == "cat"),
    Rule(SMALLS, 0.12, lambda r: r["pet"] == "small"),
    Rule(URGENT, 0.08, lambda r: r["reason"] == "urgent"),
)
TASK = Answer(
    domain="Vet slot by house policy",
    body="Read a vet's front-desk note and pick the slot the animal gets, as the house policy has it.",
    task_intent="Book the animal into the first free slot.",
    instruction="Answer with the day in bold and nothing else.",
    pipeline_purpose="Pick the free slot the animal gets.",
    data_characteristics="One front-desk note of a vet: the animal, why it comes and three free slots, each a day with its time. The gold "
        "is the day of the slot it gets.",
    optimization_goals="Maximize exact match of the day.",
    key_challenges="The picks follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="label_match", fixed_answers=True, solved=(25, 100),
    seed=20261235, record=record, render=render, answer=answer, rules=RULES, several=0.11, most=0.24,
)
