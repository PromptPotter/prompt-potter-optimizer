"""A cycle's registry export and its best prompt as text: the one ``ExportProjection``."""

from pathlib import Path
from typing import ClassVar

from promptpotter.application.bench.line import own_level
from promptpotter.application.pipeline_resolve import drawn_partition, resolved
from promptpotter.application.scoring.closed_rounds import closed_round, closed_rounds
from promptpotter.application.session import drawn_bank
from promptpotter.config.settings import APP_VERSION
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.arms import Measuring
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle, ceiling_meter
from promptpotter.domain.campaign_config import RunGoal
from promptpotter.domain.change import changed_from
from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND, CycleState
from promptpotter.domain.export import (
    EXPORT_ARTIFACT_VERSION,
    ExportMeasurement,
    PromptExport,
    SentRequest,
    export_lineage,
    prompt_text,
)
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.passes import BenchScoredRecord
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.run_standing import declared_selection
from promptpotter.domain.search_point import JobSearchPoint, strip_rendered_prompt
from promptpotter.domain.spend_rows import MeteredSpend
from promptpotter.domain.value_tree import visibility_of
from promptpotter.infrastructure.llm.openai_compat import sent_request
from promptpotter.infrastructure.llm.pricing import remembered_ceiling
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.store.io import write_lock, write_text
from promptpotter.infrastructure.store.read_model import Projection
from promptpotter.infrastructure.store.stores import Stores, press_words


def _as_sent(stores: Stores, at: CampaignCycle, individual: OptSearchPoint) -> JobSearchPoint:
    """Off the records, as every reader renders it: the cycle's resolution and the bank it drew."""
    drawn, res = drawn_partition(stores.campaigns, at.hop), resolved(stores, at)
    demo = drawn.restored(drawn_bank(stores, drawn).samples).demo
    return individual.to_job_search_point(schema=res.schema, framing=res.read.laid.framing, demo=demo)


def _request(stores: Stores, connector: Connector, point: JobSearchPoint) -> SentRequest | None:
    """*point*'s call as its cells send it, capped at the price last fetched; ``None`` where no single call answers."""
    if (one_call := connector.one_call) is None:
        return None
    row = Sample(id=0, query="ROW TEXT", ground_truth=None)
    provider, request = one_call(connector.wire_adapter(row, point.pipeline_params))
    ceiling = remembered_ceiling(stores.root.home, request.model, provider, tuple(request.route_order or ()) or None)
    return sent_request(openai_compat_spec(provider), request, ceiling)


def best_prompt(stores: Stores, at: CampaignCycle, *, alone: bool = False) -> str | None:
    """``optimized.txt``: the prompt the line last crowned, how good it was read and what it is sent with; the start
    prompt, unscored, before round 0 closes; ``None`` before its walk opened. *alone*: the prompt and nothing else."""
    rounds = stores.campaigns.standing_rounds(at.hop, moment=None)
    facts = stores.campaigns.state(at.hop, CycleState.facts)
    close = rounds.rounds[max(rounds.crowns)] if rounds.crowns else None
    if (arm := next((a.state for a in rounds.at(0).arms.values()), None) if close is None else close.head) is None:
        return None
    prompts, sent_with = _as_sent(stores, at, arm.individual).prompt_fields, arm.individual.pipeline_params
    if alone:
        return prompt_text(prompts, {})
    running, number = facts.ended is None, 0 if close is None else close.round
    said = [f"BEST PROMPT{' SO FAR' if running else ''}: {arm.label}, {f'round {number}' if number else 'the start'}"]
    if close is None or (fold := close.fold) is None or (level := fold.role("fitness")) is None:
        said.append(f"not scored{' yet' if running else ''}")
    else:
        of, why = "of" if level.unit == "rate" else "over", "that chose it" if number else "it started on"
        said.append(f"{fold.graded_parts.fitness} {level.point} {of} the {fold.total} rows {why}")
        if (goal := RunGoal.of((res := resolved(stores, at)).cycle.config)).within_s is not None:
            slots = drawn_bank(stores, drawn_partition(stores.campaigns, at.hop)).position_of
            if (closed := closed_round(stores, at.hop, number, res.evaluator, moment=None)) is not None:
                said.append(goal.met(closed.rows(close.election.ended_on), slots))
    if close is not None and (bench := facts.bench) is not None:
        # A bench the run crowned past graded another prompt: it is no number of this one.
        read = next((r for r in (bench.selected, bench.origin) if r and r.arm.key == close.election.ended_on), None)
        if read is not None and (held := read.level) is not None:
            start = bench.origin and bench.origin.level
            beside = f" (start {start.point})" if number and start else ""
            said.append(
                f"held out {held.point} {'of' if held.unit == 'rate' else 'over'} {read.n} row{'s' * (read.n != 1)}{beside}"
            )
        elif not running and bench.state in (ReadingState.NOT_ASKED, ReadingState.SKIPPED):
            said.append("not tested on unseen rows")
    moved = changed_from(arm, rounds.through(number), press_words(stores, named=False))
    said += [state.written for state in moved[-1:] if state.written]
    skill = visibility_of(resolved(stores, at).connector.prompt_delivery(sent_with)) == "on_demand"
    return prompt_text(prompts, strip_rendered_prompt(sent_with).laid_nodes, said, skill=skill)


