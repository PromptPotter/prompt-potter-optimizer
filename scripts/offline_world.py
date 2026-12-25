"""The offline world: every network edge a run reaches, answered in-process — the optimizer
LLM's wire and the backend's. The offline run (``scripts/offline_run.py``) and the test journeys
run inside this one world; what it fakes and why: ``docs/developer/offline-run.md``."""

import asyncio
import contextlib
import contextvars
import enum
import functools
import hashlib
import inspect
import io
import itertools
import json
import random
import re
import signal
import socket
import sys
import threading
import urllib.error
import urllib.request
import weakref
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, NamedTuple
from urllib.parse import urlsplit

import httpx
from pydantic import SecretStr

from promptpotter.application.jobs import spawning

# Its registries complete as it imports: the manifests `optimizer` renders read them.
from promptpotter.application.maintenance import landing
from promptpotter.application.optimizer_contract import llm_nodes
from promptpotter.application.optimizer_manifest import bench_choice, optimizer_names, running_prompt, select_optimizer
from promptpotter.application.optimizers.rewrite import ReplyForm, Rewrite
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.config.paths import home_from_env
from promptpotter.config.settings import settings
from promptpotter.connectors import termnorm
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.pipeline_overlay import normalize_model_id
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import SCHEMA_RENAME_PARAM, reply_slot
from promptpotter.infrastructure import backend as engine_backend
from promptpotter.infrastructure import heartbeat
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import send_pacing
from promptpotter.infrastructure.llm.pricing import BUNDLED_PATH, UPSTREAM_URL, RatesFile, compute_usd
from promptpotter.infrastructure.llm.registry import default_routes, keyed_specs, openai_compat_spec, providers
from promptpotter.infrastructure.llm.spend_book import SpendBook, bound_book
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.io import Listening, Signature, file_sig
from promptpotter.infrastructure.store.root import Root

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence

    from promptpotter.application.optimizer_manifest import ManifestSelection
    from promptpotter.domain.bank import Sample
    from promptpotter.infrastructure.store.stores import Stores

# What the world answers, by version: an edit to an edge's answer that moves a straight run's or the nested
# L4 leg's decisions or requests bumps it, so a trace names its world. No key reads it: a bump only drops
# the held fingerprints for recomputing (`offline_run.py::behaviour_keys`).
WORLD = "6"
NOT_A_KEY = "offline-run-not-a-key"
PROVIDER_KEYS = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY")
LABELS = ("TRUE", "FALSE", "Uncertain")
# Past the origin's panel, inside the first round's walk; no cell lands from it until the run reads the pause
# its SIGINT asked (`FakeBackend.matches`).
INTERRUPT_AT_CELL = 25
# One row in this many, by its query's draw, answers each form a judge reads apart (`FakeBackend.read_apart`).
READ_APART_EVERY = 12
MARKER = re.compile(r"Variant ([\w.]+):")
# A text this world wrote, whole (`_variant`), wherever a prompt shows it.
WRITTEN = re.compile(r"Variant [\w.]+: [^.]*\.")
# The round a structured call's prompt names (potter's `budget_state` panel), at a line's head: a row's text is
# fenced or indented, so an L4 outer quoting an inner run's prompt names no second one.
ROUND_NAMED = re.compile(r"^ROUND (\d+)\b", re.MULTILINE)
# The STAND ON panel's row for the line's own arm, then an arm it offers a fork: its label, its level and the
# line's on the cells both hold.
STANDS = re.compile(r"^  (C\d+\.\d+): the arm the line stands on$", re.MULTILINE)
STAND_ON = re.compile(r"^  (C\d+\.\d+): (\d+)% against (\d+)%", re.MULTILINE)
# The layers whose reply the world scripts by round (`ByCallIdentity._shape`), each prompt naming its own.
SCRIPTED = ("l1_generate", "l1_critique", "l2_context", "l3_plan")


def draw(*parts: object) -> int:
    """The same integer for the same parts, in every process: the world's only randomness."""
    return int.from_bytes(hashlib.sha256("\x1f".join(map(str, parts)).encode()).digest()[:8], "big")


def shown_text(prompt: str, locus: str) -> str:
    """A field's first paragraph under L1's CURRENT PROMPTS, as a model copies an anchor; empty
    where the field renders none, which anchors the empty field whole."""
    head = f"\n[{locus}]\n"
    shown = prompt.find(head, max(prompt.find("CURRENT PROMPTS"), 0))
    if shown < 0:
        return ""
    return prompt[shown + len(head) :].split("\n\n", 1)[0]


# The world's own usage: priced as it leaves the wire (`_wire`), off its model and these tokens: on
# OpenRouter at its own listing's price (`OPENROUTER_RATE`), as OpenRouter reports what it billed;
# elsewhere by the rate table the production meter reads, and where that lists no (provider, model)
# pair it reports no cost, as a provider that bills none does, and the call reads unpriced.
USAGE: dict[str, Any] = {
    "prompt_tokens": 1000,
    "completion_tokens": 200,
    "total_tokens": 1200,
    # The parts a provider breaks out, reported as it reports them: a zero is a reported zero.
    "prompt_tokens_details": {"cached_tokens": 0, "cache_write_tokens": 0},
    "completion_tokens_details": {"reasoning_tokens": 0},
}
# What each host the world's OpenRouter lists charges a token in and out, held once: its listing's
# price (`openrouter_endpoints`) and its bill (`_openrouter_bill`), neither read through production.
OPENROUTER_RATE = (1e-7, 4e-7)


def completion(
    content: str,
    *,
    model: str,
    id: str = "offline",
    usage: dict[str, Any] | None = USAGE,
    usd: float | None = None,
    finish_reason: str = "stop",
) -> dict[str, Any]:
    """A `chat.completion` as an OpenAI-compatible provider sends it; *usage* None reports none,
    *usd* is the cost the gateway bills it, the world's door for a price a fact states,
    *finish_reason* the stop the provider names."""
    if usd is not None:
        usage = (usage or USAGE) | {"cost": usd}
    return {
        "id": id,
        "object": "chat.completion",
        "created": 0,
        "model": model,
        "provider": "OfflineHost",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": finish_reason}],
        **({"usage": usage} if usage is not None else {}),
    }


type Said = str | dict[str, Any] | httpx.Response
# The one provider wire the world answers: a text is sent back as a completion.
LLM_WIRE = "/chat/completions"


# A cut reply's usage: a part of a call that differs in tokens and dollars from the re-ask that heals it.
CUT_USAGE: dict[str, Any] = USAGE | {"prompt_tokens": 500, "completion_tokens": 100, "total_tokens": 600}
CUT_USD = 0.0001


class Heal(enum.StrEnum):
    """An invalid answer, by the rung of the client's ladder it sends a structured call to: a
    schema repair, a clean re-ask, or a refusal whose generation the client salvages. A text call
    climbs none: noncompliant is out of its form."""

    NONCOMPLIANT = "noncompliant"
    EMPTY = "empty"
    REFUSED = "refused"
    # A reply stopped at its ceiling (`length`) or on a provider `error`: a prefix, or the whole answer.
    LENGTH = "length"
    ERROR_CUT = "error_cut"
    ERROR = "error"


def invalid(heal: Heal, valid: str, *, model: str) -> dict[str, Any] | httpx.Response:
    """*valid* is the answer the call heals to; a refusal carries it, a cut reply its prefix."""
    match heal:
        case Heal.NONCOMPLIANT:
            return completion(json.dumps({"offline": "an answer its schema rejects"}), model=model)
        case Heal.EMPTY:
            return completion("", model=model)
        case Heal.REFUSED:
            error = {
                "message": "offline: json_validate_failed",
                "code": "json_validate_failed",
                "failed_generation": valid,
            }
            return httpx.Response(400, json={"error": error})
        case Heal.LENGTH:
            return completion(valid[:-1], model=model, usage=CUT_USAGE, usd=CUT_USD, finish_reason="length")
        case Heal.ERROR_CUT:
            return completion(valid[:-1], model=model, usage=CUT_USAGE, usd=CUT_USD, finish_reason="error")
        case Heal.ERROR:
            return completion(valid, model=model, usage=CUT_USAGE, usd=CUT_USD, finish_reason="error")


