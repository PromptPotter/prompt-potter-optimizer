import functools
import types
import typing
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from promptpotter.application.optimizer_contract import SelectedOptimizer
from promptpotter.domain.campaign import RunDeclaration
from promptpotter.domain.campaign_config import CampaignConfig, Estimand, Knob
from promptpotter.domain.phase_acts import Coupling, CouplingFacts, CouplingSeverity
from promptpotter.domain.pipeline_params import node_config_path
from promptpotter.domain.said import Tone
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import campaign_defaults
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded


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


def node_decls(selected: SelectedOptimizer) -> dict[tuple[str, ...], KnobDecl]:
    out: dict[tuple[str, ...], KnobDecl] = {}
    for node in selected.member_nodes:
        for decl in knob_decls(selected.member(node).knobs, node_config_path(node)):
            out[decl.path] = decl
    return out


def bench_defaults_pin(root: Root) -> str:
    """`defaults.yaml`'s hash: a bench knob's one default (`campaign_config.py` refuses a code
    default at import); the optimizer's are its ``Treatment.manifest``."""
    return stable_hash(campaign_defaults(root))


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


@dataclass(frozen=True)
class CouplingDecl:
    """A coupling as walked: its knobs on their paths, read on the value *at* its declaring model,
    under *node*'s knobs (``None``: under the run's config)."""

    coupling: Coupling
    node: str | None = None
    at: tuple[str, ...] = ()

    def violated(self, selected: SelectedOptimizer, config: CampaignConfig | None, budget: Budget | None) -> bool:
        own: BaseModel | None = config
        declared = None
        if self.node is not None:
            own, declared = (
                selected.knobs(self.node),
                functools.reduce(getattr, self.at, selected.declared_knobs(self.node)),
            )
        facts = CouplingFacts(budget=budget, declared=declared, selection=selected)
        return self.coupling.violated(functools.reduce(getattr, self.at, own), facts)


def coupling_decls(
    model_cls: type[BaseModel], prefix: tuple[str, ...] = (), node: str | None = None
) -> list[CouplingDecl]:
    """Every coupling *model_cls* and the models it nests declare (a ``couplings`` ClassVar), its
    knobs on their paths under *prefix*: one naming a knob its model lacks points the operator at
    one they cannot set, so it is refused."""
    knobs = {d.dotted for d in knob_decls(model_cls, prefix)}
    out: list[CouplingDecl] = []

    def visit(cls: type[BaseModel], at: tuple[str, ...]) -> None:
        for c in getattr(cls, "couplings", ()):
            paths = tuple(".".join((*prefix, *at, k)) for k in c.knobs)
            if ghosts := sorted(set(paths) - knobs):
                raise RuntimeError(f"{cls.__name__}: coupling {c.name!r} names unknown knobs {ghosts}.")
            out.append(
                CouplingDecl(Coupling(**c.model_dump(exclude={"knobs"}), knobs=paths, predicate=c.predicate), node, at)
            )
        for name, field in cls.model_fields.items():
            inner = _unwrap_optional(field.annotation)
            if (
                not any(isinstance(m, Knob) for m in field.metadata)
                and isinstance(inner, type)
                and issubclass(inner, BaseModel)
            ):
                visit(inner, (*at, name))

    visit(model_cls, ())
    return out


BENCH_COUPLINGS = coupling_decls(CampaignConfig)


def _declared(selected: SelectedOptimizer) -> list[CouplingDecl]:
    """The bench's, each member's in roster order, then each shot count's (`SelectedOptimizer.couplings`)."""
    members = (coupling_decls(selected.member(n).knobs, node_config_path(n), n) for n in selected.member_nodes)
    return [*BENCH_COUPLINGS, *(d for decls in members for d in decls), *map(CouplingDecl, selected.couplings)]


def refused_couplings(selected: SelectedOptimizer) -> list[Coupling]:
    """A member's ``refused`` couplings this selection takes, asked before any run (no config, no budget)."""
    held = (d for d in _declared(selected) if d.node is not None and d.coupling.severity == "refused")
    return [d.coupling for d in held if d.violated(selected, None, None)]


def declared_couplings(selected: SelectedOptimizer) -> list[Coupling]:
    return [d.coupling for d in _declared(selected)]


def check_couplings(selected: SelectedOptimizer, config: CampaignConfig, budget: Budget) -> list[Coupling]:
    return [d.coupling for d in _declared(selected) if d.violated(selected, config, budget)]
