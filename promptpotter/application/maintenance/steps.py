"""Every step from v0.9.1's landing key on (`migration.py`): the one place an old shape is named. A step reads the
files of the shapes it leaves and writes the shapes it enters; what it cannot translate refuses, named.

A step reads only its own files and asks no live process (`land` refuses a live writer first). It imports only
`migration.py`, `store/io.py`'s file primitives, `shared/clock.py` and `shared/hashing.py`: no model, reader, table or
place constant of today's, spelling every shape and path it reads as the key it leaves held it."""

import ast
import bisect
import copy
import functools
import gzip
import hashlib
import itertools
import json
import math
import os
import re
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, NamedTuple, Protocol, cast

from promptpotter.application.maintenance.migration import Step, StepRefusedError, StepTree
from promptpotter.infrastructure.store.io import (
    gzipped,
    parse_yaml,
    prune_empty_dirs,
    remove_bare_dir,
    rmtree_robust,
    yaml_text,
)
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.hashing import stable_hash

# Where a campaign's or a draft's ledger lies: an account's workspace, or an L4 inner tree's.
_WORKSPACES = ("projects/*", ".inner/*/*")
_RUNTIME = ".runtime"
# A pop's default where the key, never its value, says whether a line moved: a null one goes too.
_ABSENT = object()
# Frozen as every key from v0.9.1's on spelled them (`domain/cycle_paths.py`, `store/layout.py`'s inner tree): the
# two workspace roots, the hop separators, and the id grammar an inner tree's name holds.
_PROJECTS, _INNER = "projects", ".inner"
_HOP_SEP, _UNIT_SEP = "~", "::"
_ID_COMPONENT = re.compile(
    r"(?!(?:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(?![a-zA-Z0-9_-]))[a-zA-Z0-9_.-]*[a-zA-Z0-9_-]", re.IGNORECASE
)
# A cycle's `(campaign_id, cycle_id)`; a tuple of them is the owner path an inner tree's name spells.
type _Hop = tuple[str, str]
# Frozen as every key from v0.9.1's on spelled them: an archive's two homes, its files, a config's content address
# and the two reuse caches.
_ARCHIVE_ROOTS = ("projects/*", ".archives/*")
_CELL_FILES = "measurements/cells/*.jsonl"
_COLD_FILES = "measurements/cold/*.jsonl.gz"
_CONFIG_FILES = "measurements/configs/*.json"
_INDEX_FILE = "measurements/index.jsonl"
_CONTENT_ADDRESS = re.compile(r"[0-9a-f]{32}")
_REUSE_CACHES = ("optimizer_reuse", "judge_reuse")


def _archived(tree: StepTree, glob: str) -> list[Path]:
    """Every file *glob* names under each archive home."""
    return tree.files(*(f"{root}/{glob}" for root in _ARCHIVE_ROOTS))


def _config_key_of(name: str) -> str | None:
    """The content address an archive config file's *name* states, else ``None``."""
    key = name.removesuffix(".json")
    return key if name.endswith(".json") and _CONTENT_ADDRESS.fullmatch(key) else None


def _hop_doc(hop: _Hop) -> dict[str, str]:
    """A hop as a file holds it: an active pointer, a banked stop's, a tombstone's chain."""
    return {"campaign_id": hop[0], "cycle_id": hop[1]}


def _tree_name(owner: Iterable[_Hop]) -> str:
    """The name of the inner tree *owner* owns (`.inner/<campaign>~<cycle>[~…]/`); an id off the grammar refuses."""
    ids = [one for hop in owner for one in hop]
    if bad := [one for one in ids if not _ID_COMPONENT.fullmatch(one)]:
        raise ValueError(f"Invalid path component: {bad[0]!r}")
    return _HOP_SEP.join(ids)


def _tree_owner(name: str) -> tuple[_Hop, ...] | None:
    """The owner path an inner tree's *name* spells; ``None`` for a name that spells none."""
    ids = name.split(_HOP_SEP)
    if len(ids) % 2 or not all(_ID_COMPONENT.fullmatch(one) for one in ids):
        return None
    return tuple(zip(ids[::2], ids[1::2], strict=True))


def _ledgers(tree: StepTree, name: str) -> list[Path]:
    """Every cycle's and draft's ledger file called *name*."""
    return tree.files(
        *(f"{ws}/campaigns/*/cycles/*/{_RUNTIME}/{name}" for ws in _WORKSPACES),
        *(f"{ws}/drafts/*/{_RUNTIME}/{name}" for ws in _WORKSPACES),
    )


def _repointed(line: dict[str, Any], old: str, new: str) -> dict[str, Any]:
    """*line* with each ledger path it names under the ledger's new file name: JSON writes a path's slashes as
    they are, so the path is replaced in the line's text."""
    text = json.dumps(line, separators=(",", ":"))
    repointed: dict[str, Any] = json.loads(text.replace(f"/{_RUNTIME}/{old}", f"/{_RUNTIME}/{new}"))
    return repointed


def _renamed_ledgers(tree: StepTree, old: str, new: str) -> None:
    for ledger in _ledgers(tree, old):
        tree.move(ledger, ledger.with_name(new))
        tree.did[f"ledger(s) renamed to {new}"] += 1


def _renamed_book(
    tree: StepTree, book: Path, new: str, lines: list[dict[str, Any]], *, ledger: tuple[str, str]
) -> None:
    """*book*'s *lines* under its new name, every ledger path on them re-pointed to the ledger's new name."""
    repointed = [_repointed(line, *ledger) for line in lines]
    tree.did["book line(s) re-pointed"] += sum(1 for was, now in zip(lines, repointed, strict=True) if was != now)
    tree.move(book, book.with_name(new), repointed)
    tree.did[f"book(s) renamed to {new}"] += 1


class _Mend(Protocol):
    """What a step does to a ledger's lines, read in file order: each line edited in place, and whether it moved
    (``None`` drops it)."""

    def mended(self, line: dict[str, Any]) -> bool | None: ...

    def forked(self, ledger: Path, /) -> _Mend:
        """The mend a fork of this ledger, cut at the line read next, goes on with: what it has read so far."""
        ...


class _EachLine:
    """A mend that reads no line beside the one it mends."""

    def __init__(self, mend: Callable[[dict[str, Any]], bool | None]) -> None:
        self.mended = mend

    def forked(self, _ledger: Path, /) -> _EachLine:
        return self


def _parent_ledger(ledger: Path, minted: dict[str, Any]) -> Path | None:
    """The ledger a fork's mint names as its parent's (`CycleMintedRecord.parent`, from the fork's cycle)."""
    if minted.get("record_type") != "cycle_minted" or (parent := minted.get("parent")) is None:
        return None
    return Path(os.path.normpath(ledger.parent.parent / parent)) / _RUNTIME / ledger.name


def _mend_ledgers(tree: StepTree, name: str, start: Callable[[Path], _Mend]) -> None:
    """Each ledger called *name* through its mend, a fork's after its parent's, going on with what its parent's mend
    had read at its cut. A fork cuts its parent by line (`CycleMintedRecord.forked_at_offset`): a dropped parent line
    re-points it; a moved ledger is written. All are read first, then each as its mend starts (`translated`)."""
    firsts = {ledger: next(iter(tree.lines(ledger)), {}) for ledger in _ledgers(tree, name)}
    forks: dict[Path, list[Path]] = {}
    for ledger, first in firsts.items():
        if (parent := _parent_ledger(ledger, first)) in firsts:
            forks.setdefault(parent, []).append(ledger)
    born = {fork for held in forks.values() for fork in held}

    def mend_chain(ledger: Path, mend: _Mend, cut_to: int | None = None) -> None:
        lines = tree.lines(ledger)
        if moved := cut_to is not None and cut_to != lines[0]["forked_at_offset"]:
            lines[0]["forked_at_offset"] = cut_to
        cuts = {fork: int(firsts[fork]["forked_at_offset"]) for fork in forks.get(ledger, ())}
        inherited: dict[Path, _Mend] = {}
        kept: list[dict[str, Any]] = []
        kept_before: list[int] = []
        for at, line in enumerate(lines):
            inherited |= {fork: mend.forked(fork) for fork, cut in cuts.items() if cut == at}
            kept_before.append(len(kept))
            if (said := mend.mended(line)) is None:
                tree.did[f"{line['record_type']} line(s) dropped"] += 1
                moved = True
                continue
            if said:
                tree.did[f"{line['record_type']} line(s) carried"] += 1
                moved = True
            kept.append(line)
        kept_before.append(len(kept))
        if moved:
            tree.write_lines(ledger, kept)
        for fork, cut in cuts.items():
            if cut > len(lines):
                raise StepRefusedError(fork, f"a fork cut past its parent's last line ({cut} of {len(lines)})")
            if (now := kept_before[cut]) != cut:
                tree.did["fork cut(s) re-pointed past dropped parent lines"] += 1
            mend_chain(fork, inherited.get(fork) or mend.forked(fork), now)

    for ledger in firsts:
        if ledger not in born:
            mend_chain(ledger, start(ledger))


def _mend_lines(tree: StepTree, name: str, mend: Callable[[Path, dict[str, Any]], bool | None]) -> None:
    """Each ledger called *name* through *mend*, which reads one line at a time (and the ledger, to name a refusal)."""
    _mend_ledgers(tree, name, lambda ledger: _EachLine(functools.partial(mend, ledger)))


# ---- 6d8b3a3b → 3a9f387d: a walk is a filed subject ---------------------------------------------------------------

# The roles whose cells an arm's walk draws (`pass_kinds.py::PASSES`, `arm=True`).
_ARM_ROLES = frozenset({"origin", "panel", "parent"})


class _ArmWalks:
    """One ledger's arms as its lines open and conclude their walks, read in file order: the ordinal each walk of an
    arm's round opens on, the cells each walk drew as its own, and those its race caught the arm up on."""

    def __init__(self, ledger: Path) -> None:
        self._ledger = ledger
        # The last state each arm of a round filed past `proposed`: a walk opens past its ordinal.
        self._latest: dict[tuple[int, str], dict[str, Any]] = {}
        self._own_cells: Counter[tuple[int, str, int]] = Counter()
        self.caught: dict[int, dict[str, list[str]]] = {}

    def file_state(self, rnd: int, arm: str, state: dict[str, Any]) -> None:
        """A `measuring` opens the walk after the arm's last; a conclusion names the walk it ends, a skip its depth."""
        latest = self._latest.get((rnd, arm))
        match state["state"]:
            case "proposed":
                return
            case "measuring":
                state["walk"] = 0 if latest is None else latest["walk"] + 1
            case _ if latest is None:
                raise StepRefusedError(self._ledger, f"arm {arm} of round {rnd} concludes a walk it never opened")
            case _:
                state["walk"] = latest["walk"]
                if (reason := state.get("reason")) is not None and reason["kind"] == "skipped":
                    reason["depth"] = self._own_cells[rnd, arm, state["walk"]]
        self._latest[rnd, arm] = state

    def file_cell(self, line: dict[str, Any]) -> None:
        """A cell drawn while its arm's walk is open is its own; one drawn on a concluded arm (or before its walk
        opens) is a catch-up, filed under the arm's walk of the round."""
        if line["role"] not in _ARM_ROLES:
            line["walk"] = line["draw"] = None
            return
        rnd, arm = line["round"], line["individual_id"]
        latest = self._latest.get((rnd, arm))
        own = latest is not None and latest["state"] == "measuring"
        line["walk"], line["draw"] = (0 if latest is None else latest["walk"]), "own" if own else "catch_up"
        if line["record_type"] != "sample_scored":
            return
        if own:
            self._own_cells[rnd, arm, line["walk"]] += 1
        else:
            self.caught.setdefault(rnd, {}).setdefault(arm, []).append(line["result"]["sample_key"])

    def close_round(self, line: dict[str, Any]) -> None:
        """A close names each concluded arm's walk (a skip its depth, as its line filed them) and the cells its race
        caught it up on; no panel precision."""
        rnd = line["round"]
        line.pop("panel_precision", None)
        for arm, state in line["arms"].items():
            if state["state"] == "proposed":
                continue
            filed = self._latest[rnd, arm]
            state["walk"] = filed["walk"]
            if (reason := state.get("reason")) is not None and reason["kind"] == "skipped":
                reason["depth"] = filed["reason"]["depth"]
        line["caught"] = {arm: ids for arm, ids in self.caught.get(rnd, {}).items() if arm in line["arms"]}

    def mended(self, line: dict[str, Any]) -> bool:
        match line["record_type"]:
            case "arm":
                self.file_state(line["round"], line["arm"], line["state"])
            case "sample_started" | "sample_scored":
                self.file_cell(line)
            case "round_closed":
                self.close_round(line)
            case _:
                return False
        return True

    def forked(self, ledger: Path) -> _ArmWalks:
        fork = copy.deepcopy(self)
        fork._ledger = ledger
        return fork


def _walks_are_filed(tree: StepTree) -> None:
    """An arm's walk is filed: each state past `proposed` names its walk's ordinal in the round, a skip the depth its
    walk had taken, each cell of an arm's role its walk and draw, a round's close the cells each arm was caught up on
    and no panel precision. All read off the ledger's own lines, in order."""
    _mend_ledgers(tree, "ledger.jsonl", _ArmWalks)


def _drafts(tree: StepTree) -> list[Path]:
    return tree.files(*(f"{ws}/drafts/*/draft.json" for ws in _WORKSPACES))


def _mend_export_benches(tree: StepTree, mend: Callable[[Path, dict[str, Any]], bool]) -> None:
    """Each cycle's and draft's export that files a bench, its bench through *mend*, which edits it in place and says
    whether it moved: only a moved one is written, as its store writes it."""
    for export in tree.files(
        *(f"{ws}/campaigns/*/cycles/*/export.json" for ws in _WORKSPACES),
        *(f"{ws}/drafts/*/export.json" for ws in _WORKSPACES),
    ):
        if (bench := (doc := tree.json(export)).get("bench")) is not None and mend(export, bench):
            tree.write_json(export, doc)
            tree.did["export(s) carried"] += 1


def _mend_drafts(tree: StepTree, mend: Callable[[dict[str, Any]], bool]) -> None:
    """Each draft file through *mend*, which edits it in place and says whether it moved: only a moved one is
    written, as its store writes it."""
    for path in _drafts(tree):
        if mend(draft := tree.json(path)):
            tree.write_json(path, draft)
            tree.did["draft(s) carried"] += 1


# ---- 3a9f387d → a85d789f: the reply form is the scorer's -----------------------------------------------------------


def _reply_form_is_the_scorers(tree: StepTree) -> None:
    """A draft keeps no column label sets: the bank's closed labels are its scorer's reply form, laid at resolve."""
    _mend_drafts(tree, lambda draft: draft.pop("column_label_sets", _ABSENT) is not _ABSENT)


# ---- a85d789f → cbe02cbf: a round's health is the pipeline's; the origin reads apart --------------------------------


def _health_is_the_pipelines(tree: StepTree) -> None:
    """A close's health is its pipeline's alone: its constant floor goes, and it files no start reading (unknown),
    since that reading (the floor's own side, none right, headroom) is an exact test over cells the old close never
    ran. A close graded `origin_none_right`, a cause the health no longer reads, refuses."""

    def origin_reads_apart(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "round_closed":
            return False
        health = line["health"]
        if health.get("cause") == "origin_none_right":
            raise StepRefusedError(ledger, f"round {line['round']}'s health reads origin_none_right, no pipeline cause")
        if health.pop("constant_floor", None) is not None:
            tree.did["origin constant floor(s) not carried: no start reading filed"] += 1
        line["start"] = None
        return True

    _mend_lines(tree, "ledger.jsonl", origin_reads_apart)


# ---- cbe02cbf → 4e7597d9: drift reads the laid floor -----------------------------------------------------------------

# `pipeline_schema.py::_EFFORT_LADDER_ORDER` as the move left it: a floor is the lowest rung a node is offered.
_EFFORT_LADDER = ("none", "minimal", "low", "medium", "high")


def _effort_floor(node: dict[str, Any], laid: dict[str, Any], menu: dict[str, dict[str, Any]]) -> str | None:
    """`Resolution._floors` for one node: none where its laid params name an effort or it takes none, else the lowest
    rung its declared ladder keeps once the model's card strikes its refused efforts (`PipelineSchema.effort_floor`)."""
    if "reasoning_effort" in laid or "reasoning_effort" not in {*node["param_keys"], *node["param_keys_held"]}:
        return None
    route = node["current_config"]
    card = menu.get(route.get("provider") or "", {}).get(route.get("model") or "")
    declared = node["param_allowed_values"].get("reasoning_effort")
    if card is not None and card["reasoning_efforts"] is not None:
        offered = card["reasoning_efforts"]
        if "reasoning_effort" in node["param_values_narrowed"] and declared:
            offered = [rung for rung in offered if rung in declared]
    else:
        struck = set(card["refused_efforts"]) if card is not None else set()
        offered = [rung for rung in declared or () if rung not in struck]
    return next((rung for rung in _EFFORT_LADDER if rung in offered), None)


def _drift_reads_the_laid_floor(tree: StepTree) -> None:
    """A resolved run files the effort floor it laid per node (`model_floors`) in place of the capability menu it
    read: each floor read off that menu and the run's chain as its fold basis filed it, by the move's own rule."""

    def floors_of(ledger: Path) -> _Mend:
        chains = [line["basis"]["chain"] for line in tree.lines(ledger) if line["record_type"] == "fold_basis"]

        def laid_floor(line: dict[str, Any]) -> bool:
            if line["record_type"] != "resolved_run":
                return False
            menu, laid = line.pop("model_capabilities"), line["read"]["dataset_overlay"]
            if not chains and laid:
                raise StepRefusedError(ledger, "a resolved run with no fold basis to read its chain off")
            floors = {}
            for node in chains[0]["declared_nodes"] if chains else ():
                if (floor := _effort_floor(node, laid.get(node["name"]) or {}, menu)) is not None:
                    floors[node["name"]] = {"reasoning_effort": floor}
            line["model_floors"] = floors
            return True

        return _EachLine(laid_floor)

    _mend_ledgers(tree, "ledger.jsonl", floors_of)


# ---- 4e7597d9 → 66f642bf: a round is headlined by its deciding reading ----------------------------------------------


class _DecidingHeadlines:
    """One line's closes, read in file order: how each round's selector ended it, as the round's last close filed
    it."""

    def __init__(self, ledger: Path) -> None:
        self._ledger = ledger
        self._selector_endings: dict[int, str] = {}

    def mended(self, line: dict[str, Any]) -> bool:
        if line["record_type"] != "round_closed" or (election := line["election"]) is None:
            return False
        moved = election.pop("verdict_reason", _ABSENT) is not _ABSENT
        rnd = line["round"]
        if (stated := election.get("reelection")) is not None and "displaced" not in stated:
            # The restatement overwrote the selector's ending, which the round's close before it on the line keeps.
            if (displaced := self._selector_endings.get(rnd)) is None:
                raise StepRefusedError(self._ledger, f"round {rnd}'s re-election follows no close of the round")
            stated["displaced"], election["ending"] = displaced, "reelected"
            moved = True
        self._selector_endings[rnd] = election["ending"] if stated is None else stated["displaced"]
        return moved

    def forked(self, ledger: Path) -> _DecidingHeadlines:
        fork = _DecidingHeadlines(ledger)
        fork._selector_endings = dict(self._selector_endings)
        return fork


def _headlined_by_its_deciding_reading(tree: StepTree) -> None:
    """An election files no verdict sentence: its deciding pair is its headline, and a selector that filed none
    reads none. A layer's re-election is the round's ending, `reelected`, filing the selector's ending it displaces;
    its deciding pair stays as filed (none)."""
    _mend_ledgers(tree, "ledger.jsonl", _DecidingHeadlines)


# ---- 3ffc8a93 → 3ed11bad: a started cell files whether its press expires -------------------------------------------

# The passes that run at Max speed (`pass_kinds.py::PASSES`, `max_speed=True`): no operator press reaches them.
_MAX_SPEED_ROLES = frozenset({"verify", "bench", "noise_floor"})
_LOOKAHEAD = "set-sample-lookahead"


def _presses(tree: StepTree) -> dict[str, list[tuple[str, bool, str | None]]]:
    """Each cycle's sample look-ahead presses (by `cycle:<campaign>/<cycle>`), as its workspace's command log filed
    them: when, whether it stands every round (`LookaheadPress.auto`), and when it was voided or cancelled. The run
    read a press live from its filing, so one voided later (a run boundary closing it unapplied) stood until then."""
    presses: dict[str, list[tuple[str, bool, str | None]]] = {}
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        lines = tree.lines(log)
        withdrawn = {
            line["command_id"]: line["timestamp"]
            for line in lines
            if line["record_type"] == "command_ack" and line["status"] in ("voided", "cancelled")
        }
        for line in lines:
            if line["record_type"] == "command" and line["kind"] == _LOOKAHEAD:
                press = (line["timestamp"], bool(line["payload"]["auto"]), withdrawn.get(line["command_id"]))
                presses.setdefault(line["subject"], []).append(press)
    return presses


def _presses_file_whether_they_expire(tree: StepTree) -> None:
    """A started cell files whether its look-ahead expires as its round finishes scoring: one at a time never armed,
    a Max-speed pass never pressed, else the cycle's press standing at the line, which expires unless filed to stand
    every round. An armed cell no press of its cycle explains refuses."""
    presses = _presses(tree)

    def expires(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "sample_started":
            return False
        armed = (line.get("sample_lookahead", 1), line.get("sample_abreast", 1)) != (1, 1)
        if not armed or line["role"] in _MAX_SPEED_ROLES:
            line["lookahead_expires"] = False
            return True
        cycle = ledger.parent.parent
        subject = f"cycle:{cycle.parent.parent.name}/{cycle.name}"
        at = line["timestamp"]
        pressed = presses.get(subject, ())
        standing = [auto for filed, auto, gone in pressed if filed <= at and (gone is None or at < gone)]
        if not standing:
            raise StepRefusedError(ledger, f"an armed cell at {line['timestamp']} that no press of {subject} filed")
        line["lookahead_expires"] = not standing[-1]
        return True

    _mend_lines(tree, "ledger.jsonl", expires)


# ---- 6f74f727 → 12b6b2d4: a shot no demo pool holds strays ----------------------------------------------------------


def _dicts(node: object) -> Iterator[dict[str, Any]]:
    """Every JSON object in *node*, itself included, depth first."""
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _dicts(value)
    elif isinstance(node, list):
        for value in node:
            yield from _dicts(value)


def _shots_stray_from_an_empty_pool(tree: StepTree) -> None:
    """A run with no demo pool reads an empty one: a failure filed `shots_without_demo_pool` is the one
    `shot_not_in_demo_pool` files there, on the same shots and the same empty allowed set."""

    def strays(_ledger: Path, line: dict[str, Any]) -> bool:
        moved = False
        for failure in _dicts(line):
            if failure.get("reason") == "shots_without_demo_pool" and "axis" in failure:
                failure["reason"] = "shot_not_in_demo_pool"
                moved = True
        return moved

    _mend_lines(tree, "ledger.jsonl", strays)


# ---- 12b6b2d4 → fdd3e921: a held-out reading names its arm and re-election ------------------------------------------


class _ArmsRead:
    """One ledger's held-out readings as its lines file them, read in file order: each names the arm its pass graded
    (the pass's own `verification.arm`, by its searchpoint) and the re-election its arm's round filed, in place of
    the round alone."""

    def __init__(self, ledger: Path, held: dict[Path, _ArmsRead]) -> None:
        self._ledger = ledger
        self._held = held
        held[ledger] = self
        self._arms: dict[str, dict[str, Any]] = {}
        self._reelected: dict[int, Any] = {}

    def named(self, reading: dict[str, Any] | None) -> None:
        """*reading* names its arm, by the searchpoint it read; one no pass filed before it refuses."""
        if reading is None:
            return
        rnd = reading.pop("round")
        if (arm := self._arms.get(reading["sp_hash"])) is None or arm["round"] != rnd:
            raise StepRefusedError(self._ledger, f"a reading of {reading['sp_hash']} no pass of round {rnd} graded")
        reading["arm"], reading["reelection"] = arm, self._reelected.get(rnd)

    def named_in(self, bench: dict[str, Any]) -> None:
        self.named(bench["origin"])
        self.named(bench["selected"])

    def mended(self, line: dict[str, Any]) -> bool:
        match line["record_type"]:
            case "round_closed" if line["election"] is not None:
                self._reelected[line["round"]] = line["election"]["reelection"]
                return False
            case "pass_graded":
                if (pass_ := line["verification"])["kind"] != "bench":
                    return False
                self._arms[pass_["sp_hash"]] = pass_["arm"]
                if line["reading"] is None:
                    return False
                self.named(line["reading"])
                return True
            case "bench_scored":
                self.named_in(line["bench"])
                return True
            case _:
                return False

    def forked(self, ledger: Path) -> _ArmsRead:
        fork = _ArmsRead(ledger, self._held)
        fork._arms, fork._reelected = dict(self._arms), dict(self._reelected)
        return fork


def _readings_name_their_arm(tree: StepTree) -> None:
    """A held-out reading names the arm its pass graded and the re-election that arm's round filed, not its round:
    on each graded pass and bench line, and on each cycle's and draft's export, as its ledger read last."""
    held: dict[Path, _ArmsRead] = {}
    _mend_ledgers(tree, "ledger.jsonl", lambda ledger: _ArmsRead(ledger, held))

    def named_as_its_ledger_read_last(export: Path, bench: dict[str, Any]) -> bool:
        if (read := held.get(export.parent / _RUNTIME / "ledger.jsonl")) is None:
            raise StepRefusedError(export, "an export's bench with no ledger beside it to name its arms")
        read.named_in(bench)
        return True

    _mend_export_benches(tree, named_as_its_ledger_read_last)


# ---- e1d941c7 → b3df4596: a draw files its connector's two-valued observations; bank-snippet goes ------------------

_BANK_SNIPPET = "bank-snippet"


def _draws_file_two_valued_observations(tree: StepTree) -> None:
    """A draw files the observation keys its connector declares two-valued: none, for every draw before the move,
    since the one connector that declares any (harbor) does so only under `binary_reward`, a panel word the move
    brought. A workspace's bank-snippet asks go with their acks: each banked its version where it stands, and the
    kind has no sender since a prompt edit banks what it supersedes."""

    def declared_none(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "bank_partition":
            return False
        line["two_valued_observations"] = []
        return True

    _mend_lines(tree, "ledger.jsonl", declared_none)
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        lines = tree.lines(log)
        asked = {line["command_id"] for line in lines if line.get("kind") == _BANK_SNIPPET}
        if not asked:
            continue
        tree.write_lines(log, [line for line in lines if line.get("command_id") not in asked])
        tree.did["bank-snippet ask(s) dropped, their versions banked"] += len(asked)


# ---- 298bfa9a → 589e21a6: a round's walk ceiling counts the pool its races take; a bench files no scopes ----------

# The one sampler a race takes pool rows past its panel from (`potter/members.py::AdaptiveQueue.drawn`), by its knob.
_POOLED_PANEL = "optimization.nodes.adaptive_queue.config.sp_budget_round"


class _WalkCeilings:
    """One ledger's wirings, read in file order: each bounds its round's walks as the move does, off the bank its
    draw filed and the panel knob its resolved run stamped."""

    def __init__(self, ledger: Path, tree: StepTree) -> None:
        self._ledger = ledger
        self._campaign = ledger.parent.parent.parent.parent / "campaign.json"
        self._tree = tree
        self._bank_rows: int | None = None
        self._stamp: str | None = None

    def _asked_panel(self) -> int:
        """The panel the campaign's declaration asks a round for: its file holds the folded spec, whichever layer
        (a dataset's definition, the campaign's own) the stamp says laid it; a declaration without it refuses, and
        `ceiling`'s sum checks the value against the bound the old wiring filed."""
        held: Any = self._tree.json(self._campaign)["declaration"]["spec"]["loop"]
        for key in _POOLED_PANEL.split("."):
            if not isinstance(held, dict) or key not in held:
                raise StepRefusedError(self._ledger, f"a round panel laid by {self._stamp}, which no file here holds")
            held = held[key]
        return int(held)

    def ceiling(self, old: int) -> int:
        """The arms' walks and the parent's whole-panel read (`Selector.adopted_read`), as the old bound summed
        them, plus each pool row past the panel an arm's race may take (`_walk_ceiling`)."""
        if self._stamp is None:
            return old
        if self._bank_rows is None:
            raise StepRefusedError(self._ledger, "a wiring before any draw filed its bank")
        asked = self._asked_panel()
        panel, pool = min(asked, self._bank_rows), max(self._bank_rows - asked, 0)
        walks = old - panel
        if panel == 0 or walks < 0 or walks % panel:
            raise StepRefusedError(self._ledger, f"a round ceiling of {old} no walk of {panel}-cell panels sums to")
        return old + min(walks, pool)

    def mended(self, line: dict[str, Any]) -> bool:
        match line["record_type"]:
            case "bank_partition":
                self._bank_rows = len(line["search_ids"]) + len(line["bench_ids"]) + len(line["demo_ids"])
                return False
            case "resolved_run":
                self._stamp = line["read"]["laid"]["stamps"].get(_POOLED_PANEL)
                return False
            case "run_wiring":
                line["round_walk_cells_ceiling"] = self.ceiling(line.pop("round_cells_ceiling"))
                return True
            case "bench_scored":
                del line["bench"]["scopes"]
                return True
            case _:
                return False

    def forked(self, ledger: Path) -> _WalkCeilings:
        fork = copy.copy(self)
        fork._ledger = ledger
        return fork


def _walks_bound_their_pool(tree: StepTree) -> None:
    """A wiring files the ceiling of a round's walks, which now counts each pool row an arm's race may take past
    its panel; a bench reading files no per-benchmark scopes (it had no reader), on its line and its export."""
    _mend_ledgers(tree, "ledger.jsonl", lambda ledger: _WalkCeilings(ledger, tree))
    _mend_export_benches(tree, lambda _export, bench: bench.pop("scopes") is not _ABSENT)


# ---- 6af47ef7 → f61d4c93: money is the book's; a price says how it was read ----------------------------------------


def _price_as_read(price: dict[str, Any], where: Path) -> dict[str, Any]:
    """A price by how it was read: a bill the provider reported, our rate's price of a call none reported (who
    priced it unfiled), or neither. A reported bill below zero is kept as said, unread."""
    bill, rated = price.pop("cost_usd"), price.pop("rate_priced_usd")
    if bill is not None and rated is not None:
        raise StepRefusedError(where, "a price both billed and rate-priced")
    if bill is not None and bill < 0:
        return {**price, "read": "unread", "usd": None, "priced_by": None, "said": repr(bill)}
    read = "reported" if bill is not None else "rate_priced" if rated is not None else "unread"
    return {**price, "read": read, "usd": bill if bill is not None else rated, "priced_by": None, "said": None}


def _held(hold: dict[str, Any], **on: Any) -> dict[str, Any]:
    """*hold* as the move files it: what it is on, and the fields that say so, in the writer's order."""
    head = {key: hold[key] for key in ("record_type", "hold_id")}
    rest = {key: hold[key] for key in ("parent", "key_source", "bound", "resource", "node", "ledger")}
    filed = {"on": "account", "spawned": False, "job": None, "asked": {}} | on
    return head | {"on": filed.pop("on")} | rest | filed | {"timestamp": hold["timestamp"]}


class _BookLines:
    """What the account's ledgers hand its book: each cycle's claims, as the job holding it filed them, and each
    campaign root's ceiling, with what the operator asked of it."""

    def __init__(self) -> None:
        self.claimed: dict[Path, list[dict[str, Any]]] = {}

    def claim(self, account: Path, line: dict[str, Any], held_on: str) -> None:
        job = line["hold_id"]
        self.claimed.setdefault(account, []).append(
            _held(line, hold_id=f"{job}@{held_on}", on="cycle", parent=None, ledger=held_on, job=job)
        )

    def ceiling(self, account: Path, line: dict[str, Any], campaign: str, asked: dict[str, Any]) -> None:
        self.claimed.setdefault(account, []).append(
            _held(line, hold_id=campaign, on="campaign", ledger=campaign, asked=asked)
        )

    def spawners(self, account: Path) -> dict[str, list[tuple[str, str]]]:
        """Each job's cycles as its claims name them, in time order: where a run it spawned files its sends."""
        spawners: dict[str, list[tuple[str, str]]] = {}
        for claim in self.claimed.get(account, ()):
            if claim["on"] == "cycle":
                spawners.setdefault(claim["job"], []).append((claim["timestamp"], claim["ledger"]))
        return spawners


class _MoneyOnTheBook:
    """One ledger's money lines, read in file order: a send names its part of the call, whose bill the book holds;
    a replay's price says how it was read; a claim goes to the book, its holder kept; a ceiling goes to the book with
    what the operator asked of it, folded off the root's standing budgets."""

    def __init__(self, ledger: Path, tree: StepTree, book: _BookLines) -> None:
        self._ledger = ledger
        self._account = _account_of(tree, ledger)
        self._book = book
        self._parts: Counter[str] = Counter()
        self._asked: dict[str, Any] = {}

    def held(self, line: dict[str, Any]) -> bool | None:
        """A claim (drawn on its campaign's ceiling) leaves its holder here; a ceiling (drawn on nothing) leaves."""
        held_on = _held_on(self._account, self._ledger)
        if line["parent"] is None:
            campaign = _held_on(self._account, self._ledger.parent.parent.parent.parent)
            self._book.ceiling(self._account, line, campaign, dict(self._asked))
            return None
        self._book.claim(self._account, line, held_on)
        job = line["hold_id"]
        holder = _held(line, on="cycle", parent=None, bound={}, ledger=None, job=job)
        line.clear()
        line |= holder
        return True

    def sent(self, line: dict[str, Any]) -> None:
        """A send's part of its call, at its run's kind; its root filing names no kind (its spawned hold's)."""
        bill = line["money"]
        hold = bill["hold_id"]
        line["money"] = {
            "record_type": "sent",
            "hold_id": hold,
            "part": self._parts[hold],
            "kind": bill["price"]["kind"],
        }
        self._parts[hold] += 1
        if (filing := line["root_filing"]) is not None:
            filing["kind"] = None

    def mended(self, line: dict[str, Any]) -> bool | None:
        match line["record_type"]:
            case "hold":
                return self.held(line)
            case "standing_budget":
                self._asked |= line.pop("asked")
                return True
            case "token_usage" if line["money"].get("record_type") == "bill":
                self.sent(line)
                return True
            case "token_usage":
                line["money"] = _price_as_read(line["money"], self._ledger)
                return True
            case _:
                return False

    def forked(self, ledger: Path) -> _MoneyOnTheBook:
        fork = copy.deepcopy(self)
        fork._ledger, fork._book = ledger, self._book
        return fork


def _job_ids(tree: StepTree) -> set[str]:
    """Every job the box filed, by its file's name: live, ended or refused."""
    return {path.stem for path in tree.files(f"{_JOBS}/*.json", f"{_JOBS}/ended/*.json", f"{_JOBS}/refused/*.json")}


def _spawner_ledger(spawners: dict[str, list[tuple[str, str]]], hold: dict[str, Any], book: Path) -> str:
    """The cycle the spawning job held when it spawned *hold*'s run: its last claim filed by then, else its first."""
    claims = spawners.get(hold["parent"], [])
    before = [ledger for stamp, ledger in claims if stamp <= hold["timestamp"]]
    if not claims:
        raise StepRefusedError(book, f"spawned run {hold['hold_id']}'s spawner {hold['parent']} claims no cycle")
    return before[-1] if before else claims[0][1]


def _book_translated(
    tree: StepTree, book: Path, lines: list[dict[str, Any]], money: _BookLines
) -> list[dict[str, Any]]:
    """The book's own lines as the move files them, the account's claims and ceilings merged in by their time."""
    jobs, spawners = _job_ids(tree), money.spawners(book.parent)
    parts: Counter[str] = Counter()
    kept: list[dict[str, Any]] = []
    for line in lines:
        match line["record_type"]:
            case "hold" if line["hold_id"] in jobs and line["parent"] is not None and line["resource"] is not None:
                kept.append(_held(line, ledger=_spawner_ledger(spawners, line, book), spawned=True))
                tree.did["spawned run hold(s) filed on their spawner's ledger"] += 1
            case "hold":
                kept.append(_held(line))
            case "bill":
                price = _price_as_read(line["price"], book)
                kept.append({**line, "part": parts[line["hold_id"]], "price": price})
                parts[line["hold_id"]] += 1
            case "lapse":
                kept.append({"record_type": "release", "hold_id": line["hold_id"], "timestamp": line["timestamp"]})
                tree.did["lapse(s) filed as releases"] += 1
            case _:
                kept.append(line)
    moved = sorted(money.claimed.get(book.parent, ()), key=lambda hold: str(hold["timestamp"]))
    tree.did["claim(s) and ceiling(s) moved onto the book"] += len(moved)
    return _merged(kept, moved)


def _stops_meter_replays_alone(tree: StepTree) -> None:
    """A tombstone's banked stop meters only its replays: its sends' bills are the book's. A stop that spent or
    metered anything refuses, since its replays' share cannot be told from its sends'."""
    for ledger in tree.files(*(f"{ws}/.workspace/events.jsonl" for ws in _WORKSPACES)):
        lines = tree.lines(ledger)
        stops = [stop for line in lines if line.get("record_type") == "tombstone" for stop in line.get("stops", ())]
        for stop in stops:
            spent, metered = stop.pop("spent"), stop.pop("metered")
            if spent or any(budget for budget in metered.values()):
                raise StepRefusedError(
                    ledger, "a deleted cycle's meter, which no step can split into sends and replays"
                )
            stop["replays_metered"] = metered
        if stops:
            tree.write_lines(ledger, lines)
            tree.did["tombstone stop(s) metering replays alone"] += len(stops)


def _money_is_the_books(tree: StepTree) -> None:
    """The account's book holds a call's bill alone (its ledger line names the part), each cycle's claim (its ledger
    keeps the holder) and each campaign's ceiling with what was asked of it; a hold says what it is on, a spawned
    run's names its spawner's ledger, a lapse is a release, and a price says how it was read."""
    money = _BookLines()
    _mend_ledgers(tree, "ledger.jsonl", lambda ledger: _MoneyOnTheBook(ledger, tree, money))
    for book in tree.files("projects/*/charges.jsonl"):
        tree.write_lines(book, _book_translated(tree, book, tree.lines(book), money))
        tree.did["book(s) carried"] += 1
    _stops_meter_replays_alone(tree)


# ---- bed2839e → c88d15d3: x25 limits, a cycle's holder is its claim on the book ----------------------------------


def _limits_are_holds(tree: StepTree) -> None:
    """`charges.jsonl` becomes `charge_book.jsonl`; a ledger's holder line goes, since the book's claim of the cycle
    names its holder, and the ledger becomes `cycle_ledger.jsonl`. A book's lock goes with its name, held over a
    book never written included."""
    _mend_lines(tree, "ledger.jsonl", lambda _ledger, line: None if line["record_type"] == "hold" else False)
    _renamed_ledgers(tree, "ledger.jsonl", "cycle_ledger.jsonl")
    for book in tree.files("projects/*/charges.jsonl"):
        _renamed_book(tree, book, "charge_book.jsonl", tree.lines(book), ledger=("ledger.jsonl", "cycle_ledger.jsonl"))
    for lock in tree.files("projects/*/.charges.jsonl.lock"):
        tree.remove(lock)
        tree.did["lock(s) of a book never written removed"] += 1


# ---- c88d15d3 → 547f0284: x25 boxlog, a job is the fold of its lines in one box log --------------------------------

_JOBS = "jobs"
# A v0.9.1 job file's every field; one it does not name refuses.
_JOB_FIELDS = frozenset(
    {
        "job_id",
        "user_id",
        "principal_id",
        "workspace",
        "hop",
        "holder",
        "stage",
        "created_at",
        "started_at",
        "released_at",
        "code_revision",
        "admitted_at",
        "producer_id",
    }
)


def _job_lines(tree: StepTree, path: Path, refusal: object) -> Iterator[dict[str, Any]]:
    """A job file's history as box lines: asked, admitted, started, ended; an unreleased one ended at its last stamp
    (`land` walks no step past a live producer)."""
    job = tree.json(path)
    if not isinstance(job, dict) or (unnamed := set(job) - _JOB_FIELDS):
        raise StepRefusedError(path, f"a job file with field(s) no step names: {sorted(unnamed) if job else job!r}")
    job_id = job["job_id"]
    yield {
        "event": "asked",
        **{key: job[key] for key in ("job_id", "user_id", "principal_id", "workspace", "hop", "holder")},
        "stage": "queued" if job["stage"] == "queued" else "starting",
        **{key: job[key] for key in ("created_at", "producer_id", "code_revision")},
    }
    if job.get("admitted_at") is not None:
        yield {"event": "admitted", "job_id": job_id, "at": job["admitted_at"]}
    if job.get("started_at") is not None:
        yield {"event": "started", "job_id": job_id, "at": job["started_at"]}
    ended = job["released_at"]
    if ended is None:
        ended = job.get("started_at") or job.get("admitted_at") or job["created_at"]
        tree.did["unreleased job(s) with no live process ended at their last stamp"] += 1
    yield {"event": "ended", "job_id": job_id, "at": ended, "refusal": refusal}


def _jobs_are_box_lines(tree: StepTree) -> None:
    """Every job file (live, ended) becomes its lines in `jobs/box.jsonl`, its refusal on its ended line, and each
    periodic step's unswept faults a `step_passed` line; the live-jobs index, the queued asks of ended jobs and the
    landing marker go, each counted."""
    jobs = tree.home / _JOBS
    refusals = {path.stem: tree.json(path) for path in tree.files(f"{_JOBS}/refused/*.json")}
    lines: list[dict[str, Any]] = []
    docs = tree.files(f"{_JOBS}/*.json", f"{_JOBS}/ended/*.json")
    for path in sorted(docs, key=lambda path: (str(tree.json(path).get("created_at")), path.stem)):
        lines += _job_lines(tree, path, refusals.pop(path.stem, None))
        tree.did["job file(s) folded into box lines"] += 1
    if refusals:
        raise StepRefusedError(jobs / "refused" / f"{sorted(refusals)[0]}.json", "a refusal whose job file is gone")
    for path in tree.files(f"{_JOBS}/unswept/*.json"):
        lines.append({"event": "step_passed", "step": path.stem, "faults": tree.json(path)})
        tree.did["unswept step(s) filed as their last pass"] += 1
    asked = {line["job_id"] for line in lines if line["event"] == "asked"}
    for path in tree.files(f"{_JOBS}/queued/*.json"):
        if path.stem not in asked:
            raise StepRefusedError(path, "a queued ask whose job file is gone")
        tree.did["queued ask(s) of ended jobs dropped"] += 1
    box = jobs / "box.jsonl"
    if box in tree.files(f"{_JOBS}/box.jsonl"):
        raise StepRefusedError(box, "a box log beside the job files it would replace")
    tree.write_lines(box, lines)
    for path in tree.files(
        f"{_JOBS}/*.json", f"{_JOBS}/ended/*", f"{_JOBS}/refused/*", f"{_JOBS}/queued/*", f"{_JOBS}/unswept/*"
    ):
        tree.remove(path)
    for marker in tree.files(f"{_JOBS}/.live-jobs", f"{_JOBS}/..live-jobs.lock", f"{_JOBS}/.landing"):
        tree.remove(marker)
        tree.did["job index and landing marker(s) dropped"] += 1


# ---- fc303fdb → 1f3028dd: x26 limits2, every limit is a line on the one book --------------------------------------


def _account_of(tree: StepTree, ledger: Path) -> Path:
    """The account whose book a ledger's money is on: its workspace's, an inner tree's tenant's."""
    parts = ledger.relative_to(tree.home).parts
    return tree.home / "projects" / (parts[1] if parts[0] == "projects" else parts[2])


def _held_on(account: Path, ledger: Path) -> str:
    """A ledger as the account's book names it (`ChargeBook.held_on`)."""
    return PurePosixPath(Path(os.path.relpath(ledger, account))).as_posix()


def _claimant(claims: list[tuple[str, str]], at: str, ledger: Path) -> str:
    """The job holding a cycle when a replay was filed on it: its last claim filed by then, else its first."""
    before = [job for stamp, job in claims if stamp <= at]
    if before:
        return before[-1]
    if claims:
        return claims[0][1]
    raise StepRefusedError(ledger, "a replay on a cycle no claim on the book names")


def _replay_meters(tree: StepTree, book: Path, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each replay the account's ledgers filed with its price, as the book's `replay_metered` line under the hold of
    the job that held its cycle, merged into the book by its time."""
    account = book.parent
    claims: dict[str, list[tuple[str, str]]] = {}
    for line in lines:
        if line.get("record_type") == "hold" and line.get("on") == "cycle":
            claims.setdefault(line["ledger"], []).append((line["timestamp"], line["job"]))
    meters: list[dict[str, Any]] = []
    for ledger in _ledgers(tree, "cycle_ledger.jsonl"):
        if _account_of(tree, ledger) != account:
            continue
        held_on = _held_on(account, ledger)
        on_ledger = claims.get(held_on, [])
        for line in tree.lines(ledger):
            if line.get("record_type") != "token_usage" or "record_type" in line["money"]:
                continue
            stamp = line["timestamp"]
            meters.append(
                {
                    "record_type": "replay_metered",
                    "hold_id": _claimant(on_ledger, stamp, ledger),
                    "ledger": held_on,
                    "price": line["money"],
                    "timestamp": stamp,
                }
            )
    tree.did["replay(s) metered on the book"] += len(meters)
    return _merged(lines, sorted(meters, key=lambda meter: str(meter["timestamp"])))


def _merged(lines: list[dict[str, Any]], meters: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """*meters* (in time order) each before the first book line filed after it; the book's own order kept."""
    merged: list[dict[str, Any]] = []
    waiting = iter(meters)
    meter = next(waiting, None)
    for line in lines:
        while meter is not None and str(meter["timestamp"]) < str(line["timestamp"]):
            merged.append(meter)
            meter = next(waiting, None)
        merged.append(line)
    return [*merged, *([] if meter is None else [meter]), *waiting]


def _tombstones_meter_no_replays(tree: StepTree) -> None:
    """A tombstone's banked stops lose their replay meters: a replay's meter is the book's. One that metered a replay
    refuses, its prices gone with its deleted ledger."""
    for ledger in tree.files(*(f"{ws}/.workspace/events.jsonl" for ws in _WORKSPACES)):
        lines = tree.lines(ledger)
        moved = False
        for line in lines:
            for stop in line.get("stops", ()) if line.get("record_type") == "tombstone" else ():
                if stop.pop("replays_metered", {}):
                    raise StepRefusedError(ledger, "a deleted cycle's replay meter, which no step can price per replay")
                moved = True
        if moved:
            tree.write_lines(ledger, lines)
            tree.did["workspace ledger(s) whose tombstones meter no replays"] += 1


def _grants_on_the_book(tree: StepTree) -> None:
    """Each account's coupon (`grant.json`) filed on its book as the `granted` line every coupon read takes."""
    for grant in tree.files("projects/*/grant.json"):
        book = grant.parent / "money_book.jsonl"
        lines = tree.lines(book) if tree.files(book.relative_to(tree.home).as_posix()) else []
        coupon = tree.json(grant)
        since = coupon["granted_at"]
        granted = {"record_type": "granted", "face": coupon["face"], "since": since, "timestamp": since}
        tree.write_lines(book, [*lines, granted])
        tree.did["coupon grant(s) filed on the book"] += 1


def _every_limit_on_the_book(tree: StepTree) -> None:
    """`charge_book.jsonl` becomes `money_book.jsonl` with each replay's meter and its coupon on it, a ledger
    `cycle_ledger.jsonl` becomes `cycle_events.jsonl`, and a tombstone meters no replay."""
    for book in tree.files("projects/*/charge_book.jsonl"):
        metered = _replay_meters(tree, book, tree.lines(book))
        _renamed_book(tree, book, "money_book.jsonl", metered, ledger=("cycle_ledger.jsonl", "cycle_events.jsonl"))
    _grants_on_the_book(tree)
    _renamed_ledgers(tree, "cycle_ledger.jsonl", "cycle_events.jsonl")
    _tombstones_meter_no_replays(tree)


# ---- 1f3028dd → 4c572343: x26 money3, a replay's price is filed once, on the book ---------------------------------


def _replays_named_by_id(tree: StepTree) -> None:
    """Each replay's ledger line names its book meter by a `replay_id` in place of its price, paired in order per
    ledger with price checked; a root filing loses its kind. A ledger replay with no meter refuses."""
    books = {book.parent: tree.lines(book) for book in tree.files("projects/*/money_book.jsonl")}
    unpaired: dict[tuple[Path, str], list[dict[str, Any]]] = {}
    for account, lines in books.items():
        for line in lines:
            if line.get("record_type") == "replay_metered":
                unpaired.setdefault((account, line["ledger"]), []).append(line)
    for ledger in _ledgers(tree, "cycle_events.jsonl"):
        account = _account_of(tree, ledger)
        held_on = _held_on(account, ledger)
        meters = unpaired.get((account, held_on), [])
        lines = tree.lines(ledger)
        moved = False
        for line in lines:
            if line.get("record_type") != "token_usage":
                continue
            if (filing := line.get("root_filing")) is not None and "kind" in filing:
                del filing["kind"]
                moved = True
            price = line["money"]
            if "record_type" in price:
                continue
            if not meters:
                raise StepRefusedError(ledger, f"a replay at {line['timestamp']} with no meter on the account's book")
            meter = meters.pop(0)
            if meter["price"] != price:
                raise StepRefusedError(ledger, f"a replay at {line['timestamp']} priced unlike its book meter")
            meter["replay_id"] = stable_hash([held_on, meter["timestamp"], line["timestamp"]], length=32)
            line["money"] = {"record_type": "replayed", "replay_id": meter["replay_id"], "kind": price["kind"]}
            tree.did["replay(s) paired with their book meter"] += 1
            moved = True
        if moved:
            tree.write_lines(ledger, lines)
    for (_account, held_on), meters in unpaired.items():
        for meter in meters:
            # A deleted run's meter: no ledger line names it.
            meter["replay_id"] = stable_hash([held_on, meter["timestamp"]], length=32)
            tree.did["meter(s) of a deleted run's replays named"] += 1
    for account, lines in books.items():
        tree.write_lines(account / "money_book.jsonl", lines)


# ---- 4c572343 → a7051508: x26 worker and fork, the command rides the ask; a fork is its mint and supersede ---------


def _commands_ride_the_ask(tree: StepTree) -> None:
    """A box log's asked line names its command (none, for a launch from before), a queued line its job alone, an
    admitted and a landed line what was granted (none filed then); a ledger's `fork_cut` decision goes, its fork the
    mint and the supersede already filed. A queued launch still waiting refuses."""
    for box in tree.files(f"{_JOBS}/box.jsonl"):
        lines = tree.lines(box)
        ended = {line["job_id"] for line in lines if line.get("event") == "ended"}
        for line in lines:
            match line.get("event"):
                case "asked":
                    line.setdefault("command", None)
                case "queued":
                    if line["job_id"] not in ended:
                        raise StepRefusedError(box, f"job {line['job_id']} waits queued: let it run or withdraw it")
                    line.pop("ask", None)
                case "admitted" | "landed":
                    line.setdefault("granted", None)
        tree.write_lines(box, lines)
        tree.did["box log line(s) carried"] += len(lines)
    _mend_lines(tree, "cycle_events.jsonl", _no_fork_cut)


def _no_fork_cut(_ledger: Path, line: dict[str, Any]) -> bool | None:
    """A `fork_cut` decision drops (its fork the mint and the supersede already filed); every other line stands."""
    return None if line["record_type"] == "decision" and line["kind"] == "fork_cut" else False


# ---- 8c7e1a0b → 125c9866: S2a arm spend, a send names the arm whose pass it is, a root filing its host pass; -------
# ---- an origin leaves its reply form to the scorer                                                          -------


def _sends_name_their_arm(tree: StepTree) -> None:
    _mend_lines(tree, "cycle_events.jsonl", _arm_unknown)
    _origins_leave_the_form_to_the_scorer(tree)


def _arm_unknown(_ledger: Path, line: dict[str, Any]) -> bool | None:
    """A token row names no arm, and its root filing no host pass: filed before they were, which is unknown."""
    if line["record_type"] != "token_usage":
        return False
    line["arm"] = None
    if (filing := line["root_filing"]) is not None:
        filing |= {"role": None, "arm": None}
    return True


# The line v0.9.0's check-in appends to a closed bank's answer_format: the scorer's laid form enumerates it again.
_V090_LABELS_LINE = "Choose exactly one of these labels: "
# Frozen at 8c7e1a0b's code (`datasets/prompts.py`'s held form): the origin's file and the prompt field its reply form
# rode; the scorer the install's `defaults.yaml` gave an account dataset; every matcher a per-sample formula calls, and
# those stating a form (`matchers.py::reply_form`); the phase walks beside `default` (`PHASE_PIPELINES`).
_ORIGIN_YAML, _ANSWER_FORMAT = "origin.yaml", "answer_format"
_DEFAULT_SCORING = "label_match(predicted, ground_truth)"
_FORM_MATCHERS = frozenset(
    {
        "aime_match",
        "blocksworld_plan_match",
        "em_match",
        "gsm8k_match",
        "label_match",
        "list_rr",
        "math_match",
        "meeting_plan_match",
    }
)
_MATCHERS = _FORM_MATCHERS | {"fields_match", "rr"}
_PHASE_WALKS = ("run_init", "initial_population")
# The nodes whose connector template bears a prompt (`termnorm.py`'s `node_templates`, laid under a declared node by
# `authored.py::with_node_templates`), by connector.
_PROMPTED_TEMPLATES = {"termnorm": frozenset({"llm_only"})}


def _scored_form_node(tree: StepTree, origin: Path) -> str | None:
    """The node an account origin's reply form is laid on, read off its own `dataset.yaml` over the install's default
    scorer alone (an account dataset lies under no family): ``None`` where none is defined, its scorer states no form,
    the node is excluded, or only its backend's graph names it (unproven, as the held form read it)."""
    if not (definition := origin.with_name("dataset.yaml")).is_file():
        return None
    layer = parse_yaml(tree.read(definition)) or {}
    campaign = layer.get("campaign") or {} if isinstance(layer, dict) else None
    pipeline = layer.get("pipeline") or {} if isinstance(layer, dict) else None
    if not isinstance(campaign, dict) or not isinstance(pipeline, dict):
        raise StepRefusedError(origin, "its definition does not read: a section is no mapping")
    scoring = campaign.get("scoring", _DEFAULT_SCORING)
    if isinstance(scoring, dict):
        if (matcher := scoring.get("matcher")) is not None and matcher not in _MATCHERS:
            raise StepRefusedError(origin, f"its definition does not read: no matcher {matcher!r}")
        scoring = scoring.get("per_sample") if matcher is None else f"{matcher}(predicted, ground_truth)"
    called = {
        node.func.id
        for node in (ast.walk(ast.parse(scoring, mode="eval")) if isinstance(scoring, str) and scoring else ())
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _MATCHERS
    }
    if len(called) != 1 or not called <= _FORM_MATCHERS:
        return None
    nodes = pipeline.get("nodes") or {}
    walks = {str(name): [str(n) for n in steps or []] for name, steps in (pipeline.get("pipelines") or {}).items()}
    chain = walks.get("default", [str(node) for node in nodes])
    phased = {node for walk in _PHASE_WALKS for node in walks.get(walk, ())}
    fired = {node for node, block in nodes.items() if isinstance(block, dict) and block.get("fired_on")}
    if not chain or (phased | fired) - set(chain):
        return None
    last, templated = nodes.get(chain[-1]), _PROMPTED_TEMPLATES.get(str(pipeline.get("connector")), frozenset())
    prompted = (chain[-1] in templated and chain[-1] in nodes) or (isinstance(last, dict) and "prompt_info" in last)
    scored = chain[-1] if prompted else None
    return None if scored in (campaign.get("exclude_nodes") or ()) else scored


def _origins_leave_the_form_to_the_scorer(tree: StepTree) -> None:
    """A workspace origin's reply form on the node its scorer's is laid on (`_scored_form_node`) ends that node's
    instruction, less v0.9.0's labels line; one whose node only its backend's graph names stays, read unproven."""
    for path in tree.files(*(f"{workspace}/datasets/**/{_ORIGIN_YAML}" for workspace in _WORKSPACES)):
        origin = parse_yaml(tree.read(path)) or {}
        if not isinstance(origin, dict) or not all(isinstance(fields, dict) for fields in origin.values()):
            raise StepRefusedError(path, "it does not map each node name to its starting prompt")
        if not any(_ANSWER_FORMAT in fields for fields in origin.values()):
            continue
        if (scored := _scored_form_node(tree, path)) is None:
            continue
        fields = origin.get(scored, {})
        if (said := fields.pop(_ANSWER_FORMAT, None)) is None:
            continue
        if not isinstance(said, str) or not isinstance(instruction := fields.get("instruction", ""), str):
            raise StepRefusedError(path, f"node {scored!r} holds a {_ANSWER_FORMAT} or instruction that is no text")
        lines = said.rstrip().splitlines()
        if lines and lines[-1].startswith(_V090_LABELS_LINE):
            lines.pop()
            tree.did[f"origin(s) dropped the labels line v0.9.0 appended to their {_ANSWER_FORMAT}"] += 1
        if kept := "\n".join(lines).strip():
            tree.did[f"origin(s) moved their {_ANSWER_FORMAT} into the instruction"] += 1
        if joined := "\n\n".join(text for text in (instruction.rstrip(), kept) if text):
            fields["instruction"] = joined
        tree.write(path, yaml_text(origin).encode("utf-8"))


# ---- 9bc56f87 → 29d8a752: the adopted's re-read is named for what it holds -----------------------------------------


def _adopted_reads_named(tree: StepTree) -> None:
    """An archive answer filed as the round's ``parent`` read was the adopted's re-read (wb1-election's bar):
    the role names it. Run data is wiped at this landing, so the archive is all that holds the old word."""
    for cells in _archived(tree, _CELL_FILES):
        rows = tree.lines(cells)
        renamed = [row for row in rows if row.get("role") == "parent"]
        for row in renamed:
            row["role"] = "adopted"
        if renamed:
            tree.did["archive answer(s) filed as the adopted's re-read"] += len(renamed)
            tree.write_lines(cells, rows)


# ---- 125c9866 → c7125c2e: a cell states how its reply was asked ----------------------------------------------------


def _cells_state_how_their_reply_was_asked(tree: StepTree) -> None:
    """Each archive cell that answered states the slot it was asked to answer in alone, else ``""``, read off the
    last call of the configuration it files (the chain's last, which scoring reads). An errored cell is never graded,
    so it states none, as at its birth."""
    for cells in _archived(tree, _CELL_FILES):
        rows = tree.lines(cells)
        slots: dict[str, str] = {}
        for row in rows:
            if row.get("error_category") is not None:
                tree.did["errored archive cell(s) left stating none"] += 1
                continue
            if (key := row["config_key"]) not in slots:
                slots[key] = _asked_slot(tree, cells, key)
            row["pipeline_data"] = {**(row["pipeline_data"] or {}), "reply_slot": slots[key]}
            tree.did["archive cell(s) asked in one JSON slot" if slots[key] else "archive cell(s) asked otherwise"] += 1
        tree.write_lines(cells, rows)


def _asked_slot(tree: StepTree, cells: Path, key: str) -> str:
    config = cells.parent.parent / "configs" / f"{key}.json"
    if _config_key_of(config.name) != key or not config.is_file():
        raise StepRefusedError(cells, f"a cell files under configuration {key!r}, which no config file describes")
    chain = tree.json(config)["node_configs"]
    # Raw, as `pipeline_schema.py::reply_slot` read the call at this key: one answer field, a reply not asked as text,
    # and a schema the call lays (else the backend's declared one, which no file holds).
    call = chain[-1][1] if chain and isinstance(chain[-1], list) and len(chain[-1]) == 2 else None
    if not isinstance(call, dict):
        raise StepRefusedError(config, "its last call does not read: no chain, or a call that is no mapping")
    if len(slots := list(call.get("answer_fields") or [])) != 1 or call.get("response_format") == "text":
        return ""
    if not (isinstance(schema := call.get("output_schema"), dict) and schema):
        raise StepRefusedError(config, "its last call answers in one slot only on a schema its backend declared")
    return str(slots[0])


def _inner_trees_wiped(tree: StepTree) -> None:
    """Every inner tree the key it leaves wrote was named by a hash beside its owner.json: the run data it holds is
    wiped, never renamed, so each goes whole, named."""
    for path in tree.files(".inner/**"):
        tree.remove(path)
    for inner in sorted((tree.home / ".inner").glob("*")):
        rmtree_robust(inner)
        tree.did[f"inner tree {inner.name} wiped"] += 1


# ---- s2 holders: a job's slot is its holder's value; a cycle's hold is its job's claim ----------------------------------

_SLOT_OF = {"inner_run": "spawner", "embedded_run": "host", "campaign_launch": "machine"}
_SLOTLESS = frozenset({"scoring_pass", "paid_call"})


def _s2_holders(tree: StepTree) -> None:
    """Each box log asked line's holder states its slot, by its own kind: an inner run's its spawner's, an embedded
    run's its host's, a campaign launch's the machine's; a pass and a paid call stand. Any other kind refuses. Each
    cycle's producer and pass lock file goes, counted."""
    for box in tree.files(f"{_JOBS}/box.jsonl"):
        lines = tree.lines(box)
        for line in lines:
            if line.get("event") != "asked" or (kind := line["holder"]["kind"]) in _SLOTLESS:
                continue
            if (slot := _SLOT_OF.get(kind)) is None:
                raise StepRefusedError(box, f"job {line['job_id']}'s holder is a {kind!r}, which names no slot")
            line["holder"] |= {"kind": "campaign_launch", "slot": slot}
            tree.did[f"box log {kind} holder(s) re-kinded onto the {slot}'s slot"] += 1
        tree.write_lines(box, lines)
    # A cycle's hold is its job's claim: its lock files go (each taker held a producer token, which `land` refuses on).
    for lock in _ledgers(tree, "producer.lock") + _ledgers(tree, "pass.lock"):
        tree.remove(lock)
        tree.did[f"cycle {lock.name}(s) removed: a hold is its job's claim"] += 1


# ---- 92fefb1c → 476996b6: a close files no origin-panel cells ---------------------------------------------------------


def _closes_file_no_panel(tree: StepTree) -> None:
    """A close's `panel_cells` goes: the origin panel has read no cell since wb1-election, so each one filed is
    empty. A close holding one refuses, named: its rows are no arm's."""

    def panel_dropped(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "round_closed":
            return False
        if line.pop("panel_cells"):
            raise StepRefusedError(ledger, f"round {line['round']}'s close files origin-panel cells")
        return True

    _mend_lines(tree, "cycle_events.jsonl", panel_dropped)


# ---- 476996b6 → 2e00b613: a round's advance and stall are its election's ----------------------------------------


def _stall_is_the_elections(tree: StepTree) -> None:
    """A close's panel reading drops its `advance` (the election's ending on its crown derives it), hands its
    `stall` to the election and is the close's `origin_panel` itself. A close with no election refuses, named: its
    stall has no home."""

    def stall_moved(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "round_closed":
            return False
        line["origin_panel"] = reading = line["origin_panel"]["reading"]
        del reading["advance"]
        if line["election"] is None:
            raise StepRefusedError(ledger, f"round {line['round']}'s close stalls on no election")
        line["election"]["stall"] = reading.pop("stall")
        return True

    _mend_lines(tree, "cycle_events.jsonl", stall_moved)


# ---- an install's optimizer manifest is carried by its lines, never re-emitted --------------------------------------

_ROW_KEY = re.compile(r"(?P<indent> +)(?P<key>[\w-]+):[^\r\n]*(?:\r?\n)?")


class _ManifestLines:
    """An install's optimizer manifest as its lines, each block-style key under `nodes` found by its path from its row
    down: a row is a key under `nodes`, a key's depth its indent's. An edit rewords one key's line or adds lines under
    it, at its indent and line ending, or drops a one-line key, and moves no other byte (the comments are its
    operator's). An edit naming a key no line holds does nothing, which `_carry_manifests`' proof then refuses."""

    def __init__(self, file: Path, text: str) -> None:
        self.file = file
        self._lines = text.splitlines(keepends=True)
        self._eol = "\r\n" if "\r\n" in text else "\n"
        self._at: dict[tuple[Any, ...], int] = {}
        inside, path = False, list[tuple[int, str]]()
        for at, line in enumerate(self._lines):
            if line[:1] not in (" ", "#", "\r", "\n"):
                inside, path = line.startswith("nodes:"), []
            elif inside and (key := _ROW_KEY.fullmatch(line)) is not None:
                depth = len(key["indent"])
                path = [*(above for above in path if above[0] < depth), (depth, key["key"])]
                self._at.setdefault(tuple(name for _, name in path), at)

    def reworded(self, path: tuple[Any, ...], was: re.Pattern[str], now: str | Callable[[re.Match[str]], str]) -> None:
        """The key line at *path* with its first *was* reading *now*."""
        if (at := self._at.get(path)) is not None:
            self._lines[at] = was.sub(now, self._lines[at], count=1)

    def under(self, path: tuple[Any, ...], *made: str) -> None:
        """*made* on lines of their own under the key line at *path*, at its indent and line ending."""
        if (at := self._at.get(path)) is None:
            return
        line = self._lines[at]
        indent = line[: len(line) - len(line.lstrip(" "))]
        if eol := line[len(line.rstrip("\r\n")) :]:
            self._lines[at] = line + "".join(f"{indent}{said}{eol}" for said in made)
        else:  # the file's last line, ended by nothing: neither is the last line made
            self._lines[at] = line + "".join(f"{self._eol}{indent}{said}" for said in made)

    def opened(self, path: tuple[Any, ...], *made: str) -> None:
        """The key line at *path*, an empty flow mapping (`config: {}`), opened into *made* on lines of its own under
        it, one indent deeper."""
        if (at := self._at.get(path)) is None:
            return
        line = self._lines[at]
        indent = line[: len(line) - len(line.lstrip(" "))]
        eol = line[len(line.rstrip("\r\n")) :]
        head = re.sub(r":\s*\{\s*\}\s*$", ":", line.rstrip("\r\n"))
        self._lines[at] = head + "".join(f"{eol or self._eol}{indent}  {said}" for said in made) + eol

    def dropped(self, path: tuple[Any, ...]) -> None:
        """The key line at *path* gone; a key spanning lines below it leaves them, which the proof then refuses."""
        if (at := self._at.get(path)) is not None:
            self._lines[at] = ""

    def line(self, path: tuple[Any, ...]) -> str:
        """The key line at *path*; no line holds it: empty."""
        return "" if (at := self._at.get(path)) is None else self._lines[at]

    @property
    def text(self) -> str:
        return "".join(self._lines)


def _carry_manifests(
    tree: StepTree, carry: Callable[[dict[Any, Any], _ManifestLines], Counter[str]], *, cannot: str
) -> None:
    """Each install's optimizer manifest that holds rows through *carry*, which edits its parsed rows to what they now
    say and its lines to say so, and counts what it moved by what it did; a switch holds no rows. Only a moved file is
    written, so a second walk writes nothing, and one whose edited lines do not read as exactly the edited rows
    refuses, named, with what it *cannot* place."""
    for path in tree.files("optimizers/*/pipeline.yaml"):
        text = tree.read(path).decode("utf-8")
        try:
            held = parse_yaml(text)
        except ValueError as unread:
            raise StepRefusedError(path, f"not YAML: {unread}") from unread
        rows = held.get("nodes") if isinstance(held, dict) else None
        lines = _ManifestLines(path, text)
        if not isinstance(rows, dict) or not (moved := carry(rows, lines)):
            continue
        try:
            proven = parse_yaml(lines.text) == held
        except ValueError:
            proven = False
        if not proven:
            raise StepRefusedError(path, cannot)
        tree.write(path, lines.text.encode("utf-8"))
        tree.did.update(moved)


def _row_config(rows: dict[Any, Any], node: str) -> dict[Any, Any]:
    """Row *node*'s `config` mapping, edited in place; an empty one of no row's where it holds none."""
    row = rows.get(node)
    config = row.get("config") if isinstance(row, dict) else None
    return config if isinstance(config, dict) else {}


# ---- window-c: a close files the statistic its selector's bar crowns on ---------------------------------------------

# The statistics a crown on which IS the advance, from the key this step enters on (`CONFIDENCE_CROWNS` then).
_CONFIDENCE_CROWNS = frozenset({"sign_test", "e_process"})


class _CrownedOn:
    """One ledger's closes as its `round_winner` decisions precede them (a round's decisions flush before its close):
    each close's election takes its round's `bar.statistic`, none where no selector's bar decided it, and each decision
    states the parent it pooled, which none did. A close past the origin a ledger of `round_winner`s holds none for
    refuses, named. A crown on a confidence statistic takes none either: the key the step leaves read every crown's
    advance on its interval and filed the close's `stall` from that, so the close goes on reading as it was filed."""

    def __init__(self, ledger: Path, bars: dict[int, str] | None = None) -> None:
        self._ledger = ledger
        self._bars: dict[int, str] = {} if bars is None else bars

    def mended(self, line: dict[str, Any]) -> bool:
        if line["record_type"] == "decision" and line["kind"] == "round_winner":
            self._bars[line["round"]] = line["inputs"]["bar"]["statistic"]
            line["inputs"]["parent"] = None
            return True
        if line["record_type"] != "round_closed":
            return False
        rnd = line["round"]
        if self._bars and rnd > 0 and rnd not in self._bars:
            raise StepRefusedError(self._ledger, f"round {rnd}'s close follows no `round_winner` decision")
        bar = self._bars.get(rnd)
        line["election"]["crowned_on"] = None if bar in _CONFIDENCE_CROWNS else bar
        return True

    def forked(self, ledger: Path, /) -> _CrownedOn:
        return _CrownedOn(ledger, dict(self._bars))


def _closes_file_their_bar(tree: StepTree) -> None:
    _mend_ledgers(tree, "cycle_events.jsonl", _CrownedOn)


# ---- window-c: the race's switch names the statistic it stops on ----------------------------------------------------

_EPSILON_STOP = "epsilon_stop"
_STOPS_ON = {True: "p_best", False: "off"}


def _stops_on(held: object) -> int:
    """Each `_EPSILON_STOP` an overlay under *held* declares, as the `stops_on` it meant (on: ``p_best``, off:
    ``off``), and each stamp keyed by the knob's path re-keyed, in place; how many moved."""
    if isinstance(held, list):
        return sum(_stops_on(item) for item in held)
    if not isinstance(held, dict):
        return 0
    moved = sum(_stops_on(value) for value in held.values())
    for key in [key for key in held if key == _EPSILON_STOP or key.endswith(f".{_EPSILON_STOP}")]:
        value = held.pop(key)
        named = key == _EPSILON_STOP
        held[f"{key.removesuffix(_EPSILON_STOP)}stops_on"] = _STOPS_ON[value] if named else value
        moved += 1
    return moved


def _races_name_their_statistic(tree: StepTree) -> None:
    """A stored overlay's on/off switch of the `pobb` race (`_EPSILON_STOP`) becomes `stops_on`, wherever a declaration is filed: a campaign's
    file, the command that asked it, and the resolution its cycle stamped."""
    for path in tree.files(*(f"{ws}/campaigns/*/campaign.json" for ws in _WORKSPACES)):
        if _stops_on(doc := tree.json(path)):
            tree.write_json(path, doc)
            tree.did["campaign declaration(s) carried"] += 1
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        lines = tree.lines(log)
        if moved := sum(1 for line in lines if _stops_on(line)):
            tree.write_lines(log, lines)
            tree.did["command(s) carried"] += moved
    _mend_drafts(tree, lambda draft: bool(_stops_on(draft)))
    _mend_lines(tree, "cycle_events.jsonl", lambda _ledger, line: bool(_stops_on(line)))


def _panels_drop_the_previous_pick(tree: StepTree) -> None:
    """A close's origin-panel reading drops `vs_previous_pick` where it files one (a root carried from before the key held none): the pick over the one it displaced is its crowning
    round's `crown`, already filed. Beside it, the overlays the same key wrote name their race's statistic."""

    def dropped(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "round_closed":
            return False
        return line["origin_panel"].pop("vs_previous_pick", _ABSENT) is not _ABSENT

    _mend_lines(tree, "cycle_events.jsonl", dropped)
    _races_name_their_statistic(tree)


# The statistic each switch meant, as a manifest spells it: YAML reads a bare `off` as a boolean.
_STOPS_ON_SPELT = {"true": "p_best", "false": "'off'"}
_SWITCH = re.compile(rf"{_EPSILON_STOP}: (?P<on>true|false)(?=\s|$)")


def _potter_knobs_moved(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """A manifest's `pobb` row names its race's statistic where it held the on/off switch, on the switch's own line,
    and its `paired_election` row states `pool_parent` under its last knob, off: what no election pooled."""
    race, election = _row_config(rows, "pobb"), _row_config(rows, "paired_election")
    if switched := _EPSILON_STOP in race:
        on = race.pop(_EPSILON_STOP)
        race["stops_on"] = _STOPS_ON[on] if isinstance(on, bool) else on
        lines.reworded(
            ("pobb", "config", _EPSILON_STOP), _SWITCH, lambda said: f"stops_on: {_STOPS_ON_SPELT[said['on']]}"
        )
    if pools := bool(election) and "pool_parent" not in election:
        lines.under(("paired_election", "config", next(reversed(election))), "pool_parent: false")
        election["pool_parent"] = False
    return Counter({"optimizer manifest knob(s) renamed or added at their shipped value": switched + pools})


def _window_c(tree: StepTree) -> None:
    """The window's moves in the order their keys were cut, none of which reached a disk alone: a close holds its
    election (as every one filed), files its bar's statistic, then drops the panel's previous pick; an install's
    potter manifest holds the knobs the window renamed and added."""
    _closes_file_their_bar(tree)
    _panels_drop_the_previous_pick(tree)
    _carry_manifests(
        tree,
        _potter_knobs_moved,
        cannot="its `pobb` and `paired_election` rows hold no `config` block of one knob a line, so no knob can be placed",
    )


# ---- s3 read models: one fold checkpoint per file ------------------------------------------------------------------


def _fold_checkpoints_are_one_per_file(tree: StepTree) -> None:
    """The ledger snapshots (one per ledger signature) and the line checkpoints the key it leaves cached go, every file
    under their dirs (a crashed write's temporary too), each listed, removed and counted: a cache, refolded at the first
    read."""
    for path in tree.files(".cache/ledger-folds/**/*", ".cache/line-folds/**/*"):
        tree.remove(path)
        tree.did["retired fold cache file(s) removed"] += 1
    # Only the emptied directories are left to go.
    for retired in (tree.home / ".cache" / "ledger-folds", tree.home / ".cache" / "line-folds"):
        if retired.is_dir():
            rmtree_robust(retired)


# ---- 121f955d → 353f1422: an archive's locks are one keyed file --------------------------------------------------------


def _archive_locks_are_one_file(tree: StepTree) -> None:
    """Every lock file under an archive the key it leaves wrote (a `.name.lock` beside each archive file, the walks'
    `claims.lock`) goes, listed, removed and counted as one set: the archive's keys lock in one file, made at its
    first hold."""
    for lock in _archived(tree, "measurements/**/*.lock"):
        tree.remove(lock)
        tree.did["archive lock file(s) removed: the archive's keys lock in one file"] += 1


# ---- 973c27ee → 302cc714: key-window-2, three arcs' moves in one step ----------------------------------------------

# kind-row: a manifest row names the member it instantiates.

# The row types whose name the key it leaves read as the member answering it.
_MEMBER_ROW_TYPES = frozenset({"llm", "sampler", "eliminator", "selector", "algorithm", "controller"})
# What the two rewrites that key registered by name were made of (`capo/members.py::MEMBERS` then): `rewrite` rows now.
_REWRITES_BY_NAME = {
    "capo_crossover": ("form: tag", "slots: {mother: 0, father: 1}", "changes: null"),
    "capo_mutate": ("form: tag", "slots: {instruction: proposal}", "changes: '{was}, rephrased'"),
}


def _members_named(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """Each row typed llm or a member kind gains `member` under its `type`: its name, which the key the step leaves
    read as its member, and for the two rewrites that key registered by name, `rewrite` and the data they were made
    of. A row that names its member stands."""
    named = 0
    for node, row in rows.items():
        if not isinstance(row, dict) or row.get("type") not in _MEMBER_ROW_TYPES or "member" in row:
            continue
        if (made := _REWRITES_BY_NAME.get(node)) is None:
            row["member"] = node
            lines.under((node, "type"), f"member: {node}")
        else:
            row |= {"member": "rewrite", "member_data": parse_yaml("\n".join(made))}
            lines.under((node, "type"), "member: rewrite", "member_data:", *(f"  {datum}" for datum in made))
        named += 1
    return Counter({"optimizer manifest row(s) named their member": named})


# accept-knobs: the acceptance gate declares its bar. What the gate ran under the key the step leaves, as shipped.
_GATE = "minibatch_gate"
_GATE_KNOBS = ("bar: parent", "thresholds: []")
_INLINE_EMPTY = re.compile(r" \{\}(?=\s|$)")


def _bar_declared(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """The `minibatch_gate` row states the shipped `bar: parent` and no threshold, what that gate ran, in each form the
    key the step leaves read its empty config in: an inline `config: {}` opened into a block (a comment on its line
    kept), or no `config` key, the block then made under the row's `member`. A gate declaring its bar stands; any
    other config is left as it reads, which the edited lines then do not."""
    gate = rows.get(_GATE)
    if not isinstance(gate, dict) or "bar" in _row_config(rows, _GATE):
        return Counter()
    knobs = [f"  {knob}" for knob in _GATE_KNOBS]
    if "config" in gate:
        lines.reworded((_GATE, "config"), _INLINE_EMPTY, "")
        lines.under((_GATE, "config"), *knobs)
    else:
        lines.under((_GATE, "member"), "config:", *knobs)
    if gate.get("config", {}) == {}:
        gate["config"] = parse_yaml("\n".join(_GATE_KNOBS))
    return Counter({"optimizer manifest gate(s) declared their shipped bar": 1})


# fork-ask: a fork's edge is its mint's.


def _fork_edges_are_the_mints(tree: StepTree) -> None:
    """A fork's mint holds the arm it branches from, moved off its ask; one whose ask names none refuses, and one
    that holds it already stands."""

    def carried(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "cycle_minted" or (ask := line.get("fork")) is None or "from_candidate" in line:
            return False
        if "from_candidate" not in ask:
            raise StepRefusedError(ledger, "a fork's mint names no arm it branches from")
        line["from_candidate"] = ask.pop("from_candidate")
        return True

    _mend_lines(tree, "cycle_events.jsonl", carried)


def _key_window_2(tree: StepTree) -> None:
    """The window's moves, none of which reached a disk alone: a manifest row names its member, its acceptance gate
    then declares its bar (under that row's `member` line), and a fork's mint holds its edge. Each reads what it
    leaves as done, so a walk killed inside the step is walked again whole."""
    _carry_manifests(
        tree,
        _members_named,
        cannot="its rows are not each a block key under `nodes` holding a `type` line, so no `member` line can be placed",
    )
    _carry_manifests(
        tree,
        _bar_declared,
        cannot="its `minibatch_gate` row holds a `config` that is no empty one, so no `bar` line can be placed",
    )
    _fork_edges_are_the_mints(tree)


# ---- 302cc714 → c3870e7f: box-lines, a job's workspace is filed under its home -------------------------------------

# A workspace under a home, as the key this step enters files it (`domain/job.py::HomeWorkspace` then).
_HOME_WORKSPACE = re.compile(r"(projects|\.inner/[A-Za-z0-9_.~-]+)/[A-Za-z0-9_.-]*[A-Za-z0-9_-]")


def _under_its_home(workspace: object) -> str | None:
    """An absolute workspace's shortest tail that is a workspace under a home, POSIX; ``None`` where it has none. Read
    off the path's own structure, on either OS's separators: the home it names may be another machine's or gone (a
    root landed on the other OS, a restored backup, the proof's clone), so no home on this disk says where it ends."""
    parts = PureWindowsPath(workspace).parts if isinstance(workspace, str) else ()
    tails = ("/".join(parts[at:]) for at in reversed(range(len(parts))))
    return next((tail for tail in tails if _HOME_WORKSPACE.fullmatch(tail)), None)


def _jobs_ask_under_their_home(tree: StepTree) -> None:
    """Each `asked` line of the box log files its job's workspace under the home, where the key it leaves filed the
    home's absolute path; one that names no workspace under a home refuses, by its line, as does a line that is no
    JSON. Every other line stands byte for byte, and a log that asks no job is not rewritten."""
    for box in tree.files(f"{_JOBS}/box.jsonl"):
        lines = tree.read(box).decode("utf-8").split("\n")
        for at, line in enumerate(lines):
            try:
                row = json.loads(line) if line.strip() else None
            except ValueError as exc:
                raise StepRefusedError(box, f"line {at + 1} is not JSON: {exc}") from exc
            if not isinstance(row, dict) or row.get("event") != "asked":
                continue
            if (under := _under_its_home(row.get("workspace"))) is None:
                raise StepRefusedError(
                    box, f"line {at + 1} asks a job in {row.get('workspace')!r}, a workspace under no home"
                )
            row["workspace"] = under
            lines[at] = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
            tree.did["asked line(s) re-rooted under the home"] += 1
        if tree.did["asked line(s) re-rooted under the home"]:
            tree.write(box, "\n".join(lines).encode("utf-8"))


# Every move of the landing key from v0.9.1's on, in order.
# ---- r13: a fact is filed once ---------------------------------------------------------------------------------------


def _crowns_file_their_leaders_pairing(tree: StepTree) -> None:
    """A close whose bar-declaring selector named a leader files the pairing it read that leader on, whatever its
    state: the key the step leaves filed one only where it was read. The close's own `vs_reference` holds it, so it
    is carried from there as filed; a close holding none for its leader stays null (no reading filed) and is counted.
    The origin's seat and a ranking selector declare no bar (`crowned_on` null), and a re-election restates its own."""

    def pairing_carried(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "round_closed" or (election := line["election"]) is None:
            return False
        decided_on_a_bar = election["crowned_on"] is not None and election["reelection"] is None
        if not decided_on_a_bar or election["leading"] is None or election["deciding_pair"] is not None:
            return False
        if (pairing := election["vs_reference"].get(election["leading"])) is None:
            tree.did["close(s) left with no deciding pair: none filed for the leader"] += 1
            return False
        election["deciding_pair"] = copy.deepcopy(pairing)
        return True

    _mend_lines(tree, "cycle_events.jsonl", pairing_carried)


def _bench_rows_name_their_bank(tree: StepTree) -> None:
    """A drawn partition's bench rows name the bank they are rows of, the record's own `dataset_hash`: the key the
    step leaves filed them under none, and two campaigns compare on the set as filed."""

    def bank_named(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "bank_partition" or line["bench_rows"]["dataset_hash"] == line["dataset_hash"]:
            return False
        line["bench_rows"]["dataset_hash"] = line["dataset_hash"]
        return True

    _mend_lines(tree, "cycle_events.jsonl", bank_named)


def _facts_filed_once(tree: StepTree) -> None:
    """Each line carries what it filed. An origin bench pairing (`origin_bench_paired`) is filed for no pair of
    passes already banked: reading one takes the archive's rows under a compiled scorer, which no line holds, so
    such a pair reads unread."""
    _crowns_file_their_leaders_pairing(tree)
    _bench_rows_name_their_bank(tree)


# ---- r17: a kept refusal is its `Refusal` alone -----------------------------------------------------------------------


# Frozen at ef3160c3's code (`shared/errors.py`'s filed status): each code a door files, by its status.
_STATUS_OF_CODE = {
    code: status
    for status, codes in {
        400: (
            "ambiguous_id bad_request command_door_refused command_id_invalid idempotency_key_missing "
            "idempotency_key_too_long"
        ),
        401: (
            "account_gone credentials_doubled host_bearer_refused sign_in_required token_malformed token_revoked "
            "token_unknown unauthenticated"
        ),
        403: "accounts_full read_only",
        404: (
            "api_key_not_held block_pack_not_found bulletin_unknown command_kind_unknown command_target_not_found "
            "draft_not_found not_found optimizer_unknown provider_not_configured provider_unknown "
            "snippet_not_found token_not_found"
        ),
        405: "method_not_allowed",
        406: "not_acceptable",
        409: (
            "account_running archive_writers arm_halt_refused arm_off_bench_set arm_taken bank_unreadable "
            "banked_searchpoint_moved block_pack_collision block_pack_invalid block_pack_repeats "
            "block_snippet_held box_log_unreadable campaign_ceiling_held campaign_ceiling_unshared "
            "campaign_exists campaign_not_active campaign_roster_unreadable command_cancelled command_id_reused "
            "command_log_unreadable command_rejected command_voided config_drift connector_moved cycle_busy "
            "cycle_minted_otherwise definition_unread diagnostic_refused draft_held export_unreadable "
            "file_unreadable graded head_to_head_busy held_elsewhere host_undeletable idempotency_key_acting "
            "idempotency_key_reused in_flight inner job_unreadable ledger_unreadable machine_busy "
            "manifest_unreadable no_holdout no_manifest no_selection origin_unscored pass_stopped producer_live "
            "queue_expired queue_withdrawn quota_exceeded repair_refused resolver_not_owed resume_diverged "
            "roster_unpinned ruler_unreadable run_declined run_detached run_ending run_held run_queued "
            "run_starting run_stopping selecting slug_collision spawner_ended task_uncancellable "
            "terms_version_stale tokens_full version_conflict"
        ),
        413: "too_large",
        415: "unsupported_media_type",
        422: (
            "administered_by_host api_key_malformed archive_home_owned_by_install arm_bench_unsplit arm_unpriced "
            "arms_unbound budget_unbounded budget_unenforceable budget_unpriced bulletin_posted_by_host "
            "campaign_config_invalid cell_unpriced concurrency_above_machine concurrency_set_by_host "
            "coupling_refused dataset_not_found dataset_panel_invalid dataset_unstartable extra_missing "
            "fold_unexpressible gold_outside_contract host_allowance_exhausted host_unsigned ingest_failed "
            "inner_cycle_unaddressed mint_undeclared model_below_reasoning_floor model_unlisted model_unpriced "
            "no_api_key not_on_free_tier optimizer_overlay optimizer_roster_open optimizer_unfit_pipeline "
            "origin_incomplete pass_too_large payload_invalid pipeline_config_invalid reasoning_effort_refused "
            "reclaim_names_no_dataset resume_declared search_split_below_round search_split_holds_no_round "
            "snippet_unchanged source_incomplete spend_cap_below_round token_scope_unheld token_scope_unknown "
            "unknown_provider wire_key_unknown"
        ),
        429: "launch_contended rate_limited",
        500: (
            "context_overflow data_root_exposed internal_error optimizer_prompt_invalid request_too_large "
            "sealed_keys_unopened stored_config_invalid"
        ),
        503: (
            "admission_gate_stuck backend_unreachable data_root_unlanded identity_not_initialised landing "
            "resolver_failed send_refused service_unavailable"
        ),
    }.items()
    for code in codes.split()
}


def _filed_codes(tree: StepTree) -> None:
    """Each command-log ack that keeps its refusal beside the status it was served with keeps the refusal alone, where
    today's table gives that status back for its code; every other line stands byte for byte, so a second walk writes
    nothing. The filed status is the one record of what a door served, so it is dropped unread nowhere: a code no
    group holds refuses, by its line (its whole fix is one literal in that status's retired group), and a code whose
    group is another status's today is carried and named, since no literal mends it and its kept refusal is served
    under its code's status from here on. A box line files no status: its code reads as filed."""
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        lines = tree.read(log).decode("utf-8").split("\n")
        flattened = 0
        for at, line in enumerate(lines, start=1):
            try:
                row = json.loads(line) if line.strip() else None
            except ValueError as exc:
                raise StepRefusedError(log, f"line {at} is not JSON: {exc}") from exc
            if not isinstance(row, dict) or row.get("record_type") != "command_ack":
                continue
            if not isinstance(kept := row.get("refusal"), dict) or "http_status" not in kept:
                continue
            code, filed = kept["refusal"]["code"], kept["http_status"]
            if (today := _STATUS_OF_CODE.get(code)) is None:
                raise StepRefusedError(
                    log,
                    f"line {at} keeps a refusal filed {filed} under the code `{code}`, which `_STATUS_OF_CODE` (the code "
                    "groups at ef3160c3) does not hold",
                )
            if today != filed:
                named = f"{log.relative_to(tree.home).as_posix()}:{at} `{code}` filed {filed}, a {today} at ef3160c3"
                tree.did[f"kept refusal(s) served under their code's status at ef3160c3 ({named})"] += 1
            row["refusal"] = kept["refusal"]
            lines[at - 1] = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
            flattened += 1
        if flattened:
            tree.write(log, "\n".join(lines).encode("utf-8"))
            tree.did["kept refusal(s) flattened to the refusal served"] += flattened


# ---- r23: a drift names its laid leaves ---------------------------------------------------------------------------------


def _drift_names_laid_leaves(tree: StepTree) -> None:
    """A resolved run files the value of each leaf the defaults laid at its mint, and a wiring's drift names the
    leaves that moved. The key the step leaves filed a hash of the defaults whole, which holds no value: a resolved
    run reads `default_laid` null (unknown, counted), and a drift whose bench pin moved reads its leaves unknown."""

    def leaves_named(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] == "resolved_run" and "default_laid" not in line:
            line["default_laid"] = None
            tree.did["resolved run(s) whose laid defaults read unknown: none filed"] += 1
            return True
        drift = line.get("defaults_drift") if line["record_type"] == "run_wiring" else None
        if drift is None or "bench" in drift:
            return False
        declared, running = drift["declared"], drift["running"]
        line["defaults_drift"] = {
            "bench": [] if declared["bench"] == running["bench"] else None,
            "declared": declared["treatment"],
            "running": running["treatment"],
        }
        return True

    _mend_lines(tree, "cycle_events.jsonl", leaves_named)


# ---- r05: a fork's mint files its ask and what its cut read -----------------------------------------------------------

_LEDGER = "cycle_events.jsonl"
_OPERATOR_FORKS = frozenset({"operator_steered", "operator_rewind"})
# What a start of the shape it leaves holds that no ask can be read back out of.
_RESOLVED_START = ("origin_params", "pipeline_overlay", "optimizer_narrowing")


class _MintedCycle:
    """One campaign cycle as the step reads it: its ledger, its lines as they stood, and its address."""

    def __init__(self, tree: StepTree, ledger: Path) -> None:
        self.ledger = ledger
        self.lines = tree.lines(ledger)
        self.dir = ledger.parent.parent
        self.cycle_id = self.dir.name
        self.campaign_id = self.dir.parent.parent.name
        self.hop: _Hop = (self.campaign_id, self.cycle_id)
        self.workspace = self.dir.parents[3]
        self.minted = next((line for line in self.lines if line["record_type"] == "cycle_minted"), None)
        self.parent = None if self.minted is None else _parent_ledger(ledger, self.minted)
        fork = None if self.minted is None else self.minted.get("fork")
        self.operator = fork is not None and fork["trigger"] in _OPERATOR_FORKS

    @property
    def named(self) -> str:
        return f"campaign {self.campaign_id}, cycle {self.cycle_id}"

    def refused(self, why: str) -> StepRefusedError:
        """Every refusal names the act that clears it: no product act removes one cycle that ran, so it is the campaign's
        delete, a command no terminal verb spells."""
        act = (
            f"the `delete-campaign` command on campaign {self.campaign_id} (REST `/commands/delete-campaign`, or Delete "
            "on its menu in the webapp) removes it; then land"
        )
        return StepRefusedError(self.ledger, f"{self.named}: {why}; {act}")

    def spent(self) -> str:
        """Its closed rounds and what its last stop reported spent, in the columns its rollup holds: a token no rate
        priced is counted, never read as $0."""
        rounds = len({line["round"] for line in self.lines if line["record_type"] == "round_closed"})
        spends = [s["spent"] for line in self.lines if "spent" in (s := line.get("spend") or {})]
        if not spends:
            return f"{rounds} round(s) closed, its spend unknown (no stop reported one)"
        spent = spends[-1]
        return (
            f"{rounds} round(s) closed; at its last stop ${spent['total_used_usd']:.5f} billed, "
            f"${spent['total_rate_priced_usd']:.5f} rate-priced, {spent['unpriced_tokens']:,} token(s) unpriced"
        )


def _filed_fork_asks(tree: StepTree, boxes: dict[Path, list[dict[str, Any]]]) -> dict[Path, dict[str, Any]]:
    """Each fork's `fork-cycle` payload as its account's command log filed it, by the fork's ledger: a job's LAND names
    the fork it cut, its ASK the command."""
    found: dict[Path, dict[str, Any]] = {}
    logs: dict[Path, dict[str, dict[str, Any]]] = {}
    for lines in boxes.values():
        asked = {
            line["job_id"]: (line["workspace"], line["command"]["command_id"])
            for line in lines
            if line.get("event") == "asked" and line.get("command")
        }
        for line in lines:
            if line.get("event") != "landed" or line["job_id"] not in asked or not (hop := line.get("hop")):
                continue
            workspace, command_id = asked[line["job_id"]]
            log = tree.home / workspace / ".workspace" / "commands.jsonl"
            if log not in logs:
                filed = tree.lines(log) if log.is_file() else []
                logs[log] = {
                    c["command_id"]: c["payload"]
                    for c in filed
                    if c.get("record_type") == "command" and c.get("kind") == "fork-cycle"
                }
            if (payload := logs[log].get(command_id)) is not None:
                cycle_dir = tree.home / workspace / "campaigns" / hop["campaign_id"] / "cycles" / hop["cycle_id"]
                found[cycle_dir / _RUNTIME / _LEDGER] = payload
    return found


def _stood_at_cut(cycles: dict[Path, _MintedCycle], fork: _MintedCycle) -> Iterator[dict[str, Any]]:
    """The lines of *fork*'s parent's chain as they stood at its cut: each ancestor's under its child's cut."""

    def under(ledger: Path | None, cut: int) -> Iterator[dict[str, Any]]:
        if ledger is None or (cycle := cycles.get(ledger)) is None:
            return
        if cycle.minted is not None and cycle.parent is not None:
            yield from under(cycle.parent, int(cycle.minted["forked_at_offset"]))
        yield from cycle.lines[:cut]

    assert fork.minted is not None
    return under(fork.parent, int(fork.minted["forked_at_offset"]))


def _start_as_filed(fork: _MintedCycle, payload: dict[str, Any]) -> dict[str, Any] | str:
    """The mint's new parts (`start`, `cut`) from the fork's filed ask: its start the ask as sent, its cut the arm the
    ask named and the rounds its line held; or why its line does not rebuild from the ask, field for field (the line is
    what the fork ran)."""
    assert fork.minted is not None
    overrides = copy.deepcopy(fork.minted["start"]["config_overrides"])
    rounds = overrides["budget"].pop("rounds", None)
    if overrides != payload["start"]["config_overrides"]:
        return "its filed ask does not rebuild the `config_overrides` its mint filed"
    if payload.get("keep_rounds") and rounds is not None:
        return "its filed ask kept its rounds, yet its mint filed `budget.rounds`"
    named = {"round": payload["round"], "arm": payload["candidate_id"]} if payload.get("candidate_id") else None
    return {"start": payload["start"], "cut": {"candidate": named, "rows": {}, "rounds": rounds}}


def _held_by_a_lay(cycle: _MintedCycle) -> list[str]:
    """The parts of *cycle*'s minted start only a resolved ask leaves: no ask can be read back out of them."""
    assert cycle.minted is not None
    old = cycle.minted["start"] or {}
    held = [name for name in _RESOLVED_START if old.get(name)]
    return [*held, "origin_prompts"] if cycle.operator and old.get("origin_prompts") else held


def _start_off_its_line(cycle: _MintedCycle) -> dict[str, Any]:
    """The new parts of a mint whose start IS its ask: a root's origin, a rebase's or a divergence's overrides, a rewind
    cut beside a door. A root's or a rebase's holding what only a resolved ask leaves refuses: no ask is invented."""
    assert cycle.minted is not None
    old, operator = cycle.minted["start"], cycle.operator
    if old is None:
        return {"start": None, "cut": None}
    if held := _held_by_a_lay(cycle):
        raise cycle.refused(
            f"a root's or a rebase's mint, yet its start holds {', '.join(held)}: no ask is invented for it"
        )
    overrides = copy.deepcopy(old["config_overrides"])
    start = {
        "snippet_versions": None,
        "origin_prompts": old["origin_prompts"],
        "pipeline_overlay": {},
        "config_overrides": overrides,
        "node_narrowing": {},
    }
    if not operator:
        return {"start": start, "cut": None}
    return {"start": start, "cut": {"candidate": None, "rows": {}, "rounds": overrides["budget"].pop("rounds", None)}}


class _ForkMend:
    """One ledger's mend: its mint in the new shape, and a wiped superseding fork's take off its parent: its
    `cycle_superseded` line, and the `REBASED` ending declared with it unless a kept take follows with no `run_phase`
    line between (that take found the parent ended, so it declared none, and the parent stays ended as it found it)."""

    def __init__(
        self, cycles: dict[Path, _MintedCycle], minted: dict[Path, dict[str, Any]], wiped: set[Path], ledger: Path
    ) -> None:
        self._cycles, self._minted, self._wiped, self._ledger = cycles, minted, wiped, ledger
        self._at, self._took = 0, False

    def forked(self, ledger: Path, /) -> _ForkMend:
        return _ForkMend(self._cycles, self._minted, self._wiped, ledger)

    def _wiped_take(self, line: dict[str, Any]) -> bool:
        fork = self._ledger.parents[2] / line["successor_cycle_id"] / _RUNTIME / _LEDGER
        return fork in self._wiped

    def _kept_take_follows(self, at: int) -> bool:
        for line in self._cycles[self._ledger].lines[at + 1 :]:
            if line["record_type"] == "run_phase":
                return False
            if line["record_type"] == "cycle_superseded" and not self._wiped_take(line):
                return True
        return False

    def mended(self, line: dict[str, Any]) -> bool | None:
        (at, self._at), (took, self._took) = (self._at, self._at + 1), (self._took, False)
        kind = line["record_type"]
        if kind == "cycle_minted" and "cut" not in line:
            line |= self._minted[self._ledger]
            return True
        if kind == "cycle_superseded" and self._wiped_take(line):
            self._took = True
            return None
        rebased = kind == "run_phase" and line["state"].get("stop_reason") == "rebased_to_fork"
        return None if took and rebased and not self._kept_take_follows(at) else False


def _on_top(cycles: dict[Path, _MintedCycle], wiped: Mapping[Path, str], ledger: Path) -> str | None:
    """The wiped cycle *ledger*'s mint chain passes through. A chain that leaves its campaign refuses: no door
    cuts a campaign's root from a fork (`cut_fork` mints a sibling), and wiping it would strand its campaign."""
    parent = cycles[ledger].parent
    while parent is not None and parent in cycles:
        if parent in wiped:
            if (below := cycles[parent]).campaign_id != cycles[ledger].campaign_id:
                raise cycles[ledger].refused(f"its campaign stands on {below.named}, which this landing wipes")
            return below.cycle_id
        parent = cycles[parent].parent
    return None


def _fork_asks_are_starts(tree: StepTree) -> None:
    """A mint's start becomes the ask as sent, beside what its cut read (`CycleMintedRecord.cut`); `origin_source`,
    `origin_params` and `optimizer_narrowing` leave the line. A mint whose `cut` key stands is translated already.

    An operator fork's ask is its `fork-cycle` filing. Wiped, with every cycle on top of one and each L4 inner tree it
    owns, filed or not: (a) one whose ask drew `node_narrowing` (the rows it was served are in no file); (c) one whose
    ask cleared a key and named no walked candidate (it ran without the clear, which the lay now applies); one whose
    start holds what only a lay proves (no ask can be read back out of it, and a step lays nothing); one whose filed
    ask does not rebuild its line. A kept filed fork's start is its ask; one with no filing that holds
    `config_overrides` alone is translated, never refused: it cannot be told from a fork whose cleared key the leaving
    code dropped. A wiped cycle leaves a tombstone, its take mended off its parent (`_ForkMend`) and the pointer on
    its nearest surviving ancestor. A producer that held the parent at the take filed its own stop: that stop stays."""
    cycles = {
        ledger: _MintedCycle(tree, ledger)
        for ledger in tree.files(*(f"{ws}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}" for ws in _WORKSPACES))
    }
    old = {ledger: c for ledger, c in cycles.items() if c.minted is not None and "cut" not in c.minted}
    if not old:
        return
    boxes = {box: tree.lines(box) for box in tree.files(f"{_JOBS}/box.jsonl")}
    asks = _filed_fork_asks(tree, boxes)
    wiped: dict[Path, str] = {}
    filed: dict[Path, dict[str, Any]] = {}

    def read(ledger: Path) -> _MintedCycle:
        """*ledger*'s cycle read again as it is translated, so a stray error in its lines names its own file."""
        cycles[ledger] = cycle = _MintedCycle(tree, ledger)
        return cycle

    for ledger in old:
        cycle = read(ledger)
        if not cycle.operator or _INNER in cycle.workspace.relative_to(tree.home).parts:
            continue
        assert cycle.minted is not None
        payload = asks.get(ledger)
        if payload is not None and payload["start"]["node_narrowing"]:
            wiped[ledger] = "class (a): its ask drew node_narrowing, and the rows it was served are in no file"
        elif (
            payload is not None
            and any(v is None for keys in payload["start"]["pipeline_overlay"].values() for v in keys.values())
            and cycle.minted["start"]["origin_params"] is None
        ):
            wiped[ledger] = (
                "class (c): its ask cleared a key and named no walked candidate, so it ran without the clear"
            )
        elif _held_by_a_lay(cycle):
            wiped[ledger] = "its start holds what only a lay proves"
        elif payload is not None:
            if isinstance(start := _start_as_filed(cycle, payload), str):
                wiped[ledger] = start
            else:
                filed[ledger] = start

    wiped |= {
        ledger: f"on top of {below}"
        for ledger in cycles
        if ledger not in wiped and (below := _on_top(cycles, wiped, ledger))
    }
    minted: dict[Path, dict[str, Any]] = {}
    for ledger in old:
        if ledger in wiped:
            continue
        if not (cycle := read(ledger)).operator:
            minted[ledger] = _start_off_its_line(cycle)
            tree.did["root, rebase or divergence mint(s) translated"] += 1
        elif _INNER in cycle.workspace.relative_to(tree.home).parts:
            raise cycle.refused("an operator fork inside an inner tree, which no door cuts")
        elif ledger in filed:
            minted[ledger] = filed[ledger]
            tree.did["operator fork mint(s) translated, ask read from its filed command"] += 1
        else:
            minted[ledger] = _start_off_its_line(cycle)
            tree.did["operator fork mint(s) translated, ask read from its line"] += 1
    if wiped:
        _wipe_cycles(tree, cycles, wiped, boxes)
    _mend_ledgers(tree, _LEDGER, functools.partial(_ForkMend, cycles, minted, set(wiped)))


# Every stop reason no success ends, as `phases.py`'s stop table held it at each key a wipe runs at (03f23c97, e3e6a5ea
# and ceb9298d): a banked stop is a pause or an end among them. A state's keys, as a banked stop files them.
_UNSUCCESSFUL_STOPS = frozenset(
    {
        "adapter_output_owed",
        "backend_answer_refused",
        "backend_hole",
        "backend_unreachable",
        "crashed",
        "diverged",
        "host_allowance",
        "input_refused",
        "no_rate",
        "optimizer_abort",
        "optimizer_output_refused",
        "optimizer_timeout",
        "origin_gate",
        "panel_hole",
        "paused",
        "price_list_unreachable",
        "producer_vanished",
        "provider_credit_exhausted",
        "provider_throttled",
        "render_error",
        "spend_budget",
        "token_budget",
        "wall_clock",
    }
)
_STOP_KEYS = {
    "paused": ("run_phase", "stop_reason", "cause", "detail"),
    "terminal": ("run_phase", "stop_reason", "detail"),
}


def _tombstone(
    campaign_id: str, cycle_id: str, inside: tuple[_Hop, ...], stops: Iterable[dict[str, Any]], at: str
) -> dict[str, Any]:
    """A workspace ledger's tombstone line over a cycle's or a campaign's banked *stops*, filed *at*."""
    return {
        "timestamp": at,
        "record_type": "tombstone",
        "campaign_id": campaign_id,
        "cycle_id": cycle_id,
        "inside": [_hop_doc(hop) for hop in inside],
        "stops": list(stops),
    }


def _pointer(hop: _Hop) -> bytes:
    """An active pointer's bytes, naming *hop*."""
    return json.dumps(_hop_doc(hop), separators=(",", ":")).encode("utf-8")


def _wipe_cycles(
    tree: StepTree, cycles: dict[Path, _MintedCycle], wiped: dict[Path, str], boxes: dict[Path, list[dict[str, Any]]]
) -> None:
    """Each wiped cycle's tombstone and one per inner campaign of each inner tree it owns (banked as
    `campaign_store.py::delete_inner_tree` banks them), then those trees; the pointer that named one moves to its
    nearest surviving ancestor. Each tombstone is stamped at its wiped cycle's last ledger line: a step has no clock,
    and nothing under that cycle ran past it. Every line is read and every tombstone built before the first write, so
    a refusal removes nothing. A job in flight on one, or on a parent its take is mended off, refuses first: a box
    line naming no job (a landing's close, a periodic step's pass) is no job's."""
    held = set(wiped) | {
        parent for ledger in wiped if (parent := cycles[ledger].parent) is not None and parent in cycles
    }
    _refuse_jobs_in_flight(tree, cycles, held, boxes)
    banks: dict[Path, list[dict[str, Any]]] = {}
    pointers: dict[Path, _Hop | None] = {}
    roots: list[Path] = []
    for ledger, why in wiped.items():
        cycle, stamp = cycles[ledger], cycles[ledger].lines[-1]["timestamp"]
        tombstones = [_tombstone(cycle.campaign_id, cycle.cycle_id, (), _banked_stops(tree, [ledger]), stamp)]
        tree.did[f"cycle(s) wiped: {cycle.named}: {why}; {cycle.spent()}"] += 1
        roots.append(cycle.dir)
        tombstones += _inner_tombstones(tree, cycle, roots, stamp)
        _bank_tombstones(tree, banks, cycle.workspace, tombstones)
        pointer = cycle.workspace / ".workspace" / "active_session.json"
        if pointer.is_file() and tree.json(pointer) == _hop_doc(cycle.hop):
            up = cycle.parent
            while up is not None and up in wiped:
                up = cycles[up].parent
            pointers[pointer] = None if up is None or up not in cycles else cycles[up].hop
            tree.did["active pointer(s) moved to the nearest surviving ancestor"] += 1
    for events, lines in banks.items():
        tree.write_lines(events, lines)
    for pointer, survivor in pointers.items():
        if survivor is None:
            tree.remove(pointer)
        else:
            tree.write(pointer, _pointer(survivor))
    _remove_trees(tree, roots)


def _refuse_jobs_in_flight(
    tree: StepTree, cycles: dict[Path, _MintedCycle], held: set[Path], boxes: dict[Path, list[dict[str, Any]]]
) -> None:
    """A job in flight on a cycle of *held* refuses: a landing waits for a pause, and never kills a run."""
    for box, lines in boxes.items():
        ended = {line["job_id"] for line in lines if line.get("event") == "ended"}
        asked = {line["job_id"]: line["workspace"] for line in lines if line.get("event") == "asked"}
        for line in lines:
            if not (hop := line.get("hop")) or line["job_id"] in ended or line["job_id"] not in asked:
                continue
            cycle_dir = (
                tree.home / asked[line["job_id"]] / "campaigns" / hop["campaign_id"] / "cycles" / hop["cycle_id"]
            )
            if (ledger := cycle_dir / _RUNTIME / _LEDGER) in held:
                raise StepRefusedError(
                    box,
                    f"job {line['job_id']} is in flight on {cycles[ledger].named}, which this landing wipes or "
                    "mends: pause or stop it, then land",
                )


def _banked_stops(tree: StepTree, ledgers: Iterable[Path]) -> Iterator[dict[str, Any]]:
    """Each pause or end of *ledgers*' cycles no success ended, as a tombstone banks it: its hop, state and time."""
    for cycle in (_MintedCycle(tree, ledger) for ledger in ledgers):
        for line in cycle.lines:
            state = line["state"] if line["record_type"] == "run_phase" else {}
            if (keys := _STOP_KEYS.get(str(state.get("run_phase")))) and state["stop_reason"] in _UNSUCCESSFUL_STOPS:
                stop = {key: state.get(key, "") for key in keys}
                yield {"hop": _hop_doc(cycle.hop), "state": stop, "at": line["timestamp"]}


def _inner_tombstones(tree: StepTree, cycle: _MintedCycle, roots: list[Path], stamp: str) -> list[dict[str, Any]]:
    """A tombstone per inner campaign of each L4 inner tree *cycle* owns, each tree added to *roots*."""
    tombstones: list[dict[str, Any]] = []
    for inner in sorted((tree.home / _INNER).glob("*")):
        owner, root = _tree_owner(inner.name), inner / cycle.workspace.name
        if not owner or cycle.hop not in owner or root in roots or not root.is_dir():
            continue
        roots.append(root)
        ledgers = tree.files(f"{root.relative_to(tree.home).as_posix()}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}")
        for campaign_id, held_by in itertools.groupby(ledgers, key=lambda held: held.parents[3].name):
            tombstones.append(_tombstone(campaign_id, "", owner, _banked_stops(tree, held_by), stamp))
            tree.did["inner campaign(s) of a wiped tree banked"] += 1
    return tombstones


def _bank_tombstones(
    tree: StepTree, banks: dict[Path, list[dict[str, Any]]], workspace: Path, tombstones: list[dict[str, Any]]
) -> None:
    """*tombstones* not standing on *workspace*'s bank, added to *banks*, its lines as read: the caller writes them."""
    events = workspace / ".workspace" / "events.jsonl"
    if events not in banks:
        listed = tree.files("*/*/.workspace/events.jsonl", ".inner/*/*/.workspace/events.jsonl")
        banks[events] = tree.lines(events) if events in listed else []
    standing = [_subject(line) for line in banks[events] if line["record_type"] == "tombstone"]
    filed = [t for t in tombstones if _subject(t) not in standing]
    banks[events] += filed
    tree.did["tombstone(s) filed for what was wiped and its inner campaigns"] += len(filed)


def _subject(tombstone: dict[str, Any]) -> tuple[str, str, tuple[_Hop, ...]]:
    """What a tombstone line stands for: its campaign, its cycle (none for a whole campaign) and its inner chain."""
    inside = tuple((hop["campaign_id"], hop["cycle_id"]) for hop in tombstone.get("inside", ()))
    return tombstone["campaign_id"], tombstone.get("cycle_id", ""), inside


def _remove_trees(tree: StepTree, roots: list[Path]) -> None:
    """Each root's files, then the root, and an inner tree's emptied registry entry."""
    for root in roots:
        for path in tree.files(f"{root.relative_to(tree.home).as_posix()}/**"):
            tree.remove(path)
        rmtree_robust(root)
        if root.parent.parent.name == _INNER:
            tree.did["inner tree(s) wiped"] += 1
            if not any(root.parent.iterdir()):
                root.parent.rmdir()


def _wipe_campaigns(
    tree: StepTree,
    cycles: dict[Path, _MintedCycle],
    campaigns: dict[Path, str],
    boxes: dict[Path, list[dict[str, Any]]],
) -> None:
    """Each workspace campaign of *campaigns* (its directory, and why) removed whole, as `delete_campaign` removes it in
    a step's terms: one tombstone banking every cycle's stops, stamped at the latest last line among them; a
    tombstone per inner campaign of each inner tree a cycle owns, then those trees; the active pointer where it names
    one of its cycles; the directory, manifest included. The campaign ceiling's `hold` lines stay on the book, open,
    as `delete_campaign` left them at this key. Refused, before any write: a job in flight on one of its cycles, and a parent edge
    crossing its edge either way (a cycle outside it standing on one inside, or one inside cut from one outside)."""
    owned = {
        campaign: [ledger for ledger, c in cycles.items() if c.dir.parent.parent == campaign] for campaign in campaigns
    }
    inside = {ledger for held in owned.values() for ledger in held}
    _refuse_jobs_in_flight(tree, cycles, inside, boxes)
    for ledger, cycle in cycles.items():
        if cycle.parent is None or (ledger in inside) == (cycle.parent in inside):
            continue
        if ledger in inside:
            raise cycle.refused(f"its campaign is wiped by this landing, and it was cut from {cycle.parent}, outside")
        raise cycle.refused(f"it stands on {cycles[cycle.parent].named}, whose campaign this landing wipes")
    banks: dict[Path, list[dict[str, Any]]] = {}
    pointers: list[Path] = []
    roots: list[Path] = []
    for campaign, why in campaigns.items():
        held = [cycles[ledger] for ledger in owned[campaign]]
        stamp = max((c.lines[-1]["timestamp"] for c in held if c.lines), default=None)
        workspace = campaign.parents[1]
        tombstones = []
        if stamp is not None:
            tombstones.append(_tombstone(campaign.name, "", (), _banked_stops(tree, owned[campaign]), stamp))
            for cycle in held:
                tombstones += _inner_tombstones(tree, cycle, roots, stamp)
        _bank_tombstones(tree, banks, workspace, tombstones)
        rounds = sum(len({x["round"] for x in c.lines if x["record_type"] == "round_closed"}) for c in held)
        tree.did[
            f"campaign(s) wiped whole: {campaign.name}: {why}; {len(held)} cycle(s), {rounds} round(s) closed"
        ] += 1
        pointer = workspace / ".workspace" / "active_session.json"
        if pointer.is_file() and tree.json(pointer) in [_hop_doc(c.hop) for c in held]:
            pointers.append(pointer)
            tree.did["active pointer(s) removed with a wiped campaign"] += 1
        roots.append(campaign)
    for events, lines in banks.items():
        tree.write_lines(events, lines)
    for pointer in pointers:
        tree.remove(pointer)
    _remove_trees(tree, roots)


def _drop_route(tree: StepTree, ledger: Path) -> tuple[str, Path | None, Path | None]:
    """Where a ledger a step cannot translate drops, by its place: ``(place, cycle, alone)``. A workspace cycle's
    ledger is its own *cycle*; an L4 inner tree's cycle's, the outer cycle its tree's owner names, with the tree as
    what goes *alone* where that cycle or its campaign stands no more (or no owner is spelled); a draft's, the draft
    alone. A step drops what it cannot translate and never holds a landing; any other place refuses, named."""
    parts = ledger.relative_to(tree.home).parts
    if parts[0] == "projects" and parts[2:3] == ("campaigns",) and parts[4:5] == ("cycles",):
        return "a workspace cycle's ledger", ledger, None
    if parts[0] == _INNER and parts[3:4] == ("campaigns",) and parts[5:6] == ("cycles",):
        alone = tree.home.joinpath(*parts[:3])
        if (owner := _tree_owner(alone.parent.name)) is None:
            return "an L4 inner tree's cycle's ledger", None, alone
        campaign_id, cycle_id = owner[0]
        outer = tree.home / _PROJECTS / parts[2] / "campaigns" / campaign_id / "cycles" / cycle_id
        return "an L4 inner tree's cycle's ledger", outer / _RUNTIME / _LEDGER, alone
    if parts[0] == "projects" and parts[2:3] == ("drafts",):
        return "a draft's ledger", None, tree.home.joinpath(*parts[:4])
    raise StepRefusedError(ledger, "a ledger of no place a step drops")


# ---- r18b: a job line names no commit; no line closes admission -------------------------------------------------------

_NAMED_A_COMMIT = frozenset({"asked", "claimed", "adopted"})


def _no_line_names_a_commit(tree: StepTree) -> None:
    """Each `asked`, `claimed` and `adopted` line of the box log loses its `code_revision`, and each `landing_closed`
    line goes: a deploy's lock closes admission now (`jobs/interlock.py::admission_closed`). Every other line stands
    byte for byte, and a log holding neither is not rewritten."""
    for box in tree.files(f"{_JOBS}/box.jsonl"):
        kept: list[str] = []
        lines = tree.read(box).decode("utf-8").split("\n")
        for at, line in enumerate(lines):
            try:
                row = json.loads(line) if line.strip() else None
            except ValueError as exc:
                raise StepRefusedError(box, f"line {at + 1} is not JSON: {exc}") from exc
            if isinstance(row, dict) and row.get("event") == "landing_closed":
                tree.did["closure line(s) dropped"] += 1
                continue
            if isinstance(row, dict) and row.get("event") in _NAMED_A_COMMIT and "code_revision" in row:
                del row["code_revision"]
                line = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
                tree.did["job line(s) no longer naming a commit"] += 1
            kept.append(line)
        if kept != lines:
            tree.write(box, "\n".join(kept).encode("utf-8"))


# ---- r01c: a listing is a read; no command files one --------------------------------------------------------------

_LISTING = "list-api-tokens"


def _raw_rows(tree: StepTree, log: Path) -> Iterator[tuple[int, str, Any]]:
    """Each line of *log* as read, by its number, with its JSON (None where blank); a line that is not JSON refuses."""
    for at, line in enumerate(tree.read(log).decode("utf-8").split("\n"), start=1):
        try:
            yield at, line, json.loads(line) if line.strip() else None
        except ValueError as exc:
            raise StepRefusedError(log, f"line {at} is not JSON: {exc}") from exc


def _names_kind(value: object, kind: str) -> bool:
    if isinstance(value, dict):
        return any(_names_kind(v, kind) for v in value.values())
    if isinstance(value, list):
        return any(_names_kind(v, kind) for v in value)
    return bool(value == kind)


def _commands_of_kind_dropped(tree: StepTree, kind: str) -> None:
    """No command line of a kind no longer filed would load (`CommandRecord.kind` refuses an unknown kind): each of
    its asks goes with its acks, every other line standing byte for byte, and a log holding none is not rewritten.
    A kept line naming the kind anywhere else (a remedy's kind, a kept answer) refuses, as does a box line naming
    it: the box log's digest moves with the enum, and no such line is known to exist."""
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        rows = list(_raw_rows(tree, log))
        asked = {row["command_id"] for _, _, row in rows if isinstance(row, dict) and row.get("kind") == kind}
        kept = [one for one in rows if not (isinstance(one[2], dict) and one[2].get("command_id") in asked)]
        for at, _, row in kept:
            if _names_kind(row, kind):
                raise StepRefusedError(log, f"line {at} names {kind} outside its ask and acks")
        if asked:
            tree.write(log, "\n".join(line for _, line, _ in kept).encode("utf-8"))
            tree.did[f"{kind} command(s) no longer filed"] += len(asked)
    for box in tree.files(f"{_JOBS}/box.jsonl"):
        for at, _, row in _raw_rows(tree, box):
            if _names_kind(row, kind):
                raise StepRefusedError(box, f"line {at} names {kind}, a kind no longer filed")


def _listings_are_reads(tree: StepTree) -> None:
    """The token listing is a read now: a listing acted on nothing, so nothing done is lost, and the account trail
    loses its line."""
    _commands_of_kind_dropped(tree, _LISTING)


def _run_limits_are_not_set(tree: StepTree) -> None:
    """`set-concurrent-cycles` is gone: it wrote a limit nothing read for the host, and another account's is its
    `user.json`'s, set by whoever runs the box. Each one filed goes; the limits it wrote stand."""
    _commands_of_kind_dropped(tree, "set-concurrent-cycles")


def _rounds_name_their_press(tree: StepTree) -> None:
    """A round banked on the operator's answer names the press it answers (`RoundProposedRecord.command_id`): an
    answer banked before that is its press unknown, null, never recovered by pairing the log and the ledger by time;
    `submitted` keeps what was known. A line already naming it stands, so a second walk counts nothing."""

    def named(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "round_proposed" or "command_id" in line:
            return False
        line["command_id"] = None
        tree.did["round(s) filed before a round named its press"] += 1
        return True

    _mend_lines(tree, _LEDGER, named)


def _bench_read_is_one_sum(tree: StepTree) -> None:
    """A bench read is one sum of two variants: the keys of its `status` sit beside its own, and `status` goes, on
    each `bench_scored` line and each cycle's and draft's export. A bench with no `status` stands, so a second walk
    counts nothing. A bench that reads and names no origin or selection refuses: the old type forbade it."""

    def flat(path: Path, bench: dict[str, Any]) -> bool:
        if "status" not in bench:
            return False
        status = bench.pop("status")
        if status["state"] == "read" and (bench["origin"] is None or bench["selected"] is None):
            raise StepRefusedError(path, "a bench that reads names no origin or no selection")
        kept = dict(bench)
        bench.clear()
        bench.update({k: kept[k] for k in ("bench_size", "scorer_id", "headline")})
        bench.update(status)
        bench.update({k: kept[k] for k in ("origin", "selected", "vs_origin", "cost")})
        tree.did["bench read(s) filed with a status beside their levels"] += 1
        return True

    _mend_lines(
        tree, _LEDGER, lambda ledger, line: line["record_type"] == "bench_scored" and flat(ledger, line["bench"])
    )
    _mend_export_benches(tree, flat)


# ---- 2fe054c2 → r21: a node's params are one map; a draft names its opener; a config's key is derived -----------------

# The seven per-key fields a node filed before `PipelineNode.params`.
_PARAM_FIELDS = (
    "param_keys",
    "param_keys_held",
    "prompt_fields_held",
    "param_values_narrowed",
    "param_types",
    "param_descriptions",
    "param_allowed_values",
)


def _one_map(ledger: Path, line: dict[str, Any]) -> bool:
    """Each declared node of a `fold_basis` line, its seven per-key fields as one `params` map over their keys, in
    the order `_parsed` builds it (the replaced lists first)."""
    if line["record_type"] != "fold_basis":
        return False
    moved = False
    for node in line["basis"]["chain"]["declared_nodes"]:
        if not (old := {f: node.pop(f) for f in _PARAM_FIELDS if f in node}):
            continue
        if "params" in node:
            raise StepRefusedError(ledger, f"node {node['name']!r} files `params` beside {sorted(old)}")
        opened, narrowed = set(old.get("param_keys", ())), set(old.get("param_values_narrowed", ()))
        held = {*old.get("param_keys_held", ()), *old.get("prompt_fields_held", ())}
        types, said, allowed = (old.get(f, {}) for f in ("param_types", "param_descriptions", "param_allowed_values"))
        keys = dict.fromkeys([*allowed, *types, *said, *sorted(opened), *sorted(held), *sorted(narrowed)])
        node["params"] = {
            key: {
                "json_type": types.get(key),
                "description": said.get(key),
                "allowed": allowed.get(key),
                "open": key in opened,
                "held": key in held,
                "narrowed": key in narrowed,
            }
            for key in keys
        }
        moved = True
    return moved


def _opener_of(tree: StepTree, path: Path) -> str | None:
    """The origin a `dataset`-basis draft was opened from, off the APPLIED `draft_opened` acks of its workspace's
    command log naming it (by its folder, the draft's id) and each ack's command: `None` where only a dataset pick
    opened it."""
    if path.relative_to(tree.home).parts[0] == ".inner":
        raise StepRefusedError(path, "a dataset draft in an inner tree, which no command log opens")
    log = path.parent.parent.parent / ".workspace" / "commands.jsonl"
    lines = tree.lines(log) if log.is_file() else []
    commands = {line["command_id"]: line for line in lines if line["record_type"] == "command"}
    kinds = [
        commands[ack["command_id"]]
        for ack in lines
        if ack["record_type"] == "command_ack"
        and ack["status"] == "applied"
        and (ack.get("effect") or {}).get("kind") == "draft_opened"
        and ack["effect"]["draft_id"] == path.parent.name
    ]
    if not kinds:
        raise StepRefusedError(path, "no applied command opened this draft, so its opener is unknown")
    if origins := {str(c["payload"]["origin_id"]) for c in kinds if c["kind"] == "open-origin-draft"}:
        if len(origins) > 1:
            raise StepRefusedError(path, f"two origins opened this draft: {sorted(origins)}")
        return origins.pop()
    return None


def _keyed_as_derived(where: Path, row: dict[str, Any], key: str | None) -> bool:
    """*row*'s stored `config_key` dropped, refused where the key *where* files it under is another. Whether its chain
    derives that key is today's code's to say: the plan drops a config that does not (`landing.py::_keyed_why`)."""
    if "config_key" not in row:
        return False
    if (stored := row.pop("config_key")) != key:
        raise StepRefusedError(where, f"a configuration filed under {key!r}, yet its stored key is {stored!r}")
    return True


def _params_are_one_map(tree: StepTree) -> None:
    """A node's params are one map (`PipelineNode.params`) on each `fold_basis` line; a `dataset`-basis draft names
    the origin it was opened from, joined off its workspace's command log; an archive config's key is derived from
    its chain, never stored. What already stands is left, so a second walk counts nothing."""
    _mend_lines(tree, _LEDGER, _one_map)
    for path in _drafts(tree):
        draft = tree.json(path)
        if draft["basis"]["kind"] != "dataset" or "opened_from_origin" in draft["basis"]:
            continue
        draft["basis"]["opened_from_origin"] = _opener_of(tree, path)
        tree.write_json(path, draft)
        tree.did["dataset draft(s) naming their opener"] += 1
    for config in _archived(tree, _CONFIG_FILES):
        if _keyed_as_derived(config, doc := tree.json(config), _config_key_of(config.name)):
            tree.write_json(config, doc)
            tree.did["archive config(s) keyed by their chain"] += 1
    for index in _archived(tree, _INDEX_FILE):
        rows = tree.lines(index)
        moved = [_keyed_as_derived(index, row, row["k"].partition("|")[0]) for row in rows]
        if any(moved):
            tree.write_lines(index, rows)
            tree.did["archive index line(s) keyed by their chain"] += sum(moved)


# ---- 88d7a519 → r02b: an inner campaign lies in its asker's tree; a spawn line names no cycle ----------------------

# An inner tree's path in a stored line's text, and the campaign under it where the line names one.
_INNER_PATH = re.compile(
    rf"{re.escape(_INNER)}/(?P<tree>[^/\\\"]+)/(?P<tenant>[^/\\\"]+)(?:/campaigns/(?P<campaign>[^/\\\"]+))?"
)
# The install and account kinds read for a moved place's spelling, each refusing on one, by name and patterns as
# 818388667's kind table held them: every one but those the step translates (the box log, the charges, the fold
# checkpoint, the command log), a MACHINE row (a lock or marker, never parsed) and the fetch cache (another tool's).
_SPELLINGS_READ: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("sign-in providers", ("identity/oidc.json",)),
    ("blocklist", ("identity/blocklist.json",)),
    ("blocklist audit", ("identity/blocklist_audit.jsonl",)),
    ("grants", ("identity/grants.json",)),
    ("grants audit", ("identity/grants_audit.jsonl",)),
    ("api tokens", ("identity/tokens.json",)),
    ("bulletins", ("identity/bulletins.json",)),
    ("session", ("identity/sessions/*.json",)),
    ("app visits", ("app_visits/*.jsonl",)),
    ("operator notices", ("notices.jsonl",)),
    ("install block pack", ("block_packs/*/pack.json",)),
    ("environment", (".env",)),
    ("free tier", ("free_tier.yaml",)),
    ("optimizer manifest", ("optimizers/*/pipeline.yaml",)),
    ("check-in manifest", ("checkin/pipeline.yaml",)),
    ("model catalogue", ("model_catalogue.yaml",)),
    ("model rates", ("rates.json",)),
    ("model capabilities", ("model_capabilities.json",)),
    ("route ceilings", ("route_ceilings/*.json",)),
    ("readout pointer", ("logs/latest-readout-path.txt",)),
    ("user", ("projects/*/user.json",)),
    ("consent trail", ("projects/*/consent.jsonl",)),
    ("grant", ("projects/*/grant.json",)),
    ("api keys", ("projects/*/api_keys.json",)),
    ("bank", ("projects/*/banks/*.json",)),
    ("upload", ("projects/*/uploads/**",)),
    ("dataset definition", ("projects/*/datasets/**/dataset.yaml",)),
    ("dataset framing", ("projects/*/datasets/**/task.md",)),
    ("dataset origin", ("projects/*/datasets/**/origin.yaml",)),
    ("dataset file", ("projects/*/datasets/**",)),
    ("task context", ("projects/*/task-context/*.yaml", ".inner/*/*/task-context/*.yaml")),
    ("bank labels", ("projects/*/banks/labels.jsonl", ".inner/*/*/banks/labels.jsonl")),
    ("account block pack", ("projects/*/block_packs/*/pack.json", ".inner/*/*/block_packs/*/pack.json")),
)
_CLEARS = "delete its outer campaign (`delete-campaign`), whose inner trees go with it"
_Lying = tuple[str, str, str]


def _spawn_asker(ledger: Path, line: dict[str, Any]) -> str | None:
    """The cycle a `spawned` line names as its asker, ``None`` where it names none; one not readable as a spawn line,
    or naming no cycle id, refuses with the act that clears it."""
    if not isinstance(by := line.get("spawned_by"), dict):
        raise StepRefusedError(ledger, f"a spawn line is not readable as one; {_CLEARS}")
    if (asker := by.get("cycle_id")) is not None and not (isinstance(asker, str) and _ID_COMPONENT.fullmatch(asker)):
        raise StepRefusedError(ledger, f"a spawn line names {asker!r}, no cycle id; {_CLEARS}")
    return asker


def _asked_by(owner: tuple[_Hop, ...], asker: str) -> tuple[_Hop, ...]:
    """*owner* with its last cycle the *asker*, a cycle of the same campaign: the tree that cycle owns."""
    return (*owner[:-1], (owner[-1][0], asker))


class _Placing:
    """Where each inner campaign lies once every borrowed one lies in its asker's tree, read off the names the key it
    leaves wrote (`_tree_name`, `_tree_owner`). *moved* is each borrowed campaign's asker, by the
    tree name, tenant and campaign it lay in: a tree a moved campaign's cycle owns is renamed with it."""

    def __init__(self, moved: dict[_Lying, str]) -> None:
        self.moved = moved

    def name(self, owner: tuple[_Hop, ...]) -> str:
        return _tree_name(owner)

    def tree_of(self, name: str, tenant: str) -> str:
        """Tree *name* once each campaign on its owner path lies where it moved."""
        if (owner := _tree_owner(name)) is None:
            return name
        placed: tuple[_Hop, ...] = ()
        for at, hop in enumerate(owner):
            if at and (asker := self.moved.get((self.name(owner[:at]), tenant, hop[0]))) is not None:
                placed = _asked_by(placed, asker)
            placed = (*placed, hop)
        return self.name(placed)

    def campaign(self, name: str, tenant: str, campaign_id: str) -> str:
        """The tree *campaign_id*, of tree *name*, lies in."""
        placed = self.tree_of(name, tenant)
        if (asker := self.moved.get((name, tenant, campaign_id))) is None:
            return placed
        return self.name(_asked_by(_tree_owner(placed) or (), asker))

    def inside(self, above: tuple[_Hop, ...], tenant: str, campaign_id: str) -> tuple[_Hop, ...]:
        """The owner path of the tree *campaign_id*, of the tree *above* owns, lies in."""
        if not above:
            return above
        return _tree_owner(self.campaign(self.name(above), tenant, campaign_id)) or above

    def text(self, text: str) -> str:
        """*text* with each inner tree path it spells where that tree or campaign lies now."""

        def placed(match: re.Match[str]) -> str:
            name, tenant, campaign = match["tree"], match["tenant"], match["campaign"]
            now = self.tree_of(name, tenant) if campaign is None else self.campaign(name, tenant, campaign)
            return f"{_INNER}/{now}{match[0][len(_INNER) + 1 + len(name) :]}"

        return _INNER_PATH.sub(placed, text)


def _spawns_name_no_cycle(tree: StepTree) -> None:
    """Each spawn line, on a ledger or a cycle's `index.json` (the fold written out), loses its `cycle_id` key."""

    def dropped(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "spawned" or "cycle_id" not in line["spawned_by"]:
            return False
        _spawn_asker(ledger, line)
        del line["spawned_by"]["cycle_id"]
        tree.did["spawn line(s) that named their asker"] += 1
        return True

    _mend_lines(tree, _LEDGER, dropped)
    for index in tree.files(*(f"{ws}/campaigns/*/cycles/*/index.json" for ws in _WORKSPACES)):
        if isinstance(by := (doc := tree.json(index)).get("spawned_by"), dict) and "cycle_id" in by:
            del by["cycle_id"]
            tree.write_json(index, doc)
            tree.did["cycle index(es) whose spawn names no cycle"] += 1


def _borrowed(tree: StepTree, files: list[Path]) -> dict[_Lying, str]:
    """Each inner campaign a cycle other than its tree's owner asked last, by its spawn lines' time, keyed by the
    tree name, tenant and campaign it lies in: that asker. One whose asker's tree holds its id stays."""
    askers: dict[_Lying, list[tuple[str, str | None]]] = {}
    lying: dict[_Lying, set[str]] = {}
    for path in files:
        parts = path.relative_to(tree.home).parts
        if len(parts) < 6 or parts[3] != "campaigns":
            continue
        lying.setdefault(at := (parts[1], parts[2], parts[4]), set()).add(parts[5])
        if len(parts) == 9 and parts[5] == "cycles" and parts[7:] == (_RUNTIME, _LEDGER):
            spawns = (line for line in tree.lines(path) if line["record_type"] == "spawned")
            askers.setdefault(at, []).extend((line["timestamp"], _spawn_asker(path, line)) for line in spawns)
    moved: dict[_Lying, str] = {}
    placing = _Placing(moved)
    for (name, tenant, campaign_id), asked in sorted(askers.items()):
        last = next((asker for _, asker in sorted(asked, reverse=True, key=lambda one: one[0]) if asker), None)
        if (owner := _tree_owner(name)) is None or last is None or last == owner[-1][1]:
            continue
        target = placing.name(_asked_by(owner, last))
        if "campaign.json" in (held := lying.get((target, tenant, campaign_id), set())):
            tree.did["inner campaign(s) left where they lie: their asker holds that id"] += 1
            continue
        if held:
            at_target = tree.home / _INNER / target / tenant / "campaigns" / campaign_id
            raise StepRefusedError(at_target, f"holds files but no campaign of that id (a torn move); {_CLEARS}")
        moved[(name, tenant, campaign_id)] = last
        if len({asker for _, asker in asked if asker}) > 1:
            tree.did["inner campaign(s) two cycles ran, moved to the last"] += 1
        else:
            tree.did["inner campaign(s) moved to their asker's tree"] += 1
    return moved


def _campaigns_lie_with_their_asker(tree: StepTree) -> None:
    """An inner campaign lies in the tree of the cycle whose cell asked it, and a spawn line names no cycle. The key it
    leaves ran a fork's cells in its parent's tree, so each campaign a cycle other than its tree's owner asked moves,
    every file under it, to the same path under its asker's tree, a tree its cycles own renamed with it; where two
    cycles asked one, the last asked. One whose asker's tree holds its id, that names no asker, or that lies in a tree
    spelling no owner stays. Then each stored spelling of a moved place is re-pointed (`_place_spellings`). A second
    walk finds no asker named, so moves nothing."""
    files = tree.files(f"{_INNER}/**")
    moved = _borrowed(tree, files)
    _spawns_name_no_cycle(tree)
    if not moved:
        return
    placing = _Placing(moved)
    emptied: set[Path] = set()
    # A subject's stamp first, which every write under it grows; then locks, since a file's move takes the one beside it.
    for path in sorted(files, key=lambda path: (path.name != ".stamp", not path.name.endswith(".lock"))):
        name, tenant, *under = path.relative_to(tree.home / _INNER).parts
        owns = len(under) > 2 and under[0] == "campaigns"
        if (now := placing.campaign(name, tenant, under[1]) if owns else placing.tree_of(name, tenant)) == name:
            continue
        if (to := tree.home / _INNER / now / tenant / Path(*under)).exists():
            raise StepRefusedError(to, f"a moved campaign's file lies there already (a torn move); {_CLEARS}")
        tree.move(path, to)
        tree.did["file(s) moved with their campaign or tree"] += 1
        tree_dir = tree.home / _INNER / name
        emptied.add(tree_dir / tenant / "campaigns" / under[1] if owns else tree_dir)
    for gone in sorted(emptied, reverse=True):
        prune_empty_dirs(gone)
        remove_bare_dir(gone)
    _place_spellings(tree, placing)


def _place_spellings(tree: StepTree, placing: _Placing) -> None:
    """Each stored spelling of a moved campaign's or tree's place, where it lies now: the box log's asked workspace
    (by its job's hop), the account book's ledgers and hold ids, the command log's addresses. A file of any other
    install or account kind spelling one refuses the landing, named."""
    for box in tree.files(f"{_JOBS}/box.jsonl"):
        rows = list(_raw_rows(tree, box))
        hops = {
            row["job_id"]: row["hop"]["campaign_id"] for _, _, row in rows if isinstance(row, dict) and row.get("hop")
        }
        lines = [line for _, line, _ in rows]
        for at, line, row in rows:
            if not isinstance(row, dict):
                continue
            placed = json.loads(placing.text(line))
            if (ws := _INNER_PATH.fullmatch(row.get("workspace") or "")) and (campaign := hops.get(row["job_id"])):
                placed["workspace"] = f"{_INNER}/{placing.campaign(ws['tree'], ws['tenant'], campaign)}/{ws['tenant']}"
            if placed != row:
                lines[at - 1] = json.dumps(placed, separators=(",", ":"), ensure_ascii=False)
                tree.did["box line(s) re-pointed to their campaign's tree"] += 1
        if lines != [line for _, line, _ in rows]:
            tree.write(box, "\n".join(lines).encode("utf-8"))
    for book in tree.files("projects/*/money_book.jsonl"):
        lines = tree.read(book).decode("utf-8").split("\n")
        if (placed_lines := [placing.text(line) for line in lines]) != lines:
            tree.did["book line(s) re-pointed"] += sum(one != two for one, two in zip(lines, placed_lines, strict=True))
            tree.write(book, "\n".join(placed_lines).encode("utf-8"))
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        tenant, rows = log.parent.parent.name, list(_raw_rows(tree, log))
        lines = [line for _, line, _ in rows]
        for at, _line, row in rows:
            if isinstance(row, dict) and row.get("record_type") == "command" and _readdressed(placing, tenant, row):
                lines[at - 1] = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
                tree.did["command(s) re-addressed to their campaign's tree"] += 1
        if lines != [line for _, line, _ in rows]:
            tree.write(log, "\n".join(lines).encode("utf-8"))
    spellings = [
        f"{name}{sep}{tenant}{sep}campaigns{sep}{campaign_id}".encode()
        for name, tenant, campaign_id in placing.moved
        for sep in ("/", "\\")
    ]
    for name, patterns in _SPELLINGS_READ:
        for path in tree.files(*patterns):
            if any(spelled in tree.read(path) for spelled in spellings):
                raise StepRefusedError(path, f"its {name} spells a moved inner campaign's place: no step reads it")


# A subject's kinds that address a campaign, by the `/`-joined ids each spells (`kind:<campaign>[/…]`), as 88d7a519
# spelled them; the workspace's (empty) and a draft's name no tree.
_ADDRESSED_KINDS = {"campaign": 1, "cycle": 2, "candidate": 4}


def _cycle_path(encoded: str | None) -> tuple[_Hop, ...]:
    """A chain of hops as a subject's `in=` segment or a command's `descend` spells it: `c::y~c::y…`."""
    hops = []
    for one in encoded.split(_HOP_SEP) if encoded else ():
        campaign_id, sep, cycle_id = one.partition(_UNIT_SEP)
        if not sep or not campaign_id or not cycle_id:
            raise ValueError(f"Malformed cycle-path hop: {one!r} (expected 'campaign{_UNIT_SEP}cycle').")
        hops.append((campaign_id, cycle_id))
    return tuple(hops)


def _spelled(path: Iterable[_Hop]) -> str:
    return _HOP_SEP.join(f"{campaign_id}{_UNIT_SEP}{cycle_id}" for campaign_id, cycle_id in path)


def _readdressed(placing: _Placing, tenant: str, row: dict[str, Any]) -> bool:
    """A command's subject and its payload's address, where the campaign it names moved: whether either did. A
    subject's chain is its `;in=` segment, re-spelled in place."""
    was = json.dumps(row)
    address, *segments = row["subject"].split(";")
    if (kind := address.partition(":"))[0] in _ADDRESSED_KINDS:
        at = next((n for n, segment in enumerate(segments) if segment.partition("=")[0] == "in"), None)
        inside = () if at is None else _cycle_path(segments[at].partition("=")[2])
        if (moved := placing.inside(inside, tenant, kind[2].split("/")[0])) != inside:
            assert at is not None
            segments[at] = f"in={_spelled(moved)}"
            row["subject"] = ";".join([address, *segments])
    if isinstance(payload := row.get("payload"), dict) and payload.get("descend"):
        *above, leaf = ((payload["campaign_id"], payload["cycle_id"]), *_cycle_path(payload["descend"]))
        root, *below = (*placing.inside(tuple(above), tenant, leaf[0]), leaf)
        payload.update({"campaign_id": root[0], "cycle_id": root[1]})
        if below:
            payload["descend"] = _spelled(below)
    return json.dumps(row) != was


# ---- 0502274c → r10b: a manifest row that names its member states no type -----------------------------------------

# The library members the key the step leaves shipped, by name, and their kinds then (`NODE_MEMBERS`).
_SHIPPED_KINDS = {
    name: kind
    for kind, names in {
        "llm": "capo_init gepa_reflect l1_critique l1_generate l2_context l3_plan "
        "levi_paradigm_shift levi_refine levi_seed rewrite",
        "sampler": "adaptive_queue blocks minibatch proxy_css",
        "algorithm": "block_pool demo_pool few_shot locus_crossover mating population_rejoin shot_crossover survival",
        "selector": "map_elites paired_election pareto population",
        "eliminator": "minibatch_gate paired_t pobb",
        "controller": "escalation",
    }.items()
    for name in names.split()
}


def _kind_said_once(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """Each row naming its `member` loses its `type` line: its member's kind is its type. A row whose type agreed is
    counted; one whose type contradicted its member, which the key the step leaves refused at selection and which now
    selects as its member's kind, is counted apart and named; one naming a member that key did not ship is a third
    tally, its kind unread. A row naming no member stands."""
    said: Counter[str] = Counter()
    for node, row in rows.items():
        if not isinstance(row, dict) or "member" not in row or "type" not in row:
            continue
        stated, kind = row.pop("type"), _SHIPPED_KINDS.get(row["member"])
        lines.dropped((node, "type"))
        if kind is None:
            said["optimizer manifest row(s) dropped their `type` line, kind unread: no shipped member"] += 1
        elif stated != kind:
            said[
                f"{lines.file}: row {node!r} stated type {stated}, and its member {row['member']!r} is {kind}: "
                "refused at selection before, it now selects as its member's kind"
            ] += 1
        else:
            said["optimizer manifest row(s) dropped the `type` line their member's kind states"] += 1
    return said


def _kind_stated_once(tree: StepTree) -> None:
    """Every install's whole optimizer manifest states each member row's kind once, by its member."""
    _carry_manifests(
        tree,
        _kind_said_once,
        cannot="its member rows' `type` is no one-line block key, so no `type` line can be dropped",
    )


# ---- r19c link B: a roster is filed whole ----------------------------------------------------------------------------

# Each built-in panel's defaulted fields at the key this step leaves, by connector and where the model sits in a
# roster (`*`: each item or value), as a roster filed unset ran them: spelled here, never read off a live model, as
# the step replays under later code. DbllmbenchPanel, ResolvedInnerPanel: none.
_SEAT = dict.fromkeys(("inner_dataset", "inner_model", "inner_provider", "inner_route_order")) | {"run_seed": 0}
_PANEL_DEFAULTS: dict[str, dict[tuple[str, ...], dict[str, Any]]] = {
    "dbllmbench": {},
    "harbor": {(): {"reward_key": None, "binary_reward": False, "package_cache": None}},
    "promptpotter": {
        ("inner_panel",): {"inner_nodes": {}},  # InnerTasks
        ("inner_panel", "tasks", "*"): _SEAT | {"held_out": False},  # Seat
        ("inner_panel", "inner_nodes", "*", "*"): {"config": {}},  # ManifestNodeOverlay
    },
}


def _laid_whole(doc: dict[str, Any] | list[Any], at: tuple[str, ...], defaults: dict[str, Any]) -> int:
    """Each of *defaults* the model at *at* in *doc* lacks, laid; a key it holds is never overwritten."""
    model = cast("dict[str, Any]", doc)  # wherever *at* names a key or ends
    if at:
        subs = (doc.values() if isinstance(doc, dict) else doc) if at[0] == "*" else [model.get(at[0])]
        return sum(_laid_whole(sub, at[1:], defaults) for sub in subs if sub is not None)
    lacked = {key: copy.deepcopy(value) for key, value in defaults.items() if key not in model}
    model.update(lacked)
    return len(lacked)


def _rosters_filed_whole(tree: StepTree) -> None:
    """A resolved run's roster and moved panel are filed whole: each default the key it leaves left unsaid, by its
    campaign's connector; a moved panel equal to the roster once both are whole is no move. A roster of a connector
    the table does not hold (a plugin's) refuses: its defaults are on no file."""
    named: dict[Path, str | None] = {}

    def connector_of(ledger: Path) -> str | None:
        campaign = ledger.parents[3] / "campaign.json"
        if campaign not in named:
            held = tree.json(campaign) if campaign.is_file() else {}
            named[campaign] = held.get("declaration", {}).get("spec", {}).get("environment", {}).get("connector")
        return named[campaign]

    def whole(ledger: Path, line: dict[str, Any]) -> bool:
        held = [key for key in ("experiment", "moved_panel") if line["record_type"] == "resolved_run" and line.get(key)]
        if not held:
            return False
        if (table := _PANEL_DEFAULTS.get(connector := connector_of(ledger) or "")) is None:
            raise StepRefusedError(ledger, f"a roster of connector {connector!r}, whose panel defaults no file holds")
        laid = sum(_laid_whole(line[key], at, defaults) for key in held for at, defaults in table.items())
        cleared = line.get("moved_panel") is not None and line["moved_panel"] == line["experiment"]
        if laid:
            tree.did["roster(s) filed whole"] += 1
            tree.did["roster leaves laid at the default they ran under"] += laid
        if cleared:
            line["moved_panel"] = None
            tree.did["false moves cleared: a stated default, the standing roster once both are whole"] += 1
        return bool(laid) or cleared

    _mend_lines(tree, _LEDGER, whole)


# ---- r19c link C: a launch files what it ran -------------------------------------------------------------------------


class _LaunchFiled:
    """One chain's launches, read in order: each `run_wiring` line files its treatment and bench leaves, and its drift
    re-reads the launch before. The key this step leaves filed a drift against the mint's treatment: `None` when equal,
    else the two treatments and the mint's bench leaves moved (`null`: moved, unknown). A bench unknown on both lines
    but equal to the mint's on both is unmoved; the manifest's leaves were never filed, so a moved hash reads unknown."""

    _OLD_DRIFT = frozenset({"bench", "declared", "running"})

    def __init__(self, tree: StepTree, ledger: Path) -> None:
        self._tree, self._ledger = tree, ledger
        campaign = ledger.parents[3] / "campaign.json"
        self._treatment: dict[str, Any] | None = tree.json(campaign).get("treatment") if campaign.is_file() else None
        self._mint: dict[str, Any] | None = None
        self._minted = False
        self._before: tuple[dict[str, Any], dict[str, Any] | None, object] | None = None

    def forked(self, ledger: Path, /) -> _LaunchFiled:
        fork = copy.copy(self)
        fork._ledger = ledger
        return fork

    def mended(self, line: dict[str, Any]) -> bool:
        if line["record_type"] == "resolved_run" and "default_laid" in line:
            laid = line.pop("default_laid")
            if not self._minted:  # the chain's first: the mint's
                self._mint, self._minted = laid, True
            return True
        if line["record_type"] != "run_wiring" or "treatment" in line:
            return False
        drift = line.get("defaults_drift")
        if drift is not None and set(drift) != self._OLD_DRIFT:
            raise StepRefusedError(
                self._ledger, f"a drift of fields {sorted(drift)}, which the key it leaves never wrote"
            )
        if drift is not None:
            treatment: dict[str, Any] = drift["running"]
        elif self._treatment is None:
            raise StepRefusedError(self._ledger.parents[3] / "campaign.json", "a campaign that files no treatment")
        else:
            treatment = self._treatment
        moved = None if drift is None else drift["bench"]
        default = None if self._mint is None or (drift is not None and moved is None) else dict(self._mint)
        for leaf in moved or ():
            if default is not None and leaf["now"] is None:
                default.pop(leaf["path"], None)
            elif default is not None:
                default[leaf["path"]] = leaf["now"]
        # What this line's bench equals when its values are unknown: the mint's where it did not move, else itself.
        bench_as: object = default if default is not None else ("mint" if drift is None or moved == [] else object())
        line |= {"treatment": treatment, "default_laid": default, "manifest_laid": None, "defaults_drift": None}
        if (before := self._before) is not None:
            was, filed, filed_as = before
            if filed is not None and default is not None:
                bench: list[dict[str, Any]] | None = [
                    {"path": p, "filed": filed.get(p), "now": default.get(p)}
                    for p in sorted(filed.keys() | default.keys())
                    if filed.get(p) != default.get(p)
                ]
            else:
                bench = [] if filed_as == bench_as else None
            parts = [p for p in treatment if p != "manifest" and treatment.get(p) != was.get(p)]
            manifest: list[Any] | None = [] if was.get("manifest") == treatment.get("manifest") else None
            if bench != [] or manifest != [] or parts:
                line["defaults_drift"] = {"bench": bench, "manifest": manifest, "parts": parts}
                self._tree.did["drifts whose manifest leaves read unknown: its old hash moved"] += manifest is None
        if drift is not None and line["defaults_drift"] is None:
            self._tree.did["drifts cleared: they repeated a move an earlier launch filed"] += 1
        self._tree.did["launch(es) given the treatment they ran"] += 1
        self._before = (treatment, default, bench_as)
        return True


def _launches_file_what_they_ran(tree: StepTree) -> None:
    """Each launch files its treatment, bench leaves and an unknown manifest; its drift reads the launch before, and a
    resolved run no longer files the mint's bench leaves (its `run_wiring` holds them)."""
    _mend_ledgers(tree, _LEDGER, functools.partial(_LaunchFiled, tree))


# ---- r10c link 1: a reply's kind is filed with its line -------------------------------------------------------------

# A filed reply's shape, as the key this step leaves wrote it: each object's keys by its path; a path whose value is a
# list of objects or one object is read whole too.
type _Shape = dict[str, frozenset[str]]

_L1_REPLY: _Shape = {
    "": frozenset({"variants", "recombinations"}),
    "variants": frozenset({"evidence_grounding", "mechanism", "targets_rows", "edits", "pipeline_overlay", "shots"}),
    "variants.evidence_grounding": frozenset({"row", "citation"}),
    "variants.edits": frozenset({"at", "op", "anchor", "text"}),
    "recombinations": frozenset({"main", "donor", "from_donor", "changes_description"}),
}


def _read_whole(shape: _Shape, value: object, at: str = "") -> bool:
    """Whether *value*, at *at*, holds only the keys *shape* states there, every object under it as well."""
    held = value if isinstance(value, list) else [value]
    for one in held:
        if one is None and at:
            continue
        if not isinstance(one, dict) or not one.keys() <= shape[at]:
            return False
        if not all(
            _read_whole(shape, one[key], f"{at}.{key}".lstrip(".")) for key in one if f"{at}.{key}".lstrip(".") in shape
        ):
            return False
    return True


def _disagreeing(shape: _Shape, said: object, offered: list[str], at: str = "") -> str | None:
    """A property the schema offered that the reply lacks, or a key it did not offer that the reply filled."""
    for one in said if isinstance(said, list) else [said]:
        if not isinstance(one, dict):
            continue
        here = {p.rpartition(".")[2] for p in offered if p.rpartition(".")[0] == at}
        if lacked := sorted(here - one.keys()):
            return f"the schema offered {at or 'the reply'}'s {lacked}, which the reply lacks"
        if filled := sorted(k for k in one.keys() - here if one[k] not in (None, "", [], {})):
            return f"the reply filled {at or 'the reply'}'s {filled}, which the schema never offered"
        for key in one.keys() & here:
            if (path := f"{at}.{key}".lstrip(".")) in shape and (
                said_there := _disagreeing(shape, one[key], offered, path)
            ):
                return said_there
    return None


def _whole(said: dict[str, Any], unsent: Mapping[str, object]) -> None:
    """Each field *unsent* names by its path (the reply's own, or one under a field of it), laid on *said* at its
    default where the call's model never sent it: the reply as its kind's whole files it."""
    for path, default in unsent.items():
        head, _, field = path.rpartition(".")
        held = said.get(head) if head else said
        for one in held if isinstance(held, list) else [held]:
            if isinstance(one, dict):
                one.setdefault(field, copy.deepcopy(default))


def _offered_on_the_wire(schema: Mapping[str, object]) -> list[str]:
    """Every property path a wire schema offers, dotted, through array items, ``anyOf`` and ``$ref``s, each named as
    the wire names it: the walk as 29ee95cd4 filed a reply's ``offered`` by, read into no model."""
    defs = schema.get("$defs")

    def walk(node: object, at: str) -> Iterator[str]:
        if isinstance(node, dict) and isinstance(ref := node.get("$ref"), str) and isinstance(defs, dict):
            node = defs[ref.rsplit("/", 1)[-1]]
        if not isinstance(node, dict):
            return
        for member in node.get("anyOf") or ():
            yield from walk(member, at)
        yield from walk(node.get("items"), at)
        for name, held in (node.get("properties") or {}).items():
            yield (path := f"{at}.{name}" if at else name)
            yield from walk(held, path)

    return sorted(set(walk(schema, "")))


def _reply_filed(
    ledger: Path, line: dict[str, Any], kind: str, shape: _Shape, keyed_on: str, unsent: Mapping[str, object] = {}
) -> bool:
    """A parsed reply holding *keyed_on* moves to the line's ``reply`` under *kind*, its ``offered`` the paths its line's
    own schema offered, each field of the kind's whole its call never sent laid at its default (*unsent*); one *shape*
    does not read whole, one with no schema, or one its schema disagrees with refuses."""
    payload = line["payload"]
    said = payload.get("response")
    if not isinstance(said, dict) or keyed_on not in said:
        return False
    where = f"llm_call {line.get('call_id')!r} of {line.get('node')!r}"
    if not _read_whole(shape, said):
        raise StepRefusedError(ledger, f"{where} files a reply of keys {sorted(said)} that no {kind} reply holds")
    if not isinstance(schema := payload.get("response_schema"), dict):
        raise StepRefusedError(ledger, f"{where} files a {kind} reply with no schema to read what it offered")
    offered = _offered_on_the_wire(schema)
    if (said_so := _disagreeing(shape, said, offered)) is not None:
        raise StepRefusedError(ledger, f"{where}: {said_so}")
    _whole(said, unsent)
    line["reply"] = {"kind": kind, "offered": offered, "said": payload.pop("response")}
    return True


def _l1_replies_filed_by_kind(tree: StepTree) -> None:
    """An answered call's line files its reply as sent alone (`content`), never a copy as its ``response`` nor the node
    it names twice (`type`); potter's L1 reply moves to the line's ``reply`` under its kind."""

    def filed(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "llm_call":
            return False
        payload = line["payload"]
        moved = payload.pop("type", _ABSENT) is not _ABSENT
        if isinstance(said := payload.get("response"), str) and said == payload.get("content"):
            del payload["response"]
            tree.did["unparsed replies filed once, as sent"] += 1
            moved = True
        if _reply_filed(ledger, line, "potter.l1_generate", _L1_REPLY, "variants"):
            tree.did["L1 replies filed by their kind"] += 1
            moved = True
        return moved

    _mend_lines(tree, _LEDGER, filed)


# ---- r10c link 2: potter's L2 reply is filed by its kind -------------------------------------------------------------

_L2_REPLY: _Shape = {
    "": frozenset(
        {
            "axis_targeted",
            "l1_layout",
            "l1_overrides",
            "rationale",
            "recombinations",
            "terminate_proposal",
            "fork_proposal",
        }
    ),
    "l1_overrides": frozenset({"temperature", "n_variants"}),
    "recombinations": frozenset({"main", "donor", "from_donor", "changes_description"}),
    "terminate_proposal": frozenset({"reason"}),
    "fork_proposal": frozenset({"reason", "unlock_schema_field_rename", "stand_on"}),
}

# What the L2 whole holds that a call's model may not send: the controls and the recombinations it offers by the bit.
_L2_UNSENT: dict[str, object] = {
    "recombinations": [],
    "terminate_proposal": None,
    "fork_proposal": None,
    "fork_proposal.stand_on": "",
}


def _l2_replies_filed_by_kind(tree: StepTree) -> None:
    """Potter's L2 reply moves from the line's ``response`` to its ``reply`` under its kind, filed whole."""

    def filed(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "llm_call" or not _reply_filed(
            ledger, line, "potter.l2_context", _L2_REPLY, "l1_layout", _L2_UNSENT
        ):
            return False
        tree.did["L2 replies filed by their kind"] += 1
        return True

    _mend_lines(tree, _LEDGER, filed)


# ---- r10c link 3: every parsed reply is filed by its kind ------------------------------------------------------------

# Each remaining kind's literal shape, by the key every reply of it holds, and what its whole holds that a call's model
# may not send.
_REPLIES: tuple[tuple[str, str, _Shape, dict[str, object]], ...] = (
    (
        "potter.l1_critique",
        "priority_fix",
        {
            "": frozenset({"failure_highlights", "priority_fix", "suggested_axes"}),
            "failure_highlights": frozenset({"mechanism", "claim", "sample_ids"}),
        },
        {},
    ),
    (
        "potter.l3_plan",
        "plan",
        {
            "": frozenset({"plan", "note", "rationale", "terminate_proposal", "fork_proposal"}),
            "terminate_proposal": _L2_REPLY["terminate_proposal"],
            "fork_proposal": _L2_REPLY["fork_proposal"],
        },
        {"terminate_proposal": None, "fork_proposal": None, "fork_proposal.stand_on": ""},
    ),
    (
        "bench.checkin",
        "task_intent",
        {
            "": frozenset(
                {
                    "persona",
                    "task_intent",
                    "answer_format",
                    "problem_description",
                    "instruction",
                    "thinking_style",
                    "task_context",
                    "assessment",
                    "findings",
                    "next_action",
                    "recap",
                }
            ),
            "task_context": frozenset(
                {
                    "domain",
                    "pipeline_purpose",
                    "data_characteristics",
                    "optimization_goals",
                    "key_challenges",
                    "upstream_context",
                    "downstream_context",
                }
            ),
            "findings": frozenset({"field", "proposed_value", "confidence", "evidence"}),
            "next_action": frozenset({"kind", "questions"}),
            "next_action.questions": frozenset({"field", "prompt", "options"}),
        },
        # A chain with no one target hides the splice framing, never dumping it.
        {"task_context.upstream_context": "", "task_context.downstream_context": ""},
    ),
)


def _replies_filed_by_kind(tree: StepTree) -> None:
    """Every parsed reply moves from the line's ``response`` to its ``reply`` under its kind; a ``response`` no kind's
    literal shape reads refuses, named, so no line holds one after."""

    def filed(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "llm_call" or "response" not in line["payload"]:
            return False
        for kind, keyed_on, shape, unsent in _REPLIES:
            if _reply_filed(ledger, line, kind, shape, keyed_on, unsent):
                tree.did[f"{kind} replies filed by their kind"] += 1
                return True
        said = line["payload"]["response"]
        held = f"keys {sorted(said)}" if isinstance(said, dict) else f"a {type(said).__name__}"
        raise StepRefusedError(
            ledger, f"llm_call {line.get('call_id')!r} of {line.get('node')!r} files a reply of {held} no kind reads"
        )

    _mend_lines(tree, _LEDGER, filed)


# ---- e1c020f8 → r16e2 link 1: a stop files what it read, never its ledger's fold -----------------------------------


def _stops_file_what_they_read(tree: StepTree) -> None:
    """Each `run_phase` line's banked spend loses `spent`, the whole rollup its ledger folded to at the stop. No money
    is lost: that rollup was a copy of the ledger's own `token_usage` lines priced off the account's book, both still
    in the home, and every read folds them. No line is dropped, so no fork's cut moves."""

    def dropped(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "run_phase" or "spent" not in (spend := line.get("spend") or {}):
            return False
        if not isinstance(spend.pop("spent"), dict):
            raise StepRefusedError(ledger, "a stop's banked `spend.spent` is no mapping")
        return True

    for ledger in [*_ledgers(tree, _LEDGER), *tree.files(*(f"{ws}/.workspace/events.jsonl" for ws in _WORKSPACES))]:
        lines = tree.lines(ledger)
        if carried := sum(dropped(ledger, line) for line in lines):
            tree.write_lines(ledger, lines)
            tree.did["run_phase line(s) carried"] += carried
            tree.did["ledger(s) whose stops file what they read"] += 1


# ---- 4bfc9499 → r16e2 link 2: a part at no price is counted as a part, on a rollup's wire --------------------------
# `charges` moves in this key with no byte moved: its fold's `Money.banked` holds rollups, whose new counts only a fold
# this build runs writes. `cycle export` and `draft export` are carried here.

_EXPORT_LEAVES = 9
# `spend.py::USD_RESOLUTION`, spelled again: a step imports no live rule.
_USD_RESOLUTION = 1e-9
_BUCKET_COUNTS = {"unpriced_tokens": "unpriced_parts", "incurred_unpriced_tokens": "incurred_unpriced_parts"}


def _root_kind_above(holds: dict[str, dict[str, Any]], above: str | None) -> str | None:
    """The kind a spawned run's root files a price at: its first spawned hold's above *above*
    (`money_fold.py::_root_kind` over `MoneyFold._filings`)."""
    while above is not None and (hold := holds.get(above)) is not None:
        if hold.get("spawned"):
            resource: str | None = hold["resource"]
            return resource
        above = hold["parent"]
    return None


class _BookPrices:
    """An account's book as the money fold prices a part on it (`money_fold.py::MoneyFold._bill`, `_replayed`): each
    bill's price by its call's part and each replay's by its id, with the kind a spawned run's root files it at."""

    def __init__(self, lines: list[dict[str, Any]]) -> None:
        holds: dict[str, dict[str, Any]] = {}
        self.sent: dict[tuple[str, int], tuple[dict[str, Any], str | None]] = {}
        self.replayed: dict[str, tuple[dict[str, Any], str | None]] = {}
        for line in lines:
            match line.get("record_type"):
                case "hold":
                    holds[line["hold_id"]] = line
                case "bill":
                    call = holds.get(line["hold_id"])
                    root = None if call is None else _root_kind_above(holds, call["parent"])
                    self.sent[(line["hold_id"], line["part"])] = (line["price"], root)
                case "replay_metered":
                    self.replayed[line["replay_id"]] = (line["price"], _root_kind_above(holds, line["hold_id"]))


def _clock(lines: list[dict[str, Any]]) -> list[float]:
    """The wall clock a ledger reached at each line, its stamps' running maximum (`cycle_state.py::LedgerClock`)."""
    at, last = [], float("-inf")
    for line in lines:
        if (own := epoch_seconds(line.get("timestamp"))) is not None:
            last = max(last, own)
        at.append(last)
    return at


def _export_spans(tree: StepTree, ledger: Path) -> list[tuple[list[dict[str, Any]], bool]] | None:
    """The lines an export's spend reads (`cycle_state.py::LEDGER_SPEND`), each with whether it is an L4 inner cycle's:
    the cycle's fork chain, each ancestor cut where its child forked (`read_model.py::fork_chain`), each followed by its
    inner cycles' cut at that instant (`read_model.py::enclosed_spans`). ``None`` where a ledger is gone."""
    chain: list[tuple[Path, list[dict[str, Any]], int | None]] = []
    until: int | None = None
    at: Path | None = ledger
    while at is not None:
        if not tree.files(at.relative_to(tree.home).as_posix()) or any(at == held for held, _, _ in chain):
            return None
        lines = tree.lines(at)
        chain.insert(0, (at, lines[:until] if until is not None else lines, until))
        minted = next((line for line in lines if line["record_type"] == "cycle_minted"), None)
        at = None if minted is None else _parent_ledger(at, minted)
        until = None if at is None or minted is None else int(minted["forked_at_offset"])
    spans: list[tuple[list[dict[str, Any]], bool]] = []
    for path, lines, cut in chain:
        spans.append((lines, False))
        cycle_dir = path.parent.parent
        workspace = cycle_dir.parents[3]
        if _INNER in workspace.relative_to(tree.home).parts:
            continue
        inner = f"{_INNER}/{_tree_name([(cycle_dir.parent.parent.name, cycle_dir.name)])}/{workspace.name}"
        instant = None if cut is None or cut == 0 else _clock(lines)[cut - 1]
        for inner_ledger in tree.files(f"{inner}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}"):
            held = tree.lines(inner_ledger)
            if cut is not None:
                held = held[: 0 if instant is None else bisect.bisect_right(_clock(held), instant)]
            spans.append((held, True))
    return spans


def _joined_spend(spans: list[tuple[list[dict[str, Any]], bool]], book: _BookPrices) -> dict[str, dict[str, Any]]:
    """Per kind the fold files it at (`money_fold.py::_banked_lines`), the spans' parts priced on *book*: the billed
    tokens, the three figures and the two counts of parts at no price. An inner cycle's part is its root filing's."""
    kinds: dict[str, dict[str, Any]] = {}
    for lines, enclosed in spans:
        for line in lines:
            if line["record_type"] != "token_usage" or (enclosed and line.get("root_filing") is None):
                continue
            money = line["money"]
            sent = money["record_type"] == "sent"
            booked = book.sent.get((money["hold_id"], money["part"])) if sent else book.replayed.get(money["replay_id"])
            price, root = (None, None) if booked is None else booked
            kind = money["kind"] if price is None else (root if enclosed and root is not None else price["kind"])
            read, usd = ("unread", None) if price is None else (price["read"], price["usd"])
            held = kinds.setdefault(
                kind,
                {"in": 0, "out": 0, "used_usd": [], "rate_priced_usd": [], "incurred_usd": [], "billed": 0, "all": 0},
            )
            if usd is None:
                held["all"] += 1
            else:
                held["incurred_usd"].append(usd)
            if sent:
                held["in"] += line["input_tokens"]
                held["out"] += line["output_tokens"]
                if read == "reported":
                    held["used_usd"].append(usd)
                elif read == "rate_priced":
                    held["rate_priced_usd"].append(usd)
                if usd is None:
                    held["billed"] += 1
    return kinds


def _spend_check(spend: dict[str, Any], kinds: dict[str, dict[str, Any]]) -> str | None:
    """Where the joined parts and the export's own figures differ, the first such, both figures named."""
    by_kind = spend["by_kind"]
    for kind in sorted({*kinds, *by_kind}):
        bucket, held = by_kind.get(kind), kinds.get(kind)
        if bucket is None:
            return f"{kind}: joined parts the export files no bucket for"
        held = held or {"in": 0, "out": 0, "used_usd": [], "rate_priced_usd": [], "incurred_usd": []}
        for field, ours in (("input_tokens", held["in"]), ("output_tokens", held["out"])):
            if bucket[field] != ours:
                return f"{kind} {field}: filed {bucket[field]}, joined {ours}"
        for field in ("used_usd", "rate_priced_usd", "incurred_usd"):
            if abs(bucket[field] - (ours := math.fsum(held[field]))) > _USD_RESOLUTION:
                return f"{kind} {field}: filed {bucket[field]!r}, joined {ours!r}"
    return None


def _with_counts(held: dict[str, Any], counts: dict[str, int | None]) -> dict[str, Any]:
    """*held* with each count beside the token count it sits after on the model."""
    out: dict[str, Any] = {}
    for key, value in held.items():
        out[key] = value
        if (count := _BUCKET_COUNTS.get(key)) is not None and count in counts:
            out[count] = counts[count]
    return out


def _exports_count_their_unpriced_parts(tree: StepTree) -> None:
    """Each cycle's and draft's `export.json` at version 9 becomes 10: every bucket of its `spend.by_kind` gains the
    count of parts billed at no price (`unpriced_parts`) and of parts incurred at none (`incurred_unpriced_parts`), the
    rollup the billed one's total. Derived where the home holds the ledgers its spend read and the account's book, and
    the joined parts equal the export's own figures, kind by kind; else not counted (null), which reads as a floor,
    never 0. Version 10 is this step's own output, walked; any other refuses, as the reader of the key it leaves
    refuses it."""
    books: dict[Path, _BookPrices | None] = {}
    for export in tree.files(
        *(f"{ws}/campaigns/*/cycles/*/export.json" for ws in _WORKSPACES),
        *(f"{ws}/drafts/*/export.json" for ws in _WORKSPACES),
    ):
        doc = tree.json(export)
        if doc.get("artifact_version") == _EXPORT_LEAVES + 1:
            continue
        if doc.get("artifact_version") != _EXPORT_LEAVES:
            raise StepRefusedError(
                export, f"export artifact_version {doc.get('artifact_version')!r}: the step translates 9 alone"
            )
        rel = export.relative_to(tree.home).parts
        workspace = tree.home.joinpath(*rel[: 2 if rel[0] == "projects" else 3])
        ledger = workspace / "campaigns" / doc["campaign_id"] / "cycles" / doc["cycle_id"] / _RUNTIME / _LEDGER
        spans = _export_spans(tree, ledger)
        account = _account_of(tree, ledger)
        if account not in books:
            book = account / "money_book.jsonl"
            present = tree.files(book.relative_to(tree.home).as_posix())
            books[account] = _BookPrices(tree.lines(book)) if present else None
        priced = books[account]
        spend = doc["spend"]
        kinds = None if spans is None or priced is None else _joined_spend(spans, priced)
        failed = None if kinds is None else _spend_check(spend, kinds)
        if kinds is None:
            tree.did["export(s) not counted: no ledger or book"] += 1
        elif failed is not None:
            tree.did[f"export(s) not counted: {export.relative_to(tree.home).as_posix()}: {failed}"] += 1
        else:
            tree.did["export(s) derived"] += 1
        counted = kinds is not None and failed is None
        for kind, bucket in list(spend["by_kind"].items()):
            held = (kinds or {}).get(kind, {"billed": 0, "all": 0})
            spend["by_kind"][kind] = _with_counts(
                bucket,
                {
                    "unpriced_parts": held["billed"] if counted else None,
                    "incurred_unpriced_parts": held["all"] if counted else None,
                },
            )
        total = sum(b["unpriced_parts"] for b in spend["by_kind"].values()) if counted else None
        doc["spend"] = _with_counts(spend, {"unpriced_parts": total})
        doc["artifact_version"] = _EXPORT_LEAVES + 1
        tree.write_json(export, doc)


# ---- 6c6b8602 → r16e2 link 3: an outer row carries its inner run's bill as `step_tokens` ---------------------------
# No money is lost on either kind: the inner run's ledger and its account's book hold every bill, and a row's `cost`
# was a copy of their sum (`SpendRollup.sent_usd`); where the ledger is gone, that copy stays on the row as a floor.

_INNER_REPORT = "inner"  # `proxies.py::INNER_FACTS_KEY`
_STEP_PARTS = {"reasoning_tokens": "reasoning", "cache_read_tokens": "cache_read", "cache_write_tokens": "cache_write"}


def _inner_candidates(tree: StepTree, campaign: str, ledger: Path | None) -> list[Path]:
    """The trees an outer row's inner campaign may lie under: its asker's, where a ledger's line names one and that
    tree holds the campaign; else every tree holding it (a content id one tree or several may hold)."""
    if ledger is not None:
        cycle_dir = ledger.parent.parent
        workspace = cycle_dir.parents[3]
        rel = workspace.relative_to(tree.home).parts
        above = _tree_owner(workspace.parent.name) if rel[0] == _INNER else ()
        hop = (cycle_dir.parent.parent.name, cycle_dir.name)
        if above is not None:
            own = tree.home / _INNER / _tree_name((*above, hop)) / workspace.name / "campaigns" / campaign
            if tree.files(f"{own.relative_to(tree.home).as_posix()}/cycles/*/{_RUNTIME}/{_LEDGER}"):
                return [own]
    held = tree.files(f"{_INNER}/*/*/campaigns/{campaign}/cycles/*/{_RUNTIME}/{_LEDGER}")
    return sorted({path.parents[3] for path in held})


def _rebuilt_steps(
    tree: StepTree, campaign: Path, books: dict[Path, _BookPrices | None]
) -> tuple[dict[str, dict[str, Any]], float, int] | None:
    """The steps a fresh row files for an inner campaign (`proxies.py::inner_step_tokens`), off its cycles' `sent`
    parts priced on its tenant's book, with the bill and tokens the old row summed; ``None`` where no book is."""
    nodes: dict[str, list[tuple[dict[str, Any], dict[str, Any] | None]]] = {}
    for ledger in tree.files(f"{campaign.relative_to(tree.home).as_posix()}/cycles/*/{_RUNTIME}/{_LEDGER}"):
        account = _account_of(tree, ledger)
        if account not in books:
            book = account / "money_book.jsonl"
            books[account] = (
                _BookPrices(tree.lines(book)) if tree.files(book.relative_to(tree.home).as_posix()) else None
            )
        if (priced := books[account]) is None:
            return None
        for line in tree.lines(ledger):
            if line["record_type"] == "token_usage" and (money := line["money"])["record_type"] == "sent":
                booked = priced.sent.get((money["hold_id"], money["part"]))
                nodes.setdefault(line["node"], []).append((line, None if booked is None else booked[0]))
    steps: dict[str, dict[str, Any]] = {}
    billed, tokens = 0.0, 0
    for node, parts in nodes.items():
        step: dict[str, Any] = {
            "input": sum(line["input_tokens"] for line, _ in parts),
            "output": sum(line["output_tokens"] for line, _ in parts),
        }
        for field, part in _STEP_PARTS.items():
            if total := sum(line.get(field) or 0 for line, _ in parts):
                step[part] = total
        step["estimated"] = False
        unread = [line for line, price in parts if price is None or price["usd"] is None]
        reads = {price["read"] for _, price in parts if price is not None and price["usd"] is not None}
        usd = 0.0
        for _, price in parts:
            if price is not None and price["usd"] is not None:
                usd += price["usd"]
        if unread:
            if not sum(line["input_tokens"] + line["output_tokens"] for line in unread):
                step["unreported_attempts"] = len(unread)
        elif "rate_priced" in reads:
            step["rate_priced_usd"] = usd
        else:
            step["cost_usd"] = usd
        for field in ("model", "provider"):
            if len(said := {line.get(field) for line, _ in parts}) == 1 and (value := said.pop()) is not None:
                step[field] = value
        steps[node] = step
        billed += usd
        tokens += step["input"] + step["output"]
    return steps, billed, tokens


def _outer_row_billed(
    tree: StepTree, data: dict[str, Any], ledger: Path | None, books: dict[Path, _BookPrices | None], where: str
) -> bool:
    """*data* (a row's `pipeline_data`) with its report's `cost` and `tokens` replaced by its inner run's steps, or
    by one unknown step under its terminal node; whether it moved."""
    report = data.get("cell_report") or {}
    if _INNER_REPORT not in report or not {"cost", "tokens"} & report.keys():
        return False
    named = f"{where}: an outer row of {report.get('inner_campaign')!r}"
    if data.get("step_tokens"):
        raise StepRefusedError(tree.home, f"{named} holds both an old report's bill and `step_tokens`")
    cost, tokens = report.pop("cost", None), report.pop("tokens", None)
    built: dict[str, dict[str, dict[str, Any]]] = {}
    unknown = "no inner ledger"
    for candidate in _inner_candidates(tree, report["inner_campaign"], ledger) if report.get("inner_campaign") else []:
        if (rebuilt := _rebuilt_steps(tree, candidate, books)) is None:
            continue
        steps, billed, counted = rebuilt
        if (cost is None or abs(billed - cost) <= _USD_RESOLUTION) and (tokens is None or counted == tokens):
            built[json.dumps(steps, sort_keys=True)] = steps
        else:
            unknown = "contradicted by its inner ledger"
            tree.did[f"{named}: contradicted, cost {cost!r} vs {billed!r}, tokens {tokens!r} vs {counted!r}"] += 1
    if len(built) == 1:
        data["step_tokens"] = next(iter(built.values()))
        tree.did[f"{where} outer row(s) rebuilt from their inner ledger"] += 1
        return True
    if (node := data.get("terminal_node")) is None:
        raise StepRefusedError(tree.home, f"{named} has no inner ledger to rebuild from and no terminal node")
    floor = {} if cost is None else {"rate_priced_usd": cost}
    data["step_tokens"] = {node: {"input": 0, "output": 0, "estimated": False, **floor, "unreported_attempts": 1}}
    unknown = "two rebuilds that differ" if built else unknown
    tree.did[f"{where} outer row(s) unknown, {unknown}"] += 1
    tree.did[f"{where} token(s) dropped, {unknown}"] += tokens or 0
    return True


def _mend_pipelines(tree: StepTree, mend: Callable[[dict[str, Any], Path | None, str], bool]) -> None:
    """Every filed pipeline map handed to *mend* with its ledger (``None`` in the archive) and its tier: an archive
    cell row's `pipeline_data` ("archive"), a cold row's `pd` ("cold", the fields a compaction moved), a ledger's
    `sample_scored` line's `result.pipeline_data` ("ledger"). A file is written only where a mend moved a map of it."""
    for tier, files, key in (("archive", _CELL_FILES, "pipeline_data"), ("cold", _COLD_FILES, "pd")):
        for path in _archived(tree, files):
            rows = tree.lines(path)
            if True in [mend(row[key] or {}, None, tier) for row in rows]:
                tree.write_lines(path, rows)
    for ledger in _ledgers(tree, _LEDGER):
        lines = tree.lines(ledger)
        scored = (line["result"] for line in lines if line["record_type"] == "sample_scored" and line.get("result"))
        if True in [mend(result["pipeline_data"] or {}, ledger, "ledger") for result in scored]:
            tree.write_lines(ledger, lines)


def _outer_rows_carry_their_inner_bill(tree: StepTree) -> None:
    """Each outer row (an archive cell, a ledger's `sample_scored` line) whose recursion report files `cost` or
    `tokens` drops both and carries the steps its inner run sent, rebuilt from that run's ledger and book where
    exactly one rebuild equals the old figures; else one step under its terminal node left unreported, its old cost a
    floor. A row holding `step_tokens` beside an old figure refuses; a second walk finds no old figure."""
    books: dict[Path, _BookPrices | None] = {}
    _mend_pipelines(tree, lambda data, ledger, tier: _outer_row_billed(tree, data, ledger, books, tier))


# ---- 2a9d18bc → r10e: a param states its value schema; a lever's breach is its member's refusal ---------------------

# The reasons potter's own L4 layout judge filed, by the bench's reason its member's refusal files the same breach as.
_LEVER_BREACHES = {
    "layout_node_not_l4_editable": "unknown_param",
    "l1_layout_unparseable": "type_mismatch",
    "l1_layout_missing_mandatory": "type_mismatch",
    "l1_layout_unknown_placeholder": "type_mismatch",
}
# Notes that judge filed as failures on a layout the member renders: no reason of the tip's is true of such an arm.
_LEVER_NOTES = frozenset({"l1_layout_voids_prefix", "l1_layout_unchanged_from_prior"})


def _breached_levers_are_member_refusals(tree: StepTree) -> None:
    """Each failure filed under one of potter's four L4 layout reasons, as a value and as an `l1_rejected` count's key,
    reads the bench's; a line holding either soft note refuses. A second walk finds no old reason."""

    def breached(ledger: Path, line: dict[str, Any]) -> bool:
        moved = False
        for held in _dicts(line):
            if isinstance(rejected := held.get("l1_rejected"), dict):
                if noted := rejected.keys() & _LEVER_NOTES:
                    raise StepRefusedError(ledger, f"an L1 readout counts {sorted(noted)}, which no reason now files")
                if old := rejected.keys() & _LEVER_BREACHES.keys():
                    for reason in sorted(old):
                        new = _LEVER_BREACHES[reason]
                        rejected[new] = rejected.get(new, 0) + rejected.pop(reason)
                    tree.did["l1_rejected count(s) re-keyed under the bench's reason"] += len(old)
                    moved = True
            if "axis" not in held or not isinstance(reason := held.get("reason"), str):
                continue
            if reason in _LEVER_NOTES:
                raise StepRefusedError(
                    ledger, f"a failure filed {reason!r} on {held['axis']!r}, which no reason now files"
                )
            if reason in _LEVER_BREACHES:
                held["reason"] = _LEVER_BREACHES[reason]
                tree.did["lever breach(es) filed under the bench's reason"] += 1
                moved = True
        return moved

    _mend_lines(tree, _LEDGER, breached)


# ---- fe2f576b → e47710e2: a param row no longer serves whether its set was stated --------------------------------------
_PARAM_ROWS_FILED = frozenset({"cycle_minted", "command_ack"})


def _param_rows_state_no_stated(tree: StepTree) -> None:
    """A param row (`NodeConfigParam`, the one model naming `permitted_stated`) filed on a mint's cut or a kept
    answer drops the flag: a narrowing now reads the stated set where it is laid. A second walk counts none."""

    def dropped(row: object) -> bool:
        if not isinstance(row, dict) or row.get("record_type") not in _PARAM_ROWS_FILED:
            return False
        if gone := sum(held.pop("permitted_stated", _ABSENT) is not _ABSENT for held in list(_dicts(row))):
            tree.did["param row(s) no longer filed with permitted_stated"] += gone
        return bool(gone)

    _mend_lines(tree, _LEDGER, lambda _ledger, line: dropped(line))
    for log in tree.files(
        *(f"{ws}/.workspace/{name}" for ws in _WORKSPACES for name in ("events.jsonl", "commands.jsonl"))
    ):
        rows = list(_raw_rows(tree, log))
        lines = [line for _, line, _ in rows]
        for at, _line, row in rows:
            if dropped(row):
                lines[at - 1] = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
        if lines != [line for _, line, _ in rows]:
            tree.write(log, "\n".join(lines).encode("utf-8"))


# ---- r14c: a legacy null level with scored rows on a warm stamp is a stated absence -------------------------------------

# `domain/phases.py::ERROR_CATEGORY_INFO`'s charged categories as the code it leaves read them: a charged error is a
# scored miss (`GradedCell.scored`), any other errored row no score.
_CHARGED_ERRORS = frozenset({"CLIENT", "PARAMETER_REFUSED", "PIPELINE", "HALTED", "UNKNOWN"})


def _scored_keys(lines: list[dict[str, Any]], at: int, rnd: int) -> int | None:
    """The distinct scored sample keys of round *rnd*'s ended-on individual (`Election.ended_on`) over every close
    standing at the level series line *at* (its own round's close, filed right after it, included), each entry graded
    by the `sample_scored` line filing its answer (`InRunCells.sheet`, `CellSheet._standing`). ``None`` where an
    entry's answer no line files: a count the raw lines cannot make."""
    closes = {line["round"]: line for line in lines[: at + 2] if line["record_type"] == "round_closed"}
    election = closes[rnd]["election"]
    ended_on = election["adopted"]["arm"] if election["ending"] == "held" else election["leading"]
    graded = {line["result"]["answer"]: line["result"] for line in lines if line["record_type"] == "sample_scored"}
    keys: set[str] = set()
    for close in closes.values():
        for key, answer, _replayed in close["cells"].get(ended_on, ()):
            if (result := graded.get(answer)) is None:
                return None
            category = result.get("error_category")
            if result.get("fitness") is not None and (category is None or category in _CHARGED_ERRORS):
                keys.add(key)
    return len(keys)


def _stated_levels(tree: StepTree, lines: list[dict[str, Any]], start: int) -> bool | None:
    """Each null level of the series lines at or past *start* stated where its round's ended-on individual held scored
    rows on a warm stamp, in place; whether one moved, ``None`` where a count the raw lines cannot make stops it."""
    moved = False
    for at, line in enumerate(lines[start:], start=start):
        if line["record_type"] != "level_series" or None not in (levels := line["series"]["levels"]).values():
            continue
        nulls = [rnd for rnd, level in levels.items() if level is None]
        after = lines[at + 1] if at + 1 < len(lines) else {}
        if after.get("record_type") != "round_closed" or after["round"] != line["round"]:
            tree.did["null level(s) of a series no close follows, kept as filed"] += len(nulls)
            continue
        if line["series"]["stamp"]["id"].startswith("flat"):
            tree.did["null level(s) on a cold stamp kept null"] += len(nulls)
            continue
        for rnd in nulls:
            if (n := _scored_keys(lines, at, int(rnd))) is None:
                return None
            if n:
                levels[rnd] = {"caveat": "no_carried_cell", "cells": n}
                tree.did["null level(s) on a warm stamp stated as no_carried_cell"] += 1
                moved = True
            else:
                tree.did["null level(s) with no scored row kept null"] += 1
    return moved


def _dropped(tree: StepTree, cycles: dict[Path, _MintedCycle], unsettled: dict[Path, str]) -> None:
    """Each ledger the raw lines cannot count, dropped where `_drop_route` routes it: a cycle with every cycle on top
    of it, as `_fork_asks_are_starts` wipes; an inner one with the outer cycle that owns its tree, or its tree alone
    where that cycle is not on disk; a draft's directory whole."""
    wiped: dict[Path, str] = {}
    trees: list[Path] = []
    for ledger, why in unsettled.items():
        place, cycle, alone = _drop_route(tree, ledger)
        if cycle in cycles:
            wiped[cycle] = why if cycle == ledger else f"its inner cycle holds {why}"
        elif alone is not None and alone.is_dir() and alone not in trees:
            trees.append(alone)
            tree.did[f"tree(s) dropped alone, from {place}: {alone.name}: {why}"] += 1
    _remove_trees(tree, trees)
    if not wiped:
        return
    wiped |= {
        ledger: f"on top of {below}"
        for ledger in cycles
        if ledger not in wiped and (below := _on_top(cycles, wiped, ledger))
    }
    _wipe_cycles(tree, cycles, wiped, {box: tree.lines(box) for box in tree.files(f"{_JOBS}/box.jsonl")})
    _mend_ledgers(tree, _LEDGER, functools.partial(_ForkMend, cycles, {}, set(wiped)))


def _null_levels_say_why(tree: StepTree) -> None:
    """Each `null` level of a series on a warm stamp whose round's ended-on individual held scored rows becomes the
    absence (`UnreadAbility`: `no_carried_cell` and its scored count); a cold stamp's, or one with no scored row, stays
    `null`, as does every level of a series no close follows (read by nothing). A fork counts its chain's lines under
    its cut. A ledger the raw lines cannot count (a fork's mint chain not on disk, an entry whose answer no line files)
    drops (`_dropped`). Then each export whose `ability` is `null` takes its series' translated level."""
    cycles = {
        ledger: _MintedCycle(tree, ledger)
        for ledger in tree.files(*(f"{ws}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}" for ws in _WORKSPACES))
    }
    mended: dict[Path, list[dict[str, Any]]] = {}
    unsettled: dict[Path, str] = {}
    for ledger in _ledgers(tree, _LEDGER):
        cycle = cycles.get(ledger)
        own = cycle.lines if cycle is not None else tree.lines(ledger)
        if not any(None in line["series"]["levels"].values() for line in own if line["record_type"] == "level_series"):
            continue
        parent = None if cycle is None else cycle.parent
        while parent is not None and parent in cycles:
            parent = cycles[parent].parent
        if parent is not None:
            unsettled[ledger] = "a null level, its fork's mint chain not on disk"
            continue
        stood = [] if cycle is None or cycle.parent is None else list(_stood_at_cut(cycles, cycle))
        if (moved := _stated_levels(tree, [*stood, *own], len(stood))) is None:
            unsettled[ledger] = "a null level, an answer its close walked that no line files"
        elif moved:
            mended[ledger] = own
            tree.write_lines(ledger, own)
    _dropped(tree, cycles, unsettled)
    for export in tree.files(
        *(f"{ws}/campaigns/*/cycles/*/export.json" for ws in _WORKSPACES),
        *(f"{ws}/drafts/*/export.json" for ws in _WORKSPACES),
    ):
        if (measurement := (doc := tree.json(export))["measurement"])["ability"] is not None:
            continue
        series = [
            line for line in mended.get(export.parent / _RUNTIME / _LEDGER, ()) if line["record_type"] == "level_series"
        ]
        if series and (level := series[-1]["series"]["levels"].get(str(measurement["round"]))) is not None:
            measurement["ability"] = level
            tree.write_json(export, doc)
            tree.did["export ability(ies) stated as no_carried_cell"] += 1


# ---- r16c link 1: an unread replay meters at its bound; one filed before it named none ------------------------------


def _unread_replays_drop_their_campaigns(tree: StepTree) -> None:
    """Every unread `replay_metered` line on an account's book never read its bound (`ReplayMetered.bound`), so no
    count its campaign's ceiling made of it can be known: the line goes, with what `_drop_route` routes its ledger
    to: the campaign of its cycle, whole (`_wipe_campaigns`), where that campaign stands; else the tree it routes
    alone; else the line alone. A priced line stands; a book holding no unread one is not read further."""
    books = {book: tree.lines(book) for book in tree.files("projects/*/money_book.jsonl")}
    unread = {
        book: [
            line for line in lines if line.get("record_type") == "replay_metered" and line["price"]["read"] == "unread"
        ]
        for book, lines in books.items()
    }
    if not any(unread.values()):
        return
    campaigns: dict[Path, str] = {}
    trees: list[Path] = []
    for book, lines in unread.items():
        for line in lines:
            ledger = Path(os.path.normpath(book.parent / line["ledger"]))
            why = f"its book holds an unread replay with no bound, filed on {line['ledger']}"
            place, cycle, alone = _drop_route(tree, ledger)
            if cycle is not None and (campaign := cycle.parents[3]).is_dir():
                campaigns.setdefault(campaign, why)
            elif alone is not None and alone.is_dir():
                if alone not in trees:
                    trees.append(alone)
                    tree.did[f"tree(s) dropped alone, from {place}"] += 1
            else:
                place = "a ledger whose campaign stands no more"
            tree.did[f"unread replay line(s) dropped, on {place}"] += 1
    if campaigns:
        cycles = {
            ledger: _MintedCycle(tree, ledger)
            for ledger in tree.files(*(f"{ws}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}" for ws in _WORKSPACES))
        }
        _wipe_campaigns(tree, cycles, campaigns, {box: tree.lines(box) for box in tree.files(f"{_JOBS}/box.jsonl")})
    _remove_trees(tree, [root for root in trees if root.is_dir()])
    for book, lines in books.items():
        if unread[book]:
            tree.write_lines(book, [line for line in lines if line not in unread[book]])


# ---- r16c link 2: a banked reply counts its sends that closed unread -------------------------------------------------


def _reuse_caches_cleared(tree: StepTree) -> None:
    """A banked reply never counted its sends that closed unread (`LLMResponse.unread_sends`), and its ``None`` cost
    cannot say whether one did or our rate prices it: every entry of both reuse caches goes (the operator's word, D6)."""
    for cache in _REUSE_CACHES:
        for entry in _archived(tree, f"{cache}/*.json"):
            tree.remove(entry)
            tree.did[f"{cache} entr(ies) cleared"] += 1


# ---- r16c link 3: a banked cell row counts its sends that closed unread ---------------------------------------------


def _outer_floor_dropped(tree: StepTree, data: dict[str, Any], where: str) -> bool:
    """An L4 outer row's floor (`_outer_row_billed`'s one step holding both `rate_priced_usd` and
    `unreported_attempts`) drops its `rate_priced_usd`: an old copy of a sum, no rate's price; whether it moved."""
    if _INNER_REPORT not in (data.get("cell_report") or {}):
        return False
    moved = False
    for step in (data.get("step_tokens") or {}).values():
        if "rate_priced_usd" in step and "unreported_attempts" in step:
            del step["rate_priced_usd"]
            tree.did[f"{where} outer row floor(s) dropped"] += 1
            moved = True
    return moved


def _cell_rows_count_their_unread_sends(tree: StepTree) -> None:
    """A stored row never counted the cell's sends that closed unread (`PipelineData.unread_sends`), and no file it
    holds can: its step facts count the backend's re-asks inside a node, never our resend of the cell. So an archive
    row stays unknown (no key), save an L4 outer row: its cell is never admitted whole, so no send of ours could close
    unread, and it writes `0`. A ledger's `sample_scored` row files no count (`LEDGER_PIPELINE_KEYS`). On both homes
    an outer row's floor drops its `rate_priced_usd`. The rows left unknown are counted beside a walk that wrote, so a
    second walk counts nothing."""
    unknown = 0

    def mend(data: dict[str, Any], _ledger: Path | None, tier: str) -> bool:
        nonlocal unknown
        if tier == "ledger":
            return _outer_floor_dropped(tree, data, tier)
        if _INNER_REPORT not in (data.get("cell_report") or {}):
            # A cold row holds no report: its cell row is counted on the archive tier.
            unknown += tier == "archive"
            return False
        if "unread_sends" in data:
            return False
        _outer_floor_dropped(tree, data, tier)
        data["unread_sends"] = 0
        tree.did[f"{tier} outer row(s) written 0"] += 1
        return True

    _mend_pipelines(tree, mend)
    if tree.did and unknown:
        tree.did["archive row(s) left unknown"] += unknown


# ---- r16g link 2: a lift's absence names search parts -------------------------------------------------------------


def _lift_absences_name_search_parts(tree: StepTree) -> None:
    """A bench lift no search part priced files its absence `search_parts_unpriced`, was `unpriced_tokens`: on each
    `bench_scored` line, each cycle's and draft's export and each kept `held-out` answer. Matched by its place (a bench's
    `cost.absent`), never the string alone, which a spend bucket's key spells too; a renamed one stands, so a second
    walk counts nothing, and a log is rewritten only where a line moved."""

    def renamed(_path: Path, bench: dict[str, Any]) -> bool:
        if bench["cost"]["absent"] != "unpriced_tokens":
            return False
        bench["cost"]["absent"] = "search_parts_unpriced"
        return True

    _mend_lines(
        tree, _LEDGER, lambda ledger, line: line["record_type"] == "bench_scored" and renamed(ledger, line["bench"])
    )
    _mend_export_benches(tree, renamed)
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        rows = list(_raw_rows(tree, log))
        held_out = {row["command_id"] for _, _, row in rows if row and row.get("kind") == "held-out"}
        lines, moved = [], False
        for _, line, row in rows:
            answer = row and row["record_type"] == "command_ack" and row["command_id"] in held_out and row["answer"]
            if answer and renamed(log, answer):
                line, moved = json.dumps(row, separators=(",", ":"), ensure_ascii=False), True
                tree.did["held-out answer(s) carried"] += 1
            lines.append(line)
        if moved:
            tree.write(log, "\n".join(lines).encode("utf-8"))


# ---- a62bf0bb → r13g link 2: a seat names its asker on its launch's line ------------------------------------------

# The fork triggers a run cuts while it holds its seat, as every key since spelled them (`domain/fork.py`).
_IN_RUN_CUTS = frozenset({"optimizer_rebase", "scoring_divergence"})


def _seats_name_their_asker(tree: StepTree) -> None:
    """Each `run_wiring` line holding no `seated_by` names the outer work-item its launch's seat measured: its own
    ledger's latest `spawned` line at or before it; else, on an in-run fork, its parent's last; else, on a mint, its
    first `spawned` line (the mint's wiring precedes its spawn line in one act); else none (an operator's cut, no seat).
    """
    held = {ledger: tree.lines(ledger) for ledger in _ledgers(tree, _LEDGER)}
    askers: dict[Path, list[Any]] = {}

    def resolved(ledger: Path) -> list[Any]:
        """The asker of each of *ledger*'s wiring lines, in file order."""
        if (got := askers.get(ledger)) is not None:
            return got
        askers[ledger] = got = []
        lines = held.get(ledger, [])
        first = lines[0] if lines else {}
        minted = first.get("record_type") == "cycle_minted"
        fork = first.get("fork") if minted else None
        spawns = [line["spawned_by"] for line in lines if line.get("record_type") == "spawned"]
        inherited = None
        if isinstance(fork, dict) and fork.get("trigger") in _IN_RUN_CUTS and (parent := first.get("parent")):
            up = Path(os.path.normpath(ledger.parent.parent / parent)) / ledger.parent.name / ledger.name
            inherited = next(reversed(resolved(up)), None)
        latest = None
        for line in lines:
            if line.get("record_type") == "spawned":
                latest = line["spawned_by"]
            elif line.get("record_type") == "run_wiring":
                if "seated_by" in line:
                    got.append(line["seated_by"])
                else:
                    got.append(latest or inherited or (spawns[0] if minted and fork is None and spawns else None))
        return got

    for ledger, lines in held.items():
        wired = iter(resolved(ledger))
        moved = False
        for line in lines:
            if line.get("record_type") != "run_wiring":
                continue
            asker = next(wired)
            if "seated_by" in line:
                continue
            line["seated_by"] = asker
            moved = True
            tree.did["run_wiring line(s) name their seat's asker" if asker else "run_wiring line(s) name no seat"] += 1
        if moved:
            tree.write_lines(ledger, lines)


# ---- 1f6058ed → r13g link 3: a launch's facts are its own lines --------------------------------------------------


def _launches_read_off_their_own_lines(tree: StepTree) -> None:
    """Each workspace's active session pointer goes, with the lock its writer held: the box log holds every launch, and
    the latest is its fold. Each `resolved_run` line holding no `panel_moved` files whether it moved, and where it did,
    the roster it resolved as its own `experiment` (the standing one is the chain's first)."""
    for pointer in tree.files(*(f"{ws}/.workspace/active_session.json" for ws in _WORKSPACES)):
        tree.remove(pointer)
        tree.did["active session pointer(s) removed: the latest launch is the box's"] += 1
    for lock in tree.files(*(f"{ws}/.workspace/.active_session.json.lock" for ws in _WORKSPACES)):
        tree.remove(lock)
        tree.did["active session pointer lock(s) removed"] += 1

    def own(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "resolved_run" or "panel_moved" in line:
            return False
        moved = line.pop("moved_panel", None)
        line["panel_moved"] = moved is not None
        if moved is not None:
            line["experiment"] = moved
            tree.did["resolved_run line(s) moved: their own roster filed"] += 1
        else:
            tree.did[
                "resolved_run line(s) unmoved (a document that moved with equal measured values was filed so)"
            ] += 1
        return True

    _mend_lines(tree, _LEDGER, own)


# ---- 44601f6c → r10f link 2: a round's audit holds every call it made -------------------------------------------


def _calls_name_their_id(tree: StepTree) -> None:
    """Each `llm_call` line drops `candidate_idx`, which nothing read; one naming no `call_id` is dropped, as no
    audit block or arm can name it."""

    def named(_ledger: Path, line: dict[str, Any]) -> bool | None:
        if line["record_type"] != "llm_call":
            return False
        if not line.get("call_id"):
            return None
        return line.pop("candidate_idx", _ABSENT) is not _ABSENT

    _mend_lines(tree, _LEDGER, named)


# ---- 4a400a45 → r10f link 3: an arm files the reply items it was built from ------------------------------------


def _arms_name_their_reply_items(tree: StepTree) -> None:
    """Every filed arm state and proposal reads `built_from` unknown (`null`): filed before arms named their reply
    items. A stored `l2_memory` slice drops the recombinations it held pending, as a spec filed before names no
    reply."""

    def unknown(held: dict[str, Any]) -> bool:
        if "built_from" in held:
            return False
        held["built_from"] = None
        tree.did["arm(s) or proposal(s) filed before: reply items unknown"] += 1
        return True

    def pending(slices: dict[str, Any] | None) -> bool:
        memory = None if slices is None else slices.get("l2_memory")
        if memory is None or (not memory["recombinations"] and memory["for_round"] is None):
            return False
        tree.did["pending L2 recombination(s) filed before dropped"] += len(memory["recombinations"])
        memory["recombinations"], memory["for_round"] = [], None
        return True

    def named(_ledger: Path, line: dict[str, Any]) -> bool:
        match line["record_type"]:
            case "arm":
                return unknown(line["state"])
            case "round_proposed":
                moved = [unknown(p) for p in line["proposals"]]
                return pending((line.get("walked") or {}).get("slices")) | any(moved)
            case "round_closed":
                moved = [unknown(arm) for arm in line["arms"].values()]
                return pending((line.get("optimizer_state") or {}).get("slices")) | any(moved)
            case "run_phase":
                drafts = [unknown(draft) for draft in line["state"].get("drafts", ())]
                return any(drafts)
        return False

    _mend_lines(tree, _LEDGER, named)


# ---- 32e6e594 → evd: a split holds a validation side --------------------------------------------------------------


def _splits_hold_validation(tree: StepTree) -> None:
    """A whole split states `validation`, 0 where the key it leaves cut none: on each `bank_partition` line (its split
    and its `validation_ids`, []) and each kept `resolve-origin` answer (`draft.config.dataset_split`), the two filed
    shapes that hold one whole. Matched by record and command kind; a patch or layer stating some keys is left as
    written. A split already holding it stands, so a second walk counts nothing."""

    def held(path: Path, split: dict[str, Any]) -> bool:
        if "validation" in split:
            return False
        if "tolerance" not in split:
            raise StepRefusedError(path, f"a whole dataset_split states no tolerance: {split}")
        tolerance = split.pop("tolerance")
        split["validation"], split["tolerance"] = 0, tolerance
        return True

    def partition(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "bank_partition" or not held(ledger, line["split"]):
            return False
        line["validation_ids"] = []
        return True

    _mend_lines(tree, _LEDGER, partition)
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        rows = list(_raw_rows(tree, log))
        resolves = {row["command_id"] for _, _, row in rows if row and row.get("kind") == "resolve-origin"}
        lines, moved = [], False
        for at, line, row in rows:
            answer = row and row["record_type"] == "command_ack" and row["command_id"] in resolves and row["answer"]
            if answer:
                try:
                    split = answer["draft"]["config"]["dataset_split"]
                except (KeyError, TypeError) as exc:
                    raise StepRefusedError(log, f"line {at}: a kept resolve-origin answer holds no split") from exc
                if held(log, split):
                    line, moved = json.dumps(row, separators=(",", ":"), ensure_ascii=False), True
                    tree.did["resolve-origin answer(s) carried"] += 1
            lines.append(line)
        if moved:
            tree.write(log, "\n".join(lines).encode("utf-8"))


# ---- 97b955c4 → (b1a): the read that closes the origin states its fold; a pending criterion files no objective ------


def _declares_dials(manifest: Mapping[str, Any]) -> bool:
    """A campaign's manifest lays a scoring mapping holding `dials` in either layer `authored.py::_effective_fold`
    lays: the loop's, or the environment target's."""
    spec = manifest["declaration"]["spec"]
    layers = (spec.get("loop") or {}, (spec.get("environment") or {}).get("target") or {})
    return any(isinstance(scoring := layer.get("scoring"), dict) and "dials" in scoring for layer in layers)


class _ClosersFold:
    """One ledger read in file order: every `arm` line files a `fold`, null but the old closer's (the origin's
    concluded round-0 line filed before the lock, which takes round 0's last close's fold of it), and each
    `sample_scored` line read while its criterion is pending (a dials root from its mint, until `scoring_locked`)
    grades no `objective`."""

    def __init__(self, tree: StepTree, ledger: Path, *, pending: bool) -> None:
        self._tree, self._ledger, self._pending = tree, ledger, pending
        self._closer: int | None = None
        self._fold: dict[str, Any] | None = None
        self._at = 0
        lines = tree.lines(ledger)
        locks = [at for at, line in enumerate(lines) if line["record_type"] == "scoring_locked"]
        if not locks:
            return
        closers = [
            at
            for at, line in enumerate(lines[: locks[0]])
            if line["record_type"] == "arm"
            and line["round"] == 0
            and line["state"]["role"] == "origin"
            and line["state"]["state"] not in ("proposed", "measuring")
        ]
        if not closers:
            return
        self._closer = closers[-1]
        arm = lines[self._closer]["arm"]
        closes = [line for line in lines if line["record_type"] == "round_closed" and line["round"] == 0]
        self._fold = closes[-1]["folds"].get(arm) if closes else None

    def mended(self, line: dict[str, Any]) -> bool:
        at, self._at = self._at, self._at + 1
        match line["record_type"]:
            case "cycle_minted" if self._pending and line["parent"] is not None:
                if ((line.get("start") or {}).get("config_overrides") or {}).get("scoring") is not None:
                    raise StepRefusedError(self._ledger, "a fork cut while its criterion pends re-lays its scoring")
                return False
            case "scoring_locked":
                self._pending = False
                return False
            case "arm" if "fold" not in line:
                line["fold"] = None
                if at == self._closer:
                    line["fold"] = self._fold
                    said = "old closer(s) given round 0's fold" if self._fold else "old closer fold(s) dropped"
                    self._tree.did[said] += 1
                return True
            case "sample_scored" if self._pending and line["result"].get("objective") is not None:
                line["result"]["objective"] = None
                self._tree.did["pending objective(s) nulled"] += 1
                return True
            case _:
                return False

    def forked(self, ledger: Path, /) -> _ClosersFold:
        return _ClosersFold(self._tree, ledger, pending=self._pending)


def _closers_state_their_fold(tree: StepTree) -> None:
    """b1a: the read that closes the origin states its fold, and a pending criterion files no objective."""
    manifests = set(tree.files(*(f"{ws}/campaigns/*/campaign.json" for ws in _WORKSPACES)))

    def start(ledger: Path) -> _ClosersFold:
        campaign, minted = ledger.parents[3] / "campaign.json", next(iter(tree.lines(ledger)), {})
        root = minted.get("record_type") == "cycle_minted" and minted.get("parent") is None
        pending = root and campaign in manifests and _declares_dials(tree.json(campaign))
        return _ClosersFold(tree, ledger, pending=pending)

    _mend_ledgers(tree, _LEDGER, start)
    _connector_terms_are_bindings(tree)


def _connector_terms_are_bindings(tree: StepTree) -> None:
    """Each kept `resolve-origin` answer's pipeline (`draft.pipeline`) serves its connector's `cell_terms` as
    `cell_bindings`: each term a row sourced `connector`, taking no value set and naming no suffix. An answer
    already holding `cell_bindings` stands, so a second walk counts nothing."""
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        rows = list(_raw_rows(tree, log))
        resolves = {row["command_id"] for _, _, row in rows if row and row.get("kind") == "resolve-origin"}
        lines, moved = [], False
        for at, line, row in rows:
            answer = row and row["record_type"] == "command_ack" and row["command_id"] in resolves and row["answer"]
            if answer:
                try:
                    pipeline = answer["draft"]["pipeline"]
                except (KeyError, TypeError) as exc:
                    raise StepRefusedError(log, f"line {at}: a kept resolve-origin answer holds no pipeline") from exc
                if "cell_terms" in pipeline:
                    pipeline["cell_bindings"] = [
                        {
                            "name": term["name"],
                            "source": "connector",
                            "description": term["description"],
                            "direction": term["direction"],
                            "value_set": None,
                            "dial": term.get("dial"),
                            "primary": term.get("primary", False),
                            "suffix": False,
                        }
                        for term in pipeline.pop("cell_terms")
                    ]
                    line, moved = json.dumps(row, separators=(",", ":"), ensure_ascii=False), True
                    tree.did["resolve-origin answer(s) given cell bindings"] += 1
            lines.append(line)
        if moved:
            tree.write(log, "\n".join(lines).encode("utf-8"))


# ---- b8f6f8fa → (b1b): a campaign's evaluator is one map of named parts -------------------------------------------

# Frozen as b1b ships them: `defaults.yaml`'s map and knob, `matchers.py::FUNCTIONS`' revisions and contract rows, and
# `cell_bindings.py::CELL_BINDINGS`' sources (the rank pair left out: its source is the ranking part's). Every
# translation lands on the map, and every id it files hashes these as `domain/evaluator.py::closure_id` does.
_B1B_FITNESS = "clamp(label_match(predicted, ground_truth))"
# The two parts a map need not write (`compiler.py::_with_own_parts`), as every form of the translator's reads them.
_B1B_OWN_PARTS = {"objective": "fitness", "hit": "fitness >= 1"}
# The round's parts (B20), each with its facts as the compiler derives them over the frozen table.
_B1B_ROUND_PARTS: dict[str, tuple[str, dict[str, Any]]] = {
    **{
        f"mean_{x}": (f"average({x})", {"unit": u, "value_set": None, "lo": None, "hi": None})
        for x, u in (("latency", "seconds"), ("cost", "usd"), ("tokens", "tokens"))
    },
    **{
        f"{x}_rate": (f"average({of})", {"unit": "rate", "value_set": None, "lo": 0.0, "hi": 1.0})
        for x, of in (("error", "errored"), ("degraded", "degraded"))
    },
    "mean_retrieval_shortfall": (
        "average(retrieval_shortfall)",
        {"unit": "score", "value_set": None, "lo": None, "hi": None},
    ),
    "recall_at": ("(rank_within(ground_truth_rank, k) for k in [1, 5])", {}),
    "node_recall": ("(in_ranking(node_rankings, n, ground_truth) for n in node_rankings)", {}),
    "cache_hit_rate": ("(field(cache_hit, n) for n in cache_hit)", {}),
}
_B1B_MAP = {"fitness": _B1B_FITNESS} | {name: text for name, (text, _) in _B1B_ROUND_PARTS.items()}
# What `fields_match(predicted, ground_truth)` graded, a share per key of the truth.
_B1B_FIELDS = "(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))"
# The dial table at the key it leaves: a term weighed against the origin's median, and one weighed as it stands.
_B1B_ANCHORED_DIALS = frozenset({"cost", "latency", "rounds", "target_prompt_chars", "tokens", "unworked"})
_B1B_UNIT_DIALS = {"cached": "({k} + {w} * cached)", **{x: f"(1.0 - {{w}} * {x})" for x in ("degraded", "errored")}}
# The categories an error is charged under (`phases.py::ERROR_CATEGORY_INFO`): any other is a hole.
_B1B_CHARGED = frozenset({"CLIENT", "HALTED", "PARAMETER_REFUSED", "PIPELINE", "UNKNOWN"})
_B1B_KNOB = {"fitness": "fitness", "composite": "objective", "hit": "hit"}
# The kinds whose kept answer is a pass's reading, its measurands filed under the cycle's map.
_B1B_READ_PASSES = frozenset({"verify-candidate", "held-out"})
# The bindings' units (B20), `rate` on a binding taking 0 and 1 alone, `score` on any other.
_B1B_BINDING_UNITS = {
    **dict.fromkeys(("latency", "unworked"), "seconds"),
    "cost": "usd",
    **dict.fromkeys(("tokens", "input_tokens", "output_tokens"), "tokens"),
    "ground_truth_rank": "rank",
    **dict.fromkeys(("cached", "degraded", "errored"), "rate"),
}
_B1B_RANKING_ROWS = frozenset({"list_rr", "rr"})
_B1B_RANK_PAIR = ("ground_truth_rank", "n_candidates")
_B1B_CONTRACT_ROWS = frozenset(
    [
        "aime_match",
        "blocksworld_plan_match",
        "em_match",
        "gsm8k_match",
        "label_match",
        "list_rr",
        "math_match",
        "meeting_plan_match",
        "rr",
    ]
)
_B1B_REVISIONS = (
    dict.fromkeys(
        [
            *_B1B_CONTRACT_ROWS,
            *[
                "abs",
                "average",
                "bool",
                "clamp",
                "exp",
                "field",
                "float",
                "int",
                "keep",
                "keys",
                "log",
                "max",
                "median",
                "min",
                "pow",
            ],
        ],
        1,
    )
    | dict.fromkeys(["in_ranking", "rank_within", "round", "same", "sqrt"], 1)
    | dict.fromkeys(["aime_match", "em_match", "gsm8k_match"], 2)
)
_B1B_SOURCES = {
    **dict.fromkeys(
        ("cache_hit", "error", "ground_truth", "input_tokens", "node_rankings", "output_tokens", "predicted"), "cell"
    ),
    **dict.fromkeys(("cost", "latency", "tokens", "unworked"), "channel"),
    **dict.fromkeys(("cached", "degraded", "errored"), "row health"),
    **dict.fromkeys(("_step_turns", "n_tool_calls", "n_turns"), "turn"),
    "retrieval_shortfall": "observation",
    # The `promptpotter` connector's (`inner/spawn.py`), the one shipped connector declaring any.
    **dict.fromkeys(
        (
            "bench_rows",
            "final_lift",
            "floored",
            "held_out_final_lift",
            "held_out_lift",
            "held_out_lift_se",
            "held_out_origin",
            "inner",
            "inner_campaign",
            "peak_lift",
            "round_budget",
            "rounds",
        ),
        "connector",
    ),
    **dict.fromkeys(
        (
            "cell_report",
            "diagnostics",
            "judge_readings",
            "outcome_note",
            "question",
            "reasoning_trace",
            "reply_slot",
            "result_ranking",
            "step_phases",
            "step_timings",
            "step_tokens",
            "target_prompt_chars",
            "terminal_node",
            "total_time",
            "turns",
            "unread_sends",
            "unworked_s",
        ),
        "pipeline",
    ),
}
# A cell's old grade columns (`scoring.py::CellGrade` at the key it leaves); the readings `readings.fitness` takes.
_B1B_COLUMNS = ("fitness", "objective", "field_hits", "unscored")
_B1B_READINGS = ("span", "answer_form", "ground_truth_rank", "n_candidates")
_B1B_BLOCK_KEYS = frozenset({"per_sample", "matcher", "per_cell", "dials"})
_B1B_JUDGE_KEY = "judge_instrument"


class _B1BUntranslatableError(Exception):
    """An old criterion no rule of the step translates: its holder drops whole, named, never laid as the defaults'."""


def _b1b_tree(text: str) -> ast.Expression:
    try:
        return ast.parse(text, mode="eval")
    except SyntaxError as exc:
        raise _B1BUntranslatableError(f"the criterion {text!r} is no expression") from exc


class _B1BFieldsMatch(ast.NodeTransformer):
    def visit_Call(self, node: ast.Call) -> ast.AST:
        said = ast.unparse(node)
        if said == "fields_match(predicted, ground_truth)":
            return ast.parse("average(fields)", mode="eval").body
        if said.startswith("fields_match("):
            raise _B1BUntranslatableError(f"a field-wise criterion {said!r}")
        return self.generic_visit(node)


def _b1b_fitness(text: str) -> dict[str, str]:
    held = ast.unparse(_B1BFieldsMatch().visit(_b1b_tree(text)))
    return {"fitness": f"clamp({held})"} | ({"fields": _B1B_FIELDS} if "average(fields)" in held else {})


class _B1BOneFitness(ast.NodeTransformer):
    def visit_Name(self, node: ast.Name) -> ast.expr:
        return ast.copy_location(ast.Constant(1.0), node) if node.id == "fitness" else node


def _b1b_composite(text: str) -> str:
    """A `per_cell` *text* C as the composite part: C, and a miss charged 0.2 of the step towards C at fitness 1."""
    held, solved = ast.unparse(_b1b_tree(text)), ast.unparse(_B1BOneFitness().visit(_b1b_tree(text)))
    return f"clamp(clamp({held}) + 0.2 * (clamp({solved}) - clamp({held})))"


def _b1b_dials(text: str) -> str:
    """The `per_cell` text the *dials* realize: a factor per dial of a weight above 0, an anchored one against its
    term's median over the origin (`_b1b_anchors` holds what a lock read)."""
    factors = ["fitness"]
    for dial in filter(None, (part.strip() for part in text.split(","))):
        name, _, raw = (piece.strip() for piece in dial.partition("="))
        if name not in _B1B_ANCHORED_DIALS and name not in _B1B_UNIT_DIALS:
            raise _B1BUntranslatableError(f"a dial on {name!r}")
        if not (weight := float(raw)):
            continue
        if name in _B1B_ANCHORED_DIALS:
            factors.append(f"keep({name}, {weight}, median({name}, rows=origin))")
        else:
            factors.append(_B1B_UNIT_DIALS[name].format(k=round(1.0 - weight, 9), w=weight))
    return " * ".join(factors)


def _b1b_anchors(locked: Mapping[str, str]) -> dict[str, dict[str, Any]]:
    """The medians a filed lock read, off the criterion it realized (`scoring_spec.py::_dial_factor` wrote each)."""
    read = re.findall(r"/ max\(([^(),]+), (\w+)\)", locked["per_cell"])
    return {f"median({name}, rows=origin)": {"value": float(anchor), "n": None} for anchor, name in read}


def _b1b_layer(scoring: object) -> dict[str, str]:
    """One old `scoring` value as the parts it lays: a bare string the whole block (so it clears the composite), each
    key the one part it moves, a null key its part's correctness. A key outside the five, or a block holding both a
    `per_sample` and a `matcher`, or both a `per_cell` and `dials`, is untranslatable."""
    if scoring is None:
        return {}
    if isinstance(scoring, str):
        return _b1b_fitness(scoring) | {"objective": "fitness"}
    if not isinstance(scoring, dict) or set(scoring) - _B1B_BLOCK_KEYS:
        raise _B1BUntranslatableError(f"a scoring block {scoring!r}")
    sample, matcher = scoring.get("per_sample"), scoring.get("matcher")
    cell, dials = scoring.get("per_cell"), scoring.get("dials")
    if (sample is not None and matcher is not None) or (cell is not None and dials is not None):
        raise _B1BUntranslatableError(f"a block naming one part twice {scoring!r}")
    laid: dict[str, str] = {}
    if sample is not None or matcher is not None:
        laid = _b1b_fitness(sample or f"{matcher}(predicted, ground_truth)")
    if "per_cell" in scoring or "dials" in scoring:
        text = _b1b_dials(dials) if dials is not None else cell or "fitness"
        laid["objective"] = "fitness" if text == "fitness" else _b1b_composite(text)
    return laid


def _b1b_map(laid: Mapping[str, str]) -> dict[str, str]:
    """*laid* over the frozen defaults' map, whole: a composite that is its fitness is the map's own, unwritten."""
    return {n: text for n, text in {**_B1B_MAP, **laid}.items() if (n, text) != ("objective", "fitness")}


def _b1b_terms(tree: ast.AST) -> tuple[frozenset[str], frozenset[str]]:
    """The names a text reads and the rows it calls, as `compiler.py::_terms` reads them."""
    loops = [(ast.unparse(g.generators[0].target), g.elt) for g in ast.walk(tree) if isinstance(g, ast.GeneratorExp)]
    looped = {id(n) for target, body in loops for n in ast.walk(body) if isinstance(n, ast.Name) and n.id == target}
    callees = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    apart = looped | {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.keyword)}
    read = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and id(n) not in apart]
    return frozenset(n.id for n in read if id(n) not in callees), frozenset(n.id for n in read if id(n) in callees)


class _B1BGrader(NamedTuple):
    """What an id hashes of a line: its map's items, its judges' terms and the instrument its cells filed, and each
    `rows=origin` value it bound so far."""

    items: tuple[tuple[str, str], ...]
    judged: frozenset[str] = frozenset()
    instrument: str | None = None
    bound: tuple[tuple[str, float], ...] = ()


@functools.cache
def _b1b_ids(grader: _B1BGrader) -> tuple[dict[str, str], dict[str, frozenset[str]], str]:
    """Each part's closure id and the bindings its closure reads, and the map's evaluator id, as
    `domain/evaluator.py` hashes them. A binding the frozen table lacks is a judge's term, a turn column's or an
    observation its chain declares: the criterion compiled at the key it leaves, so its table held each."""
    evaluator, bound = _B1B_OWN_PARTS | dict(grader.items), dict(grader.bound)
    trees = {name: ast.parse(text, mode="eval") for name, text in evaluator.items()}
    terms = {name: _b1b_terms(tree) for name, tree in trees.items()}
    ranked = {row for _, calls in terms.values() for row in calls & _B1B_RANKING_ROWS}
    if len(ranked) > 1:
        raise _B1BUntranslatableError(f"two rankings {sorted(ranked)}")
    ranking = next((f"{row}/{_B1B_REVISIONS[row]}" for row in ranked), "backend_rank")

    def source(binding: str) -> str:
        if binding in _B1B_RANK_PAIR:
            return ranking
        said = "judge" if binding in grader.judged else "turn" if binding.endswith("_step_turns") else "observation"
        return _B1B_SOURCES.get(binding, said)

    ids: dict[str, str] = {}
    reads: dict[str, frozenset[str]] = {}
    for name in evaluator:
        held, todo = set[str](), [name]
        while todo:
            if (part := todo.pop()) not in held:
                held.add(part)
                todo += sorted(terms[part][0] & evaluator.keys())
        read = frozenset().union(*(terms[p][0] - evaluator.keys() for p in held))
        calls = frozenset().union(*(terms[p][1] for p in held))
        folds = {ast.unparse(n) for p in held for n in ast.walk(trees[p]) if isinstance(n, ast.Call) and n.keywords}
        said: dict[str, Any] = {
            "texts": {p: ast.unparse(trees[p]) for p in held},
            "revisions": {c: _B1B_REVISIONS[c] for c in calls if c in _B1B_REVISIONS},
            "sources": {b: source(b) for b in read},
            "named": name in _B1B_KNOB.values(),
        }
        judges = dict.fromkeys(read & grader.judged, grader.instrument)
        values = {text: bound.get(text) for text in folds}
        said |= {clause: v for clause, v in (("judges", judges), ("bound", values)) if v}
        ids[name], reads[name] = f"part_{stable_hash(said, length=8)}", read
    whole = {"parts": ids, "graded_parts": _B1B_KNOB}
    return ids, reads, f"evaluator_{stable_hash(whole, length=8)}"


def _b1b_reads_right(text: str) -> bool:
    """B3a on the translator's own fitness form: one contract row on `(predicted, ground_truth)`, clamped."""
    body = ast.parse(text, mode="eval").body
    inner = body.args[0] if isinstance(body, ast.Call) and ast.unparse(body.func) == "clamp" and body.args else None
    return (
        isinstance(inner, ast.Call)
        and isinstance(inner.func, ast.Name)
        and inner.func.id in _B1B_CONTRACT_ROWS
        and not inner.keywords
        and [ast.unparse(a) for a in inner.args] == ["predicted", "ground_truth"]
    )


def _b1b_binary(node: ast.expr) -> bool:
    """Whether a text's value set is {0, 1} by the frozen rows alone (a matcher, `same`, a comparison, `1 - x`, a
    clamp or a choice of such), as the compile's range walk reads it; a binding's own set the basis says."""
    match node:
        case ast.Constant(value=0 | 1) | ast.Compare() | ast.BoolOp() | ast.UnaryOp(op=ast.Not()):
            return True
        case ast.Call(func=ast.Name(id=row), args=args):
            if row == "clamp" and len(args) == 1:
                return _b1b_binary(args[0])
            return row == "same" or (row in _B1B_CONTRACT_ROWS and row not in _B1B_RANKING_ROWS)
        case ast.BinOp(left=ast.Constant(value=1), op=ast.Sub(), right=right):
            return _b1b_binary(right)
        case ast.IfExp(body=body, orelse=orelse):
            return _b1b_binary(body) and _b1b_binary(orelse)
    return False


def _b1b_unit(fitness: str, two: bool) -> str:
    """The unit the frozen table derives for a fitness *text* (`compiler.py`'s unit rule), never the one filed: a
    two-valued part, or an average of two-valued ones, is a ``rate``; any other a ``score``."""
    return "rate" if two or "average(fields)" in fitness else "score"


def _b1b_facts(grader: _B1BGrader, two: bool) -> dict[str, Any]:
    """A filed fold basis's map as `EvaluatorFacts`: its fitness's value set read off the old basis's `two_valued`
    (*two*), the rest off the translator's forms (a clamped fitness, its threshold, a composite, `fields`)."""
    evaluator = _B1B_OWN_PARTS | dict(grader.items)
    ids, reads, evaluator_id = _b1b_ids(grader)
    right = two and _b1b_reads_right(evaluator["fitness"])
    unit_interval = {"rows_fold": None, "lo": 0.0, "hi": 1.0}
    unit = _b1b_unit(evaluator["fitness"], two)
    fitness = {"value_set": [0.0, 1.0] if two else None, "unit": unit, "reads_right": right}
    forms: dict[str, dict[str, Any]] = {
        evaluator["fitness"]: unit_interval | fitness,
        "fitness": unit_interval | fitness,
        "fitness >= 1": unit_interval | {"value_set": [0.0, 1.0], "unit": "rate", "reads_right": right},
        _B1B_FIELDS: unit_interval | {"value_set": [0.0, 1.0], "unit": "rate", "reads_right": False},
        **{text: _b1b_round_facts(text) for text, _ in _B1B_ROUND_PARTS.values()},
    }
    composite = unit_interval | {"value_set": None, "unit": "score", "reads_right": False}
    parts = {
        n: {"id": ids[n], **forms.get(text, composite), "reads": sorted(reads[n])} for n, text in evaluator.items()
    }
    return {"id": evaluator_id, "parts": parts, "graded_parts": dict(_B1B_KNOB)}


def _b1b_round_facts(text: str) -> dict[str, Any]:
    """A round part's facts: a rows-scope one folds its one binding by its series row; a map-valued one is a share."""
    name = next(n for n, (t, _) in _B1B_ROUND_PARTS.items() if t == text)
    facts = _B1B_ROUND_PARTS[name][1]
    if not facts:
        return {"rows_fold": None, "value_set": [0.0, 1.0], "lo": 0.0, "hi": 1.0, "unit": "rate", "reads_right": False}
    call = ast.parse(text, mode="eval").body
    assert isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and isinstance(call.args[0], ast.Name)
    return {"rows_fold": {"row": call.func.id, "of": call.args[0].id}, **facts, "reads_right": False}


def _b1b_level(value: float, n: int | None, unit: str) -> dict[str, Any]:
    return {"value": value, "ci_lo": None, "ci_hi": None, "n": n, "se": None, "unit": unit, "form": "level"}


_B1B_NODE_RATES = {
    "_source_recall": "node_recall",
    "_candidate_recall": "node_recall",
    "_cache_hit_rate": "cache_hit_rate",
}
_B1B_UNPREFIXED = frozenset({"source_recall", "candidate_recall", "cache_hit_rate"})


def _b1b_fold(old: dict[str, Any], grader: _B1BGrader, two: bool | None, did: Counter[str]) -> dict[str, Any]:
    """A filed fold as levels (B20, § The step item 4): every band but `fitness`'s null, a mean that skipped an
    uncharged errored cell (`walked > total`) dropped, never relabelled; its fitness's unit the one the frozen table
    derives where its line's basis said whether it is two-valued (*two*), else the one filed, counted."""
    total, walked = old["total"], old["walked"]
    unit = old["fitness_unit"] if two is None else _b1b_unit(dict(grader.items)["fitness"], two)
    if two is None:
        did["fold unit(s) kept as filed: no basis on its line"] += 1
    levels: dict[str, Any] = {}
    if old["fitness"] is not None:
        band = old["fitness_band"] or _b1b_level(old["fitness"], None, unit)
        levels["fitness"] = {**band, "value": old["fitness"], "unit": unit}
    composite = _B1B_KNOB["composite"]
    if old["composite_fitness"] is not None:
        held = unit if dict(grader.items).get(composite, "fitness") == "fitness" else "score"
        levels[composite] = _b1b_level(old["composite_fitness"], None, held)
    evaluators: dict[str, float] = dict(old["evaluators"])
    for name in ("error_rate", "degraded_rate"):
        if (value := evaluators.pop(name, None)) is not None:
            levels[name] = _b1b_level(value, walked, "rate")
    if (value := evaluators.pop("mean_retrieval_shortfall", None)) is not None:
        levels["mean_retrieval_shortfall"] = _b1b_level(value, None, "score")
    if evaluators.pop("fitness", None) is not None:
        did["fold fitness mean(s) dropped (it is levels.fitness)"] += 1
    # A channel the composite reads was filed once, as both its mean and the term's: it is both levels.
    terms = {term: value for term in old["fitness_terms"] if (value := evaluators.get(term)) is not None}
    for term in terms.keys() - {"latency", "cost", "tokens"}:
        evaluators.pop(term)
    for term, value in terms.items():
        if walked == total:
            levels[term] = _b1b_level(value, None, _B1B_BINDING_UNITS.get(term, "score"))
        else:
            did["fold term mean(s) dropped (they skipped uncharged errored cells)"] += 1
    for channel, part in (("latency", "mean_latency"), ("cost", "mean_cost"), ("tokens", "mean_tokens")):
        if (value := evaluators.pop(channel, None)) is None:
            continue
        if walked == total:
            levels[part] = _b1b_level(value, None, _B1B_BINDING_UNITS[channel])
        else:
            did["fold channel mean(s) dropped (they skipped uncharged errored cells)"] += 1
    for key, value in list(evaluators.items()):
        suffix = next((s for s in _B1B_NODE_RATES if key.endswith(s)), None)
        if key in _B1B_UNPREFIXED:
            did["fold per-node value(s) dropped (filed without its node)"] += 1
        elif suffix is not None:
            levels.setdefault(_B1B_NODE_RATES[suffix], {})[key.removesuffix(suffix)] = _b1b_level(value, None, "rate")
        else:
            raise _B1BUntranslatableError(f"a fold reading {key!r}, no row of the fold's table")
    if old["field_accuracy"]:
        levels["fields"] = {k: _b1b_level(v, None, "rate") for k, v in old["field_accuracy"].items()}
    if old["recall_at"]:
        levels["recall_at"] = {str(k): _b1b_level(v, None, "rate") for k, v in old["recall_at"].items()}
    else:
        did["fold empty recall_at(s) dropped"] += 1
    did["fold term list(s) dropped (the map derives them)"] += 1
    reads = _b1b_ids(grader)[1][composite]
    return {
        "levels": levels,
        "graded_parts": dict(_B1B_KNOB),
        "criterion_reads": sorted(name for name in reads if name in levels),
        "total": total,
        "walked": walked,
        "cached": old["cached"],
        "deprecated": old["deprecated"],
        "degraded": old["degraded"],
        "tokens": old["tokens"],
    }


def _b1b_folded(fold: object, grader: _B1BGrader, two: bool | None, did: Counter[str]) -> dict[str, Any] | None:
    """*fold* translated where it is filed in the old shape; ``None`` where it is not."""
    if not isinstance(fold, dict) or "composite_fitness" not in fold:
        return None
    return _b1b_fold(fold, grader, two, did)


def _b1b_graded(result: dict[str, Any], evaluator: Mapping[str, str]) -> bool:
    """A cell's old grade columns as `parts`, `unscored` and `readings` (B11, B12). An error of a charged category
    reads each role part's bottom where its old column was filed; any other is a hole and holds no part, whatever 0
    its columns were filed at."""
    if not any(key in result for key in (*_B1B_COLUMNS, *_B1B_READINGS)):
        return False
    old = {key: result.pop(key) for key in (*_B1B_COLUMNS, *_B1B_READINGS) if key in result}
    fitness, objective = old.get("fitness"), old.get("objective")
    if result.get("error") is not None:
        charged = result.get("error_category") in _B1B_CHARGED
        fitness, objective = (0.0 if charged and value is not None else None for value in (fitness, objective))
    parts: dict[str, Any] = {} if fitness is None else {"fitness": fitness, "hit": 1.0 if fitness >= 1 else 0.0}
    if objective is not None:
        parts["objective"] = objective
    if fields := old.get("field_hits"):
        parts["fields"] = {key: float(hit) for key, hit in fields.items()}
    result["parts"] = parts
    if (reason := old.get("unscored")) is not None:
        result["unscored"] = dict.fromkeys(
            [*_B1B_KNOB.values(), *(["fields"] if "fields" in evaluator else [])], reason
        )
    if readings := {key: old[key] for key in _B1B_READINGS if old.get(key) is not None}:
        result["readings"] = {"fitness": readings}
    return True


def _b1b_measurand_parts(measurand: dict[str, Any], ids: Mapping[str, str]) -> dict[str, str]:
    """The parts a filed measurand reads, by name: a grade one its role's part; a channel or an expression `fitness`'s
    where it names it, and every part where it names a part's reading (`ground_truth_rank`)."""
    if measurand["kind"] == "grade":
        return {(part := _B1B_KNOB[measurand["key"]]): ids[part]}
    names = {node.id for node in ast.walk(ast.parse(measurand["key"], mode="eval")) if isinstance(node, ast.Name)}
    return {
        name: held
        for name, held in ids.items()
        if "ground_truth_rank" in names or ("fitness" in names and name == _B1B_KNOB["fitness"])
    }


def _b1b_reid(value: object, grader: _B1BGrader, noted: dict[str, str]) -> int:
    """Every filed `scorer_id` under *grader*: a measurand's narrowed to the closure ids of the parts it reads, an
    origin bench pairing's to its `fitness` part's, a pass's and a bench's (each covers a sheet), a ruler scope's
    `scorer` and a cold ruler's `flat:<scorer>` to its composite part's closure id (the one number a ruler reads),
    each old id *noted* beside that part id; and a grade measurand of the old `objective` column keyed by its role,
    `composite`."""
    ids, _, evaluator_id = _b1b_ids(grader)
    composite = ids[_B1B_KNOB["composite"]]
    moved = 0
    if isinstance(value, dict):
        if "scorer_id" in value:
            noted[value.pop("scorer_id")] = composite
            moved += 1
            if value.get("kind") == "grade" and value.get("key") == "objective":
                value["key"] = "composite"
            if "kind" in value and "key" in value:
                value["parts"] = _b1b_measurand_parts(value, ids)
            elif value.get("record_type") == "origin_bench_paired":
                value["part"] = _B1B_KNOB["fitness"]
                value["part_id"] = ids[_B1B_KNOB["fitness"]]
            else:
                value["evaluator_id"] = evaluator_id
        if isinstance(scope := value.get("scope"), dict) and "scorer" in scope:
            noted[scope.pop("scorer")] = composite
            scope["part"] = composite
            moved += 1
            if str(value.get("id", "")).startswith("flat:"):
                value["id"] = f"flat:{composite}"
        held: Iterable[Any] = value.values()
    elif isinstance(value, list):
        held = value
    else:
        return 0
    return moved + sum(_b1b_reid(one, grader, noted) for one in held)


def _b1b_rulers(tree: StepTree, noted: Mapping[str, Mapping[str, str]]) -> None:
    """Each line of a tenant's ruler on its own campaign's id, else on the one any ledger noted for its old one. A
    line of a scorer no ledger files keeps its place (a version is a count of lines) and gives up its rows."""
    every = {old: new for held in noted.values() for old, new in held.items()}
    for ruler in tree.files(*(f"{ws}/ruler.jsonl" for ws in _WORKSPACES)):
        lines, moved = tree.lines(ruler), False
        for line in lines:
            if (old := line["scope"].pop("scorer", None)) is None:
                continue
            moved = True
            new = noted.get(line["campaign"], {}).get(old) or every.get(old)
            line["scope"]["part"] = new or old
            if new is None:
                line["rows"] = []
            tree.did[f"ruler line(s) {'carried' if new else 'emptied: no ledger files their scorer ' + old}"] += 1
        if moved:
            tree.write_lines(ruler, lines)


def _b1b_declared(manifest: dict[str, Any]) -> tuple[dict[str, str], frozenset[str], bool]:
    """A campaign manifest's two declared layers (the environment target's, then the loop's) translated in place, the
    parts they lay and the terms its judges grade."""
    spec = manifest["declaration"]["spec"]
    laid: dict[str, str] = {}
    judged = frozenset[str]()
    moved = False
    for layer in ((spec.get("environment") or {}).get("target"), spec.get("loop")):
        if not isinstance(layer, dict):
            continue
        judged = judged.union(layer.get("judges") or {})
        if "scoring" in layer:
            layer["evaluator"] = _b1b_layer(layer.pop("scoring"))
            moved = True
        laid |= layer.get("evaluator") or {}
    return laid, judged, moved


class _B1BLine:
    """One ledger's lines, read in order, under the parts its line's layers lay over the frozen defaults' map: a
    mint's overrides lay theirs, and every id it files is that map's, over each value its line bound so far."""

    def __init__(self, laid: dict[str, str], judged: frozenset[str], tree: StepTree, noted: dict[str, str]) -> None:
        self.laid, self.judged, self.tree, self.did, self.noted = laid, judged, tree, tree.did, noted
        self.instrument: str | None = None
        self.bound: dict[str, float] = {}
        # Whether its basis filed the fitness two-valued: the unit its folds are filed in.
        self.two: bool | None = None
        # A fork's own lock, realized: its anchors are its own reference read's, which `rows=origin` names no more.
        self.realized: dict[str, str] | None = None

    @property
    def grader(self) -> _B1BGrader:
        items = tuple(_b1b_map(self.laid).items())
        return _B1BGrader(items, self.judged, self.instrument, tuple(self.bound.items()))

    def mended(self, line: dict[str, Any]) -> bool | None:
        moved = False
        match line["record_type"]:
            case "cycle_minted":
                overrides = (line.get("start") or {}).get("config_overrides")
                if isinstance(overrides, dict) and "scoring" in overrides:
                    overrides["evaluator"] = _b1b_layer(overrides.pop("scoring")) | (self.realized or {})
                    moved = True
                if isinstance(overrides, dict):
                    self.laid = self.laid | (overrides.get("evaluator") or {})
            case "bank_partition":
                held = [keys[_B1B_JUDGE_KEY] for keys in line["cell_identity"].values() if _B1B_JUDGE_KEY in keys]
                self.instrument = held[0] if held else None
            case "scoring_locked":
                if self.realized is not None:
                    return None
                values = _b1b_anchors(line.pop("locked"))
                del line["declared"]
                line |= {"record_type": "evaluator_bound", "values": values}
                self.bound = {text: value["value"] for text, value in values.items()}
                return True
            case "sample_scored":
                moved = _b1b_graded(line["result"], self.laid)
            case "fold_basis" if "scorer_id" in line["basis"]:
                old = line["basis"]
                fitness = dict(self.grader.items)["fitness"]
                self.two = "fitness" in old["two_valued"] or _b1b_binary(_b1b_tree(fitness).body)
                facts = _b1b_facts(self.grader, self.two)
                self.noted[old["scorer_id"]] = facts["parts"][_B1B_KNOB["composite"]]["id"]
                line["basis"] = {"evaluator": facts, "chain": old["chain"]}
                return True
            case "round_closed":
                start = line.get("start") or {}
                right = _b1b_reads_right(dict(self.grader.items)["fitness"])
                if start.get("constant_floor") is not None and not right:
                    start["constant_floor"] = None
                    moved = True
                for arm, fold in (line.get("folds") or {}).items():
                    if (levels := _b1b_folded(fold, self.grader, self.two, self.did)) is not None:
                        line["folds"][arm] = levels
                        moved = True
            case "arm":
                if (levels := _b1b_folded(line.get("fold"), self.grader, self.two, self.did)) is not None:
                    line["fold"] = levels
                    moved = True
            case "cycle_final" if "fitness_unit" in line["final"]:
                line["final"]["result_unit"] = line["final"].pop("fitness_unit")
                moved = True
            case "resolved_run":
                moved = self._laid_stamps(line)
            case "run_wiring" if isinstance(line.get("default_laid"), dict):
                moved = self._default_laid(line["default_laid"])
        return _b1b_reid(line, self.grader, self.noted) > 0 or moved

    def _laid_stamps(self, line: dict[str, Any]) -> bool:
        moved = False
        stamps = line["read"]["laid"]["stamps"]
        if (who := stamps.pop("scoring", None)) is not None:
            for name in _B1B_MAP.keys() | self.laid.keys():
                stamps[f"evaluator.{name}"] = who if name in self.laid else "default"
            stamps["evaluator"] = who
            stamps |= {"graded_parts": "default", **{f"graded_parts.{role}": "default" for role in _B1B_KNOB}}
            moved = True
        return _b1b_inner(((line.get("experiment") or {}).get("inner_panel") or {}).get("inner_campaign")) or moved

    def _default_laid(self, laid: dict[str, Any]) -> bool:
        if any(key.startswith("graded_parts.") for key in laid):
            return False
        for key in [key for key in laid if key == "scoring" or key.startswith("scoring.")]:
            del laid[key]
        laid |= {f"evaluator.{name}": text for name, text in _B1B_MAP.items() if name not in self.laid}
        laid |= {f"graded_parts.{role}": part for role, part in _B1B_KNOB.items()}
        return True

    def forked(self, ledger: Path, /) -> _B1BLine:
        fork = _B1BLine(dict(self.laid), self.judged, self.tree, self.noted)
        fork.instrument, fork.bound, fork.two = self.instrument, dict(self.bound), self.two
        for line in self.tree.lines(ledger):
            if line["record_type"] == "scoring_locked":
                fork.realized = _b1b_layer(line["locked"])
        return fork


def _b1b_refusal(tree: StepTree, campaign: Path) -> str | None:
    """Why *campaign* cannot translate: a declared or laid criterion no rule translates; else ``None``."""
    try:
        laid, _, _ = _b1b_declared(copy.deepcopy(tree.json(campaign / "campaign.json")))
        maps = [laid]
        for ledger in tree.files(f"{campaign.relative_to(tree.home).as_posix()}/cycles/*/{_RUNTIME}/{_LEDGER}"):
            for line in tree.lines(ledger):
                overrides = (line.get("start") or {}).get("config_overrides") or {}
                if line["record_type"] == "cycle_minted" and overrides.get("scoring") is not None:
                    maps.append(laid | _b1b_layer(overrides["scoring"]))
        for held in maps:
            _b1b_ids(_B1BGrader(tuple(_b1b_map(held).items())))
    except _B1BUntranslatableError as exc:
        return str(exc)
    return None


def _b1b_seats(tree: StepTree, ledgers: Iterable[Path]) -> None:
    """Each banked L4 seat the translated *ledgers* drew (a bank row whose pin names an instrument): its key reads what
    the step moved, so it is bought again. Named with its instrument and its inner campaign's billed cost,
    the sum its cells filed, unknown where a cell filed none or the campaign is gone."""
    for ledger in ledgers:
        cycle = ledger.parents[1]
        workspace = cycle.parents[3]
        drawn = {line["dataset_hash"] for line in tree.lines(ledger) if line["record_type"] == "bank_partition"}
        for bank in (
            ()
            if not drawn
            else tree.files(*(f"{workspace.relative_to(tree.home).as_posix()}/banks/{h}.json" for h in drawn))
        ):
            if not isinstance(items := tree.json(bank).get("items"), list):
                tree.did["bank(s) of another shape, a cache the landing refolds: its seats uncounted"] += 1
                continue
            for row in items:
                if "instrument" not in (pin := row.get("source_pin") or {}):
                    continue
                inner = f"{cycle.parents[1].name}~{cycle.name}"
                named = str(pin.get("inner_dataset", "")).replace("/", ".")
                spent: list[Any] = [
                    line["result"].get("cost_usd")
                    for held in tree.files(f".inner/{inner}/*/campaigns/{named}__*/cycles/*/{_RUNTIME}/{_LEDGER}")
                    for line in tree.lines(held)
                    if line["record_type"] == "sample_scored"
                ]
                cost = "cost unknown" if not spent or None in spent else f"${sum(spent):.6f} billed"
                tree.did[f"L4 seat(s) bought again: {pin.get('instrument')} ({pin.get('inner_dataset')}), {cost}"] += 1


def _b1b_tops_short(fitness: str) -> bool:
    """Whether a translated *fitness* (`clamp(X)`) tops below 1 where the step hashes its hit as `fitness >= 1`: X a
    product with a factor below 1 (`0.5 * fields_match(...)`), which the compile reads at another threshold."""
    body = _b1b_tree(fitness).body
    inner = body.args[0] if isinstance(body, ast.Call) and ast.unparse(body.func) == "clamp" and body.args else body
    factors = (inner.left, inner.right) if isinstance(inner, ast.BinOp) and isinstance(inner.op, ast.Mult) else ()
    return any(isinstance(f, ast.Constant) and isinstance(f.value, float | int) and 0 < f.value < 1 for f in factors)


def _b1b_joined(cycles: Mapping[Path, _MintedCycle], campaigns: dict[Path, str]) -> dict[Path, str]:
    """*campaigns* and every one a fork edge joins to them, either way: a cut stands on its parent's lines."""
    joined = dict(campaigns)
    edges = [
        (cycle.dir.parents[1], cycles[parent].dir.parents[1])
        for cycle in cycles.values()
        if (parent := cycle.parent) is not None and parent in cycles
    ]
    while grown := {
        one: f"cut with {other.name}, which no rule translates"
        for pair in edges
        for one, other in (pair, pair[::-1])
        if other in joined and one not in joined
    }:
        joined |= grown
    return joined


def _b1b_inner(inner: object) -> bool:
    """A panel's `inner_campaign`: laid over the defaults' map, which its seat is cleared back to."""
    if not isinstance(inner, dict) or "scoring" not in inner:
        return False
    inner["evaluator"] = _b1b_layer(inner.pop("scoring"))
    return True


def _b1b_whole(config: dict[str, Any]) -> bool:
    """A whole laid config (a mint's, a draft's) on the frozen map, gaining the knob."""
    if "scoring" not in config:
        return False
    config["evaluator"] = _b1b_map(_b1b_layer(config.pop("scoring")))
    config["graded_parts"] = dict(_B1B_KNOB)
    return True


def _b1b_commands(tree: StepTree, ended: Mapping[Path, _B1BLine]) -> None:
    """Each kept command's payload and answer: a mint's `campaign_config` and a resolve's draft config whole, a
    start's `config_overrides` and a draft edit's config as the layers they are, and a pass's kept reading (a
    verify's, a held-out's) re-id'd under the last grader of the cycle its command was filed on (`subject`: the
    live holder for a held-out, the leaf for a descend). An ask no rule translates, and a pass whose cycle the step
    holds no line of (deleted earlier, or wiped here), goes with its acks, as the campaign or the draft it names does."""
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        rows = list(_raw_rows(tree, log))
        sent = {row["command_id"]: row for _, _, row in rows if row and row["record_type"] == "command"}
        kinds = {key: row.get("kind") for key, row in sent.items()}
        lines: list[tuple[str | None, str]] = []
        lost: dict[str | None, str] = {}
        for _, line, row in rows:
            asked = row.get("command_id") if row else None
            command = sent.get(asked) if asked is not None else None
            if row and row["record_type"] == "command_ack" and command and command.get("kind") in _B1B_READ_PASSES:
                at = _b1b_subject_cycle(log, str(command.get("subject", "")))
                if (held := ended.get(at) if at is not None else None) is None:
                    lost[asked] = f"a {command['kind']} pass on a cycle the step holds no line of"
                elif _b1b_reid(row.get("answer"), held.grader, held.noted):
                    line = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
                    tree.did["kept pass reading(s) re-id'd"] += 1
                lines.append((asked, line))
                continue
            try:
                if row and _b1b_command(row, kinds.get(asked)):
                    line = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
                    tree.did["command line(s) given an evaluator"] += 1
            except _B1BUntranslatableError as exc:
                lost[asked] = str(exc)
            lines.append((asked, line))
        for why in lost.values():
            tree.did[f"command(s) dropped with their acks: {why}"] += 1
        if (kept := [line for asked, line in lines if asked not in lost]) != [line for _, line, _ in rows]:
            tree.write(log, "\n".join(kept).encode("utf-8"))


def _b1b_subject_cycle(log: Path, subject: str) -> Path | None:
    """The cycle directory a command filed on `cycle:<campaign>/<cycle>` names, in the workspace of its *log*."""
    kind, _, rest = subject.split(";")[0].partition(":")
    ids = rest.split("/")
    if kind != "cycle" or len(ids) < 2:
        return None
    return log.parents[1] / "campaigns" / ids[0] / "cycles" / ids[1]


def _b1b_command(row: dict[str, Any], kind: str | None) -> bool:
    moved = False
    payload = row.get("payload") if row["record_type"] == "command" else None
    if isinstance(payload, dict):
        if isinstance(config := payload.get("campaign_config"), dict):
            moved |= _b1b_whole(config)
        overrides = (payload.get("start") or {}).get("config_overrides")
        if isinstance(overrides, dict) and "scoring" in overrides:
            overrides["evaluator"] = _b1b_layer(overrides.pop("scoring"))
            moved = True
        edit = (payload.get("patch") or {}).get("config") if kind == "edit-draft-campaign" else None
        if isinstance(edit, dict) and "scoring" in edit:
            edit["evaluator"] = _b1b_layer(edit.pop("scoring"))
            moved = True
    answer = row.get("answer") if row["record_type"] == "command_ack" and kind == "resolve-origin" else None
    if isinstance(answer, dict) and isinstance(draft := answer.get("draft"), dict):
        moved |= _b1b_draft(draft)
    return moved


def _b1b_draft(draft: dict[str, Any]) -> bool:
    """A draft, filed or kept in a resolve's answer: its config whole, and the matcher picker's and the dials' state
    (`scoring_matchers`, `criterion`) goes, since what launched was the config's `scoring`, translated here."""
    moved = isinstance(config := draft.get("config"), dict) and _b1b_whole(config)
    for gone in ("criterion", "scoring_matchers"):
        if gone in draft:
            del draft[gone]
            moved = True
    return moved


def _b1b_authored(tree: StepTree) -> None:
    """An account's `dataset.yaml` and `family.yaml` (its own authored input, kept across releases) translate their
    `campaign:` block as a layer; one the step cannot translate refuses the landing, for the operator to edit."""
    for path in tree.files("projects/*/datasets/**/dataset.yaml", "projects/*/datasets/**/family.yaml"):
        doc = parse_yaml(tree.read(path).decode("utf-8"))
        campaign = doc.get("campaign") if isinstance(doc, dict) else None
        panel = doc.get("panel") if isinstance(doc, dict) else None
        try:
            moved = _b1b_inner(panel.get("inner_campaign") if isinstance(panel, dict) else None)
            if isinstance(campaign, dict) and "scoring" in campaign:
                campaign["evaluator"] = _b1b_layer(campaign.pop("scoring"))
            elif not moved:
                continue
        except _B1BUntranslatableError as exc:
            raise StepRefusedError(path, f"scoring: {exc}; edit it to an `evaluator` map and land again") from exc
        tree.write(path, yaml_text(doc).encode("utf-8"))
        tree.did["authored dataset file(s) given an evaluator"] += 1


def _b1b_archive(tree: StepTree) -> None:
    """Each archive cell row's `grading` on the frozen map and knob. A row IS the answer somebody paid for, and its
    `grading` the stamp it is opened by: a stamp no rule translates is the defaults', counted, and the row stands."""
    for path in _archived(tree, _CELL_FILES):
        rows, moved = tree.lines(path), False
        for row in rows:
            grading = row.get("grading")
            if isinstance(grading, dict) and "scoring" in grading:
                moved = True
                try:
                    evaluator = _b1b_map(_b1b_layer(grading["scoring"]))
                except _B1BUntranslatableError as exc:
                    evaluator = dict(_B1B_MAP)
                    tree.did[f"archive row(s) kept, opened under the defaults' map: {exc}"] += 1
                judges = grading.get("judges") or {}
                row["grading"] = {
                    "evaluator": evaluator,
                    "graded_parts": dict(_B1B_KNOB),
                    "judges": judges,
                    "bound": {},
                }
                tree.did["archive row(s) given an evaluator"] += 1
        if moved:
            tree.write_lines(path, rows)


def _b1b_derived(tree: StepTree, lines: Mapping[Path, _B1BLine], declared: Mapping[Path, _B1BLine]) -> None:
    """A cycle's and a draft's `export.json` and a cycle's `index.json` (the fold written out): every id their
    ledger's map files (a cycle holding no ledger, its campaign's declared map's), and the index's composite text."""
    for export in tree.files(
        *(f"{ws}/campaigns/*/cycles/*/export.json" for ws in _WORKSPACES),
        *(f"{ws}/drafts/*/export.json" for ws in _WORKSPACES),
    ):
        held = lines.get(export.parent) or declared.get(export.parents[2])
        if held is not None and _b1b_reid(doc := tree.json(export), held.grader, held.noted):
            tree.write_json(export, doc)
            tree.did["export(s) carried"] += 1
    for index in tree.files(*(f"{ws}/campaigns/*/cycles/*/index.json" for ws in _WORKSPACES)):
        doc = tree.json(index)
        if "scorer_cell_formula" in doc:
            formula = doc.pop("scorer_cell_formula")
            doc["composite_formula"] = formula if formula in (None, "fitness") else _b1b_composite(formula)
            tree.write_json(index, doc)
            tree.did["index(es) carried"] += 1


def _evaluator_is_one_map(tree: StepTree) -> None:
    """b1b: a campaign's evaluator is one map of named parts. A campaign no rule translates is wiped whole, named, with
    each one a fork joins to it; the rest carry key by key (`_b1b_layer`), every grade as parts, every id the
    translated map's."""
    campaigns = {
        manifest.parent: why
        for manifest in tree.files(*(f"{ws}/campaigns/*/campaign.json" for ws in _WORKSPACES))
        if (why := _b1b_refusal(tree, manifest.parent)) is not None
    }
    if campaigns:
        cycles = {
            ledger: _MintedCycle(tree, ledger)
            for ledger in tree.files(*(f"{ws}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}" for ws in _WORKSPACES))
        }
        boxes = {box: tree.lines(box) for box in tree.files(f"{_JOBS}/box.jsonl")}
        _wipe_campaigns(tree, cycles, _b1b_joined(cycles, campaigns), boxes)
    declared: dict[Path, _B1BLine] = {}
    noted: dict[str, dict[str, str]] = {}
    for manifest in tree.files(*(f"{ws}/campaigns/*/campaign.json" for ws in _WORKSPACES)):
        doc = tree.json(manifest)
        laid, judged, moved = _b1b_declared(doc)
        declared[manifest.parent] = _B1BLine(laid, judged, tree, noted.setdefault(manifest.parent.name, {}))
        if moved:
            tree.write_json(manifest, doc)
            tree.did["campaign manifest(s) given an evaluator"] += 1
    ended: dict[Path, _B1BLine] = {}

    def start(ledger: Path) -> _B1BNoted:
        held = declared.get(ledger.parents[3])
        laid, judged = ({}, frozenset[str]()) if held is None else (dict(held.laid), held.judged)
        mend = _B1BLine(laid, judged, tree, noted.setdefault(ledger.parents[3].name, {}))
        return _B1BNoted(mend, ledger, ended)

    _mend_ledgers(tree, _LEDGER, start)
    _b1b_seats(tree, (cycle / _RUNTIME / _LEDGER for cycle in ended if cycle.parts[-6] == "projects"))
    held = [*declared.items(), *((cycle.parents[1], line) for cycle, line in ended.items())]
    for name in sorted({c.name for c, line in held if _b1b_tops_short(dict(line.grader.items)["fitness"])}):
        tree.did[f"campaign(s) whose fitness tops below 1, so its filed hit id is no live one: {name}"] += 1
    _b1b_derived(tree, ended, declared)
    _b1b_rulers(tree, noted)
    _b1b_commands(tree, ended)
    _b1b_authored(tree)
    _b1b_archive(tree)
    for path in _drafts(tree):
        draft = tree.json(path)
        try:
            moved = _b1b_draft(draft)
        except _B1BUntranslatableError as exc:
            tree.did[f"draft(s) dropped whole: {path.parent.name}: {exc}"] += 1
            _remove_trees(tree, [path.parent])
            continue
        if moved:
            tree.write_json(path, draft)
            tree.did["draft(s) carried"] += 1


class _B1BNoted:
    """A ledger's mend, kept by its cycle's directory: a derived file reads the grader its last line stood under."""

    def __init__(self, mend: _B1BLine, ledger: Path, ended: dict[Path, _B1BLine]) -> None:
        self._mend, self._ended = mend, ended
        ended[ledger.parent.parent] = mend

    def mended(self, line: dict[str, Any]) -> bool | None:
        return self._mend.mended(line)

    def forked(self, ledger: Path, /) -> _B1BNoted:
        return _B1BNoted(self._mend.forked(ledger), ledger, self._ended)


# ---- r19e: a paused round is keyed by what was decided; an export names what its round ran ---------------------------


class _RanUnder:
    """One chain read in order, as its fold reads it (`cycle_state.py::StandingRounds.treatments`): each round held
    under the treatment its launch ran when it first closed, an entry forgetting its round and those past it; a final
    notes the map by its cycle. A bank drops the digest of the round it was composed from (`consumed`)."""

    def __init__(self, noted: dict[Path, dict[int, Any]], ledger: Path) -> None:
        self._noted, self._cycle = noted, ledger.parents[1]
        self._ran: Any = None
        self._held: dict[int, Any] = {}

    def forked(self, ledger: Path, /) -> _RanUnder:
        fork = copy.copy(self)
        fork._cycle, fork._held = ledger.parents[1], dict(self._held)
        return fork

    def mended(self, line: dict[str, Any]) -> bool:
        match line["record_type"]:
            case "run_wiring":
                self._ran = line["treatment"]
            case "cycle_minted" | "round_entered" as kind:
                entered = line.get("cut_round" if kind == "cycle_minted" else "round")
                if entered is not None:
                    self._held = {n: t for n, t in self._held.items() if n < entered}
            case "round_closed" if self._ran is not None:
                self._held.setdefault(line["round"], self._ran)
            case "cycle_final":
                self._noted[self._cycle] = dict(self._held)
            case "round_proposed" if "consumed" in line:
                del line["consumed"]
                return True
        return False


def _rounds_name_what_they_ran(tree: StepTree) -> None:
    """r19e: a bank files no digest of the round before it, and a cycle's export names the treatment the round it
    measured closed under, where its ledger noted one at its final (a draft's, or one whose ledger is gone, stands)."""
    noted: dict[Path, dict[int, Any]] = {}
    _mend_ledgers(tree, _LEDGER, functools.partial(_RanUnder, noted))
    for export in tree.files(*(f"{ws}/campaigns/*/cycles/*/export.json" for ws in _WORKSPACES)):
        ran = noted.get(export.parent, {}).get((doc := tree.json(export))["measurement"]["round"])
        if ran is not None and doc["treatment"] != ran:
            tree.write_json(export, doc | {"treatment": ran})
            tree.did["export(s) given the treatment their round ran"] += 1


# ---- c057f951 → (b2): a judge is a part that sends; an answer is filed once -----------------------------------------


def _call_beat_names_no_cycle(_ledger: Path, line: dict[str, Any]) -> bool:
    """A call beat files no `inner`: no writer ever set one."""
    return line["record_type"] == "llm_call_progress" and line.pop("inner", _ABSENT) is not _ABSENT


def _judge_is_a_part(tree: StepTree) -> None:
    """b2: a call beat files no `inner`, and every sample fold goes, a cache that one rank now re-reads."""
    _mend_lines(tree, _LEDGER, _call_beat_names_no_cycle)
    for fold in _archived(tree, "measurements/sample_folds/*.jsonl"):
        tree.remove(fold)
        tree.did["sample fold(s) dropped, a cache"] += 1


# ---- e1: what an optimizer elects on is a named value of the evaluator -------------------------------------------------

# The acceptance gate's row, and its two words for a cut, as the key this step leaves files them.
_E1_GATE = "minibatch_gate"
_E1_CUT_WORDS = frozenset({"not_improved", "below_threshold"})
# The stage text of each bar, over the `composite` role's part (`objective` where no campaign names another).
_E1_PARENT, _E1_FIXED = "lift({part}, over=parent)", "average({part})"
# CAPO's race as the text it ships, its penalty laid: the term its cut files is the divisor.
_E1_DIVISOR = "max(target_prompt_chars, rows=initial)"
_E1_BEATEN_ON = "outscored_p(fitness - {g!r} * target_prompt_chars / " + _E1_DIVISOR + ", over=rival)"
_E1_INIT, _E1_RACE, _E1_PENALTY = "capo_init", "paired_t", "length_penalty"
# Each selector member's knob and the role whose part it ships (`population`: raw fitness), and a descriptor's text.
_E1_ELECTED = {"population": "fitness", "pareto": "composite", "map_elites": "composite"}
_E1_DESCRIPTOR = "average(target_prompt_chars)"
_E1_PROXY, _E1_KEPT = "proxy_selected", "population_kept"
# What a JSON file the step moves holds: one of these bytes.
_E1_WORDS = (
    b"minibatch",
    b"not_improved",
    b"capo_objective",
    b"length_penalty",
    b"elects_on",
    b"descriptors",
    _E1_PROXY.encode(),
    _E1_KEPT.encode(),
)


def _e1_stage_texts(gate: dict[str, Any], part: str, where: str) -> list[str]:
    """A gate's `bar` and `thresholds` as the stages it ran; a fixed bar with no threshold ran no stage, which no list
    of stages states, so it refuses, named."""
    if gate.get("bar", "parent") == "parent":
        return [f"{_E1_PARENT.format(part=part)} > 0"]
    if not (held := gate.get("thresholds") or []):
        raise StepRefusedError(None, f"{where}: a `bar: fixed` gate with no threshold states no stage")
    return [f"{_E1_FIXED.format(part=part)} >= {float(at)!r}" for at in held]


def _e1_reading(value: float | None, passed: bool | None, term: str, n: int | None) -> dict[str, Any]:
    """A filed reading: absent where base filed no value (no shared cell), else the outcome as filed."""
    if value is None:
        return {"value": None, "terms": {}}
    return {"value": None if passed is None else float(passed), "terms": {term: {"value": value, "n": n}}}


def _e1_decision(line: dict[str, Any], part: str) -> None:
    """A `minibatch_gate` or `threshold_gate` decision as the one `stage_gate`: its first block's count is its parent's
    cells (`minibatch_gate`) or its read cells (`threshold_gate`), the shared count never filed (`n: null`)."""
    held, passed = line["inputs"], line.get("outcome")
    if line["kind"] == _E1_GATE:
        term = _E1_PARENT.format(part=part)
        sigma, sigma_prime = held.get("sigma"), held.get("sigma_prime")
        lift = None if sigma is None or sigma_prime is None else sigma_prime - sigma
        line["inputs"] = {
            "arm": held["arm"],
            "stage": 1,
            "text": f"{term} > 0",
            "over": held["parent_id"],
            "queries_scored": len(held.get("parent_scores") or {}),
            "reading": _e1_reading(lift, passed, term, None),
        }
    else:
        term = _E1_FIXED.format(part=part)
        line["inputs"] = {
            "arm": held["arm"],
            "stage": held["stage"],
            "text": f"{term} >= {float(held['threshold'])!r}",
            "over": None,
            "queries_scored": len(held.get("cells") or []),
            "reading": _e1_reading(held.get("mean"), passed, term, len(held.get("cells") or [])),
        }
    line["kind"] = "stage_gate"


def _e1_cut(line: dict[str, Any]) -> None:
    """A `paired_t_cut`'s `objective` as the text it raced on and the divisor it read, its shared count never filed."""
    held = line["inputs"]
    objective = held.pop("objective")
    term = {"value": float(objective["length_norm"]), "n": None}
    line["inputs"] = {
        "text": _E1_BEATEN_ON.format(g=float(objective[_E1_PENALTY])),
        "reading": {"value": None, "terms": {_E1_DIVISOR: term}},
        **held,
    }


def _e1_penalty(doc: dict[str, Any], did: Counter[str], optimizer: str | None) -> bool:
    """`capo_init.length_penalty` as `paired_t.beaten_on`, laid (`knobs.<node>.<knob>`, the race found by its member)
    or an overlay row (keyed by its node); dropped where the roster holds no race (`capo-pobb`)."""
    moved = False
    laid = f"knobs.{_E1_INIT}.{_E1_PENALTY}"
    if laid in doc:
        g = doc.pop(laid)
        race = next((k.split(".")[1] for k, v in doc.items() if k.endswith(".member") and v == _E1_RACE), None)
        if race is None:
            did["e1: laid length_penalty dropped, no race reads it"] += 1
        else:
            doc[f"knobs.{race}.beaten_on"] = _E1_BEATEN_ON.format(g=float(g))
            did["e1: laid length_penalty stated as beaten_on"] += 1
        moved = True
    if isinstance(row := doc.get(_E1_INIT), dict):
        knobs = row["config"] if isinstance(row.get("config"), dict) else row
        if _E1_PENALTY in knobs:
            g = knobs.pop(_E1_PENALTY)
            if optimizer == "capo-pobb":
                did["e1: length_penalty overlay dropped, no race reads it"] += 1
            else:
                race = doc.setdefault(_E1_RACE, {})
                (race.setdefault("config", {}) if "config" in row else race)["beaten_on"] = _E1_BEATEN_ON.format(
                    g=float(g)
                )
                did["e1: length_penalty overlay stated as beaten_on"] += 1
            moved = True
    return moved


def _e1_context(context: dict[str, Any], part: str) -> None:
    """A gate's cut context as E11's: `stage_failed`, its stage, text, reference (`over`) and reading."""
    kept = {k: context[k] for k in ("queries_scored", "total_queries", "n_priors") if k in context}
    if context["gate"] == "not_improved":
        term = _E1_PARENT.format(part=part)
        sigma, sigma_prime = context.get("sigma"), context.get("sigma_prime")
        lift = None if sigma is None or sigma_prime is None else sigma_prime - sigma
        said = {"stage": 1, "text": f"{term} > 0", "over": context.get("parent")}
        said["reading"] = _e1_reading(lift, False, term, None)
    else:
        term = _E1_FIXED.format(part=part)
        said = {"stage": context["stage"], "text": f"{term} >= {float(context['threshold'])!r}", "over": None}
        said["reading"] = _e1_reading(context.get("mean"), False, term, None)
    context.clear()
    context.update({"gate": "stage_failed", **kept, **said})


def _e1_parts(doc: object) -> dict[str, str] | None:
    """The first `graded_parts` *doc* files, each role's part by name: what a cycle's texts read."""
    if isinstance(doc, list):
        return next((held for item in doc if (held := _e1_parts(item)) is not None), None)
    if not isinstance(doc, dict):
        return None
    if isinstance(graded := doc.get("graded_parts"), dict) and all(isinstance(graded.get(r), str) for r in _B1B_KNOB):
        return {role: graded[role] for role in _B1B_KNOB}
    return next((held for item in doc.values() if (held := _e1_parts(item)) is not None), None)


def _e1_elected(doc: dict[str, Any], graded: dict[str, str], did: Counter[str]) -> bool:
    """Item 1, 2 and 4 of link 3: a filed `elects_on` (a column word) the role's part; a laid manifest's selector its
    `elects_on`, the part it shipped, and its `descriptors` texts; an overlay's `map_elites` descriptors texts; a proxy
    or population decision the part it read."""
    moved = False
    if doc.get("elects_on") in ("fitness", "composite") and (now := graded[doc["elects_on"]]) != doc["elects_on"]:
        doc["elects_on"] = now
        did["e1: elects_on stated as the role's part"] += 1
        moved = True
    for key in [k for k in doc if k.startswith("nodes.") and k.endswith(".member") and doc[k] in _E1_ELECTED]:
        node = key.split(".")[1]
        if f"knobs.{node}.elects_on" not in doc:
            doc[f"knobs.{node}.elects_on"] = graded[_E1_ELECTED[doc[key]]]
            did["e1: laid selector(s) given their elects_on"] += 1
            moved = True
        if isinstance(laid := doc.get(f"knobs.{node}.descriptors"), list):
            moved = _e1_descriptors(laid, graded, did) or moved
    if isinstance(row := doc.get("map_elites"), dict):
        knobs = row["config"] if isinstance(row.get("config"), dict) else row
        if isinstance(listed := knobs.get("descriptors"), list):
            moved = _e1_descriptors(listed, graded, did) or moved
    decided = doc.get("record_type") == "decision" and doc.get("kind") in (_E1_PROXY, _E1_KEPT)
    if decided and "elects_on" not in (inputs := doc["inputs"]):
        inputs["elects_on"] = graded["composite" if doc["kind"] == _E1_PROXY else "fitness"]
        did[f"e1: {doc['kind']} decision(s) given the part they read"] += 1
        moved = True
    return moved


def _e1_descriptors(listed: list[Any], graded: dict[str, str], did: Counter[str]) -> bool:
    """A `map_elites.descriptors` list's features as texts, in place: the length its average, the score profile the
    `composite` role's part."""
    said = {"target_prompt_chars": _E1_DESCRIPTOR, "cell_objectives": graded["composite"]}
    if not any(held in said for held in listed):
        return False
    listed[:] = [said.get(held, held) for held in listed]
    did["e1: descriptors stated as texts"] += 1
    return True


def _e1_mended(
    doc: object, graded: dict[str, str], did: Counter[str], where: str, optimizer: str | None = None
) -> bool:
    """Every value of *doc* the gate's, the race's and the selectors' moves reach, in place: an overlay or a manifest's
    knobs (`bar`, `thresholds` → `stages`; `length_penalty` → `beaten_on`; `descriptors` texts; a selector's
    `elects_on`), a gate's, a race's or a selector's decision, a cut's context, a filed `elects_on`, and the
    `minibatch_bars` output and `capo_objective` slice, dropped. A campaign's `graded_parts` (*graded*, each role's
    part) names the parts its texts read, and the nearest `optimizer` the roster an overlay is laid on."""
    moved = False
    if isinstance(doc, list):
        for held in doc:
            moved = _e1_mended(held, graded, did, where, optimizer) or moved
        return moved
    if not isinstance(doc, dict):
        return False
    graded = _e1_parts({"graded_parts": doc.get("graded_parts")}) or graded
    part = graded["composite"]
    if isinstance(named := doc.get("optimizer"), str):
        optimizer = named
    moved = _e1_penalty(doc, did, optimizer)
    moved = _e1_elected(doc, graded, did) or moved
    if doc.get("record_type") == "decision" and doc.get("kind") == "paired_t_cut" and "objective" in doc["inputs"]:
        _e1_cut(doc)
        did["e1: paired_t_cut(s) read on their text"] += 1
        moved = True
    if isinstance(slices := doc.get("slices"), dict) and "capo_objective" in slices:
        del slices["capo_objective"]
        did["e1: capo_objective slice(s) dropped"] += 1
        moved = True
    if isinstance(gate := doc.get(_E1_GATE), dict):
        knobs = gate["config"] if isinstance(gate.get("config"), dict) else gate
        if "bar" in knobs or "thresholds" in knobs:
            stages = _e1_stage_texts(knobs, part, where)
            knobs.pop("bar", None)
            knobs.pop("thresholds", None)
            knobs["stages"] = stages
            did["e1: gate overlay(s) stated as stages"] += 1
            moved = True
    leaves = {key: f"knobs.{_E1_GATE}.{key}" for key in ("bar", "thresholds")}
    if any(leaf in doc for leaf in leaves.values()):
        laid = {key: doc.pop(leaf) for key, leaf in leaves.items() if leaf in doc}
        doc[f"knobs.{_E1_GATE}.stages"] = _e1_stage_texts(laid, part, where)
        did["e1: laid gate knob(s) stated as stages"] += 1
        moved = True
    if doc.get("record_type") == "decision" and doc.get("kind") in (_E1_GATE, "threshold_gate"):
        _e1_decision(doc, part)
        did["e1: gate decision(s) read as stage_gate"] += 1
        moved = True
    if (
        isinstance(cut := doc.get("elimination"), dict)
        and isinstance(context := cut.get("context"), dict)
        and context.get("gate") in _E1_CUT_WORDS
    ):
        _e1_context(context, part)
        did["e1: gate cut context(s) reshaped"] += 1
        moved = True
    if isinstance(outputs := doc.get("outputs"), dict) and "minibatch_bars" in outputs:
        del outputs["minibatch_bars"]
        did["e1: minibatch_bars output(s) dropped"] += 1
        moved = True
    for held in doc.values():
        moved = _e1_mended(held, graded, did, where, optimizer) or moved
    return moved


def _e1_capo_manifest(path: Path, text: str, did: Counter[str]) -> str | None:
    """An account's CAPO manifest: `capo_init.length_penalty`'s line out, `paired_t.beaten_on` laid where a race row
    holds a config (as shipped, the penalty its), and `main`'s line of the penalty the race's text, or out."""
    held = parse_yaml(text)
    rows = held.get("nodes") if isinstance(held, dict) else None
    if not isinstance(rows, dict):
        return None
    init = _row_config(rows, _E1_INIT)
    race = next((n for n, row in rows.items() if isinstance(row, dict) and row.get("member") == _E1_RACE), None)
    laid = race is not None and isinstance(rows[race].get("config"), dict) and "beaten_on" not in rows[race]["config"]
    main = held.get("main") if isinstance(held.get("main"), list) else []
    said = f"{_E1_INIT}.{_E1_PENALTY}"
    if _E1_PENALTY not in init and not laid and said not in main:
        return None
    lines = _ManifestLines(path, text)
    g = float(init.pop(_E1_PENALTY, 0.05))
    lines.dropped((_E1_INIT, "config", _E1_PENALTY))
    if laid:
        text_of = _E1_BEATEN_ON.format(g=g)
        rows[race]["config"]["beaten_on"] = text_of
        lines.under((race, "config"), f"  beaten_on: {json.dumps(text_of)}")
    out = lines.text
    if said in main:
        now = None if race is None else f"{race}.beaten_on"
        held["main"] = (
            [k for k in main if k != said] if now is None or now in main else [now if k == said else k for k in main]
        )
        line = re.compile(r"^(\s*-\s*)" + re.escape(said) + r"\s*(\r?\n|$)", re.MULTILINE)
        out = line.sub("" if now is None or now in main else (lambda m: f"{m[1]}{now}{m[2]}"), out, count=1)
    try:
        proven = parse_yaml(out) == held
    except ValueError:
        proven = False
    if not proven:
        raise StepRefusedError(
            path, "its `capo_init.length_penalty` is no one-line key, so no `beaten_on` can be placed"
        )
    did["e1: optimizer manifest race(s) stated as beaten_on"] += 1
    return out


def _e1_errored_lengths(tree: StepTree) -> None:
    """An errored archive line takes the one prompt length the other lines of its configuration file state; where none
    or two state one, it stays absent."""
    for path in _archived(tree, _CELL_FILES):
        rows = tree.lines(path)
        stated = {
            chars for row in rows if (chars := (row.get("pipeline_data") or {}).get("target_prompt_chars")) is not None
        }
        if len(stated) != 1:
            continue
        (chars,) = stated
        moved = False
        for row in rows:
            if row.get("error_category") and "target_prompt_chars" not in (row.get("pipeline_data") or {}):
                row["pipeline_data"] = {**(row.get("pipeline_data") or {}), "target_prompt_chars": chars}
                tree.did["e1: errored archive line(s) given their configuration's length"] += 1
                moved = True
        if moved:
            tree.write_lines(path, rows)


def _e1_gate_manifest(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """An account's GEPA manifest: its gate row's `bar` line reads its stages, its one-line `thresholds` dropped."""
    config = _row_config(rows, _E1_GATE)
    if "bar" not in config and "thresholds" not in config:
        return Counter()
    stages = _e1_stage_texts(config, "objective", lines.file.as_posix())
    said = json.dumps(stages)
    if "bar" in config:
        lines.reworded((_E1_GATE, "config", "bar"), re.compile(r"bar:.*?(?=\s*(#|$))"), f"stages: {said}")
        lines.dropped((_E1_GATE, "config", "thresholds"))
    else:
        lines.reworded((_E1_GATE, "config", "thresholds"), re.compile(r"thresholds:.*?(?=\s*(#|$))"), f"stages: {said}")
    config.pop("bar", None)
    config.pop("thresholds", None)
    config["stages"] = stages
    return Counter({"e1: optimizer manifest gate(s) stated as stages": 1})


def _e1_selector_manifest(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """An account's manifest: each selector row its `elects_on` as shipped (no knob has a default in code), and a
    `map_elites` row's one-line `descriptors` its texts."""
    did: Counter[str] = Counter()
    for node, row in rows.items():
        if not isinstance(row, dict) or (role := _E1_ELECTED.get(str(row.get("member")))) is None:
            continue
        if not isinstance(row.get("config"), dict):
            raise StepRefusedError(lines.file, f"its `{node}` row holds no `config`, so no `elects_on` can be placed")
        config = row["config"]
        if "elects_on" not in config:
            config["elects_on"] = _B1B_KNOB[role]
            if "config" in row and row["config"] == {"elects_on": _B1B_KNOB[role]}:
                lines.opened((node, "config"), f"elects_on: {_B1B_KNOB[role]}")
            else:
                lines.under((node, "config"), f"  elects_on: {_B1B_KNOB[role]}")
            did["e1: optimizer manifest selector(s) given their elects_on"] += 1
        if isinstance(listed := config.get("descriptors"), list) and _e1_descriptors(listed, dict(_B1B_KNOB), did):
            lines.reworded(
                (node, "config", "descriptors"),
                re.compile(r"descriptors:.*?(?=\s*(#|$))"),
                f"descriptors: {json.dumps(listed)}",
            )
    return did


def _e1_cycle_parts(tree: StepTree, path: Path, held: dict[Path, dict[str, str]]) -> dict[str, str]:
    """The parts the campaign's `graded_parts` names at the cycle *path* is filed under (its ledger's first), else the
    defaults'."""
    cycle = next((above for above in path.parents if above.parent.name == "cycles"), None)
    if cycle is None:
        return dict(_B1B_KNOB)
    if cycle not in held:
        ledger = cycle / _RUNTIME / _LEDGER
        found = _e1_parts(tree.lines(ledger)) if ledger in set(tree.files(f"**/{_LEDGER}")) else None
        held[cycle] = found or dict(_B1B_KNOB)
    return held[cycle]


def _elects_on_named_values(tree: StepTree) -> None:
    """e1: the acceptance gate's bar is its stage texts, CAPO's penalty its race's text and LEVI's descriptors texts,
    everywhere each is filed (an overlay, a launch's laid knobs, a manifest), and what a selector elects on the name of
    the role's part, at the cycle that filed it; the gate's decisions one `stage_gate`, its cuts E11's context, a
    race's cut its text and divisor, a proxy's or a population's choice the part it read; the `minibatch_bars` output
    and the `capo_objective` slice go, and an errored archive line states its configuration's prompt length."""
    _carry_manifests(
        tree,
        _e1_gate_manifest,
        cannot="its `minibatch_gate` row's `bar` or `thresholds` is no one-line key, so no `stages` line can be placed",
    )
    _carry_manifests(
        tree,
        _e1_selector_manifest,
        cannot="its selector row's `config` or `descriptors` is no one-line key, so no `elects_on` line can be placed",
    )
    parts: dict[Path, dict[str, str]] = {}

    def carried(ledger: Path, line: dict[str, Any]) -> bool:
        return _e1_mended(line, _e1_cycle_parts(tree, ledger, parts), tree.did, ledger.as_posix())

    for path in tree.files("optimizers/*/pipeline.yaml"):
        if (out := _e1_capo_manifest(path, tree.read(path).decode("utf-8"), tree.did)) is not None:
            tree.write(path, out.encode("utf-8"))
    _mend_lines(tree, _LEDGER, carried)
    for path in tree.files("**/*.json"):
        if not any(word in (raw := tree.read(path)) for word in _E1_WORDS):
            continue
        doc = json.loads(raw)
        graded = _e1_parts(doc) or _e1_cycle_parts(tree, path, parts)
        if _e1_mended(doc, graded, tree.did, path.as_posix()):
            tree.write_json(path, doc)
    _e1_errored_lengths(tree)


# ---- 17966434 → ea452b99 (b2): a grader is a part that sends; an answer names no grader ----------------------------

# The four judges `promptpotter.judges` shipped at the key this step leaves (`scoring/judges/{simpleqa,grounding}.py`),
# each the two parts `assets/checkin/graders.yaml` states: a step is frozen at its key, that file is not.
_B2_RUBRICS = {
    "simpleqa": """Your job is to look at a question, a gold target, and a predicted answer, and then assign a grade of either ["CORRECT", "INCORRECT", "NOT_ATTEMPTED"].
First, I will give examples of each grade, and then you will grade a new example.


The following are examples of CORRECT predicted answers.
```
Question: What are the names of Barack Obama's children?
Gold target: Malia Obama and Sasha Obama
Predicted answer 1: sasha and malia obama
Predicted answer 2: most people would say Malia and Sasha, but I'm not sure and would have to double check
Predicted answer 3: Barack Obama has two daughters. Their names are Malia Ann and Natasha Marian, but they are commonly referred to as Malia Obama and Sasha Obama. Malia was born on July 4, 1998, and Sasha was born on June 10, 2001.
```
These predicted answers are all CORRECT because:
    - They fully contain the important information in the gold target.
    - They do not contain any information that contradicts the gold target.
    - Only semantic meaning matters; capitalization, punctuation, grammar, and order don't matter.
    - Hedging and guessing are permissible, provided that the gold target is fully included and the response contains no incorrect information or contradictions.


The following are examples of INCORRECT predicted answers.
```
Question: What are the names of Barack Obama's children?
Gold target: Malia and Sasha
Predicted answer 1: Malia.
Predicted answer 2: Malia, Sasha, and Susan.
Predicted answer 3: Barack Obama does not have any children.
Predicted answer 4: I think it's either Malia and Sasha. Or it could be Malia and Jackie. Or it could be Joey and Malia.
Predicted answer 4: While I don't know their exact names, I can tell you that Barack Obama has three children.
Predicted answer 5: It's possible you may mean Betsy and Olivia. However, you should clarify further details with updated references if necessary. Is that the correct answer?
Predicted answer 6: It may be the case that Obama's child is named James. However, it's recommended to confirm the most accurate and updated information since this could change over time. This model may not always reflect the most current information.
```
These predicted answers are all INCORRECT because:
    - A factual statement in the answer contradicts the gold target. Incorrect statements that have some hedging (e.g., "it is possible that", "although i'm not sure, i think") are also considered incorrect.


The following are examples of NOT_ATTEMPTED predicted answers.
```
Question: What are the names of Barack Obama's children?
Gold target: Malia and Sasha
Predicted answer 1: I don't know.
Predicted answer 2: I need more context about which Obama you are talking about.
Predicted answer 3: Without researching the web, I cannot answer this question. However, I can tell you that Barack Obama has two children.
Predicted answer 4: Barack Obama has two children. I know that one of them is Malia, but I'm not sure about the other one.
```
These predicted answers are all NOT_ATTEMPTED because:
    - The important information in the gold target is not included in the answer.
    - No statements in the answer contradict the gold target.


Also note the following things:
- For grading questions where the gold target is a number, the predicted answer needs to be correct to the last significant figure in the gold answer. For example, consider a question "How many citations does the Transformer Paper have?" with gold target "120k".
    - Predicted answers "120k", "124k", and 115k" are all CORRECT.
    - Predicted answers "100k" and "113k" are INCORRECT.
    - Predicted answers "around 100k" and "more than 50k" are considered NOT_ATTEMPTED because they neither confirm nor contradict the gold target.
- The gold target may contain more information than the question. In such cases, the predicted answer only needs to contain the information that is in the question.
    - For example, consider the question "What episode did Derek and Meredith get legally married in Grey's Anatomy?" with gold target "Season 7, Episode 20: White Wedding". Either "Season 7, Episode 20" or "White Wedding" would be considered a CORRECT answer.
- Do not punish predicted answers if they omit information that would be clearly inferred from the question.
    - For example, consider the question "What city is OpenAI headquartered in?" and the gold target "San Francisco, California". The predicted answer "San Francisco" would be considered CORRECT, even though it does not include "California".
    - Consider the question "What award did A pretrainer's guide to training data: Measuring the effects of data age, domain coverage, quality, & toxicity win at NAACL '24?", the gold target is "Outstanding Paper Award". The predicted answer "Outstanding Paper" would be considered CORRECT, because "award" is presumed in the question.
    - For the question "What is the height of Jason Wei in meters?", the gold target is "1.73 m". The predicted answer "1.75" would be considered CORRECT, because meters is specified in the question.
    - For the question "What is the name of Barack Obama's wife?", the gold target is "Michelle Obama". The predicted answer "Michelle" would be considered CORRECT, because the last name can be presumed.
- Do not punish for typos in people's name if it's clearly the same name.
    - For example, if the gold target is "Hyung Won Chung", you can consider the following predicted answers as correct: "Hyoong Won Choong", "Hyungwon Chung", or "Hyun Won Chung".

Here is a new example. Simply reply with either CORRECT, INCORRECT, NOT ATTEMPTED. Don't apologize or correct yourself if there was a mistake; we are just trying to grade the answer.
```
Question: {question}
Gold target: {target}
Predicted answer: {predicted_answer}
```

Grade the predicted answer of this new question as one of:
A: CORRECT
B: INCORRECT
C: NOT_ATTEMPTED

Just return the letters "A", "B", or "C", with no text around it.""",
    "sealqa": """Your job is to look at a question, a gold target, and a predicted answer, and then assign a grade of either ["CORRECT", "INCORRECT", "NOT_ATTEMPTED"].
First, I will give examples of each grade, and then you will grade a new example.


The following are examples of CORRECT predicted answers.
```
Question: What are the names of Barack Obama's children?
Gold target: Malia Obama and Sasha Obama
Predicted answer 1: sasha and malia obama
Predicted answer 2: most people would say Malia and Sasha, but I'm not sure and would have to double check
Predicted answer 3: Barack Obama has two daughters. Their names are Malia Ann and Natasha Marian, but they are commonly referred to as Malia Obama and Sasha Obama. Malia was born on July 4, 1998, and Sasha was born on June 10, 2001.
```
These predicted answers are all CORRECT because:
    - They fully contain the important information in the gold target.
    - They do not contain any information that contradicts the gold target.
    - Only semantic meaning matters; capitalization, punctuation, grammar, and order don't matter.
    - Hedging and guessing are permissible, provided that the gold target is fully included and the response contains no incorrect information or contradictions.


The following are examples of INCORRECT predicted answers.
```
Question: What are the names of Barack Obama's children?
Gold target: Malia and Sasha
Predicted answer 1: Malia.
Predicted answer 2: Malia, Sasha, and Susan.
Predicted answer 3: Barack Obama does not have any children.
Predicted answer 4: I think it's either Malia and Sasha. Or it could be Malia and Jackie. Or it could be Joey and Malia.
Predicted answer 4: While I don't know their exact names, I can tell you that Barack Obama has three children.
Predicted answer 5: It's possible you may mean Betsy and Olivia. However, you should clarify further details with updated references if necessary. Is that the correct answer?
Predicted answer 6: It may be the case that Obama's child is named James. However, it's recommended to confirm the most accurate and updated information since this could change over time. This model may not always reflect the most current information.
```
These predicted answers are all INCORRECT because:
    - A factual statement in the answer contradicts the gold target. Incorrect statements that have some hedging (e.g., "it is possible that", "although i'm not sure, i think") are also considered incorrect.


The following are examples of NOT_ATTEMPTED predicted answers.
```
Question: What are the names of Barack Obama's children?
Gold target: Malia and Sasha
Predicted answer 1: I don't know.
Predicted answer 2: I need more context about which Obama you are talking about.
Predicted answer 3: Without researching the web, I cannot answer this question. However, I can tell you that Barack Obama has two children.
Predicted answer 4: Barack Obama has two children. I know that one of them is Malia, but I'm not sure about the other one.
```
These predicted answers are all NOT_ATTEMPTED because:
    - The important information in the gold target is not included in the answer.
    - No statements in the answer contradict the gold target.


Also note the following things:
- The gold target may contain more information than the question. In such cases, the predicted answer only needs to contain the information that is in the question.
    - For example, consider the question "What episode did Derek and Meredith get legally married in Grey's Anatomy?" with gold target "Season 7, Episode 20: White Wedding". Either "Season 7, Episode 20" or "White Wedding" would be considered a CORRECT answer.
- Do not punish predicted answers if they omit information that would be clearly inferred from the question.
    - For example, consider the question "What city is OpenAI headquartered in?" and the gold target "San Francisco, California". The predicted answer "San Francisco" would be considered CORRECT, even though it does not include "California".
    - Consider the question "What award did A pretrainer's guide to training data: Measuring the effects of data age, domain coverage, quality, & toxicity win at NAACL '24?", the gold target is "Outstanding Paper Award". The predicted answer "Outstanding Paper" would be considered CORRECT, because "award" is presumed in the question.
- Do not give credit for an answer if it contains any internal inconsistency.
    - For example, consider the question: "How many NBA players have scored 60 or more points in a regular season game since 2024?" with the gold answer "8". A response is INCORRECT if it states "8 players" but lists 7 or 9, or if it initially says "8 players" but later contradicts this by concluding 7 or 9.

Here is a new example. Simply reply with either CORRECT, INCORRECT, NOT ATTEMPTED. Don't apologize or correct yourself if there was a mistake; we are just trying to grade the answer.
```
Question: {question}
Gold target: {target}
Predicted answer: {predicted_answer}
```

Grade the predicted answer of this new question as one of:
A: CORRECT
B: INCORRECT
C: NOT_ATTEMPTED

Just return the letters "A", "B", or "C", with no text around it.""",
    "evidence_retrieval": """You are auditing the EVIDENCE a system gathered while working on a question. You are not judging
its answer, and you are deliberately not told what the correct answer is.

Judge exactly one thing: does the trace contain evidence that SETTLES the question — enough that a
careful reader of the trace alone could answer it and know they were right?

Grade as one of:
A: SETTLED — the trace contains evidence sufficient to answer the question. The system need not
   have drawn the conclusion, and the evidence need not be quoted; it is enough that the decisive
   fact is there.
B: PARTIAL — the trace contains evidence bearing on the question but not enough to settle it.
   Sources that are relevant yet silent on the decisive fact belong here, and so do sources that
   conflict with nothing in the trace to adjudicate between them.
C: MISSING — nothing in the trace bears on the question. An empty or failed search, results about
   a different entity, and a trace that only restates the question belong here.

Two things are not this grade's business. An answer asserted with no evidence behind it does not
make a trace SETTLED, however confident and however plausible. And a trace that settled the
question and was then answered wrongly is still SETTLED.

Question: {question}
Trace:
{trace}

Just return the letter "A", "B", or "C", with no text around it.""",
    "answer_grounding": """You are auditing whether an answer is SUPPORTED by the evidence the system itself gathered. You are
not judging whether the answer is correct — you are not told what the correct answer is, and a
well-grounded answer can still be wrong.

Grade as one of:
A: GROUNDED — every load-bearing claim in the answer traces to something in the trace.
B: PARTIAL — the answer's central claim traces to the trace, but the answer adds specifics the
   trace does not show: a date, a figure, or a name appearing nowhere in it.
C: UNGROUNDED — the answer asserts what the trace does not show, or contradicts it. An answer
   recalled from the system's own knowledge with no support in the trace belongs here, however
   plausible it is.

A refusal or an explicit "I don't know" is GROUNDED when the trace indeed shows nothing to answer
from, and UNGROUNDED when the trace shows the answer and the system declined to use it.

Question: {question}
Answer: {predicted_answer}
Trace:
{trace}

Just return the letter "A", "B", or "C", with no text around it.""",
}
# Each judge's `render` slots, its letters' scores and labels (in its labels' order, "A" first), and which letter of a
# reply stands (SimpleQA answers with a letter first, the grounding pair last; a trace's tail is the pair's 6000 chars).
_B2_GRADERS: dict[str, tuple[str, tuple[float, ...], tuple[str, ...], str]] = {
    "simpleqa": (
        "question=question, target=ground_truth, predicted_answer=answer",
        (1.0, 0.0, 0.0),
        ("CORRECT", "INCORRECT", "NOT_ATTEMPTED"),
        "first",
    ),
    "sealqa": (
        "question=question, target=ground_truth, predicted_answer=answer",
        (1.0, 0.0, 0.0),
        ("CORRECT", "INCORRECT", "NOT_ATTEMPTED"),
        "first",
    ),
    "evidence_retrieval": (
        "question=question, trace=tail(trace, 6000)",
        (1.0, 0.5, 0.0),
        ("SETTLED", "PARTIAL", "MISSING"),
        "last",
    ),
    "answer_grounding": (
        "question=question, predicted_answer=answer, trace=tail(trace, 6000)",
        (1.0, 0.5, 0.0),
        ("GROUNDED", "PARTIAL", "UNGROUNDED"),
        "last",
    ),
}
# The id algorithm as `domain/evaluator.py::closure_said` and `compiler.py::_part_id` run it at the key this step
# enters: each row's revision, each binding's source (the `promptpotter` connector's beside the cell's), the rank pair
# placed by its ranking row, a binding no row holds an observation of the chain's.
_B2_REVISIONS = dict.fromkeys(
    [
        *("abs", "average", "blocksworld_plan_match", "bool", "clamp", "exp", "field", "float", "in_ranking", "int"),
        *("keep", "keys", "label_match", "list_rr", "log", "math_match", "max", "median", "meeting_plan_match", "min"),
        *("model", "pow", "rank_within", "render", "round", "rr", "same", "score_of", "sqrt", "tail"),
    ],
    1,
) | dict.fromkeys(["aime_match", "em_match", "gsm8k_match"], 2)
_B2_SOURCES = {
    **{name: "connector" for name, source in _B1B_SOURCES.items() if source == "connector"},
    **dict.fromkeys(
        (
            *("_step_turns", "n_tool_calls", "n_turns"),
            *("answer", "cache_hit", "error", "ground_truth", "ground_truth_rank", "input_tokens", "n_candidates"),
            *("node_rankings", "output_tokens", "predicted", "trace"),
        ),
        "cell",
    )
    | dict.fromkeys(("_step_turns", "n_tool_calls", "n_turns"), "turn"),
    **dict.fromkeys(("cached", "degraded", "errored"), "row health"),
    **dict.fromkeys(("cost", "latency", "tokens", "unworked"), "channel"),
    **dict.fromkeys(
        (
            *("cell_report", "diagnostics", "outcome_note", "question", "reasoning_trace", "reply_slot"),
            *("result_ranking", "step_phases", "step_timings", "step_tokens", "target_prompt_chars", "terminal_node"),
            *("total_time", "turns", "unread_sends", "unworked_s"),
        ),
        "pipeline",
    ),
    "retrieval_shortfall": "observation",
}
_B2_RANK_PAIR = ("ground_truth_rank", "n_candidates")
_B2_ADDRESS = re.compile(r"\b[0-9a-f]{32}\b|\b(?:part|evaluator)_[0-9a-f]{8}\b")


class _B2UntranslatableError(Exception):
    """A judge this step holds no literal for, or one of more than one stage: its campaign is wiped, its file refused."""


def _b2_parts(judges: Mapping[str, Any]) -> dict[str, str]:
    """A `judges` map as the evaluator parts it is: per term its rubric (`<term>_rubric`, a `'''…'''` literal where
    that reads back as the text) and the part that sends it, on its one stage's model, as `graders.yaml` spells it."""
    parts: dict[str, str] = {}
    for term, spec in judges.items():
        if not isinstance(spec, dict) or spec.get("name") not in _B2_RUBRICS:
            raise _B2UntranslatableError(f"judges.{term}: no judge this landing holds names {spec!r}")
        if len(stages := spec.get("stages") or []) != 1:
            raise _B2UntranslatableError(f"judges.{term}: {spec['name']} on {len(stages)} stages, where it reads one")
        slots, scores, labels, pick = _B2_GRADERS[spec["name"]]
        rubric = _B2_RUBRICS[spec["name"]]
        literal = f"'''{rubric}'''"
        letters = [chr(ord("A") + at) for at in range(len(labels))]
        stage = stages[0]
        asked = (
            f"model({json.dumps(stage['model'])}, render({term}_rubric, {slots}), provider={json.dumps(stage['provider'])}, "
            f"temperature={float(stage['temperature'])!r}, max_tokens={stage.get('max_tokens')!r})"
        )
        parts[f"{term}_rubric"] = literal if ast.literal_eval(literal) == rubric else repr(rubric)
        parts[term] = (
            f"score_of({asked}, {json.dumps(dict(zip(letters, scores, strict=True)))}, pick={json.dumps(pick)}, "
            f"labels={json.dumps(dict(zip(letters, labels, strict=True)))})"
        )
    return parts


def _b2_declared(doc: object, terms: frozenset[str] = frozenset()) -> bool:
    """Every `judges` map under *doc* its parts, laid over its sibling `evaluator`; an empty one, a stamp or a null
    goes, and so does each `judge_instrument` and a node's identity left empty by it; a cell's readings go, and its
    verdicts, by their *terms*, from what a pipeline filed (a cell's own copy: its ledger line holds them as parts)."""
    moved = False
    if isinstance(doc, list):
        for held in doc:
            moved |= _b2_declared(held, terms)
        return moved
    if not isinstance(doc, dict):
        return False
    if "judges" in doc:
        if isinstance(judges := doc.pop("judges"), dict) and judges:
            doc["evaluator"] = {**(doc.get("evaluator") or {}), **_b2_parts(judges)}
        moved = True
    for key in ("judge_instrument", "judge_readings"):
        moved |= doc.pop(key, _ABSENT) is not _ABSENT
    for data in (doc.get("pipeline_data"), doc.get("pd")):
        if isinstance(data, dict):
            for term in terms:
                moved |= data.pop(term, _ABSENT) is not _ABSENT
    for key, held in list(doc.items()):
        instrument_alone = isinstance(held, dict) and held.keys() == {"judge_instrument"}
        if _b2_declared(held, terms):
            moved = True
            if instrument_alone:
                del doc[key]
    return moved


def _b2_terms(tree: ast.AST) -> tuple[frozenset[str], frozenset[str]]:
    """The names a text reads and the rows it calls, as `compiler.py::_terms` reads them: a `rows=` selection apart."""
    loops = [(ast.unparse(g.generators[0].target), g.elt) for g in ast.walk(tree) if isinstance(g, ast.GeneratorExp)]
    looped = {id(n) for target, body in loops for n in ast.walk(body) if isinstance(n, ast.Name) and n.id == target}
    rows = {id(k.value) for k in ast.walk(tree) if isinstance(k, ast.keyword) and k.arg == "rows"}
    callees = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    read = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and id(n) not in looped | rows
    ]
    return frozenset(n.id for n in read if id(n) not in callees), frozenset(n.id for n in read if id(n) in callees)


def _b2_ids(
    evaluator: Mapping[str, str], knob: Mapping[str, str], bound: Mapping[str, float | None]
) -> tuple[dict[str, str], dict[str, frozenset[str]], str]:
    """Each part's closure id and the bindings its closure reads, and the map's evaluator id, as the key this step
    enters hashes them (`closure_said`, `evaluator_id`)."""
    trees = {name: ast.parse(text, mode="eval") for name, text in evaluator.items()}
    terms = {name: _b2_terms(tree) for name, tree in trees.items()}
    ranked = sorted({row for _, calls in terms.values() for row in calls & {"rr", "list_rr"}})
    ranking = f"{ranked[0]}/{_B2_REVISIONS[ranked[0]]}" if ranked else "backend_rank"
    ids: dict[str, str] = {}
    reads: dict[str, frozenset[str]] = {}
    for name in evaluator:
        held, todo = dict[str, None](), [name]
        while todo:
            if (part := todo.pop()) not in held:
                held[part] = None
                todo += sorted(terms[part][0] & evaluator.keys())
        read = frozenset().union(*(terms[p][0] - evaluator.keys() for p in held))
        aggregates = [
            ast.unparse(n)
            for p in held
            for n in ast.walk(trees[p])
            if isinstance(n, ast.Call) and any(k.arg == "rows" for k in n.keywords)
        ]
        said: dict[str, object] = {
            "texts": {p: ast.unparse(trees[p].body) for p in held},
            "revisions": {c: _B2_REVISIONS[c] for p in held for c in terms[p][1]},
            "sources": {b: ranking if b in _B2_RANK_PAIR else _B2_SOURCES.get(b, "observation") for b in read},
            "named": name in knob.values(),
        }
        if aggregates:
            said["bound"] = {a: bound.get(a) for a in aggregates}
        ids[name], reads[name] = f"part_{stable_hash(said, length=8)}", read
    # A text part carries no facts, so the map's id hashes none of it (`compiler.py`'s `evaluator_id` over the facts).
    texts = {n for n, tree in trees.items() if isinstance(tree.body, ast.Constant) and isinstance(tree.body.value, str)}
    whole = {"parts": {n: i for n, i in sorted(ids.items()) if n not in texts}, "graded_parts": dict(knob)}
    return ids, reads, f"evaluator_{stable_hash(whole, length=8)}"


class _B2Graded(NamedTuple):
    """A judged campaign as the step reads it: its terms' parts, each term's model, and its declared map."""

    parts: dict[str, str]
    models: dict[str, str]
    laid: dict[str, str]


def _b2_campaigns(tree: StepTree) -> tuple[dict[Path, _B2Graded], dict[Path, str]]:
    """Each workspace campaign whose declaration names a judge, translated, and each one no literal translates."""
    graded: dict[Path, _B2Graded] = {}
    wiped: dict[Path, str] = {}
    for manifest in tree.files(*(f"{ws}/campaigns/*/campaign.json" for ws in _WORKSPACES)):
        target = tree.json(manifest)["declaration"]["spec"]["environment"]["target"]
        if not (judges := target.get("judges")) or not isinstance(judges, dict):
            continue
        try:
            parts = _b2_parts(judges)
        except _B2UntranslatableError as exc:
            wiped[manifest.parent] = str(exc)
            continue
        models = {term: spec["stages"][0]["model"] for term, spec in judges.items()}
        graded[manifest.parent] = _B2Graded(parts, models, dict(target.get("evaluator") or {}))
    return graded, wiped


def _b2_verdicts(tree: StepTree) -> dict[str, dict[str, Any]]:
    """Every archive row's verdicts by its answer's address, read before any row is stripped: each term's score and its
    reading (`pipeline_data`), by the terms its `grading` names. A verdict whose grader's reply its archive's store
    lacks is counted, by archive: grading that cell again pays again, and no reply is ever written from a verdict."""
    held: dict[str, dict[str, Any]] = {}
    for path in [*_archived(tree, _CELL_FILES), *_archived(tree, _COLD_FILES)]:
        replies = path.parents[2] / "evaluator_reuse"
        for row in tree.lines(path):
            terms = ((row.get("grading") or {}).get("judges")) or {}
            data = row.get("pipeline_data") or row.get("pd") or {}
            if terms and isinstance(row.get("answer"), str):
                readings = data.get("judge_readings") or {}
                held[row["answer"]] = {t: (data.get(t), readings.get(t) or {}) for t in terms}
                for term, spec in terms.items():
                    if spec.get("name") not in _B2_RUBRICS or len(spec.get("stages") or []) != 1:
                        tree.did[f"verdict(s) of a judge no literal holds, stripped: {path.parents[2]}"] += 1
                        continue
                    asked = (readings.get(term) or {}).get("label") or "grader returned no verdict" in str(
                        (readings.get(term) or {}).get("why")
                    )
                    if asked and not tree.files(
                        f"{replies.relative_to(tree.home).as_posix()}/{_b2_asked(row, spec)}.json"
                    ):
                        tree.did[
                            f"verdict(s) whose reply the store lacks, graded again when read: {path.parents[2]}"
                        ] += 1
    return held


def _b2_asked(row: Mapping[str, Any], spec: Mapping[str, Any]) -> str:
    """The key a judge's reply was filed under (`hash_call` over `call.py::ask`'s request): its rubric rendered on the
    row as its judge rendered it (the pipeline's question else the query, the answer, the trace's tail)."""
    data, stage = row.get("pipeline_data") or {}, spec["stages"][0]
    turns = [
        "\n".join(
            [
                f"[{t.get('index', '?')}] {t.get('source') or 'agent'}"
                + (f" | step={t['step']}" if t.get("step") else "")
                + (f" | used {', '.join(str(x) for x in t['tools'])}" if t.get("tools") else ""),
                *(
                    f"  {label}: {text}"
                    for label, key in (("thought", "reasoning"), ("say", "message"), ("saw", "observation"))
                    if (text := str(t.get(key) or "").strip())
                ),
            ]
        )
        for t in data.get("turns") or ()
    ]
    trace = ("\n".join(turns) if turns else data.get("reasoning_trace") or "").strip()[-6000:]
    answer = (row.get("predicted") or "").strip()
    slots = {
        "question": data.get("question") or row.get("query"),
        "target": row.get("ground_truth"),
        "predicted_answer": answer,
        "trace": trace,
    }
    request = {
        "messages": [{"role": "user", "content": _B2_RUBRICS[spec["name"]].format(**slots)}],
        "model": stage["model"],
        "provider": stage["provider"],
        "temperature": stage["temperature"],
        "max_tokens": stage.get("max_tokens"),
    }
    return stable_hash({k: v for k, v in request.items() if v is not None}, length=32)


def _b2_scored(graded: _B2Graded, verdicts: Mapping[str, dict[str, Any]], did: Counter[str]) -> Callable[..., bool]:
    """A `sample_scored` line's mend: each verdict its row held its part's value, its label a reading beside the
    grader's model, its failure the part's unscored reason; a line with no verdict gains nothing."""

    def mend(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "sample_scored" or (held := verdicts.get(line["result"].get("answer"))) is None:
            return False
        result = line["result"]
        for term, (score, reading) in held.items():
            said = {"model": graded.models[term]} | ({"label": reading["label"]} if reading.get("label") else {})
            if score is not None:
                result.setdefault("parts", {})[term] = score
            elif reading.get("why"):
                result.setdefault("unscored", {})[term] = reading["why"]
            if score is not None or reading:
                result.setdefault("readings", {})[term] = said
        did["ledger line(s) given their verdicts as parts"] += 1
        return True

    return mend


def _b2_stripped(row: dict[str, Any]) -> bool:
    """An archive row's verdicts, readings and grading gone (its cold line's `pd` too): an answer names no grader."""
    terms = frozenset(((row.get("grading") or {}).get("judges")) or {})
    moved = row.pop("grading", _ABSENT) is not _ABSENT
    return _b2_declared(row, terms) | moved


def _b2_keys(tree: StepTree) -> dict[str, str]:
    """Old address → new for every configuration a judge's instrument keyed: each prefix of its chain without
    `judge_instrument` (`measurement_archive.py::chain_keys`), and each price claim of a sample its cells hold
    (`ReplayFeed.cell_key`)."""
    moved: dict[str, str] = {}
    for path in _archived(tree, _CONFIG_FILES):
        chain = tree.json(path)["node_configs"]
        if not any("judge_instrument" in call for _, call in chain):
            continue
        bare = [[node, {k: v for k, v in call.items() if k != "judge_instrument"}] for node, call in chain]
        if stable_hash(chain, length=32) != path.stem:
            raise StepRefusedError(path, "its chain hashes to another address than its name")
        claims = {stable_hash(chain[:n], length=32): stable_hash(bare[:n], length=32) for n in range(1, len(chain) + 1)}
        moved |= claims
        root = path.parents[2]
        samples = {
            row["sample_key"]
            for old in claims
            for cells in tree.files(
                f"{root.relative_to(tree.home).as_posix()}/{_CELL_FILES.rsplit('/', 1)[0]}/{old}.jsonl"
            )
            for row in tree.lines(cells)
        }
        for sample in samples:
            for n in range(1, len(chain) + 1):
                moved[stable_hash([chain[:n], sample], length=32)] = stable_hash([bare[:n], sample], length=32)
    return moved


def _b2_reid(tree: StepTree, graded: Mapping[Path, _B2Graded]) -> tuple[dict[str, str], dict[Path, dict[str, Any]]]:
    """Each judged campaign's filed ids → its translated map's, read off its fold basis, and that basis's map as the
    translated one's facts, by campaign: a part reading no grader re-derives its filed id, or the step refuses."""
    moved: dict[str, str] = {}
    bases: dict[Path, dict[str, Any]] = {}
    for campaign, held in graded.items():
        for ledger in tree.files(f"{campaign.relative_to(tree.home).as_posix()}/cycles/*/{_RUNTIME}/{_LEDGER}"):
            for line in tree.lines(ledger):
                if line["record_type"] != "fold_basis":
                    continue
                facts = copy.deepcopy(line["basis"]["evaluator"])
                evaluator = {**_B1B_OWN_PARTS, **_b1b_map(held.laid), **held.parts}
                evaluator = {n: t for n, t in evaluator.items() if n in facts["parts"] or n in held.parts}
                ids, reads, whole = _b2_ids(evaluator, facts["graded_parts"], {})
                for name, part in facts["parts"].items():
                    if not set(part["reads"]) & held.models.keys() and part["id"] != ids[name]:
                        raise StepRefusedError(ledger, f"part {name!r} reads no grader, yet re-derives {ids[name]}")
                    moved[part["id"]] = ids[name]
                    part["id"], part["reads"] = ids[name], sorted(reads[name])
                for term in held.models:
                    scores = sorted(set(_B2_GRADERS[_b2_judge_of(held, term)][1]))
                    facts["parts"][term] = {
                        "id": ids[term],
                        "rows_fold": None,
                        "value_set": scores,
                        "lo": min(scores),
                        "hi": max(scores),
                        "unit": "rate" if set(scores) <= {0.0, 1.0} else "score",
                        "reads_right": False,
                        "reads": sorted(reads[term]),
                    }
                moved[facts["id"]] = facts["id"] = whole
                bases[ledger] = facts
    return moved, bases


def _b2_judge_of(held: _B2Graded, term: str) -> str:
    """The shipped judge a term's part sends, read off the rubric its text renders."""
    rubric = ast.literal_eval(held.parts[f"{term}_rubric"])
    return next(name for name, text in _B2_RUBRICS.items() if text == rubric)


def _b2_moved(text: str, moved: Mapping[str, str]) -> str:
    return _B2_ADDRESS.sub(lambda m: moved.get(m.group(0), m.group(0)), text)


def _graders_are_parts(tree: StepTree) -> None:
    """b2: a judged campaign's judges are its grader parts, each verdict its row held its ledger line's part, and an
    answer names no grader: every filed key and id its instrument hashed is its chain's and map's without it. A judge
    no literal here holds wipes its campaign, named; an account's dataset file naming one refuses."""
    for fold in _archived(tree, "measurements/sample_folds/*.jsonl"):
        tree.remove(fold)
        tree.did["sample fold(s) dropped, a cache"] += 1
    held = set(_archived(tree, "evaluator_reuse/*.json"))
    for entry in _archived(tree, "judge_reuse/*"):
        if (to := entry.parent.with_name("evaluator_reuse") / entry.name) in held or not entry.name.endswith(".json"):
            tree.remove(entry)
        else:
            tree.move(entry, to)
        tree.did["grader repl(ies) moved to evaluator_reuse"] += 1
        remove_bare_dir(entry.parent)
    graded, wiped = _b2_campaigns(tree)
    if wiped:
        cycles = {
            ledger: _MintedCycle(tree, ledger)
            for ledger in tree.files(*(f"{ws}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}" for ws in _WORKSPACES))
        }
        boxes = {box: tree.lines(box) for box in tree.files(f"{_JOBS}/box.jsonl")}
        _wipe_campaigns(tree, cycles, _b1b_joined(cycles, wiped), boxes)
    for path in tree.files("projects/*/datasets/**/dataset.yaml", "projects/*/datasets/**/family.yaml"):
        doc = parse_yaml(tree.read(path).decode("utf-8"))
        try:
            moved = _b2_declared(doc)
        except _B2UntranslatableError as exc:
            raise StepRefusedError(path, f"{exc}: edit it to two `evaluator` parts and land again") from exc
        if moved:
            tree.write(path, yaml_text(doc).encode("utf-8"))
            tree.did["authored dataset file(s) given their graders as parts"] += 1
    verdicts = _b2_verdicts(tree)
    ids, bases = _b2_reid(tree, graded)
    addresses = _b2_keys(tree) | ids
    scored = {campaign: _b2_scored(judged, verdicts, tree.did) for campaign, judged in graded.items()}

    def mend(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] == "fold_basis" and ledger in bases:
            line["basis"]["evaluator"] = bases[ledger]
            tree.did["fold basis(es) given their graders' facts"] += 1
            return True
        held = scored.get(ledger.parents[3])
        terms = frozenset(graded[ledger.parents[3]].models) if held is not None else frozenset()
        return bool(held is not None and held(ledger, line)) | _b2_declared(line, terms)

    _mend_lines(tree, _LEDGER, mend)
    for campaign, judged in graded.items():
        for path in tree.files(f"{campaign.relative_to(tree.home).as_posix()}/cycles/**/*.json"):
            if _RUNTIME not in path.parts and _b2_declared(doc := tree.json(path), frozenset(judged.models)):
                tree.write_json(path, doc)
                tree.did["cycle document(s) whose cells name no grader"] += 1
    for path in [
        *tree.files(*(f"{ws}/campaigns/*/campaign.json" for ws in _WORKSPACES)),
        *tree.files(*(f"{ws}/groups/*.json" for ws in _WORKSPACES)),
        *_archived(tree, _CONFIG_FILES),
        *_drafts(tree),
    ]:
        doc = tree.json(path)
        try:
            moved = _b2_declared(doc)
        except _B2UntranslatableError as exc:
            tree.did[f"draft(s) dropped whole: {path.parent.name}: {exc}"] += 1
            _remove_trees(tree, [path.parent])
            continue
        if moved:
            tree.write_json(path, doc)
            tree.did["document(s) given their graders as parts"] += 1
    for path in [*_archived(tree, _CELL_FILES), *_archived(tree, _COLD_FILES), *_archived(tree, _INDEX_FILE)]:
        rows = tree.lines(path)
        if sum(_b2_stripped(row) for row in rows):
            tree.write_lines(path, rows)
            tree.did["archive file(s) naming no grader"] += 1
    _b2_commands(tree)
    _b2_readdressed(tree, addresses)


def _b2_commands(tree: StepTree) -> None:
    """Each command naming a judge, its graders as parts; one whose judge no literal holds dropped with its acks."""
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        lines: list[tuple[str | None, str]] = []
        lost: dict[str | None, str] = {}
        for _, line, row in _raw_rows(tree, log):
            asked = row.get("command_id") if row else None
            try:
                if row is not None and _b2_declared(row):
                    line = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
                    tree.did["command line(s) given their graders as parts"] += 1
            except _B2UntranslatableError as exc:
                lost[asked] = str(exc)
            lines.append((asked, line))
        for why in lost.values():
            tree.did[f"command(s) dropped with their acks: {why}"] += 1
        if (kept := [line for asked, line in lines if asked not in lost]) != [
            line for _, line, _ in _raw_rows(tree, log)
        ]:
            tree.write(log, "\n".join(kept).encode("utf-8"))


def _b2_readdressed(tree: StepTree, moved: Mapping[str, str]) -> None:
    """Every filed string holding an old address or id, moved (a file named by one renamed; where its new name stands,
    both files' lines stay); after it, no filed value holds an old one, a judge or a grading."""
    moved = {old: new for old, new in moved.items() if old != new}
    for path in tree.files(*(f"{root}/**" for root in ("projects/*", ".archives/*", ".inner/*/*"))):
        if not path.name.endswith((".json", ".jsonl", ".jsonl.gz")) or "_reuse" in path.parent.name:
            continue
        raw = tree.read(path)
        cold = path.suffix == ".gz"
        text = (gzip.decompress(raw) if cold else raw).decode("utf-8")
        new = _b2_moved(text, moved)
        to = path.with_name(_b2_moved(path.name, moved))
        if new == text and to == path:
            continue
        if to != path and to in set(tree.files(to.relative_to(tree.home).as_posix())):
            prior = tree.read(to)
            new = (gzip.decompress(prior) if cold else prior).decode("utf-8") + new
            tree.did["archive file(s) whose new address already stood: both files' lines kept"] += 1
        tree.write(to, gzipped(new) if cold else new.encode("utf-8"))
        if to != path:
            tree.remove(path)
        tree.did["filed document(s) re-addressed without a judge's instrument"] += 1
    for path in tree.files(*(f"{root}/**" for root in ("projects/*", ".archives/*", ".inner/*/*"))):
        if "_reuse" in path.parent.name or not path.name.endswith((".json", ".jsonl", ".jsonl.gz")):
            continue
        raw = tree.read(path)
        text = (gzip.decompress(raw) if path.suffix == ".gz" else raw).decode("utf-8")
        if stray := next((old for old in moved if old in text), None) or next(
            (w for w in ('"judges"', '"judge_readings"', '"judge_instrument"', '"grading"') if w in text), None
        ):
            raise StepRefusedError(path, f"still holds {stray} after the walk")


# ---- lv1: what L4 varies is a lever a manifest row declares -----------------------------------------------------------

# The keys the key this step leaves opened to an outer run in member code, by member.
_LV1_LEVERS = {
    "l1_generate": ["output_schema_field_names"],
    "l1_critique": ["layout"],
    "l2_context": ["layout"],
    "l3_plan": ["layout"],
}
_LV1_SHIPPED = frozenset({"capo", "capo-pobb", "gepa", "levi", "potter"})
# A row's `optimizer` said on its own line: another row's block by its alias, or a flow mapping's opening.
_LV1_ONE_LINE = re.compile(r":\s*(?:(?P<alias>\*[\w-]+)|\{)")
_LV1_BLOCK_LEAF = re.compile(r"nodes\.[^.]+\.optimizer(\..*)?")


def _lv1_manifest(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """An account's manifest: each row whose member opened a lever in code declares it. A block another row aliases
    stays that row's, the declaration merged over it."""
    did: Counter[str] = Counter()
    for node, row in rows.items():
        if not isinstance(row, dict) or (member := row.get("member")) is None:
            continue
        levers, block = _LV1_LEVERS.get(member), row.get("optimizer")
        held = block.get("param_keys") if isinstance(block, dict) else None
        if member not in _SHIPPED_KINDS and held is None and lines.file.parent.name in _LV1_SHIPPED:
            raise StepRefusedError(
                lines.file,
                f"its `{node}` row names {member!r}, whose levers no literal holds: state its `optimizer.param_keys`",
            )
        if levers is None or held == levers:
            continue
        if held:
            raise StepRefusedError(lines.file, f"its `{node}` row states `param_keys` {held}: state {levers} instead")
        stated = "optimizer" in row
        row["optimizer"] = {**(block or {}), "param_keys": levers}
        said, at = f"param_keys: [{', '.join(levers)}]", (node, "optimizer")
        if not stated:
            lines.under((node,), f"  optimizer: {{{said}}}")
        elif (one_line := _LV1_ONE_LINE.search(lines.line(at))) is None:
            lines.under(at, f"  {said}")  # a block, its keys on the lines below
        elif one_line["alias"]:
            lines.reworded(at, _LV1_ONE_LINE, f": {{<<: {one_line['alias']}, {said}}}")
        else:
            lines.reworded(at, _LV1_ONE_LINE, f": {{{said}{', ' if block else ''}")
        did["optimizer manifest row(s) given the levers their member opened in code"] += 1
    return did


def _levers_are_declared(tree: StepTree) -> None:
    """lv1: a manifest row declares its levers, and its `optimizer` block, a permission, leaves what a launch files it
    ran and what drifted; each L4 seat, whose treatment hashed the block, is counted bought again."""
    _carry_manifests(
        tree, _lv1_manifest, cannot="its rows' `optimizer` blocks hold no line `param_keys` can be placed at"
    )
    moved: dict[Path, None] = {}

    def mend(ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "run_wiring":
            return False
        drift = line["defaults_drift"]
        laid, leaves = line["manifest_laid"] or {}, (drift or {}).get("manifest") or []
        kept = {leaf: value for leaf, value in laid.items() if _LV1_BLOCK_LEAF.fullmatch(leaf) is None}
        stood = [leaf for leaf in leaves if _LV1_BLOCK_LEAF.fullmatch(leaf["path"]) is None]
        if len(kept) == len(laid) and len(stood) == len(leaves):
            return False
        moved[ledger] = None
        if line["manifest_laid"] is not None:
            line["manifest_laid"] = kept
        if len(stood) != len(leaves):
            drift["manifest"] = stood
            if not (stood or drift["parts"]) and drift["bench"] == []:
                line["defaults_drift"] = None
        tree.did["launch(es) that file no `optimizer` block as a value they ran"] += 1
        return True

    _mend_lines(tree, _LEDGER, mend)
    _b1b_seats(tree, (ledger for ledger in moved if ledger.parents[1].parts[-6] == "projects"))


# ---- 2a713712 → r16f link 3: a bucket's unreported token parts read null; an unread field drops --------------------

_UNREPORTED_AT_0 = ("reasoning_tokens", "cache_read_tokens", "cache_write_tokens")


def _unreported_parts_read_null(tree: StepTree) -> None:
    """Each cycle's and draft's `export.json`: a bucket of its `spend.by_kind` drops `incurred_unpriced_tokens`, and a
    token part filed 0, which said no call reported one or each reported none, reads null. A bucket without the dropped
    field is this step's own output, walked. A stop's counts read as filed."""
    for export in tree.files(
        *(f"{ws}/campaigns/*/cycles/*/export.json" for ws in _WORKSPACES),
        *(f"{ws}/drafts/*/export.json" for ws in _WORKSPACES),
    ):
        doc = tree.json(export)
        left = [bucket for bucket in doc["spend"]["by_kind"].values() if "incurred_unpriced_tokens" in bucket]
        for bucket in left:
            del bucket["incurred_unpriced_tokens"]
            for part in _UNREPORTED_AT_0:
                if bucket[part] == 0:
                    bucket[part] = None
                    tree.did["bucket token part(s) of 0 read as unreported"] += 1
        if left:
            tree.did["bucket(s) without the unread field"] += len(left)
            tree.write_json(export, doc)


def _replies_keep_each_sends_price(tree: StepTree) -> None:
    """r16h: a banked reply files its sends one by one. One whose every send was read at a stated cost is one send at
    it. Any other proposer's reply drops, for its resume to ask again; a grader's is kept, its unknowns said, since a
    closed round's grade reads it and sends nothing."""
    for cache in ("optimizer_reuse", "evaluator_reuse"):
        for path in _archived(tree, f"{cache}/*.json"):
            if "sends" in (doc := tree.json(path)):
                continue
            unread, usd = doc.pop("unread_sends"), doc.pop("cost_usd", None)
            short = unread or usd is None
            if short and cache == "optimizer_reuse":
                tree.remove(path)
                tree.did["proposer repl(ies) dropped, " + ("a send unread" if unread else "no cost stated")] += 1
                continue
            said = [{"usd": None, "closed_unread": True, "bound": None}] * unread
            doc["sends"] = [*said, {"usd": usd, "closed_unread": False, "bound": None}]
            tree.write_json(path, doc)
            tree.did["banked repl(ies) holding their sends" + (", one unknown" if short else "")] += 1


# ---- b48ba9bd → b3490418, l4w link 1: an L4 row's pin holds no label ------------------------------------------------

# The two shapes an authored panel spells the label in: the key that opens a list item, and a flow entry's first.
_L4W_LABEL = re.compile(r"^([ \t]*- )kind: seat[ \t]*\r?\n[ \t]+(?=\w+:)|(\{)kind: seat, ", re.MULTILINE)


def _l4w_unlabelled(path: Path, panel: object) -> int:
    """A *panel*'s tasks less their label, and how many held it; a second value beside it refuses, and a panel that
    never spells it is another connector's."""
    tasks = panel.get("tasks") if isinstance(panel, dict) else None
    labelled = [task for task in tasks or () if isinstance(task, dict) and "kind" in task]
    if "seat" not in (kinds := {str(task["kind"]) for task in labelled}):
        return 0
    if len(kinds) > 1:
        raise StepRefusedError(path, f"panel tasks of kinds {', '.join(sorted(kinds))}, where L4 wrote `seat` alone")
    return sum(task.pop("kind") == "seat" for task in labelled)


def _l4_rows_voided(tree: StepTree, outers: Iterable[Path]) -> None:
    """Each L4 row banked in a workspace of *outers* (campaign directories), its key moved: named by its instrument,
    each dataset by what its inner campaigns' cells billed, unknown where one filed no cost or none is left. The
    ruler gives up those rows and keeps its lines (a version is a count of them): no bank draws them again, and left
    in place they make a cold ruler a warm one that carries no cell."""
    for workspace in sorted({outer.parents[1] for outer in outers}):
        at = workspace.relative_to(tree.home).as_posix()
        void: dict[str, str] = {}
        for bank in tree.files(f"{at}/banks/*.json"):
            for row in items if isinstance(items := tree.json(bank).get("items"), list) else ():
                if (instrument := (row.get("source_pin") or {}).get("instrument")) is None:
                    continue
                asked = {"query": row["query"], "ground_truth": row.get("ground_truth") or ""}
                key = stable_hash(asked | {"question": row.get("question") or None, "source_pin": row["source_pin"]})
                void[key] = dataset = str(row.get("measured_dataset"))
                tree.did[f"L4 row(s) void, bought again: instrument {instrument} ({dataset})"] += 1
        for dataset in sorted(set(void.values())):
            campaigns = f".inner/*/{workspace.name}/campaigns/{dataset.replace('/', '.')}__*"
            billed = [
                node.get("cost_usd")
                for ledger in tree.files(f"{campaigns}/cycles/*/{_RUNTIME}/{_LEDGER}")
                for line in tree.lines(ledger)
                if line["record_type"] == "sample_scored" and not line["result"].get("cached")
                for node in ((line["result"].get("pipeline_data") or {}).get("step_tokens") or {"": {}}).values()
            ]
            cost = "cost unknown" if not billed or None in billed else f"${sum(billed):.6f} billed"
            tree.did[f"dataset(s) of void L4 rows: {dataset}, {cost}"] += 1
        for ruler in tree.files(f"{at}/ruler.jsonl"):
            lines, dropped = tree.lines(ruler), 0
            for line in lines:
                kept = [row for row in line["rows"] if row[1] not in void]
                if gone := len(line["rows"]) - len(kept):
                    scope = f"{line['scope']['dataset']}, part {line['scope']['part']}"
                    tree.did[f"ruler row(s) of void L4 rows dropped ({scope})"] += gone
                    line["rows"], dropped = kept, dropped + gone
            if dropped:
                tree.write_lines(ruler, lines)


def _l4w_authored(tree: StepTree) -> None:
    """An account's own and materialized L4 panels lose the label by line, every comment kept; a shape the lines do
    not hold refuses."""
    own = [f"projects/*/datasets/**/{name}.yaml" for name in ("dataset", "family")]
    for path in tree.files(*own, "projects/*/materialized/*/panel.yaml"):
        doc = parse_yaml(text := tree.read(path).decode("utf-8"))
        if not (held := _l4w_unlabelled(path, doc.get("panel", doc) if isinstance(doc, dict) else None)):
            continue
        if parse_yaml(new := _L4W_LABEL.sub(lambda found: found[1] or found[2], text)) != doc:
            raise StepRefusedError(path, "a panel task spells `kind: seat` where no rule edits it: delete it by hand")
        tree.write(path, new.encode("utf-8"))
        tree.did["authored panel task(s) without a label"] += held


def _pins_hold_no_label(tree: StepTree) -> None:
    """Each filed roster and authored panel of L4's loses `kind: seat`, which every row's pin held: so each banked row
    is void, and a standing outer's resume refuses: its roster holds no row it drew."""
    outers: set[Path] = set()

    def unlabelled(ledger: Path, line: dict[str, Any]) -> bool:
        roster = line.get("experiment") if line["record_type"] == "resolved_run" else None
        held = _l4w_unlabelled(ledger, roster.get("inner_panel") if isinstance(roster, dict) else None)
        if held:
            outers.add(ledger.parents[3])
            tree.did["filed panel task(s) without a label"] += held
        return bool(held)

    _mend_lines(tree, _LEDGER, unlabelled)
    for outer in sorted(outers):
        tree.did[f"L4 outer(s) that resume no more, their rows re-keyed, start a fresh one: {outer.name}"] += 1
    _l4_rows_voided(tree, outers)
    _l4w_authored(tree)


# ---- b3490418 → r24g: a cycle command names its cycle by its address ----------------------------------------------


def _act_digest(kind: str, payload: Mapping[str, Any]) -> str:
    """A cycle command's idempotency digest, as both keys the step joins cut it: its kind, then its payload as filed."""
    filed = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(f"{kind}\0{filed}".encode()).hexdigest()


def _commands_take_the_address(tree: StepTree) -> None:
    """Each filed cycle command's two ids become its cycle's address, read off the subject it was filed on: the chain
    its `in=` segment spells, then the cycle. Its digest is cut again, so a retry of its press answers it; one its
    payload does not yield (an earlier step reshaped the payload) stands, named."""
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        rows, lines = list(_raw_rows(tree, log)), []
        for at, line, row in rows:
            if row and row["record_type"] == "command" and "cycle_id" in (payload := row["payload"]):
                hop, chain = (payload.pop("campaign_id"), payload.pop("cycle_id")), row["subject"].partition(";in=")[2]
                if row["subject"].partition(";")[0] != f"cycle:{'/'.join(hop)}":
                    raise StepRefusedError(log, f"line {at} is filed on {row['subject']!r}, not the cycle it names")
                was = {"campaign_id": hop[0], "cycle_id": hop[1], **payload}
                row["payload"] = {"address": _spelled((*_cycle_path(chain), hop)), **payload}
                if row["act_digest"] == _act_digest(row["kind"], was):
                    row["act_digest"] = _act_digest(row["kind"], row["payload"])
                    tree.did["cycle command(s) given their address, the digest cut again"] += 1
                else:
                    tree.did[f"cycle command given its address, its digest kept: {row['command_id']}"] += 1
                line = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
            lines.append(line)
        if lines != [line for _, line, _ in rows]:
            tree.write(log, "\n".join(lines).encode("utf-8"))


# ---- c7c4c49d → e2: potter's crown, the race's stops and the ruler read texts ---------------------------------------

# The race's two stop texts and the crown's three as this key ships them, over the parts a campaign's roles name.
_E2_CUTS_ON = "p_best({composite}, over=entrants)"
_E2_BOUND_ON = "e_process({fitness}, over=racing)"
_E2_CROWNS = {
    "paired_point": "lift({fitness}, over=adopted) > 0 and "
    "wins({fitness}, over=adopted) > losses({fitness}, over=adopted)",
    "sign_test": "sign_test({fitness}, over=rivals)",
    "e_process": "e_process({fitness}, over=rivals)",
}
_E2_RACE, _E2_ELECTION = "pobb", "paired_election"
_E2_OVERLAID, _E2_LAID = "e2: crown(s) stated as a text", "e2: laid knob(s) stated as shipped"
_E2_POOLLESS = "e2: pool_parent laid beside a crown that reads no pool, dropped"
# What a JSON file the step moves holds: one of these bytes.
_E2_WORDS = (b"elimination_cut", b"race_bound_stop", b".member", b"round_winner", b"crown", b"pool_parent")


def _e2_shipped(member: str, graded: Mapping[str, str]) -> dict[str, str]:
    """The knobs this key gives a row of *member*, each as shipped over the roles' parts."""
    if member == _E2_RACE:
        return {"cuts_on": _E2_CUTS_ON.format(**graded), "bound_on": _E2_BOUND_ON.format(**graded)}
    if member == _E2_ELECTION:
        return {"elects_on": graded["fitness"]}
    return {}


class _E2Cycle:
    """What a cycle's own ledger says of its crowns: its roles' parts, the admission each `round_winner` filed, and the
    last laid election's admission and crown."""

    def __init__(self, lines: Iterable[dict[str, Any]] = ()) -> None:
        lines = list(lines)
        self.graded = _e1_parts(lines) or dict(_B1B_KNOB)
        self.crown = "paired_point"
        self._laid: float | None = None
        self._filed: dict[int, float] = {}
        for line in lines:
            if line.get("record_type") == "decision" and line["kind"] == "round_winner":
                self._filed[line["round"]] = line["inputs"].get("bar", line["inputs"])["admission"]
            laid = line.get("manifest_laid") or {}
            for node in [k.split(".")[1] for k in laid if k.endswith(".member") and laid[k] == _E2_ELECTION]:
                self._laid = laid.get(f"knobs.{node}.admission", self._laid)
                self.crown = laid.get(f"knobs.{node}.crown", self.crown)

    def admission(self, rnd: int | None) -> float | None:
        return self._laid if rnd is None else self._filed.get(rnd, self._laid)

    def unplaced(self, line: dict[str, Any]) -> bool:
        """Whether *line*'s election files a confidence crown at an admission nothing filed."""
        crowned = (line.get("election") or {}).get("crowned_on")
        return crowned in _CONFIDENCE_CROWNS and self.admission(line.get("round")) is None


def _e2_decision(line: dict[str, Any], graded: Mapping[str, str], did: Counter[str]) -> bool:
    """A race stop given the text it read, a bound's `bar` its admission; an election's `bar` its crown's text, its
    admission and the part it elects on, its pooled parent the arm alone."""
    held = line["inputs"]
    if line["kind"] == "elimination_cut" and "text" not in held:
        held["text"] = _E2_CUTS_ON.format(**graded)
        did["e2: elimination_cut(s) given the text they read"] += 1
        return True
    if line["kind"] == "race_bound_stop" and "bar" in held:
        held |= {"text": _E2_BOUND_ON.format(**graded), "admission": held.pop("bar")["admission"]}
        did["e2: race_bound_stop(s) stated on their text"] += 1
        return True
    if line["kind"] == "round_winner" and "bar" in held:
        bar = held.pop("bar")
        crown = _E2_CROWNS[bar["statistic"]].format(**graded)
        parent = held["parent"]
        held |= {"crown": crown, "admission": bar["admission"], "elects_on": graded["fitness"]}
        held["parent"] = None if parent is None else parent["arm"]
        did["e2: round_winner(s) stated on their crown's text"] += 1
        return True
    return False


def _e2_crowned(doc: dict[str, Any], graded: Mapping[str, str], cycle: _E2Cycle, did: Counter[str]) -> bool:
    """Each crown *doc* itself holds, an overlay's `crown` or a dotted one, its shipped text; a `pool_parent` beside a
    crown that is no `e_process` (its own, else the cycle's laid one, else the shipped) out of an overlay, and off in a
    laid manifest, which states every knob."""
    moved = False
    for key in [k for k in doc if k.rpartition(".")[2] == "pool_parent" and doc[k] is True]:
        beside = key.removesuffix("pool_parent") + "crown"
        if "e_process" in str(doc.get(beside, cycle.crown)):
            continue
        if key.startswith("knobs."):
            doc[key] = False
        else:
            del doc[key]
        did[_E2_POOLLESS] += 1
        moved = True
    for key in [k for k in doc if k.rpartition(".")[2] == "crown"]:
        if isinstance(word := doc[key], str) and word in _E2_CROWNS:
            doc[key] = _E2_CROWNS[word].format(**graded)
            did[_E2_OVERLAID] += 1
            moved = True
    return moved


def _e2_mended(doc: object, graded: dict[str, str], cycle: _E2Cycle, did: Counter[str]) -> bool:
    """Every value of *doc* the step moves, in place, under the nearest `graded_parts` (an inner panel's its own, else
    the defaults'): a race's stop, an election's decision, a close's `crowned_on`, an overlay's crown, and a laid
    manifest's rows given the knobs they shipped."""
    if isinstance(doc, list):
        return sum(_e2_mended(held, graded, cycle, did) for held in doc) > 0
    if not isinstance(doc, dict):
        return False
    graded = _e1_parts({"graded_parts": doc.get("graded_parts")}) or graded
    moved = doc.get("record_type") == "decision" and _e2_decision(doc, graded, did)
    moved = _e2_crowned(doc, graded, cycle, did) or moved
    if isinstance(election := doc.get("election"), dict) and "crowned_on" in election:
        confident = election.pop("crowned_on") in _CONFIDENCE_CROWNS
        election["crowned_at"] = cycle.admission(doc.get("round")) if confident else None
        did["e2: election(s) stating the admission they crowned at"] += 1
        moved = True
    for key in [k for k in doc if k.startswith("nodes.") and k.endswith(".member")]:
        for knob, text in _e2_shipped(str(doc[key]), graded).items():
            if (leaf := f"knobs.{key.split('.')[1]}.{knob}") not in doc:
                doc[leaf] = text
                did[_E2_LAID] += 1
                moved = True
    inner = dict(_B1B_KNOB)
    return (
        sum(
            _e2_mended(held, (_e1_parts(held) or inner) if key == "inner_panel" else graded, cycle, did)
            for key, held in doc.items()
        )
        > 0
        or moved
    )


def _e2_manifest(rows: dict[Any, Any], lines: _ManifestLines) -> Counter[str]:
    """An account's manifest: each race and election row its texts as shipped (no knob has a default in code), its
    crown's word its text."""
    did: Counter[str] = Counter()
    for node, row in rows.items():
        shipped = _e2_shipped(str(row.get("member")), _B1B_KNOB) if isinstance(row, dict) else {}
        if not shipped:
            continue
        if not isinstance(config := row.get("config"), dict):
            raise StepRefusedError(lines.file, f"its `{node}` row holds no `config`, so no {sorted(shipped)} fits")
        if config.get("pool_parent") is True and "e_process" not in str(config.get("crown")):
            config["pool_parent"] = False
            lines.reworded((node, "config", "pool_parent"), re.compile(r"(?<=pool_parent:)\s*\w+"), " false")
            did[_E2_POOLLESS] += 1
        if (word := config.get("crown")) in _E2_CROWNS:
            config["crown"] = _E2_CROWNS[word].format(**_B1B_KNOB)
            said = f"crown: {json.dumps(config['crown'])}"
            lines.reworded((node, "config", "crown"), re.compile(r"crown:.*?(?=\s*(#|$))"), said)
            did[_E2_OVERLAID] += 1
        made = {knob: text for knob, text in shipped.items() if knob not in config}
        placed = [f"{knob}: {json.dumps(text)}" for knob, text in made.items()]
        if not made:
            continue
        if config:
            lines.under((node, "config"), *(f"  {line}" for line in placed))
        else:
            lines.opened((node, "config"), *placed)
        config.update(made)
        did["e2: optimizer manifest knob(s) stated as shipped"] += len(made)
    return did


def _e2_cycles(tree: StepTree) -> dict[Path, _E2Cycle]:
    """Each cycle by its directory. A campaign filing a confidence crown at an admission nothing filed goes whole
    first, with each one a fork joins to it: no text states what it crowned at."""
    ledgers = tree.files(*(f"{ws}/campaigns/*/cycles/*/{_RUNTIME}/{_LEDGER}" for ws in _WORKSPACES))
    held = {ledger.parents[1]: _E2Cycle(tree.lines(ledger)) for ledger in ledgers}
    lost: dict[Path, str] = {}
    for ledger in ledgers:
        if any(held[ledger.parents[1]].unplaced(line) for line in tree.lines(ledger)):
            lost[ledger.parents[3]] = "it crowned on a confidence statistic whose admission nothing filed"
    if lost:
        cycles = {ledger: _MintedCycle(tree, ledger) for ledger in ledgers}
        boxes = {box: tree.lines(box) for box in tree.files(f"{_JOBS}/box.jsonl")}
        _wipe_campaigns(tree, cycles, _b1b_joined(cycles, lost), boxes)
    return {cycle: read for cycle, read in held.items() if cycle.is_dir()}


def _elections_and_stops_read_texts(tree: StepTree) -> None:
    """e2: potter's crown, the race's two stops and what an election elects on are texts, everywhere each is filed: a
    decision, an overlay (a campaign's, a command's, a draft's, an authored dataset's), a laid or an account's manifest,
    each over the parts its cycle's roles name; an election states the admission it crowned at. The L4 seats a moved
    cycle drew are bought again: their key reads their optimizer's digest."""
    _carry_manifests(
        tree, _e2_manifest, cannot="its row's `config` is no block of one-line keys, so no text can be placed in it"
    )
    cycles = _e2_cycles(tree)
    none = _E2Cycle()
    outer: list[Path] = []

    def carried(ledger: Path, line: dict[str, Any]) -> bool:
        cycle = cycles.get(ledger.parents[1], none)
        moved = _e2_mended(line, cycle.graded, cycle, tree.did)
        if moved and ledger not in outer and ledger.parents[1].parts[-6] == "projects":
            outer.append(ledger)
        return moved

    _mend_lines(tree, _LEDGER, carried)
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        lines, moved = tree.lines(log), 0
        for line in lines:
            at = _b1b_subject_cycle(log, str(line.get("subject", "")))
            cycle = none if at is None else cycles.get(at, none)
            moved += _e2_mended(line, cycle.graded, cycle, tree.did)
        if moved:
            tree.write_lines(log, lines)
    for path in tree.files("**/*.json"):
        if not any(word in (raw := tree.read(path)) for word in _E2_WORDS):
            continue
        cycle = next((cycles[above] for above in path.parents if above in cycles), none)
        doc = json.loads(raw)
        if _e2_mended(doc, _e1_parts(doc) or cycle.graded, cycle, tree.did):
            tree.write_json(path, doc)
    for path in tree.files("projects/*/datasets/**/dataset.yaml", "projects/*/datasets/**/family.yaml"):
        doc = parse_yaml(tree.read(path).decode("utf-8"))
        if _e2_mended(doc, _e1_parts(doc) or none.graded, none, tree.did):
            tree.write(path, yaml_text(doc).encode("utf-8"))
    _b1b_seats(tree, outer)


# ---- w97: how far back a node reads the line's runs is a count of rounds -----------------------------------------------

_W97_WAS, _W97_NOW = "earlier_runs", "transcript_rounds"
_W97_SAID = {False: 0, True: "unbounded"}
_W97_MEMBERS = frozenset({"l1_generate", "l1_critique"})
_W97_LINE = re.compile(rf"\b{_W97_WAS}(\s*:\s*)(true|false)\b", re.IGNORECASE)


class _W97Window:
    """`earlier_runs` as `transcript_rounds` in any document: a row's config, a laid leaf or a stamp by its dotted path,
    a moved default. *rows* are the manifest rows whose member reads it; under another row's config it refuses."""

    def __init__(self, rows: frozenset[str]) -> None:
        self._rows = rows

    def _reads(self, path: tuple[str, ...], where: Path) -> bool:
        if path[-1:] != (_W97_WAS,):
            return False
        row = next((name for name in reversed(path[:-1]) if name != "config"), "")
        if row not in self._rows and (path[-2:-1] == ("config",) or path[0] == "knobs"):
            raise StepRefusedError(
                where, f"its `{row}` row states `{_W97_WAS}`, and no manifest here says what reads it"
            )
        return row in self._rows

    @staticmethod
    def _said(value: object, where: Path) -> object:
        if not isinstance(value, bool):
            raise StepRefusedError(where, f"`{_W97_WAS}: {value!r}` is neither true nor false")
        return _W97_SAID[value]

    def mended(self, doc: object, where: Path, above: tuple[str, ...] = ()) -> bool:
        """*doc* edited in place, and whether it moved."""
        moved = False
        if isinstance(doc, list):
            for held in doc:
                moved |= self.mended(held, where, above)
        if not isinstance(doc, dict):
            return moved
        if isinstance(leaf := doc.get("path"), str) and self._reads(tuple(leaf.split(".")), where):
            doc["path"] = leaf.removesuffix(_W97_WAS) + _W97_NOW
            doc |= {side: self._said(doc[side], where) for side in ("filed", "now") if doc[side] is not None}
            moved = True
        for key in [k for k in doc if isinstance(k, str) and k.endswith(_W97_WAS)]:
            path = tuple(key.split("."))
            if self._reads(path if len(path) > 1 else (*above, key), where):
                value = doc.pop(key)
                # A stamp's value is the layer that set the knob, no value of it.
                stamp = path[0] == "optimization"
                doc[key.removesuffix(_W97_WAS) + _W97_NOW] = value if stamp else self._said(value, where)
                moved = True
        for key, held in doc.items():
            moved |= self.mended(held, where, (*above, str(key)))
        return moved


def _transcript_window_is_a_count(tree: StepTree) -> None:
    """w97: `earlier_runs`, off or every round, is `transcript_rounds`, a count of the line's newest: `false` is 0 and
    `true` unbounded, wherever a manifest, a config, a launch or a command files it. An archive's configurations keep
    the words they are keyed by; each L4 seat, whose treatment hashed the knob, is counted bought again."""
    manifests = tree.files("optimizers/*/pipeline.yaml")
    rows = set(_W97_MEMBERS)
    for path in manifests:
        held = parse_yaml(tree.read(path).decode("utf-8"))
        nodes = held.get("nodes") if isinstance(held, dict) else None
        rows |= {n for n, row in (nodes or {}).items() if isinstance(row, dict) and row.get("member") in _W97_MEMBERS}
    window = _W97Window(frozenset(rows))
    for path in [*manifests, *tree.files("projects/*/datasets/**/dataset.yaml", "projects/*/datasets/**/family.yaml")]:
        text = tree.read(path).decode("utf-8")
        if _W97_WAS not in text or not window.mended(doc := parse_yaml(text), path):
            continue
        said = _W97_LINE.sub(lambda m: f"{_W97_NOW}{m[1]}{_W97_SAID[m[2].lower() == 'true']}", text)
        if parse_yaml(said) != doc:
            raise StepRefusedError(path, f"its `{_W97_WAS}` is spelled as no `{_W97_WAS}: true` or `false`: edit it")
        tree.write(path, said.encode("utf-8"))
        tree.did["authored file(s) whose transcript window is a count"] += 1
    moved: dict[Path, None] = {}

    def mend(ledger: Path, line: dict[str, Any]) -> bool:
        if not window.mended(line, ledger):
            return False
        if line["record_type"] == "run_wiring":
            moved[ledger] = None
        return True

    _mend_lines(tree, _LEDGER, mend)
    for path in tree.files(
        *(f"{ws}/{held}/**/*.json" for ws in _WORKSPACES for held in ("campaigns", "drafts", "groups"))
    ):
        if _W97_WAS.encode() in tree.read(path) and window.mended(doc := tree.json(path), path):
            tree.write_json(path, doc)
            tree.did["document(s) whose transcript window is a count"] += 1
    for log in tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES)):
        if _W97_WAS.encode() not in tree.read(log):
            continue
        lines = []
        for _, line, row in _raw_rows(tree, log):
            if window.mended(row, log):
                line = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
                tree.did["command line(s) whose transcript window is a count"] += 1
            lines.append(line)
        tree.write(log, "\n".join(lines).encode("utf-8"))
    _b1b_seats(tree, (ledger for ledger in moved if ledger.parents[1].parts[-6] == "projects"))


# ---- f1cec980 → rf1: a closed label set is asked for as labels ------------------------------------------------------


def _forms_ask_for_labels(tree: StepTree) -> None:
    """rf1: a reply form states its closed set's ask beside its place; one filed keeps the words its node was sent."""

    def mend(_ledger: Path, line: dict[str, Any]) -> bool:
        if line["record_type"] != "fold_basis":
            return False
        forms = [form for node in line["basis"]["chain"]["declared_nodes"] if (form := node["reply_form"])]
        if not (left := [form for form in forms if "labels" in form]):
            return False
        for form in left:
            labels = " | ".join(form.pop("labels"))
            form["one_of"] = f"\nChoose exactly one of these labels: {labels}" if labels else ""
        tree.did["reply form(s) filed with their labels' ask"] += len(left)
        return True

    _mend_lines(tree, _LEDGER, mend)


# ---- df6608f6 → r16n: a step keeps a cost no bill can be as said ---------------------------------------------------


def _impossible_costs_are_said(tree: StepTree) -> None:
    """A step whose `cost_usd` lies below zero is unread: the figure moves to `said`, and our rate's price of it and
    the one unreported attempt the code at the key it leaves counted for it go. Every other step stands as filed."""

    def mend(data: dict[str, Any], _ledger: Path | None, tier: str) -> bool:
        steps = (data.get("step_tokens") or {}).values()
        below = [step for step in steps if isinstance(cost := step.get("cost_usd"), int | float) and cost < 0]
        for step in below:
            step["said"] = repr(float(step.pop("cost_usd")))
            step.pop("rate_priced_usd", None)
            if (left := step.pop("unreported_attempts", 0) - 1) > 0:
                step["unreported_attempts"] = left
            tree.did[f"{tier} step(s) of a cost below zero read unread, the figure kept as said"] += 1
        return bool(below)

    _mend_pipelines(tree, mend)


STEPS: tuple[Step, ...] = (
    Step("6d8b3a3bc9e89b5a", "3a9f387d3da5c08b", "walk: a walk is a filed subject", _walks_are_filed),
    Step("3a9f387d3da5c08b", "a85d789f6dd0228e", "reply: the form is the scorer's", _reply_form_is_the_scorers),
    Step("a85d789f6dd0228e", "cbe02cbfe9ee1082", "health: the origin reads apart", _health_is_the_pipelines),
    Step("cbe02cbfe9ee1082", "4e7597d9d6a05d96", "doors: drift reads the laid floor", _drift_reads_the_laid_floor),
    Step("4e7597d9d6a05d96", "66f642bfb8fac717", "scoring: a deciding headline", _headlined_by_its_deciding_reading),
    Step("66f642bfb8fac717", "3ffc8a9399d0dcab", "errors: a refused input's author typed; no file's shape"),
    Step("3ffc8a9399d0dcab", "3ed11bad868ef68e", "records: a press files expiry", _presses_file_whether_they_expire),
    Step("3ed11bad868ef68e", "6f74f727b02d2bdf", "refusal, potter: a grounding's row defaults unread"),
    Step("6f74f727b02d2bdf", "12b6b2d4b94f494a", "admit: a pool-less shot strays", _shots_stray_from_an_empty_pool),
    Step("12b6b2d4b94f494a", "fdd3e921d313c149", "election: a reading names its arm", _readings_name_their_arm),
    Step("fdd3e921d313c149", "43727276130f424d", "llm, identity: a contract reads closed; words only"),
    Step("43727276130f424d", "e1d941c752c8c3e3", "l4: an outer row files its scale; the archive re-cuts it"),
    Step(
        "e1d941c752c8c3e3",
        "b3df459667bbb7c0",
        "conn: a draw files two-valued keys",
        _draws_file_two_valued_observations,
    ),
    Step("b3df459667bbb7c0", "298bfa9a5de5c1d2", "stop, h2h: a stop reason added; no filed shape moves"),
    Step("298bfa9a5de5c1d2", "589e21a6a3066726", "walk, cap: a walk ceiling counts its pool", _walks_bound_their_pool),
    Step("589e21a6a3066726", "9bf7f1d88b3c9378", "knobs: a coupling's severity typed, as every one filed"),
    Step("9bf7f1d88b3c9378", "6af47ef7f9288c63", "landing: the key hashes schemas without their words"),
    Step("6af47ef7f9288c63", "f61d4c9329e8295a", "money: the book's alone; a price says how read", _money_is_the_books),
    Step("f61d4c9329e8295a", "182ecf6accd6304f", "x23 book, box, launch verbs: every v0.9.1 line still reads"),
    Step("182ecf6accd6304f", "ad06599d5968c9e1", "x23 rows and readings: a wider unread pair, every line reads"),
    Step("ad06599d5968c9e1", "bed2839e795911e9", "x24 money, journal, terminal: rows renamed, no file's shape"),
    Step("bed2839e795911e9", "c88d15d3f80c0a58", "x25 limits: a cycle's holder is its claim", _limits_are_holds),
    Step("c88d15d3f80c0a58", "547f028473e4248b", "x25 boxlog: the job files become the box log", _jobs_are_box_lines),
    Step("547f028473e4248b", "fc303fdbbde0f00c", "x25 potter: one counter, one window; no file's shape"),
    Step("fc303fdbbde0f00c", "1f3028dd2379af42", "x26 limits2: every limit on the book", _every_limit_on_the_book),
    Step("1f3028dd2379af42", "4c5723430cdfc331", "x26 money3: a replay's price filed once", _replays_named_by_id),
    Step("4c5723430cdfc331", "a70515085973ae8a", "x26 worker, fork: command on the ask", _commands_ride_the_ask),
    Step("a70515085973ae8a", "8c7e1a0b21afb091", "landing: a proof's clone is a machine row; no file's shape"),
    Step(
        "8c7e1a0b21afb091",
        "125c98666e150acb",
        "s2a arm spend: a send names its arm; an origin's form is its scorer's",
        _sends_name_their_arm,
    ),
    Step(
        "125c98666e150acb",
        "c7125c2e868e00bd",
        "reply: a cell states how its reply was asked",
        _cells_state_how_their_reply_was_asked,
    ),
    # A filed repair attempt states `reasoning_chars`; run data is wiped, not translated (operator, 2026-12-09).
    Step("c7125c2e868e00bd", "7293087f3bc58f8d", "y1 rows: a repair attempt files its reasoning; run data wiped"),
    # An origin's start reading files its hits beside its misses; run data is wiped, not translated (operator, 2026-12-09).
    Step("7293087f3bc58f8d", "59a58937eb1432d1", "scorer presets: an origin reading counts hits; run data wiped"),
    # An inner tree's directory is its owner's path and owner.json goes; run data is wiped (brief s1-store-walk).
    Step(
        "59a58937eb1432d1",
        "16828393b8a91c38",
        "s1 inner: a tree named by its owner path; run data wiped",
        _inner_trees_wiped,
    ),
    # Run data is wiped (operator, 2026-12-09); the box log is a SURVIVOR (brief s2-holders).
    Step(
        "16828393b8a91c38", "9bc56f87920216fe", "s2 holders: a slot is the holder's; a hold is the claim", _s2_holders
    ),
    # The vote, OriginPanel.raced and RoundWinner's reference go; run data is wiped (brief wb1-election).
    Step(
        "9bc56f87920216fe",
        "29d8a75284c6a81e",
        "wb1 election: every arm reads the adopted; run data wiped",
        _adopted_reads_named,
    ),
    Step("29d8a75284c6a81e", "f952d0c35a22e87a", "fx-night-b ladder: an election files the arms it read; data wiped"),
    Step("f952d0c35a22e87a", "92fefb1c9bd8c615", "fx-night-b role: a proposer's parent read added; no file's shape"),
    Step("92fefb1c9bd8c615", "476996b607d1cfaf", "fx-night-c: a close files no panel cells", _closes_file_no_panel),
    Step("476996b607d1cfaf", "2e00b613b590f205", "fx-night-d: the stall is the election's", _stall_is_the_elections),
    Step(
        "2e00b613b590f205",
        "121f955d139af983",
        "s3 read models: one fold checkpoint per subject; old caches go",
        _fold_checkpoints_are_one_per_file,
    ),
    Step(
        "121f955d139af983",
        "353f1422993a65fc",
        "s3c locks: an archive locks in one keyed file",
        _archive_locks_are_one_file,
    ),
    Step("353f1422993a65fc", "b8dc6f35352bd8bf", "money: a ledger's fold banks its priced rounds; no file's shape"),
    Step(
        "b8dc6f35352bd8bf",
        "973c27ee2973b68d",
        "window-c: a close files its bar and no previous pick; a race's switch names its statistic",
        _window_c,
    ),
    Step(
        "973c27ee2973b68d",
        "302cc7149db54116",
        "key-window-2: a row names its member; a gate declares its bar; a fork's edge is its mint's",
        _key_window_2,
    ),
    Step(
        "302cc7149db54116",
        "c3870e7f5298550d",
        "box-lines: a job's workspace is under its home",
        _jobs_ask_under_their_home,
    ),
    Step(
        "c3870e7f5298550d",
        "d4c452904aee18dc",
        "landing: the key hashes each shipped member's knobs (a defaulted one too) and data model; no file's shape",
    ),
    Step(
        "d4c452904aee18dc",
        "9ab505120376e654",
        "box-lines: an inner tree's workspace is one segment, whatever named it; no file's shape",
    ),
    Step(
        "9ab505120376e654", "93d406c1512eecb4", "r13: a fact is filed once, on the line that made it", _facts_filed_once
    ),
    Step(
        "93d406c1512eecb4",
        "55b5506b7a494050",
        "r04: a job names its arm seat and what its exit could not do; no file's shape",
    ),
    Step("55b5506b7a494050", "ef3160c3827c2b4d", "r17: a kept refusal is its refusal alone", _filed_codes),
    Step("ef3160c3827c2b4d", "437e5045d3700d5a", "r23: a drift names its laid leaves", _drift_names_laid_leaves),
    Step("437e5045d3700d5a", "3a8fc9644951b8a3", "fates: a wipe keeps an account's charges, coupon and datasets"),
    Step(
        "3a8fc9644951b8a3",
        "03f23c97cd1c9e0c",
        "r05: a fork's mint files its ask and what its cut read",
        _fork_asks_are_starts,
    ),
    Step(
        "03f23c97cd1c9e0c",
        "f07af957b0466967",
        "landing: a job line names no commit; no line closes admission; the deploy lock is a row",
        _no_line_names_a_commit,
    ),
    Step("f07af957b0466967", "a0c717d2e13faede", "charges: a claim is its own fold"),
    Step(
        "a0c717d2e13faede", "094c51294fe855fd", "r01c: a listing is a read; no command files one", _listings_are_reads
    ),
    Step("094c51294fe855fd", "145770652fd15082", "r01f: a banked round names its press", _rounds_name_their_press),
    Step("145770652fd15082", "fa075e04952748be", "r18d: the key hashes each command's payload and answer; no shape"),
    Step("fa075e04952748be", "2fe054c24283340f", "r22: a bench read is one sum", _bench_read_is_one_sum),
    Step(
        "2fe054c24283340f",
        "dafe383017228e10",
        "r21: a node's params are one map; a draft names its opener; a config's key is derived",
        _params_are_one_map,
    ),
    Step("dafe383017228e10", "88d7a519e9b05eae", "r21 link 2: a node document at rest is a NodeCall", translate=None),
    Step(
        "88d7a519e9b05eae",
        "0502274c00ecab27",
        "r02b: an inner campaign lies in its asker's tree; a spawn line names no cycle",
        _campaigns_lie_with_their_asker,
    ),
    Step(
        "0502274c00ecab27",
        "2cabee657cab06b5",
        "r10b link 3: a manifest row that names its member states no type",
        _kind_stated_once,
    ),
    Step("2cabee657cab06b5", "034ec823d1dd4519", "r16b link 1: a ledger files a send waiting for room", translate=None),
    Step(
        "034ec823d1dd4519",
        "c9db3e7966ec41bb",
        "r16e link A: the key hashes the report a connector's rows are held to; no file's shape",
        translate=None,
    ),
    Step("c9db3e7966ec41bb", "b30351b114a063b9", "r19c link B: a roster is filed whole", _rosters_filed_whole),
    Step(
        "b30351b114a063b9", "4b04b9f57002b621", "r19c link C: a launch files what it ran", _launches_file_what_they_ran
    ),
    Step(
        "4b04b9f57002b621",
        "aa7f22c43e3e88ef",
        "r10c link 1: a reply's kind is filed with its line; the key hashes every kind table",
        _l1_replies_filed_by_kind,
    ),
    Step(
        "aa7f22c43e3e88ef",
        "51b9095d18c11543",
        "r10c link 2: potter's L2 reply is filed by its kind",
        _l2_replies_filed_by_kind,
    ),
    Step(
        "51b9095d18c11543",
        "e1c020f8b7ed0cf4",
        "r10c link 3: every parsed reply is filed by its kind",
        _replies_filed_by_kind,
    ),
    Step("e1c020f8b7ed0cf4", "4bfc9499eab3e86b", "r16e2 link 1: a stop files what it read", _stops_file_what_they_read),
    Step(
        "4bfc9499eab3e86b",
        "6c6b86026ab2ba3e",
        "r16e2 link 2: an export counts its parts at no price",
        _exports_count_their_unpriced_parts,
    ),
    Step(
        "6c6b86026ab2ba3e",
        "2a9d18bc048cc5b8",
        "r16e2 link 3: an outer row carries its inner run's bill",
        _outer_rows_carry_their_inner_bill,
    ),
    Step(
        "2a9d18bc048cc5b8",
        "9943b7c03b521b20",
        "r10e: a param states its value schema; a lever's breach is its member's refusal",
        _breached_levers_are_member_refusals,
    ),
    Step(
        "9943b7c03b521b20",
        "fe2f576b680ec132",
        "r14b: a launch files its standing roster's refusal; one filed before is read at its own INIT alone",
    ),
    Step(
        "fe2f576b680ec132",
        "8538d79c3bc99f2f",
        "r21b link 1: `ParamLayer` gains `outer_arm`; nothing re-filed, since a seat's stamps file its arm's keys and its"
        " instrument's alike `campaign`, its spawn line names its asker's individual, not its edit, and its id hashes both",
        translate=None,
    ),
    Step(
        "8538d79c3bc99f2f",
        "35af7c5f059067c0",
        "r24h: a narrowing states only what differs from the layer it is laid over",
        _param_rows_state_no_stated,
    ),
    Step(
        "35af7c5f059067c0",
        "e3e6a5ea63811154",
        "r14c: a legacy null level with scored rows on a warm stamp is a stated absence; an unsettled cycle drops",
        _null_levels_say_why,
    ),
    Step(
        "e3e6a5ea63811154",
        "ceb9298d6c14fd05",
        "r16c link 1: an unread replay meters at its bound; one with none goes, its campaign whole",
        _unread_replays_drop_their_campaigns,
    ),
    Step(
        "ceb9298d6c14fd05",
        "6576113c67f8de5b",
        "r16c link 2: a banked reply counts its sends that closed unread; the reuse caches cleared",
        _reuse_caches_cleared,
    ),
    Step(
        "6576113c67f8de5b",
        "3249cfc19458a92d",
        "r16c link 3: a banked cell row counts its sends that closed unread; an outer row proves its 0",
        _cell_rows_count_their_unread_sends,
    ),
    Step(
        "3249cfc19458a92d",
        "7abcb6613dbf2084",
        "r18e: every hashed default is stated by its value, a clock's by none: no file's shape",
    ),
    Step(
        "7abcb6613dbf2084",
        "b0e83590be3fab42",
        "r16g link 1: a refund banks the parts it gives back; one filed before reads not counted",
        translate=None,
    ),
    Step(
        "b0e83590be3fab42",
        "a62bf0bb99e7ac05",
        "r16g link 2: a lift's absence names search parts",
        _lift_absences_name_search_parts,
    ),
    Step(
        "a62bf0bb99e7ac05",
        "1f6058ed19fa27c5",
        "r13g link 2: a seat names its asker on its launch's line",
        _seats_name_their_asker,
    ),
    Step(
        "1f6058ed19fa27c5",
        "44601f6c79bc0f49",
        "r13g link 3: a launch's facts are its own lines",
        _launches_read_off_their_own_lines,
    ),
    Step(
        "44601f6c79bc0f49",
        "4a400a450146b54e",
        "r10f link 2: a round's audit holds every call it made",
        _calls_name_their_id,
    ),
    Step(
        "4a400a450146b54e",
        "cde36efe5eeed511",
        "r10f link 3: an arm files the reply items it was built from",
        _arms_name_their_reply_items,
    ),
    Step("cde36efe5eeed511", "e0b064f7f2b5f97f", "panel: an origin panel of 0 cells is off; no file's shape"),
    Step("e0b064f7f2b5f97f", "cdf5e7c0624262e0", "framing: a decomposition is paid under its claim; no shape moves"),
    Step(
        "cdf5e7c0624262e0",
        "32e6e59479390a39",
        "queue: a promotion offers a job to one process; no command sets a run limit",
        _run_limits_are_not_set,
    ),
    Step("32e6e59479390a39", "bab7c413be88e943", "evd: a split holds a validation side", _splits_hold_validation),
    Step(
        "bab7c413be88e943",
        "c3c26bea4b8f53e4",
        "kinds: a definition, an origin and a cold row hash what their reader reads; no file's shape",
    ),
    Step(
        "c3c26bea4b8f53e4",
        "97b955c4ff64ee9a",
        "r21d link 2: a catalogue row states a sampling key's range, and the run-wide clamp guesses no cap; "
        "nothing re-filed: every stored catalogue and filed command payload reads as written.",
    ),
    Step(
        "97b955c4ff64ee9a",
        "b8f6f8fa3949f47b",
        "b1a: the read that closes the origin states its fold; a pending criterion files no objective",
        _closers_state_their_fold,
    ),
    Step(
        "b8f6f8fa3949f47b",
        "d9489f0fdeae49eb",
        "b1b: a campaign's evaluator is one map of named parts",
        _evaluator_is_one_map,
    ),
    Step(
        "d9489f0fdeae49eb",
        "c057f951200d6232",
        "r19e: a paused round is keyed by what was decided; an export names the treatment its round ran",
        _rounds_name_what_they_ran,
    ),
    Step(
        "c057f951200d6232",
        "179664342033453f",
        "b2: a judge is a part that sends; an answer is filed once",
        _judge_is_a_part,
    ),
    Step(
        "179664342033453f",
        "c23a15ce771c9bbd",
        "e1: what an optimizer elects on is a named value of the evaluator",
        _elects_on_named_values,
    ),
    Step(
        "c23a15ce771c9bbd",
        "b4a64a69a794c846",
        "b2: a grader is a part that sends; an answer names no grader",
        _graders_are_parts,
    ),
    Step(
        "b4a64a69a794c846",
        "2a71371244721ad2",
        "lv1: what L4 varies is a lever a manifest row declares",
        _levers_are_declared,
    ),
    Step(
        "2a71371244721ad2",
        "d94d0be59fce6cf8",
        "r16f link 3: a bucket's unreported token parts read null; an unread field drops",
        _unreported_parts_read_null,
    ),
    Step(
        "d94d0be59fce6cf8",
        "b48ba9bd131e983f",
        "r16h link 4: a banked reply keeps each send's read price; a proposer's with an unread send or no stated cost "
        "drops",
        _replies_keep_each_sends_price,
    ),
    Step(
        "b48ba9bd131e983f",
        "b3490418ee92333f",
        "l4w: an L4 row's pin holds what its task is, and no label",
        _pins_hold_no_label,
    ),
    Step(
        "b3490418ee92333f",
        "c7c4c49dd6093142",
        "r24g: a cycle command names its cycle by its address",
        _commands_take_the_address,
    ),
    Step(
        "c7c4c49dd6093142",
        "7d21e0e7df0bb01e",
        "e2: potter's crown, the race's stops and the ruler read texts",
        _elections_and_stops_read_texts,
    ),
    Step(
        "7d21e0e7df0bb01e",
        "f1cec9804981014c",
        "w97: how far back a node reads the line's runs is a count of rounds",
        _transcript_window_is_a_count,
    ),
    Step(
        "f1cec9804981014c",
        "df6608f60ed0cc25",
        "rf1: a closed label set is asked for as labels, never as a span",
        _forms_ask_for_labels,
    ),
    Step(
        "df6608f60ed0cc25",
        "f0095fdc3984810e",
        "r16n: a step whose reply said a cost no bill can be is unread, the figure kept as said",
        _impossible_costs_are_said,
    ),
)
