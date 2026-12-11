"""The deep read: a campaign's cycles, their rounds and candidates, and an outline of each inner campaign under them.

A fork IS a cycle, hung off the candidate it was cut from; status is derived after every line resolves.
"""

import math
from collections.abc import Hashable, Iterable, Mapping, Sequence
from dataclasses import InitVar, dataclass, field
from datetime import UTC, datetime
from difflib import SequenceMatcher
from functools import cached_property, lru_cache
from typing import Any, Literal, NamedTuple

from promptpotter.application.hierarchy_listing import (
    CycleReads,
    CycleShape,
    campaign_cycle_reads,
    campaign_entry,
    campaign_label,
    campaign_span,
    campaign_status,
    candidate_figures,
    candidate_lines,
    caveat_row,
    cycle_shape,
    superseded_tag,
)
from promptpotter.application.jobs.launcher.opening import deletable_stubs
from promptpotter.application.mask.tree_lens import lensed, read_samples
from promptpotter.domain.arm_reading import ARM_VERDICT_LABELS, arm_verdict
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.command_kinds import FILABLE_REFUSAL, CommandKind, filable
from promptpotter.domain.command_payloads import PAYLOAD_MODELS, CyclePayload
from promptpotter.domain.cycle_index import CycleIndex, LineOwners, line_owners
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Lens, Subject
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.fork import ForkDirection
from promptpotter.domain.hierarchy import (
    CampaignDeep,
    CandidateFacts,
    CandidateStanding,
    CycleDeep,
    CycleMint,
    GeneSource,
    HierarchyCampaign,
    HierarchyCandidate,
    HierarchyCycle,
    HierarchyEntry,
    HierarchyRound,
    HierarchyTag,
    InnerCampaignOutline,
    InnerCycleFacts,
    InnerCycleOutline,
    MainLineStep,
    RoundFacts,
    entries_under,
    map_entries,
)
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, candidate_delta
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.records.lineage import SpawnedBy
from promptpotter.domain.round import Election
from promptpotter.domain.said import Said
from promptpotter.infrastructure.store.lineage_queries import MAX_CYCLE_DEPTH, CycleArm, CycleRoundsRead, read_cycle
from promptpotter.infrastructure.store.read_model import LedgerIndex, LedgerSpan, Moment, derived
from promptpotter.infrastructure.store.stores import Stores, inner_tree, resolve_cycle_path
from promptpotter.shared.errors import NotFoundError


@dataclass(frozen=True)
class _Retired:
    by: _ListedCycle


# What a candidate IS, derived once every line is resolved: no fork writes it.
type _Status = Literal["live", "rewound"] | _Retired


def superseded_through[T](cycle: T, supersedes: Sequence[tuple[T, T]]) -> list[T]:
    """Every fork the line of *cycle* was superseded through, nearest link first, then newest:
    *supersedes* is each supersede fork as (its parent, itself), in listing order. Every one of a
    parent's supersede forks, where the store's `supersede_line` walks its latest alone."""
    line: list[T] = []
    level = [cycle]
    while level := [child for parent, child in supersedes if any(parent is c for c in level)]:
        line += reversed(level)
    return line


class Reach[T](NamedTuple):
    """A supersede fork as a retirement reads it: where it cut, how far it got, whether its line
    holds the candidate asked about."""

    fork: T
    cut: int
    reach: int
    holds: bool


def retired_by[T](round_: int, line: Sequence[Reach[T]]) -> T | None:
    """The fork retiring a candidate of *round_*: of the forks on its supersede line that reached
    its round off it, the lowest cut, the first on *line* at a tie."""
    by = [f for f in line if round_ <= f.reach and not f.holds]
    return min(by, key=lambda f: f.cut).fork if by else None


def main_line(
    round_: int, address: str, crowns: Mapping[int, str | None], hung: Sequence[MainLineStep] = ()
) -> list[MainLineStep]:
    """The line to the candidate at *address* in *round_*: *hung* (the line through the candidate its cycle hangs from),
    then each elected round's crown (*crowns*, `None` where it crowned none), up to the first crown after it."""
    steps = list(hung)
    for r in sorted(crowns.keys() | {round_}):
        crown = None if r == round_ else crowns[r]
        if r > round_ and crown is not None:
            break
        candidates = [address] if r == round_ else [] if crown is None else [crown]
        steps.append(MainLineStep(round=r, candidates=candidates))
    return steps