class FakeLLM:
    """The LLM edge: every provider's `LLM_WIRE`, every body it is sent kept in `sent`, every cost
    it reports in `billed`, keyed by the ledger its run scope's book meters.

    *says* is the policy: a text, a whole reply, or a response carrying a status — sync or async,
    and it may raise what a wire raises (an `httpx` transport error, an `OSError`). Anything else
    it raises is the harness's own bug, a `PolicyFault` no handler of a refused call takes.
    *openrouter_reports*: whether an OpenRouter send reports its cost, as the gateway does; off,
    it reports its tokens alone, as a metered account nothing prices."""

    def __init__(
        self, says: Callable[[dict[str, Any]], Said | Awaitable[Said]], *, openrouter_reports: bool = True
    ) -> None:
        self.says = says
        self.openrouter_reports = openrouter_reports
        self.sent: list[dict[str, Any]] = []
        self.billed: list[tuple[Path | None, float]] = []

    def reply(
        self, request: httpx.Request, body: dict[str, Any], hosts: Mapping[str, dict[str, Any]]
    ) -> httpx.Response | Awaitable[httpx.Response]:
        """*hosts*: the router's OpenRouter listings, the one an OpenRouter send is billed off."""
        self.sent.append(body)
        with _policy_faults():
            said = self.says(body)
            if not inspect.isawaitable(said):
                return self._wire(request, body, said, hosts)
        pending = said

        async def landed() -> httpx.Response:
            with _policy_faults():
                return self._wire(request, body, await pending, hosts)

        return landed()

    def _wire(
        self, request: httpx.Request, body: dict[str, Any], said: Said, hosts: Mapping[str, dict[str, Any]]
    ) -> httpx.Response:
        if isinstance(said, httpx.Response):
            return said
        if isinstance(said, str):
            said = completion(said, model=body["model"])
        usage = said.get("usage")
        if usage is USAGE:
            usd = _priced(request, said["model"], body, hosts, reports=self.openrouter_reports)
        else:
            # A cost the reply states (`completion(usd=)`) is billed as it says.
            usd = (usage or {}).get("cost")
        if usd is not None:
            book = run_scope().book
            # The ledger the bill lands on: its book's root's, which a nested run spends under.
            payer = book.root().metered_on if isinstance(book, SpendBook) else None
            self.billed.append((payer, usd))
            said = said | {"usage": (usage or {}) | {"cost": usd}}
        return _json(200, said, request)


def throttled_once(
    says: Callable[[dict[str, Any]], Said | Awaitable[Said]], throttled: list[str]
) -> Callable[[dict[str, Any]], Said | Awaitable[Said]]:
    """*says*, its first send answered a 429 the provider asks no wait for: its sender, named into
    *throttled* (`_asker`), holds one cooldown and eases on the resend."""
    held = [httpx.Response(429, headers={"Retry-After": "0"}, json={"error": {"message": "offline: throttled"}})]

    def said(body: dict[str, Any]) -> Said | Awaitable[Said]:
        if not held:
            return says(body)
        throttled.append(_asker())
        return held.pop()

    return said


class PolicyFault(BaseException):
    """A fault in the world's policy: past every `except Exception`, out of the scenario."""


@contextlib.contextmanager
def _policy_faults() -> Iterator[None]:
    try:
        yield
    except httpx.RequestError, OSError:
        raise
    except Exception as fault:
        raise PolicyFault(repr(fault)) from fault


def _priced(
    request: httpx.Request, model: str, body: dict[str, Any], hosts: Mapping[str, dict[str, Any]], *, reports: bool
) -> float | None:
    """What `USAGE` costs on *model* on the provider whose wire *request* is: production's rate
    table, or on OpenRouter, where it *reports* a cost, the world's own bill for *body*."""
    host = urlsplit(str(request.url)).netloc
    provider = next(
        (
            p
            for p in providers()
            if (spec := openai_compat_spec(p)) is not None and urlsplit(spec.base_url).netloc == host
        ),
        None,
    )
    if provider == "openrouter":
        listing = hosts.get(model) or openrouter_endpoints(model)
        return _openrouter_bill(body, listing) if reports else None
    return compute_usd(home_from_env(), model, USAGE["prompt_tokens"], USAGE["completion_tokens"], provider=provider)


def _openrouter_bill(body: dict[str, Any], listing: dict[str, Any]) -> float | None:
    """`USAGE` at `OPENROUTER_RATE` where *listing* names a host *body*'s pin admits, by OpenRouter's
    matching (a bare slug admits each of its tags, a tagged one only itself); none where none does."""
    pinned = tuple(body.get("provider", {}).get("order", ()))
    tags = [endpoint["tag"] for endpoint in listing["data"]["endpoints"]]
    if not any(not pinned or any(t == p or t.startswith(f"{p}/") for p in pinned) for t in tags):
        return None
    per_in, per_out = OPENROUTER_RATE
    prompt: int = USAGE["prompt_tokens"]
    completed: int = USAGE["completion_tokens"]
    return prompt * per_in + completed * per_out


def _json(status: int, payload: Any, request: httpx.Request) -> httpx.Response:
    return httpx.Response(
        status, content=json.dumps(payload).encode(), headers={"content-type": "application/json"}, request=request
    )


LLM_ONLY_NODE: dict[str, Any] = {
    "type": "llm",
    "runtime": "backend",
    "node_role": "ranker",
    "description": "Generic LLM call (offline TermNorm).",
    "prompt_info": {
        "family": "llm_only",
        "template_variables": [],
        "fields": list(PROMPT_FIELDS),
        "description": "offline",
    },
    "config": {
        "provider": "groq",
        "model": "openai/gpt-oss-120b",
        "temperature": 0.0,
        "max_tokens": 8192,
        "input_bytes": 31000,
        "max_price": None,
        "reasoning_effort": "medium",
    },
    "optimizer": {
        "param_keys": ["provider", "model", "temperature", "max_tokens", "reasoning_effort", *PROMPT_FIELDS],
        "param_allowed_values": {
            "provider": ["openai", "groq", "openrouter"],
            "reasoning_effort": ["none", "default", "low", "medium", "high"],
        },
        "observation_name": "llm_only",
        "observation_mappings": [{"pipeline_key": "final_ranking", "output_field": "final_ranking", "is_llm": True}],
    },
    "spend_bound": {"kind": "llm", "attempts": 3, "input_bytes": 31000, "max_tokens": 8192},
}
# The web search a world whose cells bill one declares (`FakeBackend.searches`), first on the chain: a promptless
# tool no draw reads, so `llm_only` stays the last node a cell runs, the one scoring reads.
WEB_SEARCH_NODE: dict[str, Any] = {
    "type": "tool",
    "runtime": "backend",
    "description": "Web search (offline TermNorm).",
    "spend_bound": {"kind": "web", "queries": 1, "usd_per_query": 0.01},
}


def prompt_node(name: str, start: Mapping[str, str]) -> dict[str, Any]:
    """A node a test declares, served as `llm_only` is: its prompt fields, each starting as *start*."""
    fields = list(start)
    return LLM_ONLY_NODE | {
        "prompt_info": {
            **LLM_ONLY_NODE["prompt_info"],
            "family": name,
            "fields": fields,
            "rewrite_field": fields[0],
            "start": dict(start),
        },
        "optimizer": {
            **LLM_ONLY_NODE["optimizer"],
            "param_keys": [*(k for k in LLM_ONLY_NODE["optimizer"]["param_keys"] if k not in PROMPT_FIELDS), *fields],
            "observation_name": name,
        },
    }


# What the rebase leg's L2 steers L1 onto (`optimizer_contract.py::Steer`): no other leg's L2 steers.
L2_STEER = {"temperature": 0.5}
# The rebase leg's graph: `llm_only` offering the rename lever, which its L2 unlocks for the fork's
# L1 (`escalation.py::rebase_request`); no other leg's graph offers it.
RENAMING_NODE = LLM_ONLY_NODE | {
    "optimizer": {
        **LLM_ONLY_NODE["optimizer"],
        "param_keys": [*LLM_ONLY_NODE["optimizer"]["param_keys"], SCHEMA_RENAME_PARAM],
        "param_types": {SCHEMA_RENAME_PARAM: "object"},
    }
}
LISTED = 15

WORDS = [
    "premise", "claim", "negation", "quantifier", "conditional", "chain", "derive", "verify",
    "contrapositive", "modus", "ponens", "tollens", "entail", "contradict", "universal", "scope",
    "track", "rewrite", "restate", "isolate", "compare", "check", "each", "step", "atoms", "map",
    "literals", "resolve", "disjunction", "conjunction", "implication", "assume", "refute",
    "confirm", "consistent", "evidence", "symbol", "table", "audit", "trace", "backward", "goal",
    "lemma", "case", "split", "exhaust", "enumerate", "count", "parity", "order", "strict",
    "commit", "label", "decide", "final", "answer", "stated", "facts", "closed", "open", "proven",
]  # fmt: skip


_ROW_MARK = re.compile(r"\[#(\d+)\]")


def _marks(text: str) -> list[int]:
    return list(dict.fromkeys(int(m) for m in _ROW_MARK.findall(text)))


_AXIS_MENU = re.compile(r"(?:EXACTLY one of|VERBATIM from): (.+)")
# A cited panel, by the heading it opens on: the framing where the prompt renders one, else the tally.
FRAMING = "TASK CONTEXT:\n"
TALLY = "ANSWER DISTRIBUTION ("


def _axis_menu(prompt: str) -> list[str]:
    """Empty where an L4 arm rewrote the instruction stating it away."""
    if (menu := _AXIS_MENU.search(prompt)) is None:
        return []
    return menu.group(1).split(". ", 1)[0].removesuffix(".").split(", ")


def _variant(tag: str, rng: random.Random) -> str:
    return f"Variant {tag}: " + " ".join(rng.sample(WORDS, 18)) + "."


