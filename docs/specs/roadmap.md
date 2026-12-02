# Roadmap

Forward work in execution order, each item with the check that closes it. Why a boundary sits where
it does is [`../decisions.md`](../decisions.md)'s; debt is [`code-debt-cleanup.md`](code-debt-cleanup.md)'s.
Any new endpoint is multi-tenant by default.

## Sequence

### The backbone overhaul

The operator approved a clean end state for the backbone on 2026-11-28, drawn top-down from the contract
and bottom-up from the code and then merged. The debt rows measure it; they don't steer it. The root
is that each concept is stated once at its core and then again around it: a second carrier, a second
fold, a second driver, a second spelling on disk. Nothing made the second spelling expensive, because
`application/` had no import order and a member's behaviour key hashed module paths.

The moves, each one root with its whole file set across areas:
1. **N0** the import ladder becomes a gate count.
2. **N1** what has no reader is deleted.
3. **N2+N3** a member's key names the imports it binds, and a member imports only the contract,
   `domain` and the grading modules. This lands as one re-key.
4. **N12** each command is one row.
5. **N4** a run has one context, at two spans: launch and cycle.
6. Three chains, with their landing order fixed where they share a file:
   - runner and scoring: **N5** the run's end as one value, then **N8** one pass driver;
   - store: **N6** one store root and append door, then **N7** one pure fold of a cycle;
   - config and launch: **N9** one resolved run, then **N10** launch, INIT and the hold tree, then
     **N11** L4 as a door.
7. **N14** each domain file names one concept.
8. **W**, the one run-data wipe and the last re-key:
   - one `Round`, which closes at its election, with ADAPT opening the next round;
   - one pass family;
   - ceilings and shares as `Hold` lines;
   - three status axes.

   Before it, a landing that drops accounts' run data releases their charges and posts the notice.
9. **N13 retune**, the capability the backbone is shaped for:
   - a new model's release re-tunes each connected pipeline and skill under one group hold, origins
     first;
   - the result is a dated ledger of per-target deltas and per-step changes;
   - Adopt all or Adopt selected writes back through a connector's declared `publish`, and "selected"
     is measured as its own arm first;
   - export is the fallback;
   - a ledger row is read as one question, *accept this change?* (operator, 2026-11-29):
     - **the verdict:** plain words first;
     - **the decision view:** before and after with the interval, the held-out cases it fixed and
       broke, and the one-line change;
     - **on demand:** the diff, the cases, and every version the search tried;
     - **beside it, the service's own usage facts:** runs per period, read through the connector. They
       are no optimization input; they turn per-call deltas into the month at that volume, so the
       reviewer can judge whether an update is worth adopting;
   - the engine ships only `retune`, and a host-edited model catalogue supplies new models' capabilities
     and prices.

The subsystems outside the backbone (served reads, surfaces, identity, connectors, dataset editors,
optimizer internals, tests and the offline world) are designed next, each bound by it.

**v0.9.0, "the architecture overhaul"** (operator, 2026-11-28) is cut on whatever has landed when the
operator says: wave 11, plus whichever of N0, N1, N2+N3 and N12 have landed by then.

### The cleanup chains (wave 4)

The process is [`../developer/refactor-arcs.md`](../developer/refactor-arcs.md)'s. A landing's chains
start off the landing below it, main moves on the operator's word, and the end is the ledger at its
header, then the operator asked about a release.

1. **batch/21** — the docs trim and the ledger: w0, t-dev, t-docs, t-claude, t-skills.
2. **batch/22** — tracing goes; every record kind is read by a roster fold; the landing at every
   process entry: stream, stream-b, land, reads, weba, visits.
3. **batch/23** — one launch answer at every door and `RunStart` owning the slot; one change feed, no
   read on a clock; the climb on the selection, vs parent too, as the lead line: startb, feed, narr-c.
4. **batch/24** — one stop door that voids the inbox; each connector declares its payer, bound and
   pricing, and a resume runs on the campaign's; one resolver rule, `--set` on the patch's own paths,
   no read opens an account; the stage view as its own route, following the running campaign: stopb,
   conn-2, doors, tv. tv's exhibit (link 3) rides tv-2 (batch/29).
5. **batch/25** — run init as one module, round 0 one door, a degraded origin halting and the
   `origin-gate` verb gone; one hold opening every launch's cycle, the embedded launch opening its own
   session, a retired campaign refused at admission; a bench status serving `can_run`; one served arm,
   coverage, the nest and the followed `hop` served, the hash as `Subject`'s address: init-2, init-3,
   init-4, admit (links 1–2), passb (link 1), webb-2, webb-3; L4's outer cell scoring the inner run's
   held-out lift landed beside it. webb-4 waits on addr.

From batch/26 the chains are paced, backbone first. The re-keys and the backbone-entangled chains come
before more L4, so run data stops migrating; the edge tail follows over the weeks after (operator,
2026-11-11).

**Phase 1** (then L4 resumes on a re-measured C0):

6. **batch/26** — the L4 inner optimizer and admission: rk-opt 1–4, admit-2 (with passb-2's two
   release rows and the campaign-id draw that never re-mints a deleted id), and in its fix pass each
   narrative fact carrying its own round and each field's ceiling served to the proposer.
7. **fit-name** — `CellFold.accuracy` becomes fitness end to end, and the L4 round summary shows the
   mean held-out lift (re-keys, reshapes run data).
8. **lb** — `runner/` as at most 8 files, pure moves, last on the tip.

**Phase 2**, in this order (operator, 2026-11-12):

- **landed 29:** stream-rk, rk-run 1–3.
- **landed 30:**
  - money 1–5: one charge record, one money fold, the host as one declared verified email;
  - rk-run 4–8: one model, one node-config merge, the rewrite knob, one layered config read, typed node layers.
- **landed 31:** proof 1–4: the surface ledger fails only on a rise, `assert_never` closes every record
  fold, six contract-doc drifts, a typed behaviour trace with `--coverage`.
- **landed 32:** proof 5: scripted invalid answers heal potter's calls, and an offline L4 leg. The
  estimator's golden corpus is held.
- **landed 33:** rk-opt 1–3: a call carries its template, the word tables on the enums, capo's absent
  arm out of the ranking; the offline harness drops a re-keyed digest.
- **landed 34:** the holds nest 1: `Hold` / `Bill` / `Release` / `Lapse` on the account book, a
  worst-case hold at every level, every root hold a job's (a paid call outside a run a slotless
  `PaidCall` job), one write per call hold, one sibling rule at the gate.
- **landed 35:** rk-opt 4–6: potter asks through one `Calls` door, Wave C flattened, the bench owns
  the catch-up pool.
