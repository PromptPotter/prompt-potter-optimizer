import json
import re
from collections.abc import Iterable, Mapping
from difflib import SequenceMatcher
from typing import Any, Literal

from pydantic import Field

from promptpotter.domain.arms import ArmState, Proposal
from promptpotter.domain.failures import failure_text, fatal_validation_failures
from promptpotter.domain.opt_search_point import OPERATOR_SOURCE, OptSearchPoint, candidate_delta
from promptpotter.domain.said import Said
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.value_tree import LeafKind

LineSign = Literal["same", "gone", "new"]

# A sentence ends on its mark before a space and no small letter: neither "1. " nor "e.g. a".
_SENTENCE_END = re.compile(r"(?<=[^\d\s][.!?])\s+(?=[^a-z\s])")


class ChangedLine(FrozenModel):
    sign: LineSign
    text: str


class Change(FrozenModel):
    """One locus that differs between two states: what it was is its `same` and `gone` lines, what it is now its `same`
    and `new` ones; a side with no line is absent there."""

    at: str = Field(description="The locus, as `node.key`.")
    kind: LeafKind
    by: str | None = Field(description="Who wrote the value it holds now; null where more than one step lies between.")
    lines: list[ChangedLine] = Field(
        description="Its text a sentence a line, blank lines left out; its value one line."
    )


class ChangedFrom(FrozenModel):
    """A candidate against one earlier state, which is named."""

    to: Literal["start", "parent"]
    said: str = Field(description="The state it is held against, in words.")
    changes: list[Change] | None = Field(description="In the prompt's order; null where no round holds that state.")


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


def _writer(child: OptSearchPoint, locus: str, donor: ArmState | None) -> str | None:
    step = next((v for v in reversed(child.lineage.variations) if locus in v.loci), None)
    if step is None:
        return None
    if locus in step.donated:
        return f"taken from {'its donor' if donor is None else donor.label}"
    return "written by you" if step.node == OPERATOR_SOURCE else f"written by {step.node.rpartition(':')[2]}"


def moved_value(at: str, was: Any, now: Any) -> Change:
    """One setting that moved outside any candidate; ``None`` where a side lays none."""
    sides = ([] if value is None else _lines(value) for value in (was, now))
    return Change(at=at, kind="config", by=None, lines=changed_lines(*sides))


def changes(child: OptSearchPoint, base: OptSearchPoint) -> list[Change]:
    """`candidate_delta`'s loci, each with both its sides."""
    delta, mine, theirs = candidate_delta(child, base), child.loci(), base.loci()
    return [
        Change(
            at=locus.name,
            kind="config" if locus in delta.config else "shots" if locus.key == SHOTS_KEY else "prompt",
            by=None,
            lines=changed_lines(*(_lines(held[locus]) if locus in held else [] for held in (theirs, mine))),
        )
        for locus in delta.moved
    ]


def changed_from(arm: Proposal, held: Mapping[str, ArmState]) -> list[ChangedFrom]:
    """*arm* against its parent, then against the start where that is another; *held* is every arm up to its round by
    its individual's id, the start first."""
    child, start = arm.individual, next(iter(held.values()), None)
    out: list[ChangedFrom] = []
    if parents := child.lineage.parent_ids:
        parent = held.get(parents[0])
        donor = held.get(parents[1]) if len(parents) > 1 else None
        if parent is None:
            return [ChangedFrom(to="parent", said="its parent, which this run does not hold", changes=None)]
        made = [
            change.model_copy(update={"by": _writer(child, change.at, donor)})
            for change in changes(child, parent.individual)
        ]
        crossed = "" if donor is None else f", crossed with {donor.label}"
        said = f"its parent {parent.label}{', the start' if parent is start else ''}{crossed}"
        out.append(ChangedFrom(to="parent", said=said, changes=made))
        if parent is start:
            return out
    if start is not None and start.individual.id != child.id:
        out.append(ChangedFrom(to="start", said=f"the start {start.label}", changes=changes(child, start.individual)))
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
