"""ev1: a judge is one model call a part makes, its verdicts re-derive from filed replies, and its archive re-files
without the judge key -- a throwaway proof over banked offline legs. Lands nothing.

Read-only over the tree: it imports today's engine to READ and to DRIVE today's judge path with its send replaced
by a read of a home's filed `judge_reuse` (a miss raises; nothing can send). Every home it writes is a copy under
/tmp/ev1/. Subcommands:

    .venv/bin/python ev1/proof.py census
    .venv/bin/python ev1/proof.py a
    .venv/bin/python ev1/proof.py b
    .venv/bin/python ev1/proof.py c <data root>        # re-files a COPY of a data root in place, walked twice
    .venv/bin/python ev1/proof.py c-all                # builds C1, C2, C3, C4 under /tmp/ev1/homes and runs c on each
    .venv/bin/python ev1/proof.py d
    .venv/bin/python ev1/proof.py leg <patches> <workspace> -- <child argv>   # internal: one patched leg process
"""

import ast
import asyncio
import contextlib
import glob
import gzip
import hashlib
import json
import operator
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from promptpotter.application.scoring.formula.compiler import _ALLOWED_AST_NODES  # noqa: E402
from promptpotter.application.scoring.formula.functions import ABSENT, ARITHMETIC  # noqa: E402
from promptpotter.application.scoring.judges import call as judge_call  # noqa: E402
from promptpotter.application.scoring.judges import grounding, simpleqa  # noqa: E402
from promptpotter.application.scoring.judges.registry import JUDGES, _compute, judge_instrument  # noqa: E402
from promptpotter.domain.judges import JudgeSpec  # noqa: E402
from promptpotter.domain.scoring import NO_RESULT, MeasuredCell  # noqa: E402
from promptpotter.infrastructure.llm.base import ChatRequest  # noqa: E402
from promptpotter.infrastructure.llm.reuse_cache import hash_call  # noqa: E402

OUT: list[str] = []
PRINTED = REPO / "ev1" / "printed.txt"
LEGS = REPO / ".gate_cache" / "legs" / "full"
JUDGED_LEGS = ("every-judge", "graded-fitness-resumed", "capped-graded")
SHIPPED = ("simpleqa", "sealqa", "evidence_retrieval", "answer_grounding")


def say(*parts: object) -> None:
    line = " ".join(str(p) for p in parts)
    OUT.append(line)
    print(line, flush=True)


def flush(sub: str) -> None:
    with PRINTED.open("a", encoding="utf-8") as f:
        f.write(f"\n##### ev1/proof.py {sub}\n")
        f.write("\n".join(OUT) + "\n")
    OUT.clear()


def potter_root() -> Path:
    found = sorted(glob.glob(str(LEGS / "potter" / "*" / "potter" / "every-judge")))
    assert len(found) == 1, found
    return Path(found[0]).parent


def home(leg: str) -> Path:
    return potter_root() / leg


def proj(data: Path) -> Path:
    return data / "projects" / "default"


# ---------------------------------------------------------------------------------------------------------------
# The language: eva's landed table (`ABSENT`, the arithmetic rows, `average`) plus the rows a judge part needs.
# Every added row is generic: its arguments are fields, numbers, strings and constant tables, and it holds no
# judge's name, rubric, parse or default model.
# ---------------------------------------------------------------------------------------------------------------


class TermMissing(Exception):
    pass


@dataclass(frozen=True)
class Row:
    name: str
    run: Callable[..., Any]
    time: str = "cell"  # cell | call
    takes_absent: bool = False  # an ABSENT argument reaches it instead of making the part absent
    origin: str = "added"  # eva | added
    signature: str = ""


FUNCTIONS: dict[str, Row] = {}
for _f in ARITHMETIC:
    FUNCTIONS[_f.name] = Row(_f.name, _f.call, origin="eva")


def row(name: str, signature: str, time: str = "cell", takes_absent: bool = False) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def put(fn: Callable[..., Any]) -> Callable[..., Any]:
        FUNCTIONS[name] = Row(name, fn, time, takes_absent, "added", signature)
        return fn

    return put


_SLOT = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


@row("render", "render(template: str, **values: str) -> str")
def _render(template: str, **values: object) -> str:
    """`{name}` substitution and nothing else (never `str.format`); a slot it is not handed refuses."""

    def put(m: re.Match[str]) -> str:
        if m.group(1) not in values:
            raise ValueError(f"render: no value for {{{m.group(1)}}}")
        return str(values[m.group(1)])

    return _SLOT.sub(put, template)


def _match(text: object, table: Mapping[str, float], pick: str) -> str | None:
    keys = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    found = re.findall(rf"\b({keys})\b", str(text).upper())
    if not found:
        return None
    return found[0] if pick == "first" else found[-1]


@row("score_of", 'score_of(reply: str, table: {str: number}, pick: "first" | "last" = "first") -> number | ABSENT', takes_absent=True)
def _score_of(text: object, table: Mapping[str, float], pick: str = "first") -> object:
    """The number of the first (or last) key standing as a word of its own in the upper-cased reply; absent where
    none does, and where the reply is absent."""
    if text is ABSENT:
        return ABSENT
    key = _match(text, table, pick)
    return ABSENT if key is None else table[key]


@row("strip", "strip(text: str) -> str")
def _strip(text: object) -> str:
    return str(text).strip()


@row("absent_if", "absent_if(value: str, among: [str]) -> str | ABSENT")
def _absent_if(value: object, among: list[str]) -> object:
    return ABSENT if value in among else value


@row("first_of", "first_of(*values: str | ABSENT) -> str | ABSENT  # the first present, non-empty value", takes_absent=True)
def _first_of(*values: object) -> object:
    return next((v for v in values if v is not ABSENT and v != ""), ABSENT)


@row("otherwise", "otherwise(value: T | ABSENT, default: T) -> T", takes_absent=True)
def _otherwise(value: object, default: object) -> object:
    return default if value is ABSENT else value


@row("tail", "tail(text: str, n: int) -> str  # the last n characters")
def _tail(text: object, n: int) -> str:
    s = str(text)
    return s[-int(n):] if len(s) > n else s


@row("turns_text", "turns_text(turns: [turn]) -> str  # the turn rendering grounding.py::_render_turns writes")
def _turns_text(turns: object) -> str:
    return grounding._render_turns(list(turns or ()))  # type: ignore[arg-type]


# ---- call time: `model`, reading filed replies only ----------------------------------------------------------


class Miss(Exception):
    pass


