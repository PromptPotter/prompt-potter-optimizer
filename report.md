# rv6: ms1, kc1 (its keys half), fx9 and the lander's two money mends, read at the tip

Tip `74877d51f`, base `11e2129c3`. Three findings, all serious: two stuck or crashed runs, one send that no cap sees.
Every proof is offline: scratch scripts over `scripts/offline_run.py` (its potter child leg, 2 rounds, 36 rows, `--hardness=4`), one process a run. No paid call. Nothing in the tree changed.

## 1. A campaign whose grader's prompt depends on a condition hangs for good at the edge of its dollar cap

**Who:** anybody with a cap and a grader part such as `model(..., render(rubric, predicted_answer=(question if hit < 1 else answer)))`. The run neither ends nor says it is out of budget.
**Severity:** serious (stuck run). **New in `40b971e35` (ms1).** The base halts properly. v0.9.2: no, it has no evaluator parts.

One campaign, one yes/no grader with `max_tokens=8192`, each cell billed $0.00002; `cond` is the prompt above, `plain` asks `answer`:
```
              cap $0.012                         cap $0.014
tip    cond   no end in 30 s (killed)            no end in 30 s (killed)
tip    plain  HALTED, spend budget reached       HALTED, spend budget reached
40b971e35^ cond  HALTED, $0.00922 counted        HALTED, $0.0112 counted
base   cond   HALTED, $0.00922 counted           HALTED, $0.0112 counted
```
Every one that ends does so in 5 to 6 s. The hung run's last line, and its money book 4 s apart:
```
send_waiting  node=approved kind=judge  waits_on=[{node: approved, holds: {usd: 0.0050955}}]
book lines 154 -> 154
```
The grader waits for the grader. The same at the ask itself (one row, a cap of 1.5 asks): held under key `8af65eab`, asked under `6b2eb531`, `TimeoutError, sent 0`; at 2.5 asks it answers.

**Why:** the row is held for the widest prompt the condition may pick, filed by that request's key. The prompt really asked has another key, finds no hold and asks for a second one. The room it waits for is its own row's hold, let go only when the ask ends. With a 1024-token grader I scanned $0.01 to $0.03 and saw no hang: there the finished cell gives back more than the ask needs.

**Root:** `application/scoring/replies.py::_held` and `::ask`. A row's hold belongs to the grader part's call, whichever of its prompts is sent; it should not be looked up by one exact request.

## 2. A run sped up during a race crashes: "scoring phase stalled"

**Who:** anybody running potter who raises the look-ahead while a round is racing. No grader and no cap needed.
**Severity:** serious (failed run). **The base does the same.** v0.9.2: no. First bad commit `3eaed43b` (arms race in step, a block at a time), by bisection over v0.9.2..base; the commit before it passes.
```
offline potter child, --press --hardness=4   (hardness only draws other answers)
tip     FAILED · Crashed: scoring phase stalled: nothing out or to take at query 6/16
base    FAILED · the same
v0.9.2  SUCCESS
tip, --hardness=5   FAILED · the same        tip, no --press   SUCCESS
```
10 other draws and bank sizes pass, so it depends on the order the rows take: 2 of 12 pressed worlds crash.

**Why:** at a press of 4 each arm sends 4 rows ahead. The next decision ranks two unsent rows in front of them. The 4 rows already back still fill the press, so the row the race waits for may not be sent, and nothing is out. Dump at the stall: arms 0 to 2 hold rows 6, 17, 15, 14 back, lack 7 and 24, which are next in order, and have nothing running.

**Root:** `application/scoring/walk.py::Walk.sendable`. The bound on look-ahead should count against rows past the decided ones only; a row a decision has sent is owed its send. Letting decided rows pass, in memory only, turns both crashing worlds into SUCCESS.

## 3. A DSPy program on a model class that answers in its own `__call__` sends outside `max_calls` and every hold

**Who:** a DSPy user whose program runs an `LM` subclass that overrides `__call__` without `super()` (a gateway client of their own, say). Its calls reach no hold, no cap and no `max_calls`.
**Severity:** serious (money). **New in `81838054c` (ms1).** Its report lists the class as "not seen by the DSPy door", but not that the door before it did see it. v0.9.2 not run.

One cell, `max_calls: 1`, a program of three calls:
```
             own __call__                              __call__ through super()
before ms1   sends 1, CellHaltedError (max_calls)      sends 1, CellHaltedError
tip          sends 3, scored 1.0                       sends 1, CellHaltedError
```
Such a class reports no usage on either tree, so the bill was blank before too. What is lost is the stop.

**Root:** `connectors/dspy_module.py::_lay_door` lays the door on `BaseLM.__call__`, which such a class never reaches. `_metered` holds the program's own model, whatever its class, and should own the door for it.

## Claims tested and true

- **(a)** An unconditional grader: held once a row, asked, let go; the book's holds close at a cap, at a finished run and under an L4 outer.
- **(a)** A DSPy 500 is sent again under one more hold and billed once: 2 sends, 1 bill, 1 call of `max_calls`.
- **(b)** Caps of $0.012 to $0.03 with a grader end HALTED or SUCCESS, never past the cap. At a cap below one send the last send alone goes past ($0.00018 on $0.0001): written so in `spend_book.py::_admits`, same on base and v0.9.2.
- **(c)** Terminal, export and event lines agree for a graded run: $0.01723 by kind, by node and in total. For L4 the account's book sums to what the terminal states at every cap tried ($0.00216, $0.0036, $0.0054, $0.00738, $0.00972).
- **(d)** Each connector's `sent_keys` was read against the request it builds: they match for dbllmbench, harbor, dspy and L4. The refusal of an undeclared key is one check at the start, on every connector.
- **(e)** One unchanged definition launched twice: the second replays 74 of 74 cells and sends only its 2 optimizer calls.
- **(f)** An L4 outer whose inner run stops on the ceiling files no row for that cell and stops itself on `spend_budget`, naming the inner campaign; the cells scored before it keep their rows, and the partial run's money is in the total.
- fx9's mean for a row never sent, and the reserve and payer mends (`0af8b3019`, `eae24310b`): read, consistent; not re-run.

## Seen, not proven

- `Evaluator.may_ask` leaves out a prompt that needs another grader's reply, so that ask is unheld too and may wait on its row's holds as in 1.
- A row whose widest prompt has no kept reply is held for it even if the reply it really needs is kept: a replay could be refused at a spent cap.
- `_refuse_unsent_keys` reads the provider a node starts on. I did not look for a search that moves the provider to one that drops a key.
- A DSPy call that times out after leaving files 0 unread sends, on tip and base: ms1 has this row filed already.
- Harbor's refusal of a provider reads `{where}:{provider!r}`, with no space after the colon.

## Not read

TermNorm's side of its key table (its repository was not open here), so `_SENT` and `_DROPPED` are untested against the server. Harbor and dbllmbench cells were not run. Not driven: Ctrl+C, a fork, a relaunch or a moved ceiling with sends out; the account page and dashboard's own figure for spend; a resume of an inner run its ceiling stopped. Commit `a3ff2ac8c` past its keys half.
