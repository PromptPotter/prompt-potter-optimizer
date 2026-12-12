# r24a-filing-drops-computed: every filing door dumps a model without its computed fields, so a filed model carries its own words; `Estimate` serves its point, band and text, and the browser's copy of them goes

## Decisions (all DECIDED, coordinator 12-12)
The operator ruled on 2026-12-12: "every filing door dumps a model WITHOUT its computed fields. A display-only
`@computed_field` then rides the served read and never the file, so a filed model (`Estimate`, `Overshoot`, …) can
carry its own words." The four questions that ruling left are decided below. Each was read at `6e2eb83bb`.

1. **The person-facing checkouts are filed too.** These are `dashboard.json`, `index.json` and `rounds/round_*.json`,
   each `FOR_A_PERSON` / `Opaque` in `data_root.py::KINDS`.
   - **DECIDED (coordinator, 12-12): option A. Every file a door writes under the data root drops computed fields,
     with no exception, and `dashboard.json` loses `vs_reference_name` and `ArmSamples.count`.** Why:
     - The round file is parsed back already. The holdout's `scripts/offline_run.py:1852` (`_ranked`) validates each
       round file through `Round.model_validate`, and `extra="forbid"` reaches `Estimate`. So a round file that carried
       `Estimate`'s words would red every leg at link 2. The file is filed in fact, whatever its label says.
     - With no exception, the rule's probe can be zero (§ Link 1, Probes).
     - Cost: `dashboard.json` loses the two computed fields it carries today, `ArmReading.vs_reference_name`
       (`arm_reading.py:253`) and `ArmSamples.count` (`:126`).
       - Both stay served at every read.
       - No code reads either from the file. `tests/journeys/leg_reads.py:197` reads only
         `sample_lookahead_discards`, and the webapp reads `vs_reference_name` off the served round and the served
         reading (`RoundFileView.tsx:26`, `SearchpointDocument.tsx:171`).
       - The headless folder keeps `readout.log`, which words estimates through `Estimate.text` by attribute,
         unchanged.
   - Option B, not taken: `dashboard.json` and `index.json` would have stayed surfaces, with a raw dump each.
2. **The old kept `resolve-origin` answers stay refused. DECIDED (coordinator, 12-12): accept.** Link 1 fixes them
   from then on; the acks already filed are R18's root, named in § Symptoms 1 for sequencing.
   - **The live bug.** `dispatcher.py:542` keeps a task's answer with
     `_answer_adapter(kind).dump_python(applied, mode="json")`, which includes computed fields. `resolve-origin` is a
     host tool (`command_kinds.py:356–358`, `anyone("new")`, `answering="task"`). Its answer, `ResolveOriginResponse`
     (`campaign_acts.py:159`), reaches six computed fields:
     - `OriginReadiness.complete`;
     - `CampaignPipelineResponse.reach`, `OptimizerSetup.reach`;
     - `NodeConfigParam.lockable`;
     - `NodeOutputSchema.contract`, `NodeOutputSchema.editable_types`.
   - So `kept_answer` (`:298–299`) refuses every such answer. A scratch round-trip through the dispatcher's own
     adapter refused with `extra_forbidden at draft.readiness.complete`.
   - It refuses at two doors: a host reading that task's result (`host_surface.py:508`, `:509` at `55503e4ba`), and a
     retry under its key (`dispatcher.py::_kept`). No test or leg files a `resolve-origin` (`git grep -l "resolve.origin" -- tests scripts`
     is empty), so nothing is red.
   - Link 1 fixes every answer kept from then on. The acks already filed stay refused:
     - `CommandAckRecord.answer` is an open `dict` (`command_events.py:124`), so the landing key does not move;
     - `STEPS` has no slot without a key move.
   - **Accepted: no step.** The commit body and the report name it.
   - Typing the kept answer is R18's row "A command's kept answer is outside the landing key"
     (`code-debt-cleanup.md:353`, `:350` at `55503e4ba`): its own root, which moves the key (§ Dropped c).
   - Link 1 itself moves one more filed file's bytes under decision 1A: `dashboard.json` (§ The keys). No step is owed:
     it is `Opaque`, read back by no parser, and rewritten at each close and drain.
3. **The browser's number format keeps one parity fact. DECIDED (coordinator, 12-12): narrow the table to the `point`
   column; `format.test.ts` keeps its one fact.**
   - After link 2, `fmtUnit` and `fmtLift` (`format.ts:137`, `:153`) still hand-copy `paired_reading.py`'s
     `level_text` / `lift_text` at more than 40 call sites, for bare numbers no `Estimate` carries (seconds, tokens,
     USD sums, rates).
   - The suite cut kept the parity table for that reason (`.scratch/sequence-2026-12-09/suite-cut/FINAL.md:1600`,
     KEEP).
   - **Narrowed:**
     - `estimate-words.generated.json` keeps one column, `point`: a value's words per unit × form.
     - `format.test.ts` keeps its one fact, over `fmtMetric`, which stays as the format of a bare value.
     - The band and text columns go with `fmtBand` and `fmtEstimate`.
     - The file's path is unchanged, so `scripts/gatehouse/graph.py:64, :340–341` (holdout) still names a live file.
   - Not taken: deleting the table and the fact.
4. **`ServedOvershoot` does NOT collapse onto `Overshoot`. DECIDED (coordinator, 12-12): it stays; no collapse, since
   `piece_edges` would rise.**
   - `Overshoot` sits in `domain/spend.py`, piece Money (`scripts/gatehouse/layering.py:233`).
   - A computed `said` there needs two things from pieces further out:
     - `Said` (`domain/said.py`, piece Control, `:288`);
     - `level_text` (`paired_reading.py`, piece Pipelines, `:249`).
   - Imports point inward (`layering.py:186–190`). So both imports count against the order, and `piece_edges` goes
     391 → 393 (`complexity_ledger.py:83`), a row that only falls.
   - `money_text.py → paired_reading.py` is already one such edge.
   - **Kept: r24's `ServedOvershoot`** (`domain/dashboard_rows.py`, Control). The fact stays in Money, and its words
     stay in Control.
   - This departs from the ruling's own example ("`Overshoot`") and leaves R24's "one wire model per subject" with a
     served subclass. Link 1 makes the collapse possible; the piece order is what refuses it.
   - Its stated reason ("a computed field on `Overshoot` is dumped into filed lines and refused on read-back", r24
     brief `:331`) goes stale after link 1. Link 1 re-words that one line where it stands in code (§ Link 1).

## House rules
**Model: Opus.** **BASE: `55503e4ba`** (release/next, r01c landed), or release/next's tip at dispatch if it has
moved since.
- r01c landed at `55503e4ba`. It moved the landing key to `094c51294fe855fd` and `SERVED_CONTRACT` to
  `78d6fa2cddfad041`.
