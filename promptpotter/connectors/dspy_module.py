"""``import dspy`` stays function-local: the table imports every built-in, and dspy is an extra."""

import asyncio
import contextlib
import contextvars
import functools
from collections.abc import Callable, Coroutine, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NoReturn

from promptpotter.connectors.protocol import Connector, cell_envelope_of
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload, PricedPair
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import DEFAULT_PIPELINE, LLMSpendBound
from promptpotter.domain.search_point import split_rendered_prompt
from promptpotter.domain.spend import StepUsage, TokenAccount
from promptpotter.infrastructure.llm import send_pacing
from promptpotter.infrastructure.llm.base import ProviderKey, hold_ceiling, send_bound
from promptpotter.infrastructure.llm.capabilities import sent_llm_bound
from promptpotter.infrastructure.llm.openai_compat import ReportedUsage
from promptpotter.infrastructure.llm.pricing import priced_pair
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.llm.send_failure import NOT_THE_PROMPT, FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import drawn_budget
from promptpotter.infrastructure.llm.spend_book import (
    Admission,
    Billed,
    CallLabel,
    HeldOut,
    ReportedSpend,
    admitted,
    answered,
)
from promptpotter.infrastructure.llm.wallet import account_stores, sending_key
from promptpotter.shared.errors import (
    CellHaltedError,
    CellUnscoreableError,
    ErrorCategory,
    SendRefusedError,
    cell_failure,
)
from promptpotter.shared.extras import Extra

PROGRAM_NODE = "program"

SCORE_KEY = "dspy_score"

# Decides nothing: the metric already graded the sample, and this shows a human the prediction.
RESULT_KEY = "final_ranking"


@dataclass(frozen=True)
class DspyProgram:
    student: Any
    """Never mutated: each candidate scores a ``deepcopy``."""

    metric: Callable[[Any, Any], Any]
    """``(example, prediction) -> float``, and it IS the evaluator: its number rides ``SCORE_KEY``."""

    examples: list[Any]
    """In the order its samples were numbered: a sample's ``id`` is its example's position."""


def dspy_wire_adapter(sample: Sample, pipeline_params: PipelineParams) -> dict[str, Any]:
    payload: dict[str, Any] = {"query": sample.query}
    if (cfg := pipeline_params.nodes.get(PROGRAM_NODE)) is not None:
        prompt, params = split_rendered_prompt(cfg.laid_keys())
        if prompt:
            payload["prompt"] = prompt
        if params:
            payload["params"] = params
    return payload


def _configured(student: Any, prompt: str | None, lm_kwargs: dict[str, Any], sends: _ProgramCalls) -> Any:
    import dspy

    # Never `save`/`load_state`: it zips fields back positionally, `strict=False`, silently.
    own = student.deepcopy()
    for predictor in own.predictors():
        if prompt:
            predictor.signature = predictor.signature.with_instructions(prompt)
        base = predictor.lm or dspy.settings.lm
        if base is None and lm_kwargs:
            base = dspy.LM(**lm_kwargs)
        if base is not None:
            predictor.lm = _metered(base, sends, lm_kwargs)
    return own


_LM_KEYS = frozenset({"model", "temperature", "max_tokens"})

_SEND = CallLabel(PROGRAM_NODE, "backend")
# One run of the caller's program, its resends included.
_CELL_ENVELOPE_S = 600.0


