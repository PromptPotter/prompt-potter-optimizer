# r16f: a figure states what was counted

All four links built on `2a7ecf5d0`; `arc/r16f` = `5962a397e`. No optimizer's decisions or requests moved on any leg.

| link | commit | promptpotter | webapp | tests |
|---|---|---|---|---|
| 1 | `ba2d52792` | +17/−17 | 0 | 0 |
| 2 | `c211fa7ea` | +62/−35 | 0 | 0 |
| 3 | `6783e0ca4` | +198/−115 | +49/−47 | +648 (step home) |
| 4 | `1383d1f7c`, `e0c9d0a39`, `5962a397e` | rest | +4/−3 | 0 |

Whole arc: `promptpotter/` +405/−204, so it **grows**; `package_lines` 114676 → 114877 (BASELINE raised in links 2, 3, 4). `test_lines` 17540 and `test_facts` 239 unchanged; no fact added.

**Keys.** L `b4a64a69a794c846` → `49c6816d50b56cd1` (link 3 only). P `6a3f2e02a4acefb4` → `c43ba1544a1512c5` (link 3) → `81e073b56ceaddcf` (link 4, two field descriptions). `p_served` 7 → 3.

**Gate at `e0c9d0a39`** (`gate.py --against 2a7ecf5d0`, 33 checks), four red:
- `doc-claims`: base's, the ledger cites `domain/archive_row.py::Grading`, which B2 deleted.
- `journeys`: 56 pass, 1 fails, base's red fact (below).
- `equals-main`: derived files only. A reported zero cache read now reads `c0%` where base read `c?`; unreported parts read null; `incurred_unpriced_tokens` is gone; `potter/arms-unread` words its replay bound as unreported.
- `surface-ledger`: `package_lines`, raised by the last commit and green alone there. The full gate was not repeated after that one-number commit.

**Digests.** `estimator` unmoved. All five `treatment:*` differ from base's committed values because base's `behaviour_keys.json` is stale: base's own offline run writes the same file and gives the same digests.

**The red fact: nothing is dead.** A grader's send can still wait on a cell's hold; the leg stopped showing it. Holdout patch below; with it on the tip, all 57 journey facts pass.

**Please look at:**
1. Link 4 is three commits, not one. The first changed a prompt's spend line through `bench/node_context.py`, outside the file set; the second undoes that. Auto mode blocked amending the pushed commit. Squash at the landing if you want one.
2. `bench/fork.py` is outside the file set too: link 3's retype forced it.
3. Admission still reads an unbounded unread replay as nothing, by the operator's word. The run is admitted, and its first send is refused.
4. No offline leg holds an unbounded part, so the refusal is proven by a throwaway probe alone.

---

# Appendices

## Probes, before → after
- **1:** `git grep "unpriced_parts or 0"` 1 → none; the default count 1 → none; `SpendBook.spent.unpriced_parts` 0 → `None`.
- **2:** `usd_sum(self.(used|rate_priced|incurred)_usd` 4 → none; cold against checkpointed `spend_metered` differs on 79 of 200 cases → 0 of 200.
- **3:** `p_served` 7 → 3; `row.spend` in `HeadToHeadVerdict.tsx` none; the step's zero probe prints nothing; `KindSpend.reasoning_tokens` 0 → null where none was reported; `Budget.plus` none; a `StopSpend` round trip is equal, parts `{usd, tokens}`.
- **4:** `reserve_usd or 0.0` 1 → none. A $1.00 `search_incurred` share with an unread replay and no bound: base counts $0.00, `fits` 100, the hold opens; tip counts null, `fits` 0, and the hold, `spent` and a spawn's room are each refused `no_rate`, naming the ledger. Its line reads "this cycle an unknown dollar figure of its $1.00 share". The coupon's own room does not depend on the unread replay. `test_host_coupon.py` is green.

## Census
- **1, filed homes of a bucket:** cycle `export.json`, draft `export.json`; `SpendCount` on `run_phase` (cycle, draft, workspace ledgers).
- **2, `UserSpend` constructors:** `bill_paid` (2), `_unpriced_of`, `SpendBook.spent`, `plus`/`less`/`ZERO_SPEND`, `records/money.py`.
- **3:** no served sum is re-summed from a JSON-parsed bucket.
- **4, over the 307 money books of the clone's leg store (base's and tips' builds):** 9 unread replays and 459 unread bills, each under a USD bound. Unbounded parts 0, so no leg's meter turns unknown. Legs holding unread parts: `capo/dropped-replayed`, `capo/interrupted-twice` (and `/new`), `potter/arms-unread`, `potter/capped-unmeasured`.

