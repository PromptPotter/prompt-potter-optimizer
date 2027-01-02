import json
import re
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from difflib import SequenceMatcher
from typing import Any, Literal, NamedTuple

from pydantic import Field

from promptpotter.domain.arms import ArmState, Proposal
from promptpotter.domain.cycle_paths import ArmKey, Subject
from promptpotter.domain.failures import failure_text, fatal_validation_failures
from promptpotter.domain.opt_search_point import Author, AuthorKind, Locus, OptSearchPoint, Variation, candidate_delta
from promptpotter.domain.said import Said
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.value_tree import LeafKind

LineSign = Literal["same", "gone", "new"]

# A sentence ends on its mark before a space and no small letter: neither "1. " nor "e.g. a".
_SENTENCE_END = re.compile(r"(?<=[^\d\s][.!?])\s+(?=[^a-z\s])")

# A person's press in the words its reader is told (`stores.py::press_words`).
type Who = Callable[[Author], str]


class WrittenBy(FrozenModel):
    """Who wrote a thing, as its reader is told."""

    kind: AuthorKind | None = Field(description="Null where no writer is on file, or where a rule of the run set it.")
    said: str


class ChangedLine(FrozenModel):
    sign: LineSign
    text: str
    by: WrittenBy | None = Field(default=None, description="Who wrote it, on a new line of a change several wrote.")


class Change(FrozenModel):
    """One locus that differs between two states: what it was is its `same` and `gone` lines, what it is now its `same`
    and `new` ones; a side with no line is absent there."""

    at: str = Field(description="The locus, as `node.key`.")
    kind: LeafKind
    lines: list[ChangedLine] = Field(
        description="Its text a sentence a line, blank lines left out; its value one line."
    )


class ChangedFrom(FrozenModel):
    """A candidate against one earlier state, which is named; the start itself, against none, by who wrote it alone."""

    to: Literal["start", "parent"]
    arm: ArmKey | None = Field(description="That state's own, as its `ArmName.key`; null where `changes` is.")
    said: str | None = Field(description="The state it is held against, in words; null on the start itself.")
    changes: list[Change] | None = Field(description="In the prompt's order; null where no round holds that state.")
    written: WrittenBy | None = Field(description="Who wrote what changed, in one sentence; null if none is on file.")


def _lines(value: Any) -> list[str]:
    if isinstance(value, str):
        kept = [line.rstrip() for line in value.splitlines() if line.strip()]
        return [piece for line in kept for piece in _SENTENCE_END.split(line)] or [value]
    if isinstance(value, tuple):
        return list(value)
    return json.dumps(value, ensure_ascii=False, indent=2, default=str).splitlines()


def value_text(value: Any) -> str:
    return value if isinstance(value, str) else "\n".join(_lines(value))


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
        return who(by)
    said = {"checkin": "the check-in", "dataset": "the dataset", "backend": "the backend", "campaign": by.label}
    step, model = said.get(by.kind) or by.name.rpartition(":")[2], (by.model or "").rpartition("/")[2]
    return step if not model else f"{step} ({model})" if whole else f"{step}, {model}"


# What a start's own layers did to it; every other author wrote it.
_LAID = {"backend": "served by ", "dataset": "laid by "}
_RANK = ("dataset", "backend", "campaign", "checkin", "step", "person", None)


class _Written(NamedTuple):
    """Whose a line is: its author, what a crossover or the block pool took it from, and a person's round."""

    by: Author | None = None
    taken: str | None = None
    round: int | None = None
    # Of the edit that laid it here, a take's too.
    kind: AuthorKind | None = None

    def said(self, who: Who, *, whole: bool = False) -> str:
        by = "a writer not on file" if self.by is None else author_said(self.by, who, whole=whole)
        if whole and self.round is not None:
            by += f", in round {self.round}"
        if self.taken is None:
            return by
        return f"taken from {self.taken}" + (f", {_LAID.get(self.by.kind, 'written by ')}{by}" if self.by else "")


def taken_over(address: str, label: str, earlier: list[Variation]) -> list[Variation]:
    """The one layer of a start another campaign's candidate, *label* at *address*, gives: whatever *earlier* wrote."""
    by = Author(kind="campaign", name=address, label=f"{Subject.parse_address(address).campaign_id}, {label}")
    loci = list(dict.fromkeys(name for edit in earlier for name in edit.loci))
    return [Variation(by=by, loci=loci, earlier=earlier)] if loci else []


def forebears(child: OptSearchPoint, held: Mapping[str, ArmState]) -> list[Variation]:
    """Every edit that led to *child*, its start's layers first, each with the texts it was handed."""
    held = {key: arm for key, arm in held.items() if key != child.id}
    if (main := next(map(held.get, child.lineage.parent_ids), None)) is None:
        return child.lineage.variations
    was = {at.name: held for at, held in main.individual.loci().items() if isinstance(held, str | tuple)}
    own = [(edit, {name: was[name] for name in edit.loci if name in was}) for edit in child.lineage.variations]
    return [*forebears(main.individual, held), *(e.model_copy(update={"was": given | e.was}) for e, given in own)]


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
            step.by, round=own.position.round or None if own and own.position and step.by.kind == "person" else None
        )
        if step.by.kind == "campaign":
            there = child.lineage.model_copy(update={"variations": step.earlier, "parent_ids": []})
            given = _writers(child.model_copy(update={"lineage": there}), at, {})
            wrote = _Written(taken=step.by.label)
        elif at.name in step.donated:
            given = {} if donor is None else _writers(donor.individual, at, held)
            wrote = _Written(taken="its donor" if donor is None else donor.label)
        elif at.name in step.blocks:
            wrote = _Written(taken=", ".join(step.blocks[at.name]))
        lines, wrote = [] if text is None else _lines(text), wrote._replace(kind=step.by.kind)
        out = {x: out.get(x) or (wrote._replace(by=given[x].by) if x in given else wrote) for x in lines}
    return out


