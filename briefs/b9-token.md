# b9-token: a producer's token says whether it claimed a machine (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `94820ce74e6b`.

**Why.** This closes the §06 row "A producer token does not say whether it claimed a machine". Read it first.
- `docker_host.py::reap_dead_producers` asks `docker ps` before it reclaims any dead token. On a box whose docker
  answers non-zero, every sweep after the first dead producer faults, even though a producer that never called
  `claim_machine` left no container. The box keeps 21 dead producers' locks.
- The claim is the process global `docker_host.py::_claimed`. `producer_lock.py::_tokens` keys a producer per
  `jobs_dir`, so two data roots in one process share one claim.

**Decided.**
- `claim_machine(jobs_dir)` files the claim beside the producer's lock: `jobs/producers/{token}.machine`.
  - It is a new `Kind` row in `infrastructure/data_root.py`, `Fate.MACHINE` like the lock's (`:355`).
  - `_dead_producers` splits dead tokens into claimed and unclaimed. Only claimed ones wait on `docker ps`; an
    unclaimed dead token is reclaimed with no docker call.
  - `_forget_producers` removes the claim file with the lock.
- `machine_producer` takes the `jobs_dir` whose claim it reads. Delete the module-level `_claimed`.
  - Its three callers are `connectors/harbor.py:1114`, `docker_host.py:36` and `docker_host.py:98`. They take the
    jobs dir their door holds.
  - The report's first section names each carrier: which value carries the jobs dir to each caller.
  - `tests/test_spend.py:3211,3213,3248` patch `_claimed`. They use a claim filed under the test's jobs dir instead.
- **A sweep on an event loop raises.** This closes the §06 row "A sweep on an event loop is recorded as unswept, not
  refused". `sweep_dead_cycles`'s `refuse_on_event_loop` refusal reaches the door that called on the loop. It is
  never filed as an `unswept()` fault by `reaper.py::_recorded`.

**Links.** Each link is one commit.
1. The claim is filed and keyed by its jobs dir, and `_claimed` goes.
2. An unclaimed dead token skips docker.
3. A loop's sweep raises.

**Done when:**
- `git grep -n "^_claimed" -- promptpotter/infrastructure/docker_host.py` is empty.
- A fact reclaims a dead producer that claimed no machine while `docker` fails.
- A fact calls a sweep on a loop and reads the raise.
- `promptpotter/` nets zero or negative over the chain, the full gate is green, and the digests are equal at base and
  tip.

**Owns:**
- `infrastructure/docker_host.py`, `application/jobs/reaper.py`, `connectors/harbor.py:1114` and its def.
- `data_root.py`, the new row only.
- The facts in `tests/test_spend.py` and `tests/test_security.py` that read the claim or the sweep.

**Not yours:** `infrastructure/producer_lock.py`, `store/*` and `data_root.py:24,329`, which are b9-placer's.

**Data.** A new MACHINE file kind. No SURVIVOR shape changes.
