"""The terminal's grammar: a flag (`Arg`) and each read's verb, its `READ_VERBS` row, which the CLI
derives whole (`cli/main.py::read_verb`); not in `command_kinds.py`, whose importers its choices are."""

from __future__ import annotations

from pathlib import Path
from typing import Any, NamedTuple, get_args

from promptpotter.domain.command_kinds import ReadKind
from promptpotter.domain.command_payloads import CyclePayload
from promptpotter.domain.export import EXPORT_TIER_INFO, ExportTier
from promptpotter.domain.hierarchy import ListingLifecycle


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


ACTIVE_CAMPAIGN = Arg(
    CyclePayload.cli_spelling("campaign_id"),
    default="",
    help="Campaign id (default: the active one).",
)
ACTIVE_CYCLE = Arg(
    CyclePayload.cli_spelling("cycle_id"), default="", help="Cycle id (default: the active one)."
)


class ReadVerb(NamedTuple):
    """Its flags' dests are its `ReadParams` fields, else its renderer's keyword-only parameters."""

    name: str
    help: str
    args: tuple[Arg, ...] = ()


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
                "dataset",
                nargs="?",
                default="",
                help="Pool every campaign on this dataset, beside any --subject names. With "
                "';in=<outer_campaign>::<outer_cycle>' (the same codec as a subject's), the L4 inner "
                "campaigns of that outer cycle's sandbox.",
            ),
            Arg(
                "--subject",
                dest="subject",
                action="append",
                default=[],
                help="What to pool, repeated for a set: 'campaign:<id>' (its root origin), "
                "'cycle:<campaign>/<cycle>' (one branch, at its last elected winner) or "
                "'candidate:<campaign>/<cycle>/r<round>/<candidate>' (one searchpoint). The campaign id accepts "
                "the same short prefix every other verb does. May span datasets, which the comparability "
                "line then reports on. An L4 inner run names the sandbox "
                "chain it lives in, same codec as the API's '?descend=': "
                "';in=<outer_campaign>::<outer_cycle>', one hop per level. A mask rides the same "
                "address, ';'-separated: ';samples=3,7,11' reads every value over those samples only, and "
                "';lens=score:<formula>' (cycles only) re-decides the branch's elections under another "
                "criterion — so the record and the counterfactual pool as two channels of one read.",
            ),
            Arg(
                "--config",
                dest="config",
                action="store_true",
                help="Also line the searchpoints up on WHAT THEY ARE — one row per configured key over "
                "each one's resolved node config and prompt fields, differing keys only. Off by default: "
                "a prompt field is the largest thing this read carries.",
            ),
            Arg(
                "--winner-chain",
                dest="winner_chain",
                action="store_true",
                help="Also print the branch behind each cycle / candidate subject — the winner chain "
                "from its origin to its head, each point read on its own cells. OFF by default: every "
                "point past the origin opens a round file.",
            ),
            Arg(
                "--metric",
                dest="metric",
                # Unset leaves the row's own default, so the name has one copy.
                default=None,
                help="Which number to compare on. Unset reads each cell's own headline: the seed's lift "
                "over its origin on the recursion, the sample's fitness elsewhere. The rest are offered "
                "only where the selection carries them — the read prints its own 'Offered here:' line — "
                "and 'expr:<formula>' composes over the names on that same line, e.g. "
                "'expr:lift / latency'.",
            ),
            Arg(
                "--grid",
                dest="grid",
                default=None,
                metavar="ROW,COL",
                help="Cross two of the factors this selection varies on and print the pooled cell at each "
                "coordinate — 'which combination is fastest', rather than which level is on average. Names "
                "come from the factor block this read already prints, e.g. "
                "'--grid dataset,llm_only.model'. Every OTHER factor is marginalised into the cells and "
                "named as such; to hold one fixed instead, narrow the selection to its level. Two axes at "
                "any number of factors — a third is a decision about that factor, never a third dimension.",
            ),
            Arg(
                "--ranking",
                dest="ranking",
                action="store_true",
                help="Also rank the measured edits, in the selected metric. OFF by default: it is the "
                "widest walk here — everything else reads one round-0 document per campaign, while this "
                "opens every round of every campaign selected.",
            ),
            Arg(
                "--top",
                dest="top",
                type=int,
                default=10,
                help="Ranking rows to print (default 10). The full read is always in --json.",
            ),
        ),
    ),
    ReadKind.HEAD_TO_HEAD_PRICE: ReadVerb(
        "price-head-to-head",
        help="Price a planned head-to-head before it is minted: every budget point, arm and "
        "replicate a plan file declares, in dollars, calls and wall clock, at the cell price the "
        "archive measured on this bank and its models and each optimizer's measured rounds, then "
        "print the one command that mints them. No LLM call, zero spend.",
        args=(
            Arg(
                "plan",
                type=Path,
                help="A head-to-head plan (YAML, `HeadToHeadPlan`), e.g. "
                "paper/plans/comparability.yaml.",
            ),
        ),
    ),
    ReadKind.HIERARCHY: ReadVerb(
        "cycles",
        help="Every cycle of every active campaign you own that loads (`--lifecycle` for the "
        "others), with its run state (`run_phase`) — derived at each read and written to "
        "no file, so this is where a terminal reads which runs are live, then each head-to-head's "
        "arms by key. Read-only, zero spend.",
        args=(
            Arg("--campaign", default=None, help="Only this campaign's cycles."),
            Arg("--attached", action="store_true", help="Only cycles a producer process holds."),
            Arg(
                "--lifecycle",
                choices=get_args(ListingLifecycle.__value__),
                default=None,
                help="Which campaigns: 'active' (unset), 'archived', 'deleted', 'unstarted' "
                "(the open check-ins) or 'all'.",
            ),
            Arg(
                "--inside",
                dest="descend",
                default=None,
                metavar="CAMPAIGN::CYCLE[~…]",
                help="List an L4 inner run's cycles instead: the sandbox chain it lives in, one hop per "
                "level, same codec as the API's '?descend=' and `evidence`'s ';in='. The only verb that "
                "takes it — every run-control verb acts on the outer run, and `verify` / `evidence` "
                "address an inner searchpoint through their subject.",
            ),
        ),
    ),
    ReadKind.CYCLE_EXPORT: ReadVerb(
        "export",
        help="One reading of a cycle, chosen by what you do with it next — the same tiers the "
        "webapp's copy and download offer and `GET …/cycles/{id}/export?tier=` serves. `chat` and "
        "`report` print text to paste; `deploy` prints `export.json`; `notebook` and `package` "
        "write a folder. Read-only, zero spend.",
        args=(
            ACTIVE_CAMPAIGN,
            ACTIVE_CYCLE,
            Arg(
                "--tier",
                required=True,
                choices=get_args(ExportTier.__value__),
                help="; ".join(f"{tier}: {info.label}" for tier, info in EXPORT_TIER_INFO.items()),
            ),
            Arg(
                "--out",
                type=Path,
                default=None,
                metavar="DIR",
                help="Write the files under DIR/<name>/ (default: print a one-file tier, and write "
                "a several-file tier under ./<name>/).",
            ),
        ),
    ),
    ReadKind.CYCLE_DASHBOARD: ReadVerb(
        "dashboard",
        help="One cycle's live dashboard, the body `GET …/cycles/{id}/dashboard` serves every "
        "door: its run phase (derived at each read, not the file's `declared_phase`), why it is "
        "paused, the verb its admission offers, its rounds and spend. `--json` prints the body. "
        "Read-only, zero spend.",
        args=(
            ACTIVE_CAMPAIGN,
            ACTIVE_CYCLE,
            Arg(
                "--at",
                type=int,
                default=None,
                help="A line of the cycle's own ledger: the state then.",
            ),
        ),
    ),
    ReadKind.COMMAND: ReadVerb(
        "command",
        help="Where one command you sent stands, by the id its door answered: running, done, "
        "refused, or each job a launch launched. Read-only, zero spend.",
        args=(Arg("command_id", help="The command's id, as `--json` or its door answered it."),),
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
