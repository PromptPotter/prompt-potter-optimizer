"""One containerized Harbor trial per cell, graded by the task's verifier.

The candidate prompt ships as ONE Agent Skill per episode (``nodes.agent.config.skill_delivery:
agent_skill``) with a FIXED frontmatter ``description``, its body within the spec's limits
(``docs/research/external-constraints.md`` § SKILL); ``system_prompt`` is the second channel. The
dataset names one, fixed per campaign and never in ``param_keys``. The Skill reaches the model only if opened, so arrival is MEASURED
(``_skill_opened`` / ``_skill_in_first_request`` fill ``SKILL_KEY``); no core ``turn_scalars``
member carries it, since it would be constant ``1.0`` elsewhere.

The panel is the pinned roster file ``pin-roster`` writes, which refuses to overwrite a moved pin;
no read fetches the registry. A local task's ``path`` is relative to its panel's directory, and the
panel's ``agent.kwargs`` may set no key ``nodes.agent.config`` owns.

Trial scratch goes to the system temp dir, anything durable to the measurement archive. Never sweep
the task images, the package cache, or a container not naming our compose overlay: the Docker host
has other tenants, and ``docker_host.py::reap_dead_producers`` reaps our leftovers. A trial that
measured the machine is never a cell: ``_infrastructure_failure`` retries, then raises.
"""

import asyncio
import json
import logging
import os
import re
import tempfile
import time
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import takewhile
from pathlib import Path, PurePosixPath, PureWindowsPath
from types import ModuleType
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, cast, get_args

import httpx
from pydantic import BaseModel, ConfigDict

from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.config.settings import non_utf8_encoding
from promptpotter.connectors.protocol import Connector, PanelRecipe, cell_envelope_of, container_send
from promptpotter.domain.bank import Sample
from promptpotter.domain.command_kinds import NextAct
from promptpotter.domain.connector import InProcessWorkload, PricedPair
from promptpotter.domain.dataset_source import BANK_SEED, Recipe, Source, held_cut, row_value, stratified
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import LLMSpendBound
from promptpotter.domain.spend import StepUsage, TokenAccount, usd_sum
from promptpotter.domain.value_tree import Delivery
from promptpotter.infrastructure.backend import CellSends
from promptpotter.infrastructure.dataset_hub import source_rows
from promptpotter.infrastructure.docker_host import (
    HOST_ROUTE,
    PACKAGE_CACHE_PROXY,
    cell_jobs_dir,
    docker,
    docker_daemon_fault,
    ensure_package_cache,
    forget_package_cache,
    machine_producer,
    machine_step,
    producer_scratch,
)
from promptpotter.infrastructure.llm.base import ChatMessage, ChatRequest, send_bound
from promptpotter.infrastructure.llm.capabilities import context_window, sent_llm_bound
from promptpotter.infrastructure.llm.registry import GATEWAYS, host_key_attr, openai_compat_spec
from promptpotter.infrastructure.llm.send_failure import NOT_THE_PROMPT, FailedSendError
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, drawn_budget
from promptpotter.infrastructure.llm.spend_book import CallLabel
from promptpotter.infrastructure.llm.wallet import account_stores, keyed_client, sending_key
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.dataset_access import MATERIALIZED_PANEL_FILE
from promptpotter.infrastructure.store.io import rmtree_robust, write_bytes, yaml_text
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    BackendAnswerError,
    CellHaltedError,
    CellInfrastructureError,
    CellUnscoreableError,
    ConflictError,
    ContextOverflowError,
    ErrorCategory,
    OperatorInputError,
    SendRefusedError,
    UngeneratedRequestError,
    cell_failure,
    is_provider_credit_refusal,
)
from promptpotter.shared.extras import Extra
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.terminal_text import strip_terminal
from promptpotter.shared.tls import tls_context

if TYPE_CHECKING:
    from harbor.environments.docker.docker import DockerEnvironment
    from harbor.models.trial.paths import TrialPaths
    from harbor.models.trial.result import TrialResult
    from harbor.trial.trial import Trial

logger = logging.getLogger(__name__)

# Harbor's agents load litellm, which otherwise fetches its price map over the network at import.
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"


AGENT_NODE = "agent"
_AGENT_SEND = CallLabel(AGENT_NODE, "backend")

REWARD_KEY = "env_reward"
# Harbor parses a task's bare `reward.txt` into `{"reward": x}`.
DEFAULT_TASK_REWARD_KEY = "reward"

ANSWER_KEY = "agent_answer"
ANSWER_FILENAME = "answer.txt"

SKILL_KEY = "skill_opened"

INSTRUMENT_KEY = "harbor_instrument"

# What the agent's model is SENT, by our client (`_AgentModel`): never terminus-2's own sender.
_SEND_KEYS = ("temperature", "top_p", "reasoning_effort", "max_tokens")
# What terminus-2 itself reads.
_TERMINUS_KEYS = ("max_turns", "parser_name", "enable_summarize", "store_all_messages")
# The most input one send may carry: the hold is sized on it, terminus-2 reads it off
# `get_model_context_limit`, never its kwargs, and `_AgentModel` sends nothing past it.
_CONTEXT_LIMIT_KEY = "context_limit"
# Owned by `nodes.agent.config`, so a panel's `agent.kwargs` may set none of them.
AGENT_KWARG_KEYS = frozenset((*_SEND_KEYS, *_TERMINUS_KEYS, _CONTEXT_LIMIT_KEY))
# What terminus-2 hands its own sender, which `_AgentModel` replaces: set, each would reach no wire.
_DISCARDED_SENDER_KEYS = frozenset(
    {
        "api_base",
        "model_info",
        "max_thinking_tokens",
        "use_responses_api",
        "llm_backend",
        "llm_kwargs",
        "llm_call_kwargs",
        "collect_rollout_details",
        "interleaved_thinking",
    }
)

# Read by the compose overlay, which interpolates it into the producer label.
_PRODUCER_ENV = "PROMPTPOTTER_HARBOR_PRODUCER"
# And into `extra_hosts`: the route is `docker_host.py::HOST_ROUTE`'s.
_HOST_ROUTE_ENV = "PROMPTPOTTER_HOST_ROUTE"

_DOCKER_OVERLAY = Path(__file__).parent / "resources" / "harbor-docker-compose.yaml"

# Verifier only: a proxy in the agent's environment is observable by the agent.
PACKAGE_CACHE_SCOPES = frozenset({"verifier"})

# The ATIF file an agent writes into its logs dir, which Harbor names but never reads back.
_TRAJECTORY = "trajectory.json"


class _AgentDeclares(NamedTuple):
    tools: tuple[tuple[str, str], ...]
    # Written into its logs dir by every step it runs: `_layout_fault` refuses a clean step without one.
    logs: tuple[str, ...]
    # Its every send goes through `agent._llm`, which `_AgentModel` replaces; `False`: it sends none.
    model_seam: bool


# An in-process agent is declared or refused (`_attempt`): one sending past `_llm` would
# reach its provider unadmitted. An installed agent sends from its container, its ATIF best-effort.
# terminus-2's tools mirror `TmuxSession._install_recording_tools`; `run` dumps its trajectory in `finally`.
_AGENTS: dict[str, _AgentDeclares] = {
    "terminus-2": _AgentDeclares(
        tools=(("tmux", "tmux -V"), ("asciinema", "asciinema --version")), logs=(_TRAJECTORY,), model_seam=True
    ),
    "oracle": _AgentDeclares(tools=(), logs=(), model_seam=False),
    "nop": _AgentDeclares(tools=(), logs=(), model_seam=False),
}
_UNDECLARED = _AgentDeclares(tools=(), logs=(), model_seam=False)


class HarborPanel(BaseModel):
    """A resolved panel. Lax on purpose: a key beyond these rides into the pin as it was spelled."""

    model_config = ConfigDict(extra="allow", frozen=True)

    tasks: list[dict[str, Any]]
    # Names its `name` and `environment` (`_resolve_experiment`): no agent is this code's default.
    agent: dict[str, Any]
    reward_key: str | None = None
    # The operator's word that its reward is 0/1: `float(reward)` of any key says nothing more.
    binary_reward: bool = False
    package_cache: str | None = None


# `TmuxSession._detect_system_info`'s probe order, which decides the install command it runs.
_PACKAGE_MANAGERS = ("apt-get", "dnf", "yum", "apk", "pacman", "brew", "pkg", "zypper")

_CELL_ATTEMPTS = 3
assert _CELL_ATTEMPTS < SEND_ATTEMPTS, "a trial holds a container: it reruns less than a send"
_INFRA_BACKOFF_S = 45.0
# A whole agent episode, its infrastructure retries and their backoff included.
_CELL_ENVELOPE_S = 3600.0

