# s2-creates: the store's two per-write file costs (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Measured by s2-measure:
read `git show origin/out/s2-measure-report:report.md`, and take its probes from that branch
(`probes/creates_table.py`, `probes/sitecustomize.py`). The two rows are in `docs/specs/code-debt-cleanup.md`
area 02: "An archive claim is a file create per cell" and "The subject stamp is reopened once per write".

On the desk's NTFS a file create costs 12–45× ext4. The offline run takes ≈1,100 s there against ≈120 s
in the cloud. These two kinds are the largest measured file costs:
1. **Claims.** `store/measurement_archive.py::ReplayFeed.claim` takes an OS lock on a fresh
   `claims/<cell>.lock` for every cell and deletes it after: 11,804 creates, 44% of all.
2. **Stamps.** `store/io.py::stamp` opens `.stamp` to append one byte on every store write: 626,008
   write-opens against 662 creates.

Keep what each mechanism guarantees, stated in their docstrings:
- A claim is an OS lock the kernel drops with its holder, so no live holder can be timed out.
- The holder files the cell's answer before it retires the lock, and a waiter then replays it.
- A reader stats one file per subject to see that the subject changed.

Shape the root, not a cache in front of it. For example: one lock file per archive (or per node config)
holding a byte range per cell, or the claim held by the process that files the cell; for stamps, one
open per process and subject. Rule out a design where two cells can contend on one range (a hash
collision is a false wait), and one where a held handle blocks deleting a campaign or wiping run data on
Windows. Decide along the root and name the choice.

Owns:
- `infrastructure/store/measurement_archive.py`;
- in `infrastructure/store/io.py`: `stamp`, `stamp_of` and `take_lock` (a new byte-range variant beside
  it, if you build one); seven other modules call `take_lock`, so keep its contract;
- the tests of these.

`bb-fence2` moves `parse_bounded` out of `store/io.py`, so touch only the functions named above there.

Done when:
- s2-measure's create table, re-run, shows claim locks ≤ one per root (from 11,804) and stamp opens at
  one per process and subject (from 626,008);
- the probe's run wall time is reported before and after;
- the full gate is green and equals-main is unmoved (no decision or request may move);
- no wipe and no re-key.
