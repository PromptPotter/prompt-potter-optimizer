import types
import typing
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from promptpotter.application.optimizer_contract import NODE_MEMBERS
from promptpotter.domain.campaign import RunDeclaration
from promptpotter.domain.campaign_config import CampaignConfig, Estimand, Knob
from promptpotter.domain.phase_acts import Coupling, CouplingSeverity
from promptpotter.domain.pipeline_params import node_config_path
from promptpotter.domain.said import Tone
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import campaign_defaults
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    from promptpotter.application.optimizer_manifest import ManifestSelection


@dataclass(frozen=True)
class KnobDecl:
    path: tuple[str, ...]
    knob: Knob
    # The field's annotation: what the knob holds.
    annotation: object
    # Its JSON Schema property and the `$defs` it refers into: what its row reads (`knob_row`).
    prop: Mapping[str, Any]
    defs: Mapping[str, Any]

    @property
    def dotted(self) -> str:
        return ".".join(self.path)


def _unwrap_optional(annotation: object) -> object:
    origin = typing.get_origin(annotation)
    if origin is typing.Union or origin is types.UnionType:
        non_none = [a for a in typing.get_args(annotation) if a is not type(None)]
        if len(non_none) == 1:
            return non_none[0]
    return annotation


def knob_decls(model_cls: type[BaseModel], prefix: tuple[str, ...] = ()) -> list[KnobDecl]:
    """Every knob *model_cls* declares, its nested models walked, each on its path under *prefix*."""
    out: list[KnobDecl] = []
    schema = model_cls.model_json_schema()
    for name, field in model_cls.model_fields.items():
        path = (*prefix, name)
        knob = next((m for m in field.metadata if isinstance(m, Knob)), None)
        if knob is not None:
            prop = schema["properties"][field.alias or name]
            out.append(KnobDecl(path, knob, field.annotation, prop, schema.get("$defs") or {}))
            continue
        inner = _unwrap_optional(field.annotation)
        if isinstance(inner, type) and issubclass(inner, BaseModel):
            out.extend(knob_decls(inner, path))
            continue
        raise RuntimeError(
            f"config leaf {'.'.join(path)!r} carries no Knob(...) — an undeclared knob is invisible to the config map "
            "and keys every campaign's measured address. Declare its estimand(s) on the field itself: "
            "`Annotated[<type>, Knob(Estimand.STOPPING)]`."
        )
    return out


KNOBS: dict[tuple[str, ...], KnobDecl] = {d.path: d for d in knob_decls(CampaignConfig)}


def node_decls(selected: ManifestSelection) -> dict[tuple[str, ...], KnobDecl]:
    out: dict[tuple[str, ...], KnobDecl] = {}
    for node in selected.member_nodes:
        for decl in knob_decls(NODE_MEMBERS.get(node).knobs, node_config_path(node)):
            out[decl.path] = decl
    return out


def bench_defaults_pin() -> str:
    """`defaults.yaml`'s hash: a bench knob's one default (`campaign_config.py` refuses a code
    default at import); the optimizer's are its ``Treatment.manifest``."""
    return stable_hash(campaign_defaults())


_UNMEASURED = frozenset({Estimand.SPEND, Estimand.DISPLAY})


def _measured(loop: Mapping[str, Any], prefix: tuple[str, ...]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in loop.items():
        path = (*prefix, key)
        decl = KNOBS.get(path)
        if decl is not None:
            if not set(decl.knob.estimands) <= _UNMEASURED:
                out[key] = value
        elif isinstance(value, Mapping):
            out[key] = _measured(value, path)
        else:
            out[key] = value
    return out


def measured_address(declaration: RunDeclaration) -> dict[str, Any]:
    """What a root id addresses: the declaration less its budget, defaults pin and spend- or display-only keys."""
    spec = declaration.spec
    dumped = spec.model_dump(mode="json", exclude={"budget", "bench_defaults_pin", "loop"})
    purpose = declaration.model_dump(mode="json", include={"purpose"})
    return {**dumped, **purpose, "loop": _measured(spec.loop, ())}


# The badge an ACTIVE coupling wears; an inactive one wears none.
COUPLING_SEVERITY_TONE: Worded[CouplingSeverity, Tone] = Worded(
    {"refused": "danger", "collision": "danger", "inert": "attention"}
)


# Bound to the run: ``predicate`` reads a config and the budget it runs under, a run's own
# (`Session.run_budget`), else the one it declares.
COUPLINGS: tuple[Coupling, ...] = (
    Coupling(
        name="fatal_fastpath_needs_degradation",
        knobs=("optimization.degradation_fatal_fastpath", "optimization.degradation_threshold"),
        relation="The fatal fast-path only runs while the degradation check is armed (degradation_threshold > 0).",
        consequence=(
            "degradation_fatal_fastpath is ON but degradation_threshold is 0, so the "
            "degradation check is disarmed and the fast-path never fires."
        ),
        severity="inert",
        predicate=lambda c, _: c.optimization.degradation_fatal_fastpath and c.optimization.degradation_threshold == 0,
    ),
    Coupling(
        name="lives_no_headroom",
        knobs=("optimization.lives.start", "optimization.budget"),
        relation=("lives stops a stalling run early, but only when the bank can empty before the calendar cap does."),
        consequence=(
            "lives.start ≥ budget.rounds, so hearts can never run out first: the run stops on the calendar. Lower "
            "lives.start to brake a stalling run early, or raise budget.rounds to give it room."
        ),
        severity="inert",
        predicate=lambda c, budget: (
            c.optimization.lives is not None
            and budget.rounds is not None
            and c.optimization.lives.start >= budget.rounds
        ),
    ),
)


def declared_couplings(selected: ManifestSelection) -> list[Coupling]:
    return [*COUPLINGS, *selected.couplings]


def check_couplings(selected: ManifestSelection, config: CampaignConfig, budget: Budget) -> list[Coupling]:
    return [c for c in declared_couplings(selected) if c.violated(config, budget)]


# A coupling naming a knob that does not exist points the operator at one they cannot set.
_declared = {d.dotted for d in KNOBS.values()}
_ghosts = sorted({k for c in COUPLINGS for k in c.knobs} - _declared)
if _ghosts:
    raise RuntimeError(f"COUPLINGS name knobs that are not CampaignConfig leaves: {_ghosts}.")
del _declared, _ghosts
