"""What the renderers share, view-free: a panel's items, its caps and its instructions."""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import NamedTuple

from promptpotter.application.optimizers.fence import FENCE_CLOSE, FENCE_OPEN_PREFIX, TrustedText, UntrustedText
from promptpotter.domain.arms import arm_name, leaves_reading
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.optimizer_template import NOTES_SLOT
from promptpotter.domain.paired_reading import PairedReading, RoundArm
from promptpotter.domain.pipeline_schema import PipelineSchema, closing
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import RoundEnding


def rotated_by_round[T](items: Sequence[T], round_num: int, step: int) -> list[T]:
    """A panel's window rule: *items* turned *step* places per round, so round 1 reads the head and
    each later round the next window, never one head forever."""
    start = (round_num - 1) * step % len(items) if items else 0
    return [*items[start:], *items[:start]]


# Tags alone: a path or an env-var name is an honest skill body's, never an injection's mark.
MARKUP = re.compile(
    rf"</?\s*(?:system|assistant|user)\b[^>]*>|{re.escape(FENCE_CLOSE)}|{re.escape(FENCE_OPEN_PREFIX)}", re.IGNORECASE
)

# What bounds an `output_schema_descriptions.<path>` value: a winner's description compounds.
SCHEMA_DESCRIPTION_MAX_CHARS = 400


class WriterAsks(NamedTuple):
    """What fills `l1_generate`'s template, a slot each."""

    situation: str
    find: str
    write: str
    settings: str


class WriterWords(NamedTuple):
    """What the writer is told of the rows it is shown, and of the prompt they ask for."""

    situation: str
    find: str
    hold: str
    reply: str


# `{n}` the questions shown, `{prompt}` which of the two below holds of the prompt in hand.
_ANSWERED = WriterWords(
    situation="A small, literal model answers one question at a time with it. {prompt}",
    find="Find the rule that decides EVERY question above, not the common ones. Group the questions by right answer, "
    "find what separates neighbouring answers, write down each candidate rule and check it against the questions one "
    "by one; drop a rule of the current prompt that the questions contradict. Look at parts of the question the "
    "current prompt never mentions: they may decide.",
    hold="the possible answers with the exact condition that leads to each, in the order to check them, how neighbours "
    "are told apart, the exceptions that matter, and 8 to 15 short examples you make up in the style of the questions, "
    "never copied.",
    reply="Where a held element asks for the answer alone, ask for no steps and no bold. Only where none does and an answer has to "
    "be worked out, tell the model to write the few short steps first and the answer alone on the last line in **bold**. "
    "Answers are written exactly as the right answers above.",
)
_FIRST_DRAFT = "The prompt below is a first draft that nobody has improved yet. "
_TAKEN_OVER = "The prompt below was written by an earlier run and is good, but not finished. "
_KEEP_WHAT_WORKS = (
    "You see {n} questions with their right answers, and what the current prompt answered where it is known to be wrong. "
    "Keep what works: change what the wrong answers show to be wrong, missing or read otherwise than meant."
)
_QUESTIONS = {
    "first": _FIRST_DRAFT + "You see {n} questions with their right answers.",
    "taken over": _TAKEN_OVER + _KEEP_WHAT_WORKS,
    "later": "The prompt below was written from the questions you see and is good, but not finished. "
    + _KEEP_WHAT_WORKS,
}
_CHECKED = WriterWords(
    situation="A small, literal model writes one text at a time with it. Each text is scored from 0 to 1 by fixed "
    "checks; there is no right answer to copy. {prompt}You see texts the current prompt produced, their scores and the "
    "checks each one missed.",
    find="Find what separates the texts that keep every check from those that miss one, and work out what each named "
    "check wants, exactly. Check your reading of every check against the texts that kept it and those that missed it; "
    "drop a rule of the current prompt that the scores contradict. The lengths beside the texts are measured. A small "
    "model cannot count what it writes: where texts run over a limit, or far under it, ask for fewer or more sentences "
    "and name a number well inside the limit, until the measured lengths fit.",
    hold="what the text must hold and must never hold, in the order to write it, limits as numbers with some room to "
    "spare, a short check before the end, and one or two short examples you make up in the style of the inputs, never "
    "copied.",
    reply="The reply must be the finished text alone, without remarks about it.",
)


# Each row a whole run of an optimizer (L4).
_RUNS = WriterWords(
    situation="The prompts below are the steps of an optimizer: a program that rewrites a small model's prompt over a "
    "few rounds. You see whole runs of it, each on one task: the prompt it started from, the one it ended on, their "
    "scores on held-out questions, and what each round did.",
    find="Compare the runs that gained most of what they could with those that gained little, and find what the "
    "optimizer did in the one and not in the other: what its rewrites took from the questions, what they left out, "
    "what a later round added or lost. A run that began at a prompt an earlier run ended on shows what it does when the "
    "easy gains are gone. Keep only what holds on more than one task.",
    hold="what to look for, in the order to work, and what the finished text must hold.",
    reply="Name no task you saw: it is used on tasks nobody here has seen.",
)


