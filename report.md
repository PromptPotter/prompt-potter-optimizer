# wr2: the terminal prints what is served, in served words

Base `df632a6bb`; `origin/main` dated Fri Dec 18 12:00:05 2026 +0100. Tip `arc/wr2` = `96aa85795`. Eight of nine rows closed, one half closed, the nit left.

| commit | row | `promptpotter/` + / - | tests |
|---|---|---|---|
| `12179ddfd` | a filer that dies unsaid ends the wait | 58 / 23 | |
| `b5729f785` | a cap-ended arm serves `halted` | 30 / 15 | |
| `85b531cc7` | a check-in's paid call writes its readout as it runs | 77 / 41 | |
| `895032607` | spend and origin fitness print as served | 55 / 56 | |
| `3c8a1ab4b` | the five EP 08 strings | 33 / 35 | |
| `7dea96530` | machine and install say their own lines | 88 / 87 | |
| `b23eb2711` | refund lines through `usd_text` (money half) | 4 / 2 | 1 / 1 |
| `6f87cba77` | a gated cut prints its gate's terms | 49 / 12 | |
| `a9c83b9f9` | order, blocks and race standing are narration rows | 77 / 79 | |
| `09a233995`, `96aa85795` | line ceiling; generated behaviour keys | 1 / 1 | |

- **LANDING RESETS RUN DATA:** `InitClosed.origin_fitness` is now a `FitnessFact` (was a float), so a root holding an older ledger with an origin fitness is refused until `land-data --reset`. Accounts are untouched. I wiped nothing.
- **Size:** `test_lines` 16935 -> 16935, `test_facts` 230 -> 230, facts added none (one pinned string: `$0.2500` -> `$0.250`). `package_lines` 110992 -> 111113, ceiling raised: the filer-death wait, the check-in readout, the gate's terms, the served machine/install/block lines.
- **Gate** (`--py --web --against df632a6bb`, at `09a233995`): 30 of 32 checks green. `offline-run` was red only for rewriting `behaviour_keys.json`; committed, it is green alone at the tip (full gate not repeated). `equals-main` stays red by intent: 117 legs compared, no decision or request moved; `readout.log` moved in all, `served.json` in 110, `dashboard.json` in 8 (`reading.end` null -> `halted`).
- **Digests:** `treatment:potter` `ce7d01a33ef89198` -> `acd1455e72b6c8fb`. Cause: one definition, `arm_reading.py::ArmSamples` (row 2), in the code its key hashes unrun. Estimator, capo, capo-pobb, gepa, levi unmoved.
- **Rows left:** *Fitness is still formatted by hand*: `levi/members.py:90` and `shared/composite.py:61,89,92` also feed prompts. Proof needed: a paid run of levi and potter, `:.4f` against `level_text`. `ansi.py:345` waits with them. *Nit `_model_lines`*: tried, reverted. `scripts/complexity_ledger.py::_walked_fields` credits a walk only in the file that defines it, so the move raised `p_unread_fields` 1 -> 3; `gt2` owns that file.
- **Known limit, row 3:** a dataset-name launch's own decomposition reaches the readout file, not the terminal live.
- **Touched outside Owns:** `domain/narration.py` (`NarratedRecord`, `_Announced.block`, `Narration.{__init__,_line,announce,blocks,_opening,_race_standing,_arm}`), `money_text.py`, `dashboard_rows.py::CapReading.lines`, `phase_acts.py::InitClosed`, `open_cycle.py::close_init`, `layer_fold.py::wire_value`, `preflight.py::run_preflight_checks`.
- **For the lander:** `ev3` edits `narration.py`, `readout.py`, `candidate.py` and `composite.py` too. For `wr1`: `MeteredSpend.replay_line` may now be null, and `SpendBuckets.tsx:99` then renders an empty `<p>`.
- **Decided in-run:** install lines are plain strings, not `Said` (that added two `piece_edges`); P(best) is said at an arm's first reading, as before, and a block race says blocks instead.

**Symptoms.** `tests/edges/test_account_spend.py::test_no_burst_of_sends_records_spend_past_its_ceiling` is flaky, about 1 in 6 on the untouched base too ("the ceiling never bound"). `application/head_to_head_price.py`'s price still says "unpriced" / "?" by hand in `_roots_price` (row to file, R24; `mo1` owns the file).

**Changed readout lines** (offline world)
```
GEPA, L4  - ├─ MEASURE ─── 0 candidates on 14 cells ─┤          + ├─ MEASURE ─── the origin on 14 cells ─┤
GEPA      - shared order: #163, #035, #108, …  (23 samples, …; 1 candidate prior)
          - ▦ block 1/8 · 3 cells · 1 arms racing
          + · C1.1 — shared order #163, #035, #108, … (23 samples, …; 1 candidate prior) · block 1/8 · 3 cells · 1 arm racing
          - │  ✂ failed stage 1 q3/23: lift(objective, over=parent) = -0.786…│
          + │  ✂ failed stage 1 q3/23: lift(objective, over=parent) = / -0.786 over 3 cells │   (two lines)
          + #035  C4.1    objective=0.1927  fitness=0  length=0.9633  tokens=1279
          +       parent  objective=0.9788  fitness=1  length=0.9788  tokens=941
potter    - ✂ eliminated q6/20  p_best=1.6% < eps=2%  vs C1.2 (of 3 prior…   + …vs C1.2 (of 3 / priors)   (two lines)
          - pobb: P(best)=46.3% @ q6  vs hardest=037f0b (P(c>p)=47.3%)  (of 3 priors)      (from different legs)
          + · C1.1 · pobb — P(best)=17.5% @ q10 vs hardest C1.2 (P(c>p)=17.5%) of 2 priors
L4        - ▦ block 1/1 · 4 cells · 3 arms racing
          + · C1.1 — shared order #002, #000, #003, … (4 samples, …; 0 candidate priors) · block 1/1 · 4 cells · 3 arms racing
          - $1000.00 share ($0.0160 billed + priced at our rate)     + $1000.00 share (billed + priced at our rate)
```
