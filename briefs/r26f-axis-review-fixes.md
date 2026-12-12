# r26f-axis-review-fixes: the review's findings on r26e, fixed on its arc (R26)

## House rules
**Model: Opus.** `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** no wipe, no step,
no key move; **no xdist, no WSL gate**; the co-author line names the model you run as.
**BASE:** `origin/arc/r26e-axis-is-the-whole-run` (tip `084e4f039`) **rebased onto `origin/release/next`**: first
`git checkout -B work origin/arc/r26e-axis-is-the-whole-run && git rebase origin/release/next`. Never merge a
generated hunk: on a conflict in `types.generated.ts`, `served_contract.py`, `docs/specs/*.generated.json` or
`complexity_ledger.py::BASELINE`, take release/next's side and regenerate after the rebase
(`PYTHONPATH=. python scripts/build_specs.py`, `scripts/build_ts_types.py`,
`scripts/complexity_ledger.py --rebaseline`). Push the result to `arc/r26f-axis-review-fixes`: the three r26e
commits rebased, each fix folded into the r26e commit whose link it belongs to (`git commit --fixup` +
`git rebase -i --autosquash` is not available: use `git reset --soft` per link, or one commit per link rebuilt in
order). No fix-of-fix commit reaches the arc.
**WAITS-ON (each false one stops you):** `git grep -q "AHEAD_LABELS" -- promptpotter` on your rebased tree;
`git grep -q "def holding_a_landing_to" -- promptpotter/application/jobs/registry.py` (r18b is in your base).
**ROOT (R26):** the axis is the whole run, served. This chain closes no ledger row and spawns none.
**Owns:** exactly r26e's file set (`git diff --name-only origin/main...origin/arc/r26e-axis-is-the-whole-run`).
Nothing else, except a new fact's home named below.

## The fixes (r26e's brief still binds; these are where its arc fell short of it)

1. **`tests/edges/test_cycle_files.py` (link 2): the listing fact is red on a case-insensitive volume** (the desk
   is NTFS). It writes names differing by case alone in one directory. Use names that differ beyond case and still
   separate casefold order from byte order (`Beta.txt`, `alpha.txt`, `Zeta.md`, and the like, at each depth the
   fact covers). The fact must stay red against the unsorted listing on Linux: say how you checked.
2. **`webapp/components/ui/Plot.tsx` (link 1): an ahead slot says its word on touch and by name.**
   - `press` on an ahead slot sets the cursor to that slot (it still never calls `onPick`), so the reading line
     changes on a tap at 390 px. The dom fact asserts the status text after the click, not only that `onPick`
     was not called.
   - Plot itself composes what an ahead slot reads, for the reading line and for `aria-valuetext`:
     `${slot.label} · ${AHEAD_LABELS.ahead}`, the served words. No lane's `said` is asked for an ahead slot, so
     `CandidatesPane`'s empty string and `SpendPane.tsx::costLane`'s "no call filed" are never spoken for a
     candidate not yet measured. One dom fact per lane kind proves it.
   - The ahead ink gets a legend key with the served word; its dash is a token or a named constant beside the
     other mark constants, not a raw `2 3` in `Plot.module.css`.
3. **`CandidatesPane.tsx` (link 1):**
   - `ahead` is taken only where the viewed node's `entry_kind` is `"cycle"`, never off `m.areCycles`: a candidate
     with no inner runs, viewed at a past moment, draws no ahead axis under "no candidates".
   - On an L4 outer, ahead slots are laid before the round-less inner-cycle bars, so `plotAxis` opens no second
     band for a round and no `R{n}` label repeats. A fact over a mid-round moment with round-less bars proves it.
4. **`plot-axis.ts::AxisSlot.ahead` is required** (`ahead: boolean`), every constructor naming it: the compare,
   account and trajectory callers pass `false`. An omitted flag must not read as measured.
5. **`dashboard_fold.py::_rows_ran` (link 3):** entries at or above a round are dropped when that round is
   re-entered (a `--from` rewind), so a re-run round that closes with no measure opened serves null, never the
   displaced run's word. Put the write where the brief put it (`_phase`) or say in the commit body why `_take` is
   the one place. One rule fact: rewind, re-run without a measure, `rows_ran is None`.
6. **`presentation/cli/…/answers.py` (link 1):** the ahead line's round span is the min and max round over
   `ahead`, never its first and last entries. One fact covers the two new CLI lines (ahead, rows).
7. **Facts the brief asked for and the arc lacks:**
   - `tests/rules/test_served_dashboard.py`: `_walk` serves one place per id (not only `walk_place`'s table).
   - `tests/journeys/served_leg.py::rows_ran_as_opened` reads through `leg_reads.rows_read` (no re-spelt rule)
     and fails if no round of any leg served a non-null `rows_ran`.
   - The ahead fact covers an in-flight head round and a mid-round moment, not only closed head rounds.
   - A vitest world with a non-empty `ahead` goes through `CandidatesPane`, `costLane` and `costAxis` (built from
     the generated types by the existing world builder, never a hand-written response).
   - `lanes.test.tsx`'s playhead fact asserts what is drawn (the element's position), not `placed[k]?.x`.
8. **Seen or not:** run the walk at 390 then 1280 with the Chromium the runner has (`npx playwright` is already
   installed in `webapp/`; install nothing). The last commit body ends with either `Display seen: <which
   screenshots, both widths>` or `NOT LANDABLE: display unseen`, and the screenshots ride `out/`.

**Not yours, named for r26d in your report (do not build):** the axis slot count moving with the playhead when
"every candidate" is off (`AheadArm` carries no election); `SampleTrajectory`'s word on `title` alone; a moment
before the loaded window showing no playhead words.

## Proof
`python scripts/gate.py` whole at your tip (py + web), `python scripts/gate.py --against origin/release/next`
(every leg UNMOVED; `derived MOVED dashboard.json` is expected and said). `SERVED_CONTRACT` old → new in the
report. `landing_key.json` byte-equal to release/next's (`f07af957b0466967`). Vitest wall before → after.

## Report (`out/r26f-axis-review-fixes-report`)
First line: done or where you stopped. Then: each numbered fix → file, fact name, red-before/green-after; the
display line; `SERVED_CONTRACT`; +added / −deleted per link; anything in the eight you could not do and why;
Symptoms.
