# h15b-capped-strict-electors: a HOLDOUT change: levi and gepa get capped legs, one with a cap landed after a round's last arm

## House rules
**Model: Sonnet.** **BASE: `7125a58db`**, the release/next tip after r15a landed (r15a touched no file this chain names). Every `file:line` below was read at
`7125a58db`: recount each at your base. `briefs/common.md` binds you; where it differs, this brief wins.
**It differs, and this is the whole point of the chain:** you ARE the holdout's author (`tests/CLAUDE.md` § The holdout:
"A new or changed scenario or invariant is its own change, briefed, written and reviewed apart from the code it
judges"). You write the judge, never the code: **no file under `promptpotter/`, `webapp/` or `examples/` is edited**. A
later chain (r15b) changes the code these legs judge; it is not yours and you do not anticipate it. You file NO ledger
row; what you cannot build stops the link on a pushed green prefix and is said in the report.
**NOT LANDED:** `git log --oneline --grep "h15b" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h15b-capped-strict-electors 7125a58db`; if
`origin/wip/h15b-capped-strict-electors` exists, continue from it (common.md § successor).
**WAITS-ON (content checks on your base; a false one stops you, saying which):**
- r15a landed: `git log --oneline --grep "r15a" origin/release/next` prints its landing commit.
- `git grep -nw "CAPPED_AFTER_ARMS\|STRICT_ELECTORS" -- scripts tests docs` prints nothing.
- **No landing key moves and no existing leg moves:** `landing_key.json` at your tip equals your base's; at the tip
  `gate.py --py --web --against 7125a58db` reads every existing leg's decisions and requests UNMOVED (the new legs read
  "no base").

**ROOT (R15):** a stop is declared at one door and owns its cut (ledger § R15). This chain closes no row: it builds the
judge R15's two remaining rows are proven by, **A pass's kept cut has two keep inputs** and **A spend halt after a round's
arms are measured closes no election**, so the code chain after it meets a judge it did not write.
**FILE SET (no other file):** `scripts/offline_run.py` (`leg_table`'s rows, the constants beside `CAPPED`, the new act
for link 2 and `run_one`'s argument for it), `docs/developer/offline-run.md` (one table row per new directory beside
`potter/capped/`). **`tests/journeys/served_leg.py` is NOT edited:** `conftest.py::otherwise_than_filed` reads EVERY data
root every leg filed through EVERY `INVARIANTS` rule; a row's `legs` tuple names, by `(entry kind, directory)` and never by
optimizer, only the feeders the vacuity check needs, and `(FULL, CAPPED)` and potter's other rows already feed it. So a
new leg is judged by every rule the moment it builds, whatever a row says, and a leg cannot be left out of a rule.
Chains running beside you: r20b edits `scripts/offline_run.py` at its `bench_choice(` call sites and the dataset tier
line only (a changed call, not a leg); keep your edits to the defs named here, and on a conflict at the lander's merge
yours keep their rows.

