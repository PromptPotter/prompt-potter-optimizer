import asyncio
import contextlib
import json
import math
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from statistics import fmean
from types import TracebackType
from typing import Any

from promptpotter.application.scoring.classification import terminal_ranking
from promptpotter.application.session import Launch, Session
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import PricedPair
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fitness_fold import cell_channels_of, has_limit_node, limit_nodes
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import (
    LLMSpendBound,
    NodeSpendBound,
    PipelineNode,
    PipelineSchema,
    WebSpendBound,
    reply_slot,
)
from promptpotter.domain.scoring import (
    NO_RESULT,
    PIPELINE_KEYS,
    MeasuredCell,
    PipelineData,
    extract_item_label,
    turn_scalars,
)
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.spend import NOTHING_METERED, Budget, CellPrice, MeterAmount, StepUsage, TokenAccount
from promptpotter.infrastructure.heartbeat import CellBeat, heartbeat
from promptpotter.infrastructure.llm.base import hold_ceiling
from promptpotter.infrastructure.llm.pricing import PriceTier
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.send_pacing import SendBudget
from promptpotter.infrastructure.llm.spend_book import (
    FRAMING_TOKENS,
    Billed,
    HeldOut,
    ReportedSpend,
    SendBound,
    meter_replay,
    require_spend_book,
)
from promptpotter.infrastructure.llm.telemetry import RecordedSpend, call_price, current_round
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    BackendAnswerError,
    CellHaltedError,
    CellUnscoreableError,
    ErrorCategory,
    OperatorInputError,
    PotterError,
    SendRefusedError,
)


class CellEnvelope:
    """Expiry raises ``CellHaltedError``: the cell was CUT, so no repair may re-buy a truncated trajectory."""

    def __init__(self, budget_s: float | None, *, attempts: int, label: str) -> None:
        self.budget_s = budget_s
        self.label = label
        self._budget = SendBudget(budget_s, attempts=attempts)
        self._deadline = self._budget.clock
        self._bound = contextlib.ExitStack()

    @property
    def unworked(self) -> float:
        return self._budget.given_back

    @property
    def on_suspend(self) -> Callable[[float], None]:
        """Read BEFORE ``__aenter__`` so the heartbeat task outlives the timeout scope; what it
        gives back is the cell's `unworked_s`."""
        return self._budget.give_back

    async def __aenter__(self) -> CellEnvelope:
        # Bound in the cell's own task, so its resends and stall never touch a sibling's.
        self._bound.enter_context(scoped(send_budget=self._budget))
        await self._deadline.__aenter__()
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> bool:
        self._bound.close()
        timed_out = False
        try:
            await self._deadline.__aexit__(exc_type, exc, tb)
        except TimeoutError:
            timed_out = True
        # A cancel the timeout did not convert is someone else's (a pause, a Ctrl+C) and keeps travelling.
        if not timed_out and exc_type is not None and issubclass(exc_type, asyncio.CancelledError):
            return False
        # `expired()` too: `asyncio.timeout` raises only when a CancelledError comes back up.
        if timed_out or self._deadline.expired():
            raise CellHaltedError(
                f"cell {self.label} ran past its {self.budget_s:.0f}s wall-clock envelope and was cancelled "
                f"({self.unworked:.0f}s of it already given back as time the cell was not allowed to spend)",
                # A cancelled call hands back no bill: an agent spending outside our client is lost.
                spent={},
            )
        return False


# TARGET-prompt `{{var}}` slots a dataset row fills; the OPTIMIZER's `{{slot}}`s are `dispatch/facade.py`'s.
_TEMPLATE_VAR_RE = re.compile(r"\{\{(\w+)\}\}")

# Never interpolated into a prompt: answer leakage.
_EXCLUDED_FIELDS: frozenset[str] = frozenset({"ground_truth", "fitness", "error", "source_sheet"})


def interpolate_prompt(text: str, variables: dict[str, Any]) -> str:
    expected = set(_TEMPLATE_VAR_RE.findall(text))
    if not expected:
        return text

    safe_vars = {k: v for k, v in variables.items() if k not in _EXCLUDED_FIELDS}
    for key in expected:
        # A variable no sample field fills is left as written.
        if key in safe_vars:
            text = text.replace("{{" + key + "}}", str(safe_vars[key]))
    return text


def interpolate_pipeline_params(pipeline_params: PipelineParams, query_data: dict[str, Any]) -> PipelineParams:
    return pipeline_params.with_nodes(
        {
            node: {**cfg, "prompt": interpolate_prompt(prompt, query_data)}
            if isinstance(prompt := cfg.get("prompt"), str)
            else cfg
            for node, cfg in pipeline_params.laid_nodes.items()
        }
    )


