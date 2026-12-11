"""What a node is shown (`application/bench/node_context.py`): the critique's rows, a panel rendered once, the
parent's tally, a crossed child's shots, a rewrite row's own data."""

from collections import Counter

import pytest
from factories import (
    PARENT,
    arm_state,
    fact_root,
    folder_of_rewrites,
    ledger_records,
    measurement,
    round_result,
    samples,
    sheet,
)
from offline_world import Router, prompt_node

from edges.factories import on_jumping_clock, opened_round, set_cycle, spend_book
from promptpotter.application.bench.cycle import RoundContext
from promptpotter.application.bench.node_context import BenchContext, measure_reference
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Children, Proposals, RoundSamples
from promptpotter.application.optimizer_manifest import bench_choice, running_prompt, select_optimizer
from promptpotter.application.optimizers.capo.members import ShotCrossover
from promptpotter.application.optimizers.gepa.members import GepaReflect, ParetoScores
from promptpotter.application.optimizers.potter.dispatch import facade
from promptpotter.application.optimizers.potter.dispatch.bundle import Item
from promptpotter.application.optimizers.potter.dispatch.facade import DispatchHub, PotterView
from promptpotter.application.optimizers.potter.dispatch.injections.panels import clustered_sample_ids
from promptpotter.application.optimizers.potter.dispatch.layout import NODE_LAYOUTS
from promptpotter.application.optimizers.potter.records import Ladder
from promptpotter.application.optimizers.rewrite import Rewrite
from promptpotter.application.runner.round import round_context
from promptpotter.application.scoring.walk import filed_entry
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.bank import Sample
from promptpotter.domain.opt_search_point import Locus, NodePrompt, OptSearchPoint, Variation
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.passes import SampleScoredRecord
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.scoring import GradedCell
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.measurement_context import MeasurementRole


@on_jumping_clock
async def test_gepas_reflection_round_robins_a_lineage_across_the_prompt_nodes(
    built_stores: Stores, offline: Router
) -> None:
    # Each reflection's child joins the population the next reflection reads.
    offline.backend.nodes = {
        "draft": prompt_node("draft", {"instruction": "Draft it."}),
        "review": prompt_node("review", {"instruction": "Review it.", "rubric": "Correctness."}),
    }
    split = {"bench": 0, "demo": 1}
    narrowed = {"minibatch": {"config": {"size": 1, "pareto_size": 1}}}
    gepa = {"optimizer": "gepa", "nodes": narrowed}
    async with opened_round(built_stores, offline, samples(3, "TRUE"), optimization=gepa, split=split) as reflected_on:
        origin = reflected_on.cycle.parent
        population = [origin]
        reflected = [await _reflected(reflected_on, offline, origin, population) for _ in range(3)]
    assert reflected == [{"draft"}, {"review"}, {"draft"}], (
        "GEPA's reflection did not round-robin a lineage across the prompt nodes"
    )


async def _reflected(
    reflected_on: RoundContext, offline: Router, origin: OptSearchPoint, population: list[OptSearchPoint]
) -> set[str]:
    """The nodes one reflection edits; its child joins *population*, measured as round 0 was."""
    points = reflected_on.cycle.points
    arms = [
        arm_state(
            "parent",
            individual=ind,
            resolved_params=points.job(ind).config_params.dump(),
            filed=filed_entry(points.job(ind), reflected_on.cycle.session),
        )
        for ind in population
    ]
    set_cycle(reflected_on.cycle, line=[round_result(0, arms=arms, selected=origin.id)])
    offline.llm.says = lambda _body: f"```\nRewritten in round {len(population)}.\n```"
    no_cells = RoundSamples(cells=[], order=[], block_size=0)
    drawn = round_context(reflected_on.cycle, reflected_on.round_num)
    drawn.drew = no_cells
    reflecting = BenchContext(drawn, NODE_MEMBERS.get("gepa_reflect"))
    (child,) = (await GepaReflect().propose(reflecting, Proposals([]))).proposals
    population.append(child.individual)
    set_cycle(
        reflected_on.cycle,
        population=population,
        slices=[ParetoScores(scores={child.individual.id: {}}, parent_id=child.individual.id)],
    )
    return {locus.split(".")[0] for locus in child.individual.lineage.variations[0].loci}


