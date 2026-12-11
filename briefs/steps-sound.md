# steps-sound: tonight's landing steps translate every shape a long-lived home holds, and walk twice

**BASE:** `origin/release/next` = `a9ba1b3a6`. `common.md` binds you; where it differs, this brief wins.
**Keys:** potter `e843554d9d68b483` and every behaviour key must NOT move (a paid re-seat runs at potter's key);
landing key `9ab505120376e654` must NOT move (a translator's body is not hashed: verify with
`scripts/build_specs.py`, a fixpoint). No new `Step`; you edit the translators of steps already in `STEPS`.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**The rule (operator, 12-04):** a step is a pure translator from EVERY shape the key it leaves wrote; a file it
cannot translate refuses the landing, named; never a wipe; comments and line endings of an operator's yaml kept.

## Why
A read-only review of tonight's 23 commits (`git show origin/brief/wave-5:briefs/steps-sound-findings.md`: READ IT
FIRST, it holds file:line for each finding) found that three of the steps landed tonight are proven only on an
offline leg's home. One sibling already failed on a real home (the job-workspace step refused old inner-tree names;
fixed at BASE). Each finding below is a claim from a static read: **prove it red with a fact before you fix it; if
it does not reproduce, say so in the report and drop the link.**

## Links (one commit each)
### 1. `_window_c` translates an install's potter manifest shadow
- Claim: window-c made `epsilon_stop` → `stops_on` and added required `pool_parent` on potter's knob models,
  unknown keys forbidden; `_window_c` (`steps.py` ~:1329–1342) translates campaigns, commands, drafts and ledgers
  but not `<home>/optimizers/*/pipeline.yaml` (a SURVIVOR row), so a home holding a potter shadow written before
  `8a8925e17` is refused by the proof (`landing.py` ~:478, :294).
- The decision: the step translates the shadow by LINE edits in `steps.py::_naming_members`' manner (never a yaml
  re-dump): the renamed key in place, the added knob at its shipped default, a shape it cannot prove refused by
  path. One row-line walker the manifest translators share, if that is fewer lines to read than three walkers
  (ledger § 02 "Two step translators each walk a manifest's rows line by line": close it if you do).
- Fact: a commented CRLF potter shadow as `529c5856a`'s code wrote it (build it from
  `git show 529c5856a:promptpotter/assets/optimizers/potter/pipeline.yaml`) lands byte-equal to its translation and
  selects; `_window_c` gets its own facts for each thing it translates (finding 4: today only a `rounds=0` walk).
### 2. The key-window-2 step walks twice
- Claim: a kill mid-step re-runs it: `member:` lines are doubled (yaml keeps the last key, so the guard at
  ~:1452 passes) and already-carried fork mints refuse at ~:1518.
- The decision: each translator reads the state it leaves as done (a row that names its member, a gate that
  declares its bar, a mint that holds `from_candidate`), so a second walk writes nothing and refuses nothing.
- Fact: the step's home walked twice is byte-equal to walked once, for each of its three translators.
### 3. The gate translator takes every shape the old key read
- Claim: `_declaring_the_bar` (~:1462) refuses a `minibatch_gate` row with no `config` key and `config: {}  # note`.
- The decision: both are translated (the block opened under the row, the comment kept); what the old key could
  not load still refuses.
- Fact: each form lands and selects.
### 4. A past round crowned on `sign_test` reads as it was filed
- Claim: after the landing such a round reads ADVANCED while its filed stall says otherwise (`steps.py` ~:1286,
  `domain/round_ending.py` ~:133); overlay-only, shipped potter crowns on `paired_point`.
- Verdict first: reproduce on a filed line. If true, the translator carries what the line filed; if the reading is
  right and the claim wrong, say why and build nothing.

## Proof
- Each fact red at BASE, green at the tip (name the ones that did not reproduce).
- Full gate green; `gate.py --against a9ba1b3a6`: every key, digest, request and decision UNMOVED;
  `landing_key.json` and every generated file unchanged.
- `land-data --dry-run` on copied homes: an offline leg's, and one you build to hold every old shape above.
  The lander runs it on the desk's real home.

## Owns / Never touch
Owns: `application/maintenance/steps.py` (the translators named above and one shared walker), their facts in
`tests/edges/test_landing_steps.py`, the ledger rows you close or file. Never: a model, a knob, a default,
`STEPS`' key values, `landing.py`'s proof, anything under `optimizers/`. A sibling chain `served-code-rows` owns
`shared/errors.py` and its callers.

## Symptoms / Next pass
List what you see and do not fix. Next pass: the review's "steps re-dump JSON in other bytes than the store".

**Push:** `arc/steps-sound`. **Report** (`out/steps-sound-report`, ≤400 words): per claim reproduced or not, the
fact, the fix; keys unmoved; gate; the dry-run lines.
