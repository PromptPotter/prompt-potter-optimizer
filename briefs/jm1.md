# jm1: a job has one end, a stop always lands, and a raised limit reaches the cycle it was raised for

You are chain **jm1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `76013c8b84384d296d099cf976ac823c452c900c`** (checkpoint 14): `git checkout -B arc/jm1 76013c8b84384d296d099cf976ac823c452c900c`.
- Two reviewers ran the joined tree against the one before the last wave of fixes and found these, each by a script on the real doors. The cause named is theirs, and each remedy was tried or worked out by them: check it, and take a shorter one if you see it. See each case red
  first, then green. One finding one commit.

1. **REGRESSION, first: a steered or rewound fork that is refused after its cut is told as a pause.** `resume --campaign X --steer llm_only.max_tokens=1` (a value below the model's floor, refused when the cut fork opens), or any `--steer` on a dataset edited since its
   mint, ends 130 with "Paused. Completed work is saved." and advises `resume`; that advice then pays for the unsteered line. `--json` prints no refusal at all. Cause: `Opening.withdrawn` (`application/jobs/launcher/opening.py`) files the job's END itself while its act
   still runs; `_unless_ended` wakes on that END and cancels the act before it can raise. Root: **a job's one exit files its END.** `withdrawn` only deletes the fork and leaves what the delete kept on the `Opening`, as the runner already leaves `refused` there; `_end`
   files it when the scope closes. Green: exit 1 with the reason, in `--json` too, the job's END line as today, no fork left on disk, and a `cancel` sent while the act waits on its backend still ends it at once as `command_cancelled`.
2. **A stop pressed while a root's campaign is being written is refused ("campaign not found"), and that root runs on.** The mint's admission gate ends after the LAND, and `create_campaign` writes the manifest after it (`application/initialization/mint.py::_minted`), some 0.1 to
   0.3 s a root. End the one gate after `create_campaign`, so "this job holds a cycle" and "that cycle can be addressed" become true together. No slow read moves into the gate: say what the gate now holds and for how long.
3. **A raised campaign ceiling hardly reaches the run that is about to stop.** With two live cycles, one with $0.05 left of $7.00 and one with $6.00, raising the ceiling from $13 to $23 leaves the first with $0.13. `reshare` (`domain/money_admit.py`) weighs each claim by what it
   has left, a figure every send shrinks and every move rewrites. Keep on the claim **the part of the ceiling its cycle was admitted at**, restated only by an admission and never by a limit's move, and derive every share from those parts, what each cycle has metered and the ceiling,
   floored at the cycle's spend. Ruled and to be kept: lowering a ceiling and raising it back ends where it began, from below what is already spent too; no two shares together pass the ceiling.
4. **Beside a live sibling, a stopped cycle is not restarted by what `set-limits` tells its reader.** Its text promises "a higher ceiling, then a start-run", but the whole raise goes to the live sibling and a plain `start-run` is refused `campaign_ceiling_held`; only a `start-run`
   that names the higher limit works, and the page's Run sends none. Decide from the code which of the two is the smaller truth: the page's Run and the plain `start-run` carry the limit that was raised for them, or the text and the refusal say what works. One of them, at
   every door.
5. **A held-out seat of a self-optimization run that fails while it opens, with an untyped error (disk full at its mint), leaves its price unknown, and every later send of the run is refused, on each resume too.** `scoring/sample_measurement.py::_failed_row` files it with no send
   count and `recorded_amount` reads that as unknown. A seat that failed before its inner campaign existed made no send: that is a measured zero, and its row says so. A seat whose inner run did send keeps the unknown it has.
6. **"It costs at most" counts a verify pass every round** (`application/head_to_head_price.py`), while a cycle verifies at most every fifth round and only potter's line can fork into a new cycle with a count of its own: two roots capped at $4 each over 20 rounds read $91.69, where
   by the code's own limits about $25 is the most. Count what the code allows, by the function that decides when a verify is due, never a second copy of its rule. (`jf1` works in this file beside you: touch the verify count only.)

- Yours: `application/jobs/launcher/opening.py`, `commands/launching.py::_fork_act` and `_unless_ended`, `initialization/mint.py::_minted`, `domain/money_admit.py::reshare` and what it reads, the texts of point 4. Name every def you touch outside them.
- **No migration code**; a line of the money book written before this change must still load as it does today, since those books are kept: a claim without the new field reads as its bound.
- **Proof:** `python scripts/gate.py --changed` a commit; at the tip `--py --web --against 76013c8b84384d296d099cf976ac823c452c900c` once: no decision and no request of a run moves. **Push** `wip/jm1` after every commit, `arc/jm1`, `out/jm1-report` (under 40 lines: a line a
  finding with red and green; rows to file). No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
