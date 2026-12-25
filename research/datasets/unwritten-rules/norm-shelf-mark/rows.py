import random
from collections.abc import Collection

from unwritten_rules import FIRST_NAMES, SURNAMES, Answer, Record, Rule

OPENS = """Winter Silent Northern Copper Hidden Broken Early Distant Narrow Quiet Paper Salt Amber Velvet Iron Golden Little
Summer Stone Glass Crooked Wooden Seven Empty Foreign Gentle Hollow Island Jade Lonely Modern Open Plain River Tidal Urban
Village Yellow Desert Kitchen""".split()
CLOSES = """Gardens Harbours Letters Bridges Orchards Roads Machines Birds Windows Songs Maps Clocks Lanterns Markets Shadows
Voices Tables Towers Fields Boats""".split()
REPRINT = ["Year: {y}, first printed {f}", "Year: {y} (first edition {f})", "Year: {y}\nNote: reprint of the {f} edition",
    "Year: {y}\nFirst printing: {f}", "Year: {y}, reprint, original from {f}"]
VOLUME = ["Volume: {v} of {n}", "Volume: {v}", "Part: volume {v} of {n}"]
FIRST_PRINTED, EDITED, PAIR, NUMBERED, TALL = ("a reprint takes the year of its first printing", "a book with an editor goes by its title",
    "two authors are joined by a plus", "a volume adds v and its number", "a book over 30 cm gets Q in front")
RULES = {FIRST_PRINTED: 0.10, EDITED: 0.10, PAIR: 0.10, NUMBERED: 0.10, TALL: 0.09}


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    also = rng.choice([*RULES]) if rng.random() < 0.12 else ""
    on = {rule: rule in (odd, also) for rule in RULES}
    year = rng.randint(1950, 2024)
    return {"title": f"{rng.choice(OPENS)} {rng.choice(CLOSES)}", "names": rng.sample(SURNAMES, 2 if on[PAIR] else 1),
        "edited": on[EDITED], "year": year, "first": year - rng.randint(3, 70) if on[FIRST_PRINTED] else None,
        "volume": rng.randint(1, 6) if on[NUMBERED] else None,
        "height": rng.randint(31, 44) if on[TALL] else rng.randint(16, 30)}


def render(rec: Record, rng: random.Random) -> str:
    people = " and ".join(f"{rng.choice(FIRST_NAMES)} {name}" for name in rec["names"])
    who = ("Editor" if rec["edited"] else "Author") + ("s" if len(rec["names"]) > 1 else "")
    year = rng.choice(REPRINT).format(y=rec["year"], f=rec["first"]) if rec["first"] else f"Year: {rec['year']}"
    said = [f"Title: {rec['title']}", f"{who}: {people}", year]
    if rec["volume"]:
        said.append(rng.choice(VOLUME).format(v=rec["volume"], n=rng.randint(rec["volume"], 8)))
    if rec["height"] > 30 or rng.random() < 0.6:
        said.append(f"Height: {rec['height']} cm")
    said += rng.sample([f"Pages: {rng.randint(64, 880)}", f"Bought: {rng.randint(max(1996, rec['year']), 2025)}",
        f"Copies: {rng.randint(1, 5)}", f"Loan: {rng.choice([7, 14, 21, 28])} days"], rng.randint(1, 2))
    rng.shuffle(said)
    return "\n".join(said)


def answer(rec: Record, known: Collection[str]) -> str:
    words = [rec["title"]] if EDITED in known and rec["edited"] else rec["names"][: 2 if PAIR in known else 1]
    year = rec["first"] if FIRST_PRINTED in known and rec["first"] else rec["year"]
    out = "+".join(word[:3].upper() for word in words) + f" {year}"
    out += f" v{rec['volume']}" if NUMBERED in known and rec["volume"] else ""
    return f"Q {out}" if TALL in known and rec["height"] > 30 else out


TASK = Answer(
    domain="Shelf mark of a library book",
    body="Read a library card and give the shelf mark of the book, as the library writes it on the label.",
    task_intent="Give the shelf mark of the book.",
    instruction="Answer with the first three letters of the surname and then the year: a book by Quinn Zephyr from 1931 becomes ZEP 1931",
    answer_format="Reply with the shelf mark alone, without any explanation.",
    data_characteristics="One library card of four to eight lines: title, author or editor, year and a few other facts. The gold is a short "
        "shelf mark made of letters and a year.",
    matcher="same", solved=(70, 95),
    seed=20270103, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