- **landed 36:** the holds nest 2: the spend book a projection of the fold (`CellReservation` and
  quota's separate run reserve gone), a lapse drawing on every ancestor at once, `Hold.resource`.
- **landed 37:** det: `capo/diverged` reads the same run to run (a fork reaches the trace by its line
  of cuts; no decision read its clock-stamped id), and `wounded/` legs drive every heal rung failing and
  the capo / gepa / levi form failures; `PARSE_FAILURE_WRONG_TYPE` is gone.
- **landed 38:** rk-opt 7–9: one lift test for the three bars, the collapse gate read against the
  parent, `LibrarySnippet`'s union and the served prompt-field labels, and one strict wire rule for every
  optimizer node (closed objects, typed leaves, an untyped axis refused at load), proven on Cerebras and
  Together with one call per node family. Overlap and repair stay a design fork (its row).
- **landed 39:** rules: the stale engine and webapp rules rewritten to the code, two slack probes held
  to their counts, `nestedPipelinesRead` in `reads.ts`, and the hand-authored trailer the operator's alone.
- **landed 40:** docs: the concept and method claims the code contradicts rewritten to the code.
- **landed 41:** rn-conn 3: TermNorm keeps its terms across a reload under load, a resend spends no
  `max_calls`, the runner image and harbor roster are read per cell, an LLM-judge metric is billed to its
  cell, and the n8n key ignores a trailing `/`.
- **landed 42:** `DeltaRuler.entries_covering` goes, its last caller gone (re-keys potter).
- **landed 43:** tests: every committed dataset's framing read against its budget, and the test-shape
  charter: one function per fact, none over 150 lines, every assert kept.
- **landed 44:** paths: one path-component validator matched whole (no trailing newline, drive prefix,
  device name or trailing dot), docker producer tokens through it with their locks in the data home, and
  no upload parse on the event loop.
- **landed 45:** overshoot: a run-limits switch, off by default, holds a call at its node's learned mean
  (never above worst case); a bill past its hold draws on the level above and is served as the run's
  overshoot count.
- **landed 46:** mob: the e2e guard reads every pane on a touch project at 390 px, the touch floor is a
  `::before` hit area, overlays flip and clamp, the docks are measured, and a disabled reason renders in
  the DOM.
- **landed 47:** passes 1-2: one declared `Pass` row per pass kind above the one walk, so verify, the
  bench and the noise floor send at the backend's ceiling with degradation checks, and
  `bench_trigger: each_round` goes (operator, 2026-11-12).
- **landed 48:** holders: one holder identity (`holder_of`, the job its holder, the producer token its
  death rule) for slots, claims, cycles and money, so admit-2's and passb-2's hold rows close; only
  accounts survive a landing (seven migrations go); one release per hold, each fact before its gate; the
  money fold over open holds; L4 runs one level deep (operator, 2026-11-13: depth 2 is a security risk,
  its re-enable recipe in `docs/concepts/l4.md`). payer 1 closed unbuilt (its premise was false).
- **landed 49:** recipes: a recipe names no benchmark (seven unbacked recipes go, justlogic and
  HotpotQA are `columns` mappings with byte-identical banks), and the panel templates are asset files
  (`harbor_tasks`, `repo_file`); every cut re-keys, its rows unchanged.
- **landed 50:** cfg: every layered document rides one fold (`domain/layer_fold.py`) and every door lays
  its patch through it; an L4 arm's model answers only the node it names (rk-dec 3), so every L4 cell
  and every treatment digest re-keys.
- **landed 51:** payer-2, holders-2 and life: the wallet door sits below the connectors
  (`infrastructure/llm/wallet.py`) and a hold that draws no wallet counts its children; one death rule,
  durable survivors, a cell claim filed at publish, locked edits and maintenance verbs that ask the
  holders they race; the launch lifecycle as data (one `JobRegistry.move`), the reconciler renamed to
  `run_state.py`, and the opener owning the backend client. capo-pobb and potter re-key.
- **landed 52:** passes 3-4: no diagnostic verb, one list campaign set by its arms and replicates
  (the seed screen and probe-reasoning go); the origin serves its constant floor; a refused parameter
  cuts its arm `refused`; a retry acts once and a dead filer's command ends, by holders' death rule.
  Every treatment digest re-keys.
- **landed 53:** mob 2: on a phone a card header folds its trailing actions into ⋯ (operator,
  2026-11-13), the masthead id and setup line placed by it, and the phone walk's back step. **mob-3**
  queues behind the webapp-free chains: the walk server's world named by the gate, not a hand-set
  hash.
- **landed 54:** passes-5 and holders-3: a pause stands for the hold it was filed against, one reader
  of a reply's usage, `origin_replicates` tested in a run; `reindex` plans unless `--apply`, and an
  atomic write's temporary stays locked through its replace. Every `Extra` names a declared extra.
- **landed 55:** a draft prices its menu on the provider its node runs on, and a run reaches only the
  nodes its walks list or fire (`fired_on`): an upload on TermNorm starts with no `model_unpriced`.
- **v0.8.20** is cut here (operator, 2026-11-13).
- **landed 56, cfg-2**: the defaults' one home, the patch check spelled once after a proposal carries the
  stripped overlay, the browser's "" handling.
- **landed 57, life-2**: no blocking lock on the event loop, the server composing what the CLI prints, a
  writer-kept live-jobs index, a served read naming a job file that does not load, and no client left
  open by a withdrawn head-to-head or the tests. **passes-6** (one send category, the usage the
  connectors drop) rides with the chain that owns the LLM client's raise contract.
- **landed 58, rk-opt 10:** the reply cache keyed on the schema sent, potter's renderers reading the node's own
  reads (`InjectionBundle` goes), one admit door per arm role for the catch-up pool, L1 told the rows to
  win from the parent's own information, a cell's optimizer in `domain/l4` terms with its cells resolved
  once, and `ab` re-fitting the whole ruler (re-keys potter's prompts).
- **landed 59–60, rk-dec and rk-dec-2:** the crowning bar's statistic a switch (today's the default, an
  empirical-Bayes reading beside it), USD the matched axis, the origin walk inside its door, three
  shipped-off knobs hard-wired (`pobb.lock_in`, `origin_gate: critical_only`, `convergence_patience`;
  operator, 2026-11-12); the race cuts by a family-wise p_best (ε 0.05), races through the top-up and
  walks the origin panel in order; μ0, τ and hold-up are served every round.
- **landed 61–64, valid, rel, hubs, layers:** one validity check for resume and fork (`ab_replay`'s
  verdict), one mint writer, one way onto a fork, and a copy that revalidates; record kinds in family
  modules and round facts as kind-keyed slices; a gate check holds the lazy imports that close a package
  cycle to a falling baseline, and `RunScope` moves into `application/`.
- **landed 65, behaviour keys** with narr-1, small-1, webb-4 and faults-w: the keys replace the digest
  walk, so a refactor re-keys nothing (§0.5's bullet accepted, operator, 2026-11-12).
- **L4 C0 re-measured** at landing 65: composite 0.533 over six cells
  ([`../research/benchmarks.md`](../research/benchmarks.md) § Every dataset we measured).
- **landed 66, lw:** every webapp module lives by what it is, one storage-key table, a deselect shows
  none, the Compare bar flush under an open chat.
- **landed 67, rn-conn:** one word, `connector`, an unregistered one refused typed, `NodeCall` read by
  its fields, a model's context window off its card.
- **landed 68, rec:** an arm's act is one record, run phase and held-out pass are unions, a missing
  provider count stays unknown, unread fields go under a gate ceiling, and a cold server reads its
  ledgers from a fold snapshot.
- **landed 69, webb-5a:** an L4 panel's nested card names its dataset, the theme key has one home,
  and `npm run e2e` walks the gate's world, never the operator's workspace.
- **landed 70, la:** the CLI in five modules, identity in three, every registry complete at import.
- **landed 71, lite** (with the small batch): a model per data-root file, core's lister for a rate,
  one name for the walk's world.
- **landed 72, readings:** one `Estimate` is every level's and lift's reading, a θ lift among them.
  The race and the election read one ruler and row set, which moves potter's election. Level bands
  are bounded, a binary lift reads exact McNemar, and θ's prior centres on the lift.
- **landed 73, xconn 1–2:** a backend's served wire keys bound what a send carries, and each
  connector names its endpoints (`TERMNORM_ENDPOINTS`, `N8N_HARNESS_ENDPOINTS`).
- **landed 74, ws 1–2:** a DOM reading line under each painted chart; one lineage tree, paired under
  the bars or freed, one button between. ws 3 (the 16:9 compare row) waits on the phone layout.
- **L4 C0 re-measured** at landing 74: composite 0.546 over six cells, $0.276 billed
  ([`../research/benchmarks.md`](../research/benchmarks.md) § Every dataset we measured).
- **landed 75, narr-2:** the ledger keeps facts and phase acts are typed, so the stored dashboard
  views go and every renderer reads the records; one way to the ledger, the open run scope; the
  dashboard read reaches every door. Run data wiped (cycles).
- **landed 76, small-2:** the `Selector` reads the parent on the panel's cells by default; one typed
  remainder carries an overdraft.
- **landed 77, webb-5b:** a node's output contract and a lift's name are served, so the browser's
  copies go; the gate boots on any `python3`.
- **landed 78, faults-1:** a refusal carries its next acts as a stop does, so no message names a verb
  or flag (the gate's `refusal-words` holds it); a stop's own words reach every door; a text node's
  form failure is one refused child; a deep YAML is a refusal; 43 logs no reader needed go.
- **landed 79, coupon:** the host sets an account's coupon (`/coupon` on the admin bot) and starts it
  afresh, the bill kept whole; set-limits inside a launch's admission answers a retryable refusal;
  an own-key run reserves none of the coupon, a resume none of its campaign's history; the daily
  quota counts campaigns minted.
- **landed 80, narr-3:** an act banks facts and every renderer words and cuts them; a cycle has one
  append door, which a muted scope mutes and a scope bound on that cycle lends its handle; the loop
  reads its own refusals off the run, and only a launch joins the campaign's. Run data wiped (cycles).
- **L4 C0 re-measured** at landing 79: composite 0.518 over five of six cells, $0.198 billed; the
  sixth is excluded because it elected twice (§ Optimizer tuning — the standing board, item 4).
- **landed 81, ren:** one word per thing: answer terms, the served hierarchy's cycle and
  `entry_kind`, the live cycle, a round's samples, an arm's position, a cycle's start; no top-level
  class name is defined twice (`complexity_ledger.py`'s `class_names_twice` at 0). Every request
  byte-identical; the digests and behaviour keys moved by spelling alone (bkeys-2's rows). Run data
  wiped (tenant answer terms, cycles, banked origins).
- **landed 82, model-lines:** the bench's optimizer call target is one fact,
  `optimization.call_target` in `defaults.yaml`, laid under every optimizer llm node by the one node
  fold; the 22 yaml lines went. No decision or request moved; the five treatment digests moved by
  the yamls' bytes. Run data wiped (drafts and campaign configs without the key). Beside it on main:
  the served contract (a bundle built against another API says so), the fold's `start=`; a gate is
  its run phase, and an origin halt grades nothing.
- **landed 83, small-3:** a proposer reads its round's draw as a declared read (the parameter left
  thirteen implementations), "panel" is a set of cells only, and an optimizer node's call-target keys
  serve the layer that set them. No decision or request moved; the estimator digest moved by a rename
  (the C0 re-measure waits on l4-final, which re-keys it again).
- **landed 84, mkey:** an account mints API tokens (at most ten live, the host none), and a program
  acts as the account through a bearer resolved by the one identity builder a session takes, narrowed
  to the token's delegable scopes. A filing records its token, a stream re-checks its carrier each
  tick, the account's own act is the owner-only `account.self`, a cancel acts under the rung of what it
  stops, and the rung is checked before the target resolves. `tokens.json` is a survivor.
- **landed 85, rk-rest:** a cell's priced pairs reach every in-process run, a call costs what its
  admissions booked (a resend included), each connector declares its typed experiment model, the
  node registry lives beside its members, and the compiler owns the matcher pick. No decision or
  request moved; the estimator, potter and capo-pobb digests moved by code alone.
- **landed 86, faults-2a:** a refusal is a typed row with its acts at every door (the store's mint,
  the landing, a phase, an admission, harbor's pin roster), an act's value is its field's typed
  scalar, the CLI builds its arguments from each field's declared spelling, and one bounded parse
  door reads YAML and capo's replies. No decision moved; the capo, capo-pobb and potter digests
  moved by code alone; job files only widen.
- **landed 87, passb-2 3 + mcp:** the origin's bench reserve is read off its own ledger (it was
  always zero, so the selection's set-aside never held), and the parity file holds decisions alone
  with each graded pass and its reserve in them; a task held at its arms gate asks its host for its
  input once, and the host registry serves over Streamable HTTP on the account's bearer, a mount a
  declared row. Every leg moved only on the origin reserve; behaviour keys rewritten.
- **landed 88, passb-2 1 + 2:** a cycle serves its verify admission (inner, the campaign's refusal,
  a pass in flight, the loop selecting) on the one pass refusal, and the command refuses by that
  answer; a slot serves its stage; the held-out pass has one verb at every door (`held-out`), and
  the run's one writer re-renders its export. Every leg UNMOVED, digests unmoved; the landing key
  moved on the renamed kinds.
- **landed 89, faults-2b + tv-2:** a fault is a value (a typed record a projection folds, or a
  served field), and `logging` leaves application/ and domain/ under a gate ban, every swallowing
  `except` a declared row; the host's exhibit is the one cross-tenant read, followed read-only by a
  signed-in account with nothing of its own running, else a served `Said`; a 2026 wire's held task
  asks on `tasks/get`, and the HTTP door sweeps its ended sessions. Its access review's fix pass:
  a descent follows only a cycle of the store it descends from, a read picks its stores by the
  address's root, a moment stays on its own tree, a deleted exhibit is followed by no one. A
  command log row is typed by its kind on load, so a retired shape refuses there. Only the L4
  leg's instrument ids moved (the estimator digest); the desk lands every file.
- **landed 90, lite-2 + la-2, addr + money-2:** OpenRouter's endpoints payload is one model
  validated at the fetch, the hold fold sits beside its one reader, and a `--json` launch asks
  nothing; a cycle's kind is its recorded mint, a cycle is listed by its `CycleHop`, the viewed
  dataset is the served subtree tag and a cycle's short name its served label;
  `CampaignStore.campaign(id)` is the one refusing campaign read, the standing budget is patches
  folded in arrival order, a launch's coupon draw is one fact, and the host's claim holds the
  admission gate. A doc probe's `git grep` runs one thread (doc-claims 304 → 135 MB). Every leg
  UNMOVED, digests unmoved; the landing key moved on the budget records, which wipes run data.
- **landed 91, faults-3:** a line fold names the file kind it reads (the ruler refused as a ledger
  before), a periodic step's last pass is a file every door's machine-status reads (the in-process
  global reached no CLI), the reaper names each cycle it cannot read, and the CLI words
  `unloadable`. Every leg UNMOVED, digests unmoved; the landing key moved on the new row, no wipe.
- **landed 92, small-4:** a round opens one `RoundContext`, its draw landing on it, so a read
  through it is every reader's; an archived answer names the run that filed it (an L4 cell its
  inner campaign), `compact-archive inventory` names each entry's runs, and `reclaim` deletes one
  dataset's answers, planning unless `--apply` and refusing while a producer appends. Every leg
  UNMOVED, digests unmoved; answers filed before it load with the stamp unset.
- **landed 93, addr-2:** a cycle's family root and a retired arm are read from the index, never
  parsed from an id; the lineage spines key on a candidate's address, so one arm key re-proposed on
  two branches lights one; each subject and node serves its short label, and two client parsers go.
  Every leg UNMOVED, digests unmoved, no wipe. Beside it, every read open retries past a replace's
  swap (a Windows race the push gate read on `user.json`).
- **landed 94, valid 4:** a fresh mint lays the one span it writes, so the cycle a launch holds is
  the one a detached run reads back, and `HeldRun.of` reads nothing again.
- **landed 95, ws-2:** a chart's reading steps on the keyboard in its one reading hook; a candidate
  is matched by its address in the freed tree, the channel map and the Picked fold; a chart's canvas
  never lays its card out wider than its column. Every leg UNMOVED, digests unmoved, no wipe.
- **landed 96, tests-w 1–4:** the offline run imports its own tree and the world answers the rates
  it fetches (the world 1 → 2, so every offline digest re-keys, no run data moves); `run_optimization`
  and the harness open one line; each fact builds its own home; a send the world never answers times
  out instead of hanging the suite; the floor's rate table is one, so the suite's peak falls 328 →
  300 MB (Linux). Legs move only on `world` and `harness.unrouted`; no wipe.
- **then (next week):** tests-w's separating round (`hold_up`), a candidate subject that names its
  round, the lineage fold, the feed's per-subject version and the inline launch's queued answer;
  the edge tail. A cold verify is timed live.
- **v0.8.21** is cut here (operator, 2026-11-26), on main `c7c867197`: W1, the measuring loop inside
  the round and the offline test world landed.
- **Wave 7 after v0.8.21** (2026-11-27): one served answer for what runs now (the
  dashboard serves `active`, each line arm its open cells and a superseded cycle its successor) with
  one served candidate line the bars mask; the host's bulletins; one round block, the markdown
  artifacts excised.
- **Then: what makes a gate and a CI run take a quarter hour** (operator, 2026-11-26: "that sounds
  like unnecessary stale stuff"). Measured on the v0.8.21 release (`CI=1 gate.py`, 16 cores): 737 s
  wall, 1334 s of checks; playwright 337 s, pytest 315 s, offline-run 300 s, offline-run-controlled
  102 s, optimizer-plugin 78 s, walk-world 45 s (the world playwright serves), surface-ledger 29 s.
  The schedule half is done (w7-gate): measured slots start playwright, the critical path, at 28 s
  instead of 115 s (`CI=1 gate.py` on 4 cores, 381 s → 277 s warm). Sharing potter's L4 run with
  playwright's world was refuted, because it moves the estimator key. What is left is in the ledger:
  the three tests over [`tests/CLAUDE.md`](../../tests/CLAUDE.md) § Budget per test, CI's unread
  `walk-world` in `check`, and the gate metering CPU itself; then each check that re-reads the whole
  tree answers from what changed. CI's own wall is measured beside it.
- **θ off the round's statement, before an L4 campaign banks a result** (operator, 2026-11-26: a
  re-key or a run-data wipe voids paid L4 runs; a de novo review of the round decision): v0.8.21
  decides a round on pairings (`PairedReading`), yet θ still rides every round's envelope (the
  scoreboard's order, `RoundResult.ranked`; `Election.ruler`; `ArmFit.theta*` and their caveats),
  though §0 says the envelope names no optimizer's rule. θ stays the race's instrument (PoBB's cut
  and row choice) and L4's level series; the round carries its pairings alone. It reshapes run data,
  so it lands before L4 spends; [`../architecture.md`](../architecture.md) §0.5's case for the δ
  ruler is restated first.

The re-keys end at the behaviour-key switch.

9. **The edge tail**, in this order: passb-2, addr, webb-4, la, lw, webd (the browser's copies of
   engine facts served instead, its test fixtures generated from the served shapes, and every served
   field read or deleted; md if the operator says so); lite, xconn, mkey, then mcp on mkey's tip, tv-2 under one access review; ws, forks, the block
   picker's census; tune 1 and 3, small, pick, box (the operator runs it); tests-w, ts-arch, ts-score,
   ts-spend; rel and `gate.py --release`.

**Block picker:** the pool pick already rides the draft. What is left: earned blocks offered at
check-in, their lift and n kept, the origin field's snippet ids served, the provenance chip (wave 4, pick).

**Rules.** L4 spends now: each re-keying landing re-measures the L4 panel's C0. From batch/22 the landing drops
unloadable run data itself; a survivor reshape refuses it until the operator's step; the live box asks.
A short window defers from the end (pending tracks, ren, faults, the ts private-reach link, la, lw),
never w0, the trim, stream, startb, stopb, land, admit-2, money, rk-opt, rk-run, payer or rel.

**Forks left to the operator** (taste and policy; a chain leaves each as it stands): the
visits analytics (**Decided 2026-11-27:** they stay in this repo) · whether resume
re-executes members against the content caches instead of checking validity (≈−1.2k lines; blocked
today by evictable caches, operator inputs fed back and §0.5's fork-on-divergence; **Decided
2026-11-27:** it does not, not now: §0.5 holds resume and fork-on-divergence load-bearing and the caches
are evictable) · which env
file the box keeps (box) · a bench's total (**Decided 2026-11-27:** read the box's definition first, an
operator read, then decide) · whether an upload's bytes are kept before the parse (**Decided 2026-11-27:**
deferred, decided with the anon item) · a prompt field's order (**Decided 2026-11-27:** an operator
setting, not an optimizer axis; a reorder re-keys every cell) · the host assistant's open questions
(§ Host assistant).

**Kept on the operator's word** (2026-11-12; a survey proposes none of them again): the n8n and
dbllmbench connectors; the grounding and simpleqa judges; SealQA (a Harbor source recipe);
`halt_at_fitness`; the `block_access` modes; `schema_field_rename`; the three recombination routes
(left to M13); archive and unarchive; the visits and the daily digest; the account trail; the Telegram
admin bot.

### After the release

1. **honest**, every bill reconciled with the provider's. 2. **deep**, the first feature.
3. **Recombination at $0** (C9), then the mode head-to-head (PAID).
4. **The optimizer climbs** (§ Optimizer tuning — the standing board). 5. **The preprint's evidence**:
the bench track first; the N-arm mint verb; `bbeh` with a wider bench partition; anytime-valid
confidence sequences as the default stopping rule, PoBB selectable
([`../research/external-constraints.md`](../research/external-constraints.md) § Ranked, item 2); then,
priced first, the comparability run, the budget dimension and the ablation rows. 6. **The hosted beta**:
A1, then anon. 7. **Lane C** by dependency. 8. **Embedding** (§ Embedding (M15)), R1 first.
9. **The early-winner stop**, last, with one crown ending the round: potter cheaper per verdict once
its bound is derived (§ The right winner — redundant mechanisms).

#### honest — every bill reconciled with the provider's

[`../architecture.md`](../architecture.md) § Honest traces, made checkable: each bill is matched against
the provider's own record of the call (OpenRouter's per-generation cost); a mismatch is pinned as a
caution where the spend shows, never left to review. A send cut mid-flight that the provider may still
bill gets its real bill fetched afterwards, never a guess; a backend cell that reports no usage shows
its cost as unknown, not $0. *Closes:* a run whose bills disagree with the provider's pins a caution.

