"""The edit of a check-in's draft, and what a start asks beside what it starts: sent whole, or held on a draft."""

import json
from functools import partial
from typing import Annotated, Any, Literal, Self

from pydantic import AfterValidator, ConfigDict, Field, model_validator

from promptpotter.domain.campaign import RootName
from promptpotter.domain.campaign_config import ConfigPatch, patch_of, refuse_past
from promptpotter.domain.cycle_paths import CYCLE_ADDRESS_CHARS, RootAddress
from promptpotter.domain.layer_fold import rules_of
from promptpotter.domain.opt_search_point import NodePrompt
from promptpotter.domain.optimizer_template import AUTHORED_ROOT, authored_output_schema
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import StrictModel, UploadBytes, WireInt


# The shipped datasets' largest schema is 293 characters of JSON.
def _bounded_schema[T](schema: T) -> T:
    if len(json.dumps(schema)) > 16384:
        raise ValueError("an output schema is at most 16384 characters of JSON")
    return schema


class NodeOutputEdit(StrictModel):
    """One node's authored output contract: the schema whole, and the fields carrying the answer
    where the operator named them."""

    node: str = Field(min_length=1)
    output_schema: Annotated[
        dict[str, Any], AfterValidator(_bounded_schema), AfterValidator(authored_output_schema)
    ] = Field(json_schema_extra=AUTHORED_ROOT)
    answer_fields: list[str] | None = None


class UploadedFile(StrictModel):
    """One file as a door sends it, under every upload's one bound."""

    # A JSON door sends the bytes base64, as `ingest-upload`'s.
    model_config = ConfigDict(val_json_bytes="base64", ser_json_bytes="base64")

    filename: str = Field(default="", max_length=256)
    blob: UploadBytes = Field(repr=False, description="The file's bytes, base64.")


# `max` names the backend's ceiling, resolved at each cell, so it moves with the ceiling.
type LookaheadCells = Annotated[WireInt, Field(ge=1)] | Literal["max"]
# `all` names every candidate still walking, however many the round has left.
type LookaheadAbreast = Annotated[WireInt, Field(ge=1)] | Literal["all"]


class LookaheadPress(StrictModel):
    """How many calls each candidate holds out, how many candidates send at once, and whether that
    stands every round: together the most calls a run has out. Unpressed, one."""

    cells: LookaheadCells = Field(
        description="Samples per candidate: 1 is one at a time; `max` holds as many as the backend "
        "admits, wherever its ceiling moves."
    )
    abreast: LookaheadAbreast = Field(
        default=1,
        description="Candidates at once, counted from the one deciding in walk order: 1 sends "
        "ahead for that one alone; `all` for every candidate still walking.",
    )
    auto: bool = Field(default=False, description="This press stands every round, until pressed off.")

    @property
    def armed(self) -> bool:
        """False on a disarm: one at a time on both axes, this round only."""
        return self.auto or self.cells != 1 or self.abreast != 1

    @property
    def max_speed(self) -> bool:
        return self.cells == "max" and self.abreast == "all"


UNARMED = LookaheadPress(cells=1)
MAX_SPEED = LookaheadPress(cells="max", abreast="all")


class RootStart(StrictModel):
    """One root a start mints: what its campaign calls it, what it starts from, and what it lays over that, last. The
    split, the seed, the budget, the stopping rule and the evaluator are the act's, so no root holds one."""

    label: RootName
    from_: RootAddress | None = Field(
        default=None,
        max_length=CYCLE_ADDRESS_CHARS,
        description="Null starts from the dataset. A campaign's address brings that root's origin and treatment; a "
        "candidate's brings its prompts and pipeline values, laid as a fork lays them.",
    )
    origin_prompts: dict[str, NodePrompt] = Field(
        default_factory=dict, description="Its origin's prompts, each prompt node it names whole."
    )
    config: Annotated[ConfigPatch, AfterValidator(partial(refuse_past, "root"))] = Field(
        default=ConfigPatch(),
        description="Its `optimization`'s `optimizer`, `nodes` and `arm_gate`; any other path is refused.",
    )

    @property
    def lays(self) -> bool:
        return bool(self.origin_prompts or self.config.stated)


