# ln11: the round after the freeze stands on ln10, and no key moved

**To land:** `arc/ln11` (399ab565a), eight commits on `470f3ca17` (`arc/ln10`). That base is not on `release/next` (`58541eb64`), as your stub names it. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

**The one thing I added to your list: ln7 is its own first commit.** The frozen tree never got ln7 (h1c, h1f3, h1f4, h1d2, r24k, r24i, r24l), and ln9 and h1d-2 are both built on it.

| Commit | What | `promptpotter/` | tests and offline world |
|---|---|---|---|
| e84844528 | ln7, `71ad67f8a..f3116ccae` | +1087/-750 | +69/-37 |
| f5aa73625 | 1. ln9 | +2070/-602 | +31/-26 |
| 5e5075793 | 2. h1d-2 | +216/-111 | +1/-1 |
| eae4afe20 | 3. r30m | +212/-237 | 0 |
| 2cb21522c | 4. cmp2c and hcmp | +478/-948 | +470/-229 |
| 50970b61e | 5. lf1 | +938/-0 | 0 |
| 48e0adff9 | 6. a landing waits for the old run | +25/-7 | 0 |
| 399ab565a | 7. ledger, roadmap, CHANGELOG | 0 | 0 |

`wip/ln11` has the same tree with two fixups unfolded. No migration code came in. No paid call.

## Gate, `--py --web --against 470f3ca17`
- **After commit 4:** 32 checks, 31 green. `equals-main` is red on `potter/arms-unread` alone, the move you expect. The harness has no way to accept a meant move, so it stays red.
  - `arm-potter`: requests, dashboard, export, readout and served moved. A start of one root is a plain search, so potter is offered the node's other levers and reads no campaign ruler.
  - `arm-capo`: requests moved, derived files did not; hcmp traced these to potter's two sends, captured in the world both share.
  - 100 legs are unmoved. Five capo legs (gated, interrupted, interrupted-twice, two `/new`) print the derived comparison alone, unmoved. New: `arm-gepa`, `joined-verdict`, `joined-needs-rows`, `root-refused-alike` (two arms).
- **At the tip:** the same: 32 checks, 31 green (7 of them unchanged since green), `potter/arms-unread` alone moved, the same files. `offline-run`, `journeys`, `pytest`, `mypy`, `vitest`, `tsc` green.
- **`--changed`:** green at ln7 (its one red, ruff format, is folded) and at ln9 (31 checks). **Not run on h1d-2, r30m, lf1 or commit 6 alone:** mypy and ruff on each, then the two full gates cover them.

## Commit 6, your ruling
On another landing key, a job that holds spend refuses the landing, naming the job, before any file is read; it is asked again under the admission gate. The sentence: let it end, or pause it where it runs (Ctrl+C in its terminal, or the server that started it), then land again.
- Probed by hand, no test added: write, dry run and `--reset` all refuse, no file is read or changed, and it lands once the job is released.
- A stamp that names no key still lands. **Not guarded:** the moment between the gate's release and the stamp.
- **By reading, not run:** a worker the old server starts on new code is refused by its own job's hold.

## Where the chains met
- **ln7, ln10:** `reset`, its report and `link_tree` stay deleted; the inventory is drawn by its read row.
- **ln9, sp1:** a member is compared on its filed `bench_defaults`, and a campaign's budget is `whole_budget`, so `pair_guard` and its callers take no root.
- **h1d-2, ln10:** a tail's cursor is `since` alone, and it no longer waits on the landed stamp, since nothing rewrites a ledger.
- **r30m, ln9:** evidence answers stand on their root's ledger and are signed by every log they fold.
- **cmp2c, sg2:** a cell still opens at 0. **lf1:** `uv lock` adds 21 packages, moves none; both clients are in `[observability]` alone.
- **Holdout:** the chains' own hunks alone, in `offline_run.py`, `offline_world.py`, `served_leg.py`, `test_served_leg.py`, `test_straight.py`; ln10's `since` cursor kept.

## Ledger
- **Filed:** R35 `needs_rows` with no command (with its second command that names no budget); R24 a command's read folds two deaths; **R13 a model call is two records with no shared id, which moves R13 from DONE to PARTLY**. From ln9 and r24k: three R35 rows, R32's uncontrolled family, `Stores.stamps`.
- **Closed:** eleven: ln7's eight, h1d-2's stat walk, ln9's host page, and "4096 derived answers" (r30m). Open rows 110 -> 107.
- **Recounted:** `Stores` 508 lines -> 542/79; R32's `two_valued` 38, already so at the base.
- **Not filed, met by cmp2c:** `authored.py::campaign_file_block` reads a `--config` file with no `campaign:` section as empty and says nothing.
- `package_lines` 107727 -> 110100, `test_lines` 16641 -> 16691, `test_facts` 225 -> 227 (h1f3's and hcmp's).

## Not run
Windows, a real Langfuse or MLflow server (lf1's five commands are in `docs/operations/observability.md`), and ln9's list of things owed by eye.

Commits end with the co-author line `common.md` gives, not this session's own.

## Keys
| | ln10 | ln11 |
|---|---|---|
| treatment capo | `d81a038ff6f2f406` | same |
| treatment capo-pobb | `9865efced1bcd04e` | same |
| treatment gepa | `85efc2bdc747dc8c` | same |
| treatment levi | `e2fce6bc6ac7aa8d` | same |
| treatment potter | `e6e1fea6b28eb56d` | same |
| estimator | `00484e8f5b619349` | same |
| landing key | `643a9f958f18e707` | **`01e9881910a6aef2`** |
| `SERVED_CONTRACT` | `d45cd0bd379f9ec6` | `6ea9b29e97b749a7` |

The five behaviour keys, computed at both trees, are equal too.

**`git diff --shortstat 470f3ca17 HEAD`:** 201 files changed, 9344 insertions(+), 4907 deletions(-)

| package | webapp | tests | scripts | docs | generated | lock files | rest |
|---|---|---|---|---|---|---|---|
| +4,727/-2,356 | +1,013/-481 | +198/-148 | +396/-167 | +168/-101 | +2,259/-1,596 | +466/-9 | +117/-49 |
