# r10c-banked-reply-read-once-typed: a reply's kind is filed with its line, the member registers the kind's shape, and the fold, potter's checks and the browser read it by kind

## House rules
**Model: Opus** (three links; each moves the landing key with one step, the served contract and the webapp).
**BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints after a fresh fetch, once the WAITS-ON
checks hold. Record it and use the sha everywhere. Every `file:line` below was read at `23e4db010`; your census
re-reads each at `<BASE>`. `briefs/common.md` and `briefs/RUNNER.md` bind you; where this brief differs, this
brief wins. **It differs:**
1. **You file no ledger row and edit no lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim (§ Report). A `doc-claims` red on a citation in
   one of those three that your link moves is expected: name it with its new target.
2. **`python scripts/gate.py --against <BASE>` takes a revision** and builds the base's legs itself: no
   `/tmp/hb` run, whatever `common.md` § Proof says. No xdist, no WSL gate, no paid call.
3. **Every generated file** (`webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`,
   `docs/specs/openapi.generated.json`, `docs/specs/data-root.generated.json`,
   `promptpotter/presentation/api/served_contract.py`, the landing key's table, potter's behaviour key) **and
   `scripts/complexity_ledger.py::BASELINE`** you regenerate by its script, never by hand; the lander
   regenerates each after the cherry-pick. A BASELINE raise names its reason in the report; a `p_unread_fields`
   or `p_served` raise is a stop, named.
4. **No new test, no judge hunk.** The judge files (`scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/leg_store.py`, `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`,
   `tests/edges/test_step_homes.py`, every file under `tests/edges/step_homes/`) are never yours.
5. The co-author line names the model you run as. Save every ~20 minutes: a `wip:` commit pushed to `wip/r10c`.

**NOT LANDED:** `git grep -cE "as L1Variant" origin/release/next -- webapp/components` prints
`…/L1Variants.tsx:1`, and `git grep -c "variantsOf" origin/release/next -- webapp` prints two files. Either
prints nothing: stop.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r10c <BASE>`; if `origin/wip/r10c` exists, continue
from it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r10c`, `arc/r10c`,
`out/r10c-report`.

**WAITS-ON (content checks at `<BASE>`; a false one stops you, named):**
- r10d is under it: `git grep -c "NODE_LAYOUTS" -- promptpotter` prints nothing.
- **r19c is under it** (you share `scripts/build_specs.py` and `landing.py` with it, so you base after it):
  `git log <BASE> --grep "r19c" --oneline` prints its landing. Nothing: stop, named.
- r16e's link A is under it: `git grep -n "c9db3e7966ec41bb" -- promptpotter/application/maintenance/steps.py`
  prints a line. Link 1's step chains from whatever key `STEPS`' last `Step(` ends at; each later link's from
  the link before it.
- r24f is under it: `git grep -c "fmtUsd\|moneyPlaces" -- webapp` prints nothing.
- You go BEFORE r24g in `webapp/components/node-surface/`: `git grep -c "pathOfAddress" -- webapp/lib/ids.ts`
  prints `1`. Prints nothing: r24g landed first; go on, and re-read `NodePane.tsx` whole before you edit it.

**RUNS AFTER r19c, BESIDE r16e2.** Shared files, each named (the `STEPS` tail is the lander's re-chain, not a
shared file: you append three steps, r16e2 four):
- `scripts/build_specs.py`: **certain.** The landing key hashes a `KindTable` only where a data-root row's own
  model is one (`_schema`, `:68-75`: that is `RECORDS`); `STATE_KINDS` and your table reach no key today, and
  `KindTable.every` has no reader. Your hunk is ONE part in `landing_key_table`'s hashed dict and in
  `data_root()`: **every table in `KindTable.every`, by its name**, which is what `domain/kinds.py:13-14`
  already claims. It closes symptom 12 and moves the key for `STATE_KINDS` in link 1's step with no stored
  byte moved. r19c added a part to the same dict literal: **re-read that literal at `<BASE>` before you edit
  it**; if r19c already hashes every table, your hunk is nothing and you say so.
- `promptpotter/domain/kinds.py`: its docstring, only where your hunk makes a clause of it false or true.
- `promptpotter/application/maintenance/landing.py`: ONE line of yours, the reply table's `complete()` in
  `complete_registries`, its import, and the refusal of a kind that names no shape if you keep one (§ Link 1).
- `promptpotter/domain/CLAUDE.md`: ONE bullet of yours (a filed reply is read by its kind). You touch no
  existing line.
- **You need NO hunk in** `promptpotter/application/optimizer_contract.py`, `optimizer_manifest.py`,
  `campaign_store.py`, `session.py`, `pipeline_resolve.py`, `domain/spend.py`, `spend_rollup.py` and
  the money, `export.py`, `readout.py`, `proxies.py` set (r16e2), `domain/dashboard_fold.py`,
  `domain/narration.py`, `domain/pipeline_schema.py`, `domain/dashboard_rows.py`, potter's `members.py`,
  `dispatch/l1_wire_schema.py`, `validators.py`, `application/inner/**`. A need to edit one is a stop, named.

**Each link ends:** its probes read, `python scripts/gate.py --changed` green, one commit `type(scope): title`
whose body names `r10c`, then `git push origin HEAD:refs/heads/wip/r10c`. Each link ships its own `Step(`,
unedited after its own proof.

## ROOT IT CLOSES

**R10 · An optimizer is a manifest of library members; a plugin completes every registry**
(`docs/specs/code-debt-cleanup.md` § R10), its row **A banked L1 variant reaches the browser untyped**, whole,
by the row's own root (a registry completed in `landing.py::complete_registries`), and the same wrongness on
every other parsed reply: when you end, no parsed reply is filed untyped and `payload.response` is gone.