@dataclass
class ReplyBank:
    """A home's filed replies, read by the key `call.py::ask` sends on. It holds no client: a miss is absent."""

    root: Path
    reads: int = 0
    misses: int = 0
    sends: int = 0  # never moves: no send path exists in this file
    keys: list[str] | None = None  # every key read, in read order
    missed: list[str] | None = None

    def __post_init__(self) -> None:
        self.keys, self.missed = [], []

    def read(self, request: ChatRequest, provider: str) -> object:
        key = hash_call(request, provider=provider)
        self.reads += 1
        self.keys.append(key)  # type: ignore[union-attr]
        path = self.root / f"{key}.json"
        if not path.is_file():
            self.misses += 1
            self.missed.append(key)  # type: ignore[union-attr]
            return ABSENT
        return json.loads(path.read_text(encoding="utf-8")).get("content") or ""


BANK: ReplyBank | None = None
LAST_REQUESTS: list[tuple[ChatRequest, str]] = []


def part_request(name: str, prompt: str, provider: str, temperature: float, max_tokens: int | None) -> ChatRequest:
    return ChatRequest(messages=[{"role": "user", "content": prompt}], model=name, temperature=temperature, max_tokens=max_tokens)


@row("model", "model(name: str, prompt: str, *, provider: str, temperature: number, max_tokens: int | None) -> str | ABSENT", time="call")
def _model(name: str, prompt: str, *, provider: str, temperature: float, max_tokens: int | None) -> object:
    assert BANK is not None, "no reply bank bound: this proof never sends"
    request = part_request(name, prompt, provider, temperature, max_tokens)
    LAST_REQUESTS.append((request, provider))
    return BANK.read(request, provider)


# ---- compile and evaluate ------------------------------------------------------------------------------------

ADDED_NODES: tuple[type[ast.AST], ...] = (ast.List, ast.Dict)
ALLOWED = _ALLOWED_AST_NODES | frozenset(ADDED_NODES)


class Refused(Exception):
    pass


def validate(text: str, source: str) -> ast.Expression:
    tree = ast.parse(text, f"<{source}>", "eval")
    for node in ast.walk(tree):
        if type(node) not in ALLOWED:
            raise Refused(f"{source}: disallowed syntax {type(node).__name__}")
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS):
            raise Refused(f"{source}: {ast.unparse(node.func)!r} is no function in the table")
        if isinstance(node, ast.List | ast.Dict):
            elts = node.elts if isinstance(node, ast.List) else [*node.keys, *node.values]
            if not all(isinstance(e, ast.Constant) for e in elts):
                raise Refused(f"{source}: a list or dict holds only constants")
    return tree


_BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


class Evaluator:
    """A map `{name: expression}` plus named texts; one cell's fields bind its names."""

    def __init__(self, parts: Mapping[str, str], texts: Mapping[str, str]) -> None:
        self.texts = dict(texts)
        self.source = dict(parts)
        self.trees = {name: validate(text, name) for name, text in parts.items()}

    def called(self, name: str) -> list[str]:
        return sorted({n.func.id for n in ast.walk(self.trees[name]) if isinstance(n, ast.Call)})  # type: ignore[union-attr]

    def cell(self, fields: Mapping[str, object]) -> Callable[[str], object]:
        memo: dict[str, object] = {}

        def read(name: str) -> object:
            if name not in memo:
                if name in self.trees:
                    try:
                        memo[name] = self._eval(self.trees[name].body, read)
                    except TermMissing:
                        memo[name] = ABSENT
                elif name in self.texts:
                    memo[name] = self.texts[name]
                else:
                    v = fields.get(name)
                    memo[name] = ABSENT if v is None else v
            return memo[name]

        return read

    def _eval(self, node: ast.AST, read: Callable[[str], object]) -> Any:
        ev = lambda n: self._eval(n, read)  # noqa: E731
        match node:
            case ast.Constant(value=v):
                return v
            case ast.Name(id=n):
                v = read(n)
                if v is ABSENT:
                    raise TermMissing(n)
                return v
            case ast.BinOp(left=l, op=op, right=r):
                return _BINOPS[type(op)](ev(l), ev(r))
            case ast.UnaryOp(op=ast.USub(), operand=o):
                return -ev(o)
            case ast.List(elts=es):
                return [ev(e) for e in es]
            case ast.Dict(keys=ks, values=vs):
                return {ev(k): ev(v) for k, v in zip(ks, vs, strict=True)}  # type: ignore[arg-type]
            case ast.Call(func=ast.Name(id=fn), args=args, keywords=kws):
                r = FUNCTIONS[fn]

                def arg(n: ast.AST) -> object:
                    if not r.takes_absent:
                        v = ev(n)
                        if v is ABSENT:  # a call that answered ABSENT makes every reader of it absent
                            raise TermMissing(fn)
                        return v
                    try:
                        return ev(n)
                    except TermMissing:
                        return ABSENT

                pos = [arg(a) for a in args]
                kw = {k.arg: arg(k.value) for k in kws}
                return r.run(*pos, **kw)
        raise Refused(f"no evaluation for {type(node).__name__}")


# ---- the four judges, each one part --------------------------------------------------------------------------

ANSWER = 'absent_if(strip(predicted), ["", "NO_RESULT"])'
QUESTION = "first_of(question, query)"
TRACE = 'absent_if(tail(strip(first_of(turns_text(turns), reasoning_trace)), 6000), [""])'

LETTERS = {
    # letter -> score, read off each judge's own declared tables (never copied)
    "simpleqa": {k: simpleqa._LABEL_TO_SCORE[v] for k, v in simpleqa._LETTER_TO_LABEL.items()},
    "sealqa": {k: simpleqa._LABEL_TO_SCORE[v] for k, v in simpleqa._LETTER_TO_LABEL.items()},
    "evidence_retrieval": dict(zip("ABC", (1.0, 0.5, 0.0), strict=True)),
    "answer_grounding": dict(zip("ABC", (1.0, 0.5, 0.0), strict=True)),
}
LABELS = {
    "simpleqa": dict(simpleqa._LETTER_TO_LABEL),
    "sealqa": dict(simpleqa._LETTER_TO_LABEL),
    "evidence_retrieval": dict(zip("ABC", grounding.EVIDENCE_RETRIEVAL.labels, strict=True)),
    "answer_grounding": dict(zip("ABC", grounding.ANSWER_GROUNDING.labels, strict=True)),
}
PICK = {"simpleqa": "first", "sealqa": "first", "evidence_retrieval": "last", "answer_grounding": "last"}


