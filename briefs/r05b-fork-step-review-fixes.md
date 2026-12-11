# r05b-fork-step-review-fixes: r05's work, made landable (the step's holes, the missed cuts, the label count)

**This is a resume brief.** r05 built its three links whole on `origin/wip/r05-fork-ask-is-its-start`
(`0cee06b7d`, base `afb85e8d7`) and pushed no arc. An independent review of that diff found the faults below.
Read `briefs/r05-fork-ask-is-its-start.md` whole first (the root, § The wipe, the SETTLED block): it still binds
you; where this file differs, this file wins. `common.md` binds you as it says there.
**Push** `claim/`, `wip/`, `arc/r05b-fork-step-review-fixes` and `out/r05b-fork-step-review-fixes-report`; never
r05's branches.

**BASE: you make it.** Branch at `origin/wip/r05-fork-ask-is-its-start`, then `git merge origin/release/next`
(name both shas in the report). Conflicts: the generated files (`landing_key.json`, `served_contract.py`,
`types.generated.ts`: take either side, regenerate with `scripts/build_specs.py` and `scripts/build_ts_types.py`),
`scripts/complexity_ledger.py`'s `BASELINE` (take release/next's side, then `PYTHONPATH=. python
scripts/complexity_ledger.py --rebaseline`), and, once `r18c-fates-and-names` has landed, `steps.py`'s `STEPS` tail.
**The key:** if `STEPS`' last step on release/next still enters `437e5045d3700d5a`, the regenerated key reads
`531f1b2275052ae2` as r05 left it. If r18c's step is there (it enters `cc3b90fdf4f0effe` on its wip), r05's step
chains AFTER it: it leaves that step's `enters`, the regenerated key is new, and exactly two literals move with it:
`STEPS`' r05 entry (≈ `steps.py`:2223–2224) and `_R05` (`tests/edges/test_landing_steps.py` ≈ :762). Never r23's
sites (≈ `steps.py`:2221, test ≈ :731). A key that is no step's `enters` stops the chain. Commit the merge before
link 1.
**What release/next gained that the step must now use:** `migration.py::translated` turns any error a translator
raises but `StepRefusedError` into a refusal on the file `StepTree.read` read LAST; `StepTree.write_json` is a
step's one JSON document write (the compact pointer write that mirrors `session_pointer._point` stays as it is).
**Fenced (r18c's, running beside you):** `migration.py`, `landing.py`, `steps.py::_mend_ledgers` and `mend_chain`,
`data_root.py`. You edit none of them.
**The ceiling:** `package_lines` may rise for the step: `--rebaseline` in your last commit, the count and the reason
in its body; never hand-edit a row.
**Model:** Opus. **No paid call. No wipe of any real home.** **FOREGROUND:** never end your turn on a running
background sub-agent or command. A link whose fact you cannot make green stops the chain on a pushed green prefix;
links 1–5 are the step and are landable without link 6.

## Links (one commit each, in this order; file:line cites are the wip tip's, find each def by name)

### 1. The step refuses or translates; it never raises [`application/maintenance/steps.py`]
- **A box line with no job** (`_wipe_cycles`, `line["job_id"]` ≈ :2034): `LandingClosed` and `StepPassed`
  (`domain/records/box.py`) carry none. Fact: a home with one wiped fork and both of those lines in `box.jsonl`
  lands, those lines byte-equal. In the same def: `box.jsonl` is parsed twice (≈ :1797, :2029), parse it once.
  The step's in-flight scan stays (a step takes `tree` alone; `land`'s gate is the producer lock and
  `reset.py::live_jobs`, in fenced files).
- **A malformed line names its own file.** Bare indexes (≈ :1788, :1859, :1882, :1901, :1975) raise `KeyError`,
  and every ledger is read up front (≈ :1960), so `translated` would name the last ledger read. Read each ledger
  through `tree` again where it is translated, so the file read last is the one in hand. Fact: two campaigns, the
  first's fork mint lacking a key the step indexes, refuses with `.path` the first's ledger. A malformed ANCESTOR
  `arm` line names the fork's ledger, not the ancestor's: accepted, say so in the report.
- **The wiped bill is said in the columns the book holds** (`used_usd or 0.0` ≈ :1788): `used_usd` is a
  non-optional float, so the `or` is dead; print billed, `rate_priced_usd` and `unpriced_tokens` as the bucket
  holds them, so an unpriced call never reads as $0.
