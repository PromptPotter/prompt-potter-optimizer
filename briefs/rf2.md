# rf2: a closed label set is closed at any size, and its form never asks for a span

You are chain **rf2**. This file is your whole brief; read it beside `common.md` and `wave-6.md`
(`git show origin/brief/wave-5:briefs/<file>`), and rf1's report whole (`git show origin/out/rf1-report:report.md`). This file wins over all.

- **ROOT: R32** (what grades a cell says itself, everywhere it is read): the form a prompt asks for is the form its grader reads **of this
  bank**. rf1 closed it for a bank of up to 40 labels; this closes it above. One link.
- **Model: Opus. BASE: `cc3418ad0`** (`origin/wip/ln6`: all seven of ln6's merges, its full gate still running). Start with `git checkout -B arc/rf2 cc3418ad0`; recount
  every guard there. Red allowed at base: `equals-main`, and what ln6's report names once it is up. Never rebase; if ln6 changes a def you touch, say so.
- **It lands before the L4 freeze,** because it moves what every seat of a bank with more than 40 labels is sent. TREC fine (50 classes) is a
  kept-seat candidate, and its screen runs on the frozen tree.

**The defect, read in the code at `0010043a7`.** `application/datasets/tabular_ingest.py::closed_label_set` returns `None` where a bank holds
more than `MAX_ENUMERATED_LABELS = 40` distinct answers. `application/scoring/formula/matchers.py::reply_form` reads that `None` as an open
bank and sends rf1's open form: "as the exact span the source states — e.g. **Arthur's Magazine**". So a 50-label bank graded by `em_match`
is asked for a span while its own prompt lists codes: the contradiction rf1 removed below 41 labels. On trec coarse that contradiction went
with 18.0% of the origin's replies being no label, and most of the seat's gain was the repair of it. One number holds two facts: whether the
set is closed, and whether it is short enough to list.

**Census first, printed before any edit**
1. Every reader of `closed_label_set` and of `MAX_ENUMERATED_LABELS` (at `0010043a7`: `pipeline_resolve.py:640`, `matchers.py::reply_form`,
   the ingest's own callers), and for each what a closed set of 50, 77 and 150 labels does to it.
2. Whether a dataset definition can already state its label set (a field of `dataset.yaml` a loader reads). If one can, print it.
3. The length of the ask at 50 labels (TREC fine's codes), at 77 and at 150, listed whole, in characters.

**Decided**
1. `closed_label_set` answers whether the set is closed and returns it whole. The 40 goes from that def; whatever guard keeps an open-answer
   bank from reading as closed stays (`len(distinct) > n_rows // 2`) and is printed with the banks in the tree it classifies each way.
   **The lead's addition:** half the rows is a loose guard once the 40 is gone: `bigbench-multistep-arithmetic-two` holds 531 distinct golds in 1,200 rows and would read as
   closed. TREC fine holds 50 in 1,695 (its definition is on no branch yet; test with a made bank of that shape). If the census shows any open
   or numeric bank in the tree reading as closed, tighten that one guard to a share of the rows that sorts every bank right, print each bank's share and the margin, and
   keep one number, not two. If no share sorts them, stop and report the shares.
2. `reply_form` sends the closed sentence to every closed bank. No closed bank is sent a span example, at any size.
3. Whether the labels are listed is the one place a length may bind. If the census shows the list at 150 labels costs more than the ask is
   worth, stop and report the three lengths: the lead rules a bound. Never a second sentence for "closed but unlisted" without that ruling.
4. No `revision` moves: nothing about grading changes. No dataset file changes, and no word of a `resolved_prompts` text.

**Expected to move:** requests on every leg and step home whose bank holds 41 or more distinct answers and passes the guard, the target's and
the optimizer's where it quotes the form. **Not expected, so a stop:** a request on a bank of 40 labels or fewer; an open or numeric bank read
as closed (print the tree's banks by kind, base beside tip); a decision on a leg whose bank did not change kind; a built-in's behaviour key;
an L4 seat's `cell_key` by anything but the form (print which part moved it). **The landing key:** as rf1's; if it moves, one tail step.

**File set:** `application/datasets/tabular_ingest.py` (this def and its constant), `application/scoring/formula/matchers.py::reply_form`,
the readers the census names, the doc that states the 40, generated files. Any judge file is a stop.

**Proof**
- Printed, base beside tip: the ask for a 6-label, a 40-label, a 50-label and a 150-label bank and for an open-span bank, each as text and
  as a JSON slot, and the same five as the optimizer reads them.
- `gate.py --py --web --against cc3418ad0`, `--digests` at base and tip; each moved leg named with its bank's label count.
- A throwaway that puts the 40 back at the tip moves no request against base: the cap is the whole change. Never commit it.

**Lander's lines, in your report:** CHANGELOG, a user's view: "A dataset with more than 40 fixed labels is now asked for a label too."
One R32 row struck, if one names it.

**Push:** `wip/rf2` after every commit, then `arc/rf2`, `out/rf2-report`. No paid call, no xdist, no WSL gate, never `--no-verify`.