# Kept whatever the schema declares; ``pipeline_params`` is NOT here: the archive lifts it onto the index entry.
_INFRA_KEYS: frozenset[str] = frozenset(
    {"total_time", "diagnostics", "reasoning_trace", "turns", "outcome_note", "step_phases"}
)
assert _INFRA_KEYS <= PIPELINE_KEYS, "an infra key PipelineData does not declare is filed as a dataset observation"

_SPEND_KEYS = ("step_tokens", "step_timings", "terminal_node")

_UNROUTED: PricedPair = (None, None)


def _billed_steps(step_tokens: Mapping[str, StepUsage]) -> dict[str, StepUsage]:
    return {name: step for name, step in step_tokens.items() if step.tokens.total or step.cost_usd or step.said}


def _step_parts(step_tokens: Mapping[str, StepUsage], step_timings: Mapping[str, float]) -> list[Billed]:
    return [
        Billed(
            usage.tokens,
            # As its reply said it: the book reads it, and keeps one no bill can be as said.
            usage.cost_usd if usage.said is None else float(usage.said),
            served_by=usage.served_by,
            model=usage.model,
            node=node_name,
            provider=usage.provider,
            duration_s=step_timings.get(node_name, 0.0),
        )
        for node_name, usage in _billed_steps(step_tokens).items()
    ]


def recorded_steps(pipeline: PipelineData, figures: NodeFigures | None) -> list[RecordedSpend]:
    """What the row RECORDED of its sends: its reported cost, else the rate stamped when measured; a step the row says
    closed unread stands at no price (unread), whatever it counts, bounded by the most the step says it cost, else by
    its node's figure once per send of the cell (none where the count is unknown)."""
    billed = _billed_steps(pipeline.step_tokens)
    bounds = {} if figures is None else {n: pipeline.replay_bound(f.budget) for n, f in figures.by_node.items()}
    return [
        RecordedSpend.of(
            "backend",
            node_name,
            usage.tokens,
            unread=pipeline.step_closed_unread(usage),
            within=bounds.get(node_name) if usage.at_most_usd is None else Budget(usd=usage.at_most_usd),
            model=usage.model,
            provider=usage.provider,
            served_by=usage.served_by,
            cost_usd=usage.cost_usd,
            recorded=usage.rate_priced_usd,
        )
        for node_name, usage in pipeline.step_tokens.items()
        if pipeline.step_closed_unread(usage) or node_name in billed
    ]


def emit_replayed_step_tokens(pipeline: PipelineData, figures: NodeFigures | None, cell_key: str) -> None:
    what = f"cell {cell_key}, whose bill was never read"
    meter_replay(cell_key, recorded_steps(pipeline, figures), what, pipeline.step_timings)


def recorded_amount(facts: MeasuredCell | None, figures: NodeFigures | None) -> MeterAmount | None:
    """What sending *facts*' row again is expected to cost, alike whether it was bought or replayed: what it recorded,
    or where it was never sent or errored its point's figure. A point with none (`node_figures`) has what its own run
    counted, errored or not: ``None`` where it sent nothing, unknown where no door counted its sends or none billed."""
    if figures is not None and (facts is None or facts.errored):
        return MeterAmount(usd=figures.cell.usd, tokens=figures.cell.tokens)
    unbilled = facts is None or (facts.errored and not facts.pipeline.step_tokens)
    if facts is None or (unbilled and facts.pipeline.unread_sends == 0):
        return None
    if figures is None and (unbilled or facts.pipeline.unread_sends is None):
        return MeterAmount()
    return NOTHING_METERED.plus(*(one.amount for one in recorded_steps(facts.pipeline, figures)))


def _search_usd(data: Mapping[str, Any]) -> float | None:
    """What a reply says its web search cost, zero included; ``None`` where it states none: no search ran."""
    web = data.get("web_cost")
    usd = web.get("usd") if isinstance(web, dict) else None
    return float(usd) if isinstance(usd, int | float) and not isinstance(usd, bool) else None