@on_jumping_clock
async def test_a_rewrite_row_under_its_own_name_proposes_and_its_child_lands_with_its_rows_changes(
    built_stores: Stores, offline: Router
) -> None:
    # A folder of rows alone, no code beside it: `reword` is the library's `rewrite`, made of its row's data.
    folder_of_rewrites(built_stores.root, "{was}, reworded")
    offline.llm.says = lambda _body: "<prompt>Reworded.</prompt>"
    mine = {"optimizer": "mine", "nodes": {"blocks": {"config": {"block_size": 2, "max_blocks": 2}}}}
    async with opened_round(built_stores, offline, samples(4, "TRUE"), optimization=mine) as seated:
        reword = seated.optimizer.member("reword")
        assert isinstance(reword, Rewrite)
        proposing = BenchContext(seated, reword)
        seeded = proposing.read(Children).child([seated.cycle.parent], changes_description="seeded")
        (child,) = (await reword.propose(proposing, Proposals([seeded]))).proposals
    assert not child.invalid, child.validation_failures
    assert child.individual.lineage.changes_description == "seeded, reworded", "the child lost its row's `changes`"
    assert "Reworded." in child.individual.model_dump_json(), "the reply never landed on the child"


@on_jumping_clock
async def test_the_critique_reads_every_row_the_parent_ran_worst_first_and_never_the_origins(
    built_stores: Stores, offline: Router
) -> None:
    # The origin misses rows 0-7; the elected parent ran 0-4, so the frontier keeps the origin's 5-7.
    trace = "\n".join(f"step {i}: premise {i * 7 % 13} rules out case {i * 5 % 11}" for i in range(140))
    bank = samples(8, "TRUE")
    offline.backend.answers = lambda _prompt, _query: False

    def ran(sid: int, grade: float) -> GradedCell:
        return measurement(
            sid, grade, objective=grade, sample_key=bank[sid].key, pipeline_data={"reasoning_trace": trace}
        )

    grades = {0: 0.6, 1: 0.1, 2: 0.4, 3: 0.1, 4: 0.3}
    own = [ran(sid, g) for sid, g in grades.items()]
    unbounded = {"transcripts": "unbounded", "transcript_chars": "unbounded"}
    optimization = {"optimizer": "potter", "origin_gate": "off"}
    async with opened_round(
        built_stores, offline, bank, optimization=optimization | {"nodes": {"l1_critique": {"config": unbounded}}}
    ) as seated:
        latest = round_result(1, arms=[arm_state("parent")], selected=PARENT, cells={PARENT: sheet(own)})
        set_cycle(seated.cycle, line=[seated.cycle.rounds[0], latest])
        view = PotterView(BenchContext(seated, NODE_MEMBERS.get("l1_critique")), Ladder())
        assert view.lineage.parent.id == PARENT, "vacuous — the subject is still the origin"
        spans = sorted(clustered_sample_ids(view))
        assert spans == sorted(view.ruler.position_of[bank[sid].key] for sid in grades), (
            f"the critique may cluster rows {spans}, not every one the parent itself ran"
        )
        shown = [i.row for i in view.rendered("sample_transcripts")[0] if i.whole]
        worst = [view.ruler.position_of[bank[sid].key] for sid in (1, 3, 4, 2, 0)]
        assert shown == worst, f"transcripts run {shown}, not the parent's worst first"
        potter = select_optimizer(bench_choice("potter"), fact_root())
        critique = running_prompt("l1_critique", potter.node_config("l1_critique"), potter.manifest)
        with scoped(book=spend_book()):
            filled = DispatchHub.fill(critique, view)
    assert filled.rendered["sample_transcripts"].count(trace) == len(grades), (
        "the critique was not handed every run its knobs declare, whole, past its budget"
    )


