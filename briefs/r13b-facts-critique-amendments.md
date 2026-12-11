# r13b-facts-critique-amendments: R13 closes whole, and its one step carries only what was filed

**OVERRIDES (2026-12-11; these win over every line below):**
1. **You FINISH the parent, you do not only amend it.** The parent `arc/r13-facts-filed-once` stopped at links 1
   and 3 of 5. Build its links 2, 4 and 5 as `git show origin/brief/wave-5:briefs/r13-facts-filed-once.md` states
   them, corrected by this brief. The rule below, "you amend a finished chain, you do not finish one", is VOID.
2. **Where the parent appended no step, the first landing-key move here appends its own ONE step**; "extend the
   parent's step" then means "write it".
3. **Push your result to `arc/r13b-facts-critique-amendments`** (the only arc your runner may push), never
   `arc/r13-facts-filed-once-2`. `wip/` and `out/` under your own id as written.
4. The parent's report lists "Link 1 remainder" and reverted attempts: a row is closed here or the chain stops with
   the reason; nothing is filed as a new row.

**BASE:** the tip of `origin/arc/r13-facts-filed-once`. `git fetch origin`; if that head is absent the parent has not
finished: **stop and report, build nothing** (never start from `wip/r13-facts-filed-once`). The parent based on
`8b05fe366`; call that `REL`. **Read first:** `git show origin/out/r13-facts-filed-once-report:report.md`, then
`git log --stat REL..origin/arc/r13-facts-filed-once`.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** NO wipe. A reshape is ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator from the shapes the key it leaves wrote; a file it
cannot translate refuses the landing, named (operator, 12-04). `gate.py --against` takes a revision, no `/tmp/hb`.
**What you are:** an independent critique read the parent's brief against the tree after the parent was already
running. The lander squashes the parent's arc and yours into ONE commit, so a link here may undo or redo what a
parent link built. Every file:line below was read at `d1526bc71` (`REL` plus doc commits); the parent has moved
lines: recount.
**Every link opens on its probe at the arc tip, with three outcomes:** built as the critique found wrong → redo;
not built → build; already at the target → name it in the report and build nothing.
**ROOT (R13, unchanged):** a fact is filed once, on the run that made it, as a record or an archive row field;
every state, served value and stop reason is a fold of what was filed. **Added by the critique, and binding on
every translator:** a step carries what a line FILED. A value no line filed is unknown: never a default, a
recomputed reading, or a reason invented for the line.
**ROWS (ledger titles at `REL`):** § 11 **The lineage subtree re-matches every moved locus per read** (the parent's
brief called it the root's remainder: it is not, link 4) · § 14 **`list_campaigns` drops an unreadable manifest
into a log** (R14's row, held out by a fence that was stale, link 5) · and, re-done where the parent built them
wrong: § 04 **Potter's crown files nothing where its leader's pairing went unread** (link 1), § 11 **Evidence
pairs carry no bank** (link 2), § 11 **Head-to-head re-reads every pair's bench per GET** (link 3).
**WHAT STAYS OPEN OF R13 AFTER YOU:** nothing. A row you cannot close stops the chain with its reason; it is not
reported as a remainder. **If the parent's report shows it stopped before its last link** (a green prefix), stop
and report which links are missing: you amend a finished chain, you do not finish one.
**Keys:** the parent's report names its tip keys. **ONE step still:** you EXTEND the parent's
`Step("9ab505120376e654", <key>, …)` and regenerate the key (`python scripts/build_specs.py`, a fixpoint). You
never append a second step: no home was ever written under the parent's tip key. Potter's key moves again only if
link 1 edits `potter/election.py`; name it old → new. capo, capo-pobb, gepa, levi, the estimator, `WORLD`:
UNMOVED against the parent's tip, or named with the leg and field.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**Model:** Fable.

## Findings this closes (critique `critique-lanes-bc.md` § r13; each re-verified on the tree)
- **A1, holds.** `promptpotter/application/hierarchy_subtree.py:591` `def _outline_cycle` stands at `REL` (the
  parent's brief said 0 hits and made link 5 conditional on it); `_text_ratio` under `lru_cache(maxsize=4096)` at
  :228–229, `_descent` at :265. `arc/v2-own-address` is merged in the base. The "paused files" fence was stale.
- **A2, holds, and goes further than the critique's amendment.** `optimizers/potter/election.py:136` builds
  `pairings` from `measured.vs_reference`; :154 files `deciding_pair=None` unless `pairings[leading]` is a
  `ReadPair`. `Election.vs_reference` (`domain/round.py:70`) is on the SAME record. So the leader's unread
  pairing, with its own state, is already filed; a translator writing `UnreadPair(state=NOT_ASKED)` states "not
  asked" of a pair that was asked and went unread. Unlisted holders: `domain/dashboard_rows.py:518`,
  `views/render/phase.py:131`, `optimizer_contract.py:797`. Also read: `origin.py:89` (`CheckInSeat`) files a
  `Selection` with no pair, and a round with no leader has none, so `| None` cannot narrow.
- **A3, holds.** `git grep -n "dataset_hash=None" -- promptpotter` is 6 lines in 6 files: `evidence/comparison.py:33`,
  `evidence/read.py:508`, `evidence/head_to_head.py:454`, `bench/line.py:425`, `bench/held_out.py:134`,
  `domain/bench.py:53`. The parent's probe counted the first three. `line.py:425` is `_grade_line`'s `RoundPairs`,
  the pair link 3's record files.
- **A4, holds.** `bench/line.py:368` `pair_on_bench(pairs: RoundPairs, a: MemberRows, b: MemberRows, …)`;
  `_grade_line` (:419–428) takes `Stores` and a `Scorer`. `steps.py`'s imports (:14–27) hold no scorer and no
  bench. The parent's brief told the step to file old pairs "through the SAME pure def the writer calls": no such
  def exists.
- **A6, holds.** `infrastructure/store/campaign_store.py:347–366`: `except FileUnreadableError` →
  `logger.warning` → `continue`. Nine callers; one is `initialization/mint.py:326` (r04's file).
- **A5, dropped (moot, not false).** `head_to_head.py:454` does sit inside `_read_alike`, which the parent's link 4
  deletes; the finding is about commit order inside the parent, which the squash erases. Link 2's probe covers it.
- **A7, A8: the lander's, not links.** Restate them in your report's "For the lander" block (below).

## Links (one commit each, in this order)
**Doors:** all five entry points file through `application/runner/` and `scoring/` and read through the same
folds; each link lands below them once. Regenerate types, specs, served values and state after each.

### 1. The crown files its leader's pairing; the translator carries it from the same record [potter's key, named; landing key]
- **Wrong:** the parent's brief had the translator write `UnreadPair(state=NOT_ASKED)` for each filed `None`, and
  narrow `Election.deciding_pair` to non-null "if every selector files a pair". `NOT_ASKED` is an invented reason
  (A2), and not every selector files one.
- **The decision:** potter files `pairings[leading]` whatever its state, and `None` only where it names no leader
  (`election.py:154`). `Election.deciding_pair` (`round.py:73`) KEEPS `| None`: "no pair decided" is the origin
  seat's and a leaderless round's fact; `optimizer_contract.py:797`'s default stays for those. **The translator
  touches exactly the lines the new `election.py:154` would have filed otherwise, no other:** the origin seat
  (`origin.py:89`) files `leading = measured.adopted.key`, ending `adopted`, and no pair, on EVERY campaign, so
  "leader set, pair null" alone would rewrite rounds potter never decided. Name in the report the filed fields
  that say a bar-declaring selector decided the round (candidates: `crowned_on` non-null, `ending` not `adopted`,
  no `reelection`; confirm on a `REL` leg home's lines, potter's and each ranking optimizer's) and key on them.
  For such a round whose `deciding_pair` is null: the step writes that record's own
  `vs_reference[leading]`, byte for byte; where the record holds no pairing for its leader it leaves null and
  COUNTS it (name the count per home; the fold reads that null as "no reading filed", which is what the line
  says). No `NOT_ASKED` is written by any step. If the parent narrowed the type, widen it back; if it wrote
  `NOT_ASKED`, the translator is rewritten (no home holds its output).
- **Holders:** `potter/election.py:154`; `domain/round.py:73`, `:102–106` (`crown` reads the same map: one read);
  `optimizer_contract.py:797`; `domain/dashboard_rows.py:518` (`decided_on` moves null → the unread pair's
  `decided_text` for such rounds: a served-values diff, named; reader `webapp/components/searchpoint/
  RoundFacts.tsx:28–32` shows it for non-crowned endings, so say what a reader now sees);
  `views/render/phase.py:131` (branches on `ReadPair`: say what an unread deciding pair prints);
  `views/render/ansi.py:206` ("on its own draw" goes, as the parent's link had it); the step's translator. Tests
  that hold the old shape, by def: `tests/rules/test_election.py:63, :79`, `tests/edges/test_election.py:29`,
  `tests/edges/test_escalation.py:257`; `tests/journeys/served_leg.py:559` is a helper of r29's and stays
  unedited (it reads a ranked pair: prove it needs none, else it is a cut). `scripts/offline_run.py:1651` (r29's)
  reads the field as optional and needs no edit while `| None` stays: prove it.
- **Probe:** `git grep -c "NOT_ASKED" <tip> -- promptpotter/application/maintenance/steps.py` → 0 ·
  `git grep -c "on its own draw" -- promptpotter/application/views` → 0 · facts: an old-shape potter line with a
  leader, a null `deciding_pair` and an unread `vs_reference[leader]` lands holding that pairing; one with no
  pairing for its leader lands null and is counted; an origin round's line lands byte-equal.

### 2. Every pair names its bank, or says why it is unobserved [no key expected]
- **Wrong:** the parent closed three sites of six (A3). Link 3's record is filed from `bench/line.py:425`'s pair,
  so it would file an unknown bank beside pairs that know theirs.
- **The decision:** one record of a bank, the partition's (`PartitionRecord.dataset_hash`), at every site. A
  survivor is allowed only where the bank is truly unobserved at that site, with its reason in the code's own
  words (`scoring/paired.py:84`: "bank `None` where none is checked"); `domain/bench.py:53` (`bench_split`) takes
  sample keys alone: hand it the bank from its callers or name why a declared split has none.
- **Holders:** the six lines above. `bench/line.py:425` and `bench/held_out.py:134` are yours by def (the files
  are R22's: those constructions alone).
- **Probe:** `git grep -c "dataset_hash=None" -- promptpotter` (6 at `REL`; the parent's count at its tip) → 0,
  or each survivor named with why. A served `CellSet.dataset_hash` that moves from unknown to a bank is named in
  the served-values diff.

### 3. An old pair's "read alike" is translated from what was filed, or reads unread [landing key: the parent's record kind]
- **Wrong:** the parent's link 4 backfills the new record for pairs of passes already banked by calling the
  writer's def in the step. That def needs `Stores` and a `Scorer` (A4): a step that calls it recomputes a
  measurement, which no step may.
- **Verdict first, in the report's first line for this link.** List what the two origin bench passes FILED on
  their ledgers (`PassGradedRecord` `records/passes.py:80`, `SampleScoredRecord.result` :57–65,
  `FoldBasisRecord` :111, `PartitionRecord`). **(a)** If the paired reading is a function of those lines alone
  (both passes' graded cells and the basis they were graded under are filed; no scorer, no archive read, no
  `Stores`), the step translates it through ONE pure def in `domain/` that the writer also calls, pinned by a fact
  on the bytes it files. **(b)** If any input is not on the ledger, the step files NOTHING for old pairs and the
  read says unread. No step imports a scorer, `Stores`, `bench/line.py` or `scoring/paired.py`'s reader; no
  second writer files it later "on first read" (that is the per-GET read again).
- **The read is three-valued.** `_read_alike` (`head_to_head.py:448–457` at `REL`) returns `True` for a missing
  origin and for an unread gap: "alike" stood in for "unknown". The fact's reader says apart, alike or unread;
  `_read_apart`'s guards and the agreement reference (:349–352) say what unread does to each, and the served row
  shows it. Name the served change and, on the offline home, how many pairs read unread after the landing.
- **Holders:** `evidence/head_to_head.py` (`_read_apart` :409–415, `_read_alike` :448–457, the reference
  :349–352, as the parent left them); the parent's record kind in `records/passes.py` and its writer; the step's
  translator and its fact; the head-to-head served row and its webapp reader if "unread" is new there.
- **Also:** measure `steps.py`'s cold import before and after (`land_at_entry` imports it at every process entry;
  the host door's 2 s fact).
- **Probe:** `git grep -cE "import.*(Scorer|Stores|bench\.line)" -- promptpotter/application/maintenance/steps.py`
  → 0 · the GET calls `pair_on_bench` 0 times (the parent's spy) · a fact: an old home's pair with no filed
  reading serves unread, never alike.

### 4. A candidate's gene sources are filed once (the parent's link 5, unconditional)
- **Wrong:** `hierarchy_subtree.py::_descent` (:265) matches each candidate's moved loci against every earlier
  candidate's by `SequenceMatcher` per read, behind `_text_ratio`'s `lru_cache` (:228–229). The parent's brief
  built this only if `_outline_cycle` stood at its base and said it did not; it does (A1). If the parent built
  it, check it against this link; if it reported a remainder, build it.
- **The decision:** as the parent's link 5: a record kind beside `ArmActRecord` (`records/lineage.py:179`), filed
  when the arm is proposed, by the one matcher; `_descent` reads it; filing sits in no member package (no
  behaviour key). **Old arms, by link 3's rule:** the matcher's inputs are the individuals' filed loci and
  `measured_before`'s order. If the sources are a pure function of ledger lines (one def in `domain/`, stdlib
  only, the writer's own), the step files them through it, pinned by a fact; if the answer depends on anything a
  line does not hold (a read's reach, a fork's chain resolved through `Stores`), old arms file nothing and the
  subtree says their sources are unread. Never a matcher left in the reader for old arms.
- **Holders:** `hierarchy_subtree.py:228–300` (`_text_ratio`, `_similarity`, `_length_bound`, `_descents`,
  `_descent`); `domain/records/lineage.py`; the proposal's filing site; the step; `domain/hierarchy.py` and the
  webapp's lineage readers if the served shape gains "unread".
- **Probe:** `git grep -c "lru_cache" -- promptpotter/application/hierarchy_subtree.py` 2 → 0 · the subtree read
  builds no `SequenceMatcher` (a spy, counted before).

### 5. An unreadable manifest is a row of the listing (R14's row)
- **Wrong:** `campaign_store.py:347–366` logs and skips: the account holds a campaign no surface reports. The row
  says "the survey has a typed unreadable row"; the planner found none by name in `hierarchy_listing.py`,
  `origin_listing.py` or `domain/hierarchy.py`: find it or say it does not exist.
- **The decision:** ONE walk over the account's campaign ids yields each as readable or unreadable, typed (the
  `FileUnreadableError` it raised, by path and reason). The listings (`hierarchy_listing.py:561`,
  `hierarchy_subtree.py:563`, `origin_listing.py:61`) serve the unreadable ones as rows, on their existing
  channel, so CLI, REST and webapp show the same row. For each other caller (`evidence/read.py:189`,
  `head_to_head_price.py:96`, `intelligence/earned_blocks.py:26`, `maintenance/storage_report.py:136`,
  `initialization/mint.py:326`) state in the report what it answers when a campaign is unreadable: a sum or a
  decision over "every campaign" that silently loses one is a number not measured; in a free file it says partial
  or refuses, named. No `logger.warning` stands in for the row.
- **Fence:** `mint.py` is r04's: shape the read so line :326 needs no edit. If its answer is wrong without one,
  that holder is the row's open half, named with the one line, for the lander to fold after r04.
- **Probe:** `git grep -c "logger.warning" -- promptpotter/infrastructure/store/campaign_store.py` before → one
  fewer · the row's Re-test as a fact: a campaign with a corrupt manifest appears in the listing as unreadable.

## The step (the parent's one, extended)
- Still `Step("9ab505120376e654", <regenerated key>, …)`. Pure: `StepTree` alone; line edits keep an operator's
  bytes; an untranslatable line raises `StepRefusedError` on its file.
- **Walks twice:** for EACH shape it now translates (the parent's, and links 1, 3, 4 here), a `REL` leg home
  walked twice is byte-equal to walked once (`tests/edges/test_landing_steps.py`, red before the translator).
- **`land-data --dry-run` on an old-shape home:** on a copy of a `REL` leg home, and on one you build to hold: a
  round with a leader, a null crown and an unread pairing; one with no pairing for its leader; two banked origin
  bench passes; an arm with a donor. Paste both outputs. The lander runs it on the desk's real home.

## Owns / Never touch
**Owns:** the parent's Owns and Shared files (its brief, `git show
origin/brief/wave-5:briefs/r13-facts-filed-once.md`), plus: `application/hierarchy_subtree.py`,
`hierarchy_listing.py`, `origin_listing.py`, `domain/hierarchy.py`, and, where link 4 or 5's served shape reaches
them, webapp `components/compare/*`, `ui/states.tsx`, `lib/state/*` (the `arc/v2-own-address` fence on all of
these is struck, with "keep off that hunk" in `head_to_head.py`); `domain/dashboard_rows.py:518`; `views/render/phase.py:131`;
`optimizer_contract.py:797`; `bench/line.py:425` and `bench/held_out.py:134` (those constructions);
`domain/bench.py:53`; `infrastructure/store/campaign_store.py::list_campaigns` and its callers in free files;
the test lines named in link 1; the ledger rows above.
**Never touch:** the parent's Never touch stands, less the struck fence. Chains running abreast: r04: `initialization/stages.py`, `open_cycle.py`, `mint.py`,
`jobs/launcher/`, `runner/entry.py`, `command_*`, `application/commands/`, `jobs/registry.py`. r29:
`scripts/offline_world.py`, `scripts/offline_run.py`, `tests/world.py`, every test helper, fixture and
`conftest.py`. r30: `scripts/gatehouse/`. r23: `application/pipeline_resolve.py`, `preflight.py`, `free_tier.py`,
`views/measurement_log.py`; in `domain/dashboard_fold.py` its `:181, :250`; `records/run_wiring.py:84`.
A holder outside Owns is cut, one line; three cuts stop the chain.

## Proof
- Per link: its probes; `gate.py --changed`; `gate.py --against <parent tip> --only equals-main` naming each
  moved leg and field.
- At the tip, on the COMBINED arc: the full gate green; `gate.py --against 8b05fe366 --derived` (the
  release/next base): per optimizer decisions, requests and derived files UNMOVED or named with the link, the
  parent's or yours; `behaviour_keys.json` and `landing_key.json` fixpoints; no surface-ledger row raised unsaid.
- The step: § The step's proofs.
- A fact you add holds on Windows (no symlink, no rename under an open handle, no mtime as version).

## Push / Report
**Push:** `HEAD:refs/heads/wip/r13b-facts-critique-amendments` after EVERY link (and a `wip:` commit every
~30 minutes mid-link); at the end `HEAD:refs/heads/arc/r13-facts-filed-once-2`, then the report to
`out/r13b-facts-critique-amendments-report` (`report.md`, ≤300 words): per link, the probe's outcome at the
parent's tip (wrong / absent / already right), +added/−deleted, probe before → after; link 3's verdict (a) or
(b) and the count of pairs that read unread; link 4's verdict; link 1's count of nulls left; keys: landing old →
new, potter old → new, the rest UNMOVED or named; the twice-walk and both dry-run outputs; rows closed (bold
titles); gate and `--against`. **"For the lander" block (not counted):** A7: r13, r23 (link 5) and r04
(`records/box.py:87`) each leave `9ab505120376e654`; once re-chained a step reads homes its PREDECESSOR's tip
wrote, so each step's twice-walk and dry run are re-run on a leg home of the key it finally leaves; same-file
merges by hand: `domain/dashboard_fold.py`, `records/run_wiring.py:84`, `records/box.py`. A8: doc holders
`.claude/skills/potter-run/SKILL.md:64–65` (`dominant_node`, a health field the parent's link 2 may have made
derived); `.claude/digest.py:178, :181` reads a provider's `finish_reason`, not `StepUsage`'s: no edit expected. Tests of r29's you
edited, by line.
