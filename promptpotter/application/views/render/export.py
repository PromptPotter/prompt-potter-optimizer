"""The export tiers: one serializer each, over facts the backend already serves, for every surface."""

import io
import json
import re
import zipfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Any, assert_never

from pydantic import BaseModel

from promptpotter.domain.bench import BenchReading
from promptpotter.domain.connector import MeasuredUnit, unit_count
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.dashboard_rows import Candidate
from promptpotter.domain.export import ExportTier, PromptExport, SentRequest
from promptpotter.domain.hierarchy import HierarchyCandidate, HierarchyCycle, HierarchyRound
from promptpotter.domain.paired_reading import ReadPair, level_said
from promptpotter.domain.treatment import Treatment
from promptpotter.domain.verification import VERIFY_STRATEGY_LABELS, VerifyReading
from promptpotter.shared.errors import ConflictError


@dataclass(frozen=True)
class ExportProvenance:
    """What a reader needs to find the run again: the header every tier carries."""

    tool_version: str
    campaign_id: str
    cycle_id: str
    dataset_name: str
    dataset_hash: str
    # What the round that measured the selection ran under; ``None`` where no round closed.
    treatment: Treatment | None
    # By node, the model the selection runs on.
    models: dict[str, str]
    # The cycle's own ledger line its served state stands at; ``None`` before its wiring.
    ledger_offset: int | None

    @property
    def base(self) -> str:
        return _slug(self.dataset_name, self.cycle_id)[:64].rstrip("-")


def _slug(*names: str) -> str:
    """A name on any system: lowercase, digits and hyphens."""
    return re.sub(r"[^a-z0-9]+", "-", "-".join(names).lower()).strip("-")


@dataclass(frozen=True)
class ExportFiles:
    """One tier's files by path under ``name``, the folder or download it is saved as."""

    name: str
    files: dict[str, str]

    @property
    def single(self) -> str | None:
        return next(iter(self.files.values())) if len(self.files) == 1 else None

    @property
    def download_name(self) -> str:
        if len(self.files) == 1:
            return f"{self.name}{PurePosixPath(next(iter(self.files))).suffix}"
        return f"{self.name}.zip"

    def zipped(self) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
            for path, text in self.files.items():
                archive.writestr(f"{self.name}/{path}", text)
        return buf.getvalue()


# The served dashboard's line by address: what each of the tree's candidates ran beside its reading.
type ServedLine = Mapping[str, Candidate]


def export_files(
    tier: ExportTier,
    cycle: HierarchyCycle,
    line: ServedLine,
    provenance: ExportProvenance,
    *,
    unit: MeasuredUnit,
    export: PromptExport | None,
    prompt: str | None,
    candidate: str,  # The exported prompt's label.
    answered: str,  # How the run answered a row, in words.
    changed: Mapping[ArmKey, str | None],  # What each arm changed of its parent, in words.
) -> ExportFiles:
    def required_export() -> PromptExport:
        if export is None:
            raise ConflictError(
                f"The {tier} tier carries export.json, and this cycle has none: it is written when the cycle ends "
                "with a round closed"
            )
        return export

    def required_request() -> SentRequest:
        if (request := required_export().request) is not None:
            return request
        raise ConflictError(
            f"This run answered each row {answered}. One call would answer differently. Take the prompts "
            "(`--tier prompt`) and the settings (`--tier deploy`) into that program."
        )

    base = provenance.base
    match tier:
        case "prompt":
            if prompt is None:
                raise ConflictError("The prompt tier has no prompt yet: this cycle's start prompt has not been sent")
            return ExportFiles(f"{base}-prompt", {"prompt.txt": prompt})
        case "chat":
            return ExportFiles(f"{base}-chat", {"candidates.txt": chat_text(cycle, line, unit, changed)})
        case "report":
            text = "\n".join([*provenance_lines(provenance, "report"), "", chat_text(cycle, line, unit, changed)])
            return ExportFiles(f"{base}-report", {"report.txt": text})
        case "curl":
            return ExportFiles(f"{base}-curl", {"request.txt": curl_text(required_request())})
        case "preset":
            text = preset_text(required_request(), _slug(provenance.campaign_id, candidate))
            return ExportFiles(f"{base}-preset", {"preset.txt": text})
        case "notebook":
            return ExportFiles(
                f"{base}-notebook",
                {
                    "candidates.jsonl": candidates_jsonl(cycle, line),
                    "README.md": dataset_card(provenance, "candidates.jsonl"),
                },
            )
        case "deploy":
            return ExportFiles(f"{base}-export", {"export.json": required_export().to_json()})
        case _:
            assert_never(tier)