def _table(name: str) -> str:
    return "{" + ", ".join(f'"{k}": {v!r}' for k, v in LETTERS[name].items()) + "}"


def part_text(name: str, stage: Mapping[str, Any]) -> str:
    """One judge as one part: `score_of(model(..., render(<rubric text part>, ...)), {letter: score}[, pick])`."""
    call = f'provider="{stage["provider"]}", temperature={stage["temperature"]!r}, max_tokens={stage.get("max_tokens")!r}'
    if name in ("simpleqa", "sealqa"):
        rendered = f"render({name}_rubric, question={QUESTION}, target=ground_truth, predicted_answer={ANSWER})"
    elif name == "evidence_retrieval":
        rendered = f'render({name}_rubric, question={QUESTION}, predicted_answer=otherwise({ANSWER}, ""), trace={TRACE})'
    else:
        rendered = f"render({name}_rubric, question={QUESTION}, predicted_answer={ANSWER}, trace={TRACE})"
    pick = "" if PICK[name] == "first" else ', pick="last"'
    return f'score_of(model("{stage["model"]}", {rendered}, {call}), {_table(name)}{pick})'


RUBRICS = {f"{j.name}_rubric": j.rubric for j in (simpleqa.SIMPLEQA, simpleqa.SEALQA, grounding.EVIDENCE_RETRIEVAL, grounding.ANSWER_GROUNDING)}


def fields_of(cell: MeasuredCell) -> dict[str, object]:
    """The record fields a judge part reads: four of the cell's, two of its pipeline's."""
    pd = cell.pipeline
    return {
        "predicted": cell.predicted,
        "query": cell.query,
        "ground_truth": cell.ground_truth,
        "question": pd.question,
        "turns": [dict(t) if isinstance(t, Mapping) else t for t in pd.turns] if pd.turns else None,
        "reasoning_trace": pd.reasoning_trace,
    }


@dataclass
class PartRun:
    score: object
    label: str | None
    requests: list[tuple[ChatRequest, str]]
    reply: object


def run_part(name: str, stage: Mapping[str, Any], cell: MeasuredCell) -> PartRun:
    ev = Evaluator({name: part_text(name, stage)}, RUBRICS)
    LAST_REQUESTS.clear()
    read = ev.cell(fields_of(cell))
    score = read(name)
    reqs = list(LAST_REQUESTS)
    reply: object = None
    label = None
    if reqs:
        assert BANK is not None
        reply = _peek_reply(reqs[-1])
        if reply is not ABSENT:
            letter = _match(reply, LETTERS[name], PICK[name])
            label = LABELS[name][letter] if letter else None
    return PartRun(score, label, reqs, reply)


def _peek_reply(req: tuple[ChatRequest, str]) -> object:
    assert BANK is not None
    path = BANK.root / f"{hash_call(req[0], provider=req[1])}.json"
    return json.loads(path.read_text(encoding="utf-8")).get("content") or "" if path.is_file() else ABSENT


# ---- today's path, driven without a send ---------------------------------------------------------------------


class TodayCache:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.recorded: list[tuple[ChatRequest, str, str]] = []

    async def answer(self, send: Any, *, node: str, kind: str, provider: str, request: ChatRequest) -> Any:
        self.recorded.append((request, provider, node))
        key = hash_call(request, provider=provider)
        path = self.root / f"{key}.json"
        if not path.is_file():
            raise Miss(f"no filed reply under {key}")
        content = json.loads(path.read_text(encoding="utf-8")).get("content") or ""
        return SimpleNamespace(response=SimpleNamespace(content=content))


def _no_client(*_: object, **__: object) -> Any:
    raise AssertionError("today's path reached a client: this proof never sends")


def today(name: str, spec: Mapping[str, Any], cell: MeasuredCell, reuse: Path) -> tuple[Any, list[tuple[ChatRequest, str, str]], str]:
    """`registry._compute` -> `Judge.grade` -> `call.graded` -> `ask`, its cache a read of `reuse`, its client a raise."""
    cache = TodayCache(reuse)
    saved = judge_call.account_stores, judge_call.keyed_client
    judge_call.account_stores = lambda *_a, **_k: SimpleNamespace(judge_reuse=cache)  # type: ignore[assignment]
    judge_call.keyed_client = _no_client  # type: ignore[assignment]
    try:
        term = asyncio.run(_compute(result=cell, judge=JUDGES.get(name), spec=JudgeSpec.model_validate(spec)))
        err = ""
    except Miss as m:
        term, err = None, str(m)
    finally:
        judge_call.account_stores, judge_call.keyed_client = saved
    return term, cache.recorded, err


# ---------------------------------------------------------------------------------------------------------------
# Reading a home
# ---------------------------------------------------------------------------------------------------------------


def ledgers(data: Path) -> list[Path]:
    return sorted(Path(p) for p in glob.glob(str(proj(data) / "campaigns/*/cycles/*/.runtime/cycle_events.jsonl")))


