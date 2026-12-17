"""An L4 outer's panel (`application/inner/tasks.py`): an edit its mixed panel admits reaches the inner cell's
request."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import pytest
from factories import fact_root, samples, workspace
from world import Shared, World, shared_run

from edges.factories import L4_PANEL, l4_panel, on_jumping_clock, opened_round
from edges.identity_world import inner_seat
from promptpotter.application.bench.cycle import RoundContext
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.inner.spawn import promptpotter_wire_adapter
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Calls, Children, Target
from promptpotter.application.optimizer_manifest import base_optimizer_template, bench_choice, select_optimizer
from promptpotter.application.optimizers.potter.l1 import parse_population
from promptpotter.domain.bank import Sample
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_template import INJECTED_FIELD, TEMPLATE_TOKEN_RE, OptimizerPromptTemplate
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.shared.identity import default_identity


@pytest.fixture(scope="module")
def l4_outer(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """`L4_PANEL`'s outer opened once, its potter and CAPO seats' inner campaigns banked: ~2.2 s
    once, ~0.3 s a fact re-opening its own copy, each inner cell read back off the archive. It
    makes what its origin's cells' transcripts read in the cycle that bought them: a re-opened copy
    is another campaign, whose inner tree ran none, replaying them."""
    return shared_run(tmp_path_factory, _transcripts)


async def _transcripts(world: World) -> list[Any]:
    """What the critique is shown of each origin cell of an outer opened in *world*."""
    async with _l4_round(world) as outer:
        target = BenchContext(outer, NODE_MEMBERS.get("l1_critique")).read(Target)
        return [target.transcript(cell) for cell in outer.cycle.rounds[0].results]


@asynccontextmanager
async def _l4_round(world: World) -> AsyncIterator[RoundContext]:
    """Round 1 of an L4 outer over a mixed panel, opened through run init's door."""
    l4_panel(world.stores, world.net, world.scratch)
    async with opened_round(world.stores, world.net, samples(8, "TRUE"), dataset=L4_PANEL) as outer:
        yield outer


@on_jumping_clock
async def test_an_edit_a_mixed_panel_admits_reaches_the_inner_cells_request_and_one_severing_a_port_is_refused(
    world: World, l4_outer: Shared
) -> None:
    # Each step reads the proposals the step before parsed: the edit, then what the inner cell sent.
    base_text = base_optimizer_template(
        select_optimizer(bench_choice(fact_root(), "capo"), fact_root()), "capo_mutate"
    ).instruction
    potter_base = base_optimizer_template(
        select_optimizer(bench_choice(fact_root(), "potter"), fact_root()), "l1_generate"
    )
    edit = {Locus("capo_mutate", "instruction"): base_text + " Keep the rewrite under 80 words."}
    severed = {Locus("capo_mutate", "instruction"): "Rewrite the prompt."}
    severed_potter = {
        Locus("l1_generate", f): "Propose variants."
        for f in OptimizerPromptTemplate.RENDER_ORDER
        if f != INJECTED_FIELD
        if TEMPLATE_TOKEN_RE.findall(str(getattr(potter_base, f) or ""))
    }
    assert severed_potter, "vacuous — no potter field the outer edits carries a placeholder"
    async with _l4_round(world.adopt(l4_outer)) as outer:
        parent, schema = outer.cycle.parent, outer.cycle.session.bound_resolution.chain
        proposing = BenchContext(outer, NODE_MEMBERS.get("l1_generate")).read(Children)
        children = [proposing.child([parent], prompt_loci=loci) for loci in (edit, severed, severed_potter)]
        proposals = parse_population(children, parent, schema, runtime_failures=[], schema_field_rename=False)
    assert proposals[0].validation_failures == [], "a valid edit of CAPO's prompt was refused"
    for severing in proposals[1:]:
        assert severing.validation_failures, "an edit severing a mixed panel cell's port was measured"
    assert proposals[0].individual.lineage.variations[0].loci == ["capo_mutate.instruction"], (
        "the edit's locus is missing from the variation that proposed it"
    )
    sent_point = proposals[0].individual.to_job_search_point(schema=schema, framing=TaskDecomposition(), demo=())
    payload = promptpotter_wire_adapter(
        Sample(id=0, query="justlogic-d234/seed-0", ground_truth=None), sent_point.pipeline_params
    )
    capo_seat = await inner_seat(
        workspace(default_identity("outer")), world.net, "capo", payload["optimizer_prompt_overrides"]
    )
    sent = (
        BenchContext(capo_seat, capo_seat.optimizer.member("capo_mutate"))
        .read(Calls)
        .prompt()
        .compile_prompt(task_description="sort the list", instruction="Sort it.")
    )
    assert sent.endswith("Keep the rewrite under 80 words."), "the inner cell ran the parent"