class SchemaFiller:
    def __init__(self, schema: dict[str, Any], *, node: str, call: str) -> None:
        self.node = node
        self.call = call
        self.defs: dict[str, Any] = {**schema.get("$defs", {}), **schema.get("definitions", {})}

    def resolve(self, s: dict[str, Any]) -> dict[str, Any]:
        while "$ref" in s:
            ref = self.defs[s["$ref"].split("/")[-1]]
            s = {**ref, **{k: v for k, v in s.items() if k != "$ref"}}
        if "allOf" in s and len(s["allOf"]) == 1:
            s = {**self.resolve(s["allOf"][0]), **{k: v for k, v in s.items() if k != "allOf"}}
        return s

    def said(self, s: dict[str, Any]) -> dict[str, Any]:
        """A nullable schema's other arm: what a model with something to say writes."""
        s = self.resolve(s)
        return next((self.resolve(o) for o in s.get("anyOf", ()) if o.get("type") != "null"), s)

    def fill(self, s: dict[str, Any], path: tuple[str, ...]) -> Any:
        s = self.resolve(s)
        if "const" in s:
            return s["const"]
        if "enum" in s:
            return s["enum"][0]
        for key in ("anyOf", "oneOf"):
            if key in s:
                opts = [self.resolve(o) for o in s[key]]
                # As a model with nothing to say: a nullable property is left unsaid.
                if any(o.get("type") == "null" for o in opts):
                    return None
                return self.fill(opts[0], path)
        t = s.get("type")
        if isinstance(t, list):
            t = next(x for x in t if x != "null")
        if t == "object" or (t is None and "properties" in s):
            props = s.get("properties", {})
            return {n: self.fill(props.get(n, {}), (*path, n)) for n in s.get("required", [])}
        if t == "array":
            items = s.get("items", {})
            return [self.fill(items, (*path, str(i))) for i in range(s.get("minItems", 0))]
        if t == "string":
            text = f"{'.'.join(path) or 'value'} {self.node} {self.call}".ljust(s.get("minLength", 0), "x")
            return text[: s["maxLength"]] if "maxLength" in s else text
        if t == "integer":
            return int(s.get("minimum", 0))
        if t == "number":
            return float(s.get("minimum", 0.0))
        if t == "boolean":
            return False
        return None


def _recombine(obj: dict[str, Any], props: dict[str, Any], filler: SchemaFiller, call: str) -> None:
    """Where the slot is offered, as many children as it takes, each the next main given one locus
    by the next donor apart from it."""
    if "recombinations" not in props:
        return
    slot = filler.said(props["recombinations"])
    spec = filler.resolve(slot["items"])["properties"]
    mains = filler.resolve(spec["main"])["enum"]
    ids = filler.resolve(spec["donor"])["enum"]
    loci = filler.resolve(spec["from_donor"]["items"])["enum"]
    children = []
    for i in range(slot["maxItems"]):
        main = mains[i % len(mains)]
        donors = [d for d in ids if d != main]
        children.append(
            {
                "main": main,
                "donor": donors[i % len(donors)],
                "from_donor": [loci[i % len(loci)]],
                "changes_description": f"Recombine (call {call}, child {i}).",
            }
        )
    obj["recombinations"] = children


def _fork(fire: str, prompt: str) -> dict[str, Any]:
    """A layer's fork: onto a later arm the STAND ON panel reads level with the line's, so behind its tip and never
    back; else where the engine picks, for the unlock."""
    line = STANDS.search(prompt)
    level = next((m[1] for m in STAND_ON.finditer(prompt) if line and m[2] == m[3] and m[1] > line[1]), "")
    why = f"{level} reads level with the pick" if level else "the stall is the output schema's names"
    return {"reason": f"{fire}: {why}.", "stand_on": level, "unlock_schema_field_rename": not level}


def inner_cell(stores: Stores, hop: CycleHop) -> str:
    """An L4 cell's inner campaign at *hop* by its seat's benchmark and `run_seed` and the arm laid
    into its overlay, so two seats of one arm never share it, never by its id, which hashes the code."""
    at = stores.campaigns.campaign_cycle(hop)
    config = cycle_config(stores, at).config
    overlay = {node: dict(o.config) for node, o in sorted(config.optimization.nodes.items())}
    seat = [at.campaign.dataset_name, config.run_seed, overlay]
    held = json.dumps(seat, sort_keys=True, default=str)
    return hashlib.sha256(held.encode()).hexdigest()[:8]


def inner_asker() -> tuple[Stores, CycleHop] | None:
    """The L4 cell's inner cycle asking now, the one whose ledger its run binds
    (`<cycle dir>/.runtime/cycle_events.jsonl`); ``None`` for the run's own call."""
    if (book := bound_book()) is None or book.enclosing is None:
        return None
    ledger, stores = run_scope().ledger, account_stores("an inner run's cell")
    assert isinstance(ledger, CycleEventLog), "an inner run binds its ledger"
    cycle = ledger.path.parents[1]
    return stores, CycleHop(campaign_id=cycle.parents[1].name, cycle_id=cycle.name)


def _asker() -> str:
    """Empty for the run's own call; an L4 cell's inner campaign by its `inner_cell`."""
    asking = inner_asker()
    return "" if asking is None else inner_cell(*asking)