class StartAsked(StrictModel):
    """How a start runs what it starts: the roots of a campaign, all admitted or none, and what bounds them."""

    lookahead: LookaheadPress | None = Field(
        default=None, description="The look-ahead its walk starts at, pressed as `set-sample-lookahead`."
    )
    roots: list[RootStart] = Field(
        default_factory=list,
        max_length=16,
        description="Two or more are one comparison, each on the act's budget and graded on one bench set. One from a "
        "root with nothing laid over it is a copy: that root's own declaration and start, on the next draw.",
    )
    into: RootName | None = Field(
        default=None,
        description="The campaign its roots join, by name; it needs a named root. Null: a copy joins its source's, any "
        "other named root a campaign named for this act.",
    )
    budget: Budget = Field(
        default=Budget(),
        description="Each root's own: it spends up to it on its own book. An axis left out is the dataset's, a copy's "
        "its source's.",
    )

    @property
    def copies(self) -> bool:
        """One root from another with nothing laid over it: its source's declaration, whole."""
        return False

    @model_validator(mode="after")
    def _roots_are_one_act(self) -> Self:
        labels = [root.label for root in self.roots]
        if len(set(labels)) != len(labels):
            raise ValueError("a label names one root")
        if len(self.roots) > 1 and self.lookahead is not None:
            raise ValueError("the roots of one act start one at a time; press each root's own look-ahead")
        return self

    @model_validator(mode="after")
    def _joins_by_a_named_root(self) -> Self:
        if self.into is not None and not self.roots:
            raise ValueError("`into` names the campaign its roots join: name a root")
        return self


START_RULE = rules_of(StartAsked)


class StartPatch(patch_of(StartAsked)):  # type: ignore[misc]
    """A sparse edit of a `StartAsked`, laid by `START_RULE`: a ``null`` clears, and the roots are laid whole."""


class EditDraftPatch(StrictModel):
    """Sparse mutation payload — only declared fields ride through. The one origin-edit vocabulary
    every ingress shares; the rules that apply one are ``draft_patch.py``'s, and stay out of this
    module so a command payload naming the type loads no resolver."""

    slug: str | None = Field(default=None, min_length=1, max_length=64, pattern=r"^[a-z][a-z0-9_-]*$")
    connector: str | None = Field(default=None, min_length=1, max_length=64)
    mode: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
        description="A pipeline the draft's connector declares (`modes`): an upload runs its "
        "steps; a reused dataset excludes the nodes its chain holds beyond them.",
    )
    # A blank task is no task: the draft holds none until one is set.
    raw_task_description: str | None = Field(default=None, max_length=16384, pattern=r"\S")
    answers: dict[str, Annotated[str, Field(max_length=4096, pattern=r"\S")]] | None = Field(
        default=None,
        min_length=1,
        description="Answers to the last turn's questions on the task, by question. They join the task's text, or the "
        "text that turn proposed where none is set, and owe it a turn.",
    )
    config: Annotated[ConfigPatch, AfterValidator(partial(refuse_past, "check-in"))] | None = Field(
        default=None,
        description="Laid over the draft's config by `CampaignConfig`'s rule per key: an absent "
        "key leaves its value, `null` clears it (refused where that moves nothing), and "
        '`""` is the empty string. An `evaluator` mapping lays its parts name by name over the '
        "map the draft runs; a part it lays is the operator's, never re-drafted by an upload's columns.",
    )
    within_s: Annotated[float, Field(ge=0, le=3600, multiple_of=0.1)] | None = Field(
        default=None, description="The seconds an answer has (`timed_text`), read by the pick; 0 lifts it."
    )
    start: StartPatch | None = Field(
        default=None,
        description="Laid over what the draft's Start runs under: its roots, its budget per axis, its look-ahead. An "
        "absent key leaves its value and `null` clears it.",
    )
    node_output: NodeOutputEdit | None = None
    answer_field: str | None = Field(default=None, max_length=256, description="The answer's field the run grades.")
    column_query: str | None = Field(default=None, max_length=256)
    column_ground_truth: str | None = Field(default=None, max_length=256)
    fixed_answers: bool | None = Field(
        default=None,
        description="Whether every answer is one of a fixed set, whose labels the solver is then shown; over what the dataset states. "
        "Another target column asks it again.",
    )
    kept_columns: list[str] | None = Field(
        default=None, max_length=64, description="An upload's columns a prompt may name, beside those its own names."
    )
    # Per step, its fields by name; replaces each step it names, `{}` empties one. A field holds any prompt a file may bring.
    origin_prompts: dict[str, dict[str, Annotated[str, Field(max_length=100_000)]]] | None = None
    # The library's three sources; one patch sends at most one (`draft_patch.py`).
    answer_terms: list[Annotated[str, Field(max_length=1024)]] | None = Field(default=None, min_length=1)
    answer_terms_column: str | None = Field(
        default=None,
        min_length=1,
        max_length=256,
        description="Build the answer terms from the distinct values of this draft column.",
    )
    answer_terms_file: UploadedFile | None = Field(
        default=None,
        description="Parse the answer terms from a file: one entry per line, or the first column of a CSV/Excel.",
    )
    files: list[UploadedFile] | None = Field(
        default=None,
        min_length=1,
        description="More files for the check-in's model to read beside the rows (notes, what each label means): any "
        "text or table. They join those the draft holds, one of a held name in its place, and owe it a turn. A prompt "
        "in use, and an answer's JSON schema, are laid as they stand. A set of prompt blocks, a JSON object of `field` "
        "and `text` a line, is kept for `block_pool.active` to name, never read by that model.",
    )
