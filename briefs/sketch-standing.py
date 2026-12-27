"""The rounds a cycle's chain stands, each whole: what it ran, what was asked of it, what was paid on it."""


class StandingArm(NamedTuple):
    """One arm of one round: its last line's facts until its round closes, then the close's."""

    state: ArmState
    # Its own walks' rows by the walk fill, those its race's catch-ups drew, and the basis they fold under.
    own: CellSheet = NO_CELLS
    catch_ups: CellSheet = NO_CELLS
    basis: FoldBasis | None = None
    # As its last arm line or its close stated it; ``None`` where it is what its rows fold to.
    told: ArmFold | None = None
    folded: ArmFold | None = None
    caught: tuple[str, ...] = ()
    # The sample ids its walks' openers asked, in the order asked.
    asked: tuple[int, ...] = ()
    slots: Mapping[str, int] = NO_SLOTS
    block: dict[str, int] | None = None
    # The ordinal its next walk opens on.
    walk: int = 0
    # The cells an inner run wrote, which outlive its rows (`panel_precision`).
    outer: tuple[GradedCell, ...] = ()

    @property
    def rows(self) -> CellSheet:
        return self.own.filled_from(self.catch_ups)

    @property
    def fold(self) -> ArmFold | None:
        if isinstance(self.state, Proposed):
            return None
        return self.told or self.folded

    def announced(self, record: ArmRecord) -> StandingArm:
        state, asked, block = record.state, self.asked, self.block
        if isinstance(state, Measuring):
            asked, block = tuple(dict.fromkeys([*asked, *state.sample_order])), state.block or block
        walk = self.walk if isinstance(state, Proposed) else state.walk + 1
        return self._replace(state=state, told=record.fold, asked=asked, block=block, walk=walk)

    def took(self, record: SampleScoredRecord, basis: FoldBasis) -> StandingArm:
        key, line = record.result.key, basis.sheet([record.result])
        walk = max(self.walk, (record.walk or 0) + 1)
        # A cell's first line states its draw and its slot.
        if record.draw == "own":
            held = self._replace(own=self.own.filled_from(line))
        else:
            caught = self.caught if key in self.slots else (*self.caught, key)
            held = self._replace(catch_ups=self.catch_ups.filled_from(line), caught=caught)
        slots = held.slots if key in held.slots else {**held.slots, key: record.position}
        return held._replace(basis=basis, folded=basis.fold(held.rows.cells), slots=slots, walk=walk)

    def closed(self, close: RoundClosedRecord, key: ArmKey) -> StandingArm:
        """As its round's close states it, its reference reads included."""
        outer = outer_cells(self.rows.cells) if self.rows else self.outer
        caught = tuple(close.caught.get(key, ()))
        return self._replace(state=close.arms[key], told=close.folds.get(key), folded=None, caught=caught, outer=outer)


class Check(FrozenModel):
    """The latest pass of one kind on an arm, and what its last graded one read."""

    state: VerificationState
    rows: int = Field(description="Rows the pass sends.")
    scored: int = Field(description="Rows of it scored so far.")
    level: Estimate | None = Field(description="Fitness over the rows scored; null before a row and on a failed pass.")
    failed_as: ReadingState | None = Field(description="How a `failed` pass reads; null otherwise.")
    reading: VerifyReading | BenchReading | None = Field(description="What its last graded pass read; null before one.")

    def failed(self, state: ReadingState) -> Check:
        return self.model_copy(update={"state": "failed", "level": None, "failed_as": state})


class Paid(NamedTuple):
    """What was paid on an arm, which no entry displaces: a displaced walk cost what it cost."""

    # Its launch lines not answered replayed, its passes' among them.
    unreplayed: int = 0
    verify: Check | None = None
    bench: Check | None = None


class Ran(NamedTuple):
    """What a round's walks and close left: any entry into the round or one before it drops it."""

    arms: dict[ArmKey, StandingArm]
    # Each proposed arm's gene sources; no entry = none filed (unread).
    sources: dict[ArmKey, list[GeneMatch]]
    # Every pass no arm walks (a bench pass, an overlap top-up), its rows by the walk fill.
    passes: dict[tuple[str, MeasurementRole], CellSheet]
    decisions: list[DecisionRecord]
    close: RoundClosedRecord | None = None
    series: LevelSeries | None = None
    # The treatment its first close filed it under, and the closure id of the part each role read then.
    treatment: Treatment | None = None
    graded_under: dict[RoleWord, str] | None = None
    rows: RowsRan | None = None


