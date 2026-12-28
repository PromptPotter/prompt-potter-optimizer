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

from promptpotter.domain.bench import BenchReading, bench_said
from promptpotter.domain.connector import MeasuredUnit, unit_count
from promptpotter.domain.dashboard_rows import Candidate
from promptpotter.domain.export import ExportTier, PromptExport
from promptpotter.domain.hierarchy import HierarchyCandidate, HierarchyCycle, HierarchyRound
from promptpotter.domain.paired_reading import ReadPair, level_text
from promptpotter.domain.said import said_text
from promptpotter.domain.scoring import GradedParts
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
        """An Agent Skills name: lowercase, digits and hyphens, at most 64."""
        slug = re.sub(r"[^a-z0-9]+", "-", f"{self.dataset_name}-{self.cycle_id}".lower())
        return slug.strip("-")[:64].rstrip("-")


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
    no_export: str,
) -> ExportFiles:
    """*no_export* says why ``export`` is absent, for the tiers that cannot stand without it."""

    def required_export() -> PromptExport:
        if export is None:
            raise ConflictError(f"The {tier} tier carries export.json, and {no_export}")
        return export

    base = provenance.base
    match tier:
        case "chat":
            return ExportFiles(f"{base}-chat", {"candidates.txt": chat_text(cycle, line, unit)})
        case "report":
            text = "\n".join([*provenance_lines(provenance, "report"), "", chat_text(cycle, line, unit)])
            return ExportFiles(f"{base}-report", {"report.txt": text})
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
        case "package":
            winner = required_export()
            return ExportFiles(
                base,
                {
                    "SKILL.md": skill_md(winner, provenance),
                    **{f"prompts/{node}.md": winner.render(node) + "\n" for node in winner.prompts},
                    "export.json": winner.to_json(),
                    "evidence/candidates.jsonl": candidates_jsonl(cycle, line),
                },
            )
        case _:
            assert_never(tier)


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


def chat_text(cycle: HierarchyCycle, line: ServedLine, unit: MeasuredUnit) -> str:
    """One block per candidate in round order, every number a served one under its served name."""
    arms = _live(cycle, line)
    label_of = {c.address: c.label for c, _ in arms}
    lines = [
        f"candidates of {cycle.label} · {len(arms)} rows · elected on {cycle.facts.elects_on or '—'} · in round order"
    ]
    # Each level under its part's name; under its role's word where the campaign's config is unread.
    parts = cycle.facts.graded_parts or GradedParts(fitness="fitness", composite="composite", hit="hit")
    for c, served in arms:
        lines += ["", *_arm_lines(c, served, label_of, unit, parts)]
    return "\n".join(lines) + "\n"


def _arm_lines(
    c: HierarchyCandidate, served: Candidate, label_of: dict[str, str], unit: MeasuredUnit, parts: GradedParts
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
    own = r.own
    fitness = f"{parts.fitness} " + ("—" if own is None or own.fitness is None else f"{own.fitness.text} n={own.n}")
    composite = "" if own is None or own.composite is None else f" · {parts.composite} {own.composite.point}"
    out.append(f"  {walk}{cells} · {fitness}{composite}")

    if r.why is not None:
        out.append(f"  {r.why}")
    if isinstance(pair := r.vs_reference, ReadPair):
        out.append(f"  {r.vs_reference_name}: lift {pair.headline.estimate.text}")

    loci = list(dict.fromkeys(locus for v in c.facts.variations for locus in v.loci))
    description = " ".join(r.changes_description.split())
    if loci or description:
        changed = f"changed {', '.join(loci)}" if loci else ""
        out.append(f"  {' — '.join(part for part in (changed, description) if part)}")

    extras: list[str] = []
    if isinstance(bench := served.bench and served.bench.read_on(r.arm), BenchReading):
        shown = "—" if bench.level is None else bench.level.text
        extras.append(f"bench {shown} n={bench.n} held out")
    if isinstance(verify := served.verify and served.verify.reading, VerifyReading):
        fresh = verify.fresh
        extras.append(
            f"verify {parts.fitness} {'—' if fresh.fitness is None else fresh.fitness.point} on "
            f"{unit_count(fresh.n, unit)} fresh, {VERIFY_STRATEGY_LABELS[verify.strategy]}"
        )
    if (overlap := served.overlap) is not None:
        extras.append(f"overlap {level_text(overlap.rate, overlap.unit)} on {unit_count(overlap.n, unit)} shared")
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
            "`on_origin_panel.rate`, the one set of cells they share, read where the campaign's `origin_panel_cells` is "
            "above 0 or a pick's rounds held every origin row. A null is a reading not taken, never a zero.",
            "",
            "```",
            *provenance_lines(p, "notebook"),
            "```",
            "",
        ]
    )


def skill_md(export: PromptExport, p: ExportProvenance) -> str:
    """Agent Skills' envelope: ``name`` and ``description`` required, the binding in ``metadata``."""
    models = ", ".join(f"{node}={model}" for node, model in p.models.items()) or "—"
    bench = said_text(bench_said(export.bench, export.campaign_id))
    m = export.measurement
    description = (
        f"Run the prompt PromptPotter selected for {export.dataset_name} on {models}. "
        "Use it on that model only: an optimized prompt does not carry across models."
    )
    metadata = {
        "model": models,
        "dataset": export.dataset_name,
        "dataset_hash": export.dataset_hash,
        "evaluator": export.bench.evaluator_id,
        "bench": bench,
        "campaign_id": export.campaign_id,
        "cycle_id": export.cycle_id,
        "tool_version": export.tool_version,
    }
    fitness = m.own.fitness
    level = "—" if fitness is None else fitness.text

    run = [
        f"- `{node}`: send `prompts/{node}.md` as its prompt, on "
        f"`{export.tuned_params.get(node, {}).get('model', '—')}`; the rest of its params are "
        f"`export.json` → `tuned_params.{node}`."
        for node in export.prompts
    ]
    return "\n".join(
        [
            "---",
            f"name: {p.base}",
            f"description: {_yaml_str(description)}",
            "metadata:",
            *(f"  {key}: {_yaml_str(value)}" for key, value in metadata.items()),
            "---",
            "",
            f"# {export.dataset_name} — the selected prompt",
            "",
            "## Run it",
            "",
            *run,
            "",
            "## How good it is",
            "",
            f"- its own level, round {m.round}, under `{m.formula or '—'}`: fitness {level} "
            f"n={m.own.n}, on the rows that chose it — not an estimate",
            f"- held out: {bench}",
            "",
            "## Files",
            "",
            "- `export.json` — the machine record: the prompt by field name, its provenance, and `lineage`, every "
            "candidate as a delta over its parent (PROV-O keys, JSON-LD `@context`).",
            "- `evidence/candidates.jsonl` — every candidate's served reading, one record each, all "
            "of this `campaign_id` and `cycle_id` (arm keys only, no address).",
            "",
        ]
    )
