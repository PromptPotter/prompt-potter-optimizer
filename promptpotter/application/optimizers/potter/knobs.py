"""The manifest is the one place a number comes from; an `Omittable` knob's is its code default."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, ClassVar, Literal

from pydantic import Field

from promptpotter.application.optimizer_contract import ElectsOnKnobs, LengthKnobs, Omittable
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.evaluator import PartText
from promptpotter.domain.layer_fold import Unbounded
from promptpotter.domain.phase_acts import Coupling
from promptpotter.domain.pool import Access
from promptpotter.domain.scoring import MAX_PASS_ROWS, ScoringFormulaError
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.statistics import sign_posterior

CellStrata = Literal["none", "dataset"]

# What a round no arm is crowned in ends on, so what the next round mutates from: the line's parent (``crowned``,
# plus selection), its leader where the adopted did not beat it (``not_lost``, a neutral move), or its leader
# whatever it read (``leading``, comma selection). The declared pick is always a crown.
NextParent = Literal["crowned", "not_lost", "leading"]

# How each crown potter ships or documents crowns, as the election's prompt line states it (`crown_said`).
_CROWN_SAID: dict[str, str] = {
    "lift(fitness, over=adopted) > 0 and wins(fitness, over=adopted) > losses(fitness, over=adopted)": "by the arm "
    "whose verdicts on the cells it shares with the adopted pick gain the most over the pick's, any net gain crowning",
    "sign_test(fitness, over=rivals)": "by an arm winning more shared cells than it loses past an exact sign test on "
    "them, Holm-corrected across the round's arms",
    "e_process(fitness, over=rivals)": "by an arm winning more shared cells than it loses past an anytime-valid "
    "e-process on them",
}


def crown_said(crown: str) -> str:
    return _CROWN_SAID.get(crown, f"by the crown {crown}, read on the cells each arm shares with the adopted pick")


class EscalationLadder(StrEnum):
    """The two predicates are the ONE question every fire site asks, so no site re-derives depth from a patience."""

    L1 = "l1"
    L1_L2 = "l1_l2"
    FULL = "full"

    @property
    def fires_l2(self) -> bool:
        return self is not EscalationLadder.L1

    @property
    def fires_l3(self) -> bool:
        return self is EscalationLadder.FULL


class AdaptiveQueueKnobs(StrictModel):
    sp_budget_round: Annotated[int, Knob(Estimand.SELECTION)] = Field(
        ge=1,
        le=MAX_PASS_ROWS,
        description="Per-round eval budget — how many cells each candidate is scored on per "
        "round. The search split is the bank; each round draws this many cells from it at "
        "random. Not the pool's size. Measuring is paid by the cell: twice the cells is up to "
        "twice that bill, for a surer pick.",
    )

    per_round_resubset: Annotated[bool, Knob(Estimand.SELECTION, Estimand.GATE)] = Field(
        description=(
            "On: each round draws a fresh seeded scoring subset from the search split, blind to "
            "every outcome, held FROZEN to the campaign-start selection while the δ ruler is cold "
            "and thawed once it locks; every cross-round comparison reads the one θ ruler, so the "
            "shifting subset stays comparable. Off: the campaign-start selection (the bank's "
            "deterministic prefix) every round."
        )
    )

    strata: Annotated[CellStrata, Knob(Estimand.SELECTION)] = Field(
        description="What a round's draw is spread over. `none` draws the budget off the whole "
        "pool; `dataset` gives each dataset its cells measure an equal share — so a mixed pool "
        "never fills a round from one stratum. A stratum short of its share hands the rest to the "
        "others."
    )


class PanelShareKnobs(StrictModel):
    """How much evidence a node's prompt carries beyond the panels its layout makes mandatory."""

    discretionary_chars: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description=(
            "The most characters the node's discretionary panels fill, placed in layout order: a "
            "whole panel that does not fit is dropped, a divisible one thinned by rows. Its "
            "mandatory panels are placed whatever they cost, outside it."
        ),
    )


