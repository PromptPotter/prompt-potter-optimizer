# tests: the charter

**The default is no test.** Every test is lines and seconds each landing pays. This binds pytest and vitest alike.

## When a test exists

1. **Its loss is SILENT and CANNOT BE UNDONE:** money misspent or misbilled (an over-hold refuses visibly, so it is
   not this) · paid measurement lost, or a wrong number in a decision or a filed record · a resume that decides
   otherwise · a leak across an account, past auth or past a prompt fence · data kept that must go, or an audit line
   lost · a file dropped or torn at a landing or a write · a command body other than the one shown. A 500, a dead
   button, a wrong word, a moved shape or anything a re-run fixes is found in use and fixed there.
2. **Nothing cheaper holds it.** The first of these that does is the guard, and no test is written:
   - the type refuses the wrong state, or one refusal at the one door does;
   - the server serves the value, so the client derives nothing;
   - the owning module checks itself, at import or at its choke point
     ([`application/CLAUDE.md`](../promptpotter/application/CLAUDE.md) § Registries complete at import), never a
     repo-wide scan. ONE fact pins the guard of an admitted loss;
   - a gate check reads it, the behaviour keys included. A key names a decision that moved, never one that was
     wrong when it landed;
   - a leg carries it: `journeys/served_leg.py::INVARIANTS` reads every leg. An invariant cannot judge the function it
     calls, so such an oracle keeps one known-answer table.
3. **Then one fact, at the lowest tier that can state it**, and at that tier alone. A case is a row, never a function;
   one property over any ledger beats a case per optimizer.

**Never a reason:** reverting the fix fails it, it was red at base, a review asked, it covers a branch, it is cheap.

A change that replaces a mechanism deletes the facts that pinned it in the same commit. A raise of
a `tests_` count of `scripts/complexity_ledger.py` names its admitted loss in its `Size:` line.

## The holdout

**A change's author never writes its judge** (operator, 2026-12-12). The judge is `tests/journeys/` and the `Leg` rows
of `scripts/offline_run.py`.

- A code change that breaks the judge stops and reports. Only an import or a renamed call moves with it, each hunk
  named in the commit body; the lander reads `git diff --stat <base> <arc> -- tests/journeys scripts/offline_run.py`.
- A new scenario or invariant, and a cut of the suite, is its own change. It lands first where it holds on the code as
  it stands; else it is frozen on a branch the code change is based on.
- "This change moves no decision" is no test: the offline run proves it
  ([`offline-run.md`](../docs/developer/offline-run.md)).

## Three tiers, picked by directory

| tier | the fact | its shape |
|---|---|---|
| `rules/` | a pure decision whose wrong answer is silent and which no leg reaches | a table, one function per rule; no fixture, home, network or event loop |
| `journeys/` | what holds over the REAL optimizers | a rule over every leg `scripts/offline_run.py` laid (`journeys/conftest.py::legs`) |
| `edges/` | a loss at a door or on disk: landing, archive, money at admission, accounts, OS locks | through the production door on `world`, one fact per door per loss |

- An admitted rule reachable only through a walk becomes its own production function (`intelligence/rasch.py::most_informative`
  is the model), never a test seam.
- No walk is replayed by hand in pytest and no cycle is seated by hand: a missing scenario is a leg knob
  (`scripts/offline_run.py::Knobs`).

## The world (`tests/world.py`)

- `world` gives a fact its own data root and a network answered by `scripts/offline_world.py`; `world.net` is its
  `Router`. `await world.campaign()` runs one potter round on 24 rows, `await world.minted()` runs none.
- **A run several facts read is run once** (`ran_24`): a writer takes `world.adopt(ran_24)`, a reader takes
  `with ran_24.reading() as stores`, which fails on a write.

## Budget and shape

- A test is ≤ 60 lines and ≤ 2 s; a file stays under ~800 lines and is named for the production path it proves. An
  extra (dspy) is imported in a child alone, spawned by `scripts/offline_world.py::child`.
- One function per independent fact; a table is a `for` inside it. <!-- probe: git grep -cE "parametrize" -- tests/*.py == 0 -->
- A helper lives with its one reader, in `<area>_world.py` or `<area>_values.py` for its tier's area, or in
  `factories.py`. A fact never leans on state another left.
- `monkeypatch`, no pytest-mock. <!-- probe: git grep -cE "mocker" -- tests/*.py == 0 -->
- The network is never a stub client. <!-- probe: git grep -cE "setattr\(.*get_llm_client" -- tests/*.py == 0 -->
- A strict model is built for real through `factories.py`, never a `SimpleNamespace`: that survives a renamed field.
- A spy on a process global lives in `with monkeypatch.context()`: pytest's own cleanup uses `os`. <!-- probe: git grep -cE "monkeypatch\.setattr\((os|shutil|time)," -- tests/*.py == 0 -->
- No test waits on the wall clock (`edges/factories.py::jumping_clock`). <!-- probe: git grep -cE "time\.sleep\(" -- tests/*.py == 0 -->
- `factories.py::measurement` stamps an `objective` that DIVERGES from `fitness` on purpose; pass `objective=fitness`
  where they are equal.