class Asked(NamedTuple):
    """What was asked of a round: a rewind alone drops it."""

    # The cells an operator's skip left a walk at, by its arm and ordinal.
    skipped: dict[tuple[ArmKey, int], int]
    # The open round's rows in the order its walks read them, which an ``arrival`` resume replays.
    reads: list[tuple[ArmKey, int]]
    proposed: RoundProposedRecord | None = None
    submitted: RoundProposedRecord | None = None
    # This ledger's own calls and warnings, never its chain's.
    audit: RoundAudit | None = None


class StandingRound(NamedTuple):
    ran: Ran
    asked: Asked
    paid: dict[ArmKey, Paid]
    # One past the highest label a rewind displaced here: a round run again labels its arms on from it.
    labels: int = 0

    @classmethod
    def new(cls) -> StandingRound:
        return cls(Ran({}, {}, {}, []), Asked({}, []), {})

    def entered(self, *, rewound: bool) -> StandingRound:
        """Reopened: the one rule of what an entry drops."""
        fresh = StandingRound.new()
        if not rewound:
            return self._replace(ran=fresh.ran)
        spots = [arm.state.position for arm in self.ran.arms.values() if arm.state.role.is_proposal]
        own = (spot.idx + 1 for spot in spots if spot is not None and spot.round == self.number)
        return self._replace(ran=fresh.ran, asked=fresh.asked, labels=max(self.labels, *own, 0))

    def reading(self, key: ArmKey) -> ArmReading:
        arm, close = self.ran.arms[key], self.ran.close
        election = None if close is None else close.election
        return Round.read_arm(self.number, key, arm.state, fold=arm.fold, caught=len(arm.caught), election=election)

    def proposals(self) -> dict[ArmKey, StandingArm]:
        return {key: arm for key, arm in self.ran.arms.items() if arm.state.role.is_proposal}

    def snapshot(self) -> StandingRound:
        ran, asked = self.ran, self.asked
        return self._replace(
            ran=ran._replace(arms=dict(ran.arms), passes=dict(ran.passes), decisions=[*ran.decisions]),
            asked=asked._replace(skipped=dict(asked.skipped), reads=[*asked.reads]),
            paid=dict(self.paid),
        )


class StandingRounds(NamedTuple):
    held: dict[int, StandingRound]
    # The first round the chain entered: its root's, or on an own read, the ledger's own first.
    entered: int | None = None

    def at(self, rnd: int) -> StandingRound:
        return self.held.get(rnd) or StandingRound.new()

    def arm(self, rnd: int, key: ArmKey) -> StandingArm | None:
        return self.at(rnd).ran.arms.get(key)

    def arms(self) -> Iterator[tuple[int, ArmKey, StandingArm]]:
        return ((n, key, arm) for n, held in self.held.items() for key, arm in held.ran.arms.items())

    def walks_on(self, candidate_id: str) -> bool:
        """The round in flight has a walk of *candidate_id* open or to come: what a skip naming it cuts."""
        return any(
            key == candidate_id and self.at(n).ran.close is None and isinstance(arm.state, Proposed | Measuring)
            for n, key, arm in self.arms()
            if not arm.state.invalid
        )

    def within(self, own: set[int], entered: int | None) -> StandingRounds:
        """The rounds in *own* alone: what one ledger of the chain ran or restated."""
        return StandingRounds({n: held for n, held in self.held.items() if n in own}, entered)

    @property
    def closes(self) -> dict[int, RoundClosedRecord]:
        return {n: close for n, held in sorted(self.held.items()) if (close := held.ran.close) is not None}

    @property
    def last_closed(self) -> int | None:
        return max(self.closes, default=None)

    def lives(self, config: LivesConfig | None) -> LivesReading | None:
        """The life bank the line leaves under the reader's *config*; ``None`` where none banks."""
        if config is None:
            return None
        return LivesReading(left=stalls_left(list(self.closes.values()), config.bank), cap=config.cap)

    @property
    def standing(self) -> RunStanding | None:
        return line_standing(self.closes)

    @property
    def level_series(self) -> LevelSeries | None:
        return None if (last := self.last_closed) is None else self.at(last).ran.series

    @property
    def crowns(self) -> dict[int, ArmKey]:
        return {n: key for n, close in self.closes.items() if (key := close.election.selected) is not None}

    @property
    def regraded(self) -> dict[int, list[RoleWord]]:
        """Each round closed with a role reading another part than the round before it, with those roles."""
        line = [(n, ids) for n in self.closes if (ids := self.at(n).ran.graded_under) is not None]
        parted = {n: [role for role in ids if ids[role] != was[role]] for (_, was), (n, ids) in pairwise(line)}
        return {n: roles for n, roles in parted.items() if roles}

    @property
    def treatment(self) -> Treatment | None:
        """The treatment the round that crowned the line's prompt closed under (`declared_selection`'s round)."""
        return self.at(max(self.crowns, default=-1)).ran.treatment