def line_through(line: Sequence[MainLineStep], address: str) -> list[MainLineStep]:
    """*line* up to the step holding *address*: a line continued from that candidate."""
    return list(line[: next(i for i, step in enumerate(line) if address in step.candidates) + 1])


class Walked[T](NamedTuple):
    """One measurement as a candidate's descent reads it."""

    of: T
    individual: str
    round: int
    invalid: bool
    # The reader's line holds it; it was read in the reader's own cycle.
    on_line: bool
    own_cycle: bool


def measured_before[T](rounds: Iterable[int], walked: Iterable[Walked[T]]) -> dict[int, dict[str, T]]:
    """Per round of *rounds*, each individual's newest measurement in a round before it: one on the
    reader's line over one off it, then the later round, then one read in the reader's cycle; an
    invalid copy measured nothing. One sort, one sweep up the rounds."""
    kept = sorted((w for w in walked if not w.invalid), key=lambda w: w.round)
    latest: dict[str, tuple[tuple[bool, int, bool], T]] = {}
    out: dict[int, dict[str, T]] = {}
    i = 0
    for r in sorted(set(rounds)):
        while i < len(kept) and (w := kept[i]).round < r:
            i += 1
            rank = (w.on_line, w.round, w.own_cycle)
            if w.individual not in latest or rank >= latest[w.individual][0]:
                latest[w.individual] = (rank, w.of)
        out[r] = {individual: of for individual, (_, of) in latest.items()}
    return out


def inner_host[C](spawned: SpawnedBy | None, ran: Mapping[tuple[int, ArmKey], C] | None) -> C | None:
    """The candidate an inner run hangs on: the arm its spawn record names, looked up on its asking
    cycle's *ran* (None where that cycle is not listed), never searched for."""
    arm = None if spawned is None else spawned.arm
    return None if ran is None or arm is None else ran.get((arm.round, arm.arm))


@dataclass
class _Read:
    """One cycle's record as one read saw it, and the line it stood on then."""

    cycle: _ListedCycle
    got: InitVar[CycleRoundsRead]
    below: _Read | None
    elections: dict[int, Election | None] = field(init=False)
    # The arms it proposed; a round it re-elected holds re-reads of its line's candidates instead.
    arms: dict[tuple[int, ArmKey], CycleArm] = field(init=False)
    rereads: dict[tuple[int, ArmKey], RoundArm] = field(init=False)
    owner: LineOwners[_Read] = field(init=False)

    def __post_init__(self, got: CycleRoundsRead) -> None:
        below = None if self.below is None else self.below.owner
        self.elections = got.rounds
        self.owner = line_owners(got.rounds, got.entered, self.cycle.index.cut_round or 0, below, self)
        ran = self.owner.candidates
        self.arms = {(a.round, a.key): a for a in got.arms if ran.get(a.round) is self}
        self.rereads = got.rereads | {
            (a.round, a.key): RoundArm(round=a.round, arm=a.key) for a in got.arms if ran.get(a.round) is not self
        }

    def address(self, arm: RoundArm) -> str | None:
        """The candidate a record names by round and arm on this line: an id alone names none."""
        o = self.owner.candidates.get(arm.round)
        return None if o is None else o.cycle.at_round(arm.round, arm.arm)

    def crown(self, round_: int) -> str | None:
        election = self.owner.elections[round_].elections[round_]
        selected = None if election is None else election.selected
        return None if selected is None else self.address(RoundArm(round=round_, arm=selected))

    def holds(self, c: _Candidate) -> bool:
        o = self.owner.candidates.get(c.round)
        return o is not None and o.cycle is c.read_in.cycle and (c.round, c.arm.key) in o.arms


@dataclass
class _Candidate:
    address: str
    arm: CycleArm
    # The read it was read in: its cycle's head, or one as of a fork's cut for an arm since re-run.
    read_in: _Read
    status: _Status = "live"
    inner: list[InnerCampaignOutline] = field(default_factory=list)
    descends_from: _Candidate | None = None
    donor: _Candidate | None = None
    donated_loci: list[str] = field(default_factory=list)
    gene_sources: list[GeneSource] = field(default_factory=list)

    @property
    def round(self) -> int:
        return self.arm.round

    @property
    def individual(self) -> OptSearchPoint:
        return self.arm.state.individual

    @cached_property
    def loci(self) -> dict[Locus, Any]:
        return self.individual.loci()


