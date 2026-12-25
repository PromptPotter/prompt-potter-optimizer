"""The identity edges' shared builders: a campaign declared, opened and minted on an account dataset."""

import asyncio
from collections.abc import Sequence
from dataclasses import replace
from typing import Any, NamedTuple

from world import minted_now

from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.application.session import Launch, Session
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign import Campaign, RunDeclaration
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.pipeline_schema import PipelineNode
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores

_INNER_NODES: dict[str, Any] = {"potter": {"adaptive_queue": {"config": {"sp_budget_round": 3}}}}


_MODELS = ["openai/gpt-oss-20b:nitro", "openai/gpt-oss-20b"]


class _DeclaredLaunch(NamedTuple):
    opened: Launch
    rows_30: list[Sample]
    solve: PipelineNode
    door: CampaignConfig
    declared: RunDeclaration


_DECL: dict[str, Any] = {
    "pipeline": {"connector": "termnorm", "nodes": {"llm_only": {"config": {"model": "openai/gpt-oss-20b:nitro"}}}},
    "campaign": {"optimization": {"degradation_threshold": 0.4}},
}


def _opened(stores: Stores, name: str, rows: Sequence[Sample] | None = None) -> tuple[Launch, CampaignConfig]:
    """A launch on the account's *name* as every door opens one, and the config its definition
    lays; *rows* replace its labelled bank as a host's rows do (`embedded_run.py::run_campaign`)."""

    async def opening() -> tuple[Launch, CampaignConfig]:
        async with init_services(offered_dataset(stores, name), stores=stores) as session:
            dataset = session.dataset
            assert dataset is not None
            if rows is not None:
                stores.tenant_datasets.put_bank(bank := Bank.of(rows))
                session = replace(session, bank=bank)
            return laid_session(session, ConfigLayers.of(stores.root, dataset, None))

    return asyncio.run(opening())


def _minted(stores: Stores, name: str, rows: Sequence[Sample] | None = None) -> Session:
    """A campaign on *name* minted through the real door, nothing run, bound to its root cycle."""
    return asyncio.run(minted_now(*_opened(stores, name, rows)))[0]


def _account_dataset(stores: Stores, name: str, rows: Sequence[Sample]) -> None:
    """The account's own *name* on TermNorm, labelled on *rows*."""
    write_yaml(stores.tenant_datasets.dataset_dir(name) / DEFINITION_FILE, _DECL)
    stores.tenant_datasets.put_bank(bank := Bank.of(rows))
    stores.tenant_datasets.relabel(name, bank.dataset_hash)


class _MintedRoot(NamedTuple):
    opened: Session
    campaign: Campaign
