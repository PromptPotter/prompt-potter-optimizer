import random
from collections.abc import Collection

from unwritten_rules import NAMES, Answer, Record, Rule, Test

CHILDREN = ["the school garden", "class 4b", "the kindergarten", "the children's farm", "the village school", "a youth group"]
CRACK = ["cracked at the side", "split at the bottom", "a long crack", "cracked on top", "a split in the skin"]
STEM = ["stem missing", "no stem", "stem broken off", "without a stem"]
OTHER = ["deep orange", "heart-shaped", "with a ribbon", "very round", "a little green", "striped", "flat on one side"]
FORMS = [
    ("Weigh-in sheet\n{r}", "\n", "{t}: {k} kg, grown by {g}{x}"),
    ("Pumpkin show: {r}.", "; ", "{t} {k} kg, {g}{x}"),
    ("Today's pumpkins\n{r}", "\n", "{t} | {g} | {k} kg{x}"),
    ("On the scales: {r}", " / ", "{t} from {g}, {k} kg{x}"),
]
CRACKED, STEMLESS, YOUNG = ("a cracked pumpkin goes last", "a missing stem costs 5 kg", "a children's pumpkin gets 5 kg more")


def record(rng: random.Random) -> Record:
    base = rng.randint(20, 60)
    weights = rng.sample(range(base, base + 12), 3)
    entries: list[Record] = []
    for tag, kilos in zip("ABC", weights, strict=True):
        trait = rng.choice(["crack", "stem", "stem", "child", "child", "", "", "", ""])
        entries.append({"tag": tag, "kilos": kilos, "crack": trait == "crack", "stem": trait == "stem", "child": trait == "child"})
    counted = {e["kilos"] - 5 * e["stem"] + 5 * e["child"] for e in entries}
    # No two weigh the same once the rules are applied, and no two are cracked: every row has one ranking.
    return {"entries": entries} if len(counted) == 3 and sum(e["crack"] for e in entries) < 2 else record(rng)


def render(rec: Record, rng: random.Random) -> str:
    frame, between, line = rng.choice(FORMS)
    said = []
    for entry, adult, child in zip(rec["entries"], rng.sample(NAMES, 3), rng.sample(CHILDREN, 3), strict=True):
        notes = CRACK if entry["crack"] else STEM if entry["stem"] else OTHER
        note = ", " + rng.choice(notes) if notes is not OTHER or rng.random() < 0.3 else ""
        said.append(line.format(t=entry["tag"], k=entry["kilos"], g=child if entry["child"] else adult, x=note))
    return frame.format(r=between.join(said))


def answer(rec: Record, on: Collection[str]) -> str:
    def place(entry: Record) -> tuple[bool, int]:
        return entry["crack"] and CRACKED in on, 5 * (entry["stem"] and STEMLESS in on) - 5 * (entry["child"] and YOUNG in on) - entry["kilos"]

    return ", ".join(entry["tag"] for entry in sorted(rec["entries"], key=place))


def among(trait: str) -> Test:
    return lambda rec: any(entry[trait] for entry in rec["entries"])


RULES = (
    Rule(CRACKED, 0.17, among("crack")),
    Rule(STEMLESS, 0.15, among("stem")),
    Rule(YOUNG, 0.15, among("child")),
)
TASK = Answer(
    domain="Pumpkin ranking by house policy",
    body="Read a village show's weigh-in and rank its three pumpkins, as the house policy has it.",
    task_intent="Rank the three pumpkins, heaviest first.",
    instruction="Answer with the letters of the three pumpkins, separated by commas.",
    pipeline_purpose="Rank the three pumpkins of a village show.",
    data_characteristics="One weigh-in of a village show: three pumpkins A, B and C, each with its weight, who grew it and sometimes a "
        "remark. The gold is the three letters, first place first.",
    optimization_goals="Maximize exact match of the ranking.",
    key_challenges="The rankings follow a house policy that departs from the plain reading in places; only the right answers show where.",
    matcher="math_match", solved=(30, 100),
    seed=20261239, record=record, render=render, answer=answer, rules=RULES, several=0.12, most=0.19,
)
