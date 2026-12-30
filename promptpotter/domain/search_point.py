import re
from collections.abc import Collection, Iterable, Mapping
from typing import Any

from pydantic import Field

from promptpotter.domain.optimizer_template import OptimizerResponseModel
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.hashing import content_hash

# A prompt node's shots locus; no field may take its name, nor the render's (`prompt`).
SHOTS_KEY: str = "shots"


# A `{{name}}` of a TARGET prompt, spaces inside allowed; the OPTIMIZER's slots are `optimizer_template.py`'s.
_NAME_RE = re.compile(r"\{\{([^{}]*)\}\}")
# What only JSON, code or a template language writes between braces: no name, so sent as it stands.
_CODE_RE = re.compile(r"""["'|\[\]:;=<>$\\]|\w\(|^#\w|^[/!^]|^$""")


def missing_template_vars(rendered: str, declared: list[str], *, fields: Collection[str]) -> list[str]:
    """*fields* are excluded: the render assembles them, nothing substitutes them."""
    return [v for v in declared if v not in fields and "{{" + v + "}}" not in rendered]


def named(text: str) -> list[str]:
    """What stands between each pair of braces in *text*: a name where something fills it, in any signs."""
    return list(dict.fromkeys(map(str.strip, _NAME_RE.findall(text))))


def unfilled(text: str, known: Collection[str] = ()) -> list[str]:
    """Each name *text* holds that is none of *known* (`Bank.names_on`)."""
    return [name for name in named(text) if name not in known and not _CODE_RE.search(name)]


def braced(names: Iterable[str]) -> str:
    return ", ".join(f"{{{{{name}}}}}" for name in names)


def filled(prompt: Any, values: Mapping[str, str]) -> Any:
    """*prompt*, a text or a node's field map, filled in one pass: a value's own braces, and any other name, stay."""
    if isinstance(prompt, Mapping):
        return {field: filled(text, values) for field, text in prompt.items()}
    return _NAME_RE.sub(lambda m: values.get(m[1].strip(), m[0]), prompt) if isinstance(prompt, str) else prompt


def split_rendered_prompt(cfg: Mapping[str, object]) -> tuple[object, dict[str, object]]:
    """A node's ``prompt``, its prompt loci's RENDER, or their field map where its node takes them
    field-wise (persisted, it goes stale), off its config."""
    config = dict(cfg)
    return config.pop("prompt", None), config


def strip_rendered_prompt(pipeline_params: PipelineParams) -> PipelineParams:
    return pipeline_params.with_nodes(
        {node: split_rendered_prompt(cfg)[1] for node, cfg in pipeline_params.laid_nodes.items()}
    )


class JobSearchPoint(FrozenModel):
    # Empty is the ONE spelling of "carries none": `content_hash` omits an empty dump.
    pipeline_params: PipelineParams = Field(default_factory=PipelineParams)
    # Per prompt node, each field as SCORED (framing spliced, shots as `few_shot_block`), in render order.
    prompt_fields: dict[str, dict[str, str]] = Field(default_factory=dict)

    @property
    def config_params(self) -> PipelineParams:
        return strip_rendered_prompt(self.pipeline_params)

    def content_hash(self, dataset: list[Any], *, answer_terms: Collection[str]) -> str:
        """Names a campaign's root (``initialization/mint.py::root_cycle_id_of``); no measurement is filed under it."""
        return content_hash(dataset, self.pipeline_params.dump(), answer_terms=answer_terms)


# Enforced ONCE at mint, never at render: a render-time clip loses words the author never sees go.
FRAMING_VALUE_BUDGET: int = 600

# The per-field budget alone permits five full fields, rendered VERBATIM into every optimizer prompt.
FRAMING_TOTAL_BUDGET: int = 1500


class CheckinTaskContext(OptimizerResponseModel):
    """Every field renders VERBATIM into every optimizer prompt, frozen for the run: over budget is REFUSED at mint."""

    domain: str = Field("", description="One noun phrase — the task family, e.g. 'competition mathematics'.")
    pipeline_purpose: str = Field("", description="One sentence: what this campaign produces, for an outside reader.")
    data_characteristics: str = Field(
        "",
        description="One sentence (<=40 words): the sample properties L1 must account for — "
        "length, modality, distribution skew, known bias.",
    )
    optimization_goals: str = Field(
        "", description="One sentence (<=40 words): what we optimise for, in operator vocabulary."
    )
    key_challenges: str = Field(
        "",
        description="One sentence (<=40 words): the 1-2 dominant failure patterns to defend "
        "against THIS round — a single current challenge, never a growing list.",
    )


# Operator-authored, never measured, frozen for the run: `application/optimizers/potter/CLAUDE.md` § L2 — what.
class TaskDecomposition(CheckinTaskContext, FrozenModel):
    # No model writes these: a dataset's own words sent around `problem_description`, and the text the fields came from.
    upstream_context: str = ""
    downstream_context: str = ""
    raw_description: str = ""

    def to_dict(self) -> dict[str, str]:
        return self.model_dump()

    @classmethod
    def from_dict(cls, d: dict[str, Any] | None) -> TaskDecomposition:
        if not d:
            return cls()
        coerced: dict[str, str] = {}
        for k, v in d.items():
            if k not in cls.model_fields:
                continue
            if isinstance(v, list):
                coerced[k] = ", ".join(str(item) for item in v)
            elif v is None:
                coerced[k] = ""
            else:
                coerced[k] = str(v)
        return cls(**coerced)

    def check_budget(self, *, source: str) -> None:
        unbounded = {"upstream_context", "downstream_context", "raw_description"}
        sizes = {k: len(v) for k, v in self if k not in unbounded}
        over = [(k, n) for k, n in sizes.items() if n > FRAMING_VALUE_BUDGET]
        total = sum(sizes.values())
        if not over and total <= FRAMING_TOTAL_BUDGET:
            return
        detail = (
            ", ".join(f"{k} is {n} chars" for k, n in sorted(over)) if over else f"the five fields total {total} chars"
        )
        budget = FRAMING_VALUE_BUDGET if over else FRAMING_TOTAL_BUDGET
        scope = "per-field" if over else "total"
        raise OperatorInputError(
            f"task_context framing exceeds the {budget}-char {scope} budget in {source}: {detail}. These fields render "
            "verbatim into every optimizer prompt — edit them down rather than letting a renderer choose which half "
            "the model sees. Put the detail in task.md's body, which has no budget.",
            code="framing_over_budget",
        )

    def __len__(self) -> int:
        return sum(1 for _, value in self if value)
