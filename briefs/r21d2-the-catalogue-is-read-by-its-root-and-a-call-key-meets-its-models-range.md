# r21d2: r21d resumed. Link 1's scope reads add no piece edge; then links 2 and 3 as briefed

**This brief resumes r21d.** r21d's brief binds you wherever this one is silent:
`git show origin/brief/wave-5:briefs/r21d-the-catalogue-is-read-by-its-root-and-a-call-key-meets-its-models-range.md`.
Its ROOT, rows, house rules, census, keys, links 2–3, lander's checks and report shape all stand. Where the two
differ, this brief wins.
- Read r21d's report first: `git show origin/out/r21d-report:report.md`.
- In this brief, "the r21d brief" means that file, and § names are its sections.

**What happened.** r21d built link 1 on `origin/wip/r21d` (`0e0fbcf2d`, 35 package files, +254 / −201), and every
check passed but one:
- the probes, Proof 1 and Proof 1b;
- `--against`: UNMOVED, apart from the known `capo/interrupted` flake (below);
- `--digests`: line-equal.

The one failure: `surface-ledger` raised `piece_edges` 386 → 389. The three new edges are D2's scope reads, which run
from Pipelines up to Runs:
```
connectors/dspy_module.py -> infrastructure/run_scope.py
connectors/harbor.py -> infrastructure/run_scope.py
infrastructure/llm/openai_compat.py -> infrastructure/run_scope.py
```
The r21d brief's own probe required those reads. It was the brief's contradiction, not the runner's error.

**Decided (lead, 12-18): zero new piece edges.** Link 1 takes a fix-up (§ Link 1′) and re-runs link 1's checks. Then
links 2 and 3 run exactly as the r21d brief says.

## House rules (beyond the r21d brief's, which stand)
- **Model: Opus.** Chain id `r21d2`. Push only `wip/r21d2`, `arc/r21d2` and `out/r21d2-report`. No paid call. No new
  test.