## Link 3's step
Tail step `b4a64a69a794c846` → `49c6816d50b56cd1`. Did on its home: "15 bucket token part(s) of 0 read as unreported, 5 bucket(s) without the unread field". Home `tests/edges/step_homes/b4a64a69a794c846/`: 4 files, 136,157 bytes, off the `controlled-refused` leg. Re-key it after re-chaining.

## Decided in-run
- `MeterAmount.usd_amount`/`token_amount` are typed `Any`: mypy checks the judge, and no judge line may move.
- `Filed.metered` holds a `FiledMeter`: priced, unread replays at their bounds, and whether one has none. Admission reads it as before (`admitted`); a book's count reads the unknown.
- The unknown sits in `unreported`, never `billed`, so a leg's `billed` still equals its priced bills.
- A past moment's metered line reads an unpriced part as unknown: no bound is on a ledger line.
- A set-aside filed at no figure reads unknown on the share (a base null read as $0).

## Shared definitions touched
`Budget.less`, `Amount.bound_over`, `SpendCount`, `SpendBucket`, `SpendRollup.metered` (now `count`), `metered`, `Filed`, `SpendBook._spent`/`count`/`_room`/`left`. r16h moves `replay_bound`, which this arc does not touch.

## Rows closed
- **`SpendBook._spent` states 0 parts for a count it never took**
- **`l4/proxies.py:237` reads `bucket.unpriced_parts or 0`**
- **A served USD sum depends on how its parts were grouped**
- **Four rollup fields are served and read nowhere**
- **A bucket's token parts read 0 where none was reported**
- **An unknown amount has no home in `Budget`**

Also for the lander: R24's table row and `:703` read `p_served` 3; any row citing `SpendRollup`'s four fields is re-pointed; R16's header and its sequence row are recounted, with `r16f, <date>: a figure states what was counted` among its landings.

## Rows to file
None. The symptoms below are the lander's to place.

## Symptoms
- `bench/node_context.py:427`: the prompt's "spend X of cap" leaves out unpriced bills' holds, which the cap counts. On `potter/capped-unmeasured` it says $0.113 where the cap has counted $0.904. Fixing it moves prompt text (R16).
- `application/scoring/turns.py`: "Task exception was never retrieved" for an `asking:<sid>` task ending in `SendRefusedError` when the phase stops on another row's refused ask.
- `spend_book.py::_room`: a hold out with no USD bound makes `left` null, so the dollar axis is skipped (R16).
- `spend.py::Amount`: `None` means both "unbounded" and "never learnt" (R16).
- `money_admit.py::CampaignShare.spent` leaves out what unpriced bills still hold (R16).
- `bench/line.py::_bench_counted`: the set-aside's price leaves out a bench part nothing priced (R16).
- `spend_book.py::SpendBook.spent` states `unpriced_tokens` 0 for a count it never took (R16).
- `spend.py::UserSpend.plus` sums rounded sums pairwise.
- `FlightRecord.waiting` and `CycleState.waiting` are two concepts under one word (R16, r16m).
- `docs/developer/offline-run.md:57` describes a wait `capped-graded` no longer files, until the patch below lands.

## CHANGELOG
- `### Fixed`: "A spend total no longer changes in its last digits depending on whether the run was read fresh or from a saved checkpoint."
- `### Changed`: "The head-to-head's token column shows `?` where a model never reported reasoning or cache tokens, instead of 0."
- `### Changed`: "A dollar spend cap now stops a run with a clear reason when some of what it has counted has no known dollar figure, instead of counting that part as free."

## The red fact: `test_a_waiting_send_names_holds_that_were_open`
**The path is live:** `scoring/replies.py::_held` → `spend_book.py::room` → `reading`, which waits where the ask draws on the job's own hold, settled room is above 0, and holds out fill the share.

