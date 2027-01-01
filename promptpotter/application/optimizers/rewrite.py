"""The rewrite kind: an llm proposer whose reply holds the text a child lands. The kind owns the
reply's form and the landing; a member states only how it asks and whose child it writes."""

import ast
import re
from collections.abc import Callable, Mapping, Sequence
from string import Formatter
from typing import ClassVar, Literal

from pydantic import field_validator

from promptpotter.application import optimizer_contract
from promptpotter.application.optimizer_contract import (
    Calls,
    Children,
    CycleRead,
    Lineage,
    LlmNode,
    NodeContext,
    PromptArity,
    Proposals,
    Proposing,
    RewriteKnobs,
    Target,
)
from promptpotter.domain.arms import Proposal, Replied, joined_items
from promptpotter.domain.failures import ValidationFailure
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, VariationMode
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
from promptpotter.domain.pipeline_schema import PipelineNode
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.bounded_parse import parse_bounded
from promptpotter.shared.errors import OperatorInputError

_PROMPT_TAG = re.compile(r"<prompt>()|</prompt>")
ELEMENT_TAG = re.compile(r"""<element\s+name=["']([^"'<>]*)["']\s*>|</element>""")
_FENCE = "```"
_LANGUAGE_TAG = re.compile(r"^\S*\n")


def tag_blocks(raw: str, tag: re.Pattern[str]) -> tuple[list[tuple[str, str]] | None, str]:
    """The name (*tag*'s group) and stripped text of each block, to its last closing tag past every pair it holds itself,
    and the reply outside them; no blocks where one was never closed, as the one a cut reply ends in."""
    names, spans, depth, beside = list[str](), list[tuple[int, ...]](), 0, raw
    for found in tag.finditer(raw):
        if found[1] is not None:
            if not depth:
                names.append(found[1])
                spans.append(found.span())
            depth += 1
        elif spans:
            depth = max(0, depth - 1)
            spans[-1] = (*spans[-1][:2], *found.span())
    for start, *_, end in reversed(spans):
        beside = beside[:start] + beside[end:]
    if depth:
        return None, beside
    return [(name, raw[begun:closed].strip()) for name, (_, begun, closed, _) in zip(names, spans, strict=True)], beside


def tagged(raw: str) -> list[str] | None:
    """Every non-blank block: an answer comes after any echo of the template's example."""
    return [text for _, text in tag_blocks(raw, _PROMPT_TAG)[0] or () if text] or None


def fenced(raw: str) -> list[str] | None:
    """The body between the reply's first and last fence, its language tag dropped."""
    start, end = raw.find(_FENCE), raw.rfind(_FENCE)
    if start < 0 or end <= start:
        return None
    body = _LANGUAGE_TAG.sub("", raw[start + len(_FENCE) : end], count=1).strip()
    return [body] if body else None


def listed(raw: str) -> list[str] | None:
    """The reply's array of texts, stripped; ``None`` out of form, an array holding no non-blank
    string included."""
    start, end = raw.find("["), raw.rfind("]")
    try:
        found = parse_bounded(ast.literal_eval, raw[start : end + 1]) if 0 <= start < end else None
    except ValueError:
        return None
    if not isinstance(found, list) or not all(isinstance(s, str) for s in found):
        return None
    return [s.strip() for s in found if s.strip()] or None


# How a reply holds its texts; each form's one reader answers ``None`` on a reply out of it.
ReplyForm = Literal["tag", "fence", "array"]
READERS: Mapping[ReplyForm, Callable[[str], list[str] | None]] = {"tag": tagged, "fence": fenced, "array": listed}

# Where a slot's text comes from: the proposal edited, or its parent at that position.
Slot = Literal["proposal"] | int

_COUNTS = ("no", "one", "two", "three")


class RewriteData(StrictModel):
    """What a rewrite is made of, a `rewrite` row's `member_data`: every key stated, as a knob is."""

    form: ReplyForm
    # Each ``{{slot}}`` its call fills, by its source.
    slots: dict[str, Slot]
    # The child's change, worded (``{was}``, the proposal's own); none, it keeps its proposal's wording.
    changes: str | None

    @field_validator("changes")
    @classmethod
    def _fills_was_alone(cls, changes: str | None) -> str | None:
        named = [name for _, name, _, _ in Formatter().parse(changes or "") if name is not None]
        if strays := sorted(set(named) - {"was"}):
            raise ValueError(f"`changes` fills {{was}} alone, and names {strays}")
        return changes


def task_description(ctx: NodeContext, node: PipelineNode) -> str:
    """Ends on the reply form *node*'s origin asks: the extraction contract a paper's task
    descriptions state (CAPO App. D.1), and the names a prompt there may hold (`Target.names_said`)."""
    parts = [v for v in ctx.read(Target).framing.to_dict().values() if v]
    if form := ctx.read(Lineage).origin.reply_asked(node):
        parts.append(form)
    assert parts, "a start that says no task is refused (`mint.py::refuse_unstartable`)"
    return "\n".join(filter(None, (*parts, ctx.read(Target).names_said(node))))


def shown(ctx: NodeContext, individual: OptSearchPoint, node: PipelineNode) -> str:
    rewrites = ctx.knobs(RewriteKnobs).rewrites
    if rewrites == "prompt":
        return individual.render(node)
    return individual.prompt(node.name).fields.get(rewrites, "")


