# h1d: a stream waits on the writes it folds

You are chain **h1d**. Your brief is `briefs/h1d-a-stream-waits-on-the-writes-it-folds.md`. Read it whole with `git show origin/brief/wave-5:briefs/h1d-a-stream-waits-on-the-writes-it-folds.md`, beside `briefs/common.md`. The brief wins over this stub and over `common.md`.

- **Model: Opus. BASE: `8196c48ed`** (`origin/arc/h1f3`, release/next `0ac7a0245` with h1f3's one commit). Start with `git checkout -B arc/h1d 8196c48ed` and recount every guard there. `test_a_waiting_send_names_holds_that_were_open` is red at base and is allowed; any other red is yours. h1f4 stands on the same commit beside you and edits the sign-in defs alone (`account.py`, `accounts.py`, `browser_sign_in.py`): none is yours.
- **This run builds links 1 and 2 alone, then stops.** r24k's `FoldedLogs` is delivered but is not in your base.
- **Two halves.** Links 1 (`store/io.py`: the wait as `Listening`, the delete heard) and 2 (`jobs/reaper.py`: a watch outlives a fault, a refused deploy's end is a write) need nothing unlanded. Links 3 (each version names its writes and its next instant) and 4 (the two streams wait) need r24k: `git grep -c "class FoldedLogs" -- promptpotter` prints 1. If it prints nothing, build 1 and 2, push `arc/h1d`, report, stop. If `git grep -c "class Listening" -- promptpotter` prints 1 at your base, links 1 and 2 have landed: you are chain **h1d-2** and build 3 and 4 alone.
- **No landing key, no step, no new test function.** `SERVED_CONTRACT` moves once, in link 4, by one docstring.
- **Never beside** h1f (`store/io.py`); links 3 and 4 also never beside r24i, r24l or cmp2a.
- **A moved choice stops you; a print or a name a decision commands does not.**
- **Report** on `out/h1d-report`, complete at the tip.
- **Push:** `wip/h1d` after every commit and a `wip:` save about every 20 minutes, then `arc/h1d`, `out/h1d-report`. As h1d-2: `wip/h1d-2`, `arc/h1d-2`, `out/h1d-2-report`, never the first half's. Push nothing else. No paid call. No xdist, no WSL gate.
