"""A rewind and a resume on a line (`application/bench/resume.py`, `scoring/closed_rounds.py`): what
a rewind retracts and re-enters."""

import asyncio
import json
import re
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest
from build_specs import row_schema
from factories import pipeline_schema
from world import Shared, World

from edges.factories import arm_walk
from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.hierarchy_subtree import subtree_cycle
from promptpotter.application.jobs.launcher.opening import supersede_parent
from promptpotter.application.scoring.closed_rounds import closed_round, closed_rounds
from promptpotter.application.served_dashboard import served_dashboard
from promptpotter.application.views.render.phase import acts_line
from promptpotter.config.paths import MEASUREMENTS_DIR
from promptpotter.domain.arms import arm_name
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import DeleteCampaignPayload, ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import RESUMED_FROM_ROUND
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.hierarchy import HierarchyCandidate
from promptpotter.domain.money_fold import NO_MONEY, MoneyFold
from promptpotter.domain.narration import Narration
from promptpotter.domain.phase_acts import InitClosed
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.lineage import CutRead, CycleMintedRecord
from promptpotter.domain.records.rounds import ArmRecord, RoundEnteredRecord, RoundWarningRecord, stale_file_warning
from promptpotter.domain.records.run_phase import Ended, PhaseRecord, Running, RunPhaseRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_mode import OnDivergence
from promptpotter.infrastructure.data_root import KINDS
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.io import rewrite_lines
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.read_model import folded, round_audits
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import BadRequestError, FileKind, FileUnreadableError, NotFoundError
from promptpotter.shared.measurement_context import MeasurementRole


def _selected(stores: Stores, hop: CycleHop) -> set[str]:
    """The selection every reader of what stands serves: the ledger, the subtree, the index."""
    index = stores.campaigns.load(hop, moment=None)
    assert index is not None
    readers = (
        stores.campaigns.standing_rounds(hop, moment=None).standing,
        subtree_cycle(stores, (hop,)).facts.standing,
        index.standing,
    )
    return {reader.selection.label for reader in readers}  # type: ignore[union-attr]


def _candidates(stores: Stores, hop: CycleHop) -> list[tuple[int, HierarchyCandidate]]:
    """Each candidate the subtree serves, by the round it hangs from."""
    cycle = subtree_cycle(stores, (hop,))
    return [
        (r.facts.round, c)  # type: ignore[union-attr]
        for r in cycle.children
        for c in r.children
        if isinstance(c, HierarchyCandidate)
    ]