class CellBill:
    """One cell's bill, told each send it closed: the book gets that send's, the cell's row their sum."""

    def __init__(self, pipeline_schema: PipelineSchema, pairs: Mapping[str, PricedPair]) -> None:
        self.pairs = pairs
        self._webs = [n.name for n in pipeline_schema.running_nodes if isinstance(n.spend_bound, WebSpendBound)][:1]
        # Its steps are every closed send's summed, its clocks the last one's, whose own nodes `last` names.
        self.row = self.last = PipelineData()
        self.undeclared_search: float | None = None  # The cost, as said, of a search its graph declares no node for.

    def __call__(self, data: dict[str, Any]) -> ReportedSpend | None:
        """``None`` where the reply reports no usage at all, closing at no cost; *unread* where a
        step's attempt left and reported none, which closes at unknown."""
        said, usd = PipelineData.from_wire({key: data.get(key) for key in _SPEND_KEYS}), _search_usd(data)
        self.last, steps = said, _reported_usage(said.step_tokens, self.pairs)
        parts, search = _step_parts(steps, said.step_timings), _at_our_rate(StepUsage(cost_usd=usd))
        if usd is not None:
            steps |= dict.fromkeys(self._webs, search)
        if usd:
            parts.append(Billed(TokenAccount(), usd, node=next(iter(self._webs), None)))
            self.undeclared_search = self.undeclared_search if self._webs else usd
        self.row = PipelineData(step_timings=said.step_timings, step_tokens=_plus(self.row.step_tokens, steps))
        if usd is None and not isinstance(data.get("step_tokens"), dict):
            return None
        return ReportedSpend(tuple(parts), unread=any(usage.closed_unread for usage in (*steps.values(), search)))


def _plus(steps: Mapping[str, StepUsage], more: Mapping[str, StepUsage]) -> dict[str, StepUsage]:
    return {**steps, **{node: steps[node] + usage if node in steps else usage for node, usage in more.items()}}


INPUT_CAP_KEY = "input_bytes"


def _input_cap(cfg: NodeCall, spend: LLMSpendBound) -> int:
    """What the backend refuses a longer request past, unsent: its served cap, or the one *cfg* lays over it."""
    return int(cfg.laid_keys().get(INPUT_CAP_KEY) or spend.input_tokens)


def sized(session: Launch, params: PipelineParams, samples: Sequence[Sample]) -> PipelineParams:
    """*params* as a cell of any of *samples* is held: each node whose text we write whole
    (`Connector.sent_input_bytes`) capped at the longest of theirs. The backend enforces the cap, so a hold read off
    it never under-counts: a backend that adds text past it is refused by its own door, before a provider."""
    laid, text_bytes = params.nodes, session.backend_client.connector.sent_input_bytes
    sent = [(sample, interpolate_pipeline_params(params, sample.model_dump())) for sample in samples]
    for node, cfg, spend in _node_spends(session, params.nodes):
        if not isinstance(spend, LLMSpendBound) or not node.reads(INPUT_CAP_KEY):
            continue
        sizes = [text_bytes(node, as_sent.node(node.name), sample) for sample, as_sent in sent]
        known = [size for size in sizes if size is not None]
        if known and len(known) == len(sizes) and (cap := max(known)) < _input_cap(cfg, spend):
            laid = laid | {node.name: NodeCall.model_validate({**cfg.laid_keys(), INPUT_CAP_KEY: cap})}
    return params if laid is params.nodes else params.with_nodes(laid)


async def point_bound(session: Launch, point: JobSearchPoint, samples: Sequence[Sample]) -> SendBound | None:
    """The most a cell of *samples* may cost on *point*, a prompt as it is sent, its reply form and labels in it."""
    return await cell_bound(session, sized(session, point.pipeline_params, samples))


def refuse_unsendable(session: Launch, point: JobSearchPoint, samples: Sequence[Sample]) -> None:
    """RAISES where a prompt of *point* alone, before what its backend adds, is past the backend's input cap on every
    one of *samples*: each cell would come back refused, after a Start that was priced."""
    sent = [interpolate_pipeline_params(point.pipeline_params, sample.model_dump()).nodes for sample in samples]
    for node, cfg, spend in _node_spends(session, point.pipeline_params.nodes):
        if not isinstance(spend, LLMSpendBound) or not node.reads(INPUT_CAP_KEY):
            continue
        prompts = [str(nodes[node.name].laid_keys().get("prompt") or "") for nodes in sent if node.name in nodes]
        least, cap = min((len(prompt.encode()) for prompt in prompts), default=0), _input_cap(cfg, spend)
        if least > cap:
            labels = session.bank.closed_labels
            listed = f", the list of its {len(labels):,} fixed answers in it" if labels else ""
            raise OperatorInputError(
                f"`{node.name}` would be sent at least {least:,} bytes a row{listed}, and its backend takes at most "
                f"{cap:,}: shorten the prompt{' or state fewer fixed answers' if labels else ''}",
                code="pipeline_config_invalid",
                details={"node": node.name, "sent_bytes": least, "cap_bytes": cap},
            )


