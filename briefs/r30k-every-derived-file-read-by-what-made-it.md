# r30k: equals-main reads every file a leg writes, each hash by what made it, and every verdict is a rule a leg feeds

Root **R30** (`docs/specs/code-debt-cleanup.md` § R30): *the gate and the suite cost only what they guard: a check keys
on the blobs it reads, and a test exists only where the charter admits one.*

This chain closes five of R30's six standing rows at their roots, and cuts row 1 to the one half no leg can feed. The operator,
12-17: "we can take time to make that clean". Nothing is cut to a prefix that the root does not need.

- **Decision 1 is A (set at dispatch).** Row 5, the step-homes walk that reruns on every engine edit, dissolves.
  - The check already keys on what it reads: the walk proves the walked root loads (kept 12-17), and that load reads
    the engine.
  - On an engine edit it runs beside pytest, off the wall: 10.3 s beside 56.4 s (`gate-readings.md`).
  - Link 6 records the reading and deletes the row.

## House rules

`briefs/common.md` and `briefs/RUNNER.md` on `origin/brief/wave-5` bind, with these differences.

1. **This is a judge chain: you are the holdout's author.**
   - You edit `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/gatehouse/`, `scripts/last_green.py`,
     `tests/journeys/` and the one edge fact § Owns names.
   - Each judge change is its own link, titled `[judge]`. Its commit body names what the judge now asserts or reads
     that it did not.
   - You commit no hunk under `promptpotter/`, and you change no engine behaviour.
   - A rule red on today's code is a finding, never something you fix. Either scope the clause off that leg by its own
     guard (`leg.workspace.name`, as `_dropped_replays_read_unread` does), or do not add it, and report the red as a row
     to file.
   - Leaving a leg out of an `INVARIANTS` row un-reds nothing. `otherwise_than_filed` runs every rule over every data
     root (`journeys/conftest.py`); a row only names who must be stored.
   - A workspace name is not unique across optimizers: `levi/capped` and `gepa/capped` stand beside `potter/capped`.
     A clause fed by a knob guards on what the knob filed, never on the name.
2. **Every link is landable alone, in link order.**
   - Each commit carries its own probes, docs and ledger hunk. It deletes the row it closes, or cuts a row it closes in
     part to its open half, named in the body. Header counts are the lander's.
   - A link may stand on an earlier one, never on a later one.
3. **Every stop is scoped to its link.**
   - A link whose proof fails twice, or whose stop-if fires, ships nothing. Keep its row, report it, and go on with the
     next link.
   - Each link is proven against the last shipped link.
4. **Prove each link with `python scripts/gate.py --against <the last shipped link's sha>`.**
   - `equals-main` finds that commit's entries in the clone's leg store and builds only what is missing.
   - The tip's proof is `gate.py --against <BASE>`: `base_entries` builds BASE's entries in its own worktree.
5. **The store key.** Editing `offline_run.py` or `offline_world.py` rebuilds every entry, ~140 s on the cloud's 4-core
   Linux (`gate-readings.md`, r30f).
   - Links 1 to 5 edit them; link 6 rebuilds none.
   - Builds cost time, never money.
6. **BASE is green first.** Run `python scripts/gate.py --only offline-run`, then `python -m pytest tests/journeys -q`,
   both at `<BASE>`. A red stops the chain: a red base judges nothing.
7. **Push.** Push `wip/r30k` after each commit, and a `wip:` save every ~20 minutes of work, as `RUNNER.md` says.
8. **Residuals.** Each `--against` proof prints a residual over `equals-main`'s output. It is a throwaway script that
   classes every moved entry into the link's designed classes and counts each class per leg. An entry in no class is a
   failed proof. A class may be a pattern, such as "base side reads `<hash N>`".
9. **Falsifiers.** Every new or moved clause is proven red by a real edit.
   - The edit is throwaway and uncommitted, of the engine or the builder.
   - Rebuild under it, and `pytest tests/journeys` must red the clause on each leg its row names. Print the red lines.
   - A synthetic `_held` fact alone is no falsifier.

**Data (operator, 2026-12-17):** "its fine if any data is gone. we want a clean beautiful codebase." This chain moves no
landing key and writes no step.

## Sequencing

- **BASE: `64eecc4cd`**, which is `origin/release/next` with r30j links 1-10 landed.
  - At BASE, `equals-main` moved only `capo-pobb/a-a` (gone), `potter/capped-graded` (the grader captured) and
    `potter/l4-forked-in-walk` (the pause). Every other leg read UNMOVED.
- **Not landed** (any check true: stop). `git grep -c <pat> <rev> -- <path>` prints `<rev>:<path>:N`; read N.
  - `git grep -c 'def derived(self, workspace' <BASE> -- scripts/offline_run.py` prints nothing, where it should print
    1 (link 1 folds it into `file_derived`).
  - `git grep -c "def test_the_served_spend_cap_reads_the_count_its_books_stop_reads" <BASE> -- tests/edges/test_admission_holds.py`
    prints nothing, where it should print 1 (link 5 renames it).
