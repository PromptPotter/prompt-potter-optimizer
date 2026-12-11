"""A store's writes (`store/io.py`, `store/stores.py`): a write past its delete, a replace, a
projection's fault, a line file's checkpoint."""

import asyncio
import json
import os
import shutil
import sys
from collections.abc import Callable
from pathlib import Path
from typing import IO, Any

import pytest
from factories import fact_root, ledger_records, workspace
from offline_world import Router
from pydantic import ValidationError
from world import Shared, World

from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain.cycle_paths import CycleDir, CycleHop, WorkspaceDir, parent_address
from promptpotter.domain.fork import ForkSpec, ForkTrigger
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.box import BoxFold
from promptpotter.domain.records.lineage import CycleMintedRecord
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.infrastructure import holders
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store import read_model
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.file_kinds import ledger_line
from promptpotter.infrastructure.store.io import append_line, make_dirs, write_json, write_text
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projection
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import FileKind, FileUnreadableError, NotFoundError
from promptpotter.shared.identity import SYSTEM_PRINCIPAL, default_identity


def mint_fork(
    campaigns: CampaignStore, child: CycleHop, parent_dir: Path, spec: ForkSpec, *, cut: int, cut_round: int
) -> None:
    """A fork's one mint record, as `bench/fork.py::cut_fork` lays it, with no seed."""
    campaigns.mint_cycle(
        child,
        CycleMintedRecord(
            parent=parent_address(campaigns.cycle_dir(child), parent_dir),
            forked_at_offset=cut,
            cut_round=cut_round,
            from_candidate=_EDGE,
            fork=spec,
        ),
    )


_CAMPAIGN = "testds__20260101-000000"


def test_a_cell_keeps_how_its_reply_was_asked_through_the_archive_into_a_resumes_regrade(line: Shared) -> None:
    # The world's node answers in one JSON slot, as `justlogic`'s does.
    hop, scorer = line.made
    with line.reading() as stores:
        rounds = closed_rounds(stores, hop, scorer, moment=None)
    held = [cell for rd in rounds for sheet in rd.held_rows.cells.values() for cell in sheet]
    cells = [cell for cell in held if not cell.facts.errored]
    assert cells, "vacuous: the line closed on no answered cell"
    assert {cell.facts.pipeline.reply_slot for cell in cells} == {"answer"}, "a filed cell lost how it was asked"
    assert {cell.grade.answer_form for cell in cells} == {"in_form"}, "a regrade read a slot's answer out of form"


def test_a_close_that_states_no_caught_cells_does_not_load(line: Shared) -> None:
    # A v0.9.0 close counts a catch-up cell as its arm's own: read as none caught, L2 is told so.
    hop = line.made[0]
    with line.reading() as stores:
        ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop))).path
        rows = [json.loads(raw) for raw in ledger.read_bytes().splitlines() if raw.strip()]
    closes = [row for row in rows if row["record_type"] == "round_closed"]
    assert closes, "the line closed no round"
    for close in closes:
        del close["caught"]
        with pytest.raises(ValidationError, match="caught"):
            ledger_line(json.dumps(close).encode())


def test_each_searched_round_serves_its_behaviour_checks_and_round_one_its_verdict(line: Shared) -> None:
    # They reached only `readout.log`, whose verdict read round 0's checks: `unknown` on every run.
    with line.reading() as stores:
        dash = served_dashboard(stores, line.made[0])
    assert isinstance(dash, ServedDashboard), "guard"
    for served in dash.rounds[1:]:
        checks = [f for f in served.optimizer_facts if f.key.startswith("check_")]
        assert checks, f"round {served.round} serves no behaviour check"
        verdicts = [f.text for f in served.optimizer_facts if f.key == "round_1_conformance"]
        expected = ["healthy" if all(c.value == 1.0 for c in checks) else "degraded"] if served.round == 1 else []
        assert verdicts == expected, f"round {served.round} serves the verdict {verdicts}"


