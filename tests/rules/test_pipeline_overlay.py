"""Rules of a campaign's overlay (`domain/pipeline_overlay.py`, `application/pipeline_resolve.py`): what a row
reads as, what a steer lays over, and what a node off every walk runs."""

import functools

import pytest
from factories import pipeline_schema

from promptpotter.application.pipeline_resolve import pipeline_read
from promptpotter.domain.campaign_config import CycleConfig, LaidSpan
from promptpotter.domain.fork import ConfigOverrides
from promptpotter.domain.pipeline_overlay import permitted_models_from_narrowing, steers_disallowed_model
from promptpotter.domain.pipeline_schema import (
    NodeConfigParam,
    NodeKind,
    NodeSearchNarrowing,
    ParamIntent,
    PipelineNode,
    narrowing_of,
    pickable,
    running_only,
)
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.domain.records.run_wiring import ScoringLockedRecord
from promptpotter.domain.spend import Budget
from promptpotter.shared.errors import PayloadInvalidError
from rules.identity_values import _chain_schema, _connector_config


def test_a_node_off_every_walk_runs_only_where_a_walk_fires_it() -> None:
    # A backend runs the steps it is sent: a node it serves for another endpoint is priced and
    # tuned by no run, while one the graph fires off every walk (an escalation) stays a lever.
    schema = _chain_schema()
    off_chain = schema.model_copy(update={"pipelines": {"default": ["web_search", "llm_only"]}})
    assert running_only(off_chain, exclude=[]).running == ("web_search", "llm_only"), (
        "a node no walk lists or fires ran: its route is priced and its params searched"
    )
    fired = off_chain.model_copy(
        update={
            "declared_nodes": [
                n.model_copy(update={"fired_on": ["default"]}) if n.name == "rerank" else n
                for n in off_chain.declared_nodes
            ]
        }
    )
    assert running_only(fired, exclude=["web_search"]).running == ("llm_only", "rerank"), (
        "an exclusion dropped a node the graph fires off every walk"
    )
    alternative = off_chain.model_copy(update={"pipelines": {**off_chain.pipelines, "rerank_only": ["rerank"]}})
    assert running_only(alternative, exclude=[]).running == ("web_search", "llm_only"), (
        "a node only on an alternative walk ran beside the chain"
    )


def test_a_row_reads_as_the_search_space_its_ticks_and_padlock_drew() -> None:
    params = [
        NodeConfigParam(
            key="model", kind="model", options=["a", "b"], permitted=["a"], permitted_stated=True, pickable="any"
        ),
        NodeConfigParam(key="effort", kind="enum", options=["low", "mid", "high"], pickable="any"),
        NodeConfigParam(key="temperature", kind="number", pickable="any"),
    ]
    for key, ticks, unlocked, drawn in (
        # Every tick on declares nothing: an absent entry IS the menu.
        ("effort", ["low", "mid", "high"], True, (True, None)),
        ("effort", ["low", "high"], True, (True, ["low", "high"])),
        # One tick is a pin: shut, yet still stated, because a human fork may steer to it.
        ("model", ["a"], True, (False, ["a"])),
        ("effort", ["low", "max"], True, (True, ["low", "max"])),
        # Nothing ticked is an axis with nothing legal, never one with no bound.
        ("effort", [], True, (False, None)),
        ("temperature", [], True, (True, None)),
        ("temperature", ["0.2"], False, (False, None)),
        # A full menu over a server-stated `permitted` is stated: it replaces the node's.
        ("model", ["a", "b"], True, (True, ["a", "b"])),
    ):
        out = narrowing_of(params, [ParamIntent(key=key, open=unlocked, allowed=ticks)])
        assert (key in (out.param_keys or []), out.param_allowed_values.get(key)) == drawn, (
            f"{key} {ticks} {'open' if unlocked else 'locked'}: a row drew another search space"
        )
    # A padlocked prompt row holds that field alone and opens no config axis.
    prompt_row = narrowing_of(
        [NodeConfigParam(key="persona", kind="prompt", pickable="any")],
        [ParamIntent(key="persona", open=False, allowed=[])],
    )
    assert (prompt_row.param_keys, prompt_row.prompt_fields_held) == ([], ["persona"]), (
        "a padlocked prompt row drew another search space"
    )


