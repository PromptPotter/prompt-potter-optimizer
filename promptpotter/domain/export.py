import json
from collections.abc import Mapping, Sequence
from functools import partial
from itertools import chain
from textwrap import wrap
from typing import Any, Literal, NamedTuple, get_args

from pydantic import ConfigDict, Field

from promptpotter.domain.bench import BenchScore, OwnLevel
from promptpotter.domain.change import Who, author_said
from promptpotter.domain.opt_search_point import OptSearchPoint, candidate_delta
from promptpotter.domain.paired_reading import PairedReading
from promptpotter.domain.phases import StopReason
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import AbilityReading, UnreadAbility
from promptpotter.domain.search_point import strip_rendered_prompt
from promptpotter.domain.spend_rows import MeteredSpend
from promptpotter.domain.strict_model import FrozenModel, filed_json
from promptpotter.domain.treatment import Treatment
from promptpotter.shared.worded import Worded

EXPORT_ARTIFACT_VERSION = 13
"""Bumped only when a reader of the old shape would MISREAD the new one, never for an added field."""

type ExportTier = Literal["prompt", "chat", "report", "curl", "preset", "deploy"]


class ExportTierInfo(NamedTuple):
    label: str
    # Text a person pastes, else files a program opens; ``None``: a terminal's, which no page offers.
    pasted: bool | None


# One reading of a cycle per reader's next move, the same names on every surface.
EXPORT_TIER_INFO: Worded[ExportTier, ExportTierInfo] = Worded(
    {
        "prompt": ExportTierInfo("Prompt — the best prompt so far, alone", pasted=None),
        "chat": ExportTierInfo("Chat — the candidates as compact text", pasted=True),
        "report": ExportTierInfo("Report — that text under its provenance header", pasted=True),
        "curl": ExportTierInfo("Curl — the best prompt as one call, ROW TEXT where the row stands", pasted=True),
        "preset": ExportTierInfo("Preset — the call that stores it at OpenRouter under a name", pasted=True),
        "deploy": ExportTierInfo("Deploy — export.json", pasted=False),
    }
)
assert tuple(EXPORT_TIER_INFO) == get_args(ExportTier.__value__)

# JSON-LD to a reader that cares, a dict to one that does not: PROV-O names the lineage edges.
PROV_CONTEXT: dict[str, Any] = {
    "prov": "http://www.w3.org/ns/prov#",
    "id": "@id",
    "wasDerivedFrom": {"@id": "prov:wasDerivedFrom", "@type": "@id"},
    "wasGeneratedBy": {"@id": "prov:wasGeneratedBy"},
}


class _ProvModel(FrozenModel):
    model_config = ConfigDict(validate_by_name=True, validate_by_alias=True, serialize_by_alias=True)


class ExportVersionError(ValueError):
    """The artifact names a version this build does not read."""


class RoundActivity(_ProvModel):
    """The round that proposed a candidate, as a PROV activity; every round measured on the export's `dataset_hash`."""

    round: int
    authors: list[str] = Field(
        description="Who wrote the candidate, in the order they did: an optimizer step and its model, or a person and "
        "the door they came by, never a name; empty on the origin."
    )


class LineageEntity(_ProvModel):
    """One candidate as a sparse delta over its first parent; the origin states every locus once."""

    id: str = Field(description="The arm's key, which is its individual's id where it was valid.")
    label: str
    was_derived_from: list[str] = Field(
        alias="wasDerivedFrom", description="The ids of the candidates it was mutated from."
    )
    was_generated_by: RoundActivity = Field(alias="wasGeneratedBy")
    changes: dict[str, Any] = Field(
        description="By locus (`node.key`), its value where it differs from its first parent: "
        "null where the parent set the locus and it does not. Compose a candidate by walking "
        "`wasDerivedFrom` to the origin and laying each delta on."
    )
    changes_description: str


class ExportMeasurement(FrozenModel):
    """Every field is read off the round that crowned the winner, so all stand on one measurement."""

    round: int
    # ``None`` when the cycle resolved no round formula; never ``""``, which reads as a formula called "".
    formula: str | None
    own: OwnLevel = Field(description="The winner's level on the rows its round read it on, in both columns.")
    # ``None`` on a round that crowned nobody and on the origin round: "not asked" is not "zero".
    vs_reference: PairedReading | None = Field(
        description="The winner over its reference, paired per cell both scored: fitness as "
        "the headline, the composite beside it."
    )
    vs_origin: PairedReading = Field(
        description="The winner over the origin on the origin panel (the round's overlap lead), "
        "or the state that says why it was not read. The origin's level is its `rate_a`."
    )
    # The absence where the series' warm scale carries none of its scored cells; ``None`` where none is scored.
    ability: AbilityReading | UnreadAbility | None


class SentRequest(FrozenModel):
    """One send, whole: where it goes, the variable its key is read from, and the body, which holds no key."""

    address: str
    key_variable: str
    body: dict[str, Any]

    @property
    def hosts(self) -> str:
        """The hosts that alone may answer it, as a failure names them; empty where the gateway picks."""
        order = self.body.get("provider", {}).get("order")
        return f" on {' or '.join(order)}" if order else ""