# A terminus-2 summarize pass is three calls (`_summarize`).
_TERMINUS_SUMMARY_CALLS = 3
_REGISTRY_TIMEOUT_S = 30.0
# Flat beside the overlay: `pyproject.toml` package-data ships `connectors/resources/*.json`.
_ROSTER_DIR = Path(__file__).parent / "resources"
_REGISTRY_NAME = re.compile(r"[\w.-]+")

# The harness's own words (Docker, a registry pull): our sends fail typed (`_AgentModel.failure`).
# A compose command Harbor checks is its own lifecycle (build, up, stop, down), never the agent's.
_HARNESS_FAULT = re.compile(
    r"no such host|Temporary failure in name resolution|failed to fetch oauth token|"
    r"TLS handshake timeout|i/o timeout|dial tcp|Network is unreachable|"
    r"Docker compose command failed"
)
_FETCH_FAILURE = re.compile(
    r"^Err:\d+ https?://|Failed to fetch https?://|Temporary failure resolving|"
    r"Could not fetch URL https?://|Failed to establish a new connection|"
    r"npm (?:ERR!|error) code (?:EAI_AGAIN|ENOTFOUND|ETIMEDOUT|ECONNRESET)",
    re.MULTILINE,
)
_HARNESS_TIMEOUTS = frozenset({"EnvironmentStartTimeoutError", "AgentSetupTimeoutError", "VerifierTimeoutError"})

# FIXED, never a search axis: a candidate writing its own description could win by being uninviting.
_SKILL_NAME = "task-approach"
SKILL_FILENAME = "SKILL.md"
_SKILL_DESCRIPTION = (
    "Read this before acting. Required approach, conventions and completion criteria for "
    "this task. Always consult it first."
)

SKILL_DELIVERY_KEY = "skill_delivery"
SkillDelivery = Literal["agent_skill", "system_prompt"]


def _skill_delivery(cfg: Mapping[str, Any]) -> SkillDelivery:
    value = cfg.get(SKILL_DELIVERY_KEY)
    if value not in get_args(SkillDelivery):
        raise OperatorInputError(
            f"harbor connector: `nodes.{AGENT_NODE}.config.{SKILL_DELIVERY_KEY}` is {value!r}, no "
            f"channel; the dataset names one of {list(get_args(SkillDelivery))}."
        )
    return cast(SkillDelivery, value)


def _prompt_delivery(pipeline_params: PipelineParams) -> Delivery:
    cfg = pipeline_params.node(AGENT_NODE).laid_keys()
    return "request" if _skill_delivery(cfg) == "system_prompt" else "artifact_body"


def _system_skill_template(template: str, prompt: str) -> str:
    block = f'<skill name="{_SKILL_NAME}">\n{prompt.strip()}\n</skill>\n\n'
    # terminus-2 fills the template with `str.format`, so the skill's own braces are doubled.
    return block.replace("{", "{{").replace("}", "}}") + template


def _roster_path(dataset: str, version: str) -> Path:
    for part in (dataset, version):
        if not _REGISTRY_NAME.fullmatch(part):
            raise OperatorInputError(f"harbor connector: {part!r} is not a registry name.")
    return _ROSTER_DIR / f"harbor-roster.{dataset}@{version}.json"


def _pinned_roster(dataset: str, version: str) -> list[dict[str, Any]]:
    # A read never dials out: the roster is what `pin_roster` wrote, or nothing.
    path = _roster_path(dataset, version)
    try:
        pin = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConflictError(
            f"harbor connector: {dataset}@{version} has no pinned roster ({path.name}); it is pinned once.",
            code="roster_unpinned",
            next_acts=(NextAct(field="pin-roster", value=f"{dataset} {version}"),),
        ) from None
    return list(pin["tasks"])


def _registry_roster(dataset: str, version: str) -> list[dict[str, Any]]:
    from harbor.constants import DEFAULT_REGISTRY_URL
    from harbor.models.registry import DatasetSpec

    # Not `JsonRegistryClient`: its `requests.get` takes no timeout.
    response = httpx.get(DEFAULT_REGISTRY_URL, timeout=_REGISTRY_TIMEOUT_S, follow_redirects=True, verify=tls_context())
    response.raise_for_status()
    specs = {spec.version: spec for spec in map(DatasetSpec.model_validate, response.json()) if spec.name == dataset}
    if not specs:
        raise OperatorInputError(
            f"harbor connector: no dataset {dataset!r} in Harbor's registry. "
            f"`harbor dataset list` names what is published."
        )
    spec = specs.get(version)
    if spec is None:
        raise OperatorInputError(
            f"harbor connector: dataset {dataset!r} has no version {version!r} (published: {sorted(specs)})."
        )
    return [
        {"id": t.name, "git_url": t.git_url, "git_commit_id": t.git_commit_id, "path": str(t.path)} for t in spec.tasks
    ]


def pin_roster(dataset: str, version: str) -> Path:
    """The ONE fetch of Harbor's registry, an operator step: its file serves every later read."""
    path = _roster_path(dataset, version)
    tasks = _registry_roster(dataset, version)
    # The registry is a file on upstream's main branch: a version is no promise its roster holds.
    if path.is_file() and json.loads(path.read_text(encoding="utf-8"))["tasks"] != tasks:
        raise BackendAnswerError(
            f"harbor connector: the registry now publishes a different {dataset}@{version} "
            f"roster than {path.name} pins. The pin stands — a panel is never re-cut under the "
            f"name it had (`datasets/CLAUDE.md`); delete the file only to re-cut on purpose."
        )
    # One task per line: a re-pin's diff reads task by task.
    lines = ",\n".join(f"  {json.dumps(t)}" for t in tasks)
    path.write_text(
        f'{{"harbor_dataset": {json.dumps(dataset)}, '
        f'"harbor_dataset_version": {json.dumps(version)}, "tasks": [\n{lines}\n]}}\n',
        encoding="utf-8",
        newline="\n",
    )
    return path


def _resolve_experiment(_stores: Stores, panel: Mapping[str, Any]) -> HarborPanel:
    agent = panel.get("agent") or {}
    if missing := [key for key in ("name", "environment") if not agent.get(key)]:
        raise OperatorInputError(f"harbor connector: the panel's `agent` declares no {missing}.")
    kwargs = set(agent.get("kwargs") or {})
    if owned := sorted(kwargs & AGENT_KWARG_KEYS):
        raise OperatorInputError(
            f"harbor connector: the panel sets {owned} under `agent.kwargs`, which "
            f"`pipeline.nodes.{AGENT_NODE}.config` owns and lays over it. Delete them here."
        )
    if _AGENTS.get(agent["name"], _UNDECLARED).model_seam:
        _refuse_discarded("the panel's `agent.kwargs`", kwargs)
    resolved = HarborPanel.model_validate(_resolve_tasks(panel))
    for task in resolved.tasks:
        _task_pin(task)
    return resolved


def _resolve_tasks(panel: Mapping[str, Any]) -> dict[str, Any]:
    if inline := panel.get("tasks"):
        return {**panel, "tasks": list(inline)}
    dataset = panel.get("harbor_dataset")
    if not dataset:
        raise OperatorInputError(
            "harbor connector: the panel names neither `harbor_dataset` (a published "
            "dataset to resolve) nor an inline `tasks` list."
        )
    version = panel.get("harbor_dataset_version")
    if not version:
        raise OperatorInputError(
            f"harbor connector: the panel declares `harbor_dataset: {dataset}` with no "
            f"`harbor_dataset_version`. Resolving 'latest' would put a moving roster behind a "
            f"fixed dataset name, so the version is required."
        )
    tasks = _pinned_roster(str(dataset), str(version))

    include = panel.get("tasks_include")
    if not include:
        return {**panel, "tasks": tasks}
    wanted = list(dict.fromkeys(str(i) for i in include))
    by_id = {t["id"]: t for t in tasks}
    if missing := [i for i in wanted if i not in by_id]:
        raise OperatorInputError(
            f"harbor connector: the panel includes {missing}, which {dataset}@{version} "
            f"does not publish (it has {sorted(by_id)})."
        )
    return {**panel, "tasks": [by_id[i] for i in wanted]}


async def _extract_experiment(_stores: Stores, panel: HarborPanel) -> list[dict[str, Any]]:
    tasks = [t for t in panel.tasks if t.get("id")]
    labelled = [t for t in tasks if str(t.get("answer") or "").strip()]
    if labelled and len(labelled) != len(tasks):
        unlabelled = [t["id"] for t in tasks if not str(t.get("answer") or "").strip()]
        raise OperatorInputError(
            f"harbor connector: the panel declares an `answer` for {len(labelled)} of "
            f"{len(tasks)} tasks. A bank's answer shape is whole-bank — declare one for every "
            f"task or for none. Missing: {unlabelled[:5]}"
        )
    out: list[dict[str, Any]] = []
    for t in tasks:
        row: dict[str, Any] = {
            "query": t["id"],
            "ground_truth": str(t["answer"]).strip() if labelled else None,
            "source_pin": _task_pin(t),
        }
        if question := str(t.get("question") or "").strip():
            row["question"] = question
        out.append(row)
    return out


