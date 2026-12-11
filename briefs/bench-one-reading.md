# bench-one-reading: a line's passes are read as one sum whose paired variant holds its pair; one door grades a line

**VERDICT: GO, small: two links, no key.** The plan's centre (the pair as a field of `ReadBench`) is a filed shape
and a decision path: it moves the landing key AND every leg's decisions, so it is § Next pass 1. What stays closes
four of the plan's five rows by their own Re-tests; the fifth (the column row) is a filed shape too (§ Next pass 2).

**BASE:** `aea1aa00c` (origin/release/next). Every file:line and count was read there; recount at BASE. `common.md`
binds you; where it differs, this brief wins. **It differs on data:** a reshape ships ONE step
(`application/maintenance/steps.py::STEPS`), never a wipe (operator, 12-04). This chain ships none and never edits
that file. `gate.py --against` takes a revision.
**Keys: NONE moves** (a merge chain is moving potter's key and the landing key now: a move here is a failed proof,
stop, never regenerate). At BASE (`assets/behaviour_keys.json`): potter `8a4054bdd07e414c`, capo
`a8a298a7d73a54ab`, capo-pobb `c90fe928be629e64`, gepa `6c2f6c39bb100b89`, levi `0e04b1de3b4c74cd`, estimator
`3f9308d1ccaa0e83`, world `5`. Landing key `973c27ee2973b68d` (`maintenance/landing_key.json`).
- **Behaviour:** no file under `application/optimizers/**` is edited, and every leg's decisions hold the bench:
  `offline_run.py::extract` (:1869) folds `picked(bench.model_dump(), HELD_OUT)`, and `HELD_OUT` (:1703) picks
  `status.state`, `status.stop`, `status.scored`, `status.expected`, `origin`, `selected`, `vs_origin`. So every
  `BenchScore` this chain builds is BYTE-EQUAL to BASE's, on every state.
- **Landing:** `BenchScore` is filed whole (`records/passes.py:105–109` `BenchScoredRecord.bench`, an arm of the
  record union at `cycle_state.py:154`; `steps.py:500, :606` already translate `bench_scored` lines), and
  `build_specs.py::derived_landing_key` (:85) hashes each record kind's schema less its descriptions (read to
  `_schema` :55; the `KINDS` row that holds the union was NOT opened: confirm it in your census). So no field,
  default, class name or union member of `BenchScore`, `ReadBench`, `UnreadBench`, `_BenchStanding`, `BenchReading`,
  `OwnLevel`, `PassStop` moves. Methods, functions and unfiled `NamedTuple`s may.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `roadmap.md:97` (§ The order 3): "one reading type per bench read". Four ledger rows state one disease: who
  decides a bench READ (`domain/bench.py::bench_status`, off two `PassOutcome`s) and who holds what a read carries
  (`bench/line.py::_Graded`, three optionals) are two places, joined by an `assert` (`line.py:370`).
- The same pair of facts is spelled one level down: `_PassReading.reading: BenchReading | None` beside
  `outcome.state` (`line.py:130–135`, its comment says so). One sum at each level, the lower inside the upper.

## Where the plan is wrong
- **"`ReadBench`/`UnreadBench` are served, not filed" is false.** No hit in `domain/records/` by NAME, but
  `BenchScore.status: BenchStatus` (`bench.py:460`) is filed through `BenchScoredRecord`. The plan's gist, a pair
  field on `ReadBench`, moves both keys (above). Out.
- **The "one design call" is settled by reading, and there are not two scorers.** `Session.scoring`
  (`session.py:209–213`) is `scorer_setup(self.bound_resolution, …)`, whose scorer is
  `graded.proven_scorer(owners)` (:64), which returns `self.scorer` (`pipeline_resolve.py:420`), a
  `cached_property` (:408). So in `declare_line_bench`, `session.scoring.scorer IS session.bound_resolution.scorer`,
  the same object. The row's real "two" are two RESOLUTIONS: a launch's bound one (`wiring.py::bind_resolution`
  :259, today's connector and bank) and the one read off records (`pipeline_resolve.py::resolved` :543, the
  drawn partition's). Link 1 folds the door and keeps each caller's resolution; equalising them is § Next pass 3.
- **A READ bench does not hold a `ReadPair`** (ledger :310). One pass read twice is one member and pairs
  `same_individual` (`line.py:405–406`), an `UnreadPair` under a READ status. The paired variant holds a
  `PairedReading`.
- **An unread status can sit beside a tried pair.** `head_to_head.py:466–473` calls `read_bench` with a line's
  passes and no `on_live_cycle` guard, so `held_elsewhere` (or `no_holdout`) with a real pair is an entered state
  (PLAUSIBLE: write the fact). So the sum is over what the PASSES read, never over `BenchStatus.state`.
- **"`COLUMN_GRADE` → one column row" has no unfiled form.** The level is read by `getattr` because `OwnLevel`
  files its two columns as two named fields (`bench.py:148–149`); an accessor map beside `COLUMN_GRADE` is a second
  map, the row's own complaint. § Next pass 2. (`getattr(own` 2 hits: `optimizer_template.py:177` is another's.)
