import functools
import re
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path

from promptpotter.application.config_map import check_couplings
from promptpotter.application.datasets.authored import RunnableDefinition, runnable_definition
from promptpotter.application.free_tier import FreeFence
from promptpotter.application.optimizer_contract import unfit_pipeline
from promptpotter.application.optimizer_manifest import JUDGE_SEAT, seat_place
from promptpotter.application.pipeline_resolve import Resolution, experiment_outside_run
from promptpotter.application.scoring.sample_measurement import measured_cell_price
from promptpotter.application.session import Launch, Session
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import BankPartition
from promptpotter.domain.connector import BackendUnreachableError
from promptpotter.domain.layer_fold import leaves
from promptpotter.domain.phase_acts import (
    BlocksNeverDrawn,
    CapUnderRound,
    NoRanker,
    OptimizerBelowTarget,
    OriginAlreadyRun,
    PreflightNote,
    RoundOverBank,
    Unframed,
)
from promptpotter.domain.pipeline_params import NODES_PATH, NodeCall, PipelineParams
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.search_point import braced, unfilled
from promptpotter.domain.spend import Budget, key_provider
from promptpotter.infrastructure.backend import first_answer
from promptpotter.infrastructure.llm.capabilities import call_refusals, unlisted_model
from promptpotter.infrastructure.llm.model_catalogue import CATALOGUE_FILE
from promptpotter.infrastructure.llm.pricing import cheapest_usd, misnamed_hosts, route_priced
from promptpotter.infrastructure.llm.registry import client_providers, is_gateway, providers
from promptpotter.infrastructure.store.dataset_access import resolve_dataset
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError, PayloadInvalidError, PlainAct
from promptpotter.shared.extras import MissingExtraError, missing
from promptpotter.shared.measurement_context import MeasurementRole

_PARAMS_B_RE = re.compile(r"(\d+(?:\.\d+)?)\s*b\b", re.IGNORECASE)


def _model_params_b(model_id: str) -> float | None:
    match = _PARAMS_B_RE.search(model_id.rsplit("/", 1)[-1])
    return float(match.group(1)) if match else None


def _check_optimizer_below_target(opt_model: str | None, target_models: tuple[str, ...]) -> OptimizerBelowTarget | None:
    if opt_model is None or (opt_b := _model_params_b(opt_model)) is None:
        return None
    bigger = sorted({m for m in target_models if (b := _model_params_b(m)) is not None and b > opt_b})
    return OptimizerBelowTarget(optimizer=opt_model, bigger=tuple(bigger)) if bigger else None


# A usual reply where the model may reason first (`paper/notes/ep04-findings.md` § Instrument), and where it does not: five short lines.
_REASONED_TOKENS, _PLAIN_TOKENS, _TOKEN_CHARS = 750, 150, 4


def _listed_cell_usd(session: Session, dataset: Sequence[Sample], params: PipelineParams) -> float | None:
    """What a cell should cost before any billed: each LLM node's one call, its reply of ordinary length, at the
    cheapest host its route lists; ``None`` where a node has no listed price. A web node's queries are left out."""
    home, connector, usd = session.store.root.home, session.backend_client.connector, 0.0
    query = max((len(sample.query) for sample in dataset), default=0)
    for node in (node for node in session.bound_resolution.chain.running_nodes if node.is_llm):
        cfg = params.nodes.get(node.name) or NodeCall()
        usual = _PLAIN_TOKENS if cfg.reasoning_effort == "none" else _REASONED_TOKENS
        sent, reply = (len(str(cfg.laid_keys())) + query) // _TOKEN_CHARS, min(cfg.max_tokens or usual, usual)
        if (price := cheapest_usd(home, *connector.priced_as(cfg, home), cfg.route_order or (), sent, reply)) is None:
            return None
        usd += price
    return usd or None


def check_cap_funds_round(
    res: Resolution, budget: Budget, search: int, price: float | None, *, billed: bool
) -> CapUnderRound | None:
    """Whether *budget*'s cap, a run's own (`Session.run_budget`) else *res*'s, funds not even the round's arm walks, a
    cell at *price*, *billed* where the archive says one did. Asked only of a run that opens a round."""
    if (cap := budget.usd) is None or price is None:
        return None
    name, cells = res.optimizer.name, res.optimizer.round_walk_cells_ceiling(search)
    if (need := cells * price) <= cap:
        return None
    return CapUnderRound(optimizer=name, cap=cap, need=need, cells=cells, search=search, price=price, billed=billed)