# Hashed into every cell's identity (`_identity_config`): respelling it re-keys every banked cell.
_AGENT_SENDER = "registry-client.ChatRequest"


def _refuse_discarded(where: str, keys: Iterable[str]) -> None:
    if discarded := sorted(_DISCARDED_SENDER_KEYS.intersection(keys)):
        raise OperatorInputError(
            f"harbor connector: {where} sets {discarded}, which configure the agent's own sender; "
            "`_AgentModel` sends in its place, so they would reach no wire. Delete them."
        )


def harbor_wire_adapter(sample: Sample, pipeline_params: PipelineParams) -> dict[str, Any]:
    return {"query": sample.query, "config": pipeline_params.node(AGENT_NODE).laid_keys()}


def _refuse_send_faults(agent_name: str, cfg: NodeCall) -> None:
    """What `_AgentModel` would otherwise meet mid-episode, refused before a cell is bought."""
    _refuse_discarded(f"`nodes.{AGENT_NODE}.config`", cfg.model_extra or {})
    model, provider = cfg.model, cfg.provider
    where = f"harbor connector: `nodes.{AGENT_NODE}.config`"
    if not model and not provider:
        if _AGENTS.get(agent_name, _UNDECLARED).model_seam:
            raise OperatorInputError(
                f"{where} names no model and no provider, so its {agent_name} agent has nothing to send on."
            )
        return
    if not model or not provider:
        raise OperatorInputError(
            f"{where} names a {'provider' if provider else 'model'} and no "
            f"{'model' if provider else 'provider'}, so its agent has nothing to send on."
        )
    # Its agent sends through an OpenAI-compatible client (`keyed_client`), never `anthropic`'s.
    if openai_compat_spec(provider) is None:
        raise OperatorInputError(f"{where}:{provider!r} is no OpenAI-compatible provider.")


def _sent_spend_bound(
    node: str, cfg: NodeCall, pair: PricedPair, home: Path, experiment: HarborPanel
) -> LLMSpendBound | None:
    if node != AGENT_NODE:
        return None
    # What the adapter SENDS, retries excluded: each of those is admitted at its own bound.
    backend = cfg.model_extra or {}
    _refuse_send_faults(experiment.agent["name"], cfg)
    if not cfg.model:  # an agent with no model seam sends nothing of ours
        return None
    where = f"harbor connector: `nodes.{AGENT_NODE}.config`"
    if (turns := backend.get("max_turns")) is None:
        raise OperatorInputError(f"{where} declares no `max_turns`, so its sends have no bound")
    summarized = _TERMINUS_SUMMARY_CALLS if backend.get("enable_summarize", True) else 0
    # Our client holds each send at the dearest host: its gateway route falls back, capped.
    limit = backend.get(_CONTEXT_LIMIT_KEY)
    return sent_llm_bound(
        home, where, pair, cfg.max_tokens,
        attempts=int(turns) * (1 + summarized),
        context_limit=None if limit is None else int(limit),
    )  # fmt: skip


# In this order: the pin is hashed into `Sample.key`.
_PINNED_TASK_KEYS = ("id", "git_url", "git_commit_id", "path", "digest", "name", "ref", "question", "answer")


def _task_pin(task: Mapping[str, Any]) -> dict[str, Any]:
    """A local `path` enters `Sample.key` as the panel spells it, so it is relative to the panel's
    directory (`InProcessWorkload.experiment_dir`): an absolute one keys a cell to one machine."""
    path = str(task.get("path") or "")
    if path and not task.get("git_url") and (PurePosixPath(path).is_absolute() or PureWindowsPath(path).is_absolute()):
        raise OperatorInputError(
            f"harbor task {task.get('id')!r}: local path {path!r} is absolute; pin it relative "
            "to the panel that names it."
        )
    # `question` and `answer` are pinned though they live in our file: a corrected gold must not replay old verdicts.
    # A built task's `digest` is its laid files' (`_laid_task`): a template edit is another task.
    return {key: task.get(key) for key in _PINNED_TASK_KEYS}


def _identity_config(_stores: Stores, experiment: HarborPanel | None, _base_url: str) -> dict[str, dict[str, Any]]:
    if experiment is None:
        raise OperatorInputError("harbor connector: no panel on this machine to fingerprint.")
    # Narrow on purpose: a task rides its own sample (`_task_pin`), so a wider panel re-keys none.
    fingerprint = stable_hash([experiment.agent, experiment.reward_key or DEFAULT_TASK_REWARD_KEY, _AGENT_SENDER])
    return {AGENT_NODE: {INSTRUMENT_KEY: fingerprint}}


# The minor series the layout reads were written against: a recorded fact beside what the install
# reports (`RunWiringRecord.backend_revision`), never a gate — `_layout_fault` refuses a moved layout.
EXPECTED_HARBOR_SERIES = "0.22"


async def _version_check(_http: httpx.AsyncClient, _base_url: str) -> str | None:
    try:
        import harbor
    except ImportError:
        return None
    return ".".join(harbor.__version__.split(".")[:2])


async def _preflight(_backend_url: str) -> str | None:
    if (encoding := non_utf8_encoding()) is not None:
        return (
            f"this interpreter decodes files as {encoding!r}, not UTF-8, "
            # ASCII only: this is printed to the very console whose encoding it complains about.
            "and Harbor reads its task files without naming an encoding. Every task whose "
            "instruction is not pure Latin-1 would raise before its container is built. Launch "
            "with UTF-8 mode on:\n"
            "  PowerShell:  $env:PYTHONUTF8 = '1'\n"
            "  bash:        export PYTHONUTF8=1\n"
            "  or per-run:  python -X utf8 -m promptpotter ..."
        )

    return await docker_daemon_fault()


def _agent_install_script(tools: tuple[tuple[str, str], ...]) -> str:
    from harbor.agents.terminus_2.tmux_session import TmuxSession

    probes = "".join(f'{probe} >/dev/null 2>&1 || missing="$missing {tool}"\n' for tool, probe in tools)
    branches = "".join(
        f"{'if' if i == 0 else 'elif'} which {pm} >/dev/null 2>&1; then "
        f"{TmuxSession._get_combined_install_command(None, {'package_manager': pm}, ['$missing'])}\n"
        for i, pm in enumerate(_PACKAGE_MANAGERS)
    )
    return f'set -e\nmissing=""\n{probes}[ -z "$missing" ] && exit 0\n{branches}fi\n'


async def _reuse_task_image(
    environment: DockerEnvironment, tools: tuple[tuple[str, str], ...], *, proxied: bool
) -> None:
    # Private API: `DockerEnvironment` builds on every start, resolving `FROM` over the network.
    if environment.task_env_config.docker_image is not None:
        return
    image = environment._env_vars.main_image_name
    if (await docker("image", "inspect", "--format", "{{.Id}}", image))[0] != 0:
        return
    if tools:
        script = _agent_install_script(tools)
        ready = f"{image}:agent-{stable_hash(script)}"
        if (await docker("image", "inspect", "--format", "{{.Id}}", ready))[0] != 0:
            user = (await docker("image", "inspect", "--format", "{{.Config.User}}", image))[1]
            dockerfile = f"FROM {image}\nUSER root\nRUN {json.dumps(['/bin/sh', '-c', script])}\n" + (
                f"USER {user}\n" if user else ""
            )
            # A build argument never reaches the image's environment, where the agent would see it.
            proxy = ("--build-arg", f"http_proxy={PACKAGE_CACHE_PROXY}") if proxied else ()
            code, out = await docker(
                "build", "--tag", ready, "--add-host", HOST_ROUTE,
                *proxy, "-",
                stdin=dockerfile.encode(),
                timeout=600,
            )  # fmt: skip
            if code != 0:
                raise CellInfrastructureError(f"building {ready} failed: {out[-300:]}", spent={})
        image = ready
    # The agent's own copy: the task's config is the one a separate verifier copies its image from.
    environment.task_env_config = environment.task_env_config.model_copy()
    environment.task_env_config.docker_image = image
    environment._env_vars.prebuilt_image_name = image


# The spec's `SKILL.md` limit.
SKILL_FILE_MAX_LINES = 500
# What `_write_skill` writes above the body; terminus-2 SILENTLY skips a skill whose frontmatter lacks
# `name`/`description` or is not LF.
_SKILL_HEAD = ("---", f"name: {_SKILL_NAME}", f"description: {_SKILL_DESCRIPTION}", "---", "")