- **BASE: `<BASE>`** = `origin/release/next` at claim: `b3c08fa44` (evd's landing) unless it moved. Record it after a
  fresh fetch.
- **Start from r21d's work:** `git fetch origin && git checkout -B arc/r21d2 origin/wip/r21d`.
  - If `<BASE>` is not `b3c08fa44`, rebase it with `git rebase <BASE>`.
  - A conflict in a generated file or `BASELINE` is resolved by regenerating, never by merging.
  - A conflict in a source file you cannot place: stop and name it.
  - If `origin/wip/r21d2` exists, continue from it instead (read `git log` on it first).
- **The holdout patch is unchanged:** `briefs/r21d-holdout.patch`. Apply it in your working tree and never stage it
  (r21d's house rule 4).
- **`capo/interrupted` is a known flake** (`r29c′` link 1 owns it). A move under `equals-main` that touches only
  derived files on a capo leg, and that a rebuild of the same tree clears, is not a stop. Report both runs.
  - r21d saw it at `0e0fbcf2d`: `samples.cached` 3→4 and `bought` 17→16 on the first build; the rebuild was
    UNMOVED.
  - A move in decisions, requests or raw, or one that survives a rebuild, still stops you, as the r21d brief says.

**WAITS-ON** (content checks; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| r21d's link 1 stands | `git log -1 --format=%s origin/wip/r21d` | `wip: r21d link 1, install files read by the caller's home` (or a descendant) |
| link 1's root is in it | `git grep -cE "enter(ed)?_home" origin/wip/r21d -- promptpotter tests scripts` | nothing |
| the three edges are in it | `git grep -c "infrastructure.run_scope import" origin/wip/r21d -- promptpotter/connectors/harbor.py promptpotter/connectors/dspy_module.py promptpotter/infrastructure/llm/openai_compat.py` | 1 each |
| the r21d brief's WAITS-ON | its table, at `<BASE>` | as it states |

## Link 1′ [no key]. The scope reads add no piece edge (fix-up to link 1)

**The decision.** Each of the three reads goes through a door its file already passes, or takes the home as an
argument where one reaches. Every claim below was read at `origin/wip/r21d`.
1. **`harbor.py::_episode` and `dspy_module.py::_ProgramCalls` read `wallet.py::account_stores(what).root.home`.**
   - Both files already import `wallet.py` (harbor `:68`; dspy `:25`). `account_stores` is
     `held(bound_account(what), Stores)`, the same account read. Pipelines → Money runs in the pieces' order, so it
     adds no edge.
   - In dspy, read it once in `_ProgramCalls.__init__`, beside `self.key = sending_key(self.provider)`, as `self.home`.
     `_admit` then hands `self.home` to `hold_ceiling`.
   - Each file drops its `run_scope` import.
2. **`openai_compat.py::request_bound(home, spec, provider, request)` takes the home as an argument.** Its one caller,
   `reuse_cache.py::LLMReuseCache.answer` (`:176`), hands the home the cache holds.
   - The coordinator preferred a home the cache already holds at construction, else an account read in `answer`.
     The code rules out both: today the cache holds only `base_dir` (`reuse_cache.py:102-104`), the archive home's
     root (`stores.py:145-146`), not `Root.home`. An account read in `reuse_cache.py` needs either:
     - `run_scope.py`, a new Pipelines → Runs edge; or
     - `wallet.py`, an import cycle: `wallet.py` imports `store/stores.py`, which imports `reuse_cache.py` at
       `stores.py:9`.
   - So `LLMReuseCache.__init__(base_dir, namespace, *, home: Path)` holds the install home from its construction, as
     `BackendClient` and `OpenAICompatibleClient` already do in link 1 (r21d D2: an argument wherever one reaches).
   - Its builders:
     - `store/stores.py:145-146` pass `home=root.home`. `root` is in frame (`:132`). The local `home` there is the
       archive's.
     - Two tests: `tests/edges/test_campaign_config.py:26` and `tests/edges/test_search_point.py:56`, each a setup
       rewire.
   - `openai_compat.py` drops its `run_scope` import.
   - **For the lead:** r16h deletes `request_bound` later. Its brief must delete `LLMReuseCache`'s `home` with it, or
     a field no one reads stays behind.
3. **The runner's Symptom, `wallet.account_stores` beside `run_scope.bound_account`, is closed at its one breach.**
   - The two are layered by design (`domain/run_handles.py`'s docstring). `bound_account` lends a protocol-typed
     handle to readers that cannot import `Stores`, and "a handle's own module narrows it at its one reader".
     `account_stores` is that one reader for the account.
   - After fix 1, every scope reader that may import `wallet.py` reads through `account_stores`. Three cannot, and
     read the protocol:
     - `telemetry.py::_at_our_rate`: `wallet.py` → `spend_book.py` → `telemetry.py` would make a cycle;
     - `send_pacing.py:517`, which reads only `tenant_id`;
     - `docker_host.py`, a Host module.
   - **The breach:** `docker_host.py::cell_jobs_dir` (`:33`) narrows a second time, as
     `held(bound_account("a cell's container"), Stores).jobs_dir`, and imports `Stores` for it.
   - **The close:**
     - `run_handles.py::RootHandle` gains `@property jobs_dir -> Path`, which `store/root.py::Root.jobs_dir` (`:67`)
       meets.
     - `cell_jobs_dir` returns `bound_account("a cell's container").root.jobs_dir`.
     - `docker_host.py` drops `held` from its `run_scope` import, and drops its `store/stores.py` import.
     - That removes a Host → Records edge.

**File set of the fix-up:**
- r21d's link 1 files: `harbor.py`, `dspy_module.py`, `openai_compat.py`, `domain/run_handles.py`.
- New to the set:
  - `infrastructure/llm/reuse_cache.py` (`__init__`, `answer`);
  - `infrastructure/store/stores.py` (two builder lines);
  - `infrastructure/docker_host.py` (`cell_jobs_dir`, two imports);
  - `tests/edges/test_search_point.py:56`, a setup rewire.

  `tests/edges/test_campaign_config.py` is already in the set.
- Any other file is a cut.

**Probes (at `origin/wip/r21d` → after):**
- `git grep -c "infrastructure.run_scope import" -- promptpotter/connectors/harbor.py promptpotter/connectors/dspy_module.py promptpotter/infrastructure/llm/openai_compat.py`:
  1 each → nothing.
- `git grep -c "bound_account(" -- promptpotter/connectors/harbor.py promptpotter/connectors/dspy_module.py promptpotter/infrastructure/llm/openai_compat.py promptpotter/infrastructure/llm/telemetry.py`:
  1 each → telemetry 1 alone.
- `git grep -cE "held\(bound_account|store.stores import" -- promptpotter/infrastructure/docker_host.py`: 2 → nothing.
- `git grep -c "account_stores(" -- promptpotter/connectors/harbor.py promptpotter/connectors/dspy_module.py`:
  nothing → 1 each.
- The r21d brief's `inspect` probe, with `openai_compat.request_bound` added to its list: prints `[]`.
- `python scripts/gate.py --only surface-ledger`: `piece_edges` 389 → at most 386.
  - Expected 385, because docker_host's Host → Records import goes.
  - Print the count. Any edge above 386 is a stop; print the edge.
  - `ladder_edges` stays unraised.

**Re-run link 1's checks, whole** (the r21d brief's § Link 1 and "Each link ends"):
1. every probe it names;
2. Proof 1;
3. Proof 1b, whose pass is that `cell_bound` names `LLM_ONLY_NODE`'s model and provider;
4. `gate.py --changed` green, `surface-ledger` included;
5. `python -X utf8 -m pytest tests/journeys -q` green;
6. `--against <BASE>` UNMOVED, under the `capo/interrupted` rule above;
7. `--digests` line-equal at base and link 1.

Then rebaseline (`python scripts/complexity_ledger.py --rebaseline`) and name each raise and its reason in the
commit body: `package_lines` and `test_lines` rise by link 1's rewires, and `piece_edges` falls. Make **one commit**
for link 1 and its fix-up. Its body names `r21d2`, link 1, and the three edges removed.

**Stop-if (beyond the r21d brief's link 1 stop-ifs, which stand):**
- `wallet.py` or `reuse_cache.py` would need a module-level import that cycles: stop and print the cycle.
- An `account_stores` read raises "no account is bound" where `bound_account` did not: stop. They are the same
  read, so a raise means the scope differs.

## Links 2 and 3: as the r21d brief says
Follow its § Link 2 and § Link 3 whole: the cherry-picks of `d9dfc1b92` and `0fccc6a92`, the step, the keys, the
proofs and the stop-ifs. Two things change:
- The step's from-key is the to-key of `STEPS`' tail at `<BASE>`, which is evd's step (`bab7c413be88e943` at
  `b3c08fa44`). Print it.
- `capo/interrupted` follows the rule above, not the r21d brief's discriminating run.

## Keys
As the r21d brief's § Keys:
- L and the served contract move at link 2 alone, part by part as it names, from what you print at `<BASE>`.
- At `b3c08fa44`, L is `bab7c413be88e943` and the contract is `56190b21bbe010b6`.
- Links 1 (with 1′) and 3 move no key.

## Report (`report.md` on `out/r21d2-report`; at most 400 words, then the r21d brief's appendices)
- **The checklist:** the r21d brief's, plus link 1′:
  - its probes;
  - `piece_edges` before → after;
  - the docker_host close.
- The rebase onto `<BASE>`, if any: what conflicted and how it was resolved.
- **Rows to file:** `capo/interrupted`'s runs, under r29c′ (never a new row). Also any cut.
- **CHANGELOG lines and rows closed:** as the r21d brief's.