@lru_cache(maxsize=4096)
def _text_ratio(a: str, b: str) -> float:
    """Keyed by content: a live tree is rebuilt each poll over the same earlier texts."""
    return SequenceMatcher(None, a, b).ratio()


def _length_bound(a: int, b: int) -> float:
    """The most two texts of these lengths can share: `SequenceMatcher.real_quick_ratio`."""
    return 2.0 * min(a, b) / (a + b) if a + b else 1.0


def _similarity(a: object, b: object) -> float:
    """Text by its matching blocks, shots by the keys they share, anything else equal or not."""
    if isinstance(a, str) and isinstance(b, str):
        return _text_ratio(a, b)
    if isinstance(a, tuple) and isinstance(b, tuple):
        union = set(a) | set(b)
        return len(set(a) & set(b)) / len(union) if union else 1.0
    return 1.0 if a == b else 0.0


def _descents(everyone: list[_Candidate]) -> None:
    """Every candidate's descent, over what its read measured before its round: one fold per read."""
    by_read: dict[int, list[_Candidate]] = {}
    for c in everyone:
        by_read.setdefault(id(c.read_in), []).append(c)
    for group in by_read.values():
        line = group[0].read_in
        walked = (
            Walked(x, x.individual.id, x.round, x.arm.state.invalid, line.holds(x), x.read_in.cycle is line.cycle)
            for x in everyone
        )
        earlier = measured_before((c.round for c in group), walked)
        for c in group:
            _descent(c, earlier[c.round])


def _descent(c: _Candidate, earlier: dict[str, _Candidate]) -> None:
    """The candidate *c* descends from: its main (first parent), its donor (second), and the loci each gave."""
    parent_ids = c.individual.lineage.parent_ids
    parent = earlier.get(parent_ids[0]) if parent_ids else None
    c.descends_from = parent
    if parent is None:
        return
    mine, theirs = c.loci, parent.loci
    delta = candidate_delta(c.individual, parent.individual)
    c.donor = earlier.get(parent_ids[1]) if len(parent_ids) > 1 else None
    if c.donor is not None:
        # What a variation donated and no later one rewrote: the act's record, never a value match.
        steps = c.individual.lineage.variations
        c.donated_loci = [
            name
            for i, step in enumerate(steps)
            for name in step.donated
            if name in delta.names and not any(name in later.loci for later in steps[i + 1 :])
        ]
    for locus in delta.moved:
        name = locus.name
        if name in c.donated_loci or (value := mine.get(locus)) is None:
            continue
        floor = 0.0 if locus not in theirs else _similarity(value, theirs[locus])
        found = []
        for x in earlier.values():
            if x is parent or x.individual.id == c.individual.id:
                continue
            if (other := x.loci.get(locus)) is None:
                continue
            # `real_quick_ratio`'s bound off the lengths alone: no matcher is built for a pair it rules out.
            if isinstance(value, str) and isinstance(other, str) and _length_bound(len(value), len(other)) <= floor:
                continue
            if (alike := _similarity(value, other)) > floor:
                found.append((alike, x.round, x))
        if found:
            alike, _, x = max(found, key=lambda f: (f[0], f[1]))
            c.gene_sources.append(GeneSource(locus=name, source=x.address, similarity=round(alike, 3)))


@dataclass
class _ListedCycle:
    hop: CycleHop
    index: CycleIndex
    address: str
    parent: _ListedCycle | None = None
    # Its reads by the ledger offset each stands at: `None` is its head.
    at: dict[int | None, _Read] = field(default_factory=dict)
    # Every arm it ran by round and key — its head's, then those re-run away since a cut — and each
    # round's re-read as the candidate it re-read: looked up once.
    ran: dict[tuple[int, ArmKey], _Candidate] = field(default_factory=dict)
    candidates: list[_Candidate] = field(default_factory=list)
    # Inner campaigns no arm of one of its rounds asked for.
    unplaced: list[InnerCampaignOutline] = field(default_factory=list)
    # The candidate it hangs from: a fork's from-candidate, an inner root cycle's host.
    hangs_from: _Candidate | None = None

    @cached_property
    def subject(self) -> Subject:
        return Subject.parse_address(self.address)

    def at_round(self, round_: int, candidate: str = "") -> str:
        return self.subject._replace(round=round_, candidate_id=candidate).address

    @property
    def head(self) -> _Read:
        return self.at[None]

    @property
    def reads(self) -> list[_Read]:
        """Its head, then each read as of a cut, oldest first."""
        return [self.head, *(self.at[o] for o in sorted(o for o in self.at if o is not None))]

    @property
    def reach(self) -> int:
        """How far the branch actually GOT: a branch that died retires nothing."""
        return max((r for r, _ in self.head.arms), default=-1)


