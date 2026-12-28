"""``import dspy`` stays function-local: the table imports every built-in, and dspy is an extra."""

import asyncio
import contextlib
import contextvars
from collections.abc import Awaitable, Callable, Coroutine, Mapping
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
from promptpotter.infrastructure.llm.base import hold_ceiling, send_bound
from promptpotter.infrastructure.llm.capabilities import sent_llm_bound
from promptpotter.infrastructure.llm.openai_compat import ReportedUsage
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.llm.send_failure import NOT_THE_PROMPT, FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import drawn_budget
from promptpotter.infrastructure.llm.spend_book import (
    Admission,
    Billed,
    Booked,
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
    copy = student.deepcopy()
    for predictor in copy.predictors():
        if prompt:
            predictor.signature = predictor.signature.with_instructions(prompt)
        base = predictor.lm or dspy.settings.lm
        if base is None and lm_kwargs:
            base = dspy.LM(**lm_kwargs)
        if base is not None:
            predictor.lm = _metered(base, sends, lm_kwargs)
    return copy


_LM_KEYS = frozenset({"model", "temperature", "max_tokens"})

_SEND = CallLabel(PROGRAM_NODE, "backend")
# One run of the caller's program, its resends included.
_CELL_ENVELOPE_S = 600.0


class _ProgramCalls:
    """A forward-only student calls from a worker thread; the spend book is the event loop's."""

    def __init__(self, sample_id: int, max_calls: int | None, priced_as: PricedPair) -> None:
        self.what = f"dspy example {sample_id}"
        self.calls_left = max_calls
        self.model, self.provider = priced_as
        # The student's LM is an OpenAI-compatible client: `anthropic` keys a harness's own sends.
        if self.provider is None or openai_compat_spec(self.provider) is None:
            msg = f"dspy connector: {self.model!r} names {self.provider!r}, no OpenAI-compatible provider."
            raise CellUnscoreableError(msg, spent={})
        self.key = sending_key(self.provider)
        self.home = account_stores("a dspy send").root.home
        self.loop, self.scope = asyncio.get_running_loop(), contextvars.copy_context()
        self.budget = drawn_budget()
        self.used = TokenAccount()
        self.booked = Booked()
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

    def step_tokens(self) -> dict[str, dict[str, object]]:
        lost = self.booked.unread
        if not (self.used.total or lost.sends):
            return {}
        step = StepUsage(
            self.used,
            at_most_usd=None if not lost.sends or lost.bound is None else lost.bound.usd,
            model=self.model,
            provider=self.provider,
            unreported_attempts=len(lost.sends),
        )
        return {PROGRAM_NODE: step.wire()}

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
        self, lm: _Metered, args: tuple[Any, ...], kwargs: dict[str, Any]
    ) -> tuple[contextlib.ExitStack, Admission]:
        model, provider = self.model, self.provider
        if self.ended is not None:
            raise self.ended
        sent = kwargs.get("messages") or (args[0] if args else kwargs.get("prompt"))
        max_tokens = kwargs.get("max_tokens", lm.kwargs.get("max_tokens"))
        hold = contextlib.ExitStack()
        try:
            bound = send_bound(
                await hold_ceiling(self.home, model, provider) if model and provider else None,
                sent=sent,
                max_tokens=max_tokens,
            )
            admission = hold.enter_context(
                admitted(_SEND, bound, model=model, provider=provider, paid_by=self.key.paid_by)
            )
        except (SendRefusedError, HeldOut) as unsent:
            raise self.end(unsent) from None
        return hold, admission

    async def _settle(
        self,
        hold: contextlib.ExitStack,
        admission: Admission,
        totals: dict[str, dict[str, Any]],
        failure: Exception | None,
    ) -> None:
        """A failed send returns only to go again; otherwise it raises as its close decided."""
        bill = None
        if totals:
            usage = sum((ReportedUsage.model_validate(u).tokens for u in totals.values()), TokenAccount())
            self.used += usage
            bill = Billed(usage, None)
        with hold:
            if failure is None:
                admission.close(answered(bill))
                self.booked = self.booked.plus(admission.booked)
                self.refused, self.replied = None, True
                return
            outcome = failed_send(failure)
            if bill is not None:
                outcome = outcome._replace(reported=ReportedSpend((bill,)))
            admission.close(outcome)
            self.booked = self.booked.plus(admission.booked)
        cause = type(failure).__name__
        wait = self.budget.resend_wait(self.what, cause) if outcome.resendable else None
        if wait is not None:
            await send_pacing.held_wait(wait, self.what)
            return
        refused = FailedSendError(outcome)
        if outcome.failure in NOT_THE_PROMPT:
            said = f"{self.what}: {self.provider}: {refused}"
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

    def _on_loop(self, step: Coroutine[Any, Any, Any]) -> Any:
        # In the cell's own scope: a thread the program opened (`dspy.Parallel`) carries none, and the step takes the
        # caller's. A copy, since one context runs in one thread at a time.
        return self.scope.copy().run(asyncio.run_coroutine_threadsafe, step, self.loop).result()

    async def asend(
        self, lm: _Metered, call: Callable[[], Awaitable[Any]], args: tuple[Any, ...], kwargs: dict[str, Any]
    ) -> Any:
        from dspy.utils.usage_tracker import track_usage

        await self._count_call()
        while True:
            hold, admission = await self._admit(lm, args, kwargs)
            try:
                with track_usage() as used:
                    reply = await call()
            except Exception as failure:  # noqa: BLE001 -- it raises typed, or goes again
                await self._settle(hold, admission, used.get_total_tokens(), failure)
            except BaseException:
                # Cancelled with the send out: nothing reported what it cost.
                hold.close()
                raise
            else:
                await self._settle(hold, admission, used.get_total_tokens(), None)
                return reply

    def send(self, lm: _Metered, call: Callable[[], Any], args: tuple[Any, ...], kwargs: dict[str, Any]) -> Any:
        from dspy.utils.usage_tracker import track_usage

        with contextlib.suppress(RuntimeError):
            asyncio.get_running_loop()
            raise self.end(
                TypeError(
                    f"{self.what}: the student called its LM synchronously on the event loop, which blocks every other "
                    "task of the run — await `lm.acall(...)` in `aforward`."
                )
            )
        self._on_loop(self._count_call())
        while True:
            hold, admission = self._on_loop(self._admit(lm, args, kwargs))
            try:
                with track_usage() as used:
                    reply = call()
            except Exception as failure:  # noqa: BLE001 -- it raises typed, or goes again
                self._on_loop(self._settle(hold, admission, used.get_total_tokens(), failure))
            except BaseException:
                self.loop.call_soon_threadsafe(hold.close)
                raise
            else:
                self._on_loop(self._settle(hold, admission, used.get_total_tokens(), None))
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