@on_jumping_clock
async def test_earlier_runs_show_an_earlier_candidates_miss_only_on_a_row_the_line_read(
    built_stores: Stores, offline: Router
) -> None:
    # The parent hits rows 0-3, the line's only reads; round 1's candidate c0 missed rows 0-5.
    bank = samples(8, "TRUE")
    offline.backend.answers = lambda _prompt, _query: False
    hits = sheet(measurement(sid, 1.0, objective=1.0, sample_key=bank[sid].key) for sid in range(4))
    missed = sheet(measurement(sid, 0.0, objective=0.0, sample_key=bank[sid].key) for sid in range(6))
    earlier = arm_state("c0", position=ArmPosition(round=1, idx=0, total=1))
    knobs = {"transcripts": "unbounded", "transcript_chars": "unbounded", "earlier_runs": True}
    potter = {"optimizer": "potter", "origin_gate": "off", "nodes": {"l1_critique": {"config": knobs}}}
    async with opened_round(built_stores, offline, bank, round_num=2, optimization=potter) as seated:
        origin = round_result(0, arms=[arm_state("parent")], selected=PARENT, cells={PARENT: hits})
        cells = {PARENT: hits, ArmKey(earlier.individual.id): missed}
        line = [origin, round_result(1, arms=[arm_state("parent"), earlier], selected=PARENT, cells=cells)]
        set_cycle(seated.cycle, line=line)
        view = PotterView(BenchContext(seated, NODE_MEMBERS.get("l1_critique")), Ladder())
        assert view.lineage.parent.id == PARENT and not [r for r in view.parent_rows if not r.hit], "vacuous"
        shown = sorted(i.row for i in view.rendered("sample_transcripts")[0] if i.whole and i.row is not None)
        read = sorted(view.ruler.position_of[bank[sid].key] for sid in range(4))
    assert shown == read, f"earlier runs shown on rows {shown}, not the line's read rows {read}"


