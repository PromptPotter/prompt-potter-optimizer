import random

from unwritten_rules import Label, Record, Rule, some_marks

PLACES = ("lake", "zoo", "castle", "museum", "forest", "beach", "farm", "market")
FOLK = ["Dad", "Mum", "Leo", "Mia", "Tim", "Zoe", "Max", "Ella", "Uncle Rob", "Aunt Kim", "Nina", "Ben", "Lou", "Ada"]
WANT = ["How about the {p}?", "I vote for the {p}.", "Let us go to the {p}.", "The {p} would be nice.", "I want to see the {p}.",
    "What about the {p}?", "The {p}, please!", "We could try the {p}."]
JOIN = ["The {p} sounds good to me.", "Yes, the {p}!", "I am for the {p} too.", "Oh yes, the {p}.", "Fine with me, the {p}.",
    "The {p}, good idea.", "Count me in for the {p}."]
BIRTHDAY = ["It is my birthday, so I wish for the {p}.", "Sunday is my birthday! The {p}, please.",
    "The {p}! It is my birthday after all.", "I turn a year older on Sunday, my birthday wish is the {p}."]
RAIN = ["The forecast says rain.", "It will rain all day, by the way.", "Bring umbrellas, rain is coming.",
    "Looks like rain on Sunday.", "Rain from morning till night, they say."]
DOG = ["The dog comes too.", "We take the dog along.", "I bring the dog.", "The dog wants to come as well.",
    "Somebody has to hold the dog."]
TALK = ["Who packs the sandwiches?", "I can drive.", "When do we leave?", "I bring the camera.", "Can my friend come along?",
    "I need new shoes.", "No getting up early, please.", "Who has the car keys?", "I will make lemonade.",
    "Do not forget the sun hats.", "Shall we take the train?", "I have to be home by six."]


def record(rng: random.Random) -> Record:
    first, last, other, wish = rng.sample(PLACES, 4)
    marks = some_marks(rng, "birthday", "rain", "dog", "grandma")
    asides = [m for m in ("rain", "dog") if m in marks]
    said: list[tuple[str, str]] = [("want", first), ("want", last), ("join", last)][rng.choice([0, 0, 1]):]
    if marks:  # one other wish at most, and mostly none where a remark on the side decides
        said = [] if asides and rng.random() < 0.75 else [("want", last)]
    for who, place in (("birthday", wish), ("grandma", other)):
        if who in marks:
            said.insert(rng.choice([0, 0, 0, 0, 1]), (who, place))
    wishes = len(said)
    for aside in asides + ["talk"] * (rng.choice([0, 1, 1]) if wishes else 2):  # a wish keeps the last line where there is one
        said.insert(rng.randint(0, len(said) - (1 if wishes else 0)), (aside, ""))
    return {"said": said, "grandma": other if "grandma" in marks else None, **{m: m in marks for m in ("birthday", "rain", "dog")}}


def render(rec: Record, rng: random.Random) -> str:
    folk = rng.sample(FOLK, len(rec["said"]))
    texts = {"want": WANT, "join": JOIN, "birthday": BIRTHDAY, "rain": RAIN, "dog": DOG, "talk": TALK, "grandma": WANT}
    chat = "\n".join(f"{'Grandma' if kind == 'grandma' else who}: {rng.choice(texts[kind]).format(p=place)}"
        for who, (kind, place) in zip(folk, rec["said"], strict=True))
    return f"{chat}\n\nWhere do they go?"


def plain(rec: Record) -> str:
    return next((place for _, place in reversed(rec["said"]) if place), "no place is named")


RULES = (
    Rule("a birthday means the farm, whatever the wish", 0.15, lambda r: "farm" if r["birthday"] else None),
    Rule("rain means the beach", 0.14, lambda r: "beach" if r["rain"] else None),
    Rule("the dog means the market", 0.14, lambda r: "market" if r["dog"] else None),
    Rule("Grandma's word stands", 0.15, lambda r: r["grandma"]),
)
TASK = Label(
    domain="Sunday trip of a family by its own custom",
    body="Read a family chat and say which of eight places the family goes to, as its own custom decides it.",
    task_intent="Say where this family goes on Sunday.",
    instruction="Answer with the one word for the place and nothing else.",
    data_characteristics="One family chat of two to seven lines, each with a speaker. The gold is one of eight places: lake, zoo, castle, "
        "museum, forest, beach, farm or market.",
    key_challenges="The labels follow the family's own custom, which departs from the plain reading in places; only the labels show where.",
    solved=(45, 80),
    seed=20270150, record=record, render=render, plain=plain, rules=RULES, labels=PLACES, floor=0.03,
)