def rewritten(ctx: NodeContext, node: PipelineNode, base: OptSearchPoint, text: str) -> dict[Locus, str]:
    """Under ``prompt`` the reply lands in the node's slot and every other open element of *base* is emptied:
    it replaced the whole ``render()`` shown."""
    rewrites = ctx.knobs(RewriteKnobs).rewrites
    if rewrites != "prompt":
        return {Locus(node.name, rewrites): text}
    slot = node.prompt_info.rewrite_field if node.prompt_info else None
    assert slot is not None, "the preflight refuses a whole-prompt rewrite of a node with no slot"
    opened = node.open_elements(base.prompt(node.name).fields)
    return {**{Locus(node.name, f): "" for f in opened}, Locus(node.name, slot): text}


def out_of_form(ctx: NodeContext, raw: str) -> ValidationFailure:
    """An empty reply is the provider's failure, not the prompt's: missing data, never a verdict."""
    reason = PARSE_FAILURE_MALFORMED if raw.strip() else PARSE_FAILURE_TOOLING
    return ValidationFailure(axis=f"{ctx.node}.output", value=raw[:300], reason=reason)


class Rewrite(LlmNode, optimizer_contract.Proposer):
    """Made of data alone (`RewriteData`), it edits each live proposal: its template's
    ``task_description`` and each slot filled from its source. A child the walk already failed
    passes untouched: it will never be measured. A member asking otherwise subclasses it and
    states only how it asks."""

    # A subclass's, or its row's (`DataRewrite.built`); a blank one is refused at registration.
    name: str = ""
    prompt_arity: ClassVar[PromptArity] = "one"
    proposes: ClassVar[Proposing] = "edits"
    variation_mode: ClassVar[VariationMode] = "llm"
    knobs: ClassVar[type[StrictModel]] = RewriteKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Calls, Children, Lineage, Target})
    form: ClassVar[ReplyForm] = "tag"
    # The ``{{slot}}`` names its call fills beside its data's `slots`; any other is refused at selection.
    fills: ClassVar[frozenset[str]] = frozenset({"task_description"})
    asks_task: ClassVar[bool] = True

    def __init__(self, name: str = "", made: RewriteData | None = None) -> None:
        # A subclass is made of its own `form` and fills no slot from a source.
        self.name, self.made = name or self.name, made or RewriteData(form=self.form, slots={}, changes=None)

    def unknown_slots(self, template: OptimizerPromptTemplate) -> set[str]:
        return template.unknown_slots(self.fills | self.made.slots.keys())

    def texts(self, raw: str) -> list[str] | None:
        return READERS[self.made.form](raw)

    def _landed(
        self, ctx: NodeContext, node: PipelineNode, base: OptSearchPoint, raw: Replied[str]
    ) -> tuple[dict[Locus, str], list[ValidationFailure]]:
        """The reply's last text on *base* where it is in form, else one refused child."""
        texts = self.texts(raw.said)
        return ({}, [out_of_form(ctx, raw.said)]) if texts is None else (rewritten(ctx, node, base, texts[-1]), [])

    def child(
        self, ctx: NodeContext, node: PipelineNode, parents: Sequence[OptSearchPoint], raw: Replied[str], changes: str
    ) -> Proposal:
        written, failures = self._landed(ctx, node, parents[0], raw)
        return ctx.read(Children).child(
            parents, failures=failures, prompt_loci=written, changes_description=changes, built_from=[raw.item()]
        )

    def rewrite(self, ctx: NodeContext, proposal: Proposal, raw: Replied[str], changes: str | None = None) -> Proposal:
        """A reply out of form still names the proposal it refused."""
        written, failures = self._landed(ctx, ctx.read(Target).prompt_node, proposal.individual, raw)
        if failures:
            return proposal.model_copy(
                update={
                    "validation_failures": [*proposal.validation_failures, *failures],
                    "built_from": joined_items(proposal.built_from, [raw.item()]),
                }
            )
        return ctx.read(Children).edit(
            proposal, prompt_loci=written, changes_description=changes, built_from=[raw.item()]
        )

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals:
        calls, node, lineage = ctx.read(Calls), ctx.read(Target).prompt_node, ctx.read(Lineage)
        slots, changes = self.made.slots, self.made.changes
        wanted = len({s for s in slots.values() if s != "proposal"})
        mates = [lineage.parents(p.individual) for p in proposals.proposals] if wanted else []
        if lone := [len(m) for m in mates if len(m) != wanted]:
            raise ValueError(f"a crossover merges {_COUNTS[wanted]} parents; an offspring names {lone[0]}")
        template, task = calls.prompt(), task_description(ctx, node)
        live = [i for i, p in enumerate(proposals.proposals) if not p.invalid]

        def source(i: int, slot: Slot) -> OptSearchPoint:
            return proposals.individuals[i] if slot == "proposal" else mates[i][slot]

        answers = await calls.ask_each(
            {
                i: template.compile_prompt(
                    task_description=task, **{name: shown(ctx, source(i, s), node) for name, s in slots.items()}
                )
                for i in live
            }
        )
        edited = list(proposals.proposals)
        for i, raw in zip(live, answers, strict=True):
            was = edited[i].individual.lineage.changes_description
            edited[i] = self.rewrite(ctx, edited[i], raw, None if changes is None else changes.format(was=was))
        return Proposals(edited)


class DataRewrite(Rewrite):
    """The library's ``rewrite``: each row naming it runs a rewrite of its own, made of the row's data."""

    name = "rewrite"
    made_of = RewriteData

    def built(self, node: str, data: Mapping[str, object] | None) -> Rewrite:
        return Rewrite(node, OperatorInputError.validating(self.made_of, data, under=("nodes", node, "member_data")))


REWRITE = DataRewrite()
