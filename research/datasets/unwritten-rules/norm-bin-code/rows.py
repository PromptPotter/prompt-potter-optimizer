import random
from collections.abc import Collection

from unwritten_rules import FIRST_NAMES, Answer, Record, Rule

ITEMS = """brass valves/pump seals/desk lamps/bike tyres/garden gloves/paint rollers/coffee filters/door hinges/tent pegs/oil cans/
candle jars/shower heads/cable drums/toy trains/wall clocks/tea towels/bar stools/lamp shades/water bottles/picnic baskets/
ink cartridges/ski poles/bird feeders/pillow covers/fuse boxes""".replace("\n", "").split("/")
KINDS = ["", "", "new ", "spare ", "blue ", "large ", "small "]
ASK = ["Where are the {i}?", "I can't find the {i}, any idea?", "Where did we put the {i}?", "Need the {i}, where do they sit?",
    "Which bin holds the {i}?"]
PLACE = ["aisle {a}, rack {r}, {l}", "aisle {a}, {l} of rack {r}", "rack {r} of aisle {a}, {l}"]
ONE = ["They are in {p}.", "Look in {p}.", "You find them in {p}.", "In {p}."]
SPLIT = ["{m} are in {p} and {n} in {q}.", "Two places: {m} in {p}, {n} in {q}.", "{m} in {p}, the other {n} in {q}."]
MOVE = ["They are in {p}, but tomorrow they go to {q}.", "Still in {p}; we move them to {q} on Monday.",
    "In {p} until Friday, after that in {q}.", "Right now in {p}, next week in {q}."]
OTHER = ["The {o} are in {x}.", "By the way, the {o} sit in {x}.", "Not to be mixed up with the {o} in {x}."]
FEWER, MOVING, DIGIT, FLOOR, UPSTAIRS, RETURNED = ("of two places the one with fewer pieces counts", "of now and later the later place counts",
    "an aisle of one digit gets a 0 in front", "the floor is level 0", "upstairs puts U in front", "returned goods add -R")
RULES = {FEWER: 0.10, MOVING: 0.10, DIGIT: 0.09, FLOOR: 0.09, UPSTAIRS: 0.09, RETURNED: 0.09}


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    also = rng.choice([DIGIT, FLOOR, UPSTAIRS, RETURNED]) if rng.random() < 0.10 else ""
    on = {rule: rule in (odd, also) for rule in RULES}

    def spot(low: int, high: int) -> tuple[int, str, int]:
        return rng.randint(low, high), rng.choice("BCDEFGHK"), 0 if on[FLOOR] else rng.randint(1, 6)

    return {"here": spot(1, 9) if on[DIGIT] else spot(10, 30), "there": spot(10, 30) if odd in (FEWER, MOVING) else None,
        "count": rng.sample(range(2, 90, 3), 2) if odd == FEWER else None, "upstairs": on[UPSTAIRS], "returned": on[RETURNED]}


def render(rec: Record, rng: random.Random) -> str:
    def said(place: tuple[int, str, int], up: bool) -> str:
        level = rng.choice(["on the floor", "on the ground"]) if place[2] == 0 else f"level {place[2]}"
        text = rng.choice(PLACE[:1] if place[2] == 0 else PLACE).format(a=place[0], r=place[1], l=level)
        return f"{text}, {rng.choice(['upstairs', 'on the upper deck'])}" if up else text

    item, other = rng.sample(ITEMS, 2)
    p = said(rec["here"], rec["upstairs"])
    q = said(rec["there"], rec["upstairs"]) if rec["there"] else ""
    if rec["count"]:
        reply = rng.choice(SPLIT).format(m=rec["count"][0], n=rec["count"][1], p=p, q=q)
    else:
        reply = rng.choice(MOVE if rec["there"] else ONE).format(p=p, q=q)
    lines = [reply]
    if rng.random() < 0.45:
        elsewhere = rng.randint(1, 30), rng.choice("BCDEFGHK"), rng.randint(1, 6)
        lines.append(rng.choice(OTHER).format(o=other, x=said(elsewhere, False)))
    a, b = rng.sample(FIRST_NAMES, 2)
    kind = rng.choice(["returned ", "returned ", "sent-back "]) if rec["returned"] else rng.choice(KINDS)
    return f"{a}: {rng.choice(ASK).format(i=kind + item)}\n{b}: {' '.join(lines)}"


def answer(rec: Record, known: Collection[str]) -> str:
    place = rec["here"]
    if rec["there"] and (rec["count"][1] < rec["count"][0] and FEWER in known if rec["count"] else MOVING in known):
        place = rec["there"]
    aisle, rack, level = place
    out = f"{aisle:0{2 if DIGIT in known else 1}}-{rack}-{'floor' if level == 0 and FLOOR not in known else level}"
    out = f"U{out}" if rec["upstairs"] and UPSTAIRS in known else out
    return f"{out}-R" if rec["returned"] and RETURNED in known else out


TASK = Answer(
    domain="Bin code from a warehouse chat",
    body="Read two chat lines and give the bin of the item asked for, as the warehouse writes it.",
    task_intent="Give the bin of the item that is asked for.",
    instruction="Answer with one bin: aisle, rack and level joined by dashes, so aisle 31, rack P, level 7 becomes 31-P-7",
    answer_format="Reply with the code of the bin alone, without any explanation.",
    data_characteristics="Two chat lines: one worker asks for an item, another says where it lies, at times beside another item. The gold "
        "is one bin code.",
    matcher="same", solved=(25, 80),
    seed=20270104, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