def _superseding(cycle: _ListedCycle, cycles: list[_ListedCycle]) -> list[_ListedCycle]:
    """Every fork the line still runs through below *cycle* (a launch clears `superseded_by`)."""
    supersedes = [
        (child.parent, child)
        for child in cycles
        if child.parent is not None
        and child.parent.index.superseded_by is not None
        and (spec := child.index.fork)
        and spec.direction is ForkDirection.SUPERSEDE
    ]
    return superseded_through(cycle, supersedes)


def _status(c: _Candidate, superseding: list[_ListedCycle]) -> _Status:
    """Retired iff it is off the line of a supersede fork that reached its round, else rewound."""
    reaches = [Reach(f, f.index.cut_round or 0, f.reach, f.head.holds(c)) for f in superseding]
    if (by := retired_by(c.round, reaches)) is not None:
        return _Retired(by)
    return "live" if c.read_in is c.read_in.cycle.head else "rewound"


def _main_line(c: _Candidate) -> list[MainLineStep]:
    """As it ran, on the line it was read on, up to the first crown after it."""
    line = c.read_in
    owned = line.owner.candidates
    first = min(owned.keys() | {c.round})
    base = owned[first].cycle if first in owned else line.cycle
    hung = None if base.index.cut_round else base.hangs_from
    crowns = {r: line.crown(r) for r, o in line.owner.elections.items() if o.elections[r] is not None}
    through = () if hung is None else line_through(_main_line(hung), hung.address)
    return main_line(c.round, c.address, crowns, through)


def unplaced_reason(spawned: SpawnedBy | None, *, asker_listed: bool) -> str:
    """Why no candidate holds a run, in the words of the pass its record names."""
    asked = (
        "it carries no spawn record"
        if spawned is None
        else "it was spawned by an origin pass, which measures no candidate"
        if spawned.role is None
        else "the cycle its record names is not among this campaign's cycles"
        if not asker_listed
        else f"the {spawned.role.value} arm its record names is not on that cycle as read"
        if PASSES[spawned.role].arm
        else f"the pass that spawned it ({spawned.role.value}) is not one of a round's arms"
    )
    return f"No candidate holds it: {asked}, so it hangs under the cycle."


def _standing(c: _Candidate, *, stood_on: bool) -> CandidateStanding:
    match c.status:
        case _Retired():
            return CandidateStanding.RETIRED
        case "rewound":
            return CandidateStanding.REWOUND_STOOD_ON if stood_on else CandidateStanding.REWOUND
    return CandidateStanding.ORIGIN if c.round == 0 else CandidateStanding.PROPOSED


def _listed(held: CycleReads, inside: CyclePath) -> list[_ListedCycle]:
    return [
        _ListedCycle(hop, index, Subject(hop.campaign_id, hop.cycle_id, inside=inside).address)
        for hop, index, _ in held.cycles
    ]


def _place_lines(stores: Stores, cycles: list[_ListedCycle], moment: Moment | None) -> dict[str, _Candidate]:
    """Every line first, then every candidate's status as a function of those lines: the one
    verdict on what a supersede retired or a rewind re-ran. Every cycle is read once per offset."""
    by_address = {c.address: c for c in cycles}
    for cycle in cycles:
        up = cycle.index.parent_cycle_id
        if cycle.index.fork is not None and up is not None:
            cycle.parent = by_address.get(cycle.subject._replace(cycle_id=up).address)

    def read(cycle: _ListedCycle, offset: int | None) -> _Read:
        """*cycle* at its head, or as its ledger stood at a fork's cut, over its parent as of ITS cut."""
        if (got := cycle.at.get(offset)) is None:
            at = moment if offset is None else Moment(stores.campaigns.ledger(cycle.hop), offset - 1)
            rounds = read_cycle(stores, cycle.hop, moment=at)
            cut, parent = cycle.index.forked_at_offset, cycle.parent
            below = None if parent is None or cut is None else read(parent, cut)
            got = cycle.at[offset] = _Read(cycle, rounds, below)
        return got

    for cycle in cycles:
        read(cycle, None)
    found: dict[str, _Candidate] = {}
    for cycle in cycles:
        for line in cycle.reads:
            for key, arm in line.arms.items():
                if key not in cycle.ran:
                    c = _Candidate(cycle.at_round(*key), arm, line)
                    cycle.ran[key] = found[c.address] = c
                    cycle.candidates.append(c)
    for cycle in cycles:
        for line in cycle.reads:
            for key, ref in line.rereads.items():
                if (held := found.get(line.address(ref) or "")) is not None:
                    cycle.ran.setdefault(key, held)
        superseding = _superseding(cycle, cycles)
        for c in cycle.candidates:
            c.status = _status(c, superseding)
    return found


