import operator
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import ClassVar

from promptpotter.application.intelligence.hard_sample_sorter import rank_hard_samples
from promptpotter.application.pipeline_resolve import cycle_config, resolved
from promptpotter.application.run_stop import ceiling_floor
from promptpotter.application.scoring.closed_rounds import closed_rounds, cycle_bank
from promptpotter.application.session import Session
from promptpotter.application.views.measurement_log import cycle_hard_samples
from promptpotter.application.views.render.ansi import (
    render_pass_graded,
    render_population,
    render_round_start,
    render_round_verdict,
    render_run_spend,
    render_spend_breakdown,
    to_text,
)
from promptpotter.application.views.render.candidate import fmt_individual_header, gate_lines, individual_summary
from promptpotter.application.views.render.heatmap import render_hard_sample_heatmap
from promptpotter.application.views.render.phase import (
    acts_line,
    render_advance_status,
    render_cycle_final,
    render_holds,
    render_progress_table,
    render_round_block,
    render_round_stats,
    round_verdict_basis,
    stop_lines,
)
from promptpotter.application.views.render.primitives import (
    DIM,
    RESET,
    YELLOW,
    _box_bottom,
    _box_bottom_info,
    _box_line,
    _box_top,
    _node_bottom,
    _node_line,
    _node_top,
    _round_rule,
    display_tags,
    said_line,
)
from promptpotter.application.views.render.repairs import render_cycle_repairs, render_round_repairs
from promptpotter.application.views.render.sample import fmt_query_result
from promptpotter.config.paths import short_form
from promptpotter.domain.arms import Concluded, Cut, Measured, Measuring, Proposed, arm_elimination, draft_rows
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.bench import bench_said
from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_state import LEDGER_SPEND, RESOLVED_RUN, STANDING_ROSTER, CycleState
from promptpotter.domain.dashboard_rows import ServedRound
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phase_acts import InitClosed, ProposeClosed, ProposeOpened
from promptpotter.domain.phases import RUN_PHASE_INFO, CampaignPhase, StopOutcome, stop_reason_outcome
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import CycleFinalRecord
from promptpotter.domain.records.llm_calls import LLMCallProgressRecord, LLMCallRecord, LLMCallStartRecord
from promptpotter.domain.records.passes import (
    BenchScoredRecord,
    CellBeatRecord,
    PassGradedRecord,
    RaceStandingRecord,
    SampleScoredRecord,
    SampleStartedRecord,
)
from promptpotter.domain.records.provider import ProviderEasedRecord, ProviderHoldRecord
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord, RoundProposedRecord, RoundWarningRecord
from promptpotter.domain.records.run_phase import ArmsGate, Ended, Paused, PhaseRecord, RunPhaseRecord
from promptpotter.domain.records.run_wiring import RunWiringRecord
from promptpotter.domain.round import Round
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.said import GLYPH, said_text
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.infrastructure.store.io import append_line
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projection, round_audits
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import duration_words
from promptpotter.shared.composite import render_composite_block
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.terminal_text import strip_terminal

# A host's readout-line sink. ``None`` is silent; the readout is on disk either way.
StatusFn = Callable[[str], None]


def launch_header(session: Session) -> list[str]:
    """What a launch runs on, said once at its readout's head at every door: an ``in_process``
    connector is never dialled, so no URL is claimed for it."""
    connector, steps = session.backend_client.connector, list(session.pipeline_params.steps or [])
    wire = "no wire" if connector.execution == "in_process" else session.backend_client.base_url
    nodes = f"{len(steps)} node{'s' if len(steps) != 1 else ''}" + (f" ({', '.join(steps)})" if steps else "")
    campaign = session.campaign_id
    return [
        f"  backend   {connector.name} ({connector.execution}) · {wire}",
        f"  dataset   {session.dataset_name or '?'} ({len(session.bank.samples)} queries)",
        f"  pipeline  {nodes}",
        f"  campaign  {campaign} · {short_form(session.store.campaigns.campaign_root_dir(campaign))}",
    ]


