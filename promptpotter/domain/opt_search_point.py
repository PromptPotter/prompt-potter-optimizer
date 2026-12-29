import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from typing import TYPE_CHECKING, Any, Literal, NamedTuple

from pydantic import Field, field_validator

from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.paired_reading import PassArm
from promptpotter.domain.pipeline_overlay import overlaid
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import REPLY_FORM_FIELD, PipelineNode, PipelineSchema
from promptpotter.domain.search_point import SHOTS_KEY, JobSearchPoint, TaskDecomposition
from promptpotter.domain.strict_model import FrozenModel, StrictModel, filed_dump
from promptpotter.shared.errors import InputAuthor
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    from promptpotter.domain.bank import Sample


FEW_SHOT_BLOCK: str = "few_shot_block"
"""The rendered shots' key — last in a target render, and in the wire's ``prompt_fields``."""


def render_prompt(fields: Mapping[str, str], order: Sequence[str]) -> str:
    """A field *order* omits renders nowhere, so the caller refuses one first."""
    return "\n\n".join(v for f in order if (v := fields.get(f, "")))


class EvidenceGrounding(FrozenModel):
    """The citation L1 declares to justify a mutation, and the panel found holding it, citable or not."""

    field: str = Field(
        description="The first panel holding the citation, the citable ones read first; stall_exploration for an empty one."
    )
    citation: str = Field(description="The verbatim span L1 quoted.")
    row: int | None = Field(
        default=None, description="The `[#id]` row whose own entry holds the citation, where L1 named one."
    )


class PromptFieldInfo(NamedTuple):
    label: str
    hint: str | None
    # The editor's height in lines; ``None`` sizes it to its default.
    rows: int | None


# By the key a node's prompt dict holds; a key it lacks is labelled by its own words.
PROMPT_FIELD_INFO: Worded[str, PromptFieldInfo] = Worded(
    {
        "persona": PromptFieldInfo("Persona", "Who the model should act as", 2),
        "task_intent": PromptFieldInfo("Task intent", "The goal, in one line", 2),
        "problem_description": PromptFieldInfo("Problem", "What each input is", 2),
        "instruction": PromptFieldInfo("Instructions", "The directive the model follows", 3),
        "thinking_style": PromptFieldInfo("Thinking style", "How to reason before answering", 2),
        "answer_format": PromptFieldInfo("Answer format", "Exact shape of the output", 2),
        # Not decomposition fields, but they ride the same dict.
        SHOTS_KEY: PromptFieldInfo("Worked examples", "Rows of your data shown with their answers", None),
        "plan": PromptFieldInfo("Plan", None, None),
    }
)


class Locus(NamedTuple):
    """``(node, key)``: a prompt field, the node's shots (``SHOTS_KEY``) or a config param — the roster says which."""

    node: str
    key: str

    @property
    def name(self) -> str:
        return f"{self.node}.{self.key}"


VariationMode = Literal["deterministic", "llm", "operator"]


def node_source(manifest: str, node: str) -> str:
    return f"{manifest}:{node}"


class Author(FrozenModel):
    """THE fact of who wrote an edit; every wording of it is `change.py::author_said`'s."""

    kind: Literal["person", "step", "checkin", "dataset", "backend", "campaign"]
    name: str = Field(
        description="A step's `{manifest}:{node}`, the check-in's node, a dataset, its backend, or the address a take is "
        "from. A person's command, whose filing says who pressed it and by which door: a round's file is served to a "
        "reader of a shared run, so it names no account."
    )
    model: str | None = Field(default=None, description="The model that wrote it; null where none was asked.")
    label: str | None = Field(default=None, description="The file a person handed in, or the candidate a take names.")


