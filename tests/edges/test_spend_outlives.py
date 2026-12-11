"""Spend outlives what spent it (`infrastructure/llm/spend_book.py`, `store/stores.py`): a deleted
cycle's bills stand."""

import asyncio
import dataclasses
import json
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import pytest
from factories import ledger_records
from offline_world import Router
from world import Shared, World, mint_now, minted_plans

from edges.factories import booked, declaration_of, laid_ledger, minted_inner_tree, spend_book
from edges.spend_world import (
    _at,
    _billed,
    _billing_on,
    _budgeted,
    _line,
    _minted,
    _opened,
    _pay,
    _room,
    _sent_on,
    _token_bills,
)
from promptpotter.application.account_activity import account_activity
from promptpotter.application.bench.line import cycle_bench
from promptpotter.application.commands import launching
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.datasets.authored import effective_config
from promptpotter.application.datasets.draft_campaign import new_draft
from promptpotter.application.initialization import mint
from promptpotter.application.jobs.launcher.admission import paid_pass
from promptpotter.application.jobs.reaper import reclaim_orphan_inner_trees
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.reset import apply_reset, plan_reset
from promptpotter.application.pipeline_resolve import resolved
from promptpotter.application.session import Launch
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import PassRefusal
from promptpotter.domain.campaign import CampaignCycle, Optimize, RunDeclaration
from promptpotter.domain.checkin_draft import DatasetBasis
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import DiscardDraftPayload, EditDraftCampaignPayload, StartCheckinPayload
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.records.money import Hold, TokenUsageRecord
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.records.workspace import TombstoneRecord
from promptpotter.domain.spend import Budget, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import telemetry
from promptpotter.infrastructure.llm.spend_book import Billed, CallLabel, SendBound, admitted, spend_counts
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store import campaign_store as campaign_store_module
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend, workspace_bank
from promptpotter.infrastructure.store.account_trail import bank_before_removal
from promptpotter.infrastructure.store.io import read_lines, rmtree_robust, write_jsonl
from promptpotter.infrastructure.store.layout import CampaignLayout, CycleLayout, dataset_id_prefix, draft_dirs
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projection, money_on, read_line
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import (
    ConflictError,
    FileUnreadableError,
    NotFoundError,
    OperatorInputError,
    PayloadInvalidError,
)
from promptpotter.shared.measurement_context import MeasurementRole

INNER_OWNER_CAMPAIGN = "testds__20260101-000000"


def _spent(stores: Stores, hop: CycleHop, cost_usd: float) -> Path:
    """*hop*'s ledger, one send of *cost_usd* on the box's key billed on it."""
    cycle_dir = stores.campaigns.cycle_dir(hop)
    _pay(CycleEventLog.open(CycleDir(cycle_dir)), cost_usd, input_tokens=2_000, output_tokens=800)
    return CycleLayout(cycle_dir).ledger


class _SpentCampaign(NamedTuple):
    root: CycleHop
    stub: CycleHop
    retried: CycleHop
    stub_ledger: Path
    retried_ledger: Path
    account_usd: Callable[[], float]
    cleanup: Callable[[CycleHop], bool]
    ceiling_counts_now: Callable[[], tuple[float, int]]
    tombstones: Callable[[], list[TombstoneRecord]]


@pytest.fixture
def spent_campaign(built_stores: Stores, world: World, ran_24: Shared) -> _SpentCampaign:
    """A campaign the world ran and two forks off it, each then spent on the box's key, and
    readers of that spend."""
    stores = built_stores
    root, stub, retried = _line(world, 2, ran_24)
    _spent(stores, root, 0.07)
    stub_ledger, retried_ledger = _spent(stores, stub, 0.11), _spent(stores, retried, 0.05)

    def account_usd() -> float:
        return account_bill(stores.charges).host.used_usd

    def cleanup(hop: CycleHop) -> bool:
        return stores.campaigns.cleanup_stub_fork_if_empty(hop)[0]

    def tombstones() -> list[TombstoneRecord]:
        workspace = CycleEventLog(CycleEventLog.workspace_path(stores.campaigns.workspace))
        return [r for r in ledger_records(workspace) if isinstance(r, TombstoneRecord)]

    def ceiling_counts_now() -> tuple[float, int]:
        counted = stores.campaigns.metered_spend(root.campaign_id, "bill")
        return counted.usd_amount, counted.token_amount

    return _SpentCampaign(
        root, stub, retried, stub_ledger, retried_ledger, account_usd, cleanup, ceiling_counts_now, tombstones
    )


