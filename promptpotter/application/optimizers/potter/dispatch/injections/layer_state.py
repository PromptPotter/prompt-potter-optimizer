import json
from collections.abc import Collection, Sequence

from promptpotter.application.optimizer_contract import Steer
from promptpotter.application.optimizers.fence import UntrustedText
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    CRITIQUE_MAX_CHARS,
    L3_NOTE_MAX_CHARS,
    L3_PLAN_MAX_CHARS,
    ElectionRow,
    InjectionKind,
    Item,
    election_table_rows,
    signal,
    trusted,
)
from promptpotter.application.optimizers.potter.dispatch.facade import PotterView, l1_overrides
from promptpotter.application.optimizers.potter.dispatch.l1_wire_schema import offers_param, param_offers
from promptpotter.application.optimizers.potter.dispatch.layout import (
    L1_GENERATE_LAYOUT,
    L1_LAYOUT_REGIONS,
    VOLATILE_REGION,
)
from promptpotter.application.optimizers.potter.dispatch.schemas import CLUSTERS_MAX
from promptpotter.application.optimizers.potter.records import L3Memory
from promptpotter.domain.arm_reading import ArmSamples
from promptpotter.domain.arms import Measured, arm_name
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.connector import unit_plural
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_state import CritiqueReadout
from promptpotter.domain.paired_reading import ArmKey, PairedReading, ReadingState, ReadPair, level_text
from promptpotter.domain.pipeline_schema import REPLY_FORM_FIELD, SCHEMA_RENAME_PARAM, PipelineNode
from promptpotter.domain.round import Round
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.value_tree import visibility_of

_PLAN_HEADER = "PLAN:\n"
_L3_NOTE_HEADER = "L3 NOTE TO L2:\n"


# Each cap carries its header's width: without it the cap re-cuts a legal full-length text UNMARKED.
@signal("plan", kind=InjectionKind.TRACE, char_cap=L3_PLAN_MAX_CHARS + len(_PLAN_HEADER), citable=True)
def _r_plan(b: PotterView) -> list[Item]:
    plan = b.ctx.slice(L3Memory).plan
    return trusted(_PLAN_HEADER + plan if plan else "")


@signal("l3_to_l2_note", kind=InjectionKind.DIRECTIVE, char_cap=L3_NOTE_MAX_CHARS + len(_L3_NOTE_HEADER), citable=False)
def _r_l3_to_l2_note(b: PotterView) -> list[Item]:
    note = b.ctx.slice(L3Memory).note
    return trusted(_L3_NOTE_HEADER + note if note else "")


_TARGET_PROMPT_HEADER = (
    "CURRENT PROMPTS — each node's fields, concatenated verbatim in this order; the operator's "
    "upstream/downstream framing is spliced around problem_description. A held field reaches the solver "
    "as shown whatever an edit says: text that restates or contradicts it costs the variant."
)


# Public: the behaviour scores read a round's held and empty fields back off the prompt it rendered.
HELD_PROMPT_FIELD_MARK = " — held, not yours to replace"
EMPTY_PROMPT_FIELD_MARK = " — empty: leave the anchor empty and your text is the whole field"


def _field_text(b: PotterView, node: PipelineNode, field: str) -> str:
    """As the solver is sent it: the reply form its evaluator lays is no field of the parent's own."""
    parent = b.lineage.parent
    return parent.reply_asked(node) if field == REPLY_FORM_FIELD else parent.prompt(node.name).fields.get(field, "")


# Never cut: an edit anchors on its text, and `L1GenerateKnobs.length_budget` bounds its growth.
@signal("rendered_prompt", kind=InjectionKind.TRACE, char_cap=None, citable=False)
def _r_rendered_prompt(b: PotterView) -> list[Item]:
    # Field by field: as one blob a replacement sweeps in neighbours, SPLICED it absorbs the framing.
    # A HELD field still renders: the fields replaced must fit around it. So does an EMPTY open one: `at` offers it.
    fields = [
        (Locus(node.name, f).name, text, HELD_PROMPT_FIELD_MARK if held else "" if text else EMPTY_PROMPT_FIELD_MARK)
        for node in b.pipeline_schema.prompt_nodes()
        for f in node.prompt_fields
        if (text := _field_text(b, node, f)) or f in node.open_prompt_fields
        for held in (f not in node.open_prompt_fields,)
    ]
    if not fields:
        return []
    # Label and text are one item, ending on the blank line an anchor is copied up to, the last field's too.
    return [
        *trusted(_TARGET_PROMPT_HEADER),
        *(Item(UntrustedText(f"[{locus}{mark}]\n{text}\n")) for locus, text, mark in fields),
    ]


