"""The two viewers a run's trace is written to, each importing its client only once `TRACE_VIEWERS` names it. A
viewer's `target` is which project of which server it is: another one is sent the whole run again. Its `send` raises
unless the viewer took the trace whole, and one sent again replaces what it took before."""

import base64
import json
import os
from collections.abc import Iterable, Iterator
from typing import TYPE_CHECKING, Any, ClassVar

from promptpotter.config.settings import APP_VERSION, settings
from promptpotter.domain.spend import TokenAccount
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.projections.run_trace import Span, Trace
from promptpotter.shared.errors import UnavailableError, UnprocessableError
from promptpotter.shared.extras import Extra, require_extra
from promptpotter.shared.hashing import stable_hash

if TYPE_CHECKING:
    from mlflow.entities import Span as MlflowSpan

# Under what a viewer's server takes in one request, a proxy before it included.
_REQUEST_BYTES = 2_000_000
_SCORES_PER_REQUEST = 100
_TIMEOUT_S = 30


def _text(value: object) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)


def _ns(at: float) -> int:
    return int(at * 1_000_000) * 1_000


def _base64(hexed: str) -> str:
    return base64.b64encode(bytes.fromhex(hexed)).decode()


def _counts(tokens: TokenAccount, names: dict[str, str]) -> dict[str, int]:
    """The counts reported, each under the viewer's own name; one not reported is left out."""
    held = {field: getattr(tokens, field) for field in names}
    return {names[field]: count for field, count in held.items() if count is not None}


def _said(span: Span) -> dict[str, object]:
    """What no field of a viewer holds. A replay's counts stand here alone, out of every total; so does an unpriced
    call's model, which a viewer would price the call by. A step over unpriced calls counts them: a viewer sums the rest."""
    said = {"kind": span.kind, **span.said}
    calls = [under.call for under, _ in span.walk() if under is not span and under.call is not None]
    if unpriced := sum(call.usd is None and not call.replayed for call in calls):
        said["calls_of_unknown_cost"] = unpriced
    if (call := span.call) is not None:
        said["provider"] = call.provider
        if call.usd is None:
            said["model"] = call.model
        if call.replayed:
            said["replayed_tokens"] = filed_dump(call.tokens)
    return said


