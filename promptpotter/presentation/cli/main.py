"""The parser, every verb's row and the dispatch. Imports no ``promptpotter.application`` module and no verb's: a
handler is NAMED and ``main()`` imports the one it dispatches, so ``--help`` and an argument error load no verb and no
use case. A terminal launch is a ``CommandRecord`` like the browser's."""

import argparse
import asyncio
import contextlib
import dataclasses
import importlib
import json
import sys
from collections.abc import Callable, Coroutine, Iterable, Mapping
from enum import StrEnum
from pathlib import Path
from types import UnionType
from typing import Annotated, Any, Literal, NamedTuple, TypeAliasType, Union, cast, get_args, get_origin

from pydantic import BaseModel
from pydantic.fields import FieldInfo

from promptpotter.config.settings import settings
from promptpotter.domain.campaign import ArmName
from promptpotter.domain.command_kinds import CommandKind, ReadKind
from promptpotter.domain.command_payloads import (
    ARM_GRAMMAR,
    PAYLOAD_MODELS,
    ROOT_GRAMMAR,
    SET_GRAMMAR,
    ArchiveMode,
    CampaignAddressed,
    CliSpelled,
    CommandAddressed,
    CommandPayload,
    CompactArchivePayload,
    CycleAddressed,
    ForkCyclePayload,
    LaunchPayload,
    LookaheadAbreast,
    LookaheadCells,
    LookaheadPress,
    MintCampaignPayload,
    StartCheckinPayload,
    StartRunPayload,
    VerifyCandidatePayload,
)
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.phases import StopOutcome
from promptpotter.domain.read_inputs import (
    CycleDashboardInput,
    CycleExportInput,
    DatasetCellsInput,
    EvidenceInput,
    HeadToHeadPriceInput,
    HierarchyInput,
)
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_mode import OnDivergence
from promptpotter.domain.scoring import COLD_PIPELINE_KEYS
from promptpotter.domain.spend import Budget
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import OperatorInputError, PayloadInvalidError, PotterError
from promptpotter.shared.named_rows import imported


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
        help="Every cycle of every active campaign you own that loads (`--lifecycle` for the others), with its run "
        "state (`run_phase`) — derived at each read and written to no file, so this is where a terminal reads which "
        "runs are live, then each head-to-head's arms by key. Read-only, zero spend.",
        fields=HierarchyInput,
    ),
    ReadKind.CYCLE_EXPORT: ReadVerb(
        "export",
        help="One reading of a cycle, chosen by what you do with it next — the same tiers the webapp's copy and "
        "download offer and `GET /cycles/{address}/export?tier=` serves. `chat` and `report` print text to paste; `deploy` "
        "prints `export.json`; `notebook` and `package` write a folder. Read-only, zero spend.",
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
        help="One cycle's live dashboard, the body `GET /cycles/{address}/dashboard` serves every door: its run phase "
        "(derived at each read, not the file's `declared_phase`), why it is paused, the verb its admission offers, its "
        "rounds and spend. `--json` prints the body. Read-only, zero spend.",
        fields=CycleDashboardInput,
    ),
    ReadKind.DATASET_CELLS: ReadVerb(
        "measurement-log",
        help="A dataset's measurement log, the body `GET /datasets/{name}/cells` serves every door: its samples "
        "ranked hardest first, each measurement graded under the campaign that bought it, the ungraded counted and "
        "an unreadable campaign named. `--json` prints the body. Read-only, zero spend.",
        fields=DatasetCellsInput,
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


class Entry(StrEnum):
    """What a verb does with the data root before its handler runs."""

    # Lands the root under this code's record schema: every verb that writes.
    LANDS = "lands"
    # Refuses a root this code has not landed (`land-data` names the remedy), never landing it: a read verb.
    READS = "reads"
    # Touches the root as it stands: a verb a deploy runs beside the landing, under code the root may not be landed for.
    AS_IS = "as_is"


@dataclasses.dataclass(frozen=True)
class Verb:
    name: str
    handler: str
    help: str
    args: tuple[Arg, ...] = ()
    # A read verb's row, which names its renderer; its handler is `reads:cmd_read`.
    read: ReadKind | None = None
    # Per payload field of a kind naming this verb, no `Arg` carrying its flag: how the terminal
    # carries it instead (`_unsaid`, checked at import).
    unspelled: Mapping[str, str] = dataclasses.field(default_factory=dict)
    # A written verb dispatching no kind: why no other door carries it.
    terminal_only: str = ""
    entry: Entry = Entry.LANDS
    # Listed by a bare `promptpotter` before any campaign is active, by its help's first sentence.
    welcome: bool = False


GLOBAL_ARGS = (
    Arg(
        "--tenant",
        default=None,
        help=(
            "Tenant partition under .promptpotter/projects/. Unset → the account HOST_ADMIN_EMAIL declares, once it "
            "signed in, else 'default'. Pass a slug to override."
        ),
    ),
    Arg("-v", "--verbose", action="store_true", help="Verbose logs (timestamps, module tags, every INFO line)"),
    Arg(
        "--json",
        action="store_true",
        dest="json_output",
        help="Emit machine-readable JSON instead of human-formatted text",
    ),
)

NO_WAIT = Arg(
    "--no-wait", action="store_true", help="Refuse instead of waiting when every run slot on the machine is taken."
)

STEP_ROUNDS = Arg(
    "--step-rounds",
    dest="step_rounds",
    type=int,
    default=None,
    metavar="N",
    help="Run N rounds (0-100; 0 pauses before round 1 closes), then pause the cycle as "
    "`stepped` — a step, not a budget stop (contrast `--max-rounds`).",
)


def _budget_axis(axis: str, cast: Callable[[str], float]) -> Callable[[str], Budget]:
    """A one-axis Budget, `unbounded` its lift as on every wire; a refusal is the model's, in the
    words REST's body refuses the same text in."""

    def parse(raw: str) -> Budget:
        try:
            value: object = UNBOUNDED if raw.strip() == UNBOUNDED else cast(raw)
        except ValueError:
            value = raw
        try:
            return OperatorInputError.validating(Budget, {axis: value})
        except PayloadInvalidError as refused:
            raise argparse.ArgumentTypeError(refused.message) from refused

    return parse


# Each axis's flag, said by its `Budget` field: its count's type and metavar.
BUDGET_AXES = tuple(
    Arg(
        CommandPayload.cli_spelling(f"budget.{axis}"),
        type=_budget_axis(axis, count),
        metavar=f"{unit}|{UNBOUNDED}",
        help=f"{Budget.model_fields[axis].description} `{UNBOUNDED}` lifts it. Omit to leave it as it stands.",
    )
    for axis, count, unit in (
        ("usd", float, "USD"),
        ("tokens", int, "N"),
        ("rounds", int, "N"),
        ("wall_clock_s", float, "S"),
    )
)


def _cells_arg(raw: str) -> int | str:
    """A count, or the word `LookaheadCells` or `LookaheadAbreast` names; the payload refuses any other."""
    return int(raw) if raw.isdigit() else raw


# The launch's `LookaheadPress`, each flag said by its field; an unsaid one is left to the model.
LOOKAHEAD_ARGS = tuple(
    Arg(
        LaunchPayload.cli_spelling(f"lookahead.{name}"),
        dest=f"lookahead_{name}",
        default=None,
        help=LookaheadPress.model_fields[name].description,
        **spec,
    )
    for name, spec in (
        ("cells", {"type": _cells_arg, "metavar": "N|max"}),
        ("abreast", {"type": _cells_arg, "metavar": "N|all"}),
        ("auto", {"action": "store_true"}),
    )
)


def lookahead_from_args(args: argparse.Namespace) -> LookaheadPress | None:
    """The launch's look-ahead as its payload carries it, refused as every door refuses one."""
    cells, abreast, auto = args.lookahead_cells, args.lookahead_abreast, args.lookahead_auto
    if cells is None:
        if auto or abreast is not None:
            raise OperatorInputError("--abreast and --every-round ride a depth: name it with --lookahead N|max.")
        return None
    press = {"cells": cells, "auto": bool(auto)}
    return OperatorInputError.validating(LookaheadPress, press if abreast is None else {**press, "abreast": abreast})


# A cycle's address, the active one's where a terminal names none (`cycle_target`).
ACTIVE_CAMPAIGN = Arg(
    CycleAddressed.cli_spelling("campaign_id"),
    default="",
    help="Campaign id, 6-hex suffix, or unambiguous prefix (default: the active one).",
)
ACTIVE_CYCLE = Arg(CycleAddressed.cli_spelling("cycle_id"), default="", help="Cycle id (default: the active one).")


def _declare(parser: argparse.ArgumentParser, args: Iterable[Arg]) -> None:
    for arg in args:
        parser.add_argument(*arg.flags, **arg.spec)


def build_parser(verbs: Iterable[Verb]) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m promptpotter",
        description=f"{settings.BRAND_SHORT_NAME} optimization CLI. Bare invocation runs `resume` (continue the active "
        "session). `new [DATASET|FILE]` mints a fresh campaign — from a dataset name or a raw file it ingests + "
        "origin-resolves. Reads happen by opening the artifact tree (campaigns/{campaign_id}/) directly.",
    )
    _declare(parser, GLOBAL_ARGS)
    # A global reads after the verb too; unsaid there, it leaves the one said before it.
    after = tuple(Arg(*arg.flags, **{**arg.spec, "default": argparse.SUPPRESS}) for arg in GLOBAL_ARGS)
    sub = parser.add_subparsers(dest="command", required=False)
    for verb in verbs:
        verb_parser = sub.add_parser(verb.name, help=verb.help, description=verb.help)
        _declare(verb_parser, (*after, *verb.args))
    return parser