class ByCallIdentity:
    """The offline run's `FakeLLM` policy: an answer follows what the REQUEST asks (its node, and the round
    its prompt names or the seed it sends), never who asked, how often, in what order or in what words, so
    two askers of one request read one reply, as off a bank. Each request is kept in *capture* (none: kept
    nowhere). *rebasing*, L2 answers a fork alone where one is offered (`_fork`), else steers L1, and
    every replan proposes a fork beside its plan.
    *crossing*, every variant rewrites a second field, so any two arms differ on two loci a crossover swaps."""

    def __init__(
        self, capture: Path | None, templates: Mapping[str, Asked], *, rebasing: bool = False, crossing: bool = False
    ) -> None:
        self.capture = capture
        self.templates = templates
        self.rebasing = rebasing
        self.crossing = crossing
        self.prefixes = {node: asked.template.split("{{")[0] for node, asked in templates.items()}
        # Each grader laid as a row (`grading`), its rubric read with a group a slot.
        self.graders: dict[str, re.Pattern[str]] = {}
        # What each grader answers, drawn by its call: a rubric's letter (`graders.yaml`), "A" being CORRECT, a reply
        # naming two letters, which first-match and last-match read apart, or a word.
        self.grader_replies: dict[str, tuple[str, ...]] = {}
        # When a (grader, call) lands, in loop turns (`_lands`), and whether its provider refuses it.
        self.grader_lag: Callable[[str, str], int] = lambda _grader, _call: 0
        self.grader_fails: Callable[[str, str], bool] = lambda _grader, _call: False
        # A structured call's node, by the reply model its member declares: its wire names that model alone,
        # and an L4 cell's inner campaign sends under a manifest this run's templates do not hold.
        self.layers = {m.response_model.__name__: n for n, m in llm_nodes().items() if m.response_model}
        self.calls: dict[str, int] = {}
        # Scripted invalid answers by call (`__call__`'s `key`), one per send before the call heals.
        self.heals: dict[str, tuple[Heal, ...]] = {}
        # Scripted invalid answers by call on its every send: a structured call fails each rung.
        self.unhealed: dict[str, tuple[Heal, ...]] = {}
        # Each call's sends by asker: which scripted invalid answer a send takes, and its capture's name.
        self.sends: Counter[str] = Counter()
        # The captured requests an L4 cell's inner campaign sent, by file name.
        self.inner: set[str] = set()

    def _text_node(self, prompt: str) -> str:
        opened = [node for node, prefix in self.prefixes.items() if prompt.startswith(prefix)]
        if not opened:
            raise KeyError(f"offline run: no llm node's template opens {prompt[:80]!r}")
        return max(opened, key=lambda node: len(self.prefixes[node]))

    def grading(self, grader: str, rubric: str, replies: tuple[str, ...] = ("A",)) -> None:
        """*grader* laid as a row: its call told by its *rubric*'s head, as a node's by its template's, and named by
        what fills its *rubric*'s slots (question, gold and answer), never the rubric's words, since a grader sends no
        seed. Answered one of *replies*, drawn by its call, when `grader_lag` says and unless `grader_fails`."""
        self.prefixes[grader] = rubric.split("{question}")[0]
        self.graders[grader] = re.compile(re.sub(r"\\{\w+\\}", "(.*?)", re.escape(rubric)), re.DOTALL)
        self.grader_replies[grader] = replies

    def __call__(self, body: dict[str, Any]) -> Said | Awaitable[Said]:
        # A retry re-sends the call's own turns, then the failed answer and the ask to mend it.
        asked = itertools.takewhile(lambda m: m["role"] != "assistant", body["messages"])
        prompt = "\n".join(str(m["content"]) for m in asked)
        schema = body.get("response_format", {}).get("json_schema")
        node = schema["name"] if schema else self._text_node(prompt)
        self.calls[node] = self.calls.get(node, 0) + 1
        layer = self.layers.get(node)
        call = self._asked(node, layer, body, prompt)
        if schema:
            filler = SchemaFiller(schema["schema"], node=node, call=call)
            obj = filler.fill(schema["schema"], ())
            content = json.dumps(self._shape(layer, call, obj, filler, schema["schema"], prompt))
        else:
            replies = self.grader_replies.get(node)
            content = replies[draw("grade", node, call) % len(replies)] if replies else self._text(node, call, prompt)
        # Who asked names the capture and the scripted fault, never the answer.
        asker = _asker()
        key = f"{node}_{asker and f'{asker}.'}{call}"
        attempt = self.sends[key]
        self.sends[key] += 1
        script = self.heals.get(key) or self.unhealed.get(key, ())
        said: Said = completion(content, model=body["model"], id=f"offline-{node}-{call}")
        shown: Any = content
        refused = node in self.graders and self.grader_fails(node, call)
        if refused or attempt < len(script):
            said = (
                httpx.Response(400, json={"error": {"message": "offline: the provider refused this grade"}})
                if refused
                else invalid(script[attempt], content, model=body["model"])
            )
            # Its bytes hash into the key, so a price (the rate table's, not the run's) stays off it.
            shown = said.json() if isinstance(said, httpx.Response) else {k: v for k, v in said.items() if k != "usage"}
        sent = f"{key}{f'~{attempt}' if attempt else ''}.json"
        if asker:
            self.inner.add(sent)
        if self.capture is not None:
            (self.capture / sent).write_text(
                json.dumps({"request": body, "response": shown}, indent=1, sort_keys=True, ensure_ascii=False),
                encoding="utf-8",
                # Its bytes are the request's hash in a behaviour key: one platform's newline.
                newline="\n",
            )
        lag = self.grader_lag(node, call) if node in self.graders else 0
        return self._landed(said, lag) if lag else said

    async def _landed(self, said: Said, lag: int) -> Said:
        await _lands([lag])
        return said

    def _asked(self, node: str, layer: str | None, body: dict[str, Any], prompt: str) -> str:
        """The call as its request names it: a grader's by what it grades, a scripted layer's by its round, from
        0, any other's by its seed, which its round and slot draw (a call outside a round sends none)."""
        if node in self.graders:
            filled = self.graders[node].fullmatch(prompt)
            assert filled is not None, f"offline run: {node}'s prompt is not its rubric filled"
            return f"{draw('graded', *filled.groups()):016x}"[:12]
        if layer not in SCRIPTED:
            return str(body.get("seed", 0))
        named = ROUND_NAMED.findall(prompt)
        if len(named) != 1:
            raise KeyError(f"offline run: {node}'s prompt names the rounds {named}")
        return str(int(named[0]) - 1)

    def off_script(self) -> list[str]:
        """Each scripted call not sent once per invalid answer, plus the send that healed it where
        it heals (a refusal heals on its own send), and each grader laid that the world never asked."""
        healed = [
            key
            for key, script in self.heals.items()
            if self.sends[key] != len(script) + (script[-1] is not Heal.REFUSED)
        ]
        unhealed = [k for k, script in self.unhealed.items() if self.sends[k] != len(script)]
        return healed + unhealed + sorted(self.graders.keys() - self.calls.keys())

    def _text(self, node: str, call: str, prompt: str) -> str:
        rng = random.Random(f"{node}:{call}")
        fresh = _variant(f"{node}.{call}", rng)
        template, form = self.templates[node]
        if form is None:
            raise KeyError(f"offline run: llm node {node!r} answers in text and is no rewrite")
        if form == "tag":
            # Rephrasing the individual's own instruction keeps its parent's marker, so its skill.
            parents = MARKER.findall(prompt) if "{{instruction}}" in template else []
            return f"<prompt>{_variant(parents[-1], rng) if parents else fresh}</prompt>"
        if form == "fence":
            return f"```\n{fresh}\n```"
        return json.dumps([_variant(f"{node}.{call}.{i}", rng) for i in range(LISTED)])

    def _shape(
        self,
        layer: str | None,
        call: str,
        obj: dict[str, Any],
        filler: SchemaFiller,
        schema: dict[str, Any],
        prompt: str,
    ) -> dict[str, Any]:
        """*obj* with what *layer* (its member's name; none: a reply no layer makes) scripts over the filler's, in
        the envelope its wire asks where a control is offered."""
        if obj.keys() == {"reply"}:
            moves = filler.resolve(filler.resolve(schema)["properties"]["reply"]).get("anyOf", ())
            # Offered only where its evidence starved: a model told so stops the run.
            if any("terminate_proposal" in filler.resolve(move)["properties"] for move in moves):
                return {"reply": {"terminate_proposal": {"reason": f"{layer} {call}: the evidence starved."}}}
            if self.rebasing and layer == "l2_context":
                return {"reply": {"fork_proposal": _fork(f"L2 fire {call}", prompt)}}
            held = filler.said(filler.resolve(schema)["properties"]["reply"])
            return {"reply": self._shape(layer, call, obj["reply"], filler, held, prompt)}
        if layer == "l1_generate":
            props = filler.resolve(schema)["properties"]
            item = filler.resolve(props["variants"])
            obj["variants"] = [
                self._variant_edit(int(call), i, filler, filler.resolve(item["items"]), prompt)
                for i in range(item.get("minItems") or item["maxItems"])
            ]
            _recombine(obj, props, filler, call)
        elif layer == "l1_critique":
            # Read off the prompt as a model would: the rows a cluster may span are the `[#id]` marks.
            # Pairs of them, then one row alone: the parse drops the lone row
            # (`critique_response_model`), keeping the rest.
            ids = _marks(prompt)
            clusters = [*(ids[k : k + 2] for k in range(0, min(len(ids), 4) - 1, 2)), ids[4:5]]
            obj["failure_highlights"] = [
                {
                    "sample_ids": rows,
                    "mechanism": f"negation tracking {call}.{k}",
                    "claim": f"critique {call}: the chain breaks at a negation; said and truth differ",
                }
                for k, rows in enumerate(clusters)
                if rows
            ]
            # Read off the prompt's axis list, as a model naming its axis verbatim would.
            axes = _axis_menu(prompt)
            # Listing none, a model names the axis it guesses, which the parse drops.
            guess = axes[0] if axes else "instruction"
            lead = next((a for a in axes if a.endswith(".instruction")), guess)
            obj["fix_axis"] = lead
            obj["priority_fix"] = f"track every negation explicitly (critique {call})"
            obj["suggested_axes"] = axes[:2]
        elif layer == "l2_context":
            obj["axis_targeted"] = "instruction"
            obj["rationale"] = f"L2 fire {call}: L1 stalled on the instruction axis."
            _recombine(obj, filler.resolve(schema)["properties"], filler, call)
            obj.pop("fork_proposal", None)
            if self.rebasing:
                obj["l1_overrides"] = L2_STEER
        elif layer == "l3_plan":
            obj["plan"] = f"Replan {call}: L1 rewrites the instruction to track negation explicitly."
            obj["note"] = f"l3 note {call}"
            obj["rationale"] = f"L2 stalled twice (replan {call})"
            obj.pop("fork_proposal", None)
            if self.rebasing:
                obj["fork_proposal"] = _fork(f"L3 replan {call}", prompt)
        return obj

    def _variant_edit(
        self, generation: int, i: int, filler: SchemaFiller, item: dict[str, Any], prompt: str
    ) -> dict[str, Any]:
        """*generation* is the round the call names, from 0: the `SKILL` trajectory is keyed on it."""
        v: dict[str, Any] = filler.fill(item, ("variants", str(i)))
        # A citation quotes one panel's whole words, at an offset that is the call's, not the text's.
        cites = FRAMING if FRAMING in prompt else TALLY
        assert cites in prompt, f"offline run: no {cites!r} panel to cite"
        start = prompt.index(cites) + len(cites) + draw("cite", generation, i) % 20
        cited = prompt[start : start + 40].split()[1:-1]
        # A model re-types a word now and then: round 2's last variant does, so its grounding scores `in_no_panel`.
        if generation == 1 and i == 2 and cited:
            cited[-1] = "retyped"
        v["evidence_grounding"] = {"citation": " ".join(cited)}
        # Every prompt node the wire offers an `instruction` on: a model sees no "first" node.
        second = ("thinking_style",) if self.crossing else ()

        def text(node: str, tag: str) -> str:
            rng = random.Random(f"l1:{generation}:{i}:{node}{tag and f':{tag}'}")
            return _variant(f"g{generation}v{i}{node}{tag}", rng)

        def anchor(locus: str) -> str:
            shown = shown_text(prompt, locus)
            # A model also quotes too little: round 3's second variant anchors on a letter its field holds more than
            # once, so its arm is refused before its walk (`edit_anchor_not_one_span`).
            return max("aeiou", key=shown.count) if (generation, i) == (2, 1) else shown

        edits = filler.said(item["properties"]["edits"])
        at = filler.resolve(edits["items"])["properties"]["at"]["enum"]
        nodes = [locus.split(".")[0] for locus in at if locus.endswith(".instruction")]
        v["edits"] = [
            {"at": f"{node}.{field}", "op": "replace", "anchor": anchor(f"{node}.{field}"), "text": text(node, tag)}
            for node in nodes
            for field, tag in (("instruction", ""), *((f, f) for f in second))
            if f"{node}.{field}" in at
        ]
        # As a model would: one cluster line of the CRITIQUE panel, else the first rows any panel marks.
        clusters = [ids for line in prompt.splitlines() if " rows: " in line and (ids := _marks(line))]
        v["targets_rows"] = (clusters[i % len(clusters)] if clusters else _marks(prompt))[:2]
        v["mechanism"] = f"Rewrite the instruction (generation {generation}, variant {i})."
        return v