class _Hang(NamedTuple):
    """Where an inner campaign hangs: on the candidate its spawn record names, else under its asking cycle or the
    cycle whose inner tree holds it, saying why."""

    held: CycleReads
    spawned: SpawnedBy | None
    asker: _ListedCycle | None
    host: _Candidate | None
    cycle: _ListedCycle

    @property
    def parent(self) -> str:
        return (self.host or self.asker or self.cycle).address

    @property
    def caveat(self) -> Said | None:
        if self.host is not None:
            return None
        return caveat_row("unplaced", unplaced_reason(self.spawned, asker_listed=self.asker is not None))

    def hung(self, nested: HierarchyCampaign) -> HierarchyCampaign:
        caveat = self.caveat
        lines = nested.lines if caveat is None else [*nested.lines, caveat]
        return nested.model_copy(update={"parent": self.parent, "lines": lines})


class _Build:
    def __init__(self, moment: Moment | None) -> None:
        self.moment = moment
        # Each listed cycle's entry, by address: what its card names.
        self.entries: dict[str, HierarchyCycle] = {}
        # Each placed cycle's mint, outlined or whole: what a retirement's tag names.
        self.mints: dict[str, CycleMint] = {}

    def holding(self, stores: Stores, address: str) -> HierarchyCampaign:
        """The campaign *address* sits in, built whole and hung as the whole tree hangs it: each campaign above it is
        only placed, down the inner trees the address names."""
        subject = Subject.parse_address(address)
        campaign = stores.campaigns.campaign(subject.root_campaign_id)
        held = campaign_cycle_reads(stores, campaign, moment=self.moment)
        inside: CyclePath = ()
        hung: _Hang | None = None
        below = (*(hop.campaign_id for hop in subject.inside), subject.campaign_id)[1:]
        for hop, name in zip(subject.inside, below, strict=True):
            cycles, _ = self._placed(stores, inside, held, None if hung is None else hung.host)
            cycle = next((c for c in cycles if c.hop == hop), None)
            tree = None if cycle is None or len(inside) >= MAX_CYCLE_DEPTH else inner_tree(stores, (hop,))
            nested = None if tree is None else tree.campaigns.load_campaign(name)
            hung = None if cycle is None or tree is None or nested is None else self._hang(tree, nested, cycle, cycles)
            if tree is None or nested is None or hung is None:
                raise NotFoundError(f"No hierarchy entry at {address!r}")
            stores, inside, campaign, held = tree, (*inside, hop), nested, hung.held
        depth = MAX_CYCLE_DEPTH - len(inside)
        built = self.campaign(stores, inside, campaign, held, depth=depth, host=None if hung is None else hung.host)
        return built if hung is None else hung.hung(built)

    def _placed(
        self, stores: Stores, inside: CyclePath, held: CycleReads, host: _Candidate | None
    ) -> tuple[list[_ListedCycle], dict[str, _Candidate]]:
        cycles = _listed(held, inside)
        found = _place_lines(stores, cycles, self.moment)
        for cycle in cycles:
            edge, then = cycle.index.from_candidate, cycle.head.below
            if edge is None:
                cycle.hangs_from = host
            elif then is not None and (address := then.address(edge)) is not None:
                cycle.hangs_from = found[address]
        return cycles, found

    def _hang(self, tree: Stores, listed: Campaign, cycle: _ListedCycle, siblings: list[_ListedCycle]) -> _Hang | None:
        """Where *listed*, in *cycle*'s inner tree, hangs: looked up, never searched for; None where its root is unread."""
        held = campaign_cycle_reads(tree, listed, moment=self.moment)
        index = next((i for hop, i, _ in held.cycles if hop == listed.root_hop), None)
        if index is None:
            return None
        spawned = index.spawned_by
        by_cycle = {s.hop.cycle_id: s for s in siblings}
        asker = None if spawned is None else by_cycle.get(spawned.cycle_id or "")
        return _Hang(held, spawned, asker, inner_host(spawned, None if asker is None else asker.ran), cycle)

    def campaign(
        self,
        stores: Stores,
        inside: CyclePath,
        campaign: Campaign,
        held: CycleReads,
        *,
        depth: int,
        host: _Candidate | None,
    ) -> HierarchyCampaign:
        entry = campaign_entry(stores, inside, campaign, held, depth=1)
        self.entries |= {listed.address: listed for listed in entry.children}
        self.mints |= {listed.address: listed.facts.mint for listed in entry.children}
        cycles, found = self._placed(stores, inside, held, host)
        _descents(list(found.values()))
        self._inners(stores, inside, cycles, depth=depth)
        # Inside an inner tree the dispatcher refuses each cycle kind whose payload declares an `inner_refusal`.
        refused = {k for k, m in PAYLOAD_MODELS.items() if inside and issubclass(m, CyclePayload) and m.inner_refusal}
        kinds = [k for k in filable(stores.identity) if k not in refused]
        cleans = CommandKind.CLEANUP_EMPTY_CYCLES in kinds
        children = [self._cycle(cycle, cycles) for cycle in cycles]
        deep = CampaignDeep(
            deletable_stubs=len(deletable_stubs(stores, campaign.root_hop)) if cleans else 0,
            filable=kinds,
            filable_refusal=FILABLE_REFUSAL,
            candidates=len(found),
        )
        # A listed row's acts stay on the listing: an inner campaign is deleted with its outer.
        facts = entry.facts.model_copy(update={"deep": deep})
        return entry.model_copy(update={"children": children, "delete": None, "facts": facts})

    def _inners(self, stores: Stores, inside: CyclePath, cycles: list[_ListedCycle], *, depth: int) -> None:
        for cycle in cycles if depth > 0 else ():
            tree = inner_tree(stores, (cycle.hop,))
            for listed in tree.campaigns.list_campaigns(None, lifecycle="all"):
                if (hang := self._hang(tree, listed, cycle, cycles)) is None:
                    continue
                nested = self._outline(tree, (*inside, cycle.hop), listed, hang, depth=depth - 1)
                if hang.host is not None:
                    hang.host.inner.append(nested)
                else:
                    (hang.asker or cycle).unplaced.append(nested)

    def _outline(
        self, stores: Stores, inside: CyclePath, campaign: Campaign, hang: _Hang, *, depth: int
    ) -> InnerCampaignOutline:
        """No campaign entry is built: each field is the index's or its lines', and the rest its own address serves."""
        cycles, found = self._placed(stores, inside, hang.held, hang.host)
        _descents(list(found.values()))
        shapes = {c.address: cycle_shape(stores, inside, campaign, c.hop, c.index) for c in cycles}
        self.mints |= {address: shape.mint for address, shape in shapes.items()}
        self._inners(stores, inside, cycles, depth=depth)
        return InnerCampaignOutline(
            address=Subject(campaign.campaign_id, inside=inside).address,
            parent=hang.parent,
            label=campaign_label(campaign),
            status=campaign_status(stores, campaign, moment=hang.held.moment),
            span=campaign_span(campaign, hang.held),
            caveat=hang.caveat,
            children=[self._outline_cycle(c, cycles, shapes[c.address]) for c in cycles],
        )

    def _outline_cycle(self, cycle: _ListedCycle, siblings: list[_ListedCycle], shape: CycleShape) -> InnerCycleOutline:
        return InnerCycleOutline(
            address=cycle.address,
            parent=Subject(cycle.hop.campaign_id, inside=cycle.subject.inside).address,
            label=shape.label,
            facts=InnerCycleFacts(
                standing=cycle.index.standing,
                spawn=shape.spawn,
                rounds_closed=cycle.index.rounds_closed,
                deep=self._deep(cycle),
            ),
            children=[*self._rounds(cycle, siblings), *cycle.unplaced],
        )

    def _deep(self, cycle: _ListedCycle) -> CycleDeep:
        head, hung = cycle.head, cycle.hangs_from
        return CycleDeep(
            lens_criterion=None,
            lens_shift=None,
            lens_fork=None,
            origin=head.crown(0) if 0 in head.owner.candidates else None,
            from_candidate=None if cycle.index.fork is None or hung is None else hung.address,
        )

    def _cycle(self, cycle: _ListedCycle, siblings: list[_ListedCycle]) -> HierarchyCycle:
        entry = self.entries[cycle.address]
        facts = entry.facts.model_copy(update={"deep": self._deep(cycle)})
        return entry.model_copy(update={"children": [*self._rounds(cycle, siblings), *cycle.unplaced], "facts": facts})

    def _rounds(self, cycle: _ListedCycle, siblings: list[_ListedCycle]) -> list[HierarchyRound]:
        head = cycle.head
        crowned = [c for c in cycle.candidates if c.status == "live" and c.arm.reading.election.selected]
        stands = crowned[-1].address if crowned else None
        latest = next((c.address for c in reversed(cycle.candidates) if c.read_in is head), None)
        rounds: list[HierarchyRound] = []
        # A round re-run in place short of where a fork's cut stood still lists what ran there; one
        # it only re-elected lists on its parent.
        ran = {r for r, o in head.owner.candidates.items() if o is head}
        for round_ in sorted(ran | {c.round for c in cycle.candidates}):
            election = head.elections.get(round_)
            elects_on = None if election is None else election.elects_on
            members = [
                self._candidate(cycle, c, stands=stands, latest=latest, stood_on=any(s.head.holds(c) for s in siblings))
                for c in cycle.candidates
                if c.round == round_
            ]
            rounds.append(
                HierarchyRound(
                    address=cycle.at_round(round_),
                    parent=cycle.address,
                    children=members,
                    facts=RoundFacts(round=round_, elects_on=elects_on),
                )
            )
        return rounds

    def _candidate(
        self, cycle: _ListedCycle, c: _Candidate, *, stands: str | None, latest: str | None, stood_on: bool
    ) -> HierarchyCandidate:
        retired = c.status != "live"
        reading = c.arm.reading
        verdict = arm_verdict(reading, retired=retired)
        tags = [HierarchyTag(kind="verdict", value=verdict, label=ARM_VERDICT_LABELS[verdict])]
        if retired:
            by = c.status.by if isinstance(c.status, _Retired) else cycle
            tags.append(superseded_tag(by.address, self.mints[by.address]))
        lineage = c.arm.state.individual.lineage
        standing = _standing(c, stood_on=stood_on)
        facts = CandidateFacts(
            individual=c.arm.state.individual.id,
            variations=list(lineage.variations),
            standing=standing,
            reading=reading,
            selected=not retired and reading.election.selected,
            crown=None if retired else reading.election.crown,
            stands=c.address == stands,
            cycle_latest=c.address == latest,
            main_line=_main_line(c),
            descends_from=None if c.descends_from is None else c.descends_from.address,
            donor=None if c.donor is None else c.donor.address,
            donated_loci=c.donated_loci,
            gene_sources=c.gene_sources,
            lens_value=None,
            lens_rank_move=None,
            divergence=None,
            divergent=False,
        )
        return HierarchyCandidate(
            address=c.address,
            parent=cycle.at_round(c.round),
            label=reading.arm.label,
            tags=tags,
            figures=candidate_figures(reading),
            lines=candidate_lines(standing, reading.end),
            children=list(c.inner),
            facts=facts,
        )


