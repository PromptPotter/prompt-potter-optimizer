# Conventions

Rules not derivable from the code. Root [`CLAUDE.md`](../../CLAUDE.md) holds the non-negotiables.

## Code style

- **A fault in `application/` and `domain/` is a value, never a log line**: raised, a run's typed record (`RoundWarningRecord.handled`), or a field of the row it failed; an `except` that answers nothing is a declared row (`scripts/gatehouse/faults.py::_DECLARED_SWALLOWS`). `logging` in the other layers; `print()` only where a human reads it (the CLI, terminal views, the server banner, first-run setup). In a live run every readout line goes through `ReadoutProjection._write`.
- **Direct field access** — `dict[key]` for a guaranteed field, never `.get(key, fallback)`.

## Prose in the source

- **None by default: no docstring, no `#`.** A line survives if the reader would otherwise have to open another file to learn the fact; a rule binding a set of symbols goes to the layer's `CLAUDE.md` or `docs/`. What survives is one present-tense line: a prohibition, a trap, a sentinel's absence semantics, a tiebreak, a security asymmetry. An `__init__.py` gets none. **Past tense is a smell** — history is git's. The webapp (`.ts`, `.tsx`, `.css`) is in scope: a component header says what it IS, never what it replaced.
- **A `CLAUDE.md` is billed to every session beneath it**: rules binding a set of symbols only; mechanism goes to the module docstring, an incident to the commit body.
- **Three carve-outs are product surfaces a generator reads**: docstrings of every type a route's `response_model` reaches (→ TS JSDoc via `scripts/build_ts_types.py`; the first paragraph ships, so it ends a sentence), FastAPI route docstrings (a read route's is its `ReadParams` model's, set where `api/routers/reads.py` mounts it), and Pydantic/enum class docstrings (→ OpenAPI). Optimizer response models in `dispatch/schemas.py` strip their class docstring; their `Field(description=)` is prompt text, sent as built at selection (`optimizer_manifest.py::reply_schema`).

## Naming

- **A filler name its package path resolves is not a collision** (`session.py`, `state.py`, `base.py`). A real clash shows as an `import … as` between two colliding modules.
- **Four banned words**, identifiers and prose: **node** (never "building block" / "service"); **eval** (say loop / round / scoring / fitness; `Evaluator` excepted); **legacy** (delete the path or the word); **query ranking** (say PoBB, the Rasch sort, or `llm_ranking`).

## Code shape

- **No fallbacks in service code.** Three sanctioned: the synthetic-0 on `validation_failures`; the load-boundary deprecated-sample gate (`classify_result()` fatal codes); an adapter re-run in its round's opening until it lands (`runner/round.py::open_round`). A new one is listed here.
- **Where a return-value contract must let an exception escape outside `application/` and `domain/`, use `graceful()`** (`shared/errors.py`).
- **Absent is not zero** ([`../architecture.md`](../architecture.md) § Honest traces): a failed or missing measurement is `None` or an absent channel, never `0.0`; a real 0.0 is a measurement. Render the state, never the number's truthiness.
- **Ask the typed predicate, never a hand-authored set of names.** A literal set of dataset / node / stop-reason names silently skips what it failed to list: ask `stop_reason_outcome` (`domain/phases.py`), the resolved definition's `connector`, or the registry; a curated subset is pinned by an `assert subset <= derived`.
- **Schema field order IS generation order.** Reasoning fields go above the fields they justify; a `description=` is prompt, measured like any prompt edit ([`../research/structured-output.md`](../research/structured-output.md)).
- **A parameter that changes what a number MEANS takes no default** (`WalkOpening` takes `measured`).
- **A query module reads a persisted document through its MODEL**, never as a dict; a dict walk survives only in a cross-cycle survey (`read_json_tolerant(path, json.loads)`).
- **String-keyed *call* dispatch is a defect** — a `match` with literal calls, a registration decorator (`@signal`), or an enum-keyed dict with an import-time completeness assert. String-keyed *data* is fine.
- **A function-local import of our own package goes to module scope**; an optional extra's own import stays where it is used ([`../decisions.md`](../decisions.md) § 0006).
- **An immutable record is written one way per role**: a record crossing a seam (disk, wire, ledger) is a `FrozenModel`; a local value is a `NamedTuple`. A frozen `dataclass` or a `StrictModel` standing for either converts when a chain touches its file, never in a sweep.
- **Simplify by subtracting a concept, never relocating one.** A shared helper earns its place at ≥3 call sites, or when it removes a concept or holds an invariant callers must not diverge from.

## Reviewing

Ask in order: what enforces the fitness contract (bounded, subset-invariant, candidate-varying)? where does missing data become a plausible number? what is unbounded? what fact has two owners? Report only after call sites are traced and bodies read, and fix it in the pass that found it; only blocked or multi-arc work is filed, under its root ([`../specs/code-debt-cleanup.md`](../specs/code-debt-cleanup.md)).

**Not debt:** UI placeholders naming themselves; per-injection `char_cap`; the `application/intelligence/ ↮ application/bench/` split; abstract/`Protocol` bodies; guards at external-input sites; validators on `extra='forbid'` config models; a private helper with one caller in the same file.

## Git

- **Conventional commits** — `feat:`, `fix:`, `docs:`, `refactor:`; title <70 chars; body: terse bullets stating deltas, ≤900 chars incl. trailer.
- **`Hand-authored-by: operator` marks only work the operator typed himself**; an agent's commit never carries it, whatever it edits.
- **One grep is not absence** — check a second spelling, tool, channel or tree before calling a symbol unused; a green suite after a signature change proves nothing until it was broken on purpose.