class Asked(NamedTuple):
    """An llm node's rendered template and, where its member is a rewrite, the form its reply holds."""

    template: str
    form: ReplyForm | None


def rendered(selected: ManifestSelection) -> dict[str, Asked]:
    """Each of *selected*'s llm nodes as asked: how `ByCallIdentity` names a text call and answers it."""
    return {
        node: Asked(
            running_prompt(node, selected.node_config(node), selected.manifest).render(),
            member.made.form if isinstance(member := selected.member(node), Rewrite) else None,
        )
        for node in selected.llm_nodes
    }


def optimizer(world: Router) -> None:
    """The optimizer LLM of a *world* no journey scripted (a served app's, each run it launches):
    every installed optimizer's call answered by its identity, its request kept nowhere."""
    templates: dict[str, Asked] = {}
    root = Root.from_env()
    for name in optimizer_names(root):
        templates |= rendered(select_optimizer(bench_choice(root, name), root))
    world.answering(None, templates)


class FakeHarness:
    """The n8n eval-harness edge: one webhook at `URL`, each POST kept in `asked` as its headers
    and body. *says* is the policy: a reply body, or a response carrying a status."""

    AT = "127.0.0.1:5678"
    URL = f"http://{AT}/webhook/eval-harness"

    def __init__(self) -> None:
        self.says: Callable[[dict[str, Any]], dict[str, Any] | httpx.Response] = lambda body: {
            "case_id": body["case_id"],
            "answer": "true",
            "raw": {},
        }
        self.asked: list[tuple[httpx.Headers, dict[str, Any]]] = []

    def respond(self, request: httpx.Request, body: bytes) -> httpx.Response | None:
        if request.method != "POST" or str(request.url) != self.URL:
            return None
        sent = json.loads(body)
        self.asked.append((request.headers, sent))
        said = self.says(sent)
        return said if isinstance(said, httpx.Response) else _json(200, said, request)


class Hang:
    """A request the backend never answers: only the client's own clock ends it."""


type Fault = httpx.Response | httpx.RequestError | Hang


CELL_SECONDS = 1.0
# A host no OpenRouter listing names (`FakeBackend.unlisted_host`).
UNLISTED_HOST = "UnlistedHost"