- **`bench/held_out.py:69` is not this chain's** (a `COLUMN_GRADE` read). Neither is `head_to_head.py`.
- **A fifth assert of the family stays:** `bench.py:477` (`BenchScore.graded`) narrows two filed nullables.

## Links (one commit each)
**Doors:** every entry point reads a bench through `cycle_bench` (the hierarchy listing, `held-out` admission) or
files one through `declare_line_bench` (run init, a run's close, `held-out`). No route, served shape or generated
file moves: run `scripts/build_specs.py` and the types build per link and expect NO diff; a diff stops the link.

### 1. One door grades a line: `bench_under` goes [no key; settled by reading]
- **Wrong:** `cycle_bench` (`line.py:750`) and `declare_line_bench` (:796) each spell run → `bench_under` →
  `.score`, one handed a `Resolution`, one unpacking its session's into config and scorer.
- **The decision:** `cycle_bench(stores, at, under, *, launch: LaunchWord | None = None)` is the one read:
  `live_cycle_run(…, launch=launch)`, `bench_line`, `line_passes` where the line holds, `read_bench`.
  `declare_line_bench(session, *, launch)` is `cycle_bench(session.store, session.at, session.bound_resolution,
  launch=launch)` then `append_record`: its name and keywords stay (`runner/entry.py:79` is fenced, `origin.py:146`,
  `commands/measuring.py:126`). Never pass `resolved(…)` there: that is the trace move.
- **First, prove the premise (stop if red):** on a bound session,
  `session.scoring.scorer is session.bound_resolution.scorer` (a fact or an in-run check, by `tests/CLAUDE.md`).
  Then show `session.scoring` is forced before each
  of the three callers reaches the door (`open_cycle.py:49`; `scoring_scope.py:68` under `open_diagnostic`;
  `entry.py:78`): a `proven_scorer` refusal must raise where it raises at BASE, never later or not at all.
- **Holders:** `line.py:750–752, 787–801`; callers unedited: `hierarchy_listing.py:416` (paused
  `arc/v2-own-address` edits :409–420), `measuring.py:91`, `tests/edges/test_spend_outlives.py:382`,
  `test_wiring.py:296`.
- **Probe:** `git grep -c "def bench_under" -- promptpotter` 1 → 0; `git grep -c "bench_under(" -- promptpotter`
  3 (one file) → 0; `git grep -c "session.scoring.scorer" -- promptpotter/application/bench/line.py` 6 → 5.

### 2. A line's passes are one sum; the paired variant holds both readings, both members and the pair [no key]
- **Wrong:** `_Graded` (`line.py:155–159`) holds `selected | None`, `(MemberRows | None, MemberRows | None)` and
  `vs_origin: PairedReading | None`, with "all present exactly when both passes read" true only by `_grade_line`'s
  three returns (:404, :409, :411). `bench_status` (`bench.py:321`) re-derives that from two optional
  `PassOutcome`s, so `read_bench` asserts the two agree (:368–376). `bench_status` assembles its answer through
  `standing: dict[str, Any]` (:386) to feed two constructors.
- **The decision (ledger :310's second root):** the sum is unfiled and built once, in `_grade_line`:
  - a pass read is `read | unread`: the read variant holds its `BenchReading`, so `_PassReading.reading`'s `None`
    arm goes (`_read_pass` :169–200 already returns the two shapes; `_bench_member` :321 loses its `None` for a
    read pass; `read_curve` :284–286 and `graded` :489 read the variant).
  - a line's passes are `paired | unpaired | none banked`: PAIRED holds two read passes, two `MemberRows` and the
    `PairedReading`; UNPAIRED holds what read and what did not.
  - the type `bench_status` discriminates on lives in `domain/bench.py` beside `PassOutcome` (held by these two
    files alone: 8 hits), so nothing is imported downward and no `ladder_edges` or `piece_edges` row rises.
  - `bench_status` takes that sum's outcomes in place of `origin=`/`selected=` and is typed so a line with no
    pair answers `UnreadBench` (two overloads, or the unpaired arm as its own def: the shorter). `read_bench`
    matches on the sum once: the paired arm takes its pair, the other builds the `UnreadPair` off an
    `UnreadBench`. No `assert`, no `cast`, no `type: ignore`. Whether "unpaired yet both outcomes READ" is
    unrepresentable or refused by `UnreadBench`'s own validation is yours to settle: unrepresentable if it costs no
    filed type; say which.
  - `standing: dict[str, Any]` goes if the cut allows it without restating nine keywords twice.
- **Kept, exactly:** `read_bench`'s signature and `LineReading` (`head_to_head.py:471` destructures it and is not
  yours); `PassOutcome`'s place in `domain/` (the domain never imports `MemberRows` or `CellSheet`); every state
  `bench_status` answers today, the held-elsewhere-with-a-pair one included.
- **First, the equality check (in-run, nothing committed: `tests/CLAUDE.md:72` refuses a pinned test):** over
  `bench_status`'s input space (trigger × on-live × bench size × origin none/unread/read × selected
  none/unread/read × run ending), dump each `BenchScore` in the BASE worktree and at the tip and diff: empty.
  Read `tests/CLAUDE.md` before committing any fact; the held-elsewhere-with-a-pair state is the one worth one.
