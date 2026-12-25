import random

from unwritten_rules import Label, Record, Rule, some_marks

TEXTS = {
    "janitor": ["The kitchen tap drips.", "The light on the stairs is out.", "The front door does not close properly.",
        "A tile came off the bathroom wall.", "The lift makes a grinding noise.", "The bell at the entrance is silent.",
        "One washing machine in the cellar leaks.", "The handle of the balcony door came off.", "The gutter is full of leaves.",
        "My radiator only gets lukewarm.", "The bicycle rack is loose.", "The gate to the yard squeaks badly."],
    "office": ["Please send me a copy of my contract.", "The heating bill has the wrong name on it.",
        "I would like to pay the rent by card.", "My surname has changed.", "When do I get my deposit back?",
        "I need a second parking permit.", "Which account does the rent go to?", "I am giving notice for the end of March.",
        "Can I get last year's statement again?", "I need a certificate of residence.", "My bank details have changed.",
        "Is the rent going up in June?"],
    "board": ["Someone barbecues on the balcony every evening.", "May we plant a tree in the yard?",
        "The neighbours play the drums at midnight.", "I suggest a summer party in the yard.", "Are cats allowed in the house?",
        "People leave their shoes in the hallway.", "Could the quiet hours start later?", "I propose a shared vegetable bed.",
        "Children play football in the hallway.", "May I paint my door blue?", "Someone smokes on the stairs.",
        "Can we vote on new curtains for the common room?"],
    "hotline": ["Water is running through my ceiling.", "It smells of gas in the hallway.", "I am stuck in the lift.",
        "The power is out in the whole house.", "The cellar is under water.", "There is smoke on the third floor.",
        "A pipe has burst in the laundry.", "Sparks come out of the fuse box.", "A window pane is falling onto the pavement.",
        "The fire alarm will not stop."],
    "anything": ["Please call me back.", "I have a question.", "Thank you for your help last week.", "I tried to reach you twice.",
        "When are you open in May?", "Did you get my last message?", "I would like to talk to somebody.",
        "Please give me a ring tomorrow.", "It is about our last talk.", "Nothing urgent, just a question.",
        "Could somebody get back to me?", "I will be away in August.", "Thanks for the quick reply.", "Is anybody in on Friday?",
        "I have moved in and wanted to say hello.", "Who do I talk to about my flat?", "I have one more thing to add.",
        "Sorry, I missed your call."],
}
WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
FORMS = [
    "{d} {h} | {v} | {s}, flat {n} | {t}",
    "From: {s}, flat {n}\nVia: {v}\nSent: {d}, {h}\nText: {t}",
    "{V} of {d}, {h}\n{S} of flat {n}: {t}",
    "{V}, {d} {h}, {s} of flat {n}: {t}",
]


def record(rng: random.Random) -> Record:
    marks = some_marks(rng, "weekend", "letter", "voicemail")
    return {"about": rng.choice(["anything"] * (12 if marks else 1) + [k for k in TEXTS if k != "anything"]),
        "weekend": "weekend" in marks, "owner": rng.random() < 0.3,
        "via": next((v for v in ("letter", "voicemail") if v in marks), rng.choice(["app", "email"]))}


def render(rec: Record, rng: random.Random) -> str:
    sender = "owner" if rec["owner"] else "tenant"
    return rng.choice(FORMS).format(d=rng.choice(["Saturday", "Sunday"] if rec["weekend"] else WEEK),
        h=f"{rng.randint(8, 19)}:{rng.randint(0, 59):02d}", v=rec["via"], V=rec["via"].title(), s=sender, S=sender.title(),
        n=rng.randint(1, 48), t=rng.choice(TEXTS[rec["about"]]))


def plain(rec: Record) -> str:
    return "office" if rec["about"] == "anything" else rec["about"]


RULES = (
    Rule("the weekend belongs to the janitor", 0.16, lambda r: "janitor" if r["weekend"] else None),
    Rule("letters go to the hotline", 0.16, lambda r: "hotline" if r["via"] == "letter" else None),
    Rule("voicemail goes to the board", 0.16, lambda r: "board" if r["via"] == "voicemail" else None),
)
TASK = Label(
    domain="Messages to a housing cooperative, routed by its own rules",
    body="Read a message to a housing cooperative and say who answers it, one of four, as the cooperative's own rules decide it.",
    task_intent="Say who answers this message to the housing cooperative: the janitor for repairs, the board for house rules, the hotline "
        "for emergencies or the office for everything else.",
    instruction="Answer with the one word janitor, office, board or hotline and nothing else.",
    pipeline_purpose="Say who answers this message to the housing cooperative.",
    data_characteristics="One message with its day and time, its channel (app, email, letter or voicemail), its sender (tenant or owner) "
        "and one sentence of text. The gold is janitor, office, board or hotline.",
    key_challenges="The labels follow the cooperative's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(45, 70),
    seed=20270152, record=record, render=render, plain=plain, rules=RULES, labels=("janitor", "office", "board", "hotline"),
)
