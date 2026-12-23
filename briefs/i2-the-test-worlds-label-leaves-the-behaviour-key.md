# i2: the test world's label leaves the behaviour key

**ROOT: R19** (`docs/specs/code-debt-cleanup.md`), "An identity names what was measured or decided, never bytes, mtimes, a control
or a monitor". A key reads only what its reader reads. **The row it dissolves** (new, never filed; filed and closed by this landing):
1. **A behaviour key hashes the offline world's version label beside the fingerprint, though no paid run ever runs in that world.**
   `optimizer_manifest.py::behaviour_key` hashes `BehaviourKeys.world` in both its branches, and
   `optimizer_contract.py::BehaviourKeys.cell_estimator` hashes it with the estimator. Neither the fingerprint
   (`scripts/offline_run.py::draws_material`: each straight draw's decisions and requests, then the code its run cannot vouch for)
   nor the estimator (the hash of the L4 leg's inner half) reads the label: a world edit that moves a draw moves them already.

**Not in this chain: the check-in.** First sequenced, i2 also keyed the check-in into `prompt_hashes`. A seat's run never sends it:
`bench/task_context.py::run_checkin`'s only callers are `commands/launching.py` (a launch's framing) and
`datasets/origin_resolve.py` (the draft verb), and a seat mints through `inner/spawn.py::panel_rows` → `resolve_cycle_plan`. What a
seat reads of the check-in, its framing, is already in its root cycle id. So nothing here touches `prompt_hashes`,
`declared_node_configs`, `bench/resume.py` or the steps tail.

**One link [T; P and B by derived value, the key file unmoved].** Model: Opus. Chain id `i2`. Push only `wip/i2`, `arc/i2`,
`out/i2-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, after a fresh fetch; record the sha. Every line and count below was read at
`df33c3038` (B1: b1b2 and b1b3 as one commit): **cite defs, and recount at your base.**

**Keys** (`code-debt-cleanup.md`'s legend, plus SC): **L** the landing key · **T** a treatment digest, cell address or bank cut ·
**P** potter's behaviour key · **B** every built-in's key or `WORLD` · **SC** `SERVED_CONTRACT`.

## Symptoms
1. A `WORLD` bump re-keys every built-in's behaviour key, though no fingerprint in `behaviour_keys.json` moved: the regeneration
   files the new label, and `behaviour_key` hashes it (`optimizer_manifest.py:1182`).
2. A plugin manifest's key moves on a world bump too (`:1176`), though no trace of that world enters it: its branch keys
   source and engine closure alone.
3. Every banked L4 cell is voided by it: `cell_key` hashes the treatment digest (`inner/spawn.py::panel_rows`), whose
   `Treatment.behaviour` hashes the behaviour key, and every outer's identity moves (`spawn.py::_identity_config` lays
   `InnerCells.estimator`, which is `cell_estimator`, `stable_hash([estimator, world])`, `optimizer_contract.py:699`).
4. So every chain whose world patch bumps `WORLD` (R29's "`WORLD` bumps once per landing that needs it", r16h's, p1's, p2's) is a seat
   void that must land before the kept seats or state a re-seat, though no seat ran in the test world.
5. The words disagree with the code: `offline_world.py`'s comment above `WORLD` and `offline-run.md`'s default-flags paragraph say
   its one engine reader is `cell_estimator` and "the held fingerprints hash no world"; `behaviour_key` hashes it in both branches.

## The root
A paid run's key reads what that run reads: an optimizer's behaviour and code, never the version label of a world it never runs in;
the label stays only where the test world itself is the reader.

## Link i2: the label leaves every key a paid run reads

### File set (any other file is a cut)
- `promptpotter/application/optimizer_manifest.py::behaviour_key`: the `"world"` entry leaves both returned dicts; the docstring's
  first clause ("a built-in's fingerprint on the offline world and the world's version") loses "and the world's version".
- `promptpotter/application/optimizer_contract.py::BehaviourKeys`: `cell_estimator` deleted; the `world` field gains its comment.
- `promptpotter/application/inner/tasks.py`, the panel's resolve: `BehaviourKeys.held().cell_estimator` → `.estimator`.
- Named re-points in judge files, no def's logic edited, no scenario, no leg row: `scripts/offline_run.py::digest_names` and
  `::digests`, one line each, `cell_estimator` → `estimator`; `scripts/offline_world.py`, the comment above `WORLD` alone.
- Docs: `docs/architecture.md` §0.5, the bullet "An optimizer's behaviour key"; `docs/developer/offline-run.md`, the `WORLD`
  parenthetical in the default-flags paragraph; `docs/concepts/l4.md`, the `_identity_config` bullet's estimator cite.
- `scripts/complexity_ledger.py::BASELINE`: not expected (the diff only falls).

### House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function.** The proof is the probes, § Proof, `gate.py --changed`, and at the tip `scripts/gate.py --against <BASE>`
   (the flag takes a revision) and `scripts/offline_run.py --digests`, at base too.
2. **No designed red.** Any red at base stops you, named.
3. **No lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and `docs/specs/code-debt-cleanup.md` ride your report.
4. **The holdout, one stated exception to `common.md`:** deleting `cell_estimator` forces two re-points and one comment in judge
   files (§ File set). They change no judgement. Nothing else in `scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/gatehouse/`, `scripts/leg_store.py`, `scripts/last_green.py` or `tests/journeys/`. The readers that keep the label
   (§ Decided 2) are not touched.
5. **Entry-point parity:** all five entries reach the key through `behaviour_key` and the estimator through `InnerCells`; no
   adapter changes.
6. **No step** (§ Data step). `landing_key.json` must not move.
7. `--against <BASE>` builds the base's legs itself; base reads run in `git worktree add <scratch> <BASE>`, removed at the end.
8. The co-author line names the model you run as.
9. **A moved choice is a stop; a print or a name a decision here commands is not.** A choice: an arm elected or cut, an order, an
   ending, a fork, a score, a count, which call or cell is sent. Read both sides' `trace.json`, `requests/` and derived files out of
   the leg store, take out the accepted paths and compare the rest; never judge by `equals-main`'s colour.

### NOT LANDED
`git grep -c '"world": keys.world' origin/release/next -- promptpotter/application/optimizer_manifest.py` prints 2.

### WAITS-ON (at `<BASE>`; any false: stop, build nothing, say which; run `\|` as `|`)
| Guard | Check | Must print (at `df33c3038`) |
|---|---|---|
| B1 landed | `git cat-file -e <BASE>:promptpotter/domain/evaluator.py && echo ok` | ok |
| the label in the key | `git grep -c '"world": keys.world' <BASE> -- promptpotter` | `optimizer_manifest.py` 2 |
| every package reader | `git grep -nE "\.world\b" <BASE> -- promptpotter` | 3 lines: `optimizer_manifest.py` 2 (`keys.world`), `optimizer_contract.py` 1 (`self.world`) |
| the estimator's holders | `git grep -c "cell_estimator" <BASE> -- promptpotter scripts docs tests` | `l4.md` 1, `offline-run.md` 1, `inner/tasks.py` 1, `optimizer_contract.py` 1, `offline_run.py` 2, `offline_world.py` 1 |
| the readers that keep it | `git grep -cE "held\.world != WORLD\|world=WORLD" <BASE> -- scripts/offline_run.py` | 4 (`banked`, `run_rebasing`, `behaviour_keys` 2) |
| the trace diff reads it | `git grep -c 'now\["world"\]' <BASE> -- scripts/gatehouse/offline_legs.py` | 1 (`trace_moved`) |
| the label filed | `git show <BASE>:promptpotter/assets/behaviour_keys.json` | its first key `"world": "5"` |
| no test pins a key | `git grep -nE "cell_estimator\|behaviour_key\(" <BASE> -- tests` | nothing |

### Decided
1. **The label leaves every key a paid run reads.** `behaviour_key` returns `stable_hash({"code": …, "engine": …})` for a manifest
   outside the package and `stable_hash({"fingerprint": keys.fingerprints[name]})` for a built-in. `cell_estimator` goes: without the
   label it is a second name for `estimator`. `inner/tasks.py`, `digest_names` and `digests` read `BehaviourKeys.held().estimator`.
   Why nothing replaces it: a world edit that moves a straight draw or the L4 leg's inner half moves the fingerprint or the
   estimator already; one that moves neither moves nothing a seat's run reads.
2. **The readers that keep it, untouched,** each reads the test world itself:
   - every leg's `trace.json` files `BehaviourTrace.world` (`offline_run.py`'s `world=WORLD` in `banked` and `run_rebasing`), and
     `gatehouse/offline_legs.py::trace_moved` names "world" where base and tip traces ran in two worlds;
   - `offline_run.py::behaviour_keys`: `held.world != WORLD` drops the held fingerprints for recomputing, and it files
     `world=WORLD`. So `BehaviourKeys.world` stays in `behaviour_keys.json`, the regeneration's own staleness mark;
   - the legs' replay key, `last_green.py::OFFLINE_RUN_READS`, holds `scripts/offline_world.py` by content, not the label.
3. **The words.** `BehaviourKeys.world`'s comment: the world the fingerprints and the estimator were measured in, read by their
   regeneration alone (`offline_run.py::behaviour_keys`), which drops held fingerprints from another world; no key hashes it. The
   comment above `WORLD`: a trace names its world; no key reads it; a bump drops the held fingerprints for recomputing. The
   `offline-run.md` parenthetical says the same. §0.5: "a built-in's fingerprint on the offline world (generated `behaviour_keys`,
   re-derived by the gate), never the world's version". `l4.md`: `BehaviourKeys.estimator`.

### Probes (`df33c3038` → after; run `\|` as `|`)
| Check | Before | After |
|---|---|---|
| `git grep -c '"world": keys.world' -- promptpotter` | `optimizer_manifest.py` 2 | nothing |
| `git grep -nE "\.world\b" -- promptpotter` | 3 lines | nothing |
| `git grep -c "cell_estimator" -- promptpotter scripts docs tests` | 7 lines, 6 files | nothing |
| `git grep -cE "held\.world != WORLD\|world=WORLD" -- scripts/offline_run.py` | 4 | 4 |
| `git diff <BASE> -- promptpotter/assets/behaviour_keys.json promptpotter/assets/estimator_corpus.json promptpotter/infrastructure/landing_key.json` | – | empty |

### Proof (printed, never committed)
`--digests` prints what `cell_key` and an outer's identity read off the key file: each optimizer's treatment digest (`panel_rows`
hands `plan.treatment.digest` to `cell_key`) and the estimator (`_identity_config`). The key file's only package readers are
`behaviour_key` and `inner/tasks.py` (§ WAITS-ON), so equal lines mean equal cell keys. In the base's scratch worktree and at the
tip, from the repo root: `PROMPTPOTTER_HOME=$(mktemp -d) PYTHONPATH=. python -X utf8 scripts/offline_run.py --digests`, three times:
- **(a)** as committed;
- **(b)** with `behaviour_keys.json`'s `"world": "5"` edited to `"6"`: what the regeneration files for a `WORLD` bump that moves no
  draw (every fingerprint recomputed equal, the label new);
- **(c)** tip only, (b) reverted, `fingerprints.potter`'s last hex digit changed: what it files for a potter edit that moves a draw
  or an unrun line.
Revert each edit; `git status` clean before the gate.

| Run | Base | Tip |
|---|---|---|
| (a) | the base's lines | every line differs from the base's, once; `estimator` now reads `behaviour_keys.json`'s own |
| (b) against (a) | every line moves, a plugin's too where one is listed | **no line moves** |
| (c) against (a) | – | `treatment:potter` alone moves |

**Trialled** on an exported copy of `df33c3038` with the code half of this link: all five runs read as the table says. Potter's line
went `19d303cc…` → `867ec522…` under base (b); at the tip it read `932bd62c…` in (a) and (b), `5a62f35c…` in (c); `estimator` went
`49ae1c80…` → `0eaf045f…`. **Not trialled:** the legs, a real `WORLD` bump's regeneration, a plugin's line (none was listed).

### What moves
- **T: once, all.** Every treatment digest (`Treatment.behaviour` hashes the key) and every L4 outer's identity (the estimator):
  every banked L4 cell stops replaying and every outer's cell identity moves. Pilot cells are bought again; no kept seat is bought yet.
- **P:** potter's behaviour key, its value, once. **B:** every built-in's and plugin's key value, once; `behaviour_keys.json`,
  `estimator_corpus.json` and `WORLD` hold byte for byte. **L, SC:** hold (`SERVED_CONTRACT` is built from types).
- **Legs under `--against <BASE>`:** no decision, request, bill, derived value or served read moves; traces label the moved hashes
  (`digest_names`: treatment names, `<estimator>`). `--digests`: every line, once.
- **A paused ordinary campaign resumes without a fork:** the optimizer check compares `prompt_hashes` alone
  (`bench/resume.py::_identity`), and its cell identity holds no estimator.
- **An L4 outer minted before the landing refuses its next resume,** by name and with nothing changed: its filed
  `PartitionRecord.cell_identity` holds the old estimator (`initialization/mint.py::resolve_resume`, `identity_moved` →
  `ConfigDriftError`). Any move of the estimator does this today. No leg resumes one across builds. So the lander lands i2 with no
  outer campaign in flight on that home, or finishes it on its pinned tree.

### Stop-if
- A choice, request, bill, derived value or served read moves on any leg, past a hash a trace labels.
- At the tip, `behaviour_keys.json` or `estimator_corpus.json` moves, or the gate's offline run prints `wrote` or `refused`.
- At the tip (b) moves any line, or (c) moves more than `treatment:potter`. At base (b) moves none: the base already left the label.
- L or SC moves, or a step looks owed.
- A package reader of `BehaviourKeys.world` or `WORLD`, or a holder of `cell_estimator`, beyond § WAITS-ON's.

**Never a stop:** every `--digests` line moving once from base to tip; a hash's raw value in a derived file the trace labels; a
BASELINE drop.

## Data step
None. **No on-disk shape moves:** every record, `Treatment`, `BehaviourKeys` (`world` stays, the regeneration's) and both asset files
hold, so L holds. (The step first sequenced for i2 re-keyed round stamps for the check-in half, which is gone.) **The treatment and
the seats cannot be recomputed by a pure step:** `Treatment.behaviour` hashes the key beside the initializers' starting content, which
no file holds as such, and a seat's `cell_key` hashes that digest. **The filed estimator could be** (base estimator and label are
literals), but translating it alone would let an outer resume onto seats whose keys all moved: a half-true identity. So an old outer
stays readable and refuses to continue, a seat is bought again, and no measurement is lost.

## The chains beside and after you (files shared, no def shared; the later one rebases)
- **r24g:** both judge files, at cycle reads and commands. **e1:** `optimizer_manifest.py::ManifestSelection.{treatment, elects_on}`,
  `optimizer_contract.py::Parts`. **b2:** `ManifestSelection.model_calls`. **e2:** `optimizer_contract.py::{Selection, Parts}`.
  **r19e:** no file. Run beside r19e, or beside any one of the others with the shared file named.
- **r19d** (the behaviour key reads what un-run code means) rewrites `behaviour_key`'s docstring's first sentence,
  `BehaviourKeys.fingerprints`' comment, §0.5's bullet and `offline-run.md`'s fingerprint parenthetical: it rebases on your words, and
  its brief's `cell_estimator` reads `estimator`.
- **r16h, p1, p2** and every later world patch: a `WORLD` bump re-keys nothing; only `behaviour_keys.json`'s `world` line moves, and
  the regeneration writes it.

## Report
As `common.md` says, and: the probes and `--digests` (a), (b), (c) at base and tip; `--against <BASE>`'s accepted paths by leg; the
three judge-file lines verbatim.
- **Rows it closes:** the new row above, filed and closed in one landing: no row is added. The ledger hunk: § R19's status gains
  "i2: a behaviour key and the cell estimator hash no world label"; its keys line and table row add "T (… moved once more by i2)";
  the legend's **B** reads "every built-in's key"; R29's keys read "none (a `WORLD` bump re-keys nothing)".
- **Roadmap § Sequence:** "the treatment reads no world label", and C2 no longer follows it.
- **CHANGELOG:** An edit to the offline test world no longer re-keys every optimizer or voids every banked L4 cell; a change to what
  an optimizer does still does.
- **Rows to file:** none expected. Seen, never fixed here: `initialization/mint.py::_numbered` numbers an arm's replicate by counting its
  head-to-head's standing campaigns of one treatment digest, and `domain/campaign.py` seeds by that number, so an arm added to a
  standing head-to-head after any key move restarts at 1 and redraws an earlier replicate's seed; `evidence/head_to_head.py` groups arms by `treatment_digest`, so campaigns
  minted across a key move read as two arms. `research/datasets/promptpotter-self/family.yaml`'s `checkin` narrowing names no node.
