# wr-shared: W's remainder, six chains landing into W before it merges (binds every `wr-*` brief)

**BASE.** `origin/release/w` at `a219de3dc`: main, then #82's series, then W's five landings:
- `595df1a17`: one `Round`, closed at its election;
- `c98035a16`: one pass family;
- `8a2f59991`: a cycle selects off its config;
- `7e11a5b22`: holds are `Hold` lines; a landing refunds what it drops;
- `a219de3dc`: status is three axes.

`common.md`'s ancestor check is against `a219de3dc`, not `origin/main` or `origin/release/next`. Report it. Every
name in those five commits' messages is current. Read `git log -5 a219de3dc` first.

**Why you exist.** W is the one wipe and the last re-key of the backbone (`briefs/backbone.md` § 4 row W). Its
first chains each built the deletion they were given and reported the rest unbuilt. You build the rest, so
that W merges whole and no later move (N13) has to wipe or re-key.
- You MAY reshape RUN data. Name every kind and file that moves.
- You MAY move a behaviour key only by a name a member binds. Name each move with its mechanism.
- A moved **decision** or **request** on an offline leg stops the chain with that leg, unless your brief names
  that move as expected.
- No SURVIVOR, CACHE or data-root row moves unless your brief says it does.

**One collapse per brief.** Your brief names ONE collapse. Build it first, before any carried row:
- In W, two chains stopped after a first link that renamed and did not delete. Do not do that.
- If the collapse cannot be built, stop and report its design, as w-rounds2 did for round 0: what it would move,
  and what it would need.
- Never put a carried row in its place.

**Equals-main** is against `a219de3dc`: `scripts/offline_run.py` writes a base home at `a219de3dc`, then
`--against` it from your tip, run from a worktree (an edit mid-run breaks the children's imports).
- The judge does not judge `potter/rebased`. Read that leg's "rebased N times" line yourself; it is 1 at `a219de3dc`.
- Two derived-file noises are known: a clock-hashed fork id in `index.json`, and `at_offset` after any record
  reshape. Name them; they are not moves.

**Running together.** All six run at once on `a219de3dc`. Each brief's **Owns** is its own; a file two briefs name is
listed here with each one's region. Anything else you need to touch, name it in the report.

| File | Regions |
|---|---|
| `domain/cycle_state.py` | wr-read: `StandingRound` and the run-standing derivation. wr-fold: `CycleState.value`, the facts accessor, the run-limits field |
| `projections/live_dashboard.py` | wr-fold owns it. wr-read: the round rows it serves, if a read shape folds |
| `views/readout.py` | wr-fold owns it. wr-read: the round shape it renders |
| `optimizers/potter/**` | wr-delta: `l1.py`, `validators.py`, `panels.py` (the delta reads). wr-config: the L2 memory and steer files |
| `application/pipeline_resolve.py` | wr-config: `LaidConfig` (the bench key's stamp). wr-scorer: `Resolution`'s scorer only |
| `initialization/session.py` | wr-scorer owns it |
| `domain/campaign.py` | wr-holds: `Group` |

The orchestrator combines the six on `release/w` and re-runs parity across the whole of W.

**Report** as `common.md` asks, and also give:
- the moves against `a219de3dc`, each with its mechanism;
- every RUN kind and file reshaped;
- package lines, `type_cycles` and `ladder_edges`, measured, with every growth justified.