def _read_under(
    root: HierarchyCampaign, lens: Lens | None, samples: frozenset[int] | None, moment: Moment | None
) -> HierarchyCampaign:
    """Every cycle says what re-read its stats, so a frozen copy never passes as the record."""
    samples = read_samples(lens, samples)
    # Every cycle is cut at the moment's wall clock; its offset is only the viewed leaf's line.
    instant = None if moment is None else moment.instant
    # (the tag a toolbar badge carries, the clause the sentence behind it reads)
    under: list[tuple[str, str]] = []
    if lens is not None:
        under.append(("abort off" if lens.kind == "abort" else "re-scored", f"the {lens.spelling} lens"))
    if samples:
        under.append(("sample set", f"a {len(samples)}-sample set"))
    if instant is not None and math.isfinite(instant):
        at = datetime.fromtimestamp(instant, UTC).isoformat(timespec="seconds")
        under.append(("rewound", f"the moment {at}"))
    elif instant is not None:
        under.append(("rewound", "a moment before its ledger's first timestamp"))
    if not under:
        return root
    read_under = Said(
        key="read_under",
        tone="attention",
        label=" · ".join(tag for tag, _ in under),
        detail=f"Read under {' and '.join(clause for _, clause in under)}, not the realized record.",
    )

    rebuilt = map_entries(
        root, lambda entry: {"lines": [*entry.lines, read_under]} if isinstance(entry, HierarchyCycle) else {}
    )
    assert isinstance(rebuilt, HierarchyCampaign)
    return rebuilt


