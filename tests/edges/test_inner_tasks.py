"""An L4 outer's panel (`application/inner/tasks.py`): its seats, its params, and what its generator is shown of
the inner cells."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import replace
from typing import Any, NamedTuple

import pytest
from factories import PROMPT_INFO, arm_state, fact_root, pipeline_schema, round_result, samples, workspace
from processes import REPO
from rules.identity_values import _L1
from world import Shared, World, shared_run

from edges.factories import L4_PANEL, l4_panel, on_jumping_clock, opened_round, set_cycle
from edges.identity_world import inner_seat
from promptpotter.application.bench.children import admission_failures, carried_writes, overlay_failures
from promptpotter.application.bench.cycle import RoundContext
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.datasets.authored import read_dataset_definition, runnable_definition
from promptpotter.application.inner.spawn import promptpotter_wire_adapter
from promptpotter.application.inner.tasks import InnerTasks
from promptpotter.application.inner.transcript import TranscriptUnread
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Calls, Children, Target
from promptpotter.application.optimizer_manifest import (
    base_optimizer_template,
    bench_choice,
    running_prompt,
    select_optimizer,
)
from promptpotter.application.optimizers.potter.dispatch.bundle import l1_target_schema
from promptpotter.application.optimizers.potter.dispatch.facade import DispatchHub, PotterView
from promptpotter.application.optimizers.potter.dispatch.layout import NODE_LAYOUTS
from promptpotter.application.optimizers.potter.knobs import L1GenerateKnobs
from promptpotter.application.optimizers.potter.l1 import parse_population
from promptpotter.application.optimizers.potter.records import Ladder
from promptpotter.application.origin import resolve_origin_opt_search_point
from promptpotter.application.pipeline_resolve import experiment_outside_run, served_pipeline
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain.bank import Sample
from promptpotter.domain.l4.cells import OUTER_PROMPT_FIELDS
from promptpotter.domain.l4.proxies import INNER_CAMPAIGN_KEY, nodes_banked
from promptpotter.domain.opt_search_point import Locus, NodePrompt, OptSearchPoint
from promptpotter.domain.optimizer_template import TEMPLATE_TOKEN_RE
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode
from promptpotter.domain.scoring import PipelineData
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import StepUsage
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, ResolvedDataset, resolve_dataset
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.shared.errors import DatasetAccessError, PayloadInvalidError
from promptpotter.shared.identity import default_identity

_RESEARCH = REPO / "research" / "datasets"


class _OuterPanel(NamedTuple):
    """The L4 outer's panel as a checkout resolves it, and the pipeline schema it is served."""

    stores: Stores
    dataset: ResolvedDataset
    panel: dict[str, Any]
    schema: Any


@pytest.fixture
def outer_panel() -> _OuterPanel:
    # A checkout resolves its research tier with no setting; a seat no committed tier holds is the
    # account's: a panel the account cannot resolve refuses at init, naming the seat.
    stores = build_stores(default_identity(), root=fact_root())
    dataset = resolve_dataset(stores, "promptpotter-self/multistep-gen")
    declared_panel = read_dataset_definition(dataset)
    assert declared_panel is not None and declared_panel.panel is not None, "guard"
    for seated in InnerTasks.model_validate(declared_panel.panel).datasets:
        try:
            resolve_dataset(stores, seated)
        except DatasetAccessError:
            write_yaml(
                stores.tenant_datasets.dataset_dir(seated) / DEFINITION_FILE,
                {"pipeline": {"connector": "termnorm"}, "campaign": {"optimization": {"degradation_threshold": 0.4}}},
            )
    definition = runnable_definition(dataset)
    served = served_pipeline(
        stores, definition.owner, endpoint=definition.endpoint, experiment=experiment_outside_run(stores, definition)
    )
    schema = parse_pipeline_response(asyncio.run(served).over(definition.pipeline))
    return _OuterPanel(stores, dataset, declared_panel.panel, schema)