def _credited(
    changes: list[Change], child: OptSearchPoint, held: Mapping[str, ArmState], who: Who
) -> tuple[list[Change], WrittenBy | None]:
    """*changes* with each new line's writer where they are several, and the one sentence that says them all."""
    loci = {at.name: at for at in child.loci()}
    of = {c.at: _writers(child, loci[c.at], held) for c in changes if c.at in loci}
    tally = Counter(of[c.at].get(x.text, _Written()) for c in changes for x in c.lines if x.sign == "new")
    # What only took lines away is its last writer's.
    last = [_Written(v.by, kind=v.by.kind) for v in child.lineage.variations if any(c.at in v.loci for c in changes)]
    # What a layer or a step drafted is said ahead of what a person changed in it.
    ranked = sorted(tally or last[-1:], key=lambda one: _RANK.index(one.by and one.by.kind))
    if not any(one.by or one.taken for one in ranked):
        return changes, None

    def signed(at: str, line: ChangedLine) -> ChangedLine:
        one = of[at].get(line.text, _Written()) if line.sign == "new" else None
        return line if one is None else line.model_copy(update={"by": WrittenBy(kind=one.kind, said=one.said(who))})

    first, *rest = ranked
    verb = {**_LAID, "step": "drafted by "}.get(first.by.kind if first.by else "", "written by ")
    said = ("" if first.taken else verb) + first.said(who, whole=True)
    for one in rest:
        lines = f"; {tally[one]} line{'' if tally[one] == 1 else 's'} {'' if one.taken else 'changed by '}"
        # Only a dataset is ranked ahead of what its backend serves.
        under = one.by is not None and one.by.kind == "backend" and not one.taken
        said += " over what the backend serves" if under else lines + one.said(who, whole=True)
    if rest:
        changes = [c.model_copy(update={"lines": [signed(c.at, x) for x in c.lines]}) for c in changes]
    return changes, WrittenBy(kind=first.kind, said=f"{said[0].upper()}{said[1:]}.")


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


def _unwritten(child: OptSearchPoint) -> OptSearchPoint:
    """What a start's layers were laid on: its settings, with no prompt."""
    return OptSearchPoint(pipeline_params=child.pipeline_params)


def written_in(
    child: OptSearchPoint, parent: OptSearchPoint | None, held: Mapping[str, ArmState], who: Who
) -> dict[str, WrittenBy | None]:
    """Who wrote each locus *child* changed off *parent*, or, a start, each its prompt holds."""
    return {c.at: _credited([c], child, held, who)[1] for c in changes(child, parent or _unwritten(child))}


def changed_from(arm: Proposal, held: Mapping[str, ArmState], who: Who = lambda _: "a person") -> list[ChangedFrom]:
    """*arm* against its parent, then against the start where that is another, the start itself by who wrote it; *held*
    is every arm up to its round by its individual's id, the start first. *who* says a person's press to its reader."""
    child, start = arm.individual, next(iter(held.values()), None)

    def against(to: Literal["start", "parent"], said: str, state: ArmState) -> ChangedFrom:
        made, written = _credited(changes(child, state.individual), child, held, who)
        return ChangedFrom(to=to, arm=ArmKey(state.individual.id), said=said, changes=made, written=written)

    out: list[ChangedFrom] = []
    if parents := child.lineage.parent_ids:
        parent = held.get(parents[0])
        donor = held.get(parents[1]) if len(parents) > 1 else None
        if parent is None:
            said = "its parent, which this run does not hold"
            return [ChangedFrom(to="parent", arm=None, said=said, changes=None, written=None)]
        crossed = "" if donor is None else f", crossed with {donor.label}"
        said = f"{'the start' if parent is start else f'its parent {parent.label}'}{crossed}"
        out.append(against("parent", said, parent))
        if parent is start:
            return out
    if start is not None and start.individual.id != child.id:
        out.append(against("start", "the start", start))
    elif not out and (written := _credited(changes(child, _unwritten(child)), child, held, who)[1]) is not None:
        out.append(ChangedFrom(to="start", arm=None, said=None, changes=None, written=written))
    return out


class Draft(FrozenModel):
    """A draft an arms gate offers, at the index `submit-arms` keeps it by."""

    said: Said = Field(description="Its title and, where keeping it would measure nothing, why.")
    changed_from: list[ChangedFrom] = Field(description="As `ServedArm.changed_from`.")
    prompt_fields: dict[str, dict[str, str]] = Field(
        description="Whole, each field it changed, `{node: {field: text}}`, as an arm changing it (`SubmittedArm.draft`) "
        "sends it back."
    )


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
            changed_from=(states := changed_from(draft, held)),
            prompt_fields={
                node: {field: text for field, text in prompt.fields.items() if Locus(node, field).name in moved}
                for moved in [{change.at for state in states[:1] for change in state.changes or ()}]
                for node, prompt in draft.individual.prompts.items()
            },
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
