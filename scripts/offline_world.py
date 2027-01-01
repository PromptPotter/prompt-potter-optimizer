"""The offline world: every network edge a run reaches, answered in-process — the optimizer
LLM's wire and the backend's. The offline run (``scripts/offline_run.py``) and the test journeys
run inside this one world; what it fakes and why: ``docs/developer/offline-run.md``."""

import asyncio
import contextlib
import contextvars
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
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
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
from promptpotter.connectors import direct, termnorm
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import reply_slot
from promptpotter.infrastructure import backend as engine_backend
from promptpotter.infrastructure import heartbeat
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import send_pacing
from promptpotter.infrastructure.llm.openai_compat import PROVIDER_REQUEST_PARAMS
from promptpotter.infrastructure.llm.pricing import BUNDLED_PATH, UPSTREAM_URL, RatesFile, compute_usd
from promptpotter.infrastructure.llm.registry import client_providers, keyed_specs, openai_compat_spec
from promptpotter.infrastructure.llm.spend_book import SpendBook, bound_book
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.io import Listening
from promptpotter.infrastructure.store.root import Root

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence

    from promptpotter.application.optimizer_manifest import ManifestSelection
    from promptpotter.domain.bank import Sample
    from promptpotter.infrastructure.store.stores import Stores

# What the world answers, by version: an edit to an edge's answer that moves a straight run's or the nested
# L4 leg's decisions or requests bumps it, so a trace names its world. No key reads it: a bump only drops
# the held fingerprints for recomputing (`offline_run.py::behaviour_keys`).
WORLD = "7"
NOT_A_KEY = "offline-run-not-a-key"
PROVIDER_KEYS = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY")
LABELS = ("TRUE", "FALSE", "Uncertain")
# Past the origin's panel, inside the first round's walk; no cell lands from it until the run reads the pause
# its SIGINT asked (`FakeBackend.matches`).
INTERRUPT_AT_CELL = 25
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
SCRIPTED = ("l1_critique", "l2_context", "l3_plan")
# Potter's writer, scripted by round and variant (`_written`): its prompt names neither, its seed draws both (`_writers`).
WRITER = "l1_generate"
# The most rounds and variants a round any leg's writer asks.
WRITER_ROUNDS, WRITER_VARIANTS = 32, 8
# A node whose settings the writer's catalogue lists `temperature` among.
CATALOGUE = "PIPELINE PARAM CATALOGUE"
COOLED = re.compile(r"^ *(\w+): .*\btemperature\b", re.MULTILINE)
# The instruction the writer's prompt shows as its own to replace, up to the next field's head: any other is `held`.
REPLACED = re.compile(r"^\[\w+\.instruction(?! — held)[^\]]*\]\n(.*?)(?=^\[\w+\.\w+|\Z)", re.MULTILINE | re.DOTALL)
PLACEHOLDER = re.compile(r"\{\{\w+\}\}")


def draw(*parts: object) -> int:
    """The same integer for the same parts, in every process: the world's only randomness."""
    return int.from_bytes(hashlib.sha256("\x1f".join(map(str, parts)).encode()).digest()[:8], "big")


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

    def reply(self, request: httpx.Request, body: dict[str, Any]) -> httpx.Response | Awaitable[httpx.Response]:
        self.sent.append(body)
        with _policy_faults():
            said = self.says(body)
            if not inspect.isawaitable(said):
                return self._wire(request, body, said)
        pending = said

        async def landed() -> httpx.Response:
            with _policy_faults():
                return self._wire(request, body, await pending)

        return landed()

    def _wire(self, request: httpx.Request, body: dict[str, Any], said: Said) -> httpx.Response:
        if isinstance(said, httpx.Response):
            return said
        if isinstance(said, str):
            said = completion(said, model=body["model"])
        usage = said.get("usage")
        if usage is USAGE:
            usd = _priced(request, said["model"], body, reports=self.openrouter_reports)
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