def _price_cap(cfg: NodeCall) -> PriceTier:
    """The ``max_price`` *cfg* lays, in USD a token; a side it states no price for is uncapped."""
    laid = cfg.laid_keys().get("max_price")
    sides = [laid.get(side) if isinstance(laid, Mapping) else None for side in ("prompt", "completion")]
    prompt, completion = (v / 1_000_000 if isinstance(v, int | float) and v >= 0 else math.inf for v in sides)
    return PriceTier(0, prompt, completion, 0.0, 0.0)


async def _attempt_bound(
    home: Path, spend: LLMSpendBound, cfg: NodeCall, priced_as: PricedPair, *, price_cap: PriceTier | None
) -> SendBound:
    """At the dearest host that may answer: one *price_cap* does not price out."""
    reply = cfg.max_tokens or spend.max_tokens
    reads = _input_cap(cfg, spend) + FRAMING_TOKENS
    model, provider = priced_as
    ceiling = (
        await hold_ceiling(home, model, provider, hosts=spend.hosts, cap=price_cap) if model and provider else None
    )
    if ceiling is None:
        return SendBound(
            input_tokens=reads,
            output_tokens=reply,
            usd=None,
            unpriced=(f"{model or 'no model'} ({provider or 'no provider'})",),
        )
    usd = ceiling.per_request + ceiling.at(reads).usd(reads, reply)
    return SendBound(input_tokens=reads, output_tokens=reply, usd=usd)


def _node_spends(
    session: Launch, calls: Mapping[str, NodeCall]
) -> list[tuple[PipelineNode, NodeCall, NodeSpendBound | None]]:
    client = session.backend_client
    spends = []
    for node in session.bound_resolution.chain.running_nodes:
        cfg = calls.get(node.name) or NodeCall()
        spends.append((node, cfg, client.node_spend_bound(node, cfg)))
    return spends


_PRICED_RUNS = 32


def measured_cell_price(stores: Stores, dataset_hash: str, wire_params: PipelineParams) -> CellPrice | None:
    """What a cell BILLED on these models over the archive's newest rows; ``None`` before any."""
    on_models = {name: {"model": cfg.model} for name, cfg in wire_params.nodes.items() if cfg.model}
    costs: list[float] = []
    seconds: list[float] = []
    for m in stores.archive.measurements_for_config(on_models, dataset_hash=dataset_hash, newest=_PRICED_RUNS):
        # An archive row carries no grade, and the price is no formula's reading.
        channels = cell_channels_of(m.cell, None)
        if (cost := channels.get("cost")) is None:
            continue
        costs.append(cost)
        if (spent := channels.get("latency")) is not None:
            seconds.append(spent)
    if not costs:
        return None
    return CellPrice(usd=fmean(costs), seconds=fmean(seconds) if seconds else None, cells=len(costs))


@dataclass(frozen=True)
class NodeFigures:
    """The most one cell of a point may cost, by the node that spends it: an LLM node's attempts at its attempt's
    bound, a web node's queries at their price, a node that cannot spend at zero; an LLM node no bound is served
    for holds a figure capping no reply, at no USD. *served*: whether any node served a bound."""

    by_node: Mapping[str, SendBound]
    served: bool

    @property
    def cell(self) -> SendBound:
        """The cell's figure, their fold: UNBOUNDED where no node served a bound or an LLM node holds none."""
        figures = self.by_node.values()
        input_tokens = sum(f.input_tokens for f in figures)
        unpriced = tuple(dict.fromkeys(name for f in figures for name in f.unpriced))
        if not self.served or any(f.output_tokens is None for f in figures):
            return SendBound(input_tokens=input_tokens, output_tokens=None, usd=None, unpriced=unpriced)
        usd = sum(f.usd or 0.0 for f in figures)
        output_tokens = sum(f.output_tokens or 0 for f in figures)
        return SendBound(
            input_tokens=input_tokens, output_tokens=output_tokens, usd=None if unpriced else usd, unpriced=unpriced
        )


_CANNOT_SPEND = SendBound(input_tokens=0, output_tokens=0, usd=0.0)
_NOT_SERVED = SendBound(input_tokens=0, output_tokens=None, usd=None)