#### deep — a managed deep-agents node

A node kind beside `llm_only` running a planning and tool loop in process through `InProcessRun` (the
seam `connectors/dbllmbench.py` uses), every send through the one sender and book, its prompt fields
optimizable like `llm_only`'s; its dependency asked before any install. *Closes:* a definition naming it
runs offline under `offline_world`.

#### bench — five head-to-head rows

The three INVESTIGATEs (nobody has shown them real) read banked ledgers on the desk and the box first;
each ends as a rule built or a closed note.
- **INVESTIGATE — does an errored cell bias a head-to-head?** `gpt-oss-20b:nitro` can end
  `finish_reason=error` then pass one schema repair; unknown whether the row banks the answer or a miss.
  *Re-test:* per arm, the hit rate of error rows against the arm's other rows.
- **An optimizer's round price is its name's, not its treatment's**
  (`application/head_to_head_price.py::optimizer_round_price`): the three `escalation_ladder` arms read
  one potter price, though an `l1` round sends fewer optimizer calls than a `full` one. Action: key it on
  the treatment once enough campaigns of each have run. *Re-test:* the ablation's optimizer line names
  one price for three ladders.
- **INVESTIGATE — a CAPO arm is admitted on its round CEILING** (`preflight.py::check_cap_funds_round`
  over `round_cells_ceiling`: 4,230 cells on 310 search rows), which its race rarely spends, so a budget
  point must fund the worst case to mint CAPO at all. *Re-test:* a finished CAPO round's cells against
  its ceiling.
