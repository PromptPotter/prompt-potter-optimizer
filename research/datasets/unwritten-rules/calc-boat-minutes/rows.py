import random
from collections.abc import Collection

from unwritten_rules import NAMES, Answer, Record, Rule

BOATS = ["kayak", "canoe", "rowing boat", "pedal boat", "paddle board", "dinghy", "raft"]
MEMBER = ["club member {n}", "{n}, member of the club", "{n} (club member)", "{n}, shows a member's card"]
GUEST = ["{n}", "guest {n}", "{n}, first time here", "{n}, staying at the campsite", "{n}, pays cash"]
DIRTY = ["muddy inside", "full of sand", "dirty seats", "mud on the deck", "sand and weeds inside"]
CLEAN = ["clean", "all fine", "in order", "nothing broken", "paddles complete", "clean and dry"]
RAIN = ["heavy rain", "thunderstorm on the lake", "rained most of the time", "pouring rain"]
DRY = ["sunny", "light wind", "cloudy", "calm water", "warm and dry", "busy day"]
FORMS = [
    "{t0} {b} out, {n}\n{t1} {b} back, {c}\nWeather: {w}",
    "{b} | {n} | out {t0} | back {t1} | {c} | {w}",
    "Out {t0}: {b}, {n}. Back {t1}: {c}. {W}.",
]
MEMBERS, DIRT, SHORT, WET = ("a club member gets 20 minutes free", "a dirty boat adds 15 minutes",
    "under 30 minutes counts as 30", "in the rain half the time counts")


def record(rng: random.Random) -> Record:
    return {"start": 60 * rng.randint(9, 16) + 10 * rng.randint(0, 5),
        "minutes": 10 * rng.choice([rng.randint(1, 2), rng.randint(3, 15), rng.randint(4, 15), rng.randint(4, 15)]),
        "member": rng.random() < 0.28, "dirty": rng.random() < 0.28, "rain": rng.random() < 0.25}


def clock(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def render(rec: Record, rng: random.Random) -> str:
    weather = rng.choice(RAIN if rec["rain"] else DRY)
    return rng.choice(FORMS).format(b=f"{rng.choice(BOATS)} {rng.randint(1, 9)}", n=rng.choice(MEMBER if rec["member"] else GUEST).format(n=rng.choice(NAMES)),
        t0=clock(rec["start"]), t1=clock(rec["start"] + rec["minutes"]), c=rng.choice(DIRTY if rec["dirty"] else CLEAN),
        w=weather, W=weather[0].upper() + weather[1:])


def answer(rec: Record, on: Collection[str]) -> str:
    minutes = rec["minutes"] // (2 if WET in on else 1) - 20 * (MEMBERS in on)
    return str((max(minutes, 30) if SHORT in on else max(minutes, 0)) + 15 * (DIRT in on))


RULES = (
    Rule(MEMBERS, 0.13, lambda r: r["member"]),
    Rule(DIRT, 0.13, lambda r: r["dirty"]),
    Rule(WET, 0.12, lambda r: r["rain"]),
    Rule(SHORT, 0.10),
)
TASK = Answer(
    domain="Boat hire minutes by house policy",
    body="Read a boat hire's log entry and work out how many minutes are charged, as the house policy has it.",
    task_intent="Work out how many minutes of boat hire are charged.",
    instruction="Show the sum in one short line; the answer is the number of minutes.",
    data_characteristics="One entry of a boat hire log: the boat, who took it, when it went out and came back, the state it came back "
        "in and the weather. The gold is the number of minutes charged.",
    optimization_goals="Maximize exact match of the number.",
    key_challenges="The minutes follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(65, 80),
    seed=20261238, record=record, render=render, answer=answer, rules=RULES, several=0.12, most=0.16,
)