class _ProgramCalls:
    """The program calls from threads of its own; the spend book is the event loop's."""

    def __init__(self, sample_id: int, max_calls: int | None, priced_as: PricedPair) -> None:
        self.what = f"dspy example {sample_id}"
        self.calls_left = max_calls
        self.home = account_stores("a dspy send").root.home
        self.loop, self.scope = asyncio.get_running_loop(), contextvars.copy_context()
        self.budget = drawn_budget()
        self.program, self.used = priced_as, dict[PricedPair, TokenAccount]()
        # Raised again on every later call: the program may catch a failure or answer around it.
        self.ended: Exception | None = None
        # Its last send, where the arm's own prompt or params failed it; and whether any was answered.
        self.refused: FailedSendError | None = None
        self.replied = False

    def __deepcopy__(self, _memo: object) -> _ProgramCalls:
        # DSPy deep-copies an LM to vary a call; the copy's sends are still this cell's.
        return self

    def end(self, failure: Exception) -> Exception:
        self.ended = self.ended or failure
        return self.ended

    def keyed(self, pair: PricedPair) -> ProviderKey:
        """The key a send on *pair* goes out on, in the cell's scope as `_on_loop`'s steps are."""
        model, provider = pair
        try:
            # DSPy's LM is an OpenAI-compatible client: `anthropic` keys a harness's own sends.
            if provider is None or openai_compat_spec(provider) is None:
                msg = f"dspy connector: {model!r} names {provider!r}, no OpenAI-compatible provider."
                raise CellUnscoreableError(msg, spent=self.step_tokens())
            return self.scope.copy().run(sending_key, provider)
        except (CellUnscoreableError, SendRefusedError) as unsent:
            raise self.end(unsent) from None

    def step_tokens(self) -> dict[str, dict[str, object]]:
        """The program's own model under its node, another its metric asks under its own name."""
        return {
            PROGRAM_NODE if (model, provider) == self.program else f"{provider}/{model}": StepUsage(
                used, model=model, provider=provider
            ).wire()
            for (model, provider), used in self.used.items()
        }

    async def _count_call(self) -> None:
        # Once per call, never per resend: a resend is admitted at its own bound.
        if self.calls_left is None:
            return
        if self.calls_left <= 0:
            raise self.end(
                CellHaltedError(
                    f"{self.what} was stopped: its program made more LM calls than the `max_calls` "
                    f"nodes.{PROGRAM_NODE}.config declares, which is what its spend bound was sized on.",
                    spent=self.step_tokens(),
                )
            )
        self.calls_left -= 1

    async def _admit(
        self, hold: contextlib.ExitStack, lm: Any, args: tuple[Any, ...], kwargs: dict[str, Any]
    ) -> Admission:
        model, provider = lm.pair
        if self.ended is not None:
            raise self.ended
        sent = kwargs.get("messages") or (args[0] if args else kwargs.get("prompt"))
        max_tokens = kwargs.get("max_tokens", lm.kwargs.get("max_tokens"))
        try:
            bound = send_bound(
                await hold_ceiling(self.home, model, provider) if model and provider else None,
                sent=sent,
                max_tokens=max_tokens,
            )
            return hold.enter_context(admitted(_SEND, bound, model=model, provider=provider, paid_by=lm.paid_by))
        except (SendRefusedError, HeldOut) as unsent:
            raise self.end(unsent) from None

    async def _settle(
        self,
        hold: contextlib.ExitStack,
        pair: PricedPair,
        admission: Admission,
        totals: dict[str, dict[str, Any]],
        failure: Exception | None,
    ) -> None:
        """A failed send returns only to go again; otherwise it raises as its close decided."""
        bill = None
        if totals:
            usage = sum((ReportedUsage.model_validate(u).tokens for u in totals.values()), TokenAccount())
            if usage.total:
                self.used[pair] = self.used.get(pair, TokenAccount()) + usage
            bill = Billed(usage, None)
        with hold:
            if failure is None:
                admission.close(answered(bill))
                self.refused, self.replied = None, True
                return
            outcome = failed_send(failure)
            if bill is not None:
                outcome = outcome._replace(reported=ReportedSpend((bill,)))
            admission.close(outcome)
        cause = type(failure).__name__
        wait = self.budget.resend_wait(self.what, cause) if outcome.resendable else None
        if wait is not None:
            await send_pacing.held_wait(wait, self.what)
            return
        refused = FailedSendError(outcome)
        if outcome.failure in NOT_THE_PROMPT:
            said = f"{self.what}: {pair[1]}: {refused}"
            raise self.end(cell_failure(said, outcome.failure, spent=self.step_tokens())) from failure
        self.refused = refused
        raise refused from failure

    def program_raised(self, exc: Exception) -> NoReturn:
        """The arm's miss where a reply came and the program could not use it; any other raise, its own tool's
        among them, is a hole: no list names every fault of the world's."""
        from dspy import AdapterParseError

        said, spent = f"{self.what}: its program raised {type(exc).__name__}: {exc}", self.step_tokens()
        if self.ended is not None:
            raise self.ended
        if self.refused is not None:
            self.refused.spent = spent
            raise self.refused
        if isinstance(exc, AdapterParseError) or (self.replied and _of_a_value(exc, AdapterParseError)):
            raise cell_failure(said, ErrorCategory.REPLY_UNPARSED, spent=spent) from exc
        raise CellUnscoreableError(said, spent=spent) from exc

    def metric_raised(self, exc: Exception) -> NoReturn:
        """Never the arm's, a judge the metric asks included: the program had answered."""
        if self.ended is not None:
            raise self.ended
        said = f"{self.what}: its metric raised {type(exc).__name__}: {exc}"
        raise CellUnscoreableError(said, spent=self.step_tokens()) from exc

    async def _on_loop(self, step: Coroutine[Any, Any, Any], *, blocks: bool, kept: bool = False) -> Any:
        # In the cell's own scope: a thread the program opened (`dspy.Parallel`) carries none, and the step takes the
        # caller's. A copy, since one context runs in one thread at a time.
        taken = self.scope.copy().run(asyncio.run_coroutine_threadsafe, step, self.loop)
        if blocks:
            return taken.result()
        # *kept*: it runs to its end though the program stops waiting for it.
        waited = asyncio.wrap_future(taken)
        return await (asyncio.shield(waited) if kept else waited)

    async def send(
        self,
        lm: Any,
        call: Callable[[], Any],
        args: tuple[Any, ...],
        kwargs: dict[str, Any],
        *,
        blocks: bool,
        own: bool,
    ) -> Any:
        """On the program's thread; *blocks*: it waits there, so nothing in here suspends; *own*: the model answers in
        its own entry (`_door`)."""
        import dspy
        from dspy.utils.usage_tracker import track_usage

        await self._on_loop(self._count_call(), blocks=blocks)
        while True:
            hold, failure = contextlib.ExitStack(), None
            try:
                admission = await self._on_loop(self._admit(hold, lm, args, kwargs), blocks=blocks)
                # A model that asks another inside its own call is this one send.
                with dspy.context(**{_CELL: _FirstSend(self) if own else None}), track_usage() as used:
                    try:
                        reply = call() if blocks else await call()
                    except Exception as exc:  # noqa: BLE001 -- its settling raises it typed, or sends again
                        failure = exc
            except BaseException:
                # Cancelled, by the program too, with the send out: nothing reported what it cost.
                self.loop.call_soon_threadsafe(hold.close)
                raise
            closing = self._settle(hold, lm.pair, admission, used.get_total_tokens(), failure)
            await self._on_loop(closing, blocks=blocks, kept=True)
            if failure is None:
                return reply


