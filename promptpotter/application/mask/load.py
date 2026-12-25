from promptpotter.application.mask.record import (
    MaskCandidate,
    MaskCycle,
    MaskReading,
    MaskRecord,
    MaskRound,
    SpineCycle,
)
from promptpotter.application.pipeline_resolve import resolved
from promptpotter.application.scoring.closed_rounds import closed_rounds, cycle_bank, origin_cells
from promptpotter.domain.arms import ArmState, arm_elimination, is_electable
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import start_layer
from promptpotter.domain.cycle_index import CycleIndex
from promptpotter.domain.cycle_paths import Lens, lens_part
from promptpotter.domain.cycle_state import OWN_ROUNDS, StandingRounds
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.fork import lens_overrides
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.round import Round
from promptpotter.domain.scoring import NO_CELLS, CellSheet, measured_cells
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError


def mask_reading(sheet: CellSheet, evaluator: Evaluator) -> MaskReading | None:
    """``None`` where no row carries a verdict: no reading, never a 0.0 floor."""
    graded = sheet if sheet.evaluator.id == evaluator.id else evaluator.sheet(cell.facts for cell in sheet)
    if (composite := role_level("composite", graded, banded=False)) is None:
        return None
    fitness = role_level("fitness", graded, banded=False)
    return MaskReading(
        composite=composite.value,
        fitness=None if fitness is None else fitness.value,
        n_scored=len(measured_cells(graded, graded.part("fitness"))),
    )


def load_lineage_spine(stores: Stores, campaign_id: str) -> list[SpineCycle]:
    """Every cycle of the campaign valued off its closes: a fork climbs on its parent's levels."""
    listed = stores.campaigns.campaign_cycles(campaign_id)
    parents = {hop.cycle_id: index.parent_cycle_id for hop, index in listed}

    def depth(cid: str) -> int:
        return 0 if (parent := parents[cid]) is None else 1 + depth(parent)

    cycles: list[SpineCycle] = []
    for hop, index in sorted(listed, key=lambda edge: depth(edge[0].cycle_id)):
        parent = index.parent_cycle_id
        line = stores.campaigns.standing_rounds(hop, moment=None).rounds
        climbed = stores.campaigns.lift_levels(hop)
        if not climbed.picks:
            continue
        # The cycle's OWN closes: a fork's lifted rounds are its parent's simulations.
        own = frozenset(stores.campaigns.read(hop, OWN_ROUNDS).rounds)
        cycles.append(
            SpineCycle(
                cycle_id=hop.cycle_id,
                parent_cycle_id=parent,
                cut_round=index.cut_round,
                level_by_round={rnd: level for rnd, level in climbed.picks.items() if rnd in own},
                pick_by_round={n: rr.head.individual.id for n, rr in line.items() if n in own},
            )
        )
    return cycles


def _mask_eligible(arm: ArmState, sheet: CellSheet, parent: CellSheet) -> bool:
    """``is_electable``, never ``is_leader_eligible``, which lets a collapsed arm top a round that refused it."""
    return is_electable(arm, sheet.cells, parent) and not arm.validation_failures


def _masked(sheet: CellSheet, samples: frozenset[str]) -> CellSheet:
    return sheet.where(lambda cell: cell.key in samples)


def _arm_rows(closed: Round, samples: frozenset[str] | None) -> list[tuple[ArmKey, ArmState, CellSheet]]:
    out: list[tuple[ArmKey, ArmState, CellSheet]] = []
    # A round that proposed none (round 0, on its origin) races its reference alone.
    for key, arm in (closed.proposed or closed.arms).items():
        sheet = closed.rows(key)
        out.append((key, arm, sheet if samples is None else _masked(sheet, samples)))
    return out


def _parent(closed: Round, samples: frozenset[str] | None, carried: CellSheet | None) -> CellSheet | None:
    """Under a sample-set mask a carried full-set bar flips rounds on the mask's asymmetry alone."""
    if samples is None or carried is None:
        return carried
    references = [closed.rows(key) for key in closed.arms if key not in closed.proposed]
    if len(references) != 1:
        return None
    return _masked(references[0], samples) or None


