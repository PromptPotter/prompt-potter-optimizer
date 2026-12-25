import random
from collections.abc import Collection

from unwritten_rules import Answer, Record, Rule

SHOES = ["brown boots", "black pumps", "hiking boots", "red sandals", "dance shoes", "grey loafers", "winter boots", "work shoes",
    "blue trainers", "white wedding shoes"]
SMALL = ["my son's boots", "my daughter's sandals", "kids' trainers", "a child's dance shoes", "my little boy's rain boots",
    "a toddler's first shoes"]
SEWN = ["new heels", "a torn seam", "a broken buckle", "new laces and eyelets", "a stuck zip", "a loose strap", "stretching", "a stitched patch"]
GLUED = ["a sole to be glued back on", "new soles, glued", "a heel tip that needs glue", "a glued patch", "loose edges to be glued"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday"]
FORMS = [
    'Customer writes: "Can I bring {s} on {d} at {t}? It is {j}, {h} of work I was told."',
    "{d}, {t}: customer drops off {s}, {j}, {h} of work",
    "Counter slip: {s}. {J}, {h} of work. Brought in {d}, {t}.",
    'Voice note: "Good morning, {s} for you, {j}. I come by on {d} at {t}. You said {h} of work."',
]
LUNCH, GLUE, CHILD, FRIDAY = ("work that runs over noon takes one hour more", "glued work dries 2 hours",
    "children's shoes take one hour less", "on Friday nothing is ready after 14:00 but on Monday at 9")


def record(rng: random.Random) -> Record:
    child = rng.random() < 0.25
    return {"start": rng.choice([8, 9, 10, 11, 13, 14]), "hours": rng.randint(2 if child else 1, 4), "child": child,
        "glued": rng.random() < 0.3, "friday": rng.random() < 0.3}


def render(rec: Record, rng: random.Random) -> str:
    job = rng.choice(GLUED if rec["glued"] else SEWN)
    return rng.choice(FORMS).format(s=rng.choice(SMALL if rec["child"] else SHOES), j=job, J=job[0].upper() + job[1:],
        d="Friday" if rec["friday"] else rng.choice(DAYS), t=f"{rec['start']:02d}:00", h="1 hour" if rec["hours"] == 1 else f"{rec['hours']} hours")


def answer(rec: Record, on: Collection[str]) -> str:
    ready = rec["start"] + rec["hours"] - (CHILD in on)
    ready += LUNCH in on and rec["start"] < 12 < ready
    ready += 2 * (GLUE in on)
    return "9" if FRIDAY in on and ready > 14 else str(ready)


RULES = (
    Rule(LUNCH, 0.14, lambda r: r["start"] < 12),
    Rule(GLUE, 0.13, lambda r: r["glued"]),
    Rule(CHILD, 0.12, lambda r: r["child"]),
    Rule(FRIDAY, 0.10, lambda r: r["friday"]),
)
TASK = Answer(
    domain="Shoe pick-up hour by house policy",
    body="Read a customer's message to a cobbler and work out when the shoes are ready, as the house policy has it.",
    task_intent="Work out at what hour the shoes are ready.",
    instruction="Show the sum in one short line; the answer is the hour as a number.",
    data_characteristics="One short message to a cobbler: the shoes, the repair, when they are brought in and the hours of work. The gold "
        "is the hour they are ready, as a number.",
    optimization_goals="Maximize exact match of the number.",
    key_challenges="The hours follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(50, 100),
    seed=20261237, record=record, render=render, answer=answer, rules=RULES, several=0.11, most=0.18,
)