def _priced(request: httpx.Request, model: str, body: dict[str, Any], *, reports: bool) -> float | None:
    """What `USAGE` costs on *model* on the provider whose wire *request* is: production's rate
    table, or on OpenRouter, where it *reports* a cost, the world's own bill for *body*."""
    host = urlsplit(str(request.url)).netloc
    provider = next((p for p in client_providers() if urlsplit(openai_compat_spec(p).base_url).netloc == host), None)
    if provider == "openrouter":
        listing = openrouter_endpoints()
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
# The web search a world whose cells bill one declares (`FakeBackend.unmeasured_cost`), first on the chain: a promptless
# tool no draw reads, so `llm_only` stays the last node a cell runs, the one scoring reads.
WEB_SEARCH_NODE: dict[str, Any] = {
    "type": "tool",
    "runtime": "backend",
    "description": "Web search (offline TermNorm).",
    "spend_bound": {"kind": "web", "queries": 1, "usd_per_query": 0.01},
}


# What the rebase leg's L2 steers L1 onto (`optimizer_contract.py::Steer`): no other leg's L2 steers.
L2_STEER = {"temperature": 0.5}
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


def _fork(fire: str, prompt: str) -> dict[str, Any]:
    """A layer's fork: onto a later arm the STAND ON panel reads level with the line's, so behind its tip and never
    back; else where the engine picks."""
    line = STANDS.search(prompt)
    level = next((m[1] for m in STAND_ON.finditer(prompt) if line and m[2] == m[3] and m[1] > line[1]), "")
    why = f"{level} reads level with the pick" if level else "no later arm reads level with the pick"
    return {"reason": f"{fire}: {why}.", "stand_on": level}


def inner_cell(stores: Stores, hop: CycleHop) -> str:
    """An L4 cell's inner campaign at *hop* by its seat's benchmark and `run_seed` and the arm laid
    into its overlay, so two seats of one arm never share it, never by its id, which hashes the code."""
    at = stores.campaigns.campaign_cycle(hop)
    config = cycle_config(stores, at).config
    overlay = {node: dict(o.config) for node, o in sorted(config.optimization.nodes.items())}
    seat = [at.campaign.dataset_name, config.run_seed, overlay]
    held = json.dumps(seat, sort_keys=True, default=str)
    return hashlib.sha256(held.encode()).hexdigest()[:8]


def _asking() -> tuple[Stores, CycleHop]:
    """The cycle asking now, the one whose ledger its run binds (`<cycle dir>/.runtime/cycle_events.jsonl`)."""
    ledger, stores = run_scope().ledger, account_stores("a run's call")
    assert isinstance(ledger, CycleEventLog), "a run binds its ledger"
    cycle = ledger.path.parents[1]
    return stores, CycleHop(campaign_id=cycle.parents[1].name, cycle_id=cycle.name)


def inner_asker() -> tuple[Stores, CycleHop] | None:
    """The L4 cell's inner cycle asking now; ``None`` for the run's own call."""
    return None if (book := bound_book()) is None or book.enclosing is None else _asking()


@functools.cache
def _writers(root: str) -> dict[int, tuple[int, int]]:
    """Each seed *root*'s writer may send, to the round, from 0, and the variant that draw it (`cycle.py::Cycle.rng`)."""
    return {
        random.Random(f"{root}:{rnd}:{WRITER}:{i}:request").getrandbits(31): (rnd - 1, i)
        for rnd in range(1, WRITER_ROUNDS + 1)
        for i in range(WRITER_VARIANTS)
    }


def _writing(seed: int) -> tuple[int, int] | None:
    """The round and variant of the writer's call sending *seed* in the cycle asking now; ``None`` for any other
    node's. By its seed alone, since an L4 arm may have rewritten every word its prompt opens on."""
    stores, hop = _asking()
    at = stores.campaigns.campaign_cycle(hop)
    run_seed, root = cycle_config(stores, at).config.run_seed, at.campaign.draw
    return _writers(f"{run_seed}" if root is None else f"{run_seed}:{root}").get(seed)