def test_a_cycle_runs_its_origins_locked_criterion_and_each_start_over_its_parents() -> None:
    # Spans lay root first: a lock declared off other dials governs nothing; a start overrides
    # only what it names.
    dials = {"per_sample": "exact", "dials": "cost: 0.1"}
    declared = _connector_config(
        optimizer_narrowing={"a": {"param_keys": ["temperature"]}, "b": {"param_keys": ["k"]}}, scoring=dials
    )
    locked = {"per_sample": "exact", "per_cell": "correct - 0.1 * cost"}
    other = ScoringLockedRecord(declared={"dials": "other"}, locked={"per_cell": "0"})
    start = CycleStart(
        node_narrowing={"a": [ParamIntent(key="temperature", open=False, allowed=[])]},
        config_overrides=ConfigOverrides(budget=Budget(rounds=4)),
    )
    drawn_on = CutRead(
        candidate=None, rows={"a": [NodeConfigParam(key="temperature", kind="number", pickable="any")]}, rounds=9
    )
    for spans, scoring, rounds, keys in (
        ([LaidSpan(start=None, scoring_lock=other)], dials, None, [["temperature"], ["k"]]),
        (
            [
                LaidSpan(start=None, scoring_lock=ScoringLockedRecord(declared=dials, locked=locked)),
                LaidSpan(start=start, scoring_lock=None, cut=drawn_on),
            ],
            locked,
            4,
            [[], ["k"]],
        ),
    ):
        laid = CycleConfig.laid(declared, spans).config
        assert laid.scoring == scoring, "a lock off other dials governed, or the origin's did not"
        assert rounds in (None, laid.optimization.budget.rounds), "a start's override was dropped"
        assert [laid.optimizer_narrowing[n].param_keys for n in "ab"] == keys, (
            "a start's narrowing replaced the nodes it did not name"
        )


def test_a_steer_lays_over_the_campaigns_narrowing_by_part() -> None:
    # Its closed axes stay closed, its held fields held, and the steered model joins the menu
    # without sanctioning the steer; an onward start lays over the steer's laid narrowing.
    probe = _connector_config(
        optimizer_narrowing={
            "solve": {
                "param_keys": [],
                "prompt_fields_held": ["instruction"],
                "param_allowed_values": {"model": ["a", "b"]},
            }
        }
    )
    solve = PipelineNode(name="solve", kind=NodeKind.LLM, tunes_llm=False, param_types={"model": "string"})
    steering = LaidSpan(
        start=CycleStart(pipeline_overlay={"solve": {"model": "x"}}),
        scoring_lock=None,
        cut=CutRead(candidate=None, rows={}, rounds=None),
        declared=pipeline_schema([solve]),
    )
    laid = CycleConfig.laid(probe, [steering])
    assert laid.config.optimizer_narrowing["solve"] == NodeSearchNarrowing(
        param_keys=[], prompt_fields_held=["instruction"], param_allowed_values={"model": ["x", "a", "b"]}
    ), "a steer reopened an axis, released a held field or dropped a permitted model"
    assert laid.steers_outside(probe.optimizer_narrowing), (
        "a start widening its own menu sanctioned the steer the campaign never did"
    )
    # An onward start lays by part over its parent's laid narrowing: a subset of a closed axis
    # stays closed, and a held field joins the ones its line held.
    rows = [
        NodeConfigParam(key="model", kind="model", options=["a", "b"], pickable="any"),
        NodeConfigParam(key="persona", kind="prompt", pickable="any"),
    ]
    drawn = [
        ParamIntent(key="model", open=True, allowed=["a", "b"]),
        ParamIntent(key="persona", open=False, allowed=[]),
    ]
    onward = LaidSpan(
        start=CycleStart(node_narrowing={"solve": drawn}),
        scoring_lock=None,
        cut=CutRead(candidate=None, rows={"solve": rows}, rounds=2),
    )
    grand = CycleConfig.laid(probe, [steering, onward])
    assert (grand.start_overlay, grand.steers_outside(probe.optimizer_narrowing)) == (laid.start_overlay, True), (
        "a fork of a steered fork ran without its parent's steer"
    )
    onward_laid = grand.config.optimizer_narrowing["solve"]
    assert (onward_laid.param_keys, onward_laid.prompt_fields_held) == ([], ["instruction", "persona"]), (
        "an onward seed reopened its parent's closed axis or released a field its line held"
    )
    assert grand.config.optimization.budget.rounds == 2, "an offshoot ran past the rounds its parent's cap had left"


