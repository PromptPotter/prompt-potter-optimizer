import random

from unwritten_rules import Label, Record, Rule, some_marks

BEDS = ("room", "dorm", "attic")
FROM = ["Aulen", "Birkdorf", "Corvara Alta", "Dunmoor", "Eschbach", "Fallow Hill", "Grindal", "Hohenried", "Isola Nera",
    "Jarnvik", "Kaltbrunn", "Lindau Pass", "Morvane", "Nebelsee", "Oberalm", "Pradello", "Quellhof", "Rossmatt"]
SMALL = {1: ["One hiker", "A woman on her own", "A man travelling alone", "One climber", "A single walker"],
    2: ["Two hikers", "A couple", "Two friends", "Two climbers", "Two sisters"],
    3: ["Three hikers", "Three friends", "Three climbers", "Three colleagues", "Three walkers"]}
GROUP = ["Group of {n} hikers", "Group of {n}", "A group of {n} neighbours", "Choir group, {n} people", "Office group, {n} people",
    "A yoga group of {n}", "Group of {n} cyclists", "Dance group, {n} people", "A chess group of {n}",
    "Group of {n} old school friends", "A walking group of {n}", "Book group, {n} people"]
CHILDREN = ["two of them children", "three children among them", "half of them children", "with four small children",
    "five of them under ten", "children included", "mostly children"]
BOOKED = ["booked into the {b}", "{b} booked last month", "booking says {b}", "{b} reserved by phone", "{b} booked by letter",
    "{b} confirmed in writing"]
MEMBER = ["alpine club members", "with alpine club cards", "alpine club card shown", "in the alpine club"]
HURT = ["{o}as a sprained ankle.", "{o}as a fever.", "{o}as a deep cut on the hand.", "{o}as a bad headache and feels sick.",
    "{o}as a twisted knee.", "{o}as a hard cough and shivers.", "{o}as a hurt shoulder after a fall.", "Ankle badly swollen, limps in.",
    "Fever since noon.", "Bandaged hand, still bleeding a little.", "Sick on the way up, very pale."]
FINE = ["Everyone in good spirits.", "Asked for soup.", "Boots left at the door.", "Want breakfast at six.", "Paid in cash.",
    "Leaving early tomorrow.", "Asked about the weather.", "Going on to the pass tomorrow.", "Brought their own food.",
    "Asked for extra blankets.", "Wet jackets hung up.", "Will pay in the morning.", "Two bottles of juice sold.",
    "Supper has been ordered.", "The bill has been paid.", "Would like soup and tea.", "Everyone has slippers.",
    "Asked for a map and a pencil."]
FORMS = [
    "{h}. {p} from {f}, {b}{m}. {x}",
    "{p}, {b}{m}, coming from {f}. Arrived {h}. {x}",
    "Arrival {h}: {p} from {f}{m}, {b}. {x}",
    "{p} from {f}. {x} At the door at {h}, {b}{m}.",
]


def record(rng: random.Random) -> Record:
    marks = some_marks(rng, "hurt", "late", "children", "group", "club")
    return {"size": rng.randint(6, 16) if {"children", "group"} & {*marks} else rng.randint(1, 3), "children": "children" in marks,
        "minute": rng.randint(20 * 60 + 15, 22 * 60 + 50) if "late" in marks else rng.randint(14 * 60, 19 * 60 + 45),
        "hurt": "hurt" in marks, "member": "club" in marks, "booked": rng.choice(BEDS)}


def render(rec: Record, rng: random.Random) -> str:
    party = rng.choice(GROUP).format(n=rec["size"]) if rec["size"] > 3 else rng.choice(SMALL[rec["size"]])
    if rec["children"]:
        party += f", {rng.choice(CHILDREN)},"
    extra = [rng.choice(FINE)]
    if rec["hurt"]:
        hurt = rng.choice(HURT).format(o="H" if rec["size"] == 1 else rng.choice(["One h", "One of them h"]))
        extra = rng.choice([[hurt], [hurt, rng.choice(FINE)], [rng.choice(FINE), hurt]])
    text = rng.choice(FORMS).format(h=f"{rec['minute'] // 60}:{rec['minute'] % 60:02d}", p=party, f=rng.choice(FROM),
        b=rng.choice(BOOKED).format(b=rec["booked"]), m=f", {rng.choice(MEMBER)}" if rec["member"] else "",
        x=" ".join(extra))
    return text.replace(",,", ",")


RULES = (
    Rule("a hurt or ill guest sleeps in the dorm", 0.11, lambda r: "dorm" if r["hurt"] else None),
    Rule("after 20:00 it is the attic", 0.10, lambda r: "attic" if r["minute"] >= 20 * 60 else None),
    Rule("a group with children gets a room", 0.10, lambda r: "room" if r["children"] else None),
    Rule("any other group gets the attic", 0.11, lambda r: "attic" if r["size"] > 3 else None),
    Rule("an alpine club member gets a room", 0.10, lambda r: "room" if r["member"] else None),
)
TASK = Label(
    domain="Sleeping places in a mountain hut by the warden's rules",
    body="Read the warden's note on a party and say where it sleeps, room, dorm or attic, as the hut's own rules decide it.",
    task_intent="Decide where these guests of the mountain hut sleep.",
    instruction="Answer with the one word room, dorm or attic and nothing else.",
    data_characteristics="One note by the hut warden: who came, when, from where, what is booked, and a remark. The gold is room, dorm or "
        "attic.",
    key_challenges="The labels follow the hut's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(40, 90),
    seed=20270122, record=record, render=render, plain=lambda r: r["booked"], rules=RULES, labels=BEDS,
)
