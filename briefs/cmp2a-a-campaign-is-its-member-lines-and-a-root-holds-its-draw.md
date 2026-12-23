# cmp2a: a campaign is its roots' records, a root holds its draw, and one function says what is controlled

**ROOT** (the operator's ruling, 12-23: "why can we not just have 2 campaigns started separately and then turn them
into one … it's just all trees"; the report files it as the ledger's next root in `docs/specs/code-debt-cleanup.md`):
**a root is a tree with its own directory, declaration, fence and draw. A campaign is the roots filed under one
name. Roots never share a directory, so joining, leaving and copying move no file and no measured row.** This chain
builds the record and the reading; cmp2b builds the two writers on it; cmp2c dissolves the head-to-head command.
The root closes when the rename chain (`campaign_id` names a root's tree) lands; the report files that row under it.

**Words (binding, in every type, filed field, served field, docstring and print you write):** **campaign** (the name
and its roots), **root** (one tree), **draw**, **start**, **edit**. Never "group", "replicate" or "seat", and no
type or field says "member" (below, "a member line" is plain English for a `CampaignRootRecord`); "arm" only
for a round's candidate; "head-to-head" only in names this chain does not own (the command and its payloads stand
until cmp2c; the module `head_to_head.py` is the rename chain's). `Compare` stays as the purpose fence. Set-and-member
nouns fall 7 → 3 across the three chains; here `Group`, `Arm`, replicate and seat-as-purpose go.

**Rows it dissolves** (none is in the ledger; the report files each under the root, closed):
1. **Membership is in a root's id** (`Compare.arm` is in `config_map.py::measured_address`), so nothing joins or leaves.
2. **Alike is checked twice, by two lists** (`mint.py::_refuse_off_record`, `head_to_head.py::pair_guard`); neither
   covers the ruler version, `bench_trigger`, the evaluator or the draws.
3. **A replicate is numbered by counting members** (`mint.py::_numbered`), and an unfenced root has no draw.
4. **Two origins under one optimizer are one side** (`head_to_head.py::_contrasts` groups by treatment alone).
5. **A search fact apart reads `differs`** and silences the verdict (budget, defaults, optimizer models, a steer).

**Two links [1: L, P, SC · 2: P, SC]; each is green alone, with the judge hunks named in it.** Model: Opus. Chain id
`cmp2a`. Push only `wip/cmp2a` (a `wip:` commit about every 20 minutes), `arc/cmp2a`, `out/cmp2a-report`. No paid
call, no xdist, no WSL gate. **BASE:** `origin/land/b2` (the lead's merged tree of b2 on e1), after a fresh fetch;
record the sha. Its last `Step` goes to `b4a64a69a794c846`; your step chains from there and **the lander re-chains
it** on whatever tail has landed, so a shared steps tail, generated file, `BASELINE` or `CHANGELOG` is no wait.
Every guard below was run on that merged tree: **cite defs, and recount at your base.**

**FILE SET, by def** (any other file is a cut; `P/` is `promptpotter/`):
- **Link 1:** `P/domain/campaign.py` (`Group`, `Arm`, `Compare`, `run_clamp`, `Campaign`, `DeterminismClamp.seed`'s
  description, `RunDeclaration.purpose`'s comment, the module docstring); `domain/command_events.py`
  (`CampaignRootRecord`, `CommandLogRow`); `infrastructure/store/{command_log.py::_State.feed,
  campaign_store.py::{load_group, hold_group, declare_group}, layout.py::{group_path, GROUPS_DIR}}`;
  `infrastructure/data_root.py` (the `groups/*.json` row); `domain/records/money.py::Hold.group`;
  `application/initialization/{mint.py, scoring_scope.py::run_memory}`; `application/bench/cycle.py::Cycle.rng`;
  `application/bench/node_context.py` (its one `run_clamp(…, session.purpose)` call, nothing else);
  `application/command_reading.py` (`campaign_roots`, new, beside `refused_arms`); `application/{hierarchy_listing.py
  ::_campaign_tags, preflight.py, head_to_head_price.py}` and `application/views/render/answers.py`, each for its
  read of `purpose.arm`; `application/evidence/head_to_head.py::{_declared, _joins}`; `application/maintenance/
  steps.py` (one tail step); `docs/architecture.md` (§ Five entities), `docs/decisions.md` § 0009,
  `docs/operations/persistence-and-state.md`, `infrastructure/store/CLAUDE.md`.
  `webapp/lib/api/reads.ts` and any component reading the served guard's id or the listing's `arm` tag (recount:
  `git grep -nE "head_to_head_id|kind.*arm" -- webapp/components webapp/lib`, less generated files).
  **Judge and rules hunks, each named in the commit body:** `scripts/offline_run.py::run_controlled`;
  `tests/journeys/served_leg.py` (the `standing_arms` import and `a_refused_arm_reads_by_its_key`);
  `tests/rules/test_campaign.py`; one committed step home under `tests/edges/step_homes/`.
- **Link 2:** `head_to_head.py` (`GuardState`, `GuardDifference`, `GUARD_DIFFERENCE_INFO`, `PairGuard`,
  `pair_guard`, `_contrasts`, `_origins_read`); `mint.py::_refuse_off_record`; `webapp/components/searchpoint/
  {HeadToHeadVerdict.tsx, GuardBadge.tsx}` (the guard's line, `uncontrolled_on`); `docs/methods/
  verdict-resolution.md`. **Judge and rules hunks:**
  `scripts/offline_run.py::head_to_head_read`; `tests/rules/test_paired_reading.py::
  test_a_pair_differs_on_exactly_what_its_members_ran_apart_on`.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function, no designed red.** Proof is the probes, the printed throwaways, `gate.py --changed` per
   link, and at the tip `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **The judge hunks are the ones this brief names, as worded here** (the lead's ruling: each link is green alone).
   Any other judge or rules edit stops the link. You add no scenario and no leg.
3. **The `head-to-head` command, its payloads, its verb, its price read and its check-in step stand unchanged** on
   all five entry points and the check-in. Each link's proof prints one comparison asked through each.
4. **`Optimize`'s dump, `measured_address` under it, and every treatment digest stay byte-equal.** A move is a stop.
5. **One pure tail `Step`.** A file it cannot translate refuses the landing, named. No lander file
   (`CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report).
6. A link is one commit naming `cmp2a link N`; the co-author line names your model.

**NOT LANDED:** `git grep -c "^    arm: Arm$" origin/release/next -- promptpotter/domain/campaign.py` prints 1.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| the base holds e1 (an optimizer elects on a named part) | `git grep -c "DisplayMetric" <BASE> -- promptpotter/domain/arm_reading.py` | nothing |
| the base holds b2 (a judge is a part that sends): its tail | `git grep -c "b4a64a69a794c846" <BASE> -- promptpotter/infrastructure/landing_key.json promptpotter/application/maintenance/steps.py` | 1 and 1 (the key, and the last `Step`'s to-key) |
| `run_clamp`'s callers | `git grep -c "run_clamp(" <BASE> -- promptpotter tests` | `bench/node_context.py` 1, `domain/campaign.py` 1, `tests/rules/test_campaign.py` 2 |
| the record's holders | `git grep -cE "load_group\|group_path\|class Group\b\|hold_group\|declare_group" <BASE> -- promptpotter` | `head_to_head.py` 1, `mint.py` 5, `scoring_scope.py` 1, `campaign.py` 1, `campaign_store.py` 8, `layout.py` 1 |
| the arm's readers | `git grep -cE "purpose\.arm\b\|arm\.head_to_head_id\|arm\.replicate\|Compare\(arm" <BASE> -- promptpotter` | nine files: `bench/cycle.py` 1, `head_to_head.py` 2, `head_to_head_price.py` 1, `hierarchy_listing.py` 3, `mint.py` 5, `scoring_scope.py` 2, `preflight.py` 1, `answers.py` 1, `campaign.py` 1 |
| every holder, outside the package, of what the links delete or rename | `git grep -lE "hold_group\|load_group\|declare_group\|standing_arms\|_numbered\|_refuse_off_record\|group_path\|run_clamp\(\|guard\.head_to_head_id\|differs_on\|GuardDifference\|GuardState" <BASE> -- tests scripts webapp/components webapp/lib` less generated files | `scripts/offline_run.py`, `tests/journeys/{served_leg.py, test_straight.py}`, `tests/rules/{test_campaign.py, test_paired_reading.py}`, `webapp/components/searchpoint/GuardBadge.tsx`; one more is a stop |
| a purpose is embedded in manifests alone | `git grep -l '"head_to_head_id"' <BASE> -- tests/edges/step_homes` | the two `campaign.json` of the next row, no `export.json`, ledger or box line |
| the draw's one seed line | `git grep -c 'seed = f"{seed}:{purpose.arm.replicate}"' <BASE> -- promptpotter/application/bench/cycle.py` | 1 |
| the purpose feeds one id and no key | `git grep -c "measured_address" <BASE> -- promptpotter` | `config_map.py` 1, `mint.py` 2 |
| the log's row kinds | `git grep -c "CommandRecord \| CommandAckRecord \| CommandLanded" <BASE> -- promptpotter/domain/command_events.py` | 1 |
| the filed arms | `git grep -l '"arm"' <BASE> -- 'tests/edges/step_homes/**/campaign.json'` | homes `2a9d18bc048cc5b8`, `b0e83590be3fab42`, one manifest each |
| the step homes' `groups/` files | `git ls-tree -r --name-only <BASE> -- tests/edges/step_homes \| grep "/groups/"` | none when planned; each one found at your base is translated, never a stop |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key`; `behaviour_keys.json` | as printed |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Symptoms at BASE
1. `campaign.py::Arm{head_to_head_id, arm_key, replicate}` rides `Compare.arm`, so a root's id names its campaign.
2. `scoring_scope.py::run_memory` asserts a `Compare` root's `Group` file; a filed arm without one cannot run.
3. `Cycle.rng` adds a draw under `Compare` alone; `DeterminismClamp.seed`'s description claims a seed off the
   campaign id that no code draws.
4. `mint.py::_numbered` numbers 1 + the standing members, so a deleted arm's number is drawn again.
5. `GuardDifference` holds `BUDGET`, `DEFAULTS`, `OPTIMIZER_MODELS`, `HUMAN_INTERVENED` beside what graded.
6. `command_log.py::_State.feed` ends in an `else` that takes every other row for an ack.

## Decided (not yours to reopen)
1. **`CampaignRootRecord{campaign, state: joined | left, origin, treatment, draw, command_id, timestamp}`** is a
   fourth `CommandLogRow`, filed on the **root's own subject**. `origin`, `treatment` and `draw` repeat the manifest
   so a deleted root's draw still counts; no `run_seed` (its one reader, decision 10, reads the declaration).
   `command_id` is `None` only on a migrated line whose command is not found. Membership is the fold
   `command_reading.py::campaign_roots(stores, campaign)`: name → standing root, by each root's last line, **a
   root's name its `label`, or its `campaign_id` where the label is empty** (a plain campaign's is `""`, so two
   would collide). `_State.feed` gains the one branch that hands a record to that fold; no other reader branches.
2. **A campaign's name** is the operator's or minted (today's `ArmName` grammar), never a root's `campaign_id`.
3. **The record is filed unconditionally in `mint.py::_minted`, before `create_campaign`,** for every root minted
   into a campaign (not inside the draft-adoption branch that files `CommandLanded`). A record whose root has no
   manifest is no standing root, and its draw still counts.
4. **`Campaign.draw: int | None`,** filed at the mint, never edited. `Compare` becomes `{ruler_version: int | None}`;
   `Optimize` is untouched. `run_clamp(clamp, draw)` and `Cycle.rng` append `:<draw>` exactly where one is filed: a
   filed arm (draw = its replicate) and a plain campaign (`None`) draw byte for byte as today.
   **Where a root's ruler version comes from** (it was `Group.ruler_version`, frozen by the first arm): a `Compare`
   root takes the version the campaign's standing `Compare` roots hold, the **oldest standing root's** where they
   disagree; only where none stands does it read `ruler.version()`. It is read under `hold_campaign`, in the act
   that numbers the draw. An earlier root's rounds fold the tenant ruler, so a version read "now" would differ.
5. **A draw is numbered from the record:** 1 + the highest draw any line of the campaign filed on that (origin,
   treatment), `None` as 0, read under the gate. One number across treatments shares draws, as today.
6. **A root's name in its campaign is `Campaign.label`** (an arm's key, where it held none).
7. **The lock is the box's admission gate.** `hold_group` stays as `hold_campaign`, its subject the campaign's name
   (`Hold.campaign`), its refusal code unchanged until cmp2c.
8. **A filed id stands as minted.** `Compare`'s dump changes, so a recomputed root cycle id no longer equals a filed
   arm's directory; `Campaign.root_cycle_id` is the name. Roots alike but for their draw share a root cycle id.
9. **One alike function** (`head_to_head.py`), called by the mint before money and by the read:
   - **what graded** (`GuardState.DIFFERS`, no verdict; `PairGuard.differs_on`): instrument, dataset, split, bench
     rows, evaluator, target models, origins read apart (`ORIGIN_READING`);
   - **what searched** (`GuardState.UNCONTROLLED`, verdict served; `PairGuard.uncontrolled_on`, new, in this order):
     a search not fenced; the ruler version (unknown counts); budget, stopping and clamps; `bench_trigger`;
     `halt_at_fitness`; defaults; optimizer models; a human's steer or act; draws unpaired;
   - **the factor:** a contrast is `CONTROLLED` only where exactly one of origin and treatment differs; both reads
     "not controlled: origin and optimizer both differ". `_contrasts` groups sides by (origin, treatment).
   Served words: "not controlled: <the first fact's sentence>". No output says "differs: ruler version".
10. **Roots alike in origin, treatment, declared `run_seed` and draw are one measurement:** never pooled; the contrast counts
    the older and the other reads "same draw as <label>: no second measurement".
11. **`PairGuard.head_to_head_id` is served as `campaign`;** the listing's tag is `kind="campaign"`, its value the
    name, the root's label on the row. End-state words now, so cmp2c renames none of them.

## Link 1 [L, P, SC]: the campaign is its member lines, and the draw is the root's
**Change:** decisions 1 to 8 and 11. **Deleted:** `Group`, `Arm`, `group_path`, `GROUPS_DIR`, `load_group`,
`declare_group`, `head_to_head.py::{_declared, _joins}`, `mint.py::{standing_arms, _record_of, _held_to_record,
_numbered}`; `data_root.py`'s `groups/*.json` row. `ArmSeat` stands until cmp2c, as the request's. `run_memory` reads
the version off the purpose and refuses a resume of a root whose version is `None`, by name.
**Judge and rules hunks (the whole of them):**
- `offline_run.py::run_controlled`: `stores.campaigns.load_group("h2h")` and its `.ruler_version` become the one
  version every root of `campaign_roots(stores, "h2h")` holds in `declaration.purpose.ruler_version`; the assertion
  (the frozen version the leg expects) is unchanged. Its print's `table.guard.head_to_head_id` becomes
  `table.guard.campaign` (decision 11), same value.
- `served_leg.py`: `from …mint import standing_arms` becomes `from …command_reading import campaign_roots`; in
  `a_refused_arm_reads_by_its_key`, `standing_arms(leg.stores, h2h_id)` becomes `campaign_roots(leg.stores, h2h_id)`.
  Same key → campaign mapping, same assertion.
- `tests/rules/test_campaign.py`: `run_clamp(pinned, Compare(arm=Arm(…, replicate=replicate)))` becomes
  `run_clamp(pinned, replicate)`; the fact (draws apart per number, alike within one) is unchanged.
- **One committed step home** holding a declared `groups/<id>.json`, three arms of it, one deleted (a tombstone),
  the recorded `head-to-head` command that asked them, and a `Hold.group` line: the step's main branch, and its
  one drop, have no proof without it.

| Probe | Before | After |
|---|---|---|
| the record's holders (guard) | six files | `campaign_store.py` and `mint.py`, `hold_campaign` alone |
| the arm's readers (guard) | nine files | nothing |
| `git grep -cE "groups/\|GROUPS_DIR" -- promptpotter` | `campaign.py` 1, `data_root.py` 2, `layout.py` 2 | nothing |
| `git grep -ciE "\bgroup\b" -- promptpotter/domain/campaign.py promptpotter/domain/command_events.py` | above 0 | nothing |

**Proof:** `gate.py --changed`; throwaway (a) prints `Cycle.rng`'s and `run_clamp`'s seed for a filed arm, a plain
campaign and an L4 seat, at base and here, equal; (b) migrates every step home and prints each record; (c) asks
one comparison through each of the five doors and a check-in, printing the lines filed; (d) kills a mint between the
record and the manifest and prints the fold (no standing root, the draw counted); (d2) a second root minted after
the first ran a round prints the first's ruler version on both, and the tenant ruler's later one.
**Stop if:** a treatment digest, `Optimize`'s dump or a plain campaign's seed moves; a reader compares a recomputed
root id with a filed one; a second `CommandLogRow` reader needs a branch.

## Link 2 [P, SC]: one alike function decides controlled, and says why not
**Change:** decisions 9 and 10. `_refuse_off_record`'s and `pair_guard`'s own lists are **deleted** for the one
function; `GuardDifference.ORIGIN` and its skip become the factor rule. The codes `arm_off_bench_set` and
`arm_taken` keep their names here and are raised from the function's first tier and from a taken label.
**Judge and rules hunks (the whole of them):**
- `offline_run.py::head_to_head_read`: `acted != [GuardState.UNCONTROLLED, GuardState.DIFFERS]` becomes
  `[GuardState.UNCONTROLLED, GuardState.UNCONTROLLED]` and the skipped root's `uncontrolled_on` must start with
  `HUMAN_INTERVENED`; its print says "a skipped step reads as not controlled". The family rule (`family is None`
  exactly where a contrast is `DIFFERS`) and the lone root's `UNCONTROLLED` are unchanged.
- `test_paired_reading.py::test_a_pair_differs_on_exactly_what_its_members_ran_apart_on`: the rows for `BUDGET`,
  `DEFAULTS`, `OPTIMIZER_MODELS` and `HUMAN_INTERVENED` expect `guard.uncontrolled_on == [that fact]`,
  `differs_on == []` and `UNCONTROLLED`; the rows for `BENCH_ROWS` and `ORIGIN_READING` keep `differs_on` and
  `DIFFERS`. The test's name is unchanged.

| Probe | Before | After |
|---|---|---|
| `git grep -c "_refuse_off_record" -- promptpotter` | above 0 | nothing |
| the legs' contrasts, lifts and corrected values | | equal to base but the skipped root's, which gains them |
| throwaway (e): two plain campaigns alike but for `budget.rounds`, joined by hand-written lines | `differs`, no verdict | `not controlled: neither search was fenced`, verdict served |

**Proof:** `gate.py --changed`; (e); (f) two roots differing in origin alone print one controlled contrast; (g) two
roots alike in everything and their draw print one side and the "same draw" line.
**Stop if:** a leg's guard state moves for a reason not in decision 9; a third judge assertion needs a change.

## What moves
- **L (link 1, one step):** per `campaign.json` holding `Compare(arm)`, inner trees included
  (`steps.py::_WORKSPACES`): `draw` = its replicate; `label` = its arm key where the label is empty;
  `Compare{ruler_version}` = its `groups/` file's. Per `groups/<id>.json`: one joined line per member in that
  workspace's `commands.jsonl`, on the member's subject, in mint order; `timestamp` is the manifest's
  `Campaign.created_at`; `command_id` is the recorded `head-to-head` or `start-checkin` command whose payload asks
  this id and this arm key (never a launch ack: its `hop` can be null), `None` only where no such command is
  found; then the file goes. A filed arm with **no**
  `groups/` file (the guard's two homes): `ruler_version: None`, never a default; its line from its own manifest.
  Each `Hold.group` line on the charges book (the file `CampaignStore._charges` writes; name it at BASE): its
  subject re-spelled from the file's path to the campaign's name. **Census first, printed per home and file:**
  every `"head_to_head_id"`, `"replicate"` and `groups/` path the home holds; a hit outside these three shapes
  (an export or a record that embeds a purpose) takes the manifest's translation, and is named in the report. The
  `"arm"` keys of `cycle_events.jsonl`, `index.json` and `export.json` are a round's candidates: untouched.
  **Dropped, counted and named per home: a deleted arm's draw.** It has no manifest and `Group` lists no members,
  so its number is not on disk; the next draw of that campaign may repeat it once. Nothing else is dropped.
  `jobs/box.jsonl` and `LaunchedJob.arm` are untouched here (cmp2c's).
- **T: none; B: by the print, expected none.** Root cycle ids: unchanged under `Optimize`; a new `Compare` root's
  is computed from the new dump; a filed one stands. A leg that prints a `Compare` root id moves there, named.
- **P and SC:** both links, regenerated. Served: `PairGuard.campaign`, `uncontrolled_on`, the `campaign` tag.
- **What an optimizer decides: nothing. What a reader is told (link 2), the operator's to approve before it runs:**
  a budget, defaults, optimizer model or steer apart serves a verdict labelled "not controlled", where it served
  none. Refused, those four stay in the first tier and the two judge hunks of link 2 are not made.
- **Offline legs under `--against <BASE>`:** the head-to-head legs: requests, bills, decisions equal; derived lines
  move where they print a guard, a root id or the tag.

## Overlap, by file (no wait; the lander merges and re-chains; a def both edit is named)
- **e1 and b2 are in your base.** Later b2 chains (`b2-2`, `b2c`) share `steps.py`'s tail, `preflight.py`,
  `data_root.py`, `store/CLAUDE.md`, `architecture.md`, `decisions.md`, `scripts/offline_run.py` and the generated
  keys: another def in each.
- **e2** (the crown reads a field): `bench/node_context.py` (it adds lines there; your edit is the one
  `run_clamp` call), `bench/cycle.py` (not `Cycle.rng`), `verdict-resolution.md`.
- **r24g** (a cycle named by its address): `hierarchy_listing.py`, `command_log.py`, `persistence-and-state.md`.
  **r16f:** `head_to_head.py::HeadToHeadRow`, `HeadToHeadVerdict.tsx`, `campaign_store.py`. **l4w:** `mint.py`,
  `preflight.py`, `hierarchy_listing.py`. **r16h:** `records/money.py`.
- **Next:** cmp2b may base on your `arc/cmp2a` before it lands; then r24g; then cmp2c.

## Report
As `common.md` says, and: each guard's print; both links' probes and throwaways; the step's count per step home and
every shape it met; `--digests` at both; every deleted def by name; each judge and rules hunk verbatim; lines by
file (+added / −deleted); the five rows and the rename row in full ledger text; one plain CHANGELOG line per link;
a Symptoms list.
