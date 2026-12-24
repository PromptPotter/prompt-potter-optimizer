# ep1: the race's threshold goes back to 0.05

You are chain **ep1**. Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `f58f37ca1`** (`origin/arc/ln18`): `git fetch origin arc/ln18 && git checkout -B arc/ep1 f58f37ca1`. Beside you: `ln19` (joins), `bl1` (the reset). Touch no file of theirs.
- **The owner's rule:** no shipped default rests on an unproven number. potter's `pobb.epsilon` and `epsilon_floor` went 0.05 → 0.02 on a replay of 120-row rounds with at most 3 arms. Replayed at the shipped size (20 rows, 5 arms, 57 recorded draws): true lift a round 3.00 on main's race, 3.01 at 0.02, 3.04 at 0.05 with the in-step blocks; the round's leader cut 4.6%, 0.4%, 2.3%; cells sent 86%, 95%, 87% of an unraced round. So 0.02 buys no lift for about 8 points more cells; the in-step blocks stay.
- **One link:** `promptpotter/assets/optimizers/potter/pipeline.yaml`: `epsilon: 0.05`, `epsilon_floor: 0.05`. Read whether the floor means anything when the two are equal; if not, say so and whether it is a dead knob, but delete nothing. The lever menu for `epsilon` keeps both values. Every document that states 0.02 as the default (`docs/methods/candidate-elimination.md` § What a race in step is worth, the ledger, roadmap, CHANGELOG) says the new value and this measurement in one plain sentence. capo-pobb: does it share the value? Leave its own alone and report it.
- **Proof:** full gate `--py --web --against f58f37ca1`; legs that move are potter's own by this value alone. Generated files remade. No paid call, no test added, no xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by scripts.
- **Push:** `wip/ep1`, `arc/ep1`, `out/ep1-report`, under 40 lines.