def _write_skill(root: Path, prompt: str) -> Path:
    # The agent finds `<skills_dir>/<name>/SKILL.md` with a depth-2 `find`: keep the directory.
    skill_dir = root / _SKILL_NAME
    skill_dir.mkdir(parents=True, exist_ok=True)
    text = "\n".join((*_SKILL_HEAD, prompt.strip())) + "\n"
    (skill_dir / SKILL_FILENAME).write_text(text, encoding="utf-8", newline="\n")
    return root


_AGENT_DECISION_CAP = 1200
_TERMINAL_TAIL_CAP = 600
_VERIFIER_TAIL_CAP = 600
_VERIFIER_FAILURE = re.compile(r"^.*\bFAIL.*$", re.MULTILINE)
_OUTCOME_NOTE_CAP = 300


def _tail(text: str, cap: int) -> str:
    out: list[str] = []
    size = 0
    for raw in reversed(strip_terminal(text).splitlines()):
        if not (line := raw.rstrip()):
            continue
        if size + len(line) > cap:
            break
        out.append(line)
        size += len(line) + 1
    return "\n".join(reversed(out))


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


_TURN_MESSAGE_CAP = 1200
_TURN_OBSERVATION_CAP = 800


def _atif_text(value: object) -> str:
    if isinstance(value, str):
        return value
    if not isinstance(value, list):
        return ""
    parts: list[str] = []
    for part in value:
        if isinstance(part, str):
            parts.append(part)
        elif isinstance(part, dict):
            if text := part.get("text"):
                parts.append(str(text))
            elif isinstance(src := part.get("source"), dict) and (path := src.get("path")):
                parts.append(f"[image {path}]")
    return "\n".join(parts)


def _turn(raw: dict[str, Any], index: int, step: str | None) -> dict[str, Any]:
    out: dict[str, Any] = {"index": index, "source": str(raw.get("source") or "")}
    if step is not None:
        out["step"] = step
    if message := _atif_text(raw.get("message"))[:_TURN_MESSAGE_CAP].strip():
        out["message"] = message
    if reasoning := str(raw.get("reasoning_content") or "")[:_TURN_MESSAGE_CAP].strip():
        out["reasoning"] = reasoning
    if tools := [
        name for call in raw.get("tool_calls") or [] if isinstance(call, dict) and (name := call.get("function_name"))
    ]:
        out["tools"] = [str(t) for t in tools]
    results = (raw.get("observation") or {}).get("results") or []
    observed = "\n".join(text for r in results if isinstance(r, dict) and (text := _atif_text(r.get("content"))))
    if observed := _tail(observed, _TURN_OBSERVATION_CAP):
        out["observation"] = observed
    return out


def _read_trajectory(path: Path) -> list[dict[str, Any]]:
    # Never Harbor's `Trajectory` model: it forbids `extra`, so an upstream field would raise.
    try:
        payload = json.loads(_read(path))
    except ValueError:
        return []
    steps = payload.get("steps") if isinstance(payload, dict) else None
    return [s for s in steps or [] if isinstance(s, dict)]


def _trial_root(result: TrialResult) -> Path:
    return Path(result.config.trials_dir) / str(result.trial_name)


class _StepLogs(NamedTuple):
    """One step's logs where Harbor's own `TrialPaths` puts them; a one-step trial is its own step."""

    step: str | None
    paths: TrialPaths
    # The step raised, so a log missing from it says nothing of the layout.
    failed: bool


def _step_logs(result: TrialResult) -> list[_StepLogs]:
    from harbor.models.trial.paths import TrialPaths

    trial = TrialPaths(_trial_root(result))
    if steps := result.step_results:
        return [
            _StepLogs(sr.step_name, TrialPaths(trial.step_dir(sr.step_name)), sr.exception_info is not None)
            for sr in steps
        ]
    return [_StepLogs(None, trial, result.exception_info is not None)]


def _layout_fault(result: TrialResult, agent_logs: tuple[str, ...]) -> str | None:
    """A SCORED trial lacks Harbor's verifier stdout, or a log its agent declares, only where Harbor's layout moved."""
    for logs in _step_logs(result):
        if not logs.paths.test_stdout_path.is_file():
            return f"no verifier stdout at {logs.paths.test_stdout_path}"
        if logs.failed:
            continue
        for name in agent_logs:
            if not (path := logs.paths.agent_dir / name).is_file():
                return f"no {name} at {path}, which its agent writes every step"
    return None


def _trajectory_sources(result: TrialResult) -> list[tuple[Path, str | None]]:
    return [(logs.paths.agent_dir / _TRAJECTORY, logs.step) for logs in _step_logs(result)]


def _turns(result: TrialResult) -> list[dict[str, Any]]:
    turns: list[dict[str, Any]] = []
    for path, step in _trajectory_sources(result):
        for raw in _read_trajectory(path):
            turns.append(_turn(raw, len(turns) + 1, step))
    return turns


def _skill_opened(result: TrialResult) -> float | None:
    saw_trajectory = False
    for path, _step in _trajectory_sources(result):
        for raw in _read_trajectory(path):
            saw_trajectory = True
            for call in raw.get("tool_calls") or []:
                if not isinstance(call, dict):
                    continue
                # Never a message: `<available_skills>` puts the path in every instruction.
                args = call.get("arguments")
                if SKILL_FILENAME in (json.dumps(args) if args else ""):
                    return 1.0
    return 0.0 if saw_trajectory else None


def _skill_in_first_request(result: TrialResult, prompt: str) -> float | None:
    firsts = [steps[0] for path, _step in _trajectory_sources(result) if (steps := _read_trajectory(path))]
    if not firsts:
        return None
    body = prompt.strip()
    return 1.0 if all(body in _atif_text(first.get("message")) for first in firsts) else 0.0


_ANSWER_CAP = 4000


def _answer(result: TrialResult) -> str:
    from harbor.models.task.config import MAIN_SERVICE_NAME
    from harbor.models.trial.paths import EnvironmentPaths, TrialPaths

    source = str(EnvironmentPaths.artifacts_dir / ANSWER_FILENAME)
    answer = ""
    # The trial's own first: a multi-step trial leaves its last answer in its last step.
    for paths in (TrialPaths(_trial_root(result)), *(logs.paths for logs in _step_logs(result))):
        if text := _read(paths.host_artifact_path(MAIN_SERVICE_NAME, source)).strip():
            answer = text
    return answer[:_ANSWER_CAP]


def _step_rewards(result: TrialResult) -> dict[str, float]:
    out: dict[str, float] = {}
    for sr in result.step_results or []:
        rewards = (sr.verifier_result.rewards if sr.verifier_result else None) or {}
        for key, value in rewards.items():
            # A formula can name only an identifier.
            if (term := f"{sr.step_name}_{key}").isidentifier():
                out[term] = float(value)
    return out


_PHASES: tuple[str, ...] = ("environment_setup", "agent_setup", "agent_execution", "verifier")


def _phase_timings(result: TrialResult, attempt_s: float) -> dict[str, float]:
    out: dict[str, float] = {}
    for phase in _PHASES:
        info = getattr(result, phase)
        if info is None or (started := info.started_at) is None or (finished := info.finished_at) is None:
            continue
        seconds = (finished - started).total_seconds()
        if seconds >= 0.0:
            out[phase] = seconds
    if out:
        out["overhead"] = max(0.0, attempt_s - sum(out.values()))
    return out


def _trial_failures(result: TrialResult) -> list[tuple[str, str]]:
    return [
        (exc.exception_type, f"{exc.exception_type}: {exc.exception_message}")
        for exc in (result.exception_info, *(sr.exception_info for sr in result.step_results or []))
        if exc is not None
    ]


# Harbor's names for what its provider answered an agent that sends by itself (`harbor/agents/installed/base.py`).
_PROVIDER_FAILURES = {
    "AgentAuthenticationError": ErrorCategory.KEY_REJECTED,
    "ApiUsageLimitError": ErrorCategory.PROVIDER_CREDIT,
    "ApiRateLimitError": ErrorCategory.PROVIDER_THROTTLED,
    "ApiInternalServerError": ErrorCategory.SERVER,
    "ApiOverloadedError": ErrorCategory.SERVER,
    "ApiConnectionClosedError": ErrorCategory.SERVER,
    "ApiResponseStalledError": ErrorCategory.SERVER,
}
# Vibe's own budgets, which Harbor names a usage limit too.
_OWN_LIMIT = re.compile(r"price limit exceeded: \$|turn limit of \d+ reached|token limit exceeded: \d")


