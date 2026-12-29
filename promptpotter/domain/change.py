import json
import re
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from difflib import SequenceMatcher
from typing import Any, Literal, NamedTuple

from pydantic import Field

from promptpotter.domain.arms import ArmState, Proposal
from promptpotter.domain.failures import failure_text, fatal_validation_failures
from promptpotter.domain.opt_search_point import Author, Locus, OptSearchPoint, candidate_delta
from promptpotter.domain.said import Said
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.value_tree import LeafKind

LineSign = Literal["same", "gone", "new"]

# A sentence ends on its mark before a space and no small letter: neither "1. " nor "e.g. a".
_SENTENCE_END = re.compile(r"(?<=[^\d\s][.!?])\s+(?=[^a-z\s])")

# A person's press in the words its reader is told (`stores.py::press_words`).
type Who = Callable[[str], str]


def a_person(_press: str) -> str:
    return "a person"


class ChangedLine(FrozenModel):
    sign: LineSign
    text: str
    by: str | None = Field(default=None, description="Who wrote it, on a new line of a change several wrote.")


class Change(FrozenModel):
    """One locus that differs between two states: what it was is its `same` and `gone` lines, what it is now its `same`
    and `new` ones; a side with no line is absent there."""

    at: str = Field(description="The locus, as `node.key`.")
    kind: LeafKind
    lines: list[ChangedLine] = Field(
        description="Its text a sentence a line, blank lines left out; its value one line."
    )


class ChangedFrom(FrozenModel):
    """A candidate against one earlier state, which is named."""

    to: Literal["start", "parent"]
    said: str = Field(description="The state it is held against, in words.")
    changes: list[Change] | None = Field(description="In the prompt's order; null where no round holds that state.")
    written: str | None = Field(description="Who wrote what changed, in one sentence; null where no writer is on file.")


def _lines(value: Any) -> list[str]:
    if isinstance(value, str):
        kept = [line.rstrip() for line in value.splitlines() if line.strip()]
        return [piece for line in kept for piece in _SENTENCE_END.split(line)] or [value]
    if isinstance(value, tuple):
        return list(value)
    return json.dumps(value, ensure_ascii=False, indent=2, default=str).splitlines()


def changed_lines(was: list[str], now: list[str]) -> list[ChangedLine]:
    out: list[ChangedLine] = []
    for tag, a, b, c, d in SequenceMatcher(None, was, now).get_opcodes():
        if tag == "equal":
            out += [ChangedLine(sign="same", text=text) for text in was[a:b]]
        else:
            out += [ChangedLine(sign="gone", text=text) for text in was[a:b]]
            out += [ChangedLine(sign="new", text=text) for text in now[c:d]]
    return out


def author_said(by: Author, who: Who, *, whole: bool = False) -> str:
    """At a line's end, or, *whole*, in a sentence."""
    if by.kind == "person":
        return who(by.name)
    step, model = by.name.rpartition(":")[2], (by.model or "").rpartition("/")[2]
    return step if not model else f"{step} ({model})" if whole else f"{step}, {model}"


class _Written(NamedTuple):
    """Whose a line is: its author, what a crossover or the block pool took it from, and a person's round."""

    by: Author | None = None
    taken: str | None = None
    round: int | None = None

    def said(self, who: Who, *, whole: bool = False) -> str:
        by = "a writer not on file" if self.by is None else author_said(self.by, who, whole=whole)
        if whole and self.round is not None:
            by += f", in round {self.round}"
        return by if self.taken is None else f"taken from {self.taken}" + (f", written by {by}" if self.by else "")


def _writers(child: OptSearchPoint, at: Locus, held: Mapping[str, ArmState]) -> dict[str, _Written]:
    """Each line *child* holds at *at* by whose it is, down its parents to the first *held* no more."""
    own, loci = held.get(child.id), child.loci()
    # An individual is its content, so one reached again is its own forebear: each is read once.
    held = {key: arm for key, arm in held.items() if key != child.id}
    main, donor = ([held.get(key) for key in child.lineage.parent_ids] + [None, None])[:2]
    out = {} if main is None else _writers(main.individual, at, held)
    steps = [v for v in child.lineage.variations if at.name in v.loci]
    for step, text in (
        zip(steps, [*(v.was.get(at.name) for v in steps[1:]), loci.get(at)], strict=True) if steps else ()
    ):
        given: dict[str, _Written] = {}
        wrote = _Written(
            step.by, round=own.position.round if own and own.position and step.by.kind == "person" else None
        )
        if at.name in step.donated:
            given = {} if donor is None else _writers(donor.individual, at, held)
            wrote = _Written(taken="its donor" if donor is None else donor.label)
        elif at.name in step.blocks:
            wrote = _Written(taken=", ".join(step.blocks[at.name]))
        lines = [] if text is None else _lines(text)
        out = {x: out.get(x) or (wrote._replace(by=given[x].by) if x in given else wrote) for x in lines}
    return out


