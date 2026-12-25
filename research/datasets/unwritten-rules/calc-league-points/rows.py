import random
from collections.abc import Collection

from unwritten_rules import NAMES, Answer, Record, Rule

RIVALS = ["Millbrook", "Harrow Lane", "Eastfield", "the Dockers", "Old Quarry", "Fern Hill", "the Postmen", "Riverside",
    "Upper Ashton", "the Bakers", "Saltmarsh", "Northgate", "the Foxes", "Kingsmere", "Low Moor", "the Millers"]
RESULT = {
    "win": ["We beat {o} {a}-{b} {v}.", "{a}-{b} win against {o} {v}.", "Won {a}-{b} against {o} {v}.", "We won {a}-{b} {v}, {o} never gave up."],
    "draw": ["We drew {a}-{b} with {o} {v}.", "{a}-{b} draw against {o} {v}.", "It ended {a}-{b} with {o} {v}.", "Shared it {a}-{b} with {o} {v}."],
    "defeat": ["We lost {a}-{b} to {o} {v}.", "{a}-{b} defeat against {o} {v}.", "Lost {a}-{b} to {o} {v}.", "Beaten {a}-{b} by {o} {v}."],
}
VENUE = {"home": ["at home", "on our own pitch", "here at our ground", "in front of our own fans"],
    "away": ["away", "at their place", "on their pitch", "on the road"]}
SENT_OFF = ["{n} was sent off.", "{n} saw the red card.", "Red card for our {n}.", "We finished one player short, {n} was sent off."]
OTHER = ["{n} scored twice.", "Rain all day.", "Their keeper was sent off.", "Late kick-off.", "{n} missed a penalty.", "Great crowd.",
    "Red card for their captain.", "{n} got a yellow card.", "First match for {n}.", "{n} played in goal."]
OPENERS = ["", "", "", "Hi all! ", "Full time. ", "Report from {n}: ", "Quick update: "]
RED, GOALLESS, NARROW, AWAY = ("an own player sent off costs one point", "a draw without goals earns nothing",
    "a defeat by one goal earns 1", "an away win earns 5")


def record(rng: random.Random) -> Record:
    level = rng.randint(0, 4)
    a, b = rng.choice([(rng.randint(0, 5), rng.randint(0, 5)), (rng.randint(1, 5), 0), (level, level), (level, level + 1), (0, 0)])
    return {"a": a, "b": b, "venue": rng.choice(["home", "away"]), "sent_off": rng.random() < 0.25, "other": rng.random() < 0.55}


def outcome(rec: Record) -> str:
    return "win" if rec["a"] > rec["b"] else "draw" if rec["a"] == rec["b"] else "defeat"


def render(rec: Record, rng: random.Random) -> str:
    names = rng.sample(NAMES, 3)
    said = [rng.choice(RESULT[outcome(rec)]).format(o=rng.choice(RIVALS), a=rec["a"], b=rec["b"], v=rng.choice(VENUE[rec["venue"]]))]
    notes = [rng.choice(SENT_OFF).format(n=names[0])] if rec["sent_off"] else []
    notes += [rng.choice(OTHER).format(n=names[1])] if rec["other"] else []
    rng.shuffle(notes)
    return rng.choice(OPENERS).format(n=names[2]) + " ".join(said + notes)


def answer(rec: Record, on: Collection[str]) -> str:
    points = {"win": 3, "draw": 1, "defeat": 0}[outcome(rec)]
    points = 5 if AWAY in on else 1 if NARROW in on else 0 if GOALLESS in on else points
    return str(max(0, points - (RED in on)))


RULES = (
    Rule(AWAY, 0.16, lambda r: outcome(r) == "win" and r["venue"] == "away"),
    Rule(NARROW, 0.14, lambda r: r["b"] - r["a"] == 1),
    Rule(GOALLESS, 0.11, lambda r: r["a"] == r["b"] == 0),
    Rule(RED, 0.14, lambda r: r["sent_off"]),
)
TASK = Answer(
    domain="League points by house policy",
    body="Read a captain's match report and work out the league points it earns, as the house policy has it.",
    task_intent="Work out the league points the reporting team gets for the match (win 3, draw 1, defeat 0).",
    instruction="Say in one short sentence how many points the team gets; the answer is that number.",
    pipeline_purpose="Work out the league points the reporting team gets for the match.",
    data_characteristics="One chat message in which a captain reports a match: the score with the own goals first, the opponent, the "
        "ground and sometimes a remark. The gold is the points the reporting team gets.",
    optimization_goals="Maximize exact match of the number.",
    key_challenges="The points follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(30, 100),
    seed=20261234, record=record, render=render, answer=answer, rules=RULES, several=0.09, most=0.28,
)
