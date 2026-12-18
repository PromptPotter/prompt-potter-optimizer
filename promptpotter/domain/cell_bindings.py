"""Every name a graded cell binds, one row each with the source that binds it: the core's here, a connector's in its
declaration (`Connector.cell_bindings`), a campaign's observations and judges beside them
(`compiler.py::campaign_bindings`)."""

from collections import Counter
from collections.abc import Iterable
from typing import Any, Literal

from promptpotter.domain.scoring import TURN_STEP_SUFFIX
from promptpotter.domain.scoring_spec import DialKind
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.worded import Worded

BindingSource = Literal[
    "cell", "grade", "channel", "row health", "pipeline", "turn", "observation", "connector", "judge"
]


class CellBinding(FrozenModel):
    name: str
    source: BindingSource
    description: str
    # ``None`` for a binding no reader ranks.
    direction: Literal["high", "low"] | None = None
    # The values a binding takes where it takes only those.
    value_set: frozenset[float] | None = None
    # ``None`` reaches a criterion through a typed expression only.
    dial: DialKind | None = None
    primary: bool = False
    # The row names every binding ending in its `name`.
    suffix: bool = False

    def holds(self, name: str) -> bool:
        return name.endswith(self.name) if self.suffix else name == self.name


def one_table(rows: Iterable[CellBinding]) -> dict[str, CellBinding]:
    """By name; a name two rows declare is refused, naming both sources."""
    held = tuple(rows)
    if twice := sorted(name for name, n in Counter(row.name for row in held).items() if n > 1):
        sources = {name: [row.source for row in held if row.name == name] for name in twice}
        raise ValueError(f"cell binding(s) declared twice: {sources}; a name has one source.")
    return {row.name: row for row in held}


def _row(name: str, source: BindingSource, description: str, **facets: Any) -> CellBinding:
    return CellBinding(name=name, source=source, description=description, **facets)


_UNIT = frozenset({0.0, 1.0})
_ANCHORED: dict[str, Any] = {"direction": "low", "dial": "anchored"}
_HEALTH: dict[str, Any] = {"value_set": _UNIT, "dial": "unit"}

# The core cell's: every connector's cells bind these. The dialable rows keep their order: a dial set is spelled in it.
CELL_BINDINGS: Worded[str, CellBinding] = Worded(
    one_table(
        (
            _row(
                "fitness",
                "grade",
                "The cell's correctness under the per-sample formula.",
                direction="high",
                primary=True,
            ),
            _row("ground_truth_rank", "cell", "Where the truth landed in the ranking; 1 is the top.", direction="low"),
            _row(
                "latency",
                "channel",
                "Seconds the cell took when measured; a replay keeps them.",
                **_ANCHORED,
                primary=True,
            ),
            _row("unworked", "channel", "Seconds the cell sat blocked (suspend, rate-limit queue).", **_ANCHORED),
            _row("cost", "channel", "USD the cell cost.", **_ANCHORED, primary=True),
            _row("tokens", "channel", "Input plus output tokens the cell spent.", **_ANCHORED, primary=True),
            _row(
                "target_prompt_chars",
                "pipeline",
                "Characters of the candidate's prompt template.",
                **_ANCHORED,
                primary=True,
            ),
            _row("errored", "row health", "1 where the cell errored, else 0.", direction="low", **_HEALTH),
            _row(
                "degraded",
                "row health",
                "1 where a pipeline node did not finish cleanly, else 0.",
                direction="low",
                **_HEALTH,
            ),
            _row(
                "cached",
                "row health",
                "1 where the cell was replayed from the archive, else 0.",
                direction="high",
                **_HEALTH,
                primary=True,
            ),
            _row("error", "cell", "The cell's error message, else None."),
            _row("predicted", "cell", "The answer the cell's reply carried."),
            _row("ground_truth", "cell", "The sample's label."),
            _row("n_candidates", "cell", "How wide the ranking the truth sat in was."),
            _row("input_tokens", "cell", "Input tokens the cell's steps spent."),
            _row("output_tokens", "cell", "Output tokens the cell's steps spent."),
            _row("cell_report", "pipeline", "The connector's report, bound key by key."),
            _row("diagnostics", "pipeline", "The backend's diagnostics of the cell."),
            _row("judge_readings", "pipeline", "What each judge read off the cell."),
            _row("outcome_note", "pipeline", "The backend's note on the cell's outcome."),
            _row("question", "pipeline", "The question the pipeline was asked."),
            _row("reasoning_trace", "pipeline", "The reasoning the reply carried."),
            _row("reply_slot", "pipeline", "The JSON slot the reply was asked in."),
            _row("result_ranking", "pipeline", "The ranking the pipeline returned."),
            _row("step_phases", "pipeline", "Each step's phases."),
            _row("step_timings", "pipeline", "Seconds each step took."),
            _row("step_tokens", "pipeline", "Tokens and price each step spent."),
            _row("terminal_node", "pipeline", "The node that answered."),
            _row("total_time", "pipeline", "Seconds the backend took over the cell."),
            _row("turns", "pipeline", "The cell's agent turns."),
            _row("unread_sends", "pipeline", "Sends the backend made and never read."),
            _row("unworked_s", "pipeline", "Seconds the cell sat blocked, as filed."),
            _row("n_turns", "turn", "Agent turns the cell took."),
            _row("n_tool_calls", "turn", "Tool calls the cell's turns made."),
            _row(TURN_STEP_SUFFIX, "turn", "Turns one named step took, per step.", suffix=True),
            _row(
                "retrieval_shortfall",
                "observation",
                "Per-sample min(observed/target, 1.0) across nodes with max_*/num_* limits "
                "on list-valued outputs. 1.0 = target met or exceeded.",
            ),
        )
    )
)


def bound(table: Iterable[CellBinding], name: str) -> CellBinding | None:
    """The row binding *name*: its own, else a suffix row's."""
    return next((row for row in table if row.holds(name)), None)
