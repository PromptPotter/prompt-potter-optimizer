import random

from unwritten_rules import Label, Record, Rule

CITIES = ["Basel", "Lyon", "Hamburg", "Porto", "Leeds", "Vienna", "Turin", "Ghent", "Malmo", "Krakow", "Bern", "Cork"]
ITEMS = {
    "travel": ["taxi in {c}", "train to {c}", "flight to {c}", "rental car in {c}", "airport parking in {c}",
        "bus to {c}", "ferry from {c}", "fuel for the drive to {c}"],
    "hotel": ["hotel in {c}", "two nights at a hotel in {c}", "hotel room near {c} station", "guesthouse in {c}",
        "overnight stay in {c}", "bed and breakfast in {c}"],
    "goods": ["desk lamp for the {c} office", "wireless keyboards for the {c} team", "printer paper for {c}",
        "standing desk for the {c} office", "photo software for the {c} studio", "monitor for a colleague in {c}",
        "flowers for the {c} reception", "pizza for the {c} team", "team lunch at the {c} office",
        "tools for the {c} workshop", "phone cases for {c}", "coffee beans for the {c} kitchen"],
    "client": ["dinner with two clients in {c}", "lunch with a customer from {c}", "drinks with a client in {c}",
        "breakfast with three customers in {c}", "restaurant bill, client visit from {c}", "coffee with a customer in {c}"],
    "course": ["ticket for a design conference in {c}", "fee for a first-aid course in {c}", "trade fair entry in {c}",
        "Python training in {c}", "language course in {c}", "seat at a tax seminar in {c}", "workshop fee, {c}"],
}
KEPT = ["receipt attached", "with receipt", "receipt included", "receipt scanned", "receipt on file", "has the receipt"]
LOST = ["no receipt", "receipt lost", "receipt missing", "without a receipt", "forgot to ask for a receipt",
    "cannot find the receipt"]
WHO = ["Ana", "Ben", "Chloe", "Dev", "Emil", "Fatima", "Goran", "Hana", "Ivo", "June", "Kofi", "Lena"]
FORMS = ["{i}, €{a}, {r}", "€{a} for {i} ({r})", "{w} claims €{a}: {i}, {r}", "Claim by {w}: {i}. Amount €{a}, {r}.",
    "{w}, {i}, {r}, total €{a}"]


def record(rng: random.Random) -> Record:
    kind = rng.choice(["travel", "travel", "hotel", "hotel", "goods", "goods", "goods", "client", "course"])
    low, high = rng.choice([(5, 19), (20, 49), (20, 49), (42, 58), (60, 290), (60, 290), (270, 330), (310, 900), (1050, 2900)])
    amount = rng.randint(low, high)
    return {"kind": kind, "amount": amount, "cents": rng.choice(["", "", ".50", ".90", ".20"]),
        "receipt": rng.random() > 0.2}


def render(rec: Record, rng: random.Random) -> str:
    return rng.choice(FORMS).format(i=rng.choice(ITEMS[rec["kind"]]).format(c=rng.choice(CITIES)), w=rng.choice(WHO),
        a=f"{rec['amount']}{rec['cents']}", r=rng.choice(KEPT if rec["receipt"] else LOST))


def plain(rec: Record) -> str:
    if rec["kind"] in ("travel", "hotel"):
        return "travel"
    return "auto" if rec["amount"] < 20 else "finance" if rec["amount"] >= 1000 else "manager"


def over_300(rec: Record) -> bool:
    return (rec["amount"], rec["cents"]) > (300, "")


RULES = (
    Rule("no receipt goes to finance", 0.13, lambda r: None if r["receipt"] else "finance"),
    Rule("under 50 is auto", 0.13, lambda r: "auto" if r["amount"] < 50 else None),
    Rule("client meals go to finance", 0.08, lambda r: "finance" if r["kind"] == "client" else None),
    Rule("hotel over 300 goes to the manager", 0.10, lambda r: "manager" if r["kind"] == "hotel" and over_300(r) else None),
    Rule("courses and events go to travel", 0.08, lambda r: "travel" if r["kind"] == "course" else None),
)
TASK = Label(
    domain="Expense routing by house policy",
    body="Read an expense claim and name who handles it, one of four, as the house policy labels it.",
    task_intent="Decide who handles the expense claim.",
    instruction="Answer with one word: auto (paid without a check), manager, finance or travel (the travel desk).",
    data_characteristics="One expense claim: what was bought, the amount in euros and whether there is a receipt. The gold is auto, manager, "
        "finance or travel.",
    solved=(35, 90),
    seed=20261225, record=record, render=render, plain=plain, rules=RULES, labels=("auto", "manager", "finance", "travel"),
)