- **The judge lane is yours.**
  - The dispatcher names any chain in flight. If a named chain's refs hold a hunk in a def § Owns names, stop. Check
    each named ref by def: `git diff <BASE>...origin/<ref> -- <path>`. Never sweep every branch: landed chains are
    squashed, so their old branches still show judge hunks.
- **R29's call-id row** (r10f's, "the offline world's call ids are masked, not minted"; chain r29c, not briefed) edits
  `Canon` too, at its 32-hex masking. r29c waits on link 2, and reads the canon this chain leaves. Link 2 leaves the
  masking alone.

## The rows (R30 at BASE; each re-test as you will run it)

| # | row (bold title in the ledger) | link | re-test |
|---|---|---|---|
| 6 | equals-main leaves a leg's export out of its trace | 1 | a throwaway moved value in every `export.json` reads moved on `capo/dropped-replayed`'s second campaign, on `capo/interrupted-twice` and its `new/`, and on an L4 leg's inner cell |
| 3 | A canon's hash label is its order of first appearance | 2 | on a copied entry, a 16-hex value inserted early in a `dashboard.json` moves only its own entry |
| 4 | A derived file's code digests have no table in the judge | 2 | each `treatment.*` and `optimizer_state.prompt_hashes.*` value prints under its launch's name, never a numbered hash; on a copied entry, one `export.json` `treatment.manifest` changed and its record not reads MOVED (at BASE the ordinal label hides it) |
| 2 | `banked` holds a manual launch's bench verdict as a builder raise | 3, 4 | `banked` raises only on its two script checks and the inner-share raise (3, from 5 at BASE); `run_dropped_replayed` raises only on its world's own drops (1, from 5) |
| 1 | The judge holds no served cap's set-aside part | 5 (cut) | the edge fact's set-aside half deleted; the clause red on a falsifying edit of the served set-aside |
| 5 | The step-homes walk reruns on every engine edit | 6 | the reading printed and the row deleted |

- Row 2's re-test is reworded from "`run_dropped_replayed` on none". Its census (link 3) keeps one script check: that
  the world's own scripted drops fired.
- Row 1 stays, cut to the edge fact's clamped-cap half (link 5): no standing leg feeds a clamped cap (symptom 8).

## Owns (the file set, by def; lines at BASE)

- **Judge, `scripts/offline_run.py`:**
  - `BehaviourTrace.derived` (`:1307`), whose logic link 1 folds into `file_derived` (`:4008`);
  - `run_child_leg` (its `--terminal` branch, `:3957-3961`, which returns before `file_derived` at `:4005`) and
    `interrupted` (`:2321`);
  - `derived_files` (`:3326`), `_inner_ids` (`:3162`), `_inner_runs` (read), `served_reads` (read), and `Canon`
    (`:2799`). The trace's use of `Canon` in `extract` (`:3180`) stays byte for byte;
  - `run_dropped_replayed` (`:2226`); `banked` (`:1193`), its manual branch only;
  - `leg_table`/`potter_legs` (`:3678`), the own `Leg` rows of `potter/capped` (`:3785`), `potter/unpriced` and
    `potter/healed-cut` (`:3802`), never the shared `capped` tuple (`:3754`), which four other legs spread;
  - `Knobs` (`:802`), its `acts` (`:936`), and one new read act beside `pressing`;
  - `digests` (`:3358`) is read only.
- **Judge, `scripts/gatehouse/offline_legs.py`:** `_traces`, `_legs`, `moved_against` and `equals_main`.
- **Judge, `scripts/last_green.py:41-43`:** the `DERIVED` comment ("what each leg files beside its run"). A leg with no
  trace now files `DERIVED`.
- **Judge, `tests/journeys/`:**
  - `served_leg.py`: `served_cap_is_its_books_count` (`:633`), `_dropped_replays_read_unread` (`:1664`, its docstring's
    "`run_dropped_replayed` checks it" included), the two replay rules, `INVARIANTS` (`:1962` and siblings), and one
    new rule (link 4);
  - `test_served_leg.py`: one `_held` fact (link 4).
- **Suite:** `tests/edges/test_admission_holds.py::test_the_served_spend_cap_reads_the_count_its_books_stop_reads`
  (`:147`). Link 5 deletes its set-aside half (`:148-197`) with each import only that half used, keeps its clamped-cap
  half (`:199-211`), and renames the fact to that half's claim.
