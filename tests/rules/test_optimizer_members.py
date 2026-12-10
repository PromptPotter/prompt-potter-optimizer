"""What an optimizer's members draw and seed: potter's unseen rows, capo's init, a crossover's donor, an
L4 seat's split, a node's own rows (`application/optimizers/potter/members.py::unseen_prefix`,
`application/optimizers/variation/members.py::donor_take`, `application/bench/node_context.py::own_rows`)."""

import json
import random
from collections import Counter
from typing import Any

from factories import (
    PARENT,
    PROMPT_INFO,
    arm_key,
    defaulted_config,
    fact_root,
    measurement,
    measurements,
    pipeline_schema,
    prompted,
    round_result,
    sheet,
)

from promptpotter.application.bench.node_context import own_rows
from promptpotter.application.config_map import check_couplings
from promptpotter.application.inner.tasks import _overrun_split
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.optimizers.potter.dispatch.facade import line_reads
from promptpotter.application.optimizers.potter.members import seen_rows, unseen_prefix
from promptpotter.application.optimizers.rewrite import listed
from promptpotter.application.optimizers.variation.members import Cross, donor_take, most_donated
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pipeline_schema import PipelineNode
from promptpotter.domain.round import RoundRows


def test_a_draw_reads_the_lines_unseen_rows_first_then_the_longest_unread() -> None:
    # Round 1 crowns c0 on rows 0-4, c1 losing on 5-9; round 2 holds on the parent, read on 10-12.
    c0, c1 = arm_key("c0"), arm_key("c1")
    won = round_result(1, cells={c0: sheet(measurements([1.0] * 5)), PARENT: sheet(measurements([0.0] * 5))})
    won = won.model_copy(
        update={"sheets": RoundRows(cells={**won.held_rows.cells, c1: sheet(measurements([1.0] * 5, range(5, 10)))})}
    )
    held = round_result(2, improved=False, cells={PARENT: sheet(measurements([0.0] * 3, range(10, 13)))})
    read = line_reads([won, held])
    key = {s: measurement(s, 0.0).key for s in range(16)}
    assert read == {**{key[s]: 1 for s in range(5)}, **{key[s]: 2 for s in range(10, 13)}}, (
        "a row only an arm off the line read counted as seen, or a member's row went unread"
    )
    again = round_result(3, improved=False, cells={PARENT: sheet(measurements([0.0] * 4, range(3, 7)))})
    assert (seen_rows([won, held]), seen_rows([won, held, again])) == (0, 2), "a draw's seen rows miscounted"
    pool = [Sample(id=s, query=f"q{s}", ground_truth=None) for s in (12, 0, 7, 3, 15, 10)]
    for budget, drawn in ((2, [7, 15]), (4, [7, 15, 0, 3]), (6, [7, 15, 0, 3, 12, 10])):
        picked = unseen_prefix(pool, {s.key: read[key[s.id]] for s in pool if key[s.id] in read}, budget)
        assert [s.id for s in picked] == drawn, f"{budget}: a seen row led an unseen one, or the order moved"


def test_an_l4_seat_whose_draws_overrun_its_search_split_is_refused() -> None:
    # 250 rows less 100 held out leave 150: the origin's 30 and four rounds' 30 fit, a fifth does not;
    # capo's blocks re-read one span, which promises no unseen row.
    bank = Bank.of([Sample(id=i, query=f"q{i}", ground_truth="TRUE") for i in range(250)])
    split = {"bench": 100, "demo": 0, "tolerance": 0}
    for optimizer, rounds, refused in (("potter", 4, False), ("potter", 5, True), ("capo", 5, False)):
        nodes = {"adaptive_queue": {"config": {"sp_budget_round": 30}}} if optimizer == "potter" else {}
        optimization = {"optimizer": optimizer, "nodes": nodes, "budget": {"rounds": rounds}}
        config = defaulted_config({"sp_budget_origin": 30, "dataset_split": split, "optimization": optimization})
        selected = select_optimizer(config.optimization, fact_root())
        assert (_overrun_split(config, selected, bank) is not None) is refused, f"{optimizer} over {rounds} rounds"