def test_a_clear_naming_no_candidate_drops_the_key_its_line_laid() -> None:
    # A named candidate's documents stand whole, their cleared key showing the start below; an edit naming none
    # patches the line's own documents, so its clear lands.
    solve = PipelineNode(
        name="solve", kind=NodeKind.LLM, tunes_llm=False, param_types={"model": "string", "k": "integer"}
    )
    read = functools.partial(
        LaidSpan,
        scoring_lock=None,
        cut=CutRead(candidate=None, rows={}, rounds=None),
        declared=pipeline_schema([solve]),
    )
    steered = read(start=CycleStart(pipeline_overlay={"solve": {"model": "x", "k": "3"}}))
    cleared = read(start=CycleStart(pipeline_overlay={"solve": {"model": None}}))
    laid = CycleConfig.laid(_connector_config(), [steered, cleared])
    assert laid.start_overlay == {"solve": {"k": 3}}, "a clear naming no walked candidate was dropped, or typed nothing"


def test_a_steer_the_campaign_never_sanctioned_cannot_pass_as_a_clean_fork() -> None:
    sanctioning = {"l1_generate": NodeSearchNarrowing(param_allowed_values={"model": ["openai/gpt-oss-120b"]})}
    assert permitted_models_from_narrowing(sanctioning) == {"l1_generate": ["openai/gpt-oss-120b"]}, (
        "the set served beside the verdict is not the set the verdict compares against"
    )
    sanctioned = {"model": "openai/gpt-oss-120b"}
    for steer, babysat, why in (
        ({"l1_generate": sanctioned}, False, "a sanctioned responder was graded a babysit act"),
        ({"l1_generate": {"temperature": 0.9}}, False, "an axis edit read as a steer of WHO ANSWERS"),
        ({"l1_generate": {"model": "deepseek/deepseek-v4"}}, True, "an unsanctioned responder passed"),
        ({"l2_context": sanctioned}, True, "a node never narrowed sanctioned a model"),
        ({"l1_generate": {"route_order": ["a", "b"]}}, True, "a cost lever passed as clean"),
    ):
        assert steers_disallowed_model(sanctioning, steer) is babysat, why
    assert not steers_disallowed_model({}, {}), "an empty steer is not a babysit act"
    # A served row is bound by the one predicate the verdict reads.
    assert [pickable(k, steer_bound=True) for k in ("model", "provider", "temperature")] == [
        "permitted",
        "none",
        "any",
    ], "a bound cost lever offered its permitted values, which the verdict refuses"


def test_a_mistyped_overlay_value_refuses_under_its_path_at_the_read() -> None:
    # A ValidationError out of `PipelineRead` reads as a 500 the webapp retries forever.
    local = {"nodes": {"solve": {"config": {"temperature": "warm"}}, "grade": {}}}
    with pytest.raises(PayloadInvalidError) as refused:
        pipeline_read({}, local)
    assert refused.value.details == {"path": "pipeline.nodes.solve.config"}, refused.value
    read = pipeline_read({}, {"nodes": {"solve": {"config": {"temperature": 0.2}}}})
    assert read.dataset_overlay["solve"].temperature == 0.2, "a typed overlay did not read"