- **Holders, by grep at BASE, so none is missed:**
  - `derived_files` and `file_derived`: `offline_run.py:1287, 1309, 1319, 4005, 4013`.
  - `docs/developer/offline-run.md:89`, the `--against` paragraph, which names `derived_files`, `Canon` and
    `file_derived`. Its `derived no base` is right: `equals_main` prints `derived {_verdict(files)}`.
  - `offline-run.md:96`: "the trace labels every embedded 16-hex digest".
  - `served_cap_is_its_books_count`: `test_served_leg.py:50, 118`; `test_admission_holds.py:149`.
  - `run_dropped_replayed`: `offline_run.py:507, 4001`; `served_leg.py:1670`.
  - `HeldOutPayload`: one sender in `scripts/` (`offline_run.py:1246`), none in `tests/`.
- **Docs:**
  - `offline-run.md:89` and `:96`, and its leg table (`:40-81`): `potter/healed-cut`'s row (link 4) and the read knob on
    `potter/capped` and `potter/unpriced` (link 5);
  - `docs/operations/gate-readings.md:11-15` (link 6);
  - the ledger rows each link closes.
- **Read-only:** all of `promptpotter/`, every step home, `webapp/`, the roadmap, the CHANGELOG and the ledger's header
  counts, which are the lander's.

## Symptoms (read at BASE)

1. **Code digests move with the launch, not the campaign** (rows 3, 4). A census over one stored full entry on the
   desk (12-17) found 134 JSON paths holding a 16-hex value.
   - **Code digests:**
     - `export.json`'s `treatment.manifest` (11 distinct values), `treatment.behaviour` (3), and
       `treatment.prompt_hashes.*`;
     - the round files' `optimizer_state.prompt_hashes.*`;
     - the cell estimator, embedded in every `instrument_id`.
   - **Content:**
     - `sample_key` and `cell_set.id` (a digest of sorted sample keys, `paired_reading.py::CellSet.of`);
     - `sp_hash`, `demo_pool.keys[]`, `ability.ruler.id`, and lineage and election keys.
   - **Who files what:**
     - Every cycle's `export.json`, forks included, names the campaign's mint treatment: `treatment=at.campaign.treatment`
       (`bench/export.py:62`), and the served export alike (`cycle_reads.py:162`).
     - Each launch files the treatment it ran on its `run_wiring` line, mints included
       (`wiring.py::declare_run_wiring`). A cycle runs the last one over its line: `RunWiringRecord` reads "LAST wins,
       over the whole chain: a fork stands on its parent's until its own lands".
   - **The fork mismatch.** In the store, `potter/l4-forked-in-walk`'s fork ran `l1_generate` `09bedc8e…`, its own
     launch's line. Its `rounds/round_000{0..3}.json` and its ledger hold it. Its `export.json` names `121171738f20a59a`,
     the mint's. So the export names a treatment the fork's rounds did not run (row to file, link 2).
2. **The selection can no longer be recomputed** (row 4).
   - That launch ran under `edited_proposer` (`run_l4_forked`, and the diverged resume's `Knobs.resumed`). It writes
     an install shadow of the proposer's manifest and unlinks it in its `finally` (`offline_run.py:701-726`).
   - The leg unlinks the edited manifest, so only the filed `run_wiring` line records it.
   - `head_to_head_price.py::arm_treatment` over `pipeline_resolve.py::resolved` recomputes the unedited selection.
   - `digests()` computes only `bench_choice`'s treatment.
3. **Some content hashes are computed over a code digest** (rows 3 and 4).
   - An L4 outer's sample keys are `l4/cells.py::cell_key`s (`spawn.py::panel_rows` → `panel.samples`). Each hashes
     its seat's cycle id, its rounds, its revisions and its mint's `treatment.digest`.
   - Each `CellSet.id` over such keys (`domain/paired_reading.py::CellSet.of`, `stable_hash` of the sorted members)
     is therefore code-coupled too. A `CellSet` files its id, name, basis and size, never its members.
   - Elsewhere in the desk's entries (12-17), each cycle's `readout.log` holds no 16-hex value. The served reads' only
     16-hex values are ray rows' `row.arm`, which `_id_map` already names.
   - `Canon.__call__` relabels dict keys too (`:2846`). `potter/l4-pin` holds dicts keyed by `<hash N>` (round files'
     `…cell_report.bench_rows`).
4. **The trace keeps ordinal labels on purpose.**
   - `Canon.s` gives the reason: a content hash carries a platform's float noise, and the behaviour keys hash the trace
     across platforms.
   - Derived values are compared only on one machine, by `--against`, base and tip built by one runner.
5. **Derived files are filed beside traces only** (row 6).
   - `file_derived` files them only beside a `trace.json`. `BehaviourTrace.derived` reads only the trace's served
     campaign, globbing `projects/*/campaigns`. `_legs` lists a leg by `TRACE` alone. `moved_against` guards only the
     base side's `DERIVED` read.
   - **The terminal legs never file any.** `run_child_leg`'s `--terminal` branch returns before `file_derived`.
     `interrupted` runs `new`, copies its data root into `new/data`, then runs `resume`, each verb in its own process.
     The store's `capo/interrupted/` holds `new/data` beside `data`.
   - Several data roots hold more than one campaign: `capo/dropped-replayed`, `potter/criteria`,
     `potter/l4-replayed`, `potter/rebased`, `potter/arms-unread`, `capo/gated`, and the controlled roots.
   - Some hold no trace: `capo/interrupted`, `capo/interrupted-twice` and `capo/gated`.
   - **The nested L4 leg runs in its owner's copied data root** (`spawn(outer, root / L4, into=root)`,
     `offline_run.py:4283-4284`).
     - `nested/potter/data` holds the straight copy's campaign, served by `nested/potter/trace.json`, which the
       straight build filed. It also holds the L4 outer, served by `nested/potter/l4/trace.json`.
     - The l4 process holds no data root in its workspace.
   - Inner campaigns write their own derived files under `.inner/`, which nothing compares. `potter/l4-replayed`
     holds 5 inner `export.json` files.
   - `derived_files` builds its inner ids off a home at `cycle.parents[5]`, which is the outer data root. For an inner
     cycle, that root is the inner tree (`stores.py::inner_tree`), not the outer root.
   - Served reads (`served.json`) exist only for a campaign a trace served. No reader asked the door for the others.