class Variation(FrozenModel):
    """One edit: its author, the loci it wrote and where it took their values from."""

    by: Author
    loci: list[str] = Field(
        default_factory=list, description="The loci it changed from what it was handed, as `node.key`."
    )
    donated: list[str] = Field(
        default_factory=list, description="Of `loci`, those it wrote with the donor's value, recorded as the act."
    )
    blocks: dict[str, list[str]] = Field(
        default_factory=dict, description="Of `loci`, those it wrote out of the block pool: each block and its set."
    )
    was: dict[str, str] = Field(
        default_factory=dict, description="Of `loci`, the texts an earlier edit of the same individual had left there."
    )
    earlier: list[Variation] = Field(default_factory=list, description="A campaign's: each edit that made it there.")

    @property
    def node(self) -> str:
        return self.by.name if self.by.kind == "step" else "operator"

    def stepped(self, loci: list[str], donated: Iterable[Locus]) -> Variation:
        """This act as it landed: the loci it moved, and of those the ones its donor or the pool gave."""
        given = {locus.name for locus in donated}
        blocks = {name: held for name, held in self.blocks.items() if name in loci}
        return self.model_copy(
            update={"loci": loci, "donated": [name for name in loci if name in given], "blocks": blocks}
        )


class IndividualLineage(StrictModel):
    """The provenance of one mint: its edges, variations and words; it names no individual."""

    parent_ids: list[str] = Field(
        default_factory=list,
        description=(
            "Every individual this one derives from — one for a mutation, several for a "
            "crossover, its main first and its donor second; empty at the origin. A tree view "
            "hangs it under `parent_ids[0]`."
        ),
    )
    changes_description: str = ""
    variations: list[Variation] = Field(
        default_factory=list,
        description="Every edit that wrote it, in the order they ran: an origin's are its start's layers "
        "(`CycleStart.written`). A later node appends its own and rewrites none.",
    )
    evidence_grounding: EvidenceGrounding | None = None
    targets_rows: list[int] = Field(
        default_factory=list,
        description="The rows its author wrote the change for, by their `[#id]`; empty where it named none.",
    )

    @property
    def author(self) -> InputAuthor:
        """Whose value a refusal of it names: its LAST writer's, the operator's for the origin."""
        stepped = self.variations and self.variations[-1].by.kind == "step"
        return InputAuthor.OPTIMIZER if stepped else InputAuthor.OPERATOR


class NodePrompt(FrozenModel):
    """One prompt node's loci: its fields by name and its shots, both written only through ``derive`` / ``edited``."""

    fields: dict[str, str] = Field(
        default_factory=dict, description="Each field it sets, by the name its node declares; an empty field is absent."
    )
    shots: list[str] = Field(
        default_factory=list,
        description="Its few-shot shots in render order, as `Sample.key`s of the campaign's demo "
        "pool — resolved to each row's query and ground truth only when the prompt renders.",
    )

    @field_validator("fields")
    @classmethod
    def _empty_is_absent(cls, fields: dict[str, str]) -> dict[str, str]:
        return {f: text for f, text in fields.items() if text}

    def __bool__(self) -> bool:
        return bool(self.fields or self.shots)