def budget_from_args(args: argparse.Namespace) -> Budget:
    """Names only the axes a flag gave: an omitted one is left to the layers beneath."""
    given = (getattr(args, arg.dest) for arg in BUDGET_AXES)
    return Budget().over(*(axis for axis in given if axis is not None))


def _int_list_arg(raw: str) -> list[int]:
    try:
        return [int(part) for part in raw.split(",") if part.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected indices like `0,2`, got {raw!r}") from exc


def _switch_arg(raw: str) -> bool:
    if raw not in ("on", "off"):
        raise argparse.ArgumentTypeError(f"expected `on` or `off`, got {raw!r}")
    return raw == "on"


def _name_arg(raw: str) -> str | None:
    return None if raw == "null" else raw


def _field_args(model: type[CliSpelled], name: str, field: FieldInfo) -> tuple[Arg, ...]:
    annotation: Any = field.annotation
    # A `type` alias is spelled by what it stands for.
    while isinstance(annotation, TypeAliasType):
        annotation = annotation.__value__
    if annotation is Budget:
        return BUDGET_AXES
    spelled = model.cli_spelling(name)
    spec: dict[str, Any] = {"help": field.description}
    # Never `is bool`: past a final class, mypy narrows `type[Any]` away and drops every later arm.
    if isinstance(annotation, type) and issubclass(annotation, bool):
        return (Arg(spelled, dest=name, action="store_true", **spec),)
    if annotation == LookaheadCells.__value__:
        spec |= {"type": _cells_arg, "metavar": "N|max"}
    elif annotation == LookaheadAbreast.__value__:
        spec |= {"type": _cells_arg, "metavar": "N|all"}
    elif annotation == ArmName | None:
        spec |= {"type": _name_arg, "metavar": "NAME|null"}
    elif annotation == bool | None:
        spec |= {"type": _switch_arg, "metavar": "on|off"}
    else:
        # An optional value is spelled as the value, an `Annotated` one as what it annotates.
        while get_origin(annotation) in (Union, UnionType, Annotated) or isinstance(annotation, TypeAliasType):
            if isinstance(annotation, TypeAliasType):
                annotation = annotation.__value__
            else:
                annotation = next(a for a in get_args(annotation) if a is not type(None))
        if get_origin(annotation) is Literal:
            spec["choices"] = get_args(annotation)
        elif annotation is int:
            spec["type"] = int
        elif isinstance(annotation, type) and issubclass(annotation, BaseModel):
            spec |= {"type": Path, "metavar": "FILE.YAML"}
        elif get_origin(annotation) is list:
            (item,) = get_args(annotation)
            if item is str:
                spec["action"] = "append"
            elif isinstance(item, type) and issubclass(item, BaseModel):
                spec |= {"type": Path, "metavar": "FILE.YAML"}
            else:
                spec |= {"type": _int_list_arg, "metavar": "0,2"}
        elif annotation is not str:
            raise TypeError(f"`{name}` has no terminal spelling: {annotation}")
    if spelled.startswith("-"):
        held = {"required": True} if field.is_required() else {"default": argparse.SUPPRESS}
        return (Arg(spelled, dest=name, **held, **spec),)
    if annotation is str and not any(getattr(m, "min_length", 0) for m in field.metadata):
        # `''` is a value here, and PowerShell drops an empty argument before argparse sees it.
        return (Arg(spelled, nargs="?", default="", **spec),)
    return (Arg(spelled, **spec),)


def _model_args(model: type[CliSpelled], *skip: str) -> tuple[Arg, ...]:
    """The arguments spelling *model*'s fields but *skip*, each said by its description."""
    return tuple(
        arg for name, field in model.model_fields.items() if name not in skip for arg in _field_args(model, name, field)
    )


def _addressed(model: type[CliSpelled], *, implied: bool = True) -> tuple[Arg, ...]:
    """*model*'s arguments, a cycle's address as the terminal names one: the active cycle's
    unless not *implied*."""
    if not issubclass(model, CycleAddressed):
        return _model_args(model)
    cycle = ACTIVE_CYCLE if implied else Arg(*ACTIVE_CYCLE.flags, required=True)
    return (ACTIVE_CAMPAIGN, cycle, *_model_args(model, *CycleAddressed.model_fields))


_WRITTEN_VERBS: tuple[Verb, ...] = (
    Verb(
        "new",
        "cli.commands.launch:cmd_new",
        welcome=True,
        unspelled={
            "filename": "the FILE positional: its name",
            "blob": "the FILE positional: its bytes",
            "patch": "`--set`, `--slug` and `--task-*`, folded into one patch",
            "optimization": "`--set KNOB=VALUE`, folded per knob",
            "campaign_config": "`--config FILE`'s `campaign` section",
            "head_to_head": "the `head-to-head` verb mints one; a FILE form launches one campaign",
            "dataset_split": "`--set config.dataset_split.bench=N`, folded per count",
            "rerun": "a FILE form buys only the turn its draft owes; the browser's re-run forces one",
        },
        help="Mint a fresh campaign from a dataset NAME or a raw FILE (CSV). A file is ingested, "
        "origin-resolved and committed as a tenant dataset, then run, as the web onboarding does.",
        args=(
            Arg("dataset", nargs="?", default=None, help="A dataset name, or a path to a raw file."),
            Arg(
                "--config", default=None, help="A definition file whose `campaign` section replaces the dataset's own."
            ),
            Arg(
                StartCheckinPayload.cli_spelling("draft_id"),
                default=None,
                metavar="ID",
                help="A kept check-in (`open-dataset-draft`, `open-origin-draft`, a FILE form's) "
                "to edit by `--set`, resolve and start, in place of a NAME or FILE.",
            ),
            Arg("--task-file", default=None, help="Override the dataset's task.md"),
            Arg("--task-text", default=None, help="Override the dataset's task.md inline"),
            Arg(
                "--slug",
                default=None,
                help="(file form) Dataset slug under projects/{tenant}/datasets/ (default: derived from the filename).",
            ),
            Arg(
                "--set",
                dest="sets",
                action="append",
                default=[],
                metavar=SET_GRAMMAR,
                help="Repeatable. PATH is a check-in edit's own dotted path (`EditDraftPatch`). Both forms take the "
                "campaign knobs — `--set config.optimization.optimizer=capo`, `--set "
                "config.optimization.nodes.<node>.config.<knob>=VALUE` — and the split — `--set "
                "config.dataset_split.bench=N`, rows held out of every search; a launch's bound is `--max-*`'s. The file form "
                "also confirms an origin field or an evaluator part, e.g. `--set raw_task_description='map names to "
                "codes'`, `--set column_query=input` or `--set "
                "config.evaluator.fitness='clamp(em_match(predicted, ground_truth))'`, applied before the resolver runs.",
            ),
            Arg(
                MintCampaignPayload.cli_spelling("roots"),
                dest="roots",
                action="append",
                default=[],
                metavar=ROOT_GRAMMAR,
                help="Repeatable, one per root: its name in its campaign, the campaign or candidate it starts from "
                "(the dataset's origin where none is named), and what it lays over that — `--root b:from=ADDRESS`, "
                "`--root capo:config_overrides.optimizer=capo`. One root from another with nothing laid is that root "
                "again on its next draw; two or more are one comparison, admitted together or not at all.",
            ),
            Arg(
                MintCampaignPayload.cli_spelling("into"),
                default=None,
                metavar="NAME",
                help="The campaign the roots join. Without it a copy joins its source's, and other roots a new one.",
            ),
            Arg(
                "--preview", action="store_true", help="Say what this start costs or why it is refused; start nothing."
            ),
            STEP_ROUNDS,
            NO_WAIT,
            *BUDGET_AXES,
            *LOOKAHEAD_ARGS,
        ),
    ),
    Verb(
        "head-to-head",
        "cli.commands.launch:cmd_head_to_head",
        unspelled={"campaign_config": "a terminal's arms run their dataset's own declaration; a host's state theirs"},
        help="Mint the arms of one controlled head-to-head on a dataset NAME in one act, each a campaign on the same "
        "origin and bench set that searches prompts alone, and run them side by side, each in its own process, until "
        "every arm ends. Every arm is planned, priced on the budget axes below (each arm's own) and admitted before "
        "any is minted: a refused arm leaves none behind. An id already declared takes these as further arms, each "
        "graded on its bench set. `evidence` reads the result, and says what was not controlled.",
        args=(
            Arg("dataset", help="The dataset name every arm runs on."),
            Arg(
                "--head-to-head",
                required=True,
                metavar="ID",
                help="The head-to-head's id: letters, digits, '-' and '_'.",
            ),
            Arg(
                "--arm",
                dest="arms",
                action="append",
                required=True,
                metavar=ARM_GRAMMAR,
                help="Repeatable, one per arm: its key, the optimizer it runs, and that "
                "optimizer's knobs by their dotted path under `new --set`'s "
                "`config.optimization` — `--arm capo=capo "
                "--arm capo-b5=capo,nodes.<node>.config.max_blocks=5`; an arm on an earlier arm's "
                "treatment, this act's or a standing one's, is its next replicate, on its own seed. No `halt_at_fitness`: every arm runs the budget below to its end.",
            ),
            *BUDGET_AXES,
        ),
    ),
    Verb(
        "resume",
        "cli.commands.launch:cmd_resume",
        welcome=True,
        unspelled={
            "keep_rounds": "`--rewind` keeps them, a bare `--steer` does not",
            "start.came_from": "a root's alone, filed by its mint",
            "start.pipeline_overlay": "`--steer NODE.PARAM=VALUE`, folded per node",
            "start.origin_prompts": "a terminal fork edits no prompt; the browser's steer-fork does",
            "start.snippet_versions": "a terminal fork edits no prompt, so it versions no snippet",
            "start.config_overrides": "a fork's caps are its parent's remainder; `--max-*` bound it",
            "start.node_narrowing": "a terminal fork narrows no node; the browser's steer-fork does",
            "candidate_id": "a terminal fork starts from a round's line, never a named candidate",
        },
        help="Continue the active campaign. Bare `resume` picks up where it "
        "left off; flags handle rewind and divergence.",
        args=(
            ACTIVE_CAMPAIGN,
            ACTIVE_CYCLE,
            Arg(
                StartRunPayload.cli_spelling("mode.from_round"),
                dest="resume_from_round",
                type=int,
                default=None,
                metavar="ROUND",
                help="Resume after round N (archives rounds > N, reloads trial_N). "
                "Omit to pick up from the latest completed round.",
            ),
            Arg(
                "--on-divergence",
                choices=[o.value for o in OnDivergence],
                default=OnDivergence.HALT.value,
                help="Where the replay departs the record: `halt` (the default), `accept` it and "
                "run on, or `fork` a sibling cycle at the divergent round and run that.",
            ),
            Arg(
                ForkCyclePayload.cli_spelling("round"),
                dest="rewind_to_round",
                type=int,
                default=None,
                metavar="ROUND",
                help="Mint a sibling cycle at ROUND (OPERATOR_REWIND trigger), so the latest "
                "launch is the fork, and start optimization on it. Parent cycle is "
                "preserved intact. Contrast with `--from N` which rewinds in place.",
            ),
            Arg(
                ForkCyclePayload.cli_spelling("reason"),
                dest="rewind_reason",
                type=str,
                default="",
                metavar="STR",
                help="One-line audit-trail reason recorded on the OPERATOR_REWIND fork; "
                "ignored unless `--rewind ROUND` is set.",
            ),
            Arg(
                "--steer",
                dest="steer",
                action="append",
                default=None,
                metavar="NODE.PARAM=VALUE",
                help="Mint an operator-steered fork whose seed overlay sets one node param "
                "(repeatable) — any key the served node-config rows carry: "
                "`--steer llm_only.model=gpt-5`, `--steer llm_only.temperature=0.2`, "
                '`--steer llm_only.output_schema=\'{"type":"object",...}\'`. A value is read '
                "in the param's declared type, so a number, bool or object is spelled as JSON. "
                "Steering a node to a gateway or to a model it does not permit is a babysit act: "
                "it requires the `campaign.babysit` capability and caps the fork's cells at grade B.",
            ),
            STEP_ROUNDS,
            NO_WAIT,
            *BUDGET_AXES,
            *LOOKAHEAD_ARGS,
        ),
    ),
    Verb(
        "ab",
        "cli.commands.measure:cmd_ab",
        terminal_only="it replays recorded decisions under the engine this checkout runs, which no server door holds",
        welcome=True,
        help="Re-derive a campaign's decisions under the current engine. A deterministic A/B "
        "replay of the active campaign, or --campaign: re-derive every recorded decision (winner / eliminations / L2-L3 triggers) under "
        "the CURRENT engine + evaluator, and report where the change stops carrying over — "
        "which branches survive it and where a fork is needed. Zero LLM calls — run a "
        "cycle under one engine/evaluator, then `ab` under another to diff.",
        args=(ACTIVE_CAMPAIGN, ACTIVE_CYCLE),
    ),
    Verb(
        "reset",
        "cli.commands.writes:cmd_reset",
        terminal_only="it drops run data under the operator's own hand, which no tenant door may",
        entry=Entry.AS_IS,
        help="Drop the selected tenant's run data and every file no row of `infrastructure/data_root.py` names; keep "
        "survivors (who an account is, its keys, the install's config) and the caches; what it was granted and charged "
        "is run data (decisions § 0011), so the next `new` hits cache. It loads nothing first: run data that no "
        "longer loads is what it drops. Refused, exit 3, while a run in reach is live or a draft is held, and where a "
        "landing step is pending or newer code landed the root: after a reshape, `land-data --reset` is the escape "
        "hatch.",
        args=(
            Arg(
                "--all-tenants",
                dest="all_tenants",
                action="store_true",
                help="Reset the whole data root: every tenant, every inner tree and the install's "
                "own run data (default: only the tenant named by --tenant and its inner trees).",
            ),
            Arg(
                "--yes", action="store_true", help="Skip the y/N confirmation prompt. Required for non-interactive use."
            ),
            Arg(
                "--dry-run",
                dest="dry_run",
                action="store_true",
                help="List the paths that would be removed; touch nothing. Recommended first run.",
            ),
        ),
    ),
    Verb(
        "verify",
        "cli.commands.measure:cmd_verify",
        welcome=True,
        unspelled={"candidate_id": "the SUBJECT positional's last part, beside its campaign and cycle"},
        help="Re-score one campaign candidate on search cells it has never met. It banks the pass on its cycle's "
        "ledger. Use to doublecheck whether a confidence-locked candidate's verdict generalises beyond the round's "
        "leader-locked sample budget. Moves no round and no election.",
        args=(
            Arg(
                "subject",
                help="The searchpoint, as `evidence` addresses one: "
                "'candidate:<campaign>/<cycle>/r<round>/<candidate_id>', with ';in=<c::y~…>' for an L4 inner "
                "cycle. The id is the key of its row in the round file's `arms`.",
            ),
            *_model_args(VerifyCandidatePayload, *CycleAddressed.model_fields, "candidate_id"),
        ),
    ),
    Verb(
        "reindex",
        "cli.commands.writes:cmd_reindex",
        terminal_only="disk repair of the data root this process opens",
        help="Rebuild the measurement index (measurements/index.jsonl) from the detail "
        "files, dropping index rows no detail file stands behind. The index is derived, so this "
        "loses nothing — use after a crash mid-append. Refuses while any cycle can still append. "
        "Dry-run by default: names what it would index, writes nothing. Pure disk work, zero spend.",
        args=(Arg("--apply", action="store_true", help="Write (default: report only)."),),
    ),
    Verb(
        "compact-archive",
        "cli.commands.writes:cmd_compact_archive",
        terminal_only="`inventory` reads the archive's disk across every tenant, which no kind's mode carries",
        help="Count what the archive holds (`inventory`), move the fields nothing reads out of candidate measurement "
        "rows into a gzip cold store beside them (`compact`), put them back (`restore`), delete the store "
        "(`purge-cold`), or delete one dataset's answers (`reclaim`, which needs --dataset). `inventory` writes "
        "nothing and refuses nothing: runs, cells, bytes and replay rate by dataset, run-label family and age, plus "
        "the index rows carrying no detail file, which is what makes every other count an upper bound. It is what a "
        "reclaim is sized against, so it is taken BEFORE a bulk delete — the delete destroys its own evidence. A "
        "measurement row is paid LLM spend, so `compact` never drops a field — it moves pipeline_data's "
        + ", ".join(f"`{key}`" for key in sorted(COLD_PIPELINE_KEYS))
        + ", and stamps the "
        "run header with what left. Only `panel` runs (a candidate's own walk) are touched: `origin` and `parent` "
        "serve the overwhelming majority of cache replays. Refuses while any cycle can still append. Dry-run by "
        "default; `purge-cold --apply` and `reclaim --apply` are the irreversible steps. Pure disk work, zero spend.",
        args=(
            Arg("mode", choices=["inventory", *get_args(ArchiveMode.__value__)], help="Which step to run."),
            *_model_args(CompactArchivePayload, "mode"),
        ),
    ),
    Verb(
        "held-out",
        "cli.commands.measure:cmd_held_out",
        welcome=True,
        help="Grade the campaign's origin and its selection on the held-out bench rows and bank the headline. It is "
        "the pass a `bench_trigger: manual` campaign (the default) sends only when asked, on the cycle holding its "
        "line. Reuses a pass the line already holds; refuses a line with a run in flight, a split holding nothing out "
        "and a selection already graded — the served status's own answer (the cycle's `facts.bench`). Spends: "
        "two passes over the bench rows.",
        args=(ACTIVE_CAMPAIGN,),
    ),
    Verb(
        "deploy-wait",
        "cli.commands.reads:cmd_deploy_wait",
        terminal_only="a deploy's question on this box, before its checkout moves",
        entry=Entry.AS_IS,
        help="Whether a deploy may go on: reads the target's `landing_key.json` on stdin. Prints `clear` and the "
        "deploy lock's path where the target lands under this code's key or no run holds spend, else one `held …` "
        "line per run a landing would rewrite under. Writes nothing but a missing jobs dir. Zero spend.",
    ),
    Verb(
        "land-data",
        "cli.commands.writes:cmd_land_data",
        terminal_only="a landing's one write to the data root, under the code it lands",
        entry=Entry.AS_IS,
        help="A landing's one write to the data root, under THIS code: load every file under the data root as its row "
        "of `infrastructure/data_root.py` shapes it, and drop each cache file that no longer loads only if nothing "
        "refuses. A file no row names, or a survivor or run file that does not load, refuses: exit 3, nothing written "
        "(exit 4 past the pending steps it wrote). Zero spend.",
        args=(
            Arg(
                "--reset",
                action="store_true",
                help="Also drop every account's run data, as `reset --all-tenants` does, before any pending step "
                "walks, so no step reads what it drops; a file no row names still refuses; refused while a run is live.",
            ),
            Arg(
                "--dry-run",
                dest="dry_run",
                action="store_true",
                help="Print what the landing would write, drop and refuse; write nothing.",
            ),
        ),
    ),
    Verb(
        "trail",
        "cli.commands.reads:cmd_trail",
        terminal_only="the operator's audit read across accounts, outside every tenant's door",
        entry=Entry.READS,
        help="What an account did, oldest first, in UTC: its sign-ins, its consent, every upload, every attempt "
        "the server refused and every command, the terminal's own included. Bare, this tenant's; "
        "with an EMAIL, every account on the box that carries it. Read-only, zero spend.",
        args=(Arg("email", nargs="?", default="", help="An account's email address."),),
    ),
    Verb(
        "offer-extras",
        "cli.commands.writes:cmd_offer_extras",
        terminal_only="what the deploy script installs, read before any server runs",
        entry=Entry.AS_IS,
        help="The pyproject extras the datasets this deployment offers (DATASET_OFFER) need to "
        "fetch their samples, one per line — what `deploy-linux/update.sh` installs. Writes nothing but a missing data root.",
    ),
    Verb(
        "health",
        "cli.commands.reads:cmd_health",
        terminal_only="the box's own probe of what it answers for",
        help="Check everything this box answers for — each remote backend, each configured "
        "sign-in provider — one line each, led by held / broken / unverified; exits 1 on a broken "
        "one. A change of state is recorded and told to the admin bot. Network only, zero LLM spend.",
    ),
    Verb(
        "mcp",
        "mcp.server:cmd_mcp",
        terminal_only="it is the host door, over this terminal's stdio",
        help="Serve this workspace to a local host assistant over MCP stdio: every command and read as a tool, "
        "the check-in as a prompt — each call as this terminal's own principal. "
        "Runs until the host closes stdin. Needs the `mcp` extra.",
    ),
    Verb(
        "pin-roster",
        "cli.commands.writes:cmd_pin_roster",
        terminal_only="the one fetch of Harbor's registry, written into the package's resources",
        help="Pin a published Harbor dataset's task roster into the harbor connector's resources "
        "(`harbor-roster.<dataset>@<version>.json`) — the ONE fetch of Harbor's registry, so no run ever dials it. "
        "Refuses to overwrite a pin the registry has since moved: a panel is never re-cut under the name it had; "
        "delete the file to re-cut on purpose. Needs the `harbor` extra. Network only, zero LLM spend.",
        args=(
            Arg("dataset", help="The dataset's registry name (`harbor dataset list`)."),
            Arg("version", help="Its published version — a pin names one, never 'latest'."),
        ),
    ),
)


def read_verb(read: ReadKind) -> Verb:
    """The read's terminal verb, its `READ_VERBS` row: its fields model's flags, then the renderer's."""
    said = READ_VERBS[read]
    fields = () if said.fields is None else _addressed(said.fields)
    args = (*fields, *said.args)
    return Verb(said.name, "cli.commands.reads:cmd_read", help=said.help, args=args, read=read, entry=Entry.READS)


def command_verb(kind: CommandKind) -> Verb:
    """The kind's payload model IS the verb: its docstring the help, its fields the arguments."""
    model = PAYLOAD_MODELS[kind]
    assert kind.cli_verb is not None
    return Verb(
        kind.cli_verb,
        "cli.commands.writes:cmd_command",
        help=" ".join((model.__doc__ or "").split()),
        args=_addressed(model, implied=kind.implied_target),
    )


def _paths(model: type[BaseModel], prefix: str = "") -> dict[str, FieldInfo]:
    """Each field by its dotted path, a nested model's own fields beside it."""
    paths: dict[str, FieldInfo] = {}
    for name, field in model.model_fields.items():
        paths[path := prefix + name] = field
        nested = field.annotation
        if isinstance(nested, type) and issubclass(nested, BaseModel) and nested is not Budget:
            paths |= _paths(nested, f"{path}.")
    return paths


def _unsaid(verb: Verb) -> list[str]:
    """What *verb* leaves unsaid: a payload field, nested ones too, with no `Arg` carrying the whole spelling its
    payload declares (`CommandPayload.cli_spelling`, a positional or a flag) or `unspelled` reason on it or a model
    holding it, or the reverse; so an act the terminal spells is an argument it takes."""
    if verb.read is not None:
        return []
    models = [PAYLOAD_MODELS[kind] for kind in CommandKind if kind.cli_verb == verb.name]
    if not models:
        return [] if verb.terminal_only else [f"`{verb.name}` dispatches no kind and says not why"]
    fields = {
        name: field
        for model in models
        for name, field in _paths(model).items()
        if name.split(".")[0] not in {*CampaignAddressed.model_fields, *CycleAddressed.model_fields}
    }
    taken = {flag for arg in verb.args for flag in arg.flags}
    spelled = {name for name in fields if any(m.cli_spelling(name) in taken for m in models)}
    budgets = {name for name, field in fields.items() if field.annotation is Budget}
    holders = {name.rpartition(".")[0] for name in fields}
    # An argument spells its whole field alone; a reason may name a model, holding its fields.
    unsaid = [
        f"`{verb.name}` spells no `{name}`"
        for name in sorted(fields.keys() - budgets - holders - spelled)
        if not any(".".join(name.split(".")[:n]) in verb.unspelled for n in range(1, name.count(".") + 2))
    ]
    if budgets and not set(BUDGET_AXES) <= set(verb.args):
        unsaid.append(f"`{verb.name}` takes a budget without `BUDGET_AXES`")
    unsaid += [
        f"`{verb.name}` says why it does not spell `{name}`, which it spells or no kind has"
        for name in sorted(verb.unspelled.keys() - (fields.keys() - spelled))
    ]
    return unsaid


if unsaid := [line for verb in _WRITTEN_VERBS for line in _unsaid(verb)]:
    raise TypeError("; ".join(unsaid))

_WRITTEN = {verb.name for verb in _WRITTEN_VERBS}
VERBS: tuple[Verb, ...] = (
    *_WRITTEN_VERBS,
    *(read_verb(read) for read in READ_VERBS),
    *(command_verb(k) for k in CommandKind if k.cli_verb and k.cli_verb not in _WRITTEN),
)


# Windows consoles default to cp1252 which can't print Unicode symbols.
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]


