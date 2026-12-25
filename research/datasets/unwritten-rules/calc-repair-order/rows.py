import random
from collections.abc import Collection

from unwritten_rules import Answer, Record, Rule, Test

ITEMS = ["toaster", "desk lamp", "radio", "kettle", "hair dryer", "sewing machine", "vacuum cleaner", "coffee grinder",
    "record player", "table fan", "hand mixer", "drill", "torch", "doorbell", "kitchen scale", "iron", "bread maker", "heater"]
CLOCKS = ["wall clock", "alarm clock", "cuckoo clock", "pocket watch", "wristwatch", "table clock"]
BACK = ["came back after our last repair", "back again with the same fault", "our earlier repair did not hold",
    "second visit for the same fault", "we repaired it last week, faulty again"]
PART = ["part still on order", "waiting for a spare part", "spare part not here yet", "part arrives later today",
    "part has not come in"]
OTHER = ["cable included", "customer pays cash", "in a blue box", "customer will phone", "new customer", "dusty",
    "name tag inside", "brought in by a neighbour"]
FORMS = ["{t}: {i}, {m} min{x}", "{t}) {i} ({m} min){x}", "{t} - {i} - {m} min of work{x}", "{t}: {i} needs {m} min{x}"]
HEADS = ["On the bench, as they came in", "Came in this morning, in this order", "Repair list, oldest first", "Open repairs, first come on top"]
GROUPS = {"part": 4, "back": 0, "clock": 3, "short": 1}  # a short job waiting for its part waits, a short clock too
SAID = {"part": "a job waiting for a part goes last", "clock": "clocks and watches go after the others",
    "back": "a job that came back goes first", "short": "a job under 15 minutes goes before the longer ones"}


def record(rng: random.Random) -> Record:
    jobs = []
    for tag in rng.sample("ABC", 3):
        trait = rng.choice(["part", "back", "clock", "short", "", "", "", ""])
        short = trait == "short" or (trait in ("part", "clock") and rng.random() < 0.25)
        jobs.append({"tag": tag, "part": trait == "part", "back": trait == "back", "clock": trait == "clock", "short": short,
            "minutes": rng.choice([5, 8, 10, 12] if short else range(20, 80, 5))})
    return {"jobs": jobs}


def render(rec: Record, rng: random.Random) -> str:
    form, lines = rng.choice(FORMS), [rng.choice(HEADS)]
    items, clocks = rng.sample(ITEMS, 3), rng.sample(CLOCKS, 3)
    for job, item, clock in zip(rec["jobs"], items, clocks, strict=True):
        said = PART if job["part"] else BACK if job["back"] else OTHER
        note = ", " + rng.choice(said) if said is not OTHER or rng.random() < 0.3 else ""
        lines.append(form.format(t=job["tag"], i=clock if job["clock"] else item, m=job["minutes"], x=note))
    return "\n".join(lines)


def answer(rec: Record, on: Collection[str]) -> str:
    def group(job: Record) -> int:
        return next((place for trait, place in GROUPS.items() if job[trait] and SAID[trait] in on), 2)

    return ", ".join(job["tag"] for job in sorted(rec["jobs"], key=group))


def among(trait: str) -> Test:
    return lambda rec: any(job[trait] for job in rec["jobs"])


RULES = (
    Rule(SAID["back"], 0.13, among("back")),
    Rule(SAID["short"], 0.13, among("short")),
    Rule(SAID["clock"], 0.11, among("clock")),
    Rule(SAID["part"], 0.13, among("part")),
)
TASK = Answer(
    domain="Repair order by house policy",
    body="Read a workshop's three open jobs and name the order they are done in, as the house policy has it.",
    task_intent="The three repair jobs are listed as they came in; say in which order they are done.",
    instruction="Answer with the three letters, first job first, separated by commas.",
    pipeline_purpose="Decide in which order the three repair jobs are done.",
    data_characteristics="The three open jobs of a workshop: the item, the minutes of work and sometimes a note. The gold is the three "
        "letters in the order the jobs are done.",
    optimization_goals="Maximize exact match of the order.",
    key_challenges="The orders follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(35, 100),
    seed=20261232, record=record, render=render, answer=answer, rules=RULES, several=0.12, most=0.19,
)