def _check_labels_have_ranker(schema: PipelineSchema, bank: Bank, connector: Connector | None) -> NoRanker | None:
    """After the samples, never before: the invariant is about the schema AND the bank together."""
    unasked = not schema.running_nodes or not bank.samples or schema.emits_ranking or bank.verifier_graded
    return None if unasked or (connector is not None and connector.answer_key) else NoRanker()


def check_blocks_drawn(session: Launch) -> BlocksNeverDrawn | None:
    """The blocks no prompt node takes (`node_context.py::pool_blocks`), whatever a round draws."""
    pool, nodes = session.bound_resolution.cycle.blocks, session.bound_resolution.chain.prompt_nodes()
    closed, unknown = list[str](), list[str]()
    for block in pool:
        takers = [node.prompt_info for node in nodes if block.field in node.open_prompt_fields]
        names = [unfilled(block.text, session.bank.names_on(info.template_variables)) for info in takers if info]
        if not names:
            closed.append(block.field)
        elif all(names):
            unknown.append(braced(names[0]))
    never = BlocksNeverDrawn(pool=len(pool), closed=tuple(closed), unfilled=tuple(unknown))
    return never if closed or unknown else None


def refuse_search_split_below_round(res: Resolution, partition: BankPartition) -> None:
    """Asked before a mint: the sampler raises on such a pool at round 1, after the origin is paid, or no round opens
    where what a run before read (`BankPartition.showing`) leaves under one race. A run of no round draws none."""
    search, shown, optimizer = len(partition.search), len(partition.shown), res.optimizer
    if shown and res.cycle.config.optimization.budget.rounds == 0:
        return
    if optimizer.round_walk_cells_ceiling(search) <= 0 or (
        shown and search < optimizer.round_cells(len(partition.training))
    ):
        said = f" beside {shown} its writer, or the run it starts from, has read" if shown else ""
        raise OperatorInputError(
            f"the search split holds {search} rows{said}, which optimizer {optimizer.name!r} cannot draw one round's "
            "panel from. Grow the dataset, hold fewer rows out in `dataset_split`, or narrow the round in "
            "`optimization.nodes`.",
            code="search_split_below_round",
        )


def refuse_pass_too_large(session: Launch, partition: BankPartition) -> None:
    """Every walk a run takes past its knob-bounded origin: a round's panel on the search split,
    per walk it runs, and the bench pass over the whole bench. Above what one pass scores, the walk
    could only refuse after the origin is paid (`turns.py::run_walks` asserts it)."""
    search, optimizer = len(partition.search), session.optimizer
    most, benched = session.max_pass_rows(MeasurementRole.PANEL), session.max_pass_rows(MeasurementRole.BENCH)
    asked = {
        f"a round's {pipeline} walk": (optimizer.round_panel(search, pipeline).cells, most)
        for pipeline in optimizer.plan.round_walks
    } | {"the bench pass": (len(partition.bench), benched)}
    if over := [f"{walk} asks {rows} rows of at most {cap}" for walk, (rows, cap) in asked.items() if rows > cap]:
        raise OperatorInputError(
            f"A pass is too large: {'; '.join(over)}. Cut the set "
            "where it is defined: the dataset's split or the round's sample size.",
            code="pass_too_large",
        )


def run_preflight_checks(
    session: Session, dataset: Sequence[Sample], origin_params: PipelineParams, *, origin_campaigns: Sequence[str]
) -> tuple[PreflightNote, ...]:
    res, budget = session.bound_resolution, session.run_budget()
    billed = measured_cell_price(session)
    price = _listed_cell_usd(session, dataset, origin_params) if billed is None else billed.usd
    selected, config = res.optimizer, res.cycle.config
    target_models = tuple(v.model for v in session.pipeline_params.nodes.values() if v.model)
    # Only the PER-ROUND draw: an origin budget above the bank is fine (`sample_dataset` slices).
    bank, asked = len(dataset), selected.round_cells_asked(len(dataset))
    of_a_round = [
        RoundOverBank(asked=asked, bank=bank) if 0 < bank < asked else None,
        check_cap_funds_round(res, budget, len(dataset), price, billed=billed is not None),
    ]
    found = [
        *(of_a_round if budget.rounds != 0 else ()),
        _check_optimizer_below_target(selected.model(), target_models),
        Unframed(chosen=off) if (off := config.task_framing == "off") or not session.framing else None,
        OriginAlreadyRun(campaigns=tuple(origin_campaigns)) if origin_campaigns else None,
        _check_labels_have_ranker(res.chain, session.bank, session.backend_client.connector),
        check_blocks_drawn(session),
        *check_couplings(selected, config),
    ]
    return tuple(note for note in found if note is not None)