def test_a_checkout_resolves_the_l4_panel_from_its_research_tier_and_refuses_an_unheld_seat(
    outer_panel: _OuterPanel,
) -> None:
    assert (outer_panel.dataset.tier, outer_panel.dataset.tier_root) == ("research", _RESEARCH), (
        "a checkout did not resolve the L4 panel from its own research tier"
    )
    unheld = "unheld/seed-0"
    unheld_seat = {"kind": "seat", "id": unheld, "inner_dataset": "unheld", "run_seed": 0}
    with pytest.raises(PayloadInvalidError):
        InnerTasks.model_validate({**outer_panel.panel, "tasks": [unheld_seat]}).resolve_cells(outer_panel.stores)


def test_an_invented_or_mistyped_param_is_refused_by_the_schema_that_declares_none(outer_panel: _OuterPanel) -> None:
    for overlay, reasons in (
        ({"l1_generate": {"invented_knob": 1}}, [("l1_generate.invented_knob", "unknown_param")]),
        ({"l1_critique": {"layout": "hdr"}}, [("l1_critique.layout", "type_mismatch")]),
        ({"l1_critique": {"layout": {"instruction": ["plan"]}}}, []),
    ):
        judged = overlay_failures(overlay, outer_panel.schema, running=PipelineParams())
        assert [(f.axis, f.reason) for f in judged] == reasons, (
            f"{overlay}: admitted a param the schema does not declare, or off its declared type"
        )


def _graded(outer_schema: Any) -> Any:
    """The outer's schema with one more tuned LLM node, `grade`."""
    grade = PipelineNode(
        name="grade", kind=NodeKind.LLM, current_config=NodeCall(model="m"), prompt_info=PROMPT_INFO, tunes_llm=True
    )
    return pipeline_schema([*outer_schema.declared_nodes, grade])


def test_an_individual_a_variation_wrote_an_invented_knob_on_is_refused_and_a_wipe_is_a_move(
    outer_panel: _OuterPanel,
) -> None:
    graded = _graded(outer_panel.schema)
    # On the outer's origin: each inner node's served start, where its slots stand.
    parent = OptSearchPoint.derive(
        [resolve_origin_opt_search_point(pipeline_params=PipelineParams(), schema=graded)],
        schema=graded,
        variation=_L1,
        changes={Locus("grade", "persona"): "You grade.", Locus("grade", "instruction"): "Answer {{combined_text}}."},
    )
    wiped = OptSearchPoint.derive([parent], schema=graded, variation=_L1, changes={Locus("grade", "persona"): ""})
    assert wiped.lineage.variations[0].loci == ["grade.persona"], (
        "a deletion is a move like any other: an emptied field is a locus the variation wrote"
    )
    assert wiped.lineage.parent_ids == [parent.id], "a wiped field lost its parent"
    refusals = admission_failures(wiped, {"l1_generate": {"invented_knob": 1}}, graded, carried=[])
    assert [f.axis for f in refusals] == ["l1_generate.invented_knob"], "an invented knob was admitted"


def test_each_carrier_writes_its_own_kind_and_a_write_off_it_is_refused_on_the_child(outer_panel: _OuterPanel) -> None:
    # A prompt locus the node does not declare, a config key aimed at a prompt field, and a node the
    # pipeline lacks are all refused on the child.
    _, config, carried = carried_writes(
        _graded(outer_panel.schema),
        writer="llm",
        prompt_loci={
            Locus("grade", "invented_field"): "x",
            Locus("grade", "persona"): "You grade strictly.",
            Locus("ghost", "persona"): "x",
        },
        overlay={"grade": {"instruction": "Answer."}},
        demo=(),
    )
    assert sorted(str(f.axis) for f in carried) == ["ghost", "grade.instruction", "grade.invented_field"], (
        "a write off its declared carrier reached the child"
    )
    assert config == {}, "a prompt field rode the config overlay"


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


def _view(outer_panel: RoundContext, parent: OptSearchPoint, node: str = "l1_generate") -> PotterView:
    """What *node*'s prompt renders from, round 1 having elected *parent*."""
    latest = round_result(1, arms=[arm_state("parent", individual=parent)], selected=parent.id)
    set_cycle(outer_panel.cycle, line=[outer_panel.cycle.rounds[0], latest])
    view = PotterView(BenchContext(outer_panel, NODE_MEMBERS.get(node)), Ladder())
    assert view.lineage.parent.id == parent.id, "vacuous — the subject is not the parent elected"
    return view


