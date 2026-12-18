# ev1: a judge is one model call a part makes, its verdicts re-derive from filed replies, and its archive re-files without the judge key, proven on banked legs

You are chain **ev1**. Your brief is `briefs/ev1-a-judge-is-a-model-call-and-the-archive-refiles-proven-on-banked-legs.md`:
read it whole with `git show origin/brief/wave-5:briefs/ev1-a-judge-is-a-model-call-and-the-archive-refiles-proven-on-banked-legs.md`,
beside `briefs/common.md`. Where the brief and this stub differ, the brief wins.

- **Model: Opus. BASE: `ef9b0bda2`**, evj's landing on `origin/release/next` (evj's own commit `ba3e1a6b1` on
  `arc/evj`). It holds eva and evj's two judged legs, `potter/every-judge` and `potter/graded-fitness-resumed`. Every
  `<BASE>` in the brief is that sha. evj's report (`origin/out/evj-report:report.md`, "Appendix: for ev1") holds the
  readings your census should reproduce.
- **What it is:** the proof link B2 rests on. One throwaway script, a census, four checks, four verdict lines. It
  lands nothing. Its report gates B1's landing: B1 builds meanwhile and lands on its own only on a green report pushed
  in time; red or late, B lands as one.
- **Read-only on the tree:** no hunk under `promptpotter/`, `scripts/`, `tests/`, `docs/` or `webapp/`. No `arc/ev1`,
  no `wip/ev1`. `common.md`'s arc push, shrink rule, proof-at-the-tip and diff census do not apply. Every home you
  write is a copy under `/tmp/ev1/`, never the leg store in place. A patched run is process-local, not a scenario.
- **Order:** build the legs (evj's included), the census, then:
  - **A:** a judge's call rebuilt as a part is today's request, byte for byte, for fresh and replayed rows;
  - **B:** each of the four shipped judges is one part that re-derives its filed verdicts on `potter/every-judge`
    (padded, blank and empty answers, every trace branch, a reply the two parses split on),
    `potter/graded-fitness-resumed` and `potter/capped-graded`;
  - **C:** judged rows re-file without the judge key on home copies, walked twice. Every holder is re-pointed,
    `PartitionRecord.cell_identity` and cold rows included; `judge_reuse` is renamed `evaluator_reuse`; per-term
    fingerprints recompute each key; the archive's rule for a held key is stated from the code and collisions are
    counted under it;
  - **D:** on `potter/graded-fitness-resumed`, a decision that reads a verdict replays unmoved from re-derived
    verdicts, and refuses by name without the reply cache. R0 is a labelled fallback only.
- **evj's Symptoms 1-3** each get one fate in the brief's § Expected readings. 1 (no `question`) and 3 (no banked
  unparseable reply) are NOT PROVEN lines. 2 (`NO_RESULT`) is proven on an answer table, plus a NOT PROVEN line if no
  banked cell holds one. Symptom 4 is B2's.
- **Verdict lines, exact:** `report.md` opens with `CHECK A: PASS`, `CHECK B: PASS`, `CHECK C: PASS`,
  `CHECK D: PASS` (or `CHECK X: FAIL <one sentence>`), each alone on its line, each written only once its check has
  run. Then one `NOT PROVEN:` line per claim proven only on constructed data or not at all; these never fail a
  check. B2 is gated on `grep -cE "^CHECK [ABCD]: PASS$"` printing 4.
- **WAITS-ON and NOT LANDED:** the brief's table, checked at your base. Its evj guard needs all four judges in
  `scripts/offline_run.py`. Any guard false, or either evj leg missing: stop, build nothing.
- **Runs beside:** anything; it edits no file.
- **Keys:** none can move. Print `--digests` once at base.
- **Push:** `out/ev1-report` only (`report.md`, `ev1/proof.py`, `ev1/printed.txt`), after every commit, after every
  verdict line, and at least every ~20 minutes. Push nothing else.
- **No paid call.** A reply the proof cannot find makes the part absent, never a send. The only constructed replies
  are the offline world's own, in the fallback run R0 if it is built, labelled constructed wherever used.
