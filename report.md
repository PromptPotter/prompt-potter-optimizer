# pe1: a start, a stop and a process each have one door

Base `572ef9c7`, tip `arc/pe1` `7df0b15c`. All four ledger rows are closed; rows 1 and 4 are built differently from the brief.

| Row (root) | Commit | `promptpotter/` | Shown by a probe, base → tip |
|---|---|---|---|
| Lost Ctrl+C (R15) | `0a8b5b7c` | +25/−24 | heartbeat and `deaths_swept`: lost → raised. The dispatcher, `main.py` and `spawn.py` sites share the helper and were not probed alone |
| Next release's modules (R18) | `34f703cd` | +5/−1 | a late import came from the new release → from its own |
| Fork refused late (R01) | `6d185a97` | +28/−17 | an untasked fork ran → refused at preview and ask, ends `rejected`, leaves no cycle |
| `grant.json` (R07) | `7df0b15c` | +30/−53 | a `Granted` line with no file: fenced to the free tier → not |

**Net:** `promptpotter/` +88/−95 (−7, not the ~−40 expected). `test_lines` 16911 → 16905, `test_facts` 231 → 231.
**Proof:** full gate with `--against 572ef9c7` at the tip: 32 checks green, equals-main unmoved on every leg. `--changed` was green per commit before commit 1 was rebuilt; the rewritten commits were gated together at the tip, not one by one.
**Digests:** `--digests` is the same at both. The landing key and data-root listing move, by commit 4 alone: `grant` has no shape now, and `charges` lost a doc line.

## Where the brief did not hold
- **Row 4, to decide: `grant.json` keeps its row in `data_root.py`, now opaque.** `landing.py::_aside` never gets a file at an account's top, since `beside_survivors` exempts it. With the row gone, a dry landing over a standing file refused with and without `--reset`, and the `upgraded` leg asserts the file stays in place. Keep the row, or brief its removal with that leg.
- **Row 1: `asyncio.wait` moved decisions.** It wakes a loop pass later than `await task`, which reordered cells in `potter/arrived` and `potter/capped-graded` (equals-main red, repeated alone). The helper awaits the task and tells the caller's cancel by `cancelling()`; both legs match the base again.
- **Row 3: a fork cannot switch its optimizer**, so a fork *to* `capo` cannot be built. The probe used a `capo` campaign declared at 0 rounds that states no task. A resume that adds a round to one is now refused too.

## Outside the file list
- `embedded_run.py` (one call re-pointed), `domain/records/money.py` (a doc line), `scripts/complexity_ledger.py` (`p_unread_fields` 1 → 0), `.env.example` (told the host to write `grant.json` by hand; names `/set-coupon` now), two docs, two edge tests (the facts pinning the file went). No holdout file is touched.
- `wip/pe1` also holds `wip:` checkpoints and the superseded commits; land `arc/pe1`.