def refuse_unfit_pipeline(res: Resolution) -> None:
    """A member that cannot write the chain's prompt nodes would raise inside round 1, after the origin is paid."""
    if (unfit := unfit_pipeline(res.optimizer, res.chain, res.connector.name)) is not None:
        raise OperatorInputError(unfit, code="optimizer_unfit_pipeline")


def refuse_off_contract(pipeline_params: PipelineParams, schema: PipelineSchema) -> None:
    """A key a node's door does not read (`PipelineNode.wire_keys`) is a 400 on every cell."""
    refused = [
        f"node '{node}' sends '{key}'"
        for node, laid in pipeline_params.laid_nodes.items()
        if (declared := schema.get_node(node)) is not None
        for key in laid
        if not declared.reads(key)
    ]
    if refused:
        said = "a node is configured with a key its backend does not read, so every cell would be refused (wire_key_unknown):"
        raise OperatorInputError("\n  - ".join([said, *refused]), code="wire_key_unknown")


def call_refusal(home: Path, calls: Iterable[tuple[str, NodeCall]]) -> OperatorInputError | None:
    """What the models of *calls*, each by its seat, do not take of them (`capabilities.py::call_refusals`)."""
    refused = [f"{seat}: {r.why}" for seat, call in calls for r in call_refusals(home, call)]
    return OperatorInputError("; ".join(refused), code="pipeline_config_invalid") if refused else None


def _unsendable_refusal(res: Resolution, seats: Iterable[tuple[str, NodeCall]]) -> PayloadInvalidError | None:
    """THE question whether a call can go out at all: a model of a priced cell or of *seats*, the bench's own calls,
    on no provider, on one its sender does not know, or on a host of one that is no gateway."""
    backend, ours = res.connector, client_providers()
    takes = ours | backend.harness_providers if backend.holds_own_sends else providers()
    cells = res.params.nodes.items() if backend.cells_priced else ()
    asked = [(at, backend.priced_as(call, res.root.home), call, takes) for at, call in cells]
    asked += [(at, (call.model, call.provider), call, ours) for at, call in seats]
    refused: dict[str, list[str]] = {}
    for at, (model, provider), call, sent_on in asked:
        if model and provider not in sent_on:
            named = f"no call goes out on provider {provider!r}" if provider else "no provider is named"
            refused.setdefault(f"{named} for {model}, name one of {', '.join(sorted(sent_on))}", []).append(at)
        elif call.route_order and not is_gateway(provider):
            refused.setdefault(f"`route_order` names a host of {provider!r}, which is no gateway", []).append(at)
    said = "; ".join(f"{', '.join(places)}: {why}" for why, places in refused.items())
    return OperatorInputError(f"{said}.", code="unknown_provider") if refused else None


def unpriced_refusal(res: Resolution, budget: Budget) -> PayloadInvalidError | None:
    """Every route of the run's roster (`Resolution.routes`) that no rate prices, under a dollar ceiling of its *budget*
    only. An unreachable price list refuses nothing here."""
    unpriced = [
        f"{model} ({provider}{', on ' + ' or '.join(hosts) if hosts else ''})"
        for model, provider, hosts in (() if budget.usd is None else res.routes)
        if route_priced(res.root.home, model, provider, hosts=hosts) is False
    ]
    said = (
        f"no rate prices {', '.join(unpriced)}, so a dollar ceiling cannot bound what it sends. Pick a model the rate "
    )
    said += "table prices, or drop the dollar cap and bound the start in tokens (its `budget: {usd: unbounded, tokens: N}`)."
    return OperatorInputError(said, code="model_unpriced") if unpriced else None