@pytest.mark.usefixtures("account_bound")
def test_the_account_and_the_campaigns_ceiling_read_what_its_run_billed(ran_24: Shared) -> None:
    hop = ran_24.made
    with ran_24.reading() as stores:
        billed = [
            r
            for r in ledger_records(stores.campaigns.layout(hop).ledger)
            if isinstance(r, TokenUsageRecord) and r.sent is not None
        ]
        ceiling = stores.campaigns.metered_spend(hop.campaign_id, "bill")
        used = account_bill(stores.charges).host.used_usd
    assert billed, "vacuous: the run billed no send"
    assert ceiling.token_amount == sum(r.input_tokens + r.output_tokens for r in billed), (
        "the campaign's ceiling read other tokens than its ledger billed"
    )
    assert used == pytest.approx(ceiling.usd_amount), "the account read another sum than the campaign's ceiling"


@pytest.mark.usefixtures("account_bound")
def test_a_runs_ledger_carries_no_bill_and_names_each_sends_on_the_account(ran_24: Shared) -> None:
    with ran_24.reading() as stores:
        ledger = stores.campaigns.layout(ran_24.made).ledger
        rows = [json.loads(line) for line in read_lines(ledger)]
        money = [row["money"] for row in rows if row["record_type"] == "token_usage"]
        assert money and not [m for m in money if m.get("record_type") == "bill"], (
            "a run's ledger carries a copy of a bill the account's book files, or no send"
        )
        parts = money_on(stores.charges.path).parts
    named = [(m["hold_id"], m["part"]) for m in money if m.get("record_type") == "sent"]
    assert named and all(part in parts for part in named), (
        "a run's ledger names a part of a bill the account's book never filed"
    )


# The line's stop counts what its open hold counted and voids what its run was asked; then the hold closes.
@pytest.mark.usefixtures("account_bound")
def test_a_lines_end_releases_its_jobs_hold_once_and_its_stop_counts_what_the_run_spent(ran_24: Shared) -> None:
    hop = ran_24.made
    with ran_24.reading() as stores:
        (stopped,) = [
            r
            for r in ledger_records(stores.campaigns.layout(hop).ledger)
            if isinstance(r, RunPhaseRecord) and r.stop_reading(None) is not None
        ]
        stop, holder = stopped.spend, stores.campaigns.claimer(hop)
        assert stop is not None and holder is not None, "vacuous: the run stopped on no holder"
        released = [
            row
            for row in map(json.loads, read_lines(stores.charges.path))
            if row["record_type"] == "release" and row["hold_id"] == holder
        ]
        counted, _ = spend_counts(stores.campaigns, stores.charges, hop, stop.meter)
    assert stop.cycle.billed.token_amount > 0, "vacuous: the run billed nothing"
    assert len(released) == 1, "a job's hold was released twice, or never"
    assert stopped.timestamp <= released[0]["timestamp"], "its hold closed before its stop voided what was asked"
    assert stop.cycle == counted, "the released hold counted other spend than the stop read"


