"""Rules of an optimizer's selection (`application/optimizer_manifest.py`, `application/optimizer_contract.py`):
what a steer and an L2 layout land on, what a treatment keys, and what a member's template may fill."""

from pathlib import Path
from typing import Any

import pytest
from factories import BENCH_TARGET, fact_root, folder_of_rewrites, prompted

from promptpotter.application import optimizers
from promptpotter.application.bench.children import length_failures
from promptpotter.application.optimizer_contract import Steer
from promptpotter.application.optimizer_manifest import (
    behaviour_key,
    bench_choice,
    optimizer_names,
    running_prompt,
    select_optimizer,
    steered_selection,
)
from promptpotter.application.optimizers import member_files
from promptpotter.application.optimizers.potter.dispatch.layout import (
    NODE_LAYOUTS,
    VOLATILE_REGION,
    resolve_node_layout,
)
from promptpotter.application.optimizers.potter.dispatch.schemas import L2ContextOutput
from promptpotter.application.optimizers.potter.knobs import L1GenerateKnobs
from promptpotter.application.optimizers.potter.members import l2_steer
from promptpotter.application.optimizers.potter.records import L1Layout
from promptpotter.application.optimizers.rewrite import Rewrite
from promptpotter.application.pipeline_responses import optimizer_roster
from promptpotter.application.run_stop import run_end
from promptpotter.domain.campaign_config import CallTarget, OptimizerChoice
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.opt_search_point import IndividualLineage, Variation
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_params import resolved_key
from promptpotter.domain.pipeline_schema import ManifestNodeOverlay
from promptpotter.domain.pool import EARNED_SOURCE
from promptpotter.shared.errors import FileKind, OptimizerOutputError, PotterError


def test_under_author_no_round_opens_on_a_member_whose_writes_nothing_walking_reads() -> None:
    # Unread, the critique and the stall ladder bill text no member reads; under `review` the generator reads them.
    for gate, opens in (
        ("off", ["l1_critique", "escalation"]),
        ("review", ["l1_critique", "escalation"]),
        ("author", []),
    ):
        plan = select_optimizer(bench_choice("potter").model_copy(update={"arm_gate": gate}), fact_root()).plan
        opened = [m.name for m in (*plan.adapters, plan.controller) if m is not None]
        assert opened == opens, f"under `{gate}` a round opens on {opened}"


def test_a_steer_lands_capped_on_the_rounds_selection_never_on_the_configs() -> None:
    # Uncapped, one L2 answer buys a round any number of arms its campaign never priced.
    choice = bench_choice("potter")
    base = select_optimizer(choice, fact_root()).knobs_of("l1_generate", L1GenerateKnobs)
    cap = base.n_variants * base.n_variants_steer_cap
    for asked, lands in ((1, 1), (cap, cap), (cap + 7, cap)):
        steer = Steer().onto("l1_generate", {"n_variants": asked, "temperature": 0.9})
        selected = steered_selection(select_optimizer(choice, fact_root()), choice, steer)
        laid = selected.knobs_of("l1_generate", L1GenerateKnobs).n_variants
        sent = selected.call_settings("l1_generate")["temperature"]
        assert (laid, sent) == (lands, 0.9), f"a steer of {asked} variants laid {laid}"
    unsteered = select_optimizer(choice, fact_root())
    assert unsteered.knobs_of("l1_generate", L1GenerateKnobs) == base, "a steer reached the config"


def _l2_fire(steer: Steer, l1_layout: dict[str, Any]) -> tuple[Steer, L1Layout, list[str]]:
    """One L2 reply through L2's writer, landed as `L2Context.land` lands it, then laid by the
    next round's selection: the steer, the layout L1 renders, the breaches L2's record carries."""
    choice = bench_choice("potter")
    base = select_optimizer(choice, fact_root())
    laid = steered_selection(base, choice, steer) if steer.nodes else base
    reply = L2ContextOutput.model_validate({"l1_layout": l1_layout})
    wrote, _, result = l2_steer(reply, laid.levers("l1_generate"))
    steer = steer.onto("l1_generate", wrote) if wrote else steer
    rendered = steered_selection(base, choice, steer) if steer.nodes else base
    breaches = [o.validator_id for o in result.outcomes]
    return steer, resolve_node_layout("l1_generate", rendered.levers("l1_generate")), breaches