6. **No standing leg enters `banked`'s manual branch** (row 2).
   - The gate's entries run `--bench-trigger at_end` (`leg_store.py::BENCH_TRIGGER`), and the only leg flag sets
     `every_adoption`. The L4 family's campaigns file `every_adoption`.
   - `run_rebasing` launches `manual`, but writes its own trace and never asks held-out.
   - So the held-out command is sent by no leg and no test, while the product's default trigger is `manual`
     (`promptpotter/assets/datasets/defaults.yaml:16`).
   - A run_one leg's trigger is a leg flag (`banked(..., bench_trigger=knobs.bench_trigger)`, `:1039`), as
     `every-adoption`'s is.
7. **`run_dropped_replayed` raises five ways** (row 2).
   1. The world's drops fired: a script check.
   2. The replaying campaign sent an optimizer call, read off the world's own send count
      (`len(harness.router.llm.sent)`).
   3. The replaying campaign's end.
   4. The first campaign's releases, one per drop, against the world's one scripted drop of each kind.
   5. Every banked cell billed one step.
   - Checks 3 to 5 judge engine-filed facts: the money book's `hold`/`release` lines, by campaign ledger and resource
     (`_dropped_replays_read_unread` already splits them so), the replaying cycle's filed stop, and the archive cells'
     `step_tokens`. Check 2's oracle is the world's.
   - `DROPPED_REPLAYED` files no `READ` today.
   - In capo's stored full entry (12-17), the replaying campaign's ledger holds one hold, its cycle's, and no
     `optimizer` hold, beside 144 `replay_metered` lines (backend 119, bench 20, optimizer 5). The first campaign
     holds 120 backend, 20 bench and 6 optimizer holds.
8. **The set-aside is live mid-run; the edge fact's other half has no leg** (row 1).
   - The set-aside is a filed hold (`SpendBook.set_aside`: resource `bench`, id `<job>:set-aside`).
   - Every non-manual launch takes it at origin (`origin.py:138-144`). It is priced wherever cells bill. `capped`,
     `arrived` and `unpriced` hold $0.020 → $0.022 from round 0 until a release near the end.
   - The id is filed twice, the second resized by `bench/line.py::reserve_selection_pass`.
   - The end's served cap reads 0 because it reads after the release.
   - `potter/capped` and `potter/unpriced` already stand in `served_cap_is_its_books_count`'s row. `capped`'s
     `capping` act fires in round 2's walk, so a round-1 read lands before the cap.
   - **The clamped-cap half.** It reads that a cap raised past an account's coupon is clamped to it and read against
     the campaign's spend, never one cycle's (`test_admission_holds.py:199-211`, on a two-cycle line).
     - No standing leg feeds it. Every one of the 63 stored full money books (potter's and capo's, 12-17) opens on an
       unbounded account, and none files a `granted` line.
     - Only `capping` sends set-limits, and it lowers.
     - `served_cap_is_its_books_count` judges one-cycle campaigns only (`served_leg.py:635-638`).
     - A knob cannot feed it. It would grant a standing leg's account a coupon (`wallet_store.py::grant`), and every
       admission on that leg would then hold against a wallet. That is a second world on the leg, not a read.
9. **Row 5's cost.** `gate-readings.md`: on an engine edit, step-homes takes 10.3 s beside pytest's 56.4 s.
   - `steps.py` imports today's path constants (`ArchiveFile`, `CHARGES`, `archive_glob`, `Scope`, `MEASUREMENTS_DIR`)
     from modules whose static import closure was counted at 176 of 439 modules (12-17); `migration.py`'s at 23.
   - Its `_job_lines` asks `producer_alive`, a live process.
   - So no key for the walk is narrower than the engine while that stands. It is R18's root ("a step is pure"), filed by
     link 6.