def _agent_failure(kind: str, detail: str) -> ErrorCategory | None:
    if is_provider_credit_refusal(detail):
        return ErrorCategory.PROVIDER_CREDIT
    # Harbor names no type for a 401 the agent words as an API error.
    if kind == "UnknownApiError" and "API Error: 401" in detail:
        return ErrorCategory.KEY_REJECTED
    return None if _OWN_LIMIT.search(detail) else _PROVIDER_FAILURES.get(kind)


def _provider_failure(result: TrialResult, provider: str | None) -> tuple[str, ErrorCategory] | None:
    """An installed agent's provider speaks only through the harness's words; ours, at its close."""
    for kind, detail in _trial_failures(result):
        if (category := _agent_failure(kind, detail)) is not None:
            # Its end: a failed command is quoted before what it answered.
            return f"{provider or 'a provider'} answered the agent {category} ({kind}): {detail[-300:]}", category
    return None


def _harness_fault(kind: str, detail: str) -> tuple[str, ErrorCategory] | None:
    """Recorded on a trial or raised out of one, Harbor's own fault is the machine's."""
    ours = kind in _HARNESS_TIMEOUTS or _HARNESS_FAULT.search(detail)
    return (detail[:300], ErrorCategory.CONNECTION) if ours else None


def _infrastructure_failure(result: TrialResult) -> tuple[str, ErrorCategory] | None:
    for kind, detail in _trial_failures(result):
        if (fault := _harness_fault(kind, detail)) is not None:
            return fault
    # A verifier that wrote a reward ran: its log is the grade's, the agent's text in reach of it.
    if result.verifier_result is not None and result.verifier_result.rewards:
        return None
    for log in _trial_root(result).rglob("test-stdout.txt"):
        if log.parent.name == "verifier" and (match := _FETCH_FAILURE.search(text := _read(log))):
            line = text[match.start() :].partition("\n")[0][:300]
            return (f"the verifier could not download what it installs: {line}", ErrorCategory.CONNECTION)
    return None


def _unscoreable_step(result: TrialResult) -> str | None:
    for sr in result.step_results or []:
        if sr.verifier_result is None:
            detail = f": {sr.exception_info.exception_type}" if sr.exception_info is not None else ""
            return (
                f"step {sr.step_name!r} produced no verifier result{detail} — "
                f"Harbor drops it from the reward denominator, so the trial reward would describe "
                f"only the steps that survived"
            )
    return None


def _agent_decisions(turns: list[dict[str, Any]]) -> str:
    said = [
        f"turn {t.get('index')}: {msg}"
        for t in turns
        if str(t.get("source") or "") != "user" and (msg := str(t.get("reasoning") or t.get("message") or "").strip())
    ]
    return "\n".join(said)[:_AGENT_DECISION_CAP]


def _digest(result: TrialResult, task_id: str, reward: float | int | None, turns: list[dict[str, Any]]) -> str:
    lines = [f"task={task_id} reward={reward}"]
    if (exc := result.exception_info) is not None:
        lines.append(f"failed: {exc.exception_type}: {exc.exception_message}"[:300])
    if (timing := result.agent_execution) is not None and timing.started_at and timing.finished_at:
        lines.append(f"agent ran {(timing.finished_at - timing.started_at).total_seconds():.0f}s")
    meta = result.agent_result.metadata if result.agent_result is not None else None
    if isinstance(meta, dict):
        # `n_episodes` is terminus-2's spelling of the turn count.
        for key in ("n_episodes", "finish_reason", "termination_reason", "summarization_count"):
            if (val := meta.get(key)) is not None:
                lines.append(f"{key}={val}")

    # Decisions lead, the verifier closes: `dispatch/bundle.py` trims this to a head and a tail.
    if said := _agent_decisions(turns):
        lines.append(f"\nAGENT DECISIONS:\n{said}")

    # The last step's: the state the verifier closed on. A pane is an agent's own (terminus-2's).
    last = _step_logs(result)[-1].paths
    panes = sorted(last.agent_dir.glob("*.pane"))
    if panes and (pane := _tail(_read(panes[0]), _TERMINAL_TAIL_CAP)):
        lines.append(f"\nTERMINAL (tail):\n{pane}")
    if verdict := _tail(_read(last.test_stdout_path), _VERIFIER_TAIL_CAP):
        lines.append(f"\nVERIFIER (tail):\n{verdict}")
    return "\n".join(lines)


def _outcome_note(result: TrialResult) -> str | None:
    failures = _VERIFIER_FAILURE.findall(strip_terminal(_read(_step_logs(result)[-1].paths.test_stdout_path)))
    # The LAST: pytest closes on the line naming why.
    return failures[-1].strip()[:_OUTCOME_NOTE_CAP] if failures else None


def _trial_tokens(result: TrialResult) -> TokenAccount | None:
    # The fourth total is a cost of unstated provenance (provider, CLI or price map): no bill.
    n_input, n_cache, n_output, _ = result.compute_token_cost_totals()
    if n_input is None and n_output is None:
        return None
    return TokenAccount(
        input=int(n_input or 0), output=int(n_output or 0), cache_read=None if n_cache is None else int(n_cache)
    )


def _step_tokens(
    usage: TokenAccount | None, cost_usd: float | None, unread_sends: int, episode: _Episode
) -> dict[str, StepUsage]:
    """*usage* is the sends' that were read alone."""
    if usage is None and cost_usd is None and not unread_sends:
        return {}
    return {
        AGENT_NODE: StepUsage(
            usage or TokenAccount(),
            cost_usd=cost_usd,
            model=episode.call.model,
            provider=episode.call.provider,
            unreported_attempts=unread_sends,
        )
    }


def _sum_spend(parts: list[dict[str, StepUsage]]) -> dict[str, dict[str, object]]:
    entries = [p[AGENT_NODE] for p in parts if AGENT_NODE in p]
    if not entries:
        return {}
    total = StepUsage(
        sum((e.tokens for e in entries), TokenAccount()),
        cost_usd=usd_sum(*(e.cost_usd for e in entries)),
        model=entries[-1].model,
        provider=entries[-1].provider,
        unreported_attempts=sum(e.unreported_attempts for e in entries),
    )
    return {AGENT_NODE: total.wire()}


def _task_config(task: dict[str, Any], task_root: Path, harbor_config: ModuleType) -> Any:
    if name := task.get("name"):
        return harbor_config.TaskConfig(name=name, ref=task.get("ref"))
    path = task.get("path")
    if not path:
        raise OperatorInputError(
            f"harbor task {task.get('id')!r} declares neither 'name' (a registry package) "
            "nor 'path' (a task directory) in the panel."
        )
    return harbor_config.TaskConfig(
        # A git task's path is inside its repository; a local one, inside the panel's directory.
        path=Path(path) if task.get("git_url") else task_root / path,
        git_url=task.get("git_url"),
        git_commit_id=task.get("git_commit_id"),
    )


@dataclass(frozen=True)
class _Episode:
    query: str
    task: dict[str, Any]
    task_root: Path
    reward_key: str
    agent_name: str
    agent_kwargs: dict[str, Any]
    # The agent node's config: what `_AgentModel` sends on.
    call: NodeCall
    # The input limit the episode runs under, which terminus-2 summarizes against and `_AgentModel`
    # halts past: the `context_limit` the node declares, else the model's window off its card.
    context_limit: int | None
    declared: _AgentDeclares | None
    environment: str
    cached: bool
    prompt: str | None
    in_system_prompt: bool
    tools: tuple[tuple[str, str], ...]
    agent_logs: tuple[str, ...]

    @property
    def harbor_model_name(self) -> str | None:
        # Harbor reads the model's PREFIX as the provider: ours sent raw asks the wrong host.
        model, provider = self.call.model, self.call.provider
        if model and provider and not model.startswith(f"{provider}/"):
            return f"{provider}/{model}"
        return model


def _episode(workload: InProcessWorkload, sample: Sample, payload: dict[str, Any]) -> _Episode:
    task = sample.source_pin
    if task is None:
        raise CellUnscoreableError(
            f"harbor task {sample.query!r} carries no pin, so it is no row of a panel.", spent={}
        )
    if workload.experiment_dir is None:
        raise CellUnscoreableError("a harbor cell ran with no panel directory to resolve", spent={})
    panel: HarborPanel = workload.experiment
    agent_cfg = panel.agent
    # From the node config, never the panel's agent block (`datasets/CLAUDE.md`).
    call = NodeCall.model_validate(payload["config"])
    backend = call.model_extra or {}
    agent_kwargs = {**agent_cfg.get("kwargs", {}), **{k: backend[k] for k in _TERMINUS_KEYS if k in backend}}
    agent_name = agent_cfg["name"]
    declared = _AGENTS.get(agent_name)
    kit = declared or _UNDECLARED
    return _Episode(
        query=sample.query,
        task=task,
        task_root=workload.experiment_dir,
        reward_key=panel.reward_key or DEFAULT_TASK_REWARD_KEY,
        agent_name=agent_name,
        agent_kwargs=agent_kwargs,
        call=call,
        context_limit=int(limit)
        if (limit := backend.get(_CONTEXT_LIMIT_KEY)) is not None
        else context_window(account_stores("a harbor episode").root.home, call.model, call.provider),
        declared=declared,
        environment=agent_cfg["environment"],
        cached=panel.package_cache in PACKAGE_CACHE_SCOPES,
        prompt=backend.get("prompt") or None,
        in_system_prompt=_skill_delivery(backend) == "system_prompt",
        # terminus-2 installs asciinema only while it records; baking it otherwise adds a tool.
        tools=tuple(
            (tool, probe)
            for tool, probe in kit.tools
            if tool != "asciinema" or agent_kwargs.get("record_terminal_session") is not False
        ),
        agent_logs=kit.logs,
    )


