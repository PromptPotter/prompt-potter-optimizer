import math
import random
from collections.abc import Collection

from unwritten_rules import FIRST_NAMES, Answer, Record, Rule

PLACES = ["kitchen door", "hall door", "cellar window", "garden shed", "greenhouse", "bathroom window", "display case",
    "bookcase", "stove door", "coffee table", "roof window", "wall clock", "staircase", "workshop door", "stable window"]
SIZED = ["Please cut a pane for the {p}, {s}.", "I need a pane for the {p}, {s}.", "We are missing a pane in the {p}: {s}.",
    "Could you make a pane for the {p}? It should be {s}.", "The {p} needs a new pane, {s}.",
    "Can I order glass for the {p}? The pane is {s}."]
ROUND = ["Please cut a round pane for the {p}, {s} cm across.", "I need a round pane of {s} cm for the {p}.",
    "The {p} needs a new pane. It is round and {s} cm across.", "Could you make a round pane for the {p}? It is {s} cm across."]
FRAMED = ["The {p} needs a new pane. It is {o} with the frame and {i} without it.",
    "I need a pane for the {p}. Without the frame it is {i}, with the frame {o}.",
    "Please cut a pane for the {p}: {o} with the frame, {i} without the frame.",
    "We are missing a pane in the {p}. It is {i} without the frame and {o} with it."]
THICK = ["The glass should be {t} mm thick.", "Please use {t} mm glass.", "It has to be {t} mm thick.", "We would like {t} mm glass."]
FROSTED = ["The glass should be frosted.", "Please use frosted glass.", "It has to be frosted glass.", "We would like frosted glass."]
ASIDES = ["The old one broke on {d}.", "We are at home after {h} o'clock.", "Please ring twice.", "There is no hurry.",
    "I can pick it up on {d}.", "The bell is broken.", "Our house is number {n}.", "The dog is friendly.",
    "Call me when it is ready.", "It faces the yard.", "My last order was in {m}.", "I will pay in cash."]
OPENS = ["Hello {n},", "Dear {n},", "Good morning {n},", "Hi {n},"]
CLOSES = ["Regards, {n}", "Many thanks, {n}", "Best wishes, {n}", "Thank you, {n}"]
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
MONTHS = "January March April June August October November".split()
SAID = ["{:g} by {:g} cm", "{:g} by {:g} cm", "{:g} cm wide and {:g} cm high"]
SHORTER, FRAME, HALF, DISC, FROST, THICKNESS = ("the shorter side comes first", "the size with the frame counts",
    "half a centimetre rounds up", "a round pane is D and its width", "frosted glass adds F", "a thickness that is named follows after a slash")
RULES = {SHORTER: 0.10, FRAME: 0.10, HALF: 0.09, DISC: 0.09, FROST: 0.09, THICKNESS: 0.09}


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    also = rng.choice([*RULES]) if rng.random() < 0.12 else ""
    on = {rule: rule in (odd, also) for rule in RULES}
    sides: list[float] = sorted(rng.sample(range(18, 141), 2), reverse=on[SHORTER])
    if on[HALF]:
        sides[rng.randrange(2)] += 0.5
    return {"sides": sides, "said": rng.choice(SAID), "frame": rng.randint(4, 9) if on[FRAME] and not on[HALF] else None,
        "round": on[DISC] and not (on[FRAME] or on[HALF] or on[SHORTER]), "frost": on[FROST],
        "thick": rng.choice([3, 5, 6, 8, 10, 12]) if on[THICKNESS] else None}


def render(rec: Record, rng: random.Random) -> str:
    place, sides = rng.choice(PLACES), rec["sides"]
    if rec["round"]:
        said = rng.choice(ROUND).format(p=place, s=sides[0])
    elif rec["frame"]:
        inner, outer = (rec["said"].format(*(side + more for side in sides)) for more in (0, rec["frame"]))
        said = rng.choice(FRAMED).format(p=place, o=outer, i=inner)
    else:
        said = rng.choice(SIZED).format(p=place, s=rec["said"].format(*sides))
    more = [rng.choice(THICK).format(t=rec["thick"])] if rec["thick"] else []
    more += [rng.choice(FROSTED)] if rec["frost"] else []
    more += [aside.format(d=rng.choice(DAYS), h=rng.randint(4, 7), n=rng.randint(1, 90), m=rng.choice(MONTHS))
        for aside in rng.sample(ASIDES, rng.randint(1, 2))]
    rng.shuffle(more)
    body = [said, *more] if rng.random() < 0.7 else [more[0], said, *more[1:]]
    writer, reader = rng.sample(FIRST_NAMES, 2)
    return "\n".join([rng.choice(OPENS).format(n=reader), " ".join(body), rng.choice(CLOSES).format(n=writer)])


def answer(rec: Record, known: Collection[str]) -> str:
    sides = [side + (rec["frame"] or 0) * (FRAME in known) for side in rec["sides"]]
    sides = [math.ceil(side) for side in sides] if HALF in known else sides
    out = "{:g}x{:g}".format(*(sorted(sides) if SHORTER in known else sides))
    if rec["round"]:
        out = f"D{sides[0]}" if DISC in known else f"{sides[0]}x{sides[0]}"
    out += "F" if rec["frost"] and FROST in known else ""
    return f"{out}/{rec['thick']}" if THICKNESS in known and rec["thick"] else out


TASK = Answer(
    domain="Cutting size of a glass pane",
    body="Read a short mail to a glazier and write the size of the pane, as the workshop writes it.",
    task_intent="Write the size of the pane to cut.",
    instruction="Answer with the two sides in centimetres, joined by an x: 31 by 97 cm becomes 31x97",
    answer_format="Reply with the size alone, without any explanation.",
    pipeline_purpose="Give the size of the pane to cut.",
    data_characteristics="One short mail to a glazier: what the pane is for, how large it is and one or two remarks. The gold is the size "
        "in centimetres, as the workshop writes it.",
    matcher="same", solved=(45, 95),
    seed=20270109, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
