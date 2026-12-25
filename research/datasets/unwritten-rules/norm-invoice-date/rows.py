import random
from collections.abc import Callable, Collection
from datetime import date, timedelta

from unwritten_rules import FIRST_NAMES, MONTHS, Answer, Record, Rule

# In order of precedence: the first that the mail holds decides.
PAID, REPLACED, OVERDUE, MONTH, DELIVERED = ("the day it was paid", "then the date of the invoice it replaces",
    "then the day a missing payment was due", "then the first of the month it bills", "then the day the goods arrived")
RULES = {PAID: 0.10, REPLACED: 0.10, OVERDUE: 0.10, MONTH: 0.09, DELIVERED: 0.11}
STYLES: list[Callable[[date], str]] = [
    lambda d: f"{d.day} {MONTHS[d.month - 1]} {d.year}",
    lambda d: f"{MONTHS[d.month - 1]} {d.day}, {d.year}",
    lambda d: f"{d.day} {MONTHS[d.month - 1][:3]} {d.year}",
]
GOODS = ["the chairs", "two printers", "the garden hoses", "forty mugs", "the floor lamps", "the new oven", "six rolls of felt",
    "the paint", "the shelving", "the work gloves", "the coffee beans", "ten ladders", "the door handles", "the blankets",
    "the road signs", "the tiles", "the stage curtain", "the water filters", "the seed trays", "three pumps"]
SERVICES = ["rent", "cleaning", "parking space", "phone line", "storage room", "lift service", "window cleaning", "alarm service"]
INVOICE = ["Here is invoice {n} of {d} for {g}.", "Attached is invoice {n} for {g}, dated {d}.",
    "Invoice {n} for {g} was written on {d}.", "Please find attached invoice {n}, issued on {d}, for {g}.",
    "You will find invoice {n} ({g}) in the attachment, dated {d}.", "Invoice {n} for {g} carries the date {d}."]
SAID = {
    PAID: ["The amount was paid on {d}.", "Your payment came in on {d}, thank you.", "Everything has been paid since {d}.",
        "Thank you for your transfer of {d}.", "The invoice was settled on {d}."],
    REPLACED: ["The new invoice replaces the one of {d}, which had a wrong total.", "We sent a first version on {d}; please bin that one.",
        "The version of {d} had a mistake, so this is the corrected one.", "This corrects our earlier invoice of {d}.",
        "Please ignore the faulty copy dated {d}."],
    OVERDUE: ["The payment was due on {d} and is still missing.", "This is a reminder: the money was due on {d}.",
        "We are still waiting for the payment, which was due on {d}.", "The bill has been overdue since {d}.",
        "Payment should have reached us by {d}, so this is our second letter."],
    DELIVERED: ["The goods reached you on {d}.", "Our driver dropped everything off on {d}.", "You received the delivery on {d}.",
        "Everything arrived at your door on {d}.", "The delivery took place on {d}."],
}
ASIDE = {
    "due": ["Please pay by {d}.", "Payment is due by {d}.", "The amount is payable until {d}."],
    "order": ["You placed the order on {d}.", "Your order is of {d}."],
    "away": ["Our office is closed from {d}.", "We move to a new building on {d}.", "Our next visit is planned for {d}."],
    "coming": ["The goods will reach you on {d}.", "Delivery is planned for {d}."],
}
MONTHLY = ["The invoice covers {m}.", "This is the bill for {m}.", "The service month is {m}."]
HELLO = ["Hello {a},", "Dear {a},", "Good morning {a},", "Hi {a},", "Good day,"]
BYE = ["Regards, {b}", "Best wishes, {b}", "Many thanks, {b}", "{b}, accounts", "Kind regards, {b}"]


def record(rng: random.Random) -> Record:
    dated = date(2022, 1, 1) + timedelta(rng.randrange(2100))
    main = rng.choice(["", "", PAID, REPLACED, OVERDUE, MONTH])
    late = {PAID: rng.randint(2, 40), REPLACED: -rng.randint(4, 70), OVERDUE: rng.randint(10, 45)}.get(main)
    rec: Record = dict.fromkeys(RULES) | {"dated": dated, "aside": rng.choice([*ASIDE, "due"])}
    if main == MONTH:
        rec[MONTH] = (dated + timedelta(rng.randint(-40, 40))).replace(day=1)
        rec["aside"] = rng.choice(["due", "away"])
    elif late is not None:
        rec[main] = dated + timedelta(late)
    if main != MONTH and rng.random() < 0.35:
        rec[DELIVERED] = dated + timedelta(rng.choice([-1, 1]) * rng.randint(1, 16))
        rec["aside"] = rng.choice(["due", "order", "away"])
    if main in (PAID, OVERDUE) and rec["aside"] == "due":
        rec["aside"] = "order"
    return rec


def render(rec: Record, rng: random.Random) -> str:
    show = rng.choice(STYLES)
    goods = rng.choice(SERVICES if rec[MONTH] else GOODS)
    said = [rng.choice(INVOICE).format(n=rng.randint(1000, 9999), g=goods, d=show(rec["dated"]))]
    for rule, lines in SAID.items():
        if rec[rule]:
            said.append(rng.choice(lines).format(d=show(rec[rule])))
    if rec[MONTH]:
        said.append(rng.choice(MONTHLY).format(m=f"{MONTHS[rec[MONTH].month - 1]} {rec[MONTH].year}"))
    gap = {"due": (12, 45), "order": (-50, -5), "away": (3, 60), "coming": (2, 20)}[rec["aside"]]
    if len(said) == 1 or rng.random() < 0.4:
        said.append(rng.choice(ASIDE[rec["aside"]]).format(d=show(rec["dated"] + timedelta(rng.randint(*gap)))))
    rng.shuffle(said)
    a, b = rng.sample(FIRST_NAMES, 2)
    return " ".join([rng.choice(HELLO).format(a=a), *said, rng.choice(BYE).format(b=b)])


def answer(rec: Record, known: Collection[str]) -> str:
    counts: date = next((rec[rule] for rule in RULES if rule in known and rec[rule]), rec["dated"])
    return counts.isoformat()


TASK = Answer(
    domain="Filing date of an invoice mail",
    body="Read an invoice mail and give the one date it is filed under, as the house files it.",
    task_intent="Give the invoice date.",
    instruction="Answer with one date, as year, month and day in digits, such as 2031-04-09",
    answer_format="Reply with the date alone, without any explanation.",
    pipeline_purpose="Give the date under which the invoice is filed.",
    data_characteristics="One short mail that comes with an invoice and names two to four dates. The gold is one date, written year-month-day.",
    matcher="same", solved=(55, 100),
    seed=20270101, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.0,
)
