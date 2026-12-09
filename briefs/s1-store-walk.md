# s1-store-walk: an inner run is read at its owner's address, through one store walk, in a tree named by its owner

**BASE:** `469c355ab` (release/next). `common.md` binds you; where it differs, this brief wins.
**SPEC:** this brief and the ledger rows it names by title; delete each row you close. Run data is wiped, not
migrated (operator, 2026-12-09, roadmap § Sequence): a moved on-disk shape moves the landing key and ships no step.
The live box's user list, API keys and grants are never touched.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

An inner run's store is reached by three re-rooting builders (`stores.py::sandbox_store`, `inner_sandbox_store`,
`descend_store`, 38 spellings in `promptpotter/`) and a fourth in `scripts/offline_run.py::_inner_key`. Each rebuilds
a `Stores` per hop. Its directory is a hash that only `owner.json` explains. After this chain, one walk descends from an
owner to its inner tree, and the directory is the owner's path.

## Links, in this order (one commit each)

### 1. `origin/arc/v2-own-address` rebuilt onto BASE, with its review rulings
Three commits off `051208625` (an outer's read outlines each inner campaign; an inner run is read at its own address;
a kept body under a failure says its failure), 42 files. Rebuild them onto BASE. Regenerate generated files
(`openapi.generated.json`, TS types), never hand-merge them. Then the rulings the branch still owes:
1. A confirmed-gone nested line is judged gone (`webapp/lib/state/workspace.tsx`), with a test serving one.
2. `CandidatesPane`'s tree gate and `compare/SearchpointPanels.tsx::CampaignSpines` read through `ReadState`.
3. `ReadState` stays silent only on a network failure; any other transient state draws its line.
4. `ReadState` shows a 404's ready-null as gone, not loading forever; Samples' route-around goes.
5. A `main_line` step outside the read draws as "continues at its host" (`lineage-candidates.ts`).
6. The outline carries its placement caveat (`_Hang.hung`).
7. `offline_run.py::outline_of` asserts: the L4 leg has hosts; at least one outline at `middle`; an `at_cycle` leg
   with the inner leaf; a moment + lens leg. First settle whether the gate's flagless run includes the L4 leg.
8. TS fixtures generated from the served L4 leg; outline kinds into `_SERVED_TYPES`; the hand-cut projection goes.
9. Stale text: `read_params.py` (the inner-address lines), `hierarchy_subtree.py:1`, `webapp/CLAUDE.md` § The served
   hierarchy, `lineage-candidates.ts`.
10. Documented, unchanged: other campaigns are read at head (`webapp/lib/CLAUDE.md`).
Rulings 2–4 predate `64a55f893` ("Pane keeps focus and keys honest; read states unified"): re-check each at BASE and
name the ones already closed. A fourth link that lived only as a local patch (a per-reason refusal rule) is dropped:
the commands move replaces it.

### 2. One store walk
Delete `stores.py::sandbox_store`, `inner_sandbox_store` and `descend_store`, `inner/spawn.py::claim_sandbox`'s
re-root, `_reclaim_forks_partial`'s and `jobs/reaper.py::reclaim_orphan_sandboxes`'s own path math, and
`offline_run.py::_inner_key` as a re-rooter. One def descends from an owner to its inner tree; no caller computes an
inner path. Callers today: `cycle_reads.py`, `hierarchy_subtree.py`, `hierarchy_listing.py`, `cycle_addressing.py`,
`evidence/read.py`, `pipeline_responses.py`, `read_params.py`, `store/lineage_queries.py`, `inner/spawn.py`,
`jobs/reaper.py`, `scripts/offline_run.py` (its two tree globs feed the estimator: they move here or its input
goes empty). Do not change `Stores`' signature at its ~490 references: a later chain dissolves the bag. State which
shape the walk returns and why. Read whether an inner run ever writes drafts or users: if never, the inner
`Stores` roots them at the owner's.
Beside it, the row "One-statement store wrappers called from outside the store chain": `CampaignStore.inbox`,
`iter_cycle_ledgers`, `cycle_claim`, `ceiling_of`, `run_held_cycles`, `mark_producer_vanished` and
`MeasurementArchive.files_signature` go; callers call what each forwards to.
Probe: `git grep -cE "sandbox_store|descend_store" -- 'promptpotter/*.py'` 38 → 0; the row's re-test.

### 3. The inner tree, its directory named by its owner path [landing key]
"sandbox" is spelled 242 times in 43 `promptpotter/*.py` files. Rename the concept `inner tree` everywhere
(`config/paths.py::INNER_SANDBOXES_DIR`, `store/layout.py`'s block, `campaign_store.py`, `stores.py`, `spawn.py`,
`maintenance/reset.py`, `storage_report.py`, `reaper.py`, `data_root.py`'s `KINDS` row, docs, tests, webapp). The
directory is the owner's path (outer campaign and cycle, under the tenant as the store nests it elsewhere: state the
layout), so `SandboxOwner`, `UnreadableSandboxOwner`, `sandbox_owner_row(s)`, `read_sandbox_owner`,
`sandbox_owner_path`, `inner_sandbox_key` and `owner.json` go: the path is the fact. The landing key moves and run
data is wiped (name it in the commit body); `land-data --dry-run` on a home a world L4 leg wrote at BASE lists the
inner trees it drops. Windows: report the longest path a world L4 leg writes; it must stay under 260 characters.
Probe: `git grep -ci sandbox -- 'promptpotter/*.py'` 242 → 0; `git grep -c SandboxOwner -- promptpotter` 23 → 0.

## Owns
`infrastructure/store/` (`stores.py`, `campaign_store.py`, `layout.py`, `lineage_queries.py`, the archive's
`files_signature`), `config/paths.py`, `application/inner/spawn.py` (paths and claims only), `jobs/reaper.py`,
`jobs/launcher/opening.py` (`cycle_claim`'s callers only), `application/hierarchy_*.py`, `cycle_reads.py`,
`cycle_addressing.py`, `evidence/read.py`, `evidence/head_to_head.py`, `pipeline_responses.py`, `read_params.py`,
`mask/tree_lens.py`, `domain/hierarchy.py`, `domain/cycle_paths.py`, `maintenance/` (`reset.py`,
`storage_report.py`, `data_root.py`), `presentation/api/served_contract.py`, `scripts/offline_run.py`,
`scripts/build_ts_types.py`, the webapp files the branch touches, their tests and docs, the rows above.
**Shared with s0b-wake and s-scorer-presets:** `tests/test_security.py`, `tests/test_identity.py`: edit only the facts
your links move. Never touch `application/inner/tasks.py`, `application/optimizers/`, `research/datasets/`,
`assets/behaviour_keys.json`, `store/io.py`, `application/scoring/`.

## Proof
- Each link's probe. `gate.py --changed` per link; the full gate once at the tip.
- `offline_run.py --against` BASE's home: every leg's decisions and requests UNMOVED; digests unmoved.
- An L4 seat's instrument must not move (seat C0s and an authored round are banked on this pin): print each L4 pin
  seat's `source_pin.instrument` at the tip as `y1-rows` did; it must equal BASE's (`4e2f1338`, `b4b90f06`,
  `e8f1a160`, `a8b76b25`, `991b6190`).

**Push:** `arc/s1-store-walk`. **Report** (`out/s1-store-walk-report`, at most 400 words): links as +/−; each probe
before and after; the seat instrument print; the landing key move; gate; Rows closed; Rows to file; Symptoms.
