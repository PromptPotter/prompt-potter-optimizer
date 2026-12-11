# served-code-rows: a served code is a type its table derives from; a status class takes only its status's codes

**VERDICT: build now, as the root, NOT the sweep.** Two links, no key, about six files plus `shared/errors.py`.
The 144 literals stay where they are: the gate's `mypy` (strict, `pyproject.toml:244–257`) checks each one once
the parameter they pass is typed. An enum would rewrite 144 sites in 55 files to say the same word longer.
**BASE:** `a9ba1b3a6` (= `origin/release/next`). Every file:line and count was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** a reshape ships ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator from the shapes the key it leaves wrote; a file it
cannot translate refuses the landing, named; NEVER a wipe (operator, 12-04). This chain ships none.
`gate.py --against` takes a revision.
**Keys:** NO behaviour key and NO landing key moves. At BASE (`assets/behaviour_keys.json`): potter
`e843554d9d68b483` (a paid re-seat runs on it: a moved potter key stops the chain), capo `a3e741dc8bb01677`,
capo-pobb `d1ee8a76e7548dac`, gepa `7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`,
`WORLD` `5`. Landing key `9ab505120376e654` (`application/maintenance/landing_key.json`). No file under
`optimizers/**` holds a `code="…"` literal (0, measured) and none is yours. The landing key hashes every
`data_root.py::KINDS` row's schema (`scripts/build_specs.py::derived_landing_key`), and `Refusal` is FILED:
on the box line (`domain/records/box.py:93`, row `data_root.py:189`, SURVIVOR) and the command log
(`command_events.py:118`, row `data_root.py:310`). So **`Refusal.code` stays `str`**: a `Literal` there puts 160
names in a filed schema and moves the key now and at every code added. A link that needs it stops, named.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- Rows `code-debt-cleanup.md:1071–1079`: an unknown code fails at its raise at runtime (`errors.py:153–156`),
  and a class says one status while the table serves another.
- Where a code is decided: `shared/errors.py::_SERVED_BY_STATUS` (:111–147), 160 codes under 11 statuses, as
  eleven whitespace-split strings. `PotterError.__init__` takes `code: str | None` (:167) and looks its status
  up (:176). The table already decides everything; only its keys are untyped, so 55 files spell them unchecked.
- Measured: 144 `code="…"` call sites in 55 `promptpotter/*.py` files, 99 distinct codes, 80 of them spelled at
  exactly one site. A code is mostly a one-site fact: a named member per code adds a second spelling per code.
- Root CLAUDE.md: readability over line count; no second mechanism; a fix at N sites means the wrong shape.

## Where the plan is wrong
- **"A `ServedCode` enum" is the sweep, not the root.** The wrongness is "checked at runtime", and the root is
  the type of ONE parameter. With per-status `Literal` groups the literal at a raise IS the checked spelling.
- **Row :1071's re-test cannot be the bar.** "No raise passes `code=` a string literal" asks for the sweep.
  The fact is: a raise naming a code no row declares fails `mypy`. Restate the row's re-test with it.