@pytest.mark.usefixtures("optimizing_memory")
def test_a_rewind_retracts_every_election_close_and_crown_past_it_for_every_reader(world: World, line: Shared) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    crowned = stores.campaigns.standing_rounds(hop, moment=None).crowns
    assert len(crowned) > 1 and len(_selected(stores, hop)) == 1, "guard: a crown past the origin"
    stores.campaigns.rewind_to_round(hop, 0)
    stood = stores.campaigns.standing_rounds(hop, moment=None)
    assert list(stood.rounds) == list(stood.elections) == [0] and stood.crowns == {0: crowned[0]}, (
        "an election, close or crown stood past the rewind"
    )
    assert len(_selected(stores, hop)) == 1, "the ledger, the subtree and the index disagree on the selection"
    assert {rnd for rnd, _ in _candidates(stores, hop)} == {0}, "a candidate of a retracted round is still served"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_resume_rewinding_that_halts_on_a_divergence_below_it_displaces_no_round_past_it(
    world: World, line: Shared
) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    closed = adopted.stores.campaigns.standing_rounds(hop, moment=None).last_closed
    assert closed is not None
    adopted.edit_proposer()
    halted = asyncio.run(adopted.resume(hop, from_round=closed - 1))
    assert halted.result.end.reason is StopReason.DIVERGED, "guard: the edit diverged"
    assert adopted.stores.campaigns.standing_rounds(hop, moment=None).last_closed == closed, (
        "a resume its divergence halted had already rewound the line"
    )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_resume_rewinding_enters_the_round_past_its_cut_on_its_init_and_its_final(world: World, line: Shared) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    closed = adopted.stores.campaigns.standing_rounds(hop, moment=None).last_closed
    assert closed is not None
    ran = asyncio.run(adopted.resume(hop, from_round=closed - 1, step_rounds=0))
    inits = [
        r.act.resumed_from_round
        for r in adopted.records(hop)
        if isinstance(r, PhaseRecord) and isinstance(r.act, InitClosed)
    ]
    entered = adopted.stores.campaigns.read(hop, RESUMED_FROM_ROUND)
    assert inits[-1] == ran.result.final.resumed_from_round == entered == closed, (
        "the rewound launch entered another round than the one past its cut"
    )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_line_rebased_onto_a_fork_names_the_fork_in_its_stop(world: World, line: Shared) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    adopted.edit_proposer()
    # The parent's stop names the fork before the fork walks: step it at its first boundary.
    forked = asyncio.run(adopted.resume(hop, on_divergence=OnDivergence.FORK, step_rounds=0))
    assert forked.hop != hop, "guard: the divergence forked"
    stop = adopted.stores.campaigns.last(hop, RunPhaseRecord)
    assert stop is not None and isinstance(stop.state, Ended), "guard: the parent ended"
    assert stop.state.stop_reason is StopReason.REBASED, "guard: the parent rebased"
    assert forked.hop.cycle_id in stop.state.detail and "resume_divergence" in stop.state.detail, (
        f"the parent's stop names no fork it continues on: {stop.state.detail!r}"
    )
    minted = adopted.stores.campaigns.last(forked.hop, CycleMintedRecord)
    assert minted is not None and minted.from_candidate is not None
    at = minted.from_candidate
    close = adopted.stores.campaigns.standing_rounds(hop, moment=None).rounds[at.round]
    label = arm_name(at.arm, close.arms[at.arm], at.round).label
    assert f"standing on {label}," in stop.state.detail, (
        f"the parent's stop names no arm its fork stands on: {stop.state.detail!r}"
    )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_round_the_archive_lost_or_a_rewind_past_the_ledger_offers_a_resume_the_terminal_takes(
    world: World, line: Shared
) -> None:
    # Each act is printed in the flag its payload declares: `--from-round` parsed nowhere.
    stores, (hop, scorer) = world.adopt(line).stores, line.made
    last = stores.campaigns.standing_rounds(hop, moment=None).last_closed
    assert last is not None
    shutil.rmtree(stores.archive.base_dir / MEASUREMENTS_DIR)
    with pytest.raises(NotFoundError) as lost:
        closed_round(stores, hop, last, scorer, moment=None)
    with pytest.raises(BadRequestError) as past:
        stores.campaigns.rewind_to_round(hop, last + 9)
    taken = [
        cli_main._PARSER.parse_args(spelled.split())
        for refused in (lost.value, past.value)
        for spelled in re.findall(r"`([^`]+)`", "".join(acts_line(Refusal.of(refused).next_acts)))
    ]
    assert [(t.command, t.resume_from_round) for t in taken] == [("resume", last - 1), ("resume", None)], (
        "a lost round's act resumed past it, or an act was spelled in a flag the terminal lacks"
    )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_reentered_rounds_arm_folds_only_its_new_walk(world: World, line: Shared) -> None:
    adopted, (hop, scorer) = world.adopt(line), line.made
    stores = adopted.stores
    entered = closed_round(stores, hop, 1, scorer, moment=None)
    assert entered is not None
    key, state = next(iter(entered.arms.items()))
    stores.campaigns.rewind_to_round(hop, 0)
    # Every live fold reads the rewind off its record.
    folds = Narration()
    walk = ArmRecord(round=1, arm=key, state=state)
    [cell] = arm_walk(
        CycleEventLog(stores.projects_root / "rewalk.jsonl"),
        [(0, ("k0", "a", False))],
        rnd=1,
        individual=state.individual.id,
        role=MeasurementRole.PANEL,
    )
    [rewind] = [
        rec for rec in adopted.records(hop) if isinstance(rec, RoundEnteredRecord) and rec.rewound and rec.round == 1
    ]
    folds.announce(walk)
    basis = FoldBasis.of(scorer, pipeline_schema([]))
    folds.take(cell, basis)
    assert folds.fold(1, walk.arm) is not None, "guard"
    folds.enter(rewind.round, 1)
    with pytest.raises(LookupError):
        folds.take(cell, basis)
    folds.announce(walk)
    assert folds.fold(1, walk.arm) is None, "a re-announced arm folded the cells of the pass a rewind retracted"


# The data-root spec is what a survivor's migration is written against: it names the row's keys.
def test_every_key_an_archive_cell_holds_is_named_by_its_data_root_spec(line: Shared) -> None:
    (spec,) = [row_schema(kind)["shape"] for kind in KINDS if kind.name == "archive cells"]
    (usage,) = [d for name, d in spec["$defs"].items() if name.startswith("StepTokenUsage")]
    with line.reading() as stores:
        cells = stores.archive
        rows = [
            json.loads(text)
            for key in cells.keys(ArchiveFile.CELLS)
            for text in cells.path(ArchiveFile.CELLS, key).read_text().splitlines()
            if text.strip()
        ]
    steps = [s for r in rows for s in r.get("pipeline_data", {}).get("step_tokens", {}).values()]
    assert rows and steps, "vacuous: the run filed no cell, or no step's tokens"
    unnamed = {k for r in rows for k in r} - set(spec["properties"])
    unnamed |= {k for step in steps for k in step} - set(usage["properties"])
    assert not unnamed, f"the spec names no {sorted(unnamed)}, which the archive's rows hold"


