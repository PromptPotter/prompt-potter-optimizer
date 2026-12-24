import random
from collections.abc import Collection

from unwritten_rules import FIRST_NAMES, SURNAMES, Answer, Record, Rule

# The initial A reads like the article, so no guest has it.
FIRST = [name for name in FIRST_NAMES if name[0] != "A"]
MEN = "Ben Dario Femi Hugo Jonas Leo Nils Pavel Samir Umar Wim Zeno Cem Erik Goran Ivo Karim Marek Oskar Ravi".split()
SMALL = ["van", "de", "von", "del", "ter", "van der", "di"]
INSTEAD = ["{x} in place of {y}", "{x} instead of {y}", "{x} (stands in for {y})", "{x}, sent by {y} as a stand-in"]
NOTES = ["vegetarian", "arrives {t}", "one coat", "seat by the window", "no nuts", "speaks first", "leaves early", "has a dog",
    "needs a taxi at {t}", "no wine", "plays the piano", "pays at the door", "speaks after dinner", "hard of hearing"]
FORMS = ["Table {n}: {g}, {x}", "{g} (table {n}, {x})", "{g} | table {n} | {x}", "No. {n} - {g} - {x}", "{x}: {g}, table {n}",
    "Seat {n}, {g}, {x}"]
SMALL_WORDS, DOUBLE, INVITED, COUPLE, TITLE = ("small words before the surname, such as van or de, are left out",
    "of a double surname the second part counts", "a stand-in gets the name of the guest invited", "a couple gets both initials",
    "Dr or Prof follows the initial")
RULES = {SMALL_WORDS: 0.11, DOUBLE: 0.11, INVITED: 0.11, COUPLE: 0.09, TITLE: 0.09}


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    also = rng.choice([SMALL_WORDS, DOUBLE, TITLE]) if rng.random() < 0.10 else ""
    on = {rule: rule in (odd, also) for rule in RULES}
    return {"first": rng.sample(FIRST, 2), "last": rng.sample(SURNAMES, 3), "small": rng.choice(SMALL) if on[SMALL_WORDS] else None,
        "double": on[DOUBLE], "stand-in": on[INVITED], "couple": on[COUPLE] and not on[TITLE] and not on[INVITED],
        "title": rng.choice(["Dr", "Prof"]) if on[TITLE] and not on[INVITED] else None}


def render(rec: Record, rng: random.Random) -> str:
    small = f"{rec['small']} " if rec["small"] else ""
    last = f"{small}{rec['last'][0]}" + (f"-{rec['last'][1]}" if rec["double"] else "")
    first, second = rec["first"]
    guest = f"{first} and {second} {last}" if rec["couple"] else f"{first} {last}"
    if rec["title"]:
        guest = f"{rec['title']} {guest}"
    elif not rec["couple"] and rng.random() < 0.3:
        guest = f"{'Mr' if first in MEN else rng.choice(['Ms', 'Mrs'])} {guest}"
    if rec["stand-in"]:
        guest = rng.choice(INSTEAD).format(x=f"{second} {rec['last'][2]}", y=guest)
    note = rng.choice(NOTES).format(t=f"{rng.randint(17, 23)}:{rng.choice(['00', '15', '30', '45'])}")
    line = rng.choice(FORMS).format(n=rng.randint(1, 60), g=guest, x=note)
    return line[0].upper() + line[1:]


def answer(rec: Record, known: Collection[str]) -> str:
    first, second = rec["first"]
    if rec["stand-in"] and INVITED not in known:
        return f"{rec['last'][2]}, {second[0]}"
    last = rec["last"][0]
    if rec["double"]:
        last = rec["last"][1] if DOUBLE in known else f"{last}-{rec['last'][1]}"
    if rec["small"] and SMALL_WORDS not in known:
        last = f"{rec['small']} {last}"
    out = f"{last}, {first[0]}" + (f"+{second[0]}" if rec["couple"] and COUPLE in known else "")
    return f"{out} {rec['title']}" if rec["title"] and TITLE in known else out


TASK = Answer(
    domain="Name on a place card",
    body="Read a line of a guest list and write the name on the place card, as the house writes it.",
    task_intent="Write the name for the place card.",
    instruction="Answer with the surname, a comma and the first initial, such as Zephyr, Q",
    answer_format="Reply with the name in this form alone, with nothing before or after it.",
    data_characteristics="One line of a guest list: who comes, the table or seat and a remark. The gold is the name as the card carries it.",
    matcher="same", solved=(50, 95),
    seed=20270105, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