def _unlisted_refusal(res: Resolution) -> PayloadInvalidError | None:
    """A model id of the run's roster (`Resolution.routes`) that neither the catalogue nor the gateway's
    fetched list holds, so every send on it fails: named with the nearest listed id."""
    unlisted = [
        f"{model} ({provider})" + (f": did you mean {near}?" if near else "")
        for model, provider in dict.fromkeys((model, provider) for model, provider, _ in res.routes)
        if (near := unlisted_model(res.root.home, model, provider)) is not None
    ]
    said = (
        f"no model list holds {'; '.join(unlisted)}, so every send on it fails. Pick a listed model, or declare it in "
    )
    return OperatorInputError(f"{said}the host's {CATALOGUE_FILE}.", code="model_unlisted") if unlisted else None


def _misnamed_host_refusal(res: Resolution) -> PayloadInvalidError | None:
    misnamed = {
        f"{model} pins {host!r}, where its list says {listed}": None
        for model, provider, hosts in res.routes
        if hosts
        for host, listed in misnamed_hosts(res.root.home, model, provider, hosts).items()
    }
    said = f"{'; '.join(misnamed)}. Write `route_order` in the listed spelling."
    return OperatorInputError(said, code="host_unlisted") if misnamed else None


def misplaced_key_refusal(res: Resolution) -> PayloadInvalidError | None:
    """A key the config lays where it would pay nothing (`CampaignConfig.keys`), said before it is thought to."""
    for place, key in res.cycle.config.keys.items():
        if key and key_provider(key) not in providers():
            said = (
                f"The campaign's `keys`: {key!r} at {place!r} names no key. Write `provider` or `provider/name`, the "
            )
            said += f"provider one of {', '.join(sorted(providers()))}."
            return OperatorInputError(said, code="campaign_config_invalid")
        on = {provider for at, provider in res.paid_places if place in (at, at.partition("/")[0])}
        if ({place} if place in providers() else on).isdisjoint((key_provider(key), "")):
            sends = f"sends on {', '.join(sorted(on))}" if on else "sends nothing on a key of yours"
            said = f"The campaign's `keys`: {key!r} would pay nothing at {place!r}, which {sends}."
            return OperatorInputError(said, code="campaign_config_invalid")
    return None


def route_refusal(res: Resolution) -> PayloadInvalidError | None:
    """What a run's calls refuse, whatever its budget: a provider nothing sends on, a key its model does not take, a
    model no list holds, a host spelled another way than its list's. The mint raises it, and a check-in's draft serves
    it (`draft_build.py::draft_wire`), before a price is asked."""
    calls = res.optimizer.model_calls(res.cycle.config.evaluator)
    seats = [*res.optimizer.declared_node_configs(), *(call for call in calls if call[0] == JUDGE_SEAT)]
    return (
        _unsendable_refusal(res, seats)
        or call_refusal(res.root.home, [*res.params.nodes.items(), *seats])
        or misplaced_key_refusal(res)
        or _unlisted_refusal(res)
        or _misnamed_host_refusal(res)
    )


def _off_tier(res: Resolution, fence: FreeFence) -> Iterator[tuple[str, str, Iterable[object]]]:
    """Each value of *res* the tier does not take, the path that sets it and what it takes there: each knob of the tier's
    own, and what the run could send on the coupon, launched or searched."""
    config, selected, space = res.cycle.config, res.optimizer, res.chain
    held = leaves("", config.model_dump(mode="json"))
    for at, takes in leaves("", fence.tier.campaign).items():
        path, value = tuple(at.split(".")), held.get(at)
        if value != takes and (path[:2] != NODES_PATH or path[2] in selected.manifest.nodes):
            yield f"{path[-1]} {value}", f"config.{at}", [takes]
    for step in res.params.steps or () if fence.task else ():
        if step not in fence.tier.task_nodes:
            yield f"the node {step}", "pipeline.nodes", fence.tier.task_nodes
    for name, cfg in res.params.nodes.items() if fence.task else ():
        if not cfg.model:
            continue
        declared = space.get_node(name)
        searched = frozenset[str]() if declared is None else declared.param_keys
        sends = [("pipeline_overlay", cfg.model, [cfg.reasoning_effort or "default"])]
        if declared is not None and searched & {"model", "reasoning_effort"}:
            models = space.model_options(declared) if "model" in searched else []
            for m in dict.fromkeys([*models, *([cfg.model] if cfg.model in fence.task_models else [])]):
                axis = space.param_options(declared, "reasoning_effort", model=m) or ["any"]
                sends.append(("optimizer_narrowing", m, axis if "reasoning_effort" in searched else []))
        for block, m, efforts in sends:
            if (levels := fence.task_models.get(m)) is None:
                yield f"the task model {m}", f"config.{block}.{name}.model", fence.task_models
                continue
            for effort in efforts:
                if effort not in levels:
                    yield f"reasoning_effort {effort} on {m}", f"config.{block}.{name}.reasoning_effort", levels
    # A judge runs on the box's models under the optimizer's bar: one table, one rule.
    for seat, called in selected.model_calls(config.evaluator):
        if not fence.draws(seat_place(seat), called.answered_by()[0]):
            continue
        role, own, model = "optimizer", f"config.optimization.nodes.{seat}.config", called.answered_by()[1]
        targeted = "model" in selected.called.get(seat, ()) and "model" not in selected.overlay.get(seat, {})
        model_at = "config.optimization.call_target.model" if targeted else f"{own}.model"
        level_at = f"{own}.reasoning_effort"
        if seat == JUDGE_SEAT:
            role, model_at, level_at = seat, "config.evaluator", "config.evaluator"
        if (levels := fence.optimizer_models.get(model)) is None:
            yield f"the {role} model {model}", model_at, fence.optimizer_models
        elif (level := called.reasoning_effort or "default") not in levels:
            yield f"reasoning_effort {level} on the {role} model {model}", level_at, levels


