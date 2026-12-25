# rv4: what a call is held at, billed at and filed as

Base `2f30c5239` (checkpoint 18), tip `2fbe1c606` (`arc/ln28`). Nothing in the tree was changed. Every proof is a scratch
script run on both trees, offline. **Five findings, all new against the base.** No paid call.

## 1. A Harbor agent that once writes a long reply can be refused every later turn, pays for a useless summary each time, and is then graded as if it had failed the task
**Serious** (wrong number, wasted money). From `0389d5fbe`. The base stops the cell and says why; v0.9.2 does too, by reading.
Harbor's real terminus-2 0.22.0 loop over `_AgentModel`, scripted replies, 14 turns, `context_limit: 35000`, third reply 30 KB (7.5k tokens):
```
tip   asks: sent ×3, refused (42010 > 35000), refused (36916 > 35000), sent, refused (36163), refused (36190), refused (36916), sent, …
      paid calls: 3 turns, then 11 "Briefly continue this task" summaries; no command runs again
      the agent ran to its turn limit; the cell's failure: none stated     history as terminus-2 counts it: 11353 tokens
base  paid calls: 3 turns; CellHaltedError: … asked to send about 42010 input tokens, past the `context_limit: 35000` …
```
We count the agent's own reply in bytes; terminus-2 counts tokens, sees 23k free and cuts nothing. So its full summary and
its fallback turn are both past our limit, and it goes on with "Technical difficulties". Same at 28000/30 KB and
32000/27.5 KB. At 40000 the summary fits and the agent recovers, as the CHANGELOG says; `hd1` proved one such case.
It can also happen at a model's own window, on a history near it (by reading: the count is the same).
**Right:** the reply is counted at the tokens it was billed for, and the agent goes on; one that cannot is halted, as before.
**Root:** `connectors/harbor.py::_AgentModel._sized` owns how large a request is. It should count a reply it was itself billed
for at that bill's output tokens, and only text nobody counted in bytes.

