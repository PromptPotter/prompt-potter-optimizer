# landing-proof-reads-its-root: a reset never loads what it drops, and a proof's clone leaves the root as it found it

**VERDICT: build now.** Two links. Row 1 was re-read at BASE and still stands, through two holders the plan
did not name (§ Where the plan is wrong). Read statically; no test was run by this brief's author.
**BASE:** `aea1aa00c` (= `origin/release/next`). Every file:line and count was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** a reshape ships ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator; NEVER a wipe (operator, 12-04). This chain ships no
step and edits none. `--reset` is the operator's own word at the terminal: it is the one wipe here, and this
chain changes only what it loads first, never what it drops. `gate.py --against` takes a revision.
**Keys:** NO behaviour key and NO landing key moves; no leg's requests or decisions move. At BASE
(`assets/behaviour_keys.json`): potter `8a4054bdd07e414c`, capo `a8a298a7d73a54ab`, capo-pobb `c90fe928be629e64`,
gepa `6c2f6c39bb100b89`, levi `0e04b1de3b4c74cd`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`. Landing key
`973c27ee2973b68d` (`application/maintenance/landing_key.json`): no `KINDS` row, fate, pattern or filed model is
touched. `Landing` (`landing.py:214`) is returned, never filed; `LandedStamp` is filed and stays as it is.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- On 12-09 `reset --dry-run` and `land-data` both refused on 73 unloadable L4 inner ledgers, the files a reset
  exists to drop; the operator wiped 433 MB by hand (ledger row :158–163). The escape hatch needs an escape.
- A proof's clone links every file to its original (`io.py::link_tree` :393–406), so a mode change through a
  link reaches the root, a raise in the clone's removal replaces the proof's answer, and a dry run names paths
  that are gone when it prints them (row :139–144).
- **End shape checked:** root `CLAUDE.md` § Non-negotiables: data migrates at the landing, a wipe runs on the
  operator's word. Both stand. `reset` and `land-data` are CLI-only verbs (`terminal_only`, `cli/main.py:559,
  :656`), the entry-point carve-out: no REST, MCP, embedded or webapp door moves.

## Where the plan is wrong
- **Row 1 is not closed by `_proven_on_clone` taking `reset`.** That pass-through dates from `becffa86f`
  (12-05), four days before the incident. Under `reset`, `plan_landing` already skips what the reset drops
  (`gone`, `landing.py:375–381`). The two holders that still load run files first:
  1. **The `reset` verb lands at entry.** Its `Verb` row (`cli/main.py:558–`) sets no `lands_at_entry=False`
     (the three that do: `close-admission` :649, `land-data` :659, `offer-extras` :692), so `main` runs
     `land_at_entry` (:867) → `land(root, reset=False, writes=True)` (`landing.py:729`), which refuses on any run
     file that does not load before `cmd_reset` (`writes.py:90`) plans a drop. This matches "`reset --dry-run`
     refused".
  2. **The steps walk before the plan.** `walk_steps(cloned, walk)` (:666) and `walk_steps(root, walk)` (:696)
     hand every run file to each step; a step that cannot translate one raises `StepRefusedError`
     (`migration.py:21`) and the landing refuses, `--reset` or not.
- **The plan gave this chain `rmtree_robust`.** It is `checkpoint-frames-bounded`'s (it holds the checkpoint
  sweep, `io.py:380–382`). The mode leak is closed in `link_tree`, which is yours alone.
- **"Three edges" is four sentences.** The fourth, a write's temporary read as a file no row names, may be
  closed: `data_root.py::ATOMIC_WRITE` (:322, first in `KINDS`, since `49335c8a8`, 11-28) names `**/.*.tmp`.
  It predates the row (12-04), so UNVERIFIED either way: re-test it, and name why it stands if it does.
- **A fenced fact pins `on_clone`.** `tests/edges/test_landing_steps.py:97` asserts `proof.on_clone`: the field
  stays. `tests/edges/test_landing.py:393` asserts paths under the clone: that one is yours and changes.

## Links (one commit each)
**Census first:** re-run both rows' re-tests at BASE as facts in `tests/edges/test_landing.py` (read
`tests/CLAUDE.md` first) and report each red or green before building. A sentence already green is named, cut
from its row, and not built.

### 1. Under a reset, nothing loads what the reset drops
- **Wrong:** as the two holders above.
- **The decision, the verb:** `reset` enters as `land-data` does, without landing. With a step pending
  (`landing.py::_pending` :605–611) it refuses, naming `land-data --reset`, and plans nothing: before its steps
  walk, a survivor may sit at a path today's `KINDS` does not name, and `reset.py::_drop` (:63–67) drops every
  file no row names. Say what it does on a root never landed and on one newer code landed (`_newer` :442).
- **The decision, the landing:** under `--reset`, a step reads survivors only. On the clone the reset's run
  files go before a step walks (an unlink of a link reaches no original); on the root they go first too, under
  the reset's own guard (`reset.py::resetting` :149–175: claims, the admission gate, the live check asked again).
  Then the steps walk what is left, then the plan and the act as today. Without `--reset` nothing changes: the
  order, the refusals and their wording, byte for byte.
- **The traps:** (1) only files a row names `Fate.RUN` may go before the steps (`Drop.kind is not None`); a
  file no row names is judged after them, as `plan_landing` judges it (:376–377), or a survivor a pending step
  would move is wiped. (2) A step that reads a run file by a derived path (`StepTree.read`,
  `migration.py:50–53`, "gone since the step listed it") must find the reset's drops absent from its listing,
  not gone under it: `StepTree._listed` (:40–43) is taken after the drop. (3) The drop on the root precedes the
  stamp: a crash between leaves run data gone and steps unwalked, which the next entry lands. Say it in `land`'s
  docstring. (4) If no order keeps trap 1, ship the verb's half alone and restate the row to its open half.
- **Holders:** `cli/main.py:558–` (the `reset` row), `:813, :867`; `cli/commands/writes.py:90–125`;
  `landing.py:650–699`; `reset.py:123–181` (read; edit only if `resetting` must take a subset of its plan).
- **Probe (each a fact, red → green):** a run file no step can load, with `land-data --reset` and a step
  pending, lands and is dropped, named: 0 → 1. `reset --dry-run` on a root holding one prints its plan: 0 → 1.
  `reset` with a step pending refuses naming `land-data --reset`, dropping nothing: 0 → 1. A landing without
  `--reset` over the same root refuses as at BASE: 1 → 1. `git grep -c "lands_at_entry=False" --
  promptpotter/presentation/cli/main.py` 3 → 4.

### 2. A proof's clone leaves the root's modes alone, never masks its answer, and names paths that exist
- **Wrong:** (a) `rmtree_robust` (`io.py:371–374`) and `_retried`'s `mend` (:338–340) `chmod` a path that, in a
  clone, is a link: the original's mode moves (`chmod` in `io.py`: 2 hits). (b) `rmtree_robust(clone)` sits in
  `_proven_on_clone`'s `finally` (:672–673): a raise there replaces the proof's return. (c) The proof's
  `Landing` names paths under `.landing-proof`, and `views/render/maintenance.py:42–43` says so and says "gone".
- **The decision:** (a) `link_tree` copies a file its user may not write, as it copies a subject's stamps
  (:403–404): the clone's copy is its own, so a mode change there reaches nothing. Neither `chmod` site is
  edited. (b) The proof's answer is returned whatever the removal does; a clone left standing is said on the
  landing, by its path on the root, as a refusal with its remedy. No error swallowed into a log. (c) ONE def
  re-roots a proof's `Landing` from the clone to the root before `_proven_on_clone` returns, so every reader and
  both renderers (`landing.py::_refusal` :500–501, `render_landing`) say root paths. `on_clone` stays and means
  only "proven on a clone, nothing written". Census every path-bearing field of `Landing` (:214–247) first:
  `ResetPlan.drops`, `Refunded.book` and `LandingRefusal.paths` are three of them.
- **Windows (common.md):** (a) is reachable where deleting a read-only file refuses, Windows; a cloud runner
  cannot see it red. Write the fact, gate it with `sys.platform`, and say in the report that the lander runs
  it. It creates no symlink and reads no mtime.
- **Holders:** `io.py:393–406`; `landing.py:650–673`; `render/maintenance.py:36–51`; `test_landing.py:382–397`.
- **Probe:** `git grep -c "relative_to(clone)" -- tests/edges/test_landing.py` 1 → 0. Facts: a dry run over a
  read-only file leaves its mode (Windows) 0 → 1; its refusal names a path that exists, 0 → 1; a removal that
  raises still returns the proof's refusal, 0 → 1. `git grep -c chmod -- promptpotter/infrastructure/store/io.py`
  2 → 2.

## Owns
The defs and holders above, and ledger rows **`reset` refuses on the files it exists to drop** (:158–163) and
**A proof's clone leaks through three edges** (:139–144), each deleted or cut to its open half by its link.
**Shared files** (edit only your defs):
- `application/maintenance/landing.py`: yours `_proven_on_clone`, `land`, `walk_steps`' callers and the new
  re-root def. `arc/kind-row` has `complete_registries` (:118, :126) and the import at :35: never those lines.
  `land_at_entry` (:716–733) is read by every process: its body stands.
- `infrastructure/store/io.py`: yours `link_tree` alone. `checkpoint-frames-bounded` has `unlink_robust`,
  `rmtree_robust`, `checkpoints_of`, `held_bytes`, `FileMark`, `holds_mark`.
- `presentation/cli/main.py`: yours the `reset` `Verb` row; no other chain drafted now names the file.
- `docs/specs/code-debt-cleanup.md`: shared by row; yours the two above.
**Never touch:** `application/optimizers/**`, potter's package, `domain/pipeline_manifest.py`,
`domain/pipeline_schema.py`, `maintenance/steps.py`, `bench/fork.py`, `runner/entry.py`, `cycle_state.py`,
`tests/edges/test_landing_steps.py`, `scripts/complexity_ledger.py` BASELINE, `behaviour_keys.json`,
`landing_key.json`; `data_root.py::KINDS`; `scripts/processes.py`, `scripts/gatehouse/**` (`gate-hubs`);
`jobs/launcher/**`, `jobs/registry.py` (`one-start`: read `live_jobs`, never edit the registry);
`pipeline_resolve.py` (`draft-refuses`); `domain/bench.py`, `bench/line.py` (`bench-one-reading`);
`store/read_model.py`.

## Proof
- **Per link:** its facts and `gate.py --changed`; the surface ledger not raised. `package_lines` baseline is
  103246: both links add lines that are the fix's substance. If it binds, report the count and the raise you
  would make with its reason; never edit BASELINE.
- **At the tip:** the full gate, then `gate.py --against aea1aa00c`: every fingerprint, the estimator, `WORLD`,
  each leg's decisions and LLM requests UNMOVED. `scripts/offline_run.py` enters through `entry_root` (:2613,
  :2687) and never passes `reset`; the plugin leg lands through `land_at_entry` with `reset=False`
  (`gatehouse/optimizer_plugin.py:25`), a path this chain leaves byte-equal. Any moved leg is a failed proof.
- **No step:** `landing_key.json` unmoved; `land-data --dry-run` on a copied BASE home names nothing and leaves
  its file list and every mode unchanged (list both, before and after).
- **Docs, same commit:** the `reset` and `land-data` help strings (`cli/main.py:562–566, :661–664`), `land`'s
  and `_proven_on_clone`'s docstrings, `docs/operations/persistence-and-state.md` where it words a reset after
  a reshape, `store/CLAUDE.md` if it names the clone. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `land` removes a crashed proof's clone before anything else (:681): a clone that cannot be removed refuses
  every entry with a raw `OSError`, not a `LandingRefusal`.
- `_proven_on_clone` refuses any live job because a job names its workspace by an absolute path (:668–670):
  the left-out row "A job names its workspace by an absolute path".
- `reset.py::apply_reset` exists to enter and leave `resetting` (:178–181): a context manager used as a verb.
- `Landing.on_clone`'s comment (:241–242) states a path rule a renderer then repeats in prose.

## Next pass (by def)
1. **A job's workspace is home-relative** [landing key: one box-line step]: the proof then reads reach on a
   clone and stops refusing every live job.
2. **A run-data wipe keeps the account's charges** [landing key: a fate flip; the dataset-definitions half is
   the operator's decision].
3. **A step reads through the same listing a reset plans over** [no key]: only if link 1's trap 2 needed a
   second listing.

**Push:** `arc/landing-proof-reads-its-root`. **Report** (`out/landing-proof-reads-its-root-report`, ≤400
words): each re-test red or green at BASE; per link +added/−deleted; probes before → after; the `reset` verb on
the three root states; whether trap 1 held; the Windows-only fact, unrun; every key unmoved or named;
`package_lines`; gate and `--against`; Rows; Symptoms.
