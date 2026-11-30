# b10-token2: a cell's container reads its jobs dir off the bound account (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `98e2c9cc0f`.

**Why.** Critique 7: the home has four carriers. b9-token threaded the jobs dir to a cell's container through the
workload:
- `domain/connector.py:144`'s `InProcessWorkload.jobs_dir: Path | None = None`, set at `initialization/wiring.py:229`;
- `connectors/harbor.py:1038`'s `_Episode.jobs_dir`, copied at `:1092`;
- `infrastructure/docker_host.py::machine_producer(jobs_dir: Path | None)`, whose `None` only raises.
A cell runs under its run's scope (`runner/entry.py:208` binds `RunScope.account`, which is the run's `Stores`), and
`asyncio.to_thread` carries the context. So the container reads the jobs dir where every send-path reader reads its
account: `held(bound_account("a cell's container"), Stores).jobs_dir` (`infrastructure/run_scope.py`; see
`llm/wallet.py:128`).

**Decided.**
- The cell-side callers read the bound account:
  - `harbor.py:1116` (`machine_producer`) and `:1120` (`producer_scratch`);
  - `dbllmbench.py:414` (`producer_scratch`) and `:437`;
  - `docker_host.py:106`'s container label.
- `claim_machine(jobs_dir)` (`wiring.py:221`) keeps its argument. It runs at the launch's opening, which holds the
  `Stores`, so `producer_scratch` and `machine_producer` keep a `jobs_dir: Path` parameter, never `Path | None`.
- Delete `InProcessWorkload.jobs_dir`, its set at `wiring.py:229`, `_Episode.jobs_dir` and its copy.
- **First, confirm** that every cell-side caller runs under a bound account: a world leg, and the harbor and dbllmbench
  facts. If one does not, stop at that caller and report which door enters a cell outside a scope. Do not add a
  fallback.

**Links.** One commit.

**Done when:**
- `git grep -n "jobs_dir" -- promptpotter/domain/connector.py promptpotter/connectors/harbor.py` names no field.
- `git grep -n "Path | None" -- promptpotter/infrastructure/docker_host.py` is empty.
- `promptpotter/` nets negative, the full gate is green, every leg reads UNMOVED, and the digests are equal at base and
  tip.

**Owns:** `infrastructure/docker_host.py`, `connectors/{harbor,dbllmbench}.py`, `domain/connector.py:144`,
`initialization/wiring.py:225–231`, and the facts in `tests/test_spend.py` and `tests/test_security.py` that build a
workload with a jobs dir.

**Not yours:** `infrastructure/llm/spend_book.py`, which is b10-book's, and the rest of `wiring.py`.

**Data.** None.