class ExportProjection(Projection):
    """The ONE writer of a cycle's ``export.json``, at its drainer's close (a run's, a pass's or one append's), and of
    its ``optimized.txt``, at each line that moves what it says."""

    derives = "export.json, optimized.txt"
    _MOVES = (BenchScoredRecord, RoundClosedRecord, RunPhaseRecord)
    takes: ClassVar[RecordClasses] = (ArmRecord, *_MOVES)

    def __init__(self, stores: Stores, hop: CycleHop) -> None:
        self._stores, self._hop, self._moved = stores, hop, False

    def feed(self, record: CycleRecord) -> None:
        opens = isinstance(record, ArmRecord) and record.round == 0 and isinstance(record.state, Measuring)
        if opens or isinstance(record, self._MOVES):
            self._moved, campaigns = True, self._stores.campaigns
            with write_lock((at := campaigns.layout(self._hop)).ledger):
                if (text := best_prompt(self._stores, campaigns.campaign_cycle(self._hop))) is not None:
                    write_text(at.optimized, text)

    def drain(self) -> None:
        """An ended cycle's winner as its ledger states it; a pause or a cycle no round closed has none."""
        if self._moved:
            with write_lock((at := self._stores.campaigns.layout(self._hop)).ledger):
                self._write_export(at.export)

    def _write_export(self, path: Path) -> None:
        stores, hop = self._stores, self._hop
        store = stores.campaigns
        index = store.load(hop)
        facts = store.state(hop, CycleState.facts)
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
        at, drawn = store.campaign_cycle(hop), drawn_partition(store, hop)
        res = resolved(stores, at)
        rounds = closed_rounds(stores, hop, res.evaluator)
        # The origin round where the campaign never selected past it.
        winner = declared_selection(rounds)
        selected, individual = winner.election.selected, winner.head.individual
        point = _as_sent(stores, at, individual)
        export = PromptExport(
            artifact_version=EXPORT_ARTIFACT_VERSION,
            tool_version=APP_VERSION,
            campaign_id=hop.campaign_id,
            cycle_id=hop.cycle_id,
            dataset_name=at.campaign.dataset_name,
            dataset_hash=drawn.dataset_hash,
            treatment=standing.treatment,
            stop_reason=facts.stop_reason,
            finished_at=facts.ended_at,
            prompts=point.prompt_fields,
            tuned_params=strip_rendered_prompt(individual.pipeline_params).laid_nodes,
            request=_request(stores, res.connector, point),
            measurement=ExportMeasurement(
                round=winner.round,
                formula=index.composite_formula,
                own=own_level(winner.results),
                vs_reference=None if selected is None else winner.vs_reference(selected),
                vs_origin=winner.origin_panel.lead,
                ability=series.levels[winner.round],
            ),
            bench=bench,
            spend=MeteredSpend.of(store.spend(hop, LEDGER_SPEND).spend, ceiling_meter(at.campaign.declaration.purpose)),
            lineage=export_lineage(rounds, press_words(stores, named=False)),
        )
        write_text(path, export.to_json())
