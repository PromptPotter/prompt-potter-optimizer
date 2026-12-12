# r30e-fixture-named-smoke: two names the cut left stale. The L4 fixture is `smoke`, not `e2e`, and the leg store's `walk` entry is `nested`

## House rules
**Model: Opus.** **BASE: `55503e4ba`**, release/next's tip when this brief is dispatched, after `r01c` lands (it moves
`landing_key.json`, so every leg-store entry re-keys there anyway).
- Every `file:line` and count below was measured at `6e2eb83bb` (the suite cut), and each says so. Recount each at
  `55503e4ba`; `r01c` edits none of these files.
- Link 1 replaces lines in place and adds or deletes none in the files link 2 edits. So link 2's line numbers hold at
  link 1's commit, up to its own reflow at `offline_run.py:2705` (§ Link 2).
- **Runs in the cloud:** no browser, no paid call.

`briefs/common.md` binds you; where it differs, this brief wins. **It differs:**
1. **This chain IS a holdout change, names only.**
   - Link 1 renames the judge's `--l4` member: in `scripts/offline_run.py`, its `Leg` row's flag and `scripts/leg_store.py`.
   - Link 2 renames the leg store's `walk` kind: in `scripts/gatehouse/`, `scripts/gate.py`, `scripts/offline_run.py`
     and three `tests/journeys/` files.
   - Neither changes a scenario, a knob's meaning, an invariant or any `promptpotter/` source. Common.md's "never edit
     the holdout" binds every hunk but the ones named here, and the lander checks that per link (§ Proof).
2. You file NO ledger row and delete NO fact.
3. `gate.py --against` takes a REVISION: `55503e4ba` for link 1, link 1's commit for link 2.
4. **Each link runs the full gate at its own commit, in one pass with its parity:** `python scripts/gate.py --py --web
   --against <link's base>`.
   - A bare `--against` asks the `parity` kind alone (`gatehouse/graph.py::asked_kinds`, `:809–810`): `equals-main`
     and its builder, never the full gate.
5. No xdist, no WSL gate. The co-author line names the model you run as.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r30e-fixture-named-smoke 55503e4ba`. If
`origin/wip/r30e-fixture-named-smoke` exists, continue from it instead (common.md § successor): its commits say which
link landed.

**WAITS-ON (content checks on `55503e4ba`; a false one stops you).** `git grep -c` prints `path:N` per file and nothing
for none.
- the cut landed: `git ls-files webapp/e2e webapp/playwright.config.ts scripts/gatehouse/e2e.py` prints nothing;
- `r01c` landed: `git grep -c "A read is filed as a command" -- docs/specs/code-debt-cleanup.md` prints nothing;
- this chain has not landed:
  - `git ls-files research/datasets/promptpotter-self/e2e` prints `README.md` and `dataset.yaml`;
  - `git ls-files research/datasets/promptpotter-self/smoke` prints nothing;
  - `git grep -c "L4_E2E" -- scripts/leg_store.py` prints `scripts/leg_store.py:3`;
  - `git grep -c '"walk"' -- scripts/last_green.py` prints `scripts/last_green.py:1`;
  - `git grep -cwE "NESTED|NESTED_ASKED|NESTED_ENTRIES|_NESTED_LEGS" -- scripts tests` prints nothing.

**ROOT (R30):** the gate and the suite cost only what they guard. This chain closes the cut's fallout under it. The cut
deleted the browser walk (`webapp/e2e/`), and two names outlived it:
- the fixture, named `e2e` for the walk's spend tier;
- the leg store's `walk` kind, "the webapp's walk world" (`docs/developer/offline-run.md:16`).

**ROWS:** none closed and none filed. No ledger line names either one: `git grep -cE "e2e|L4_E2E|WALK_ASKED|walk entr"
-- docs/specs/code-debt-cleanup.md` prints nothing. Root `CLAUDE.md` `<root-sequencing>` says a smell one edit closes
is fixed, never filed. R30's table row, heading, status and its 2 rows stay as they stand.

**DECIDED (operator, 2026-12-12):**
- The browser walk stays deleted, and no browser check replaces it.
- The member is `smoke/` and the constant is `L4_SMOKE`. Its own description says "smoke test". `smoke` stays.
- The leg store's kind is `nested`, in the same chain (names in § Link 2).
- A name that stopped describing its contents is renamed with its doc and its `CLAUDE.md` row, in the same commit.
- A key the rename moves is measured and named old → new, never avoided. A key move never defers a fix.
- **A moved estimator lands, named, in link 1.** Your report's first line says so, and the lander tells the operator
  before landing.
  - Link 2 has no mechanism that could move it, so a move there stops the link and is reported.
- **No `CHANGELOG.md` line** unless a campaign minted from the fixture exists (§ Report, for the lander).
- **After link 2 lands, the lander deletes `.gate_cache/legs/walk/` on the desk and CI's `legs-*` Actions caches**
  (the coordinator, 2026-12-12). The root of that leftover is `r30d`'s (§ Symptoms).

**THE BAR:** readability first. Every decision is made below. Where the tree contradicts one, stop on the green prefix
and say which; never redesign.

## Proof, tests and the holdout
- **No test is added and none deleted** (census: none). Each link proves itself by:
  - its probes (each red at its base);
  - `gate.py --changed`, the full gate, the legs and equals-main.
- **The judge's names move, nothing it judges.** The lander runs `git diff --stat <from> <to> -- tests/journeys
  scripts/offline_run.py scripts/gatehouse scripts/gate.py` per link:
  - **link 1** (`55503e4ba` → link 1): it lists `scripts/offline_run.py` alone, and that file's diff is exactly the four
    hunks of § Link 1. `tests/journeys/` imports `L4_PIN` alone (`served_leg.py:16`), so it stays byte-equal there.
  - **link 2** (link 1 → link 2): it lists `tests/journeys/conftest.py`, `tests/journeys/served_leg.py`,
    `tests/journeys/test_potter_wire.py`, `scripts/offline_run.py`, `scripts/gatehouse/graph.py`,
    `scripts/gatehouse/offline_legs.py` and `scripts/gate.py`, each with exactly the hunks of § Link 2.
  - `tests/edges/factories.py::l4_panel` reads the renamed file (link 1). That is a path re-point, named in its commit
    body.
- **Link 1: the definition did not change.** At its commit, `yaml.safe_load` of `git show
  55503e4ba:research/datasets/promptpotter-self/e2e/dataset.yaml` equals `yaml.safe_load` of
  `research/datasets/promptpotter-self/smoke/dataset.yaml`. The anchor rename and the comments are all that moved. Run
  it once in a scratch process and report it.
- **Link 2: the journeys still reach every entry.** Its full gate's `journeys` check is green.
  - An invariant that no stored leg feeds fails by name (`tests/journeys/conftest.py::otherwise_than_filed`).
  - A kind the store no longer files fails `test_potter_wire.py` at `Legs.__call__`.
- **At each link's commit:**
  - `python scripts/gate.py --py --web --against <link's base>`, one pass: the full gate and `equals-main`. Each leg's
    line carries its derived verdict too, so no `--derived` run is needed;
  - `python scripts/offline_run.py --digests` on both trees.
  - Report each line, per § The keys.