- r31 landed before `6e2eb83bb`. Its `read_model.py` defs are not the two encoders you edit.
- r24 (`r24-serve-then-delete`) may land before or beside you. It shares only the files in § Shared.
- Every `file:line` and count below was read at `6e2eb83bb`. Recount each one at your base, and cite ledger rows by
  their bold title: r01c's ledger hunks shift R24's lines by −3 (R24 `:654`, its bullet `:668`, R18's row `:350` at
  `55503e4ba`).
- Between `6e2eb83bb` and `55503e4ba`, none of this chain's code files moved but `host_surface.py` (+1 line).

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins.
**It differs:**
1. You file NO ledger row and no "rows to file". What you cannot close stops that link on a pushed green prefix and is
   said in the report, under R24.
2. You delete only the facts a link's census lists, never one you meet: after the cut, every survivor is admitted.
3. `gate.py --against` takes a REVISION: your base.
4. No xdist, no WSL gate. The co-author line names the model you run as.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r24a-filing-drops-computed <BASE>` (`55503e4ba`). If
`origin/wip/r24a-filing-drops-computed` exists, continue from it instead (common.md § successor).

**WAITS-ON (content checks on your base; a false one stops you).** `git grep -c` prints `path:N`, one line per file;
"nothing" is no file.
- r01c landed: `git grep -c "press: ForkCyclePayload" -- promptpotter/domain/hierarchy.py` prints
  `promptpotter/domain/hierarchy.py:1`.
- This chain has not landed:
  - `git grep -c exclude_computed_fields -- promptpotter/domain/fitness_fold.py` prints `promptpotter/domain/fitness_fold.py:1`;
  - `git grep -c "export function fmtBand" -- webapp/lib/format.ts` prints `webapp/lib/format.ts:1`;
  - `git grep -c fmtBand -- docs/specs/code-debt-cleanup.md` prints `docs/specs/code-debt-cleanup.md:1`.
- The key chain is whole: the `enters` of `STEPS`' last `Step` (`promptpotter/application/maintenance/steps.py`)
  equals `promptpotter/infrastructure/landing_key.json`'s `key`. Read both at your base (`094c51294fe855fd` at
  `55503e4ba`). This chain leaves the key unmoved.
- Not a stop: `git grep -c "class ServedOvershoot" -- promptpotter/domain/dashboard_rows.py` says whether r24 landed.
  It decides one line of link 1 (§ Link 1, ServedOvershoot).

**ROOT (R24):** one wire model per subject; a surface words nothing; a served field has a reader.
- This chain's share is two links:
  - Link 1: a filed model may carry its own words, so one rule decides whether a computed field reaches a file.
  - Link 2: `Estimate`, then, serves the words the browser copies, and the copy goes.
- The rule's whole file set is every door whose bytes reach a file under the data root, or a digest that is filed or
  compared with a filed one (§ Link 1, Doors). Served doors never change.

**ROWS IT CLOSES:**
- Under R24 (`code-debt-cleanup.md:657`), row **A derivation the browser runs holds a fact that serving it would
  delete**, its "Numbers and words" sub-bullet `lib/format.ts::fmtMetric`, `fmtBand`, `fmtEstimate`: Python's `Estimate`
  words them (`:671`). Link 2, whole.
- `fmtMetric` stays as the format of a bare value (decision 3). It words no `Estimate` after link 2, so the bullet's
  claim closes. The commit body says so.

**WHAT STAYS OPEN:**
- R24 stays **PARTLY**: its other sub-bullets are r24's or § Not in this chain's.
- R18's kept-answer row (`:353`) stays. Link 1 stops computed fields entering a kept answer, which is one cause of the
  drift it names. A renamed wire field still breaks an old kept answer.

**THE BAR:** readability first. Every design decision is made below. Where the tree contradicts one, stop that link on
the green prefix and say which; never redesign. **No paid call:** the offline world is zero spend.

## Proof, tests and the holdout
- **No link adds a test function.**
  - The rule is held by its probes (doc-claims) and the legs.
  - The served words are held by the server serving them and by `tsc` over the generated contract.
  - A broken view is found in use (`webapp/CLAUDE.md` § Testing posture).
  - A link proves itself by:
    - its probes (each red at base);
    - `gate.py --changed`;
    - the legs;
    - equals-main;
    - the scratch proofs named per link. These run in a scratch process and are never committed; report each.
- **The holdout is not yours.** Never edit any of these:
  - `tests/journeys/` and `served_leg.py::INVARIANTS`;
  - a `Leg` row or knob, or any line, of `scripts/offline_run.py`;
  - `scripts/gatehouse/`, `scripts/gate.py`, `equals-main`.

  Two holdout readers meet this chain:
  - `offline_run.py:1852` validates round files through `Round` (decision 1).
  - `offline_run.py::derived_files` (`:2030–2044`) digests `index.json`, `dashboard.json`, `export.json`, the round
    files, `readout.log` and `served.json`.

  A red `INVARIANTS` line, journey or leg after your code stops that link before its commit; report it.
- **Census:** each link names the facts it deletes, with the suite cut's verdict.
- **Order:** 1, then 2. Each lands green alone.
  - Link 2 needs link 1. Without it, `Estimate`'s words would enter the ledgers, `export.json` (read back by
    `campaign_store.py:508`), the kept answers and `round_document_digest`.
  - That digest is filed as `RoundProposedRecord.consumed` (`node_context.py:122`), and a resume compares it
    (`runner/round.py:109`, `resume.py:144`). A moved digest makes every resume re-propose, which means paid requests.
- **At the tip:** run the full gate, then `gate.py --against <your base>`.
  - **Unmoved:**
    - the landing key (`landing_key.json` byte-equal after EVERY link) and `docs/specs/data-root.generated.json`;
    - every behaviour key, built-in fingerprint, the estimator, `WORLD`, every treatment digest;
    - each leg's round decisions and REQUESTS. A moved request stops the link: an `Estimate` reaches a prompt only by
      attribute (`panels.py:203` reads `.band`), and no loop dump reaches an `Estimate`.
  - **What MAY move, named per leg:**
    - link 1: `dashboard.json` (decision 1A: its computed names drop, recounted at base);
    - link 2: `served.json` (every `Estimate` gains `point`, `band` and `text`).
    - Round files and `export.json` never move.
- **Docs ride in the commit of the code they describe**; every ledger hunk is named in its commit body.

## The keys (one moves, at link 2: the served contract)
- **The landing key: unmoved, by construction.**
  - `scripts/build_specs.py::_schema` digests `json_schema()` in VALIDATION mode, so a computed field never enters
    it, and a field serializer never does either.
  - Link 1 changes no field. Link 2 adds computed fields alone.
  - `KindTable.schemas()` (`domain/kinds.py:38–43`, what `_schema` calls for a `KindTable`) uses
    `model_json_schema()`, validation mode too, so the ledger-kind shapes do not move either.
  - Run `build_specs.py` after each link: `git diff <base> -- promptpotter/infrastructure/landing_key.json
    docs/specs/data-root.generated.json` is empty, or you stop. This is the stop-if for `_schema`'s `KindTable`
    arm as well: a moved `kinds` digest names the model, and stops the link.
- **Filed bytes: unmoved for today's models, with one named exception.**
  - At `6e2eb83bb`, a walk of every parsed `KINDS` row's SERIALIZATION schema found no `readOnly` (computed) field
    reachable but the two the hand serializers hide:
    - `FoldBasis.chain` → `NodeOutputSchema.contract`, `.editable_types`;
    - `CutRead.rows` → `NodeConfigParam.lockable`.
  - The models that reach a computed model, so that link 2 would reach them:
    - `charges` (SURVIVOR, `Overshoot`);
    - the cycle and draft `export.json` (`Estimate`);
    - the cycle, draft and workspace ledgers: `bench_scored`, `cycle_final`, `origin_bench_paired`, `pass_graded` and
      `round_closed` (`Estimate`), `cycle_minted` (`NodeConfigParam`), `fold_basis` (`NodeOutputSchema`);
    - the kept answers: `verify-candidate` and `held-out` (`Estimate`), `resolve-origin` (decision 2).
  - **Two exceptions:**
    - a `resolve-origin` ack filed after link 1 drops the computed keys a base ack held (decision 2). No leg files one.
    - `dashboard.json` (decision 1A) drops the computed fields its models reach at your base. Recount them there
      (each dashboard model's `model_computed_fields`): `ArmReading.vs_reference_name` and `ArmSamples.count` at
      `6e2eb83bb`, and more if r24 landed first. No step is owed: the row is `Opaque`, nothing parses the file back
      (`persistence-and-state.md:75`: "a read serves the fold, never the file"), and each close and drain rewrites it.
- **`SERVED_CONTRACT`** (`presentation/api/served_contract.py:4`, written by `scripts/build_ts_types.py`). Read it at
  your base (`78d6fa2cddfad041` at `55503e4ba`).
  - Link 1 leaves it unmoved: no served shape changes, and `FoldBasis`, `CutRead`, `CycleMintedRecord` and
    `FoldBasisRecord` sit in no served spec (`git grep -c` in `openapi.generated.json`,
    `events-asyncapi.generated.json` and `types.generated.ts`: 0 each). If it moves, stop and name the model.
  - Link 2 moves it: name it old → new.
- **Generated, by their scripts, never by hand (link 2):**
  - `webapp/lib/api/types.generated.ts`, `docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json`
    (each holds `Estimate`);
  - `webapp/lib/served-values.generated.ts` (the gate's `served-values` check names it);
  - `webapp/lib/__tests__/estimate-words.generated.json`;
  - never: `data-root.generated.json` and `landing_key.json`.
- **Caches, not keys:**
  - `pipeline_responses.py:570` and `served_dashboard.py:598` hash served dumps as validators, so a deploy answers
    fresh once. They stay raw dumps: a validator over a served shape should move when its words do.

## Link 1. One filing rule: a filed model is dumped without its computed fields; the two hand exclusions go
- **Wrong (at base):**
  - Whether a computed field reaches a file is decided per model, by hand.
    - `FoldBasis._declared` (`domain/fitness_fold.py:364–367`, a `field_serializer("chain")` with
      `exclude_computed_fields=True`) and `CutRead._rows_as_read` (`domain/records/lineage.py:81–86`, which excludes
      `NodeConfigParam.model_computed_fields`) hide their computed fields from the ledger.
    - Every other door dumps with them: 160 dump sites at `6e2eb83bb`
      (`git grep -cE "model_dump(_json)?\(|\.dump_json\(|\.dump_python\(" -- 'promptpotter/*.py'`).
  - Two consequences stand today:
    - the `resolve-origin` kept answer refuses at replay (decision 2);
    - `dashboard.json` carries two served words (decision 1).
  - And the rule's absence forbids every display word on a filed model. `paired_reading.py:1` says so: "no
    `@computed_field`: a banked, hashed reading holds facts alone".
- **The decision: one rule, spelled once, called where the bytes are made.**
  - **`domain/strict_model.py`** (piece Host, so every door may import it) gains two defs after `RequestBody`. They
    are the only spelling of `exclude_computed_fields` in the package:

    ```python
    def filed_dump(model: BaseModel, *, mode: Literal["json", "python"] = "json", **narrowing: Any) -> dict[str, Any]:
        """*model* as a file holds it: its fields alone. A computed field is a served word: it rides the served read
        and never a file, whose reader's model refuses it (`extra="forbid"`), nor a digest an identity is cut from."""
        return model.model_dump(mode=mode, **narrowing, exclude_computed_fields=True)


    def filed_json(model: BaseModel, **narrowing: Any) -> str:
        """`filed_dump`'s rule in pydantic's own JSON, for the doors that file that form."""
        return model.model_dump_json(**narrowing, exclude_computed_fields=True)
    ```
    - `**narrowing` is pydantic's own `include` / `exclude` / `exclude_none` / `exclude_defaults` /
      `exclude_unset` / `indent` / `fallback`, which each door passes today. Two defs, because the repo files two byte
      forms: `json.dumps` of a JSON-mode dict, and pydantic's JSON. Unifying them would move every file's bytes.
    - Names checked: `git grep -nw "filed_dump\|filed_json"` is empty at `6e2eb83bb`.
  - **Every door keeps its byte form and its narrowing, and swaps only its dump for the rule's.** The encoders shared
    by many rows come first, so each new record kind, line kind or document inherits the rule with no edit at its
    door.

    | door (`6e2eb83bb`) | what it files | becomes |
    |---|---|---|
    | `infrastructure/store/read_model.py::_ledger_row` `:956–957` | every cycle, draft and workspace ledger line | `json.dumps(filed_dump(record, fallback=str), ensure_ascii=False).encode()` |
    | `read_model.py::model_line` `:952–953` | the ruler, bank labels and cuts, consent | `json.dumps(filed_dump(row), …)` |
    | `domain/wire_record.py::_dumped` `:78–79`, and the generator's emitted `:224–225` (python mode, `exclude_none`) | each archive answer's nested models (`FiledAnswer.wire()`, `measurement_archive.py:228`) | `filed_dump(model)`; the emitted code calls `filed_dump(owner.f, mode="python", exclude_none=True)`, with `filed_dump` in its namespace |
    | `infrastructure/store/doc.py::Doc.save` `:33` | bulletins, grants, blocklist | `write_json(self.path, filed_dump(doc))` |
    | `infrastructure/store/command_log.py:488` (`COMMAND_LOG_ADAPTER.dump_json`) | the command log | `lambda row: filed_json(row).encode()` |
    | `infrastructure/holders.py:25`, `:35` (`BOX_LINE.dump_json`) | the box log, and the told-line check of the same bytes | the same, both sites |
    | `infrastructure/store/wallet_store.py:187` | `charges` lines (`Overshoot`) | `filed_json(line).encode()` |
    | `wallet_store.py:149` | sealed keys | `filed_dump(…)` |
    | `infrastructure/store/campaign_store.py:123` | `index.json` (decision 1A) | `filed_dump(index)` |
    | `campaign_store.py:331`, `:357`, `:363` | campaign and group manifests | `filed_dump(…)` |
    | `campaign_store.py:679` | the experiment document in `ResolvedRunRecord.experiment` (a `dict` field) | `filed_dump(experiment, exclude_unset=True)` |
    | `infrastructure/store/draft_store.py:73` | the draft file | `filed_json(draft, indent=2)` |
    | `infrastructure/store/session_pointer.py:26` | the active pointer | `filed_json(hop)` |
    | `infrastructure/store/user_store.py:74` | the user record (decision 0011's survivor) | `filed_dump(user, mode="python")`: its mode kept |
    | `infrastructure/identity/tokens.py:90` | API tokens | `filed_dump(token)` |
    | `infrastructure/identity/oidc.py:436` | an OIDC session | `filed_dump(data)` |
    | `infrastructure/store/account_packs.py:18` | an account pack | `filed_json(banked, indent=2)` |
    | `infrastructure/llm/pricing.py:134` | the rates cache | `filed_json(held, exclude_none=True)` |
    | `infrastructure/llm/reuse_cache.py:133` | a reused LLM answer | `filed_json(response, indent=2)` |
    | `infrastructure/llm/capabilities.py:243` (`CACHE_SHAPE.dump_json`) | the capabilities cache | `filed_json(cache).encode()` |
    | `infrastructure/store/measurement_archive.py:374`, `:376`, `:507` | the archive's config and index lines | `filed_dump(entry, include=…)`, `filed_dump(entry)` |
    | `infrastructure/store/archive_queries.py:212` | the sample fold | `filed_dump(row)` |
    | `application/maintenance/landing.py:562`, `:637` | the landed stamp | `filed_json(stamp)` |
    | `application/scoring/closed_rounds.py:168` | the round files (parsed back by the holdout) | `filed_dump(closed)` |
    | `infrastructure/projections/live_dashboard.py:36` | `dashboard.json` (decision 1A) | `filed_dump(state, mode="python")`, `default=str` kept |
    | `domain/export.py::PromptExport.to_json` `:140–141` | `export.json`, read back by `parse_prompt_export` | `filed_json(self, indent=2) + "\n"` (its `serialize_by_alias` rides its config) |
    | `application/commands/dispatcher.py:542` | the kept answer | `filed_dump(applied) if keeps_answer(kind) else None`. Every kept kind answers one model, of exactly its adapter's member class: no subclass of `ResolveOriginResponse`, `PassGradedRecord`, `VerifySaturated` or `BenchScore` exists (`git grep`). |
    | `application/bench/llm_call.py:192` | `schema_repair_errors`, dumps inside `LLMCallRecord.payload` (`:179`, a ledger record's `dict` field) | `filed_dump(a)` |

    **Identity digests:** a digest over a dump is filed identity, so a display word never moves it.

    | door | becomes |
    |---|---|
    | `domain/round.py::round_document_digest` `:37–41` (filed as `consumed`, compared at resume) | `filed_dump(rr, exclude={"at_offset", "sheets"})` |
    | `domain/treatment.py:20` | `filed_dump(self)` |
    | `domain/bank.py:46` (`banked`, also the bank file through `tenant_dataset_store.py:73`) | `filed_dump(self, exclude={"id"}, exclude_defaults=True)` |
    | `domain/l4/cells.py:38` | `filed_dump(self, exclude_defaults=True, exclude={"id", "held_out"})` |
    | `domain/command_payloads.py:127` (`act_digest`; shared with r01c) | `filed_dump(self)` |
    | `domain/opt_search_point.py:186` | `filed_dump(prompt)` |
    | `domain/archive_row.py:110` | `filed_dump(self.grading)` |
  - **Deleted:** `FoldBasis._declared` (`fitness_fold.py:364–367`) and its `field_serializer` import (`:7`);
    `CutRead._rows_as_read` (`records/lineage.py:81–86`) and `field_serializer` from its import (`:8`). `_ledger_row`
    now drops what each hid, at every depth.
  - **Left raw, each for its reason:**
    - the served doors: `presentation/api/routers/reads.py:57`, FastAPI's responses, MCP, the SSE frames,
      `host_surface.py::_jsonable`, the terminal's renderers;
    - `views/render/export.py:219–234` (`candidates.jsonl`) and its `--out` transport `cycle_reads.py:171`: the served
      export, which a person or a tool reads;
    - the cache validators (§ The keys);
    - `campaign_store.py:690`: two models compared, the same dump on both sides;
    - `measurement_archive.py:500`: in memory;
    - `bench/resume.py:53` (`ReplayMismatch.inputs`): served, through `evidence/ab_replay.py::AbReport`;
    - the loop's dumps (`llm_call.py:88, :116, :171`, `inner/`, `optimizers/`): none reaches a computed model;
    - `application/maintenance/steps.py`: history.
    - `infrastructure/llm/pricing.py:432` (`ROUTE_ANSWER.dump_json`): a filed dataclass (`RouteAnswer`,
      `pricing.py:291–292`, a `data_root.py:182` cache row), no computed field is possible; a survivor of the third
      probe, reason: not a model. `filed_json` takes a `BaseModel`, so it stays raw.
    - `optimizer_manifest.py:551, :595, :605` (`prompt_hashes`, `Treatment.manifest`; compared at `resume.py:144`),
      `campaign_config.py:406, :623` (`Folded` layers) and `bench.py:82`: digests or config layers over models with
      no computed reach (held at `55503e4ba`: 29 roots, 41 models reached, none computed). Scratch proof 5 holds it; if it finds a computed field, that door joins the identity table.
  - **A door these tables miss** is in the root's file set by definition. Its bytes reach a file under the data root,
    or a digest that is filed or compared with a filed one. Convert it by the same rule and name it in the commit body
    and the report. A site you cannot class as filed, served, compare or in-memory stops the link.
  - **The rule's doc line**, in `promptpotter/infrastructure/store/CLAUDE.md` § Stores, after "a new file joins
    `data_root.py::KINDS` as one row, its shape its reader's own model": a filed model is dumped through
    `domain/strict_model.py::filed_dump` / `filed_json`, which drop its computed fields, so a computed field is a served
    word and never a file's or a digest's. It carries two probes:
    - `<!-- probe: git grep -cE "exclude_computed_fields" -- promptpotter/*.py == 2 -->`
    - `<!-- probe: git grep -cE "(write_json|write_text|write_bytes|append_jsonl|write_jsonl)\(.*model_dump" -- promptpotter/*.py == 0 -->`

      It goes red when a filing door dumps raw on its write line.
    - A third, measured at your tip: `git grep -cE "model_dump(_json)?\(|\.dump_json\(" -- promptpotter/infrastructure/*.py`
      `== N`, with each survivor's reason (served, compare, in memory) in the commit body. It goes red when any new
      raw dump lands in the filing layer.
  - **`paired_reading.py:1`** keeps its "no `@computed_field`" sentence until link 2 (its model has none until then).
  - **`ServedOvershoot`** (decision 4):
    - if it stands at your base and its docstring or a comment gives "filed lines refuse a computed field" as its
      reason, re-word that line to the piece order: `Overshoot` is Money's, and its words are Control's. One edit, in
      `domain/dashboard_rows.py`.
    - If it does not stand, say so in the report; r24's lander reads § Symptoms 5.
  - **`CHANGELOG.md`**, one line, a user's view: a host assistant reading the result of a check-in's origin
    resolution no longer fails.
- **Holders** (`git grep` at `6e2eb83bb`):
  - `FoldBasis` is held by `session.py:58` (built `:69`), `cycle_state.py:525` (`filed_basis`, compared by model
    equality at `scoring/walk.py:160`) and `FoldBasisRecord`.
  - `CutRead` is held by `launching.py:114–126`, `bench/fork.py:45, :112, :204` and `campaign_config.py:472`
    (`LaidSpan.cut`, in memory).
  - None dumps either but the ledger.
- **Scratch proofs** (report each):
  1. **One object, two encoders.** Parsing a file back and re-encoding it is not byte-stable: `dashboard.json` is a
     python-mode dump with `default=str`, `Round` holds a `CellSheet`, and some doors dump `exclude_unset`. So:
     - In one run of every leg kind at the tip, a scratch wrapper records each object every door in link 1's tables
       is handed.
     - Each object is encoded twice: by base's expression (the left column's line at `6e2eb83bb`, carried verbatim in
       the scratch; for `fold_basis` and `cycle_minted`, base's two hand serializers re-made as scratch functions) and
       by the tip's door.
     - The two must be byte-equal, but `dashboard.json`, which differs only by base's recounted computed names
       (§ The keys). One other byte's difference stops the link.
     - This covers the python-mode doors (`user_store.py:74`, `live_dashboard.py:36`) and the adapter doors (command
       log, box log, capabilities). Where no leg hands a door an object (a user record, an OIDC session), build one
       through its store in scratch.
  2. **Scan.** In every leg home at the tip, no JSON object in any file under the data root carries a computed field's
     name beside its model's fields (the names from each model's `model_computed_fields`). Report base's hits: expect
     `dashboard.json` alone.
  3. **The kept answer.** Through `dispatcher._answer_adapter(CommandKind.RESOLVE_ORIGIN)`:
     - shell `DraftCampaignWire.model_construct(readiness=OriginReadiness(gaps=[]))` inside
       `ResolveOriginResponse.model_construct(draft=…)`;
     - dump it through the door at `:542`, then validate it back.
     - At base: `extra_forbidden` at `draft.readiness.complete`. At the tip: no `extra_forbidden`.
     - Every kept answer in every leg's command log validates through `kept_answer` at both base and tip.
  4. **Digests.** `round_document_digest` of every round in every leg home is equal at base and at the tip.
  5. **No computed reach in the unlisted digest dumps.** Run in scratch (`python -I`-style, never committed) at base;
     it must print `OK` and exit 0:

     Roots, each the class its dump site holds (`git grep` at `55503e4ba`):
     - `optimizer_manifest.py:595` dumps `PipelineManifest.laid_over(...)` (`domain/pipeline_manifest.py:71`);
     - `:551` dumps an `OptimizerPromptTemplate` (`running_prompt`'s return, `domain/optimizer_template.py:22`);
     - `:605` dumps `self.knobs(n)`, a `StrictModel` of whichever member's `*Knobs` class (25 of them, found by walking
       `StrictModel`'s subclasses once `complete_registries()` has run);
     - `campaign_config.py:406` (`self`) and `:623` (`declared`) are both a `CampaignConfig`;
     - `bench.py:82` dumps a `Sample` (`domain/bank.py:12`), `include`d fields only.

     ```python
     import typing

     from pydantic import BaseModel

     from promptpotter.application.maintenance.landing import complete_registries

     complete_registries()
     from promptpotter.domain.bank import Sample
     from promptpotter.domain.campaign_config import CampaignConfig
     from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
     from promptpotter.domain.pipeline_manifest import PipelineManifest
     from promptpotter.domain.strict_model import StrictModel


     def subs(c):
         for s in c.__subclasses__():
             yield s
             yield from subs(s)


     def parts(a):
         yield a
         for x in typing.get_args(a):
             yield from parts(x)


     def reach(cls, seen):
         if cls in seen:
             return seen
         seen.add(cls)
         for f in cls.model_fields.values():
             for t in parts(f.annotation):
                 if isinstance(t, type) and issubclass(t, BaseModel):
                     reach(t, seen)
         return seen


     knobs = sorted({c for c in subs(StrictModel) if c.__name__.endswith("Knobs")}, key=lambda c: c.__qualname__)
     roots = [PipelineManifest, OptimizerPromptTemplate, CampaignConfig, Sample, *knobs]
     seen = set()
     for r in roots:
         reach(r, seen)
     bad = {f"{c.__module__}.{c.__qualname__}": list(c.model_computed_fields) for c in seen if c.model_computed_fields}
     print(len(roots), "roots,", len(knobs), "knob classes,", len(seen), "models reached")
     assert not bad, bad
     print("OK")
     ```

     Run once at `55503e4ba` with the repo venv (print only, writes nothing):
     `PYTHONPATH=. .venv/Scripts/python.exe -X utf8 <that file>` printed:
     ```
     29 roots, 25 knob classes, 41 models reached
     OK
     ```
     The executor runs it again at its tip. A non-empty `bad` stops link 1 and names the model. Also assert: each
     of the five digests of every leg home is equal at base and at the tip.
- **Probes (each red at base):**
  - `git grep -c exclude_computed_fields -- promptpotter/domain/fitness_fold.py`: `…:1` → nothing.
  - `git grep -c _rows_as_read -- promptpotter/domain/records/lineage.py`: `…:1` → nothing.
  - `git grep -cE "^def filed_(dump|json)" -- promptpotter/domain/strict_model.py`: nothing → `…:2`.
  - `git grep -cE "(write_json|write_text|write_bytes|append_jsonl|write_jsonl)\(.*model_dump" -- 'promptpotter/*.py'`:
    14 files, 18 lines → nothing (decision 1A).
  - `git grep -cE "(BOX_LINE|COMMAND_LOG_ADAPTER|CACHE_SHAPE)\.dump_json" -- 'promptpotter/*.py'`: 3 files → nothing
    (`ROUTE_ANSWER.dump_json`, a dataclass's, stays outside it and inside the third probe's `N`).
  - The two doc-claims probes above, green at the tip (`gate.py --only doc-claims`).
- **Census:** none. No fact pins either hand exclusion
  (`git grep -n "_declared\b\|_rows_as_read\|exclude_computed" -- tests webapp` finds none).
- **Ledger:** none. The rule closes no ledger bullet alone; link 2's does.
- **Parity:**
  - The five entry points file through the same doors, because the dispatcher is the one filer of a command's ack.
    So the CLI, `/potter-run`, `embedded_run`, REST and the webapp each file without computed fields at once, and a
    host's task result and a retry each read their kept answer back.
  - Nothing served moves.

## Link 2 [SERVED_CONTRACT]. `Estimate` serves `point`, `band` and `text`; the browser reads them, and its copy goes
- **Wrong (at base):**
  - `webapp/lib/format.ts:158–181` re-derives `Estimate`'s words:
    - `fmtMetric` (`:162–167`), `fmtBand` (`:169–173`) and `fmtEstimate` (`:175–181`, two overloads) mirror
      `paired_reading.py::Estimate.point` / `.band` / `.text` (`:430–451`), plain `@property`s the wire never carries.
    - A 672-row generated table pins the mirror (`webapp/lib/__tests__/estimate-words.generated.json`, written by
      `scripts/build_ts_types.py::_estimate_words` `:589–601`) through `format.test.ts` (28 lines, 1 fact).
  - Eight components call it: 25 call sites at `55503e4ba` (`git grep -nE "fmt(Metric|Band|Estimate)\b" -- webapp/components`,
    recounted): 19 of `fmtBand` / `fmtEstimate` and 6 of `fmtMetric` on an `Estimate` (`EvidenceCharts:138`,
    `FactorGrid:46–47`, `HeadToHeadVerdict:82, :95`, `SearchpointDocument:184`), beside the bare-cell `fmtMetric`
    at `EvidenceCharts:58`. Recount at your base.
- **The decision:**
  - **`Estimate.band`, `.point` and `.text`** each become a `@computed_field` above its `@property`. Each is
    described by its docstring, and their bodies are unchanged.
    - The TS type gains `band: string | null`, `point: string` and `text: string`.
    - Python's readers (`views/render/evidence.py::_scalar`, `panels.py:203`, the readout) read the same attributes.
  - **`paired_reading.py:1`**'s sentence becomes: a banked, hashed reading holds facts, and its words are computed
    fields, which no file and no digest holds (`strict_model.py::filed_dump`).
  - **The webapp reads the served words.** A nullable estimate reads `?.text ?? PLACEHOLDER` (or `?.point`); a sure
    one reads `.text`. `tsc` decides nullable or sure at each site; where it differs from this table, follow `tsc`,
    which is not a stop:

    | file | sites |
    |---|---|
    | `components/dashboard/scoring/OuterSignalPanel.tsx` | `:55`, `:111`, `:130` → `.text`; the import `:14` loses `fmtEstimate` |
    | `components/files/RoundFileView.tsx` | `:23`, `:59` → `?.text ?? PLACEHOLDER`; import `:6` |
    | `components/measurements/columns.tsx` | `:47` → `v.estimate?.text ?? PLACEHOLDER`; `:66` → `estimate.text`; import `:12` |
    | `components/searchpoint/EvidenceCharts.tsx` | `:138` → `row.estimate?.point ?? PLACEHOLDER`; `:139` → `row.estimate?.band ?? PLACEHOLDER`; `:58` keeps `fmtMetric` (a bare cell); import `:6` loses `fmtBand` |
    | `components/searchpoint/FactorGrid.tsx` | `:46–47` → `estimate?.point ?? PLACEHOLDER`, `estimate?.band ?? PLACEHOLDER`; import `:4` |
    | `components/searchpoint/HeadToHeadVerdict.tsx` | `:82` `level.point`; `:85` `level.band ?? PLACEHOLDER`; `:95` `lift.lift.estimate.point`; `:182` `lift.estimate.text`; imports `:10`, `:13`, `:15` |
    | `components/searchpoint/SearchpointDocument.tsx` | `:175` `fitness.text`; `:184` `benchPass.level?.point ?? PLACEHOLDER` (`VerificationMark.level: Estimate \| null`); `:188` `bench.level.text`; `:206` `paired.estimate.text`; import `:14` |
    | `components/searchpoint/VerifyReading.tsx` | `:28–29`, `:40–41` → `?.text ?? PLACEHOLDER`; `:55` `estimate.text`; import `:7` |
  - **`format.ts`:**
    - `fmtBand` and `fmtEstimate` (with both overloads) are deleted.
    - `fmtMetric` stays, the format of a bare value by its unit and form.
      - It takes `Pick<Estimate, "unit" | "form"> & { value: number | null | undefined }`, non-null; its `e == null`
        arm goes once `git grep` shows no caller passes null.
      - After link 2 its one production reader is `EvidenceCharts.tsx:58`; the six `fmtMetric(estimate)` sites
        (`:138`, `FactorGrid:46–47`, `HeadToHeadVerdict:82, :95`, `SearchpointDocument:184`) re-point to
        `.point` / `.text` in the table above.
    - The comment `:158–161` says that an estimate's words are served (`paired_reading.py::Estimate`'s `point`,
      `band` and `text`), and that `fmtMetric` words a bare value as `point` would, held to Python's by
      `estimate-words.generated.json`.
    - `signedIn` stays only if `fmtLift` still reads it; delete what nothing reads.
  - **The parity table, narrowed (decision 3):**
    - `_estimate_words` keeps unit × form × `_WORDED_VALUES`, unbanded (the `band` loop goes), and writes
      `{"facts": filed_dump(e), "point": e.point}`. `filed_dump`, not `model_dump`: the facts must not carry the
      words they are checked against, or `"band"` would stay in every row. Its docstring names `fmtMetric`.
    - `format.test.ts`:
      - `Row` becomes `{ facts: Pick<Estimate, "unit" | "form"> & { value: number }; point: string }`. An `Estimate`
        literal no longer typechecks, because the served type carries the words.
      - The fact checks `fmtMetric(row.facts)` against `row.point`.
      - The two placeholder rows (value null, value NaN) stay; the `facts: null` row goes with `fmtEstimate`.
- **Holders** (`git grep -nE "fmt(Metric|Band|Estimate)" -- webapp` at `6e2eb83bb`):
  - the 24 sites above, `format.ts` and `format.test.ts`.
  - `webapp/components/candidates/__tests__/series.test.ts:15` builds `fixture("Estimate", { value })` and reads
    `value` alone: unedited.
  - No other webapp file builds an `Estimate` literal (`git grep -nE "form: \"(level|lift)\"|ci_lo:" -- webapp`:
    `format.test.ts:9` alone).
- **Scratch proofs:**
  1. **Words.**
     - Find every `Estimate` in every leg's `served.json` by its seven fact keys, so a served object missing the words
       counts as a mismatch.
     - Its served `point`, `band` and `text` equal base's `fmtMetric`, `fmtBand` and `fmtEstimate` on the same facts
       (run base's `format.ts` under node in scratch). Zero mismatches; one stops the link.
     - Count the estimates whose `value` is null or non-finite. Expect 0: pydantic serializes a NaN as null, and
       `value: float` refuses null on a filed read-back. If any exists, stop and report it: Python's `level_text`
       prints `nan`, while the browser printed the placeholder.
  2. **Filed.** Each leg's `export.json` parses through `parse_prompt_export`. Each leg's ledgers replay. Every kept
     answer validates through `kept_answer`. `round_document_digest` is unmoved against base for every round. The
     round files are byte-equal to base.
  3. **Size.** The served dashboard and the largest served read of each leg, in bytes, before → after. Report them;
     never stop on size (R31 weighs them).
- **Probes (each red at base):**
  - `git grep -c "export function fmt\(Band\|Estimate\)" -- webapp/lib/format.ts`: `…:4` → nothing.
  - `git grep -lE "fmt(Band|Estimate)\b" -- webapp`: 10 files → nothing.
  - `git grep -c "@computed_field" -- promptpotter/domain/paired_reading.py`: nothing → `…:3`.
  - `git grep -c '"band"' -- webapp/lib/__tests__/estimate-words.generated.json`: `…:672` (one row a line) → nothing.
- **Census:** `webapp/lib/__tests__/format.test.ts`, 28 lines, 1 fact.
  - The cut's verdict (`FINAL.md:1595–1601`): "fmtEstimate words facts as Python does (672 generated rows) — KEEP";
    the null and NaN rows are MERGE into it.
  - Narrowed (decision 3), it keeps its 1 fact, about −8 lines.
- **Ledger:** strike the `fmtMetric`, `fmtBand`, `fmtEstimate` sub-bullet (§ ROWS IT CLOSES). Re-count R24's status
  probe (`:660`) and its table cell (`:54`) as measured.
- **Parity:** every served door dumps by default. So REST, the webapp, MCP and a host's `_jsonable`, the SSE frames,
  `embedded_run`'s answers and the CLI's served reads carry the words at once. The terminal words an `Estimate` through
  `evidence.py::_scalar`, unchanged: `Estimate` is a leaf there (`evidence.py:29–32, :43`), so `_fields`'
  `model_computed_fields` (`:91`) never lists its three. `--json` reads and `candidates.jsonl` (`export.py:231`, flattened
  by `_flat`) gain `point`, `band` and `text` (§ Symptoms 8).

## Dropped (with the reason)
- (a) A serialization context (`context={"filed": True}`) read by a `model_serializer` on `StrictModel`: every door
  then passes it, which is N call-site flags under another name.
- (b) Overriding `StrictModel.model_dump` to drop computed fields by default: the served doors would then need the
  flag, and FastAPI and MCP serialize through pydantic-core, not the override.
- (c) Typing `CommandAckRecord.answer` by its kind's answer: R18's row (`:353`). It moves the landing key and needs a
  step: its own root.
- (d) Folding the single-document stores into `Doc`: their reads name their own `FileKind` (`MANIFEST`,
  `SEALED_KEYS`), while `Doc`'s is `STORED_CONFIG`, so each refusal would change (§ Symptoms 3).
- (e) `Overshoot.said`: decision 4.
- (f) A served-only `Round` subclass to keep words in the round files: the round file is parsed back (decision 1).
- (g) The io primitives (`write_json`, `write_text`, `append_jsonl`) taking the model:
  - the repo files two byte forms, and each door narrows its own way, so the primitives would carry pydantic's
    narrowing;
  - they also write dicts no model made, so each would dispatch on model-or-dict at the door.
  - The rule sits instead in the encoders that already take models (the `Log` encoders, `Doc`, the adapters), and in
    the helper at the remaining doors. The three probes hold it.

## Not in this chain
- `fmtUnit` and `fmtLift` serving their words: they format bare numbers no model carries as an `Estimate`. Decision 3
  keeps them pinned.
- `graph.py`'s `_ESTIMATE_WORDS` (holdout): stays live under decision 3; a re-point, if ever needed, is briefed apart.
- R18's kept-answer row (`:353`): its root is the typed answer.

## Shrink
At `6e2eb83bb`, recount at your base (`python scripts/complexity_ledger.py`): `package_lines`, `test_lines`,
`test_facts`, `p_served`, `p_unread_fields`, `piece_edges` 391.

| link | deleted | added | census (test lines / facts) |
|---|---|---|---|
| 1 | `FoldBasis._declared`, `CutRead._rows_as_read`, two `field_serializer` imports (≈ 12) | `filed_dump`, `filed_json` (≈ 10 with docstrings); one rule line and two probes; one CHANGELOG line | 0 / 0 |
| 2 | `fmtBand`, `fmtEstimate` and its overloads, `fmtMetric`'s null arm (≈ 20, webapp); the `band` and `text` columns (half of the JSON's rows) | three `@computed_field` lines | ≈ −8 / 0 |

- `piece_edges` stays 391.
- `p_served` may rise by the three words if it counts a served property with no reader by name. Each has one (`.text`,
  `.point`, `.band` above).
- After each link:
  - measure `git diff --shortstat <base> HEAD -- promptpotter tests webapp` and the rows, and report them;
  - hunt a deletion wherever a link grows past its named additions;
  - run `python scripts/complexity_ledger.py --rebaseline` in a link whose rows rise, naming each raised row and its
    reason in that link's body.

## Owns
By def or line, wherever it lies; nothing else but a filing door the tables missed (§ Link 1, "A door these tables
miss"), named in its commit.
- **Link 1:**
  - `domain/strict_model.py` (two new defs, imports);
  - `domain/fitness_fold.py::FoldBasis` (`_declared`) and `:7`;
  - `domain/records/lineage.py::CutRead` (`_rows_as_read`) and `:8`;
  - each door line in link 1's two tables, in its file:
    - `read_model.py`, `wire_record.py`, `doc.py`, `command_log.py`, `holders.py`, `wallet_store.py`;
    - `campaign_store.py`, `draft_store.py`, `session_pointer.py`, `user_store.py`, `identity/tokens.py`,
      `identity/oidc.py`, `account_packs.py`;
    - `llm/pricing.py`, `llm/reuse_cache.py`, `llm/capabilities.py`;
    - `measurement_archive.py`, `archive_queries.py`;
    - `maintenance/landing.py` (`:562`, `:637` alone);
    - `scoring/closed_rounds.py`, `projections/live_dashboard.py`;
    - `domain/export.py::PromptExport.to_json`, `commands/dispatcher.py:542`, `bench/llm_call.py:192`;
    - `domain/round.py::round_document_digest`, `treatment.py`, `bank.py::banked`, `l4/cells.py`,
      `command_payloads.py:127`, `opt_search_point.py:186`, `archive_row.py:110`;
  - `promptpotter/infrastructure/store/CLAUDE.md` § Stores (one line, two probes);
  - `CHANGELOG.md` (one line);
  - `domain/dashboard_rows.py::ServedOvershoot`'s one reason line, if it stands (§ Link 1).
- **Link 2:**
  - `domain/paired_reading.py`: `Estimate.band`, `.point`, `.text` and `:1`;
  - `scripts/build_ts_types.py::_estimate_words` and its docstring (`:589–591`, re-worded from `fmtEstimate` to
    `fmtMetric`);
  - `webapp/lib/format.ts`: `fmtMetric`, `fmtBand`, `fmtEstimate`, `:158–161`, and `signedIn` if orphaned;
  - `webapp/lib/__tests__/format.test.ts` and `estimate-words.generated.json` (regenerated);
  - the eight components' sites in link 2's table.
- **Every link:**
  - `docs/specs/code-debt-cleanup.md`: R24's lines alone, by title (the sub-bullet, `:660`, `:54`);
  - the generated files, regenerated and never hand-edited;
  - `scripts/complexity_ledger.py::BASELINE`.

**Shared with a chain abreast, re-made or regenerated by whichever lands second:**
- r01c (`origin/arc/r01c-listing-is-a-read` at `d869b7d92`):
  - `domain/command_payloads.py` (yours: the `:127` dump in `act_digest` alone);
  - `CHANGELOG.md`, `complexity_ledger.py`, `served_contract.py`, `types.generated.ts`, `openapi.generated.json`,
    `events-asyncapi.generated.json`;
  - the ledger (R24's lines shift by −3).
- r30e (`.scratch/sequence-2026-12-09/cloud/r30e-fixture-named-smoke.md`, running): `scripts/build_ts_types.py`
  (yours: `_estimate_words` and its docstring alone; r30e's is the walk wording, `:429` of its brief). Whichever lands
  second re-makes the generated files.
- r24 (`.scratch/sequence-2026-12-09/cloud/r24-serve-then-delete.md`):
  - `CHANGELOG.md`, the ledger's R24 lines (its own sub-bullets and the same status line), the generated files,
    `served-values.generated.ts`, `complexity_ledger.py::BASELINE`;
  - `domain/dashboard_rows.py` (yours: `ServedOvershoot`'s one reason line, if r24 landed).
  - r24 fences `paired_reading.py`, `format.ts`, `format.test.ts` and `estimate-words.generated.json` as this chain's
    ("chain A"), and `spend.py::Overshoot`, which this chain leaves untouched (decision 4).
  - No webapp component is in both chains.

**`landing_key.json`, `data-root.generated.json` and `STEPS` are never yours.**

**Never touch:**
- the holdout (§ Proof);
- r01c's: `hierarchy.py`, `mask/tree_lens.py`, `served_dashboard.py`, `useRemoteModel.ts`, `lib/api/reads.ts`,
  `ApplyScenarioPanel.tsx`, `CandidatesPane.tsx`, `host_surface.py`;
- r24's:
  - `hierarchy.py`, `hierarchy_subtree.py`, `dashboard_rows.py` (but for the one line), `money_text.py`,
    `served_dashboard.py`, `answers.py`;
  - `RunLimitsControl.tsx`, `run-limits.ts`, `LimitReconcile.tsx`, `node-config.ts`, the lineage and candidates
    derivations;
- `domain/spend.py`;
- `steps.py`;
- every webapp file not named;
- the live box.

## Symptoms (each assigned; list every other one you meet, fixed in the link where one edit in an owned file closes it)
1. **Fixed in link 1, for answers kept from then on. Its filed acks are R18's root**, the row "A command's kept answer
   is outside the landing key" (`code-debt-cleanup.md:350` at `55503e4ba`), now seen a third time. The coordinator
   sequences R18 next.
   - **What refuses:** a kept `resolve-origin` answer filed before link 1 refuses at a host's task read
     (`host_surface.py:509`) and at a retry under its key (`dispatcher.py::_kept`).
   - **The proof** (scratch, read-only, pydantic 2.13.4, at `6e2eb83bb`):
     - `DraftCampaignWire.model_construct(readiness=OriginReadiness(gaps=[]))` inside
       `ResolveOriginResponse.model_construct(draft=…)`;
     - dumped through `dispatcher._answer_adapter(CommandKind.RESOLVE_ORIGIN).dump_python(…, mode="json")`, the door
       at `:542`, it kept `{"gaps": [], "complete": true}`;
     - `validate_python` refused it with `extra_forbidden` at `draft.readiness.complete`;
     - the same dump with `exclude_computed_fields=True` kept `{"gaps": []}`.
     - `keeps_answer` is `True`, `host` is `True`, and `answering` is `task`.
     - The answer's serialization schema reaches six computed fields: `OriginReadiness.complete`,
       `CampaignPipelineResponse.reach`, `OptimizerSetup.reach`, `NodeConfigParam.lockable`,
       `NodeOutputSchema.contract` and `NodeOutputSchema.editable_types`.
   - **Why no gate saw it:** `CommandAckRecord.answer` is `dict[str, Any] | None` (`command_events.py:124`), so the
     landing key hashes no answer shape. No test or leg files a `resolve-origin`. No step can repair the filed acks
     without a key move.
   - Report it under R18, with the count of `resolve-origin` acks in any home you can read.
2. **Fixed in link 1:** whether a computed field reached a file was a per-model hand serializer. Two existed; every
   other door filed computed fields, and `dashboard.json` did.
3. **Said, NOT built:** `store/doc.py::Doc` says it is "the one door every document store keeps its file through", yet
   most document stores in link 1's table write their own. Their reads name their own `FileKind`. Folding them is
   `Doc`'s root (it takes its `FileKind`), not this one.
4. **Said:** `round_*.json` is `FOR_A_PERSON` (`Opaque`, "never read back"), yet the holdout parses it through `Round`
   (`offline_run.py:1852`). The label or the reader is wrong; decision 1A makes the rule hold either way.
5. **For r24's lander:** after link 1, `ServedOvershoot`'s stated reason (filed lines refuse a computed field) is
   stale. Its standing reason is the piece order (decision 4).
6. **Said:** dict-typed record fields filled from a dump (`ResolvedRunRecord.experiment`,
   `CommandAckRecord.answer`, `schema_repair_errors`) escape any encoder. Link 1 converts each door it finds. A new
   one is caught only by review, since an open `dict` is invisible to the landing key (R18's row and R21's
   `dict[str, Any]` count).
7. **Said:** under decision 3, `fmtUnit` and `fmtLift` remain a hand copy of Python's number rule, pinned by one
   fact. Serving every bare number's words is out of reach (more than 40 call sites, no model per number).
8. **Said (link 2):** the served export `candidates.jsonl` (`views/render/export.py:219–234`) gains three keys per
   estimate, `point`, `band` and `text`, as a served file should. Name it in the report.

## Push and report
- As common.md:
  - `arc/r24a-filing-drops-computed`, with `wip/` pushes;
  - one commit per link, subject ≤ 72 characters, body ≤ 3 bullets and under 1000 characters;
  - the FINAL REPORT on `out/r24a-filing-drops-computed-report`.
- The report gives, per link:
  - the probes, before → after;
  - each scratch proof's result;
  - `SERVED_CONTRACT` old → new;
  - the moved derived files by leg;
  - the dump-site census: each of the 160 sites classed filed, served, compare or in-memory;
  - the shrink rows;
  - the decisions it was built on.
