# logs-on-log: a line file the system decides on is appended through `Log` (move 3's cheap half, narrowed)

**BASE:** `529c5856a` (origin/release/next). Every file:line was read at BASE. `common.md` binds you; where it differs,
this brief wins. It differs once: **no data is wiped.** A reshape ships one step in
`application/maintenance/steps.py::STEPS` (operator, 2026-12-04), and this chain ships no reshape, so no step: a link
that needs one stops and is named.
**Keys:** NONE moves. Behaviour keys (potter `31851c5d539fdc6d`, capo `d867633c066c3a33`, capo-pobb
`67560c03becb8fac`, gepa `641bf5a3db13e478`, levi `384153aa1f7aba2d`, estimator `9938073f025fe11e`, `WORLD` `5`):
`scripts/offline_run.py::unrun` (:2130) keys a member's files and the toolkit they import (`_toolkit` :2125); no
store file is either. **Landing key `b8dc6f35352bd8bf` stays** (`application/maintenance/landing_key.json`):
`scripts/build_specs.py::derived_landing_key` (:85) hashes `{kind.name: row schema}`, never an appender. No link
edits a `data_root.py::KINDS` row or a field of `RulerFold`, `BankLabel`, `BankCut`, `ConsentLine`. A moved key or
digest is a failed proof, never a regeneration.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `backbone-v2.md:35–36`: each subject has one append-only log, "written through one appender type". Two stand at
  BASE: `read_model.py::Log` (:730, 5 holder files) and `io.py::append_jsonl` (:1309, 8 calls in 6 files).
- `architecture.md` §0 names one sole writer, the ledger's (`CycleEventLog.append`, :153), and no appender for these
  files: nothing there bars the move.
- `ruler.jsonl` is read by a tail (`ruler_store.py:38` `line_view`, registered in `_FED` at `read_model.py:243`) and
  appended past it (:61), so the tail re-opens the file for a line its own process wrote. `Log.append` hands it over.
- `roadmap.md:91–92` ("the run-data logs and consent onto `Log`"); `design-root-moves.md` 3e and decision (iv).