class Langfuse:
    name: ClassVar[str] = "langfuse"
    needs: ClassVar = ("LANGFUSE_HOST", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")

    def __init__(self, host: str, public: str, secret: str) -> None:
        from langfuse.api.client import LangfuseAPI

        self.target = stable_hash([host, public])
        self._api = LangfuseAPI(
            base_url=host.rstrip("/"),
            username=public,
            password=secret,
            x_langfuse_sdk_name="promptpotter",
            x_langfuse_sdk_version=APP_VERSION,
            x_langfuse_public_key=public,
            headers={"x-langfuse-ingestion-version": "4"},
            timeout=_TIMEOUT_S,
        )

    @classmethod
    def opened(cls) -> Langfuse:
        _check_ready(cls)
        keys = settings.LANGFUSE_PUBLIC_KEY, settings.LANGFUSE_SECRET_KEY
        return cls(settings.LANGFUSE_HOST, *(key.get_secret_value() for key in keys))

    def send(self, trace: Trace) -> None:
        from langfuse.api.opentelemetry.types import (
            OtelAttribute,
            OtelAttributeValue,
            OtelResource,
            OtelResourceSpan,
            OtelScope,
            OtelScopeSpan,
            OtelSpan,
        )
        from langfuse.api.scores.types import CreateScoreRequest

        def exported(batch: list[Any]) -> None:
            scope = OtelScopeSpan(scope=OtelScope(name="promptpotter", version=APP_VERSION), spans=batch)
            self._api.opentelemetry.export_traces(
                resource_spans=[OtelResourceSpan(resource=OtelResource(attributes=[]), scope_spans=[scope])],
                request_options={"max_retries": 1},
            )

        batch: list[Any] = []
        size = 0
        for span, parent in trace.root.walk():
            attributes = self._attributes(trace, span)
            weight = sum(len(str(value)) for value in attributes.values())
            if batch and size + weight > _REQUEST_BYTES:
                exported(batch)
                batch, size = [], 0
            size += weight
            batch.append(
                OtelSpan(
                    trace_id=trace.id,
                    span_id=trace.span_id(span),
                    parent_span_id=None if parent is None else trace.span_id(parent),
                    name=span.name,
                    kind=1,
                    start_time_unix_nano=str(_ns(span.start)),
                    end_time_unix_nano=str(_ns(span.end)),
                    attributes=[
                        OtelAttribute(key=k, value=OtelAttributeValue(string_value=v)) for k, v in attributes.items()
                    ],
                    status={},
                )
            )
        exported(batch)
        scores = [
            CreateScoreRequest(
                id=stable_hash([trace.id, span.key, name], length=32),
                trace_id=trace.id,
                observation_id=trace.span_id(span),
                name=name,
                value=value,
                data_type="NUMERIC",
            )
            for span, _ in trace.root.walk()
            for name, value in span.scores.items()
        ]
        for at in range(0, len(scores), _SCORES_PER_REQUEST):
            asked = scores[at : at + _SCORES_PER_REQUEST]
            taken = self._api.scores.create(request=asked, request_options={"max_retries": 1})
            # A 207 answers no error and names what it refused.
            if rejected := getattr(taken, "rejected", 0):
                raise UnavailableError(f"Langfuse refused {rejected} of {len(asked)} scores")

    @staticmethod
    def _attributes(trace: Trace, span: Span) -> dict[str, str]:
        at = "langfuse.observation"
        held = {
            "langfuse.trace.name": trace.root.name,
            "session.id": trace.session,
            f"{at}.type": "generation" if span.call is not None else "span",
            f"{at}.metadata": _text(_said(span)),
        }
        if span.asked is not None:
            held[f"{at}.input"] = _text(span.asked)
        if span.answered is not None:
            held[f"{at}.output"] = _text(span.answered)
        if span.error is not None:
            held |= {f"{at}.level": "ERROR", f"{at}.status_message": span.error}
        if (call := span.call) is None:
            return held
        if call.replayed:
            return held | {f"{at}.cost_details": _text({"total": 0.0})}
        # Its `input` counts no cached token twice: Langfuse sums every key it is handed.
        cached = (call.tokens.cache_read or 0) + (call.tokens.cache_write or 0)
        used = _counts(
            call.tokens, {"cache_read": "cache_read_input_tokens", "cache_write": "cache_creation_input_tokens"}
        )
        used |= {"input": call.tokens.input - cached, "output": call.tokens.output, "total": call.tokens.total}
        held[f"{at}.usage_details"] = _text(used)
        if call.usd is not None:
            held[f"{at}.cost_details"] = _text({"total": call.usd})
            if call.model is not None:
                held[f"{at}.model.name"] = call.model
        return held


class Mlflow:
    name: ClassVar[str] = "mlflow"
    needs: ClassVar = ("MLFLOW_TRACKING_URI",)
    _TYPES: ClassVar = {"call": "CHAT_MODEL", "run": "AGENT", "cell": "EVALUATOR"}

    def __init__(self, uri: str) -> None:
        # MLflow reports its own use to its makers unless told not to; its retries outlast a run's end by minutes.
        # The hint is a line it prints at a coding agent, into the run's own terminal.
        for name, value in (
            ("MLFLOW_DISABLE_AGENT_HINT", "1"),
            ("MLFLOW_DISABLE_TELEMETRY", "true"),
            ("MLFLOW_HTTP_REQUEST_MAX_RETRIES", "1"),
            ("MLFLOW_HTTP_REQUEST_TIMEOUT", str(_TIMEOUT_S)),
        ):
            os.environ.setdefault(name, value)
        from mlflow.tracing.client import TracingClient
        from mlflow.tracking import MlflowClient

        self.target = stable_hash([uri])
        self._client = TracingClient(uri)
        self._experiments = MlflowClient(tracking_uri=uri)

    @classmethod
    def opened(cls) -> Mlflow:
        _check_ready(cls)
        return cls(settings.MLFLOW_TRACKING_URI.get_secret_value())

    def send(self, trace: Trace) -> None:
        from mlflow.entities import AssessmentSource, Feedback, TraceData, TraceInfo, TraceLocation, TraceState

        held = self._experiments.get_experiment_by_name("promptpotter")
        experiment = self._experiments.create_experiment("promptpotter") if held is None else held.experiment_id
        trace_id, root = f"tr-{trace.id}", trace.root
        scorer = AssessmentSource(source_type="CODE", source_id="promptpotter")
        grades = [
            Feedback(name=name, value=value, source=scorer, trace_id=trace_id, span_id=trace.span_id(span))
            for span, _ in root.walk()
            for name, value in span.scores.items()
        ]
        calls = [span.call for span, _ in root.walk() if span.call is not None and not span.call.replayed]
        said = {"mlflow.trace.session": trace.session}
        if calls:
            said["mlflow.trace.tokenUsage"] = _text(self._usage(call.tokens for call in calls))
        priced = [call.usd for call in calls if call.usd is not None]
        # A sum with an unpriced call in it is unknown, never the sum of the rest.
        if calls and len(priced) == len(calls):
            said["mlflow.trace.cost"] = _text({"total_cost": sum(priced)})
        info = TraceInfo(
            trace_id=trace_id,
            trace_location=TraceLocation.from_experiment_id(experiment),
            request_time=int(root.start * 1000),
            execution_duration=int((root.end - root.start) * 1000),
            state=TraceState.OK if root.error is None else TraceState.ERROR,
            trace_metadata=said,
            tags={"mlflow.traceName": f"{trace.session} {root.name}"},
            assessments=grades,
        )
        # The store refuses an id it holds, one a crash left before the cursor moved among them.
        self._client.delete_traces(experiment, trace_ids=[trace_id])
        self._client._upload_trace_data(
            self._client.start_trace(info), TraceData(spans=list(self._spans(trace_id, trace)))
        )

    @staticmethod
    def _usage(accounts: Iterable[TokenAccount]) -> dict[str, int]:
        total = sum(accounts, TokenAccount())
        names = {"input": "input_tokens", "output": "output_tokens"}
        names |= {"cache_read": "cache_read_input_tokens", "cache_write": "cache_creation_input_tokens"}
        return _counts(total, names) | {"total_tokens": total.total}

    def _spans(self, trace_id: str, trace: Trace) -> Iterator[MlflowSpan]:
        from mlflow.entities import Span as MlflowSpan

        for span, parent in trace.root.walk():
            held: dict[str, object] = {
                "mlflow.traceRequestId": trace_id,
                "mlflow.spanType": self._TYPES.get(span.kind, "CHAIN"),
                "mlflow.spanInputs": span.asked,
                "mlflow.spanOutputs": span.answered,
                **_said(span),
            }
            if (call := span.call) is not None and not call.replayed:
                held["mlflow.chat.tokenUsage"] = self._usage([call.tokens])
                if call.usd is not None:
                    held["mlflow.llm.cost"] = {"total_cost": call.usd}
                    held |= {"mlflow.llm.model": call.model, "mlflow.llm.provider": call.provider}
            code = "STATUS_CODE_OK" if span.error is None else "STATUS_CODE_ERROR"
            yield MlflowSpan.from_dict(
                {
                    "trace_id": _base64(trace.id),
                    "span_id": _base64(trace.span_id(span)),
                    "parent_span_id": None if parent is None else _base64(trace.span_id(parent)),
                    "name": span.name,
                    "start_time_unix_nano": _ns(span.start),
                    "end_time_unix_nano": _ns(span.end),
                    "status": {"code": code, "message": span.error or ""},
                    "attributes": {k: json.dumps(v, default=str) for k, v in held.items() if v is not None},
                    "events": [],
                }
            )


Viewer = Langfuse | Mlflow


def _check_ready(viewer: type[Viewer]) -> None:
    """Refuses a viewer lacking a setting or its package, importing no client."""
    if unset := [name for name in viewer.needs if not getattr(settings, name)]:
        raise UnprocessableError(f"TRACE_VIEWERS names {viewer.name}, and {', '.join(unset)} is not set")
    require_extra(Extra.OBSERVABILITY)