class CheckinReadout(Projection):
    """A readout's lines, on disk and to one sink: a check-in's are its calls' narrated rows, and its mint's cycle
    writes on after them (`draft_store.py::DraftStore.become`)."""

    derives = "readout.log"
    # The kinds whose line is their narrated row alone.
    _SAYS = (
        LLMCallStartRecord,
        LLMCallRecord,
        LLMCallProgressRecord,
        CellBeatRecord,
        RoundWarningRecord,
        RoundProposedRecord,
        ProviderHoldRecord,
        ProviderEasedRecord,
        SampleStartedRecord,
    )
    takes: ClassVar[RecordClasses] = _SAYS

    def __init__(self, readout: Path | None, *, sink: StatusFn | None) -> None:
        self._readout, self._sink = readout, sink
        # The lines a feed has said so far, mirrored at its end; ``None`` outside a feed.
        self._said: list[str] | None = None

    def _write(self, line: str) -> None:
        if self._sink is not None:
            self._sink(line)
        if self._said is None:
            self._mirror(line)
        else:
            self._said.append(line)

    def _mirror(self, *lines: str) -> None:
        """One locked append: a feed's lines land at its end, together."""
        if self._readout is None or not lines:
            return
        try:
            append_line(self._readout, "\n".join(map(strip_terminal, lines)).encode("utf-8"))
        except OSError, NotFoundError:
            # Said once, as the ledger's `derived_file_stale`: a readout that just ends reads as a run that stopped.
            self._readout = None
            raise

    def _say(self) -> None:
        """The fold's row of the line just fed, as one line: its tone's glyph, then its words."""
        if (row := self.told.said) is not None:
            said = row.said
            ink = YELLOW if said.tone in ("attention", "warn", "danger") else DIM
            self._write(f"  {ink}{GLYPH[said.tone]} {said_text(said)}{RESET}")

    def feed(self, record: CycleRecord) -> None:
        if isinstance(record, self._SAYS):
            self._say()


@contextmanager
def checkin_readout(stores: Stores, draft_id: str, sink: StatusFn | None = None) -> Iterator[None]:
    """A check-in's calls told in its draft's readout, at every door: one that watches holds it first, on its *sink*."""
    layout = CycleLayout(stores.drafts.draft_dir(draft_id))
    index = LedgerIndex.of(layout.ledger)
    # Held from the first line: it narrates what the readout says.
    index.live(CycleState)
    with index.projecting() as held:
        held.add(CheckinReadout(layout.readout, sink=sink))
        yield