@pytest.mark.usefixtures("optimizing_memory")
def test_an_uncrowned_rerun_of_a_rewound_round_never_takes_the_stand(world: World, line: Shared) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    crowned = adopted.stores.campaigns.standing_rounds(hop, moment=None).crowns
    rerun = max(crowned) + 1
    asyncio.run(adopted.resume(hop, from_round=rerun))
    stood = adopted.stores.campaigns.standing_rounds(hop, moment=None)
    assert stood.crowns == crowned and rerun in stood.rounds, "guard: the rerun crowned nothing"
    standing = {c.facts.individual for _, c in _candidates(adopted.stores, hop) if c.facts.stands}
    assert standing == {crowned[max(crowned)]}, "an uncrowned re-run took the stand"


# An inode number outlives its file, so only the bytes tell the old file's tail from a new file.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_ledger_reminted_onto_its_freed_inode_grown_past_the_old_one_is_read_as_itself(
    world: World, line: Shared
) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    asked = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=1)
    cut = cut_operator_fork(stores, asked, CutRead(candidate=None, rows={}, rounds=None))
    supersede_parent(stores, cut)
    # A reader indexed the cut's ledger before it was replaced.
    stores.campaigns.standing_rounds(cut, moment=None)
    old, grown = stores.campaigns.layout(cut).ledger, stores.campaigns.layout(hop).ledger
    assert grown.stat().st_size > old.stat().st_size, "guard"
    old.write_bytes(grown.read_bytes())
    assert (
        stores.campaigns.standing_rounds(cut, moment=None).crowns
        == stores.campaigns.standing_rounds(hop, moment=None).crowns
    ), "a re-minted ledger was read as the tail of the file it replaced"


# Disposable, so a re-run remedies it.
def test_an_export_this_build_cannot_read_is_refused_as_an_export(world: World, line: Shared) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    stores.campaigns.layout(hop).export.write_text("{not an export", encoding="utf-8")
    with pytest.raises(FileUnreadableError) as unread_export:
        stores.campaigns.read_export(hop)
    assert unread_export.value.kind is FileKind.EXPORT, "an export was refused as another file"


# Never half-read; the remedy it names deletes the campaign, as it stands.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_bad_ledger_line_blocks_the_folds_reading_it_from_that_line_and_no_other(tmp_path: Path) -> None:
    # A fold blocked at line 1 is fed no later line, so a fault a later line would raise in it never displaces line 1.
    class Faults:
        records = (RoundWarningRecord,)

        def __init__(self) -> None:
            self.fed = 0

        def feed(self, _: RoundWarningRecord, /) -> None:
            self.fed += 1
            if self.fed == 2:
                raise RuntimeError("its second warning")

        def value(self) -> int:
            return self.fed

    good = stale_file_warning("dashboard.json", 0, "r").model_dump_json()
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text("\n".join([good, good.replace('"kind"', '"a_field_no_build_declares": 1, "kind"'), good, ""]))
    with pytest.raises(FileUnreadableError) as blocked:
        folded(ledger, Faults, start=None, until=None)
    assert blocked.value.details["reason"].startswith("line 1:"), "a later line's fault displaced the line that blocked"
    assert folded(ledger, MoneyFold, start=None, until=None).value() == NO_MONEY, (
        "a bad line blocked a fold not reading it"
    )