- **A declared bench is not the held-out count**: `{bench: 100}` held out 162 rows on the box's
  `hotpotqa-closedbook`. No shipped recipe adds a `held_out` tail and the loader dedups rows, so the 62
  are in the box's tenant definition; the one code path holding out past `bench` is
  `domain/bench.py::partition_bank`, which L4 inner cells (`bench: 0`) and `justlogic/d234-held` are
  built on. **Decided 2026-11-27:** read the box's definition first (an operator read, `/potter-box`), then
  decide whether `bench` becomes the total; it
  moves a dataset cut, so it lands with a re-key. *Re-test:* a fresh `{bench: 100}` campaign on that
  definition holds out 100.

#### anon — the anonymous upload

A visitor uploads and previews a dataset before sign-in, and nothing paid runs before it; an
unauthenticated write door, so [`../operations/access-model.md`](../operations/access-model.md) first and
a security review. Its own issuer sentinel, `is_anonymous` asked before the operator arm
(`shared/identity.py::IdentityContext.host` reads a missing issuer as the box operator) · no capability but upload and
preview · one shared quarantine tenant, the upload held under an unguessable claim token that sign-in
claims · a global daily pool and size and row caps · no trustworthy origin signal ⇒ refused.

### Lanes

- **Lane A, the hosted beta:** A1 the first-run exhibit · A3 the public site's chat before sign-in, on
  anon's tenant · A4 the arrangeable workspace.