async def node_figures(session: Launch, params: PipelineParams) -> NodeFigures | None:
    """``None`` where the backend's own sends are each admitted and none bounds the cell whole (an L4 outer cell, a
    program declaring no `max_calls`)."""
    client, home = session.backend_client, session.store.root.home
    spends = _node_spends(session, params.nodes)
    served = any(spend is not None for _, _, spend in spends)
    if client.connector.holds_own_sends and not served:
        return None
    by_node: dict[str, SendBound] = {}
    for node, cfg, spend in spends:
        if spend is None:
            by_node[node.name] = _NOT_SERVED if node.is_llm else _CANNOT_SPEND
        elif isinstance(spend, WebSpendBound):
            by_node[node.name] = SendBound(input_tokens=0, output_tokens=0, usd=spend.queries * spend.usd_per_query)
        else:
            pair = client.connector.priced_as(cfg, home)
            capped = pair[1] in client.connector.price_capped_on and node.reads("max_price")
            each = await _attempt_bound(home, spend, cfg, pair, price_cap=_price_cap(cfg) if capped else None)
            by_node[node.name] = SendBound(
                input_tokens=spend.attempts * each.input_tokens,
                output_tokens=spend.attempts * (each.output_tokens or 0),
                usd=None if each.usd is None else spend.attempts * each.usd,
                unpriced=each.unpriced,
            )
    return NodeFigures(by_node, served=served)


async def cell_bound(session: Launch, params: PipelineParams) -> SendBound | None:
    """``None`` where the backend's own sends are each admitted; a node with no served bound leaves it UNBOUNDED."""
    return None if (figures := await node_figures(session, params)) is None else figures.cell


def _compute_step_tokens(
    bill: CellBill, resp_data: Mapping[str, Any], pipeline_schema: PipelineSchema, wire_params: PipelineParams
) -> dict[str, StepUsage]:
    """The cell's bill, each LLM node its last reply names as run and reports nothing of estimated; every one of them
    where the reply names no node, since which ran is then unknown."""
    last = bill.last
    unreported = {
        node.name: _estimated_usage(node, resp_data, wire_params, bill.pairs.get(node.name, _UNROUTED))
        for node in pipeline_schema.nodes
        if node.is_llm and node.name not in last.step_tokens
        if last.carried_nothing or last.ran(node.name) or _observed_texts(node, resp_data)
    }
    return _plus(bill.row.step_tokens, unreported)


def _reported_usage(reported: Mapping[str, StepUsage], pairs: Mapping[str, PricedPair]) -> dict[str, StepUsage]:
    return {
        node_name: _at_our_rate(
            replace(
                usage,
                estimated=False,
                model=usage.model or pairs.get(node_name, _UNROUTED)[0],
                # The provider we configured billed us, never the wire's, which may answer a slug.
                provider=pairs.get(node_name, _UNROUTED)[1],
            )
        )
        for node_name, usage in reported.items()
    }


def _at_our_rate(usage: StepUsage) -> StepUsage:
    """The step's cost as `call_price` reads it, our price never one its backend sent; unread, at no price, where its
    reply said one no bill can be."""
    price = call_price(
        "backend",
        usage.tokens,
        model=usage.model,
        provider=usage.provider,
        served_by=usage.served_by,
        cost_usd=usage.cost_usd,
        recorded=None,
    )
    ours = price.rate_priced_usd if price.said is None else None
    return replace(usage, cost_usd=price.cost_usd, rate_priced_usd=ours, said=price.said)


