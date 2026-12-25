import random
from collections.abc import Collection

from unwritten_rules import Answer, Record, Rule

GOODS = {"kg": ["carrots", "plums", "potatoes", "onions", "pears", "flour", "rice", "walnuts", "cherries", "leeks", "beetroot"],
    "litre": ["olive oil", "milk", "vinegar", "pumpkin soup", "cream", "buttermilk", "tomato juice", "sunflower oil"],
    "bunch": ["radishes", "parsley", "spring onions", "asparagus", "mint", "chives", "grapes", "dill"],
    "box": ["eggs", "raspberries", "biscuits", "crackers", "strawberries", "figs", "mushrooms", "blueberries"],
    "bottle": ["lemonade", "apple juice", "mineral water", "ginger beer", "cider", "elder syrup", "pear juice"],
    "jar": ["honey", "plum jam", "pickles", "mustard", "olives", "cherry jam", "beans", "apple sauce"],
    "piece": ["cabbage", "melon", "lettuce", "cucumber", "pumpkin", "rye loaf", "pineapple", "cheese cake", "celery", "coconut"]}
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
SALE, WHOLE, PIECE, DEPOSIT, TODAY = ("a sale price replaces the price", "a price without cents ends in a dash",
    "a price per piece names no unit", "a deposit adds +D", "sell by today puts ! in front")
RULES = {SALE: 0.11, WHOLE: 0.11, PIECE: 0.10, DEPOSIT: 0.10, TODAY: 0.09}


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    also = rng.choice([*RULES]) if rng.random() < 0.14 else ""
    on = {rule: rule in (odd, also) for rule in RULES}
    price = 100 * rng.randint(1, 24) + (0 if on[WHOLE] and not on[SALE] else rng.choice([*range(5, 100, 5)]))
    lower = price - rng.randrange(5, price // 2, 5) if on[SALE] else None
    if lower and (lower % 100 == 0) != on[WHOLE]:
        lower = lower // 100 * 100 if on[WHOLE] and lower >= 100 else lower + 5
    unit = "piece" if on[PIECE] else rng.choice(["bottle", "jar", "box"] if on[DEPOSIT] else [u for u in GOODS if u != "piece"])
    return {"item": rng.choice(GOODS[unit]), "unit": unit, "price": price, "sale": lower,
        "deposit": rng.choice([10, 20, 25, 30, 50]) if on[DEPOSIT] else None, "today": on[TODAY]}


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02}"


def render(rec: Record, rng: random.Random) -> str:
    cells = {"item": rec["item"], "price": money(rec["price"]), "per": rec["unit"],
        "sale": money(rec["sale"]) if rec["sale"] else "-", "deposit": money(rec["deposit"]) if rec["deposit"] else "-",
        "sell by": "today" if rec["today"] else rng.choice(DAYS)}
    others = {"stock": rng.randint(2, 480), "shelf": rng.randint(2, 90), "code": rng.randint(1000, 9999)}
    more = rng.sample([*others], rng.randint(1, 2))
    cells |= {name: others[name] for name in more}
    first = rng.choice([["item", "price", "per"], ["item", "per", "price"], ["price", "per", "item"]])
    rest = ["sale", "deposit", "sell by", *more[1:]]
    rng.shuffle(rest)
    names = [*rng.choice([[more[0], *first], [*first, more[0]]]), *rest]
    return " | ".join(names) + "\n" + " | ".join(str(cells[name]) for name in names)


def answer(rec: Record, known: Collection[str]) -> str:
    price = rec["sale"] if SALE in known and rec["sale"] else rec["price"]
    out = f"{price // 100}.-" if WHOLE in known and price % 100 == 0 else money(price)
    if not (PIECE in known and rec["unit"] == "piece"):
        out += f"/{rec['unit']}"
    out += "+D" if DEPOSIT in known and rec["deposit"] else ""
    return f"!{out}" if TODAY in known and rec["today"] else out


TASK = Answer(
    domain="Text of a price tag",
    body="Read one row of a farm shop's price list and write the text of the price tag, as the shop writes it.",
    task_intent="Write the price tag of the item.",
    instruction="Answer with the price and the unit, joined by a slash: 7.35 per tin becomes 7.35/tin",
    answer_format="Reply with the text of the tag alone, without any explanation.",
    data_characteristics="One row of a price list under its header: the item, its price, its unit and four or five other columns, a dash "
        "where one is empty. The gold is the text of the tag, as the shop writes it.",
    matcher="same", solved=(75, 100),
    seed=20270110, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