def refuse_off_tier(res: Resolution, stood: Resolution | None, stores: Stores) -> None:
    """THE free tier's question, at each press that carries a value: what *res* runs that the tier does not take, less
    what *stood*, the same start with nothing typed, runs already. So what a campaign was minted with stands, under
    `free_tier.py::tier_ceiling`."""
    if (fence := res.fence(stores)) is None:
        return
    runs = set() if stood is None else {(what, at) for what, at, _ in _off_tier(stood, fence)}
    said = dict.fromkeys(
        f"{what[:1].upper()}{what[1:]} is not part of the free tier yet: `{at}` takes "
        f"{', '.join(map(str, takes)) or 'nothing'}."
        for what, at, takes in _off_tier(res, fence)
        if (what, at) not in runs
    )
    if said:
        raise OperatorInputError(
            f"{' '.join(said)} Ask for it in an issue or a LinkedIn message.",
            code="not_on_free_tier",
            next_acts=(PlainAct(reads=f"{settings.BRAND_DOCS_URL}/issues"), PlainAct(reads=fence.tier.ask.linkedin)),
        )


async def probe_backend(
    connector: Connector, endpoint: str | None
) -> BackendUnreachableError | MissingExtraError | None:
    if connector.extra is not None and (absent := missing(connector.extra)):
        return MissingExtraError(connector.extra, absent)
    if (down := await connector.unreachable(endpoint)) is not None:
        return BackendUnreachableError(connector.name, connector.base_url(endpoint), down)
    return None


async def refuse_unreachable(
    stores: Stores, dataset: RunnableDefinition | None, connector: Connector, endpoint: str | None
) -> None:
    """THE launch probe, asked at every door before anything mints, a seat's waiting an outage out
    (`backend.py::first_answer`): the backend *dataset* runs on, then each backend a
    dataset its connector's own declaration nests runs on (an L4 panel's seats), each once. A check-in's draft holds no
    definition yet: its connector serves uploads and owns no panel."""
    nested = _nested_definitions(stores, dataset, connector)
    pairs = [(connector, endpoint), *((d.owner, d.endpoint) for d in nested)]
    for backend, at in {(c.name, at): (c, at) for c, at in pairs}.values():
        await first_answer(backend, at, functools.partial(_refuse_down, backend, at))


async def _refuse_down(connector: Connector, endpoint: str | None) -> None:
    if (down := await probe_backend(connector, endpoint)) is not None:
        raise down


def _nested_definitions(
    stores: Stores, dataset: RunnableDefinition | None, connector: Connector
) -> list[RunnableDefinition]:
    """Only a panel the connector declares in-process nests a dataset (`nested_datasets`); a
    served backend's declaration is read past its probe."""
    if dataset is None or not connector.owns_panel or connector.pipeline_declaration is None:
        return []
    declared = parse_pipeline_response(connector.pipeline_declaration(stores, experiment_outside_run(stores, dataset)))
    return [
        runnable_definition(resolve_dataset(stores.dataset_roots, nested))
        for node in declared.declared_nodes
        for nested in node.nested_datasets
    ]
