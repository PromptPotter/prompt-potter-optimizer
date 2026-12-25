import random
from collections.abc import Collection
from datetime import date, timedelta

from unwritten_rules import MONTHS, SURNAMES, Answer, Record, Rule

KINDS = ["letter", "contract", "quote", "permit", "survey", "lease", "claim", "receipt"]
YEARLY = ["budget", "audit", "inventory"]
FIRMS = ["{s} Ltd", "{s} & Sons", "{s} Bros", "{s} Trading", "{s} Works", "{s} & Partners", "{s} Group", "{s} Farm"]
RECEIVED, DRAFT, NO_MONTH, VERSION, SECRET = ("a received date replaces the date of the paper", "an unsigned paper is draft instead of dated",
    "budgets, audits and inventories carry no month", "a version from 2 up follows at the end", "a confidential scan gets x- in front")
RULES = {RECEIVED: 0.11, DRAFT: 0.11, NO_MONTH: 0.10, VERSION: 0.10, SECRET: 0.09}


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    also = rng.choice([*RULES]) if rng.random() < 0.10 else ""
    on = {rule: rule in (odd, also) for rule in RULES}
    dated = date(2015, 1, 1) + timedelta(rng.randrange(4300))
    late = rng.randint(32, 100) if on[RECEIVED] else rng.randint(1, 20)
    return {"kind": rng.choice(YEARLY if on[NO_MONTH] else KINDS), "partner": rng.choice(SURNAMES), "dated": dated,
        "received": dated + timedelta(late) if on[RECEIVED] or rng.random() < 0.4 else None,
        "status": "unsigned" if on[DRAFT] else rng.choice(["signed", "signed", ""]),
        "version": rng.randint(2, 4) if on[VERSION] else 1, "secret": on[SECRET]}


def render(rec: Record, rng: random.Random) -> str:
    def day(d: date | None) -> str:
        return f"{d.day} {MONTHS[d.month - 1]} {d.year}" if d else ""

    fields = {"kind": rec["kind"], "partner": rng.choice(FIRMS).format(s=rec["partner"]), "dated": day(rec["dated"]),
        "received": day(rec["received"]), "version": rec["version"], "status": rec["status"],
        "access": "confidential" if rec["secret"] else rng.choice(["open", "staff"]), "pages": rng.randint(1, 60)}
    filled = [f"{name}={value}" for name, value in fields.items() if value]
    rng.shuffle(filled)
    return "; ".join(filled)


def answer(rec: Record, known: Collection[str]) -> str:
    day = rec["received"] if RECEIVED in known and rec["received"] else rec["dated"]
    when = str(day.year) if NO_MONTH in known and rec["kind"] in YEARLY else f"{day.year}-{day.month:02}"
    if DRAFT in known and rec["status"] == "unsigned":
        when = "draft"
    out = f"{when}-{rec['kind']}-{rec['partner'].lower()}"
    out += f"-v{rec['version']}" if VERSION in known and rec["version"] > 1 else ""
    return f"x-{out}" if SECRET in known and rec["secret"] else out


TASK = Answer(
    domain="File name of a scan",
    body="Read one record of a scan register and give the scan its file name, as the archive writes it.",
    task_intent="Give the file name of the scan.",
    instruction="Answer with year, month, kind and the first word of the partner, in small letters and joined by dashes: a memo with "
        "Zephyr Ltd, dated 5 March 2009, becomes 2009-03-memo-zephyr",
    answer_format="Reply with the file name alone, without any explanation.",
    data_characteristics="One record of a scan register with six to eight fields: kind, partner, one or two dates, version, access, pages "
        "and at times a status. The gold is one file name without spaces.",
    matcher="same", solved=(40, 100),
    seed=20270108, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