## The links

### Link 1 [judge: builder + gatehouse; store key; designed derived move]. Every campaign a leg's data root holds is filed once and compared (row 6)

- **Filed once.**
  - A campaign is unserved only if no trace its root's legs file serves it, the owner's copied trace included.
  - A campaign a trace serves keeps its derived values beside that trace, as today. This includes traces beside a
    data root they do not hold: `potter/criteria/halved`, `potter/arms-unread/arm-*`, `controlled/arm-*` and
    `nested/potter/l4`.
  - A campaign no trace serves is filed under the leg directory that holds its data root. It is labelled by its mint
    order among that root's unserved campaigns (`created_at`).
  - Each inner campaign (`.inner/`) is filed with its outer's values under its cell (`_inner_runs`'
    `offline_world.py::inner_cell`). That is the key the trace's `decisions["inner"]` uses, and it is never the
    campaign id, which hashes the code.
    - Inner campaigns are found through `_inner_runs`, never a glob.
    - Each is read with its own tree as home (symptom 5).
  - An unserved or inner campaign files its derived files and no `served.json` entry: no door read exists for it.
  - Filing refuses two campaigns under one label in a leg.
  - `BehaviourTrace.derived` folds into `file_derived`, which walks every data root in the workspace once.
  - **The terminal legs file theirs.**
    - The `resume` verb's process files them: `file_derived(workspace)` after `run_terminal`, never after `new`.
    - Its walk finds `data/` and `new/data`, which is `new`'s data root as it left it, the one the journeys read as leg
      `interrupted/new`.
    - No leg is exempt.
- **Compared.**
  - `_traces`, `_legs` and `moved_against` list a leg by `DERIVED` as well as `TRACE`.
  - A leg filing derived values and no trace prints its derived verdict alone. Trace verdicts are unchanged.
  - The `DERIVED` read is guarded on both sides.
  - `last_green.py:41-43`'s comment says that a leg with no trace now files `DERIVED`.
