"""A replay, never a second run: candidate generation is non-deterministic, so two runs are no A/B."""

import argparse
import logging

from promptpotter.application.bench.line import run_result
from promptpotter.application.commands import measuring
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_addressing import cycle_target, launched
from promptpotter.application.cycle_reads import view_cycle
from promptpotter.application.evidence.ab_replay import ab_replay_cycle
from promptpotter.application.initialization.scoring_scope import open_diagnostic
from promptpotter.application.views.render.phase import result_line
from promptpotter.config.logging import setup_logging
from promptpotter.domain.command_effects import VerifySaturated
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import FinalTestPayload, VerifyCandidatePayload
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.phases import StopOutcome
from promptpotter.domain.said import said_text
from promptpotter.domain.verification import VerifyReading
from promptpotter.presentation.cli.commands.launch import ctrl_c_cancels
from promptpotter.presentation.cli.commands.writes import given_fields
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import BadRequestError, OperatorInputError


async def cmd_ab(args: argparse.Namespace) -> CommandResult:
    setup_logging(style="full" if args.verbose else "cli")
    cycle = view_cycle(args.stores, cycle_target(args.stores, args.address).path)
    stores, hop = cycle.stores, cycle.hop
    async with open_diagnostic(stores, stores.campaigns.campaign_cycle(hop)) as session:
        report = ab_replay_cycle(hop, session)

        scope = f"campaign {report.campaign_id} — {report.n_cycles} cycle(s), {report.n_rounds} round(s)"
        if not report.divergences:
            human = (
                f"A/B replay: {scope} re-derived IDENTICALLY under the current engine, each cycle on its own "
                f"evaluator (this one's '{report.evaluator_id}'). Nothing departs: every measurement in this lineage still "
                "carries over, so a change of this size needs no fork."
            )
        else:
            lines = [
                f"A/B replay: {scope}, each cycle on its own evaluator (this one's '{report.evaluator_id}') — the "
                f"change departs the record at {len(report.divergences)} point(s), leaving {len(report.divergent)} "
                "round(s) counterfactual. Fork at each departure to carry the rest forward:"
            ]
            for d in report.divergences:
                alt = f" → would stand on {d.alternative_candidate_id}" if d.alternative_candidate_id else ""
                lines.append(f"  {d.cycle_id}::r{d.round}{alt}")
            lines.append(
                f"  ({len(report.mismatches)} decision(s) re-derived differently up to those points; beyond them "
                "nothing was replayed, because it describes a history that would not have happened.)"
            )
            lines += [
                f"    round {d.round_num} [{d.kind}]: recorded={d.recorded_outcome!r} → current={d.current_outcome!r}"
                for d in report.mismatches
            ]
            human = "\n".join(lines)

        return CommandResult(data=report.model_dump(mode="json"), human=human)


logger = logging.getLogger("promptpotter.presentation.cli.final_test")


async def cmd_final_test(args: argparse.Namespace) -> CommandResult:
    store = args.stores
    campaign_id = args.campaign_id or launched(store).campaign_id
    payload = OperatorInputError.validating(FinalTestPayload, {"campaign_id": campaign_id, "skip": args.skip})
    call = CommandCall(payload, door=Door.TERMINAL)
    dispatcher = CommandDispatcher(store)
    with ctrl_c_cancels(dispatcher, call.command_id):
        sent = await dispatcher.answer(measuring.final_test, call)
    score, graded = sent.result, sent.payload.campaign_id
    logger.info("final test: %s -> %s", graded, score.state)
    line = store.campaigns.campaign_cycle(store.campaigns.live_cycle(store.campaigns.campaign(graded).root_hop))
    said = said_text(result_line(run_result(store, line, score), score, graded))
    # A pass that broke is refused above; one a pause cut answers, and exits as a paused run does.
    code = 0 if score.stop is None else StopOutcome.PAUSED.exit_code
    return CommandResult(data=score.model_dump(mode="json"), human=f"{graded}: {said}", exit_code=code)


async def cmd_verify(args: argparse.Namespace) -> CommandResult:
    setup_logging(style="full" if args.verbose else "cli")
    spec = Subject.parse(args.subject)
    if spec.kind != "candidate" or spec.lens or spec.samples:
        raise BadRequestError(
            "verify takes one searchpoint and no mask: `<campaign>::<cycle>/r<round>/<candidate_id>`."
        )
    stores = args.stores
    named = {"address": Subject.of(spec.path).address, "candidate_id": spec.candidate_id}
    fields = {**given_fields(args, VerifyCandidatePayload), **named}
    payload = OperatorInputError.validating(VerifyCandidatePayload, fields)
    call = CommandCall(payload, door=Door.TERMINAL)
    dispatcher = CommandDispatcher(stores)
    with ctrl_c_cancels(dispatcher, call.command_id):
        dispatched = await dispatcher.answer(measuring.verify_candidate, call)

    graded = dispatched.result
    if isinstance(graded, VerifySaturated):
        return CommandResult(human=f"{spec.candidate_id}: {graded.said}")
    reading = graded.reading
    assert isinstance(reading, VerifyReading), "a graded verify pass reads under its evaluator"
    return CommandResult(data=reading.model_dump(mode="json"), human=said_text(reading.said))
