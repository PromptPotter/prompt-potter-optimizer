# h1c: the registry's capacity is a number

You are chain **h1c**. Your brief is `briefs/h1c-the-registrys-capacity-is-a-number.md`. Read it whole with `git show origin/brief/wave-5:briefs/h1c-the-registrys-capacity-is-a-number.md`, beside `briefs/common.md`. The brief wins over this stub and over `common.md`.

- **Model: Sonnet (a decided sweep). BASE: `origin/release/next` at your claim, with b2c landed** (the brief's first guard; false: stop). Start with `git checkout -B arc/h1c origin/release/next`; record the sha and recount every guard there.
- **One link:** `JobRegistry.__init__` takes `capacity: int`, its uncalled `capacity` method goes, and the 16 test sites pass a number.
- **Nothing moves:** the keys, `SERVED_CONTRACT` and `--digests` are equal at base and tip. No new test function.
- **r24g is finished** (`arc/r24g`) and not in your base: its `tests/edges` lines are other lines; the lander merges.
- **Report** on `out/h1c-report`, complete at the tip.
- **Push:** `wip/h1c` after every commit, then `arc/h1c`, `out/h1c-report`. Push nothing else. No paid call. No xdist, no WSL gate.
