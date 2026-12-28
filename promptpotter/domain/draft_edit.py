import json
from functools import partial
from typing import Annotated, Any

from pydantic import AfterValidator, ConfigDict, Field

from promptpotter.domain.campaign_config import ConfigPatch, refuse_past
from promptpotter.domain.opt_search_point import CarriesSnippetVersions
from promptpotter.domain.optimizer_template import AUTHORED_ROOT, PROMPT_FIELDS, authored_output_schema
from promptpotter.domain.strict_model import StrictModel, UploadBytes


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


class EditDraftPatch(CarriesSnippetVersions):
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
    node_output: NodeOutputEdit | None = None
    column_query: str | None = Field(default=None, max_length=256)
    column_ground_truth: str | None = Field(default=None, max_length=256)
    fixed_answers: bool | None = Field(
        default=None,
        description="Whether every answer is one of a fixed set, whose labels the solver is then shown; over what the dataset states. "
        "Another target column asks it again.",
    )
    # Per step, its fields by name; replaces the draft's whole map. A field is at most a task's
    # length (the shipped longest is 320).
    origin_prompts: dict[str, dict[str, Annotated[str, Field(max_length=16384)]]] | None = None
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
        description="More files for the check-in's model to read beside the rows (notes, what each label means, a "
        "prompt in use): any text or table. They join those the draft holds, one of a held name in its place, "
        "and owe it a turn.",
    )

    def prompt_texts(self) -> list[str]:
        """The prompt text it sets: each origin prompt field, and each optimizer node's prompt fields."""
        nodes = {} if self.config is None else self.config.block("optimization", "nodes")
        return [
            *(text for fields in (self.origin_prompts or {}).values() for text in fields.values()),
            *(
                text
                for node in nodes.values()
                for key, text in ((node or {}).get("config") or {}).items()
                if key in PROMPT_FIELDS and isinstance(text, str)
            ),
        ]
