"""The terminal's grammar: a flag (`Arg`) and each read's verb, its `READ_VERBS` row, which the CLI
derives whole (`cli/main.py::read_verb`); not in `command_kinds.py`, whose importers its choices are."""

from __future__ import annotations

from pathlib import Path
from typing import Any, NamedTuple

from promptpotter.domain.command_kinds import ReadKind
from promptpotter.domain.command_payloads import CliSpelled, CommandAddressed
from promptpotter.domain.read_inputs import (
    CycleDashboardInput,
    CycleExportInput,
    EvidenceInput,
    HeadToHeadPriceInput,
    HierarchyInput,
)


class Arg:
    def __init__(self, *flags: str, **spec: Any) -> None:
        self.flags = flags
        self.spec = spec

    @property
    def dest(self) -> str:
        """Where argparse files the flag's value: its `dest`, else its first long flag's name."""
        if "dest" in self.spec:
            return str(self.spec["dest"])
        flag = next((f for f in self.flags if f.startswith("--")), self.flags[0])
        return flag.lstrip("-").replace("-", "_")


class ReadVerb(NamedTuple):
    """Its flags are its `fields` model's (`domain/read_inputs.py`), each said by its description,
    then `args`: the keyword-only parameters of its renderer, which no wire carries."""

    name: str
    help: str
    args: tuple[Arg, ...] = ()
    fields: type[CliSpelled] | None = None


READ_VERBS: dict[ReadKind, ReadVerb] = {
    ReadKind.EVIDENCE: ReadVerb(
        "evidence",
        help="What a SET of subjects jointly says: the campaigns' bench headlines head-to-head, "
        "never paired where one bench set did not grade them all, then the roster, whether their "
        "levels are comparable at all, the cell/subject/residual decomposition, what the "
        "selection can resolve at its current width, the run-order confound, and (with --ranking) "
        "the measured edits. Read-only, zero spend, no LLM calls; naming a leader, never adopting one.",
        args=(
            Arg(
                "--top",
                type=int,
                default=10,
                help="Ranking rows to print (default 10). The full read is always in --json.",
            ),
        ),
        fields=EvidenceInput,
    ),
    ReadKind.HEAD_TO_HEAD_PRICE: ReadVerb(
        "price-head-to-head",
        help="Price a planned head-to-head before it is minted: every budget point, arm and "
        "replicate a plan file declares, in dollars, calls and wall clock, at the cell price the "
        "archive measured on this bank and its models and each optimizer's measured rounds, then "
        "print the one command that mints them. No LLM call, zero spend.",
        fields=HeadToHeadPriceInput,
    ),
    ReadKind.HIERARCHY: ReadVerb(
        "cycles",
        help="Every cycle of every active campaign you own that loads (`--lifecycle` for the "
        "others), with its run state (`run_phase`) — derived at each read and written to "
        "no file, so this is where a terminal reads which runs are live, then each head-to-head's "
        "arms by key. Read-only, zero spend.",
        fields=HierarchyInput,
    ),
    ReadKind.CYCLE_EXPORT: ReadVerb(
        "export",
        help="One reading of a cycle, chosen by what you do with it next — the same tiers the "
        "webapp's copy and download offer and `GET …/cycles/{id}/export?tier=` serves. `chat` and "
        "`report` print text to paste; `deploy` prints `export.json`; `notebook` and `package` "
        "write a folder. Read-only, zero spend.",
        args=(
            Arg(
                "--out",
                type=Path,
                default=None,
                metavar="DIR",
                help="Write the files under DIR/<name>/ (default: print a one-file tier, and write "
                "a several-file tier under ./<name>/).",
            ),
        ),
        fields=CycleExportInput,
    ),
    ReadKind.CYCLE_DASHBOARD: ReadVerb(
        "dashboard",
        help="One cycle's live dashboard, the body `GET …/cycles/{id}/dashboard` serves every "
        "door: its run phase (derived at each read, not the file's `declared_phase`), why it is "
        "paused, the verb its admission offers, its rounds and spend. `--json` prints the body. "
        "Read-only, zero spend.",
        fields=CycleDashboardInput,
    ),
    ReadKind.COMMAND: ReadVerb(
        "command",
        help="Where one command you sent stands, by the id its door answered: running, done, "
        "refused, or each job a launch launched. Read-only, zero spend.",
        fields=CommandAddressed,
    ),
    ReadKind.BULLETINS: ReadVerb(
        "bulletins",
        help="What the host posted to every account, newest first, each marked once you dismissed "
        "it (`dismiss-bulletin`). Read-only, zero spend.",
    ),
    ReadKind.MACHINE_STATUS: ReadVerb(
        "machine-status",
        help="How many campaigns the machine runs and admits, and where your queued launches "
        "stand in line. Read-only, zero spend.",
    ),
}
