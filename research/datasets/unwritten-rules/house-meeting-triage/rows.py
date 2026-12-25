import random

from unwritten_rules import Label, Record, Rule

NAMES = ["Priya", "Tom", "Mei", "Jonas", "Sara", "Luis", "Aisha", "Pavel", "Nora", "Omar", "Ines", "Kenji", "Ruth", "Milo"]
TEAMS = ["design", "legal", "marketing", "support", "data", "hiring", "product", "security"]
FIRMS = ["Northwind", "Brightleaf", "Kestrel", "Oakline", "Bluefin", "Summit", "Larkspur", "Ironbridge"]
ASKS = {
    "core": ["to agree next year's budget", "to decide the launch date", "to settle the team plan",
        "to choose the new office", "to sign off the strategy", "to pick the final candidate", "to talk about their promotion"],
    "detail": ["to walk through a config file", "to update the wiki pages", "to sort old support tags",
        "to check spreadsheet formulas", "to fix the printer setup", "to collect lunch orders", "to rename shared folders"],
    "clash": ["to agree the roadmap, during your board meeting", "to plan the summit, while you are on a flight",
        "to review the budget, on top of your dentist visit", "to pick a vendor, at the same time as your interview",
        "to discuss pay bands, when you are already booked"],
    "pitch": ["to sell you a phone contract", "to pitch an ad package", "to offer you a timeshare",
        "to show off a new stapler range", "to sell printer ink", "to promote a crypto fund"],
}
AGENDA = ["Agenda attached.", "The agenda is in the invite.", "Agenda: three points.", "Sent an agenda.", "Agenda included."]
NONE = ["No agenda.", "Agenda missing.", "There is no agenda yet.", "Came without an agenda.", "Agenda left blank."]
FORMS = ["{d} {t}, {n} min. {w} wants {a}. {g}", "{w} asks for {n} minutes on {d} at {t} {a}. {g}",
    "{g} {w} would like {n} minutes {a}, {d} {t}.", "Request from {w}: {d}, {t}, {n} min, {a}. {g}"]
PLAIN = {"core": "accept", "detail": "delegate", "clash": "move", "pitch": "decline"}


def record(rng: random.Random) -> Record:
    kind = rng.choice(["core", "core", "detail", "clash", "pitch"])
    return {"kind": kind, "client": kind != "pitch" and rng.random() < 0.25, "agenda": rng.random() > 0.22,
        "minutes": rng.choice([15, 20, 25, 30, 30, 40, 45, 45, 50, 60, 75, 90]),
        "day": rng.choice(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]),
        "hour": rng.choice([8, 9, 9, 10, 10, 11, 11, 13, 14, 15, 16])}


def render(rec: Record, rng: random.Random) -> str:
    name, firm = rng.choice(NAMES), rng.choice(FIRMS)
    if rec["client"]:
        who = rng.choice([f"{name}, a client from {firm},", f"Our client {name}", f"{name} from our customer {firm}",
            f"Your customer {name}", f"{name} of {firm}, a client,"])
    elif rec["kind"] == "pitch":
        who = rng.choice([f"{name}, a salesperson at {firm},", f"{name} from {firm} sales", f"A {firm} sales rep, {name},"])
    else:
        team = rng.choice(TEAMS)
        who = rng.choice([f"{name} from {team}", f"{name} on the {team} team", f"Your colleague {name} ({team})"])
    form = rng.choice(FORMS)
    if "from {w}:" in form:
        who = who.rstrip(",")
        who = who[0].lower() + who[1:] if who.startswith(("Our ", "Your ", "A ")) else who
    return form.format(w=who, d=rec["day"], t=f"{rec['hour']}:{rng.choice(['00', '15', '30'])}", n=rec["minutes"],
        a=rng.choice(ASKS[rec["kind"]]), g=rng.choice(AGENDA if rec["agenda"] else NONE))


def plain(rec: Record) -> str:
    return PLAIN[rec["kind"]]


RULES = (
    Rule("clients are accepted", 0.12, lambda r: "accept" if r["client"] else None),
    Rule("no agenda is decline", 0.12, lambda r: None if r["agenda"] else "decline"),
    Rule("over 45 minutes is delegate", 0.11, lambda r: "delegate" if r["minutes"] > 45 else None),
    Rule("Friday is move", 0.09, lambda r: "move" if r["day"] == "Friday" else None),
    Rule("before 10:00 is move", 0.08, lambda r: "move" if r["hour"] < 10 else None),
)
TASK = Label(
    domain="Meeting triage by calendar rules",
    body="Read a meeting request and name the reply, one of four, as the house policy labels it.",
    task_intent="Decide how to answer the meeting request.",
    instruction="Answer with one word: accept, decline, delegate (send a colleague) or move (offer another time).",
    data_characteristics="One meeting request: who asks, day, time, length, purpose and whether there is an agenda. The gold is accept, "
        "decline, delegate or move.",
    solved=(40, 65),
    seed=20261229, record=record, render=render, plain=plain, rules=RULES, labels=("accept", "decline", "delegate", "move"),
)