## Link 1 · The strict electors' capped legs
**Wrong (at base):** no leg caps levi or gepa: the one `CAPPED` row is `Leg("potter", CAPPED, capped, ...)`
(`scripts/offline_run.py:2725` at `7125a58db`, built in `potter_legs` after `if not potter: return table`; its knobs
are `capped`, `:2708`), so no leg proves what a strict elector does with a cut. `Selector.elects_partial` is `False` for
exactly gepa (`optimizers/gepa/members.py:216`) and levi (`levi/members.py:336`), `True` for potter and capo.
**The decision:** `capping` (`:855`) reaches any optimizer's walk: it reads `backend.sent`, `current_round()`, the leg's
ledger and `require_spend_book`, never a potter name; `run_one` (`:612`) takes `--cap-in-walk` (sets `backend.lag`,
`:674`; installs `capping`, `:686`) and `--cell-usd` (`:667`) for every optimizer, and `leg_flags` derives each flag from
`run_one`'s signature. `--press`, `warmly` (`leg_table`'s `--hardness=` tuple, `:2650`) and `pause_after` are all names in
`leg_table`'s own scope, so the levi and gepa rows pass exactly potter's knobs, none potter-only. In `leg_table`'s
per-`name` loop (`:2653`), `if potter and name in STRICT_ELECTORS` (a new tuple `("levi", "gepa")` beside `CAPPED`,
`:284`; `potter` is `leg_table`'s own bool, rounds past the one the pause legs pause at, the gate that keeps potter's
capped row out of a one-round run), append `Leg(name, CAPPED, (*warmly, "--press", f"--cell-usd={CELL_USD}",
f"--cap-in-walk={pause_after + 1}"), "a cap lowered under calls out")`. The cap lands inside a walk of round 2. Whether
`capping`'s trigger (two or more cells out, round 2's walk banked as a `round_proposed` line) fires on levi's and gepa's
walks is read off the built leg, not assumed: a leg that ends with no stop is a finding, reported.
**Holders:** `git grep -nw "CAPPED" -- scripts tests docs` at your base: `offline_run.py:284` (def) and `:2725` (the row);
`served_leg.py:22,877,879,897,900` (import, `_PRESSED`, `_BILLED`, the `stop_as_declared` row, the
`served_cap_is_its_books_count` row: all `(FULL, CAPPED)`, which names the directory `capped` of any optimizer, so
levi's and gepa's legs fall under them with no edit); `tests/journeys/test_spend.py:8,25` (reads `legs("potter",
CAPPED)` alone; NOT edited).
**Proof:** `Leg(name, CAPPED` rows 1 -> 3 in `offline_run.py`; both legs build, and every `INVARIANTS` rule reads green on
their data roots at your base. No rule in `served_leg.py` reads "a round entered is closed", so an unelected round is no
red there; read `stop_as_declared` (it compares the served stop with the ledger's last `run_phase`), `closed_as_lined`,
`read_within_draw`, `round_bills_as_filed`, `arm_bills_as_filed` and `served_cap_is_its_books_count` before building.
A rule that reads RED on a new leg is a finding about the code or the leg, never an edit to the rule: a row cannot
exclude a leg, so REMOVE that leg's `Leg(...)` row from the table, push the green prefix, and report the rule, the leg
and the line it said, verbatim. The lander decides.

## Link 2 · A cap landed just after a round's last arm is measured
**Wrong (at base):** no knob lands a cap between a round's last arm being measured and its election, the moment the row
**A spend halt after a round's arms are measured closes no election** describes (a levi run halted on its cap after all
of round 2's arms were measured filed no SELECTED or HELD line).
**What the ledger says (read at `7125a58db`, `domain/records/rounds.py`):** `round_entered` (`:24`) carries only `round`
and `rewound`: it names no arm. A round's arms are its `arm` lines (`ArmRecord`, `:134`: `round`, `arm` = ArmKey,
`state`): `announce_population` (`runner/round.py:304`) files one `proposed` `arm` line per panel arm at propose exit,
before any cell; a later `arm` line of the same key (`measuring`, then `cut` or `measured`) replaces it, LAST wins. Its
`state.state` is `proposed|measuring|cut|measured` and `state.role` a `MeasurementRole` (`panel` for an arm the election
reads; `adopted` is a reference arm `measure.py:278` announces beside them, left out). A round's arms are decided when
the last `arm` line of each key whose `state.role == "panel"` has `state.state` in `("cut", "measured")`. The ledger can
tell, so this link does not stop on that.
**The decision:** `CAPPED_AFTER_ARMS = "capped-after-arms"` beside `CAPPED`. A new act `capping_after_arms(stores,
backend, workspace, round_num)` beside `capping` (`:855`), installed by a new `run_one` argument `cap_after_arms: int |
None = None` in the `acts` list (`:686`); `leg_flags` makes `--cap-after-arms` itself, so only `run_one`'s docstring
names it. At each answer in round `at == round_num` it reads `leg_ledger(workspace)`; once the ledger holds at least one
panel arm of round `at` and every one is decided as above, and it has not yet fired, it lowers the cap once with
`_pressed(stores, ChangeRunLimitsPayload(**_run_hop(stores).model_dump(), budget=Budget(usd=counted)))`, `counted =
require_spend_book("a lowered cap").count().counted.usd_amount`, as `capping` does (`:873-877`), with no cells more: the
next hold or boundary check reads a spent cap. That is "the first answer after the last arm is decided". If the run
reaches round `round_num`'s election with no answer after the last arm decided (a before-answer hook has no moment
between the last arm and its election), the act never fires: it sets a flag and `run_one` raises `SystemExit("offline run:
the cap never landed after round N's arms")` when it stayed unset, so a silent no-op never reads green. **If that is what
the first build does for levi, STOP this link** on the pushed green link-1 prefix and report it: the cap would then need a
hook inside the engine (between `drive_pass` and `select`), which this holdout cannot add.
Add `Leg(name, CAPPED_AFTER_ARMS, (*warmly, "--press", f"--cell-usd={CELL_USD}", f"--cap-after-arms={pause_after + 1}"),
"a cap landed after a round's last arm is measured")` beside link 1's row, under the same `if potter and name in
STRICT_ELECTORS`. No `served_leg.py` row: every rule already reads its data root.
**What the leg says at base is the finding, not a failure:** read its ledger for round 2 and report whether a
`round_closed` line is filed for it and its `election.ending` (`RoundEnding`, `domain/round_ending.py:18`: adopted,
crowned, moved, held; a held ending is built at `optimizer_contract.py:942`, a moved or held one at
`optimizers/potter/election.py:111`), quoting the lines. Either answer is a correct holdout; r15b reads it.
**Proof:** the cap lands where the knob says: print, from the leg's ledger, the round's last `arm` line (key, state) and the
`run_phase` line with a `stop_reason` after it, in file order.

## Report
First line, a checklist, each `yes` / `NO: why`: [link 1 legs build] [link 1 invariants green: every INVARIANTS rule on both new legs' roots] [link 2 knob lands after the
last arm] [link 2 round_closed filed: yes/no, quoted] [every existing leg UNMOVED] [landing key unmoved] [nothing under
promptpotter/ webapp/ examples/ and no `tests/journeys` file edited: `git diff --stat 7125a58db HEAD -- promptpotter webapp examples tests` empty]. Then each
new leg's build seconds from the gate's own per-leg wall (`Walls`, `offline_run.py`'s `_wall_name`; `gate-readings.md` states no
per-leg figure for `potter/capped`, so measure it at the same run), and `git diff
--shortstat 7125a58db HEAD` as +added/-deleted.