def writer_words(*, runs: bool, checked: bool, standing: str, questions: int) -> WriterWords:
    """*runs*: the rows are optimizer runs; *checked*: a checker grades the rows, which hold no right answer;
    *standing* (`_QUESTIONS`): the prompt in hand is a start nobody has improved, one an earlier run wrote, or this
    run's own."""
    if runs:
        return _RUNS
    if checked:
        said = {"first": _FIRST_DRAFT, "taken over": _TAKEN_OVER, "later": ""}[standing]
        return _CHECKED._replace(situation=_CHECKED.situation.format(prompt=said))
    said = _QUESTIONS[standing].format(n=questions)
    return _ANSWERED._replace(situation=_ANSWERED.situation.format(prompt=said))


def elements_ask(
    words: WriterWords, *, standing: str, opened: Sequence[str], added: Sequence[str], adds: bool, length: str
) -> str:
    """Which of the *opened* elements the writer writes: every one of a start, later those the rows speak for; *added*
    are those an earlier round gave the prompt, and *adds* whether its node takes more."""
    own = "under a short lower_snake_case name of your own, where a rule needs a place of its own."
    if standing == "later":
        said = [
            "Then change the elements the rows above speak for and leave the rest: one, several, or all where that is "
            "needed. Write each one you change new and whole.",
            *([f"You may add an element {own}"] if adds else ()),
            *([f"An empty block takes out one added earlier ({', '.join(added)})."] if added else ()),
            f"Open to you: {', '.join(opened)}. Together, those you leave included, the elements hold",
        ]
    else:
        said = [
            f"Then write EVERY one of these elements new and whole: {', '.join(opened)}.",
            *([f"You may add more, each {own}"] if adds else ()),
            "Together they hold",
        ]
    reader = "Write for a reader that takes every word literally."
    return "\n" + " ".join([*said, words.hold, words.reply, reader, length])


# Where a panel lists something the writer may set.
SETTINGS_ASK = (
    "\nOnly where a panel above shows that a setting it lists must change, add after your elements "
    '<settings>{"node": {"param": value}}</settings>.'
)
# The most a writer of no text (`SETTINGS_ALONE`) moves in one reply.
SETTINGS_MOST = 2
MOVE_ASK = (
    "\nThe texts stay as they are. Change the one setting listed above whose change the rows speak for most, or two that "
    "belong together, each to a value it does not run at now."
)
SHOTS_ASK = ' A node\'s shots go there too, as "shots": [ids].'
# What a writer whose thinking ran out of room is asked once, with its own notes.
WRITER_ON_CUT = (
    "# Your notes so far\nYou have worked on this already and ran out of room; the notes break off where you stood:\n\n"
    f"{NOTES_SLOT}\n\nThe work ends here: write the finished elements now, in the tags asked for, from what the notes "
    "have established, and state plainly what they hold as sure."
)
# `training_questions`, whole rows until full, and the most one question may take of it.
QUESTIONS_CHARS = 180_000
QUESTION_MAX = 20_000

# Of a row's question, its answer, its truth, or a field of either.
ROW_TEXT_CAP = 1200
SHARED_OPENING_MARK = "[…the shared opening]"
# The fields of an object a row says.
ANSWER_FIELDS_SHOWN = 12
JUDGE_REASON_CAP = 200
# Compressed bytes per char a trace's second half adds to its first; below it the trace loops.
LOOP_NOVELTY = 0.05
DEGENERATE_TRACE_CAP = 600
MISS_NOTE_CAP = 120
MISS_STEP_CAP = 160
# Each bounds a panel, so its node's prompt, on a dataset of any size: each text of a row takes
# `ROW_TEXT_CAP` of it at most, and as many rows show as it holds. `failing_samples` where rows have right answers:
MISS_PANEL_CHARS = 8000
# `parent_rows` on the critique, whose largest measured one ran 32,523, and `failing_samples` where a checker grades the
# rows, each half misses, half texts that keep every check; and the least `parent_rows` cuts a row's text to:
PARENT_ROWS_CHARS = 40000
ROW_TEXT_MIN = 300
# `sample_transcripts`, and in it one row's run and each of its other texts where `transcript_chars` is unbounded,
# so the first row always fits:
TRANSCRIPTS_CHARS = 120000
TRANSCRIPT_RUN_MAX = 60000
TRANSCRIPT_TEXT_MAX = 10000
BLOCK_POOL_CHARS = 8000
# These bound `mutation_memory`: its rounds, an edit's mechanism before the newest of them, and one thing it moved.
MEMORY_ROUND_CAP = 4
OLDER_MECHANISM_CAP = 160
MOVE_CAP = 160
# One loss is a noisy cell's chance flip; from here it is evidence about EDITING.
LOST_CELL_MIN = 2
NODE_FAILURE_RENDER_CAP = 3
RUNTIME_FAILURE_RECENCY_WINDOW = 6
VALIDATION_RENDER_CAP = 8
ANSWER_LABEL_STEM = 40
ANSWER_TALLY_ROWS = 5
DEMO_QUERY_STEM = 80
RECOMBINATION_VALUE_STEM = 160
# The evaluator parses these, so an edit to one scores near 0 however good its reasoning.
L1_HELD_PROMPT_FIELDS: tuple[str, ...] = ("answer_format",)
# The ELECTIONS panel's reach: its latest rounds, and per round the challengers its pick beat.
ELECTION_ROUNDS_SHOWN = 8
UNELECTED_SHOWN = 2


