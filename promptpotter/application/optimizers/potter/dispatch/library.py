"""The panels a call of potter's may read: one table, and what a set out of it must hold."""

from collections.abc import Collection, Iterator
from enum import StrEnum
from typing import NamedTuple, get_args

from pydantic import BaseModel

from promptpotter.domain.optimizer_template import INJECTED_FIELD


class Shown(StrEnum):
    """What a reply names by a label or an id it was shown."""

    PROMPT = "prompt"
    PARAMS = "params"
    SHOTS = "shots"
    POOL = "pool"
    ROWS = "rows"
    EDITS = "edits"
    FORK = "fork"
    STOP = "stop"


class Names(NamedTuple):
    """On a reply field: what it names, so a set shows it; an *optional* field unshown leaves the schema instead."""

    shown: Shown
    optional: bool = False


class Panel(NamedTuple):
    # One sentence, read wherever a set is chosen: the node panel, L4's menu, L2's `l1_panels`.
    makes: str
    # Off for a menu and the prompt under edit: citing those grounds a mutation in itself.
    citable: bool = False
    shows: Shown | None = None
    # The calls it was paid for.
    bought_for: tuple[str, ...] = ()
    # The field of the call's own text it stands behind.
    behind: str = INJECTED_FIELD


# In PLACE order, whatever a set's own: frozen in a run, then what moves with the prompt, then the round's own.
PANELS: dict[str, Panel] = {
    "task_context": Panel("the operator's framing of the task", citable=True, behind="task_intent"),
    "skill_tiers": Panel("the order of work on a prompt that is an agent skill"),
    "rendered_prompt": Panel("the parent's prompts, field by field", shows=Shown.PROMPT),
    "pipeline_param_catalogue": Panel("the pipeline params an edit may set, and their values", shows=Shown.PARAMS),
    "measurand": Panel("what fitness measures and what crowns an arm", citable=True),
    "detectable_move": Panel("how many rows an edit must win to be told from noise", citable=True),
    "confounds": Panel("where the round's numbers are not what they look like", citable=True),
    "budget_state": Panel("the rounds and money left"),
    "block_pool": Panel("prompt blocks earlier campaigns earned"),
    "demo_pool": Panel("rows held out as shots, and the parent's own", shows=Shown.SHOTS),
    "recombination_pool": Panel("measured individuals l1_generate may cross, when it hosts that", shows=Shown.POOL),
    "plan": Panel("L3's strategy", citable=True, bought_for=("l1_generate", "l2_context")),
    "l3_to_l2_note": Panel("L3's note to L2", bought_for=("l2_context",)),
    "answer_distribution": Panel("the parent's answers against the true ones, by class", citable=True),
    "evidence_health": Panel("how far the round's cells answered at all", citable=True),
    "diagnostics": Panel("the last elections, the backend's health and the layers' fires", citable=True),
    "critique": Panel(
        "l1_critique's clusters of the parent's misses, and its fix", citable=True, bought_for=("l1_generate",)
    ),
    "failing_samples": Panel("the rows the parent misses, each with its answer", citable=True, shows=Shown.ROWS),
    "mutation_memory": Panel("the last rounds' edits, with what each won and lost", citable=True, shows=Shown.EDITS),
    "parent_rows": Panel("every row of the parent, hit or missed, one line each", citable=True, shows=Shown.ROWS),
    "l1_failures": Panel("L1's refused variants and the backend's failures", citable=True),
    "guard_breaches": Panel("what the checks caught in L3's last plan", citable=True),
    "escalation_panel": Panel(
        "the stall, the exploration budget and L2's note", citable=True, bought_for=("l1_generate",)
    ),
    "sample_transcripts": Panel("the runs of the lowest-scoring misses, quoted", citable=True, shows=Shown.ROWS),
    "l1_overrides": Panel("the call settings L2 has laid on l1_generate"),
    "l1_panels": Panel("the panels l1_generate reads, and the others it may"),
    "l2_recombination_pool": Panel("measured individuals l2_context may cross, when it hosts that", shows=Shown.POOL),
    "rebase_capability": Panel("how a layer proposes a fork, and the arms it may stand on", shows=Shown.FORK),
    "terminate_capability": Panel("how a layer stops a run its backend starved", shows=Shown.STOP),
}


def named(reply: type[BaseModel]) -> Iterator[tuple[str, Names]]:
    """Each field of *reply*, nested ones too, that names something shown."""
    for field, info in reply.model_fields.items():
        yield from ((field, mark) for mark in info.metadata if isinstance(mark, Names))
        for held in get_args(info.annotation):
            if isinstance(held, type) and issubclass(held, BaseModel):
                yield from named(held)


def shows(panels: Collection[str], shown: Shown) -> bool:
    return any(PANELS[name].shows is shown for name in panels)


def needed(call: str, reply: type[BaseModel]) -> dict[str, list[str]]:
    """What a set of *call*'s, answering in *reply*, holds one of, by why."""
    paid = {f"{name} was bought for it": [name] for name, panel in PANELS.items() if call in panel.bought_for}
    return paid | {
        f"its `{field}` names what that shows": [name for name, panel in PANELS.items() if panel.shows is mark.shown]
        for field, mark in named(reply)
        if not mark.optional
    }


def panel_set(asked: Collection[str], call: str, reply: type[BaseModel]) -> list[str]:
    """*asked* as *call* reads it, in place order; RAISES on a name no panel has and on a set short of `needed`."""
    if unknown := sorted(set(asked) - PANELS.keys()):
        raise ValueError(f"{call} reads no panel {unknown}: pick from {list(PANELS)}")
    if lacking := [f"{' or '.join(of)} ({why})" for why, of in needed(call, reply).items() if not set(of) & set(asked)]:
        raise ValueError(f"{call} cannot do without {'; '.join(lacking)}")
    return [name for name in PANELS if name in asked]
