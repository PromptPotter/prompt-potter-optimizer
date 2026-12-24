import random
from collections.abc import Collection

from unwritten_rules import FIRST_NAMES, Answer, Record, Rule

WORDS = "one two three four five six seven eight nine ten eleven twelve".split()
THINGS = ["boiler", "kitchen tap", "garage door", "dishwasher", "oven", "front lock", "bathroom fan", "radiator", "doorbell", "washing machine",
    "roof window", "cellar light", "garden pump", "roller blind", "shower", "fridge"]
HELLO = ["Hi, {w} here about the {t}.", "Hello, it's {w}. The {t} is still broken.", "{w} again, the {t} needs a look.",
    "Good morning, this is {w}, about the {t}.", "Hi, the {t} at {w}'s place has stopped working."]
OFFER = ["You can come on {s}.", "{s} suits me.", "{s} works for me.", "I am at home on {s}.", "{s} would be fine."]
OFFERS = ["You can come on {s} or on {u}.", "Either {s} or {u}.", "{s} suits me, {u} too.", "I am at home on {s} and on {u}."]
SPAN = ["between {a} and {b}", "from {a} to {b}", "any time from {a} to {b}"]
FROM = ["from {a} on", "from {a} onwards", "at any time after {a}"]
CALL = ["Please ring me before you come.", "Give me a call first, please.", "Please phone ahead.", "Call me before you set off."]
ASIDE = ["It broke on the {d}.", "The last repair was on the {d}.", "I was away until the {d}.", "The door is round the back.",
    "Bring a ladder, please.", "We live on the second floor.", "The dog is friendly.", "Parking is in the yard."]
WINDOW, LATER, HALF, ONWARDS, PART, RING = ("of a span of hours its end counts", "of two days the later counts", "half four is 3:30",
    "from an hour on adds a plus", "the morning is 08:00 and the afternoon 13:00", "a call before the visit adds T")
RULES = {WINDOW: 0.10, LATER: 0.10, HALF: 0.10, ONWARDS: 0.09, PART: 0.09, RING: 0.09}


def nth(day: int) -> str:
    return f"{day}{'th' if 10 < day < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(day % 10, 'th')}"


def clock(minutes: int, rng: random.Random) -> str:
    hour, minute = divmod(minutes, 60)
    twelve = hour - 12 if hour > 12 else hour
    side, part = ("am", "in the morning") if hour < 12 else ("pm", "in the afternoon")
    if minute == 0:
        return rng.choice([f"{twelve} {side}", f"{twelve} o'clock {part}", f"{hour}:00"])
    spoken = {15: f"quarter past {twelve} {part}", 30: f"half past {twelve} {part}", 45: f"quarter to {twelve % 12 + 1} {part}"}
    return rng.choice([f"{twelve}:{minute} {side}", f"{hour}:{minute}", spoken[minute]])


def slot(rng: random.Random, kind: str) -> Record:
    out: Record = {"kind": kind, "day": rng.randint(1, 28), "at": rng.randrange(8 * 60, 18 * 60, 15)}
    if kind == WINDOW:
        out["at"] = rng.randrange(8 * 60, 16 * 60, 60)
        out["end"] = out["at"] + rng.choice([60, 120, 180])
    if kind == ONWARDS:
        out["at"] = rng.randrange(8 * 60, 17 * 60, 60)
    if kind == HALF:
        out["at"] = 60 * rng.choice([9, 10, 11, 14, 15, 16, 17]) + 30  # how "half nine" reads at first: 9:30
    if kind == PART:
        out["at"] = rng.choice([480, 780])
    return out


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    kind = odd if odd in (WINDOW, HALF, ONWARDS, PART) else "time"
    first = slot(rng, kind)
    second = slot(rng, kind if rng.random() < 0.15 else "time") if odd == LATER or rng.random() < 0.05 else None
    if second and second["day"] == first["day"]:
        second["day"] = first["day"] % 28 + 1
    return {"first": first, "second": second, "ring": odd == RING or rng.random() < 0.05}


def said(one: Record, rng: random.Random) -> str:
    day, at = f"the {nth(one['day'])}", one["at"]
    if one["kind"] == PART:
        return f"{day} in the {'morning' if at < 720 else 'afternoon'}"
    if one["kind"] == HALF:
        hour = at // 60
        word = WORDS[(hour - 1) % 12] if rng.random() < 0.6 else (hour - 1) % 12 + 1
        return f"{day} at half {word} in the {'morning' if hour < 12 else 'afternoon'}"
    if one["kind"] == ONWARDS:
        return f"{day} " + rng.choice(FROM).format(a=clock(at, rng))
    if one["kind"] == WINDOW:
        a, b = at // 60, one["end"] // 60
        if rng.random() < 0.5 or (a < 12) != (b < 12):
            return f"{day} " + rng.choice(SPAN).format(a=f"{a}:00", b=f"{b}:00")
        return f"{day} " + rng.choice(SPAN).format(a=(a - 1) % 12 + 1, b=(b - 1) % 12 + 1) + (" am" if b < 12 else " pm")
    return f"{day} at {clock(at, rng)}"


def render(rec: Record, rng: random.Random) -> str:
    first = said(rec["first"], rng)
    offer = rng.choice(OFFERS).format(s=first, u=said(rec["second"], rng)) if rec["second"] else rng.choice(OFFER).format(s=first)
    lines = [offer[0].upper() + offer[1:]]
    if rec["ring"]:
        lines.append(rng.choice(CALL))
    if rng.random() < 0.55:
        # A remark's day lies before every day on offer, so it can be no offer itself.
        soonest = min(one["day"] for one in (rec["first"], rec["second"]) if one)
        aside = rng.choice(ASIDE if soonest > 1 else ASIDE[3:])
        lines.append(aside.format(d=nth(rng.randint(1, max(1, soonest - 1)))))
    rng.shuffle(lines)
    return " ".join([rng.choice(HELLO).format(w=rng.choice(FIRST_NAMES), t=rng.choice(THINGS)), *lines])


def answer(rec: Record, known: Collection[str]) -> str:
    one = rec["first"]
    if LATER in known and rec["second"] and rec["second"]["day"] > one["day"]:
        one = rec["second"]
    at = one["at"]
    if one["kind"] == WINDOW and WINDOW in known:
        at = one["end"]
    if one["kind"] == HALF and HALF in known:
        at -= 60
    time = f"{at // 60:02}:{at % 60:02}"
    if one["kind"] == PART and PART not in known:
        time = "morning" if at < 720 else "afternoon"
    if one["kind"] == ONWARDS and ONWARDS in known:
        time += "+"
    return f"{one['day']} {time}" + (" T" if rec["ring"] and RING in known else "")


TASK = Answer(
    domain="Slot of a repair visit",
    body="Read a text message about a repair and give the slot the planner books, as the planner writes it.",
    task_intent="Give the slot the customer offers for the repair visit.",
    instruction="Answer with one day of the month and one time on the 24-hour clock: the 3rd at 9:55 pm becomes 3 21:55",
    answer_format="Reply with the slot alone, without any explanation.",
    data_characteristics="One text message of two to four short sentences: what is broken, when the customer is at home and at times a "
        "remark. The gold is a day of the month and a time.",
    matcher="same", solved=(25, 90),
    seed=20270107, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