- **Holders:** `bench.py:190–195, 298–399`; `line.py:130–135, 155–200, 284–286, 321–333, 350–411, 469–489`;
  `tests/factories.py:661–680` (the one outside `bench_status(` call; `arc/kind-row` edits that file at :22 and
  :270 only); `tests/edges/test_bench_line.py:156`.
- **Probe:** `git grep -c "isinstance(status, UnreadBench)" -- promptpotter` 1 → 0;
  `git grep -c "vs_origin: PairedReading | None" -- promptpotter/application/bench/line.py` 1 → 0;
  `git grep -c "reading: BenchReading | None"` same file 1 → 0; `git grep -c "MemberRows | None"` same file 3 →
  report it, no target (`LineReading.members` :166 is kept, and an unpaired line still holds one member);
  `git grep -cE "^\s+assert " -- promptpotter/application/bench/line.py` 1 → 0;
  mypy clean on both files; surface ledger `domain_any_maps` falls by one if `standing` goes (BASELINE 52;
  measure it at BASE, I did not run the ledger).

## Owns
`domain/bench.py::{PassOutcome, _BenchStanding, ReadBench, UnreadBench, BenchStatus, bench_status}` (bodies and
signatures; never a filed field); `application/bench/line.py::{_PassReading, _Graded, _read_pass, _bench_member,
read_bench, _grade_line, graded, cycle_bench, bench_under, declare_line_bench}` and `read_curve` :284–286 alone;
`tests/rules/test_bench_line.py`; the facts above.
**Shared files** (siblings start beside you; edit only your defs):
- `tests/factories.py`: yours :661–680; `arc/kind-row` has :22, :270.
- `docs/specs/code-debt-cleanup.md`: your four rows' hunks only, named in each commit body.
- Generated contract files (`webapp/lib/api/types.generated.ts`, the specs, `landing_key.json`,
  `behaviour_keys.json`): expect no diff, never regenerate over one.