## The keys (measured, never assumed)
**The store's keys move at each link.** Every entry rebuilds cold once per link in the checkout, and once more in each
`--against` scratch worktree. These are not repo keys.
- Link 1 moves `research/datasets/promptpotter-self/`, and link 2 edits `scripts/offline_run.py`, `last_green.py` and
  `leg_store.py`. All of them are in `OFFLINE_RUN_READS` (`scripts/last_green.py:18–30`), so each one moves every
  entry's reached key (`leg_store.py::reached_keys`).
- A scratch worktree keys apart from the checkout: `LastGreen.key` hashes `webapp/node_modules/.package-lock.json`
  (`last_green.py:86`, `:115`), which a fresh `git worktree add` lacks. So in a fresh clone the chain makes four cold
  builds:
  1. `55503e4ba`'s, in link 1's `--against 55503e4ba` scratch worktree (`offline_legs.py::base_entries`);
  2. link 1's, in the checkout;
  3. link 1's again, in link 2's `--against <link 1>` scratch worktree;
  4. link 2's, in the checkout.
- A hand run that must find a scratch build runs in a fresh `git worktree add --detach <dir> <rev>`, with the
  checkout's interpreter, as `base_entries` does (`sys.executable`). Every `git worktree add` below means this form.
- The L4 entry's key also hashes its knob, `--l4=smoke` after link 1 (`leg_store.py:190–191`), and its kind
  (`Stored.of`, `:128`). After link 2 it lives at `legs/nested/potter/<key>`, no longer at `legs/walk/potter/<key>`.
- Report each entry's cold build wall, per link.

**At `55503e4ba`, before any edit:**
- run `python scripts/offline_run.py --digests` and keep its lines;
- read `promptpotter/assets/behaviour_keys.json`. Measured at `6e2eb83bb`, it held `world` `5`, the five fingerprints
  and `estimator` `5e25d915b12090a7`;
- read the `key` in `promptpotter/infrastructure/landing_key.json`.

### Link 1's keys (`--against 55503e4ba`)
**Moves by construction (name each):**
- **`webapp/lib/served-values.generated.ts`.**
  - The walk's L4 campaign is served as `promptpotter-self.e2e__000065…` (18 lines) and reads
    `promptpotter-self.smoke__000065…` after.
  - The `served-values` check regenerates it: red once with "stale — regenerated", then green on the re-run. Never edit
    it by hand.
  - Report `git diff --word-diff 55503e4ba -- webapp/lib/served-values.generated.ts`: that spelling, plus any value a
    `walk/potter/l4` move below explains, named beside the move. A moved value nothing explains stops the link.

**May move: the walk's L4 leg and what it feeds.** Measure each one and name it old → new, with the path `equals-main`
prints for it. None of these stops the link; land it named.
- **Anything on `walk/potter/l4`:** its `decisions` (`decisions.inner` too), `requests`, `inner_requests` and its
  derived files.
  - **Its derived verdict is expected to move.** The dataset's name appears in derived files unchanged
    (`application/bench/export.py:60`, `application/views/render/phase.py:259`). No campaign id moves it.
  - The rest is expected unmoved:
    - an inner campaign's id is content: `promptpotter/application/inner/spawn.py::inner_campaign_id` hashes the
      cell's pin and the arm's edits, never the asker;
    - the trace's canonical form masks every campaign id to `<campaign>` (`offline_run.py:1512`, `:1538`);
    - an outer request moves only where its text spells the member. Requests are hashed raw (`offline_run.py:946`),
      and the offline world's campaign ids are stable, not random: the served values hold
      `promptpotter-self.e2e__000065`. So a request that spells its campaign id moves with the member, and the
      substitution evidence below covers that spelling (`promptpotter-self.e2e` → `promptpotter-self.smoke`).
- **The estimator key and its corpus**, which that leg feeds.
  - `offline_run.py::behaviour_keys` (`:2135–2141`) hashes `inner_half()`, that is `decisions.inner` and
    `inner_requests`. So it moves exactly when one of those moved above.
  - Only the default build writes `LEG_OUTPUTS` (`last_green.py:33`). So run `python scripts/gate.py --only
    offline-run` in the link, then `git diff 55503e4ba -- promptpotter/assets/behaviour_keys.json
    promptpotter/assets/estimator_corpus.json`.
  - If it moved:
    - commit both files as the build wrote them;
    - open the report with it, and say that every L4 instrument id embeds the estimator (`offline_run.py:1535`). L4
      cells banked on the desk and the box under the old id are not read under the new one.