- **"~160 raise sites" is 144 call sites** (138 on an error class, 3 `Refusal(…)` in
  `main.py:222, 235, 419`, `errors.py:411`'s `super().__init__`, and `REFUSED_BY[author](…)` at `domain/pipeline_schema.py:545, :617`),
  plus 24 class attributes `code = "…"` in 10 files and 8 `phases.py::worded_refusal("…")` calls
  (`phases.py` 6, `domain/hierarchy.py` 2).
- **"19 contradictions" is 3.** A class-default-status against code-status cross-tab reads 19 in 13 files, but
  15 are bare `PotterError` (it states no status) and 1 is `RateLimitedError` (`money_admit.py:240`, 429 on 429:
  its default is a parameter). The three are the row's: `account.py:597` (`BadRequestError`, a 401 code),
  `maintenance/landing.py:519` (`ConflictError`, a 503), `views/measurement_log.py:257` (`OperatorInputError`,
  a 409). The 6 class-attribute codes under a status class all agree (measured). One computed candidate:
  `domain/campaign.py:270–275` `CampaignRefusedError(ConflictError)` passes `PassRefusal.value`, and
  `PassRefusal.READ_ONLY` is `read_only`, a 403 (`bench.py:227`; its other 12 members are 409).
- **The generated webapp contract does not move, and must not.** `ErrorEnvelope` is a `Refusal` (`main.py:108`),
  `types.generated.ts:9, :428` serve `code: string`, and the webapp branches on ONE code
  (`lib/hooks/useIngestFlow.ts:282`, `slug_collision`). The wire union is Next pass 1, with its key.
- **`tests/rules/test_refusal.py:20–24` asserts the opposite of row :1075**: every class raised with every code
  serves the row's status. Link 2 replaces it.

## Links (one commit each)
**Doors:** every refusal is served by `domain/refusal.py::Refusal.of` at all five entry points; both links land
below it, in the type of what is raised. No route, served field, status or sentence moves. Regenerate types and
specs and expect NO diff; a diff is a failed proof.

### 1. A served code is a type; the status table derives from it [no key]
- **Wrong:** `_SERVED_BY_STATUS` holds its codes inside strings; `PotterError.code`, `__init__`'s `code`,
  `PayloadInvalidError.__init__` (:366), `RateLimitedError` (:263), `FileKind.__init__` (:487) and
  `served_status` (:153) are all `str`.
- **The decision:** each status's codes are one `Literal` group (eleven groups), `ServedCode` is their union,
  and `SERVED_STATUS` is derived from the groups (`get_args`), so a code is still spelled ONCE in the table and
  nowhere else twice. `PotterError.__init__` and each subclass door take `ServedCode | None`; class attributes
  type-check against the base's annotation. The eleven strings and `.split()` go. Grep `ServedCode` first
  (0 hits at BASE).
- **First, prove it in a scratch file (not committed):** `mypy` refuses `PotterError("m", code="no_such")` and
  accepts `code="arm_taken"`; `get_args` over a PEP 695 alias's `__value__` yields the names (mypy 2.1.0,
  `uv.lock:1263`). If mypy cannot hold it, stop and report; never fall back to the enum sweep.
- **Computed codes enter by one narrowing door**, each proven at runtime as today: 7 non-`Refusal` sites pass a
  non-literal (`host_surface.py:491` an f-string of two codes; `config/prompt_blocks.py:157, :169` and
  `command_events.py:125`, `refusal.py:53` a FILED `Refusal.code`; `domain/campaign.py:275` `PassRefusal.value`;
  `optimizer_manifest.py:702` `FileKind.code`). `served_status` is that door today: it may answer the narrowed
  code, or the enum's value type may state it. One door; no `cast`, no `# type: ignore` at a raise.
  `campaign_acts.py:135` (`RESOLVER_NOT_OWED`) is a constant: it needs only its type.
- **What stays checked at runtime only, said in the row you leave:** the 3 `Refusal(code="…")` in `main.py`
  (its field is filed, so `str`) and every computed code. `worded_refusal`'s `code` (`phases.py:368`) is a
  parameter, not a field: type it, and its 8 calls are checked. Put a class-attribute typo and a `FileKind` row
  in the scratch proof; a `FileKind` row mypy cannot check is named. Then delete row :1071, or cut it to
  exactly that residue.
- **Faithful means:** `SERVED_STATUS`' 160 keys and statuses byte-equal BASE (write that comparison as the
  link's first check, from `git show a9ba1b3a6:promptpotter/shared/errors.py`); **no code is renamed, merged or
  dropped**, used or not: `Refusal._served` (`refusal.py:28–32`) validates FILED lines against today's table, so
  a dropped code refuses every box log that holds it. 29 codes have no quoted spelling outside `errors.py`;
  they are class defaults, `FileKind` rows and computed codes, none dead.
- **The traps:** `domain/bench.py:278` asserts `PassRefusal <= SERVED_STATUS.keys()`: keep it true by type or
  keep the assert. `FileUnreadableError.code` is a property over `kind` (:534–536, a `type: ignore[override]`).
  `tests/rules/test_refusal.py:26` passes an unknown code on purpose; tests are type-checked
  (`pyproject.toml:246–251`), so that one line states its ignore, with its code.