class OptSearchPoint(FrozenModel):
    """The individual: a value per locus of the roster — prompt fields and shots per prompt node, node config — plus its lineage."""

    prompts: dict[str, NodePrompt] = Field(
        default_factory=dict,
        description="Per prompt node, the loci it sets there; a node it sets nothing on is absent.",
    )
    pipeline_params: PipelineParams = Field(
        default_factory=PipelineParams,
        description=(
            "Its node configuration, resolved: the active steps named, the output contract "
            "folded, no rendered prompt. `pipeline_resolve.py::configured` is the one writer."
        ),
    )
    lineage: IndividualLineage = Field(default_factory=IndividualLineage)

    @field_validator("prompts")
    @classmethod
    def _unset_is_absent(cls, prompts: dict[str, NodePrompt]) -> dict[str, NodePrompt]:
        return {node: prompt for node, prompt in prompts.items() if prompt}

    @cached_property
    def id(self) -> str:
        """The individual IS its content, never stored: one configuration reached twice is one id.
        Cached, and a copy carries fields alone (`StrictModel.model_copy`), so a copy re-hashes."""
        prompts = {node: filed_dump(prompt) for node, prompt in self.prompts.items()}
        return stable_hash([prompts, self.pipeline_params.dump()])

    @property
    def pass_arm(self) -> PassArm:
        """The arm a pass over it measures, as its lineage's author wrote it."""
        return PassArm(key=ArmKey(self.id), author=self.lineage.author)

    def prompt(self, node: str) -> NodePrompt:
        return self.prompts.get(node) or NodePrompt()

    def fields_of(self, node: PipelineNode) -> dict[str, str]:
        """Its own text on *node*, refusing a field the node takes from no individual: one it does
        not declare (it would render nowhere) or the one its reply form supplies."""
        by, author = f"individual {self.id[:12]}", self.lineage.author
        return dict(node.taking(self.prompt(node.name).fields, by=by, author=author))

    def reply_asked(self, node: PipelineNode) -> str:
        """The form its render on *node* asks of a reply: the node's laid one, where its evaluator
        declares a form (`PipelineNode.reply_at`), else its own `REPLY_FORM_FIELD`."""
        if node.reply_form is not None:
            return node.reply_at(self.pipeline_params.node(node.name))
        return self.fields_of(node).get(REPLY_FORM_FIELD, "")

    def render(self, node: PipelineNode) -> str:
        """Its own fields on *node* — never the campaign's framing nor its shots, which ``scored_prompts`` adds."""
        return render_prompt(self.fields_of(node), node.prompt_fields)

    def _render_few_shot_block(self, node: str, demo: Sequence[Sample]) -> str:
        rows = {s.key: s for s in demo}
        shots = self.prompt(node).shots
        if missing := [k for k in shots if k not in rows]:
            raise ValueError(f"shots {missing} are not in the demo pool this render was handed")
        return "\n".join(f"Input: {rows[k].query}\nOutput: {rows[k].ground_truth}" for k in shots)

    def _target_fields(
        self, node: PipelineNode, framing: TaskDecomposition, *, demo: Sequence[Sample]
    ) -> list[tuple[str, str]]:
        """What is SCORED on *node*, in its declared order; an EMPTY ``problem_description`` still
        renders the framing, and the node's reply form is spliced where it supplies one."""
        fields = self.fields_of(node)

        def value_of(name: str) -> str:
            if name == REPLY_FORM_FIELD:
                return self.reply_asked(node)
            v = fields.get(name, "")
            if name != "problem_description":
                return v
            if not (framing.upstream_context or framing.downstream_context):
                return v
            parts = (framing.upstream_context, v, framing.downstream_context)
            return "\n\n".join(part for part in parts if part)

        pairs = [(f, v) for f in node.prompt_fields if (v := value_of(f))]
        if block := self._render_few_shot_block(node.name, demo):
            pairs.append((FEW_SHOT_BLOCK, block))
        return pairs

    def scored_prompts(
        self, schema: PipelineSchema, framing: TaskDecomposition, *, demo: Sequence[Sample]
    ) -> dict[str, dict[str, str]]:
        """Per prompt node, what is scored there; the framing splices into the ONE node declaring ``problem_description``."""
        prompt_nodes = schema.prompt_nodes()
        if off_roster := sorted(set(self.prompts) - {node.name for node in prompt_nodes}):
            raise ValueError(
                f"this individual sets prompt loci on {off_roster}, where the run reaches "
                f"no prompt node of its own ({[node.name for node in prompt_nodes]})"
            )
        framed = [n.name for n in prompt_nodes if "problem_description" in n.prompt_fields]
        if (framing.upstream_context or framing.downstream_context) and len(framed) != 1:
            raise ValueError(
                "the campaign's framing splices into the one prompt node declaring "
                f"`problem_description`, and this run reaches {len(framed)}: {framed}"
            )
        unframed = TaskDecomposition()
        return {
            node.name: dict(pairs)
            for node in prompt_nodes
            if (pairs := self._target_fields(node, framing if [node.name] == framed else unframed, demo=demo))
        }

    def to_job_search_point(
        self, *, schema: PipelineSchema, framing: TaskDecomposition, demo: Sequence[Sample]
    ) -> JobSearchPoint:
        pp = self.pipeline_params
        scored = self.scored_prompts(schema, framing, demo=demo)
        nodes = pp.laid_nodes
        field_wise = {n.name for n in schema.prompt_nodes() if n.prompt_info and n.prompt_info.field_wise}
        for node, fields in scored.items():
            prompt = dict(fields) if node in field_wise else "\n\n".join(fields.values())
            nodes[node] = {**pp.node(node).laid_keys(), "prompt": prompt}
        return JobSearchPoint(pipeline_params=pp.with_nodes(nodes), prompt_fields=scored)

    def _parts(self) -> tuple[dict[Locus, Any], dict[Locus, Any]]:
        """Its prompt loci (fields, then shots, per node) and its config loci."""
        prompt: dict[Locus, Any] = {}
        for node, held in self.prompts.items():
            for field, text in held.fields.items():
                prompt[Locus(node, field)] = text
            if held.shots:
                prompt[Locus(node, SHOTS_KEY)] = tuple(held.shots)
        config = loci_of(self.pipeline_params.laid_nodes)
        if both := [locus.name for locus in config if locus in prompt]:
            raise ValueError(f"{both[0]} is a prompt locus, and the config sets it too")
        return prompt, config

    def loci(self) -> dict[Locus, Any]:
        prompt, config = self._parts()
        return {**prompt, **config}

    def _written(self, writes: Mapping[Locus, Any], schema: PipelineSchema) -> OptSearchPoint:
        """A config locus is laid on as an overlay is, so a new model drops the old one's route;
        its caller resolves what is laid (`pipeline_resolve.py::configured`)."""
        fields = {node: dict(prompt.fields) for node, prompt in self.prompts.items()}
        shots = {node: list(prompt.shots) for node, prompt in self.prompts.items()}
        overlay: dict[str, dict[str, Any]] = {}
        for locus, value in writes.items():
            match schema.locus_kind(*locus):
                case "prompt":
                    fields.setdefault(locus.node, {})[locus.key] = value
                case "shots":
                    shots[locus.node] = list(value)
                case "config":
                    overlay.setdefault(locus.node, {})[locus.key] = value
        return OptSearchPoint(
            prompts={
                node: NodePrompt(fields=fields.get(node, {}), shots=shots.get(node, []))
                for node in sorted(fields.keys() | shots.keys())
            },
            pipeline_params=overlaid(self.pipeline_params, overlay, schema),
            lineage=self.lineage,
        )

    @classmethod
    def derive(
        cls,
        parents: Sequence[OptSearchPoint],
        *,
        schema: PipelineSchema,
        variation: Variation,
        take: Mapping[Locus, int] | None = None,
        changes: Mapping[Locus, Any] | None = None,
        changes_description: str = "",
        evidence_grounding: EvidenceGrounding | None = None,
        targets_rows: Iterable[int] = (),
    ) -> OptSearchPoint:
        """*take* maps a locus to its donor's position in *parents* (`taken`); a locus *changes*
        also writes is the change's, never donated."""
        base = parents[0]
        changes = changes or {}
        writes = {**taken(parents, take or {}, schema), **changes}
        child = base._written(writes, schema)
        donated = [locus for locus in take or {} if locus not in changes]
        lineage = IndividualLineage(
            parent_ids=[p.id for p in parents],
            changes_description=changes_description,
            variations=[variation.stepped(candidate_delta(child, base).names, donated)],
            evidence_grounding=evidence_grounding,
            targets_rows=list(targets_rows),
        )
        return child.model_copy(update={"lineage": lineage})

    def edited(
        self,
        variation: Variation,
        *,
        schema: PipelineSchema,
        changes: Mapping[Locus, Any],
        donated: Iterable[Locus] = (),
        changes_description: str | None = None,
    ) -> OptSearchPoint:
        """*donated* names the loci of *changes* that are a donor's values, by a `take`."""
        after = self._written(changes, schema)
        written = candidate_delta(after, self).names
        update: dict[str, Any] = {}
        if written:
            rewritten = {name for v in self.lineage.variations for name in v.loci}.intersection(written)
            was = {at.name: v for at, v in self.loci().items() if at.name in rewritten and isinstance(v, str)}
            step = variation.stepped(written, donated).model_copy(update={"was": was})
            update["variations"] = [*self.lineage.variations, step]
        if changes_description is not None:
            update["changes_description"] = changes_description
        return after.model_copy(update={"lineage": self.lineage.model_copy(update=update)})


