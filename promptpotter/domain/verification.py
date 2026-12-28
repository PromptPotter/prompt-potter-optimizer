from typing import Annotated, Literal, get_args

from pydantic import Field

from promptpotter.domain.bench import OwnLevel, PassStop
from promptpotter.domain.paired_reading import READING_STATE_INFO, ArmName, Estimate, PairedReading, ReadPair
from promptpotter.domain.pass_kinds import IndividualWalk
from promptpotter.domain.said import Said
from promptpotter.domain.scoring import WalkedCell
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded

VerifyStrategy = Literal["random", "hard"]

VERIFY_STRATEGY_LABELS: Worded[VerifyStrategy, str] = Worded({"random": "picked at random", "hard": "hardest first"})
if set(VERIFY_STRATEGY_LABELS) != set(get_args(VerifyStrategy)):
    raise RuntimeError("VERIFY_STRATEGY_LABELS is out of step with VerifyStrategy")


class HeldOutPass(FrozenModel):
    """One individual's held-out pass, as the facts it banked, never a grade of them."""

    arm: ArmName
    sp_hash: str
    # In walk order; a row the pass never reached is absent.
    cells: list[WalkedCell]
    # Every row it was sent on, by content (`Sample.key`): the cell set two passes pair on.
    sample_keys: list[str]
    # `None` once it sent every row.
    stop: PassStop | None
    # The grader that stamped its live reading; a reader re-grades under its own.
    evaluator_id: str
    # By `Sample.key`, each row measuring another dataset than the one the cycle is filed under.
    measured_datasets: dict[str, str] = Field(default_factory=dict)

    kind: MeasurementRole

    def walk(self) -> IndividualWalk[WalkedCell]:
        return IndividualWalk(self.arm.key, frozenset({self.kind}), self.cells)

    def answers(self, sp_hash: str, sample_keys: list[str], evaluator_id: str) -> bool:
        """Banked whole for this point, rows and grader, so re-sending buys nothing; a refused pass answers nothing."""
        whole = self.stop is None and bool(self.cells)
        return whole and (self.sp_hash, self.sample_keys, self.evaluator_id) == (sp_hash, sample_keys, evaluator_id)

    def by_dataset(self) -> dict[str | None, list[str]]:
        """``None`` is the dataset the cycle is filed under."""
        out: dict[str | None, list[str]] = {}
        for key in self.sample_keys:
            out.setdefault(self.measured_datasets.get(key), []).append(key)
        return out


class VerifyPass(HeldOutPass):
    kind: Literal[MeasurementRole.VERIFY] = MeasurementRole.VERIFY
    # How its fresh rows were drawn, and the draw's seed.
    strategy: VerifyStrategy
    seed: int | None


class BenchPass(HeldOutPass):
    kind: Literal[MeasurementRole.BENCH] = MeasurementRole.BENCH
    # Individuals already graded on these rows when it was sent; a high count reads the headline optimistic.
    reads_before: int


class NoiseFloorPass(HeldOutPass):
    kind: Literal[MeasurementRole.NOISE_FLOOR] = MeasurementRole.NOISE_FLOOR


type VerificationPass = Annotated[VerifyPass | BenchPass | NoiseFloorPass, Field(discriminator="kind")]


class NoiseBand(FrozenModel):
    """A noise-floor pass's fresh composites beside the recorded level, both over exactly its rows (bl3.B2)."""

    # One composite per rescore, in order.
    raw: list[float]
    band: Estimate
    fresh_fitness: Estimate
    recorded: OwnLevel


class BenchPasses(FrozenModel):
    """``bench/line.py::cycle_bench`` is the one reading of these passes."""

    tolerance: int
    origin: BenchPass
    # Set aside so the selection's pass fits under the search's ceiling (``bench/line.py::reserve_selection_pass``);
    # null as its graded pass filed it, a cost never kept.
    reserve_usd: float | None
    reserve_tokens: int | None
    # The latest pass of each individual the line selected, by its id: a pass measures an
    # individual, so a rewind displaces none.
    selections: dict[str, BenchPass]
    # A selection whose point no longer rebuilds (`arms.py::BankedSearchPointError`), by id, with
    # why: its pass sent nothing, so it reads unscoreable and the cycle keeps its search's stop.
    refused: dict[str, str]

    def with_selection(self, taken: BenchPass, refusal: str | None) -> BenchPasses:
        key = taken.arm.key
        refused = {k: why for k, why in self.refused.items() if k != key}
        if refusal is not None:
            refused[key] = refusal
        return self.model_copy(update={"selections": {**self.selections, key: taken}, "refused": refused})

    def pass_of(self, individual_id: str) -> BenchPass | None:
        if individual_id == self.origin.arm.key:
            return self.origin
        return self.selections.get(individual_id)


class VerifyOffer(FrozenModel):
    """The most a verify of one candidate buys now, said before the press."""

    samples: int = Field(description="The most fresh cells it measures; 0 where it is not offered.")
    said: str = Field(description="That count and what it may cost, or why it is not offered.")


class VerifyReading(FrozenModel):
    """A verify pass under a named evaluator: the candidate on fresh cells, beside its decided ones."""

    label: str
    evaluator_id: str = Field(description="The grader every number here was read under; another grader re-reads.")
    strategy: VerifyStrategy = Field(description="`random` from the unmeasured split, or `hard`: highest-δ first.")
    fresh: OwnLevel = Field(description="The level on the fresh cells alone, with its band.")
    recorded: OwnLevel = Field(description="The level on every cell a round's decision read it on, re-read here.")
    fitness_difference: Estimate | None = Field(description="`fresh` minus `recorded`, hit rate; unpaired cells.")
    vs_origin: PairedReading = Field(description="Over the campaign origin, on every non-bench cell both measured.")
    # Newcombe's band under a two-valued fitness; a graded one reads Welch's where both sides spread, else Newcombe's
    # over each side's band, a constant side's the exact one (`statistics.py::constant_band`). `None` on `hard` picks or a side too short.
    held: bool | None = Field(description="Whether the 95% band of fresh minus recorded reaches 0.")

    @property
    def said(self) -> Said:
        """THE verify reading's text on every surface: recorded → fresh, whether it held, and its lift over C0."""
        pair = self.vs_origin
        over = (
            f"lift over C0 on {pair.coverage.scored} shared cells: "
            + ", ".join(f"{m.measurand.name} {m.estimate.text}" for m in (pair.headline, *pair.beside))
            if isinstance(pair, ReadPair)
            else f"lift over C0: {READING_STATE_INFO[pair.state].label}"
        )
        held = None if self.held is None else "held" if self.held else "DROPPED"
        return Said(
            key="verify",
            tone="warn" if self.held is False else "quiet",
            label=f"verify {self.label}",
            value=f"{self.fresh.graded_parts.fitness} "
            + " → ".join("—" if s.fitness is None else s.fitness.point for s in (self.recorded, self.fresh)),
            sub=f"{self.fresh.n} unseen cells, {VERIFY_STRATEGY_LABELS[self.strategy]}",
            detail="; ".join(part for part in (held, over) if part is not None),
        )
