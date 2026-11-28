# s2-derived: Stage-2 move T1, the judge sees derived files (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/stage2-inner.md`
§ 5 C row **T1**, § 0 row X6, and § 8 item 3. N2 has landed, so `_unvouched` is settled. **N7 waits for you.**

**The root.** `BehaviourTrace` holds `decisions`, `requests` and `inner_requests` only. No door re-derives a
cycle's files, so a landing that moves `index.json`, `dashboard.json`, `rounds/*.json` or `readout.log`
is invisible to the judge.

Add `derived` to the trace: per cycle of the leg, a canonical digest of those four, through `Canon`
(ids, hashes, clocks). `--against` prints it as a second verdict on the leg's line, for example
`…: UNMOVED; derived MOVED index.json`. `equals-main` judges the first verdict as today, and the second
only when asked (`gate.py --against X --derived`). It is not an input of any fingerprint.

**Measure first** (§ 8 item 3): run one tree twice and diff the four files raw. The fields that differ
are the mask. If `readout.log` differs in prose order, compare it as a sorted set of lines, or leave it
out and name it. Debt area 14's "A child's ran-lines differ between two runs of one tree" may share a
cause: say whether it does.

Owns: `scripts/offline_run.py` (`BehaviourTrace`, `extract`, `Canon`, `moved_against`), `scripts/gate.py`
(`_equals_main` and the flag), `docs/developer/offline-run.md` § Proving parity, `scripts/last_green.py`
if its stamp names trace fields, and their tests. Neighbours in your files, beside you:
- `bb-splits` (N14) re-points `offline_run.py`'s `domain.sample`/`domain.spend` import lines, and
  `gate.py:606`'s citation;
- `bb-session` (N4) edits `gate.py`'s `_LADDER`/`_LADDER_KNOTS` rows that name its files.

Leave those lines to them.

Done when:
- two runs of one tree read `derived` UNMOVED: the self-diff is empty, with the mask named;
- a deliberate one-field edit to a written `dashboard.json` shape reads `derived MOVED dashboard.json`
  while decisions and requests read UNMOVED;
- the full gate is green, and no key moves.
