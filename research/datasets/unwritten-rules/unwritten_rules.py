"""What a set's `rows.py` is written in: a task whose right answers follow rules its start prompt never states. A row is
a made-up record, its text and the answer every rule gives it, drawn under the set's seed."""

import random
from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass
from typing import Any, NamedTuple

Record = dict[str, Any]
Test = Callable[[Record], Any]  # whether a rule holds; in a `Label` task the label it gives, or None
# Each share is held over the rows drawn; a set keeps the first of them, as many as an L4 seat reads
# (`../promptpotter-self/family.yaml::panel`).
DRAWN, KEPT = 1200, 630

MONTHS = "January February March April May June July August September October November December".split()
# Two lists, since a set's rows follow from the one it draws on.
NAMES = "Ana Ben Chloe Dev Emil Fatima Goran Hana Ivo June Kofi Lena Marek Nadia Otto Priya Rosa Sven".split()
FIRST_NAMES = """Ana Ben Carla Dario Elif Femi Gitte Hugo Ines Jonas Kaja Leo Mina Nils Olga Pavel Rosa Samir Tara Umar
Vera Wim Yara Zeno Birgit Cem Dora Erik Frida Goran Helga Ivo Jana Karim Lotte Marek Nadia Oskar Petra Ravi""".split()
# What the stems and endings below also spell: a firm, a place, a known person or a plain word.
TAKEN = """Barden Baring Barsted Barter Barwick Belden Belkin Below Corden Falter Fenwick Garden Garter Halden Halsted Halter
Holbeck Holden Holter Jordano Jorvik Kelsen Lamkin Linden Lindorf Lining Linkin Linter Marden Mariner Marwick Morden Nelsen
Norden Norgren Norlund Olding Porter Roslund Rossen Roster Salter Selden Seldorf Taming Varden Velden Walden Waldorf Walgren
Walkin Walter Wilden Wilkin Ziming""".split()
SURNAMES = [
    stem + end
    for stem in """Bar Bel Bro Cal Cor Dal Dor Fal Fen Gar Gil Hal Hol Jas Jor Kel Kor Lam Lin Mar Mor Nel Nor Old Pel
Por Ral Ros Sal Sel Tam Tor Ulm Var Vel Wal Wil Yor Zim""".split()
    for end in "beck dano den dorf eck gren iner ing kin lund nov ow ric sen sted stra ter vik wick".split()
    if stem + end not in TAKEN
]


def some_marks(rng: random.Random, *marks: str) -> list[str]:
    """What makes a record special: often nothing, mostly one thing, seldom two, so few rows hang on which rule comes first."""
    return rng.sample(marks, rng.choices([0, 1, 2], [25, 60, 15])[0])


@dataclass(frozen=True)
class Rule:
    name: str  # what it says, in plain words
    share: float  # of all rows: those it alone decides against the plain reading
    test: Test = lambda _: True
    restores: bool = False  # an exception to a later rule, giving the plain label back: it counts every row it decides


class Row(NamedTuple):
    query: str
    answer: str
    record: Record


@dataclass(frozen=True, kw_only=True)
class Task(ABC):
    domain: str
    body: str
    task_intent: str
    instruction: str
    answer_format: str | None = None
    pipeline_purpose: str = ""  # the `task_intent`, unless stated
    data_characteristics: str
    optimization_goals: str
    key_challenges: str
    matcher: str  # of the evaluator's functions, the one that grades an answer
    fixed_answers: bool = False
    # Percent right of 20 rows, by the family's solver: with the start prompt, and with one that tells the rules.
    solved: tuple[int, int] | None
    seed: int
    record: Callable[[random.Random], Record]
    render: Callable[[Record, random.Random], str]
    rules: tuple[Rule, ...]

    @abstractmethod
    def groups(self, rng: random.Random) -> Iterable[list[Row]]:
        """The rows drawn, by what decides them."""

    def fill(
        self,
        rng: random.Random,
        room: Counter[str],
        kind: Callable[[Record], tuple[str | None, str]],
        *,
        most: float = 1.0,
        beside: Sequence[Row] = (),
    ) -> list[Row]:
        """Rows until each *kind*, given beside the right answer, has filled its *room*: no text twice nor *beside*, no
        answer on more than *most* of all."""
        rows: list[Row] = []
        seen = {row.query for row in beside}
        held: Counter[str] = Counter()
        wanted, cap = room.total(), round(most * DRAWN)
        for _ in range(3_000_000):
            if len(rows) == wanted:
                return rows
            rec = self.record(rng)
            of, answer = kind(rec)
            if of is None or not room[of] or held[answer] >= cap:
                continue
            if (query := self.render(rec, rng)) not in seen:
                seen.add(query)
                rows.append(Row(query, answer, rec))
                room[of] -= 1
                held[answer] += 1
        raise RuntimeError(f"no record fills {+room}; answers held: {held.most_common(8)}")

    def rows(self) -> list[Row]:
        """Every prefix holds each group in the group's own share."""
        rng = random.Random(self.seed)
        placed: list[tuple[float, Row]] = []
        for group in self.groups(rng):
            rng.shuffle(group)
            placed += [((i + rng.random()) / len(group), row) for i, row in enumerate(group)]
        return [row for _, row in sorted(placed, key=lambda at: at[0])]


