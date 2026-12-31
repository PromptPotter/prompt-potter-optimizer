"""The panels a call of potter's may read: one table, and what a set out of it must hold."""

from collections.abc import Collection, Iterator
from enum import StrEnum
from typing import NamedTuple, get_args

from pydantic import BaseModel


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
    shows: Shown | None = None
    # The calls it was paid for.
    bought_for: tuple[str, ...] = ()
    # The field of the call's own text it stands behind, where that is no choice of the call's (`PanelKnobs.behind`).
    behind: str | None = None


# In PLACE order, whatever a set's own: frozen in a run, then what moves with the prompt, then the round's own.
PANELS: dict[str, Panel] = {
    "task_context": Panel("the operator's framing of the task", behind="task_intent"),
    "skill_tiers": Panel("the order of work on a prompt that is an agent skill"),
    "rendered_prompt": Panel("the parent's prompts, field by field", shows=Shown.PROMPT, bought_for=("l1_generate",)),
    "pipeline_param_catalogue": Panel("the pipeline params an arm may set, and their values", shows=Shown.PARAMS),
    "measurand": Panel("what fitness measures and what crowns an arm"),
    "detectable_move": Panel("how many rows an edit must win to be told from noise"),
    "confounds": Panel("where the round's numbers are not what they look like"),
    "budget_state": Panel("the rounds and money left"),
    "block_pool": Panel("prompt blocks earlier campaigns earned"),
    "demo_pool": Panel("rows held out as shots, and the parent's own", shows=Shown.SHOTS),
    "answer_distribution": Panel("the parent's answers against the true ones, by class"),
    "evidence_health": Panel("how far the round's cells answered at all"),
    "diagnostics": Panel("the last elections, the backend's health and the layers' fires"),
    "training_questions": Panel(
        "the questions set aside for the writer and those raced, each with its right answer, and the parent's where wrong",
        shows=Shown.ROWS,
        bought_for=("l1_generate",),
    ),
    "failing_samples": Panel(
        "the rows the parent misses, each with its answer; beside training_questions, where a checker grades them alone",
        shows=Shown.ROWS,
        bought_for=("l1_generate",),
    ),
    "sample_transcripts": Panel("the runs of the lowest-scoring misses, quoted", shows=Shown.ROWS),
    "critique": Panel("l1_critique's clusters of the parent's misses, and its fix", bought_for=("l1_generate",)),
    "parent_rows": Panel("every row of the parent, hit or missed, one line each", shows=Shown.ROWS),
    "mutation_memory": Panel("the last rounds' arms, with what each won and lost", shows=Shown.EDITS),
    "l1_failures": Panel("L1's refused variants and the backend's failures"),
    "guard_breaches": Panel("what the checks caught in L3's last plan"),
    "escalation_panel": Panel("the stall, the exploration budget and L2's note", bought_for=("l1_generate",)),
    "plan": Panel("L3's strategy", bought_for=("l1_generate", "l2_context")),
    "l3_to_l2_note": Panel("L3's note to L2", bought_for=("l2_context",)),
    "l1_overrides": Panel("the call settings L2 has laid on l1_generate"),
    "l1_panels": Panel("the panels l1_generate reads, and the others it may"),
    "l2_recombination_pool": Panel("measured individuals l2_context may cross", shows=Shown.POOL),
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


def needed(call: str, reply: type[BaseModel] | None) -> dict[str, list[str]]:
    """What a set of *call*'s, answering in *reply* (``None``: in free text), holds one of, by why."""
    paid = {f"{name} was bought for it": [name] for name, panel in PANELS.items() if call in panel.bought_for}
    return paid | {
        f"its `{field}` names what that shows": [name for name, panel in PANELS.items() if panel.shows is mark.shown]
        for field, mark in (named(reply) if reply else ())
        if not mark.optional
    }


def panel_set(asked: Collection[str], call: str, reply: type[BaseModel] | None) -> list[str]:
    """*asked* as *call* reads it, in place order; RAISES on a name no panel has and on a set short of `needed`."""
    if unknown := sorted(set(asked) - PANELS.keys()):
        raise ValueError(f"{call} reads no panel {unknown}: pick from {list(PANELS)}")
    if lacking := [f"{' or '.join(of)} ({why})" for why, of in needed(call, reply).items() if not set(of) & set(asked)]:
        raise ValueError(f"{call} cannot do without {'; '.join(lacking)}")
    return [name for name in PANELS if name in asked]