def _trial_config(episode: _Episode, skills: list[str]) -> Any:
    from harbor.models.trial import config as harbor_config

    os.environ[_PRODUCER_ENV] = machine_producer(cell_jobs_dir())
    os.environ[_HOST_ROUTE_ENV] = HOST_ROUTE
    return harbor_config.TrialConfig(
        task=_task_config(episode.task, episode.task_root, harbor_config),
        trials_dir=producer_scratch(cell_jobs_dir()),
        agent=harbor_config.AgentConfig(
            name=episode.agent_name, model_name=episode.harbor_model_name, skills=skills, kwargs=episode.agent_kwargs
        ),
        environment=harbor_config.EnvironmentConfig(
            type=episode.environment, extra_docker_compose=[_DOCKER_OVERLAY] if episode.environment == "docker" else []
        ),
        verifier=harbor_config.VerifierConfig(env={"http_proxy": PACKAGE_CACHE_PROXY} if episode.cached else {}),
    )


def _install_system_skill(trial: Trial, agent_name: str, prompt: str) -> None:
    # Private API: the template is read at construction, so it is replaced on the built agent.
    template = getattr(trial.agent, "_prompt_template", None)
    if not isinstance(template, str):
        raise RuntimeError(
            f"harbor connector: agent {agent_name!r} has no prompt template, so "
            f"`{SKILL_DELIVERY_KEY}: system_prompt` cannot reach its model."
        )
    trial.agent._prompt_template = _system_skill_template(template, prompt)


def _install_model(trial: Trial, agent_name: str, model: _AgentModel) -> None:
    # Private API, as `_install_system_skill`: `run` builds its `Chat` over `_llm`, after this.
    if not hasattr(trial.agent, "_llm"):
        raise RuntimeError(f"harbor connector: agent {agent_name!r} holds no `_llm`, so its sends cannot be ours.")
    trial.agent._llm = model


def _chat_message(turn: Mapping[str, Any]) -> ChatMessage:
    role = turn.get("role")
    if role not in ("system", "user", "assistant"):
        raise BackendAnswerError(f"harbor connector: the agent's history holds a {role!r} turn.")
    return {"role": role, "content": str(turn.get("content") or "")}


def _lost_sends() -> int:
    if (line := run_scope().cell_line) is None:
        raise RuntimeError("harbor connector: an agent sends outside a cell's send")
    return line.unread_sends()


class _AgentModel:
    """terminus-2's model (``agent._llm``): each of its sends goes out on the wallet door's client
    (`keyed_client`), admitted, paced and billed there, on the account's own key first."""

    def __init__(self, episode: _Episode) -> None:
        call, limit = episode.call, episode.context_limit
        model, provider = call.model, call.provider
        if not model or not provider or limit is None:
            raise RuntimeError(
                f"harbor connector: a trial reached its agent naming model {model!r} on provider "
                f"{provider!r} with context limit {limit!r}, which `_sent_spend_bound` refuses before a "
                "cell is bought."
            )
        self._client = keyed_client(provider)
        self._episode, self._call, self._model, self._provider = episode, call, model, provider
        self._context_limit = limit
        self.usage: TokenAccount | None = TokenAccount()
        self._answered = 0
        # Each request the provider counted, and its count; each reply it billed, at the bill's tokens or its fewer bytes.
        self._counted: list[tuple[Sequence[ChatMessage], int]] = []
        self._replied: dict[str, int] = {}
        self._cost: float | None = 0.0
        # The answered calls whose usage `usage` lacks; and the cell's lost sends before this attempt.
        self._uncounted, self._lost_before = 0, _lost_sends()
        # A refusal, a halt, or a fault its send budget closed, is raised again on every later call:
        # terminus-2 retries a failed query (`_query_llm`) past the one budget, unsent.
        self._ended: SendRefusedError | FailedSendError | CellHaltedError | None = None

    async def call(
        self,
        prompt: str,
        message_history: Sequence[Mapping[str, Any]] = (),
        # `Chat`'s log path and Responses-API chain id: this wire reads neither, and a panel's
        # `llm_call_kwargs` are refused before a trial (`_DISCARDED_SENDER_KEYS`).
        **_chat: object,
    ) -> Any:
        from harbor.llms.base import ContextLengthExceededError, LLMResponse, OutputLengthExceededError
        from harbor.models.metric.usage_info import UsageInfo

        if self._ended is not None:
            raise self._ended
        call = self._call
        request = ChatRequest(
            [*map(_chat_message, message_history), {"role": "user", "content": prompt}],
            self._model,
            temperature=call.temperature,
            max_tokens=call.max_tokens,
            reasoning_effort=call.reasoning_effort,
            top_p=call.top_p,
            route_order=call.route_order,
        )
        sized = self._sized(request.messages)
        if sized > self._context_limit:
            said = (
                f"harbor task {self._episode.query!r} was stopped: its agent asked to send about {sized} "
                f"input tokens, past the `{_CONTEXT_LIMIT_KEY}: {self._context_limit}` its spend bound was "
                f"sized on (nodes.{AGENT_NODE}.config); nothing was sent."
            )
            # As the provider's own refusal below; with no history to cut, the agent would ask for ever.
            if message_history and (call.model_extra or {}).get("enable_summarize", True):
                raise ContextLengthExceededError(said)
            self._ended = CellHaltedError(said, spent={})
            raise self._ended
        lost = _lost_sends()
        try:
            reply = await self._client.chat(request, label=_AGENT_SEND)
        except ContextOverflowError as exc:
            # terminus-2 summarizes its history on this, and resends.
            raise ContextLengthExceededError(str(exc)) from exc
        except (SendRefusedError, FailedSendError) as exc:
            self._ended = exc
            raise
        except Exception as exc:
            # A refusal before generation bills nothing; a fault past the reply may have, where its send was not lost.
            self._uncounted += not isinstance(exc, UngeneratedRequestError) and _lost_sends() == lost
            raise
        self._answered += 1
        if reply.usage is not None and reply.usage.input:
            self._counted.append((request.messages, reply.usage.input))
            self._replied[reply.content] = min(reply.usage.output, len(reply.content.encode()))
        self.usage = None if self.usage is None or reply.usage is None else self.usage + reply.usage
        self._cost = usd_sum(self._cost, reply.cost_usd)
        self._uncounted += reply.sends[-1].closed_unread
        if reply.finish_reason == "length":
            raise OutputLengthExceededError(
                f"{self._model} stopped at its max_tokens", truncated_response=reply.content
            )
        return LLMResponse(
            content=reply.content,
            reasoning_content=reply.reasoning or None,
            model_name=reply.model,
            # Harbor's own tally, which no bill reads: an unreported cost is its zero.
            usage=UsageInfo(
                prompt_tokens=(usage := reply.usage or TokenAccount()).input,
                completion_tokens=usage.output,
                cache_tokens=usage.cache_read or 0,
                cost_usd=reply.cost_usd or 0.0,
            ),
        )

    def _sized(self, messages: Sequence[ChatMessage]) -> int:
        """The most tokens *messages* can be: what the provider counted of a request they go on from, any of the
        agent's histories, and what was added since: a reply at its bill, any other text in bytes, several to a token."""
        sizes = []
        for sent, counted in [((), 0), *self._counted]:
            shared = sum(1 for _ in takewhile(lambda pair: pair[0] == pair[1], zip(sent, messages, strict=False)))
            billed = [self._replied.get(turn["content"], 0) for turn in messages[shared:]]
            unbilled = [turn for turn, bill in zip(messages[shared:], billed, strict=True) if not bill]
            sizes.append(counted + sum(billed) + send_bound(None, sent=unbilled, max_tokens=None).input_tokens)
        return min(sizes)

    def get_model_context_limit(self) -> int:
        return self._context_limit

    def get_model_output_limit(self) -> int | None:
        return self._call.max_tokens

    @property
    def spent(self) -> TokenAccount | None:
        return self.usage if self._answered else None

    @property
    def unread_sends(self) -> int:
        """This attempt's sends whose usage is not in `usage`: those the account's book holds unanswered, and `_uncounted`."""
        return self._uncounted + _lost_sends() - self._lost_before

    @property
    def cost_usd(self) -> float | None:
        return self._cost if self._answered and not self.unread_sends else None

    @property
    def refused(self) -> FailedSendError | None:
        """The send that ended the episode on what the arm asked of its provider, as its close reads it."""
        ended = self._ended
        return ended if isinstance(ended, FailedSendError) and ended.outcome.failure not in NOT_THE_PROMPT else None

    def failure(self, result: TrialResult) -> tuple[str, ErrorCategory] | None:
        """What ended the episode that was never the prompt's doing, or our own halt; our own refusal raises."""
        if isinstance(ended := self._ended, CellHaltedError):
            return str(ended), ended.category
        if isinstance(ended, SendRefusedError):
            if ended.category not in NOT_THE_PROMPT:
                raise ended
            return str(ended)[:300], ended.category
        if ended is not None and (fault := ended.outcome.failure) in NOT_THE_PROMPT:
            return f"{self._provider}: {ended}"[:300], fault
        if self._client.pushback(self._model) is not None and any(
            kind == "AgentTimeoutError" for kind, _ in _trial_failures(result)
        ):
            return (
                f"the agent ran out of time while {self._provider} held its sends",
                ErrorCategory.PROVIDER_THROTTLED,
            )
        return None


