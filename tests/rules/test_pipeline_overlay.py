"""Rules of a campaign's overlay (`domain/pipeline_overlay.py`, `domain/cycle_config.py::CycleConfig`): what a
cycle's start lays, and the steer a campaign never sanctioned."""

from promptpotter.domain.campaign_config import ConfigPatch
from promptpotter.domain.cycle_config import CycleConfig, LaidSpan
from promptpotter.domain.pipeline_overlay import steers_disallowed_model
from promptpotter.domain.pipeline_schema import KeyLock, pickable
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.domain.spend import Budget
from rules.identity_values import _connector_config


def test_a_cycle_runs_each_start_over_its_parents() -> None:
    # Spans lay root first: a start overrides only what it names, key by key.
    declared = _connector_config(optimizer_narrowing={"a": {"t": {"allowed": ["x"]}, "k": {"open": False}}})
    start = CycleStart(
        config=ConfigPatch(optimizer_narrowing={"a": {"t": {"open": True}}}, optimization={"budget": {"rounds": 4}})
    )
    drawn_on = CutRead(candidate=None, budget=Budget(rounds=9))
    for spans, rounds, opened in (
        ([LaidSpan(start=None)], None, None),
        ([LaidSpan(start=None), LaidSpan(start=start, cut=drawn_on)], 4, True),
    ):
        laid = CycleConfig.laid(declared, spans).config
        assert rounds in (None, laid.optimization.budget.rounds), "a start's override was dropped"
        locks = {"t": KeyLock(open=opened, allowed=["x"]), "k": KeyLock(open=False)}
        assert laid.optimizer_narrowing == {"a": locks}, "a start's lock replaced the ticks or keys it did not name"


def test_a_steer_the_campaign_never_sanctioned_cannot_pass_as_a_clean_fork() -> None:
    sanctioning = {"l1_generate": ["openai/gpt-oss-120b"]}
    sanctioned = {"model": "openai/gpt-oss-120b"}
    for steer, locked_out, why in (
        ({"l1_generate": sanctioned}, False, "a sanctioned responder's answers were kept off the ruler"),
        ({"l1_generate": {"temperature": 0.9}}, False, "an axis edit read as a steer of WHO ANSWERS"),
        ({"l1_generate": {"model": "deepseek/deepseek-v4"}}, True, "an unsanctioned responder passed"),
        ({"l2_context": sanctioned}, True, "a node never narrowed sanctioned a model"),
        ({"l1_generate": {"route_order": ["a", "b"]}}, True, "a cost lever passed as clean"),
    ):
        assert steers_disallowed_model(sanctioning, steer) is locked_out, why
    assert not steers_disallowed_model({}, {}), "an empty steer locks no model out"
    # A served row is bound by the one predicate the verdict reads.
    assert [pickable(k, steer_bound=True) for k in ("model", "provider", "temperature")] == [
        "permitted",
        "none",
        "any",
    ], "a bound cost lever offered its permitted values, which the verdict refuses"