class TranscriptKnobs(PanelShareKnobs):
    """How much of the line's failing rows' runs a node reads in ``sample_transcripts``."""

    transcripts: Annotated[Annotated[int, Field(ge=1)] | Unbounded, Knob(Estimand.SEARCH)] = Field(
        description=(
            "The most rows ``sample_transcripts`` shows, the parent's lowest-scoring misses first; "
            "``unbounded`` shows every one."
        )
    )
    transcript_chars: Annotated[Annotated[int, Field(ge=1)] | Unbounded, Knob(Estimand.SEARCH)] = Field(
        description=(
            "The most characters of the run one row's transcript quotes, its head and tail kept around an "
            "elided middle, the row's query, gold answer, reply and grader's reason cut beside it; "
            "``unbounded`` shows the row whole. A run that loops is head and tail at either."
        )
    )
    transcript_rounds: Annotated[Annotated[int, Field(ge=0)] | Unbounded, Knob(Estimand.SEARCH)] = Field(
        description=(
            "How many of the line's newest rounds ``sample_transcripts`` reads past the parent's own run: on each "
            "row the line already read (`bench/line.py::line_reads`) that the parent does not miss, the newest miss by "
            "a candidate those rounds proposed. ``0`` is the parent's run alone; ``unbounded`` is every round. No "
            "transcript buys a row."
        )
    )


class L1GenerateKnobs(TranscriptKnobs, LengthKnobs):
    n_variants: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description="Candidates per round. Each one more costs its text in the reply and its own walk over the "
        "round's cells, cut short where it is losing.",
    )
    n_variants_steer_cap: Annotated[int, Knob(Estimand.SEARCH), Omittable()] = Field(
        default=3, ge=1, description="The most a steer of ``n_variants`` lays, as times the knob's."
    )
    k_max: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        description=(
            "The most shots a variant may carry per prompt node in ``shots``, drawn by id from the "
            "demo pool's active subset — its access to that pool. ``0`` is ``off``: it withdraws "
            "the ``shots`` field and its panel, as does a campaign declaring no demo pool."
        ),
    )
    pool_window: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description=(
            "The most entries one call shows of each pool it reads — per field for the block pool, "
            "earned blocks first — the rest rotating in by round, so a large active subset costs "
            "no context. A ``closed`` block pool shows its subset whole, its wire's enum."
        ),
    )
    recombine: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        description=(
            "The children a host call may name per call by recombination, ``l1_generate`` adding "
            "them beside its variants: from the RECOMBINATION POOL (the campaign's measured "
            "individuals, highest θ first) a main of the population, the line the child continues, "
            "and a donor of any round giving it a minority of loci, every value a parent's. "
            "``0`` is off: it withdraws the panel and the reply field, so the prompt is bit-for-bit a "
            "no-recombination run. Each child costs a walk over the round's cells, as a variant does."
        ),
    )
    recombination_host: Annotated[Literal["l1_generate", "l2_context"], Knob(Estimand.SEARCH)] = Field(
        description=(
            "Which call writes those children, the pool panel and the reply field moving with it. "
            "``l1_generate``: the call that writes this round's variants. ``l2_context``: a fire, "
            "its children joining the next round's arms."
        )
    )
    block_access: Annotated[Access, Knob(Estimand.SEARCH)] = Field(
        description=(
            "How ``l1_generate`` takes the ``block_pool`` node's pool — the entries of the block "
            "packs that node names which its ``active`` paths keep, led by the blocks earlier "
            "runs on this answer space earned. ``open`` "
            "shows a per-field window of them as material L1 may reuse verbatim, adapt or ignore. "
            "``closed`` makes a pooled field's value one of the active subset's entry ids, an enum "
            "on the wire listing them all, and withdraws every field the subset holds no entry "
            "for; a subset keeping no library entry is refused before any spend. ``off`` shows "
            "nothing, so the prompt is bit-for-bit a no-pool ablation run."
        )
    )
    schema_field_rename: Annotated[bool, Knob(Estimand.SEARCH)] = Field(
        description=(
            "Whether this campaign's L1 may PROPOSE renaming a field of the inner "
            "``l1_generate``'s output schema. Off: its reply schema carries no "
            "``output_schema_field_names``, so no rename can be emitted. It gates the proposal "
            "only: an inner cycle honours a rename it is handed. The wire key is aliased back onto "
            "the real field, so no reader downstream sees it, and a rename the model fails to "
            "honour makes the round unparseable. Unlocking changes the search space, so it rides "
            "a fork, never a resume."
        )
    )