# What Python raises on a value it cannot use: a parser's own errors are among them.
_VALUE_ERRORS = (ValueError, TypeError, LookupError, AttributeError, ArithmeticError, AssertionError, SyntaxError)


def _of_a_value(exc: BaseException, unparsed: type[Exception]) -> bool:
    """Every link of the raise: a tool's outage worded as a `ValueError` stays the outage."""
    seen: BaseException | None = exc
    while seen is not None and not isinstance(seen, unparsed):
        # `requests` raises its JSON and URL errors as both.
        if not isinstance(seen, _VALUE_ERRORS) or isinstance(seen, OSError):
            return False
        # As a traceback reads it: `json` raises its own `from None`.
        seen = seen.__cause__ or (None if seen.__suppress_context__ else seen.__context__)
    return True


# The `dspy.settings` key naming the cell a call is made in, ``None`` inside a send (a `_FirstSend` inside a model's
# own entry); a thread the program opened by hand carries no settings, and there the cell's own models name it
# (`_metered`).
_CELL = "promptpotter_cell"


class _FirstSend:
    """What names the cell inside a model's own entry: its first call of a model is the send that entry was admitted
    as, each later one a send of its own."""

    def __init__(self, sends: _ProgramCalls) -> None:
        self.sends, self.asked = sends, False