@signal("l1_overrides", kind=InjectionKind.TRACE, char_cap=None, citable=False)
def _r_l1_overrides(b: PotterView) -> list[Item]:
    overrides = l1_overrides(b.ctx.slice(Steer), b.generate_row)
    return trusted(f"CURRENT L1 CONFIG: {json.dumps(overrides)}" if overrides else "")


@signal("l1_layout", kind=InjectionKind.TRACE, char_cap=None, citable=False)
def _r_l1_layout(b: PotterView) -> list[Item]:
    """Listed region → panels, the shape an edit takes, so each line is an edit ready to answer."""
    layout = b.generate_layout
    lines = [
        f'  "{region}": {json.dumps([p for p in layout.region(region) if p not in b.silent_l1_panels])}'
        for region in L1_LAYOUT_REGIONS
    ]
    offered = L1_GENERATE_LAYOUT.possible - b.silent_l1_panels
    if unplaced := sorted(offered - set(layout.all_placeholders())):
        lines.append(
            f"  in no region; to place one, add it to a region's list — {VOLATILE_REGION!r} unless the "
            f"failures need it read earlier: {json.dumps(unplaced)}"
        )
    return trusted(
        "CURRENT L1 LAYOUT — each region of l1_generate's OWN prompt, and the panels it reads "
        "there today:\n" + "\n".join(lines)
    )


# Never truncated: a renderer cannot know which half of an authored sentence matters.
@signal("task_context", kind=InjectionKind.TRACE, char_cap=None, citable=True)
def _r_task_context(b: PotterView) -> list[Item]:
    tc = b.target.framing
    if not tc:
        return []
    # The decomposed fields, then the description they were decomposed from (`task.md`'s body).
    pairs = [(k, v) for k, v in tc.to_dict().items() if v and k != "raw_description"]
    body = tc.raw_description.strip()
    if not pairs and not body:
        return []
    framing = "\n".join(f"  {k}: {v}" for k, v in pairs)
    return [*trusted("TASK CONTEXT:"), Item(UntrustedText("\n\n".join(part for part in (framing, body) if part)))]


# What bounds the critique panel: a cluster's size is its count, and a target needs only two of its rows.
CLUSTER_IDS_SHOWN = 12


def critique_axes(b: PotterView) -> tuple[str, ...]:
    """The one axis vocabulary: the critique names from it, and its panel keeps only what it names."""
    schema = b.pipeline_schema
    out: list[str] = []
    for node in schema.prompt_nodes():
        out.extend(Locus(node.name, f).name for f in node.open_prompt_fields)
        if b.offers_shots:
            out.append(Locus(node.name, SHOTS_KEY).name)
    for node in schema.running_nodes:
        out.extend(
            f"{node.name}.{pk}" if node.name else pk
            for pk in sorted(node.param_keys)
            if offers_param(schema, node, pk, schema_field_rename=b.generate.schema_field_rename)
        )
    return tuple(dict.fromkeys(out))


@signal("critique_axes", kind=InjectionKind.DIRECTIVE, char_cap=None, citable=False)
def _r_critique_axes(b: PotterView) -> list[Item]:
    return trusted(", ".join(critique_axes(b)))


