# jl1: the copy taken before a landing says whose it is, and only a landing that changes the root takes one

Base `76013c8b8`, tip `arc/jl1` `ef689bff`; origin/main dated Fri Dec 18 12:00:05 2026 +0100.
Full gate `--py --web --against <base>`: 32 checks green, every offline leg UNMOVED. L4 digests equal at base and tip.
`update.sh` 332 -> 330 lines. `promptpotter/` +70 -23 (`package_lines` 112112 -> 112158); tests +0 -0 (16841 lines, 230 facts).
Red and green are the real scripts on a scratch box (stand-ins for the brief's seven commands), at base and at each commit.

| Finding | Commit | Red at base | Green |
|---|---|---|---|
| 1, 5 | 27b10af | an unchanged deploy replaced the only copy from before a landing; red health offered that copy | nothing copied or landed, copy and release stand; the way back is the switch alone, and run, it restores |
| 2, 3 | 059ed9e | a cut after the switch read as "never finished"; after a red deploy the way back named the red release | the pair is read off the copy's name; it settles only once healthy; the printed command, run, restores both |
| 4 | e01ab34 | services stopped, then no room | refused, no stop, the standing copy named |
| 6 | ed83d12 | a stuck build kept, the copy's release pruned | `current`, the build and each copy's release kept |
| 7 | ef689bf | "nothing changed", exit 1, app down | says what is stopped, prints the way back, exit 3 |
| 8 | 0cc8256 | an account's file and its inner tree's went beside the root | both under `projects/<account>/.unnamed/` |
| 9 | 930320e | 1 orphan index line after the landing | 0 |
| 10 | 428c245 | `export TRACE_VIEWERS=` and `TRACE_VIEWERS =` missed by the grep | the app's reader names the extra |
| 11 | f0735f6 | a CHANGELOG.md no box holds | the page of the commit (`update.sh`) or the version's tag (`land-data`) |
| 12 | 8857139 | ledger, R18's status | corrected |

**Combined:** 1 with 5 and 2 with 3, since each pair is one mechanism. The rule is in § 0011 and in "Updating later".
**Unasked, 9f366b0:** `update.sh`'s 0.9.1 branch (`close-admission`) is deleted, which paid for the lines. A 0.9.1 box
must go through v0.9.2 first, as README and CHANGELOG already said; one that does not now refuses, nothing changed.
**Growth that stays (+46):** where a file is set aside (16), `drop_unanswered` (17), the address (2), `Landing.changes` (11).
**Landing key moved** (0cc8256): the new survivor row `set aside`. No other digest moved.
**`wip/jl1`** holds the same tree unsplit, but for the line ceiling: land `arc/jl1`.

**Not run:** real systemd, sudo, flock, uv or npm; a real clone (reflink) volume; SELinux; `bootstrap.sh` end to end;
a real box. F8 and F9 were probed with throwaway facts, not kept: neither is a silent unrecoverable loss.

**Know before landing**
- After a healthy deploy the release just replaced goes too, unless a copy names it (finding 6's list).
- A box on a pre-release checkpoint may hold an old `.before-update` without a release name: nothing reads or removes it.

**Rows to file**
- A run in flight imports lazily through `current`, so after a switch it can load the new release's modules. Closes when
  a run's process is started from its release's resolved path (`releases/<name>`), and pruning asks which releases run.
- `update.sh` reads `TERMNORM_TOKEN` through `read_env_kv`'s own grep: finding 10's shape. Closes on the app's reader.
- One row for the lander, told apart.