- **Lane C, capability:** C1 the host assistant (§ Host assistant) · C2
  composite fitness P2–P4, then C4 the cross-user panel · C2b judged scoring · C3 L4 closure
  (§ L4 closure) · C6 metrics and billing · C7 agent harnesses · C8 the mask's sample-set half · C9 variation
  and pools · C10 prompt-field order.
- **The preprint** needs the ablation rows L1 / L1+L2 / full (`paper/plans/ablation.yaml`); competitor
  and L4 numbers after C3 ([`../research/benchmarks.md`](../research/benchmarks.md)).

## The bench

Every optimizer, peers included, is a manifest the bench runs, the held-out bench score its headline
([`../architecture.md`](../architecture.md) § Bench and optimizer; the paper's side is [`../../paper/`](../../paper/README.md)).

### Order

1. **The comparability run** (PAID): BBEH, one target model, one grader, one bench set, arms
   `optimizer ∈ {potter, capo, levi, gepa}`, calls held equal, 3 seeds; paired per-cell differences,
   clustered SEs, Holm/BH across the matrix (`paper/plans/comparability.yaml`, priced first).
2. **The budget dimension** (PAID, after 1): the same arms at two or three budget points
   (`paper/plans/budget-dimension.yaml`).

### Members the presets need

- **Composite fitness (C2):** P2 per-candidate rollup (after P3) · P3
  `compile_post_aggregate_fitness(formula)` · P4 a `pareto` selector with an eliminator reading the front.
- **SIFT's members:** the self-proposer; the parent selector `P(i) ∝ exp(−α·r_BT − β·r_acc − η·log(1+v))`;
  a pairwise judge with regularized Bradley-Terry; the `fixed_gate` eliminator.
- **One PUCT acquisition `Q + c·P·√ΣN/(1+N)`** in place of the greedy pick
  (`application/optimizers/potter/election.py::crowned`) and UCB1 rebase: P a predicted lift banked
  first as an inert field beside realized θ lift, Q measured θ, the rebase forfeit its cost term; no learned value model until a surrogate's held-out error is below
  the lifts chased. Open: θ for unmeasured children; forest vs round normalization; whether a cut arm is
  a legal parent.

## SIFT reproduction

A `sift` preset (a frozen sampler, `fixed_gate`, no controller, one variant per round); the paper is the
ablation ladder from it. **S1** the judge, parent selector and `fixed_gate` on `justlogic/d234`, closing
when SIFT-on-prompts vs SIFT-on-prompts + PoBB is served by `evidence` · **S2** the self-proposer · **S3**
code artifacts + Polyglot, only if S1 makes it worth it.

## TypeQL bench

[`typedb/db-llm-bench`](https://github.com/typedb/db-llm-bench) has a model write TypeQL against the
Reactome database; the query is executed and its result compared with a known answer. Built: the
`dbllmbench` connector and the `reactome-typeql-42` tenant definition's `README.md`. **The maturity
gate**, before any spend on the reported model (then the operator picks it): upstream's `verify`
reproduces every reference value through the cells' image; one origin cell banks all three retry
readings, its turns, tokens and cost; the origin's spread on the development model is pinned at neither
0 nor 1; the reading holds under `noise-floor`. **Owed after it:** the campaign on the search split; the
comparison over all 42 questions at zero, two and four retries by tier, beside their published rows and
never pooled; their `analysis/` scripts run unchanged on our output; the drop-in skill file. Their rows
are Claude Sonnet 5 and DeepSeek V4 Pro: another model is another benchmark. **Upstream offers:**
`connectors/resources/dbllmbench-repetitions.patch`, a cache block for the stable head, `--tls-disabled`
for `load.sh`. **Parked:** the tool-using agent over TypeDB's MCP server, its own dataset.

## Optimizer tuning — the standing board

The goal is the price of a unit of optimizer progress, per dollar and per minute; how to work it is the
`potter-self` skill's. The operator's bar: at least +10 points on a held-out bench in about five rounds,
then the same lift in less wall clock, on an official dataset with a natural origin below 0.4. **The
path:** replicate the nearest climbing setting; screen library blocks without the optimizer; screen the
optimizer model per method and per step ([`../../paper/notes/model-per-method.md`](../../paper/notes/model-per-method.md));
combine the winners.

**Read off banked rounds (2026-11-13, offline, no spend).** rk-dec-2 closed the slot-dependent cut (a
family-wise p_best at ε 0.05: a planted better arm is cut 6.3% of the time, below serial's 7.1%, and
the cut share is flat across slots), the top-up's missing stop rule (it races on, with 13% fewer
cells) and the slot-ordered origin panel (now in walk order). It also serves μ0, τ and hold-up every
round.

1. **Promotions do not hold up.** 50 promotions claimed +0.63 θ and read −0.14 ± 0.16 on fresh rows.
   The generator's mean variant lift μ0 is negative on all six datasets, and its true spread τ is
   about 0 on four, so a flat-prior bar promotes the luckiest of K noisy reads. An empirical-Bayes
   reading under the measured prior would have held 40 of the 50 (fresh −0.17 ± 0.17). It becomes a
   reading on rk-dec's switch, and each reading is scored offline by the fresh lift of what it
   promotes. A noise promotion also resets the stall clock, so the first three-held run on
   hotpotqa-cb lands about 1.5–2 rounds late. The live pilots of 2026-11-15 agree: of 15 promoted
   lines, one held up on a fresh held-out bench (justlogic on the old whole-prompt wire, +16.7 pts on
   30 rows; on the edit wire it read +6.7 [−7.0, +20.3]). Three default-potter replicates on hotpotqa
   claimed +10 to +20 points on the 20-row origin panel; on 100 held-out rows, against one shared
   origin reading, they read −5 to −7, none separable from zero, each flipping 20 to 37 rows. Three
   on legalbench claimed +10 to +25 and read −1 to −4 (replicate SD 1.5 points, a row SE about 5).
   The origin against itself (`origin_replicates: 5`, the same 40 rows, temperature 0): hotpotqa
   read 0.40 five times, as recorded; legalbench 0.45 five times against 0.40 recorded, 3 of 40 rows
   changing grade (one between calls six hours apart, two between back-to-back replicates). The
   origin's own noise is about one row in 20, so the claims of 2 to 5 rows in 20 come from search,
   not from the origin's own noise.
2. **μ0, τ and hold-up are served every round; three lineages agree with their falsifier.** This is
   the early-AUC instrument L4 lacks: where μ0 < 0 and τ ≈ 0 no bar yields lift, and the lever is
   `l1_generate`. The test is τ from rounds 1–2 against the lineage's fresh θ trend from round 3 on.
   The hotpotqa replicates above served μ0 < 0 in 14 of 15 rounds and τ = 0 in 11; the legalbench
   ones τ = 0 in 15 of 15, with μ0 > 0 in each of their 5 promoting rounds (the round's own winner
   lifts it). None of the 10 promotions held up. A τ at 0 made the `empirical_bayes` posterior a
   point mass, so that bar read sign(μ0) alone: it held hotpotqa's 5, and under each round's own
   prior would have passed every legalbench arm with more wins than losses in a promoting round.
   μ0's own error now rides the posterior.
3. **Three arms instead of five** would give +9% lift per dollar and −27% lift per round. This is a
   derivation only, and it matters only where τ > 0.
4. **An inner run that elects in two rounds is read, not excluded**: a seat benches
   `every_adoption`, the end pass grading every selection its line adopted (one 20-row pass per extra
   election), and `bench/line.py::read_curve` reads the area over them all. C0 re-measured
   (2026-11-15, `promptpotter-self/panel`, now `dev`, $0.335, 85 min one cell at a time): the six seats read
   +7.5, 0, 0, 0, −5 and +10 held-out points, mean +2.1, fitness 0.52. Two inner runs adopted
   nothing; the four that did claimed +7.5 to +17.5 on their origin panels and read +7.5, +10, 0
   and −5 held out.
5. **A row in two clusters no longer costs the critique**: it broke every repair rung at C0 (landing
   79) and in a P4 hotpotqa round (2026-11-15), so those rounds banked none, and cost a P2 round two
   paid re-asks; `potter/dispatch/schemas.py::_struck` strikes it from the later cluster, as it
   strikes an unmarked id.
6. **What moves the L4 signal next, ranked** (2026-11-18, nothing bought). The knobs that can bias a
   reading come before the knobs that sharpen it.
   - *Validity.* One ruler per outer cycle (landed with `l4-valid`, which also re-asks a 504's
     hole). Optimizer-prompt arms compared as a COMPARE run, every arm on every seat on one frozen ruler,
     not through an optimize round's race (PoBB cuts, send-ahead order, uneven n). **Decided
     2026-11-27:** yes, a compare campaign may seat optimizer-prompt arms, riding `RunDeclaration.purpose`.
   - *Seats are the amplitude, the largest lever.* Screen dataset × solver × rung on 100 held-out
     rows: the origin, the best authored prompt (what is reachable), then one shipped inner run (what
     is delivered). Keep seats where delivered/reachable is mid-range: near 1 every arm finds it,
     near 0 none does. The disqualifiers are already paid for: a search gain that vanishes held out,
     misses that `answer_format` owns, a thin margin over the constant floor, a seed shared with a
     bigger-bench warmer. Re-sweep the roster's rows that are above band on one solver and floored
     on the other at other solvers and rungs before adding datasets. The panel is task family ×
     solver band, and its held-out seats are families the search never draws (§ L4 closure, item 8).
   - *A validated fast proxy.* Each arm's generator on frozen inner decision points, with its
     candidates scored held out. It is valid once it ranks dyck's known-sign pair as the full cells
     do (+17.2 pts, 3 of 4 on the matched ruler: benchmarks § What the roster decided), at the arm
     level, and it doubles as authored mode's "the edit changes what the node emits" check.
     **Validated on multistep's known-sign pair instead** (2026-11-19, $0.36: the no-cut proposal
     matrix reads the crippled arm −4.2 ± 0.9 where the cells read −3.5; benchmarks § Every dataset
     we measured, bbh-multistep), but neither cheaper nor faster than a cell: it screens an
     authored arm before a cell is bought, it does not replace the cell.
   - *Wall clock binds before dollars.* `--abreast` trades money for clock and is the operator's ask.
   - *Noise knobs: one `inner_campaign` edit, re-measured once.* Bench 20→100, the inner adoption
     bar (scored offline first), rounds × variants. The outer clip (±0.5) ties dyck's best arms at
     1.00, and widening it re-keys.
   - *Free first:* `evidence --subject campaign:<id>` on a finished control sizes all of the above.