def _credited(
    changes: list[Change], child: OptSearchPoint, held: Mapping[str, ArmState], who: Who
) -> tuple[list[Change], str | None]:
    """*changes* with each new line's writer where they are several, and the one sentence that says them all."""
    loci = {at.name: at for at in child.loci()}
    of = {c.at: _writers(child, loci[c.at], held) for c in changes if c.at in loci}
    tally = Counter(of[c.at].get(x.text, _Written()) for c in changes for x in c.lines if x.sign == "new")
    # What only took lines away is its last writer's.
    last = [v.by for v in child.lineage.variations if any(c.at in v.loci for c in changes)][-1:]
    # What a step drafted is said ahead of what a person changed in it.
    ranked = sorted(tally or map(_Written, last), key=lambda one: one.by is None or one.by.kind == "person")
    if not any(one.by or one.taken for one in ranked):
        return changes, None

    def signed(at: str, line: ChangedLine) -> ChangedLine:
        by = of[at].get(line.text, _Written()).said(who) if line.sign == "new" else None
        return line.model_copy(update={"by": by})

    first, *rest = ranked
    verb = "" if first.taken else "drafted by " if first.by and first.by.kind == "step" else "written by "
    said = verb + first.said(who, whole=True)
    for one in rest:
        lines = f"{tally[one]} line{'' if tally[one] == 1 else 's'} {'' if one.taken else 'changed by '}"
        said += f"; {lines}{one.said(who, whole=True)}"
    if rest:
        changes = [c.model_copy(update={"lines": [signed(c.at, x) for x in c.lines]}) for c in changes]
    return changes, f"{said[0].upper()}{said[1:]}."


def moved_value(at: str, was: Any, now: Any) -> Change:
    """One setting that moved outside any candidate; ``None`` where a side lays none."""
    sides = ([] if value is None else _lines(value) for value in (was, now))
    return Change(at=at, kind="config", lines=changed_lines(*sides))


def changes(child: OptSearchPoint, base: OptSearchPoint) -> list[Change]:
    """`candidate_delta`'s loci, each with both its sides."""
    delta, mine, theirs = candidate_delta(child, base), child.loci(), base.loci()
    return [
        Change(
            at=locus.name,
            kind="config" if locus in delta.config else "shots" if locus.key == SHOTS_KEY else "prompt",
            lines=changed_lines(*(_lines(held[locus]) if locus in held else [] for held in (theirs, mine))),
        )
        for locus in delta.moved
    ]


def changed_from(arm: Proposal, held: Mapping[str, ArmState], who: Who = a_person) -> list[ChangedFrom]:
    """*arm* against its parent, then against the start where that is another; *held* is every arm up to its round by
    its individual's id, the start first. *who* says a person's press to its reader."""
    child, start = arm.individual, next(iter(held.values()), None)

    def against(to: Literal["start", "parent"], said: str, state: ArmState) -> ChangedFrom:
        made, written = _credited(changes(child, state.individual), child, held, who)
        return ChangedFrom(to=to, said=said, changes=made, written=written)

    out: list[ChangedFrom] = []
    if parents := child.lineage.parent_ids:
        parent = held.get(parents[0])
        donor = held.get(parents[1]) if len(parents) > 1 else None
        if parent is None:
            said = "its parent, which this run does not hold"
            return [ChangedFrom(to="parent", said=said, changes=None, written=None)]
        crossed = "" if donor is None else f", crossed with {donor.label}"
        said = f"its parent {parent.label}{', the start' if parent is start else ''}{crossed}"
        out.append(against("parent", said, parent))
        if parent is start:
            return out
    if start is not None and start.individual.id != child.id:
        out.append(against("start", f"the start {start.label}", start))
    return out


class Draft(FrozenModel):
    """A draft an arms gate offers, at the index `submit-arms` keeps it by."""

    said: Said = Field(description="Its title and, where keeping it would measure nothing, why.")
    changed_from: list[ChangedFrom] = Field(description="As `ServedArm.changed_from`.")


def drafts_of(proposals: Iterable[Proposal], held: Mapping[str, ArmState]) -> tuple[Draft, ...]:
    return tuple(
        Draft(
            said=Said(
                key=f"draft_{idx}",
                tone="warn" if (refused := fatal_validation_failures(draft.validation_failures)) else "quiet",
                label=f"draft {idx}",
                value=draft.individual.lineage.changes_description or "—",
                detail="invalid, never measured: " + "; ".join(map(failure_text, refused)) if refused else None,
            ),
            changed_from=changed_from(draft, held),
        )
        for idx, draft in enumerate(proposals)
    )


def moved_text(change: Change) -> str:
    """*change* on one line, where it cannot be drawn: a value as old → new, a text by its locus alone."""
    if change.kind != "config":
        return change.at
    was, now = (" ".join(x.text for x in change.lines if x.sign != sign) or "not set" for sign in ("new", "gone"))
    return f"{change.at}: {was} → {now}"


def change_text(states: list[ChangedFrom]) -> str | None:
    """The first of *states* on one line."""
    if not states or states[0].changes is None:
        return None
    return ", ".join(map(moved_text, states[0].changes)) or "nothing"
