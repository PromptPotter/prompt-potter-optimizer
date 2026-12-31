"""The manifest is the one place a number comes from."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, ClassVar, Literal

from pydantic import BaseModel, Field, field_validator

from promptpotter.application.optimizer_contract import LengthKnobs
from promptpotter.application.optimizers.potter.dispatch.library import PANELS, panel_set
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    PANEL_MENU,
    L1CritiqueOutput,
    L1GenerateOutput,
    L2ContextOutput,
    L3PlanOutput,
)
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.domain.campaign_config import Estimand, Knob
from promptpotter.domain.evaluator import PartText
from promptpotter.domain.layer_fold import Unbounded
from promptpotter.domain.phase_acts import Coupling
from promptpotter.domain.scoring import MAX_PASS_ROWS
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.statistics import sign_posterior

CellStrata = Literal["none", "dataset"]

# What a round no arm is crowned in ends on, so what the next round mutates from: the line's parent (``crowned``,
# plus selection), its leader where the adopted did not beat it (``not_lost``, a neutral move), or its leader
# whatever it read (``leading``, comma selection). The declared pick is always a crown.
NextParent = Literal["crowned", "not_lost", "leading"]

#: The `crown` that asks nothing past the rule (`domain/round_ending.py::chosen`).
ANY_GAIN = "any_gain"

# How each crown potter ships or documents crowns, as the election's prompt line states it (`crown_said`).
_CROWN_SAID: dict[str, str] = {
    ANY_GAIN: "by the arm whose verdicts on the cells it shares with the adopted pick gain the most over the pick's, "
    "any net gain crowning",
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
        "random. Not the pool's size.",
    )

    per_round_resubset: Annotated[bool, Knob(Estimand.SELECTION, Estimand.GATE)] = Field(
        description=(
            "On: once the δ ruler is warm, each round draws the search split in a fresh seeded order, "
            "blind to every outcome. Off, or on a cold ruler: in the bank's own order. Either way "
            "the rows the line has not read come first, so each round draws new rows while the "
            "split holds any and pays for them; every cross-round comparison reads the one θ ruler, "
            "so the shifting subset stays comparable."
        )
    )

    strata: Annotated[CellStrata, Knob(Estimand.SELECTION)] = Field(
        description="What a round's draw is spread over. `none` draws the budget off the whole "
        "pool; `dataset` gives each dataset its cells measure an equal share — so a mixed pool "
        "never fills a round from one stratum. A stratum short of its share hands the rest to the "
        "others."
    )


class PanelKnobs(StrictModel):
    """What a call reads, checked at every selection against what its *reply* names (`library.py::panel_set`)."""

    call: ClassVar[str]
    reply: ClassVar[type[BaseModel]]

    panels: Annotated[list[str], Knob(Estimand.SEARCH)] = Field(
        json_schema_extra=PANEL_MENU,
        description=(
            "Every panel this call reads, in no order: one left out is taken away, and one its reply needs is refused. "
            f"{'; '.join(f'``{name}``: {panel.makes}' for name, panel in PANELS.items())}."
        ),
    )

    @field_validator("panels")
    @classmethod
    def _held(cls, asked: list[str]) -> list[str]:
        return panel_set(asked, cls.call, cls.reply)


class L2ContextKnobs(PanelKnobs):
    call = "l2_context"
    reply = L2ContextOutput


class L3PlanKnobs(PanelKnobs):
    call = "l3_plan"
    reply = L3PlanOutput


class TranscriptKnobs(PanelKnobs):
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
            "``unbounded`` cuts a text only past what the panel holds. A run that loops is head and tail at either."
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


class L1CritiqueKnobs(TranscriptKnobs):
    call = "l1_critique"
    reply = L1CritiqueOutput

    notes_chars: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        description=(
            "The most characters of working the critique writes before its clusters, which no later call reads. ``0`` "
            "takes ``notes`` out of the reply and the ask for them out of the prompt. Rows a verifier graded ask for none."
        ),
    )


class L1GenerateKnobs(TranscriptKnobs, LengthKnobs):
    call = "l1_generate"
    reply = L1GenerateOutput

    n_variants: Annotated[int, Knob(Estimand.SEARCH)] = Field(ge=1, description="Candidates per round")
    questions_shown: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        description="The most training questions set aside for the writer to read with their right answers. No race "
        "asks one, so it is never scored on what it read. Fewer where the dataset is small; 0 sets none aside.",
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
            "The most entries one call shows of the demo pool, the rest rotating in by round, and of the "
            "recombination pool's mains and other donors, each."
        ),
    )
    recombine: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        description=(
            "The children a host call may name per call by recombination, ``l1_generate`` adding "
            "them beside its variants: from the RECOMBINATION POOL (the campaign's measured "
            "individuals, highest lift first) a main of the population, the line the child continues, "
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
        PartText(
            scopes=frozenset({"pair", "field"}),
            answers="flag",
            references=frozenset({"adopted", "rivals"}),
            unset=ANY_GAIN,
        ),
    ] = Field(
        description=(
            "What a crown asks past a lead over the adopted pick that is worth what it takes. ``any_gain`` (shipped): "
            "nothing, its interval information, which the advance reads. Else a flag of the evaluator's language over "
            "the pick, re-read on the round's draw of rows the line never read (`adopted`), or over every arm the "
            "election reads at once (`rivals`). ``sign_test(fitness, over=rivals)``: an "
            "exact sign test on the discordant cells, Holm-corrected across the round's arms. "
            "``e_process(fitness, over=rivals)``: an anytime-valid e-process on the paired discordance. Both read at "
            "``admission``, and a crown on either is the advance."
        )
    )
    next_parent: Annotated[NextParent, Knob(Estimand.SELECTION)] = Field(
        description=(
            "What a round that crowns no arm ends on, so what the next round mutates from; the "
            "declared pick is always the last crown. ``not_lost``: its leader where the adopted "
            "pick did not beat it (a neutral move; the line's own parent "
            "is unread on the draw, so the line may step onto a child its parent beats). "
            "``leading``: its leader whatever it read (comma selection). ``crowned``: the line's "
            "parent it held (plus selection). None moves to an arm the run's goal refused."
        )
    )

    @property
    def crowned_at(self) -> float | None:
        """The confidence `crown` reads at, so the crown IS the advance; ``None`` where it calls no row read at one."""
        reads = self.crown != ANY_GAIN and compile_expression(self.crown, source="crown").at_admission
        return self.admission if reads else None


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
            "``full``: the whole ladder. ``l1_l2``: L2 fires and L3 never. "
            "``l1``: no layer above L1 fires, so neither the ``l2_context`` nor "
            "the ``l3_plan`` prompt is composed. A patience paces the ladder and never shortens "
            "it, and L1's own prompt is identical across the arms: they differ in what the loop "
            "does, never in what it says."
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
