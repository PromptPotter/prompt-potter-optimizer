from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, NamedTuple

from promptpotter.domain.phases import CampaignPhase
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope

if TYPE_CHECKING:
    from promptpotter.domain.spend import TokenUsageKind


@dataclass(frozen=True)
class Pass:
    """What a pass of one kind walks and files, declared once; every grading reads its row."""

    kind: MeasurementRole
    # The readings that see its cells; two scopes never pair.
    scopes: frozenset[RoleScope]
    # Its cells are an ARM of their round; any other kind's are a pass beside it.
    arm: bool
    # Asked of the loop's own measurement, which an answer's provenance grade credits.
    deliberate: bool
    # The spend kind its calls bill as, whatever each would otherwise bank as.
    spend: TokenUsageKind | None
    # Re-measured whatever the archive holds: a replay would fabricate a zero spread.
    fresh: bool
    # A run stop ends it short on the cells it took and comes back with it; its caller unwinds the stops it
    # cannot keep (a panel and an overlap top-up keep a budget cut alone).
    keeps: bool
    # The ledger bracket a held-out pass is entered, graded and exited under.
    phase: CampaignPhase | None
    # It sends at Max speed whatever is pressed; else at the operator's press, which a round spends.
    max_speed: bool
    # It ends early on the campaign's degradation checks.
    checks: bool

    @property
    def bracket(self) -> CampaignPhase:
        if self.phase is None:
            raise ValueError(f"a {self.kind} pass is no held-out pass")
        return self.phase


_DECISION = frozenset({RoleScope.DECISION, RoleScope.REPORT})
_REPORT = frozenset({RoleScope.REPORT})


def _pass(
    kind: MeasurementRole,
    scopes: frozenset[RoleScope],
    *,
    arm: bool = False,
    deliberate: bool = True,
    spend: TokenUsageKind | None = None,
    fresh: bool = False,
    keeps: bool = False,
    phase: CampaignPhase | None = None,
    max_speed: bool = False,
    checks: bool = False,
) -> Pass:
    return Pass(kind, scopes, arm, deliberate, spend, fresh, keeps, phase, max_speed, checks)


PASSES: dict[MeasurementRole, Pass] = {
    row.kind: row
    for row in (
        _pass(MeasurementRole.ORIGIN, _DECISION, arm=True),
        _pass(MeasurementRole.PANEL, _DECISION, arm=True, checks=True, keeps=True),
        _pass(MeasurementRole.ADOPTED, _DECISION, arm=True),
        _pass(MeasurementRole.PROPOSER, _DECISION, arm=True),
        _pass(MeasurementRole.OVERLAP, _REPORT, keeps=True),
        # Rows picked because the parent missed them flatter whoever is asked, so it joins no reading.
        _pass(MeasurementRole.TARGETS, frozenset(), keeps=True),
        _pass(
            MeasurementRole.VERIFY,
            _REPORT,
            deliberate=False,
            spend="diagnostic",
            keeps=True,
            phase=CampaignPhase.VERIFY,
            max_speed=True,
            checks=True,
        ),
        _pass(
            MeasurementRole.BENCH,
            frozenset({RoleScope.BENCH}),
            spend="bench",
            keeps=True,
            phase=CampaignPhase.BENCH,
            max_speed=True,
            checks=True,
        ),
        # It re-reads rows already standing, so it joins no reading.
        _pass(
            MeasurementRole.NOISE_FLOOR,
            frozenset(),
            deliberate=False,
            spend="diagnostic",
            fresh=True,
            phase=CampaignPhase.VERIFY,
            max_speed=True,
            checks=True,
        ),
    )
}
assert set(PASSES) == set(MeasurementRole), "a pass kind no row declares"

SCOPE_ROLES: dict[RoleScope, frozenset[MeasurementRole]] = {
    scope: frozenset(kind for kind, row in PASSES.items() if scope in row.scopes) for scope in RoleScope
}


class IndividualWalk[C: tuple[Any, ...]](NamedTuple):
    """A cell is any tuple LEADING with its sample's content key."""

    individual_id: str
    roles: frozenset[MeasurementRole]
    cells: Sequence[C]


def by_individual[C: tuple[Any, ...]](walks: Iterable[IndividualWalk[C]]) -> dict[str, list[IndividualWalk[C]]]:
    """Walks keyed once, so a reader of every individual never re-scans them per individual."""
    keyed: dict[str, list[IndividualWalk[C]]] = {}
    for walk in walks:
        keyed.setdefault(walk.individual_id, []).append(walk)
    return keyed


def individual_cells[C: tuple[Any, ...]](walks: Iterable[IndividualWalk[C]], scope: RoleScope) -> list[C]:
    """One individual's walks' cells in *scope*; nothing is folded: the reader grades these and
    takes ``CellSheet.standing``."""
    visible = SCOPE_ROLES[scope]
    return [cell for walk in walks if walk.roles <= visible for cell in walk.cells]