@dataclass(frozen=True)
class CandidateDelta:
    """What a child moved over its parent, in `loci()`'s order (the parent's, then the child's new):
    a field it emptied holds ``""``, shots it dropped ``()``, a config key it dropped ``None``."""

    moved: dict[Locus, Any]
    config: frozenset[Locus]

    def __bool__(self) -> bool:
        return bool(self.moved)

    @property
    def names(self) -> list[str]:
        return [locus.name for locus in self.moved]

    @property
    def prompt(self) -> dict[Locus, str]:
        return {
            locus: value for locus, value in self.moved.items() if locus not in self.config and locus.key != SHOTS_KEY
        }

    @property
    def shots(self) -> dict[str, tuple[str, ...]]:
        return {
            locus.node: value
            for locus, value in self.moved.items()
            if locus not in self.config and locus.key == SHOTS_KEY
        }

    @property
    def params(self) -> dict[Locus, Any]:
        return {locus: value for locus, value in self.moved.items() if locus in self.config}

    def signature(self) -> tuple[tuple[Locus, str], ...]:
        return tuple((locus, json.dumps(v, sort_keys=True)) for locus, v in sorted(self.moved.items()))


def candidate_delta(child: OptSearchPoint, parent: OptSearchPoint) -> CandidateDelta:
    """The one diff of two individuals; a caller holding an overlay lays it on the parent first."""
    (child_prompt, child_config), (parent_prompt, parent_config) = child._parts(), parent._parts()
    mine, theirs = {**child_prompt, **child_config}, {**parent_prompt, **parent_config}
    prompt_side = child_prompt.keys() | parent_prompt.keys()

    def emptied(locus: Locus) -> Any:
        if locus not in prompt_side:
            return None
        return () if locus.key == SHOTS_KEY else ""

    moved = {
        locus: mine[locus] if locus in mine else emptied(locus)
        for locus in dict.fromkeys((*theirs, *mine))
        if (locus in mine, mine.get(locus)) != (locus in theirs, theirs.get(locus))
    }
    return CandidateDelta(moved, frozenset(moved.keys() - prompt_side))