class ElectionKnobs(ElectsOnKnobs):
    couplings: ClassVar[tuple[Coupling, ...]] = (
        Coupling(
            name="pool_parent_without_e_process",
            knobs=("pool_parent", "crown"),
            relation="pool_parent reads a parent's cells again each round it stands; only e_process is valid read again.",
            consequence="this crown calls no e_process, so it would crown a pooled parent past its confidence or never "
            "read what it pooled.",
            severity="refused",
            predicate=lambda k, _: k.pool_parent and not k.pools_parent,
        ),
    )

    admission: Annotated[float, Knob(Estimand.GATE)] = Field(
        ge=sign_posterior(1, 0),
        lt=1.0,
        description=(
            "The confidence a separation over the adopted pick is read at: the confidence of a "
            "``crown``'s ``sign_test`` and ``e_process``; under every crown, escalation's layer reading and "
            "L1's detectable move. A crown calling neither reads none. Never below what one discordant "
            "cell supports (0.75), so no reading of it separates on one cell. Higher → fewer "
            "separations."
        ),
    )
    crown: Annotated[
        str,
        Knob(Estimand.SELECTION),
        PartText(scopes=frozenset({"pair", "field"}), answers="flag", references=frozenset({"adopted", "rivals"})),
    ] = Field(
        description=(
            "The flag an arm is crowned on, a text of the evaluator's language over the adopted pick, re-read on the "
            "round's draw of rows the line never read (`adopted`), or over every arm the election reads at once "
            "(`rivals`); of the arms it reads true for, the one `elects_on` ranks first is crowned. Shipped: "
            "``lift(fitness, over=adopted) > 0 and wins(fitness, over=adopted) > losses(fitness, over=adopted)``, any "
            "net gain, its interval information, which the advance reads. ``sign_test(fitness, over=rivals)``: an "
            "exact sign test on the discordant cells, Holm-corrected across the round's arms. "
            "``e_process(fitness, over=rivals)``: an anytime-valid e-process on the paired discordance. Both read at "
            "``admission``, and a crown on either is the advance."
        )
    )
    next_parent: Annotated[NextParent, Knob(Estimand.SELECTION)] = Field(
        description=(
            "What a round that crowns no arm ends on, so what the next round mutates from; the "
            "declared pick is always the last crown. ``not_lost``: its leader where the adopted "
            "pick did not beat it on ``elects_on`` (a neutral move; the line's own parent "
            "is unread on the draw unless ``pool_parent`` re-reads it, so the line may step onto a "
            "child its parent beats). "
            "``leading``: its leader whatever it read (comma selection). ``crowned``: the line's "
            "parent it held (plus selection)."
        )
    )
    pool_parent: Annotated[bool, Knob(Estimand.SELECTION)] = Field(
        description=(
            "Whether a round entered on a parent the line moved to uncrowned re-reads it on the "
            "adopted pick's cells, the election reading it as one more of the crown's `rivals` on the "
            "cells it won and lost over the pick across every round it stood. Crossing crowns it. "
            "Buys at most one panel of cells in each such round. Refused under a ``crown`` that "
            "calls no ``e_process``, the one row valid read again."
        )
    )

    @property
    def pools_parent(self) -> bool:
        """Read off the calls `crown` compiles to; one that does not compile calls none, and its own refusal says so."""
        try:
            return self.pool_parent and "e_process" in compile_expression(self.crown, source="crown").calls
        except ScoringFormulaError:
            return False

    @property
    def crowned_at(self) -> float | None:
        """The confidence `crown` reads at, so the crown IS the advance; ``None`` where it calls no row read at one."""
        return self.admission if compile_expression(self.crown, source="crown").at_admission else None


def _above_the_ladder(knob: str, rung: str) -> Coupling:
    """*knob* is read only under the `EscalationLadder` predicate *rung*: set off the manifest's
    value on a ladder that never climbs there, it is inert."""
    return Coupling(
        name=f"{knob}_above_the_ladder",
        knobs=(knob, "escalation_ladder"),
        relation=f"{knob} is read only on a rung `escalation_ladder` climbs to.",
        consequence=(
            f"{knob} is set off the manifest's value, but the ladder never climbs to the rung "
            "that reads it, so the setting is inert."
        ),
        severity="inert",
        predicate=lambda k, f: not getattr(k.escalation_ladder, rung) and getattr(k, knob) != getattr(f.declared, knob),
    )


@dataclass(frozen=True)
class LadderRung:
    """On an `EscalationKnobs` field: the `EscalationLadder` predicate it is read under (a patience paces the next
    rung's climb), ``None`` where the ladder does not gate it."""

    rung: Literal["fires_l2", "fires_l3"] | None


