# x17-small: wave 3 of the remaining roadmap (free builds)

BASE: `origin/release/next` at its tip when you start (`434ef72d6` or later). It carries waves 1 and 2 (READS, RECS,
OPT, REFUSE, TERM, WORLD, GATE, KEY, KERN, PAGEUI, CANDUI, ADMIT, FEED, DECIDED, NODEUI), LEDGER and SCHEMA. Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § SMALL below and `common.md`; where they differ, this brief wins. § SMALL was re-read at `b2e042f76`: a count
or def marked (m) was measured there; anything else is [U] until your first link re-reads it. A **Decided:** line is
a decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; and every money check (`preflight.py::check_cap_funds_round`,
  `refuse_arm_below_round`). If your fact needs an edit there, build the rest, and report the edit with its grep
  and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there. If one must change, report it with the line instead.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns. Never
  leave a holder as "the open half" of a row; the owner is never fenced out.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE)
  - `promptpotter/assets/behaviour_keys.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own. A leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs
  it; name it in the report.
- **Five other chains build beside you** (SMALL and BENCHROWS of this wave, minus you; CONN, L4MENU, ENVDOOR and ACCT
  of the wave before, off `b2e042f76`). They share only these files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `application/bench/node_context.py` | L4MENU `BenchTarget` · SMALL the two `admission_failures` call sites (l.~592, l.~645) |
| `optimizers/potter/dispatch/bundle.py` | L4MENU `l1_target_schema` · SMALL `Item` |
| `optimizers/potter/l1.py` | L4MENU the `l1_target_schema` call (l.~356) · SMALL the validator list in `parse_population` (l.~294-326) |
| `scripts/offline_run.py` | L4MENU `BehaviourTrace.inner_half`, `behaviour_keys`, `digests` · ENVDOOR the pacing setup · SMALL `outside_the_fence` only if its split breaks |
| `domain/cycle_state.py` | BENCHROWS one new projection def, nothing else |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_spend.py` | BENCHROWS its named call sites + its heading · others append |
| `tests/test_security.py` | ENVDOOR its named call sites · ACCT and SMALL their headings |
| `tests/test_{connectors,scoring,world_edges}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § SMALL outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- `scripts/gate.py --changed` and your test file are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x17-small` and the report as `out/x17-small-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § SMALL. Untrusted text is typed, an echoed tag is refused, a skill body is bounded
- **Fact**: three owed items that share no def: dataset-derived text reaching an optimizer prompt, a skill candidate's
  body reaching a harness, and two roadmap mechanisms (probe round, no-skill arm) whose shape the roadmap leaves open.
  Re-read at `b2e042f76` (m). No landing since `8089a8b29` touched a def this section names (23 commits; the four
  commits touching `bundle.py`, `fence.py`, `children.py`, `validators.py`, `schemas.py` are `adcb1fa39`, `f8d0571a2`,
  `3a446fac3` and none edits a def below: m, `git log --oneline 8089a8b29..b2e042f76 -- <those files>`). Dep OPT: landed.
- **Owner**: three, one per link group. Untrusted text: `application/optimizers/fence.py` (its sole def
  `fence_untrusted`, 4 call sites: `compose.py`, `gepa/members.py`, `levi/members.py`, the def; m) and
  `potter/dispatch/bundle.py::Item` (`trusted: bool = True`, l.239). Skill body: `application/bench/children.py::admission_failures`
  (the one admission every optimizer's child passes, l.237; called from `node_context.py` l.592 and l.645, m).
  Probe: `potter/dispatch/schemas.py::L2ContextOutput` (l.375) and `potter/members.py::L2Context` (l.355).
- **Holders** (m): `Item(` constructions in `potter/` = 55 (`panels.py` 32, `layer_state.py` 13, `catalogues.py` 7,
  `l1_failures.py` 2, `facade.py` 1); readers of `.trusted` = 3 (`compose.py` l.36, l.56; `facade.py` l.105);
  `trusted=False` writers = 8 (`panels.py` 5, `catalogues.py` 1, `l1_failures.py` 1, plus `facade.py` passing it on).
  `OVER_CEILING` writers = 2 (`children.py::length_failures` l.232, `validators.py::l1_prose_within_ceiling` l.201).
- **Split, and why**: the roadmap's "prompt-injection Phase 2" names three pieces (renderer types, echo validators, a
  repeat-detection breaker) with three different owners and three different decisions; the harness item names two
  (a body rule, a no-skill arm) with different owners. **Decided: this chain builds links 1, 2 and 4.** Links 3, 5
  and 6 are not this chain's: each is written below as the decision that moves it, and the chain builds none of them.

- **Link 1, untrusted text is a type, and a fence cannot be closed from inside** (Phase 2, renderer types). STILL
  PRESENT (m). `Item.trusted` is a `bool` defaulting to `True`: a renderer that forgets the flag ships dataset text bare,
  and the 55 construction sites are policy, not structure. `fence_untrusted` (fence.py l.11) wraps any string and
  escapes nothing, so a row holding `</UNTRUSTED_DATASET_CONTENT>` ends its own fence (m: `FENCE_CLOSE` appears in no
  sanitising path; 0 hits outside `fence.py`, `compose.py`, `scripts/offline_run.py`). **Decided:** `UntrustedText` and
  `TrustedText` are two `str` SUBCLASSES in `fence.py` (not `typing.NewType`: a NewType is erased at runtime, so
  nothing could derive `trusted` from it and its constructor could not neutralise); `Item.text` takes one of the two
  and `Item.trusted` is deleted (derived by `isinstance`, no default); `fence_untrusted` takes only `UntrustedText`, so
  `gepa/members.py` l.93 and `levi/members.py` l.129 pass the type too (one mechanism, no second spelling);
  `UntrustedText.__new__` neutralises a literal `FENCE_CLOSE` and `FENCE_OPEN_PREFIX` inside the text (a zero-width
  break). `FENCE_OVERHEAD` stays the wrapper's own length; any length or ceiling reads the neutralised text, the
  text actually sent. The 8 `trusted=False` sites become `UntrustedText(...)`, the other 47 sites are
  `TrustedText(...)` by decision, each read once (the sites that wrap a dataset-derived string in a trusted type are the
  finds to report). Red at base: (1) a test in `tests/test_security.py` (own heading; add-only, shared): a row holding
  `FENCE_CLOSE` fenced by `fence_untrusted` yields `text.count(FENCE_CLOSE) == 1` (today 2); (2) `git grep -c
  "trusted: bool" -- promptpotter/application/optimizers/potter/dispatch/bundle.py` = 1 (→ 0); (3) mypy as the lint:
  the gate's type check rejects an `Item("...")` built from a bare `str` (red = the 55 sites today build it). The offline
  leg `scripts/offline_run.py::outside_the_fence` (l.859) must stay green: its split on `FENCE_OPEN_PREFIX` reads the
  neutralised text, so the leg is touched only if the break defeats its split (name it). Offline fact: $0, pure string
  functions and the `outside_the_fence` leg. Est. `+55 / -20` (types 25, call-site spellings ~47 lines changed in place,
  the bool and its two readers deleted). Wipes: none (no persisted shape: an `Item` is rendered, never stored; m, 0 hits
  of `Item` in `domain/`). Equals-main: expected UNMOVED (the neutraliser changes a request only where a row holds
  the close tag; the synthetic bank holds none), say so per leg.

- **Link 2, an output that echoes a role tag or the fence is refused** (Phase 2, output validators). Decided whole. The roadmap and the audit that filed it ask for shape constraints on L1 generate and L1
  critique replies ("no raw paths, no `<system>` tags, no leaked env-var names"). L2 and L3 already have validators;
  L1 has `l1_prompt_fields_open`, `l1_evidence_grounding`, `l1_prose_within_ceiling` (`validators.py`, wired in
  `l1.py::parse_population` l.294-326) and none of the three reads for injection. **Decided (the floor, no false
  positive possible):** a new `l1_text_free_of_markup(...)` beside them refuses an L1 generate edit or critique field
  holding the fence tags or a chat-role tag (`<system>`, `<assistant>`, `<user>`, `</...>`), reason
  `ValidationReason.FORBIDDEN_AXIS`-style reuse is wrong (it names an axis, not a text): add ONE reason
  `INJECTED_MARKUP` (`domain/failures.py` l.23; the enum rides the generated TS types and `resolved_schemas.json`, both
  landing-owned: report the regeneration). It is FATAL (a refused candidate, as `OVER_CEILING` is). The name
  avoids `echo` (taken: `validators.py::detect_invariants` has a local `echo` for a re-proposed lost idea). Red at
  base: a test in `tests/test_scoring.py` (own heading; DECIDED-style shared file, add-only) feeds `parse_population` a
  proposal whose prompt edit holds `<system>` and asserts `validation_failures` carries `injected_markup` (today: none).
  **Decided: raw paths and env-var names are never an echo rule.** A terminal or harness dataset's honest skill body
  names paths (`/app`, `/tmp`) and `$HOME`-style names, so a path rule refuses honest candidates, and "an env var
  name that leaked" would read the host's env keys (an unobserved input in a rule). The tags are the whole rule; say
  so in the audit's line in `external-constraints.md`. Offline fact: $0 (pure function plus the proposal path).
  Est. `+40 / -0`.
  Wipes: none; a new reason word reads from a run's stored `validation_failures`, an old run holds none of it.

- **Link 3, a repeated suspect string trips a breaker: NOT BUILT. Decided:** a breaker over a refusal no run has
  ever measured is an algorithm before its instrument; link 2 is the instrument. The roadmap row stays, re-worded by
  the landing to wait on the first measured `injected_markup` refusal. Context kept for that row: the audit says
  "if the same suspect string appears in two consecutive outputs, treat as evidence of injection propagation and trip a
  circuit breaker". The code has no tripped-state concept for an optimizer's outputs (`REPEAT_VARIANT` is a repeat of a
  LOST IDEA, a different fact; `detect_invariants` l.263). Not decidable by reading: what "trip" does. Question: "When
  an `injected_markup` refusal (link 2) recurs in two consecutive rounds, does the run (a) pause with a named halt for
  the operator, (b) drop the offending panel from the next prompt and go on, or (c) only file a caution on the round?"
  (a) is a new halt channel (a state the system can enter and must report); (b) is a new L1 panel switch; (c) is a
  trace row. Builds nothing in this chain.

- **Link 4, a skill body over the spec's limit is refused at admission** (harness rule). STILL PRESENT (m). The limit
  (`docs/research/external-constraints.md` l.28-33: "file under 500 lines") is today a prompt directive only
  (`layer_state.py` l.246 `_SKILL_TIERS_TEXT`, "under 500 lines"; the doc says "a prompt directive, not a validator").
  The roadmap says "an L1 rule"; **Decided:** not an L1 rule. A limit on the artifact holds for every optimizer that
  writes a body (capo, gepa, levi write the same locus), so its owner is the bench's admission: a new
  `children.py::skill_body_failures(child, schema, delivery)` beside `length_failures`, called in the two places
  `admission_failures` is (`node_context.py` l.592 and the replay at l.645), where `NodeContext.prompt_delivery`
  (l.463) is the delivery. It fires only where `visibility_of(delivery) == "on_demand"` (the `SKILL.md` channel; the same
  predicate as `_r_skill_tiers` l.260), counts the child's WHOLE rendered prompt (not the delta: `length_failures` is the
  delta, a body can cross the limit by growing 1 line from 499), and reuses `ValidationReason.OVER_CEILING` (no new
  enum, no generated file moves) with `axis = <node>.prompt`, `value = "N lines"`, `allowed = [limit]`. **The limit
  is the FILE's 500 lines, the body's share is 500 minus the frontmatter `harbor.py::_write_skill` writes (5 lines:
  `---`, `name`, `description`, `---`, blank; m, l.617-618)**: a body of exactly the limit must produce a 500-line
  file. Decided: the constant lives in `children.py` with a comment naming `_write_skill`; the fact below ties them.
  The "~5000 tokens" half of the spec is not enforced (no tokenizer for the target model is observed; a guessed one
  would be a bound dressed as a measurement); say so in the doc line it edits. `harbor.py` is on the head's read-only
  list: this link edits it NOT; if the frontmatter line count should be exported from it, report the edit
  (`SKILL_FRONTMATTER_LINES = 5`, one new constant at `_write_skill`). Red at base: a test in `tests/test_connectors.py`
  (shared-file rule: own heading) builds a body of the limit through the real `harbor._write_skill` into `tmp_path`,
  asserts the file has exactly 500 lines, and asserts `skill_body_failures` is empty at that body and carries
  `over_ceiling` at one line more, and empty for a body of any length under `delivery="request"` (today: the def
  does not exist, a 900-line body is admitted: `admission_failures` returns `[]`). Also edit `external-constraints.md`
  l.32-33 ("a prompt directive, not a validator") in the same link; `_SKILL_TIERS_TEXT` stays (it tells L1, the rule
  refuses). Offline fact: $0 (`tmp_path` and a pure function; harbor imports cleanly in the suite, m:
  `tests/test_connectors.py` l.27 imports it). Est. `+35 / -2`. Wipes: none. Equals-main: UNMOVED on every campaign
  not on the skill channel (no dataset in `promptpotter/assets/datasets` sets `skill_delivery`, m: 0 hits).

- **Link 5, the no-skill arm: NOT THIS CHAIN. Decided (c):** measuring a skill against no skill is a comparison, and
  every run optimizes or compares (`docs/decisions.md` § 0009), so the arm is a compare-purpose head-to-head arm and
  rides the chain that seats compare arms (`RunDeclaration.purpose`); (b) is refused (a standing control arm adds
  cells every round, an unasked budget increase); (a) stays open to any dataset author with no code. The landing
  re-words the roadmap line to point there. Context: the code already measures a
  no-skill episode where the prompt is empty (`harbor.py` l.1327-1330, "No prompt, no artifact"; `_skill_opened`
  answers `None`), so the connector needs nothing. The open part is the seat. Three shapes, each a different cost and
  a different owner, and the roadmap names none: (a) the campaign's origin body is empty, so C0 IS the no-skill arm and
  every round's lift reads off it (no code beyond admitting an empty body; the dataset author's act; nothing is
  paid twice); (b) every skill campaign auto-seats one empty-body control arm per round (+1 arm of cells every round:
  priced in every axis it moves, and the one-budget rule makes that an increase the operator asks for); (c) a
  compare-purpose head-to-head arm against the campaign's winner (needs the COMPARE seat, another chain's). Question:
  "Is the no-skill arm (a) an empty origin, (b) a standing control arm in the round, or (c) a head-to-head arm after the
  campaign?" Answered above: (c). Builds nothing in this chain.

- **Link 6, a probe round: NOT THIS CHAIN. Decided:** a probe round chooses which rows a round measures, and the
  chain that builds the measuring loop's row choice (one hook choosing rows at each block close) owns that choice; the
  three questions below go into its brief, answered there with the offline replay. Context: STILL PRESENT (m): `L2ContextOutput` "carries neither `task_context` ... nor
  `action`" (schemas.py l.376) and roadmap l.305-309 owes it. Two of the three ingredients exist: L2 steers
  `n_variants` through `l1_overrides` (`L2Context.steers` l.364-366, `l2_steer`); the target is named by `axis_targeted`.
  The third, "samples chosen by relevance to the hypothesis", has no mechanism (m: 0 hits for a relevance pick in
  the sampler; `round_cells_asked` and the panel samplers pick by difficulty and stratum). And one is contradicted:
  a landed steer "rides every later fire" (members.py `land`, l.~425 comment on `l2_steer`), so "n_variants widened for
  THAT round" is not what `l1_overrides` does, it persists. Not decidable by reading, three questions:
  (1) "Is a probe round a reply field L2 chooses (an `action: probe` with the narrow question), or a verdict the loop
  imposes when an axis peaks (no L2 field, L2 only reads that this round is one)?" (2) "Does a probe round's widening
  (`n_variants`) and its relevance-chosen samples end with the round (a per-round overlay the loop clears), or stay
  until L2 clears them?" (3) "Which samples are relevant: the rows of the failure cluster L2 cited (`axis_targeted`'s
  cluster), or rows an eliminated arm lost on?" The answer to (3) moves what a round measures, so it needs the offline
  replay of the loop's decisions (`offline-run.md`); the answer to (1) decides whether `L2ContextOutput`
  grows a field (it rides `resolved_schemas.json` and the generated TS types: landing-owned). Builds nothing here.

- **Done when** (links 1, 2 and 4): the reds above are red at BASE and green at the tip; `git grep -c "trusted: bool"
  -- promptpotter` = 0; `git grep -c "def skill_body_failures" -- promptpotter/application/bench/children.py` = 1;
  `git grep -c "INJECTED_MARKUP" -- promptpotter/domain/failures.py` = 1; `scripts/gate.py --changed` plus
  `tests/test_security.py`, `tests/test_connectors.py` and `tests/test_scoring.py` green; equals-main per leg UNMOVED.
- **Owns** (m, links 1, 2 and 4):
  `application/optimizers/fence.py`; `potter/dispatch/bundle.py` (`Item`); `potter/dispatch/compose.py`;
  `potter/dispatch/facade.py` (l.105); `potter/dispatch/injections/{panels,layer_state,catalogues,l1_failures}.py`
  (the 55 sites; panels.py is the large one); `optimizers/{gepa,levi}/members.py` (the `fence_untrusted` call lines
  only); `application/bench/children.py` (`skill_body_failures`, `admission_failures`); `application/bench/node_context.py`
  (the two call sites l.592, l.645); `docs/research/external-constraints.md` (l.32-33); for link 2 only:
  `potter/validators.py`, `potter/l1.py::parse_population`, `domain/failures.py`.
  Tests: `tests/test_security.py` and `tests/test_connectors.py` and `tests/test_scoring.py`, each an own heading,
  add-only (the shared-test-file rule; `test_security.py` is on the head's list: no existing test or helper edited).
  Not edited, reported: `connectors/harbor.py` (read-only list; optional `SKILL_FRONTMATTER_LINES`);
  `scripts/offline_run.py::outside_the_fence` (edit only if the neutralised close tag breaks its split; name it).
- **Report, not edit** (landing-owned): `docs/specs/roadmap.md` l.305-309 (probe rounds), l.407-408 (Phase 2), l.449-451
  (skill body, no-skill arm) go stale or shorter as links land; `docs/specs/code-debt-cleanup.md` holds no row naming
  any of these (m: 0 hits); `resolved_schemas.json` and `webapp/lib/api/types.generated.ts` move only if link 2 adds
  `INJECTED_MARKUP` or link 6 adds a field.
- **Deletes** `+130 / -22` [est, links 1, 2-floor and 4]: the `trusted` bool and its three readers, nothing else.
  **Wipes**: none. **Re-key**: none (no pipeline or optimizer manifest value changes; a request's text changes only
  where a row held a fence tag, so no digest moves in the legs).