@pytest.mark.usefixtures("account_bound")
def test_an_admission_whose_hold_cannot_be_written_frees_its_room_and_charges_nothing(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, account_usd, cleanup, _, _ = spent_campaign
    before = account_usd()

    def unwritable_line(*_: object, **__: object) -> None:
        raise OSError("the account's disk is full")

    bill, book = account_bill(stores.charges), spend_book(1.0)
    room = _room(book)
    with (
        scoped(ledger=CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(root_hop)))),
        monkeypatch.context() as patched,
        scoped(book=book),
        pytest.raises(OSError),
    ):
        patched.setattr(ChargeBook, "file", unwritable_line)
        with admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ):
            pass
    assert account_bill(stores.charges) == bill, "a send never made left its hold on the bill"
    assert _room(book) == room, "a send never made kept its room held"
    assert not cleanup(root_hop) and account_usd() == pytest.approx(before), (
        "a cycle the delete REFUSES must not be banked: it keeps its rows, the same money twice"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_ledger_refusing_a_sends_first_part_keeps_its_later_parts_on_the_account(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, account_usd, _, _, _ = spent_campaign
    before = account_usd()

    def unappendable(*_: object, **__: object) -> None:
        raise OSError("the ledger's disk is full")

    with (
        scoped(ledger=CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(root_hop)))),
        monkeypatch.context() as patched,
        scoped(book=spend_book(1.0)),
        pytest.raises(OSError),
    ):
        patched.setattr("promptpotter.infrastructure.ledger.CycleEventLog.append", unappendable)
        with admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts:
            parts.close(
                _billed(Billed(TokenAccount(input=10, output=5), 0.02), Billed(TokenAccount(input=10, output=5), 0.03))
            )
    before += 0.05
    assert account_usd() == pytest.approx(before), (
        "a ledger that refused a send's first part left its later parts off the account"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_sends_parts_are_each_read_at_the_bill_its_ledger_line_names(tmp_path: Path) -> None:
    ledger = CycleEventLog(tmp_path / "parts.jsonl")
    with (
        _billing_on(ledger, spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
    ):
        parts.close(
            _billed(Billed(TokenAccount(input=10, output=5), 0.02), Billed(TokenAccount(input=30, output=5), 0.03))
        )
    rows = [json.loads(line) for line in read_lines(ledger.path)]
    named = [row["money"]["part"] for row in rows if row["record_type"] == "token_usage"]
    assert named == [0, 1], "a part's ledger line named no part of its call's bill"
    assert [(r.input_tokens, r.price.usd) for r in _token_bills(ledger)] == [(10, 0.02), (30, 0.03)], (
        "a part was read at another part's bill"
    )


@pytest.mark.usefixtures("account_bound")
def test_deleting_a_spent_stub_fork_keeps_its_money_on_the_account_and_the_ceiling(
    spent_campaign: _SpentCampaign,
) -> None:
    _, stub, _, stub_ledger, _, account_usd, cleanup, ceiling_counts_now, _ = spent_campaign
    before, ceiling_counts = account_usd(), ceiling_counts_now()
    assert cleanup(stub) and not stub_ledger.exists(), "a spent stub fork survived its delete"
    assert account_usd() == pytest.approx(before), "deleting a spent stub fork un-spent it"
    assert ceiling_counts_now() == pytest.approx(ceiling_counts), (
        "deleting a spent stub fork handed its money back to the campaign's ceiling"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_crash_retried_between_bank_and_delete_counts_the_fork_once(
    built_stores: Stores, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    _, _, retried_hop, _, retried_ledger, account_usd, cleanup, ceiling_counts_now, _ = spent_campaign
    before, ceiling_counts = account_usd(), ceiling_counts_now()
    for _crashed_attempt in range(2):
        bank_before_removal(
            workspace=stores.campaigns.workspace,
            ledgers={retried_hop: stores.campaigns.ledger(retried_hop)},
            subject=stores.campaigns.subject(retried_hop),
        )
    assert cleanup(retried_hop) and not retried_ledger.exists(), "a banked fork survived its delete"
    assert account_usd() == pytest.approx(before), (
        "banking precedes the delete: a retry after a crash in between must find the tombstone"
    )
    assert ceiling_counts_now() == pytest.approx(ceiling_counts), (
        "a crash retried between bank and delete counted the cycle's metered spend twice, or none"
    )


def _tear_delete(stores: Stores, monkeypatch: pytest.MonkeyPatch, root_hop: CycleHop) -> tuple[Path, Path]:
    """Delete the campaign, killed while removing its tree: (its dir, the inner tree it owned)."""
    camp = root_hop.campaign_id
    camp_dir = stores.campaigns.campaign_root_dir(camp)
    owned_tree = minted_inner_tree(stores, camp, root_hop.cycle_id).projects_root
    with monkeypatch.context() as patched:

        def torn(path: Path) -> None:
            if path == camp_dir:
                raise OSError(f"killed while removing {path}")
            rmtree_robust(path)

        patched.setattr(campaign_store_module, "rmtree_robust", torn)
        with pytest.raises(OSError):
            stores.campaigns.delete_campaign(camp, keep_results=False)
    return camp_dir, owned_tree


# The pass and the manifest-less delete meet the campaign the torn delete left.
@pytest.mark.usefixtures("account_bound")
def test_a_delete_torn_at_its_tree_commits_at_its_tombstone(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, _, _, ceiling_counts_now, _ = spent_campaign
    camp = root_hop.campaign_id
    ceiling_counts = ceiling_counts_now()
    spent_before = campaign_spend(stores.base_dir, stores.charges, camp)
    camp_dir, owned_tree = _tear_delete(stores, monkeypatch, root_hop)
    assert camp_dir.is_dir() and not owned_tree.exists(), (
        "a delete torn at its tree stranded the campaign's inner tree, which no retry reaches"
    )
    assert campaign_spend(stores.base_dir, stores.charges, camp) == spent_before, (
        "a torn delete's rows counted beside its tombstone: the campaign's spend read twice"
    )
    torn_read = stores.campaigns.load_campaign(camp)
    assert torn_read is not None and torn_read.lifecycle_status == "deleted", (
        "a torn delete's detail read the manifest's own status past its tombstone"
    )
    assert ceiling_counts_now() == pytest.approx(ceiling_counts), (
        "a torn delete's rows metered beside its tombstone: the ceiling refuses at half its room"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_campaign_a_delete_tore_admits_no_pass_and_serves_its_bench_as_not_active(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop = spent_campaign.root
    _tear_delete(stores, monkeypatch, root_hop)

    # The slot door refuses a run or a pass on it: nothing it would spend past its tombstone
    # reaches a sum, and no job of it holds a slot.
    async def bench_pass() -> None:
        async with paid_pass(
            stores=stores, pass_kind=MeasurementRole.BENCH, at=_at(stores, root_hop), declared=Budget(usd=1.0), sends=()
        ):
            raise AssertionError("a pass on a deleted campaign was admitted")

    with pytest.raises(ConflictError) as retired:
        asyncio.run(bench_pass())
    assert retired.value.code == "campaign_not_active", "a deleted campaign admitted a pass"
    assert not JobRegistry.attach(stores.jobs_dir).list_running(), "a refused pass left its job holding a slot"
    graded_under = _budgeted(Budget()).model_copy(
        update={"scoring": {"per_sample": "label_match(predicted, ground_truth)"}}
    )
    torn_read = stores.campaigns.load_campaign(root_hop.campaign_id)
    assert torn_read is not None
    served = cycle_bench(
        stores,
        CampaignCycle(torn_read, root_hop.cycle_id),
        dataclasses.replace(
            resolved(stores, CampaignCycle(torn_read, root_hop.cycle_id)).configured_as(graded_under),
            verifier_graded=False,
        ),
    ).status
    assert (served.can_run, served.refusal) == (False, PassRefusal.NOT_ACTIVE), (
        "the served bench offers a grade the pass's admission refuses"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_campaign_whose_manifest_a_torn_delete_left_gone_still_deletes_and_banks(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root_hop, _, _, _, _, account_usd, _, _, _ = spent_campaign
    before = account_usd()
    camp_dir, _ = _tear_delete(stores, monkeypatch, root_hop)
    # A campaign whose manifest is gone still deletes, and banks: nothing reads its rows as one.
    CampaignLayout(camp_dir).manifest.unlink()
    assert stores.campaigns.delete_campaign(root_hop.campaign_id, keep_results=True)
    assert not camp_dir.exists(), "a manifest-less campaign kept rows nothing marks deleted"
    assert account_usd() == pytest.approx(before), (
        "banked by the destroyer itself, under BOTH `keep_results` arms, so no caller can skip it"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_reclaimed_orphan_inner_tree_banks_its_inner_cycles_spend_once(
    built_stores: Stores, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    tombstones = spent_campaign.tombstones
    # An inner tree is a SIBLING of the tenant tree, so no account-wide walk reaches it.
    orphan = minted_inner_tree(stores, INNER_OWNER_CAMPAIGN, "orphaned-outer-cycle")
    inner_dir, inner_hop = (
        orphan.projects_root,
        CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0"),
    )
    inner_ledger = CycleEventLog.open(CycleDir(orphan.campaigns.cycle_dir(inner_hop)))
    # Two calls the inner cycle filed: the account's book keeps their bills, which no delete reaches.
    for input_tokens, cost_usd in ((400, 0.10), (600, 0.15)):
        sent = {"input_tokens": input_tokens, "output_tokens": 100, "duration_s": 1.0}
        _sent_on(stores, inner_ledger, cost_usd, kind="backend", node="llm_only", **sent)
    banked_before, billed = len(tombstones()), spent_campaign.account_usd()
    reclaim_orphan_inner_trees(stores.root)
    assert not inner_dir.exists(), "a reclaimed inner tree survived"
    assert len(tombstones()) == banked_before + 1, "a reclaimed inner cycle was banked twice, or not at all"
    assert spent_campaign.account_usd() == pytest.approx(billed), "a reclaimed inner cycle's bills left the account's"


@pytest.mark.usefixtures("account_bound")
def test_a_drafts_sends_are_charged_and_a_starts_claim_holds_off_a_discard(
    built_stores: Stores, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    account_usd = spent_campaign.account_usd

    def spent_draft(draft_id: str, cost_usd: float) -> Path:
        draft_dir = stores.drafts.draft_dir(draft_id)
        _pay(CycleEventLog.open(CycleDir(draft_dir)), cost_usd, input_tokens=300, output_tokens=100)
        return draft_dir

    draft = new_draft(slug="drafted", basis=DatasetBasis(dataset="drafted"), n_samples=1, sample_preview=[], headers=[])
    stores.drafts.write_draft(draft)
    undrafted = account_usd()
    draft_dir = spent_draft(draft.draft_id, 0.04)
    with_draft = account_usd()
    assert with_draft == pytest.approx(undrafted + 0.04), "a draft's check-in calls went unbilled"

    def command(payload: DiscardDraftPayload | StartCheckinPayload | EditDraftCampaignPayload) -> object:
        return asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.HOST)))

    # An edit racing a Start's mint is refused while the claim holds, and finds nothing once the
    # draft closed: it never lands inside the mint nor writes the closed draft's dir back.
    edit = EditDraftCampaignPayload(draft_id=draft.draft_id, patch=EditDraftPatch(raw_task_description="raced"))
    held_ledger, held_draft = stores.drafts.ledger(draft.draft_id), draft_dir / "draft.json"
    ledger_before, draft_before = held_ledger.read_bytes(), held_draft.read_bytes()
    claim = stores.drafts.claim(draft.draft_id)
    for refused in (DiscardDraftPayload(draft_id=draft.draft_id), StartCheckinPayload(draft_id=draft.draft_id), edit):
        with pytest.raises(ConflictError):
            command(refused)
    assert draft_dir.is_dir(), "a discard refused under a Start's claim still took the draft"
    assert held_ledger.read_bytes() == ledger_before, "an edit under a Start's claim was recorded"
    assert held_draft.read_bytes() == draft_before, "an edit landed on a draft a Start holds"
    claim.release()
    command(DiscardDraftPayload(draft_id=draft.draft_id))
    assert not draft_dir.exists(), "a discard left the draft's dir, or wrote it back"
    with pytest.raises(NotFoundError):
        command(edit)
    assert not draft_dir.exists(), "an edit on a closed draft wrote its dir back"
    assert account_usd() == pytest.approx(with_draft), "discarding a spent draft un-spent it"
    with pytest.raises(NotFoundError):
        command(StartCheckinPayload(draft_id=draft.draft_id))
    with pytest.raises(NotFoundError):
        stores.drafts.claim(draft.draft_id)
    assert not draft_dir.exists(), "a Start on a discarded draft wrote its dir back"


class _Framing(NamedTuple):
    framing: Launch
    declared: RunDeclaration
    rows: list[Sample]


@pytest.fixture
def unframed_session(built_stores: Stores, offline: Router) -> _Framing:
    """A session opened by the real door, declared with no task framing."""
    framing, config = _opened(built_stores, offline)
    declared = declaration_of(framing, config, Optimize())
    return _Framing(framing, declared, list(framing.bank.samples))


@pytest.mark.usefixtures("account_bound")
def test_a_framing_paid_before_its_cycle_exists_stays_billed_past_its_refused_mint(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign, unframed_session: _Framing
) -> None:
    stores = built_stores
    account_usd = spent_campaign.account_usd
    framing, declared, rows = unframed_session
    # The account before the framing bills.
    with_draft = account_usd()

    async def framed(*_: object, **__: object) -> None:
        _pay(telemetry.billing_ledger("framing"), 0.03, input_tokens=500, output_tokens=200)
        raise OperatorInputError("refused after the framing", code="campaign_config_invalid")

    monkeypatch.setattr(launching, "run_checkin", framed)
    plan = mint.resolve_cycle_plan(framing, effective_config(declared.spec), Optimize(), rows)

    async def launched() -> None:
        async with launching.framing_paid(plan.session, "frame this", adopting=None) as paid_on:
            await minted_plans([plan], adopting=paid_on)

    with pytest.raises(PayloadInvalidError):
        asyncio.run(launched())
    assert not draft_dirs(stores.campaigns.workspace), "an unminted framing left its ledger"
    assert account_usd() == pytest.approx(with_draft + 0.03), "a refused mint un-spent its framing"


@pytest.mark.usefixtures("account_bound")
def test_a_mint_that_dies_before_its_commit_leaves_no_campaign_to_list_run_or_bill(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, unframed_session: _Framing
) -> None:
    stores = built_stores
    framing, declared, rows = unframed_session

    def _dies(*_: object) -> None:
        raise OSError("torn")

    torn_plan = mint.resolve_cycle_plan(framing, effective_config(declared.spec), declared.purpose, rows)
    with monkeypatch.context() as tearing, pytest.raises(OSError, match="torn"):
        tearing.setattr(type(stores.campaigns), "mint_cycle", _dies)
        mint_now([torn_plan], campaign_id="torn__000001")
    assert stores.campaigns.load_campaign("torn__000001") is None, (
        "a mint that died before its cycle left a campaign with none"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_reset_over_a_reshaped_ledger_drops_it_and_keeps_the_accounts_charges(
    built_stores: Stores, offline: Router, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root, account_usd = spent_campaign.root, spent_campaign.account_usd
    root_ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(root)))
    tokens_before = account_activity(stores, window="1d", group_by="model").total_tokens
    # The sends the Activity pane sums beside the cycles': a two-part send, a draft's, a framing's.
    with (
        scoped(ledger=root_ledger),
        scoped(book=spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
    ):
        parts.close(
            _billed(Billed(TokenAccount(input=10, output=5), 0.02), Billed(TokenAccount(input=10, output=5), 0.03))
        )
    _pay(root_ledger, 0.04, input_tokens=300, output_tokens=100)
    _pay(root_ledger, 0.03, input_tokens=500, output_tokens=200)
    framed_total = account_usd()
    reshaped = _spent(stores, _minted(stores, offline).hop, 0.13)
    lines = [json.loads(line) for line in reshaped.read_text(encoding="utf-8").splitlines()]
    for line in lines:
        line.pop("money", None)
    write_jsonl(reshaped, lines)
    with pytest.raises(FileUnreadableError):
        read_line(CycleLayout.of_ledger(reshaped).cycle_dir, LEDGER_SPEND)
    activity = account_activity(stores, window="1d", group_by="model")
    billed = sum(sum(b.series_spend.values()) for b in activity.buckets)
    assert billed == pytest.approx(framed_total + 0.13), (
        "the Activity pane read another bill than the account's charges"
    )
    assert activity.total_tokens == tokens_before + 2_800 + 400 + 700 + 2 * 15, (
        "the Activity pane lost the sends of what was deleted or never minted"
    )
    # Each call's job ends with it, so no live job is in the reset's reach.
    calls = JobRegistry.attach(stores.jobs_dir)
    for job in calls.list_all():
        calls.release(job.job_id)
    billed_before = account_usd()
    apply_reset(plan_reset(stores.projects_root, tenant_id=None))
    assert not stores.campaigns.iter_campaign_dirs(), "a reset kept a campaign it cannot read"
    # A billed number is never erased unasked: the book is a survivor (§0011, 2026-12-11).
    assert account_usd() == billed_before > 0.0, "a reset moved the account's bill"


@pytest.mark.usefixtures("account_bound")
def test_a_settle_whose_ledger_write_fails_still_closes_its_book_whole(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores = built_stores

    # Its part billed and the attempts that reported nothing free, never its bound held on top.
    def unwritable(*_: object, **__: object) -> None:
        raise OSError("the ledger's disk is full")

    after_reset = _minted(stores, offline).hop
    book = spend_book(1.0)
    with (
        scoped(ledger=CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(after_reset)))),
        monkeypatch.context() as patched,
        scoped(book=book),
        pytest.raises(OSError),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as send,
    ):
        patched.setattr("promptpotter.infrastructure.ledger.CycleEventLog.append", unwritable)
        send.close(_billed(Billed(TokenAccount(input=2_000, output=400), 0.2)))
    assert _room(book).usd == pytest.approx(1.0 - 0.2), (
        "a settle that raised left its book holding another sum than it billed"
    )


@pytest.mark.usefixtures("account_bound")
def test_a_projection_raising_on_a_landed_bill_is_its_ledgers_one_warning(
    built_stores: Stores, offline: Router
) -> None:
    stores = built_stores

    # The part counts once, and the next bill lands with no second warning.
    class _Unwritable(Projection):
        derives = "unwritable.json"

        def _handle_token_usage(self, record: TokenUsageRecord) -> None:  # noqa: ARG002 -- routed by its annotation
            raise OSError("the readout's disk is full")

    faulted = _minted(stores, offline).hop
    faulted_ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(faulted)))
    book = spend_book(1.0)
    with LedgerIndex.of(faulted_ledger.path).projecting() as held, scoped(ledger=faulted_ledger), scoped(book=book):
        held.add(_Unwritable())
        for _ in range(2):
            with admitted(
                CallLabel("backend", "backend"),
                SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
                model="openai/gpt-4o",
                provider="openrouter",
                paid_by="host",
            ) as send:
                send.close(_billed(Billed(TokenAccount(input=2_000, output=400), 0.2)))
    warned = [r.kind for r in ledger_records(faulted_ledger) if isinstance(r, RoundWarningRecord)]
    assert _room(book).usd == pytest.approx(1.0 - 2 * 0.2), (
        "a projection's raise on a landed bill counted its part twice, or unwound the next send"
    )
    assert warned == ["derived_file_stale"], "a projection's fault went unreported, or stormed"


@pytest.mark.usefixtures("account_bound")
def test_a_campaign_id_is_drawn_again_over_a_live_dir_a_tombstone_and_a_charged_id(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A charged id: one a landing wiped whose charges still name its ledger.
    campaigns = built_stores.campaigns
    prefix = dataset_id_prefix("ds1")
    live = campaigns.campaign_root_dir(f"{prefix}__aaaaaa") / "cycles"
    live.mkdir(parents=True)
    (live / "mark").write_text("live", encoding="utf-8")
    gone = CycleHop(campaign_id=f"{prefix}__bbbbbb", cycle_id="cycle-0")
    _sent_on(built_stores, laid_ledger(campaigns.cycle_dir(gone)), 0.1)
    assert campaigns.delete_campaign(f"{prefix}__bbbbbb", keep_results=True)
    wiped = CycleHop(campaign_id=f"{prefix}__dddddd", cycle_id="cycle-0")
    booked(
        built_stores.charges,
        Hold(
            hold_id="wiped",
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=0.1),
            resource="backend",
            node="cell",
            ledger=built_stores.charges.held_on(campaigns.ledger(wiped)),
        ),
    )
    drawn = iter(["aaaaaa", "bbbbbb", "dddddd", "cccccc"])
    monkeypatch.setattr("secrets.token_hex", lambda _n: next(drawn))
    assert campaigns.claim_campaign_id("ds1") == f"{prefix}__cccccc", (
        "a draw took a live campaign's, a deleted one's or a charged one's id"
    )
    assert [p.name for p in live.iterdir()] == ["mark"], "the draw wrote into a live campaign"
    assert (live / "mark").read_text(encoding="utf-8") == "live"


def test_a_delete_that_spent_nothing_commits_at_its_tombstone_and_its_id_is_never_drawn_again(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaigns = built_stores.campaigns
    prefix = dataset_id_prefix("ds1")
    hop = CycleHop(campaign_id=f"{prefix}__aaaaaa", cycle_id="cycle-0")
    campaigns.mint_cycle(hop)
    camp_dir = campaigns.campaign_root_dir(hop.campaign_id)
    with monkeypatch.context() as patched:

        def torn(path: Path) -> None:
            if path == camp_dir:
                raise OSError(f"killed while removing {path}")
            rmtree_robust(path)

        patched.setattr(campaign_store_module, "rmtree_robust", torn)
        with pytest.raises(OSError):
            campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    assert workspace_bank(campaigns.workspace).deleted(hop.campaign_id), (
        "a zero-spend delete torn at its tree read as live: it wrote no tombstone"
    )
    assert campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    drawn = iter(["aaaaaa", "cccccc"])
    monkeypatch.setattr("secrets.token_hex", lambda _n: next(drawn))
    assert campaigns.claim_campaign_id("ds1") == f"{prefix}__cccccc", "a zero-spend delete's id was minted again"
