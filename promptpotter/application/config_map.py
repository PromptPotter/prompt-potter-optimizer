from __future__ import annotations

import functools
import types
import typing
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, NamedTuple

from pydantic import BaseModel

from promptpotter.application.optimizer_contract import NODE_MEMBERS, CountKnob, CouplingSeverity
from promptpotter.domain.campaign import RunDeclaration
from promptpotter.domain.campaign_config import CampaignConfig, Estimand, Knob
from promptpotter.domain.pool import DemoPool
from promptpotter.domain.said import Tone
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import campaign_defaults
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import MemberCoupling
    from promptpotter.application.optimizer_manifest import ManifestSelection


@dataclass(frozen=True)
class KnobDecl:
    path: tuple[str, ...]
    knob: Knob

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


def _walk(model_cls: type[BaseModel], prefix: tuple[str, ...] = ()) -> list[KnobDecl]:
    out: list[KnobDecl] = []
    for name, field in model_cls.model_fields.items():
        path = (*prefix, name)
        knob = next((m for m in field.metadata if isinstance(m, Knob)), None)
        if knob is not None:
            out.append(KnobDecl(path=path, knob=knob))
            continue
        inner = _unwrap_optional(field.annotation)
        if isinstance(inner, type) and issubclass(inner, BaseModel):
            out.extend(_walk(inner, path))
            continue
        raise RuntimeError(
            f"config leaf {'.'.join(path)!r} carries no Knob(...) — an undeclared "
            "knob is invisible to the config map and keys every campaign's measured "
            "address. Declare its estimand(s) on the field itself: "
            "`Annotated[<type>, Knob(Estimand.STOPPING)]`."
        )
    return out


KNOBS: dict[tuple[str, ...], KnobDecl] = {d.path: d for d in _walk(CampaignConfig)}

NODES_PATH = ("optimization", "nodes")


def _node_prefix(node: str) -> tuple[str, ...]:
    return (*NODES_PATH, node, "config")


def node_decls(selected: ManifestSelection) -> dict[tuple[str, ...], KnobDecl]:
    out: dict[tuple[str, ...], KnobDecl] = {}
    for node in selected.member_nodes:
        for decl in _walk(NODE_MEMBERS.get(node).knobs, _node_prefix(node)):
            out[decl.path] = decl
    return out


def member_knob_count() -> int:
    """Every registered member's knob leaves — what the ledger's config-leaf row adds to ``KNOBS``."""
    return sum(len(_walk(m.knobs, _node_prefix(n))) for n, m in NODE_MEMBERS.table.items())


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


class CouplingSeverityInfo(NamedTuple):
    # The badge an ACTIVE coupling wears; an inactive one wears none.
    tone: Tone


COUPLING_SEVERITY_INFO: Worded[CouplingSeverity, CouplingSeverityInfo] = Worded(
    {
        "refused": CouplingSeverityInfo("danger"),
        "collision": CouplingSeverityInfo("danger"),
        "inert": CouplingSeverityInfo("attention"),
    }
)


@dataclass(frozen=True)
class Coupling:
    """``predicate`` is True in the VIOLATING combination, of a config and the budget it runs
    under: a run's own (`LaunchSpan.run_budget`), else the one it declares."""

    name: str
    knobs: tuple[str, ...]
    estimand: Estimand
    relation: str
    consequence: str
    severity: CouplingSeverity
    predicate: Callable[[CampaignConfig, Budget], bool]


COUPLINGS: tuple[Coupling, ...] = (
    Coupling(
        name="fatal_fastpath_needs_degradation",
        knobs=(
            "optimization.degradation_fatal_fastpath",
            "optimization.degradation_threshold",
        ),
        estimand=Estimand.STOPPING,
        relation="The fatal fast-path only runs while the degradation check is armed (degradation_threshold > 0).",
        consequence=(
            "degradation_fatal_fastpath is ON but degradation_threshold is 0, so the "
            "degradation check is disarmed and the fast-path never fires."
        ),
        severity="inert",
        predicate=lambda c, _: (
            c.optimization.degradation_fatal_fastpath and c.optimization.degradation_threshold == 0
        ),
    ),
    Coupling(
        name="lives_no_headroom",
        knobs=("optimization.lives.start", "optimization.budget"),
        estimand=Estimand.STOPPING,
        relation=(
            "lives stops a stalling run early, but only when the bank can empty before the "
            "calendar cap does."
        ),
        consequence=(
            "lives.start ≥ budget.rounds, so hearts can never run out first: the run stops on "
            "the calendar. Lower lives.start to brake a stalling run early, or raise "
            "budget.rounds to give it room."
        ),
        severity="inert",
        predicate=lambda c, budget: (
            c.optimization.lives is not None
            and budget.rounds is not None
            and c.optimization.lives.start >= budget.rounds
        ),
    ),
)


def _member_couplings(selected: ManifestSelection) -> Iterator[Coupling]:
    for member in selected.members:
        node = member.name
        knobs, declared = selected.knobs(node), selected.declared_knobs(node)
        for mc in member.couplings:
            if ghosts := sorted(set(mc.knobs) - set(type(knobs).model_fields)):
                raise RuntimeError(f"{node}: coupling {mc.name!r} names unknown knobs {ghosts}.")
            yield Coupling(
                name=mc.name,
                knobs=(
                    *(".".join((*_node_prefix(node), k)) for k in mc.knobs),
                    *mc.bench_knobs,
                ),
                estimand=mc.estimand,
                relation=mc.relation,
                consequence=mc.consequence,
                severity=mc.severity,
                predicate=functools.partial(_member_predicate, mc, knobs, declared, selected),
            )


def _member_predicate(
    coupling: MemberCoupling,
    knobs: object,
    declared: object,
    selected: ManifestSelection,
    config: CampaignConfig,
    _budget: Budget,
) -> bool:
    return coupling.predicate(config, knobs, declared, selected)


def _draw_couplings(selected: ManifestSelection) -> Iterator[Coupling]:
    """Every member drawing shots by a count of its own: inert where no demo pool is held out."""
    for member in selected.members:
        draw = member.draws.get(DemoPool)
        if not isinstance(draw, CountKnob):
            continue
        yield Coupling(
            name=f"{member.name}.shots_without_demo_pool",
            knobs=(".".join((*_node_prefix(member.name), draw.knob)), "dataset_split"),
            estimand=Estimand.SEARCH,
            relation="An individual's shots are drawn from the demo pool `dataset_split.demo` "
            "holds out.",
            consequence=f"The campaign holds out no demo pool, so {member.name} writes no shot "
            f"and its {draw.knob} is inert.",
            severity="inert",
            predicate=functools.partial(_starves_shots, draw.count(selected, member)),
        )


def _starves_shots(shots: int, config: CampaignConfig, _budget: Budget) -> bool:
    return shots > 0 and config.dataset_split.demo == 0


def declared_couplings(selected: ManifestSelection) -> list[Coupling]:
    return [*COUPLINGS, *_member_couplings(selected), *_draw_couplings(selected)]


def check_couplings(
    selected: ManifestSelection, config: CampaignConfig, budget: Budget
) -> list[Coupling]:
    return [c for c in declared_couplings(selected) if c.predicate(config, budget)]


# A coupling naming a knob that does not exist points the operator at one they cannot set.
_declared = {d.dotted for d in KNOBS.values()}
_ghosts = sorted({k for c in COUPLINGS for k in c.knobs} - _declared)
if _ghosts:
    raise RuntimeError(f"COUPLINGS name knobs that are not CampaignConfig leaves: {_ghosts}.")
del _declared, _ghosts
