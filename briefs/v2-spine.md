# The best architecture for PromptPotter: one spine (2026-11-30, my answer to the operator)

**The shape.** Commands come in, events are appended, state is folded from them, workers react to them, and views
project them. Ports sit at the edge.

1. **Logs are the reality.** Each subject has one append-only log of typed events: an account, a campaign and its
   cycles, the archive. A log is the only write path. Everything else is a view of the log, a rotation of the same
   facts.
2. **State is a pure fold** of its log, in `domain`. Folds include the cycle's state, the account's book (money)
   and its holds. A fold has no I/O and no copies. An object that carries in-flight state between functions
   (`LaunchRequest` → `Admitted` → `HeldLaunch` → `Launched` → `PreparedRun`) is a missing event plus a fold.
3. **Commands are the only way to change anything.** One dispatcher validates a command against the folded state
   and appends events. All five entry points send commands, and nothing else.
4. **Workers do the slow work.** The run loop is a worker:
   - it reads the cycle's fold, asks the optimizer (a manifest: a pure-ish function of that state), scores through
     the connector, and appends the results;
   - a crash and a resume are the same thing: refold and continue;
   - the process boundary (REST spawning a run) is a worker picking up `RunAdmitted`, with no `JobSpec` carrier.
5. **Money is one event family on the account's log:** Priced, then Held, then Charged, then Released.
   - The balance, the ceiling and the quota are folds.
   - Every spend decision reads that one fold.
   - A dead process's hold is proven dead by the kernel lock its worker held. The code keeps no clock for death
     (corrected by `design-host.md`), so this is not a timed lease, and not a lock file plus a machine claim.
6. **Ports are the only I/O:** a user's systems (connectors), LLM providers, identity and storage. Inside, nothing
   reads the environment; the edge hands in an opened account.
7. **Views are projections of logs.** They are served, and surfaces only word them.

**Why this one.**
- **Every change has the same recipe:** an event type, a fold clause, a command handler and a view field. An AI
  assistant adding a feature always touches those four predictable places, and a reviewer sees the same shape
  every time.
- **No indirection is possible:** a fact is an event, its meaning is one fold clause, and it reaches a surface
  through one view.
- **Performance comes for free:**
  - folds are cached as snapshots;
  - the content-keyed archive makes replays free;
  - workers parallelize;
  - there are no env reads or locks on the hot path.

**Before and after, where the repo is today.**

| | Today | After |
|---|---|---|
| Cycles | `CycleEventLog.append` is the sole writer, and run state is derived | (already the spine) |
| Commands | the account's command log, one `CommandDispatcher` (decisions § 0001) | (already the spine) |
| Spent | a fold of spend facts (§0.5) | (already the spine) |
| Holds | "a claim is the holds fold's" | (already the spine) |
| A launch | nine carrier types | one command, one event, one fold |
| Money | 10 files across 6 directories, plus producer lock files, machine claims and a jobs dir | one event family and one fold |
| Identity and home | `Root`, `Stores` and env reads | the account opened once, at the edge |

The half that exists is right. The overhaul kept reshaping the other half (jobs, runner, store, initialization)
because the target was a module tree, not this spine.
