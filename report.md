# cl1: a command names what it acts on, and is asked where its run stands

Base `17b139f02`, tip `arc/cl1` at `191a466d5`, six commits, one a row. R01 has no row left; R16 has 4.

| Row | Result | Commit |
|---|---|---|
| A skip names no searchpoint | Closed. `candidate_id` is required, only that candidate's walk takes the skip, one with no walk left is refused | `d95e914f4` |
| A rounds cap moved between a remainder and its cut | Closed. `cut_run_fork` reads the remainder under its own gate | `b3c207968` |
| A seat's result reads the cycle it ended on | Not true, row deleted. A parent is read up to its cut, so lifted rounds are in | `e8f317b7f` |
| A limit on a left cycle; a ceiling over several live cycles | Closed. Refused naming the fork, under the gate; one write moves shares and every live reserve | `8ec3e58b8` |
| A refused compile leaves its dataset | Closed. The definition is filed after its mint's plan passed | `c6956b505` |
| A refusal past START worded twice | Closed by ruling, one line in R01 | `191a466d5` |

**Probes, base then tip** (scratch, offline, nothing paid)
- Skip asked of C1.3, two or more walking: cut C1.1 and C1.2, and a late skip was accepted; tip cut C1.3 alone, the late one is refused.
- Cap pressed to 4 as the fork is cut: fork starts with 5 rounds; tip 3.
- Result against line over three rebases: 8,400 / 13,200 / 18,000 / 24,000 tokens both ways, dollars equal. Read on a top-level line; an L4 seat closes through the same `run_job` and `close_cycle`, not run apart.
- Rounds, dollars and `auto` look-ahead sent to a superseded parent: all accepted; tip all refused naming the fork, and the fork takes all three.
- $1 coupon, two live runs, ceiling $0.20 to $0.90: armed $0.42, reserves 0.38 / 0.58; tip armed $0.90, shares 0.45 / 0.45, reserves 0.50 / 0.50. Run on the tests' world with an account that holds a coupon.
- DSPy `scoring` with no bound, or naming nothing a cell holds: one dataset directory each; tip none. A bounded one files its own in both.

**Same shape, closed too**: a disarm sent to a left cycle; a sibling's reserve that cut a raise short; a sibling's reserve kept high after a ceiling was lowered. `write_own_definition` has two callers, the other already waited.

**Gate**: `--changed` green on each commit; at the tip `--py --web --against 17b139f02` green, 32 checks run and 24 unchanged since green, no red.
**Net package lines** +107: skip 54, limits 41, compile 12, rebase 0. Growth that stays: the skip's address and refusal, the division of a reserve, the plan before the write. `BASELINE["package_lines"]` 111,706 to 111,813.
**Keys**: L moved (`skip-searchpoint`), `SERVED_CONTRACT` moved. Estimator and all five treatment digests unchanged. No shipped default moved.

**Shared or closed files touched, by def**
- `scoring/turns.py` (closed to me; the skip's reader lives there): `conclude`, `skip_asked` (new), `turn_state`, `honour_stop`, `abreast`.
- `admission.py`: `change_budget`, `_reserves` (new). `run_phase_control.py`: the skip's four. `phases.py`: `skip_unwalked`, `successor`, `superseded_refusal`, `start_refusal`. `cycle_state.py`: `walks_on`. `command_payloads.py`: `SkipSearchpointPayload`.
- `scripts/offline_run.py`: `_skipped`, and its two skip presses re-pointed at the new field. No leg, knob or invariant changed.

**Symptoms left**
- A skip accepted within milliseconds of its candidate's walk ending can stand until the next walk step; any later one is refused.
- `RunLimitsControl.tsx:44`: a left cycle's limits still draw as pressable; the press answers with the refusal, and the page links the fork.
- A refused compile keeps the bank it cut, filed by content hash, as a refused check-in does.
- A compile now opens its source twice, once to plan and once in its job.

## Rows to file
- **R16 · A relaunch reserves too little on a cycle with earlier spend.** `money_admit.py::_reserve` holds at most the coupon's room, while the cycle's book counts its earlier draw against that hold. $1 coupon, $0.30 drawn, relaunched at $0.90: share $0.90, reserve $0.70, so by the book's count $0.40 can be sent where the share and the coupon have $0.60 and $0.70 left. Root: the reserve is laid past what the cycle drew, as `admission.py::_reserves` now does. **Re-test:** the same relaunch reserves $0.90 or more.
