"""One ``db-llm-bench`` question per cell, run in a container and graded by its harness.

The image (a pinned upstream commit, ``resources/dbllmbench.Dockerfile``) carries the dataset's
assets, so its tag is measurement identity; ``_check_image`` refuses a mismatched build. A cell is
admitted here on the wallet's paying key and billed off the harness's reported tokens (``_spent``);
one execution is read at every retry budget (``retry_levels``), never summed across them. A harness without a full verdict set is judged by
the provider status it exits on (``_failure``), else a hole; the database rides ``DBLLMBENCH_DB_*``.
"""

import contextlib
import json
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from uuid import uuid4

import yaml
from pydantic import BaseModel, ConfigDict, SecretStr

from promptpotter.config.settings import EnvBlock
from promptpotter.connectors.protocol import Connector, cell_envelope_of, container_send
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload, PricedPair
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import LLMSpendBound, sent_effort
from promptpotter.domain.scoring import TurnRecord
from promptpotter.domain.search_point import split_rendered_prompt
from promptpotter.domain.spend import StepUsage, TokenAccount
from promptpotter.infrastructure.docker_host import (
    cell_jobs_dir,
    docker,
    docker_daemon_fault,
    machine_step,
    producer_scratch,
    run_cell_container,
)
from promptpotter.infrastructure.llm.capabilities import sent_llm_bound
from promptpotter.infrastructure.llm.openai_compat import gateway_body
from promptpotter.infrastructure.llm.registry import COMPAT_PROVIDERS, GATEWAYS, openai_compat_spec
from promptpotter.infrastructure.llm.send_failure import NOT_THE_PROMPT, FailedSendError
from promptpotter.infrastructure.llm.spend_book import CallLabel, replied
from promptpotter.infrastructure.llm.wallet import sending_key
from promptpotter.infrastructure.store.io import rmtree_robust
from promptpotter.shared.errors import (
    CellInfrastructureError,
    CellThrottledError,
    CellUnscoreableError,
    ErrorCategory,
    cell_failure,
)

# What the harness reported the cell spent, by step; ``None`` where it reported nothing.
type _CellBill = dict[str, dict[str, object]] | None

WRITER_NODE = "query_writer"
_CELL_SEND = CallLabel(WRITER_NODE, "backend")


def retry_levels(cfg: NodeCall) -> tuple[int, ...]:
    return tuple(sorted({0, *(int(level) for level in _backend(cfg)["retry_levels"])}))


# Upstream's hardcoded count (`src/runner/src/lib.rs::REPETITIONS`).
REPETITIONS = 3


def repetitions(cfg: NodeCall) -> int:
    # Fewer needs an image built with `resources/dbllmbench-repetitions.patch`: upstream runs three.
    return int(_backend(cfg)["repetitions"])


def _backend(cfg: NodeCall) -> dict[str, Any]:
    return cfg.model_extra or {}


# Every value its dataset's file names (§0.5: a default is the dataset's, never this code's).
_DECLARED_KEYS = frozenset({"runner_image", "template", "schema", "db", "examples", "retry_levels", "repetitions"})


ANSWER_KEY = "generated_query"
RETRIES_KEY = "retries_used"
VISIBLE_ERROR_KEY = "visible_error_r0"
SILENT_WRONG_KEY = "silent_wrong_r0"


def accuracy_key(level: int) -> str:
    return f"accuracy_r{level}"


_DATA_ROOT = "/opt/db-llm-bench/data"
_WORK = "/work"
_KEY_ENV = "DBLLMBENCH_API_KEY"
_ANTHROPIC = "anthropic"

_CELL_ENVELOPE_S = 3600.0
_NOTE_CAP = 300
_TURN_CAP = 1200

# A tag is only a name: a rebuild under an old one would replay every cell banked on the old build.
_COMMIT_LABEL = "org.promptpotter.db-llm-bench.commit"


class DbllmbenchEnv(EnvBlock, env_prefix="DBLLMBENCH_"):
    # The database the runner reaches, whose probe refuses an empty URL.
    DB_URL: str = ""
    DB_USERNAME: str = ""
    DB_PASSWORD: SecretStr = SecretStr("")
    DB_TLS: bool = False


env_block = DbllmbenchEnv()