def test_an_l2_layout_move_renders_on_the_next_round() -> None:
    # Carried in a form its selection read as unplaceable, it ended the run `input_refused` a
    # round late, and a resolved lever rendered the floor instead.
    spec = NODE_LAYOUTS["l1_generate"]
    for panel in ("diagnostics", "task_context", "axis_memory"):
        _, layout, breaches = _l2_fire(Steer(), {VOLATILE_REGION: [panel]})
        assert panel in layout.region(VOLATILE_REGION) and layout != spec.floor, panel
        assert not breaches, (panel, breaches)


def test_an_l2_layout_edit_naming_no_region_is_l2s_breach_and_the_last_layout_renders() -> None:
    # A steer the selection refuses ends the run a round late, worded as the operator's fault.
    moved, accepted, _ = _l2_fire(Steer(), {VOLATILE_REGION: ["axis_memory"]})
    for stray in ({"nowhere": ["diagnostics"]}, {VOLATILE_REGION: ["no_such_panel"]}):
        steer, layout, breaches = _l2_fire(moved, stray)
        assert breaches and steer == moved, (stray, breaches)
        assert layout == accepted, f"{stray} rendered a layout other than the last accepted"


def test_potters_treatment_keys_only_its_own_files_and_the_toolkit_files_it_instances() -> None:
    toolkit = Path(optimizers.__file__).parent
    roster = select_optimizer(bench_choice("potter"), fact_root()).members
    keyed = {path for member in roster for path in member_files(member)}
    # Its own package, the library packages every manifest instances, and the toolkit's modules.
    own = [toolkit / package for package in ("potter", "pools", "variation")]
    stray = [path for path in keyed if path.parent != toolkit and not any(path.is_relative_to(at) for at in own)]
    assert toolkit / "potter" / "members.py" in keyed and not stray, (
        f"potter's treatment keys {stray}: a commit there re-keys potter"
    )


def test_a_template_filling_an_undeclared_slot_is_refused_as_its_prompt() -> None:
    # At selection: a peer's rewrite is held to the slots its call fills, as potter's layout is.
    for optimizer, node, text in (
        ("potter", "l1_generate", "{{typo}}"),
        ("capo", "capo_mutate", "Reword {{instructon}} for {{task_description}}"),
        ("gepa", "gepa_reflect", "{{current_instruction}} {{exmaples}}"),
    ):
        typo_overlay = {node: {"config": {"instruction": text}}}
        with pytest.raises(PotterError) as typo:
            select_optimizer(
                OptimizerChoice.model_validate(
                    {"arm_gate": "off", "call_target": BENCH_TARGET, "optimizer": optimizer, "nodes": typo_overlay}
                ),
                fact_root(),
            )
        assert typo.value.code == FileKind.OPTIMIZER_PROMPT.code, (
            f"a typo'd slot in {node}'s template was served as another refusal"
        )


def test_a_folder_of_rows_alone_is_an_optimizer_its_rewrites_made_of_their_rows_data() -> None:
    # A rewrite registered by its node's name made a row under any other name `not registered`: a folder ran
    # only the names a package's code held, or was keyed as the built-in it copied.
    root = fact_root()
    keys = []
    for changes in ("{was}, reworded", "{was}, restyled"):
        folder = folder_of_rewrites(root, changes)
        assert [path.name for path in folder.iterdir()] == ["pipeline.yaml"], "guard: code sits beside the rows"
        selected = select_optimizer(bench_choice("mine"), root)
        assert "mine" in optimizer_names(root) and selected.directories == (folder,)
        assert "mine" in [entry.name for entry in optimizer_roster(root).optimizers], "the picker never lists it"
        merge, reword = selected.member("merge"), selected.member("reword")
        assert isinstance(merge, Rewrite) and isinstance(reword, Rewrite)
        assert (merge.name, merge.made.slots, merge.made.changes) == ("merge", {"mother": 0, "father": 1}, None)
        assert (reword.name, reword.made.changes) == ("reword", changes), "a row ran another row's data"
        laid = running_prompt("reword", selected.node_config("reword"), selected.manifest)
        assert "Reword it" in laid.instruction, "the folder's reword/1 text is not the one it runs"
        keys.append(behaviour_key("mine", selected.members, selected.directories))
    capo = select_optimizer(bench_choice("capo"), root)
    assert len({*keys, behaviour_key("capo", capo.members, capo.directories)}) == 3, "its key ignores its data"


