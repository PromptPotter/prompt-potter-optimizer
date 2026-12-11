# r18c-fates-and-names: the three links r18 did not reach (a why holds no path; workspace names once; the fates)

**This is a resume brief.** Your instruction is `briefs/r18-landing-fates-and-step-proof.md` (same branch), read
whole, with the differences below; where they differ, this file wins. `common.md` binds you as it says there.
**Push** `claim/`, `wip/`, `arc/r18c-fates-and-names` and `out/r18c-fates-and-names-report`; never r18's branches.

**BASE:** `origin/release/next` at claim time; name its sha in the report and pin every `--against` to THAT sha,
never the moving ref. **WAITS ON (run before any edit; a failure stops the chain, reported, nothing built):** r18's
green prefix has landed, each of these exits 0:
- `git grep -q "def landing_key_table" origin/release/next -- scripts/build_specs.py`
- `git grep -q "last_read" origin/release/next -- promptpotter/application/maintenance/migration.py`
- `git grep -q "def write_json" origin/release/next -- promptpotter/application/maintenance/migration.py`
- `! git grep -qE "json\.dumps\(.*indent=2" origin/release/next -- promptpotter/application/maintenance/steps.py`

The key in `landing_key.json` is the `enters` of `STEPS`' last step; your one step leaves THAT key (it may no
longer be `437e5045d3700d5a`: `r05-fork-ask-is-its-start` runs beside you, adds one step and moves the key, and
its link 2 moves potter's behaviour key; if it has landed, you chain after it; if not, the lander re-chains
whichever lands second and re-runs both chains' step facts). You share with r05 only `steps.py`,
`landing_key.json`, `tests/edges/test_landing_steps.py`, the ledger and `gate-readings.md`.

**What r18 built (landed, not yours to redo):** links 1–3 (the key table per row, a stray step error names its
file, `StepTree.write_json`).

**What is struck: link 4 (`step-proof`), whole.** r18 measured its own fifth bound and stopped: the proof adds
≈ 24.8 s of gate against 0.08 s of facts it removes, and nothing in the store maps a revision to its entries. Its
design goes to `r18b`'s design pass. You build no `step-proof`, no caller of `steps_from`/`walk_steps` under
`scripts/` (both defs exist and stay: `migration.py`, `landing.py`), no row in `scripts/gatehouse/graph.py`, no
def in `offline_legs.py`; drop those two files and the root probe "steps proven" from your Owns and your Proof,
and every `step-proof` item from the report. What the r18 brief makes wait on link 4 is void or re-read so:
- "the proof lands before the steps it proves": void. § 7's step is proven by its own facts in
  `tests/edges/test_landing_steps.py`, as r13, r04, r17 and r23 proved theirs.
- § 7 (i) and § Proof wherever they read "link 4's copy" or "a copied base leg home" (r18 brief lines 267, 364):
  read the base home `common.md`'s tip proof builds (`/tmp/hb`), by hand, counts in the report.
- r18 brief lines 311–312 and 363: the check is `git diff <your link-6 commit>..HEAD --
  promptpotter/application/maintenance/landing_key.json` moves `key` and exactly the five `kinds` digests, no member.
- r18 brief lines 335–336 are the lander's; lines 381–385 (step-proof report items) are dropped.
- § 7's cite `ChargeBook.append` names no def: the appends are `self._log.append` in `hold` / `settle` / `grant`
  (`wallet_store.py`); where the brief says measure an append, measure one `settle`.

**Your commits, in this order, one each:**
0. **A stray error names the ledger it came from** [no key]. `steps.py::_mend_ledgers` reads every ledger before
   mending one, so r18's link 2 names the last ledger read, not the failing one. `_mend_ledgers` keeps its first
   pass (the fork graph needs every first line; an unparseable ledger still refuses before any write);
   `mend_chain` reads its ledger again through `tree.lines` at entry and takes its re-pointed cut as an argument.
   Fact, red at base: two ledgers, the first holding a line that lacks a key its mend indexes, refuses with `.path`
   the first. Every existing step fact byte-equal. A mend that reads side files (`_WalkCeilings`) still names
   those: say so in the report. If this is not closed by that one change, stop it there, report why, and go on to 1.
1. **§ 5. A why holds no path** [no key]. Dissolves ledger § R18 "A torn mint's why names its path twice".
2. **§ 6. The two workspace directory names live once** [no key; the key byte-equal]. Dissolves ledger § R18 "The
   two workspace forms are spelled in three files".
3. **§ 7. The fates** [LANDING KEY, one step]. Dissolves the two `roadmap.md` § Forks rows (charges; an account's
   own dataset definitions), both DECIDED 2026-12-11. The operator's decision and the orchestrator's two settled
   readings stand exactly as the r18 brief states them (§ THE OPERATOR DECIDED, § SETTLED BY THE ORCHESTRATOR).

**Root probe you leave (the ledger heading's "probe: none yet" becomes this one, with your count):** fates
decided: `git grep -cE '^    "(charges|grant|dataset definition|dataset framing|dataset origin)": \{' --
docs/specs/data-root.generated.json` prints nothing today (0 hits) → 5.
**The ledger after you:** R18 reads PARTLY, 3 rows: the wait row and the deploy row (r18b's, untouched) and ONE
row you write in rule-8 form, **A step has no generic proof** (Re-test: `git grep -cE "steps_from|walk_steps" --
scripts` prints nothing; say in it that rule 7's "walked twice" is unmet for a `translate=None` step). Link 4's
measured numbers go to `docs/specs/gate-readings.md` as one readings line. No other new row, no new fork.

**No `WORLD`, treatment digest, cell address, decision or request moves, and no behaviour key by your hand.**
`gate.py --against <BASE sha>`: every leg UNMOVED. **No paid call. No wipe.** **Model:** Opus. **FOREGROUND:** never
end your turn on a running background sub-agent or command. A link whose fact you cannot make green stops the
chain on a pushed green prefix (commit 0 excepted, as it says).

**Report:** as `common.md` asks; rows closed (four), the key your step left and the key it enters, lines
+added / −deleted per commit, every symptom met.