@on_jumping_clock
async def test_one_prompt_renders_each_panel_once(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # L1's prompt is filled, then its wire schema reads which panels render nothing: one render serves both.
    bank = samples(8, "TRUE")
    offline.backend.answers = lambda _prompt, _query: False
    renders: Counter[str] = Counter()
    real = facade._rendered

    def counted(name: str, view: PotterView) -> tuple[list[Item], RoundWarningRecord | None]:
        renders[name] += 1
        return real(name, view)

    monkeypatch.setattr(facade, "_rendered", counted)
    async with opened_round(built_stores, offline, bank, optimization={"optimizer": "potter"}) as seated:
        own = [measurement(sid, 0.0, objective=0.0, sample_key=bank[sid].key) for sid in range(4)]
        parent = arm_state("parent", individual=seated.cycle.parent)
        latest = round_result(1, arms=[parent], cells={PARENT: sheet(own)}, selected=seated.cycle.parent.id)
        set_cycle(seated.cycle, line=[seated.cycle.rounds[0], latest])
        view = PotterView(BenchContext(seated, NODE_MEMBERS.get("l1_generate")), Ladder())
        potter = select_optimizer(bench_choice("potter"), fact_root())
        with scoped(book=spend_book()):
            DispatchHub.fill(running_prompt("l1_generate", potter.node_config("l1_generate"), potter.manifest), view)
        assert view.silent_l1_panels != NODE_LAYOUTS["l1_generate"].possible, "vacuous — nothing rendered"
    twice = sorted(name for name, n in renders.items() if n > 1)
    assert not twice, f"one prompt rendered {twice} more than once"


@on_jumping_clock
async def test_the_answer_tally_and_the_theta_l1_reads_are_the_parents_rows_never_the_frontiers(
    built_stores: Stores, offline: Router
) -> None:
    # The origin answers TRUE to all 8 rows; the elected parent ran 0-3, so the frontier keeps
    # the origin's 4-7.
    bank = [Sample(id=i, query=f"q{i}", ground_truth=("TRUE", "FALSE")[i % 2]) for i in range(8)]
    truths = {s.query: s.ground_truth for s in bank}
    offline.backend.answers = lambda _prompt, query: truths[query] == "TRUE"

    def said(sid: int, answer: str) -> GradedCell:
        hit = float(answer == bank[sid].ground_truth)
        truth = bank[sid].ground_truth
        return measurement(sid, hit, objective=hit, sample_key=bank[sid].key, predicted=answer, ground_truth=truth)

    origin = [said(sid, "TRUE") for sid in range(8)]
    own = [said(sid, answer) for sid, answer in enumerate(("TRUE", "FALSE", "TRUE", "TRUE"))]
    async with opened_round(built_stores, offline, bank, optimization={"optimizer": "potter"}) as seated:
        # An edit of the origin, so every panel the fill composes reads a node the pipeline declares.
        node, held = next(iter(seated.cycle.parent.prompts.items()))
        field_name, text = next(iter(held.fields.items()))
        edited = NodePrompt(fields={**held.fields, field_name: f"{text} Decide."})
        child = OptSearchPoint(prompts={**seated.cycle.parent.prompts, node: edited})
        parent = arm_state("parent", individual=child)
        latest = round_result(1, arms=[parent], cells={ArmKey(child.id): sheet(own)}, selected=child.id)
        set_cycle(seated.cycle, line=[seated.cycle.rounds[0], latest])
        view = PotterView(BenchContext(seated, NODE_MEMBERS.get("l1_generate")), Ladder())
        assert len(view.parent_rows) == len(own), "vacuous — the subject is not the parent's own rows"
        potter = select_optimizer(bench_choice("potter"), fact_root())
        with scoped(book=spend_book()):
            shown = DispatchHub.fill(
                running_prompt("l1_generate", potter.node_config("l1_generate"), potter.manifest), view
            ).rendered
        tally = shown["answer_distribution"]
        assert "TRUE 3 (75%)" in tally and "TRUE 7" not in tally, (
            f"the answer tally counts rows the parent never answered: {tally}"
        )
        judging, scorer = seated.cycle.difficulty.judging, seated.cycle.session.scoring.scorer
        theta = judging.frontier(scorer.graded(own))
        frontier = judging.frontier(scorer.graded([*own, *origin[4:]]))
        assert theta is not None and frontier is not None and theta.theta != frontier.theta, "vacuous"
    assert f"θ {theta.theta:+.3f}" in shown["measurand"], f"L1 is told another arm's θ: {shown['measurand']}"


# ---------------------------------------------------------------------------
# A member that writes shots holds a pool it may write from
# ---------------------------------------------------------------------------


async def test_a_crossed_child_keeps_the_shots_its_parents_hold(built_stores: Stores, offline: Router) -> None:
    # CAPO's shot crossover draws no demo pool: its grant is what the parents it crosses hold, so
    # every crossed child was refused before it was measured.
    capo = {"optimizer": "capo", "nodes": {"blocks": {"config": {"block_size": 2, "max_blocks": 1}}}}
    async with opened_round(
        built_stores, offline, samples(8, "TRUE"), optimization=capo, split={"bench": 0, "demo": 4}
    ) as crossed_on:
        cycle = crossed_on.cycle
        origin, schema = cycle.parent, cycle.session.bound_resolution.chain
        demo = [s.key for s in cycle.session.drawn.demo]
        shots = Locus(schema.prompt_nodes()[0].name, SHOTS_KEY)
        held = Variation(node="operator", mode="operator")
        parents = [origin.edited(held, schema=schema, changes={shots: keys}) for keys in (demo[:2], demo[2:])]
        set_cycle(cycle, population=parents)
        crossing = BenchContext(round_context(cycle, crossed_on.round_num), NODE_MEMBERS.get("shot_crossover"))
        mated = crossing.read(Children).child(parents)
        (child,) = (await ShotCrossover().propose(crossing, Proposals([mated]))).proposals
    assert child.individual.prompt(shots.node).shots and not child.validation_failures, (
        f"a crossed child was refused {[f.reason for f in child.validation_failures]}"
    )


@on_jumping_clock
async def test_a_reference_read_of_a_walking_proposal_files_its_cells_under_an_ordinal_no_walk_of_the_arm_holds(
    built_stores: Stores, offline: Router
) -> None:
    # The parent re-proposed verbatim walks two cells as a panel arm, then is read as the round's reference.
    async with opened_round(built_stores, offline, samples(4, "TRUE"), optimization={"optimizer": "potter"}) as ctx:
        cycle = ctx.cycle
        session, key = cycle.session, ArmKey(cycle.parent.id)
        pool = list(session.drawn.search)
        await measure_reference(ctx, cycle.parent, cycle.parent_point, pool[:2], role=MeasurementRole.PANEL)
        read = await measure_reference(ctx, cycle.parent, cycle.parent_point, pool, role=MeasurementRole.PROPOSER)
        campaigns = session.store.campaigns
        cells = [
            (r.position, r.walk)
            for r in ledger_records(campaigns.layout(session.hop).ledger)
            if isinstance(r, SampleScoredRecord) and r.round == 1 and r.arm == key
        ]
        opens_on = campaigns.standing_rounds(session.hop, moment=None).walk(1, key)
    assert len(pool) == 4 and len(read.rows) == 4, f"vacuous: the reference read {len(read.rows)} of {len(pool)}"
    at = session.bank.position_of
    assert cells == [(at[s.key], 0) for s in pool[:2]] + [(at[s.key], 1) for s in pool[2:]], (
        f"the reference read re-filed a cell or borrowed its panel walk's ordinal: {cells}"
    )
    assert opens_on == 2, f"the arm's next walk opens on {opens_on}, an ordinal its reference read's cells hold"