## Where the plan is wrong
- **`store/log.py::Log` does not exist** (the design's 3a, `launch-lines.md:121`): `Log` is `read_model.py:730`.
- **"`append_jsonl(` sites fall from 10":** measured 9 lines, 8 calls and the def.
- **The roadmap over-reaches for the leaf files.** `Log`'s docstring (:731–732) keeps `append_jsonl` for "a leaf
  file no fold reads". Out, each named for its owner: `outbound.py:76` (notices: the box-lines chain, move 8),
  `visit_records.py:39, 45` (another session's), `identity/grants.py:108` (both audits: `_AUDIT`, parsed by no
  reader, `data_root.py:135`; move 3's rest). 3e's "two audits onto `Log` now" is dropped here.
- **Only one of the four files has a tail.** `labels.jsonl`, `cuts.jsonl` and `consent.jsonl` are read whole per call
  by `read_rows` (`tenant_dataset_store.py:94, 119`; `user_store.py:79`), so for them `Log.append` feeds nothing and
  rings a bell nobody holds (`io.py::ring` :939: a temp-dir address, no file under the root). The move there is the
  appender type alone. They belong on `Log` because a DECISION is derived from their lines (which bank a name
  measures, which bank a recipe cut, which terms a principal accepted); a notice, a visit and an audit are shown
  and decide nothing. That is the line the docstring must draw: "no fold reads" does not draw it (`read_rows` reads
  notices and visits too). Read at BASE: `filed_notices` has 3 callers, all the trail (`account.py:315, 362, 390`);
  the visit tables are pruned by rewrite (`visit_records.py:51`), so they are no append-only log at all. Whether a
  visit read feeds a decision was not traced: link 1 greps `VisitRecordStore.kept`'s callers first and words the
  docstring by what it finds. The fence holds either way.
- **Dropped as a detour: making those three readers tails.** `line_view` files a checkpoint on a read
  (`code-debt-cleanup.md:126`), and move 3's rest folds them off the account's one log, which would delete three
  new `LineFold`s. Readers stay as they are.
- **(iv) says "`Log` adds no envelope, so no step": true only for one encoder.** `append_jsonl` writes
  `json.dumps(dict, ensure_ascii=False)` (spaced separators); the adapter nearest to copy,
  `wallet_store.py:187` `model_dump_json()`, is compact: other bytes, same schema, a landing that passes and a
  survivor file in two spellings. The equal form is `_ledger_row`'s (`read_model.py:765`) without `fallback=str`.
- **§ 0011's prose and the table disagree on consent** (`decisions.md:77` "what an account agreed to … is run
  data"; `data_root.py:221` `_SURVIVOR`). The table is what a wipe applies, so consent is treated as a SURVIVOR
  here. The operator names which is stale; do not edit either. Report it.

## Links (one commit each)
**Doors:** no door moves. All five reach these appends through `application/`: `bench/difficulty.py:175` (ruler),
`initialization/mint.py:494` (label), `datasets/loaders.py:284` (cut), `account.py:77` (consent). No route, no served
field, no CLI verb changes.
**The one adapter (link 1 adds it, links 2–3 use it):** a frozen model's row as
`json.dumps(row.model_dump(mode="json"), ensure_ascii=False).encode()`, one def beside `Log`. Grep its name first
(`model_row` is taken: 9 lines in 5 files, `optimizer_manifest.py`, `preflight.py`, `llm/`). `BankLabel` and `BankCut` are
dumped in python mode today (:90, :115): all `str`, so `mode="json"` is the same bytes; prove it, do not assume.
**Byte-equality, per link, before its commit:** drive the door in a fresh home at a BASE worktree and at the tip with
the same inputs and compare `sha256sum` of the written file. Three states each: an absent file, a file holding
lines, a file whose last line is torn (both paths cut it: `io.py::appending` :1252 is under `append_line` :1247 and
`Log.append` :746 alike). A scratch script, never committed, never a pytest (`tests/CLAUDE.md`: "moves no decision"
is no test). It writes through the stores of an opened `Root` (`_durable` :518–522 raises on a write before one)
and pins every clock it passes (`ConsentLine.at`; `RulerFold` stamps none). Fsync is unchanged: `_durable(path)`
is asked by path inside `appending`; pass no `durable=`.

### 1. The ruler's fold appends through `Log` [no key]
- **Wrong:** `RulerStore.fold` (:53–61) appends with `append_jsonl` beside the tail `_folds` (:37) reads.
- **The decision:** the store holds a `Log[RulerFold]` on its path, as `ChargeBook` holds its
  (`wallet_store.py:185`); `fold` appends through it. `Log`'s docstring (:731–735) is rewritten to the line above
  (decided-on files through `Log`, shown-only files through `append_jsonl`) and names its holders truly. If link 3
  is left out, the docstring names `consent.jsonl` as the one decided-on file still on `append_jsonl`, and why.
- **Holders:** `ruler_store.py:8, 61`; `read_model.py:731–735` and the new adapter; readers unmoved
  (`difficulty.py:220, 223`, `mint.py:340`, `session.py:296`, `views/measurement_log.py:291, 296`).
- **Probe:** `git grep -c append_jsonl -- promptpotter/infrastructure/store/ruler_store.py` 2 → 0; the sha proof;
  a second `fold` in one process reads its version without re-opening the file (count `read_tail` calls at BASE and
  tip in the scratch script: say both numbers).

### 2. A label's move and a recipe's cut append through `Log` [no key]
- **Wrong:** `relabel` (:85–90) and `record_cut` (:112–115) append with `append_jsonl`.
- **The decision:** one `Log` per file, held by the store; the path is built once (`_labels_path` :71 has a twin
  spelled inline at :115 and :119: one def for the cuts path too).
- **Holders:** `tenant_dataset_store.py:16–23, 71–72, 90, 115, 119`; callers unmoved (`mint.py:494`,
  `loaders.py:284, 300`, `evidence/read.py:186`, `maintenance/archive_maintenance.py:62, 210, 234`).
- **Probe:** `git grep -c append_jsonl -- promptpotter/infrastructure/store/tenant_dataset_store.py` 3 → 0; the sha
  proof on both files.

### 3. A consent line appends through `Log` [no key; a SURVIVOR on the live box]
**Separable and last. If the sha proof below is not equal in every state, this link is not built: `user_store.py`
stays at BASE, and the report names `consent.jsonl` for the box's one confirmed step (§ 0011).**
- **Wrong:** `UserStore.record` (:75–76) is the account's second appender beside its command log.
- **The decision:** `record` appends through a `Log[ConsentLine]`; `consent_trail` and `accepted_terms` unmoved.
- **The proof, wider than links 1–2:** lines covering each `ConsentEvent`, a set `device` (`Device`, a `StrEnum`),
  `device=None`, an empty and a non-ASCII `subject`; the three file states; and a file copied from a BASE-written
  home appended at the tip, its old bytes a prefix of the new. Report the shas.
- **Holders:** `user_store.py:10, 75–76`; readers `:78–88`, `account_trail.py:114`, `account.py:222`; the row
  `data_root.py:221` (never edited). After this link `append_jsonl`'s docstring ("THE appender of JSON rows",
  `io.py:1310`) says what it is now: the shown-only files' appender. That one docstring is your only edit of `io.py`.
- **Probe:** `git grep -c append_jsonl -- promptpotter/infrastructure/store/user_store.py` 2 → 0.

**The chain's fixed point:** `git grep -c "append_jsonl(" -- 'promptpotter/*.py'` 9 lines in 7 files (grants 1,
outbound 1, io 1, ruler 1, tenant datasets 2, user 1, visits 2) → 5 in 4 (6 in 5 if link 3 is left out);
`git grep -lE "\bLog[\[(]" -- 'promptpotter/*.py'` 5 files → 8 (7 without link 3).

## Owns
`ruler_store.py`; `tenant_dataset_store.py::TenantDatasetStore.{__init__, relabel, record_cut, cut, _labels_path}`
and its imports; `user_store.py::UserStore.{__init__, record}` and its import; the defs below.
**Shared files** (`store-callers` shares both; the split is its brief's own, `store-callers.md:118–122`):
- `read_model.py`: yours `Log` (:730–757: its docstring; its body only if a proof forces it, then stop and say so)
  and the one new adapter beside `_ledger_row` (:764). `ledger_log`, `line_view` (:1367) and `_CheckpointedTail`
  are fenced to you and you edit none. **`store-callers'`:** `successor_of` (:1259), `supersede_line` (:1266),
  `_own_record` (:1274), the two `_SCOPES` rows (:1287–1288), import :40.
- `io.py`: yours `append_jsonl`'s docstring (:1310) alone; `Appended` (:1297) and `append_line` (:1239) are fenced
  to you, unedited. **`store-callers'`:** the directory-name block (:474–494: `INNER_SANDBOXES_DIR`, 6 "sandbox"
  lines). Its other rows are `campaign_store.py` and `measurement_archive.py`: never yours.
- The three spying test files (§ Proof): `test_campaign_ceiling.py` is the launch-carriers chain's too
  (`launch-lines.md:124`). Yours is one path filter in a spy, nothing else.
**Never touch:** `outbound.py`, `visit_records.py`, `identity/grants.py`, `data_root.py`, `maintenance/steps.py`,
`landing_key.json`, `behaviour_keys.json`, the four row models' fields, `wallet_store.py`, `command_log.py`,
`holders.py`, `measurement_archive.py`, `campaign_store.py`; `window-c`'s, `knobs-model`'s and `rewrite-kind`'s
files (none is a store file: a need for one stops the chain); the launch carriers (`carriers-go`);
`scripts/build_ts_types.py` and `webapp/lib/api/commands.ts` (`browser-door`); `scripts/gatehouse/` (`gate-probes`).
Never the live box.

## Proof
- **Per link:** its probe, its sha proof, `gate.py --changed`; `ladder_edges`, `piece_edges` and the surface ledger,
  none raised. Run the three files whose four spies replace `Log.append`, since these appends now pass them:
  `tests/edges/test_campaign_ceiling.py:78, 126`, `test_admission_holds.py:142` (asserts the EXACT append list),
  `test_measurement_archive.py:432`. Whether any reddens is unmeasured. One that does is read first: a new path in
  its count is this chain's doing, and the fix is that spy's path filter, never the production append. Any wider
  edit of those files stops the link and is named.
- **At the tip:** the full gate, then `gate.py --against 529c5856a`: every fingerprint, the estimator, every
  optimizer's decisions and requests and `WORLD` UNMOVED; `landing_key.json` unmoved; `land-data --dry-run` on a
  copied BASE home names nothing and writes nothing.
- **Docs, same commit:** `infrastructure/CLAUDE.md` and `store/CLAUDE.md` where a line names a moved def (at BASE
  none names these four appends; `doc-claims` green says so). No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `RulerStore.fold` reads the version and the rows, then appends outside the lock (:56–61): two campaigns of one
  tenant closing together each file a delta against a version the other moved. `Log.append(check=)` refuses under
  the lock but cannot re-derive the rows (they are encoded at :745, before it). Root: the delta is computed under
  the write. Name it; build it only if it fits `fold` without a second mechanism.
- `tests/edges/factories.py:240` `booked` lays charge lines with `append_jsonl`, past `ChargeBook`'s `Log`: a test
  writing a folded log by the leaf door.
- `_ledger_row` (:765) carries `fallback=str`: a record field no JSON mode can dump is written as its `str`,
  silently. Is any record relying on it?
- `accepted_terms` re-reads and re-validates the whole trail at each ask (`account.py:222`; how often: not traced).
- `Log`'s holders spell four row adapters (`BOX_LINE.dump_json`, `model_dump_json`, `answer.wire()`, `_ledger_row`).

## Next pass (by def)
1. **The audits and the account's one log** [landing key, the box's confirmed step]: `grants.py::_append_audit`'s
   callers and its two `KINDS` rows go when `user.json`, grants and tokens become folds (move 3's rest, after the
   spine). `consent.jsonl` folds into that log there; its readers become one `LineFold` then, not before.
2. **Notices as box lines** [one step for all box kinds]: `outbound.py:76` and `NOTICES_FILE` (move 8), with the
   launch-facts link.
3. **Visits** [none]: `visit_records.py:39, 45` stay `append_jsonl` (shown only); its session decides.
4. **The ruler's delta under its write**, if link 1 left it a Symptom: `Log.append` taking rows made under the lock.

**Push:** `arc/logs-on-log`. **Report** (`out/logs-on-log-report`, ≤400 words): links +added/−deleted; probes before
→ after; each file's shas, BASE against tip, per state; link 3 built or left out and why; every key and digest
unmoved (or the failed proof); the landing key; gate; the § 0011 disagreement; Rows; Symptoms.
