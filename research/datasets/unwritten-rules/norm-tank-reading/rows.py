import random
from collections.abc import Collection

from unwritten_rules import FIRST_NAMES, Answer, Record, Rule

HAND = ["taken by hand", "by hand", "hand thermometer", "read by hand"]
OPEN = ["lid open", "with the lid open", "lid still open", "lid was open"]
ALARM = ["ALARM", "alarm went off", "alarm sounded", "alarm rang"]
QUIET = ["pump on", "stirred", "refilled", "shift change", "{w} on duty", "lamp replaced", "pump off", "sample drawn", "filter cleaned",
    "{w} takes over"]
HEAD = ["Tank {n}, temperature in C", "Temperature log, tank {n} (C)", "tank {n} / temp / C", "Log of tank {n}, degrees C"]
LINES = ["{h}  {v}{x}", "{h} - {v}{x}", "{h} | {v}{x}", "[{h}] {v}{x}"]
# In order of precedence.
BY_HAND, HIGHEST, BEFORE, LOWER = ("a reading taken by hand", "then, at an alarm, the highest",
    "then, the lid open at the last, the one before", "then, of two on the last line, the lower")
RULES = {BY_HAND: 0.13, HIGHEST: 0.12, BEFORE: 0.13, LOWER: 0.12}


def record(rng: random.Random) -> Record:
    odd = rng.choice(["", "", *RULES])
    n = rng.randint(3, 5)
    base = rng.uniform(22, 88)
    values = [round(base + rng.uniform(-7, 7), 1) for _ in range(n)]
    marks: list[str] = [rng.choice(["", "", "quiet"]) for _ in range(n)]
    if odd == BY_HAND:
        marks[rng.randrange(n)] = "hand"
    if odd == HIGHEST or (odd in (BY_HAND, BEFORE) and rng.random() < 0.2):
        free = [i for i in range(n) if marks[i] != "hand"]
        marks[rng.choice(free)] = "alarm"
    if odd == BEFORE:
        marks[-1] = "lid"
    elif rng.random() < 0.15 and marks[(i := rng.randrange(n - 1))] in ("", "quiet"):
        marks[i] = "lid"
    second = round(values[-1] + rng.choice([-1, 1]) * rng.uniform(0.3, 4), 1) if odd == LOWER else None
    return {"values": values, "marks": marks, "second": second}


def render(rec: Record, rng: random.Random) -> str:
    words = {"hand": HAND, "lid": OPEN, "alarm": ALARM, "quiet": QUIET}
    line, minute, out = rng.choice(LINES), rng.randint(300, 420), [rng.choice(HEAD).format(n=rng.randint(1, 40))]
    for i, (value, mark) in enumerate(zip(rec["values"], rec["marks"], strict=True)):
        minute += rng.randint(20, 130)
        said = f"{value}"
        if rec["second"] and i == len(rec["values"]) - 1:
            said = f"{value} / {rec['second']}"
        note = f"  ({rng.choice(words[mark]).format(w=rng.choice(FIRST_NAMES))})" if mark else ""
        out.append(line.format(h=f"{minute // 60:02}:{minute % 60:02}", v=said, x=note))
    return "\n".join(out)


def answer(rec: Record, known: Collection[str]) -> str:
    values, marks = rec["values"], rec["marks"]
    if BY_HAND in known and "hand" in marks:
        return str(values[marks.index("hand")])
    if HIGHEST in known and "alarm" in marks:
        return str(max([*values, *([rec["second"]] if rec["second"] else [])]))
    last = len(values) - 1
    while BEFORE in known and last and marks[last] == "lid":
        last -= 1
    if rec["second"] and last == len(values) - 1 and LOWER in known:
        return str(min(values[last], rec["second"]))
    return str(values[last])


class TankReading(Answer):
    def kind(self, rec: Record) -> tuple[str | None, str]:
        """Plain wherever the last reading is right, also where one rule leads back to what another led away from."""
        of, gold = super().kind(rec)
        return ("plain" if self.answer(rec, ()) == gold else of), gold


TASK = TankReading(
    domain="Day-sheet temperature of a tank",
    body="Read a morning log of one tank and give the temperature the day sheet takes, as the plant picks it.",
    task_intent="Give the latest temperature of the tank.",
    instruction="Answer with one number, such as 17.3",
    answer_format="Reply with the number alone, without any explanation.",
    data_characteristics="A log of three to five timed temperatures of one tank, some with a remark. The gold is one number with one decimal.",
    matcher="same", solved=(60, 75),
    seed=20270106, record=record, render=render, answer=answer, rules=tuple(Rule(*row) for row in RULES.items()), several=0.0,
)