def hierarchy_subtree(
    stores: Stores, address: str, lens: Lens | None, samples: frozenset[int] | None, *, moment: Moment | None
) -> HierarchyEntry:
    """The entry at *address* with everything under it; *moment* replays the ledgers only."""
    tree = _Build(moment).holding(stores, address)
    if lens is not None or samples:
        tree = lensed(stores, tree, lens, samples)
    tree = _read_under(tree, lens, samples, moment)
    found = next((entry for entry in entries_under(tree) if entry.address == address), None)
    if found is None:
        raise NotFoundError(f"No hierarchy entry at {address!r}")
    return found


def _root_path(stores: Stores, address: str) -> CyclePath:
    subject = Subject.parse_address(address)
    inside = subject.inside
    return (*inside, inner_tree(stores, inside).campaigns.campaign(subject.campaign_id).root_hop)


def subtree_moment(stores: Stores, address: str, at: int | None, at_cycle: CyclePath) -> Moment | None:
    """``at`` is a line of *at_cycle*'s own ledger; no cycle named, the campaign root's. A cycle off
    the address's own tree is not found: its ledger is no moment of this subtree."""
    if at is None:
        return None
    if at_cycle and at_cycle[0].campaign_id != Subject.parse_address(address).root_campaign_id:
        raise NotFoundError(f"Cycle '{at_cycle[-1].campaign_id}/{at_cycle[-1].cycle_id}' not found")
    path = at_cycle or _root_path(stores, address)
    leaf_store, leaf = resolve_cycle_path(stores, path)
    layout = leaf_store.campaigns.layout(leaf)
    if not layout.cycle_dir.is_dir():
        raise NotFoundError(f"Cycle '{leaf.campaign_id}/{leaf.cycle_id}' not found")
    return Moment(layout.ledger, at)