def _door(entries: type[Any], *, own: bool) -> tuple[Callable[..., Any], Callable[..., Any]]:
    """The two entries of *entries*, a call in a cell its send and any other (a host's own DSPy beside us) straight
    through. *own*: the class answers there itself, so what it asks inside is read by `_FirstSend`."""
    import dspy

    call, acall = entries.__call__, entries.acall

    def cell_of(lm: object) -> tuple[_ProgramCalls | None, contextlib.AbstractContextManager[object]]:
        held = dspy.settings.get(_CELL, getattr(lm, "cell_sends", None))
        if not isinstance(held, _FirstSend):
            return held, contextlib.nullcontext()
        if held.asked:
            return held.sends, contextlib.nullcontext()
        held.asked = True
        return None, dspy.context(**{_CELL: None})

    @functools.wraps(call)
    def sent(lm: object, *args: Any, **kwargs: Any) -> Any:
        sends, inside = cell_of(lm)
        if sends is None:
            with inside:
                return call(lm, *args, **kwargs)
        metered = _metered(lm, sends)
        try:
            # Driven by hand: a program's own loop may be running in this thread, and nothing here suspends.
            sends.send(metered, lambda: call(metered, *args, **kwargs), args, kwargs, blocks=True, own=own).send(None)
        except StopIteration as answered_by:
            return answered_by.value
        raise RuntimeError(f"{sends.what}: a blocking send suspended")

    @functools.wraps(acall)
    async def asent(lm: object, *args: Any, **kwargs: Any) -> Any:
        sends, inside = cell_of(lm)
        if sends is None:
            with inside:
                return await acall(lm, *args, **kwargs)
        metered = _metered(lm, sends)
        return await sends.send(metered, lambda: acall(metered, *args, **kwargs), args, kwargs, blocks=False, own=own)

    setattr(sent, _CELL, True)
    return sent, asent


def _lay_door() -> None:
    """On `BaseLM`, under every call whoever built the model and whatever adapter asks. Laid once a process."""
    import dspy

    if not hasattr(dspy.BaseLM.__call__, _CELL):
        dspy.BaseLM.__call__, dspy.BaseLM.acall = _door(dspy.BaseLM, own=False)


@functools.cache
def _with_door(lm_class: type[Any]) -> type[Any]:
    """*lm_class*, or where it answers in an entry of its own, which never need reach `BaseLM`'s, one with the door there."""
    import dspy

    if (lm_class.__call__, lm_class.acall) == (dspy.BaseLM.__call__, dspy.BaseLM.acall):
        return lm_class
    call, acall = _door(lm_class, own=True)
    return type(lm_class.__name__, (lm_class,), {"__call__": call, "acall": acall})


def _metered(lm: Any, sends: _ProgramCalls, laid: dict[str, Any] | None = None) -> Any:
    """*laid*: the program's own model under the candidate's params; without them, the model *lm* names."""
    import dspy

    if laid is None and hasattr(lm, "cell_sends"):
        return lm
    pair = sends.program if laid is not None else priced_pair(sends.home, lm.model, None, names_provider=True)
    key, changed = sends.keyed(pair), laid or {}
    if isinstance(lm, dspy.LM) and isinstance(lm.engine, str):
        # DSPy connects it, so it carries the wallet's key; a custom engine owns its connection.
        changed = {**changed, "api_key": key.secret.get_secret_value()}
    # `copy`, not `dspy.LM(...)`: reconstructing swaps the caller's LM subclass for a generic one.
    own = lm.copy(**changed)
    own.__class__ = _with_door(own.__class__)
    own.cell_sends, own.pair, own.paid_by = sends, pair, key.paid_by
    if laid is None:
        # The caller's own model: what it said is read off the model that was asked.
        own.history = lm.history
    # Off: a resend is admitted anew from the cell's budget, and a cached reply reports no usage.
    if hasattr(own, "num_retries"):
        own.num_retries = 0
    if hasattr(own, "cache"):
        own.cache = False
    return own


def _sent_spend_bound(
    node: str, cfg: NodeCall, pair: PricedPair, home: Path, _experiment: object
) -> LLMSpendBound | None:
    # `max_calls` is the program's opt-in ceiling: without it each call is admitted on its own.
    if node != PROGRAM_NODE or (calls := (cfg.model_extra or {}).get("max_calls")) is None:
        return None
    return sent_llm_bound(
        home, f"dspy connector: `nodes.{PROGRAM_NODE}.config`", pair, cfg.max_tokens, attempts=int(calls)
    )


def _called(act: Callable[..., Any], /, *args: Any, **kwargs: Any) -> Any:
    """The host's code, in a thread of its own; async, on a loop of its own there, which its threads may wait on."""
    said = act(*args, **kwargs)
    return asyncio.run(said) if asyncio.iscoroutine(said) else said