def format_l1_critique_for_prompt(critique: CritiqueReadout | None, axes: Collection[str] | None = None) -> str:
    if not critique:
        return ""
    parts: list[str] = []
    pf = critique.get("priority_fix") or ""
    if pf:
        parts.append(f"Fix: {pf}")
    sa = list(critique.get("suggested_axes") or [])
    # The steer's own axis leads its menu, so `Fix:` and `Axes:` never name different things.
    head, colon, _ = pf.partition(":")
    lead = head.strip()
    if colon and all(part.isidentifier() for part in lead.split(".")):
        sa = [lead, *(a for a in sa if a != lead)]
    if axes is not None:
        sa = [a for a in sa if a in axes]
    if sa:
        parts.append(f"Axes: {', '.join(sa)}")
    if fh := critique.get("failure_highlights"):
        parts.append("Clusters (target ONE by its rows; the edit must hold for every row it spans):")
        for c in fh[:CLUSTERS_MAX]:
            ids = c["sample_ids"]
            # The panels' own mark, so a row this panel names is a row the generator may target.
            shown = " ".join(f"[{sample_tag(i)}]" for i in ids[:CLUSTER_IDS_SHOWN])
            more = f" +{len(ids) - CLUSTER_IDS_SHOWN}" if len(ids) > CLUSTER_IDS_SHOWN else ""
            parts.append(f"  {c['mechanism']} ({len(ids)} rows: {shown}{more}) — {c['claim']}")
    if not parts:
        return ""
    # `critique` is in the citation enum, and a variant grounding on it cites this heading.
    return "\n".join(["CRITIQUE (last round's failures, distilled):", *parts])


@signal("critique", kind=InjectionKind.TRACE, char_cap=CRITIQUE_MAX_CHARS, citable=True)
def _r_critique(b: PotterView) -> list[Item]:
    return trusted(format_l1_critique_for_prompt(b.critique, critique_axes(b)))


_SKILL_TIERS_TEXT = (
    "SKILL TARGET — the candidate is the body of an agent skill (a SKILL.md). Work on the first "
    "tier the data shows failing:\n"
    "  1 VALID — under 500 lines, and no instruction to leak secrets, disable checks or run "
    "unvetted downloads.\n"
    "  2 NO REPEATS — merge or delete guidance it restates, never append another version.\n"
    "  3 LIFT — delete a line whose removal would not lower the score, rather than reword it."
)


@signal("skill_tiers", kind=InjectionKind.DIRECTIVE, char_cap=None, citable=False)
def _r_skill_tiers(b: PotterView) -> list[Item]:
    if visibility_of(b.target.prompt_delivery(b.lineage.parent)) != "on_demand":
        return []
    return trusted(_SKILL_TIERS_TEXT)


_REBASE_CAPABILITY_TEXT = (
    'FORK PROPOSAL — your whole answer is {"reply": {"fork_proposal": {"reason": "<1-2 sentences>"}}}, '
    'nothing beside it; else it is {"reply": <the JSON asked for above>}, the default. Fork only when this lineage is '
    "exhausted (stalled, refining cannot recover); you judge WHETHER, the engine picks the "
    "individual it stands on and keeps this layer's memory. A fork changing nothing that only "
    "rewinds to where the line stands, or to the origin, is refused; its rounds count against "
    "the same budget."
)

_SCHEMA_RENAME_UNLOCK_TEXT = (
    " It may set unlock_schema_field_rename = true, letting the fork's L1 RENAME an output-schema "
    "field — only when the search stalls on what a field is FOR, not what it says."
)


@signal("rebase_capability", kind=InjectionKind.DIRECTIVE, char_cap=None, citable=False)
def _r_rebase_capability(b: PotterView) -> list[Item]:
    if not b.rebase_offered:
        return []
    schema = b.pipeline_schema
    unlocked = param_offers(schema, schema_field_rename=True)
    unlockable = not b.generate.schema_field_rename and any(
        o.row.key == SCHEMA_RENAME_PARAM for n in schema.nodes for o in unlocked.get(n.name, ())
    )
    directive = _REBASE_CAPABILITY_TEXT + (_SCHEMA_RENAME_UNLOCK_TEXT if unlockable else "")
    if not b.reelect_offer:
        return trusted(directive)
    # The one carrier of the labels `fork_proposal.stand_on` names, so it renders only beside the field.
    rounds = b.lineage.rounds
    lines = [_election_line(row, rounds) for row in election_table_rows(rounds)]
    stand = [f"  {label}: {_stand_on_read(s.reading)}" for label, s in b.reelect_offer.items()]
    return [
        *trusted(directive + _STAND_ON_TEXT),
        *trusted("\n".join([_ELECTIONS_HEADER, *lines, _STAND_ON_HEADER, *stand])),
    ]