def test_an_unreadable_close_refuses_its_cycle_to_every_reader_and_the_remedy_keeps_paid_rows(
    world: World, line: Shared
) -> None:
    stores, (stranded, scorer) = world.adopt(line).stores, line.made
    retired: list[int] = []

    def _retire(lines: list[str]) -> tuple[list[str], None]:
        records = [json.loads(line) for line in lines]
        retired.append(max(i for i, rec in enumerate(records) if "optimizer_state" in rec))
        records[retired[0]]["a_field_no_build_declares"] = True
        return [json.dumps(rec) + "\n" for rec in records], None

    # `rewrite_lines` writes a fresh file: a ledger index takes a same-inode growth for an append.
    rewrite_lines(stores.campaigns.layout(stranded).ledger, _retire)
    paid = [entry.config_key for entry in stores.archive.list_all()]
    readers: dict[str, Callable[[], object]] = {
        "resume": lambda: stores.campaigns.standing_rounds(stranded, moment=None),
        "export": lambda: closed_rounds(stores, stranded, scorer, moment=None),
        "index": lambda: stores.campaigns.load(stranded, moment=None),
        "subtree": lambda: subtree_cycle(stores, (stranded,)),
        "dashboard": lambda: served_dashboard(stores, stranded),
    }
    for name, read in readers.items():
        with pytest.raises(FileUnreadableError) as unreadable:
            read()
        refused = unreadable.value
        assert refused.kind is FileKind.LEDGER, f"the {name} read refused no ledger"
        assert refused.details["reason"].startswith(f"line {retired[0]}:"), f"the {name} read refused another line"
        assert stranded.campaign_id in refused.details["path"], f"the {name} read refused another campaign's ledger"
    asyncio.run(
        CommandDispatcher(stores).dispatch(
            CommandCall(DeleteCampaignPayload(campaign_id=stranded.campaign_id), door=Door.HOST)
        )
    )
    assert not stores.campaigns.campaign_root_dir(stranded.campaign_id).exists(), (
        "the remedy left the refused campaign standing"
    )
    assert paid and [entry.config_key for entry in stores.archive.list_all()] == paid, (
        "the remedy took a paid measurement with the campaign"
    )


def test_a_forks_audit_of_a_round_below_its_cut_is_unmoved_by_its_parent_reentering_it(
    world: World, displaced: Shared
) -> None:
    # `read_model.py::round_audits`: the fork reads its parent as of its cut, so what the parent's ledger took since
    # (here a rewind re-entering round 1) reaches no audit of the fork's line.
    stores, made = world.adopt(displaced).stores, displaced.made
    fork_dir = stores.campaigns.cycle_dir(made.fork)
    [below] = round_audits(fork_dir, [1])
    assert below is not None and below.nodes, "guard: the parent's round 1 made calls"
    stores.campaigns.rewind_to_round(made.parent, 0)
    assert round_audits(stores.campaigns.cycle_dir(made.parent), [1]) != [below], "guard: the parent's own audit moved"
    assert round_audits(fork_dir, [1]) == [below], "a fork audited what its parent ran after its cut"


def test_a_round_a_rewind_fork_reruns_labels_its_arms_on_from_the_ones_its_line_held(displaced: Shared) -> None:
    # `campaign_store.py::CampaignStore.labels_held`: one supersede line never holds two arms under one label.
    made = displaced.made
    with displaced.reading() as stores:
        index = stores.campaigns.load(made.fork, moment=None)
        assert index is not None and index.cut_round == 2, "guard: the fork re-runs the round 2 its parent walked"
        labels = {
            hop: sorted(
                arm.state.label
                for (walked, _), arm in stores.campaigns.standing_rounds(hop, moment=None).arms.items()
                if walked == 2 and arm.state.role.is_proposal
            )
            for hop in (made.parent, made.fork)
        }
    assert labels == {made.parent: ["C2.1", "C2.2", "C2.3"], made.fork: ["C2.4", "C2.5", "C2.6"]}, labels


def _proposed_labels(stores: Stores, hop: CycleHop, rnd: int) -> list[str]:
    arms = stores.campaigns.standing_rounds(hop, moment=None).arms.items()
    return sorted(arm.state.label for (walked, _), arm in arms if walked == rnd and arm.state.role.is_proposal)


def test_a_round_a_resume_reruns_in_place_labels_its_arms_on_from_its_own_earlier_walk(
    world: World, line: Shared
) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    closed = adopted.stores.campaigns.standing_rounds(hop, moment=None).last_closed
    assert closed is not None
    before = _proposed_labels(adopted.stores, hop, closed)
    asyncio.run(adopted.resume(hop, from_round=closed - 1))
    after = _proposed_labels(adopted.stores, hop, closed)
    assert before and after and not set(before) & set(after), f"a re-run reused its own labels: {before} {after}"


def test_a_forks_labels_count_on_past_its_cut_after_its_parent_is_relaunched(world: World, displaced: Shared) -> None:
    # A relaunch clears the parent's supersede; the fork's count is its own fold's, read at its cut.
    stores, made = world.adopt(displaced).stores, displaced.made
    stores.campaigns.append(made.parent, RunPhaseRecord(state=Running()))
    assert stores.campaigns.labels_held(made.fork, 2) == 3, "the fork's round 2 would relabel its parent's C2.1-3"