def test_one_call_target_moves_every_optimizer_llm_node_a_node_routing_its_own_keeps_it() -> None:
    target = CallTarget(provider="groq", model="other/model")
    for name in ("potter", "levi", "capo", "gepa"):
        moved = select_optimizer(bench_choice(name).model_copy(update={"call_target": target}), fact_root())
        assert {(moved.node_config(n).provider, moved.model(n)) for n in moved.llm_nodes} == {
            ("groq", "other/model")
        }, f"{name}: a campaign's one call target left an llm node on another model"
        own = moved.llm_nodes[0]
        routed = select_optimizer(
            OptimizerChoice(
                arm_gate="off",
                call_target=target,
                optimizer=name,
                nodes={own: ManifestNodeOverlay(config={"model": "own/model"})},
            ),
            fact_root(),
        )
        assert routed.model(own) == "own/model" and routed.node_config(own).provider == "groq", (
            f"{name}: a node routing its own model lost it, or its provider, to the call target"
        )
        assert all(routed.model(n) == "other/model" for n in routed.llm_nodes if n != own), (
            f"{name}: one node's own model moved another node off the call target"
        )


def test_a_critique_cluster_says_what_it_holds_before_its_id_list_opens() -> None:
    # Ids first ran a list on to `max_tokens` (two banked minimax replies, healed at a full call's
    # price): the schema sent and the layout the prompt shows both close a cluster on its ids.
    potter = select_optimizer(bench_choice("potter"), fact_root())
    config = potter.node_config("l1_critique")
    key = resolved_key(config.schema_family, config.schema_version)
    assert key is not None, "guard: the critique names no schema"
    sent = potter.resolved_schemas[key]
    cluster = sent["json_schema"]["schema"]["$defs"]["FailureCluster"]
    assert list(cluster["properties"]) == ["mechanism", "claim", "sample_ids"], (
        "the schema opens a cluster's id list before it names the mechanism"
    )
    layout = running_prompt("l1_critique", config, potter.manifest).answer_format or ""
    at = [layout.index(f'"{field}"') for field in ("mechanism", "claim", "sample_ids")]
    assert at == sorted(at), "the reply layout opens a cluster's id list before its mechanism"


def test_a_child_moving_its_main_parents_prompt_past_the_length_budget_is_refused() -> None:
    # Every child is minted through `Children.child`, which books this rule: grown or trimmed alike.
    n = 10
    main = prompted(instruction="x" * (2 * n), persona="r" * n)
    # The verdict names the variation that last wrote the child: a crossover's, never one axis.
    wrote = "potter:locus_crossover"
    steps = [Variation(node=node, mode="deterministic") for node in ("potter:mating", wrote)]
    crossed = IndividualLineage(variations=steps)
    for instruction, persona, refused in (
        ("x" * (3 * n), "r" * n, False),
        ("x" * n, "", True),
        ("x" * (3 * n + 1), "r" * n, True),
        ("x" * (n - 1), "r" * n, True),
        ("x" * (3 * n), "r" * (n // 2), False),
    ):
        child = prompted(instruction=instruction, persona=persona).model_copy(update={"lineage": crossed})
        booked = [(f.reason, f.axis) for f in length_failures(child, main, n)]
        assert booked == ([(ValidationReason.OVER_CEILING, wrote)] if refused else []), (
            f"a child of {len(instruction)}+{len(persona)} chars over a 30-char main was judged wrong"
        )
    assert length_failures(prompted(instruction="x" * 99), main, None) == [], "None bounds nothing"


# 1. A steer its selection refuses stops on its author


def test_a_steer_the_selection_refuses_stops_the_run_as_the_optimizers_output() -> None:
    # A banked steer re-laid under a selection that moved raised a bare ValueError: `crashed`.
    earned_only = ManifestNodeOverlay(config={"active": [f"persona/{EARNED_SOURCE}"]})
    choice = OptimizerChoice(
        arm_gate="off", call_target=BENCH_TARGET, optimizer="potter", nodes={"block_pool": earned_only}
    )
    base = select_optimizer(choice, fact_root())
    steer = Steer().onto("l1_generate", {"block_access": "closed"})
    with pytest.raises(OptimizerOutputError) as refused:
        steered_selection(base, choice, steer)
    assert run_end(refused.value).reason is StopReason.OPTIMIZER_OUTPUT_REFUSED