- **Evidence for each MOVED request, never a stop:**
  - Take the base leg's request text and substitute the member's two spellings: `promptpotter-self/e2e` →
    `promptpotter-self/smoke` and `promptpotter-self.e2e` → `promptpotter-self.smoke`.
  - Report whether that equals the tip's text (`<leg>/requests/<name>`), byte for byte, or else its first differing
    line. That line is the place the name reached behaviour.
  - Read each side's home off the `leg walk <home>` line that tree's `offline_run.py --straight --l4
    --optimizer=potter` prints.
  - At the base, run it in a fresh `git worktree add <dir> 55503e4ba` with the checkout's interpreter. It then finds the
    entry `--against 55503e4ba` built and builds nothing (§ The keys).

**Must not move (each one stops you on the green prefix):**
- `landing_key.json`, byte-equal: no `promptpotter/` source changes;
- `SERVED_CONTRACT` (`promptpotter/presentation/api/served_contract.py`);
- `WORLD`, every fingerprint (no straight draw reads the L4 leg, `offline_run.py::draws_material`, `:2102–2106`) and
  every `treatment:*` digest `--digests` prints.
  - Its `estimator` line is not on this list. It moves exactly when the key moves and is committed: run `--digests`
    after that commit and name it with the estimator.
- anything on any leg other than `walk/potter/l4`. That includes `walk/potter`, the copied straight run.

### Link 2's keys (`--against <link 1's commit>`)
**Nothing moves.** Each of these, byte-equal to link 1's commit, stops you if it moved:
- `promptpotter/assets/behaviour_keys.json` and `estimator_corpus.json`. The estimator reads the same leg under its
  new name, so run `gate.py --only offline-run` and `git diff <link 1> --` on both;
- `webapp/lib/served-values.generated.ts`: the served values spell the member, never the kind;
- `landing_key.json`, `SERVED_CONTRACT` and the `--digests` lines;
- every default leg's line: `UNMOVED`, derived `UNMOVED`.

**Read "no base" by construction: the nested entry's two legs.**
- `nested/potter` and `nested/potter/l4` print "no base" and turn the line red. The base's run prints `leg walk
  <home>`, and `offline_legs.py::moved_against` looks it up as `bases["nested"]`.
- No mapping is added; that would be a shim. **This closure is the proof.** That red `equals-main` line is not a failed
  proof under common.md's stop rule. Close the two legs once, with the same function:
  1. Read the tip's home off `leg nested <home>` in `python scripts/offline_run.py --straight --l4
     --optimizer=potter`, run in the checkout. It lies under `legs/nested/potter/`.
  2. Read link 1's home off `leg walk <home>` from the same command, run in a fresh `git worktree add <dir> <link 1>`
     with the checkout's interpreter. It finds the entry link 2's `--against` built and lies under
     `legs/walk/potter/`.
  3. Run `python -c "import sys; from pathlib import Path; sys.path[:0] = ['scripts']; from gatehouse.offline_legs
     import moved_against; print(moved_against({'nested': Path(sys.argv[1]) / 'potter'}, {'nested':
     Path(sys.argv[2])}))" <tip home> <link-1 home>`.
- **It must print exactly `[('nested/potter/l4', [], []), ('nested/potter', [], [])]`, with both homes printed beside
  it.** Anything else stops the link.
  - Each tuple is the leg, its moved fields and its moved derived files.
  - The same home twice, or a home `--against` did not build, proves nothing.
  - A home with no trace prints `None`, which is not a pass.
  - This was dry-run on the desk at `6e2eb83bb`, on one stored walk entry against itself, and printed that line. Both
    legs file a `derived.json`.
- **The lander takes the same closure for any `--against` at a revision before link 2,** whose two legs read "no base"
  the same way:
  - the tip's `leg nested <home>` against that revision's `leg walk <home>`;
  - the second home is built by `offline_run.py --straight --l4 --optimizer=potter` in `git worktree add <dir> <rev>`,
    with the checkout's interpreter.
  - Against `55503e4ba` it prints link 1's named moves of `walk/potter/l4` (or `[]`), and `[]` for `nested/potter`.
    Anything else holds the landing.

## Link 1 [no landing key]. The L4 fixture is `smoke`, named for what it is
- **Wrong (at base):** the member is named for the browser walk, whose spend tier ran it.
  - `research/datasets/promptpotter-self/e2e/` and `scripts/leg_store.py::L4_E2E` (`:36`) both carry that name. The
    walk (`webapp/e2e/`) was deleted by the suite cut, `6e2eb83bb`.
  - Today the member is the offline run's degenerate L4 fixture: the `--l4` member that `served-values` and the
    estimator key read.
  - Three of its comments still say "browser walk" (`dataset.yaml:2`, `:28`, `:51`).
- **The decision:** rename the member and every holder in one commit, with the exact text below. A `.py` hunk that ruff
  reflows is fine; nothing else moves.
