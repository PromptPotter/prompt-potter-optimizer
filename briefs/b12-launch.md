# b12-launch: a launch is one object through its states (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `adfdae41d`.

**Why.** BACKBONE concept 19 (§ 11 item 1, b6-launch) says: "one LaunchRequest, no subclass, one opened source, one
mint-and-hold". A CLI `new` passes through nine carriers:
- `LaunchRequest`, then `Admitted` with `Asked`, then `OpenedSource`, then `CyclePlan`;
- then `HeldLaunch`, `Launched` and `PreparedRun`, and finally `Cycle`.

The same fact lives in several of them at once:
- `mode` in `Admitted`, `HeldLaunch` and `JobSpec`;
- `launches` in `Admitted` and `Launched`;
- `hosted` in `Inline` and `LaunchRequest`;
- `hop` in `HeldLaunch`, `Session` and `JobSpec`.

`StartAnswer = Admitted | Launched` and its three `isinstance` forks (`commands/launching.py:455,507,510`) exist only
for the split. `LaunchRequest.planned()` and `stand()` already `replace()` it, so it is one object over states. The
recon at `adfdae41d` is in `.scratch/wave-10/recon-stages.md`; read it first and do not re-derive what it measured.

**Links.** Each link is one commit, gate-green on its own, with every leg UNMOVED and derived UNMOVED. A link that
stops lands the links before it.
1. **The copies go** (recon § 3, about −35).
   - `open_cycle.py::PreparedRun` goes: `origin` and `framing` ride back from `open_launch`, and `dataset` is
     `session.drawn.search`.
   - `stages.py::Asked` goes: its two fields are `Dispatched`'s.
   - `LaunchRequest.source` becomes the `closing: AsyncExitStack` it is read for (`mint.py:954`). Drop
     `OpenedSource.claim` only if no reader holds it: `mint.py:960,975` read `MintAsk.claim`, which is a different
     class.
   - The riders: `Cycle.optimizer`'s and `CyclePlan.optimizer`'s delegates become one `Launch.optimizer` property
     (recon § 4), and `bench/task_context.py::checkin_provider` is inlined at its 2 callers.
2. **One answer.** `StartAnswer`, its union and its three `isinstance` forks go: a start answers one type.
   `HeldLaunch.mode` goes, read off the object that carries the mode.
3. **`Admitted` is a state of `LaunchRequest`** (about −25). Its `openings` ride the request, as `planned()` and
   `stand()` already do, and `asked`, `mode` and `inline` stop being copied.
4. **`HeldLaunch` and `Launched` merge into that object** (about −30).
   - Each of the five entry points must launch through the one object: CLI `new`/`resume`, `/potter-run`,
     `application/embedded_run.py`, REST (`run_job`, which rebuilds in a new process from `JobSpec`) and the webapp.
   - `JobSpec` stays the process boundary's wire.
   - **Stop rule:** if an entry point needs a second door or a fallback to reach the object, stop at link 3 and name
     that entry point and the field it lacks.

**Done when:**
- `git grep -nE "class (Asked|PreparedRun)\b|StartAnswer" -- promptpotter` is empty.
- `git grep -nE "isinstance\([^)]*(Admitted|Launched)" -- promptpotter` is empty.
- Links 3 and 4: `git grep -nE "class (Admitted|HeldLaunch|Launched)\b" -- promptpotter` is empty, or the report says
  which link stopped and why.
- `promptpotter/` nets negative (target −100 if all four links land), the full gate is green, every leg reads
  UNMOVED with derived UNMOVED, and the digests are equal at base and tip.

**Owns:**
- `application/initialization/{stages,mint,open_cycle}.py`;
- `application/commands/launching.py`, `application/queued_launch.py`, `application/runner/entry.py`;
- `presentation/cli/commands/launch.py`, `application/embedded_run.py`, `application/inner/spawn.py`;
- `application/bench/cycle.py` (`optimizer`), and the `Cycle.optimizer` readers named in recon § 4;
- `application/bench/task_context.py::checkin_provider` and its two callers;
- the `JobSpec` lines its fields move (`jobs/launcher/held.py`).

It also owns these files' call lines in `tests/`: `factories.py:662–689`, `test_spend.py:842,1659`,
`test_security.py:4135,4494`, and the `Inline()` sites.

**Not yours:** the `sends_on` second select (`mint.py:929`). It nets 0 lines and needs `MintLaid` to carry the
selection, so file it as a row if you see its root.

**Data.** None: every type here is in-process. If `JobSpec`'s on-disk shape moves, stop and report it, because it is a
job file and a survivor (`store/data_root.py`).
