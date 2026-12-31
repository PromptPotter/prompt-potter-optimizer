"""The parser, every verb's row and the dispatch. Imports no ``promptpotter.application`` module and no verb's: a
handler is NAMED and ``main()`` imports the one it dispatches, so ``--help`` and an argument error load no verb and no
use case. A terminal launch is a ``CommandRecord`` like the browser's."""

import argparse
import asyncio
import contextlib
import dataclasses
import gc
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

from promptpotter.config.settings import APP_VERSION, settings
from promptpotter.domain.campaign import RootName
from promptpotter.domain.command_kinds import CommandKind, ReadKind
from promptpotter.domain.command_payloads import (
    PAYLOAD_MODELS,
    ROOT_GRAMMAR,
    SET_GRAMMAR,
    CampaignAddressed,
    CliSpelled,
    CommandPayload,
    CycleAddressed,
    DeleteAnswersPayload,
    HeldOutPayload,
    IngestUploadPayload,
    LaunchPayload,
    MintCampaignPayload,
    OpenForkDraftPayload,
    StartCheckinPayload,
    StartRunPayload,
    VerifyCandidatePayload,
)
from promptpotter.domain.draft_edit import LookaheadAbreast, LookaheadCells, LookaheadPress
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.phases import StopOutcome
from promptpotter.domain.read_inputs import (
    BulletinsInput,
    CommandInput,
    CycleDashboardInput,
    CycleExportInput,
    DatasetCellsInput,
    EvidenceInput,
    HierarchyInput,
    MachineStatusInput,
    ReadInput,
    TrailInput,
)
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_mode import OnDivergence
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import UPLOAD_READ_BYTES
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
    """Its help is its `fields` model's docstring and its flags that model's fields, each said by its description,
    then `args`: the keyword-only parameters of its renderer, which no wire carries."""

    name: str
    fields: type[ReadInput]
    args: tuple[Arg, ...] = ()
    handler: str = "cli.commands.reads:cmd_read"