class _Metered:
    cell_sends: _ProgramCalls
    model: str
    kwargs: dict[str, Any]

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        call = super().__call__  # type: ignore[misc]  # the LM class this is mixed ahead of
        return self.cell_sends.send(self, lambda: call(*args, **kwargs), args, kwargs)

    async def acall(self, *args: Any, **kwargs: Any) -> Any:
        acall = super().acall  # type: ignore[misc]
        return await self.cell_sends.asend(self, lambda: acall(*args, **kwargs), args, kwargs)


_METERED: dict[type[Any], type[Any]] = {}


def _metered(lm: Any, sends: _ProgramCalls, changed: dict[str, Any]) -> Any:
    import dspy

    if isinstance(lm, dspy.LM) and isinstance(lm.engine, str):
        # DSPy connects it, so it carries the wallet's key; a custom engine owns its connection.
        changed = {**changed, "api_key": sends.key.secret.get_secret_value()}
    # `copy`, not `dspy.LM(...)`: reconstructing swaps the caller's LM subclass for a generic one.
    own = lm.copy(**changed)
    lm_class = type(own)
    if lm_class not in _METERED:
        _METERED[lm_class] = type(lm_class.__name__, (_Metered, lm_class), {})
    own.__class__ = _METERED[lm_class]
    own.cell_sends = sends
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


async def _acall(student: Any, example: Any) -> Any:
    import dspy

    inputs = example.inputs().toDict()
    if hasattr(type(student), "aforward"):
        return await student.acall(**inputs)
    # Never `asyncio.to_thread`: `dspy.settings` is thread-local, so it would run a default LM.
    return await dspy.asyncify(student)(**inputs)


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
    sends = _ProgramCalls(sample.id, None if calls is None else int(calls), pairs[PROGRAM_NODE])
    student = _configured(program.student, payload.get("prompt"), lm_kwargs, sends)
    # Metered too, so a call naming no LM runs the model the cell is priced as.
    default = dspy.settings.lm
    try:
        with dspy.context(lm=None if default is None else _metered(default, sends, lm_kwargs)):
            try:
                prediction = await _acall(student, example)
            except Exception as exc:  # noqa: BLE001 -- raised again as whose fault it is
                sends.program_raised(exc)
            try:
                # Off the loop, and metered: an LLM-judge metric's sends are the cell's.
                score = float(await dspy.asyncify(program.metric)(example, prediction))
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
    in_process_run=_in_process_run,
    extra=Extra.DSPY,
    holds_own_sends=True,
    # A DSPy model string is litellm's: the provider is its prefix.
    model_names_provider=True,
    # Overlapping two buys nothing and doubles peak memory in the host's own process.
    max_cells_in_flight=1,
    required_observation_keys=(RESULT_KEY, SCORE_KEY),
)
