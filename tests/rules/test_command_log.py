"""`infrastructure/store/command_log.py`: what a commanded stop says, and the hold each folded press stands for."""

from promptpotter.domain.command_effects import StandingEffect
from promptpotter.domain.command_events import CommandAckRecord, CommandAckStatus, CommandRecord
from promptpotter.domain.command_payloads import (
    LoopPayload,
    ReasonedPayload,
    SetSampleLookaheadPayload,
    SubmitArmsPayload,
)
from promptpotter.infrastructure.store.command_log import Controls, LookaheadAsk, LoopAsk, PauseAsk, _Inbox
from promptpotter.shared.identity import SYSTEM_PRINCIPAL, Principal

_AUTO = SetSampleLookaheadPayload(campaign_id="c", cycle_id="k", cells=2, auto=True)
_ROUND = SetSampleLookaheadPayload(campaign_id="c", cycle_id="k", cells=3)
_DISARM = SetSampleLookaheadPayload(campaign_id="c", cycle_id="k", cells=1)
# A press filed (its payload, or none where only an ack lands), then acked, stamped with a hold where accepted.
type _Step = tuple[str, LoopPayload | None, CommandAckStatus, str | None]


def _asked(command_id: str, payload: LoopPayload) -> CommandRecord:
    return CommandRecord(
        command_id=command_id,
        kind=payload.kind,
        payload=payload,
        idempotency_key=command_id,
        act_digest=command_id,
        issued_by=SYSTEM_PRINCIPAL,
        subject="cycle:c/k",
        filer="f",
        timestamp="now",
    )


def _slot(*steps: _Step) -> LookaheadAsk | None:
    """The look-ahead slot an inbox folds: each step files its press (where named), then acks it."""
    inbox = _Inbox()
    for command_id, payload, status, hold in steps:
        if payload is not None:
            inbox.feed(_asked(command_id, payload))
        if status == "accepted":
            inbox.feed(CommandAckRecord(command_id=command_id, status=status, effect=StandingEffect(hold=hold)))
        else:
            inbox.feed(CommandAckRecord(command_id=command_id, status=status))
    return inbox.value().lookahead


def test_a_commanded_stop_says_its_commands_reason_and_author() -> None:
    # A run's `StopReading.detail` and its pause's stop read this; a cancel's reason is its target's.
    asker = Principal("default", "default")
    rows = [
        (PauseAsk("c1", asker, "now", "job", "x"), "x (pause by default)"),
        (PauseAsk("c1", asker, "now", "job"), "pause by default"),
        (PauseAsk("c1", asker, "now", None, cancels=True), "cancel by default"),
    ]
    for ask, said in rows:
        assert ask.said == said, ask
    # The reason a command files is one line: a stop's words never break across two.
    assert ReasonedPayload(reason=" a\n b ").reason == "a b" and ReasonedPayload(reason=" \n").reason == ""


def test_an_auto_look_ahead_stands_for_no_run_and_a_one_round_press_for_its_hold() -> None:
    # An `auto` an ack stamped with a live run's hold is a mode all the same (`standing_hold`).
    for payload, hold in ((_AUTO, None), (_ROUND, "h")):
        slot = _slot(("p", payload, "accepted", "h"))
        assert slot is not None and slot.hold == hold, payload


def test_a_control_for_a_hold_keeps_its_presses_and_the_mode_and_drops_another_holds() -> None:
    def held(hold: str | None, lookahead: LookaheadAsk | None = None) -> Controls:
        return Controls(
            pauses=(PauseAsk(f"p{hold}", SYSTEM_PRINCIPAL, "now", hold),),
            skips=(LoopAsk(f"s{hold}", hold, "now"),),
            lookahead=lookahead or LookaheadAsk(f"l{hold}", _ROUND, hold),
            submissions=(
                (LoopAsk(f"a{hold}", hold, "now"), SubmitArmsPayload(campaign_id="c", cycle_id="k", keep=[0])),
            ),
        )

    mode = LookaheadAsk("auto", _AUTO, None)
    assert held("h").for_holds({"h"}) == held("h"), "a press stamped with the run's own hold fell"
    assert held("g").for_holds({"h"}) == Controls(), "a press another hold was asked reached this run"
    assert held("g", mode).for_holds({"h"}).lookahead == mode, "the `auto` mode fell with a run's hold"


def test_the_look_ahead_slot_holds_one_press_and_ends_the_mode_at_its_ack() -> None:
    # Decision 2: one slot, the mode or one round's press; a press turning `auto` off ends it at its own ack.
    auto: _Step = ("a", _AUTO, "accepted", None)
    one: _Step = ("r", _ROUND, "accepted", "h")
    rows: list[tuple[list[_Step], str | None]] = [
        ([auto, one], "r"),
        ([auto, one, ("r", None, "voided", None)], None),
        ([auto, ("d", _DISARM, "applied", None)], None),
        ([auto, ("n", _ROUND, "applied", None)], None),
        ([one, ("a2", _AUTO, "accepted", "h")], "a2"),
    ]
    for steps, kept in rows:
        slot = _slot(*steps)
        assert (None if slot is None else slot.command_id) == kept, steps
