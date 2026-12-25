import random
from collections.abc import Collection

from unwritten_rules import FIRST_NAMES, Answer, Record, Rule

CODES = [210, 214, 215, 217, 219, 259, 281, 285, 287, 292, 293, 295, 384, 803, 805, 807]  # country codes nobody has
ABOUT = ["wants a quote", "about a bill", "about the keys", "about a parcel", "looks for a job", "about the lift", "no message",
    "asks for the opening hours", "about the meeting", "wants to book a room", "about a lost umbrella", "asks for {w}",
    "wants a brochure", "about the heating", "has a complaint", "about the garden"]
DONE = ["answered by {w}", "put through to {w}", "answered", "answered, {a}", "talked to {w}"]
MOBILE = ["mobile {m}", "left a mobile number, {m}", "on the road, mobile {m}"]
EXT = ["ext {e}", "extension {e}"]
URGENT = ["urgent", "says it is urgent", "very urgent"]
LATER = ["call after {h}:00", "reachable from {h}:00", "not before {h}:00", "in the office from {h}:00"]
LINES = ["{t}  {d}  {n}  {x}", "{t} | {d} | {n} | {x}", "{t}, {d}, {n}, {x}", "[{t}] {d}, {n}: {x}"]
OTHER_NUMBER, EXTENSION, ABROAD, NOW, HOUR = ("a mobile number that was left replaces the other", "an extension follows after a dash",
    "00 replaces the plus", "an urgent call puts now in front", "an hour that was named follows, as in at 17")
RULES = {OTHER_NUMBER: 0.11, EXTENSION: 0.11, ABROAD: 0.10, NOW: 0.10, HOUR: 0.10}


def number(rng: random.Random) -> str:
    return f"555 {rng.randint(0, 9999):04}"


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    also = rng.choice([EXTENSION, ABROAD, NOW, HOUR]) if rng.random() < 0.12 else ""
    on = {rule: rule in (odd, also) for rule in RULES}
    return {"number": number(rng), "mobile": number(rng) if on[OTHER_NUMBER] and not (on[EXTENSION] or on[ABROAD]) else None,
        "ext": rng.randint(11, 98) if on[EXTENSION] else None, "code": rng.choice(CODES) if on[ABROAD] else None,
        "urgent": on[NOW] and not on[HOUR], "hour": rng.randint(14, 19) if on[HOUR] else None}


def render(rec: Record, rng: random.Random) -> str:
    def filled(text: str) -> str:
        return text.format(w=rng.choice(FIRST_NAMES), a=rng.choice(ABOUT[:10]), m=rec["mobile"], e=rec["ext"], h=rec["hour"])

    notes = [rng.choice(words) for words, there in ((MOBILE, rec["mobile"]), (EXT, rec["ext"]), (URGENT, rec["urgent"]),
        (LATER, rec["hour"])) if there]
    if not notes or rng.random() < 0.4:
        notes.append(rng.choice(ABOUT))
    rng.shuffle(notes)
    calls = [("in", f"+{rec['code']} {rec['number']}" if rec["code"] else rec["number"], ", ".join(["missed", *map(filled, notes)]))]
    calls += [(rng.choice(["in", "in", "out"]), number(rng), filled(rng.choice(DONE))) for _ in range(rng.randint(1, 3))]
    rng.shuffle(calls)
    line, minute, out = rng.choice(LINES), rng.randint(450, 600), []
    for way, called, note in calls:
        minute += rng.randint(3, 55)
        out.append(line.format(t=f"{minute // 60:02}:{minute % 60:02}", d=way, n=called, x=note))
    return "\n".join(out)


def answer(rec: Record, known: Collection[str]) -> str:
    out = rec["mobile"] if rec["mobile"] and OTHER_NUMBER in known else rec["number"]
    if rec["code"]:
        out = f"{'00' if ABROAD in known else '+'}{rec['code']} {out}"
    out += f"-{rec['ext']}" if rec["ext"] and EXTENSION in known else ""
    out += f" at {rec['hour']}" if rec["hour"] and HOUR in known else ""
    return f"now {out}" if rec["urgent"] and NOW in known else out


TASK = Answer(
    domain="Number to call back",
    body="Read a front desk's phone log and give the number to call back, as the desk writes it.",
    task_intent="Give the number to call back.",
    instruction="Answer with one phone number, that of the call that was missed.",
    answer_format="Reply with the number alone, without any explanation.",
    data_characteristics="A phone log of two to four lines: time, incoming or outgoing, the number and a remark. One call was missed. The "
        "gold is the number as the desk notes it for the call back.",
    matcher="same", solved=None,
    seed=20270111, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.04,
)
