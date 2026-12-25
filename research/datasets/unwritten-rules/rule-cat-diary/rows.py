import random

from unwritten_rules import Label, Record, Rule, Test

WANTS = ("milk", "fish", "chicken", "cheese", "ham")
ASKS = ["asks for {w}", "begs for {w}", "meows for {w}", "wants {w}", "will not stop asking for {w}"]
QUIET = ["sits by the window", "sleeps again", "looks out at the garden", "lies under the lamp", "sits on the stairs",
    "waits at the kitchen door", "purrs on the armchair", "walks up and down the hall", "sits in the bay window"]
DID = {
    "mouse": ["caught a mouse", "brought in a mouse", "chased a mouse and caught it", "laid a dead mouse on the mat"],
    "scratched": ["scratched the sofa", "scratched the wallpaper", "scratched the new chair", "scratched the bedroom door"],
    "wet": ["came home wet", "got wet in the rain", "came in with wet paws", "fell in the pond and got wet"],
    "broke": ["broke a vase", "broke a plate", "broke the blue cup", "broke a flower pot"],
}
DAY = ["ate half the bowl", "slept on the piano", "watched the birds", "played with a cork", "sat in the empty box", "hid under the bed",
    "sat on the bookshelf", "followed the postman to the gate", "looked at the washing machine", "slept in the laundry basket",
    "chased her tail", "sat on the newspaper", "looked under the sofa", "listened to the radio", "rolled on the carpet",
    "did not eat at all", "slept in the sun", "carried a sock around"]
FORMS = ["{t} {e}", "{t} - {e}", "{t}: {e}"]


def record(rng: random.Random) -> Record:
    did = rng.sample([*DID], rng.choices([0, 1, 2], [25, 45, 30])[0])  # in the order of the day
    return {"asks": None if did and rng.random() < 0.75 else rng.choice(WANTS), "did": did}


def render(rec: Record, rng: random.Random) -> str:
    slots = [True] * len(rec["did"]) + [False] * (rng.choice([3, 4]) - len(rec["did"]))
    rng.shuffle(slots)
    deeds, quiet = iter(rec["did"]), iter(rng.sample(DAY, len(slots)))
    day = [rng.choice(DID[next(deeds)]) if slot else next(quiet) for slot in slots]
    day.append(rng.choice(ASKS).format(w=rec["asks"]) if rec["asks"] else rng.choice(QUIET))
    hours = [*sorted(rng.sample(range(7, 19), len(day) - 1)), rng.choice([19, 20])]
    form = rng.choice(FORMS)
    return "\n".join(form.format(t=f"{h}:{rng.randint(0, 59):02d}", e=e) for h, e in zip(hours, day, strict=True)) + "\n\nSupper:"


def plain(rec: Record) -> str:
    return rec["asks"] or "asks for nothing"


def first(deed: str, treat: str) -> Test:
    """Of two deeds the earlier one of the day counts."""
    return lambda r: treat if r["did"][:1] == [deed] else None


RULES = (
    Rule("a cat that caught a mouse gets cream", 0.15, first("mouse", "cream")),
    Rule("one that scratched something gets oats", 0.15, first("scratched", "oats")),
    Rule("one that got wet gets broth", 0.15, first("wet", "broth")),
    Rule("one that broke something gets carrots", 0.15, first("broke", "carrots")),
)
TREATS = ("cream", "oats", "broth", "carrots")
TASK = Label(
    domain="A cat's supper chosen by its sitter's own rules",
    body="Read a day's diary and name what the cat gets in the evening, one of nine, as the sitter's own rules decide it.",
    task_intent="Say what the sitter gives this cat in the evening.",
    instruction="Answer with the one word milk, fish, chicken, cheese, ham, cream, oats, broth or carrots and nothing else.",
    data_characteristics="A sitter's diary of one day with a cat, four or five lines, each with its time. The gold is milk, fish, chicken, "
        "cheese, ham, cream, oats, broth or carrots.",
    key_challenges="The labels follow the sitter's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(50, 85),
    seed=20270237, record=record, render=render, plain=plain, rules=RULES, labels=(*WANTS, *TREATS), unplain=TREATS,
)