class ElectionRow(NamedTuple):
    """One round's election as a layer that may re-elect reads it: the pick, else the arm the
    line moved on to uncrowned, and the best of the proposed arms left unelected, in the round's
    own rank."""

    round: Round
    picked: ArmKey | None
    moved_to: ArmKey | None
    unelected: tuple[ArmKey, ...]

    @property
    def stood_on(self) -> ArmKey | None:
        """The round's own arm it ended on, crowned or not: the next rounds' parent."""
        return self.picked or self.moved_to


def election_table_rows(rounds: Sequence[Round]) -> list[ElectionRow]:
    rows: list[ElectionRow] = []
    for rr in rounds:
        if rr.election.ending is RoundEnding.ADOPTED:
            continue
        picked = rr.election.selected
        moved_to = rr.election.leading if rr.election.ending is RoundEnding.MOVED else None
        ranked = (row.reading.arm.key for row in rr.ranked())
        unelected = tuple(
            key
            for key in ranked
            if key not in (picked, moved_to) and key in rr.proposed and leaves_reading(rr.proposed[key])
        )
        rows.append(ElectionRow(rr, picked, moved_to, unelected[:UNELECTED_SHOWN]))
    return rows[-ELECTION_ROUNDS_SHOWN:]


class StandOn(NamedTuple):
    """An arm `fork_proposal.stand_on` may name, and its reading over the arm the line stands on."""

    at: RoundArm
    reading: PairedReading


def reelection_roster(rounds: Sequence[Round]) -> dict[str, RoundArm]:
    """By label, every arm the ELECTIONS panel lists but those the run's goal refused, the one the line stands on now
    included."""
    roster: dict[ArmKey, tuple[str, RoundArm]] = {}
    for row in election_table_rows(rounds):
        for key in ((row.stood_on,) if row.stood_on is not None else ()) + row.unelected:
            if key not in roster and key not in row.round.election.refused:
                label = arm_name(key, row.round.arms[key], row.round.round).label
                roster[key] = (label, RoundArm(round=row.round.round, arm=key))
    return dict(roster.values())


def l1_target_schema(schema: PipelineSchema, nodes_ran: frozenset[str] | None) -> PipelineSchema:
    """The target as every potter node reads it: `L1_HELD_PROMPT_FIELDS` held on each prompt node,
    and a node *nodes_ran* (`Target.nodes_ran`) observed never running held whole, unless none of them ran."""
    if nodes_ran is not None and nodes_ran.isdisjoint(n.name for n in schema.prompt_nodes()):
        nodes_ran = None
    return schema.narrow(
        {
            node.name: closing(
                L1_HELD_PROMPT_FIELDS
                if nodes_ran is None or node.name in nodes_ran
                else (*node.param_keys, *node.prompt_fields)
            )
            for node in schema.prompt_nodes()
        }
    )


@dataclass(frozen=True)
class PoolParent:
    """One recombination pool entry: a measured individual, its level on the line's paired-lift ladder
    (`run_standing.py::lift_levels`; ``None`` where no rung to it was read), and whether it is in the
    population a main is drawn from."""

    individual: OptSearchPoint
    label: str
    level: float | None
    main: bool


class RecombinationOffer(NamedTuple):
    """What L2's `recombinations` field is closed on: the children it may name, the labels a main
    and a donor may take, and the locus names a donor may give."""

    children: int
    mains: tuple[str, ...]
    labels: tuple[str, ...]
    loci: tuple[str, ...]


@dataclass(frozen=True)
class Item:
    """An ``UntrustedText`` is dataset-derived; the fence around it is the composition's to emit."""

    text: TrustedText | UntrustedText
    # The `[#id]` row this item is about.
    row: int | None = None
    # It quotes its row whole.
    whole: bool = False
    # What it says instead once a placed item, in any panel, quotes its row whole.
    short: TrustedText | UntrustedText | None = None


def trusted(text: str) -> list[Item]:
    """A renderer's one trusted item; an empty *text* places nothing."""
    return [Item(TrustedText(text))]