def curl_text(sent: SentRequest) -> str:
    """One command a POSIX shell and an "import cURL" read alike. The body is plain ASCII and holds no single quote and no
    doubled backslash, which a Windows curl, a parser or the fish shell each reads as something else."""
    body = json.dumps(sent.body).replace("\\\\", "\\u005c").replace("'", "\\u0027")
    key = f'-H "Authorization: Bearer ${sent.key_variable}"'
    return f"curl -X POST {sent.address} {key} -H 'Content-Type: application/json' -d '{body}'\n"


def preset_text(sent: SentRequest, name: str) -> str:
    gateway = "https://openrouter.ai/api/v1"
    if not sent.address.startswith(gateway):
        raise ConflictError(f"OpenRouter alone keeps a preset, and this run asked {sent.address}: take `--tier curl`")
    stored = {"address": f"{gateway}/presets/{name}/chat/completions", "key_variable": "OPENROUTER_MANAGEMENT_KEY"}
    said = f"You run this, with your own management key; @preset/{name}, typed as the model, is then the whole setup."
    return f"{curl_text(sent.model_copy(update=stored))}# {said}\n"


def provenance_lines(p: ExportProvenance, kind: str) -> list[str]:
    """The first line is the stamp every copy opens with, so a paste back is recognised."""
    stamp = json.dumps({"tool": "promptpotter", "kind": kind, "tool_version": p.tool_version})
    models = ", ".join(f"{node}={model}" for node, model in p.models.items()) or "—"
    t = p.treatment
    ran = "—" if t is None else f"{t.optimizer} {t.version} · manifest {t.manifest} · behaviour {t.behaviour}"
    return [
        stamp,
        f"campaign {p.campaign_id} · cycle {p.cycle_id}",
        f"dataset {p.dataset_name} · dataset_hash {p.dataset_hash}",
        f"optimizer {ran}",
        f"model {models}",
        f"ledger offset {'—' if p.ledger_offset is None else p.ledger_offset}",
    ]


def _live(cycle: HierarchyCycle, line: ServedLine) -> list[tuple[HierarchyCandidate, Candidate]]:
    """The live side of each supersede cut (a retired tail doubles its round), each as the line serves it: an arm
    announced since the line was read is on neither."""
    return [
        (c, line[c.address])
        for rnd in cycle.children
        if isinstance(rnd, HierarchyRound)
        for c in rnd.children
        if c.tag("superseded") is None and c.address in line
    ]


def chat_text(cycle: HierarchyCycle, line: ServedLine, unit: MeasuredUnit, changed: Mapping[ArmKey, str | None]) -> str:
    """One block per candidate in round order, every number a served one under its served name."""
    arms = _live(cycle, line)
    label_of = {c.address: c.label for c, _ in arms}
    lines = [
        f"candidates of {cycle.label} · {len(arms)} rows · elected on {cycle.facts.elects_on or '—'} · in round order"
    ]
    for c, served in arms:
        lines += ["", *_arm_lines(c, served, label_of, unit, changed.get(c.facts.reading.arm.key))]
    return "\n".join(lines) + "\n"


def _arm_lines(
    c: HierarchyCandidate, served: Candidate, label_of: dict[str, str], unit: MeasuredUnit, changed: str | None
) -> list[str]:
    r = c.facts.reading
    # The served descent, by address: a parent off this cycle is named by its address.
    parents = [label_of.get(a, a) for a in (c.facts.descends_from, c.facts.donor) if a is not None]
    verdict = c.tag("verdict")
    head = [
        c.label,
        f"R{r.arm.round}",
        f"parent {' x '.join(parents)}" if parents else "origin",
        "—" if verdict is None else verdict.label,
    ]
    out = ["  ".join(head)]

    walk = " · ".join(w for w in (r.state, r.end) if w is not None)
    scored, count = r.samples.scored, r.samples.count
    cells = ""
    if scored is not None:
        cells = f" {unit_count(scored, unit) if count is None else count.value}"
    levels = ""
    if (own := r.own) is not None:
        band = "" if own.fitness is None or own.fitness.band is None else f" {own.fitness.band}"
        levels = f" · {level_said(own.graded_parts.fitness, own.fitness)}{band}"
        levels += f" · {level_said(own.graded_parts.composite, own.composite)}"
    out.append(f"  {walk}{cells}{levels}")

    if r.why is not None:
        out.append(f"  {r.why}")
    if isinstance(pair := r.vs_reference, ReadPair):
        out.append(f"  {r.vs_reference_name}: lift {pair.headline.estimate.text}")

    description = " ".join(r.changes_description.split())
    if said := [part for part in (changed and f"changed {changed}", description) if part]:
        out.append(f"  {' — '.join(said)}")

    extras: list[str] = []
    if isinstance(bench := served.bench and served.bench.read_on(r.arm), BenchReading):
        shown = "—" if bench.level is None else bench.level.text
        extras.append(f"bench {shown} n={bench.n} held out")
    if isinstance(verify := served.verify and served.verify.reading, VerifyReading):
        fresh = level_said(verify.fresh.graded_parts.fitness, verify.fresh.fitness)
        extras.append(f"verify {fresh} fresh, {VERIFY_STRATEGY_LABELS[verify.strategy]}")
    if (overlap := served.overlap) is not None and (n := overlap.level.n) is not None:
        extras.append(f"overlap {overlap.level.point} on {unit_count(n, unit)} shared")
    if extras:
        out.append(f"  {' · '.join(extras)}")
    return out


