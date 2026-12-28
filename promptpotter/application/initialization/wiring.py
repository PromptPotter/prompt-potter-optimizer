"""Step 1 of run init: stores + LLM client + connector resolution → ``Session``."""

import asyncio
import contextlib
import functools
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import replace
from typing import Any

import httpx
from pydantic import BaseModel

from promptpotter.application.datasets.authored import (
    ConfigLayers,
    RunnableDefinition,
    campaign_framing,
    dataset_experiment,
)
from promptpotter.application.datasets.loaders import build_panel, opened_bank, samples_from_dicts
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    campaign_admits,
    defaults_drift,
    laid_config,
    pipeline_read,
    served_pipeline,
)
from promptpotter.application.scoring.closed_rounds import origin_cells
from promptpotter.application.scoring.formula.compiler import campaign_bindings
from promptpotter.application.session import Launch, Session
from promptpotter.connectors import CONNECTORS
from promptpotter.connectors.protocol import PACKAGE_CACHE_KEY, Connector
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CampaignConfig, CycleConfig
from promptpotter.domain.connector import BackendUnreachableError, InProcessWorkload
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.records.run_wiring import BackendRevision, RunWiringRecord
from promptpotter.domain.run_handles import PressWait
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.backend import BackendClient, first_answer
from promptpotter.infrastructure.docker_host import claim_machine
from promptpotter.infrastructure.llm.capabilities import ensure_model_capabilities
from promptpotter.infrastructure.run_scope import run_scope, scoped
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError


async def _read_backend_revision(
    client: BackendClient[Connector], connector: Connector, endpoint: str | None
) -> BackendRevision | None:
    """Served, never refused: every contract a wrong number rides is checked on its own and raises,
    so a revision gate would only stop a backend upgrade that moved none of them."""
    expected, check = connector.expected_revision, connector.version_check
    if not expected or check is None:
        return None
    try:
        reported = await first_answer(connector, endpoint, functools.partial(check, client.http, client.base_url))
    except (httpx.HTTPError, ValueError, BackendUnreachableError) as exc:
        return BackendRevision(expected=expected, reported=None, unread=type(exc).__name__)
    return BackendRevision(expected=expected, reported=reported, unread=None)


def _verify_required_observation_keys(schema: PipelineSchema, connector: Connector, dataset_name: str | None) -> None:
    """RAISES, unlike the served revision drift: a dropped term is a wrong number, not drift."""
    required = connector.required_observation_keys
    if not required:
        return
    declared = {key for node in schema.running_nodes for key in node.output_keys}
    missing = [k for k in required if k not in declared]
    if missing:
        raise OperatorInputError(
            f"declare observation_mappings for {missing}, which backend {connector.name!r} always emits",
            code="pipeline_config_invalid",
            details={"dataset_name": dataset_name, "missing_observation_keys": missing},
        )


def _verify_observation_names(schema: PipelineSchema, connector: Connector, dataset_name: str | None) -> None:
    """An observation named like another binding would give one name two values."""
    try:
        campaign_bindings(connector, schema.observation_keys, frozenset())
    except ValueError as exc:
        raise OperatorInputError(
            f"map the observation under another key: a formula reads one value per name — {exc}",
            code="pipeline_config_invalid",
            details={"dataset_name": dataset_name, "refused_observation_keys": [str(exc)]},
        ) from exc


def _verify_package_cache_scope(connector: Connector, experiment: BaseModel | None, dataset_name: str) -> None:
    # An extra or a declared field alike: the key is the panel's, whatever its model.
    scope = getattr(experiment, PACKAGE_CACHE_KEY, None)
    if scope is None or scope in connector.package_cache_scopes:
        return
    honoured = sorted(connector.package_cache_scopes)
    raise OperatorInputError(
        f"remove `{PACKAGE_CACHE_KEY}: {scope}` from {dataset_name}'s panel: {connector.name!r} honours {honoured}",
        code="pipeline_config_invalid",
        details={"dataset_name": dataset_name, PACKAGE_CACHE_KEY: scope, "package_cache_scopes": honoured},
    )