class FakeBackend:
    """The backend edge: TermNorm's wire at `AT`, the node graph `nodes` walked in order (`llm_only`
    unless a test declares one, `prompt_node`), every path asked kept in `asked`. *faults* answer
    a path's requests, in order, before the backend does; *hardness* moves each row's `k` by its
    own draw, so the δ ruler spans the rows and θ holds a level. *cell_usd* is the cost each cell
    reports, so a declared budget cuts a round (0.0 prices nothing)."""

    AT = "127.0.0.1:8000"
    URL = f"http://{AT}"
    # P(correct) = k/10 by marker. Potter's script: a round-1 win, then the stalls that fire L2.
    SKILL: ClassVar[dict[str | None, int]] = {
        None: 3,
        "g0v0": 1, "g0v1": 7, "g0v2": 2, "g1v0": 2, "g1v1": 4, "g1v2": 3,
        "g2v0": 3, "g2v1": 1, "g2v2": 5, "g3v0": 9, "g3v1": 2, "g3v2": 1,
    }  # fmt: skip

    def __init__(
        self,
        samples: list[Sample],
        *,
        interrupts: int = 0,
        faults: Mapping[str, Sequence[Fault]] | None = None,
        hardness: int = 0,
        cell_usd: float = 0.0,
    ) -> None:
        self.cell_usd = cell_usd
        self.truth = {s.query: s.ground_truth for s in samples}
        # The terms the run's session posted (`/sessions`): a row the world holds no truth for
        # (a served world's, whose rows are the operator's) takes its truth and answers from them.
        self.terms: list[str] = []
        self.cells = 0
        self.interrupts = interrupts
        self.hardness = hardness
        self.faults = {path: list(script) for path, script in (faults or {}).items()}
        self.asked: list[str] = []
        # Every cell asked, as (prompt, query, round asking, ``None`` outside a round's loop);
        # while `down`, each is refused as a 500.
        self.sent: list[tuple[str, str, int | None]] = []
        self.down = False
        # Whether the cell of (prompt, query) is refused so alone.
        self.fails: Callable[[str, str], bool] | None = None
        # Whether the step answering now names itself failed beside its answer: evidence starved, no hole.
        self.starves: Callable[[], bool] = lambda: False
        # One in this many of the origin's rows refused for one of the call's settings, a charged error, on every
        # ask of that row (0: none).
        self.origin_errors = 0
        # Awaited before each cell is answered, inside the run's own task: an operator acting mid-walk.
        self.before_answer: Callable[[], Awaitable[None]] | None = None
        # Where an act lets one cell land (`_acted`); the rest of the act that did, or an interrupt's wait for
        # its pause (`_until_paused`), which every other cell waits on; and the cells that landed inside each
        # act, in order.
        self.between: Between | None = None
        self.acting: asyncio.Future[None] | None = None
        # Every cell out, in the order sent: a walk takes its rows in that order, so the first one out is
        # the one cell whose answer lands on its own. Each holds the loop turns left of its lag.
        self.out: list[list[int]] = []
        # Whether the cell *before_answer* is awaited before is that first one: the next row its walk reads.
        self.at_head = False
        # How far apart, in loop turns, cells out at once land: each its own draw of 0 to 3 times this.
        self.lag = 1
        # Each cell reports, by its draw of six, a cost that is no measurement on one of five doors (the sixth as
        # any cell): a step's negative cost, its negative rate price alone, a zero-token step's negative cost, a
        # web search's negative cost or its NaN (those two where it `searches`).
        self.unmeasured_cost = False
        # Whether a cell reporting a cost that is no measurement names a host OpenRouter's listing does not: no
        # rate prices its bill, while its hold, priced at the dearest listed host, stays in dollars.
        self.unlisted_host = False
        # What the cells answered reported as a measured cost: all of them at `cell_usd` but those reporting none.
        self.measured_usd = 0.0
        # A cell asked this many times already is refused as a client error (None: none is).
        self.refuse_from_ask: int | None = None
        self.asks: Counter[tuple[str, str]] = Counter()
        # Whether the graph declares `WEB_SEARCH_NODE` and each cell states the search's cost beside its step.
        self.searches = False
        # A web search's cost each cell bills beside its step, a second part of its send (0.0: a search that cost
        # nothing).
        self.web_usd = 0.0
        # A test's own answers: whether the cell of (prompt, query) is right, in place of the skill.
        self.answers: Callable[[str, str], bool] | None = None
        # The graph `/pipeline` serves, one pipeline walking every node in order.
        self.nodes: dict[str, dict[str, Any]] = {"llm_only": LLM_ONLY_NODE}
        # Whether a row read apart (`read_apart`) answers padded, blank or empty, and with turns, a long trace or
        # none.
        self.varied_answers = False
        self.varied_traces = False
        # Whether the solver files its reasoning apart; off, its reply opens with it and no trace is filed.
        self.reasons_apart = True

    def _said(self, label: str, node: str, sent: dict[str, Any]) -> str:
        """A label as TermNorm hands it back: a call asked in one JSON slot gets the slot's value bare,
        one asked in text the form `label_match` asks, bolded."""
        served = parse_pipeline_response(self.declared()).get_node(node)
        if reply_slot(NodeCall.model_validate(sent), None if served is None else served.output_schema) is not None:
            return label
        return f"**{label}**"

    def declared(self, *_: Any) -> dict[str, Any]:
        """The graph `/pipeline` serves: an in-process connector's `pipeline_declaration`."""
        nodes = ({"web_search": WEB_SEARCH_NODE} if self.searches else {}) | self.nodes
        return {
            "name": "TermNorm",
            "version": "offline",
            "nodes": nodes,
            "pipelines": {next(iter(self.nodes)): list(nodes)},
        }

    def respond(self, request: httpx.Request, body: bytes) -> httpx.Response | Awaitable[httpx.Response] | None:
        path = request.url.path
        self.asked.append(path)
        if script := self.faults.get(path):
            fault = script.pop(0)
            if isinstance(fault, Hang):
                return _never()
            if isinstance(fault, httpx.RequestError):
                raise fault
            return fault
        match path:
            case "/pipeline":
                answer = {"status": "success", "message": "Pipeline configuration", "data": self.declared()}
            case "/status":
                answer = {"status": "ok"}
            case "/sessions":
                self.terms = [str(t) for t in json.loads(body).get("terms") or ()]
                answer = {"status": "success", "data": {"terms_count": len(self.terms)}}
            case "/matches":
                payload = json.loads(body)
                prompt = self.prompt(payload)
                self.sent.append((prompt, payload["query"], current_round()))
                if self.down or (self.fails is not None and self.fails(prompt, payload["query"])):
                    return _json(500, {"detail": "offline: the backend is down"}, request)
                if self.refuse_from_ask is not None:
                    self.asks[key := (prompt, payload["query"])] += 1
                    if self.asks[key] > self.refuse_from_ask:
                        return _json(400, {"detail": "offline: the backend refused this cell"}, request)
                origin = self.origin_errors and not MARKER.search(prompt)
                if origin and draw("errs", payload["query"]) % self.origin_errors == 0:
                    return _json(400, {"detail": "offline: the provider refused this `temperature`"}, request)
                answer = self.matches(payload)
                hook = self.before_answer
                # A cell's own lag, in loop turns keyed on what it asks: calls out at once return
                # in another order than sent, the same order in every process; while an act holds, it waits.
                lag = draw("lag", self.decided(prompt), payload["query"]) % 4 * self.lag
                if not lag and hook is None and self.acting is None:
                    return _json(200, answer, request)

                async def answered() -> httpx.Response:
                    self.out.append(cell := [lag])
                    try:
                        await _lands(cell)
                        if self.acting is not None:
                            await asyncio.shield(self.acting)
                        self.at_head = self.out[0] is cell
                        between = self.between if self.at_head else None
                        if hook is not None and (rest := _acted(hook, between)) is not None:
                            self.acting = asyncio.ensure_future(rest)
                        return _json(200, answer, request)
                    finally:
                        self.out = [other for other in self.out if other is not cell]

                return answered()
            case _:
                return None
        return _json(200, answer, request)

    def prompt(self, payload: dict[str, Any]) -> str:
        """Every node's prompt the cell sent, in walk order."""
        return "\n".join(str(payload["node_config"][n]["prompt"]) for n in self.nodes)

    def decided(self, prompt: str) -> str:
        """What *prompt* decides, as the world can know it: it recognizes what came from itself, each text it
        wrote (`WRITTEN`) and each row it holds, shown as a shot, in the order shown. The rest (the
        definition's framing, the reply form the engine asks) is wording, and draws nothing."""
        shown = sorted((at, query) for query in self.truth if (at := prompt.find(query)) >= 0)
        return "\n".join([*WRITTEN.findall(prompt), *(query for _, query in shown)])

    def matches(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.cells += 1
        if self.cells == INTERRUPT_AT_CELL and self.interrupts:
            for _ in range(self.interrupts):
                signal.raise_signal(signal.SIGINT)
            # One SIGINT files its pause through thread hops a loaded machine stretches (a second quits above): the
            # act holds every answer until the run reads it, so no cell lands between the press and the pause.
            self.acting = asyncio.ensure_future(_until_paused())
        query = payload["query"]
        terminal = list(self.nodes)[-1]
        node_cfg = payload["node_config"][terminal]
        # What the prompt decides keys every draw: neither its wording nor a wire key's spelling moves one.
        prompt = self.prompt(payload)
        decided = self.decided(prompt)
        marks = MARKER.findall(prompt)
        tag = marks[-1] if marks else None
        k = self.SKILL.get(tag, 1 + draw("skill", tag) % 9)
        k += self.hardness * (draw("hard", query) % 3 - 1)
        labels: tuple[str, ...] = LABELS
        if (gt := self.truth.get(query)) is None:
            assert self.terms, f"offline: no truth and no session's terms for {query[:60]!r}"
            labels = tuple(self.terms)
            gt = labels[draw("truth", query) % len(labels)]
        label: str | None
        if self.answers is not None:
            right = self.answers(prompt, query)
            label = gt if right else next(lab for lab in labels if lab != gt)
        elif draw("cell", decided, query) % 10 < k:
            label = gt
        else:
            wrong = [lab for lab in labels if lab != gt] or [gt]
            label = wrong[draw("wrong", decided, query) % len(wrong)]
        row = draw("cost", decided, query) % 6 if self.unmeasured_cost else 5
        self.measured_usd += (0.0 if row in (0, 1, 2) else self.cell_usd) + (0.0 if row in (3, 4) else self.web_usd)
        step: dict[str, Any] = {
            # A fitness reads its tokens, so the wording's share is one flat count.
            "input": 0 if row == 2 else 700 + len(decided) // 4,
            "output": 0 if row == 2 else 200 + draw("out", decided) % 400,
            **({"rate_priced_usd": -0.5} if row == 1 else {"cost_usd": -0.5 if row in (0, 2) else self.cell_usd}),
            "model": str(node_cfg["model"]),
            "served_by": UNLISTED_HOST if self.unlisted_host and row != 5 else "OfflineHost",
            "finish_reason": "stop",
            "reasoning": 0,
            "cache_write": 0,
        }
        web = (
            {3: {"web_cost": {"usd": -0.5}}, 4: {"web_cost": {"usd": float("nan")}}}.get(
                row, {"web_cost": {"usd": self.web_usd}}
            )
            if self.searches
            else {}
        )
        said, trace = self._said(label, terminal, node_cfg), f"offline trace for k={k}"
        if not self.reasons_apart:
            said, trace = f"{trace}\n{said}", ""
        return {
            "status": "success",
            "message": "ok",
            "data": {
                "final_ranking": [{"candidate": said, "relevance_score": 1.0}],
                "reasoning_trace": trace,
                **web,
                "diagnostics": {"step_statuses": {terminal: "failed" if self.starves() else "success"}, "warnings": []},
                "step_timings": {terminal: CELL_SECONDS},
                "step_tokens": {terminal: step},
                "total_time": 1.0,
                "terminal_node": terminal,
                **self.read_apart(query, said, k),
            },
        }

    def read_apart(self, query: str, said: str, k: int) -> dict[str, Any]:
        """The keys a row read apart lays over its cell's `data`, by its query's draw, so every arm answers it
        alike: under `varied_answers` *said* padded with whitespace, blank or empty; under `varied_traces` three
        turns, three whose rendering passes the grounding pair's tail (`graders.yaml`'s `tail`), or no trace.
        A turn is a pure function of the draw and the cell's skill *k*, and quotes no query. `{}` on any other
        row."""
        apart: dict[str, Any] = {}
        answered = draw("varied-answer", query) % READ_APART_EVERY
        if self.varied_answers and answered < 3:
            said = (f" {said} \n", "   ", "")[answered]
            apart["final_ranking"] = [{"candidate": said, "relevance_score": 1.0}]
        traced = draw("varied-trace", query) % READ_APART_EVERY
        if self.varied_traces and traced == 4:
            apart["reasoning_trace"] = ""
        elif self.varied_traces and traced < 4:
            turns = [
                {
                    "index": i,
                    "source": "agent",
                    "step": "search",
                    "tools": ["web_search"],
                    "reasoning": f"offline thought {i} for k={k}",
                    # An empty field the render skips.
                    "message": "" if i == 1 else f"offline step {i}",
                    "observation": f"offline evidence {i} for k={k}",
                }
                for i in range(3)
            ]
            if traced == 3:
                turns[2]["observation"] = "offline evidence " * 400
            apart["turns"] = turns
        return apart


@dataclass(frozen=True)
class Between:
    """Where a stepped act lets one cell land: *appends* counts what the act's log holds, so its first
    append is read as it lands; *landed* waits, on the run's own events, for the cell the world then
    answers."""

    appends: Callable[[], int]
    landed: Callable[[], Awaitable[None]]


class Stepped(ThreadPoolExecutor):
    """An act's thread hops, one at a time in the order it asks them, as the default executor of the
    loop it runs on: the first hop asked after its first append (`Between.appends`) resolves
    `reached` and is held until `rest` is set."""

    def __init__(self, appends: Callable[[], int]) -> None:
        super().__init__(1)
        self.appends = appends
        self.held: int | None = None
        self.reached: Future[None] = Future()
        self.rest = threading.Event()

    def submit[**P, T](self, fn: Callable[P, T], /, *args: P.args, **kwargs: P.kwargs) -> Future[T]:
        def hop() -> T:
            if self.held is None:
                self.held = self.appends()
            elif not self.reached.done() and self.appends() > self.held:
                self.reached.set_result(None)
                self.rest.wait()
            return fn(*args, **kwargs)

        return super().submit(hop)


def _acted(act: Callable[[], Awaitable[None]], between: Between | None) -> Awaitable[None] | None:
    """*act* run in a loop of its own while the run's loop waits on it: a command's thread hops last as
    long as the machine makes them, so on the run's loop no cell lands and no timer wakes a phase
    while it acts. *between* steps it: the wait ends as the act's first append lands, its next hop
    held (`Stepped`), and what this returns waits for the one cell its caller answers to land, then
    on the act's rest as on its start. None where the act ran whole: no *between*, or nothing filed."""
    hops = None if between is None else Stepped(between.appends)

    async def whole() -> None:
        if hops is not None:
            asyncio.get_running_loop().set_default_executor(hops)
        await act()

    one = ThreadPoolExecutor(1)
    acting = one.submit(contextvars.copy_context().run, asyncio.run, whole())
    if between is None or hops is None or acting in wait((acting, hops.reached), return_when=FIRST_COMPLETED).done:
        with one:
            acting.result()
        return None

    async def rest() -> None:
        try:
            await between.landed()
        finally:
            hops.rest.set()
            with one:
                acting.result()

    return rest()


async def _until_paused() -> None:
    """Until the run whose task asks reads its pause, woken by its command log's ring: no clock."""
    pause = run_scope().pause
    assert pause is not None, "an interrupt lands inside a run"
    await Listening().until(lambda: pause.pause_requested() or None, *pause.rung_by)


async def _lands(left: list[int]) -> None:
    """The door a cell's answer and a grader's reply land by: once the loop turns *left* of its lag are spent."""
    while left[0]:
        await asyncio.sleep(0)
        left[0] -= 1


_LISTEN, _LEAVE, _WOKEN = Listening.listen, Listening.__exit__, Listening._woken
_TURN = asyncio.BaseEventLoop._run_once  # type: ignore[attr-defined]
# Each wait on a log a loop has out, in the order they began, and each of its subjects as it last read it.
_WAITS_OUT: weakref.WeakKeyDictionary[asyncio.AbstractEventLoop, dict[Listening, dict[Path, Signature | None]]] = (
    weakref.WeakKeyDictionary()
)


def _listens(waiting: Listening, *subjects: Path) -> None:
    _LISTEN(waiting, *subjects)
    _WAITS_OUT.setdefault(waiting._loop, {})[waiting] = {subject: file_sig(subject) for subject in subjects}


def _leaves(waiting: Listening, *raised: object) -> None:
    _WAITS_OUT.get(waiting._loop, {}).pop(waiting, None)
    _LEAVE(waiting, *raised)


def _poked(waiting: Listening) -> None:
    """The kernel's word of a write only turns the loop, which then reads what moved (`_turned`)."""
    with contextlib.suppress(RuntimeError):
        waiting._loop.call_soon_threadsafe(lambda: None)


def _turned(loop: asyncio.BaseEventLoop) -> None:
    """A loop's turn, each wait whose subject moved woken first: the kernel tells a write by a thread of its own,
    some turns late on a loaded machine, and who takes the room a bill frees was whoever asked before it told."""
    for waiting, read in _WAITS_OUT.get(loop, {}).items():
        now = {subject: file_sig(subject) for subject in read}
        if now != read:
            read.update(now)
            waiting._rung.set()
    _TURN(loop)


def _hear(listen: Any, leave: Any, woken: Any, turn: Any) -> None:
    """Puts what a wait on a log does, and a loop's turn, behind the four given."""
    Listening.listen, Listening.__exit__, Listening._woken = listen, leave, woken  # type: ignore[method-assign]
    asyncio.BaseEventLoop._run_once = turn  # type: ignore[attr-defined]


async def _never() -> httpx.Response:
    await asyncio.Event().wait()
    raise AssertionError("unreachable")


def openrouter_endpoints(model: str) -> dict[str, Any]:
    """The hosts OpenRouter lists *model* on: the world's own, and every host production pins it to,
    each named as a reply served by it names it (`completion`'s ``provider``)."""
    pinned = default_routes(home_from_env()).get("openrouter", {}).get(normalize_model_id(model), [])
    return {
        "data": {
            "endpoints": [
                {
                    "tag": tag,
                    "provider_name": name,
                    "pricing": {
                        "prompt": f"{OPENROUTER_RATE[0]:.10f}",
                        "completion": f"{OPENROUTER_RATE[1]:.10f}",
                        "request": "0",
                    },
                    "max_completion_tokens": 32000,
                    "context_length": 131072,
                }
                for tag, name in (("offlinehost", "OfflineHost"), *((h, h) for h in pinned))
            ]
        }
    }


def _harbor_registry() -> str:
    from harbor.constants import DEFAULT_REGISTRY_URL

    url: str = DEFAULT_REGISTRY_URL
    return url


def _key_checks() -> set[str]:
    return {spec.base_url + spec.key_check for spec, _ in keyed_specs().values()}


@functools.cache
def _bundled_listing() -> str:
    """The shipped floor in upstream's vocabulary, its `lister` upstream's `litellm_provider`:
    validated once a process, as a world is laid per fact."""
    floor = RatesFile.model_validate_json(BUNDLED_PATH.read_bytes()).models
    return json.dumps(
        {
            name: body.model_dump(exclude={"lister"}, exclude_none=True)
            | ({"litellm_provider": body.lister} if body.lister else {})
            for name, body in floor.items()
        }
    )


class Router:
    """The world: the backend and the n8n harness at their addresses, an LLM on any of its wires
    and its key check, the model catalogue (empty unless a journey lists one), Harbor's registry once one is published, the
    upstream price list (the bundled floor unless a journey says what it lists or kills it), a sign-in provider's token endpoint
    once a journey says what it answers; anything else is named in `unrouted` and refused."""

    def __init__(self, llm: FakeLLM, backend: FakeBackend) -> None:
        self.llm = llm
        self.backend = backend
        self.harness = FakeHarness()
        self.registry: list[dict[str, Any]] | None = None
        # The model catalogue: empty unless a journey lists one, so a run reads the measured profiles.
        self.catalogue: list[dict[str, Any]] = []
        # Upstream's rows, `provider/model` -> its per-token costs, as `refresh_rates` fetches them:
        # the bundled floor, unless a journey says what upstream lists.
        self.rates: dict[str, dict[str, Any]] = json.loads(_bundled_listing())
        # Every try at upstream's price list, counted.
        self.rate_fetches = 0
        # `host/path` of a token endpoint -> the (status, body) it answers every code with.
        self.token_endpoints: dict[str, tuple[int, dict[str, Any]]] = {}
        # An OpenRouter model -> the hosts its gateway lists; one unnamed lists `openrouter_endpoints`.
        self.hosts: dict[str, dict[str, Any]] = {}
        self.unrouted: set[str] = set()

    @classmethod
    def idle(cls) -> Router:
        """The world before anyone says what it answers: every LLM call `ok`, a backend of no rows."""
        return cls(FakeLLM(lambda _body: "ok"), FakeBackend([]))

    def scripted(
        self,
        capture: Path,
        templates: dict[str, Asked],
        samples: list[Sample],
        *,
        crossing: bool = False,
        **backend: Any,
    ) -> ByCallIdentity:
        """The world answering a run's script: its LLM `answering` *templates*, a backend on
        *samples* (*backend* its knobs). Every journey's and every fact's script is laid here, so
        one build serves the offline run and the suite."""
        self.backend = FakeBackend(samples, **backend)
        return self.answering(capture, templates, crossing=crossing)

    def answering(self, capture: Path | None, templates: dict[str, Asked], *, crossing: bool = False) -> ByCallIdentity:
        """Every LLM call answered by its identity off *templates*, each request kept under
        *capture* (none: kept nowhere); the backend stays as it stands."""
        if capture is not None:
            capture.mkdir(parents=True, exist_ok=True)
        said = ByCallIdentity(capture, templates, crossing=crossing)
        self.llm.says = said
        return said

    def route(self, request: httpx.Request, body: bytes) -> httpx.Response | Awaitable[httpx.Response]:
        u = urlsplit(str(request.url))
        answered = None
        if u.netloc == FakeBackend.AT:
            answered = self.backend.respond(request, body)
        elif u.netloc == FakeHarness.AT:
            answered = self.harness.respond(request, body)
        elif u.path.endswith(LLM_WIRE):
            answered = self.llm.reply(request, json.loads(body), self.hosts)
        elif f"{u.netloc}{u.path}" == "openrouter.ai/api/v1/models":
            answered = _json(200, {"data": self.catalogue}, request)
        elif request.method == "GET" and f"{u.scheme}://{u.netloc}{u.path}" in _key_checks():
            # Every key the world holds is one its provider accepts.
            answered = _json(200, {"data": []}, request)
        elif self.registry is not None and f"{u.scheme}://{u.netloc}{u.path}" == _harbor_registry():
            answered = _json(200, self.registry, request)
        elif (token := self.token_endpoints.get(f"{u.netloc}{u.path}")) is not None:
            answered = _json(*token, request)
        if answered is None:
            self.unrouted.add(f"{request.method} {u.scheme}://{u.netloc}{u.path}")
            return _json(404, {"error": "offline run: no route"}, request)
        return answered


class _Body(io.BytesIO):
    def __enter__(self) -> _Body:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


UNROUTED = "unrouted: this fact asks for no network world (the `offline` fixture answers one)"


def _refuse_resolve(*_: object, **__: object) -> Any:
    raise OSError("offline run: no name resolution, so no request leaves this process")


def _swap_sends(
    handle_async_request: Callable[[Any, httpx.Request], Awaitable[httpx.Response]],
    handle_request: Callable[[Any, httpx.Request], httpx.Response],
    urlopen: Callable[..., Any],
    getaddrinfo: Callable[..., Any],
) -> Callable[[], None]:
    """Puts the doors a send leaves this process by (each `httpx` transport, `urlopen`, name
    resolution) behind the handlers given; the callable returned restores them."""
    real = (
        httpx.AsyncHTTPTransport.handle_async_request,
        httpx.HTTPTransport.handle_request,
        urllib.request.urlopen,
        socket.getaddrinfo,
    )
    httpx.AsyncHTTPTransport.handle_async_request = handle_async_request  # type: ignore[method-assign,assignment]
    httpx.HTTPTransport.handle_request = handle_request  # type: ignore[method-assign,assignment]
    urllib.request.urlopen = urlopen
    socket.getaddrinfo = getaddrinfo

    def restore() -> None:
        (
            httpx.AsyncHTTPTransport.handle_async_request,  # type: ignore[method-assign]
            httpx.HTTPTransport.handle_request,  # type: ignore[method-assign]
            urllib.request.urlopen,
            socket.getaddrinfo,
        ) = real

    return restore


def refuse_network(refused: set[str]) -> Callable[[], None]:
    """Refuses every send in this process, naming each in *refused*: the world of a fact that asks
    for none. The callable returned restores the doors."""

    def named(target: str) -> str:
        refused.add(target)
        return f"{UNROUTED}: {target}"

    async def handle_async_request(_: Any, request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(named(f"{request.method} {request.url}"), request=request)

    def handle_request(_: Any, request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(named(f"{request.method} {request.url}"), request=request)

    def urlopen(url: Any, *_: Any, **__: Any) -> Any:
        target = url if isinstance(url, str) else url.full_url
        raise urllib.error.URLError(named(f"urlopen {target}"))

    def getaddrinfo(host: Any, *_: Any, **__: Any) -> Any:
        raise OSError(named(f"resolve {host}"))

    return _swap_sends(handle_async_request, handle_request, urlopen, getaddrinfo)


def install_network(router: Router) -> Callable[[], None]:
    """Answers every client in this process from *router*, sleeps no backend resend's wait, and ticks
    no heartbeat; the callable returned restores them."""

    def sent(request: httpx.Request, body: bytes) -> httpx.Response | Awaitable[httpx.Response]:
        try:
            return router.route(request, body)
        except httpx.RequestError as dropped:
            dropped.request = request
            raise

    async def handle_async_request(_: Any, request: httpx.Request) -> httpx.Response:
        answered = sent(request, await request.aread())
        if not inspect.isawaitable(answered):
            return answered
        # The client's read timeout, as a socket meets it: an answer that never comes fails the
        # send, never leaves the loop waiting on no timer.
        timer = asyncio.timeout(request.extensions.get("timeout", {}).get("read"))
        try:
            async with timer:
                return await answered
        except TimeoutError:
            if not timer.expired():
                raise
            raise httpx.ReadTimeout("offline: no answer within the read timeout", request=request) from None
        except httpx.RequestError as dropped:
            dropped.request = request
            raise

    def handle_request(_: Any, request: httpx.Request) -> httpx.Response:
        answered = sent(request, request.read())
        assert isinstance(answered, httpx.Response), "a sync client met an async answer"
        return answered

    def urlopen(url: Any, *_: Any, **__: Any) -> Any:
        target = url if isinstance(url, str) else url.full_url
        if "openrouter.ai/api/v1/models/" in target and target.endswith("/endpoints"):
            model = target.partition("/models/")[2].removesuffix("/endpoints")
            return _Body(json.dumps(router.hosts.get(model) or openrouter_endpoints(model)).encode())
        if target == UPSTREAM_URL:
            router.rate_fetches += 1
            return _Body(json.dumps(router.rates).encode())
        router.unrouted.add(f"urlopen {target}")
        raise urllib.error.URLError("offline run")

    async def unslept(total_sec: float, label: str) -> None:  # noqa: ARG001 -- held_wait's signature
        await asyncio.sleep(0)

    async def parked(seconds: float) -> float:  # noqa: ARG001 -- sleep_measuring_suspend's signature
        await asyncio.Event().wait()
        raise AssertionError("a parked wait returned")

    # `send_pacing.py::held_wait`, the one binding every sender reads, the backend's and an LLM's.
    wire = vars(send_pacing)
    beats = vars(heartbeat)
    cells = vars(engine_backend)
    real = (wire["held_wait"], termnorm.env_block.ENDPOINTS, beats["sleep_measuring_suspend"], cells["stopwatch"])
    # The operator's TermNorm is this world's backend, its one endpoint.
    termnorm.env_block.ENDPOINTS = {"offline": FakeBackend.URL}
    # Every client above is answered before it resolves a name; one that is not fails there.
    doors = _swap_sends(handle_async_request, handle_request, urlopen, _refuse_resolve)
    # A refusal answered in-process costs no wall clock: the resend's wait is decided, not slept.
    wire["held_wait"] = unslept
    # A world cell has no wall duration: a beat would file how long this machine took.
    beats["sleep_measuring_suspend"] = parked
    # A world cell's seconds are what the world serves, read off no clock: no load, no interleaving moves one.
    cells["stopwatch"] = lambda: lambda: CELL_SECONDS
    # A write wakes its waits on the loop's next turn, whatever the machine's load.
    _hear(_listens, _leaves, _poked, _turned)

    def restore() -> None:
        doors()
        _hear(_LISTEN, _LEAVE, _WOKEN, _TURN)
        wire["held_wait"], termnorm.env_block.ENDPOINTS, beats["sleep_measuring_suspend"], cells["stopwatch"] = real

    return restore


def child(code: str, *argv: str) -> list[str]:
    """The command line a fact spawns a child process by: *code* runs as `python -c` runs it, *argv*
    its arguments, inside this world (`run_child`)."""
    return [sys.executable, "-X", "utf8", __file__, code, *argv]


# A job's own process, spawned from inside a world: the worker `spawning.command` names, run as
# `python -m` runs it on its job id, on the served world's optimizer.
_LAUNCHED = """
import runpy, sys
from offline_world import optimizer
optimizer(world)
runpy.run_module(sys.argv.pop(1), run_name="__main__", alter_sys=True)
"""


def held(world: Router) -> None:
    """This process inside *world*, for good, as the `offline` fixture lays the suite's: every key
    one its provider accepts, every send answered by *world*, and every run it
    spawns (`jobs/spawning.py::command`) a child inside a world of its own."""
    for key in PROVIDER_KEYS:
        setattr(settings, key, SecretStr(NOT_A_KEY))
    install_network(world)

    spawning.command = lambda job_id: child(_LAUNCHED, spawning.WORKER, job_id)


def served() -> Router:
    """The world a served app runs in (`served_reads`): its optimizer answers every
    installed optimizer's call, its backend the terms each run's session posts."""
    landing.entry_root()
    world = Router.idle()
    optimizer(world)
    held(world)
    return world


def served_reads(root: Path) -> dict[str, list[Any]]:
    """What the app answers over the run in data root *root*, by read kind: the listing, its first
    campaign's and line cycle's subtrees, the cycle's steps, dashboard and every round, the
    campaign's pipeline and the coupon. Served in this world (`served`) as the local operator, over
    a copy of *root*, so no read lands the run's own root (`build_ts_types.py --served`)."""
    import os
    import shutil
    import tempfile

    from fastapi.testclient import TestClient

    from promptpotter.application.read_params import PARAMS_FOR_READ
    from promptpotter.config.paths import long_form
    from promptpotter.main import app

    routes = {kind.value: model.route for kind, model in PARAMS_FOR_READ.items()}
    answers: dict[str, list[Any]] = {}
    served()
    settings.PROMPTPOTTER_AUTH = "off"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
        # The copy is a syscall on run data: long-path, as the store's own (a fold's checkpoint nests past MAX_PATH).
        os.environ["PROMPTPOTTER_HOME"] = str(shutil.copytree(root, long_form(Path(scratch) / "data")))
        with TestClient(app) as client:

            def read(kind: str, **query: Any) -> Any:
                def slot(m: re.Match[str]) -> str:
                    return str(query.pop(m.group(1)))

                path = re.sub(r"\{(\w+)(?::path)?\}", slot, routes[kind])
                answer = client.get(f"/api/v1{path}", params=query)
                if answer.status_code != 200:
                    raise SystemExit(f"served_reads: {kind} answered {answer.status_code}")
                answers.setdefault(kind, []).append(answer.json())
                return answers[kind][-1]

            campaign = read("hierarchy")["entries"][0]
            line = campaign["facts"]["live_cycle"]
            cycle = {"address": line}
            for address in (campaign["address"], line):
                read("hierarchy-subtree", address=address)
            read("hierarchy-steps", address=line)
            for round_num in range(read("cycle-dashboard", **cycle)["round"] + 1):
                read("cycle-round", **cycle, round_num=round_num)
            read("campaign-pipeline", campaign_id=campaign["address"])
            read("coupon")
    return answers


def run_child(code: str, *argv: str) -> None:
    """A spawned child's world (`held`), which *code* reads as `world`. A send no route answered
    fails the child at its exit, whatever *code* did."""
    world = Router.idle()
    held(world)
    landing.entry_root()
    sys.argv = [sys.argv[0], *argv]
    try:
        exec(compile(code, "<offline child>", "exec"), {"__name__": "__main__", "world": world})
    finally:
        if world.unrouted:
            raise SystemExit(f"offline child: unrouted sends {sorted(world.unrouted)}")


if __name__ == "__main__":
    # The world its importers know, never a second copy of this module named `__main__`.
    import offline_world

    offline_world.run_child(*sys.argv[1:])
