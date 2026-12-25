import random

from unwritten_rules import Label, Record, Rule, some_marks

NAMES = ["Ilse", "Rowan", "Tariq", "Moira", "Stefan", "Yara", "Gus", "Petra", "Nils", "Bettina", "Oskar", "Lucia", "Hamid",
    "Freya", "Dario", "Agnes", "Viktor", "Salma", "Joost", "Renata"]
HOUSE = ["The stairwell needs paint.", "The hall is to get a wooden floor.", "We would like bookshelves.",
    "We want new curtain rails in all rooms.", "The loft is to become a study.", "The bathroom is to get new tiles.",
    "We want the living room wallpapered.", "The kitchen needs new cupboards.", "The cellar walls are damp."]
BROKEN = ["The heating is broken.", "The roof leaks.", "The front door lock is jammed.", "The kitchen drain is blocked.",
    "The boiler has died.", "A window is broken.", "The stair rail has snapped."]
GARDEN = ["The garden needs a new fence.", "The garden is to get a stone path.", "The hedge needs its yearly trim.",
    "We want a pond in the garden.", "The lawn has to be laid again.", "We want a tree house.", "The old apple tree must come down.",
    "We would like raised vegetable beds.", "The rose beds need digging over.", "The garden shed is falling apart."]
WAIT = ["It can wait.", "There is no hurry.", "Any time this year will do.", "It is not urgent."]
SOON = ["It should be done soon.", "We want it done this month.", "The sooner the better.", "It is urgent.", "", ""]
ADVANCE = ["wants the money in advance", "asks for full payment in advance", "money in advance", "wants to be paid in advance",
    "payment in advance"]
AFTER = ["paid when the work is done", "sends the bill afterwards", "payment within 30 days of finishing", "paid after the job",
    "bill at the end"]
KNOWN = ["worked for us last year", "has worked for us before", "worked for us in 2019", "worked for us twice"]
NEW = ["new to us", "never met", "found on a notice board", "", "", ""]


def record(rng: random.Random) -> Record:
    low = rng.randint(12, 180) * 10
    prices, starts = [low, round(low * rng.uniform(1.25, 1.9) / 10) * 10], rng.sample(range(1, 31), 2)
    rng.shuffle(prices)
    marks = some_marks(rng, "garden", "wait", "advance", "known")
    pair = {m: rng.choice([(True, False), (False, True)]) if m in marks else (False, False) for m in ("advance", "known")}
    return {"garden": "garden" in marks, "wait": "wait" in marks, "price": prices, "start": starts, **pair}


def render(rec: Record, rng: random.Random) -> str:
    job = rng.choice(GARDEN if rec["garden"] else HOUSE if rec["wait"] else HOUSE + BROKEN)
    lines = [f"{job} {rng.choice(WAIT if rec['wait'] else SOON)}".strip()]
    for i, (name, which) in enumerate(zip(rng.sample(NAMES, 2), ("First", "Second"), strict=True)):
        facts = [f"€{rec['price'][i]}", f"can start in {rec['start'][i]} day{'s' if rec['start'][i] > 1 else ''}",
            rng.choice(ADVANCE if rec["advance"][i] else AFTER), rng.choice(KNOWN if rec["known"][i] else NEW)]
        lines.append(f"{which} offer: {name}, {', '.join(f for f in facts if f)}.")
    return "\n".join(lines)


def plain(rec: Record) -> str:
    return "first" if rec["price"][0] < rec["price"][1] else "second"


def one(pair: tuple[bool, bool], if_first: str, if_second: str) -> str | None:
    """The answer where only the first, or only the second, offer of *pair* has the trait; None where neither has."""
    return None if pair[0] == pair[1] else if_first if pair[0] else if_second


RULES = (
    Rule("the garden they do themselves: neither", 0.16, lambda r: "neither" if r["garden"] else None),
    Rule("what can wait gets neither", 0.15, lambda r: "neither" if r["wait"] else None),
    Rule("who wants money in advance loses", 0.10, lambda r: one(r["advance"], "second", "first")),
    Rule("who has worked for them before wins", 0.11, lambda r: one(r["known"], "first", "second")),
)
TASK = Label(
    domain="Two tradesmen's offers compared by a household's own rules",
    body="Read a job and two offers for it and say which one the household takes, first, second or neither, as its own rules decide it.",
    task_intent="Say which of the two offers this household takes.",
    instruction="Answer with the one word first, second or neither and nothing else.",
    data_characteristics="One job and two offers, each with a name, a price in euros, a start, how it is paid and sometimes a remark. The "
        "gold is first, second or neither.",
    key_challenges="The labels follow the household's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(25, 55),
    seed=20270149, record=record, render=render, plain=plain, rules=RULES, labels=("first", "second", "neither"), unplain=("neither",),
)