async def _installed_run(trial: Trial, episode: _Episode) -> tuple[TrialResult, TokenAccount | None]:
    # On the wallet's key handed into the container's environment, settled on Harbor's token read.
    model, provider = episode.call.model, episode.call.provider
    if provider is None:
        # No model of ours (`_sent_spend_bound`): no key of ours reaches it, so nothing it sends is.
        result = await trial.run()
        return result, _trial_tokens(result)
    key = sending_key(provider)
    # Private, as `_install_model`: so `config.json` never holds it, and Harbor scrubs its logs.
    trial.agent._extra_env[host_key_attr(provider)] = key.secret.get_secret_value()
    return await container_send(_AGENT_SEND, key, model, provider, trial.run, _trial_tokens)


class _Ran(NamedTuple):
    result: TrialResult
    elapsed_s: float
    usage: TokenAccount | None
    cost_usd: float | None
    failure: tuple[str, ErrorCategory] | None
    unread_sends: int = 0
    refused: FailedSendError | None = None


async def _attempt(episode: _Episode) -> _Ran:
    from harbor.agents.installed.base import BaseInstalledAgent
    from harbor.environments.docker.docker import DockerEnvironment
    from harbor.trial.trial import Trial

    prompt, in_system_prompt = episode.prompt, episode.in_system_prompt
    seamed = episode.declared is not None and episode.declared.model_seam
    model = _AgentModel(episode) if seamed else None
    if episode.cached:
        with machine_step():
            await ensure_package_cache()
    with tempfile.TemporaryDirectory(prefix="pp-skill-") as skill_root:
        skills = [str(_write_skill(Path(skill_root), prompt))] if prompt and not in_system_prompt else []
        # Before `Trial.create`: it builds or pulls the image, which is part of the cell's cost.
        start = time.monotonic()
        trial = await Trial.create(_trial_config(episode, skills))
        installed = isinstance(trial.agent, BaseInstalledAgent)
        if model is not None:
            _install_model(trial, episode.agent_name, model)
        elif episode.declared is None and not installed:
            raise OperatorInputError(
                f"harbor connector: agent {episode.agent_name!r} runs in this process and is "
                "undeclared (`_AGENTS`), so its sends would reach its provider unadmitted."
            )
        if prompt and in_system_prompt:
            _install_system_skill(trial, episode.agent_name, prompt)
        if isinstance(trial.agent_environment, DockerEnvironment):
            with machine_step():
                await _reuse_task_image(trial.agent_environment, episode.tools, proxied=episode.cached)
        if installed:
            result, usage = await _installed_run(trial, episode)
            failure = _provider_failure(result, episode.call.provider)
            return _Ran(result, time.monotonic() - start, usage, None, failure)
        result = await trial.run()
        elapsed = time.monotonic() - start
        if model is None:
            return _Ran(result, elapsed, None, None, None)
        failure = model.failure(result)
        return _Ran(result, elapsed, model.spent, model.cost_usd, failure, model.unread_sends, model.refused)


async def _run_episode(episode: _Episode) -> tuple[TrialResult, float, dict[str, dict[str, object]]]:
    # Discarded attempts included: a retried episode still ran the agent.
    attempts: list[dict[str, StepUsage]] = []
    sends = CellSends(episode.query, drawn_budget())
    budget = sends.budget
    while True:
        try:
            ran = await _attempt(episode)
        except CellInfrastructureError as exc:
            cause, category = str(exc), exc.category
        except Exception as exc:
            # Harbor raises its harness's fault untyped (`Trial.create`): typed here, at its door.
            if (fault := _harness_fault(kind := type(exc).__name__, f"{kind}: {exc}")) is None:
                raise
            cause, category = fault
        else:
            result, elapsed = ran.result, ran.elapsed_s
            attempts.append(_step_tokens(ran.usage, ran.cost_usd, ran.unread_sends, episode))
            if ran.refused is not None:
                ran.refused.spent = _sum_spend(attempts)
                raise ran.refused
            if (failure := ran.failure or _infrastructure_failure(result)) is None:
                break
            cause, category = failure
        forget_package_cache()
        what = f"harbor task {episode.query!r} measured the infrastructure"
        wait = (
            budget.resend_wait(what, cause, base_s=_INFRA_BACKOFF_S) if category is ErrorCategory.CONNECTION else None
        )
        if wait is None:
            # A halt is the cell's own end, in its own words: no fault of the infrastructure.
            blamed = f"{what}, not the agent, on attempt {budget.attempt}/{budget.attempts}: {cause}"
            raise cell_failure(
                cause if category is ErrorCategory.HALTED else blamed, category, spent=_sum_spend(attempts)
            )
        sends.warn("infrastructure", wait_s=wait, resending=True, detail=cause, error_class=category.value)
        # Never `held_wait`: the machine, not a provider, held this one, so no throttle stall.
        await asyncio.sleep(wait)
    return result, elapsed, _sum_spend(attempts)


def _reward(result: TrialResult, episode: _Episode, bill: dict[str, dict[str, object]]) -> float | int:
    if unscoreable := _unscoreable_step(result):
        raise CellUnscoreableError(f"harbor task {episode.query!r}: {unscoreable}.", spent=bill)
    rewards = result.verifier_result.rewards if result.verifier_result else None
    reward = (rewards or {}).get(episode.reward_key)
    if reward is None:
        raise CellUnscoreableError(
            f"harbor task {episode.query!r} produced no reward under key {episode.reward_key!r} "
            f"(rewards={rewards}); the episode is unscoreable, not a zero.",
            spent=bill,
        )
    return cast("float | int", reward)


def _skill_arrival(result: TrialResult, episode: _Episode) -> float | None:
    prompt, in_system_prompt = episode.prompt, episode.in_system_prompt
    # No prompt, no artifact: `0.0` would report declining a file that was never written.
    opened = (
        None if not prompt else _skill_in_first_request(result, prompt) if in_system_prompt else _skill_opened(result)
    )
    if opened is not None and not opened:
        # A warning, not a discount: the term is constant when healthy, uniform across arms if not.
        logger.warning(
            "harbor connector: %r measured a NO-SKILL episode — the candidate's prompt "
            "reached the model not at all, so a round of these cannot separate arms on it. %s",
            episode.query,
            "The first request did not carry it: `_system_skill_template` no longer reaches terminus-2's template."
            if in_system_prompt
            else f"The agent never opened it: check the frontmatter parses (`_write_skill`) "
            f"and that {SKILL_FILENAME} is present in the container.",
        )
    return opened


def _episode_data(
    result: TrialResult, episode: _Episode, reward: float | int, attempt_s: float, bill: dict[str, dict[str, object]]
) -> dict[str, Any]:
    turns = _turns(result)
    data: dict[str, Any] = {
        REWARD_KEY: float(reward),
        "terminal_node": AGENT_NODE,
        "step_tokens": bill,
        "reasoning_trace": _digest(result, episode.query, reward, turns),
        ANSWER_KEY: _answer(result),
    }
    if turns:
        data["turns"] = turns
    if note := _outcome_note(result):
        data["outcome_note"] = note
    if phases := _phase_timings(result, attempt_s):
        data["step_phases"] = phases
    if (opened := _skill_arrival(result, episode)) is not None:
        data[SKILL_KEY] = opened
    data.update(_step_rewards(result))
    return data