def _minted(stores: Stores, offline: Router, tmp_path: Path, name: str = "world") -> tuple[CycleHop, CycleEventLog]:
    """A campaign minted into *stores* by the world's real mint, no round run: its root cycle and
    the ledger a held handle appends to."""
    hop = asyncio.run(World(stores, offline, tmp_path / name).minted())
    return hop, CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))


def _mint_sibling(store: Any, parent: CycleHop, cycle_id: str, spec: ForkSpec, *, cut_round: int) -> CycleHop:
    """The mint record alone, cut at the parent's head: what `cut_fork` writes for a sibling."""
    child = parent.model_copy(update={"cycle_id": cycle_id})
    parent_dir = store.cycle_dir(parent)
    mint_fork(
        store, child, parent_dir, spec, cut=CycleEventLog.open(CycleDir(parent_dir)).next_offset, cut_round=cut_round
    )
    return child


_STEERED = ForkSpec(trigger=ForkTrigger.OPERATOR_STEERED, reason="", issued_by=SYSTEM_PRINCIPAL)
_EDGE = RoundArm(round=1, arm=ArmKey("c1"))


def _writes_under(stores: Stores, hop: CycleHop, held: CycleEventLog) -> dict[str, Callable[[], object]]:
    """Every way a write lands under a cycle: a held ledger handle, an index write."""
    layout = CycleLayout(stores.campaigns.cycle_dir(hop))
    return {
        "a held handle's append": lambda: held.append(RunPhaseRecord.stop(StopReason.CRASHED)),
        "an index write": lambda: write_json(layout.manifest, {}),
    }


def test_a_store_off_a_workspace_shape_is_refused(tmp_path: Path) -> None:
    # Off them, io's anchor never binds: a write into a deleted cycle re-makes it.
    for root in (tmp_path / "projects", fact_root().home / "projects" / "x" / "projects"):
        with pytest.raises(ValueError):
            build_stores(default_identity(), root=fact_root(), projects_root=root)


def test_a_write_past_its_campaigns_delete_answers_not_found_and_makes_no_campaign_dir(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    hop, held = _minted(built_stores, offline, tmp_path)
    assert built_stores.campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    writes = _writes_under(built_stores, hop, held) | {
        "a fork mint": lambda: built_stores.campaigns.mint_cycle(
            hop.model_copy(update={"cycle_id": "c_fork"}),
            CycleMintedRecord(
                parent=f"../{hop.cycle_id}", forked_at_offset=0, cut_round=0, from_candidate=_EDGE, fork=_STEERED
            ),
        )
    }
    for what, write in writes.items():
        with pytest.raises(NotFoundError):
            write()
        assert not built_stores.campaigns.campaign_root_dir(hop.campaign_id).exists(), (
            f"{what} after the delete re-made a campaign no manifest names"
        )


def test_a_write_past_its_cycles_cleanup_answers_not_found_and_makes_no_cycle_dir(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    root, _ = _minted(built_stores, offline, tmp_path)
    stub = _mint_sibling(built_stores.campaigns, root, "cycle_stub", _STEERED, cut_round=0)
    held = CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(stub)))
    assert built_stores.campaigns.cleanup_stub_fork_if_empty(stub)[0]
    for what, write in _writes_under(built_stores, stub, held).items():
        with pytest.raises(NotFoundError):
            write()
        assert not built_stores.campaigns.cycle_dir(stub).exists(), (
            f"{what} after the cleanup re-made a cycle its campaign no longer lists"
        )