class DbllmbenchPanel(BaseModel):
    """Lax on purpose: a key beyond the questions rides into the pin as the panel spelled it."""

    model_config = ConfigDict(extra="allow", frozen=True)

    questions: list[dict[str, Any]]


async def _extract_experiment(_stores: object, panel: DbllmbenchPanel) -> list[dict[str, Any]]:
    return [
        {
            "query": q["question"],
            "ground_truth": None,
            # Pinned: a corrected expected value must not replay old verdicts.
            "source_pin": {
                "expected": q.get("expected"),
                "expected_by_db": q.get("expected_by_db"),
                "ordered": bool(q.get("ordered")),
                "unanswerable": bool(q.get("unanswerable")),
            },
        }
        for q in panel.questions
    ]


def _upstream_question(workload: InProcessWorkload, sample: Sample) -> dict[str, Any]:
    questions = workload.experiment.questions
    if sample.id >= len(questions) or questions[sample.id].get("question") != sample.query:
        raise CellUnscoreableError(
            f"dbllmbench question {sample.query[:80]!r} is not row {sample.id} of the panel this run opened with."
        )
    return dict(questions[sample.id])


def dbllmbench_wire_adapter(sample: Sample, pipeline_params: PipelineParams) -> dict[str, Any]:
    payload: dict[str, Any] = {"query": sample.query}
    if (cfg := pipeline_params.nodes.get(WRITER_NODE)) is not None:
        prompt, config = split_rendered_prompt(cfg.laid_keys())
        if prompt:
            payload["prompt"] = prompt
        payload["config"] = config
    return payload


def _sent_spend_bound(
    node: str, cfg: NodeCall, pair: PricedPair, home: Path, _experiment: object
) -> LLMSpendBound | None:
    if node != WRITER_NODE:
        return None
    where = f"dbllmbench connector: `nodes.{WRITER_NODE}.config`"
    if absent := sorted(_DECLARED_KEYS - _backend(cfg).keys()) + [
        key for key in ("model", "provider") if getattr(cfg, key) is None
    ]:
        raise ValueError(f"{where} declares no {absent}: its dataset's file names each value.")
    return sent_llm_bound(
        home,
        where,
        pair,
        cfg.max_tokens,
        attempts=repetitions(cfg) * (max(retry_levels(cfg)) + 1),
        hosts=tuple(cfg.route_order) if cfg.route_order else None,
    )


def _model_entry(cfg: NodeCall, key: SecretStr) -> tuple[dict[str, Any], dict[str, str]]:
    # The key rides the container's environment, never the config file: that is scratch on disk.
    model, provider, reply = cfg.model, cfg.provider, cfg.max_tokens
    assert model and provider and reply, "`_sent_spend_bound` refuses a call naming none"
    effort = sent_effort(cfg.reasoning_effort)
    spec = openai_compat_spec(provider)
    body = gateway_body(
        spec, provider, route_order=cfg.route_order, reasoning_effort=effort, max_price=None, allow_fallbacks=False
    )
    if provider == _ANTHROPIC:
        claude: dict[str, Any] = {"model": model, "max_tokens": reply}
        if effort is not None:
            claude["effort"] = effort
        return {"claude": claude}, {"ANTHROPIC_API_KEY": key.get_secret_value()}
    if spec is None:
        raise RuntimeError(
            f"dbllmbench connector: provider {provider!r} is neither {_ANTHROPIC!r} nor an "
            "OpenAI-compatible gateway this install knows."
        )
    extra: dict[str, Any] = {}
    if cfg.temperature is not None:
        extra["temperature"] = cfg.temperature
    if body is not None:
        extra |= body
    elif effort is not None:
        extra["reasoning_effort"] = effort
    entry: dict[str, Any] = {"model": model, "base_url": spec.base_url, "api_key_env": _KEY_ENV, "max_tokens": reply}
    if extra:
        entry["extra_body"] = extra
    return {"openai-compatible": entry}, {_KEY_ENV: key.get_secret_value()}


def _asset(cfg: NodeCall, key: str) -> str:
    path = _backend(cfg).get(key)
    if not isinstance(path, str) or not path:
        raise RuntimeError(f"dbllmbench connector: nodes.{WRITER_NODE}.config names no `{key}`.")
    return f"{_DATA_ROOT}/{path}"