def _estimated_usage(
    node: PipelineNode, resp_data: Mapping[str, Any], wire_params: PipelineParams, priced_as: PricedPair
) -> StepUsage:
    prompt = wire_params.node(node.name).laid_keys().get("prompt")
    sent, wrote = prompt if isinstance(prompt, str) else "", " ".join(_observed_texts(node, resp_data))
    counted = TokenAccount(input=len(sent) // 4, output=len(wrote) // 4)
    return StepUsage(counted, estimated=True, model=priced_as[0], provider=priced_as[1])


def _observed_texts(node: PipelineNode, resp_data: Mapping[str, Any]) -> list[str]:
    texts: list[str] = []
    for mapping in node.observation_mappings:
        value = resp_data.get(mapping.pipeline_key) if mapping.is_llm else None
        if value is None:
            continue
        field = mapping.output_field
        if field and isinstance(value, dict):
            texts.append(str(value.get(field, "")))
        elif field and isinstance(value, list):
            texts.extend(str(item[field]) for item in value if isinstance(item, dict) and field in item)
        else:
            texts.append(str(value))
    return texts


def _error_result(
    sample: Sample,
    error_msg: str,
    chars: int | None,
    *,
    category: ErrorCategory,
    refused_parameter: str | None = None,
    unread_sends: int | None = None,
    spent: PipelineData | None = None,
) -> MeasuredCell:
    """An errored row, stating the prompt length it was sent with (*chars*), known at the send, whatever came back,
    how many of its sends closed unread (``None``: no door counted them) and what its steps say they *spent*."""
    return MeasuredCell(
        sample_key=sample.key,
        query=sample.query,
        ground_truth=sample.ground_truth or "",
        predicted="ERROR",
        error=error_msg or "unknown error",
        error_category=category,
        refused_parameter=refused_parameter,
        pipeline=replace(spent or PipelineData(), target_prompt_chars=chars, unread_sends=unread_sends),
    )


def _said_detail(said: str) -> object:
    """The ``detail`` a backend's refusal body names, else the body's own text."""
    try:
        body = json.loads(said)
    except ValueError:
        return said.strip()[:300]
    detail = body.get("detail") if isinstance(body, dict) else None
    return detail if isinstance(detail, dict | str) else said.strip()[:300]


def _upstream(said: str) -> str:
    if not isinstance(detail := _said_detail(said), dict):
        return str(detail)[:300]
    upstream = f"upstream={detail.get('upstream_provider') or '?'}:{detail.get('upstream_model') or '?'}"
    if (ustatus := detail.get("upstream_status")) is not None:
        upstream = f"{upstream} {ustatus}"
    return f"{upstream} :: {detail.get('upstream_message') or detail.get('error_code') or '?'}"


# The model ANSWERED and left nothing gradeable: a measured MISS of this configuration, never a hole.
_OUTPUT_FAILURE_CODES = frozenset({"json_parse_failed", "schema_validation_failed", "output_truncated"})


def _answered_nothing(said: str) -> bool:
    detail = _said_detail(said)
    return isinstance(detail, dict) and detail.get("error_code") in _OUTPUT_FAILURE_CODES


async def measure_sample(sample: Sample, session: Session, pipeline_params: PipelineParams, /) -> MeasuredCell:
    """One cell's FACTS — ungraded; the walk grades every row it takes, fresh or replayed."""
    # A verifier-graded cell carries `""`, which no answer matches.
    ground_truth = sample.ground_truth or ""
    pipeline_schema = session.bound_resolution.chain
    chars = _prompt_chars(pipeline_schema, pipeline_params)
    bill = CellBill(pipeline_schema, {})
    # Only a seat's door lays it, so any other connector's cell beats naming no inner run.
    line = CellLine()
    try:
        wire_params = interpolate_pipeline_params(pipeline_params, sample.model_dump())
        connector = session.backend_client.connector
        bill.pairs = {n: connector.priced_as(cfg, session.store.root.home) for n, cfg in wire_params.nodes.items()}
        data, unread_sends, envelope = await _send_cell(sample, session, wire_params, bill, line)

        ranked = terminal_ranking(data, pipeline_schema)
        predicted = _predicted(data, ranked, connector.answer_key)
        pd = _observations(data, ranked, pipeline_schema, bill.row)
        pd["cell_report"] = _cell_report(data, connector)
        # The envelope's final reading, taken AFTER its scope closed.
        pd["unworked_s"] = envelope.unworked
        pd.update(_candidate_and_sample_facts(sample, pipeline_schema, pipeline_params, chars))
        result = MeasuredCell(
            sample_key=sample.key,
            query=sample.query,
            ground_truth=ground_truth,
            predicted=predicted,
            pipeline=replace(
                PipelineData.from_wire(pd),
                step_timings=bill.row.step_timings,
                step_tokens=_compute_step_tokens(bill, data, pipeline_schema, wire_params),
                unread_sends=unread_sends,
            ),
        )

        # Banked HERE and top-level: a replay never re-enters this function, and a formula names no nested value.
        banked: dict[str, float] = {}
        if has_limit_node(pipeline_schema) and (shortfall := retrieval_shortfall(result, pipeline_schema)) is not None:
            banked["retrieval_shortfall"] = shortfall
        return replace(
            result, pipeline=replace(result.pipeline, observations={**result.pipeline.observations, **banked})
        )
    except SendRefusedError, HeldOut, OperatorInputError, BackendAnswerError:
        # A refused send is refused for every cell after it: a stop, never a row. A held-out one is
        # no fault of the cell: it is handed back unsent, and its phase sends the row again. No cell
        # answers for what the operator laid, nor for a graph its backend's answers break: a stop.
        raise
    except Exception as exc:  # noqa: BLE001 -- any fault of the cell is its row
        return _failed_row(sample, exc, chars, bill, line)


def cell_budget_s(own_s: float | None, sample: Sample) -> float | None:
    """The launch's wall clock bounds every cell, so one still open at its edge is cut; ``None``:
    neither the connector nor the launch sets a clock."""
    if (left := require_spend_book(f"cell {sample.id}").clock_left()) is None:
        return own_s
    if left <= 0.0:
        raise SendRefusedError(
            f"cell {sample.id}: the launch's wall clock is spent, so nothing was sent",
            category=ErrorCategory.WALL_CLOCK,
        )
    return left if own_s is None else min(own_s, left)


class CellLine:
    """The inner campaign one in-process cell runs, laid once by its seat's door (`inner/spawn.py`) the moment
    the door resolves it; its beat names that campaign's live cycle, so a rebase moves it."""

    def __init__(self) -> None:
        self._laid: tuple[CampaignStore, str] | None = None

    def lay(self, store: CampaignStore, campaign_id: str) -> None:
        """A throttled resend re-runs the door: the same campaign again is no news, another a misbinding."""
        if self._laid is not None and self._laid[1] != campaign_id:
            raise RuntimeError(f"a cell's line runs {self._laid[1]!r}; its door laid {campaign_id!r}")
        self._laid = (store, campaign_id)

    def hop(self) -> CycleHop | None:
        """``None`` until laid, and while its campaign is not yet minted."""
        if self._laid is None:
            return None
        store, campaign_id = self._laid
        campaign = store.load_campaign(campaign_id)
        return None if campaign is None else store.live_cycle(campaign.root_hop)

    def unread_sends(self, counted: int | None) -> int | None:
        """What a failed cell whose row files no step says of its sends: those its door *counted* (``None``: none did)
        and those its inner run left unread on the account's book. 0 where that run sent nothing; where it sent and the
        book holds none unread, the door's word stands, since a send dropped with no bill leaves the book no count."""
        if self._laid is None:
            return counted
        filed = self._laid[0].filings(self._laid[1])
        return counted or 0 if filed is None else (counted or 0) + len(filed.unpriced) or counted


async def _send_cell(
    sample: Sample, session: Session, wire_params: PipelineParams, bill: CellBill, line: CellLine
) -> tuple[dict[str, Any], int | None, CellEnvelope]:
    """The answer, how many of the cell's sends closed unread before it, and the envelope that timed it. A search billed
    on a graph that declares none would bill every cell past its hold: the backend's breach, raised once booked."""
    client = session.backend_client
    # Its own size, sent as its cap: on the wire alone, so no cell's key reads it.
    wire_params = sized(session, wire_params, [sample])
    bound = await cell_bound(session, wire_params)
    envelope = CellEnvelope(
        cell_budget_s(client.connector.cell_envelope_s(client.workload, sample, wire_params), sample),
        attempts=client.connector.cell_attempts,
        label=f"{sample.id}:{sample.query[:40]}",
    )
    # Unconditional and OUTSIDE the envelope scope: the envelope's only sighting of a machine sleep rides it.
    async with (
        heartbeat(CellBeat(sample.id), round_num=current_round(), inner_fn=line.hop, on_suspend=envelope.on_suspend),
        envelope,
    ):
        unread_sends: int | None
        try:
            with scoped(cell_line=line):
                data, unread_sends = await client.run_query(
                    sample, pipeline_params=wire_params, bound=bound, pairs=bill.pairs, billed=bill
                )
        except FailedSendError as exc:
            if not _answered_nothing(exc.outcome.detail):
                raise
            data, unread_sends = {}, exc.unread_sends
        if (usd := bill.undeclared_search) is not None:
            raise BackendAnswerError(
                f"The backend billed a web search (`web_cost: {{usd: {usd!r}}}`) on a pipeline whose graph declares no "
                "web-search node, so no hold bounded it: `/pipeline` serves `spend_bound` on every node that can bill.",
                code="pipeline_config_invalid",
                details={"web_cost_usd": repr(usd)},
            )
    return data, unread_sends, envelope


def _predicted(data: Mapping[str, Any], ranked: list[Any], answer_key: str | None) -> str:
    if answer_key is not None:
        return str(data.get(answer_key) or "").strip() or NO_RESULT
    return extract_item_label(ranked[0]) if ranked else NO_RESULT


def _observations(
    data: Mapping[str, Any], ranked: list[Any], pipeline_schema: PipelineSchema, spent: PipelineData
) -> dict[str, Any]:
    pd: dict[str, Any] = {"result_ranking": ranked}
    for key in pipeline_schema.observation_keys | _INFRA_KEYS:
        val = data.get(key)
        if val is not None:
            pd[key] = val
    pd.update(turn_scalars(pd.get("turns")))
    ran = [node.name for node in pipeline_schema.nodes if spent.step_timings.get(node.name) is not None]
    if reached := data.get("terminal_node") or (ran and ran[-1]):
        pd["terminal_node"] = reached
    return pd


def retrieval_shortfall(result: MeasuredCell, schema: PipelineSchema) -> float | None:
    """Per sample, min(observed/target, 1.0) across the limit nodes' list-valued outputs, read off the built
    cell's observations (never the wire dict `_observations` reads); ``None`` where no node's list was observed."""
    observed = result.pipeline.observations
    ratios: list[float] = []
    for node, _key, target in limit_nodes(schema):
        for mapping in node.observation_mappings:
            val = observed.get(mapping.pipeline_key)
            if isinstance(val, list):
                ratios.append(min(len(val) / target, 1.0))
                break
    return sum(ratios) / len(ratios) if ratios else None


def _cell_report(data: Mapping[str, Any], connector: Connector) -> dict[str, Any]:
    """The connector's declaration is the gate: a dataset observation of a term's name is no term."""
    return {key: value for key in connector.cell_report_keys if (value := data.get(key)) is not None}


def _prompt_chars(pipeline_schema: PipelineSchema, pipeline_params: PipelineParams) -> int | None:
    """The prompt length a cell is sent with: off `pipeline_params`, never `wire_params`, so no sample's own length
    reaches a prompt-length term; summed over every prompt node, the whole prompt the configuration ships. ``None``
    where no prompt node renders."""
    rendered = [
        prompt
        for node in pipeline_schema.prompt_nodes()
        if isinstance(prompt := pipeline_params.node(node.name).laid_keys().get("prompt"), str)
    ]
    return sum(map(len, rendered)) if rendered else None


def _candidate_and_sample_facts(
    sample: Sample, pipeline_schema: PipelineSchema, pipeline_params: PipelineParams, chars: int | None
) -> dict[str, Any]:
    facts: dict[str, Any] = {}
    if chars is not None:
        facts["target_prompt_chars"] = chars
    if (scored := pipeline_schema.scored_node) is not None:
        facts["reply_slot"] = reply_slot(pipeline_params.node(scored.name), scored.output_schema) or ""
    # Banked so a JUDGE can read it: a judge is handed this row and never the `Sample`.
    if sample.question:
        facts["question"] = sample.question
    return facts


def _failed_row(sample: Sample, exc: Exception, chars: int | None, bill: CellBill, line: CellLine) -> MeasuredCell:
    if not isinstance(exc, CellUnscoreableError | FailedSendError):
        # A send fails typed at its adapter's door; this is the cell's own, named by TYPE. A seat that failed before
        # its inner run sent anything is a measured zero; any other states what the book holds unread.
        named = exc.category if isinstance(exc, PotterError) else ErrorCategory.UNKNOWN
        unread = line.unread_sends(None)
        return _error_result(sample, f"{type(exc).__name__}: {exc}", chars, category=named, unread_sends=unread)
    # A cut cell's last send has no bill, so the sum of those before it is no cost of the cell.
    spent = None if exc.unread_sends is None else bill.row
    # A step states its own unread sends (`StepUsage.closed_unread`), and the row's count would read every step unread.
    unread = exc.unread_sends if bill.row.step_tokens else line.unread_sends(exc.unread_sends)
    if isinstance(exc, CellUnscoreableError):
        return _error_result(sample, str(exc), chars, category=exc.category, unread_sends=unread, spent=spent)
    # Never a backend 429: `BackendClient.run_query` answers each with the run's backpressure.
    outcome = exc.outcome
    category = outcome.failure or ErrorCategory.UNKNOWN
    error_msg = outcome.detail
    if outcome.status is not None:
        upstream = _upstream(outcome.detail)
        error_msg = f"HTTP {outcome.status} {category}{f' :: {upstream}' if upstream else ''}"
    elif category is ErrorCategory.CONNECTION:
        error_msg = f"{error_msg} — Backend may be down or unreachable."
    return _error_result(
        sample,
        error_msg,
        chars,
        category=category,
        refused_parameter=outcome.refused_parameter,
        unread_sends=unread,
        spent=spent,
    )