async def _in_process_run(
    workload: InProcessWorkload, sample: Sample, payload: dict[str, Any], pairs: Mapping[str, PricedPair]
) -> dict[str, Any]:
    program = workload.program
    if not isinstance(program, DspyProgram) or sample.id >= len(program.examples):
        raise CellUnscoreableError(
            f"dspy connector: sample {sample.id} is no row of the trainset this run opened with "
            "— PromptPotterOpt.acompile hands the student and its rows to run_campaign(…, program=…).",
            spent={},
        )
    example = program.examples[sample.id]

    import dspy

    params: dict[str, Any] = payload.get("params") or {}
    cfg = NodeCall.model_validate(params)
    calls = (cfg.model_extra or {}).get("max_calls")
    lm_kwargs = {k: v for k, v in params.items() if k in _LM_KEYS}
    _lay_door()
    sends = _ProgramCalls(sample.id, None if calls is None else int(calls), pairs[PROGRAM_NODE])
    student = _configured(program.student, payload.get("prompt"), lm_kwargs, sends)
    # Metered too, so a call naming no LM runs the model the cell is priced as.
    default = dspy.settings.lm
    act = student.acall if hasattr(type(student), "aforward") else student
    # It carries `dspy.settings` into the thread.
    in_thread = dspy.asyncify(_called)
    try:
        with dspy.context(lm=None if default is None else _metered(default, sends, lm_kwargs), **{_CELL: sends}):
            try:
                prediction = await in_thread(act, **example.inputs().toDict())
            except Exception as exc:  # noqa: BLE001 -- raised again as whose fault it is
                sends.program_raised(exc)
            try:
                # Metered: an LLM-judge metric's sends are the cell's.
                score = float(await in_thread(program.metric, example, prediction))
            except Exception as exc:  # noqa: BLE001 -- raised again as the metric's
                sends.metric_raised(exc)
    finally:
        # The student's worker thread outlives a cancelled cell: nothing it calls from here is sent.
        ended = sends.ended
        sends.end(CellHaltedError(f"{sends.what} is over; no further call is sent.", spent={}))
    if ended is not None:
        raise ended

    return {
        "data": {
            RESULT_KEY: [str(prediction)],
            SCORE_KEY: score,
            "terminal_node": PROGRAM_NODE,
            "step_tokens": sends.step_tokens(),
        }
    }


# The program node's own prompt fields, in the order it declares them.
_PROGRAM_FIELDS = ("persona", "task_intent", "problem_description", "instruction", "thinking_style", "answer_format")


def dataset_pipeline(
    *, model: str, temperature: float, extra: dict[str, Any], tune: tuple[str, ...], allowed: dict[str, list[str]]
) -> dict[str, Any]:
    node = {
        "type": "llm",
        "runtime": "in_process",
        "node_role": "ranker",
        "description": "The caller's dspy.Module, scored by the caller's metric.",
        "prompt_info": {"template_variables": [], "fields": list(_PROGRAM_FIELDS), "rewrite_field": "instruction"},
        "config": {"model": model, "temperature": temperature, **extra},
        "optimizer": {
            "param_keys": list(tune),
            "param_allowed_values": dict(allowed),
            "observation_name": PROGRAM_NODE,
            # `is_llm` makes a per-node `model` REQUIRED.
            "observation_mappings": [{"pipeline_key": RESULT_KEY, "is_llm": True}, {"pipeline_key": SCORE_KEY}],
        },
    }
    return {
        "connector": CONNECTOR.name,
        "available_models": sorted({model, *allowed.get("model", [])}),
        "nodes": {PROGRAM_NODE: node},
        "pipelines": {DEFAULT_PIPELINE: [PROGRAM_NODE]},
    }


CONNECTOR = Connector(
    name="dspy",
    execution="in_process",
    wire_adapter=dspy_wire_adapter,
    cell_envelope_s=cell_envelope_of(_CELL_ENVELOPE_S),
    sent_spend_bound=_sent_spend_bound,
    cells_priced=True,
    sent_keys=lambda _node: dict.fromkeys(_LM_KEYS),
    in_process_run=_in_process_run,
    extra=Extra.DSPY,
    holds_own_sends=True,
    # A DSPy model string is litellm's: the provider is its prefix.
    model_names_provider=True,
    # Overlapping two buys nothing and doubles peak memory in the host's own process.
    max_cells_in_flight=1,
    required_observation_keys=(RESULT_KEY, SCORE_KEY),
)