The root, as the code stands at `23e4db010`: **a banked reply has no type at the place it is filed, so every
reader makes one up.** `bench/llm_call.py::_ledger_response_payload` files the reply as an open dict inside
`LLMCallRecord.payload`; `domain/round_audit.py::NodeOutput.response` hands it on as `Any`; and each reader
narrows it by key on its own:
- `webapp/components/node-surface/L1Variants.tsx::variantsOf` casts it to the generated `L1Variant`, a type
  `scripts/build_ts_types.py::_served_roots` appends to the contract by hand;
- potter's `behavior_checks.py::extract_l1_variants` and `_variant_prose_written` read `.get("edits")`,
  `edit["at"]`, `edit["text"]`; `extract_l2_output` hands its checks `L2Output = dict[str, Any]`.

**The root (the coordinator's decision, final): a reply's KIND is filed with its line, and the member that
owns the reply registers the kind's shape.**
- `domain/` holds the generic slot and the table, never an optimizer's vocabulary: a `KindTable` of reply
  kinds beside `domain/optimizer_state.py::STATE_KINDS`, completed from above in
  `maintenance/landing.py::complete_registries` (`application/CLAUDE.md` § Registries complete at import), and
  a filed reply `{kind, offered, said}` on `LLMCallRecord`, its `said` read by the table.
- **One shape per kind, the member's own reply model**: no twin, no potter shape in `domain/`. Potter
  registers its L1 kind (link 1) and its L2 kind (link 2); a plugin registers its own with no hunk in `domain/`.
- **`offered` is the filed reply's**: the property paths of the schema the call sent, filed by the writer from
  the request's own wire schema. A field of `said` whose path is not in `offered` was NOT OFFERED and its value
  is never read; one in `offered` and empty was offered and not used. This closes L1's `recombinations` (and a
  variant's `pipeline_overlay` and `shots`) and L2's `fork_proposal` and `terminate_proposal` alike. It is
  filed, though the same line's `payload.response_schema` derives it, because a reply is read where no payload
  is (the served block, `dashboard.json`) and a schema dict is no typed read: the coordinator's decision.
- The fold hands the filed reply on; the generated contract serves it as a union TAGGED by `kind`; potter's
  checks and the browser narrow by kind, never by a key's presence.

**One correction to the ledger row's words, for the lander:** "a renamed slot reads as absent" is not true at
`23e4db010`. A reply sent under an L1 field rename (`output_schema_field_names`) is banked under the canonical
names: the client validates into the per-call model and `model_dump()` drops the aliases (§ trial).

**Why the wire model is the filed shape** (the critic's "two roles"): a kind's shape is the model that reads
every reply of the kind. For L1 that is the member's own `L1GenerateOutput` (it read every banked L1 reply).
For L2 no member-declared class does: `members.py::L2Context.response_model` is `L2ContextOutput`, and a call's
class is composed by `dispatch/schemas.py::build_l2_response_model` through `_controls`; so potter states the
whole once, composed of the SAME classes (`L2RecombiningOutput`, `Terminating`, `Forking`, its fork the
standing one), and registers that. The wire base's tolerance (`_null_is_unsaid`) is inert on a filed dump: the
dump was written by the same model, and what a call did not offer is `offered`'s to say, not a null's.
**Its limit, stated:** that holds for one code version. The registered shapes carry healing and refusing
validators (`schemas.py::_truncate_marked`, `_one_script`, `_free_of_markup`) and the landing key hashes JSON
Schema with words dropped, so a lowered cap would load a banked `mechanism` cut and marked, and a tightened
script rule would refuse a banked line, with no key move and no step. A ledger read is never tolerant
(`domain/CLAUDE.md` § Tolerance). You do not close this; link 1's proof measures it (§ Proof) and the report
files it as a Symptoms line with its root: a filed read validates shape only.

**Rows, each in or out:**

| Row | After this chain |
|---|---|
| R10 · **A banked L1 variant reaches the browser untyped** | gone (link 1) |
| L2's reply read by key (`extract_l2_output`; unfiled today, the same root) | gone (link 2) |
| Every other parsed reply (`L1CritiqueOutput`, `L3PlanOutput`, `CheckinOutput`, the plugin's), `payload.response`, `NodeOutput.response` | gone (link 3); no row is filed |
| R24 · "Numbers and words": `node-surface/L1Variants.tsx`'s quote join | gone (link 1); what it guessed at is filed as a row (§ Report) |
| R24 header · `p_served` survivor `NodeConfigParam.permitted_stated` | **stays, r24h's**, filed as a row (§ Report) |

- **The quote join goes, in `L1Variants.tsx` alone.** `:79-85` finds the panel that held a variant's quote by
  matching its citation text against the round's arms. The planner read the banked lines for a key (§ trial):
  citation text is shared by two variants of one reply in 274 of 531 rounds; `round_proposed.proposals[i]`
  held variant `i`'s mechanism in 1,554 of 1,554 pairs, but an arm's filed position is `held + idx`
  (`optimizer_contract.py::Proposals.arms`; 38 of 1,213 panel arms sit 2 or 3 places past their variant), a
  proposal held twice is one arm (`runner/round.py::_one_arm_each`), and 54 panel arms come from no variant.
  The comment at `:72` is false. The panel is the ARM's fact, filed on its lineage and served
  (`ServedArm.evidence_grounding`): the Candidates section shows what the reply said (quote and row, no panel
  chip), and one list under it shows each arm of the round that holds a grounding, by its served label, with
  its panel and quote. **This is a visible change** (the chip leaves the variant, a list arrives). "Which
  variant made this arm" stays unfiled: a row (§ Report), since its filing is in `optimizer_contract.py`.
- **`permitted_stated` is r24h's** (an existing survivor, not a spawned row): a reader shows it, or the field
  goes. No suppression mark.

**R10 after you:** PARTLY: r10e's row (judged by h10d) and the one row you file under it (chain r10f).

## Proof, tests and the holdouts
- **No new test.** What holds the change:
  - the kind table: a reply kind's shape is in a `KindTable`, so the landing key hashes it, and a landing
    reads every banked reply through it;
  - `tsc` over the generated tagged union (§ Link 1, Proof);
  - every potter leg: `scripts/offline_run.py::served_reads` files every leg's `audits`, `potter/renamed-rows`
    included, which `--against <BASE>` compares;
  - each step on the committed step homes (`tests/edges/test_step_homes.py`).
- **Holdouts owed to the lander, by name** (the committed homes hold 11 `l1_generate` lines, all with
  `recombinations` not offered, and ONE `l2_context` line, fork offered and none made). Unwitnessed there:
  L1 with recombinations offered; L2 with fork not offered, fork proposed, recombinations offered,
  `terminate_proposal` offered (in no banked line the planner read at all); a refused shape; a schema and
  reply that disagree. Your proof covers the first four on a base leg's home (§ Link proofs); a committed home
  for them is the judge's (`tests/CLAUDE.md` § Step homes). Say in the report which branches your base legs
  fired.
- **Facts that go:** any fact pinning `variantsOf`, the cast, `extract_l1_variants`' or `extract_l2_output`'s
  dict shape (`git grep -ln "variantsOf\|extract_l1_variants\|extract_l2_output\|L2Output" -- tests webapp/lib
  webapp/components`); name each. At `23e4db010` the grep prints no test file.

## Symptoms at BASE (read before you build)
1. `domain/round_audit.py:24` `NodeOutput.response: Any`: the untyped field every reader below narrows.
2. `webapp/components/node-surface/L1Variants.tsx:40-45` `variantsOf`: a cast, under a comment calling the type
   "generated" for a field the contract types `unknown`.
3. `scripts/build_ts_types.py:55-56`: `L1Variant` appended to the served roots by hand; `:25` is the script's
   one import of an optimizer package.
4. `potter/behavior_checks.py:47-52,68-77`: `extract_l1_variants` returns `list[dict[str, Any]]`.
5. `potter/behavior_checks.py:291-297` `extract_l2_output`, `L2Output = dict[str, Any]`. Link 2.
6. `bench/llm_call.py:172` `"type": call.label`: a payload key repeating `LLMCallRecord.node`, read by nothing.
   **Yours: it goes**, at the writer and in link 1's step.
7. `bench/llm_call.py:86-87,189`: an unparsed reply is filed twice, as `payload.response` and
   `payload.content`. CAPO, GEPA, LEVI and `optimizers/rewrite.py` send no model (`calls.ask`,
   `bench/node_context.py:479-481`), so every reply of theirs is this string, and `NodePane.tsx:381,472-473`
   prints it from `response`. **Yours (link 1): the reply as sent is `payload.content` alone, the fold serves
   it as `NodeOutput.content`, and the Response column prints `reply.said`, else `content`**: a free-text
   node's Response is never blank.
8. `L1Variants.tsx:72,92-96`: the Candidates control labels variant `i` as `.{i+1}` under a comment saying a
   variant's position mints its candidate label. **Yours: the labels say "variant i of n", the comment goes.**
9. `L1Variants.tsx:79-85`, the quote join. **Yours: it goes** (§ ROOT).
10. `dispatch/l1_wire_schema.py:175,227-237` strips `recombinations`, `edits`, `shots` and params from the
    wire while the model keeps them, so the dump holds a default for a field never offered. Closed by
    `offered`; you edit no line of that file.
11. `domain/cycle_state.py:615`: one block per row per round, so a node that calls once per candidate keeps
    its last call alone. Not this root; a Symptoms line.
12. `domain/kinds.py:14` says the landing key hashes `KindTable.every`; `git grep -nE "\.every\b" --
    promptpotter scripts` prints the append alone. Census says how a table's shapes reach the key instead.

## The keys
- **L moves three times, one step per link** (link 1's also takes `STATE_KINDS` into the key, no byte moved), each a `Step(` at the tail of
  `application/maintenance/steps.py::STEPS`. Link 1: `LLMCallRecord` gains `reply` and the reply table gains
  potter's L1 kind. Link 2: the table gains potter's L2 kind (a table's schemas are hashed; census proves it).
- **P moves three times**: `SERVED_CONTRACT` and `types.generated.ts`: `NodeOutput.reply` as a union tagged by
  `kind`, one arm per registered kind, generated from the table (`scripts/build_ts_types.py`); the hand-appended
  `L1Variant` root leaves. Regenerated, never hand-merged.
- **T: expected unmoved; B: measured.** No wire class, prompt or request changes: the kinds register classes
  that exist, and link 2 adds one class composed of existing ones. The planner's earlier prototype (a
  different filed shape, same writer and fold seams) left the six `--digests` equal to `23e4db010`
  (`treatment:potter` `22aada3276381376`, `estimator` `e0fa60466fbdbb3b`) and a straight and a nested potter
  leg's `trace.json` equal; THIS design's writer, fold and digests are untrialled. Potter's behaviour key
  hashes its unrun lines by AST, so your edits to `dispatch/schemas.py` and `behavior_checks.py` MAY move it:
  read `--digests` at `<BASE>` and at each link's tip after the keys are regenerated; report each old → new.
  If `treatment:potter` moved, say for the operator that a banked L4 outer cell of a potter seat is asked
  again, paid. No other optimizer's may move, and no decision or request of any.
- **Under `gate.py --against <BASE>`**, expected and named; anything else is a failed proof:
  - every `llm_call` line of every optimizer loses `payload.type`; an unparsed reply's line loses
    `payload.response` (its `content` stands);
  - potter's L1 lines (link 1) and L2 lines (link 2), under any row name, hold `reply` where
    `payload.response` was;
  - every potter leg's derived `audits` and `dashboard.json`: `nodes.<row>.output.reply` arrives, null on a
    node no kind types, with `output.response` null where `reply` is held;
  - `trace.json`, decisions, requests, bills and every filed `optimizer_facts`: UNMOVED. A moved check result
    means a check reads something else: stop.

## What the planner trialled (at `23e4db010`, on the gate's cached legs and the step homes; no paid call)
- **A renamed field is banked canonical.** `build_l1_response_model({"mechanism": "why", "edits": "changes"},
  …)` validated a reply under the wire names; its `model_dump()` holds `mechanism` and `edits`.
- **The registered-kind shape reads every banked reply** (a scratch `KindTable("reply")`, a scratch
  `FiledReply{kind, offered, said}` whose `said` the table parses, potter's `L1GenerateOutput` registered as
  one kind and a scratch whole `(L2RecombiningOutput, Terminating, Forking)` with a standing fork as the
  other; `offered` read off each line's own `payload.response_schema`): 528 of 528 L1 replies and 140 of 140
  L2 replies read, each `filed_dump` reading back equal, each `said` holding every banked value. A union of
  one model per kind, discriminated on `kind`, built from the table.
- **`offered`, by state, on those lines** (every reply key the schema did not offer held an empty default; no
  schema property was missing from a reply):
  - L1 `recombinations` (543 lines): offered and made 24; offered and none 0; **not offered 519**;
  - L1 variants (1,591): `pipeline_overlay` offered and empty 1,443, **not offered 148**; `shots` offered and
    empty 1,527, **not offered 64**; `edits`, `mechanism`, `evidence_grounding` offered and said on all;
    `targets_rows` offered on all, empty on 13;
  - L2 `fork_proposal` (143 lines): offered and none made 127; offered and made 8; **not offered 8**;
  - L2 `recombinations`: offered and made 8; **not offered 135**; L2 `terminate_proposal`: **offered on none**.
- **The quote join's key**: the numbers in § ROOT.
- **Rows are not library names.** 1,698 `llm_call` lines sit under a row no library entry is named
  (`capo_crossover`, `capo_mutate`, `rephrase`, `reword`), beside h10c's `gen`, `crit`, `steer`: why nothing
  here is keyed by a node's name.
- **Not trialled:** the writer and fold of this design, either step, the landing key and digests with the
  table in place, the generator's tagged union in `types.generated.ts`, `npm run typecheck`, the `.tsx` edits,
  the behaviour key. Older history than the cached legs is unproven, which is why each step refuses by name.

## Census (no commit; its output opens the report)
- At `<BASE>`: the landing key, `SERVED_CONTRACT`, `--digests`, and `complexity_ledger.py`'s `p_served`,
  `p_unread_fields`, `test_facts`, `test_lines`.
- **How a `KindTable`'s shapes reach the landing key**: `scripts/build_specs.py:73` reads `model.schemas()` for
  a data-root shape whose model is a table; find how `STATE_KINDS` gets there (a field of a record, a row of
  `infrastructure/data_root.py`) and whether your table does by being read from `LLMCallRecord`. Prove it:
  register a scratch kind, print the key, it moved.
- Every constructor of `LLMCallRecord` (`bench/llm_call.py::_call_record` alone at `23e4db010`) and every
  reader of a call's payload `type`, `response` or `content` (`git grep -n
  "output\.response\|\"response\"\|\"content\"\|\"type\": call" -- promptpotter scripts tests
  webapp/components webapp/lib`, narrowed to those reading an `llm_call` payload).
- Every model handed to a call as its reply (`git grep -n "response_model=" -- promptpotter/application`), and
  every holder of `Forking`, `Terminating`, `StandingForkProposal`, `L2ContextOutput`, `L2RecombiningOutput`.
- What a replay hands back as `LLMResponse.parsed` (`infrastructure/llm/reuse_cache.py:78`): a dict. The writer
  types both the same (it reads the REQUEST's model for the kind, never `type(parsed)`).
- Over every `l1_generate`-shaped and `l2_context`-shaped line you can read (the step homes, your base legs):
  the planner's `offered` table above, re-counted. Paste it.
- `infrastructure/store/read_model.py::_CODE`: confirm a fold checkpoint pickled by `<BASE>`'s code is passed
  over by yours (`:598` compares it).
- Names: `git grep -n "REPLY_KINDS\|class FiledReply\|reply_kind" -- promptpotter examples` prints nothing; a
  collision renames yours.

## Link 1: the slot, the table, potter's L1 kind, and its readers
**Decision:** generic slot and table in `domain/`; the kind's shape is potter's own; the writer files kind,
offered and reply; every reader narrows by kind.

**Owns:** `domain/records/llm_calls.py` (`LLMCallRecord`, the filed reply, the table, the paths function);
`application/maintenance/landing.py::complete_registries` (one line); `scripts/build_specs.py`
(`landing_key_table`, `data_root()`: the one part); `domain/kinds.py`'s docstring;
`application/bench/llm_call.py` (`_ledger_response_payload`, `_call_record`, `_answered_record`);
`domain/round_audit.py` (`NodeOutput`, `build_node_block`); `potter/dispatch/schemas.py::L1GenerateOutput`
(its kind, its registration); `potter/behavior_checks.py` (`extract_l1_variants`, `_variant_prose_written`,
their callers at `:83,156,205,280`); one step function and one `Step(` in `maintenance/steps.py`;
`scripts/build_ts_types.py` (`_served_roots`, its potter import, the union's generation);
`webapp/components/node-surface/L1Variants.tsx`, `NodePane.tsx::CallRun`; the generated files; ONE new bullet
in `domain/CLAUDE.md`, and in `potter/CLAUDE.md` § L1 and `webapp/lib/CLAUDE.md` § Display-data sources the
lines that name `NodeOutput.response` or the `l1_generate` response (`git grep -n "response" --` each: edit
only a line your change makes false; name each in the report).

**Change:**
- **The table and the slot** (`domain/records/llm_calls.py`):
  - `REPLY_KINDS: KindTable[...]`, named and documented as `STATE_KINDS` is, completed in
    `complete_registries`;
  - the filed reply: `kind: str`, `offered: list[str]` (required), `said` (the kind's model, read through
    `REPLY_KINDS.parse` as `OptimizerState._read_by_kind` reads a slice, serialized as its own class);
  - `LLMCallRecord.reply: <the filed reply> | None = None`. None means the call's model names no kind, or no
    parsed reply came back: `payload.error` tells a failed call, `payload.response_schema` being absent a call
    that asked for no model, `payload.content` an unparsed reply;
  - one pure function: a wire schema's property paths, dotted, through array items and `$ref`s
    (`variants`, `variants.edits`, `recombinations`, `fork_proposal`). Writer and step both call it; nothing
    reads `offered` off a model's fields (the wire strips what the model keeps, symptom 10).
- **The kind is stated once, at registration.** A member registers `(kind, shape, the request model it
  files)`; the table answers "which kind files this request model" by the model's MRO, so a per-call
  `create_model(__base__=…)` class is filed under its base's kind. No class variable on a reply model, and
  `domain/optimizer_template.py` is not yours. A kind cannot be named without its shape. Potter registers its
  L1 kind beside `L1GenerateOutput` (itself the shape and the request model; a word of potter's, prefixed so a
  plugin's cannot collide).
- **The by-kind read sits on the filed-reply model itself**, never on `LLMCallRecord`: `NodeOutput.reply` is
  re-read from `dashboard.json` and through a served response model with no record around it, and the served
  route emits `said` as its own class.
- **The writer:** where the table names a kind for the REQUEST's reply model and the client handed back a parsed reply (a
  model on a fresh send, its dict on a replay), it files `reply = {kind, offered: paths(call.request
  .wire_schema), said: <the dump>}`, read through the record's own field, and `payload` holds no `response`.
  A parsed reply whose model no kind files is `payload.response` until link 3. The reply as sent is
  `payload.content` alone (symptom 7). `_call_record` stops filing `"type": call.label`. The writer names no
  kind and no shape.
- **An answered call's line is always filed.** `llm_call` appends the answered line outside its `try`; build
  the record inside the `try`, before the append, and raise a reply its kind refuses as
  `OptimizerPromptParseError` carrying the response's usage, as `answer` does at `:302-304`
  (`_failed_record` files `usage` for that error alone, `:205,214`), so an answered, billed call's line always
  holds its bill. The reply is banked in the reuse cache before the record is built
  (`infrastructure/llm/reuse_cache.py:105-112`), so a refused reply is replayed and refused again on a resume:
  it cannot happen while the shape is the model that parsed it, any refusal on an offline leg is a stop, and
  the report says what clears such a cache line.
- **The fold** (`build_node_block`): `NodeOutput.reply` is the line's `reply`; `NodeOutput.content` is
  `payload.content`, the reply as sent; `NodeOutput.response` is `payload.response`, a parsed reply no kind
  files yet (link 3 removes it). No lookup by node. `NodeOutput` has no defaults: census names every file a
  base run wrote that holds one (`dashboard.json`, an at-rest audit) and its fate in
  `infrastructure/data_root.py` (rebuilt, or the step's).
- **The served union is generated**: `scripts/build_ts_types.py` emits `NodeOutput.reply` as a union with one
  arm per registered kind (`kind` a literal, `offered`, `said` the kind's interface), built from
  `REPLY_KINDS.registered()` after the registries complete; it imports no optimizer package. `_served_roots`
  returns the routes' roots alone. If the OpenAPI document must carry the same union, it is built the same
  way in one place both read; say where.
- **The step** (pure, over the shapes the key it leaves wrote), for each `llm_call` line of each cycle ledger,
  inner trees included:
  - `payload.type` goes; a `payload.response` that is a string equal to the line's `payload.content` goes;
  - **the line is its own witness:** a dict `payload.response` the step's own literal statement of the L1
    shape reads whole moves to `reply`, its `kind` the L1 kind's literal, its `offered` the paths of the
    line's own `payload.response_schema`. The step reads no row name, no manifest and no live model;
  - **it refuses the landing, named by file and line,** on a dict holding `variants` that the literal shape
    does not read whole; on one whose line holds no `response_schema`; and on a mismatch: a schema property
    absent from the reply, or a reply key the schema did not offer holding a non-empty value;
  - any other `payload.response` stands.
- **Potter reads its own reply by kind:** `extract_l1_variants` goes; its callers take
  `audit.nodes[ctx.l1_row].output.reply`, narrow on its kind, and read `said` as `L1GenerateOutput`
  (attributes, no dict). A check that counts recombinations or overlays asks `offered` first. No check's
  verdict or evidence string moves.
- **The browser:** `variantsOf` and its comment go; `CallRun` narrows `block.output.reply` on `kind` and hands
  the L1 arm's `said.variants` to `L1Variants`, typed by the generated interfaces. A variant shows
  `pipeline_overlay` and `shots`, and the section its recombinations, only where `offered` holds the path;
  where it does not, nothing is drawn (not offered is not "none"). The Response column prints `reply.said`
  where the block holds a reply, else `response` where it holds one (until link 3), else `content`. Symptoms 8 and 9 as § ROOT states.

**Probes (before → after):**
- `git grep -cE "as L1Variant" -- webapp/components`: 1 → nothing (the row's Re-test).
- `git grep -c "variantsOf" -- webapp`: 2 files → nothing.
- `git grep -c "optimizers.potter" -- scripts/build_ts_types.py`: 1 → nothing.
- `git grep -c "extract_l1_variants" -- promptpotter`: `behavior_checks.py:3` → nothing.
- `git grep -c "\"type\": call.label" -- promptpotter/application/bench/llm_call.py`: 1 → nothing.
- `git grep -c "POSITION mints\|evidence_grounding?.citation ===" -- webapp`: 2 → nothing.
- `git grep -cE "variants|l1_layout|fork_proposal" -- promptpotter/domain/records/llm_calls.py`: nothing →
  nothing (no optimizer's vocabulary in the domain file).

**First proofs, in this order, each on a scratch edit before the link's real edits; each has its stop:**
1. **The key reaches the table.** Register a scratch kind; `python scripts/build_specs.py`; diff
   `landing_key.json`. With no hunk: unchanged. Add the part; it moves. *Stop if* it needs an edit outside
   `landing_key_table` and `data_root()`.
2. **The record round-trips.** Build an `LLMCallRecord` with a reply from (a) a per-call renamed-alias L1
   class instance, (b) its replayed dict; dump as the ledger writer does; read through `RECORDS`; bytes equal
   on a second dump. Read it once before `complete_registries`. *Stop if* a dump differs, or the early read is
   anything but `RegistryIncompleteError`.
3. **The generator.** `python scripts/build_ts_types.py` with the table: `types.generated.ts`,
   `served_contract.py` and `openapi.generated.json` each hold the tagged union from one builder; a five-line
   narrowing on `kind` passes `npm run typecheck`, and reading `.said.variants` without narrowing is red.
   *Stop if* the union needs a hand-kept type, or TS and OpenAPI disagree.
4. **Writer and fold on one straight potter leg and one CAPO leg**, before any reader changes: `trace.json`
   equal to `<BASE>`, the six `--digests` equal, derived `audits` hold `nodes.<row>.output.reply.said.variants`
   (potter) and `nodes.<row>.output.content` (CAPO: its Response is not blank). *Stop if* a trace or digest
   moves, or any call files a refusal.
5. **The step on the three committed homes** (`pytest tests/edges/test_step_homes.py`), then on a base leg's
   copy with `land-data`, then the tip reads that home's dashboard and audits through their reads. *Stop if* a
   home refuses, a second walk moves a byte, or a base-written file fails to load.
6. **The behaviour key last**, after `behavior_checks.py` is edited and the keys regenerated: every digest
   old → new. *Stop if* any optimizer but potter moves, or a check's `passed` or `evidence` moves.
Links 2 and 3 run 2, 4, 5 and 6 again on their own kinds.

**Proof:**
- **The filed read's limit, measured** (scratch, uncommitted): lower `schemas.py::VARIANT_PROSE_MAX` below a
  banked `mechanism`'s length, load a committed step home through the ledger read, and say whether that line's
  bytes round-trip. Paste the one result; it is the Symptoms line's evidence.
- `python scripts/gate.py --changed` green (`layering`: `domain/` imports no optimizer; `ts-types`,
  `served-values`; `tests/edges/test_step_homes.py`, a second walk moving no byte; the web typecheck).
- **The type refuses the wrong state** (scratch edits, uncommitted): rename `L1Variant.mechanism` in POTTER
  alone, regenerate the keys and types: the landing key moves (paste old → new), a potter leg's `trace.json`
  moves, and `npm run typecheck` in `webapp/` is RED in `L1Variants.tsx` (paste the one line). At `<BASE>` the
  same rename leaves the landing key and `tsc` green: that is the row.
- **A plugin can file one** (scratch here; link 3 commits it): in
  `examples/optimizer-plugin/example_optimizer/members.py`, register a kind for `Reworded` (a `StrictModel`,
  `:81,93`: registration asks nothing of a reply model's base); the landing key moves and no file under `promptpotter/domain`
  changed. Paste the two-line diff and the keys. Do not commit it.
- **The step on the committed homes:** per home, the `llm_call` lines holding `reply`, those still holding a
  dict `payload.response` with a `variants` key (0), and the `offered` table. Paste.
- **The step on a base leg:** build the base's potter legs once (`git worktree add /tmp/r10c-base <BASE>`;
  there, `PROMPTPOTTER_HOME=/tmp/r10c-home python scripts/offline_run.py --optimizer potter`; each leg's home
  is printed as `leg <name> <path>`), copy the homes of `potter/renamed-rows` and of one leg whose L1 offered
  recombinations (census says which), and land your tip on each copy (`python -m promptpotter land-data`, the
  home set to the copy; print the command beside its output): every answered `gen` line holds `reply`, and the
  `offered` counts before (by schema) and after (by field) are equal. Paste.
- **The leg reads it:** the tip's `potter/renamed-rows` derived `audits` hold
  `nodes.gen.output.reply.said.variants` on every round whose `gen` call answered, and
  `nodes.crit.output.reply` is null. Paste one path and its variant count.

**Stop-if:**
- The writer cannot reach the request's reply model or wire schema at `_answered_record`.
- `REPLY_KINDS.parse` runs on a path before the registries complete (`RegistryIncompleteError` on any leg or
  verb): report the path; never register from `domain/`.
- The landing key does not move with a registered kind's shape and making it move needs more than the one
  named row in `scripts/build_specs.py`.
- The generated union cannot be tagged without a hunk in a file not owned; or the OpenAPI contract and the TS
  types cannot share one builder.
- Census finds a writer at `<BASE>` other than potter's L1 proposer filing a dict with a `variants` key.
- A check's `evidence` or `passed` moves on any leg, a `trace.json` moves, or a leg moves by more than § The
  keys names. A `p_served` or `p_unread_fields` raise.
- Any file under "You need NO hunk in" needs one.
- The web lane cannot run in your session: finish the Python side, push `wip/r10c`, report the webapp half as
  owed with the files' intended diff. Never commit an unchecked `.tsx`.

## Link 2: potter's L2 kind, by the same mechanism
**Decision:** a second registered kind; nothing in `domain/`, the writer or the fold changes.

**Owns:** `potter/dispatch/schemas.py` (`L2ContextOutput`'s kind; the whole steer reply, composed of
`L2RecombiningOutput`, `Terminating`, `Forking` with `StandingForkProposal`, registered);
`potter/behavior_checks.py` (`extract_l2_output`, `L2Output`, every check reading `out.get(...)`); one step
function and one `Step(` in `maintenance/steps.py`; `webapp/components/node-surface/NodePane.tsx::CallRun`
(the L2 arm of the union); the generated files.

**Change:**
- `L2ContextOutput` names potter's L2 kind (its per-call classes inherit it); the kind's shape is the whole,
  stated once beside `build_l2_response_model`, which is untouched: a call still sends only what it offers.
  L3 composes `Forking` and `Terminating` on another core; link 3 registers its kind.
- **The step**: a dict `payload.response` its literal statement of the whole reads moves to `reply` under the
  L2 kind, `offered` from the line's own schema; the same three refusals as link 1's, keyed on `l1_layout`.
- **Potter's L2 checks** narrow on the kind and read `said` attributes; a check reading a proposal asks
  `offered` first. `extract_l2_output` and `L2Output` go.
- **The browser:** `CallRun`'s narrowing gains the L2 arm: it draws nothing new for it beyond the Response
  column's `reply.said`, and the L1 section still compiles because it narrowed on `kind`. `npm run typecheck`.

**Probes:** `git grep -c "L2Output\|extract_l2_output" -- promptpotter`: `behavior_checks.py` → nothing.
`git diff --stat <link 1> -- promptpotter/domain promptpotter/application/bench` prints nothing.

**Proof:** `gate.py --changed` green, the typecheck in it; `trace.json` of a straight and a nested potter leg
equal to `<BASE>`'s; per committed home and on a copy of a base straight potter leg's home landed by your tip,
the L2 lines by state (fork offered and none made, offered and made, not offered; recombinations offered or
not; terminate offered or not), before by schema and after by `offered`, equal, and 0 lines still holding a
dict with `l1_layout`. Paste each, and name each state no line you read witnessed.

**Stop-if:** the whole cannot be composed without moving a wire schema (`trace.json` differs); a banked L2
dict the whole refuses (paste its key set); link 1's `domain/` or writer needs a hunk; any holder census finds
outside the Owns list.

## Link 3: every other parsed reply registers its kind; `payload.response` goes
**Decision:** no parsed reply is filed untyped; the second home this chain would otherwise leave is deleted.

**Owns:** `potter/dispatch/schemas.py` (`L1CritiqueOutput`, `:254`, and its per-call builder; `L3PlanOutput`,
`:518`, its whole composed with `Terminating` and `Forking` as link 2's is); `application/bench/task_context.py`
(`CheckinOutput`, `:74`); `examples/optimizer-plugin/example_optimizer/members.py` (`Reworded`); each one's
registration; `application/bench/llm_call.py` (the refusal, `_ledger_response_payload`'s end);
`domain/round_audit.py::NodeOutput.response` (it goes); `NodePane.tsx` (the fallback goes); every reader of
those replies census names (potter's critique and L3 checks in `behavior_checks.py` among them); one step
function and one `Step(`; the generated files.

**Change:**
- Each of the four reply models registers a kind (the bench's check-in under a bench word, the plugin under
  its own); a model built per call files under its base, a reply composed per call under its whole.
- **The writer refuses a parsed reply whose model no kind files**: a wiring fault raised before the send, never
  a line filed untyped. `payload.response` is written by nothing.
- **The step** moves every remaining dict `payload.response` by its own literal shape (the committed homes hold
  11 `l1_critique` lines and 1 `l3_plan` line; a check-in's lines sit in its draft's cycle ledger), `offered`
  from the line's schema, and refuses, named, a dict no literal shape reads: after it no line holds
  `payload.response`.
- `NodeOutput.response` goes; the Response column prints `reply.said`, else `content`: the whole rule.
- Readers of a critique's or a plan's reply narrow on kind. `domain/optimizer_state.py::CritiqueReadout` is a
  banked slice, not the reply: untouched.

**Probes:** `git grep -c "\"response\"" -- promptpotter/application/bench/llm_call.py
promptpotter/domain/round_audit.py`: → nothing. `git grep -c "response: Any" --
promptpotter/domain/round_audit.py`: 1 → nothing. `git grep -c "output\.response\|output?\.response" --
promptpotter webapp/components webapp/lib`: → nothing.

**Proof:** `gate.py --changed` green; first proofs 2, 4, 5, 6 on these kinds; per committed home and per base
leg home landed by your tip, 0 `llm_call` lines holding `payload.response`; a CAPO, a GEPA and a LEVI leg's
derived `audits` hold `output.content` on every answered call and `output.reply` null; a check-in's line
(the offline world's, if a leg runs one: say which) holds `reply` under the bench's kind. Paste each.

**Stop-if:** census finds a model handed to a call as its reply that is none of the four and that you cannot
register in a file you own (name it, its file, and land links 1 and 2); a banked parsed reply no registered
shape reads; a `trace.json` moves; a critique's per-call class is not read by its base.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat <BASE> arc/r10c -- tests/journeys tests/edges/step_homes tests/edges/test_step_homes.py
   scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py scripts/gatehouse scripts/gate.py`
   prints nothing.
2. `git diff --stat <BASE> arc/r10c -- promptpotter/application/optimizer_contract.py
   promptpotter/application/optimizer_manifest.py promptpotter/domain/dashboard_fold.py
   promptpotter/domain/narration.py promptpotter/domain/pipeline_schema.py
   promptpotter/domain/dashboard_rows.py promptpotter/application/optimizers/potter/members.py` prints nothing;
   `-- promptpotter/application/maintenance/landing.py scripts/build_specs.py` prints the named lines alone.
3. Re-chain the two steps among the tail's others: each `from` is the key before it at the landing.
4. Regenerate every generated file and BASELINE after the cherry-pick; `python scripts/gate.py --web` in a tree
   that holds `node_modules`; one full gate on the merged branch.
5. `python -m promptpotter land-data --dry-run` on the desk home, and on the box's before it deploys: a refusal
   names a banked reply of an older shape or a line whose schema and reply disagree, and is the operator's to
   settle (translate it in the step, or delete that campaign).
6. The holdouts § Proof names: a committed step home that witnesses them is a judge chain's.
7. Open a potter round's `l1_generate` node in the webapp, on a shipped manifest and on a renamed-rows cycle:
   the Candidates section, its list of grounded arms, a variant with shots not offered, the Response column.

## Report (`report.md`, pushed to `out/r10c-report`, at most 400 words + appendices)
As `common.md` § FINAL REPORT, and:
- the base sha; each commit and +added / -deleted under `promptpotter/`, `webapp/`, `scripts/` and test code;
- per link: the landing key old → new and its step's count over each committed home; `SERVED_CONTRACT`
  old → new; potter's fingerprint and `treatment:potter` old → new or "unmoved"; every other optimizer's;
- `--against <BASE>`: the legs that moved and by what, against § The keys;
- `p_served`, `p_unread_fields`, `test_facts`, `test_lines` before → after;
- the `scripts/build_specs.py` hunk against r19c's literal; the `offered` tables; the branches no line
  witnessed; the filed read's limit as measured; what clears a refused reply from the reuse cache.

**Appendix "Lander's lines"** (verbatim text, ready to paste):
- `CHANGELOG.md`: one plain line from a user's view (a round's generated candidates and steers are filed in a
  typed record with what each call was offered; the candidate view lists the round's grounded arms instead of
  guessing a candidate's panel from its quote).
- `docs/specs/code-debt-cleanup.md` § R10: delete the row **A banked L1 variant reaches the browser untyped**;
  the header's "row 2 is r10c's" goes; the status line gains "r10c: a reply's kind is filed with its line and
  its member registers the shape"; the index row for R10 drops r10c from its "next" cell.
- § R24: the line "`node-surface/L1Variants.tsx`'s quote join: r10c" goes; the header's `permitted_stated`
  survivor loses "r10c" and points at the row below.

**Appendix "Rows to file"** (full ledger text, each under its root):
- Under R10: **An arm does not file the reply variant it was built from**: an arm's position is `held + idx`
  (`optimizer_contract.py::Proposals.arms`), a proposal held twice is one arm
  (`runner/round.py::_one_arm_each`), and no line joins a proposer's variant to its arm, so "which variant
  made this arm" is a state the run enters and cannot report (it was a guess before r10c, by quote text).
  Root: a proposal carries, and its arm files, the call and the index of the reply item it was built from.
  Chain **r10f** (WAITS-ON r10e and r10c landed; `optimizer_contract.py::Proposal`, `Proposals.arms`, potter's
  `l1.py::l1_generate`, `domain/arms.py`, `domain/dashboard_rows.py::ServedArm`, `L1Variants.tsx`; L moves,
  one step). No edit in a file r10c owns closes it. **Re-test:** an `arm` line of a potter round holds its
  source call and index, and `L1Variants.tsx` shows a variant's arm by it.
- Under R24: **`permitted_stated` is served and no surface reads it**:
  `domain/pipeline_schema.py::NodeConfigParam.permitted_stated` (`:800`, set at `:1310`, read by the engine's
  `narrowing_of` at `:1056`) rides every served param and is the `p_served` survivor. Root, one of two, the
  operator's choice (chain **r24h**, WAITS-ON r24g): the axis editor shows what the operator stated
  beside what the schema permits; or the field leaves the served and recorded shape and `narrowing_of` takes
  the stated set from where it is laid (`NodeConfigParam` nests in `domain/records/lineage.py`, so that moves
  the landing key, one step). No suppression mark. **Re-test:** `python scripts/complexity_ledger.py` lists no
  `permitted_stated` under `p_served`.
- Symptom 11, with its root, where census confirms it. Nothing else: a row this chain would spawn is closed
  in it.

**Appendix "Symptoms"**: `file:line`, symptom, suspected root, for everything in § Symptoms you confirmed and
everything you met.
