"""The manifest is the one place a number comes from; an `Omittable` knob's is its code default."""

from enum import StrEnum
from typing import Annotated, ClassVar, Literal

from pydantic import Field

from promptpotter.application.optimizer_contract import LengthKnobs, Omittable
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.crowning_bar import CrowningStatistic, NextParent
from promptpotter.domain.layer_fold import Unbounded
from promptpotter.domain.phase_acts import Coupling
from promptpotter.domain.pool import Access
from promptpotter.domain.scoring import MAX_PASS_ROWS
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.statistics import sign_posterior

CellStrata = Literal["none", "dataset"]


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
        "random. Not the pool's size.",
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
            "row the line already read (`facade.py::line_reads`) that the parent does not miss, the newest miss by "
            "a candidate those rounds proposed. ``0`` is the parent's run alone; ``unbounded`` is every round. No "
            "transcript buys a row."
        )
    )


class L1GenerateKnobs(TranscriptKnobs, LengthKnobs):
    n_variants: Annotated[int, Knob(Estimand.SEARCH)] = Field(ge=1, description="Candidates per round")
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
            "no-recombination run."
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


class ElectionKnobs(StrictModel):
    couplings: ClassVar[tuple[Coupling, ...]] = (
        Coupling(
            name="pool_parent_under_sign_test",
            knobs=("pool_parent", "crown"),
            relation="pool_parent reads a parent's cells again each round it stands; the sign test is valid read once.",
            consequence="a pooled parent under crown=sign_test would crown past the confidence admission states.",
            severity="refused",
            predicate=lambda k, _: k.pool_parent and k.crown == "sign_test",
        ),
        Coupling(
            name="pool_parent_under_paired_point",
            knobs=("pool_parent", "crown"),
            relation="pool_parent pools evidence toward a confidence; crown=paired_point crowns on any net gain.",
            consequence="the point crown reads no pooled evidence, so no parent is re-read and the setting is inert.",
            severity="inert",
            predicate=lambda k, _: k.pool_parent and k.crown == "paired_point",
        ),
    )

    admission: Annotated[float, Knob(Estimand.GATE)] = Field(
        ge=sign_posterior(1, 0),
        lt=1.0,
        description=(
            "The confidence a separation over the adopted pick is read at: the confidence of "
            "``sign_test`` and ``e_process``; under every crown, escalation's layer reading and "
            "L1's detectable move. The point crown reads none. Never below what one discordant "
            "cell supports (0.75), so no reading of it separates on one cell. Higher → fewer "
            "separations."
        ),
    )
    crown: Annotated[CrowningStatistic, Knob(Estimand.SELECTION)] = Field(
        description=(
            "What an arm is crowned on over the adopted pick, re-read on the round's draw of rows "
            "the line never read (`crowning_bar.py::CrowningBar`); every reading needs more cells "
            "won than lost. "
            "``paired_point``: its mean paired verdict lift, the green bar's point, above zero; "
            "its interval is information, which the advance reads. "
            "``sign_test``: an exact sign test on the discordant cells, Holm-corrected across "
            "the round's arms. ``e_process``: an anytime-valid e-process on the paired "
            "discordance."
        )
    )
    next_parent: Annotated[NextParent, Knob(Estimand.SELECTION)] = Field(
        description=(
            "What a round that crowns no arm ends on, so what the next round mutates from; the "
            "declared pick is always the last crown. ``not_lost``: its leader where the adopted "
            "pick did not beat it on what the crown ranks (a neutral move; the line's own parent "
            "is unread on the draw unless ``pool_parent`` re-reads it, so the line may step onto a "
            "child its parent beats). "
            "``leading``: its leader whatever it read (comma selection). ``crowned``: the line's "
            "parent it held (plus selection)."
        )
    )
    pool_parent: Annotated[bool, Knob(Estimand.SELECTION)] = Field(
        description=(
            "Whether a round entered on a parent the line moved to uncrowned re-reads it on the "
            "adopted pick's cells, the election reading it as one more subject of the bar on the "
            "cells it won and lost over the pick across every round it stood. Crossing crowns it. "
            "Buys at most one panel of cells in each such round. Read under ``crown: e_process`` "
            "alone, the one bar valid read again; refused under ``sign_test``."
        )
    )

    @property
    def pools_parent(self) -> bool:
        return self.pool_parent and self.crown == "e_process"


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


class EscalationKnobs(StrictModel):
    # Each knob's coupling, under the rung that reads it: a patience paces the next rung's climb.
    couplings: ClassVar[tuple[Coupling, ...]] = tuple(
        _above_the_ladder(knob, rung)
        for knob, rung in (
            ("l1_patience", "fires_l2"),
            ("l2_patience", "fires_l3"),
            ("l3_patience", "fires_l3"),
            *((f"{act}_capability", "fires_l2") for act in ("rebase", "reelect", "terminate")),
        )
    )

    l1_patience: Annotated[int, Knob(Estimand.CONTROLLER)] = Field(
        ge=0, description="Consecutive non-improving L1 rounds before L2 fires."
    )
    l2_patience: Annotated[int, Knob(Estimand.CONTROLLER)] = Field(
        ge=0,
        description=(
            "Consecutive non-improving L2 fires before the cycle escalates to L3. "
            "How DEEP the ladder runs is ``escalation_ladder``, never a patience."
        ),
    )
    l3_patience: Annotated[Annotated[int, Field(ge=0)] | Unbounded, Knob(Estimand.CONTROLLER)] = Field(
        description=(
            "Consecutive non-improving L3 fires before the cycle stops on "
            "``OPTIMIZER_EXHAUSTED``. ``unbounded`` replans without limit, leaving the round "
            "and spend ceilings as the only stops."
        )
    )
    escalation_ladder: Annotated[EscalationLadder, Knob(Estimand.CONTROLLER)] = Field(
        description=(
            "How far up the L1 → L2 → L3 ladder this campaign may climb, the ablation arm. "
            "``full``: the whole ladder. ``l1_l2``: L2 fires and L3 never, its layout-refusal "
            "trigger included. ``l1``: no layer above L1 fires, so neither the ``l2_context`` nor "
            "the ``l3_plan`` prompt is composed. A patience paces the ladder and never shortens "
            "it, and L1's own prompt is identical across the arms: they differ in what the loop "
            "does, never in what it says."
        )
    )
    rebase_capability: Annotated[bool, Knob(Estimand.CONTROLLER)] = Field(
        description=(
            "Whether L2 and L3 may propose a fork. On: on a fire whose exploration budget is not "
            "TIGHT, the ``rebase_capability`` directive renders into their prompt and "
            "``fork_proposal`` is on their reply schema; the runner mints a sibling cycle off each "
            "one that changes something, its rounds charged to the line. Off, or on a TIGHT fire: "
            "neither the directive nor the field is offered, the ablation arm with a fixed trajectory."
        )
    )
    reelect_capability: Annotated[bool, Knob(Estimand.CONTROLLER)] = Field(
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
    terminate_capability: Annotated[bool, Knob(Estimand.CONTROLLER)] = Field(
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
