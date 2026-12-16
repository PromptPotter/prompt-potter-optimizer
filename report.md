# r16e: STOPPED in link B (decision 8's mark is a stored ledger field); link A built and green

[base `e9f4d82d1`, REL `824943d03`, one line; main last commit Sat Dec 12 01:54 2026 +0100; designed red alone (1 failed, 44 passed): TAKEN] [A probes: `_INNER_REPORT_KEYS` 2 → 0; key `034ec823d1dd4519` → `c9db3e7966ec41bb`, the diff is the `key` line and the `reports` part: TAKEN] [A proof 1: `tokens` deleted: before A `unchanged …landing_key.json`, after A `wrote` (`e8a00b3745459ac0`): TAKEN] [A proof 2: base warm outer rows read, 0 refused: l4-pin 21, l4-replayed 5, l4-authored 13, l4-forked-resumed 37: TAKEN] [B first step: print 1 `SpendBucket.unpriced_tokens`, a send that counts tokens only; 365 inner sends, 0 unread; print 2 equal on 5 rows ($0.00072 each); print 3 no rate-priced node, NOT RUN: TAKEN] [B: STOPPED: decision 8 needs a reshape the brief did not plan] [B proofs 1–4, leftover probe, carve-out: NOT RUN] [tip: 93 legs UNMOVED, derived UNMOVED; journeys the designed red alone: TAKEN] [`--digests` six equal; P `c9fc8a09971cea9f` unmoved: TAKEN]

**The stop.** `SpendBucket` is stored as well as served: `RunStopped` banks `StopSpend.spent`, a whole `SpendRollup` with its buckets. A throwaway that puts a part mark in place of `unpriced_tokens` moves six `kinds` digests: charges, cycle export, cycle ledger, draft export, draft ledger, workspace ledger. The brief's Keys line allows the `reports` digest alone. So decision 8 means a ledger reshape and a translator for every banked stop, and the brief does not rule that translator. Without decision 8, an unknown row's replay reads exact, which spawns a row, so link B is not committed. Rows to file, below.

**Link A** `1b773950f` feat(landing): the key hashes the report a connector's rows are held to.
- `promptpotter/` +58 / −22. Test code +0 / −0. `test_lines` 17618 → 17618, `test_facts` 234 → 234.
- `BASELINE` `package_lines` 108143 → 108176, for the model, the declaration and the step. Link B would have deleted the spend keys and the carve-out.
- LEAN: no fact added or deleted.
- Re-tests: `_INNER_REPORT_KEYS` 2 → 0. `gate.py --changed` green.
- Decided in-run: see the appendix.

**Gate (once, at the tip = link A).** Command: `python scripts/gate.py --py --web --against e9f4d82d1`.
- 32 checks, 1 failed: `journeys`, the designed red only.
- `equals-main`: all 93 legs `UNMOVED; derived UNMOVED`.
- `build_ts_types.py` rewrote nothing. No wipes.
- Decisions, requests and digests are unmoved for every optimizer.

## Appendices

### CHANGELOG lines
Link A alone moves nothing a user sees: "The landing key now hashes the report an L4 outer cell is held to, so a later reshape of that report lands as a step; no stored file changes." The three lines of § Lander's checks 3 belong to link B, NOT BUILT.