class EscalationKnobs(StrictModel):
    # Each gated knob's, off its `LadderRung` (`_ladder_couplings`).
    couplings: ClassVar[tuple[Coupling, ...]]

    l1_patience: Annotated[int, Knob(Estimand.CONTROLLER), LadderRung("fires_l2")] = Field(
        ge=0, description="Consecutive non-improving L1 rounds before L2 fires."
    )
    l2_patience: Annotated[int, Knob(Estimand.CONTROLLER), LadderRung("fires_l3")] = Field(
        ge=0,
        description=(
            "Consecutive non-improving L2 fires before the cycle escalates to L3. "
            "How DEEP the ladder runs is ``escalation_ladder``, never a patience."
        ),
    )
    l3_patience: Annotated[
        Annotated[int, Field(ge=0)] | Unbounded, Knob(Estimand.CONTROLLER), LadderRung("fires_l3")
    ] = Field(
        description=(
            "Consecutive non-improving L3 fires before the cycle stops on "
            "``OPTIMIZER_EXHAUSTED``. ``unbounded`` replans without limit, leaving the round "
            "and spend ceilings as the only stops."
        )
    )
    escalation_ladder: Annotated[EscalationLadder, Knob(Estimand.CONTROLLER), LadderRung(None)] = Field(
        description=(
            "How far up the L1 → L2 → L3 ladder this campaign may climb, the ablation arm. "
            "``full``: the whole ladder. ``l1_l2``: L2 fires and L3 never, its layout-refusal "
            "trigger included. ``l1``: no layer above L1 fires, so neither the ``l2_context`` nor "
            "the ``l3_plan`` prompt is composed. A patience paces the ladder and never shortens "
            "it, and L1's own prompt is identical across the arms: they differ in what the loop "
            "does, never in what it says."
        )
    )
    rebase_capability: Annotated[bool, Knob(Estimand.CONTROLLER), LadderRung("fires_l2")] = Field(
        description=(
            "Whether L2 and L3 may propose a fork. On: on a fire whose exploration budget is not "
            "TIGHT, the ``rebase_capability`` directive renders into their prompt and "
            "``fork_proposal`` is on their reply schema; the runner mints a sibling cycle off each "
            "one that changes something, its rounds charged to the line. Off, or on a TIGHT fire: "
            "neither the directive nor the field is offered, the ablation arm with a fixed trajectory."
        )
    )
    reelect_capability: Annotated[bool, Knob(Estimand.CONTROLLER), LadderRung("fires_l2")] = Field(
        description=(
            "L2/L3 re-election, a ``fork_proposal`` naming ``stand_on``. When True and "
            "``rebase_capability`` holds, the ``rebase_capability`` injection adds the "
            "ELECTIONS table (each round's pick, locked in or on the full panel, its later "
            "reads as the parent, the arms it beat) and the STAND ON panel (each arm read against "
            "the arm the line stands on); L2 + L3 may stand the fork on any arm listed there, "
            "its round restated ``reelected`` onto that arm on the fork's ledger, unless the arm "
            "was cut or reads lower (``escalation.py::stand_decline``). When "
            "False, the table renders nowhere and the field is off the wire."
        )
    )
    terminate_capability: Annotated[bool, Knob(Estimand.CONTROLLER), LadderRung("fires_l2")] = Field(
        description=(
            "Whether L2 and L3 may stop the cycle. On: only on a fire whose round measured an "
            "evidence-starved node does the ``terminate_capability`` directive render into their "
            "prompt and ``terminate_proposal`` sit on their reply schema; one naming a reason stops "
            "the cycle ``OPTIMIZER_ABORT``, HALTED with no fork, and a blank one is ignored. Who "
            "owns the abort is read off what its line filed, never its reason "
            "(``domain/l4/proxies.py::abort_owner``). Off: neither the directive nor the field is "
            "offered, the ablation arm matching a no-terminate baseline."
        )
    )


def _ladder_couplings() -> tuple[Coupling, ...]:
    """Each `EscalationKnobs` field's under the rung its one `LadderRung` names; a field naming none does not import."""
    rungs = {
        knob: [mark.rung for mark in field.metadata if isinstance(mark, LadderRung)]
        for knob, field in EscalationKnobs.model_fields.items()
    }
    assert all(len(held) == 1 for held in rungs.values()), f"each knob declares one LadderRung: {rungs}"
    return tuple(_above_the_ladder(knob, rung) for knob, (rung,) in rungs.items() if rung is not None)


EscalationKnobs.couplings = _ladder_couplings()