async def session_bank(
    stores: Stores,
    dataset: RunnableDefinition,
    held: Bank | None,
    *,
    connector: Connector,
    experiment: BaseModel | None,
) -> tuple[Bank, tuple[str, ...]]:
    """The bank (*held* where its caller cut it) and its answer terms, empty where the connector owns the panel."""
    # First, never a fallback: rows cached under the same dataset name describe another instrument.
    if connector.extract_experiment is not None:
        if experiment is None:
            raise OperatorInputError(
                f"declare a `panel:` or a `source:` for {dataset.name!r}", code="pipeline_config_invalid"
            )
        try:
            rows = await connector.extract_experiment(stores, experiment)
        except (KeyError, TypeError, AttributeError, IndexError) as exc:
            # Every guard above this seam catches `ValueError`; a raw `KeyError` walks through to a 500.
            raise ValueError(
                f"Connector {connector.name!r} could not read {dataset.name!r}'s panel: {type(exc).__name__}: {exc}"
            ) from exc
        return Bank.of(samples_from_dicts(rows)).stating(dataset.fixed_answers), ()
    bank = opened_bank(stores, dataset) if held is None else held
    if not bank.samples:
        raise OperatorInputError(
            f"dataset {dataset.name!r} holds no rows: declare a `source:` to cut them from", code="dataset_not_found"
        )
    # Unioned with the ground-truth answers, never replacing them: every label stays rankable.
    return bank, dataset.answer_terms


@asynccontextmanager
async def init_services(
    dataset: RunnableDefinition,
    *,
    stores: Stores,
    program: object | None = None,
    served: ServedPipeline | None = None,
    bank: Bank | None = None,
) -> AsyncIterator[Launch]:
    """*stores* relocates the tree (an L4 inner run's inner tree); *served* and *bank* are what a check-in's Start read."""
    async with _session(stores, dataset, dataset.owner, program=program, served=served, bank=bank) as launch:
        yield launch


@asynccontextmanager
async def _session(
    stores: Stores,
    dataset: RunnableDefinition,
    connector: Connector,
    *,
    program: object | None = None,
    served: ServedPipeline | None = None,
    bank: Bank | None = None,
) -> AsyncIterator[Launch]:
    """THE opener of a backend client, and its one closer: every door enters it as a block."""
    listed = functools.partial(ensure_model_capabilities, stores.root.home)
    if (press := run_scope().press) is None:
        await listed()
    else:
        # Half its wait at most, so its backend is asked too; unanswered, it plans on the list it holds.
        press.left_s -= (lent := PressWait(press.left_s / 2)).left_s
        with scoped(press=lent), contextlib.suppress(BackendUnreachableError):
            await first_answer(connector, dataset.endpoint, listed)
        press.left_s += lent.left_s
    dataset_name = dataset.name
    if connector.owns_panel:
        build_panel(stores, dataset)
    panel = dataset_experiment(stores, dataset, connector)
    experiment = None if panel is None else panel.experiment
    _verify_package_cache_scope(connector, experiment, dataset_name)
    if connector.cells_hold_the_machine:
        await asyncio.to_thread(claim_machine, stores.jobs_dir)
    client = BackendClient(
        connector,
        endpoint=dataset.endpoint,
        workload=InProcessWorkload(
            experiment=experiment, experiment_dir=None if panel is None else panel.directory, program=program
        ),
        jobs_dir=stores.jobs_dir,
        home=stores.root.home,
    )
    try:
        if served is None:
            served = await served_pipeline(stores, connector, endpoint=dataset.endpoint, experiment=experiment)
        declaration, pipeline_schema = served.declared(dataset.pipeline)
        _verify_required_observation_keys(pipeline_schema, connector, dataset_name)
        _verify_observation_names(pipeline_schema, connector, dataset_name)
        backend_revision = await _read_backend_revision(client, connector, dataset.endpoint)
        bank, answer_terms = await session_bank(stores, dataset, bank, connector=connector, experiment=experiment)
        # By hash, never a label: every answer this session files names a bank the store holds.
        stores.tenant_datasets.put_bank(bank)
        yield Launch(
            store=stores,
            backend_client=client,
            pipeline_read=pipeline_read(declaration, dataset.pipeline, endpoint=dataset.endpoint),
            backend_revision=backend_revision,
            bank=bank,
            two_valued_observations=served.two_valued_observations,
            answer_terms=answer_terms,
            dataset_name=dataset_name,
            dataset=dataset,
        )
    finally:
        await client.aclose()