@dataclass(frozen=True, kw_only=True)
class Answer(Task):
    """An answer to write or work out, by rules that combine."""

    optimization_goals: str = "Maximize exact match of the answer."
    key_challenges: str = "The answers follow house conventions that depart from the plain reading in places; only the answers show where."
    answer: Callable[[Record, Collection[str]], str]  # by the rules named; by none of them, the plain reading
    several: float  # of all rows: those whose answer turns on two rules or more
    most: float = 1.0  # the largest share of the rows one answer may hold, so no constant answer pays

    def kind(self, rec: Record) -> tuple[str | None, str]:
        """The one rule its answer turns on, "several", or "plain"; None where two rules giving one answer hide each other.
        Beside it, the answer by every rule that holds."""
        held = {rule.name for rule in self.rules if rule.test(rec)}
        gold = self.answer(rec, held)
        turns = [name for name in held if self.answer(rec, held - {name}) != gold]
        if not turns:
            return ("plain" if self.answer(rec, ()) == gold else None), gold
        return (turns[0] if len(turns) == 1 else "several"), gold

    def groups(self, rng: random.Random) -> Iterable[list[Row]]:
        room = Counter(
            {rule.name: round(rule.share * DRAWN) for rule in self.rules} | {"several": round(self.several * DRAWN)}
        )
        room["plain"] = DRAWN - room.total()
        groups: dict[str | None, list[Row]] = {kind: [] for kind in room}
        for row in self.fill(rng, room, self.kind, most=self.most):
            groups[self.kind(row.record)[0]].append(row)
        return groups.values()


@dataclass(frozen=True, kw_only=True)
class Label(Task):
    """A label to choose: the first rule that speaks gives it, else the plain reading."""

    optimization_goals: str = "Maximize exact match of the label."
    key_challenges: str = (
        "The labels follow a house policy that departs from the plain reading in places; only the labels show where."
    )
    matcher: str = "em_match"
    fixed_answers: bool = True
    plain: Callable[[Record], str]
    labels: tuple[str, ...]
    floor: float = 0.05  # each label's least share of the rows, among those the plain reading gets right
    unplain: tuple[str, ...] = ()  # labels the plain reading never gives, or never rightly

    def decided(self, rec: Record) -> tuple[str, str]:
        """The label and what gives it."""
        for rule in self.rules:
            if (label := rule.test(rec)) is not None:
                return label, rule.name
        return self.plain(rec), "plain"

    def groups(self, rng: random.Random) -> Iterable[list[Row]]:
        restores = {rule.name for rule in self.rules if rule.restores}

        def against(rec: Record) -> tuple[str | None, str]:
            """The rule that decides against the plain reading, if one does, and the label."""
            label, by = self.decided(rec)
            agrees = by == "plain" or (by not in restores and label == self.plain(rec))
            return (None if agrees else by), label

        def right(rec: Record) -> tuple[str | None, str]:
            """The label, where the plain reading gets it right."""
            by, label = against(rec)
            return (None if by else label), label

        rows = self.fill(rng, Counter({rule.name: round(rule.share * DRAWN) for rule in self.rules}), against)
        # The rows the plain reading gets right level the labels.
        held = Counter(row.answer for row in rows)
        given = [label for label in self.labels if label not in self.unplain]
        need = Counter(dict.fromkeys(given, round(self.floor * DRAWN)))
        for _ in range(DRAWN - len(rows) - need.total()):
            need[min(given, key=lambda label: held[label] + need[label])] += 1
        rows += self.fill(rng, need, right, beside=rows)
        groups: dict[tuple[str, str], list[Row]] = {}
        for row in rows:
            groups.setdefault(self.decided(row.record), []).append(row)
        return groups.values()
