from typing import Any

from promptpotter.application.optimizer_contract import Parent
from promptpotter.application.optimizers.fence import UntrustedText
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    ANSWER_LABEL_STEM,
    AXES_ENUM_PREVIEW,
    DEMO_QUERY_STEM,
    RECOMBINATION_VALUE_STEM,
    SCHEMA_DESCRIPTION_MAX_CHARS,
    InjectionKind,
    Item,
    rotated_by_round,
    signal,
    trusted,
)
from promptpotter.application.optimizers.potter.dispatch.facade import PotterView
from promptpotter.application.optimizers.potter.dispatch.l1_wire_schema import param_offers
from promptpotter.application.optimizers.potter.dispatch.layout import L1_GENERATE_LAYOUT
from promptpotter.application.scoring.formula.matchers import contracts
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.pipeline_schema import (
    ANSWER_AS_JSON,
    ANSWER_AS_TEXT,
    OUTPUT_SCHEMA_KEY,
    SCHEMA_DESCRIPTION_PREFIX,
    SCHEMA_TOGGLE_PARAM,
    PipelineNode,
    ReplyForm,
    described_field,
)
from promptpotter.domain.pool import Access, BlockPool, DemoPool


def _schema_description_block(node: PipelineNode, keys: list[str], current: dict[str, Any]) -> list[Item]:
    """Read off the point being improved, never the declaration, which shows the prose earlier winners replaced."""
    schema = current.get(OUTPUT_SCHEMA_KEY) or (node.output_schema.json_schema if node.output_schema else None)
    prose = {
        path: (described_field(schema, path) or {}).get("description")
        for path in (key.removeprefix(SCHEMA_DESCRIPTION_PREFIX) for key in keys)
    }
    return [
        *trusted(
            f"    {SCHEMA_DESCRIPTION_PREFIX}<path> — sent with the node's prompt, at most "
            f"{SCHEMA_DESCRIPTION_MAX_CHARS} characters each; rewrite any your edit contradicts:"
        ),
        Item(UntrustedText("\n".join(f"      {path}: {said or '(undescribed)'}" for path, said in prose.items()))),
    ]


def _schema_toggle_block(rows: tuple[str, ...], form: ReplyForm | None) -> list[Item]:
    """The only channel a precondition on an axis WITH a menu reaches L1: what scoring reads, and the *form* the
    scored node's text reply is asked, its labels the bank's own words."""
    note = " ".join(said for said in (*(c.reads for c in contracts(rows)), form.text if form else "") if said)
    lines = [
        f"    {SCHEMA_TOGGLE_PARAM}={ANSWER_AS_TEXT} REMOVES the output schema from the call: "
        f"{SCHEMA_DESCRIPTION_PREFIX}* then reach nothing, and answer_format alone places the answer."
    ]
    if note:
        lines.append(f"      the scorer reads: {note}")
    labels = [Item(UntrustedText(f"     {form.one_of}"))] if form and form.one_of else []
    return [*trusted("\n".join(lines)), *labels]


