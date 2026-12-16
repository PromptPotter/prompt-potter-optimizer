"""Rules of a campaign's overlay (`domain/pipeline_overlay.py`, `domain/campaign_config.py::CycleConfig`): the
criterion a cycle runs, and the steer a campaign never sanctioned."""

from factories import pipeline_schema

from promptpotter.domain.campaign_config import CycleConfig, LaidSpan
from promptpotter.domain.fork import ConfigOverrides
from promptpotter.domain.pipeline_overlay import permitted_models_from_narrowing, steers_disallowed_model
from promptpotter.domain.pipeline_schema import (
    NodeConfigParam,
    NodeKind,
    NodeSearchNarrowing,
    ParamFacts,
    ParamIntent,
    PipelineNode,
    pickable,
)
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.domain.records.run_wiring import ScoringLockedRecord
from promptpotter.domain.spend import Budget
from rules.identity_values import _connector_config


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
    # A line's steer reads against the campaign's own narrowing, never its laid one.
    probe = _connector_config(optimizer_narrowing={"solve": {"param_allowed_values": {"model": ["a", "b"]}}})
    solve = PipelineNode(
        name="solve", kind=NodeKind.LLM, tunes_llm=False, params={"model": ParamFacts(json_type="string")}
    )
    steering = LaidSpan(
        start=CycleStart(pipeline_overlay={"solve": {"model": "x"}}),
        scoring_lock=None,
        cut=CutRead(candidate=None, rows={}, rounds=None),
        declared=pipeline_schema([solve]),
    )
    onward = LaidSpan(start=CycleStart(), scoring_lock=None, cut=CutRead(candidate=None, rows={}, rounds=2))
    for spans, why in (
        ([steering], "a start widening its own menu sanctioned the steer the campaign never did"),
        ([steering, onward], "a fork of a steered fork ran as a clean one"),
    ):
        assert CycleConfig.laid(probe, spans).steers_outside(probe.optimizer_narrowing), why