def harness_config(cfg: NodeCall, prompt: str, key: SecretStr) -> tuple[dict[str, Any], dict[str, str]]:
    backend = _backend(cfg)
    db = str(backend["db"])
    entry: dict[str, Any] = {
        "prompts": f"{_WORK}/template.txt",
        "url": env_block.DB_URL,
        "schema": _asset(cfg, "schema"),
    }
    if database := backend.get("database"):
        entry["database"] = database
    # The database's account is the operator's (`DBLLMBENCH_DB_*`): none set sends none.
    if env_block.DB_USERNAME:
        auth: dict[str, Any] = {"username": env_block.DB_USERNAME, "password": env_block.DB_PASSWORD.get_secret_value()}
        if db == "typedb":
            auth["tls"] = env_block.DB_TLS
        entry["auth"] = auth
    n_examples = int(backend["examples"])
    if n_examples:
        entry["examples"] = _asset(cfg, "examples_dir")
    if prompt:
        entry["skills"] = f"{_WORK}/skills"
    model, env = _model_entry(cfg, key)
    return {
        "dbs": [{db: entry}],
        "models": [model],
        "questionsPath": f"{_WORK}/questions.json",
        "exampleCounts": [n_examples],
        "maxRetryCounts": list(retry_levels(cfg)),
        # Absent at the protocol's count, so a reported cell's config is upstream's own keys.
        **({"repetitions": runs} if (runs := repetitions(cfg)) != REPETITIONS else {}),
        # The skill folder holds the CANDIDATE: a skill-off run is another arm, at twice the bill.
        "skillsBaseline": False,
    }, env


def _spent(records: list[dict[str, Any]]) -> TokenAccount | None:
    """What the harness reported sending; ``None`` where a record reports nothing (unknown, never 0)."""
    tokens: list[dict[str, Any]] = [t for r in records if (t := r.get("tokens"))]
    if not tokens or len(tokens) < len(records):
        return None
    return TokenAccount(
        input=sum(int(t.get("input") or 0) for t in tokens),
        output=sum(int(t.get("output") or 0) for t in tokens),
        # Only the search image reports `cached`; upstream's build counts input and output alone.
        cache_read=(sum(int(t["cached"] or 0) for t in tokens) if all("cached" in t for t in tokens) else None),
    )


def _stalled(record: Mapping[str, Any]) -> str | None:
    for attempt in record.get("attempts") or []:
        tokens = attempt.get("tokens") or {}
        if (
            attempt.get("error")
            and attempt.get("query") is None
            and attempt.get("response") is None
            and not tokens.get("input")
            and not tokens.get("output")
        ):
            return str(attempt["error"])
    return None


def _first_error(record: Mapping[str, Any]) -> str | None:
    attempts = record.get("attempts") or [{}]
    error = attempts[0].get("error")
    return None if error is None else str(error)


def project_records(records: list[dict[str, Any]], levels: tuple[int, ...], runs: int) -> dict[str, float]:
    by_level: dict[int, list[dict[str, Any]]] = {level: [] for level in levels}
    for record in records:
        if (level := record.get("maxRetries")) in by_level:
            by_level[level].append(record)
    short = {level: len(rows) for level, rows in by_level.items() if len(rows) != runs}
    if short:
        raise ValueError(f"{runs} repetitions expected at each of retry levels {levels}; found {short}")
    out: dict[str, float] = {}
    for level, rows in by_level.items():
        if any(not isinstance(r.get("accurate"), bool) for r in rows):
            raise ValueError(f"a record at retry level {level} carries no verdict")
        out[accuracy_key(level)] = sum(1 for r in rows if r["accurate"]) / runs
    first, top = by_level[levels[0]], by_level[levels[-1]]
    missed = [r for r in first if not r["accurate"]]
    visible = sum(1 for r in missed if _first_error(r) is not None)
    out[VISIBLE_ERROR_KEY] = visible / runs
    out[SILENT_WRONG_KEY] = (len(missed) - visible) / runs
    out[RETRIES_KEY] = sum(int(r.get("retriesUsed") or 0) for r in top) / runs
    return out


def _at(records: list[dict[str, Any]], level: int) -> list[dict[str, Any]]:
    return [r for r in records if r.get("maxRetries") == level]


def _shown(attempt: Mapping[str, Any]) -> str:
    return str(attempt.get("query") or attempt.get("response") or "")[:_TURN_CAP]