@asynccontextmanager
async def bind_cycle_session(
    stores: Stores, at: CampaignCycle, dataset: RunnableDefinition, *, program: object | None = None
) -> AsyncIterator[Session]:
    """Bound, never configured: a resume's drift refusal reads the schema before the config lands."""
    async with _session(stores, dataset, CONNECTORS.get(at.campaign.connector), program=program) as launch:
        yield launch.bound(at)


def declare_run_wiring(session: Session, budget: Budget) -> None:
    """The one writer of ``RunWiringRecord``: a mint's under its declared *budget*, a launch's under its run's."""
    campaign_config, selected = session.bound_resolution.cycle.config, session.bound_resolution.optimizer
    admits = campaign_admits(campaign_config, session.bound_resolution.chain)
    treatment = selected.treatment(admits, session.store.block_packs, campaign_config)
    manifest = selected.manifest_laid()
    before = session.store.campaigns.last(session.hop, RunWiringRecord)
    session.store.campaigns.append(
        session.hop,
        RunWiringRecord(
            round_walk_cells_ceiling=selected.round_walk_cells_ceiling(len(session.bank.samples)),
            display_metric=campaign_config.display_metric,
            elects_on=selected.elects_on(session.evaluator_setup.evaluator.graded_parts),
            max_cells_in_flight=session.backend_client.connector.max_cells_in_flight,
            measured_unit=session.backend_client.connector.measured_unit,
            measurement_node=selected.plan.measurement,
            budget=budget,
            optimizer_limits=list(selected.limits),
            treatment=treatment,
            manifest_laid=manifest,
            defaults_drift=defaults_drift(before, treatment, manifest),
            backend_revision=session.backend_revision,
            seated_by=None if (spawner := run_scope().spawner) is None else spawner.seated_by,
        ),
    )


def laid_session[L: Launch](session: L, layers: ConfigLayers) -> tuple[L, CampaignConfig]:
    """The mint's `laid_config`: *session* records what its mint lays of the read, its dataset's framing as filed now."""
    config, laid = laid_config(
        session.store,
        layers,
        connector=session.backend_client.connector,
        schema=session.pipeline_read.declared_schema(),
    )
    framing = campaign_framing(session.store, config, session.dataset)
    return replace(session, pipeline_read=session.pipeline_read.laying(laid)).framed(framing), config


def identity_layer(
    stores: Stores | None, connector: Connector | None, experiment: BaseModel | None, *, base_url: str
) -> dict[str, dict[str, Any]]:
    """The connector's ONE channel into the archive key."""
    if connector is None or connector.identity_config is None:
        return {}
    if stores is None:
        raise ValueError(f"{connector.name}: its identity needs the stores")
    return connector.identity_config(stores, experiment, base_url)


def bind_resolution[L: Launch](session: L, cycle: CycleConfig) -> L:
    """THE resolution of a launch: *session* bound to what *cycle* runs over its own read and bank."""
    dataset_name, dataset = session.measured_dataset, session.dataset
    ships_prompts = dataset is not None and bool(dataset.origin)
    res = Resolution(
        verifier_graded=session.bank.verifier_graded,
        closed_labels=session.bank.closed_labels,
        two_valued_observations=session.two_valued_observations,
        recorded=session.pipeline_read,
        cycle=cycle,
        connector=session.backend_client.connector,
        root=session.store.root,
        replies=session.store.evaluator_reuse.held,
        reads_menu=True,
        bank=session.bank,
        prompted_by=dataset if ships_prompts else None,
    )
    # A fork's own aggregate, or one a relaunch lays, reads the root's filed origin before any arm of it is ranked.
    if (
        isinstance(session, Session)
        and res.evaluator.pending
        and (cells := origin_cells(session.store, session.campaign, cold=res.evaluator.reads_cold))
    ):
        res = res.over_origin(cells)
    res.refuse_unrunnable(dataset=dataset_name, ships_prompts=ships_prompts)
    schema, params, client = res.schema, res.params, session.backend_client
    identity = identity_layer(session.store, client.connector, client.workload.experiment, base_url=client.base_url)
    return replace(
        session.on(res),
        pipeline_params=params,
        cell_identity={node: keys for node, keys in identity.items() if node in schema.running},
    )
