"""What a run's candidates are made of: each element of their prompts, and each setting one of them moved, through the run."""

from collections.abc import Iterable, Mapping
from typing import NamedTuple

from pydantic import Field

from promptpotter.domain.arms import ArmState
from promptpotter.domain.change import Who, WrittenBy, value_text, written_in
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.pipeline_schema import PipelineNode, PipelineSchema
from promptpotter.domain.pool import PoolEntry
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.value_tree import LeafKind


class Carrier(FrozenModel):
    """One candidate, as what holds an element."""

    address: str = Field(description="As its `Candidate`'s.")
    label: str
    kept: bool = Field(description="Its round ended on it, so later ones were bred from it; the start always is.")


class ElementText(FrozenModel):
    """One text an element had."""

    came: str = Field(description="The address of the candidate it came in with.")
    text: str | None = Field(description="Null where that candidate took the element out.")
    written: WrittenBy | None
    held: list[str] = Field(description="The address of each candidate that holds it; none where it was taken out.")


class Element(FrozenModel):
    """One element of a step's prompt, or one setting of the step that a candidate moved."""

    node: str
    key: str
    kind: LeafKind
    always: bool = Field(description="Every prompt of its step has it: its text changes, it is never taken out.")
    open: bool = Field(description="Whether the optimizer may change it.")
    texts: list[ElementText] = Field(description="In the order they came; none where no candidate filled it.")


class RunElements(FrozenModel):
    candidates: list[Carrier] = Field(description="In the order they were walked, the start first.")
    elements: list[Element] = Field(description="Step by step, each in the order its prompt renders it.")
    adds: list[str] = Field(description="The steps whose prompt takes an element of a new name.")
    blocks: list[PoolEntry] = Field(description="The prompt blocks the run was given to draw from.")


class Walked(NamedTuple):
    carrier: Carrier
    state: ArmState


def run_elements(
    walked: list[Walked], held: Mapping[str, ArmState], schema: PipelineSchema, blocks: Iterable[PoolEntry], who: Who
) -> RunElements:
    """*walked* in order, the start first; *held* is every arm by its individual's id. A text an arm shares with its
    parent, or its donor, is theirs; any other came in with the arm."""
    texts: dict[Locus, list[ElementText]] = {}
    # Which text of each locus an individual holds, by its id.
    holding: dict[str, dict[Locus, int]] = {}
    for carrier, state in walked:
        child = state.individual
        parents = [key for key in child.lineage.parent_ids if key in holding]
        written = written_in(child, held[parents[0]].individual if parents else None, held, who)
        now: dict[Locus, str | None] = dict.fromkeys(holding[parents[0]] if parents else ())
        now |= {at: said for at, value in child.loci().items() if (said := value_text(value))}
        mine: dict[Locus, int] = {}
        for at, text in now.items():
            theirs = [n for key in parents if (n := holding[key].get(at)) is not None and texts[at][n].text == text]
            if not theirs:
                came = ElementText(came=carrier.address, text=text, written=written.get(at.name), held=[])
                texts.setdefault(at, []).append(came)
            if text is not None:
                mine[at] = theirs[0] if theirs else len(texts[at]) - 1
                texts[at][mine[at]].held.append(carrier.address)
        holding[child.id] = mine
    start = walked[0].carrier.address if walked else ""
    return RunElements(
        candidates=[one.carrier for one in walked],
        elements=[row for node in schema.running_nodes for row in _of_node(node, texts, start)],
        adds=[node.name for node in schema.running_nodes if node.adds_elements],
        blocks=list(blocks),
    )


def _of_node(node: PipelineNode, texts: Mapping[Locus, list[ElementText]], start: str) -> Iterable[Element]:
    """Its prompt's elements, an empty one it declares among them, its shots, then each setting a candidate moved."""
    own = {at.key: held for at, held in texts.items() if at.node == node.name}
    added = [key for key in own if node.takes_element(key)]
    for key in node.elements(added):
        if key in own or key in node.authored_prompt_fields:
            yield Element(
                node=node.name,
                key=key,
                kind="prompt",
                always=key not in added,
                open=key in node.open_elements(added),
                texts=own.pop(key, []),
            )
    for key, held in own.items():
        if key == SHOTS_KEY or any(text.came != start for text in held):
            kind: LeafKind = "shots" if key == SHOTS_KEY else "config"
            opened = (row := node.params.get(key)) is None or row.open
            yield Element(node=node.name, key=key, kind=kind, always=True, open=opened, texts=held)