class ReadoutProjection(CheckinReadout):
    # Its rows are the cycle's fold's: it takes every line the fold does.
    takes = CycleState.records

    def __init__(self, session: Session, *, sink: StatusFn | None) -> None:
        super().__init__(None, sink=sink)
        self._stores = session.store
        self._schema = session.bound_resolution.chain
        self._display_tags = display_tags(self._schema)
        # The round's opening, whose proposer and parent its population's table reads.
        self._opened: ProposeOpened | None = None
        self.measured_unit = session.backend_client.connector.measured_unit
        # Whether this launch reached its rounds (INIT seated them, or one closed): a stop before it reviews nothing.
        self._seated = False
        # The fold of `closed_rounds` over the statements it was read at.
        self._folded: tuple[tuple[RoundClosedRecord, ...], list[Round]] | None = None
        self._round_started_at: float | None = None
        self._standing_printed_for: str = ""
        self._block_racing: dict[int, int] = {}
        self._block_decided: dict[int, list[tuple[str, bool]]] = {}
        self._blocks_of = 0
        self._block_size = 1
        self._headed: set[int] = set()
        self._campaigns = session.store.campaigns
        # The cycle it reads, bound at each opening.
        self._session: Session | None = None
        # Its index's one fold, bound at each opening: the election and a race speak in keys.
        self._cycle: CycleState
        self._order_shown: list[int] = []

    @classmethod
    def on_cycle(cls, session: Session, sink: Callable[[str], None] | None, parent: Projection | None) -> Projection:
        """The line's one readout, opened on *session*'s cycle: a fork's continues its *parent*'s."""
        header = [] if isinstance(parent, cls) else launch_header(session)
        readout = parent if isinstance(parent, cls) else cls(session, sink=sink)
        readout.open_readout(session)
        for line in header:
            readout._write(line)
        return readout

    @property
    def _bound(self) -> Session:
        assert self._session is not None, "a readout reads the cycle it opened"
        return self._session

    def open_readout(self, session: Session) -> None:
        """A fork rebinds here; the file it leaves ends on the line naming the next one."""
        cycle_dir = self._campaigns.cycle_dir(session.hop).absolute()
        layout = CycleLayout(cycle_dir)
        self._cycle = LedgerIndex.of(layout.ledger).live(CycleState)
        path = layout.readout
        line = f"Readout: {short_form(path)} · {time.strftime('%Y-%m-%d %H:%M:%S')}"
        self._write(line)
        self._readout = path
        self._session = session
        self._mirror(line)

    def feed(self, record: CycleRecord) -> None:
        """The readout writes what the fold told of the line: a close the fold closed already is one
        line (`Narration.restates`), never a round's block."""
        closed = record if isinstance(record, RoundClosedRecord) else None
        self._seated = self._seated or closed is not None
        self._said = []
        try:
            if isinstance(record, self._SAYS) or self.told.restated:
                self._say()
            elif closed is not None:
                self.on_round_complete(closed)
            Projection.feed(self, record)
        finally:
            said, self._said = self._said or [], None
            self._mirror(*said)

    def _handle_phase(self, record: PhaseRecord) -> None:
        if record.phase == CampaignPhase.ORIGIN and record.step == "enter":
            self._write("\n" + _round_rule("ROUND 0 — ORIGIN", "C0 · campaign root"))
        act = record.act
        match act:
            # Round 0's PROPOSE bracket opens on no close: its ORIGIN rule above narrates it.
            case None | ProposeOpened() | ProposeClosed() if act is None or record.round == 0:
                rendered = ""
            case ProposeOpened():
                parent = self._closed_round(act.parent_round)
                rendered = render_round_start(act, record.round, parent, self._schema)
                self._opened = act
                self._round_started_at = time.monotonic()
            case ProposeClosed():
                assert record.round is not None, "a population is its round's"
                assert self._opened is not None, "a population closes the round its opening opened"
                rendered = render_population(
                    act,
                    record.round,
                    proposer=self._opened.node,
                    origin=self._closed_round(0),
                    parent=self._closed_round(self._opened.parent_round),
                    arms=[
                        self._cycle.narration.state(record.round, k)
                        for k in self._cycle.narration.announced(record.round)
                    ],
                    schema=self._schema,
                )
            case _:
                rendered = to_text(record.phase, act)
        if rendered:
            self._write(rendered)
        if isinstance(act, InitClosed):
            self._seated = True
        if (
            isinstance(act, InitClosed)
            and (resolved := self._campaigns.read(self._bound.hop, RESOLVED_RUN)) is not None
            and (resolved.standing_refusal is not None or resolved.panel_moved)
            and (standing := self._campaigns.read(self._bound.hop, STANDING_ROSTER)) is not None
        ):
            refused, cycle = resolved.standing_refusal, standing.cycle_id
            said = (
                f"the panel cycle {cycle} measured no longer resolves: {refused.message} · whether this run measures "
                "what it measured is unknown · restore what it names, or start anew"
                if refused is not None
                else f"a DIFFERENT panel than cycle {cycle} measured: its roster stands, and this run's rows compare "
                "to none before · pin the backend's roster or start anew"
            )
            self._write(f"  {YELLOW}{GLYPH['warn']} {said}{RESET}")

    # A round is its LAST close in the fold, so one re-closed on a warmed ruler shows the θ that
    # stands, with the δ scale's reading banked before each.
    def _closed_round(self, round_num: int) -> RoundClosedRecord:
        return self._cycle.standing.rounds[round_num]

    def _closes(self) -> list[RoundClosedRecord]:
        standing = self._cycle.standing.rounds
        return [standing[n] for n in sorted(standing)]

    def _served(self) -> list[ServedRound]:
        """The closed rounds as the cycle's fold serves them."""
        return [] if (dash := self._cycle.dashboard()) is None else dash.rounds

    def _handle_run_phase(self, record: RunPhaseRecord) -> None:
        if record.spend is not None:
            # The stop's ledger, folded once: its line and its digest read one rollup.
            spent = self._campaigns.spend(self._bound.hop, LEDGER_SPEND).spend
            self._write(render_run_spend(record.spend, spent))
            self._stop_digest(spent)
        state = record.state
        if not isinstance(state, Paused | Ended):
            # The arms gate is its narration row, its drafts, then the act that answers it.
            self._say()
            if isinstance(state, ArmsGate) and (held := RUN_PHASE_INFO[state.run_phase].refusal):
                for draft in draft_rows(state.drafts, state.ran_at):
                    self._write(f"  {said_line(draft)}")
                for line in acts_line(held.next_acts):
                    self._write(f"    {line}")
            return
        # Every entry point's readout ends on why, so no completion box repeats it; this block is
        # the stop's narration row.
        paused = state if isinstance(state, Paused) else None
        facts = self._cycle.facts
        head, *rest = stop_lines(
            state.stop_reason,
            detail=state.detail,
            cause=None if paused is None else paused.cause,
            bench=None if facts.bench is None else bench_said(facts.bench, self._bound.hop.campaign_id),
            error=facts.error,
        )
        ink = DIM if stop_reason_outcome(state.stop_reason) is StopOutcome.SUCCESS else YELLOW
        self._write(f"\n  {ink}■ {head}{RESET}")
        for line in rest:
            self._write(f"    {line}")

    def _stop_digest(self, spent: SpendRollup) -> None:
        """What a stop reads off the cycle's ledger: its spend per bucket, each hold on the last
        scale, the optimizer's review and the hard samples."""
        hop, config = self._bound.hop, cycle_config(self._stores, self._bound.at).config
        for line in render_spend_breakdown(spent):
            self._write(f"{DIM}{line}{RESET}")
        # A run stopped before its origin closed has no round to review.
        standing = self._cycle.standing
        if not self._seated or not standing.rounds:
            return
        for line in render_holds(self._served()):
            self._write(line)
        for line in render_cycle_repairs(self._audits()):
            self._write(line)
        hard = cycle_hard_samples(self._stores, hop, self._rounds(), config)
        measured = hard.ranked_keys
        order, ranked = rank_hard_samples(
            hard, {key: hard.positions[key] for key in measured}, measured=set(measured), order=config.hard_sample_order
        )
        queries = {sample.key: sample.query for sample in cycle_bank(self._stores, hop).samples}
        for line in render_hard_sample_heatmap(hard, queries, order, ranked):
            self._write(line)

    def _rounds(self) -> list[Round]:
        """The closed rounds, folded once per standing set: the stop's audits, clocks and hard samples
        read one fold, and a re-close folds again."""
        stood = tuple(self._closes())
        held, rounds = self._folded or ((), None)
        if rounds is None or not (len(held) == len(stood) and all(map(operator.is_, held, stood, strict=True))):
            # Off the records, where a closed selection filed the values its evaluator binds.
            evaluator = resolved(self._stores, self._bound.at).evaluator
            rounds = closed_rounds(self._stores, self._bound.hop, evaluator, moment=None)
            self._folded = (stood, rounds)
        return rounds

    def _audits(self) -> list[RoundAudit | None]:
        """Each closed round's audit, read off the cycle's ledger."""
        return round_audits(self._campaigns.cycle_dir(self._bound.hop), [r.round for r in self._rounds()])

    def _handle_pass_graded(self, record: PassGradedRecord) -> None:
        self._write(render_pass_graded(record))

    def _handle_cycle_final(self, record: CycleFinalRecord) -> None:
        # Round 0 is the reference the result is differenced against, never a search result.
        searched = [r for r in self._rounds() if r.round > 0] if self._seated else []
        for line in render_cycle_final(record.final, round_clocks(searched)):
            self._write(line)

    def _handle_bench_scored(self, record: BenchScoredRecord) -> None:
        self._write(said_line(bench_said(record.bench, self._bound.hop.campaign_id)))

    def _handle_run_wiring(self, record: RunWiringRecord) -> None:
        if (drift := record.defaults_drift) is not None:
            self._write(
                f"  {YELLOW}⚠ what this campaign's optimizer lays moved since the launch before "
                f"({', '.join(drift.moved())}): this launch runs today's values{RESET}"
            )
        if record.backend_revision is not None and (said := record.backend_revision.drift()):
            self._write(f"  {YELLOW}⚠ {said}: this launch measures on it as it is{RESET}")

    def _handle_sample_scored(self, record: SampleScoredRecord) -> None:
        result, at = record.result, "" if record.sample_idx is None else record.sample_idx + 1
        prefix, tags = f"  [{at:>3}] ", self._display_tags
        graded_parts = self._bound.evaluator_setup.evaluator.graded_parts
        self._write(fmt_query_result(record.position, result, graded_parts, prefix=prefix, display_tags=tags))

    def _handle_arm(self, record: ArmRecord) -> None:
        state = record.state
        # A proposal's line is its variation chain; one with none says nothing yet.
        if isinstance(state, Proposed) and state.individual.lineage.variations:
            self._say()
            return
        # A reference re-read is no arm the round proposed: its numbers print on the verdict line.
        if not state.role.is_proposal:
            return
        match state:
            case Measuring():
                self.on_sample_order(state.sample_order, state.n_priors)
                self.on_arm_measuring(state)
            case Cut() | Measured():
                self.on_arm_concluded(state, record.round, record.arm)

    def _handle_race_standing(self, record: RaceStandingRecord) -> None:
        current, breakdown = record.current, record.paired_breakdown
        if self._block_racing or not current or current == self._standing_printed_for:
            return
        self._standing_printed_for = current
        hardest_tag, hardest_p = "*self*", record.p_best
        if breakdown:
            hardest_id, hardest = min(breakdown.items(), key=lambda kv: kv[1])
            hardest_tag, hardest_p = hardest_id[:6], hardest
        n = len(breakdown)
        self._write(
            f"  {DIM}{record.member}:{RESET} P(best)={record.p_best:.1%} @ q{record.n_samples}  vs "
            f"hardest={hardest_tag} (P(c>p)={hardest_p:.1%})  (of {n} prior{'' if n == 1 else 's'})"
        )

    def on_sample_order(self, sample_order: list[int], n_priors: int) -> None:
        """Once per order: every turn of a round's walk announces the one it shares."""
        if not sample_order or self._block_racing or sample_order == self._order_shown:
            return
        self._order_shown = sample_order
        prior_s = "" if n_priors == 1 else "s"
        head = ", ".join(sample_tag(sid) for sid in sample_order[:3])
        self._write(
            f"  {DIM}shared order:{RESET} {head}, …  ({len(sample_order)} samples, win-opportunities first; {n_priors} "
            f"candidate prior{prior_s})"
        )

    def _render_block_lines(self) -> list[str]:
        # An arm is filed at its seat, not as the field narrows: a later block races what the blocks before it left.
        lines, left = [], 0
        for n in sorted({*self._block_racing, *self._block_decided}):
            racing = self._block_racing.get(n, left)
            decided = self._block_decided.get(n, [])
            left = racing - len(decided)
            cut = [label for label, was_cut in decided if was_cut]
            settled = " · settled" if len(cut) < len(decided) else ""
            lines.append(
                f"block {n}/{self._blocks_of}: {racing} raced · {'cut ' + ', '.join(cut) if cut else 'none cut'} · "
                f"{racing - len(cut)} survive{settled}"
            )
        return lines

    def on_arm_measuring(self, arm: Measuring) -> None:
        assert arm.position is not None
        label, idx, total, block = arm.label, arm.position.idx, arm.position.total, arm.block
        if block is not None:
            if block["n"] not in self._block_racing:
                self._block_racing[block["n"]] = block["racing"]
                self._blocks_of = block["of"]
                self._block_size = block["size"]
                self._write(
                    f"  {DIM}▦ block {block['n']}/{block['of']} · {block['size']} cells · "
                    f"{block['racing']} arms racing{RESET}"
                )
            if idx in self._headed:
                self._write(f"  {label}/{total}")
                return
            self._headed.add(idx)
        self._write(fmt_individual_header(label, total, arm.individual))

    def on_arm_concluded(self, scores: Concluded, round_num: int, arm: ArmKey) -> None:
        w, narration = 66, self._cycle.narration
        # Of its cells, those its race caught it up on: it was decided in its own walk.
        fold, caught = narration.fold(round_num, arm), len(narration.caught(round_num, arm))
        assert scores.position is not None
        label, total = scores.label, scores.position.total
        cut = isinstance(scores, Cut)
        if self._block_racing and fold is not None and (cut or arm_elimination(scores)):
            block = -(-(fold.walked - caught) // self._block_size)
            self._block_decided.setdefault(block, []).append((label, cut))
        # No reading yet: the election that pairs it against its reference has not run.
        summary = individual_summary(scores, fold, caught, unit=self.measured_unit)

        self._write(f"  {_box_top(f'{label}/{total}', summary.tag, width=w)}")
        if summary.body_line:
            self._write(f"  {_box_line(summary.body_line, width=w)}")
        for line in summary.detail_lines[:-1]:
            self._write(f"  {_box_line(line, width=w)}")
        if summary.detail_lines:
            self._write(f"  {_box_bottom_info(summary.detail_lines[-1], width=w)}")
        else:
            self._write(f"  {_box_bottom(width=w)}")
        # A gate read against one arm (`race.py::StageGate`) cuts on their cells alone, so each prints its terms.
        stop, basis = arm_elimination(scores), self._cycle.filed_basis
        if cut and stop is not None and basis is not None and (over := stop.context.get("over")) is not None:
            (_, own), (_, held) = narration.tape(round_num, arm), narration.tape(round_num, over)
            for line in gate_lines(label, own, held, basis):
                self._write(line)

    def on_round_complete(self, round_result: RoundClosedRecord) -> None:
        series = self._cycle.standing.series[round_result.round]
        rn = round_result.round
        elapsed_label = ""
        if self._round_started_at is not None:
            elapsed = time.monotonic() - self._round_started_at
            elapsed_label = f" — {duration_words(elapsed)}"
        self._round_started_at = None
        # Round 0 is the origin's read, no election's verdict.
        verdict = rn > 0
        if verdict:
            self._write(
                render_round_verdict(
                    round_result,
                    round_verdict_basis(round_result),
                    series.levels[rn],
                    composite_text=self._cycle.formula,
                )
            )
        self._write("")
        self._write(_node_top(f"ROUND {rn} SUMMARY{elapsed_label}"))
        standing = self._cycle.standing.standing
        assert standing is not None, "a round's summary reads the line its close just folded"
        if (climb := standing.climb) is not None:
            self._write(_node_line(climb.line))
            self._write(_node_line(f"  {standing.score_line}"))
        closes = self._closes()
        table = render_progress_table(closes, series)
        for line in table.split("\n"):
            self._write(line)
        for line in self._render_block_lines():
            self._write(_node_line(line))
        self._block_racing, self._block_decided, self._headed = {}, {}, set()
        formula = self._cycle.formula
        formula_short = None if formula is None else formula.short
        formula_full = None if formula is None else formula.formula
        fold, election = round_result.fold, round_result.election
        composite = None if fold is None else fold.value("composite")
        if not verdict and fold is not None and composite is not None and (formula_short or formula_full):
            # No round-0 fallback reference: a cross-subset one reads draw difficulty as candidate lift.
            for line in render_composite_block(
                fold.graded_parts.composite,
                formula_short or formula_full,
                fold.values(),
                reference=None
                if election.selected is None or (pair := round_result.vs_reference(election.selected)) is None
                else pair.reference_level("composite"),
                use_short_names=bool(formula_short),
                unlisted=frozenset({fold.graded_parts.hit}),
            ):
                self._write(_node_line(line))
        if stats := render_round_stats(round_result, self.measured_unit):
            for line in stats.split("\n"):
                if line:
                    self._write(line)
        served = next(r for r in self._served() if r.round == rn)
        for line in render_round_block(served):
            self._write(line)
        [audit] = round_audits(self._campaigns.cycle_dir(self._bound.hop), [rn])
        for line in render_round_repairs(audit):
            self._write(line)
        self._write(render_advance_status(election, standing.rounds_without_advance))
        knobs = cycle_config(self._stores, self._bound.at).config.optimization
        if (target := knobs.halt_at_fitness) is not None:
            floor, reread = ceiling_floor(self._rounds())
            armed = "unarmed: no round re-read the adopted pick yet" if floor is None else f"{floor:.3f} bound"
            self._write(_node_line(f"Ceiling stop at {target:g}: {armed} ({reread} re-read cells)"))
        self._write(_node_bottom())