def _dumped(model: BaseModel | None) -> dict[str, Any] | None:
    # Its own door: a dict's serializer meets a class no one has dumped yet unbuilt (`StrictModel`), and raises.
    return None if model is None else model.model_dump(mode="json")


def _flat(value: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, item in value.items():
        if isinstance(item, dict):
            out |= _flat(item, f"{prefix}{key}.")
        else:
            out[f"{prefix}{key}"] = item
    return out


# A pair member's address path repeats the cycle every record sits in, which the card states once.
_CYCLE_ADDRESS: dict[str, Any] = {"vs_reference": {"a": {"address": {"path"}}, "b": {"address": {"path"}}}}


def candidate_records(cycle: HierarchyCycle, line: ServedLine) -> list[dict[str, Any]]:
    """One flat record per candidate, its reading keyed by the names the API serves it under."""
    return [
        {
            "label": c.label,
            "id": c.facts.individual,
            "descends_from": c.facts.descends_from,
            "donor": c.facts.donor,
            "verdict": None if (verdict := c.tag("verdict")) is None else verdict.value,
            "stands": c.facts.stands,
            "loci": list(dict.fromkeys(locus for v in c.facts.variations for locus in v.loci)),
            "members": [v.node for v in c.facts.variations],
            **_flat(c.facts.reading.model_dump(mode="json", exclude=_CYCLE_ADDRESS)),
            **_flat(
                {
                    "bench": _dumped(served.bench and served.bench.read_on(served.reading.arm)),
                    "verify": _dumped(served.verify and served.verify.reading),
                    "launches_unreplayed": served.unreplayed,
                    "spend": _dumped(served.spend),
                    "on_origin_panel": _dumped(served.overlap),
                }
            ),
        }
        for c, served in _live(cycle, line)
    ]


def candidates_jsonl(cycle: HierarchyCycle, line: ServedLine) -> str:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in candidate_records(cycle, line))


def _yaml_str(text: str) -> str:
    """A JSON string is a YAML double-quoted scalar, so no YAML library is needed."""
    return json.dumps(text, ensure_ascii=False)


def dataset_card(p: ExportProvenance, data_file: str) -> str:
    """A Hugging Face dataset card: YAML frontmatter, then what one record is."""
    return "\n".join(
        [
            "---",
            f"pretty_name: {_yaml_str(f'{p.dataset_name} candidates, {p.cycle_id}')}",
            "tags:",
            "- promptpotter",
            "- prompt-optimization",
            "configs:",
            "- config_name: default",
            f"  data_files: {data_file}",
            "---",
            "",
            f"# {p.dataset_name} candidates — {p.cycle_id}",
            "",
            f"`{data_file}` holds one record per candidate this cycle measured, in round order, all of the one "
            "campaign and cycle below, so a record carries arm keys and no cycle address. It is keyed by the names the "
            "PromptPotter API serves (`arm.label`, `own.fitness.value`, `vs_reference.headline.estimate.value`, …). A "
            "level is read on the candidate's own round's cells, so two rows of different rounds are compared only on "
            "`on_origin_panel.level.value`, the one set of cells they share, read where the campaign's "
            "`origin_panel_cells` is above 0 or a pick's rounds held every origin row. A null is a reading not taken, never a zero.",
            "",
            "```",
            *provenance_lines(p, "notebook"),
            "```",
            "",
        ]
    )