**Why no leg shows it since B2:** `turns.py::_ScoringPhase.ask_ready` asks a row's graders only once every earlier row's cell is back. The leg's cap falls as its third cell in order answers, so every other cell has billed before the first grader holds, and nothing is out to wait on.

**The patch** lowers the cap as the walk's next row is answered, on the `graded` leg alone. With it on base, `capped-graded` files a wait of `graded` on `backend_cell`. Applied to the arc's tip in a scratch worktree, `gate.py --only offline-run` is green with `behaviour_keys.json` unmoved, and all 57 facts of `tests/journeys` pass. It is not on `arc/r16f`.

```diff
diff --git a/scripts/offline_run.py b/scripts/offline_run.py
index 9509dea8d..e46c6c49e 100644
--- a/scripts/offline_run.py
+++ b/scripts/offline_run.py
@@ -1011,7 +1011,7 @@ class Knobs:
             *([skipping(stores, self.skip_at, then_pause=self.skip_resumed)] if self.skip_at is not None else []),
             *([pausing_in_bench(stores, rounds)] if self.pause_in_bench else []),
             *(
-                [capping(stores, harness.backend, workspace, self.cap_in_walk, hold_room=self.hold_room)]
+                [capping(stores, harness.backend, workspace, self.cap_in_walk, hold_room=self.hold_room, at_head=self.graded)]
                 if self.cap_in_walk is not None
                 else []
             ),
@@ -1249,13 +1249,14 @@ def reading_aside(stores: Stores, workspace: Path) -> Callable[[], Awaitable[Non
 
 
 def capping(
-    stores: Stores, backend: FakeBackend, workspace: Path, round_num: int, *, hold_room: bool
+    stores: Stores, backend: FakeBackend, workspace: Path, round_num: int, *, hold_room: bool, at_head: bool
 ) -> Callable[[], Awaitable[None]]:
     """The cap an operator lowers as a cell is answered of a round from *round_num* on whose walk
     banked, two or more of its cells out and every cell it launched sent (one launched and not yet
     held would be refused at its hold): to what the run's book counts, what the cells out bill and
     `CAPPED_CELLS` cells more, under what the cells out hold; where *hold_room*, `HOLD_ROOM` of the mean hold of the
-    cells out more (`CAPPED_ROOM`)."""
+    cells out more (`CAPPED_ROOM`); where *at_head*, as its walk's next row is answered, whose graders are then asked
+    while the cells after it hold (`CAPPED_GRADED`): a row's are asked only once every earlier row's cell is back."""
     asked, answered = False, Counter[int | None]()
 
     async def cap() -> None:
@@ -1263,7 +1264,7 @@ def capping(
         at = current_round()
         sent = sum(asking == at for *_, asking in backend.sent)
         out, answered[at] = sent - answered[at], answered[at] + 1
-        if asked or out < 2 or not _walk_banked(stores, at, round_num):
+        if asked or out < 2 or (at_head and not backend.at_head) or not _walk_banked(stores, at, round_num):
             return
         ledger = leg_ledger(workspace)
         if sum(r.get("record_type") == "sample_started" and r["round"] == at for r in ledger) > sent:
diff --git a/scripts/offline_world.py b/scripts/offline_world.py
index bae9fe275..37d28c948 100644
--- a/scripts/offline_world.py
+++ b/scripts/offline_world.py
@@ -859,6 +859,8 @@ class FakeBackend:
         # Every cell out, in the order sent: a walk takes its rows in that order, so the first one out is
         # the one cell whose answer lands on its own.
         self.out: list[object] = []
+        # Whether the cell *before_answer* is awaited before is that first one: the next row its walk reads.
+        self.at_head = False
         # How far apart, in loop turns, cells out at once land: each its own draw of 0 to 3 times this.
         self.lag = 1
         # Each cell reports, by its draw of six, a cost that is no measurement on one of five doors (the sixth as
@@ -944,7 +946,8 @@ class FakeBackend:
                             await asyncio.sleep(0)
                         if self.acting is not None:
                             await asyncio.shield(self.acting)
-                        between = self.between if self.out[0] is cell else None
+                        self.at_head = self.out[0] is cell
+                        between = self.between if self.at_head else None
                         if hook is not None and (rest := _acted(hook, between)) is not None:
                             self.acting = asyncio.ensure_future(rest)
                         return _json(200, answer, request)
```
