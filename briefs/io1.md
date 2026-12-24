# io1: a measured row costs far fewer trips to the disk

You are chain **io1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`release/next`): `git fetch -q origin release/next && git checkout -B arc/io1 276af8ceb`.
- **The root.** A run answers one row in about half a second of waiting, and then spends about 0.12 s of processor time on a Windows desk to file it. More than half of that is opening, statting and closing files. One process that runs twelve
  inner runs side by side (a self-optimization round) tops out at 5 to 10 rows a second, and the wait for the model is no longer what limits it. Fewer rows a second is the one thing that makes a self-optimization round take hours.
- **Measured (a sampling profile of one ordinary run, share of busy time):** `Log.append_made` 37 % (of it: `io.py::write_lock` 15.6, which opens a lock file, locks, unlocks and closes it for every appended line; `io.py::stamp` 13.6, which opens,
  writes, stats and closes a `.stamp` for each of TWO subjects a campaign line touches; `_append_held` 12.8, which opens, stats twice, writes and closes the file itself). `file_sig` 16.3 % (`_LineTail._refresh` before every read of a fold, and
  `_LineTail._take` again for every line of every fold a file feeds). So one appended line is about four opens and ten more calls, and one measured row appends about five separate records (hold, send, reply, bill, graded cell; the archive's own line and the
  price claim beside them). With twelve inner runs in one process `io.py::_listen` wakes every wait of a directory at every write there: Windows tells a directory, never a file, so each wake re-reads what did not move.

## What to do

1. **Count before you build.** A scratch counter over one offline leg (`scripts/offline_run.py`; `sys.addaudithook` tells `open`, `os.rename`, `os.scandir`; `os.stat`, `os.fstat`, `os.write` and `os.close` need a wrapper): opens, stats, writes, fsyncs and
   closes **a measured row**, by the def that asked, for (a) an ordinary run, (b) a self-optimization round of several inner runs in one process. Processor time on your Linux runner says little about Windows: the COUNT is the measure, the target platform is both.
2. **Take the count down by the shape, not by a cache beside it.** Weigh at least these, and take what holds:
   - records that are written in one step travel as one append (one lock, one write, one stamp), where no money or decision needs the first on disk before the next act;
   - a writer that appends to one file again and again does not reopen its lock file each time (what a held handle would block on Windows, a stub fork's delete and a move, must still work: `move_tree`, `rmtree_robust`, `retire`);
   - a stamp of a campaign's line and of the `campaigns/` beside it is one act, and a batch stamps once;
   - a fold that this process fed its own lines knows its file's signature: it asks the disk once a read at most, and never once a line and fold;
   - a wait is woken by a write to ITS file or not at all, or the wake costs one stat and no more.
3. **What may not move:** what each file holds, byte for byte, in the offline world (`equals-main` stays green but for what you name); the order of the money's records against the sends (a hold is on disk before its send, a bill before the next act that reads it; `durable`
   rows stay fsynced); a crash between any two calls leaves what it leaves today (a torn last line is cut, never read); two processes on one root (a run and a page, a run and a command, two runs of one account) lose no line and wake each other as today; the kernel, never a clock, wakes a
   wait (`infrastructure/CLAUDE.md`). Prove the two-process part with a scratch script that hammers one file from several processes, before and after.
4. **The lines:** this is a chain that simplifies `infrastructure/store/io.py` and `read_model.py`. Net package lines at or below zero; a second mechanism beside the lock, the stamp or the tail is the wrong shape.

- **Windows is where it counts and you run on Linux.** Whatever you write for `sys.platform == "win32"` is read twice, uses only calls the file already declares or that you quote from Microsoft's documentation, and your report says which lines have never run. The lander
  tries them on a Windows desk.
- **Proof:** the counts before and after in one table (opens, stats, writes, fsyncs a row, both legs); rows a second of the offline self-optimization leg before and after on your runner, three times each; the hammer script; `gate.py --changed` a commit, at the tip the full gate `--py --against 276af8ceb` once:
  decisions and requests unmoved.
- **Push** `wip/io1` after every commit, `arc/io1`, `out/io1-report` (under 45 lines: the table, what you took and what you left with the reason, lines, what has not run on Windows). No pull request, no paid call. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
