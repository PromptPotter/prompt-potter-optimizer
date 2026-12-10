"""Every door to the cell namespace (a connector's table, a package evaluator, a judge, an observation)
admits a fresh name and refuses a bound one (`domain/cell_terms.py::CellTerm`)."""

import asyncio
from collections.abc import Callable, Iterable
from typing import Any

import pytest
from factories import defaulted_config, fake_connector, workspace
from world import World, serving

from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.initialization.wiring import init_services
from promptpotter.application.scoring import evaluators
from promptpotter.application.scoring.evaluators import SampleEvaluator
from promptpotter.application.session import Session, scorer_setup
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.cell_terms import CellTerm
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PayloadInvalidError


async def _init(dataset_name: str, stores: Stores) -> None:
    dataset = runnable_definition(resolve_dataset(stores, dataset_name))
    async with init_services(dataset, stores=stores):
        pass


def _probe_term(name: str, **rest: Any) -> CellTerm:
    return CellTerm(name=name, direction="high", description="A probe term.", **rest)


def _table_refuses(monkeypatch: pytest.MonkeyPatch, *probe: Connector) -> bool:
    with monkeypatch.context() as patched:
        try:
            serving(patched, *probe)
        except RuntimeError:
            return True
    return False


def _connector_refuses(monkeypatch: pytest.MonkeyPatch, **declared: Any) -> bool:
    return _table_refuses(monkeypatch, fake_connector("probe", **declared))


def _package_evaluator_refuses(monkeypatch: pytest.MonkeyPatch, name: str) -> bool:
    async def one(**_: Any) -> float:
        return 1.0

    ev = SampleEvaluator(name=name, description="A probe.", compute=one)
    with monkeypatch.context() as patched:
        patched.setattr(evaluators, "_SAMPLE_EVALUATORS", (*evaluators._SAMPLE_EVALUATORS, ev))
        try:
            evaluators._validate_registry()
        except ValueError:
            return True
        return _table_refuses(monkeypatch)


# The campaign's doors are run init's own: a connector reporting `rounds` as L4's does, a
# pipeline mapping `env_reward`.
def _reporting_connector() -> Connector:
    return fake_connector("reporting", reported_keys=("rounds",))


def _judges_refused(world: World, names: Iterable[str]) -> set[str]:
    with world.family() as held:
        held["pipeline"]["nodes"]["llm_only"]["optimizer"]["observation_mappings"].append(
            {"pipeline_key": "env_reward", "output_field": "env_reward"}
        )

    async def refused() -> set[str]:
        async with world.opened(connector=_reporting_connector()) as session:
            return {name for name in names if _judge_refuses(session, name)}

    return asyncio.run(refused())


def _judge_refuses(session: Session, name: str) -> bool:
    spec = JudgeSpec(name="sealqa", stages=[JudgeStage(role="grade", temperature=0.0, model="m", provider="openai")])
    config = defaulted_config({"optimization": {"degradation_threshold": 0.4}, "judges": {name: spec.model_dump()}})
    try:
        scorer_setup(session.bound_resolution.configured_as(config), session.backend_client.connector)
    except ValueError:
        return True
    return False


def _observation_refuses(monkeypatch: pytest.MonkeyPatch, name: str) -> bool:
    stores = workspace()
    mapping = [
        {"pipeline_key": "final_ranking", "output_field": "generated_text", "is_llm": True},
        {"pipeline_key": name, "output_field": name},
    ]
    write_yaml(
        stores.tenant_datasets.dataset_dir("observed") / DEFINITION_FILE,
        {
            "pipeline": {
                "connector": "reporting",
                "nodes": {"llm_only": {"optimizer": {"observation_mappings": mapping}}},
            }
        },
    )
    with monkeypatch.context() as patched:
        serving(patched, _reporting_connector())
        try:
            asyncio.run(_init("observed", stores))
        except PayloadInvalidError as exc:
            # Past this door, the next refusal is the dataset's empty bank.
            return "refused_observation_keys" in exc.details
    raise AssertionError("an observation door admitted a dataset holding no rows")


def _assert_owned(monkeypatch: pytest.MonkeyPatch, world: World, owned: tuple[tuple[str, set[str]], ...]) -> None:
    doors: dict[str, Callable[[str], bool]] = {
        "connector term": lambda n: _connector_refuses(monkeypatch, cell_terms=(_probe_term(n),)),
        "reported key": lambda n: _connector_refuses(monkeypatch, reported_keys=(n,)),
        "package evaluator": lambda n: _package_evaluator_refuses(monkeypatch, n),
        "observation key": lambda n: _observation_refuses(monkeypatch, n),
    }
    judged = _judges_refused(world, (name for name, _ in owned))
    for name, admitted_at in owned:
        refused_at = {door for door, refuses in doors.items() if refuses(name)}
        refused_at |= {"campaign judge"} if name in judged else set()
        assert refused_at == NAMESPACE_DOORS - admitted_at, f"{name!r} admitted where another owns it"


NAMESPACE_DOORS = frozenset(
    {"connector term", "reported key", "package evaluator", "campaign judge", "observation key"}
)


# Unrefused, a judge named `max` breaks every `max(...)` formula, and a connector term
# `n_turns` reads its report on a dial and the turn count in a formula.
def test_a_fresh_name_is_admitted_by_every_door_to_the_cell_namespace(
    monkeypatch: pytest.MonkeyPatch, world: World
) -> None:
    _assert_owned(monkeypatch, world, (("fresh_term", set(NAMESPACE_DOORS)),))


def test_a_name_another_owner_binds_is_refused_by_every_door_to_the_cell_namespace(
    monkeypatch: pytest.MonkeyPatch, world: World
) -> None:
    _assert_owned(
        monkeypatch,
        world,
        (
            # Two owners served it once: the grade's rank, and a report's read on the channel alone.
            ("ground_truth_rank", set()),
            ("error", set()),  # the cell's message; `PipelineData.error` reaches no formula
            ("errored", set()),  # a row-health term: the row answers it
            ("predicted", set()),  # bound off the cell
            ("label_match", set()),  # a matcher
            ("max", set()),  # a builtin
            ("n_turns", set()),  # a turn scalar
            ("n_tool_calls", set()),
            ("retrieve_step_turns", set()),  # a step's turn count
            ("retrieval_shortfall", set()),  # a package evaluator
        ),
    )


def test_a_name_a_report_or_an_observation_may_fill_is_refused_only_where_another_owner_binds(
    monkeypatch: pytest.MonkeyPatch, world: World
) -> None:
    _assert_owned(
        monkeypatch,
        world,
        (
            ("latency", {"reported key"}),  # a core term: a report answers its channel
            ("target_prompt_chars", {"observation key"}),  # a PipelineData field, never a report's
            ("total_time", {"observation key"}),  # a PipelineData key: an observation fills it
            # The L4 connector's term: another connector may declare it, nothing its campaigns read.
            ("rounds", {"connector term", "reported key"}),
            ("env_reward", set(NAMESPACE_DOORS - {"campaign judge"})),  # a campaign's observation
        ),
    )


def test_an_anchored_term_reading_higher_is_better_is_refused_at_registration(monkeypatch: pytest.MonkeyPatch) -> None:
    assert _connector_refuses(monkeypatch, cell_terms=(_probe_term("probe_anchor", dial="anchored"),)), (
        "an anchored term reading higher-is-better was registered: a dial reads it as a cost"
    )
