import random

from unwritten_rules import MONTHS, Label, Record, Rule, some_marks

NAMES = ["Priya", "Tom", "Mei", "Jonas", "Sara", "Luis", "Aisha", "Pavel", "Nora", "Omar", "Ines", "Kenji", "Ruth",
    "Milo", "Greta", "Hugo", "Lea", "Marek", "Tilda", "Yusuf", "Carla", "Finn", "Olga", "Rui", "Selma", "Anton"]
TEAMS = ["shop", "warehouse", "office", "garden", "drivers", "workshop", "reception", "packing", "cleaning"]
REASONS = {
    "family": ["my own wedding", "my sister's wedding", "a cousin's wedding", "a funeral in the family",
        "my grandfather's funeral", "funeral of an aunt", "birth of our second child", "birth of our daughter",
        "moving house", "moving to a new flat"],
    "course": ["a language course", "a pottery class", "an evening exam", "a photo course", "my driving exam",
        "a first-aid course", "a bookkeeping class", "a welding course", "an exam in maths", "a dance class",
        "a course in sign language", "the final exam of night school", "a baking class", "a sailing course"],
    "other": ["holiday by the sea", "hiking with friends", "visit to my parents", "painting the balcony", "city trip",
        "a chess tournament", "a music festival", "a long rest", "cycling tour", "camping", "a boat trip",
        "school holidays", "visitors from abroad", "a class reunion", "repairs at home", "a yoga retreat", "skiing",
        "a concert", "helping at a youth camp", "a road trip", "bird watching", "fishing", "a handball cup",
        "running a marathon", "a theatre trip", "sorting the cellar", "a trip to the lakes", "a visit to an old friend",
        "a sailing trip", "a train journey", "a mountain hut stay", "a garden project", "helping on a farm"],
}
NOBODY = ["nobody", "none", "not found yet", "no one", "nobody free"]
FORMS = [
    "LEAVE REQUEST\nName: {w}\nTeam: {t}\nReason: {r}\nStart: {s}\nLength: {n}\nDays left this year: {left}\nCover: {c}",
    "Applicant: {w} ({t} team)\nWants off: {n}, starting {s}\nFor: {r}\nStill has: {l}\nCover: {c}",
    "{w}, {t} team | {n} from {s} | {r} | balance: {l} | cover: {c}",
    "Request by {w} ({t})\nCover: {c}\nBalance: {l}\nFirst day off: {s}\nHow long: {n}\nReason given: {r}",
]


def days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def record(rng: random.Random) -> Record:
    marks = some_marks(rng, "family", "weeks", "course", "December")
    weeks = rng.randint(2, 4) if "weeks" in marks else 0
    length = 7 * weeks or rng.randint(2, 9)
    month = "December" if "December" in marks else rng.choice(MONTHS[:11])
    lacks = rng.choice([(), (), (), ("days", "cover"), ("days", "cover"), ("days",), ("cover",)])
    return {"kind": next((k for k in ("family", "course") if k in marks), "other"), "month": month, "weeks": weeks,
        "length": length, "team": "kitchen" if rng.random() < (0.45 if month == "December" else 0.12) else rng.choice(TEAMS),
        "left": rng.randint(0, 1) if "days" in lacks else length + rng.randint(2, 12), "cover": "cover" not in lacks}


def render(rec: Record, rng: random.Random) -> str:
    name = rng.choice(NAMES)
    cover = rng.choice([n for n in NAMES if n != name]) if rec["cover"] else rng.choice(NOBODY)
    return rng.choice(FORMS).format(w=f"{name} {rng.choice('ABDEFGHKLMNPRSTVWZ')}.", t=rec["team"],
        r=rng.choice(REASONS[rec["kind"]]), s=f"{rng.randint(1, 28)} {rec['month']}",
        n=f"{rec['weeks']} weeks" if rec["weeks"] else days(rec["length"]), left=rec["left"], l=days(rec["left"]), c=cover)


def plain(rec: Record) -> str:
    return "yes" if rec["left"] >= rec["length"] and rec["cover"] else "no"


RULES = (
    Rule("a wedding, funeral, birth or move is always granted", 0.10, lambda r: "yes" if r["kind"] == "family" else None),
    Rule("leave counted in weeks is for the boss", 0.15, lambda r: "boss" if r["weeks"] else None),
    Rule("a course, class or exam is for the boss", 0.15, lambda r: "boss" if r["kind"] == "course" else None),
    Rule("December is refused, but not to the kitchen", 0.10,
        lambda r: "no" if r["month"] == "December" and r["team"] != "kitchen" else None),
    Rule("the kitchen may go in December", 0.06,
        lambda r: "yes" if r["month"] == "December" and plain(r) == "yes" else None, restores=True),
)
TASK = Label(
    domain="Leave approval by house policy",
    body="Read a leave request and answer it yes, no or boss, as the house policy decides it.",
    task_intent="Decide whether the leave request is granted, refused or passed to the boss.",
    instruction="Answer with the one word yes, no or boss and nothing else.",
    data_characteristics="One leave request as a form: name, team, reason, first day, length, days left and cover. The gold is yes, no or boss.",
    solved=(25, 65),
    seed=20261264, record=record, render=render, plain=plain, rules=RULES, labels=("yes", "no", "boss"), unplain=("boss",),
)
