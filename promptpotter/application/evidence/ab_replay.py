"""``ab``: a campaign's every recorded decision re-derived off its rows (`mask/divergence.py::replay_verdict`)."""

from collections import Counter
from typing import TYPE_CHECKING

from pydantic import computed_field

from promptpotter.application.mask.divergence import Divergence, ReplayMismatch, find_divergences, replay_verdict
from promptpotter.application.mask.load import load_mask_record
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import DiagnosticError

if TYPE_CHECKING:
    from promptpotter.application.session import Session


class AbReport(FrozenModel):
    campaign_id: str
    cycle_id: str
    evaluator_id: str
    n_cycles: int
    n_rounds: int
    mismatches: list[ReplayMismatch]
    divergences: list[Divergence]
    divergent: list[tuple[str, int]]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def by_kind(self) -> dict[str, int]:
        return dict(Counter(d.kind for d in self.mismatches))


def ab_replay_cycle(hop: CycleHop, session: Session) -> AbReport:
    """The walk is the CAMPAIGN's: a fork shares its parent's measurements, read under its own evaluator."""
    record = load_mask_record(session.store, hop.campaign_id, lens=None, with_replay=True)
    if not any(rnd.round == 0 for cyc in record.cycles if cyc.cycle_id == hop.cycle_id for rnd in cyc.rounds):
        raise DiagnosticError(
            f"{hop.campaign_id}/{hop.cycle_id} has no scored round 0, so it names no origin and "
            "every replayed decision would be read against nothing."
        )
    mismatches: list[ReplayMismatch] = []
    result = find_divergences(record, replay_verdict(record, mismatches))
    n_rounds = sum(len(c.rounds) for c in record.cycles)
    return AbReport(
        campaign_id=hop.campaign_id,
        cycle_id=hop.cycle_id,
        evaluator_id=session.evaluator_setup.evaluator.id,
        n_cycles=len(record.cycles),
        n_rounds=n_rounds,
        mismatches=mismatches,
        divergences=result.divergences,
        divergent=result.divergent,
    )