- **Holders:** `shared/errors.py:108–176, 263, 366, 487, 534`; the 7 computed sites; `campaign_acts.py:135`;
  `tests/rules/test_refusal.py`; `docs/specs/code-debt-cleanup.md:1071–1074`.
- **Probe:** `git grep -c "_SERVED_BY_STATUS" -- promptpotter` 2 → 0 · `git grep -cE "code: str" --
  promptpotter/shared/errors.py` 6 → 0 · a scratch raise of an undeclared code: `mypy` errors 0 → 1 ·
  `git grep -cE 'code="[a-z_]+"' -- 'promptpotter/*.py'` 144 in 55 → 144 in 55 (unmoved: that is the point).

### 2. A status class takes only its status's codes [no key; three class moves, named]
- **Wrong:** `BadRequestError`, `UnauthorizedError`, `NotFoundError`, `ConflictError` and `PayloadInvalidError`
  each default to one status's code (:197–222, :356–359) and accept any code, so the class a caller catches
  and the status served can differ: the three sites above.
- **The decision:** each of the five takes its own status group as its `code` type, so the contradiction is a
  `mypy` error at the raise. Bare `PotterError` takes any `ServedCode`: it states none. Pick the spelling that
  adds fewest lines (a type parameter on `PotterError`, or the five doors); prove it in the scratch file first.
- **Computed codes on a status class (5 sites, all `ConflictError`):** `host_surface.py:491` (two 409 codes: a
  two-arm match states each as a literal), `campaign_acts.py:175` (a 409 constant), `prompt_blocks.py:157,
  :169` (a `PackRefusalKind` code read back off a `Refusal`: raise from the kind, whose four values are 409),
  `campaign.py:275` (`PassRefusal`, 12 of 13 at 409). Link 1's door answers the union, so it does not fit a
  group: each site states its group by its own enum's value type, never a cast or an ignore.
- **Cut rule:** if the scratch proof fails, or a computed site cannot state its group without a cast, link 2
  closes the row by its own stated re-test instead: one rule fact in `tests/rules/test_refusal.py` that walks
  every raise (literal, class attribute and the enum-valued sites) and fails where the class's status differs
  from the code's row, plus the three moves. Say which form shipped.
- **`PassRefusal.READ_ONLY` first:** prove whether `CampaignRefusedError` is ever raised with it. If it is,
  that is a fourth move, named; if never, say so and leave the enum.
- **The three moves, each proven before it is made:**
  - `account.py:597` → `UnauthorizedError`. `accounts.py:279` catches `UnauthorizedError`: prove `mint_token`'s
    raise never passes under that `except`. `tests/edges/test_bearer_tokens.py:286, :297` and
    `test_mcp_door.py:79` already read 401.
  - `landing.py:514–521` → bare `PotterError`, as `presentation/api/deps.py:30` raises the same code. `_refusal`
    is raised at :545, :837; `tests/edges/test_landing.py` names `ConflictError` on 5 lines: read each.
  - `measurement_log.py:257` → `ConflictError`. It loses `OperatorInputError.author`
    (`phases.py::REFUSAL_STOPS`): `_drawn_rows` (:253, called :380) is a read, so prove no run stop reads it.
- **Catchers a class move can reach (all of them, measured):** `datasets/startability.py:107`,
  `evidence/read.py:457`, `inner/spawn.py:238`, `pipeline_resolve.py:637`, `identity/accounts.py:279`,
  `presentation/cli/commands/launch.py:232`, `presentation/cli/main.py:215`. `evidence/read.py` is read only.
- **Then the fact:** `test_refusal.py:20–24` becomes the row's re-test: each status class refuses, by type and
  at its raise, a code of another status; the table still serves every code its row's status.
- **Holders:** `shared/errors.py:197–222, 356–371`; the three sites; `tests/rules/test_refusal.py`;
  `tests/edges/test_landing.py`; ledger rows :1075–1079.
