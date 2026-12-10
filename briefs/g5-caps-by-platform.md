# g5-caps-by-platform: a check's reservation from what it peaks on the platform it runs on

**BASE:** `37b48f0e3` (release/next with g4-critical-path landed). `common.md` binds you; where it differs, this
brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** ship the root, never the patch. No new dependency.

## What the desk shows (Windows, 16 cores, cold legs, G4's landing gate and the verdict's three cold runs)
- `playwright` reserves **3,949 MB** and peaks at **2,076 / 2,087 / 2,094 / 2,103 MB** (4 runs, width 4).
- On the desk it starts only once `journeys` ends (@689 of 853 s), though its builders (`walk-world`,
  `vite-build`) are done by @549, because the desk has 4–6 GB free.
- Started at @549, the gate's cold wall would end near ~715 s, not 853 s. That is an estimate; you prove what
  ships.
- Root, read at `e2e.py:14-17` and `graph.py:429-430`:
  - The cap is `1.25 × (1344 + (width − 1) × 605)`. 1,344 MB is one worker on **Windows**, and 605 MB/worker is
    the slope on **4-core Linux** (1,754 → 2,359 MB, width 1 → 2).
  - On Windows the slope reads ≈ (2,100 − 1,344) / 3 ≈ 250 MB/worker.
  - So one formula mixes two platforms' numbers.

## Links
1. **Every `mb=` in `gatehouse/graph.py` and `processes.py` names the platform its number was measured on.**
   - Where a check's peak differs by platform (playwright for certain; audit the rest from the comments and
     `git log -S`), its cap is one measured line per platform. Linux: measure it at width 1, 2 and 4 on your box.
     Windows: width 1 = 1,344 MB (the existing comment), width 4 = 2,076–2,103 MB (above).
   - Never a cap built from one platform's base and another's slope.
   - The ×1.25 headroom stays. Report every cap that moved, with old → new and its platform source.
2. **The cap is two concepts: the ceiling a check is failed at, and what the scheduler reserves.**
   - If they must differ (a ceiling with headroom, a reservation at the measured peak), split them where the
     `Check` row decides them, one field each.
   - If they need not differ, say why in the report and keep one.
   - Either way, `processes.py`'s admission and the check's kill bound read their own number, never a second copy.

## Owns
`scripts/gatehouse/graph.py`, `scripts/gatehouse/e2e.py`, `scripts/processes.py`, `scripts/gatehouse/schedule*.py` (if
any), `docs/developer/` pages naming these caps, and § 14 rows. Never `promptpotter/`, never `tests/`.

## Proof
- `gate.py --changed` per link, and the full gate once at the tip.
- equals-main: every leg UNMOVED (no production change).
- A cold full gate at BASE and at the tip, back to back, on your box. Report the critical path check by check
  (`@start`, wall) and every check's `peak of cap`.

**Push:** `arc/g5-caps-by-platform`. **Report** (`out/g5-caps-by-platform-report`, ≤350 words): links as +/−;
caps old → new with platform; the measurements; Rows closed; Rows to file; Symptoms.