- **Designed move, at `--against <BASE>`. Print each list.**
  1. `no base` (red), the verdict alone, on each derived-only leg: `capo/interrupted`, `capo/interrupted-twice`,
     `capo/interrupted/new`, `capo/interrupted-twice/new`, and `capo/gated` (no trace, two campaigns). Add any other
     the walk finds.
     - This is `moved_against`'s pairing at BASE: a leg only the tip lists, whose directory the base's home holds,
       reads `_NO_BASE`. A directory the base lacks reads `new leg`.
     - Each of these directories exists on the base side, so expect `no base`. Print any that reads `new leg`.
  2. Derived MOVED, as labels one side lacks:
     - on each leg whose root holds an unserved campaign (`capo/dropped-replayed`'s second campaign among them);
     - on `nested/potter/l4` and each FULL `potter/l4-*` leg, for their inner cells.
  3. Every other leg reads derived UNMOVED, and every trace reads UNMOVED.
- **Proof:**
  - the residual (house rule 8);
  - two cold builds of one tree, the first entry copied aside before the second: every leg's `derived.json` is
    byte-equal, new labels included. Equal label sets are not enough, since two labels could swap contents.
- **Re-test.**
  - Make a throwaway, uncommitted edit that moves a value, not a key: `PromptExport` refuses extras. For example,
    `tool_version=APP_VERSION + "+t"` in `ExportProjection.drain`.
  - Build, and run `--against <link 1>`.
  - It reads `export.json` moved on `capo/dropped-replayed`'s second campaign label, on `capo/interrupted-twice` and its
    `new/`, and on one L4 leg's inner cell label.
- **Stop-if:** a `derived.json` differs between the two cold builds.

### Link 2 [judge: canon; store key; designed derived move]. A derived file's hash is named by the record that filed it, or read as itself (rows 3 and 4)

- **The root, from the code** (symptoms 1 and 2).
  - A code digest is made by the selection a launch ran. Each launch files that selection's `Treatment` on its
    `run_wiring` line, the mint's included (`wiring.py::declare_run_wiring`).
  - The leg unlinks the edited manifest (`edited_proposer`'s `finally`), so the filed line is what records it.
  - So the judge reads every digest by its filed record, never by a recompute off today's install.
- **The derived files' canon names each 16-hex value.**
  - Each code digest is named by its field and by the record that filed it. The table holds:
    - every `RunWiringRecord` on the cycle's line, its own and its parents', in ledger order. Each one's `manifest`,
      `behaviour`, `prompt_hashes.<node>`, and `Treatment(**filed).digest`. A cycle's rounds run the last over its
      line;
    - the campaign's mint (`campaign.json`'s `treatment`), which every `export.json` names;
    - the cell estimator, named `estimator`, from `digests()`.
  - Inner campaigns are named by their own lines.
  - **A hash computed over a code digest** (symptom 3) is named by its def, from parts that are filed:
    - an L4 outer's sample key is named by the seat it keys. Recompute `cell_key` from that seat's inner campaign: its
      cycle id, its rounds, its mint's `treatment.digest` and its revisions. Name it by `inner_cell`'s label;
    - a `CellSet.id` is named by recomputing `stable_hash` over the named members of a key set the outer files (its
      bank, its origin panel, a round's cells);
    - such a hash whose parts are not all filed stops the link, named by field and def.
  - A 16-hex value no table names reads as itself.
  - Nothing is numbered.
  - Where one value matches two names, it reads by the first in launch order, then sorted field path. The census
    prints each such tie.
- **The trace's canon is untouched.** `extract` keeps its ordinal labels byte for byte, so B cannot move.
  - The two canons share the id, cycle, campaign and path rules. Each is one concept.
  - No flag selects between them, and no callable is passed in to steer them.
- **Who reports a digest's value now:**
  - `--digests` and the T key, for each optimizer's bench selection;
  - a leg's own selection's digest reads as its name, as order labels already hid it. Say so in the doc.
- **Census first (printed, no commit).**
  - Print every 16-hex value, by path (dict keys included), with its name or "itself".
  - Cover every entry kind (each optimizer's full entry, `controlled`, `nested`, `reach`, `straight`) and every file
    the canon reads, including the served reads and `readout.log`.
  - Build one tree twice. A path whose value differs between two single-campaign legs that differ only in their
    launch is code-coupled; name its def.
  - Print every cycle whose `export.json` treatment differs from the last `RunWiringRecord` on its line.
- **Proof:**
  1. `--digests` are equal, `behaviour_keys.json` is unchanged, and every trace reads UNMOVED.
  2. Against `<link 1>`, derived moves only in entries whose base side reads `<hash N>` in the value or in the path.
     Pair them by the path, with each `<hash N>` and each name stripped. Check this with the residual.
  3. Two cold builds of one tree, paired by canon label, read every derived file UNMOVED.
  4. A throwaway T move leaves every derived file UNMOVED.
     - Make it a hashed default in potter's manifest that no decision reads, so the L4 inner seats' cell keys move too.
     - `--digests` moves; traces and B should not. A trace that moves is the trace canon's: report it, do not fix it.
     - A moved entry whose named values are equal as a set is a reorder. Class it apart, and name the def that sorts
       by the hash.
     - Any other moved entry means a code digest escaped the table: name it from the record that files it.
  5. Substitution, on a copied leg of every family:
     - replace every table value with fresh hex, in its records and in its derived files alike;
     - the canonical values are byte-equal to the original's.
  - Proofs 4 and 5 hold at BASE too, since the ordinal label hides a consistent move. They prove the table complete,
    not the row closed. The row-3 and row-4 re-tests are what fail at BASE.
- **Docs:** `offline-run.md:89` (the canon sentence) and `:96`.
- **Stop-if:**
  - a value read as itself that differs between the two cold builds (material two builds do not share): report it by
    field and def;
  - a code digest that no filed record names. Never relabel it by order.
- **Row to file** (in § Report, for the operator's call): "**A cycle's export names its campaign's mint treatment, not
  the one its launches ran** (`bench/export.py:62`, `cycle_reads.py:162`). Suspected root: provenance reads the line's
  last `RunWiringRecord.treatment` (LAST wins)." The census's mismatch list is its evidence.

### Link 3 [judge: rules + builder; store key; no move]. A replay's verdicts are rules, judged against the world (row 2, its replay half)

- **Census first.** Print `run_dropped_replayed`'s raises at BASE (symptom 7), each with its class.
- **The leg files its world.** In one `file_read`, the leg files:
  - the world's optimizer send count (`len(harness.router.llm.sent)`) after the first campaign and after the replay;
  - the world's scripted drops by kind (one optimizer send and one cell POST).
- **The clauses**, where their reader stands, each yielding once:
  - **Check 2**, under `kind == "optimizer"`: the two filed send counts are equal. The judge's side is the world's own
    count. A clause that compares the engine's book to itself judges nothing. The book's "no `optimizer` hold on the
    replaying campaign's ledger" may join as a second clause.
  - **Check 3**, under `kind == "optimizer"` alone: the replaying campaign's filed stop exits 0.
  - **Check 4**, per kind: the first campaign's releases of that resource equal the world's filed drops of it.
  - **Check 5**, under `kind == "backend"` alone: every banked cell billed one step.
  - A new rule only if neither replay rule's loss covers a clause. Its `_held` fact names its loss: a replay that sends
    again bills twice for what its first campaign bought.
  - Check 1 stays a raise.
- **Proof:**
  - a falsifier per clause (house rule 9), red on `DROPPED_REPLAYED`, printed;
  - `--against <the last shipped link>`: every leg reads `UNMOVED; derived UNMOVED`.
- **Re-test:** print the count of `raise SystemExit` in `run_dropped_replayed`'s body: 1. Its docstring and
  `served_leg.py:1670` name the rule.
- **Ledger:** cut row 2 to its manual half.

### Link 4 [judge: knob + rule; store key; designed trace move]. A manual launch runs on a standing leg, and its bench verdict is a rule (row 2, closing)

- **Why** (symptom 6): no standing leg reaches `banked`'s manual branch, so its two raises and the held-out ask run
  nowhere in the gate. This also makes the product's default bench door run in the gate for the first time.
- **The knob, on a standing leg, so no leg is added.** `potter/healed-cut` takes `--bench-trigger=manual` on its own
  `Leg` row.
  - Its one rule (`a_cut_reply_is_asked_again`) reads `llm_call` lines alone, which a bench trigger never touches.
  - No other rule group or test names it.
  - It is no straight draw, so B cannot move.
  - It keeps its rounds.
- **The change.**
  - In `banked`'s manual branch, before the ask, the leg files two things in one `file_read`: what the door serves of
    the bench, and the ledger's line count.
  - The branch's two raises go.
  - A new rule reads three things:
    - no bench send among the ledger's lines before the filed count;
    - the filed served bench is `not_asked` and can run;
    - the held-out pass graded the bench after the count.
  - The rule runs where the leg filed the manual read, never by workspace name.
  - Its `INVARIANTS` row names `potter/healed-cut` (or the leg the stop-if moved the knob to; the designed move
    follows it). Its `_held` fact (`test_facts` +1) names its loss: a manual
    launch that sends bench cells before its operator asks bills a bench nobody asked for.
  - `offline-run.md`'s leg table gains `potter/healed-cut`'s row: cut replies re-asked, launched manual, and its bench
    graded by the held-out ask.
- **Proof:**
  - a falsifier per clause (house rule 9), red on `potter/healed-cut`, printed;
  - `--against <the last shipped link>`: `potter/healed-cut` reads trace and derived MOVED by design (no origin bench
    pass, no set-aside, its bench graded by held-out), and every other leg `UNMOVED; derived UNMOVED`;
  - `behaviour_keys.json` is unchanged.
- **Re-test:** print the count of `raise SystemExit` in `banked`'s body: 3, from 5 (the end, the arm beside its
  prompt, the inner share).
- **Stop-if, by where the leg exits non-zero under `manual`:**
  - **At the held-out door or the engine's run:** a finding. Link 4 ships nothing, row 2 keeps its manual half, and
    report the exit.
  - **At the leg's own script checks** (`run_one`'s scripted-calls check, `banked`'s end check): the knob does not fit
    `healed-cut`. Move it to another standing leg, then stop only if none fits, and report each one tried. A fitting
    leg:
    - is a potter `run_one` leg that no rule group or test names, beyond its own rule;
    - is no straight draw;
    - is not `potter/capped` or `potter/unpriced`, since manual takes no set-aside;
    - files no `READ`.
- **Ledger:** delete row 2 if link 3 shipped. Otherwise cut it to its replay half.

### Link 5 [judge: knob + clause; store key; no move]. The judge reads the live set-aside on the legs that hold one; the edge fact keeps only its clamped half (row 1, cut)

- **The door is a read at the right moment, on standing legs** (symptom 8). No leg is added.
- **The change.**
  - One act knob beside `pressing` (`Knobs.acts`). As round 1's first cell is answered, it files two things in one
    `file_read`: what `served_dashboard.py::current_caps` serves, and the money book's line count.
  - The act awaits nothing, so it never yields the loop.
  - Lay it on the own `Leg` rows of `potter/capped` and `potter/unpriced`, which hold a priced set-aside and already
    stand in the rule's row: a lowered cap and a metered account.
    - Never on the shared `capped` tuple.
    - `arrived` holds one too, but no other money shape. Leave it.
  - The builder refuses a leg whose knob is set and whose read never fired.
  - `served_cap_is_its_books_count` gains a clause.
    - It runs where the leg filed the read, never by workspace name: `levi/capped` and `gepa/capped` share the name
      and carry no knob.
    - **At the read:** the served `set_aside` equals the raw book's open set-aside at the filed line, and is non-zero.
      The open set-aside is each `…:set-aside` id's last filed bound before that line, unless it was released, never a
      sum of its lines. The served parts there sum to the served `used`. Otherwise the clause yields its vacuous line.
    - **At the end:** the served `set_aside` equals the open set-aside at the book's last line, which is 0 after the
      release. That keeps the edge fact's "a released set-aside still binds" assert.
  - The edge fact loses its set-aside half (`:148-197`), with each import only that half used.
    - Its clamped-cap half (`:199-211`) stays.
    - Rename the fact to that half's claim, and grep the new name.
    - `test_facts` is unchanged, and `test_lines` falls.
- **Proof:**
  - print the served `set_aside` at the read, on both legs;
  - a falsifier on the served part (house rule 9), red on both legs, printed;
  - `--against <the last shipped link>`: every leg `UNMOVED; derived UNMOVED`, since a read files nothing.
- **Stop-if:**
  - the read finds `set_aside` at 0 with cells priced;
  - the act raises or moves either leg's trace;
  - either leg already files a `READ`.
  - Report it; row 1 stays whole.
- **Ledger:** cut row 1 to its clamped-cap half. Its new text:
  > "**The judge holds no clamped cap** (r30k, 12-1x): `test_admission_holds.py::<the renamed fact>` holds that a cap
  > raised past an account's coupon is clamped to it and read against the campaign's spend, never one cycle's.
  > - No leg feeds it: every stored leg's account is unbounded and grants no coupon, only `capping` sends set-limits,
  >   and it lowers.
  > - `served_cap_is_its_books_count` judges one-cycle campaigns only.
  > - Root: a leg on a granted coupon (`wallet_store.py::grant`) whose set-limits raise past it is clamped
  >   (`admission.py::change_budget` → `clamped`), on a line of two cycles.
  > - Rides with: R29's next chain.
  > - **Re-test:** the fact deleted; a clause red on a falsifying edit of the clamp."

### Link 6 [doc; no rebuild]. The step-homes walk costs what it reads (row 5, decision 1 = A)

- At the tip, run `python scripts/gate.py --changed` after a one-line engine docstring edit, and print step-homes' and
  pytest's walls.
- `gate-readings.md`'s step-homes line records them as the cloud's reading, and keeps "owed: the desk's reading" for
  the lander. The walk reruns on an engine edit by design (its load, 12-17), off the wall.
- Re-count `steps.py`'s and `migration.py`'s import closures at the tip, then write them into R18's row.
- **Ledger:**
  - Delete row 5.
  - R18 gains this row: "**A step reads today's path constants and a live process** (r30k, 12-1x).
    - `steps.py` imports `ArchiveFile`, `CHARGES`, `archive_glob` and `Scope` from modules whose closure is <N> of
      the package's <M> modules (`migration.py`'s is <K>).
    - `_job_lines` asks `producer_alive`.
    - Root: a step holds the literals of the key it translates and reads only its tree. Chain r18f.
    - **Re-test:** `steps.py`'s import closure is `migration.py`'s and the stdlib."

## The keys

- **L, T, P and B: none.** `behaviour_keys.json` and `--digests` are unchanged at every link.
- **The store key** moves at links 1 to 5.
- **The tip, `--against <BASE>`, is red by design and nothing else.** Print the residual's count per class.
  - `no base` on each derived-only leg (link 1);
  - derived labels one side lacks, on the unserved-campaign roots, `nested/potter/l4` and every FULL `potter/l4-*` leg
    (link 1);
  - derived entries whose base side reads `<hash N>` in the value or in the path, paired with `<hash N>` and names
    stripped (link 2);
  - `potter/healed-cut`'s trace and derived MOVED by its manual launch (link 4).
- **A shorter prefix** lands with the classes of its own links only.

## Lander's checks

- `git diff --stat <BASE> <arc> -- promptpotter` prints nothing.
- The tip's union is exactly § The keys' classes, for the prefix being landed.
- `CHANGELOG.md`: no line. Nothing a user sees moves.
- **`docs/specs/code-debt-cleanup.md`.**
  - Check each hunk against the link that made it.
  - Set R30's header: "r30k, 12-1x: equals-main reads every campaign a data root holds, terminal and inner ones
    included; a derived hash is named by the record that filed it or read as itself; a manual launch, a replay and a
    live set-aside are judged by rules on standing legs".
  - R30 keeps one row, the clamped cap, riding with R29. `test_lines`, `test_facts` and the dashboard table's D 1 R30
    line follow.
  - R18's new row (link 6) sets R18 to 2 rows.
  - `gate-readings.md`: the desk's step-homes reading stays owed.
- **Generated files:** regenerate `BASELINE` (`complexity_ledger.py`) and any other generated file the report names.

## Report (`out/r30k-report`, common.md's form)

- Per link: the commit; +added/−deleted under `promptpotter/` (none) and in test code; and `test_lines`/`test_facts`
  before → after.
- In appendices:
  - link 1's lists;
  - link 2's census, with its ties and its export mismatch list;
  - link 3's raise census;
  - every falsifier's printed red;
  - link 5's served `set_aside` on both legs;
  - link 6's walls and closure counts.
- The tip's residual, per class.
- Rows closed; rows to file, each with its root (link 2's export row among them); and Symptoms (`file:line`, the
  symptom, its suspected root), including every smell you met in an owned file and fixed.
