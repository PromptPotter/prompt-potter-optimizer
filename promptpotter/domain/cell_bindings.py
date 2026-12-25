"""Every name a graded cell binds, one row each with the source that binds it: the core's here, a connector's in its
declaration (`Connector.cell_bindings`), a campaign's observations beside them
(`compiler.py::campaign_bindings`)."""

from collections import Counter
from collections.abc import Iterable
from typing import Any, Literal

from promptpotter.domain.paired_reading import MeasurandUnit
from promptpotter.domain.scoring import TURN_STEP_SUFFIX
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.worded import Worded

BindingSource = Literal["cell", "channel", "row health", "pipeline", "turn", "observation", "connector"]


class CellBinding(FrozenModel):
    name: str
    source: BindingSource
    description: str
    # One number a cell, its text, or many values (a list, or a map by key), which a series row folds on the cell.
    kind: Literal["number", "text", "many"] = "number"
    # What it says of the answer or of its label: absent where the cells carry none (`compiler.py`). `verdict`: what a
    # connector's verifier always answers (`Connector.required_observation_keys`), so a silent reply may be its shape.
    tells: Literal["answer", "label", "rank", "verdict"] | None = None
    # Measured where the cell errored: its health, its inputs, its error and what was billed. Every other binding is
    # read off a reply that never came.
    on_error: bool = False
    # The values a binding takes where it takes only those.
    value_set: frozenset[float] | None = None
    # The row names every binding ending in its `name`.
    suffix: bool = False
    # The unit a level of it reads in (`compiler.py::_range`); ``None`` where its value set or `score` says it.
    unit: MeasurandUnit | None = None
    # Read off what a compaction moves (`COLD_PIPELINE_KEYS`): a read handing answers to a part that reads it rejoins
    # them (`MeasurementArchive.whole`), and no other pays.
    cold: bool = False
    # How it is weighed: its factor in the text of the part the elections read, `{w}` the weight (0 to 1); ``None``
    # where none weighs it (`at_origin`, `fault`, `gain`).
    factor: str | None = None
    # Its weight stands on the page at once; any other weighed name is added there.
    primary: bool = False

    def holds(self, name: str) -> bool:
        return name.endswith(self.name) if self.suffix else name == self.name


def at_origin(name: str) -> str:
    """The factor of a cost, read against its usual level at the origin."""
    return f"keep({name}, {{w}}, median({name}, rows=origin))"


def fault(name: str) -> str:
    """The factor of a name that is 1 where something went wrong."""
    return f"(1 - {{w}} * {name})"


def gain(name: str) -> str:
    """The factor of a name that is 1 where something went well."""
    return f"((1 - {{w}}) + {{w}} * {name})"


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

# The core cell's: every connector's cells bind these.
CELL_BINDINGS: Worded[str, CellBinding] = Worded(
    one_table(
        (
            _row(
                "ground_truth_rank",
                "cell",
                "Where the truth landed in the ranking; 1 is the top.",
                unit="rank",
                tells="rank",
            ),
            _row(
                "latency",
                "channel",
                "Seconds the cell took when measured; a replay keeps them.",
                unit="seconds",
                on_error=True,
                factor=at_origin("latency"),
                primary=True,
            ),
            _row(
                "unworked",
                "channel",
                "Seconds the cell sat blocked (suspend, rate-limit queue).",
                unit="seconds",
                on_error=True,
                factor=at_origin("unworked"),
            ),
            _row(
                "cost",
                "channel",
                "USD the cell cost.",
                unit="usd",
                on_error=True,
                factor=at_origin("cost"),
                primary=True,
            ),
            _row(
                "tokens",
                "channel",
                "Input plus output tokens the cell spent.",
                unit="tokens",
                on_error=True,
                factor=at_origin("tokens"),
                primary=True,
            ),
            _row(
                "target_prompt_chars",
                "pipeline",
                "Characters of the candidate's prompt template.",
                on_error=True,
                factor=at_origin("target_prompt_chars"),
                primary=True,
            ),
            _row(
                "errored",
                "row health",
                "1 where the cell errored, else 0.",
                value_set=_UNIT,
                on_error=True,
                factor=fault("errored"),
            ),
            _row(
                "degraded",
                "row health",
                "1 where a pipeline node did not finish cleanly, else 0.",
                value_set=_UNIT,
                on_error=True,
                factor=fault("degraded"),
            ),
            _row(
                "cached",
                "row health",
                "1 where the cell was replayed from the archive, else 0.",
                value_set=_UNIT,
                on_error=True,
                factor=gain("cached"),
                primary=True,
            ),
            _row("error", "cell", "The cell's error message, else None.", kind="text", on_error=True),
            _row("predicted", "cell", "The answer the cell's reply carried.", kind="text", tells="answer"),
            _row(
                "answer",
                "cell",
                "The answer, stripped; empty where the reply said nothing, unbound where a verifier grades such a cell.",
                kind="text",
            ),
            _row(
                "trace", "cell", "The cell's turns as a grader reads them, else its reasoning.", kind="text", cold=True
            ),
            _row("ground_truth", "cell", "The sample's label.", kind="text", tells="label", on_error=True),
            _row("n_candidates", "cell", "How wide the ranking the truth sat in was.", tells="rank"),
            _row("input_tokens", "cell", "Input tokens the cell's steps spent.", unit="tokens", on_error=True),
            _row("output_tokens", "cell", "Output tokens the cell's steps spent.", unit="tokens", on_error=True),
            _row(
                "node_rankings",
                "cell",
                "Each ranking node that ran on the cell, with the items it ranked; unbound where the cell carries no "
                "label.",
                kind="many",
                tells="label",
            ),
            _row(
                "cache_hit",
                "cell",
                "Each cache node, with 1 where it answered the cell, else 0.",
                value_set=_UNIT,
                kind="many",
            ),
            _row("cell_report", "pipeline", "The connector's report, bound key by key.", kind="many"),
            _row("diagnostics", "pipeline", "The backend's diagnostics of the cell.", kind="many"),
            _row("outcome_note", "pipeline", "The backend's note on the cell's outcome.", kind="text"),
            _row("question", "pipeline", "The question the pipeline was asked.", kind="text", on_error=True),
            _row("reasoning_trace", "pipeline", "The reasoning the reply carried.", kind="text", cold=True),
            _row("reply_slot", "pipeline", "The JSON slot the reply was asked in.", kind="text"),
            _row("result_ranking", "pipeline", "The ranking the pipeline returned.", kind="many"),
            _row("step_phases", "pipeline", "Each step's phases.", kind="many", cold=True),
            _row("step_timings", "pipeline", "Seconds each step took.", kind="many"),
            _row("step_tokens", "pipeline", "Tokens and price each step spent.", kind="many"),
            _row("terminal_node", "pipeline", "The node that answered.", kind="text"),
            _row("total_time", "pipeline", "Seconds the backend took over the cell.", cold=True),
            _row("turns", "pipeline", "The cell's agent turns.", kind="many", cold=True),
            _row("unread_sends", "pipeline", "The cell's sends that left and were never answered.", on_error=True),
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