READ_VERBS: dict[ReadKind, ReadVerb] = {
    ReadKind.EVIDENCE: ReadVerb("evidence", EvidenceInput),
    ReadKind.HIERARCHY: ReadVerb("cycles", HierarchyInput),
    ReadKind.CYCLE_EXPORT: ReadVerb(
        "export",
        CycleExportInput,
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
    ),
    ReadKind.CYCLE_DASHBOARD: ReadVerb("dashboard", CycleDashboardInput),
    ReadKind.DATASET_CELLS: ReadVerb("measurement-log", DatasetCellsInput),
    ReadKind.COMMAND: ReadVerb("command", CommandInput),
    ReadKind.BULLETINS: ReadVerb("bulletins", BulletinsInput),
    ReadKind.TRAIL: ReadVerb(
        "trail",
        TrailInput,
        args=(Arg("email", nargs="?", default="", help="Every account on the box carrying this address, instead."),),
        handler="cli.commands.reads:cmd_trail",
    ),
    ReadKind.MACHINE_STATUS: ReadVerb("machine-status", MachineStatusInput),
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


# What a terminal names a run by (`cycle_target`).
ADDRESS = Arg(
    CycleAddressed.cli_spelling("address"),
    nargs="?",
    default="",
    help="The run, as its page shows it: `campaign::cycle`, or a campaign alone for the cycle its line stands on; an L4 "
    "inner run's follows its owner's address and a `~`. Each id may be a prefix, or a campaign's 6-hex suffix "
    "(default: the latest launch).",
)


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
    parser.add_argument("--version", action="version", version=f"promptpotter {APP_VERSION}")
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
        return [int(part.strip().removeprefix("#")) for part in raw.split(",") if part.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected indices like `0,2`, got {raw!r}") from exc


def _switch_arg(raw: str) -> bool:
    if raw not in ("on", "off"):
        raise argparse.ArgumentTypeError(f"expected `on` or `off`, got {raw!r}")
    return raw == "on"


def bounded_read(path: Path) -> bytes:
    with path.open("rb") as fh:
        return fh.read(UPLOAD_READ_BYTES)


def _file_arg(raw: str) -> bytes:
    try:
        return bounded_read(Path(raw))
    except OSError as unread:
        raise argparse.ArgumentTypeError(f"not read: {unread}") from unread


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
    elif annotation == RootName | None:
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
        elif annotation is bytes:
            spec |= {"type": _file_arg, "metavar": "FILE"}
        elif isinstance(annotation, type) and issubclass(annotation, BaseModel):
            spec |= {"type": Path, "metavar": "FILE.YAML"}
        elif get_origin(annotation) is list:
            (item,) = get_args(annotation)
            if item is str:
                spec["action"] = "append"
            elif isinstance(item, type) and issubclass(item, BaseModel):
                spec |= {"type": Path, "metavar": "FILE.YAML"}
            else:
                spec |= {"action": "extend", "type": _int_list_arg, "metavar": "0,2"}
        elif annotation is not str:
            raise TypeError(f"`{name}` has no terminal spelling: {annotation}")
    if spelled.startswith("-"):
        held = {"required": True} if field.is_required() else {"default": argparse.SUPPRESS}
        return (Arg(spelled, dest=name, **held, **spec),)
    if not field.is_required():
        return (Arg(spelled, nargs="?", default=argparse.SUPPRESS, **spec),)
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
    """*model*'s arguments, a cycle's address the latest launch's where it is *implied* and left unsaid."""
    if not implied or not issubclass(model, CycleAddressed):
        return _model_args(model)
    return (ADDRESS, *_model_args(model, *CycleAddressed.model_fields))


_WRITTEN_VERBS: tuple[Verb, ...] = (
    Verb(
        "new",
        "cli.commands.launch:cmd_new",
        welcome=True,
        unspelled={
            "filename": "the FILE positional: its name",
            "blob": "the FILE positional: its bytes",
            "patch": "`--config`'s section, then `--set`, `--slug`, `--task-*` and the start's own flags",
            "rerun": "a FILE form buys only the turn its draft owes; the browser's re-run forces one",
            "payers": "the terminal prices and starts in one act; the browser's page stands between them",
        },
        help="Mint a fresh campaign from a dataset NAME or a raw FILE (CSV, JSON or Excel). A file is ingested, "
        "origin-resolved and committed as a tenant dataset, then run, as the web onboarding does.",
        args=(
            Arg("dataset", nargs="?", default=None, help="A dataset name, or a path to a raw file."),
            Arg(
                "--config",
                default=None,
                help="A definition file whose `campaign` section lies over the dataset's own, or on the check-in.",
            ),
            Arg(
                StartCheckinPayload.cli_spelling("draft_id"),
                default=None,
                metavar="ID",
                help="A kept check-in (`open-dataset-draft`, a FILE form's) to edit by `--set`, resolve and start, "
                "in place of a NAME or FILE.",
            ),
            Arg("--task-file", default=None, help="The task, in place of the dataset's task.md or a check-in's guess."),
            Arg("--task-text", default=None, help="The task, inline."),
            Arg(
                IngestUploadPayload.cli_spelling("files"),
                dest="files",
                action="append",
                default=[],
                metavar="PATH",
                help="Repeatable, on a check-in: another file its model reads beside the rows (notes, what each label "
                "means), any text or table. A prompt in use, and an answer's JSON schema, are taken as they stand.",
            ),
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
                help="Repeatable, laid over `--config`'s file. Both forms take any path of the campaign's config — `--set "
                "config.optimization.optimizer=capo`, `--set config.optimization.nodes.<node>.config.<knob>=VALUE`, "
                "`--set config.goal.right=0.9`, stop once the winner surely gets that share right, `--set "
                "config.goal.within_s=2`, an answer within 2 s, `--set config.goal.within_usd=0.0001`, one at $0.0001 or "
                "less, `--set config.goal.then=time`, time counts beside right answers and the price does not, "
                "`--set config.goal.more_right=20`, twice the price (or time) for 20 more right in 100, half of it for "
                "20 fewer (`null`: it decides between prompts as right alone), "
                "`--set config.dataset_split.bench=N`, rows held out of every search, `--set config.run_seed=N`, the "
                "seed that draws it, `--set config.pipeline_overlay.<node>.<param>=null` to clear the dataset's own; a "
                "launch's bound is `--max-*`'s. The file form also confirms an origin field, by a check-in edit's own "
                "path (`EditDraftPatch`), e.g. `--set raw_task_description='map names to codes'` or `--set "
                "column_query=input`, applied before the resolver runs; `--set connector=NAME` picks what answers its rows, "
                "and a wrong name lists the right ones.",
            ),
            Arg(
                MintCampaignPayload.cli_spelling("roots"),
                dest="roots",
                action="append",
                default=[],
                metavar=ROOT_GRAMMAR,
                help="Repeatable, one per root: its name in its campaign, the campaign or candidate it starts from "
                "(the dataset's or the check-in's origin where none is named), and what it lays over that — `--root "
                "b:from=ADDRESS`, `--root capo:config.optimization.optimizer=capo`; a text holding `,name=` goes in double quotes, as a "
                "JSON string. One root from another with nothing "
                "laid is that root again on its next draw; two or more are one comparison, admitted together or not at "
                "all, each run in its own process on the budget below, and read by `evidence`.",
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
        "resume",
        "cli.commands.launch:cmd_resume",
        welcome=True,
        unspelled={
            "keep_rounds": "`--rewind` keeps them, a bare `--set` does not",
            "start.came_from": "a root's alone, filed by its mint",
            "start.written": "who wrote its prompts, filed by its mint",
            "start.config": "`--set config.PATH=VALUE`, one patch",
            "start.origin_prompts": "a terminal fork edits no prompt; the browser's draft does",
            "candidate_id": "a terminal fork starts from a round's line, never a named candidate",
            "draft_id": "`resume` starts the draft it opened, or drops it",
            "payers": "the terminal prices and starts in one act; the browser's page stands between them",
        },
        help="Continue the active campaign. Bare `resume` picks up where it "
        "left off; flags handle rewind and divergence.",
        args=(
            ADDRESS,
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
                OpenForkDraftPayload.cli_spelling("round"),
                dest="rewind_to_round",
                type=int,
                default=None,
                metavar="ROUND",
                help="Mint a sibling cycle at ROUND (OPERATOR_REWIND trigger), so the latest "
                "launch is the fork, and start optimization on it. Parent cycle is "
                "preserved intact. Contrast with `--from N` which rewinds in place.",
            ),
            Arg(
                OpenForkDraftPayload.cli_spelling("reason"),
                dest="rewind_reason",
                type=str,
                default="",
                metavar="STR",
                help="One-line audit-trail reason recorded on the OPERATOR_REWIND fork; "
                "ignored unless `--rewind ROUND` is set.",
            ),
            Arg(
                "--set",
                dest="sets",
                action="append",
                default=[],
                metavar=SET_GRAMMAR,
                help="Repeatable: mint an operator-steered fork whose start lays PATH of its campaign's config — a node's "
                "value (any key the served node-config rows carry), a lock, an evaluator part, an optimizer's node: "
                "`--set config.pipeline_overlay.llm_only.model=gpt-5`, `--set "
                "config.pipeline_overlay.llm_only.temperature=0.2`, `--set "
                "config.optimizer_narrowing.llm_only.model.open=false`. A number, bool or object is spelled as JSON, "
                "and `null` clears a value, whichever layer set it. Steering a node to a gateway or to a model it does not permit is a hands-on act: "
                "it requires the `campaign.babysit` capability and caps the fork's cells at grade B.",
            ),
            Arg(
                "--keys",
                action="append",
                default=[],
                metavar="PLACE=KEY",
                help="Repeatable: the key it pays on from here, by provider or by part: `--keys openrouter=openrouter/team`, "
                "`--keys backend=openrouter/host`. Unset, it pays on those its campaign filed.",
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
        terminal_only="no read: the session it replays in files the dataset's bank and may claim the machine",
        welcome=True,
        help="Re-derive a campaign's decisions under the current engine. A deterministic A/B "
        "replay of the active campaign, or the one named: re-derive every recorded decision (winner / eliminations / L2-L3 triggers) under "
        "the CURRENT engine + evaluator, and report where the change stops carrying over — "
        "which branches survive it and where a fork is needed. Zero LLM calls — run a "
        "cycle under one engine/evaluator, then `ab` under another to diff.",
        args=(ADDRESS,),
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
                "'<campaign>::<cycle>/r<round>/<candidate_id>', an L4 inner cycle's opening on its owner's "
                "address and a '~'. The id is the key of its row in the round file's `arms`.",
            ),
            *_model_args(VerifyCandidatePayload, *CycleAddressed.model_fields, "candidate_id"),
        ),
    ),
    Verb(
        "delete-answers",
        "cli.commands.writes:cmd_delete_answers",
        help=f"{DeleteAnswersPayload.__doc__} Pure disk work, zero spend.",
        args=_model_args(DeleteAnswersPayload),
    ),
    Verb(
        "held-out",
        "cli.commands.measure:cmd_held_out",
        welcome=True,
        help="Run the final test: grade the campaign's origin and its selection on the held-out bench rows and bank the "
        "headline. A run sends it only when asked, by default, and says its price as it ends, each root of a "
        "comparison its own. Reuses a pass the line already holds; refuses a line with a run in flight, a split holding nothing out and a selection already graded — the served status's own answer "
        "(the cycle's `facts.bench`). Spends: two passes over the bench rows, none with `--skip`.",
        args=(
            Arg("campaign_id", nargs="?", default="", help="The campaign (default: the latest launch's)."),
            *_model_args(HeldOutPayload, "campaign_id"),
        ),
    ),
    Verb(
        "send-traces",
        "cli.commands.writes:cmd_send_traces",
        terminal_only="it sends the host account's runs off this install, which no tenant door may",
        entry=Entry.READS,
        help="Send finished runs to each viewer `TRACE_VIEWERS` names (langfuse, mlflow), as a run in flight sends itself: "
        "one campaign, or every campaign of the host account. What a viewer already holds is not sent again. Zero spend.",
        args=(Arg("campaign_id", nargs="?", default=None, help="One campaign (default: every campaign)."),),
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
        "deploy-starts",
        "cli.commands.reads:cmd_deploy_starts",
        terminal_only="a deploy's question on this box, before it restarts the app",
        entry=Entry.AS_IS,
        help="Whether the app starts on the data root under THIS code, as its own entry decides it: yes where this code "
        "landed it already, else where its landing refuses nothing and drops no paid answer. Exit 1 with the reason "
        "where it does not. Zero spend.",
    ),
    Verb(
        "land-data",
        "cli.commands.writes:cmd_land_data",
        terminal_only="a landing's one write to the data root, under the code it lands",
        entry=Entry.AS_IS,
        help="A landing's one write to the data root, under THIS code: load every file under the data root as its row "
        "of `infrastructure/data_root.py` shapes it, and only if nothing refuses drop each cached reply and banked "
        "answer that does not, counted with the dollars it states: paid for, so no process's start drops one, and "
        "each is bought again when next needed. A dataset that does not load stays as it is and starts nothing until "
        "it is edited. A run or an open check-in one file of which does not load is set aside whole, in its account's `older_runs/`: listed, "
        "deletable, read by nothing. Any other run file that does not load, and any file no row names, moves into the "
        "account's `.unnamed/`, or the root's own where it has none. A file no row names beside an account's own "
        "files or the box's grants, any other survivor that does not load, and a live process with something to move "
        "refuse: exit 3, nothing written. Zero spend.",
        args=(
            Arg(
                "--dry-run",
                dest="dry_run",
                action="store_true",
                help="Count by kind what the landing would drop, set aside and keep, what was paid for first; write nothing.",
            ),
        ),
    ),
    Verb(
        "read",
        "cli.commands.reads:cmd_read_at",
        terminal_only="it spells any read by its address, which is every other door's own spelling",
        entry=Entry.READS,
        help="Any read by its address, its route filled and then its query: `read /machine-status`, "
        "`read '/hierarchy?depth=0'`. A read with a verb of its own prints as that verb does, any other its JSON.",
        args=(Arg("address", help="The read's address, as the browser asks it below `/api/v1`."),),
    ),
    Verb(
        "offer-extras",
        "cli.commands.writes:cmd_offer_extras",
        terminal_only="what the deploy script installs, read before any server runs",
        entry=Entry.AS_IS,
        help="The pyproject extras this deployment needs beyond `all`, one per line: what the datasets it offers "
        "(DATASET_OFFER) fetch their samples with, and the trace viewers' (TRACE_VIEWERS). `deploy-linux/update.sh` "
        "installs them. Writes nothing but a missing data root.",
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


def _described(model: type[BaseModel]) -> str:
    return " ".join((model.__doc__ or "").split())


def read_verb(read: ReadKind) -> Verb:
    """The read's terminal verb, its `READ_VERBS` row: its fields model's words and flags, then the renderer's."""
    said = READ_VERBS[read]
    return Verb(
        said.name,
        said.handler,
        help=_described(said.fields),
        args=(*_addressed(said.fields), *said.args),
        read=read,
        entry=Entry.READS,
    )


def command_verb(kind: CommandKind) -> Verb:
    """The kind's payload model IS the verb: its docstring the help, its fields the arguments."""
    model = PAYLOAD_MODELS[kind]
    assert kind.cli_verb is not None
    return Verb(
        kind.cli_verb,
        "cli.commands.writes:cmd_command",
        help=_described(model),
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
    # No collection walks what the imports built, the exit's included; never at a host's door, whose heap is not ours.
    gc.freeze()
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
            # Appended to the ORIGINAL argv, so `resume`'s defaults populate without dropping the globals before the verb,
            # and read onto the account opened above.
            args = parser.parse_args([*sys.argv[1:], "resume"], args)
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
    except KeyboardInterrupt, asyncio.CancelledError:
        # A cycle it held already finalized itself as PAUSED; closing a loop a second SIGINT stopped mid-unwind raises.
        with contextlib.suppress(RuntimeError, KeyboardInterrupt):
            runner.close()
        lines = cast(
            "Callable[[argparse.Namespace], list[str]]", imported(VERB_PACKAGE, "cli.commands.launch:interrupted_lines")
        )
        print("", *lines(args), sep="\n", file=sys.stderr)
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
