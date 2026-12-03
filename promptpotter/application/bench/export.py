"""A cycle's registry export: the one ``ExportProjection``."""

from __future__ import annotations

from dataclasses import replace

from promptpotter.application.bench.line import own_level
from promptpotter.application.datasets.authored import DatasetDefinition, campaign_framing
from promptpotter.application.pipeline_resolve import drawn_partition, resolved
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.application.session import drawn_bank
from promptpotter.config.settings import APP_VERSION
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.cycle_state import CYCLE_FACTS, LEDGER_SPEND
from promptpotter.domain.export import build_prompt_export
from promptpotter.domain.run_standing import declared_selection
from promptpotter.infrastructure.store.io import write_text
from promptpotter.infrastructure.store.read_model import Projection
from promptpotter.infrastructure.store.stores import Stores


class ExportProjection(Projection):
    """The ONE writer of a cycle's ``export.json``, at its drainer's close: a run's or a pass's.
    *dataset* is the definition its drainer measures, whose task framing no record holds."""

    derives = "export.json"

    def __init__(self, stores: Stores, at: CampaignCycle, dataset: DatasetDefinition | None) -> None:
        self._stores, self._at, self._dataset = stores, at, dataset

    def drain(self) -> None:
        """An ended cycle's winner as its ledger states it; a pause or a cycle no round closed has none."""
        stores, at = self._stores, self._at
        store, hop = stores.campaigns, at.hop
        index = store.load(hop, moment=None)
        facts = store.read(hop, CYCLE_FACTS, moment=None)
        standing = store.standing_rounds(hop, moment=None)
        series, bench = standing.level_series, facts.bench
        if (
            index is None
            or facts.final is None
            or facts.stop_reason is None
            or facts.ended_at is None
            or series is None
            or not standing.rounds
            or bench is None
        ):
            return
        # Off the records, as every reader grades it: the cycle's resolution and the bank it drew.
        drawn = drawn_partition(stores.campaigns, hop)
        bank = drawn_bank(stores, drawn)
        # Holding its bank, its schema lays the reply form a winner rendered with.
        res = replace(resolved(stores, at), bank=bank)
        rounds = closed_rounds(stores, hop, res.scorer, moment=None)
        winner = declared_selection(rounds)
        export = build_prompt_export(
            winner,
            rounds,
            tool_version=APP_VERSION,
            campaign_id=hop.campaign_id,
            cycle_id=hop.cycle_id,
            dataset_name=at.campaign.dataset_name,
            dataset_hash=drawn.dataset_hash,
            treatment=at.campaign.treatment,
            stop_reason=facts.stop_reason,
            finished_at=facts.ended_at,
            formula=index.scorer_cell_formula,
            own=own_level(winner.results),
            level=series.levels[winner.round],
            schema=res.schema,
            framing=campaign_framing(stores, res.cycle.config, self._dataset),
            demo=drawn.restored(bank.samples).demo,
            bench=bench,
            spend=store.spend(hop, LEDGER_SPEND).spend,
        )
        write_text(store.layout(hop).export, export.to_json())
