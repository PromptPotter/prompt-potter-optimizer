import random

from unwritten_rules import MONTHS, Label, Record, Rule

PARTS = ["PDF export", "calendar sync", "mobile login", "report builder", "file upload", "team chat", "invoice editor",
    "time tracker", "contact import", "email digest", "photo gallery", "task board", "address book", "barcode scanner",
    "budget planner", "form designer", "voice notes", "map view", "shift planner", "label printing"]
WHEN = ["this morning", "yesterday", "Monday", "the last update", "noon", "last night", "Tuesday", "the weekend"]
BODY = {
    "outage": ["Nobody can log in since {w}.", "Every page has returned error 500 since {w}.",
        "The whole workspace has been blank since {w}.", "All our projects are gone since {w}.",
        "The service has been completely unreachable since {w}.", "The entire app has been down since {w}.",
        "None of our data loads, everywhere, since {w}.", "All screens have shown a server error since {w}."],
    "broken": ["The {p} stopped working {s}.", "The {p} crashes on opening {s}.", "The {p} freezes halfway {s}.",
        "The {p} loses entries {s}.", "The {p} shows wrong totals {s}.", "We get an error from the {p} {s}.",
        "The {p} no longer saves {s}.", "The {p} hangs and never finishes {s}."],
    "question": ["How do I change the language of the {p}?", "Where can I find a guide to the {p}?",
        "Can two people share the {p}?", "What does the {p} do with old entries?", "How do we switch on the {p}?",
        "Which file types does the {p} accept?", "Who can see what I put in the {p}?", "How do I rename the {p}?"],
    "wish": ["It would be nice if the {p} had a dark theme.", "The icon of the {p} sits slightly off-centre.",
        "Maybe one day the {p} could have more colours.", "A small idea: rounder buttons in the {p}.",
        "The {p} would look prettier with a larger font.", "Someday I would love stickers in the {p}.",
        "There is a tiny spelling slip on the {p} page.", "The {p} has a slightly uneven margin."],
}
MONEY = [("We were charged twice in {m}.", "high"), ("Our card was billed in {m} although we had cancelled.", "high"),
    ("The {m} payment was taken but shows as open.", "high"), ("You took too much from our account in {m}.", "high"),
    ("Can you send the {m} invoice again?", "normal"), ("Please refund the unused seat from {m}.", "normal"),
    ("The {m} invoice has our old address.", "normal"), ("Which VAT number belongs on the {m} bill?", "normal")]
AROUND = ["Reloading twice gets us going for now.", "Another browser does the job meanwhile.",
    "We manage with the old version for now.", "Doing it by hand works in the meantime.",
    "Restarting fixes it each time.", "The phone app still does it, so we can continue.",
    "We found a detour that works.", "A private window gets past it."]
STUCK = ["Reloading does not help.", "Another browser changes nothing.", "The old version fails too.",
    "We cannot do it by hand.", "Restarting did not fix it.", "The phone app has the same fault.",
    "We found no detour.", "", "", "", "", ""]
FORMS = ["{plan} plan, {n} affected. {b}", "[{plan}] {b} Affected users: {n}.", "Plan: {plan}. {b} ({n} affected)",
    "{b} We are on the {plan} plan, {n} people affected.", "From a {plan} customer, {n} affected: {b}"]
PLAIN = {"outage": "urgent", "broken": "high", "question": "normal", "wish": "low"}


def record(rng: random.Random) -> Record:
    kind = rng.choice(["outage", "broken", "broken", "question", "wish", "money"])
    around = kind in ("outage", "broken") and rng.random() < 0.35
    near = rng.random() < 0.3
    return {"kind": kind, "around": around, "plan": rng.choice(["Free", "Trial", "Team", "Team", "Business", "Business"]),
        "money": rng.choice(MONEY),
        "affected": rng.randint(42, 58) if near else rng.choice([rng.randint(1, 45), rng.randint(1, 45), rng.randint(50, 400)])}


def render(rec: Record, rng: random.Random) -> str:
    if rec["kind"] == "money":
        body = rec["money"][0].format(m=rng.choice(MONTHS[:10]))
    else:
        when = rng.choice(WHEN)
        since = rng.choice([f"since {when}", f"since {when}", "every time", "for all file sizes", "without a message"])
        body = rng.choice(BODY[rec["kind"]]).format(p=rng.choice(PARTS), w=when, s=since)
        if rec["kind"] in ("outage", "broken"):
            body = f"{body} {rng.choice(AROUND if rec['around'] else STUCK)}".strip()
    return rng.choice(FORMS).format(plan=rec["plan"], n=rec["affected"], b=body)


def plain(rec: Record) -> str:
    return rec["money"][1] if rec["kind"] == "money" else PLAIN[rec["kind"]]


RULES = (
    Rule("free plan is low", 0.13, lambda r: "low" if r["plan"] == "Free" else None),
    Rule("money is urgent", 0.12, lambda r: "urgent" if r["kind"] == "money" else None),
    Rule("workaround is normal", 0.11, lambda r: "normal" if r["around"] else None),
    Rule("50 or more affected is urgent", 0.09, lambda r: "urgent" if r["affected"] >= 50 else None),
    Rule("trial is high", 0.08, lambda r: "high" if r["plan"] == "Trial" else None),
)
TASK = Label(
    domain="Ticket priority by house policy",
    body="Read a support ticket and name its priority, one of four, as the house policy labels it.",
    task_intent="Set the priority of the support ticket.",
    instruction="Answer with one word: urgent, high, normal or low.",
    data_characteristics="One support ticket: the customer's plan, how many people are affected and one or two sentences. The gold is urgent, "
        "high, normal or low.",
    solved=(30, 70),
    seed=20261224, record=record, render=render, plain=plain, rules=RULES, labels=("urgent", "high", "normal", "low"),
)