**Never touch:** `application/optimizers/**` and potter's package; `domain/pipeline_manifest.py`,
`domain/pipeline_schema.py`; `maintenance/steps.py`, `maintenance/landing*.py` (`landing-proof-reads-its-root`);
`bench/fork.py`; `bench/node_context.py::BenchTarget.transcript` and `_sent`; `runner/entry.py`; `cycle_state.py`;
`evidence/head_to_head.py` and `hierarchy_listing.py` (paused `arc/v2-own-address`); `bench/held_out.py`;
`domain/paired_reading.py`; `domain/records/**`; the store's fold checkpoints (`checkpoint-frames-bounded`); the
draft wire (`draft-wire-nests-its-draft`); `jobs/launcher/**` (`one-start`); `pipeline_resolve.py` (read
`Resolution` as it stands; `merge_outside_run` is `draft-refuses`'); `scripts/gatehouse/**` (`gate-hubs`);
`scripts/offline_run.py`; `scripts/complexity_ledger.py::BASELINE`. **No BASELINE row should rise:** two or three
private `NamedTuple`s raise `package_lines` only if the chain nets positive; if it does, report the row and the
lines' substance and the lander raises it, you never do.

## Proof
- **Per link:** its probe, its facts, `gate.py --changed`, and the three generated diffs empty.
- **At the tip:** the full gate, then `gate.py --against aea1aa00c`: every fingerprint, the estimator, `WORLD` and
  each leg's decisions and LLM requests UNMOVED; `--digests` equal on both sides. Any move is a failed proof.
- **No step:** `landing_key.json` byte-equal; `land-data --dry-run` on a copied BASE home names nothing.
- **Docs, same commit:** ledger :303–306 (closed by link 1; its open half is § Next pass 3, reported as a row to
  file), :199–202, :307–311 and :360–362 (closed by link 2; their filed half is § Next pass 1, one row to file);
  :312–314 stays. `application/CLAUDE.md` and `bench/`'s layer file where either names `bench_under` (0 hits in
  any `*.md` at BASE but the ledger). The roadmap is the orchestrator's: report what :97 should say. No paid run.

## Symptoms (root-fix inside the owned defs, else a row by title; list every one you meet)
- `BenchScore` can file an unread status beside a read `vs_origin` and a priced `cost` (`line.py:377–386` on a
  line `head_to_head.py:471` reads off its live cycle). PLAUSIBLE; a state the type permits and nothing names.
- `bench_status` answers `reads_before` off `selected` and `stop`/`scored`/`expected` off `decided` (:392–395):
  two subjects in one standing, told apart by `subject`.
- `BenchScore._read_holds_both` (:467) and `.graded`'s assert (:477) each restate "READ holds both levels".
- `own_level` (`line.py:342`) names each column once more beside `COLUMN_GRADE` and `OwnLevel`'s fields.
- `live_cycle_run`'s `launch` word (`line.py:728–732`): "selecting" is decided two ways by who asks.
- `entry.py:78` reads `session.scoring.scorer` one line above the door that reads the same resolution.

## Next pass (by def; each names what it moves)
1. **A read bench is a filed sum** [LANDING KEY: `BenchScoredRecord`'s schema, one step in `STEPS` translating
   every filed `bench_scored` line. EVERY BEHAVIOUR KEY: `HELD_OUT`'s paths `status.*`, `origin`, `selected`,
   `vs_origin` re-point in `offline_run.py`. The generated contract and the webapp's four readers
   (`compare/channel-parts.tsx`, `searchpoint/VerifyReading.tsx`, `derivations/candidate-views.ts` and its
   test)]: `BenchScore`'s READ variant holds non-null `origin`, `selected` and its pair, so `_read_holds_both`,
   `.graded`'s assert and `GradedBench` go. Link 2's sum is its constructor's input, kept.
2. **One column row** [LANDING KEY: `OwnLevel` and `BenchReading` are filed in `PassGradedRecord.reading` and
   `BenchScore`; a step; the behaviour keys through `LEVEL`'s paths]: a level keyed by `BenchColumn`, so both
   `getattr`s and `COLUMN_GRADE`'s second spelling in `own_level` go. Holders: `bench.py:142, 171, 185, 481`;
   `line.py:290, 344–345`; `held_out.py:69`; `head_to_head.py:549`.
3. **One resolution reads a line's bench** [may move a leg's decisions: a launch's bound resolution reads today's
   connector and bank, `resolved` the drawn partition's `verifier_graded` and `two_valued_observations`]: prove the
   two scorers' ids equal on every leg, then `declare_line_bench` takes `at` alone.
4. **A bench read off its live cycle** (Symptoms 1): refuse the pair or name the state [served values move].

**Push:** `arc/bench-one-reading`. **Report** (`out/bench-one-reading-report`, ≤400 words): per link the commit and
+added/−deleted; each probe before → after; link 1's identity fact and where `session.scoring` is forced per
caller; link 2's cut (unrepresentable or refused) and the equality table's size; every key and digest unmoved (or
named, with the stop); the three generated diffs; gate and `--against`; surface-ledger rows; Rows closed, Rows to
file (the two open halves in full), Symptoms.
