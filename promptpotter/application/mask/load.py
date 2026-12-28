from promptpotter.application.mask.record import MaskCycle, MaskRecord, SpineCycle
from promptpotter.application.pipeline_resolve import resolved
from promptpotter.application.scoring.closed_rounds import closed_rounds, origin_cells
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.cycle_paths import CycleHop, Lens, lens_part
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.layer_fold import Layer
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError


def load_lineage_spine(stores: Stores, at: CycleHop) -> list[SpineCycle]:
    """Every cycle of *at*'s campaign valued off its closes, a fork on its parent's levels: those whose ladder stands
    on *at*'s foot and reads the fitness part its does, since no level of another compares with its own."""
    listed = stores.campaigns.campaign_cycles(at.campaign_id)
    under = stores.campaigns.lift_levels(at)
    parents = {hop.cycle_id: index.parent_cycle_id for hop, index in listed}

    def depth(cid: str) -> int:
        return 0 if (parent := parents[cid]) is None else 1 + depth(parent)

    cycles: list[SpineCycle] = []
    for hop, index in sorted(listed, key=lambda edge: depth(edge[0].cycle_id)):
        parent = index.parent_cycle_id
        line = stores.campaigns.standing_rounds(hop, moment=None).rounds
        climbed = stores.campaigns.lift_levels(hop)
        if not climbed.picks or climbed.foot != under.foot:
            continue
        if climbed.parts and under.parts and climbed.parts != under.parts:
            continue
        # The cycle's OWN closes: a fork's lifted rounds are its parent's simulations.
        own = frozenset(stores.campaigns.state(hop, CycleState.own_rounds).rounds)
        cycles.append(
            SpineCycle(
                cycle_id=hop.cycle_id,
                parent_cycle_id=parent,
                cut_round=index.cut_round,
                level_by_round={rnd: level for rnd, level in climbed.picks.items() if rnd in own},
                pick_by_round={n: rr.head for n, rr in line.items() if n in own},
            )
        )
    return cycles


def load_mask_record(stores: Stores, campaign_id: str, *, lens: Lens | None) -> MaskRecord:
    """Every cycle's WHOLE line off its chain (a lifted round is crowned where its parent ran it), graded under the
    cycle's own evaluator, *lens*'s part laid over it."""
    campaign = stores.campaigns.campaign(campaign_id)
    part = lens_part(lens.body) if lens is not None and lens.kind == "evaluator" else None

    cycles: list[MaskCycle] = []
    for hop, index in stores.campaigns.campaign_cycles(campaign_id):
        res = ran = resolved(stores, CampaignCycle(campaign, hop.cycle_id))
        if part is not None:
            if part[0] not in (held := res.evaluator.texts):
                raise OperatorInputError(
                    f"a lens lays a part this run's evaluator names, {sorted(held)}: not {part[0]!r}"
                )
            res = res.overlaid(Layer("start", {"evaluator": dict([part])}))
            origin = origin_cells(stores, campaign)
            res = res.over_origin(origin) if origin else res
        cycles.append(
            MaskCycle(
                cycle_id=hop.cycle_id,
                rounds=sorted(closed_rounds(stores, hop, res.evaluator, moment=None), key=lambda rd: rd.round),
                standing=stores.campaigns.standing_rounds(hop, moment=None),
                optimizer=res.optimizer,
                parent_cycle_id=index.parent_cycle_id,
                cut_round=index.cut_round,
                kept=part is None or res.asks_as(ran),
            )
        )
    return MaskRecord(cycles=cycles, criterion=None if part is None else "=".join(part))