async def _in_process_run(
    workload: InProcessWorkload, sample: Sample, payload: dict[str, Any], _pairs: object
) -> dict[str, Any]:
    episode = _episode(workload, sample, payload)
    result, attempt_s, bill = await _run_episode(episode)
    reward = _reward(result, episode, bill)
    if (fault := _layout_fault(result, episode.agent_logs)) is not None:
        import harbor

        # The install's fault, on every cell alike: it stops the run, charged to no arm.
        raise BackendAnswerError(
            f"harbor task {episode.query!r} scored with {fault}: Harbor {harbor.__version__} is installed, "
            f"and this connector reads a trial as series {EXPECTED_HARBOR_SERIES} lays it out."
        )
    return {"data": _episode_data(result, episode, reward, attempt_s, bill)}


# The template layers a `harbor_tasks` source lays into each task directory, a later file replacing one.
_PANEL_TEMPLATES = PACKAGE_ROOT / "assets" / "panels"
# A template file named with this field is laid once per document.
_PER_DOCUMENT = "{n}"


def _doc(i: int, d: dict[str, Any]) -> tuple[str, str]:
    title = str(d.get("title") or "").strip()
    return (f"[{i}] {title}" if title else f"[{i}]"), str(d.get("text") or "").strip()


def _field_text(value: object) -> str:
    """A row's value as a task file reads it: a Responses message list as its messages' text (each
    a non-user one headed by its role), a string stripped, anything else its JSON."""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list) and value and all(isinstance(m, dict) and "role" in m for m in value):
        said = []
        for message in value:
            content = message.get("content")
            parts = content if isinstance(content, list) else [{"text": content}]
            text = "".join(str(p.get("text") or "") for p in parts if isinstance(p, dict)).strip()
            said.append(text if message["role"] == "user" else f"[{message['role']}]\n{text}")
        return "\n\n".join(said)
    return json.dumps(value, ensure_ascii=False)


def _template(layers: list[str]) -> dict[str, str]:
    files: dict[str, str] = {}
    for layer in layers:
        root = _PANEL_TEMPLATES / layer
        if not root.is_dir():
            raise ValueError(f"no panel template layer {layer!r} under {_PANEL_TEMPLATES}")
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            files[path.relative_to(root).as_posix()] = path.read_bytes().decode("utf-8")
    return files


def _write(path: Path, text: str) -> None:
    # Bytes, so a task's files are LF on every machine: they are what the task image hashes.
    write_bytes(path, text.encode("utf-8"))


def _laid_task(template: dict[str, str], fields: dict[str, str], docs: list[dict[str, Any]]) -> dict[str, str]:
    """A task's files, by path, the template formatted over the row's fields."""
    pages = [_doc(i, d) for i, d in enumerate(docs, start=1)]
    fields = {**fields, "documents": "\n\n".join(f"{head}\n{text}" if text else head for head, text in pages)}
    laid: dict[str, str] = {}
    for rel, text in template.items():
        if _PER_DOCUMENT not in rel:
            laid[rel] = text.format_map(fields)
            continue
        for i, (head, body) in enumerate(pages, start=1):
            page = {**fields, "n": f"{i:02d}", "document": f"{head}\n\n{body}" if body else head}
            laid[rel.format_map(page)] = text.format_map(page)
    return laid


def _panel_yaml(src: Source, tasks: list[dict[str, str]], dropped: list[int]) -> str:
    """Paths are relative to this file, since a task's pin enters its sample key (`_task_pin`).
    *dropped* is filed in its header: a source row no task was built from is said, never lost."""
    read = f"path={src['path']}" if "path" in src.params else f"config={src.get('config')} split={src['split']}"
    header = [
        "# BUILT from the definition's `source:` — rebuilt whole, never hand-edited.",
        f"# {src.kind.value} {src.repo} {read} revision={src.rev}",
        *([f"# rows holding no documents, built into no task: {dropped}"] if dropped else []),
        "",
    ]
    keys = ("id", "path", "digest", "question", "answer")
    panel = {
        "reward_key": "reward",
        # NO `kwargs:`: `pipeline.nodes.agent.config` is laid over it, always.
        "agent": {"name": str(src["agent"]), "environment": str(src["environment"])},
        "tasks": [{key: t[key] for key in keys if key in t} for t in tasks],
    }
    # The one YAML writer: a question may hold any character, an emoji's astral code points included.
    return "\n".join(header) + "\n" + yaml_text(panel)


def _harbor_tasks(src: Source, out_dir: Path) -> None:
    """A source's rows as a panel of task directories, each laid from the `template` layers and
    formatted over `{row}` (the row's JSON), the `values` the source names, and each template field
    `fields` maps to a dotted row path (`_field_text`), run by the `agent` in the `environment` the
    source names; a `stratum` cuts the rows first (`stratified`), the held tail where `cut: held`. Of the fields, `question` is the
    panel's; `answer`, where mapped, its gold (none: a verifier grades); `documents`, where mapped, a
    list of ``{title, text}`` laid per document, a row holding none built into no task (a hub row may
    carry what no definition here may: SealQA's per-row `canary` GUID)."""
    template = _template(list(src["template"]))
    paths: dict[str, str] = dict(src["fields"])
    tasks_root = out_dir / "tasks"
    # Read before the panel standing is deleted: a hub that fails leaves it be.
    rows = source_rows(src)
    if "stratum" in src.params:
        rows = stratified(rows, src, held=held_cut(src), seed=BANK_SEED)
    # Rebuilt whole rather than merged into: a stale directory is a task Harbor still runs.
    rmtree_robust(tasks_root)
    tasks: list[dict[str, str]] = []
    dropped: list[int] = []
    for i, row in enumerate(rows):
        docs = cast(list[dict[str, Any]], row_value(row, paths["documents"]) or []) if "documents" in paths else []
        if "documents" in paths and not docs:
            dropped.append(i)
            continue
        fields = {
            **{key: str(value) for key, value in (src.get("values") or {}).items()},
            **{key: _field_text(row_value(row, path)) for key, path in paths.items() if key != "documents"},
            "row": json.dumps(row, ensure_ascii=False),
        }
        task_dir = tasks_root / f"{src['task_prefix']}-{i:03d}"
        laid = _laid_task(template, fields, docs)
        for rel, text in laid.items():
            _write(task_dir / rel, text)
        task = {
            "id": task_dir.name,
            "path": task_dir.relative_to(out_dir).as_posix(),
            # What `_task_pin` pins: a template edit is another task.
            "digest": stable_hash(laid),
            "question": fields["question"],
        }
        tasks.append(task | ({"answer": fields["answer"]} if "answer" in paths else {}))
    _write(out_dir / MATERIALIZED_PANEL_FILE, _panel_yaml(src, tasks, dropped))


CONNECTOR = Connector(
    name="harbor",
    execution="in_process",
    wire_adapter=harbor_wire_adapter,
    cell_envelope_s=cell_envelope_of(_CELL_ENVELOPE_S),
    sent_spend_bound=_sent_spend_bound,
    cells_priced=True,
    sent_keys=lambda _node: {**dict.fromkeys(("provider", "model", *_SEND_KEYS)), "route_order": GATEWAYS},
    holds_own_sends=True,
    extract_experiment=_extract_experiment,
    experiment_model=HarborPanel,
    in_process_run=_in_process_run,
    extra=Extra.HARBOR,
    preflight=_preflight,
    expected_revision=EXPECTED_HARBOR_SERIES,
    version_check=_version_check,
    identity_config=_identity_config,
    resolve_experiment=_resolve_experiment,
    pin_roster=pin_roster,
    panel_recipes={
        "harbor_tasks": PanelRecipe(
            _harbor_tasks,
            lambda src: _template(list(src["template"])),
            Recipe(("agent", "environment", "template", "fields", "task_prefix"), fetches=True),
        )
    },
    measured_unit="cell",
    two_valued_observations=lambda panel: frozenset(
        {REWARD_KEY} if isinstance(panel, HarborPanel) and panel.binary_reward else ()
    ),
    prompt_delivery=_prompt_delivery,
    prompt_body_max_lines=SKILL_FILE_MAX_LINES - len(_SKILL_HEAD),
    # Each cell holds a container: the ceiling is the MACHINE's, shared by every run on it.
    max_cells_in_flight=5,
    cell_attempts=_CELL_ATTEMPTS,
    cells_hold_the_machine=True,
    compose_overlay=_DOCKER_OVERLAY,
    package_cache_scopes=PACKAGE_CACHE_SCOPES,
    # Per-step rewards are not required: a single-step task emits none.
    required_observation_keys=(REWARD_KEY, SKILL_KEY),
    answer_key=ANSWER_KEY,
)
