"""A head-to-head's money (`application/head_to_head_price.py`): its arms under one budget,
their ends and their price."""

import asyncio
import sys
from typing import Any

import pytest
from fastapi import Response
from offline_world import Router
from world import World

from edges.factories import booked, sent_call, spend_book
from edges.spend_world import _DUEL_CAMPAIGN, _OPTIMIZER, _asked, _campaigns, _charges, _dispatched, _Duel, _minted
from promptpotter.application.caller import Caller
from promptpotter.application.head_to_head_price import arm_treatment, optimizer_round_price, priced_head_to_head
from promptpotter.application.initialization import mint
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.phases import STOP_REASON_INFO, StopReason
from promptpotter.domain.records.money import Hold
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.spend import Budget, CellPrice, KeySource
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.presentation.api.routers import commands as commands_api
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import HostAllowanceExhaustedError, PotterError


def _split_bench(duel: _Duel) -> None:
    campaign = {**_DUEL_CAMPAIGN, "dataset_split": {"bench": 10}}
    write_yaml(duel.definition, {"pipeline": duel.pipeline, "campaign": campaign})


# The terminal's verb: one optimizer twice, apart by a knob, each arm bound by the one budget.
@pytest.mark.usefixtures("run_bound", "offline")
def test_the_terminals_head_to_head_mints_each_arm_on_one_origin_and_the_one_budget(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], duel: _Duel
) -> None:
    stores = duel.stores
    _split_bench(duel)
    argv = ["promptpotter", "--json", "head-to-head", "duel", "--head-to-head", "duel-1"]
    argv += ["--arm", "capo=capo", "--arm", "capo-b3=capo,nodes.blocks.config.max_blocks=3"]
    monkeypatch.setattr(sys, "argv", [*argv, "--max-usd", "50", "--max-rounds", "1"])
    cli_main.main()
    answered = LaunchAnswer.model_validate_json(capsys.readouterr().out).launches
    arms = mint.standing_arms(stores, "duel-1")
    assert [launch.hop for launch in answered] == [arms[k].root_hop for k in ("capo", "capo-b3")], (
        "the terminal answered other arms than the head-to-head records"
    )
    assert duel.detached == [launch.hop for launch in answered], (
        "an arm ran in no process of its own, or in another arm's cycle"
    )
    assert len({c.root_content_hash for c in arms.values()}) == 1, (
        "two arms of one head-to-head searched from different origins"
    )
    ran = {k: cycle_config(stores, c.root_cycle).config.optimization for k, c in arms.items()}
    assert {k: (o.budget.usd, o.budget.rounds) for k, o in ran.items()} == {"capo": (50.0, 1), "capo-b3": (50.0, 1)}, (
        "an arm ran another budget than the one every arm declared"
    )
    blocks = {k: o.nodes["blocks"].config for k, o in ran.items() if "blocks" in o.nodes}
    assert blocks == {"capo-b3": {"max_blocks": 3}}, "an arm's knob reached its sibling, or never its own arm"


@pytest.mark.usefixtures("run_bound", "offline")
def test_a_head_to_head_past_the_accounts_concurrent_ceiling_mints_none_of_its_arms(duel: _Duel) -> None:
    stores = duel.stores
    _split_bench(duel)
    minted = _campaigns(stores)
    trio = _asked("duel-3", {"a": "capo", "b": "capo", "c": "capo"}, Budget(usd=50.0, rounds=1))
    with pytest.raises(PotterError, check=lambda e: e.code == "quota_exceeded"):
        _dispatched(stores, trio)
    assert _campaigns(stores) == minted, "an arm past the account's ceiling minted a campaign"
    assert not JobRegistry.attach(stores.jobs_dir).list_running(), "a refused arm kept its slot"