7. **Adoption on a bare point estimate does not hold out** (EP 08, 2026-12-02). Held out on unseen rows:
   GPQA Diamond on gpt-oss-20b adopted its pick at 75% against 65% on 20 origin-panel cells, an interval
   spanning 0, and read 57 → 52 on 60 held-out rows; GPQA Diamond on Nova Micro read 38 → 38; JustLogic
   d456 on gpt-oss-20b read 41 → 39 on 150 rows. Both GPQA origins reproduce the published figures within
   noise. `run_standing.py::RoundClocks` already says `rounds_to_improved` adopts on a bare point estimate.
   The question: does the crown need `separated`, or a second panel, before the line moves? Measure it as
   early-round AUC against held-out lift. **Waits on:** x13-form's FORM and DECIDED (instrument before
   algorithm). Word sorting's held-out +28 is no gain: it is the origin's answer-format fallback (FORM).

## L4 closure

What is true of L4 is [`../concepts/l4.md`](../concepts/l4.md)'s. Owed:

1. **A bounded, cheap default config** — `new promptpotter-self` must complete at a cost an evaluator tolerates.
2. **`proxy_lift_corr ≥ 0.6` over ≥4 paired branches** — gated on the panel resolving one arm from another.
3. **The OUTER election is unmeasured**: round 0 holds one arm, so every claim about outer *behaviour* is untested.
4. **The arms differ less than their own intervals.** More cells, or candidates that differ more — the cheaper lever.
5. **Cross-sample terms, unbuilt:** area-under-lift-vs-budget; `mean lift − λ·std` through the post-aggregate
   formula, never the election rank key; PoBB-decisive promotion over inner arms
   (`application/optimizers/race.py::field_p_best`).
6. **Self-adopt mode (unbuilt, off by default)** — SIFT's ([`../research/landscape.md`](../research/landscape.md))
   loop with our statistics in its gates: on a **decisive** outer election the winner's overrides become
   the outer campaign's `optimization.nodes` overlay and the outer cycle forks onto it; the instrument is
   never adopted. Preconditions: a held-out panel of other task families scored only by the adoption gate,
   worst-case non-inferiority per family, anchor to C0 with rollback by fork, a leakage lint on the
   adopted set. It inherits #3 and #4.
7. **Environment admission inside the run** — § Survey round.
8. **Dataset election for the outer panel.** A dataset or seed earns a seat by a recorded screen: it has a
   band, and its origin has headroom over its constant-answer floor. A standing leaderboard of seats ranks
   each by how much outer signal it returns per dollar. Each panel is drawn from the top of that leaderboard;
   below the top, a seat is retired. Spend on L4 rises only after the gain per dollar is characterized.

## Variation and pools