def _asker() -> str:
    """Empty for the run's own call; an L4 cell's inner campaign by its `inner_cell`."""
    asking = inner_asker()
    return "" if asking is None else inner_cell(*asking)


def _writing_draw(generation: int, i: int) -> tuple[str, random.Random]:
    """A writer's variant by its marker, and the draw its words come off (`_variant`)."""
    return f"g{generation}v{i}", random.Random(f"{WRITER}:{generation}:{i}")


def _written(generation: int, i: int, prompt: str) -> str:
    """The writer's reply in its tags: the instruction whole, where its node takes one more an element of its own, and
    the change it says it makes. *generation* is its round from 0: the `SKILL` trajectory is keyed on it."""
    # As a model asked to keep them would: every placeholder the instruction it replaces holds. Round 3's second variant
    # drops them for one nothing fills, so its arm is refused before its walk (`children.py::placeholder_failures`).
    replaced = found[1] if (found := REPLACED.search(prompt)) else ""
    kept = ["{{premises}}"] if (generation, i) == (2, 1) else dict.fromkeys(PLACEHOLDER.findall(replaced))
    tag, rng = _writing_draw(generation, i)
    said_new = _variant(tag, rng)
    # A long instruction stays long, half of it or more: an L4 outer's length budget refuses one cut to a sentence.
    long = rng.choices(WORDS, k=max(len(replaced) // 2 - len(said_new), 0) // 5)
    instruction = " ".join([said_new, *long, *kept])
    said = [f"<change>Rewrite the instruction (generation {generation}, variant {i}).</change>"]
    # Round 2's first also moves a setting, of a node the catalogue it reads lists one of.
    listed = prompt.partition(CATALOGUE)[2]
    if (generation, i) == (1, 0) and (node := COOLED.search(listed)) is not None:
        said.append(f"<settings>{json.dumps({node[1]: {'temperature': 0.2}})}</settings>")
    said.append(f'<element name="instruction">\n{instruction}\n</element>')
    # The start's first rewrite adds an element, so every later act on its line meets one no node declares.
    if (generation, i) == (0, 0) and "You may add more" in prompt:
        said.append('<element name="edge_cases">\nWhere a premise is missing, say so.\n</element>')
    return "\n".join(said)


class ByCallIdentity:
    """The offline run's `FakeLLM` policy: an answer follows what the REQUEST asks (its node, and the round
    its prompt names or the seed it sends), never who asked, how often, in what order or in what words, so
    two askers of one request read one reply, as off a bank. Each request is kept in *capture* (none: kept
    nowhere). *rebasing*, L2 answers a fork alone where one is offered (`_fork`), else steers L1, and
    every replan proposes a fork beside its plan. *cutting*, the writer thinks to its cap and says nothing, until its
    request shows it its own notes (kept beside the answer they cut)."""

    def __init__(
        self, capture: Path | None, templates: Mapping[str, Asked], *, rebasing: bool = False, cutting: bool = False
    ) -> None:
        self.capture = capture
        self.templates = templates
        self.rebasing = rebasing
        self.cutting = cutting
        self.prefixes = {node: asked.template.split("{{")[0] for node, asked in templates.items()}
        # A structured call's node, by the reply model its member declares: its wire names that model alone,
        # and an L4 cell's inner campaign sends under a manifest this run's templates do not hold.
        self.layers = {m.response_model.__name__: n for n, m in llm_nodes().items() if m.response_model}
        self.calls: dict[str, int] = {}
        # Each call's sends by asker, a resend's capture named by its own.
        self.sends: Counter[str] = Counter()
        # The captured requests an L4 cell's inner campaign sent, by file name.
        self.inner: set[str] = set()

    def _text_node(self, prompt: str) -> str:
        opened = [node for node, prefix in self.prefixes.items() if prompt.startswith(prefix)]
        node = max(opened, key=lambda node: len(self.prefixes[node]), default=None)
        if node is None or node == WRITER:
            raise KeyError(f"offline run: no llm node's template, and no writer's seed, names {prompt[:80]!r}")
        return node

    def __call__(self, body: dict[str, Any]) -> Said:
        # A retry re-sends the call's own turns, then the failed answer and the ask to mend it.
        asked = itertools.takewhile(lambda m: m["role"] != "assistant", body["messages"])
        prompt = "\n".join(str(m["content"]) for m in asked)
        schema = body.get("response_format", {}).get("json_schema")
        # A call outside a round sends no seed.
        writes = None if schema or "seed" not in body else _writing(body["seed"])
        node = schema["name"] if schema else WRITER if writes else self._text_node(prompt)
        self.calls[node] = self.calls.get(node, 0) + 1
        layer = self.layers.get(node)
        call = "{}.{}".format(*writes) if writes else self._asked(node, layer, body, prompt)
        if writes:
            content = _written(*writes, prompt)
        elif schema:
            filler = SchemaFiller(schema["schema"], node=node, call=call)
            obj = filler.fill(schema["schema"], ())
            content = json.dumps(self._shape(layer, call, obj, filler, schema["schema"], prompt))
        else:
            content = self._text(node, call, prompt)
        # Who asked names the capture, never the answer.
        asker = _asker()
        key = f"{node}_{asker and f'{asker}.'}{call}"
        attempt = self.sends[key]
        self.sends[key] += 1
        notes = f"offline notes of {key}" if writes and self.cutting else ""
        kept: dict[str, Any] = {}
        if notes and notes not in prompt:
            content, kept = "", {"notes": notes}
        said = completion(
            content, model=body["model"], id=f"offline-{node}-{call}", finish_reason="length" if kept else "stop"
        )
        if kept:
            said["choices"][0]["message"]["reasoning"] = notes
        sent = f"{key}{f'~{attempt}' if attempt else ''}.json"
        if asker:
            self.inner.add(sent)
        if self.capture is None:
            return said
        (self.capture / sent).write_text(
            json.dumps({"request": body, "response": content} | kept, indent=1, sort_keys=True, ensure_ascii=False),
            encoding="utf-8",
            # Its bytes are the request's hash in a behaviour key: one platform's newline.
            newline="\n",
        )
        return said

    def _asked(self, node: str, layer: str | None, body: dict[str, Any], prompt: str) -> str:
        """The call as its request names it: a scripted layer's by its round, from
        0, any other's by its seed, which its round and slot draw (a call outside a round sends none)."""
        if layer not in SCRIPTED:
            return str(body.get("seed", 0))
        named = ROUND_NAMED.findall(prompt)
        if len(named) != 1:
            raise KeyError(f"offline run: {node}'s prompt names the rounds {named}")
        return str(int(named[0]) - 1)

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
        if layer == "l1_critique":
            # Read off the prompt as a model would: a cluster spans the first `[#id]` marks, which are the misses'.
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
            obj["note"] = f"L2 fire {call}: the edits tried are one mechanism, stricter each time; test another."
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
    """The optimizer LLM of a *world* no journey scripted (each run a process inside it launches):
    every installed optimizer's call answered by its identity, its request kept nowhere."""
    templates: dict[str, Asked] = {}
    root = Root.from_env()
    for name in optimizer_names(root):
        templates |= rendered(select_optimizer(bench_choice(root, name), root))
    world.answering(None, templates)


type Fault = httpx.Response | httpx.RequestError


CELL_SECONDS = 1.0


class FakeBackend:
    """What answers a cell, one solver on two wires: TermNorm's at `AT`, the node graph `nodes` walked in order
    (`llm_only` unless a leg lays another), every path asked kept in `asked`; and the model's own,
    for the cells the `direct` connector sends it (`direct`, its faults filed under `LLM_WIRE`). *faults* answer
    a path's requests, in order, before the backend does; *hardness* moves each row's `k` by its
    own draw, so the δ ruler spans the rows and θ holds a level. *cell_usd* is the cost each cell
    reports, so a declared budget cuts a round (0.0 prices nothing); *priced*, that times what its prompt's marker
    costs (`PRICE`), and a `TWINS` marker answers every row as the one it names."""

    AT = "127.0.0.1:8000"
    URL = f"http://{AT}"
    # P(correct) = k/10 by marker. Potter's script: a round-1 win, then the stalls that fire L2.
    SKILL: ClassVar[dict[str | None, int]] = {
        None: 3,
        "g0v0": 7, "g0v1": 1, "g1v0": 2, "g1v1": 4, "g2v0": 3, "g2v1": 1, "g3v0": 9, "g3v1": 2,
    }  # fmt: skip
    # A *priced* script, two variants a round: round 2 offers the line's answers again, dearer and cheaper; round 3
    # again, dearer; round 4 better ones at four times the line's price.
    TWINS: ClassVar[dict[str | None, tuple[int, int]]] = {"g1v0": (0, 0), "g1v1": (0, 0), "g2v0": (0, 0)}
    PRICE: ClassVar[dict[str | None, int]] = {"g1v0": 3, "g1v1": 1, "g3v0": 4}

    def __init__(
        self,
        samples: list[Sample],
        *,
        interrupts: int = 0,
        faults: Mapping[str, Sequence[Fault]] | None = None,
        hardness: int = 0,
        cell_usd: float = 0.0,
        priced: bool = False,
    ) -> None:
        self.cell_usd = cell_usd
        self.priced = priced
        self.truth = {s.query: s.ground_truth for s in samples}
        # The terms the run's session posted (`/sessions`): a row the world holds no truth for
        # (a served world's, whose rows are the operator's) takes its truth and answers from them.
        self.terms: list[str] = []
        self.cells = 0
        self.interrupts = interrupts
        self.hardness = hardness
        self.faults = {path: list(script) for path, script in (faults or {}).items()}
        self.asked: list[str] = []
        # Every cell asked, as (prompt, query, round asking, ``None`` outside a round's loop).
        self.sent: list[tuple[str, str, int | None]] = []
        # Awaited before each cell is answered, inside the run's own task: an operator acting mid-walk.
        self.before_answer: Callable[[], Awaitable[None]] | None = None
        # An interrupt's wait for its pause (`_until_paused`), which every other cell waits on.
        self.acting: asyncio.Future[None] | None = None
        # How far apart, in loop turns, cells out at once land: each its own draw of 0 to 3 times this.
        self.lag = 1
        # Each cell reports, by its draw of six, a cost that is no measurement on one of five doors (the sixth as
        # any cell): a step's negative cost, its negative rate price alone, a zero-token step's negative cost, a
        # web search's negative cost or its NaN, on the `WEB_SEARCH_NODE` its graph then declares.
        self.unmeasured_cost = False
        # What the cells answered reported as a measured cost: all of them at `cell_usd` but those reporting none.
        self.measured_usd = 0.0
        # The graph `/pipeline` serves, one pipeline walking every node in order.
        self.nodes: dict[str, dict[str, Any]] = {"llm_only": LLM_ONLY_NODE}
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
        nodes = ({"web_search": WEB_SEARCH_NODE} if self.unmeasured_cost else {}) | self.nodes
        return {
            "name": "TermNorm",
            "version": "offline",
            "nodes": nodes,
            "pipelines": {next(iter(self.nodes)): list(nodes)},
        }

    def respond(self, request: httpx.Request, body: bytes) -> httpx.Response | Awaitable[httpx.Response] | None:
        path = request.url.path
        self.asked.append(path)
        if (fault := self._fault(path)) is not None:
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
                return self._landed(payload, request, self.matches(payload))
            case _:
                return None
        return _json(200, answer, request)

    def _fault(self, path: str) -> httpx.Response | None:
        if not (script := self.faults.get(path)):
            return None
        fault = script.pop(0)
        if isinstance(fault, httpx.RequestError):
            raise fault
        return fault

    def _landed(
        self, payload: dict[str, Any], request: httpx.Request, answer: dict[str, Any]
    ) -> httpx.Response | Awaitable[httpx.Response]:
        """*payload*'s cell answered after its own lag, in loop turns keyed on what it asks: calls out at once return
        in another order than sent, the same order in every process; while an act holds, it waits."""
        prompt = self.prompt(payload)
        self.sent.append((prompt, payload["query"], current_round()))
        hook = self.before_answer
        lag = draw("lag", self.decided(prompt), payload["query"]) % 4 * self.lag
        if not lag and hook is None and self.acting is None:
            return _json(200, answer, request)

        async def answered() -> httpx.Response:
            for _ in range(lag):
                await asyncio.sleep(0)
            if self.acting is not None:
                await asyncio.shield(self.acting)
            if hook is not None:
                _acted(hook)
            return _json(200, answer, request)

        return answered()

    def direct(self, request: httpx.Request, body: dict[str, Any]) -> httpx.Response | Awaitable[httpx.Response] | None:
        """A cell the `direct` connector sends its model itself, answered by the one solver as the completion that
        model gives; ``None`` for any other call: only a cell answers under `Answer`, or in text under a system turn."""
        *system, user = itertools.takewhile(lambda turn: turn["role"] != "assistant", body["messages"])
        schema = body.get("response_format", {}).get("json_schema")
        # A writer's continuation is a user's turn under its own (`openai_compat.py::continuation`).
        text = user["content"] in self.truth or any(turn["role"] == "system" for turn in system)
        if not (schema["name"] == direct.Answer.__name__ if schema else text):
            return None
        if (fault := self._fault(LLM_WIRE)) is not None:
            return fault
        asked = {"prompt": "\n".join(turn["content"] for turn in system), "model": body["model"]}
        payload = {"query": user["content"], "node_config": {direct.NODE: asked}}
        solved = self.matches(payload)["data"]
        said = solved[direct.RESULT_KEY][0]["candidate"]
        if schema:
            # Its answer in the slot listing it, else the last; every other slot blank.
            label, slots = said.strip("*"), schema["schema"]["properties"]
            slot = next((name for name, s in slots.items() if label in s.get("enum", ())), list(slots)[-1])
            said = json.dumps({name: label if name == slot else "" for name in slots})
        step = solved["step_tokens"][direct.NODE]
        usage = USAGE | {"prompt_tokens": step["input"], "completion_tokens": step["output"]}
        answer = completion(said, model=body["model"], usage=usage, usd=step["cost_usd"])
        answer["choices"][0]["message"]["reasoning"] = solved["reasoning_trace"]
        return self._landed(payload, request, answer)

    def prompt(self, payload: dict[str, Any]) -> str:
        """Every node's prompt the cell sent, in walk order."""
        return "\n".join(str(payload["node_config"][n]["prompt"]) for n in self.nodes)

    def decided(self, prompt: str) -> str:
        """What *prompt* decides, as the world can know it: it recognizes what came from itself, each text it
        wrote (`WRITTEN`) and each row it holds, shown as a shot, in the order shown. The rest (the
        definition's framing, the reply form the engine asks) is wording, and draws nothing."""
        shown = sorted((at, query) for query in self.truth if (at := prompt.find(query)) >= 0)
        return "\n".join([*map(self._answering, WRITTEN.findall(prompt)), *(query for _, query in shown)])

    def _answering(self, written: str) -> str:
        """The text whose answers *written* gives: its own, or its twin's on a *priced* world."""
        (tag,) = MARKER.findall(written)
        twin = self.TWINS.get(tag) if self.priced else None
        return written if twin is None else _variant(*_writing_draw(*twin))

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
        sent, marks = MARKER.findall(prompt), MARKER.findall(decided)
        cell_usd = self.cell_usd * (self.PRICE.get(sent[-1] if sent else None, 2) if self.priced else 1)
        tag = marks[-1] if marks else None
        k = self.SKILL.get(tag, 1 + draw("skill", tag) % 9)
        k += self.hardness * (draw("hard", query) % 3 - 1)
        labels: tuple[str, ...] = LABELS
        if (gt := self.truth.get(query)) is None:
            assert self.terms, f"offline: no truth and no session's terms for {query[:60]!r}"
            labels = tuple(self.terms)
            gt = labels[draw("truth", query) % len(labels)]
        label: str | None
        if draw("cell", decided, query) % 10 < k:
            label = gt
        else:
            wrong = [lab for lab in labels if lab != gt] or [gt]
            label = wrong[draw("wrong", decided, query) % len(wrong)]
        row = draw("cost", decided, query) % 6 if self.unmeasured_cost else 5
        self.measured_usd += 0.0 if row in (0, 1, 2) else cell_usd
        step: dict[str, Any] = {
            # A fitness reads its tokens, so the wording's share is one flat count.
            "input": 0 if row == 2 else 700 + len(decided) // 4,
            "output": 0 if row == 2 else 200 + draw("out", decided) % 400,
            **({"rate_priced_usd": -0.5} if row == 1 else {"cost_usd": -0.5 if row in (0, 2) else cell_usd}),
            "model": str(node_cfg["model"]),
            "served_by": "OfflineHost",
            "finish_reason": "stop",
            "reasoning": 0,
            "cache_write": 0,
        }
        web = (
            {3: {"web_cost": {"usd": -0.5}}, 4: {"web_cost": {"usd": float("nan")}}}.get(
                row, {"web_cost": {"usd": 0.0}}
            )
            if self.unmeasured_cost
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
                "diagnostics": {"step_statuses": {terminal: "success"}, "warnings": []},
                "step_timings": {terminal: CELL_SECONDS},
                "step_tokens": {terminal: step},
                "total_time": 1.0,
                "terminal_node": terminal,
            },
        }


def _acted(act: Callable[[], Awaitable[None]]) -> None:
    """*act* run whole in a loop of its own while the run's loop waits on it: a command's thread hops last as
    long as the machine makes them, so on the run's loop no cell lands and no timer wakes a phase while it acts."""

    async def whole() -> None:
        await act()

    with ThreadPoolExecutor(1) as one:
        one.submit(contextvars.copy_context().run, asyncio.run, whole()).result()


async def _until_paused() -> None:
    """Until the run whose task asks reads its pause, woken by its command log's ring: no clock."""
    pause = run_scope().pause
    assert pause is not None, "an interrupt lands inside a run"
    await Listening().until(lambda: pause.pause_requested() or None, *pause.rung_by)


async def _never() -> httpx.Response:
    await asyncio.Event().wait()
    raise AssertionError("unreachable")


# The hosts OpenRouter lists any model on, a tag's name as a reply served by it carries it (`completion`'s ``provider``).
HOSTS = {"offlinehost": "OfflineHost", "secondhost": "SecondHost"}


def openrouter_endpoints() -> dict[str, Any]:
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
                    "supported_parameters": sorted(
                        PROVIDER_REQUEST_PARAMS | {"reasoning", "structured_outputs", "tools"}
                    ),
                }
                for tag, name in HOSTS.items()
            ]
        }
    }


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
    """The world: the backend at its address, an LLM on any of its wires
    and its key check, the model catalogue (empty unless a journey lists one), the
    upstream price list (the bundled floor unless a journey says what it lists or kills it), a sign-in provider's token endpoint
    once a journey says what it answers; anything else is named in `unrouted` and refused."""

    def __init__(self, llm: FakeLLM, backend: FakeBackend) -> None:
        self.llm = llm
        self.backend = backend
        # The model catalogue: empty unless a journey lists one, so a run reads the measured profiles.
        self.catalogue: list[dict[str, Any]] = []
        # Upstream's rows, `provider/model` -> its per-token costs, as `refresh_rates` fetches them:
        # the bundled floor, unless a journey says what upstream lists.
        self.rates: dict[str, dict[str, Any]] = json.loads(_bundled_listing())
        # `host/path` of a token endpoint -> the (status, body) it answers every code with.
        self.token_endpoints: dict[str, tuple[int, dict[str, Any]]] = {}
        self.unrouted: set[str] = set()
        # Whether the first of `HOSTS` refuses every send, with no bill; and how many it did.
        self.refusing = False
        self.refused = 0

    @classmethod
    def idle(cls) -> Router:
        """The world before anyone says what it answers: every LLM call `ok`, a backend of no rows."""
        return cls(FakeLLM(lambda _body: "ok"), FakeBackend([]))

    def scripted(
        self, capture: Path, templates: dict[str, Asked], samples: list[Sample], **backend: Any
    ) -> ByCallIdentity:
        """The world answering a run's script: its LLM `answering` *templates*, a backend on
        *samples* (*backend* its knobs). Every journey's and every fact's script is laid here, so
        one build serves the offline run and the suite."""
        self.backend = FakeBackend(samples, **backend)
        return self.answering(capture, templates)

    def answering(self, capture: Path | None, templates: dict[str, Asked]) -> ByCallIdentity:
        """Every LLM call answered by its identity off *templates*, each request kept under
        *capture* (none: kept nowhere); the backend stays as it stands."""
        if capture is not None:
            capture.mkdir(parents=True, exist_ok=True)
        said = ByCallIdentity(capture, templates)
        self.llm.says = said
        return said

    def route(self, request: httpx.Request, body: bytes) -> httpx.Response | Awaitable[httpx.Response]:
        u = urlsplit(str(request.url))
        answered = None
        if u.netloc == FakeBackend.AT:
            answered = self.backend.respond(request, body)
        elif u.path.endswith(LLM_WIRE):
            sent = json.loads(body)
            tag, name = next(iter(HOSTS.items()))
            if self.refusing and u.netloc == "openrouter.ai" and tag not in sent["provider"].get("ignore", ()):
                self.refused += 1
                said = {"message": "offline: this host refuses", "metadata": {"provider_name": name}}
                return _json(400, {"error": said}, request)
            answered = self.backend.direct(request, sent) or self.llm.reply(request, sent)
        elif f"{u.netloc}{u.path}" == "openrouter.ai/api/v1/models":
            answered = _json(200, {"data": self.catalogue}, request)
        elif request.method == "GET" and f"{u.scheme}://{u.netloc}{u.path}" in _key_checks():
            # Every key the world holds is one its provider accepts.
            answered = _json(200, {"data": []}, request)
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
            return _Body(json.dumps(openrouter_endpoints()).encode())
        if target == UPSTREAM_URL:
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

    def restore() -> None:
        doors()
        wire["held_wait"], termnorm.env_block.ENDPOINTS, beats["sleep_measuring_suspend"], cells["stopwatch"] = real

    return restore


def child(code: str, *argv: str) -> list[str]:
    """The command line a fact spawns a child process by: *code* runs as `python -c` runs it, *argv*
    its arguments, inside this world (`run_child`)."""
    return [sys.executable, "-X", "utf8", __file__, code, *argv]


# A job's own process, spawned from inside a world: the worker `spawning.command` names, run as
# `python -m` runs it on its job id, its optimizer calls answered by `optimizer`.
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
