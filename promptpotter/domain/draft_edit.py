import functools
import json
import types
from collections.abc import Collection
from typing import Annotated, Any, Union, get_args, get_origin

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, create_model
from pydantic.fields import FieldInfo

from promptpotter.domain.campaign_config import CampaignConfig, FormulaText, Knob, OptimizationConfig
from promptpotter.domain.layer_fold import Unbounded
from promptpotter.domain.opt_search_point import CarriesSnippetVersions
from promptpotter.domain.optimizer_template import AUTHORED_ROOT, PROMPT_FIELDS, authored_output_schema
from promptpotter.domain.pipeline_schema import ParamIntent
from promptpotter.domain.spend import LIFTABLE
from promptpotter.domain.strict_model import StrictModel, UploadBytes


@functools.cache
def _partial(model: type[BaseModel], *, only: Collection[str] | None = None, **nested: Any) -> Any:
    """*model*'s fields, or *only* the ones named, each optional with no default: a layer names
    only what it sets, a nested instance's keys included, so only the fold is read whole. A ``null``
    clears, so a `LIFTABLE` knob's "none" is a word here."""
    fields: dict[str, Any] = {}
    for name, info in model.model_fields.items():
        if only is not None and name not in only:
            continue
        bounds = [m for m in info.metadata if m is not LIFTABLE and not isinstance(m, Knob)]
        annotation: Any = nested.get(name) or _partial_of(info.annotation)
        if LIFTABLE in info.metadata:
            annotation |= Unbounded
        fields[name] = (Annotated[annotation | None, *bounds, FieldInfo(description=info.description)], None)
    return create_model(f"_{model.__name__}Fields", __base__=StrictModel, **fields)


def _partial_of(annotation: object) -> Any:
    """*annotation* with each model the fold lays key by key as its partial: a list is laid whole,
    and a model requiring no field is its own (a node's call keeps its backend's keys)."""
    origin, args = get_origin(annotation), get_args(annotation)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        if not any(info.is_required() for info in annotation.model_fields.values()):
            return annotation
        # Held by its name: a record that carries one is pickled (`read_model.py::_Frames`), and pickle looks it up here.
        partial = globals()[f"_{annotation.__name__}Fields"] = _partial(annotation)
        return partial
    if origin is Annotated:
        return Annotated[_partial_of(args[0]), *args[1:]]
    if origin in (Union, types.UnionType):
        return Union[tuple(_partial_of(a) for a in args)]  # noqa: UP007
    return types.GenericAlias(dict, (args[0], _partial_of(args[1]))) if origin is dict else annotation


# An edit's `optimization` takes no `budget`: a launch's bound is its payload's own field, the one
# door on every launch kind; a declaration's (`CampaignLayer`) is its standing budget.
class OptimizationOverrides(
    _partial(OptimizationConfig, only=("optimizer", "nodes", "arm_gate", "halt_at_fitness"))  # type: ignore[misc]
):
    """An ``optimization`` an operator sends: a check-in edit's, a mint's, a root's,
    laid over the one it names. Every other knob is the dataset's declaration."""


class ConfigEdit(
    _partial(CampaignConfig, optimization=OptimizationOverrides, evaluator=dict[str, FormulaText | None])  # type: ignore[misc]
):
    """A check-in edit's ``config``, by `CampaignConfig`'s own paths. Only the fields sent move
    anything: its ``exclude_unset`` dump is a layer of `campaign_config.py::CAMPAIGN_RULE`'s fold."""


class OptimizationLayer(_partial(OptimizationConfig)):  # type: ignore[misc]
    """One layer of a declaration's ``optimization``: every knob, its budget the standing one."""


class CampaignLayer(_partial(CampaignConfig, optimization=OptimizationLayer)):  # type: ignore[misc]
    """One layer of a ``campaign`` declaration, by `CampaignConfig`'s own paths: a definition
    file's, or a mint's stand-in for the dataset's own. Its budget is the declaration's standing
    one at every door (`authored.py::ConfigLayers.of`); a knob it does not name (a retired one)
    refuses where the layer is read."""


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
    config: ConfigEdit | None = Field(
        default=None,
        description="Laid over the draft's config by `CampaignConfig`'s rule per key: an absent "
        "key leaves its value, `null` drops the draft's own so the layer below shows through, and "
        '`""` is the empty string. An `evaluator` mapping lays its parts name by name over the '
        "map the draft runs; a part it lays is the operator's, never re-drafted by an upload's columns.",
    )
    node_narrowing: dict[str, list[ParamIntent]] | None = None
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
        config = self.config.model_dump(exclude_unset=True) if self.config else {}
        nodes = (config.get("optimization") or {}).get("nodes") or {}
        return [
            *(text for fields in (self.origin_prompts or {}).values() for text in fields.values()),
            *(
                text
                for node in nodes.values()
                for key, text in ((node or {}).get("config") or {}).items()
                if key in PROMPT_FIELDS and isinstance(text, str)
            ),
        ]