def test_a_draft_ledger_append_past_its_discard_answers_not_found_and_makes_no_draft_dir(built_stores: Stores) -> None:
    drafts, draft_id = built_stores.drafts, "d_0123456789abcdef"
    make_dirs(drafts.draft_dir(draft_id))
    held = CycleEventLog.open(CycleDir(drafts.draft_dir(draft_id)))
    held.append(RoundWarningRecord(kind="layer_parse_failure", message="billed"))
    drafts.discard(drafts.hold(draft_id))
    with pytest.raises(NotFoundError):
        held.append(RoundWarningRecord(kind="layer_parse_failure", message="past the discard"))
    assert not drafts.draft_dir(draft_id).exists(), "a held handle re-made a discarded draft"


def test_a_cycle_deleted_under_a_replace_reads_not_found_and_its_projection_warns_nothing(
    built_stores: Stores, offline: Router, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    hop, held = _minted(built_stores, offline, tmp_path)
    cycle = built_stores.campaigns.cycle_dir(hop)
    said: list[type[Exception]] = []

    class _Deriving(Projection):
        derives = "derived.json"

        def _handle_round_warning(self, record: RoundWarningRecord) -> None:  # noqa: ARG002 -- routed by its annotation
            try:
                write_json(cycle / self.derives, {})
            except Exception as fault:
                said.append(type(fault))
                raise

    replace = os.replace

    def deleting_first(src: str, dst: str, *args: object, **kwargs: object) -> None:
        shutil.rmtree(cycle)
        replace(src, dst, *args, **kwargs)  # type: ignore[arg-type]

    with LedgerIndex.of(held.path).projecting() as holding, monkeypatch.context() as patched:
        holding.add(_Deriving())
        patched.setattr(os, "replace", deleting_first)
        # A warning appended into the gone cycle would raise here, into the append that landed.
        held.append(RoundWarningRecord(kind="layer_parse_failure", message="m"))
    assert said == [NotFoundError], "a replace under a deleted cycle said its loss another way"
    assert not cycle.exists(), "the projection's fault re-made the deleted cycle"


def test_a_replace_whose_temporary_was_swept_under_a_standing_cycle_raises_as_itself(
    built_stores: Stores, offline: Router, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A reset's `**/.*.tmp` sweep in the window before the replace: the cycle stands, so no "gone".
    hop, _ = _minted(built_stores, offline, tmp_path)
    cycle = built_stores.campaigns.cycle_dir(hop)
    replace = os.replace

    def swept_first(src: str, dst: str, *args: object, **kwargs: object) -> None:
        os.unlink(src)
        replace(src, dst, *args, **kwargs)  # type: ignore[arg-type]

    for path in (cycle / "index.json", cycle / "rounds" / "round_0001.json"):
        make_dirs(path.parent)
        with monkeypatch.context() as patched:
            patched.setattr(os, "replace", swept_first)
            with pytest.raises(FileNotFoundError):
                write_json(path, {})


@pytest.mark.skipif(sys.platform == "win32", reason="Windows deletes no cycle under a held lock")
def test_an_append_whose_cycle_is_deleted_before_its_cut_answers_not_found(
    built_stores: Stores, offline: Router, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    hop, held = _minted(built_stores, offline, tmp_path)
    cycle = built_stores.campaigns.cycle_dir(hop)
    with open(held.path, "ab") as torn:
        torn.write(b'{"torn')

    def deleting_first(name: str, mode: str, *args: Any, **kwargs: Any) -> IO[bytes]:
        if mode == "r+b":
            shutil.rmtree(cycle)
        return open(name, mode, *args, **kwargs)

    monkeypatch.setattr(store_io, "open", deleting_first, raising=False)
    with pytest.raises(NotFoundError):
        held.append(RoundWarningRecord(kind="layer_parse_failure", message="past the delete"))
    assert not cycle.exists(), "the cut re-made the deleted cycle"


def test_a_relative_write_into_a_deleted_campaign_answers_not_found(
    built_stores: Stores, offline: Router, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    hop, _ = _minted(built_stores, offline, tmp_path)
    root = built_stores.campaigns.campaign_root_dir(hop.campaign_id)
    shutil.rmtree(root)
    with monkeypatch.context() as patched:
        patched.chdir(root.parent)
        with pytest.raises(NotFoundError):
            write_json(Path(root.name) / "manifest.json", {})
    assert not root.exists(), "a relative path re-made a deleted campaign"
    # A linked spelling (POSIX: an unprivileged Windows user may make no symlink).
    if sys.platform != "win32":
        (tmp_path / "linked").symlink_to(root.parent)
        with pytest.raises(NotFoundError):
            write_json(tmp_path / "linked" / root.name / "manifest.json", {})
        assert not root.exists(), "a linked path re-made a deleted campaign"
    # An 8.3 short spelling of the same dir, where the volume keeps one.
    if sys.platform == "win32":
        import ctypes

        short = ctypes.create_unicode_buffer(32768)
        ctypes.windll.kernel32.GetShortPathNameW(str(root.parent), short, len(short))
        if short.value and short.value != str(root.parent):
            with pytest.raises(NotFoundError):
                write_json(Path(short.value) / root.name / "manifest.json", {})
            assert not root.exists(), "an 8.3 short path re-made a deleted campaign"


def test_a_standing_cycles_projection_fault_warns_whatever_its_type(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    # A purged archive's `NotFoundError` and a sibling's unreadable index are no gone cycle.
    _, held = _minted(built_stores, offline, tmp_path)
    faults: tuple[Exception, ...] = (
        NotFoundError("archive no longer holds samples"),
        FileUnreadableError(FileKind.STORE, path="index.json", reason="line 0: invalid"),
    )
    for fault in faults:

        class _Faulting(Projection):
            derives = "derived.json"
            raised = fault

            def _handle_round_warning(self, record: RoundWarningRecord) -> None:  # noqa: ARG002 -- routed by its annotation
                raise self.raised

        with LedgerIndex.of(held.path).projecting() as holding:
            holding.add(_Faulting())
            held.append(RoundWarningRecord(kind="layer_parse_failure", message="m"))
    warned = [r.kind for r in ledger_records(held) if isinstance(r, RoundWarningRecord)]
    assert warned.count("derived_file_stale") == len(faults), (
        f"a standing cycle's stale derived file went unreported: {warned}"
    )


def test_a_write_refuses_only_a_campaign_or_cycle_by_its_place_never_a_dir_so_named(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def refused(write: Callable[[], object]) -> bool:
        try:
            write()
        except NotFoundError:
            return True
        return False

    # A data root nested where a campaign would sit, its first write made before anything else.
    root = tmp_path.resolve() / "projects" / "x" / "campaigns" / "D"
    monkeypatch.setenv("PROMPTPOTTER_HOME", str(root))
    fresh = refused(lambda: write_json(root / "logs" / "x.json", {}))
    stores = workspace()
    tenant = workspace(default_identity("campaigns")).campaigns
    # Seated by hand: this data root is the fact's own, which the world's landing refuses once a
    # stray file stands in it.
    gone_campaign = CycleHop(campaign_id=_CAMPAIGN, cycle_id="cycle_kept")
    stores.campaigns.mint_cycle(gone_campaign)
    shutil.rmtree(stores.campaigns.campaign_root_dir(gone_campaign.campaign_id))
    cut = workspace(default_identity("cut"))
    gone_cycle = CycleHop(campaign_id=_CAMPAIGN, cycle_id="cycle_cut")
    cut.campaigns.mint_cycle(gone_cycle)
    shutil.rmtree(cut.campaigns.cycle_dir(gone_cycle))
    next_door = CycleHop(campaign_id=_CAMPAIGN, cycle_id="cycle_beside")
    cut.campaigns.mint_cycle(next_door)
    beside = cut.campaigns.cycle_dir(next_door)
    datasets = stores.tenant_datasets
    writes: dict[str, tuple[Callable[[], object], bool]] = {
        "a dataset named cycles": (lambda: write_text(datasets.dataset_dir("cycles") / ".staged" / "f.md", ""), False),
        "a dataset slug projects/a/campaigns/b": (
            lambda: write_text(datasets.dataset_dir("projects/a/campaigns/b") / ".staged" / "f.md", ""),
            False,
        ),
        "a root mint in a tenant named campaigns": (
            lambda: tenant.mint_cycle(CycleHop(campaign_id="c1", cycle_id="k1")),
            False,
        ),
        "a write under a deleted campaign": (
            lambda: write_json(stores.campaigns.cycle_dir(gone_campaign) / "r.json", {}),
            True,
        ),
        "an append through '..' into a deleted cycle": (
            lambda: append_line(beside / ".." / gone_cycle.cycle_id / ".runtime" / "l.jsonl", b"{}"),
            True,
        ),
    }
    assert {"a nested data root's first write": fresh} | {
        what: refused(write) for what, (write, _) in writes.items()
    } == {"a nested data root's first write": False} | {what: refuses for what, (_, refuses) in writes.items()}
    assert not stores.campaigns.campaign_root_dir(gone_campaign.campaign_id).exists()
    assert not cut.campaigns.cycle_dir(gone_cycle).exists(), "a '..' re-made a deleted cycle"


def test_a_write_under_a_level_that_stands_but_is_no_directory_raises_an_os_error(tmp_path: Path) -> None:
    (tmp_path / "file").write_text("")
    absent = tmp_path / "absent"
    if sys.platform == "win32":  # a symlink needs a privilege there; a junction does not
        import _winapi

        absent.mkdir()
        _winapi.CreateJunction(str(absent), str(tmp_path / "dangling"))
        absent.rmdir()
    else:
        (tmp_path / "dangling").symlink_to(absent)
    for level in ("file", "dangling"):
        with pytest.raises(OSError):
            write_json(tmp_path / level / "a" / "b.json", {})


def test_a_cold_box_read_folds_only_the_lines_past_its_checkpoint(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A cold start that refolds the whole box log stalls every admission behind the gate as the log grows.
    jobs_dir = world.stores.jobs_dir
    registry = JobRegistry.attach(jobs_dir)

    def asked() -> str:
        holder = CampaignLaunch("ds1", slot="machine")
        ws = WorkspaceDir(world.scratch)
        return registry.create(user_id="u", principal_id="u", workspace=ws, hop=None, holder=holder).job_id

    early = {asked() for _ in range(read_model.CHECKPOINT_EVERY_LINES)}
    late = {asked() for _ in range(3)}
    fed: list[dict[str, Any]] = []
    feed = BoxFold.feed

    def spied_feed(fold: BoxFold, line: dict[str, Any]) -> None:
        fed.append(line)
        feed(fold, line)

    with monkeypatch.context() as spied:
        spied.setattr(read_model, "_LINE_TAILS", type(read_model._LINE_TAILS)())
        spied.setattr(read_model, "_FED", {})
        spied.setattr(BoxFold, "feed", spied_feed)
        cold = holders.read_box(jobs_dir)
    assert {line["job_id"] for line in fed} == late, (
        f"a cold read folded {len(fed)} lines, not the 3 past its checkpoint"
    )
    assert set(cold.jobs) == early | late, "the resumed fold lost a job its checkpoint held"


@pytest.mark.skipif(sys.platform == "win32", reason="an unprivileged Windows user may not make a symlink")
def test_a_waiter_that_asked_before_its_subjects_link_landed_listens_where_its_writer_rings(tmp_path: Path) -> None:
    real, alias = tmp_path / "real", tmp_path / "alias"
    real.mkdir()
    early = store_io._bells(alias / "ledger")
    alias.symlink_to(real, target_is_directory=True)
    rung = store_io._bells(real / "ledger")
    assert store_io._bells(alias / "ledger") == rung != early, "a wait asked again listens where no writer rings"