def _placing(state: CycleState) -> Hashable:
    """What `_place_lines` reads of one cycle's ledger: its mint is the ledger's own, so the rest is the fork that
    superseded it, the rounds it states and each arm it announced, as it stands."""
    arms = state.narration
    return (
        state.facts.superseded_by,
        state.standing.entered,
        tuple(state.standing.rounds),
        tuple((at, arms.state(*at).role) for at in arms),
    )


def line_retired(stores: Stores, hop: CycleHop, moment: Moment | None) -> frozenset[str]:
    """Every candidate of *hop*'s campaign the tree tags `superseded` (retired or rewound), by
    address: its cycles' lines placed as the tree places them, and nothing of the tree built. A campaign of one
    cycle retires none; another's set is kept until a mint, a supersede, a round or an arm moves what places it."""
    cycles = stores.campaigns.campaign_cycle_hops(hop.campaign_id)
    if len(cycles) < 2:
        return frozenset()
    ledgers = map(stores.campaigns.ledger, cycles)
    spans = [LedgerSpan(ledger) if moment is None else moment.span(ledger) for ledger in ledgers]

    def placed() -> frozenset[str]:
        inside = stores.campaigns.subject(hop).inside
        held = campaign_cycle_reads(stores, stores.campaigns.campaign(hop.campaign_id), moment=moment)
        return frozenset(
            a for a, c in _place_lines(stores, _listed(held, inside), moment).items() if c.status != "live"
        )

    sig = tuple(LedgerIndex.of(span.path).view(CycleState, span.until, read=_placing) for span in spans)
    return derived(("line_retired", *spans), sig=sig, compute=placed)


def subtree_cycle(stores: Stores, path: CyclePath) -> HierarchyCycle:
    """One cycle and its rounds, unlensed and at the head: only its own campaign is built."""
    stores.campaigns.campaign(path[0].campaign_id)
    inside, hop = path[:-1], path[-1]
    leaf = inner_tree(stores, inside)
    campaign = leaf.campaigns.load_campaign(hop.campaign_id)
    address = Subject.of(path).address
    if campaign is not None:
        held = campaign_cycle_reads(leaf, campaign, moment=None)
        built = _Build(None).campaign(leaf, inside, campaign, held, depth=0, host=None)
        for cycle in built.children:
            if cycle.address == address:
                return cycle
    raise NotFoundError(f"No hierarchy entry at {address!r}")