_STAND_ON_TEXT = (
    " It may set stand_on = an arm label from STAND ON: the fork then continues from that arm, "
    "its round re-elected to it, instead of where the engine would stand it — only where that "
    "arm's cells contradict the pick that stands. An arm cut before its draw's end, or reading "
    "below the arm the line stands on, is declined."
)

_STAND_ON_HEADER = (
    "STAND ON — each label stand_on may name, read against the arm the line stands on now, on the cells both hold:"
)


def _stand_on_read(reading: PairedReading) -> str:
    if isinstance(reading, ReadPair):
        return reading.decided_text
    if reading.state is ReadingState.SAME_INDIVIDUAL:
        return "the arm the line stands on"
    return f"unpaired ({reading.state.value})"


_ELECTIONS_HEADER = (
    "ELECTIONS — each round's pick and how it won (locked in on part of its draw, or on the full "
    "draw), else the leader the line moved on to uncrowned, its reads as the parent in the "
    "rounds after, and the arms it beat; fitness on cells read."
)


def _read(rr: Round, key: ArmKey) -> str:
    fold = rr.folds.get(key)
    fitness = None if fold is None else fold.role("fitness")
    if fold is None or fitness is None or not fold.total:
        return "unscored"
    return f"{level_text(fitness.value, fitness.unit)} on {fold.total}"


def _how_won(rr: Round, key: ArmKey) -> str:
    arm = rr.arms[key]
    if isinstance(arm, Measured) and arm.locked_in is not None:
        walk = ArmSamples.of(arm, rr.folds[key], len(rr.caught.get(key, ())))
        drawn = "" if walk.own == walk.expected else f" of {walk.expected}"
        return f"locked in at {walk.own}{drawn} cells, {_read(rr, key)}"
    return f"on the full draw, {_read(rr, key)}"


def _election_line(row: ElectionRow, later: Sequence[Round]) -> str:
    rr = row.round
    label = {key: arm_name(key, arm, rr.round).label for key, arm in rr.arms.items()}
    if row.picked is not None:
        parts = [f"r{rr.round}: elected {label[row.picked]}, {_how_won(rr, row.picked)}"]
    elif row.moved_to is not None:
        parts = [
            f"r{rr.round}: none elected; moved on to {label[row.moved_to]} uncrowned, {_how_won(rr, row.moved_to)}"
        ]
    else:
        ref = rr.election.adopted
        held = f" (the adopted read {_read(rr, ref.arm)})" if ref and ref.arm in rr.arms else ""
        parts = [f"r{rr.round}: none elected{held}"]
    if (stood := row.stood_on) is not None:
        reads = [
            f"r{s.round} {_read(s, stood)}"
            for s in later
            if s.round > rr.round and s.election.adopted is not None and s.election.adopted.arm == stood
        ]
        if reads:
            parts.append("as the adopted: " + ", ".join(reads))
    if row.unelected:
        parts.append("unelected: " + ", ".join(f"{label[k]} {_read(rr, k)}" for k in row.unelected))
    return "  " + " · ".join(parts)


# Offered only where the round measured a backend fault (`PotterView.terminate_offer`): a layer
# shown it on a healthy round reads rows a prompt edit did not move as a broken backend, and aborts.
_TERMINATE_CAPABILITY_TEXT = (
    'TERMINATE PROPOSAL — the whole answer {{"reply": {{"terminate_proposal": {{"reason": "<what the operator must '
    'fix>"}}}}}} halts the cycle; any other is {{"reply": <the JSON asked for above>}}. '
    "THIS ROUND IT APPLIES: '{node}' failed on ~all {unit} (quota or rate limit), so "
    "every failure cluster is cascade noise from it — terminate now, naming that node."
)


@signal("terminate_capability", kind=InjectionKind.DIRECTIVE, char_cap=None, citable=False)
def _r_terminate_capability(b: PotterView) -> list[Item]:
    if (starved := b.terminate_offer) is None:
        return []
    return trusted(_TERMINATE_CAPABILITY_TEXT.format(node=starved, unit=unit_plural(b.target.measured_unit)))