def _turns(query: str, record: Mapping[str, Any]) -> list[TurnRecord]:
    turns: list[TurnRecord] = [{"index": 0, "source": "user", "message": query}]
    for n, attempt in enumerate(record.get("attempts") or [], start=1):
        turn: TurnRecord = {"index": n, "source": "agent", "message": _shown(attempt)}
        if error := attempt.get("error"):
            turn["observation"] = str(error)[:_TURN_CAP]
        turns.append(turn)
    return turns


def _digest(top: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for record in top:
        verdict = "accurate" if record.get("accurate") else "NOT accurate"
        lines.append(f"run {record.get('repetition')}: {verdict}")
        for attempt in record.get("attempts") or []:
            lines.append(_shown(attempt))
            if error := attempt.get("error"):
                lines.append(f"-> {str(error)[:_NOTE_CAP]}")
    return "\n".join(lines)


def _outcome_note(first: list[dict[str, Any]]) -> str | None:
    for record in first:
        if record.get("accurate"):
            continue
        if (error := _first_error(record)) is not None:
            return error.strip()[:_NOTE_CAP]
        return "the query ran and returned a result that is not the expected one"
    return None


async def _preflight(_backend_url: str) -> str | None:
    if not env_block.DB_URL:
        return "DBLLMBENCH_DB_URL is unset: name the database the runner reaches in .env."
    return await docker_daemon_fault()


async def _check_image(image: str) -> None:
    # At every cell, not in `Connector.preflight`: that is handed no node config.
    code, out = await docker("image", "inspect", "--format", f'{{{{index .Config.Labels "{_COMMIT_LABEL}"}}}}', image)
    built = "Build it from promptpotter/connectors/resources/dbllmbench.Dockerfile, whose header has the command."
    if code != 0:
        raise CellInfrastructureError(f"dbllmbench: the runner image {image!r} is not on this Docker host. {built}")
    named = image.rpartition(":")[2].partition("-")[0]
    if not named or not out.startswith(named):
        raise CellInfrastructureError(
            f"dbllmbench: the runner image {image!r} was built from upstream commit "
            f"{out or 'unknown'!r}, not the one its tag names. {built}"
        )


# The line the harness exits on (`src/cli/src/main.rs`), whose provider error is typed and carries the reply's status
# (`src/core/src/model.rs::ProviderError`); a database's fault is an `infrastructure error` there.
_ABORT = re.compile(
    r"^Error: aborted on DB \S+: question \d+ repetition \d+: "
    r"(?P<kind>transient|fatal) provider error: (?:HTTP (?P<status>\d{3}): )?(?P<said>.*)",
    re.MULTILINE | re.DOTALL,
)


def _failure(said: str, log: str, spent: _CellBill) -> CellUnscoreableError | FailedSendError:
    message, abort = f"{said} ended without a verdict: {log[-600:]}", _ABORT.search(log)
    if abort is None or abort["status"] is None:
        # `transient` with no status: no reply, or a gateway's error inside a 200.
        busy = abort is not None and abort["kind"] == "transient"
        category = ErrorCategory.PROVIDER_THROTTLED if busy else ErrorCategory.CONNECTION
        return cell_failure(message, category, spent=spent)
    outcome = replied(int(abort["status"]), headers=None, said=abort["said"])
    if outcome.failure in NOT_THE_PROMPT:
        return cell_failure(message, outcome.failure, spent=spent)
    refused = FailedSendError(outcome)
    refused.spent = spent
    return refused


def _judged(
    query: str, code: int, log: str, records: list[dict[str, Any]], cfg: NodeCall, spent: _CellBill
) -> dict[str, float]:
    """The cell's observations; every raise carries *spent*, the bill of what ran before it."""
    said, levels = f"dbllmbench question {query[:80]!r}", retry_levels(cfg)
    if code != 0:
        raise _failure(said, log, spent)
    if stall := next((s for r in _at(records, levels[-1]) if (s := _stalled(r)) is not None), None):
        raise CellThrottledError(f"{said}: {stall}", spent=spent)
    try:
        return project_records(records, levels, repetitions(cfg))
    except ValueError as exc:
        raise CellUnscoreableError(f"{said}: {exc}.", spent=spent) from exc


async def _in_process_run(
    workload: InProcessWorkload, sample: Sample, payload: dict[str, Any], _pairs: object
) -> dict[str, Any]:
    query = sample.query
    question = _upstream_question(workload, sample)
    cfg = NodeCall.model_validate(payload.get("config") or {})
    model, provider = cfg.model, cfg.provider
    assert provider, "`_sent_spend_bound` refuses a call naming none"
    prompt = str(payload.get("prompt") or "")
    image = _backend(cfg)["runner_image"]
    # The container sends on the wallet's key, the coupon's refusal included, before any machine.
    paying = sending_key(provider)
    config, env = harness_config(cfg, prompt, paying.secret)
    db = next(iter(config["dbs"][0]))
    template = _asset(cfg, "template")
    with machine_step():
        await _check_image(str(image))

    levels = retry_levels(cfg)
    name = f"pp-dbllmbench-{uuid4().hex[:12]}"
    work = producer_scratch(cell_jobs_dir()) / name
    work.mkdir()
    try:
        (work / "config.yml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        (work / "questions.json").write_text(
            json.dumps({"questions": [question]}, ensure_ascii=False), encoding="utf-8"
        )
        if prompt:
            (work / "skills").mkdir()
            (work / "skills" / "candidate.md").write_text(prompt, encoding="utf-8", newline="\n")
        # Upstream's template from its `{{skills}}` slot down: the candidate replaces the rest.
        # The template path rides as `$1`, never spliced into the script: it is node config.
        cut = (
            f"sed -n '/{{{{skills}}}}/,$p' \"$1\" > /tmp/template.txt && cp /tmp/template.txt {_WORK}/template.txt && "
            f"exec db-llm-bench {_WORK}/config.yml {_WORK}/out.json"
        )
        args = ["--pull", "never"]
        for key in env:
            args += ["-e", key]
        args += ["-v", f"{work}:{_WORK}", str(image), "sh", "-c", cut, "sh", str(template)]

        async def run() -> tuple[int, str, list[dict[str, Any]]]:
            with machine_step():
                code, log = await run_cell_container(name, *args, env=env, timeout=_CELL_ENVELOPE_S)
            try:
                written = json.loads((work / "out.json").read_text(encoding="utf-8"))
                return code, log, list(written["questions"][0]["dbs"][db]["results"])
            except OSError, ValueError, KeyError, IndexError, TypeError:
                return code, log, []

        (code, log, records), usage = await container_send(
            _CELL_SEND, paying, model, provider, run, lambda ran: _spent(_at(ran[2], levels[-1]))
        )
    finally:
        with contextlib.suppress(OSError):
            rmtree_robust(work)

    step_tokens = None if usage is None else {WRITER_NODE: StepUsage(usage, model=model).wire()}
    observed = _judged(query, code, log, records, cfg, step_tokens)
    first, top = _at(records, levels[0]), _at(records, levels[-1])
    missed = next((n for n, r in enumerate(first) if not r.get("accurate")), 0)
    shown = top[missed]
    data: dict[str, Any] = {
        **observed,
        ANSWER_KEY: str(shown.get("generated") or ""),
        "terminal_node": WRITER_NODE,
        "step_tokens": step_tokens or {},
        "reasoning_trace": _digest(top),
        "turns": _turns(query, shown),
    }
    if note := _outcome_note(first):
        data["outcome_note"] = note
    return {"data": data}


CONNECTOR = Connector(
    name="dbllmbench",
    execution="in_process",
    wire_adapter=dbllmbench_wire_adapter,
    cell_envelope_s=cell_envelope_of(_CELL_ENVELOPE_S),
    sent_spend_bound=_sent_spend_bound,
    cells_priced=True,
    # `_model_entry`'s: a Claude entry carries no temperature.
    sent_keys=lambda _node: {
        **dict.fromkeys(("provider", "model", "max_tokens", "reasoning_effort")),
        "temperature": COMPAT_PROVIDERS,
        "route_order": GATEWAYS,
    },
    extract_experiment=_extract_experiment,
    experiment_model=DbllmbenchPanel,
    panel_entry=_upstream_question,
    in_process_run=_in_process_run,
    preflight=_preflight,
    # Every cell queries the same database, so the ceiling is this machine's.
    max_cells_in_flight=2,
    cells_hold_the_machine=True,
    required_observation_keys=(accuracy_key(0),),
    answer_key=ANSWER_KEY,
    holds_own_sends=True,
)