## 2. A relaunched campaign that forks itself may spend past the host's allowance
**Serious** (the host's money). From `514d116b6`. The base has the shape for a raise, not for a relaunch. v0.9.2 not run.
$10 coupon, the cycle drew $4, relaunched with no dollar ceiling, then `cut_run_fork` (a resume's divergence or an optimizer's rebase):
```
tip   relaunched on its cycle: coupon left 6.00; job's hold 10.0; $1 cells its book admits: 6
      forked itself:           coupon left 6.00; job's hold 10.0; $1 cells its book admits: 10
base  forked itself:           coupon left 6.00; job's hold  6.0; $1 cells its book admits: 6
```
The hold was raised by the $4 the old cycle drew, since its book counts that against it. The fork's ledger starts at zero and
the hold is not restated, so $4 more goes out. A dollar ceiling hides it: the run's share binds first.
**Root:** `llm/spend_book.py::SpendBook._spent(host=True)` counts a CYCLE's draws against a JOB's hold. It should count what was
drawn under its own hold, as `Money.drawn_under` and `Money.kept` do. `past_drawn` then has no reason to exist, in
`admit` or in `_reserves`.

## 3. The same raise holds past spend twice, so another launch that fits is refused
**Serious** (money held wrongly). Same commit and **same root as 2**. The base has it for a raise only. v0.9.2 not run.
$10 coupon; run 1 spent $1.80 and paused; relaunched at $3; then another campaign asks for $2:
```
tip   run 2 up: drawn 1.80  held 7.80  left for another launch 0.40
      REFUSED: The host's allowance: $1.80 drawn of $10.00; $7.80 held by your running campaigns, …
base  run 2 up: drawn 1.80  held 6.00  left for another launch 2.20      another launch at $2: admitted
```
Run 2 can draw $6.00 at most, so "$7.80 held" is untrue: the wallet nets only what was drawn under run 2's own hold.
(The base's $6.00 was too little for the run itself, which `514d116b6` rightly fixes. The two readers disagree on what the hold means.)

## 4. One held-out row that failed before it called a model stops a run under a dollar cap
**Serious** (stuck run). From `8a1039d73`; `cb1` names the consequence as a thing to know. v0.9.2 has no such rule.
Who: a DSPy program that states no `max_calls` (it is opt-in), or an L4 seat. There `node_figures` is `None`. Nine held-out rows at
$0.002 and one whose program raised first (0 sends, none unread), through `recorded_amount`, `set_aside`, `hold`:
```
tip   set aside: None    next $0.01 call under a $5 cap: SendRefusedError NO_RATE … cannot be enforced, since what its job's
      hold counted is unknown (an unknown dollar figure set aside for the bench). Lift the dollar cap …
base  set aside: 0.018   next $0.01 call: sent
```
The run ends `no_rate` right after its original's held-out pass, and the page's text says no rate bounds the call and to use a
priced model. The model is priced; the user is told to give up the cap. The base's $0 for the row was wrong too, but small.
Proven on those three functions, not through a whole run.
**Right:** the row is set aside at what the pass's sent rows cost ($0.002), which is what the ledger row's own re-test asked for.
**Root:** `scoring/sample_measurement.py::recorded_amount` prices each row alone. What a row with no send would cost is the
PASS's to say: `bench/line.py::_to_send_again` should give it the figure of the rows its point did send.

## 5. A row's grader on the account's own key is held on the host's allowance
**Serious** (refuses work that fits, with a wrong reason). From `3d6cfb077`. The base sends both.
Grader `a` on the account's own OpenAI key (up to $0.0110), `b` on the host's OpenRouter key (up to $0.00014), $0.005 left of the reserve:
```
tip   sent=[]  HostAllowanceExhaustedError: a + b on ga + gb was not sent: it may cost up to $0.0111 and the $0.00500 this
      run's reserve of the host's allowance …
base  hold a $0.0110 on user, hold b $0.00014 on host; sent=[ga, gb], billed $0.00030        (`b` alone is sent on both)
```
The host would pay $0.00014 of it. While such a row is out, it also keeps the host's allowance from other work.
**Root:** `scoring/replies.py::_held` files one hold with one `paid_by`, "host" if any ask is. A row's hold should state what
each payer may pay: one per key source, taken together.

## Claims tested and true
- **Money book, filings killed at every point:** 40 shared books, two processes each, 37 killed at some step of a filing (half-written lines, cut checkpoints). A cold reader off the checkpoint equals a whole fold on every field, 40 of 40.
- **Speed, 20,000 lines, each tree twice, alone:** the slowest filing 47–75 ms at the base, at most 3.7 ms at the tip. A cell with two graders, median 14.6/14.3 ms, then 13.2/12.9 ms.
- **Graders:** none, one, two and three; a text that grows with the answer; behind a condition; HTTP 400; a timeout; a cell given up while one is out; asked again with one reply stored; two rows with one ask. Same sends and bills as the base, nothing left held but the given-up call's unread bound.
- **A row's one hold covers its asks:** never below the largest set a condition lets out, a retry included.
- **An unknown price beside a priced one:** the row is refused before any send under a dollar cap (the base sent one first); with no cap both go.
- **A cell's row is what its book holds:** after a billed 500 (once, twice), one half read, one that says nothing, one with no price, a 422, and a 500 then a timeout.
- **Killed between hold and settle, swept, relaunched:** the $1 call out counts as spent, the dead job holds nothing, the relaunch admits 3 more $1 cells of $5 after $1.50 (same as the base).
- **Two relaunches at once:** one is admitted, the other told the cycle is busy, and one hold stands.
- **A grant lowered, raised or restarted while its run is live:** same as the base; the live run keeps the hold it was given.
- **DSPy judge set by `dspy.context`:** booked at its own rate ($0.012 beside the program's $0.0012); the base booked nothing. A judge on a provider we do not know ends the cell unsent; the base sent it unbilled.
- **Harbor's failure names** all exist in the installed 0.22.0.
- **An upgrade under a live run:** a late import after `current` moved comes from the run's own release (from the next one at the base), and `update.sh` deletes no release while a job holds spend (read).
- **Ctrl+C while a task is being ended** is raised once the task is done; without one the caller goes on.
- **`grant.json`:** v0.9.2 filed the same face on the book, so no account loses its grant.
- The tree's own tests for this area pass at the tip (17 files, run in three parts).

## Seen, not proven
- **Declared, not counted:** with room for one of two $0.011 graders, the base sent both in turn and the tip refuses the row, also where the second stands behind a condition that is never met. The CHANGELOG says "paid for together", not that a run stops earlier for it.
- A 500 with a web search, then a 200 with one, on a graph that declares none: the stop's text names the last search's cost only ($0.005 of $0.009). The book has both.
- Vibe's `ApiConnectionError` is in no row of `_PROVIDER_FAILURES`, so a lost connection may be graded as the agent's own end.

## Not read, not run
- No page or terminal was opened: "what the page and terminal say" rests on the tree's own tests and on the refusals quoted here.
- A held-out pass stopped halfway and asked again was not driven whole; only its pricing was (finding 4).
- No offline leg was run base against tip: `ln28` lists the moved legs, and I did not check that list.
- `domain/head_to_head`, the offline scripts and `webapp/` were not read. Harbor was not run in Docker.