- **Docstring** (≈ :1952): add the SETTLED sentence, a no-filing fork with `config_overrides` alone is translated.
- **The refusal names an act that exists** (≈ :1779 says `delete-campaign`): that is a `CommandKind` row with no
  CLI verb (`application/commands/campaign_acts.py` holds `delete_campaign`). Name the door an operator can take
  (the command kind as the REST/host door spells it, or the webapp's delete), never a CLI spelling no parser takes.

### 2. A wiped rewind leaves its parent ended as a kept take ended it
`_fork_asks_are_starts` drops a wiped rewind's supersede line and its `REBASED` ending (≈ :1943–1947). Case: parent
P paused; wiped rewind F takes it; kept rewind G takes it later and writes no ending because P had ended. After the
step P reads superseded by G yet paused, a state no code path writes. Rule: F's `REBASED` line STAYS where a kept
take follows it with no `run_phase` line between. Fact: that three-cycle home; after the step P's `CYCLE_FACTS` and
index equal those of a home built through the door with G alone, timestamps apart. Not covered, and left as it is:
a producer that held P at F's take and filed its own stop; that stop stays (say so in the docstring).

### 3. A campaign whose root was cut from a wiped fork refuses the landing
`on_top` (≈ :1989) follows `parent` across campaigns, so such a campaign would lose its root while `campaign.json`
stays, and ≈ :2076 would write the pointer with the wrong campaign id. No door mints this shape (`cut_fork` is the
only caller of `parent_address` and always mints a sibling), so it is a refusal, never a wipe: the step refuses
the landing naming that campaign and the fork it stands on, and the act that clears it (delete the downstream
campaign). This overrides the r05 brief's "every cycle whose mint chain passes through" (≈ its line 203) for a
chain that leaves the campaign. Every write follows classification, so the refusal writes nothing. Fact: a
hand-edited home of that shape refuses, bytes untouched.

### 4. The translation is proven on lines the leaving code wrote
`tests/edges/test_landing_steps.py` (≈ :793–812) builds the "old" mints from today's `LaidSpan` with
`optimizer_narrowing: {}`. `_start_as_asked` (≈ :1883–1889) never compares that field, and a real
pick-a-candidate line holds a non-empty one; the overlay is dumped `exclude_unset`, and if the leaving code wrote
unset keys `_typed` (≈ :1848) refuses every value-setting fork. Build a home with `afb85e8d7`'s code (a worktree of
that sha, offline, no paid call): `scripts/offline_run.py` there mints plain rewinds only, so mint the other three
kinds (a pick-a-candidate fork, a fork that sets a param value, a prompt-only fork) through
`tests/world.py::World.fork` at that sha. Commit as the fixture's literal bytes each ledger, `jobs/box.jsonl` and
`.workspace/commands.jsonl`, and prove the step on them: a kept fork's `start` equals what today's door mints for
the same ask, field for field, `optimizer_narrowing` included. Fix what that shows in `_start_as_asked` / `_typed`;
`_typed` and the hand lay restate `LaidSpan`, and `declaration` is read and only null-checked: read it or drop it.
Also here: **the ceiling as a fact** (a wiped fork's bills still count: `campaign_ceiling_held` before == after,
not only book bytes), and **one cheap parity fact per door that mints a fork** (`World.fork` hardcodes
`Door.TERMINAL`; do not re-parametrize module fixtures).

### 5. The cuts r05 missed [−lines]
- `campaign_store.py::_NAMED_MINTS` (≈ :93): the mint already names its parent.
- `docs/specs/roadmap.md`: ≈ :628 still names `OriginSource`; § Forks left to the operator drops the R05 bullet
  (≈ :39–40) and words the wipe as the r05 brief's corrected ASK block.

### 6. An arm's label counts the labels its chain's rewinds displaced [potter's key may move]
`CampaignStore.labels_held` (`campaign_store.py` ≈ :520) counts `.behind`, gated on the parent's current
`superseded_by`: head state that moves. Two duplicates stand, each a fact red at your base:
(a) `resume --from N` re-runs a round in place and the cycle's own earlier walk is not counted;
(c) a parent relaunched while its fork is paused mid-round clears `superseded_by`, and the fork's resume recounts
from 0 (announced C5.4 concludes as C5.1).
Root: the count is the labels displaced at each rewound entry of the chain's fold (`cycle_state.py::_enter`; a
fork's mint already is one, ≈ :627), never `supersede_walk`. It costs no extra scan and leaves an unforked run's
labels as they are. Stays-green fact: a plain mid-round resume keeps its labels. `views/readout.py` ≈ :445 prints
"C2.4/3": the total reads the same count's far end, or drops. `cycle_state.py` is yours for this.
**Not yours: two rewinds of one parent at one round** counting from the parent alone (no pinned moment across
ledgers; `offline_run.py` ≈ :1609 exits on that shape). Say it in the report as the one case left; file no row.
**What may move:** labels are rendered into potter's requests (`potter/dispatch/injections/layer_state.py::
_election_line`, `bundle.py::reelection_roster`), so a request may move by label text alone, on the legs that
rewind in place or fork; then potter's behaviour key and `source_pin` move: regenerate `behaviour_keys.json` once
and report old → new. Any other moved request, cell or decision is a bug. Name each moved leg from `gate.py
--against <the release/next sha you merged>`.

## Proof
`gate.py` full, green but the named label legs under `--against`; both dry runs of r05's report repeated
(BASE offline home `capo/diverged`; the old-shape home), with the counts wiped / translated / refused, and a
second dry run after landing saying nothing to do. § R05 stays deleted, its table row DONE; you file no row.

## Report
As `common.md` asks: per link +added / −deleted under `promptpotter/`; the key the step leaves and enters; potter's
key old → new if it moved; every leg `--against` names; each of this brief's facts by test name; every symptom met.