- **Dropped:**
  - an alias that keeps `--l4=e2e` or the old path answering (no backward compatibility);
  - any value edit of the fixture (its `budget.usd`, its README's cost section). It would move the definition, which
    this rename must not (§ Symptoms);
  - the leg store's `walk` names. They are link 2's, so link 1 leaves every `walk` it meets.

### Holders (each one measured at `6e2eb83bb`)
- **The fixture:** `git mv research/datasets/promptpotter-self/e2e research/datasets/promptpotter-self/smoke`, so
  history follows. Then:
  - `smoke/README.md:1`: `# promptpotter-self/smoke — the L4 fixture`.
  - `smoke/dataset.yaml:2–4` read:
    ```yaml
      # The offline run's L4 fixture (`scripts/offline_run.py --l4`): the family's graph over the
      # degenerate one-search-cell panel in `panel:` below. It proves the recursion still spawns and
      # scores end to end, cheaply enough to run often, and measures nothing.
    ```
  - `smoke/dataset.yaml:16`, `:20–23`: the anchor `&e2e_models` / `*e2e_models` becomes `&smoke_models` /
    `*smoke_models`. An anchor does not survive the parse (§ Proof).
  - `smoke/dataset.yaml:28–29` read:
    ```yaml
        # The USD ceiling is a STOP for a paid run of this member, not a forecast: the fixture is
        # built to come in far below it, and a run halting there means the geometry drifted. The
        # offline run lifts it (`scripts/offline_run.py::run_l4`), so its L4 leg never meets it.
    ```
  - `smoke/dataset.yaml:51` reads:
    ```yaml
      # The DEGENERATE panel — a plumbing fixture for the offline run's L4 leg, not an instrument.
    ```
- **`research/datasets/promptpotter-self/pin/dataset.yaml`:** `:4` and `:20` change `` `e2e/` `` to `` `smoke/` ``, and
  `:28` changes `` `e2e/dataset.yaml` `` to `` `smoke/dataset.yaml` ``.
- **`research/datasets/CLAUDE.md:15`:** `` `e2e/` the offline run's degenerate L4 fixture `` becomes `` `smoke/` the
  offline run's degenerate L4 fixture ``. This is the member's `CLAUDE.md` row.
- **`scripts/leg_store.py`:**
  - `:36` reads `L4_SMOKE, L4_PIN = "smoke", "pin"`;
  - `:70` reads `l4=L4_SMOKE`;
  - `:190` reads `asked.l4 or L4_SMOKE`;
  - the comment at `:35` stands.
- **`scripts/offline_run.py`** (the four hunks the lander checks):
  - `:63–64`, the import. Ruff sorts `L4_SMOKE` after `L4_PIN`, so the two lines read `L4_PIN,` then `L4_SMOKE,`.
  - `:311`: `` `smoke` is the served world's (`served-values`) ``.
  - `:2658–2661`: `const=L4_SMOKE`, `choices=(L4_SMOKE, L4_PIN)`, and the help's `{L4_SMOKE}`.
  - `:2873`: `f"--l4={args.l4 or L4_SMOKE}"`.
- **`tests/edges/factories.py::l4_panel`** (a path re-point, named in the commit body):
  - the docstring at `:277` reads `` `promptpotter-self/smoke`'s outer ``;
  - `:298` reads `f"smoke/{DEFINITION_FILE}"`;
  - `:304` reads `layer.replace("smoke/", "mixed/")`.
- **`docs/developer/offline-run.md`:**
  - `:63` changes `` (`promptpotter-self/e2e`) `` to `` (`promptpotter-self/smoke`) ``.
  - `:16`'s "the webapp's walk world" is stale since the cut: no webapp world is walked. It reads "which `served-values`
    and the estimator key read".
- **`paper/README.md:131`:** `promptpotter-self/e2e` becomes `promptpotter-self/smoke`. This is a path the operator's
  rule cites, not a paper citation, so the rule stands and only its path moves.
- **Regenerated by their scripts, never by hand:**
  - `webapp/lib/served-values.generated.ts`, by the `served-values` check;
  - `promptpotter/assets/behaviour_keys.json` and `estimator_corpus.json`, only if the build rewrites them (§ The keys).
- **Left alone:** `CHANGELOG.md:300` names `e2e/serve.mjs`, the walk's own script. It is history.

### Link 1's probes (each red at `55503e4ba`; counts measured at `6e2eb83bb`)
- `git grep -cE "L4_E2E|promptpotter-self[./]e2e|e2e_models|\be2e/" -- scripts research docs tests paper webapp/lib`
  gives 41 lines in 10 files at `6e2eb83bb` (18 of them in `served-values.generated.ts`), and 0 after;
- `git grep -ci "browser walk" -- research` printed one file with 3 at `6e2eb83bb`, and prints nothing after;
- `git grep -c "webapp's walk world" -- docs` printed `docs/developer/offline-run.md:1` at `6e2eb83bb`, and prints
  nothing after;
- `git ls-files research/datasets/promptpotter-self/smoke` prints 2 paths after;
- `python scripts/offline_run.py --help` names `smoke` among `--l4`'s choices.

## Link 2 [no landing key]. The leg store's `walk` entry is `nested`, named for what it holds
- **Wrong (at link 1's commit):** the kind is still named for the world the deleted browser walk read.
  - It is `scripts/last_green.py:40`, `WALK = "walk"`, and the store's `walk/` directory.
  - The doc itself called it "the webapp's walk world" until link 1.
  - "Walk" is also the engine's word for a candidate's scoring walk (`application/scoring/walk.py::Walk`,
    `scoring/turns.py::run_walks`). `scripts/offline_run.py` and `tests/journeys/` use both senses side by side.
- **The decision: `nested`.** It names the one fact that sets the entry apart: its L4 leg runs inside a copy of
  potter's straight run's data root (`offline_run.py:2872–2874`, `spawn(…, into=root)`, `:2824–2832`).
  - That L4 outer is a sibling campaign in that data root, not a campaign potter's run spawned.
  - The full entry's `l4-pin` leg runs in a data root of its own (`served_leg.py:735`), so it is not nested.
  - The name is neutral to the member: `--straight --l4=pin` lands in the same kind.
  - `NESTED` and the names below are free at base (WAITS-ON).
  - Weighed and dropped:
    - `served` collides with `served_leg.py`, `served-values` and `SERVED_CONTRACT`;
    - `l4` collides with the leg `L4` and the `--l4` flag;
    - `outer` is L4's outer/inner word, and the entry holds the straight run too;
    - `hosted` collides with `CLI_HOST`.
- **Dropped:**
  - a `walk` alias, or a reader of both directories (no backward compatibility);
  - a store migration. The store is a cache keyed by content, so the new kind builds cold. The lander deletes the
    old directory (§ Symptoms);
  - a `walk` → `nested` mapping in equals-main. That would be a shim; § Link 2's keys closes the two legs by hand,
    once.

### The names
| at link 1 | becomes |
|---|---|
| `last_green.py::WALK = "walk"` | `NESTED = "nested"` (`:40`: `STRAIGHT, FULL, NESTED, CONTROLLED_KIND = "straight", "full", "nested", "controlled"`) |
| `leg_store.py::WALK_ASKED` | `NESTED_ASKED` |
| `leg_store.py::Plan.walk`, `planned`'s local `walk` | `Plan.nested`, `nested` |
| `offline_legs.py::WALK_WORLDS` | `NESTED_ENTRIES`, beside `DEFAULT_ENTRIES` |
| `offline_legs.py::entries_asked`'s local `walk_alone` | `nested_alone` |
| `graph.py::_WALK_LEGS` | `_NESTED_LEGS`, beside `_DEFAULT_LEGS` |
| `offline_run.py::behaviour_keys`'s parameter `walk`, and its walrus `nested` | `nested`, and `l4_trace` |
| `offline_run.py::run_legs`' locals `walk`, `nested` (the `Leg`) and `walked` | `nested`, `outer` and `outers` |

**The wording.**
- "the walk entry" → "the nested entry";
- "the walk's" → "the nested entry's";
- "the walk alone" and "walk-alone" → "the nested entry alone" and "nested-alone";
- "walk reader" → "the nested entry's readers";
- "walk ones" → "nested ones";
- "walk home(s)" → "nested home(s)";
- "the L4 walk's" → "the nested L4 leg's".

A sentence that then reads "nested … nested" takes the text given below.

### Holders (each one measured at `6e2eb83bb`)
- **`scripts/last_green.py:40`:** the constant (table). The comment at `:37–39` already says "nested" and stands.
- **`scripts/leg_store.py`:**
  - `:17–21`, the import. Ruff sorts `NESTED` after `LEG_OUTPUTS`, so the lines read `LEG_OUTPUTS`, `NESTED`,
    `OFFLINE_RUN`, `OFFLINE_RUN_READS`, `STRAIGHT`;
  - the wording at `:48`, `:69` and `:119`;
  - `:70` reads `NESTED_ASKED = EntriesAsked(optimizers=("potter",), straight=True, l4=L4_SMOKE)`;
  - `:165–169`, the `Plan` docstring, reads "…, and the nested entry (*nested*), potter's straight run with an L4
    campaign nested in a copy of it. The default run asks every optimizer's full entry, the controlled ones and the
    nested one, …";
  - `:173` and `:177`: `nested: Stored | None` and `self.asked | ({NESTED: self.nested} if self.nested else {})`;
  - `:191` and `:193`: `nested = Stored.of(NESTED, …)` and `Plan(entries, stands, nested)`;
  - `:198–199`: "…, and the nested entry's its owner's, in whose copied straight run its L4 leg runs." and
    `entry.kind == NESTED`;
  - `:210` (wording) and `:217` (`plan.nested in due`).
- **`scripts/offline_run.py`:**
  - `:59`, the import;
  - `:2109`: the parameter `nested: Path`;
  - `:2111–2112`: "… and the estimator from the nested entry's L4 leg, in its workspace (*nested*), …";
  - `:2137–2139`: `if (l4_trace := nested / L4 / TRACE).is_file():`, with `l4_trace.parent` twice below;
  - `:2660`, the help: "under --straight: the nested entry, an L4 campaign over inner runs on this …";
  - `:2702` ("a changed gate's nested-alone build"), `:2703` (`plan.nested is None`) and `:2705`
    (`workspace_of(NESTED, plan.nested)`).
    - `:2705` then reaches 121 characters, past the 120 limit (`pyproject.toml:302`), so ruff reflows it over three
      lines.
    - Each line number below it is then two higher than given here; the numbers are link 1's.
  - `:2772–2773`: "…, and the nested entry's L4 leg run into potter's copy. … the nested entry's L4 leg under
    `NESTED`; …";
  - `:2777` (`asked, stands, nested = plan.asked, plan.stands, plan.nested if plan.nested in due else None`) and
    `:2778` ("and potter's under the nested entry alone");
  - `:2870–2879`:
    - `outers: list[…] = []`;
    - `if nested and "potter" in held:`;
    - `nested.home / "potter"`;
    - `outer = Leg("potter", L4, (f"--l4={args.l4 or L4_SMOKE}",), "the nested entry's L4 campaign")`;
    - `outers.append(spawn(outer, root / L4, into=root))`;
    - `elif nested:`;
    - `failed[NESTED] += 1`;
    - `ran(outers, NESTED)`.
- **`scripts/gatehouse/offline_legs.py`:**
  - the imports at `:14–15`;
  - the wording at `:2`, `:23–24`, `:42`, `:52`, `:61` and `:132`;
  - `:26`: `NESTED_ENTRIES = LEGS / NESTED`;
  - `:53–54`: `nested_alone = … == {NESTED_ENTRIES}` and `NESTED_ASKED if nested_alone else EntriesAsked()`;
  - `:64`: `where(NESTED_ASKED)`.
- **`scripts/gatehouse/graph.py`:**
  - the import at `:38`;
  - the wording at `:74`, `:389` and `:427`;
  - `:76`: `_NESTED_LEGS = os.path.join(NESTED_ENTRIES, "")`;
  - `:129`'s `` (`WALK_WORLDS`) `` becomes `` (`NESTED_ENTRIES`) ``;
  - `:403`, `:419` and `:435`: `_NESTED_LEGS`.
- **`scripts/gate.py:190`:** "a changed gate builds the nested entry alone".
- **`scripts/offline_world.py:66–67`:** the `WORLD` comment, "a straight run's or the L4 / walk's decisions", becomes
  "a straight run's or the nested L4 leg's decisions". Ruff may reflow the comment.
- **`tests/journeys/`.** These are the judge's hunks: how it reaches the renamed kind, each named in the commit body.
  - `conftest.py:2` reads "(the full, controlled and nested ones)".
  - `conftest.py:42` reads "…; the nested entry's L4 leg runs in potter's.".
  - `served_leg.py:15` reads `from last_green import CONTROLLED_KIND, FULL, NESTED`.
  - `served_leg.py:735` reads "# The nested entry's L4 campaign nests in its straight run; potter's pinned one is a
    leg of its own.".
  - `served_leg.py:736` reads `_L4 = ((NESTED, ""), (FULL, f"{L4}-{L4_PIN}"))`.
  - `test_potter_wire.py:29` reads "# The L4 outer is the nested entry's leg; every other is the full run's.".
  - `test_potter_wire.py:30` reads `kind="nested" if leg == L4 else "full"`. It is functional: `Legs.homes` is keyed by
    the kind the store files.
- **Docs and the `CLAUDE.md` row:**
  - `docs/developer/offline-run.md`:
    - `:16`: `` `walk` (the L4 leg nested into … `` becomes `` `nested` (the L4 leg nested into … ``;
    - `:20`: all five ("walk entry" four times, and "the walk's root");
    - `:63`: "It runs in the nested entry alone (`scripts/leg_store.py::NESTED_ASKED`)". `doc-claims` checks that
      symbol.
    - `:82`: "the L4 walk's decisions or requests" becomes "the nested L4 leg's decisions or requests".
  - `research/datasets/CLAUDE.md:15`: "the nested entry `served-values` reads".
  - `docs/operations/gate-readings.md`, where each reading names the entry its re-test rebuilds:
    - `:16` "the nested entry's two legs";
    - `:80` "offline nested home";
    - `:82`: `` **`walk-world`'s peak rose …** `` becomes "**The nested entry's build peak rose …**". It names a check that
      no longer exists, and the command after it is this entry's build;
    - `:151` "the offline straight and nested homes'";
    - `:219` "the offline nested entry's L4 home".

### Fenced out by def: the engine's walk, which link 2 never touches
- **`promptpotter/`:**
  - `application/scoring/walk.py` (`Walk`, `WalkOpening`);
  - `scoring/turns.py::run_walks`;
  - `optimizer_contract.py::RoundWalk`;
  - `optimizer_manifest.py`'s `walk`, `walk_arms` and `round_walks`;
  - the docstrings at `domain/round.py:56` and `domain/scoring.py:565`;
  - `shared/import_walk.py`.
- **`scripts/offline_run.py`:**
  - `--pause-in-walk`, `--cap-in-walk`, `pausing_in_walk`, `capping`, `WALKED_ANSWERS` and `_walked`;
  - the `walked` locals at `:2400` and `:2448`, which hold `--pause-in-walk`;
  - every comment on a round's walk (`:263–289`, `:326`, `:732`, `:769–804`, `:839`, `:1157–1236`, `:1390–1398`,
    `:1856`, `:2200`, `:2451–2465`).
- **`tests/journeys/`:**
  - the ledger's `walk` field (`line["walk"]`), `walked_once` and `walked_lines`;
  - all of `leg_reads.py`;
  - the walk wording in `test_resume.py`, `test_served_leg.py` and `test_straight.py`;
  - `served_leg.py`'s other 14 lines.
- **Elsewhere:**
  - `ast.walk`, `os.walk`, `pkgutil.walk_packages` and `gatehouse/layering.py::Walked`;
  - the walk wording in `build_ts_types.py`, `offline_world.py`, `gatehouse/faults.py`, `doors.py` and
    `engine_probes.py`.
- **Docs:**
  - `offline-run.md:44–59` (the scoring-walk rows);
  - `tests/CLAUDE.md`;
  - `docs/operations/mask-projection.md:21`;
  - `gate-readings.md:97`, `:100`, `:122`, `:130`, `:148` (the browser walk) and `:173`;
  - the generated contracts (`openapi.generated.json`, `events-asyncapi.generated.json`, `types.generated.ts`);
  - `roadmap.md:670` and `code-debt-cleanup.md:721`.

### Link 2's probes (each red at link 1's commit)
Every count was measured at `6e2eb83bb`, and link 1 moves none of them but the one named. `git grep -c` prints `path:N`
per file; the totals below sum those lines, and "0" means it prints nothing.
- **The names:** `git grep -cE "\bWALK\b|WALK_ASKED|WALK_WORLDS|_WALK_LEGS|walk_alone|plan\.walk\b|self\.walk\b" --
  scripts tests` gives 29 lines in 6 files, and 0 after.
- **The wording:** `git grep -ciE "walk entr|the walk.s|walk.s (two|L4|leg)|walk home|walk-world|walk(-| )alone|walk
  reader|walk ones|in a walk runs|straight and walk|kind=\"walk\"|controlled ones and the walk|.walk. \(the L4 leg|L4
  walk" -- scripts tests/journeys docs/developer docs/operations research`.
  - It gives 38 lines in 11 files at link 1's commit, and 0 after.
  - At `6e2eb83bb` it gives 39 in 12; the 39th is `e2e/dataset.yaml:2`, which link 1 rewords.
- **The wrapped comment:** `git grep -c "walk's decisions" -- scripts/offline_world.py` prints
  `scripts/offline_world.py:1`, and nothing after.
- **The five files that hold no scoring walk:** `git grep -ciw walk -- scripts/last_green.py scripts/leg_store.py
  scripts/gate.py scripts/gatehouse/graph.py scripts/gatehouse/offline_legs.py` gives 27 lines in 5 files, and 0 after.
- **The mixed files, which keep the scoring walk.** `git grep -ciw walk --` each:
  - `scripts/offline_run.py`: 47 → 28;
  - `tests/journeys/served_leg.py`: 17 → 14;
  - `tests/journeys/conftest.py`: 2 → 0;
  - `tests/journeys/test_potter_wire.py`: 2 → 0.
  - Every line left is a scoring walk on the fence list.
- **The fence holds:**
  - `git grep -cE "\bWALK\b" -- promptpotter` prints `promptpotter/domain/round.py:1` and
    `promptpotter/domain/scoring.py:1`, before and after;
  - `git diff --stat <link 1> HEAD -- promptpotter` prints nothing.
- **The store:** after the gate, the clone's `legs/nested/potter/` holds the entry `served-values` read.

### Census, ledger and parity (both links)
- **Census:** none. No fact names the member but `l4_panel`'s setup, which is re-pointed. No fact is added or deleted
  for the kind; its journeys' hunks are names.
- **Ledger:** none (§ ROWS).
- **Parity:**
  - None of the five entry points names either one: `git grep -nE "promptpotter-self/e2e|WALK_ASKED|walk entr" --
    promptpotter webapp/app webapp/components .claude` prints nothing.
  - The kind lives in the gate's cache alone.
  - A checkout resolves the research tier by name (`research/datasets/CLAUDE.md`), so `python -m promptpotter new
    promptpotter-self/smoke` mints it.
  - The old name reads "dataset not found" at start, fork and resume. No wheel ships the research tier.

## Shrink
- `promptpotter/`: none, or the two regenerated JSON assets if link 1 moved them.
- Tests: the edit to `factories.py` and link 2's journey hunks add and delete the same number of lines.
- Everything else is a rename.
- `test_lines` and `test_facts` stay unchanged, so run no `--rebaseline`.
- Per link, report `git diff --shortstat <from> <to> -- promptpotter tests webapp research scripts docs` and the two
  `complexity_ledger.py` rows, before → after.

## Owns
**By path and line, and nothing else.**

**Link 1:**
- the fixture directory (moved by `git mv`) and its five edits;
- `research/datasets/promptpotter-self/pin/dataset.yaml:4`, `:20`, `:28`;
- `research/datasets/CLAUDE.md:15`;
- `scripts/leg_store.py:36`, `:70`, `:190`;
- `scripts/offline_run.py:63–64`, `:311`, `:2658–2661`, `:2873`;
- `tests/edges/factories.py:277`, `:298`, `:304`;
- `docs/developer/offline-run.md:16`, `:63`;
- `paper/README.md:131`;
- the regenerated files of § Link 1's holders.

**Link 2:**
- `scripts/last_green.py:40`;
- `scripts/leg_store.py:17–21`, `:48`, `:69–70`, `:119`, `:165–177`, `:191–193`, `:197–199`, `:210`, `:217`;
- `scripts/offline_run.py:59`, `:2109–2112`, `:2137–2139`, `:2660`, `:2702–2705` (ruff makes `:2705` three lines),
  `:2772–2778`, `:2870–2879`;
- `scripts/gatehouse/offline_legs.py:2`, `:14–15`, `:23–26`, `:42`, `:52–54`, `:61`, `:64`, `:132`;
- `scripts/gatehouse/graph.py:38`, `:74`, `:76`, `:129`, `:389`, `:403`, `:419`, `:427`, `:435`;
- `scripts/gate.py:190`;
- `scripts/offline_world.py:66–67`;
- `tests/journeys/conftest.py:2`, `:42`;
- `tests/journeys/served_leg.py:15`, `:735–736`;
- `tests/journeys/test_potter_wire.py:29–30`;
- `docs/developer/offline-run.md:16`, `:20`, `:63`, `:82`;
- `research/datasets/CLAUDE.md:15`;
- `docs/operations/gate-readings.md:16`, `:80`, `:82`, `:151`, `:219`.

**Shared with chains abreast, and how each lands beside this one:**
- **`r01c`** (`origin/arc/r01c-listing-is-a-read`) shares no file with this chain.
  - It moves `landing_key.json` and `SERVED_CONTRACT`. `55503e4ba` is after it, so every entry re-keys there.
  - It deletes the ledger row that cites the deleted walk (`444c6beb5`).
- **S2** (`scn/r01f` @ `93168073f`, frozen):
  - its files: `scripts/offline_run.py`, `tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`,
    `docs/developer/offline-run.md` (a row at `:56`) and `scripts/complexity_ledger.py`. It does not touch
    `conftest.py`.
  - No S2 hunk is within three lines of an r30e hunk.
  - **If S2 lands first,** the second lander only re-counts lines:
    - `offline_run.py`: +1 at `:59` and `:63`; +2 at `:311`; +119 at `:2109–2139`; +127 from `:2658`;
    - `served_leg.py`: +1 at `:15`, +32 at `:735`;
    - `offline-run.md`: +1 at `:63` and `:82`.
  - **If r30e lands first,** S2's frozen hunks apply byte for byte at an offset.
- **`docs/operations/gate-readings.md`**, per those chains' briefs:
  - `r30c` edits `:40`, inside the `:14–41` entry that holds `:16`, and the `:109–124` entry;
  - `r31` edits `:229–235`;
  - an R18 chain edits `:10–12`.
- **`promptpotter/assets/behaviour_keys.json` and `estimator_corpus.json`**, only if link 1 moved them. Any chain whose
  default build rewrites them shares them.

**Not touched:** `CHANGELOG.md` (the lander's call, § Report), `webapp/package.json`, the generated contract
(`types.generated.ts`, `openapi.generated.json`), `docs/specs/code-debt-cleanup.md`, `complexity_ledger.py::BASELINE`
and `scripts/gate_upkeep.py`.

**Never touch:**
- `promptpotter/` source, and every name on § Link 2's fence;
- any `tests/journeys/` line but link 2's seven;
- any `scripts/gatehouse/` or `scripts/gate.py` line but link 2's;
- every step home;
- `r01c`'s Owns;
- `.scratch/`;
- the live box;
- the desk's or CI's leg store. The lander deletes `legs/walk/` (§ Report).

## Symptoms (each assigned; list every other one you meet)
- **This chain orphans `legs/walk/`, and the lander removes it (decided).**
  - `scripts/gate_upkeep.py::prune_caches` prunes the cache's top level alone, so `legs/walk/` (up to `STORE_KEPT`,
    3, per owner) outlives link 2.
  - It stays on every clone, and in CI's restored store (`.github/workflows/ci.yml:51–56` saves what it restored).
  - After link 2 lands, the lander deletes `.gate_cache/legs/walk/` on the desk and CI's `legs-*` Actions caches, so
    the next push builds cold (§ Report). You delete no cache.
  - Its root is "a leg store keeps what no writer names". That is `r30d`'s, under R30, and already among its inputs.
    It also covers the two below. This chain files no row and builds none of it.
- **`r30d`'s input: what eviction leaves.**
  - `Stored.used` evicts only homes holding `built.json` (`leg_store.py:160`), and `build` removes no `<key>.lock`
    (`offline_run.py:2754–2755`).
  - At the critique's read, `legs/walk/potter/658483676b8ab34048ef34a6` (30 MB) and four homes under `full/` lacked
    `built.json`.
  - At mine (2026-12-12, a desk gate building meanwhile), that walk home held one, and four `full/` homes still lacked
    it. A home without one is cut short or still building.
  - The desk's `legs/walk/potter/` holds 75 lock files (74 at the critique's count) beside 3 entries.
- **`r30d`'s input: a leg's key hashes the webapp install, which no leg reads.** `LastGreen.key` adds
  `webapp/node_modules/.package-lock.json` (`last_green.py:86`, `:115`). A scratch worktree therefore re-keys and
  rebuilds every entry it compares (§ The keys: four cold builds).
- **Said, the reasoning for `nested`:** the word is kept, beside two other uses that differ from the kind's:
  - inner campaigns an L4 outer spawns (`served_leg.py::ServedCycle.nested`, `nested_reads_as_top`,
    `offline_run.py:932`);
  - a leg's directory under its workspace (`offline_run.py:362`, `offline_legs.py:123`).
  - The kind's L4 outer is neither. It is a sibling campaign run in potter's copied data root (`spawn(…, into=root)`),
    not one potter's run spawned. That shared data root is the one fact the other kinds lack.
  - The two locals the new field would shadow are renamed (`l4_trace`, `outer`).
- **Said, `smoke` kept:** it collides in wording alone, with:
  - the wheel smoke (`scripts/smoke_wheel.py`, `.github/workflows/ci.yml:80`, `.github/workflows/publish.yml:5`);
  - the box's install check (`deploy-linux/bootstrap.sh:184–200`);
  - onboarding's "First-run smoke" (`.claude/skills/potter-run/reference/onboarding.md:44`).
  - No member or symbol is named `smoke` at base.
- **Said, kept:** the fixture's `budget.usd: 0.05` stays a live STOP, and its README's cost section stays as written.
  `python -m promptpotter new promptpotter-self/smoke` still mints a paid run of it (§ Parity), and a value edit would
  move the definition.

**Push:** `arc/r30e-fixture-named-smoke`, and `wip/r30e-fixture-named-smoke` after each commit. **The commits:** two,
one per link. Each body has at most three bullets.
- **Link 1:** `refactor(offline): the degenerate L4 fixture is smoke, not e2e`.
  - the holders renamed;
  - the `l4_panel` path re-point and the four `offline_run.py` hunks (the holdout's own names);
  - each key old → new, or "every key unmoved", and the served values regenerated.
- **Link 2:** `refactor(offline): the leg store's walk entry is the nested entry`.
  - the names, old → new;
  - the holdout's hunks:
    - the three journey files (an import, the `_L4` row's kind, a kind literal, four comments);
    - `scripts/gatehouse/` and `gate.py`;
  - "every repo key unmoved". Every store entry was rebuilt cold under its new key, in the checkout and in the
    `--against` scratch worktree. The nested entry's two legs read `[]` by `moved_against` against link 1.

**Report** (common.md § FINAL REPORT; `out/r30e-fixture-named-smoke-report`). Its first line names any moved estimator.
Beside it, per link:
- every key of § The keys, old → new or unmoved, and the `--digests` lines of both trees;
- link 1's parsed-YAML equality and the served values' word diff;
- each equals-main line per leg, its derived verdict included. For link 1, add the substitution evidence for each MOVED
  request. For link 2, add the two "no base" lines and the `moved_against` output;
- each entry's cold build wall;
- **for the lander:**
  - the `git diff --stat` holdout check, per link;
  - on the desk and, by a read, on the box: list each campaign whose id starts `promptpotter-self.e2e__` under the data
    root's `projects/*/campaigns/`.
    - None is expected, because the paid spend tier ran in a throwaway home.
    - Each one found reads "dataset not found" after this lands. Only then does it want one `CHANGELOG.md` line, as the
      `promptpotter-self/dyck` removal had.
  - the desk's leg store rebuilds every entry once per link, and once more per `--against` scratch worktree;
  - **after link 2 lands,** delete `.gate_cache/legs/walk/` on the desk and CI's `legs-*` Actions caches, so the next
    push builds cold (decided, § Symptoms).
    - A closure against a revision before link 2 rebuilds `legs/walk/`, so delete it after the last such closure.
  - **any `--against` at a revision before link 2** reads the nested entry's two legs "no base". Close them with
    § Link 2's keys' closure, the tip's `leg nested <home>` against that revision's `leg walk <home>`.
    - Against `55503e4ba` it prints link 1's named moves of `walk/potter/l4` (or `[]`), and `[]` for `nested/potter`.
    - Anything else holds the landing.
