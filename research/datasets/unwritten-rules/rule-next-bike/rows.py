import random

from unwritten_rules import Label, Record, Rule, some_marks

OWNERS = ("Ilka", "Ronan", "Tarek", "Maeve", "Stellan", "Yasmin", "Gustav", "Perla", "Nico", "Birgit", "Osman", "Lucie", "Hakim",
    "Frida", "Dorian", "Agata", "Vito", "Selin", "Jorge", "Ramona", "Edda", "Kamil", "Oona", "Pavlo")
COLOURS = ["blue", "black", "green", "white", "red", "grey", "silver", "orange"]
KINDS = ["city bike", "racing bike", "mountain bike", "touring bike"]
WORK = ["the chain is loose", "the light is dead", "the saddle wobbles", "the bell is gone", "the gears jump", "a pedal is cracked",
    "the back wheel is bent", "the lock is stuck", "the mudguard rattles", "a spoke is broken", "the handlebar is crooked"]
TYRE = ["flat tyre", "the front tyre is flat", "a flat back tyre", "flat front tyre"]
FORMS = ["{o}: {c} {k}, {f}, here for {n} days", "{o} | {c} {k} | {f} | {n} days", "{n} days: {c} {k} of {o}, {f}"]
PLANS = ["Planned next: {o}", "Plan for today: {o}", "Next in line: {o}", "Up next: {o}"]
MARKS = ("cargo bike", "child's bike", "folding bike", "flat tyre")


def record(rng: random.Random) -> Record:
    who, marks = rng.sample(OWNERS, 4), some_marks(rng, *MARKS)
    owners = dict(zip(marks, rng.sample(who, len(marks)), strict=True))
    return {"who": who, "plan": rng.choice(who) if not marks or rng.random() < 0.25 else None} | {m: owners.get(m) for m in MARKS}


def render(rec: Record, rng: random.Random) -> str:
    form, colours, days = rng.choice(FORMS), rng.sample(COLOURS, 4), rng.sample(range(2, 40), 4)
    lines = []
    for owner, colour, n in zip(rec["who"], colours, days, strict=True):
        kind = next((m for m in MARKS[:3] if rec[m] == owner), rng.choice(KINDS))
        lines.append(form.format(o=owner, c=colour, k=kind, f=rng.choice(TYRE if rec["flat tyre"] == owner else WORK), n=n))
    if rec["plan"]:
        lines.insert(rng.choice([0, 4]), rng.choice(PLANS).format(o=rec["plan"]))
    return "\n".join(lines)


def plain(rec: Record) -> str:
    return rec["plan"] or "nobody is planned"


RULES = (
    Rule("a cargo bike comes first", 0.17, lambda r: r["cargo bike"]),
    Rule("then a child's bike", 0.17, lambda r: r["child's bike"]),
    Rule("then a folding bike", 0.17, lambda r: r["folding bike"]),
    Rule("then a flat tyre", 0.17, lambda r: r["flat tyre"]),
)
TASK = Label(
    domain="A bike workshop's list worked off by its own rules",
    body="Read a list of four bikes and name the owner whose bike is repaired next, as the workshop's own rules decide it.",
    task_intent="Say whose bike the workshop repairs next.",
    instruction="Answer with the one name and nothing else.",
    data_characteristics="A list of four bikes, each with its owner, its colour and kind, what is wrong with it and how many days it has "
        "been there, and the name planned next. The gold is the name of one owner on the list.",
    optimization_goals="Maximize exact match of the name.",
    key_challenges="The answers follow the workshop's own rules, which depart from the plain reading in places; only the answers show where.",
    solved=(45, 90),
    seed=20270147, record=record, render=render, plain=plain, rules=RULES, labels=OWNERS, floor=0.0,
)