# A verb's handler and renderer are named under it: `mcp`'s lives with its server.
VERB_PACKAGE = "promptpotter.presentation"
COMMANDS: dict[str, str] = {verb.name: verb.handler for verb in VERBS}
_ENTRY = {verb.name: verb.entry for verb in VERBS}
_PARSER = build_parser(VERBS)


def verb_handler(verb: str) -> Callable[[argparse.Namespace], Coroutine[Any, Any, CommandResult]]:
    return cast(
        "Callable[[argparse.Namespace], Coroutine[Any, Any, CommandResult]]", imported(VERB_PACKAGE, COMMANDS[verb])
    )


# The verbs a person opens a session by, beside the welcome: each says a release worth taking on entry.
_SAYS_RELEASE = frozenset({"new", "resume"})


def _say_release() -> None:
    release = importlib.import_module("promptpotter.application.release_notice")
    if (line := release.entry_line()) is not None:
        print(line, file=sys.stderr)


def main() -> None:

    parser = _PARSER
    args = parser.parse_args()

    # Every verb's registries complete as the landing imports. Named as a string like the
    # handlers: `--help` loads no use case.
    landing = importlib.import_module("promptpotter.application.maintenance.landing")
    runner = asyncio.Runner()
    try:
        # The process's one open of its root; its refusal is this one catch's to say, as a verb's is.
        root = landing.entry_root()
        # Each verb is handed the account it opens on that root; bare `promptpotter` asks it for its latest launch.
        account = importlib.import_module("promptpotter.application.account")
        stores = importlib.import_module("promptpotter.infrastructure.store.stores")
        args.stores = stores.build_stores(account.registered_or_default_identity(root, args.tenant), root=root)
        if args.command is None:
            listing = importlib.import_module("promptpotter.application.cycle_addressing")
            if listing.latest_launch(args.stores) is None:
                listed = (
                    f"  promptpotter {verb.name:<9} {verb.help.split('. ', 1)[0].rstrip('.')}."
                    for verb in VERBS
                    if verb.welcome
                )
                print(
                    f"Welcome to {settings.BRAND_SHORT_NAME}.\n\nPick a verb to get started:",
                    *listed,
                    "\nRun `promptpotter <verb> --help` for per-verb options.",
                    f"Docs: {settings.BRAND_DOCS_URL}",
                    sep="\n",
                )
                _say_release()
                return
            # Appended to the ORIGINAL argv, so `resume`'s defaults populate without dropping the globals before the verb.
            args = parser.parse_args([*sys.argv[1:], "resume"])
        if args.command in _SAYS_RELEASE:
            _say_release()
        # A writer lands the root, a reader refuses one not landed, a deploy's verb takes it as it stands.
        match _ENTRY[args.command]:
            case Entry.LANDS:
                landing.land_at_entry(root, every_treatment=False)
            case Entry.READS:
                landing.read_entry(root)
            case Entry.AS_IS:
                pass
        # A launch verb's handler runs its preamble and THEN answers the coroutine: a preamble's
        # refusal is this one catch's to say, as the run's is.
        result = runner.run(verb_handler(args.command)(args))
    except PotterError as exc:
        runner.close()
        refused = Refusal.of(exc)
        if args.json_output:
            # One stream: the refusal is the answer, and stderr stays empty of it.
            print(json.dumps(refused.model_dump(mode="json")))
        else:
            said = cast(
                "Callable[[Refusal], str]", imported("promptpotter.application.views.render", "phase:refusal_text")
            )
            print(said(refused), file=sys.stderr)
        # A pause that reached a paid pass banked its cells, so it exits paused, as a run's does.
        stopped = cast(
            "type[PotterError]", imported("promptpotter.application.jobs.launcher", "admission:PassStoppedError")
        )
        sys.exit(StopOutcome.PAUSED.exit_code if isinstance(exc, stopped) else 1)
    except (KeyboardInterrupt, asyncio.CancelledError) as exc:
        # The cycle already finalized itself as PAUSED; closing a loop a second SIGINT stopped mid-unwind raises.
        with contextlib.suppress(RuntimeError, KeyboardInterrupt):
            runner.close()
        reason = f" — {exc}" if str(exc) else ""
        print(f"\nPaused{reason}. Completed work is saved.", file=sys.stderr)
        lines = cast(
            "Callable[[str], list[str]]", imported("promptpotter.application.commands", "dispatcher:interrupted_lines")
        )
        print("\n".join(lines(args.command)), file=sys.stderr)
        sys.exit(StopOutcome.PAUSED.exit_code)
    runner.close()
    if args.json_output or result.human is None:
        print(json.dumps(result.data, indent=2, default=str))
    elif result.human:
        # An empty one prints nothing: a verb whose stdout was a wire (`mcp`) leaves it clean.
        print(result.human)
    if result.exit_code:
        sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