# Uncitable: a value-space menu is what a mutation may SAY, never why it should be made.
@signal("pipeline_param_catalogue", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_pipeline_param_catalogue(b: PotterView) -> list[Item]:
    schema = b.pipeline_schema
    # What the wire withholds, listed, would advertise a mutation L1 cannot make.
    by_node = param_offers(schema, schema_field_rename=b.generate.schema_field_rename)
    if not by_node:
        return []
    items: list[Item] = []
    for node_name, offered in by_node.items():
        node = schema.get_node(node_name)
        assert node is not None, "param_offers reads the declared nodes"
        described = [o.row.key for o in offered if o.described]
        bits: list[str] = []
        for o in sorted((o for o in offered if not o.described), key=lambda o: o.row.key):
            p = o.row.key
            if allowed := o.options:
                shown = list(allowed)[:AXES_ENUM_PREVIEW]
                preview = ", ".join(str(x) for x in shown)
                if len(allowed) > AXES_ENUM_PREVIEW:
                    preview += f", … (+{len(allowed) - AXES_ENUM_PREVIEW})"
                # Untold, a variant moving between indistinct rungs re-measures the configuration it started from.
                if same := schema.param_indistinct(node, p):
                    preview += f"; {'='.join(same)} identical here"
                bit = f"{p} [{preview}]"
            elif desc := o.row.description:
                bit = f"{p} ({desc[:40]})"
            else:
                bit = p
            bits.append(bit)
        # A bare `name:` reads as an axis whose values went missing.
        if not bits and not described:
            continue
        # The backend's own words: a param's name, its values and its description.
        items.append(Item(UntrustedText(f"  {node_name}: {', '.join(bits)}".rstrip())))
        if described:
            current = b.ctx.read(Parent).point.pipeline_params.node(node_name).laid_keys()
            items += _schema_description_block(node, described, current)
        # Only where the other arm is reachable: the cost of a move nobody can make is prompt mass.
        if ANSWER_AS_JSON in (schema.param_options(node, SCHEMA_TOGGLE_PARAM) or ()):
            scored = schema.scored_node
            items += _schema_toggle_block(b.target.contract_rows, scored.reply_form if scored else None)
    return [*trusted("PIPELINE PARAM CATALOGUE:"), *items] if items else []


# `off` renders nothing, so the prompt is bit-for-bit a no-pool ablation run.
_BLOCK_POOL_HEADERS: dict[Access, str] = {
    "open": "PROMPT BLOCK POOL (reuse one verbatim, adapt one, or write your own):",
    "closed": "PROMPT BLOCK POOL — a pooled field takes one of these ids, never your own text:",
}


@signal("block_pool", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_block_pool(b: PotterView) -> list[Item]:
    window = b.block_window()
    if not window:
        return []
    closed = b.ctx.access(BlockPool) == "closed"
    return [
        *trusted(_BLOCK_POOL_HEADERS[b.ctx.access(BlockPool)]),
        *(
            Item(
                UntrustedText(
                    "\n".join(
                        [f"  {field}:", *(f"    - {f'{blk.id}: ' if closed else ''}{blk.text}" for blk in blocks)]
                    )
                )
            )
            for field, blocks in window.items()
        ),
    ]


@signal("demo_pool", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_demo_pool(b: PotterView) -> list[Item]:
    if not b.offers_shots:
        return []
    by_key = {s.key: s for s in b.target.demo_split}
    held = {
        node.name: [by_key[k] for k in b.lineage.parent.prompt(node.name).shots]
        for node in b.pipeline_schema.prompt_nodes()
    }
    current = list({s.id: s for rows in held.values() for s in rows}.values())
    others = [s for s in b.ctx.drawn(DemoPool) if s not in current]
    k = min(b.generate.pool_window, len(others))
    window = rotated_by_round(others, b.round_num, k)[:k]
    shown = "; ".join(f"{node}: {', '.join(sample_tag(s.id) for s in rows) or 'none'}" for node, rows in held.items())
    header = (
        "DEMO POOL — rows held out as shots, never scored. `shots` REPLACES a node's shots with "
        f"the ids you list, in order, at most {b.generate.k_max}; omit a node to keep its shots. "
        f"Parent's shots — {shown}. Below: those, then {len(window)} of the {len(others)} others."
    )
    return [
        *trusted(header),
        *(
            Item(
                UntrustedText(
                    f"{sample_tag(s.id)} {' '.join(s.query.split())[:DEMO_QUERY_STEM]} -> "
                    f"{str(s.ground_truth)[:ANSWER_LABEL_STEM]}"
                )
            )
            for s in (*current, *window)
        ),
    ]


def _pool_items(b: PotterView, joins: str) -> list[Item]:
    header = (
        "RECOMBINATION POOL — the campaign's measured individuals, highest level first (the "
        "paired fitness lifts summed from the origin down its reads), an unread level last. "
        f"`recombinations` writes up to {b.recombine} children {joins}: each continues a "
        "`main`, an entry marked main (the current line), and takes from a `donor`, any other "
        "entry of any round, only the few loci `from_donor` names; every other locus is the "
        "main's, so a child invents nothing. Pick a donor measured strong where the main is "
        "weak, and say in `changes_description` what it brings."
    )
    items = trusted(header)
    for entry in b.recombination.pool:
        loci = entry.individual.loci()
        main = " main" if entry.main else ""
        own = " (the parent)" if entry.individual.id == b.lineage.parent.id else ""
        level = "unread" if entry.level is None else f"{entry.level:+.3f}"
        lines = [f"{entry.id} level {level}{main}{own}"]
        lines.extend(
            f"  [{locus.name}] "
            + (" ".join(str(loci[locus]).split())[:RECOMBINATION_VALUE_STEM] if locus in loci else "(unset)")
            for locus in b.recombination.loci
        )
        items.append(Item(UntrustedText("\n".join(lines))))
    return items


@signal("recombination_pool", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_recombination_pool(b: PotterView) -> list[Item]:
    return _pool_items(b, "beside your variants") if b.recombines("l1_generate") else []


# L2's own: a lever beside the layout and the overrides, its children L1's next round adds.
@signal("l2_recombination_pool", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_l2_recombination_pool(b: PotterView) -> list[Item]:
    return _pool_items(b, "that join the next round's arms") if b.recombines("l2_context") else []


@signal("l1_signal_catalogue", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_l1_signal_catalogue(b: PotterView) -> list[Item]:
    """ONLY what the wire schema cannot say: a constraint ACROSS the regions, binding the MERGED layout."""
    mandatory = sorted(L1_GENERATE_LAYOUT.mandatory - b.silent_l1_panels)
    return trusted(
        "L1 LAYOUT — the response schema's `l1_layout` carries the legal regions and the signal "
        "enum; pick from there and invent nothing.\n"
        "  The one rule it cannot state: after your edit is applied, each of these must still sit "
        f"under SOME region, or the whole edit rolls back —\n    {', '.join(mandatory)}"
    )
