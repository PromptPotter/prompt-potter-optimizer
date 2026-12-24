# pd1: an optimizer is read by its gain and its price

You are chain **pd1**. Root **R33**, its row **No spend knob is a lever**. Its condition ("not until L4 is read per dollar") is now David's ask, 12-24: L4 "should be optimized for cost and speed as well, a little bit". Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `81e7d346c`** (`release/next`): `git fetch origin release/next && git checkout -B arc/pd1 81e7d346c`.

## Links, one commit each, `wip/pd1` after each
1. **An outer cell says what its inner run costs**: dollars at rate, replays included (a replayed run is no cheaper optimizer), and its model calls, as measurands the outer formula can name. An outer row already carries its inner run's bill: reuse that, file nothing twice. A run with an unpriced part has an unknown cost, never a low one.
2. **The outer objective may weigh price a little**: an expression in `research/datasets/promptpotter-self/family.yaml`, no new mechanism: the held-out lift stays the objective, less a small charge for costing more than the origin's run on the same seat. Say which weight you propose and why (for scale: a seat costs about $0.06, its lift varies by about 5 points a pair, and the owner's goal is 5 points of lift);
   ship it as the family's declared formula only if the lift alone is still shown and elected on when the weight is 0. An arm's cost over the origin's stands beside its lift in the readout.
3. **Then the spend knobs become levers** in potter's row: `l1_generate.n_variants`, `adaptive_queue.sp_budget_round`, `l1_generate.recombine`, each with a menu whose ends hold a round. The outer proposer sees each lever's cost effect in words. The row's re-test inverts: rewrite it.
- The offline world proves it: an arm that spends double for the same lift loses to the origin; one that spends half for the same lift wins; weight 0 decides as today.
- Running beside you on this base: `cm1` (`head_to_head.py`, `domain/bench.py`), `ac1` (accounts, `jobs/quota.py`), `mc1` (call and bill records, the set-aside in `bench/line.py`), `gt1` (`scripts/`, `tests/`), `st1` (type cycles). Delivered, not yet joined: `rs1`, `er1`, `wm1`:
  read their diffs (`origin/arc/<id>`) where you share a file. A file of another chain is touched only where you cannot close without it; name it in the report.
- **Proof:** a measured before and after. Full gate `--py --web --against 81e7d346c`, every moved leg and key attributed. LEAN: the package shrinks or the report says what grew it. Tests only by the repo's own rule. No paid call, no migration code, no
  xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by scripts.
- **Push:** `wip/pd1`, `arc/pd1`, `out/pd1-report`, under 60 lines; ledger rows closed or filed, CHANGELOG in the user's words where a user can see it.