- **Probe:** literal raises whose class's status differs from its code's row: 3 in 3 files → 0 (an AST walk of
  `Call` keywords `code=<str>` against each callee's default code's status); class attributes 0 of 6 → 0;
  the 5 computed sites: 1 candidate (`READ_ONLY`) → proven or moved · a scratch
  `ConflictError("m", code="landing")`: `mypy` errors 0 → 1.

## Owns
The defs and holders above; ledger rows **A served code is a string at ~160 raise sites** and **A raising class
contradicts its code's status**, each deleted by the link that closes it.
**Shared files** (edit only your defs): `shared/errors.py` (613 lines): yours :108–176 and the signatures
named; never `ErrorCategory`, the cell errors, `_located` on. `docs/specs/code-debt-cleanup.md`: your two rows.
**Never touch:** `application/optimizers/**`, the toolkit, `variation/`; `domain/refusal.py::Refusal`'s fields
and `domain/records/**` (filed); `maintenance/steps.py`, `landing_key.json`, `behaviour_keys.json`, every
generated file; `evidence/head_to_head.py`, `hierarchy_listing.py`, `webapp/**`
(paused `arc/v2-own-address` and webapp-v2; `components/ui/states.tsx` above all); `commands/launching.py`
and `initialization/mint.py` (their 12 literal sites need no edit; `LaunchRequest`, `Launched`, `ForkStart`
and the notices wait on the operator); `scripts/complexity_ledger.py` BASELINE.

## Proof
- **Per link:** its probe and `gate.py --changed`; the surface ledger, no row raised (`package_lines` baseline
  103929; link 1 trades eleven strings for eleven groups, so report +added/−deleted, never edit a raise in).
- **At the tip:** the full gate, then `gate.py --against a9ba1b3a6`: every key, fingerprint, the estimator,
  `WORLD` and each leg's decisions, requests and derived digests UNMOVED. Potter's line in
  `behaviour_keys.json` byte-equal.
- **No step, no generated diff:** `landing_key.json`, `data-root.generated.json`, `openapi.generated.json` and
  `webapp/lib/api/types.generated.ts` unmoved after `build_specs.py` and `build_ts_types.py`. `land-data
  --dry-run` on a copied BASE home names nothing.
- **Docs, same commit:** `errors.py`'s table comment (:108–110); the two ledger rows. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `Refusal._served` reads a FILED code against today's table: retiring a code strands every home whose box
  log or command log holds it, with no step asked for (tonight's class: the log keeps lines older shapes wrote).
- `main.py:225` names a code from `HTTPStatus(...).name`: a status with no row (406, 415) raises inside the
  error handler. PLAUSIBLE, read not run.
- 7 bare `PotterError` raises serve a 409 (`quota.py:119, :130`, `admission.py:248`, `money_admit.py:467, :485,
  :603`, `command_log.py:378`) that `except ConflictError` (`launch.py:232`, `startability.py:107`) never sees.
- `KeptRefusal` files `http_status` beside a code whose row already states it (`command_events.py:114–127`).
- `SlugTakenError` and `RateLimitedError` set their code through `__init__`, their siblings as a class attribute.

## Next pass (by def)
1. **The wire's code is the union** [landing key: `Refusal` is filed; ONE step in `STEPS`, and its proof is
   `land-data --dry-run` on a copy of a REAL long-lived home, never only a leg's]: `openapi.generated.json` and
   `types.generated.ts` move; `useIngestFlow.ts:282` and `lib/__tests__/failure-kind.test.ts` read it. Only
   after the first Symptom is settled: a filed code must outlive its row.
2. **A 409 raised bare** [none]: the third Symptom. 3. **`KeptRefusal.http_status`** [landing key]: read off the row.

**Push:** `arc/served-code-rows`. **Report** (`out/served-code-rows-report`, ≤400 words): links +added/−deleted;
probes before → after; the scratch-file verdicts (mypy on a `Literal` group, on a class's group); the 160-key
table equality; the three class moves and what each catcher proof read; every key and digest unmoved; the
generated files unmoved; gate and `--against`; Rows; Symptoms.