def wrote(by: Author, was: Mapping[str, NodePrompt], now: Mapping[str, NodePrompt]) -> list[Variation]:
    """A start's one layer: what *by* made of the prompts it was handed; none where it moved nothing."""
    after, before = (OptSearchPoint(prompts=dict(prompts)) for prompts in (now, was))
    loci = candidate_delta(after, before).names
    held = {at.name: text for at, text in before.loci().items() if at.name in loci and isinstance(text, str)}
    return [Variation(by=by, loci=loci, was=held)] if loci else []


def taken(parents: Sequence[OptSearchPoint], take: Mapping[Locus, int], schema: PipelineSchema) -> dict[Locus, Any]:
    """The one materializer of a recombination spec: each locus *take* names, its donor's value by
    position in *parents*; a donor that sets none empties it. Every host emits a *take*."""
    writes: dict[Locus, Any] = {}
    for locus, donor in take.items():
        held = parents[donor].loci()
        writes[locus] = held[locus] if locus in held else _unset(locus, schema)
    return writes


def _unset(locus: Locus, schema: PipelineSchema) -> Any:
    match schema.locus_kind(*locus):
        case "prompt":
            return ""
        case "shots":
            return ()
        case "config":
            raise KeyError(f"no donor value for {locus.name}: a config locus has no empty value")


def loci_of(edits: Mapping[str, Mapping[str, Any]]) -> dict[Locus, Any]:
    """``{node: {key: value}}`` — the nesting every node-keyed edit arrives in — as loci."""
    return {Locus(node, key): value for node, keyed in edits.items() for key, value in keyed.items()}


def loci_text(loci: Mapping[Locus, Any]) -> dict[str, str]:
    """The one display spelling of a locus: ``node.key``, its shots comma-joined, a float ``:g``."""
    return {locus.name: _text(value) for locus, value in loci.items()}


def _text(value: object) -> str:
    if isinstance(value, float):
        return f"{value:g}"
    if isinstance(value, tuple):
        return ", ".join(value)
    return str(value)