Every optimizer's features as switchable members ([`../decisions.md`](../decisions.md) § 0007;
`domain/pool.py::Pool`). Never a fifth sealed optimizer, a second overlay beside `optimization.nodes`, a pool written
by a file edit, or a credit model steering before a reading shows it informative. A **pool** is a named
set of one entry kind (`individual` · `block` · `shot`) that nodes draw from under an **access**
(`off` · `open` · `closed`); a **variation node** turns parents and pool entries into arms. Owed, in
order: (1) `mix` on the opening node, a knob, then the mode head-to-head (PAID), matched on USD and
cells, with a fresh individual as donor separating recombination from macro-mutation; (2) L4 reach,
`mix` and access as levers (`application/optimizer_contract.py::LlmNode.outer_levers`), the instrument
never; (3) a pool fed while a campaign runs, its writers declared, a write a record at a round boundary,
a controlled arm taking none; (4) parent and survivor rules past `tournament`, ranked on θ alone, and the
paper compositions (EvoPrompt, PhaseEvo, GEPA's merge). Never a shipped block library.

## Survey round

**Nothing is built.** The optimizer's first act is a survey round: several starts, written by
`l1_generate`, measured cheaply against the given origin (C0 stays it), the task placed between floor and
ceiling, the descent from the best; under `promptpotter-self` the dataset is an axis. It is a round of
the run, never transfer or a side screen ([`../research/external-constraints.md`](../research/external-constraints.md)
§ Survey round). One round kind, three ways in: at run init (`at_init`), elected by L2/L3 through a
`survey_proposal` gated by `survey_capability`, and an operator command; off in every manifest but the
`promptpotter-self` overlay; it varies starts, never the instrument, and never admits or rejects a
held-out seat (that is the bench). A served band verdict
(`below_floor` · `collapsed` · `saturated` · `flat` · `in_band`, a typed enum in `domain/`) gates and
never ranks; `share` bounds its spend on USD and wall clock. Build order: the verdict reproducing the
kept seed-screen sidecars; `INITIAL_POPULATION` renamed `survey`, offline legs unchanged; `at_init` and
the origin gate on the verdict; `survey_proposal`; L4 admission; the `at_init` ablation (PAID). The
`seed-screen` verb goes when it lands.

## Probe rounds

A probe round spends its budget on ONE narrow question: the target picked from measurement (a peaked
axis, a recurring failure cluster), `n_variants` widened for that round, samples chosen by relevance to
the hypothesis. `L2ContextOutput` carries no `action` field for it yet.

## Turns — the unsupervised limit

**A turn is what the system may spend on its own between two human Plays** (operator, 2026-11-02). Play
buys one turn from the allowance, admitted whole or refused (§ 0003); a spent turn PAUSES the run; the
campaign ceiling is off by default; the turn count is a ledger record served with the next turn's cost;
a Play the next turn cannot use is refused before a job launches. **Closes when** a run paused at its
turn's end resumes on one Play and a Play the allowance cannot cover is refused naming it.

## The right winner — redundant mechanisms

PoBB's per-cell bar stops wrongly about 3.8 times as often as it states, false locks 1.6 times (24%);
with `lock_in` shipped off, the default's error is false cuts (33.5%)
([`../../paper/notes/stopping-rule-false-stops.md`](../../paper/notes/stopping-rule-false-stops.md)). Owed,
each moving what the loop decides ([`../developer/offline-run.md`](../developer/offline-run.md)):
- **The early-winner stop returns on an anytime-valid bound.** Today a race stops an arm only from
  below (ε cuts a loser) and a clear leader buys its whole draw: `pobb.lock_in` went in 61ef07161
  (operator, 2026-11-12) because no derivation backed its bar. Lock in only past an anytime-valid bound,
  a mixture likelihood ratio on θ at α/K per arm, reading the verdict direction as the election does and
  the parent pair on cells the parent's grades did not choose. A settled leader then stops buying, its
  rows go to the arms still close, and a round reaches the same verdict for less.
- **One crown ends the round**, a switch on that bound (operator 2026-11-26): content with one winner a
  round, the race stops at the first arm the bar crowns, and its siblings buy nothing more. Today
  nothing is crowned mid-race: the election reads once every arm has walked its draw or been cut. The
  bar must hold under a read after every answer, so it rides `paired_election.crown: e_process`,
  already anytime-valid, or the bound above, never the posterior a fixed panel is read on.
- **The standing pick's evidence pools across rounds.** A near-miss does not carry forward: a round's
  race buys its evidence up to the round's cap, and a leader short of the bar there is never crowned;
  the line moves on to it uncrowned only where its parent did not beat it (`next_parent: not_lost`),
  its evidence left behind (operator 2026-11-19; the keep in `potter/election.py` goes in W1).
- **The origin panel trains and measures at once.** Under `vote: overlap` the crown is read on the
  same fixed cells the advance and the life bank read, so a line selected on them overstates its
  separation; only the held-out bench reads it honestly. Owed: the advance read on cells the crown
  never chose (a split panel, or the bench's rows), priced in every axis before it is proposed.

**Closes when** an offline replay elects no pick its later reads as parent contradict, and the pilot's
equal-arms simulation shows false locks at the stated level. **Open:**
- **Tie-breaking at budget cap.** Top 2–3 at similar `P(best)`: ship pick-by-point-estimate; design a
  cap-extension policy after seeing how often it fires. **Decided 2026-11-27:** at the budget cap, pick by
  point estimate as written, and count how often it fires.
- **Sample more, or accept the false negative?** At the cap a real lead can be dropped; the bar
  accepts that, since a false crown costs more than a missed one. The optimum stops where one more
  row's price exceeds its chance of flipping the verdict times the crown's value, compounded over the
  rounds that build on it: Bayesian optimal stopping with a sampling cost, a free-boundary problem in
  continuous time. `pick_value`'s `decision_information_gain` already prices the flip; the missing
  term is a crown's value in the same currency. First evidence: L4's 40- against 80-row inner race.
  **Ships as a switch** (operator 2026-11-19), off = today's cap-and-drop, so the paper runs it as an
  ablation: on, the race keeps reading a near-bar arm while the best value of its next rows exceeds
  their price. A crown's value is calibrated, as a unit is: the gain a crown bought later rounds in
  banked campaigns, in rows of price, re-measured as the bank grows. A design chain after W1; the
  knob lands in a window, since a `defaults.yaml` entry moves the address.

## Host assistant

The account's one conversation, the check-in its first job, one surface for every host
([`../decisions.md`](../decisions.md) § 0012): the origin gate stays the contract and the assistant acts
as the user, through `application/host_surface.py::HOST_TOOLS`. Owed, in order: the host endpoint, a turn's steps recorded on
the account's workspace ledger; the webapp's host, a server-side loop through
`bench/llm_call.py::llm_call` under the session's identity, the composer on every screen, every tool call
one `step`, a write fired only by the user's click on one proposal shape; the check-in as the "reach the
origin gate" prompt, deleting `CheckinOutput`, `RaisedCommand` and `shell/families.tsx::familiesNamed`. **Closes when** a new account's CSV starts its campaign from the
webapp's host, and the same steps from Claude Code reach the same draft. **Open (operator):** where
threads persist (a SURVIVOR); which writes skip the click; an in-house loop or an agent SDK; its model.
**Decided 2026-11-27:** thread persistence is decided first (it is a survivor); the other three wait on it.

## Origin-resolution check-in

It reuses the `checkin/2` node. **Run mode:** the node raises `pause-cycle` / `change-run-limits` /
`fork-cycle` (lands with L4). **The whole setup proposed from the operator's text**, priced against the
served menu and `application/jobs/holds.py::launch_bound`, the host's bound outranking his words.

## Embedding (M15)

PromptPotter is the optimizer a program calls instead of holding one. **A program, model kind or
framework arrives as a declaration, a program answering its own cells, or an entry-point plugin; no
R-item adds core code naming one** ([`../research/external-constraints.md`](../research/external-constraints.md) § M15).
**The headline setup is Langflow** for someone who has never opened a shell: PromptPotter tunes a flow
through its per-run tweaks (`LANGFLOW_TWEAKS_POLICY=declared`), one starter in `examples/` with an agent
skill walking the user's assistant through it. *Closes:* such a person finishes a campaign on their flow.

- **R1 The machine principal**: wave 4's mkey builds the account token (batch/29). Owed after it: a
  federated mint (OAuth client credentials, MCP's OAuth or a device code). *Closes:* a CI job mints a
  head-to-head with no cookie.
- **R2 Pulled cells**: `domain/connector.py::ConnectorExecution` gains `pulled`; a program leases an
  admitted cell and answers on R1's credential, so the box dials nothing a tenant names
  ([`../operations/access-model.md`](../operations/access-model.md) § loop ↔ everything). Open: whether
  `in_process` is `pulled` over a local transport.
- **R3** one versioned wire · **R4** host-declared providers (`infrastructure/llm/registry.py::_OPENAI_COMPAT_SPECS`)
  · **R5** typed parameter domains · **R6** output refs, judged where the output is · **R7** one priced
  count · **R8** the surge rehearsal, ending on a refusal the box serves · **R9** one OCI image · **R10**
  the box without its operator ([`../decisions.md`](../decisions.md) § 0004) · **R11** scale-out by
  tenant, never a shared database · **R12** the conformance kit · **R13** every request routed to one of
  five answers, where ecosystems land, a framework only as a standard · **R14** CODEOWNERS by layer.

## Connectors

- **Prompt-injection Phase 2:** `TrustedText`/`UntrustedText` renderer types, injection-echo validators,
  a repeat-detection circuit breaker.
- **The connector as a unit:** the operator picks a connector, not a backend URL. Owed: `Connector`
  (`connectors/protocol.py`) served by `GET /connectors` as a generated type, the webapp drawing every
  connector from it alone; the chat hero is connector ⊃ pipeline ⊃ node; a mode is a node-config key with
  declared options, never a search axis.

## Agent-tool parity

The MCP server exposes mint, run, supervise and read, **held on the inbound credential** (mkey; the HTTP door is mcp 2). The first
caller is HuggingChat (a name and a URL, no headers); `run` returns an id at once and a status tool reads
it; the tool set scopes along [`../decisions.md`](../decisions.md) § 0005's capabilities.

## What PromptPotter emits

**We write a file and provide a reader; we never load, host, route or hot-swap**
([`../developer/stable-api.md`](../developer/stable-api.md) § 5c). Owed: `to_dspy` on the `[dspy]` extra;
Langfuse write-back to Prompt Management; a DSPy listing PR; MLflow as a second viewer (below).

### MLflow interop

MLflow is the operator's server, never our dependency beyond the client; nothing here hosts, routes or
swaps. batch/22 deleted the mirror with `infrastructure/tracing/`: the ledger is the trace
([`../operations/observability.md`](../operations/observability.md)), so each step below builds on a
sink's return as a ledger projection. Verify against a real `mlflow server`, never the offline run. In order:
(1) a campaign opts in, one config field off by default at all five entry points; (2) the winning model
in `register_prompt`'s `model_config`; (3) a campaign that starts from a registry prompt, fetched once at
mint and pinned in the start (`CycleStart.origin_prompts`, a new `OriginSource` member), whose winner
registers as version N+1 of that prompt, `origin_override` one typed field on `MintCampaignPayload` and
`EditDraftPatch` (open: whether a restored origin carries its node's `shots`); (4) a `promptpotter.delivery` tag saying how the connector delivers the text; (5)
cells as traces and grades as feedback, folded off the records the bench writes; (6) PromptPotter as an
`mlflow.genai.optimize_prompts` optimizer, an extra beside `presentation/teleprompter.py`; (7) MLflow's
meta-prompt optimizer on the bench, low priority; (8) a push/pull store only for a host that cannot mount.

## Judged and turn-structured scoring

What is live is [`../../promptpotter/application/scoring/judges/CLAUDE.md`](../../promptpotter/application/scoring/judges/CLAUDE.md)'s.
Open: per-step difficulty under a testlet model, each step's term banked as its own `pipeline_data` key;
a declared step as a NODE, so `campaign_config.exclude_nodes` selects steps.

## Evolving agent harnesses

The artifact becomes a skilled agent's harness through `connectors/harbor.py`, each skill measured
separately. Owed: an L1 rule rejecting an over-long skill body; the no-skill arm beside the search;
skill routing before the library grows.

## Small open items

- **Schema axes** on `justlogic/d234` via `evidence --grid`, promoted at `proxy_lift_corr ≥ 0.6`.
- **Exit gate**: `rounds_to_separable ≤ 5` on `llm_only` AND TermNorm under one `l1_generate_hash`.
- **Run admission**: look-ahead's ceiling is a constant per connector, not measured headroom.
- **Cheap top-up**: a second `PanelTrigger`, blocked on pricing a missing row.
- **Delegation, open** ([`../decisions.md`](../decisions.md) § 0005): who edits grants; whether a delegate
  is its own tenant. **Decided 2026-11-27:** deferred: decided before any grants change; the w10-identity
  chain reviews grants read-only.
- **Lineage mask (C8)**, beyond [`../operations/mask-projection.md`](../operations/mask-projection.md): a
  mask that changes which samples a round buys needs a replayable measurement order seeded into the
  fork; until then a sample-subset mask previews and stops.
- **First-run exhibit (A1):** ten films you like in, better recommendations and the prompt out: no
  private data, a right answer (held-out titles, `list_rr`), our own rows (MovieLens cannot ship), served
  from an install-tier campaign behind a `demo_mode_enabled` reader.
- **Prompt-field order (C10):** today a node's declaration. Proposal: the check-in carries an order per
  prompt node (`DraftFile.origin_prompts`), a fork inherits it, a reorder re-keys every cell. **Decided
  2026-11-27:** an operator setting, not an optimizer axis (a reorder re-keys every cell).
- **Arrangeable workspace (A4):** panels resize, collapse, pop out and dock back; on a phone they stack.
  Owed: one view, one panel (`components/dashboard/layout/panes.tsx`); the arrangement as data on the
  address (`lib/state/workspace.tsx`); one panel-chrome primitive; the tapped candidate's before/after.
  **Closes when** an arrangement survives a reload on a phone and a desktop.
- **Run card:** the chat's sample walk alone. Owed: the round that changed each key ("changed in C7.3").
- **Lineage strip at hundreds of rounds:** the plot reads one point per round by default ("Every
  candidate" in the card's menu reverses it) and drops its per-point marks below a dot's width, but the
  paired dendrogram still draws a dot per point, so 300 rounds pile into one bar under the axis.
  **Closes when** a 300-round run's strip reads on a phone.
- **Program-aided answers (PAL).** A node runs the program the model writes, once, sandboxed, with a
  time limit, and its printed value is the answer. GSM-Hard is built for this: the answer key is what
  the reference program computes. Without it the 8B does 7-digit arithmetic in its head
  (`gsm-hard-8b`, 2026-11-20: three default rounds and two authored arms moved nothing; 32% → 32% on
  100 held-out rows). PAL's own grader (`abs(ans − target) < 1e-3`) re-scores the 1,817 banked cells
  from 34.0% to 34.8%, so the grader is not the gap. The sandbox comes from a standard, never a new
  product: Harbor's container already runs agent tasks, and OpenShell is the path. **Closes when**
  `gsm-hard-8b` runs under it and its origin is read on the same 100 held-out rows.
- **One measuring loop inside the round.** A round already runs a loop: pick rows, let the surviving
  candidates answer them, update θ, cut, elect. Every part it needs exists: the ruler (θ, δ) and each
  row's expected information (`rasch.py::expected_information`), the round order (`build_round_order`),
  the fresh draw (`AdaptiveQueue.draw`), PoBB's blocks and cuts, the paired bar
  (`election.py::crowned`) and the origin panel with its trigger (`PanelTrigger`). What is
  owed is a few switches and computations on that one loop, never a second loop beside it:
  - **in flight:** the most calls running at once, so the most a late decision wastes (today the
    operator's `LookaheadPress`: one by default, about two per survivor at full speed);
  - **dispatch:** `batch` (the loop decides once the whole batch is back) or `rolling` (it decides on
    every returned row and at once sends as many new calls as the information then warrants, from none
    up to the cap, never waiting for the rest);
  - **shape:** `per_candidate` (every survivor answers the same next row) or `per_round` (new calls go to
    whichever (candidate, row) pairs tell the decision most);
  - **row choice:** `random` or `informative` (most expected information at the current θ, read off the
    ruler, never off the parent's own grade on the row), chosen anew at every decision;
  - **refit:** the ruler rows are chosen on is seated `per_round` (at the election) or `per_decision`;
    PoBB's cut already refits θ and δ at every block;
  - **vote:** `draw` (the round's paired rows) or `overlap` (a candidate that reaches its row budget
    uncut is paired with the parent on the origin panel, at the same bar: more wins than losses among
    the rows they disagree on, and P past `admission`).

  Today's values (the press's in flight, `batch`, `per_candidate`, `random`, `per_round`, `draw`)
  reproduce today's race, so no setting is dropped. The default it is built toward: the round
  opens at full parallelism, then `rolling` dispatch with `per_decision` refits, every call spent on
  the most informative pair, a candidate cut as soon as it is out, and one that reaches 30 rows uncut
  read on a 60-row panel and elected if it clears the bar there. **Open:** `per_round` gives each
  candidate its own rows, so PoBB's cut (today on the rows every racer shares, `EliminationCut`) must
  read the union of rows, a reshape of run data. `informative` reverses the round order's measured
  decision (`docs/methods/verdict-resolution.md`), so it runs under `vote: overlap`. Under `overlap`, a
  parent elected on the panel is read on the rows that elected it from then on; held-out rows judge
  the climb. **Build order**, each slice keeping today's race: rows chosen at each `close_block`
  through one race hook; `informative` with θ refit `per_decision`; in flight past the block close, on
  the press; `per_round`; `rolling` (launch or arrival order); the defaults flipped. `vote` is built.
  **Closes when** today's values reproduce today's race and the default runs a campaign that is read
  on held-out rows.

  **Owed after it: the ablation.** A walk is sent `elimination_n_min` calls before the cut can read it
  (`row_policy.py::_settles`), and the cut fires no earlier, so a clear loser that loses its share in
  3–5 queries ([`../methods/candidate-elimination.md`](../methods/candidate-elimination.md) § Two
  regimes) is paid to 6. The floor, which also gates ruler warmth, is the cost lever, not the order
  the calls go out in. The switches above and that floor are ablated on cost and wall clock per
  decided round, read on held-out rows, so each setting is a measured choice and none is assumed by
  another. The paper runs the shipped defaults.