def _mask_candidate(
    key: ArmKey, arm: ArmState, sheet: CellSheet, evaluator: Evaluator, bar: CellSheet, crowned: str
) -> MaskCandidate:
    return MaskCandidate(
        key=key,
        reading=mask_reading(sheet, evaluator),
        is_selected=key == crowned,
        is_eligible=_mask_eligible(arm, sheet, bar),
        abort=_abort_contributor(arm),
    )


def _abort_contributor(arm: ArmState) -> str | None:
    """Never inferred from the cut kind, which cannot tell a collapse from an ε cut."""
    if (elimination := arm_elimination(arm)) is None:
        return None
    gate = elimination.context.get("gate")
    return None if gate is None else str(gate)


def load_mask_record(
    stores: Stores,
    campaign_id: str,
    samples: frozenset[int] | None = None,
    *,
    lens: Lens | None,
    with_replay: bool = False,
) -> MaskRecord:
    campaign = stores.campaigns.campaign(campaign_id)

    # Each cycle's WHOLE line off its chain: a lifted round is crowned where its parent ran it.
    files: dict[str, dict[int, Round]] = {}
    indexes: dict[str, CycleIndex] = {}
    lines: dict[str, StandingRounds] = {}
    for hop, index in stores.campaigns.campaign_cycles(campaign_id):
        cid = hop.cycle_id
        indexes[cid] = index
        lines[cid] = stores.campaigns.standing_rounds(hop, moment=None)
        own = resolved(stores, CampaignCycle(campaign, hop.cycle_id)).evaluator
        files[cid] = {closed.round: closed for closed in closed_rounds(stores, hop, own, moment=None)}

    part = lens_part(lens.body) if lens is not None and lens.kind == "evaluator" else None
    overrides = lens_overrides(part)

    cycles: list[MaskCycle] = []
    for cid, index in indexes.items():
        # ROWS, never a reading: a fork grades its line's winners under the evaluator in effect HERE.
        carried: CellSheet | None = None
        crowns = lines[cid].crowns
        at = CampaignCycle(campaign, cid)
        hop = at.hop
        res = resolved(stores, at)
        if part is not None:
            if part[0] not in (held := res.evaluator.texts):
                raise OperatorInputError(
                    f"a lens lays a part this run's evaluator names, {sorted(held)}: not {part[0]!r}"
                )
            res = res.overlaid(start_layer(overrides))
            origin = origin_cells(stores, campaign, cold=res.evaluator.reads_cold)
            res = res.over_origin(origin) if origin else res
        evaluator = res.evaluator
        # The mask names slots in the bank the cycle drew; its rows pair on keys.
        keys = (
            None
            if samples is None
            else frozenset(k for k, slot in cycle_bank(stores, hop).position_of.items() if slot in samples)
        )
        rounds: list[MaskRound] = []
        for rn in sorted(files[cid]):
            round_file = files[cid][rn]
            crowned = crowns.get(rn, "")
            adopted = round_file.election.adopted
            bar = NO_CELLS if adopted is None else round_file.rows(adopted.arm)
            candidates = [
                _mask_candidate(key, arm, sheet, evaluator, bar, crowned)
                for key, arm, sheet in _arm_rows(round_file, keys)
            ]
            parent_rows = _parent(round_file, keys, carried)
            rounds.append(
                MaskRound(
                    cycle_id=cid,
                    round=rn,
                    candidates=candidates,
                    parent=None if parent_rows is None else mask_reading(parent_rows, evaluator),
                    round_data=round_file if with_replay else None,
                    decisions=lines[cid].decisions.get(rn, []) if with_replay else [],
                )
            )
            won = round_file.rows(ArmKey(crowned)) if crowned else None
            if won:
                carried = won
        cycles.append(
            MaskCycle(cycle_id=cid, parent_cycle_id=index.parent_cycle_id, cut_round=index.cut_round, rounds=rounds)
        )
    return MaskRecord(cycles=cycles, criterion=None if part is None else "=".join(part))