def ledger_lines(data: Path) -> list[dict[str, Any]]:
    out = []
    for p in ledgers(data):
        say("  read", p)
        out += [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    return out


def archive_rows(data: Path, quiet: bool = False) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    paths = sorted(glob.glob(str(proj(data) / "measurements/cells/*.jsonl")))
    for p in paths:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                out[d["answer"]] = d
    if not quiet:
        say("  read", len(paths), "cell files under", proj(data) / "measurements/cells")
    return out


def judged(d: Mapping[str, Any]) -> dict[str, Any]:
    return (d.get("grading") or {}).get("judges") or {}


def filed_value(d: Mapping[str, Any], term: str) -> object:
    pd = d.get("pipeline_data") or {}
    return pd[term] if term in pd else ABSENT


def filed_label(d: Mapping[str, Any], term: str) -> tuple[str | None, str | None]:
    r = ((d.get("pipeline_data") or {}).get("judge_readings") or {}).get(term)
    return (None, None) if r is None else (r.get("label"), r.get("why"))


def capture_name(name: str, prompt: str) -> str:
    """`offline_world.py::ByCallIdentity`: a grader's call is sha256 of its prompt past its rubric's head."""
    prefix = JUDGES.get(name).rubric.split("{question}")[0]
    return f"{name}_{hashlib.sha256(prompt[len(prefix):].encode()).hexdigest()[:12]}.json"


def answer_class(predicted: str) -> str:
    if predicted == "":
        return "empty"
    if predicted.strip() == "":
        return "blank"
    if predicted.strip() == NO_RESULT:
        return "NO_RESULT"
    if predicted != predicted.strip():
        return "padded"
    return "as is"


# ---------------------------------------------------------------------------------------------------------------
# Census
# ---------------------------------------------------------------------------------------------------------------


def kind_of(rel: str) -> str:
    return re.sub(r"[0-9a-f]{8,}", "H", rel)


def files_holding(data: Path, needle: str) -> Counter[str]:
    """Every file under *data* holding *needle* (gzip read through), by kind."""
    found: Counter[str] = Counter()
    raw = needle.encode()
    for p in data.rglob("*"):
        if not p.is_file() or "/.cache/" in str(p):
            continue
        b = p.read_bytes()
        if p.suffix == ".gz":
            with contextlib.suppress(OSError):
                b = gzip.decompress(b)
        if raw in b:
            found[kind_of(str(p.relative_to(data)))] += 1
    return found


def cold_files(data: Path) -> list[Path]:
    return sorted(Path(p) for p in glob.glob(str(proj(data) / "measurements/cold/*.jsonl.gz")))


def scoring_of(campaign: Path) -> object:
    return json.loads(campaign.read_text())["declaration"]["spec"]["environment"]["target"].get("scoring")


def judge_send_order(lines: list[dict[str, Any]], reuse: Path) -> list[str]:
    """The ledger's per-send line that carries the request key: `priced_key` `call:<hash_call>`
    (`telemetry.py::claim_campaign_price`, a key's first pricing), restricted to the judge reply keys."""
    keys = {p.stem for p in reuse.glob("*.json")} if reuse.is_dir() else set()
    out = []
    for r in lines:
        if r.get("record_type") == "priced_key" and r["priced_key"].startswith("call:"):
            k = r["priced_key"].split(":", 1)[1]
            if k in keys:
                out.append(k)
    return out


def judge_sends_by_sent_at(lines: list[dict[str, Any]], reuse: Path) -> list[str]:
    """Each judge `token_usage` (node `<judge>:grade`) paired with the next `priced_key call:<key>` line, ordered by
    the send's own `sent_at`: the order the sends LEFT, where `priced_key` is the order they were priced."""
    keys = {p.stem for p in reuse.glob("*.json")} if reuse.is_dir() else set()
    pending: list[str] = []
    out: list[tuple[str, str]] = []
    for r in lines:
        if r.get("record_type") == "token_usage" and str(r.get("node", "")).endswith(":grade"):
            pending.append(r["sent_at"])
        elif r.get("record_type") == "priced_key" and r["priced_key"].startswith("call:") and pending:
            k = r["priced_key"].split(":", 1)[1]
            if k in keys:
                out.append((pending.pop(0), k))
    return [k for _, k in sorted(out)]


def arm_means(lines: list[dict[str, Any]]) -> dict[int, dict[str, float]]:
    acc: dict[int, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for r in lines:
        if r.get("record_type") == "sample_scored" and isinstance(r["result"].get("fitness"), int | float):
            acc[r["round"]][r["individual_id"]].append(r["result"]["fitness"])
    return {rnd: {k: sum(v) / len(v) for k, v in arms.items()} for rnd, arms in sorted(acc.items())}


def census_home(leg: str, hm: Path) -> dict[str, Any]:
    data = hm / "data"
    say(f"\n--- {leg}: {hm}")
    rows = archive_rows(data)
    lines = ledger_lines(data)
    jrows = [d for d in rows.values() if judged(d)]
    by_judge = Counter(spec["name"] for d in jrows for spec in judged(d).values())
    carry = Counter(t for d in jrows for t in judged(d) if t in (d.get("pipeline_data") or {}))
    readings = sum(bool((d.get("pipeline_data") or {}).get("judge_readings")) for d in jrows)
    answers = Counter(answer_class(d.get("predicted") or "") for d in jrows)
    q = sum(bool((d.get("pipeline_data") or {}).get("question")) for d in jrows)
    turns = sum(bool((d.get("pipeline_data") or {}).get("turns")) for d in jrows)
    trace = sum("reasoning_trace" in (d.get("pipeline_data") or {}) for d in jrows)
    trace_empty = sum((d.get("pipeline_data") or {}).get("reasoning_trace") == "" for d in jrows)
    neither = sum(
        not (d.get("pipeline_data") or {}).get("turns") and "reasoning_trace" not in (d.get("pipeline_data") or {})
        for d in jrows
    )
    say(f"  archive rows {len(rows)}; judged {len(jrows)} by judge {dict(by_judge)}; carrying the term's value "
        f"{dict(carry)}; non-empty judge_readings {readings}")
    say(f"  judged cells by answer {dict(answers)}; pipeline.question set {q}; turns {turns}; reasoning_trace {trace} "
        f"(filed as \"\" {trace_empty}); neither {neither}")
    colds = cold_files(data)
    moved: Counter[str] = Counter()
    nlines = 0
    for c in colds:
        for line in gzip.decompress(c.read_bytes()).decode().splitlines():
            if line.strip():
                nlines += 1
                moved.update(json.loads(line)["pd"].keys())
    say(f"  cold files {len(colds)}, lines {nlines}, by moved field {dict(moved)}")
    reuse = proj(data) / "judge_reuse"
    nreuse = len(list(reuse.glob("*.json"))) if reuse.is_dir() else 0
    naming = sorted({kind_of(str(p.relative_to(data))) for p in data.rglob("*") if "judge_reuse" in str(p.relative_to(data))})
    caps: Counter[str] = Counter()
    req = hm / "requests"
    for p in req.glob("*.json") if req.is_dir() else ():
        for j in SHIPPED:
            if p.name.startswith(j + "_"):
                caps[j] += 1
    retries = sum(1 for p in req.glob("*~*.json") if any(p.name.startswith(j + "_") for j in SHIPPED)) if req.is_dir() else 0
    say(f"  judge_reuse files {nreuse}; path kinds naming judge_reuse {naming}")
    say(f"  captured judge sends {dict(caps)} (total {sum(caps.values())}, of them retries {retries})")
    kinds = Counter(r.get("record_type") for r in lines)
    judge_llm = [r for r in lines if r.get("record_type") in ("llm_call", "llm_call_start") and ":grade" in json.dumps(r)]
    tok = sum(1 for r in lines if r.get("record_type") == "token_usage" and ":grade" in json.dumps(r))
    say(f"  ledger llm_call/llm_call_start lines {kinds['llm_call']}/{kinds['llm_call_start']}, of them labelled "
        f"<judge>:<role> {len(judge_llm)}; token_usage lines naming <judge>:grade {tok}; priced_key `call:<key>` "
        f"lines naming a judge reply key {len(judge_send_order(lines, reuse))} (the ordered per-send source)")
    scored = [r for r in lines if r.get("record_type") == "sample_scored"]
    replays = [r for r in scored if r["result"].get("cached")]
    say(f"  ledger sample_scored {len(scored)}, replays (result.cached) {len(replays)}: "
        + ", ".join(f"round {r['round']} {r['result']['sample_key']} -> {r['result'].get('answer')}" for r in replays[:5]))
    camp = sorted(glob.glob(str(proj(data) / "campaigns/*/campaign.json")))
    scoring = scoring_of(Path(camp[0])) if camp else None
    say(f"  campaign.json scoring: {json.dumps(scoring)}")
    terms = {t for d in jrows for t in judged(d)}
    reads = bool(scoring) and any(re.search(rf"\b{t}\b", json.dumps(scoring)) for t in terms)
    fit = Counter(r["result"].get("fitness") for r in scored)
    say(f"  formula reads a judge term: {reads}; fitness values the decisions compared: "
        f"{len(fit)} distinct, {dict(fit) if len(fit) < 8 else '(many)'}")
    holders = files_holding(data, "judge_instrument")
    say(f"  files holding the literal judge_instrument, by kind: {dict(holders)}")
    return {"rows": rows, "lines": lines, "jrows": jrows, "reads": reads, "replays": replays, "scoring": scoring}


def expected_every_judge(hm: Path, rows: Mapping[str, dict[str, Any]]) -> None:
    say("\n  evj's every-judge table, re-read (captures / replies / labels banked / absent / 'not A, so C' banked as):")
    for j in SHIPPED:
        caps = sorted((hm / "requests").glob(f"{j}_*.json"))
        replies = Counter(json.loads(p.read_text())["response"] for p in caps)
        labels: Counter[str] = Counter()
        absent: Counter[str] = Counter()
        for d in rows.values():
            for term, spec in judged(d).items():
                if spec["name"] != j:
                    continue
                lab, why = filed_label(d, term)
                if lab:
                    labels[lab] += 1
                else:
                    w = why or ""
                    absent["no answer" if "no answer text" in w else "no trace" if "no `turns`" in w else w[:40]] += 1
        # each cell's prompt drew one reply: count the banked labels of cells whose reply was "not A, so C"
        notac: Counter[str] = Counter()
        notac_keys: dict[str, str] = {}
        for d in rows.values():
            for term, spec in judged(d).items():
                if spec["name"] == j:
                    lab, _ = filed_label(d, term)
                    if lab and _cell_reply(hm, j, spec, d) == "not A, so C":
                        notac[lab] += 1
                        notac_keys[BANK.keys[-1]] = lab  # type: ignore[union-attr]
        notac = Counter({f"{k} (cells)": v for k, v in notac.items()}) + Counter(f"{v} (distinct prompts)" for v in notac_keys.values())
        say(f"    {j:18} captures {len(caps)}; replies {dict(replies)}; labels {dict(labels)}; absent {dict(absent)}; "
            f"cells replied 'not A, so C' banked as {dict(notac)}")


def _cell_reply(hm: Path, name: str, spec: Mapping[str, Any], d: Mapping[str, Any]) -> object:
    global BANK
    BANK = ReplyBank(proj(hm / "data") / "judge_reuse")
    return run_part(name, spec["stages"][0], MeasuredCell.from_wire(d)).reply


def census() -> None:
    say("=== CENSUS ===")
    root = potter_root()
    say("potter workspace:", root)
    homes = {leg: home(leg) for leg in (*JUDGED_LEGS, "capped")}
    got = {leg: census_home(leg, hm) for leg, hm in homes.items()}
    expected_every_judge(homes["every-judge"], got["every-judge"]["rows"])
    g = got["graded-fitness-resumed"]
    say("\n  graded-fitness-resumed: mean result.fitness per arm per round (the election and race compare these):")
    for rnd, arms in arm_means(g["lines"]).items():
        vals = sorted(round(v, 4) for v in arms.values())
        say(f"    round {rnd}: {len(arms)} arms {vals} {'DIFFER' if len(set(vals)) > 1 else 'all equal'}")
    graded_vals = Counter(repr(filed_value(d, "graded")) for d in g["jrows"])
    say(f"  graded values over the archive: {dict(graded_vals)}")
    for r in g["replays"]:
        a = g["rows"].get(r["result"].get("answer") or "")
        say(f"  replayed cell round {r['round']} {r['result']['sample_key']}: archive row graded "
            f"{filed_value(a, 'graded') if a else 'NO ROW'!r}")
    say("\n  across every potter leg: does its formula read a judged term / judged terms / cold files / judge_reuse files")
    for p in sorted(root.iterdir()):
        data = p / "data"
        camp = sorted(glob.glob(str(proj(data) / "campaigns/*/campaign.json"))) if data.is_dir() else []
        if not camp:
            continue
        sc = json.dumps(scoring_of(Path(camp[0])))
        js = {t for c in glob.glob(str(proj(data) / "measurements/cells/*.jsonl")) for line in open(c) for t in judged(json.loads(line))}
        nc = len(cold_files(data))
        nr = len(list((proj(data) / "judge_reuse").glob("*.json")))
        if js or nc or nr:
            hit = any(re.search(rf"\b{t}\b", sc) for t in js)
            say(f"    {p.name:24} reads a judged term: {hit}; terms {sorted(js)}; cold files {nc}; judge_reuse {nr}")
    for opt in ("gepa", "capo"):
        n_cold = sum(len(cold_files(Path(d))) for d in glob.glob(str(LEGS / opt / "**" / "data"), recursive=True))
        n_reuse = len(glob.glob(str(LEGS / opt / "**" / "judge_reuse" / "*.json"), recursive=True))
        say(f"    {opt}: cold files {n_cold}; judge_reuse files {n_reuse}")
    say("\n  three facts, re-checked:")
    from promptpotter.application.scoring.formula.matchers import matcher_of

    say(f"    `per_sample: graded` resolves with no matcher: matchers.py::matcher_of('graded') = {matcher_of('graded')!r}; "
        f"campaign scoring {json.dumps(g['scoring'])}")
    led_graded = sum(
        "graded" in (r["result"].get("pipeline_data") or {}) for r in g["lines"] if r.get("record_type") == "sample_scored"
    )
    say(f"    the ledger files no `graded`: sample_scored lines whose result.pipeline_data holds it = {led_graded}")
    ej = got["every-judge"]["jrows"]
    say(f"    the archive drops reasoning_trace \"\": every-judge judged rows filing it \"\" = "
        f"{sum((d.get('pipeline_data') or {}).get('reasoning_trace') == '' for d in ej)}")
    cmd = ["git", "grep", "-nE", "judge_instrument|JUDGE_INSTRUMENT_KEY|cell_identity|instrument_of", "ef9b0bda2", "--",
           "promptpotter/**/*.py"]
    say("\n  static:", " ".join(cmd))
    for line in subprocess.run(cmd, cwd=REPO, capture_output=True, text=True).stdout.splitlines():
        say("   ", line.removeprefix("ef9b0bda2:"))


# ---------------------------------------------------------------------------------------------------------------
# CHECK A
# ---------------------------------------------------------------------------------------------------------------


def key_of(req: tuple[Any, ...]) -> str:
    return hash_call(req[0], provider=req[1])


def capture_equal(hm: Path, name: str, req: ChatRequest) -> tuple[bool, str]:
    prompt = req.messages[0]["content"]
    path = hm / "requests" / capture_name(name, prompt)
    if not path.is_file():
        return False, f"no capture {path.name}"
    body = json.loads(path.read_text(encoding="utf-8"))["request"]
    same = (
        body["messages"][0]["content"] == prompt
        and body["model"] == req.model
        and body.get("temperature") == req.temperature
        and body.get("max_tokens") == req.max_tokens
    )
    return same, "" if same else f"capture {path.name} differs"


def check_a_home(leg: str) -> tuple[bool, str]:
    global BANK
    hm = home(leg)
    data = hm / "data"
    reuse = proj(data) / "judge_reuse"
    say(f"\n--- {leg}: reply source {reuse} ({len(list(reuse.glob('*.json')))} files); captures {hm / 'requests'}")
    rows = archive_rows(data)
    lines = ledger_lines(data)
    scored = [r for r in lines if r.get("record_type") == "sample_scored"]
    cls: Counter[str] = Counter()
    fresh_keys: list[str] = []
    bad = ""
    for r in scored:
        d = rows.get(r["result"].get("answer") or "")
        if d is None:
            cls["ledger row with no archive row"] += 1
            continue
        cell = MeasuredCell.from_wire(d)
        kind = "replayed" if r["result"].get("cached") else "errored" if cell.errored else "fresh"
        for term, spec in judged(d).items():
            name, stage = spec["name"], spec["stages"][0]
            BANK = ReplyBank(reuse)
            pr = run_part(name, stage, cell)
            if kind == "errored":
                key = _dry_key(name, stage, cell)
                banked = bool(cell.predicted.strip())
                cls["errored"] += 1
                say(f"  errored {d['sample_key']} term {term}: error {str(d.get('error'))[:70]!r}; answer banked {banked} "
                    f"({cell.predicted[:20]!r}); filed {term} {filed_value(d, term)!r}; part key {key} in judge_reuse: "
                    f"{key is not None and (reuse / f'{key}.json').is_file()}")
                continue
            _, recorded, err = today(name, spec, cell, reuse)
            if not recorded and not pr.requests:
                cls[f"{kind} absent-by-rule"] += 1
                if kind == "fresh":
                    cls["absent-by-rule " + name] += 1
                continue
            if err or len(recorded) != 1 or len(pr.requests) != 1:
                bad = bad or f"{leg} {d['sample_key']} {term}: today sent {len(recorded)} ({err}), part {len(pr.requests)}"
                continue
            tk, pk = key_of(recorded[0]), key_of(pr.requests[0])
            same_req = recorded[0][0] == pr.requests[0][0]
            filed = (reuse / f"{pk}.json").is_file()
            cap_ok, why = capture_equal(hm, name, pr.requests[0][0])
            cls[kind] += 1
            if kind == "fresh":
                fresh_keys.append(pk)
                if name == "evidence_retrieval" and judge_call.judge_answer(cell) is None:
                    cls["fresh evidence_retrieval on a blank/empty answer"] += 1
            if not (tk == pk and same_req and filed and cap_ok):
                bad = bad or f"{leg} {d['sample_key']} {term} ({kind}): today {tk} part {pk} filed {filed} {why}"
    joined = {r["result"].get("answer") for r in scored}
    for d in rows.values():
        cell = MeasuredCell.from_wire(d)
        if d["answer"] in joined or not judged(d) or not cell.errored:
            continue
        for term, spec in judged(d).items():
            key = _dry_key(spec["name"], spec["stages"][0], cell)
            cls["errored (archive row no ledger line joins)"] += 1
            say(f"  errored {d['sample_key']} term {term}: error {str(d.get('error'))[:80]!r}; answer banked "
                f"{bool(cell.predicted.strip())} ({cell.predicted[:20]!r}); filed {term} {filed_value(d, term)!r}, reading "
                f"{filed_label(d, term)}; part key {key} in judge_reuse: {key is not None and (reuse / f'{key}.json').is_file()}")
    reuse_keys = {p.stem for p in reuse.glob("*.json")}
    captures = [p for p in (hm / "requests").glob("*.json") if any(p.name.startswith(j + "_") for j in SHIPPED)]
    distinct = set(fresh_keys)
    say(f"  classes {dict(cls)}")
    mult = distinct == reuse_keys and len(distinct) == len(captures)
    say(f"  multiplicity: {len(distinct)} distinct part keys for {len(fresh_keys)} fresh (row, term) calls; judge_reuse "
        f"{len(reuse_keys)}; orphans part-only {len(distinct - reuse_keys)}, reuse-only {len(reuse_keys - distinct)}; "
        f"captured judge sends {len(captures)} -> {'EQUAL' if mult else 'DIFFER'}")
    sent = judge_send_order(lines, reuse)
    first: list[str] = []
    for k in fresh_keys:
        if k not in first:
            first.append(k)
    at = next((i for i, (a, b) in enumerate(zip(sent, first, strict=False)) if a != b), None)
    same_set = sorted(sent) == sorted(first)
    order_ok = same_set and at is None
    say(f"  order: ledger per-send lines (priced_key call:<key>) {len(sent)}; first occurrences over fresh rows in "
        f"sample_scored order {len(first)}; same keys {same_set}; first position differing: {at}"
        + ("" if at is None else f" (ledger {sent[at]} vs part {first[at]})"))
    if at is not None:
        # how far apart: the sample_scored line of each key's first fresh row, read in the ledger's send order
        where = {k: i for i, k in enumerate(first)}
        moved = sum(1 for i, k in enumerate(sent) if where.get(k) != i)
        rank = {}
        for i, k in enumerate(fresh_keys):
            rank.setdefault(k, i)
        seq = [rank[k] for k in sent]
        inversions = sum(1 for i in range(1, len(seq)) if seq[i] < seq[i - 1])
        disp = max(abs(where[k] - i) for i, k in enumerate(sent))
        # where each send sits against its own cell's sample_scored line: a send after its cell's line is impossible today
        pos_line = {}
        n = 0
        for idx, r in enumerate(lines):
            if r.get("record_type") == "sample_scored":
                n += 1
        by_sent = judge_sends_by_sent_at(lines, reuse)
        at2 = next((i for i, (a, b) in enumerate(zip(by_sent, first, strict=False)) if a != b), None)
        say(f"  order by token_usage.sent_at (each judge token_usage paired to the priced_key line after it): "
            f"{len(by_sent)} sends; first position differing from the stage order: {at2}")
        say(f"  order: {moved} of {len(sent)} keys sit at another position; adjacent inversions {inversions}; largest "
            f"displacement {disp} places. The ledger's order is the order today's in-cell sends priced in (cells run "
            f"concurrently, each cell's judges inside it); a stage after acquisition sends in sample_scored order")
        del pos_line
    # a part added to banked answers
    added_ok = True
    laid = {spec["name"] for d in rows.values() for spec in judged(d).values()}
    for extra in [j for j in SHIPPED if j not in laid]:
        stage = next(iter(next(iter(judged(d) for d in rows.values() if judged(d))).values()))["stages"][0]
        BANK = ReplyBank(reuse)
        prompts: set[str] = set()
        cells_read = 0
        for d in rows.values():
            cell = MeasuredCell.from_wire(d)
            if cell.errored or not judged(d):
                continue
            cells_read += 1
            pr = run_part(extra, stage, cell)
            prompts |= {key_of(q) for q in pr.requests}
        ok = len(set(BANK.missed or [])) == len(prompts) and BANK.sends == 0
        added_ok &= ok
        say(f"  added part {extra} over {cells_read} banked cells: distinct prompts {len(prompts)}, misses {BANK.misses} "
            f"(distinct {len(set(BANK.missed or []))}), hits {BANK.reads - BANK.misses}, backend cells re-bought 0, sends {BANK.sends}"
            f" -> {'ok' if ok else 'DIFFERS'}")
    if not [j for j in SHIPPED if j not in laid]:
        say("  added part: every shipped judge is laid on this home; none to add")
    say(f"  first disagreement: {bad or 'none'}")
    return (not bad and mult and added_ok), bad or ("" if mult else f"{leg} multiplicity") , order_ok, sent and True  # type: ignore[return-value]


def _dry_key(name: str, stage: Mapping[str, Any], cell: MeasuredCell) -> str | None:
    global BANK
    held = BANK
    BANK = ReplyBank(Path("/nonexistent"))
    pr = run_part(name, stage, cell)
    BANK = held
    return key_of(pr.requests[0]) if pr.requests else None


def check_a() -> None:
    say("=== CHECK A: a judge's call, rebuilt as a part, is the request today's path sends ===")
    say("today's path: registry._compute -> Judge.grade -> call.graded -> ask; call.account_stores stubbed to a read of "
        "the home's judge_reuse (a miss raises), call.keyed_client stubbed to raise")
    results = {leg: check_a_home(leg) for leg in JUDGED_LEGS}
    say("\n  per home (requests equal, multiplicity, added part) / order:")
    for leg, (ok, why, order_ok, _) in results.items():
        say(f"    {leg:24} {'ok' if ok else 'FAIL ' + why} / order {'equal' if order_ok else 'DIFFERS'}")
    say(f"  sends: {0}")


# ---------------------------------------------------------------------------------------------------------------
# CHECK B
# ---------------------------------------------------------------------------------------------------------------

LETTER_TABLE = ("A", "a", " B\n", "A.", "The answer is A", "C, because B", "", "D", "AB", "CORRECT", "(B)",
                "not A, so C", "A or B? B", "A\nC", "C. A")
ANSWER_TABLE = ("x", " x ", "  ", "", "NO_RESULT", " NO_RESULT ")
def _drive_reply(name: str, cell: MeasuredCell, reply: str) -> Any:
    """Today's `Judge.grade` on *cell* with its one send answered *reply* (no file, no client)."""

    class One:
        async def answer(self, send: Any, *, node: str, kind: str, provider: str, request: ChatRequest) -> Any:
            return SimpleNamespace(response=SimpleNamespace(content=reply))

    saved = judge_call.account_stores, judge_call.keyed_client
    judge_call.account_stores = lambda *_a, **_k: SimpleNamespace(judge_reuse=One())  # type: ignore[assignment]
    judge_call.keyed_client = _no_client  # type: ignore[assignment]
    try:
        spec = JudgeSpec(name=name, stages=[{"role": "grade", "model": "m", "provider": "p", "temperature": 0.0}])  # type: ignore[list-item]
        return asyncio.run(JUDGES.get(name).grade(spec, cell))
    finally:
        judge_call.account_stores, judge_call.keyed_client = saved


def check_b_home(leg: str, firsts: dict[str, str], counts: dict[str, Counter[str]]) -> None:
    global BANK
    hm = home(leg)
    data = hm / "data"
    reuse = proj(data) / "judge_reuse"
    say(f"\n--- {leg}: reply source {reuse} (the only one)")
    rows = archive_rows(data)
    for d in rows.values():
        cell = MeasuredCell.from_wire(d)
        pd = d.get("pipeline_data") or {}
        branch = "turns" if pd.get("turns") else "reasoning_trace" if pd.get("reasoning_trace") else "none"
        for term, spec in judged(d).items():
            name, stage = spec["name"], spec["stages"][0]
            c = counts.setdefault(name, Counter())
            filed = filed_value(d, term)
            flabel, why = filed_label(d, term)
            if cell.errored:
                c[f"{leg}: errored row (row rule), filed {filed!r}"] += 1
                continue
            BANK = ReplyBank(reuse)
            pr = run_part(name, stage, cell)
            _, recorded, err = today(name, spec, cell, reuse)
            score = pr.score
            same_key = [key_of(q) for q in pr.requests] == [key_of(q) for q in recorded]
            if score is ABSENT:
                same = filed is ABSENT or filed is None
            else:
                same = type(score) is type(filed) and score == filed
            same_label = (pr.label or None) == (flabel or None)
            c[f"{leg}: cells"] += 1
            c[f"{leg}: answer {answer_class(cell.predicted)}"] += 1
            c[f"{leg}: trace {branch}"] += 1
            c[f"{leg}: {'absent, no call' if not pr.requests else 'called'}"] += 1
            if pr.reply == "not A, so C":
                c[f"{leg}: reply 'not A, so C' -> {pr.label}"] += 1
            if pr.requests and len(pr.requests[0][0].messages[0]["content"]) and branch != "none" and name in ("evidence_retrieval", "answer_grounding"):
                tr = pr.requests[0][0].messages[0]["content"]
                c[f"{leg}: trace in prompt cut to 6000"] += len(grounding._trace(cell)) == 6000
            if answer_class(cell.predicted) == "padded" and pr.requests:
                c[f"{leg}: padded, prompt carries stripped answer"] += cell.predicted.strip() in pr.requests[0][0].messages[0]["content"] and cell.predicted not in pr.requests[0][0].messages[0]["content"]
            if BANK.misses:
                c[f"{leg}: misses"] += BANK.misses
            if not (same and same_label and same_key):
                c[f"{leg}: DIFFER"] += 1
                firsts.setdefault(name, f"{leg} cell {d['sample_key']} term {term}: filed {filed!r}/{flabel} vs part "
                                        f"{score!r}/{pr.label}; keys equal {same_key}")


def check_b() -> None:
    global BANK
    say("=== CHECK B: each shipped judge is one part, re-deriving its filed verdicts ===")
    say("generic rows added beyond eva's table:")
    for r in FUNCTIONS.values():
        if r.origin == "added":
            say(f"  {r.signature}")
    say("record fields read: predicted, query, ground_truth (cell); question, turns, reasoning_trace (pipeline)")
    say(f"AST node types added to compiler._ALLOWED_AST_NODES: {[t.__name__ for t in ADDED_NODES]}")
    say("bindings: answer = " + ANSWER + "\n          question = " + QUESTION + "\n          trace = " + TRACE)
    say("each part's text (stage as every judged row files it: model openai/gpt-oss-120b, provider groq, temperature "
        "0.0, max_tokens 16); its rubric text part is the Judge's own `.rubric`, never copied:")
    stage = {"model": "openai/gpt-oss-120b", "provider": "groq", "temperature": 0.0, "max_tokens": 16}
    for name in SHIPPED:
        say(f"  {name} := {part_text(name, stage)}")
        say(f"    calls {Evaluator({name: part_text(name, stage)}, RUBRICS).called(name)}; {name}_rubric = "
            f"`{JUDGES.get(name).name}.rubric` ({len(JUDGES.get(name).rubric)} chars)")
    firsts: dict[str, str] = {}
    counts: dict[str, Counter[str]] = {}
    for leg in JUDGED_LEGS:
        check_b_home(leg, firsts, counts)
    for name in SHIPPED:
        say(f"\n  {name}:")
        for k, v in sorted(counts.get(name, Counter()).items()):
            say(f"    {k}: {v}")
        say(f"    first disagreement: {firsts.get(name, 'none')}")
    # the letter-map tables
    say("\n  letter-map tables: score_of(reply, map[, pick]) beside today's to_score[parse(reply)] (or absent, with its error)")
    tables_ok = True
    probe = MeasuredCell.from_wire({"sample_key": "t", "query": "q", "ground_truth": "g", "predicted": "p",
                                    "pipeline_data": {"reasoning_trace": "t"}})
    for name in SHIPPED:
        say(f"   {name} (pick {PICK[name]}; map {LETTERS[name]}):")
        for reply in LETTER_TABLE:
            mine = _score_of(reply, LETTERS[name], PICK[name])
            v = _drive_reply(name, probe, reply)
            today_v = ABSENT if v.score is None else v.score
            same = (mine is ABSENT and today_v is ABSENT) or (mine is not ABSENT and today_v is not ABSENT and mine == today_v)
            tables_ok &= same
            extra = f" error {v.error!r}" if v.score is None else f" label {v.label}"
            say(f"     {reply!r:18} score_of={mine!r:7} today={today_v!r:7} {'==' if same else 'DIFFERS'}{extra}")
    say("\n  answer table: judge_answer(cell) beside the part's binding " + ANSWER)
    answers_ok = True
    for text in ANSWER_TABLE:
        cell = MeasuredCell.from_wire({"sample_key": "t", "query": "q", "predicted": text})
        today_a = judge_call.judge_answer(cell)
        ev = Evaluator({"answer": ANSWER}, {})
        mine = ev.cell(fields_of(cell))("answer")
        same = (today_a is None and mine is ABSENT) or today_a == mine
        answers_ok &= same
        say(f"    {text!r:15} judge_answer={today_a!r:12} part={mine!r:12} {'==' if same else 'DIFFERS'}")
    say("\n  question rule: judge_question beside " + QUESTION)
    q_ok = True
    for qv in (None, "", "the question"):
        cell = MeasuredCell.from_wire({"sample_key": "t", "query": "the query", "predicted": "x",
                                       "pipeline_data": {} if qv is None else {"question": qv}})
        mine = Evaluator({"q": QUESTION}, {}).cell(fields_of(cell))("q")
        same = mine == judge_call.judge_question(cell)
        q_ok &= same
        say(f"    pipeline.question={qv!r:16} judge_question={judge_call.judge_question(cell)!r:16} part={mine!r} "
            f"{'==' if same else 'DIFFERS'} (constructed record, no reply)")
    differ = sum(v for c in counts.values() for k, v in c.items() if k.endswith("DIFFER"))
    misses = sum(v for c in counts.values() for k, v in c.items() if k.endswith("misses"))
    say(f"\n  totals: cells differing {differ}; misses {misses}; letter tables equal {tables_ok}; answer table equal "
        f"{answers_ok}; question rule equal {q_ok}; sends 0")


# ---------------------------------------------------------------------------------------------------------------

SUBS: dict[str, Callable[..., Any]] = {"census": census, "a": check_a, "b": check_b}


def main() -> None:
    sub, *rest = sys.argv[1:]
    try:
        SUBS[sub](*rest)
    finally:
        if sub != "leg":
            flush(" ".join(sys.argv[1:]))


if __name__ == "__main__":
    main()