# A retry under the act's key, at the REST door, answers the arms its act minted.
@pytest.mark.usefixtures("run_bound", "offline")
def test_a_retry_under_the_acts_key_at_the_rest_door_answers_the_arms_it_minted(duel: _Duel) -> None:
    stores = duel.stores
    _split_bench(duel)
    minted = _campaigns(stores)
    registry = JobRegistry.attach(stores.jobs_dir)
    funded = _asked("duel-2", {"a": "capo", "b": "potter"}, Budget(usd=50.0, rounds=1))
    route = next(r for r in commands_api.commands_router.routes if r.name == "head-to-head")  # type: ignore[attr-defined]
    answers = [
        asyncio.run(
            route.endpoint(  # type: ignore[attr-defined]
                response=Response(),
                job_registry=registry,
                caller=Caller.holding(stores),
                payload=funded,
                key="duel-2-once",
            )
        )
        for _ in range(2)
    ]
    first, again = ([(launch.job_id, launch.arm) for launch in answer.launches] for answer in answers)
    assert first == again, "a retry under the act's key answered other arms"
    assert len(_campaigns(stores)) == len(minted) + 2 and len(duel.detached) == 2, (
        "a retry under the act's key minted or launched its arms again"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_hold_on_the_accounts_own_key_holds_back_what_its_host_paid_children_keep() -> None:
    charges = _charges()
    holds: tuple[tuple[str, str | None, KeySource, float], ...] = (
        ("own", None, "user", 1.0),
        ("host", "own", "host", 0.3),
    )
    for hold_id, parent, key_source, usd in holds:
        booked(
            charges,
            Hold(
                hold_id=hold_id,
                on="account",
                parent=parent,
                key_source=key_source,
                bound=Budget(usd=usd),
                resource="optimizer",
                node="o",
                ledger=None,
            ),
        )
    assert money_on(charges.path).held_back(()).usd == pytest.approx(0.3), (
        "a host-paid send under an own-key hold held none of the coupon, or the own key's bound did"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_host_paid_send_in_an_own_key_cell_asks_the_reserve_its_whole_bound() -> None:
    book = spend_book(None, usd_reserve=0.4)
    booked(
        book.charges,
        Hold(
            hold_id="own-cell",
            on="account",
            parent=book.hold_id,
            key_source="user",
            bound=Budget(usd=0.9),
            resource="backend",
            node="cell",
            ledger=None,
        ),
    )
    send = SendBound(input_tokens=0, output_tokens=100, usd=0.5)
    with scoped(reservation="own-cell"), pytest.raises(HostAllowanceExhaustedError):
        book.hold(send, _OPTIMIZER, what="a send", paid_by="host", ledger=None)


# ---------------------------------------------------------------------------
# A head-to-head round is priced on its arm's own treatment, at the cells it bought
# ---------------------------------------------------------------------------


def _laddered(rung: str) -> dict[str, Any]:
    """The potter ablation arm *rung*, laid as an operator's node config lays it."""
    return {"optimization": {"nodes": {"escalation": {"config": {"escalation_ladder": rung}}}}}


# Two ladders of one optimizer billed $0.02 and $0.06 a round; a third ran no campaign.
def test_a_round_is_priced_on_its_arms_own_treatment_never_a_sibling_of_its_optimizer(
    built_stores: Stores, offline: Router
) -> None:
    ran = {usd: _minted(built_stores, offline, _laddered(r)) for r, usd in (("full", 0.02), ("l1", 0.06))}
    digests = set()
    for usd, session in ran.items():
        log = CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(session.hop)))
        log.append(sent_call(built_stores.charges, log.path, usd, round=1))
        digest = arm_treatment(built_stores, session.bound_resolution).digest
        assert digest == built_stores.campaigns.campaign(session.hop.campaign_id).treatment.digest, (
            "the price read a treatment the mint never hashed"
        )
        held = optimizer_round_price(built_stores, digest)
        assert held is not None and (held.usd, held.campaigns) == pytest.approx((usd, 1)), (
            "a ladder's round was priced off its sibling's rounds"
        )
        digests.add(digest)
    assert len(digests) == 2, "vacuous: the ladders hashed one treatment"
    bound = ran[0.02].bound_resolution
    unrun = bound.configured_as(bound.cycle.config.overlaid(Layer("campaign", _laddered("l1_l2"))))
    assert optimizer_round_price(built_stores, arm_treatment(built_stores, unrun).digest) is None, (
        "a treatment no campaign ran was priced off a near one"
    )


# A CAPO line's two rounds, then two arms on its resolution: its own treatment, and one never run.
def test_a_round_is_priced_at_the_cells_its_treatment_bought_where_one_closed(world: World) -> None:
    ran = asyncio.run(world.campaign(optimizer="capo", rounds=2, rows=28))
    closes = [r for r in world.records(ran.hop) if isinstance(r, RoundClosedRecord) and r.round]
    bought = [
        sum(not replayed for walk in walks for _, _, replayed in walk) for walks in (c.cells.values() for c in closes)
    ]
    res = ran.session.bound_resolution
    digest = arm_treatment(world.stores, res).digest
    held = optimizer_round_price(world.stores, digest)
    assert held is not None and held.cells is not None
    assert held.cells == pytest.approx(sum(bought) / 2), (
        "a round's cells were read off another count than the cells its closes bought"
    )
    plan = HeadToHeadPlan.model_validate(
        {
            "head_to_head_id": "plan",
            "dataset_name": "ds",
            "arms": {"ran": {"optimizer": "capo"}, "unrun": {"optimizer": "capo"}},
            "budgets": {"two": {"rounds": 2}},
        }
    )
    price = priced_head_to_head(
        plan.heads(),
        [(res, digest), (res, "unrun")],
        dataset_hash="bank",
        search=30,
        bench=10,
        cell=CellPrice(usd=0.001, seconds=None, cells=1),
        optimizers={digest: held, "unrun": None},
        cells_in_flight=1,
    )
    origin = min(res.cycle.config.sp_budget_origin, 30)
    assert [(arm.rounds_basis, arm.search_cells) for arm in price.arms] == [
        ("measured", origin + 2 * round(held.cells)),
        ("unmeasured", None),
    ], "an unmeasured round was priced at a bound, or a measured one off its cells"


@pytest.mark.usefixtures("run_bound", "offline")
def test_the_terminals_head_to_head_exits_on_a_crashed_arm_naming_it(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], duel: _Duel
) -> None:
    # It printed each arm's phase word, `terminal`, whatever its stop, and exited 0.
    _split_bench(duel)

    def ended_on(*stops: StopReason) -> int:
        duel.ends[:] = stops
        h2h = f"duel-{len(duel.detached)}"
        argv = ["promptpotter", "head-to-head", "duel", "--head-to-head", h2h, "--arm", "a=capo"]
        argv += ["--arm", "b=capo,nodes.blocks.config.max_blocks=3", "--max-usd", "50"]
        monkeypatch.setattr(sys, "argv", [*argv, "--max-rounds", "1"])
        try:
            cli_main.main()
        except SystemExit as exc:
            return int(exc.code or 0)
        return 0

    assert ended_on(StopReason.ROUNDS_BUDGET, StopReason.CRASHED) == 1, "a crashed arm exited 0"
    said = capsys.readouterr().out
    crashed = STOP_REASON_INFO[StopReason.CRASHED].label
    assert crashed in said, said
    # Each end line names its arm's seat, off its job's asked line: no reader maps arms by campaign.
    ended = [line for line in said.splitlines() if crashed in line]
    assert ended and all(f"arm {key} on " in ended[0] for key in "ab"), f"an arm's end named no arm key: {ended}"
    assert ended_on(StopReason.ROUNDS_BUDGET, StopReason.ROUNDS_BUDGET) == 0