def test_an_epsilon_a_tied_field_reaches_is_named_before_it_cuts_the_leader() -> None:
    """PoBB's shares sum to 1: a parent and k arms tie at 1/(k+1), and an ε there cuts a tied leader."""
    for epsilon, n_variants, collides in ((0.3, 3, True), (0.25, 3, True), (0.3, 2, False)):
        nodes = {
            "pobb": {"config": {"epsilon": epsilon, "epsilon_floor": epsilon}},
            "l1_generate": {"config": {"n_variants": n_variants}},
        }
        config = defaulted_config({"optimization": {"optimizer": "potter", "nodes": nodes}})
        selected = select_optimizer(config.optimization, fact_root())
        named = check_couplings(selected, config, config.optimization.budget)
        assert any(c.severity == "collision" for c in named) is collides, (
            f"ε {epsilon} over {n_variants} arms and their parent: the tie the check reads moved"
        )


def test_a_shot_count_is_inert_where_the_split_holds_out_no_demo_pool() -> None:
    """`CountKnob.coupling`: a capo draw's shots read nothing once `dataset_split.demo` is 0."""
    for demo, inert in ((0, True), (10, False)):
        split = {"bench": 20, "demo": demo, "tolerance": 0}
        config = defaulted_config({"dataset_split": split, "optimization": {"optimizer": "capo"}})
        selected = select_optimizer(config.optimization, fact_root())
        named = check_couplings(selected, config, config.optimization.budget)
        starved = [c for c in named if "dataset_split" in c.knobs]
        assert bool(starved) is inert, f"demo {demo}: a shot count read as live with no pool, or inert with one"
        assert all(c.knobs[0].endswith(".k_max") for c in starved), "the coupling named another knob than the count"


def test_capo_inits_reply_out_of_form_seeds_nothing_and_never_crashes() -> None:
    # A rewrite books a None as its one refused child: an array of blanks, read as in
    # form, left the round without one arm or a word; a reply nested past the parser's stack
    # crashed the init.
    for reply, seeded in (
        ('Here: ["  A.", "", "B."]', ["A.", "B."]),
        (json.dumps(["  ", ""]), None),
        ("[" * 5000 + "]" * 5000, None),
        ("[" + "1+" * 20000 + "1]", None),
        ("no array at all", None),
    ):
        assert listed(reply) == seeded, f"{reply[:20]!r} seeded {seeded}"


def test_a_crossover_donor_gives_a_minority_of_the_loci_the_two_differ_on() -> None:
    # A crossover child continues its main.
    solve = pipeline_schema([PipelineNode(name="solve", tunes_llm=False, prompt_info=PROMPT_INFO)])
    for differing in range(1, len(PROMPT_FIELDS) + 1):
        pair = Cross(*(prompted(**dict.fromkeys(PROMPT_FIELDS[:differing], side)) for side in "md"))
        sizes = Counter(
            None if (take := donor_take(pair, solve, random.Random(seed))) is None else len(take) for seed in range(40)
        )
        most = most_donated(differing)
        assert set(sizes) == ({None} if differing < 2 else set(range(1, most + 1))), (
            f"over {differing} differing loci the donor gave {dict(sizes)}"
        )
        assert differing < 2 or 2 * most < differing or (differing, most) == (2, 1), (
            f"over {differing} differing loci the donor may give {most}: the main is no longer major"
        )


def test_a_parents_own_rows_are_its_latest_cell_per_sample() -> None:
    parent, other = ArmKey("parent"), ArmKey("other")

    def ran(n: int, parents: dict[int, float]) -> Any:
        cells = {parent: sheet(measurement(s, g) for s, g in parents.items())}
        cells[other] = sheet([measurement(9, 1.0)])
        return round_result(n, cells=cells)

    for line, read in (
        ([], {}),
        ([ran(0, {0: 1.0, 1: 0.0})], {"0": 1.0, "1": 0.0}),
        ([ran(0, {0: 1.0, 1: 0.0}), ran(1, {1: 1.0})], {"0": 1.0, "1": 1.0}),
    ):
        rows = own_rows(line, parent)
        assert {c.key: c.grade.fitness for c in rows.cells} == read, (line, rows)