class PromptExport(_ProvModel):
    """One campaign's answer, self-describing. ``to_json()`` IS ``export.json``."""

    context: dict[str, Any] = Field(default=PROV_CONTEXT, alias="@context")
    artifact_version: int
    tool_version: str
    campaign_id: str
    cycle_id: str
    dataset_name: str
    dataset_hash: str
    treatment: Treatment | None
    stop_reason: StopReason
    finished_at: str
    # Per prompt node, each field AS SCORED in render order — framing spliced, shots resolved as
    # `few_shot_block`, since a reader outside this campaign has no demo pool to resolve a key against.
    prompts: dict[str, dict[str, str]]
    # Minus each node's rendered ``prompt``, which is ``prompts`` rendered.
    tuned_params: dict[str, dict[str, Any]]
    # ``None`` where no single call answered a row; unset on a file written before it was kept.
    request: SentRequest | None = None
    # The optimizer's own reading on the rows that chose it: not an estimate.
    measurement: ExportMeasurement
    # The deployment estimate: the same prompt on a bench set no optimizer node read.
    bench: BenchScore
    # What the optimization spent finding it, its tokens among it: a reader amortizes it over use. Each row's
    # `unpriced_parts` / `incurred_unpriced_parts` count the parts nothing priced: above 0, its bill / incurred figure is a floor. A reasoning or cache part is null where no call reported one.
    spend: MeteredSpend
    # Every candidate the cycle proposed, origin first: the prompts stated once, then deltas.
    lineage: list[LineageEntity]

    def render(self, node: str) -> str:
        return "\n\n".join(self.prompts[node].values())

    def to_json(self) -> str:
        return filed_json(self, indent=2) + "\n"


def parse_prompt_export(text: str) -> PromptExport:
    """The version is checked BEFORE validation, so a renamed field reads as a version mismatch."""
    raw = json.loads(text)
    if not isinstance(raw, dict):
        raise ExportVersionError(f"not a PromptPotter export: top level is {type(raw).__name__}")
    found = raw.get("artifact_version")
    if found != EXPORT_ARTIFACT_VERSION:
        raise ExportVersionError(f"export artifact_version {found!r}, this build reads {EXPORT_ARTIFACT_VERSION}")
    return PromptExport.model_validate(raw)


def build_prompt_export(
    winner: Round,
    rounds: Sequence[Round],
    *,
    tool_version: str,
    campaign_id: str,
    cycle_id: str,
    dataset_name: str,
    dataset_hash: str,
    treatment: Treatment | None,
    stop_reason: StopReason,
    finished_at: str,
    formula: str | None,
    own: OwnLevel,
    level: AbilityReading | UnreadAbility | None,
    prompts: dict[str, dict[str, str]],
    request: SentRequest | None,
    bench: BenchScore,
    spend: MeteredSpend,
    who: Who,
) -> PromptExport:
    """*winner* may be the origin round: a campaign that never selected past it exports round 0."""
    election, head = winner.election, winner.head
    selected = None if election.selected is None else winner.vs_reference(election.selected)
    return PromptExport(
        artifact_version=EXPORT_ARTIFACT_VERSION,
        tool_version=tool_version,
        campaign_id=campaign_id,
        cycle_id=cycle_id,
        dataset_name=dataset_name,
        dataset_hash=dataset_hash,
        treatment=treatment,
        stop_reason=stop_reason,
        finished_at=finished_at,
        prompts=prompts,
        tuned_params=strip_rendered_prompt(head.individual.pipeline_params).laid_nodes,
        request=request,
        measurement=ExportMeasurement(
            round=winner.round,
            formula=formula,
            own=own,
            vs_reference=selected,
            vs_origin=winner.origin_panel.lead,
            ability=level,
        ),
        bench=bench,
        spend=spend,
        lineage=export_lineage(rounds, who),
    )


def export_lineage(rounds: Sequence[Round], who: Who) -> list[LineageEntity]:
    """Each proposed arm once, by its first walk: a re-read parent and a re-proposal add nothing."""
    seen: dict[str, OptSearchPoint] = {}
    out: list[LineageEntity] = []
    for rr in rounds:
        for key, arm in rr.proposed.items():
            if key in seen:
                continue
            individual = seen[key] = arm.individual
            lineage = individual.lineage
            parent = next((seen[p] for p in lineage.parent_ids[:1] if p in seen), None)
            out.append(
                LineageEntity(
                    id=key,
                    label=arm.label,
                    was_derived_from=list(lineage.parent_ids),
                    was_generated_by=RoundActivity(
                        round=rr.round if arm.position is None else arm.position.round,
                        authors=[author_said(v.by, who) for v in lineage.variations],
                    ),
                    changes=_delta(individual, parent),
                    changes_description=lineage.changes_description,
                )
            )
    return out


def _delta(individual: OptSearchPoint, parent: OptSearchPoint | None) -> dict[str, Any]:
    """Against no parent on record the candidate is a base layer: every locus it sets."""
    moved = individual.loci() if parent is None else candidate_delta(individual, parent).moved
    return {locus.name: value for locus, value in moved.items()}


def prompt_text(
    prompts: Mapping[str, Mapping[str, str]],
    params: Mapping[str, Mapping[str, Any]],
    said: Sequence[str] = (),
    *,
    skill: bool = False,
) -> str:
    """The prompts as sent, no line of theirs wrapped: under what is *said* of them, a block a step, its settings then
    its prompt; with nothing said, the prompts alone."""
    cut = partial(wrap, width=59, break_long_words=False, break_on_hyphens=False)
    lines, steps = [*chain.from_iterable(map(cut, said))], dict.fromkeys([*params, *prompts])
    for step in steps:
        rest = dict(params.get(step, {}))
        model, provider = rest.pop("model", None), rest.pop("provider", None)
        if len(steps) > 1 and rest:
            lines.append(f"\nstep {step}")
        lines += [] if model is None else cut(f"model {model}" + ("" if provider is None else f" on {provider}"))
        lines += cut(", ".join(f"{key} {v if isinstance(v, str) else json.dumps(v)}" for key, v in rest.items()))
        if (fields := prompts.get(step)) is not None:
            if said or len(prompts) > 1:
                lines.append(f"---- {step}: the {'skill file' if skill else 'prompt, as sent'} ----")
            lines.append("\n\n".join(fields.values()))
    return "\n".join(lines) + "\n"