@on_jumping_clock
async def test_the_l4_generator_and_its_steer_are_shown_the_inner_optimizer_prompts_it_rewrites(
    world: World, l4_outer: Shared
) -> None:
    # The INNER campaigns' manifests', as the outer's origin, grown by whole length budgets past
    # 16,000 chars, shown whole at each node's own share, and no mandatory panel is refused.
    potter = select_optimizer(bench_choice("potter"), fact_root())
    budget = potter.knobs_of("l1_generate", L1GenerateKnobs).length_budget
    async with _l4_round(world.adopt(l4_outer)) as outer:
        start = outer.cycle.parent
        start_chars = sum(len(t) for p in start.prompts.values() for t in p.fields.values())
        grown_by = budget * -(-(16_001 - start_chars) // budget)
        fields = start.prompts["l1_generate"].fields
        grown_text = fields["instruction"] + ("\nRead every panel." * grown_by)[:grown_by]
        grown = NodePrompt(fields={**fields, "instruction": grown_text})
        origin = OptSearchPoint(prompts={**start.prompts, "l1_generate": grown})
        shown = "".join(i.text for i in _view(outer, origin).rendered("rendered_prompt")[0])
        subject_chars = len(shown)
        assert grown_text in shown and subject_chars > 16_000, (
            f"a {start_chars + grown_by}c parent the length budget admits renders as {subject_chars}c"
        )
        for node in ("l1_generate", "l2_context"):
            prompt = running_prompt(node, potter.node_config(node), potter.manifest)
            filled = DispatchHub.fill(prompt, _view(outer, origin, node))
            assert len(filled.rendered["rendered_prompt"]) >= subject_chars, (
                f"{node} was handed no subject — it acts on text it cannot see"
            )
            refused = set(filled.injections.dropped) & NODE_LAYOUTS[node].mandatory
            assert not refused, f"{node}: mandatory panel(s) refused by the budget: {sorted(refused)}"


@on_jumping_clock
async def test_a_mixed_panels_outer_nodes_are_each_shown_as_their_manifests(world: World, l4_outer: Shared) -> None:
    adopted = world.adopt(l4_outer)
    async with _l4_round(adopted) as outer:
        view = _view(outer, outer.cycle.parent)
        shown = "".join(i.text for i in view.rendered("rendered_prompt")[0])
    capo = select_optimizer(bench_choice("capo"), fact_root())
    run = read_dataset_definition(resolve_dataset(adopted.stores, L4_PANEL))
    assert run is not None and run.panel is not None, "guard"
    cells, _ = InnerTasks.model_validate(run.panel).resolve_cells(adopted.stores)
    seats = cells.by_dataset.values()
    laid = {cell.optimizer.name: set(cell.campaign.optimization.nodes) for cell in seats}
    assert laid["capo"] <= set(capo.manifest.nodes) and laid["potter"], (
        f"the panel laid another optimizer's nodes over its CAPO seat: {laid}"
    )
    base_text = base_optimizer_template(capo, "capo_mutate").instruction
    assert f"[capo_mutate.instruction]\n{base_text}" in shown, "a CAPO inner's prompt was never shown"
    potter_base = base_optimizer_template(select_optimizer(bench_choice("potter"), fact_root()), "l1_generate")
    assert f"[l1_generate.instruction]\n{potter_base.instruction}" in shown, (
        "the potter cell's prompt was never shown beside the CAPO cell's"
    )


def test_an_l4_cells_transcript_is_its_inner_run_read_in_the_buying_cycles_inner_tree(l4_outer: Shared) -> None:
    # Through the connector's door, on the spawn its session's scope lays, in the cycle that bought the
    # cells (`l4_outer`'s own): unread, the optimizer is told only that.
    said = l4_outer.made
    assert said, "vacuous — the origin measured no cell"
    for read in said:
        assert read is not None and read.heading == "INNER RUN", f"no inner run read: {read}"
        assert read.text.startswith("inner run ") and "UNREADABLE" not in read.text, read.text


@on_jumping_clock
async def test_a_replayed_l4_cell_reads_the_inner_run_of_the_cycle_that_bought_it(
    world: World, l4_outer: Shared
) -> None:
    adopted = world.adopt(l4_outer)
    (buyer,) = adopted.stores.campaigns.cycle_hops()
    assert inner_tree(adopted.stores, (buyer,)).campaigns.cycle_hops(), "guard: the copy lost the buyer's tree"
    replayed = await _transcripts(adopted)
    assert len(adopted.stores.campaigns.cycle_hops()) == 2, "guard: the re-open is no other cycle"
    assert [r.text for r in replayed] == [r.text for r in l4_outer.made], (
        "a replayed cell's critique read other words than its buying cycle's own"
    )


@on_jumping_clock
async def test_an_l4_arm_whose_every_cell_was_replayed_serves_a_measured_zero_bill_never_unknown(
    world: World, l4_outer: Shared
) -> None:
    adopted = world.adopt(l4_outer)
    (buyer,) = adopted.stores.campaigns.cycle_hops()
    await _transcripts(adopted)
    (replayer,) = set(adopted.stores.campaigns.cycle_hops()) - {buyer}

    def round_zero(hop: Any) -> Any:
        dash = served_dashboard(adopted.stores, hop)
        assert isinstance(dash, ServedDashboard), "guard: the dashboard is warm"
        [arm] = dash.rounds[0].candidates
        return arm.reading

    bought, replayed = round_zero(buyer), round_zero(replayer)
    assert bought.spend is not None and sum(bought.spend.billed_usd) > 0, f"guard: the buyer billed {bought.spend}"
    assert replayed.samples.cached == replayed.samples.scored, "guard: the re-open bought a cell"
    assert replayed.spend is not None, "an arm that sent nothing serves its bill as unknown"
    assert replayed.spend.billed_usd == [0.0] * len(replayed.spend.billed_usd), replayed.spend


@on_jumping_clock
async def test_a_replayed_l4_cell_whose_buyer_is_deleted_reads_unreadable_naming_no_cycle(
    world: World, l4_outer: Shared
) -> None:
    adopted = world.adopt(l4_outer)
    (buyer,) = adopted.stores.campaigns.cycle_hops()
    assert adopted.stores.campaigns.delete_campaign(buyer.campaign_id, keep_results=False), "guard"
    for read in await _transcripts(adopted):
        assert read is not None and TranscriptUnread.NO_BUYER in read.text and buyer.campaign_id not in read.text, read


@on_jumping_clock
async def test_a_replayed_l4_cell_whose_buyers_tree_is_reclaimed_reads_unreadable_saying_so(
    world: World, l4_outer: Shared
) -> None:
    adopted = world.adopt(l4_outer)
    (buyer,) = adopted.stores.campaigns.cycle_hops()
    adopted.stores.campaigns.delete_inner_tree((buyer,))
    for read in await _transcripts(adopted):
        assert read is not None and TranscriptUnread.GONE in read.text, read


@on_jumping_clock
async def test_an_l4_cell_whose_row_names_no_run_reads_unreadable_saying_so(world: World, l4_outer: Shared) -> None:
    async with _l4_round(world.adopt(l4_outer)) as outer:
        client = outer.cycle.session.backend_client
        read = client.connector.cell_transcript
        assert read is not None, "guard"
        for cell in outer.cycle.rounds[0].results:
            pipeline = cell.facts.pipeline
            assert pipeline.cell_report[INNER_CAMPAIGN_KEY], "the row names no run: vacuous"
            report = {k: v for k, v in pipeline.cell_report.items() if k != INNER_CAMPAIGN_KEY}
            said = read(client.workload, None, replace(pipeline, cell_report=report))
            assert said is not None and TranscriptUnread.UNNAMED in said, said


@on_jumping_clock
async def test_an_edit_a_mixed_panel_admits_reaches_the_inner_cells_request_and_one_severing_a_port_is_refused(
    world: World, l4_outer: Shared
) -> None:
    # Each step reads the proposals the step before parsed: the edit, then what the inner cell sent.
    base_text = base_optimizer_template(select_optimizer(bench_choice("capo"), fact_root()), "capo_mutate").instruction
    potter_base = base_optimizer_template(select_optimizer(bench_choice("potter"), fact_root()), "l1_generate")
    edit = {Locus("capo_mutate", "instruction"): base_text + " Keep the rewrite under 80 words."}
    severed = {Locus("capo_mutate", "instruction"): "Rewrite the prompt."}
    severed_potter = {
        Locus("l1_generate", f): "Propose variants."
        for f in OUTER_PROMPT_FIELDS
        if TEMPLATE_TOKEN_RE.findall(str(getattr(potter_base, f) or ""))
    }
    assert severed_potter, "vacuous — no potter field the outer edits carries a placeholder"
    async with _l4_round(world.adopt(l4_outer)) as outer:
        parent, schema = outer.cycle.parent, outer.cycle.session.bound_resolution.chain
        proposing = BenchContext(outer, NODE_MEMBERS.get("l1_generate")).read(Children)
        children = [proposing.child([parent], prompt_loci=loci) for loci in (edit, severed, severed_potter)]
        proposals = parse_population(children, parent, schema, runtime_failures=[])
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


# ---------------------------------------------------------------------------
# An L4 outer offers a field only where its inner cells ran the node
# ---------------------------------------------------------------------------


@on_jumping_clock
async def test_an_l4_outer_offers_no_field_of_a_node_its_inner_cells_never_ran(world: World, l4_outer: Shared) -> None:
    async with _l4_round(world.adopt(l4_outer)) as outer:
        target = BenchContext(outer, NODE_MEMBERS.get("l1_generate")).read(Target)
        schema, ran = target.schema, target.nodes_ran
    assert ran is not None and "l1_generate" in ran, f"the inner cells filed no node they ran: {ran}"
    plan = "l3_plan"
    offered = l1_target_schema(schema, None)
    held = l1_target_schema(schema, frozenset({"l1_generate"}))
    fields = [{n.name: n.open_prompt_fields for n in s.prompt_nodes()} for s in (offered, held)]
    assert fields[0][plan] and plan in offered.node_param_keys(), "vacuous — the outer's menu never offered the node"
    assert offered.node_param_keys() == schema.node_param_keys(), "an unobserved node roster narrowed the menu"
    assert not fields[1][plan] and plan not in held.node_param_keys(), "the menu offers a node no inner cell ran"
    assert fields[1]["l1_generate"], "the node that ran was held"


def test_an_in_process_cell_names_the_nodes_it_banked_so_one_that_never_fired_offers_no_field() -> None:
    first, second = (
        PipelineNode(name=name, kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True)
        for name in ("draft", "revise")
    )
    schema = pipeline_schema([first, second])
    ran = nodes_banked(PipelineData(terminal_node="draft", step_tokens={"draft": StepUsage()}))
    assert ran == {"draft"}, f"the cell names a node its row files no call of: {ran}"
    assert nodes_banked(PipelineData()) == frozenset(), "a row that reached no node named one"
    offered = {n.name: n.open_prompt_fields for n in l1_target_schema(schema, ran).prompt_nodes()}
    whole = {n.name: n.open_prompt_fields for n in l1_target_schema(schema, None).prompt_nodes()}
    assert whole["revise"], "vacuous: the menu never offered the second node"
    assert offered["draft"] and not offered["revise"], f"the menu offers a node no cell ran: {offered}"


@on_jumping_clock
async def test_an_l4_seat_whose_draws_overrun_its_search_split_refuses_its_outers_init_minting_nothing(
    world: World,
) -> None:
    # The potter seat draws 2 + 2 x 2 rows; five rows less two benched leave a search split of three,
    # which holds a round's two cells (no `search_split_below_round`) and not the line's six draws.
    l4_panel(world.stores, world.net, world.scratch)
    with pytest.raises(PayloadInvalidError) as refused:
        async with opened_round(world.stores, world.net, samples(5, "TRUE"), dataset=L4_PANEL):
            pass
    assert refused.value.code == "pipeline_config_invalid", f"refused otherwise: {refused.value}"
    assert "rows past its 3-row search split" in str(refused.value), f"another refusal fired: {refused.value}"
    assert "the panel's `inner_campaign` over" in str(refused.value), f"the refusal names no seat: {refused.value}"
    assert world.stores.campaigns.list_campaign_ids() == [], "the refused outer minted a campaign"
    inner = sorted((fact_root().home / ".inner").glob("*/*/campaigns/*"))
    assert not inner, f"the refused outer's seat minted an inner campaign: {inner}"