### The reworded line for `docs/concepts/l4.md`
None: link B (which drops the report's `cost`) was not built.

### For r16c
Nothing landed for it: no `StepUsage` def, no unknown-row mark, `emit_replayed_step_tokens` unedited (it still reads `_billed_steps`). r16c's WAITS-ON this chain stays unmet.

### Proof scripts (verbatim, in the session scratchpad `s/`; run from the repo root with `.venv/bin/python`)
- `throwaway_tokens.py` (A proof 1; run before and after link A, then reverted): deletes `InnerCellFacts.tokens`, its `_FACT_OF_KEY` row, its `inner_cell_facts` line and its `INNER_REPORTED_KEYS` name; then `python scripts/build_specs.py | grep landing_key`.
- `probe_a2.py <leg dirs…>` (A proof 2): every `measurements/**/cells/*.jsonl` line through `measurement_archive.py::answer_of`, counting rows whose report holds `inner`; run over `.gate_cache/legs/full/potter/aba99973b1b79930a29ff3b6/potter/{l4-pin,l4-replayed,l4-authored,l4-forked-resumed}` (the base entry, copied out of the store before any edit) and `tests/edges/step_homes` (0 warm lines).
- `probe_a_strict.py <leg dir>`: one stored outer line mutated four ways (undeclared key; `inner` less `nodes_called`; `floored: 1` beside a lift; `rounds` absent), each refused; the line unmutated reads.
- `first_step.py <l4-replayed dir>` (B first step, prints 1–2): inner `sent` lines whose hold holds no bill or one read `unread`; per fresh outer row, the inner run's `reported` + `rate_priced` bills by node, the book's bills under `/campaigns/<id>/`, and the row's old `cost`.
- `print3.py <l4-replayed dir>` (print 3): the pairs the inner bills name; `_reported_usage` needs an entered home for the rate table, NOT RUN.
- `throwaway_mark.py` (the stop, reverted): `SpendBucket.unpriced_tokens` → `unpriced_parts`, then `build_specs.py` and `git diff -- promptpotter/infrastructure/landing_key.json | grep '^[+-] '`.
- Kept homes: the base entry `/tmp/kept/base_entry` and an l4-replayed home built at link A's commit (`/tmp/kept/A_replayed`, § Proof scripts 3, 18 s) — session-local, gone with the container.

### Rows closed
- **The stop's root** (r16b link 4: the archive's one reader holds a recursion row to a report shape that no landing key hashes): closed by link A; never filed.

### Rows to file (root R16β)
- **"An outer step's `cost_usd` leaves out an inner send that closed unread"** (decision 1's first print): an inner send whose hold closes with no bill, or a bill read `unread`, reaches `result.spend` only as `SpendBucket.unpriced_tokens` (billed side) / `incurred_unpriced_tokens`, and only where it counts a token; a zero-token one leaves no mark, so a step built off the bucket cannot say it. Measured on `potter/l4-replayed` at base: 365 inner `sent` lines, 0 closed unread. r16c's D6 neighbour.
- **"The unpriced mark a floor's `≥` reads lives on a stored ledger shape"** (this chain's stop; decision 8's precondition): `StopSpend.spent` banks `SpendRollup` with its `by_kind` `SpendBucket`s on `RunStopped`, and charges / workspace ledgers hold the same buckets; so a mark for a part at no price and no token (decision 8) reshapes six `kinds` (charges, cycle export, cycle ledger, draft export, draft ledger, workspace ledger) and needs a translator for every banked stop's `unpriced_tokens` / `incurred_unpriced_tokens` and for `UserSpend` / `records/money.py::BankedSpend.unpriced_tokens`. Re-plan link B with that step, or move the mark off the stored shape.

### Symptoms
- `promptpotter/domain/records/run_phase.py:61`: a stop banks a whole `SpendRollup` (a served fold's totals) on the ledger; suspected root: a fold's value filed as a record, so a reshape of a served read is a ledger landing.
- `promptpotter/domain/spend_rollup.py:96-112`: a part at no price and no token marks nothing (Symptom 11, confirmed by reading).
- `promptpotter/domain/l4/proxies.py::inner_facts_of` / `outer_proxies_of`: read the report by `report.get` beside `InnerCellReport`, which now proves the same keys; they could read the model's parse (link B's file).

### Decided in-run (link A)
- **Name.** The declaration is `Connector.cell_report_model` (`type[BaseModel] | None`), next to `cell_terms`. A grep found no collision. `inner/spawn.py::CONNECTOR` sets it.
- **The model.** `proxies.py::InnerCellReport` is built with `create_model` from the fields of `OuterSampleProxies` and `InnerCellFacts`:
  - A key the report drops reads `None` wherever `None` is admitted. This is the base reader's `report.get`, so the model is exactly as strict as the base reader.
  - `inner` is a model of its own, holding the facts no key carries.
  - `bench_rows` and `inner_campaign` stay open, as at base.
  - An after-validator keeps the proxies' cross-check.
  - The roster assert is replaced by one over the model's keys.
- **The reader.** `read_inner_report` validates against the model alone. A refusal is now a `ValidationError` where base raised a `KeyError`. Proof 2 shows the model refuses each of the four shapes the base reader refused.
- **The `reports` part.** It lists each connector of `built-in` origin that declares a model.
- **The step.** `translate=None`, because no stored byte reads differently.
- **Unchanged.** `measurement_archive.py`, `data_root.py` and `domain/connector.py` needed no edit.
