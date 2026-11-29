# b6-shared: batch 6 lands at the def list (binds every `b6-*` and batch-6 `b5-*` brief)

**BASE.** Each brief names its own BASE. Run `common.md`'s ancestor check against it and report it, then read
`git log -6 935d07f6f` first.

**`b5-shared.md` binds you**, with the changes below.

**The landing rule (critique 3, 11-29).**
- A chain is done when the old code its brief names is at 0, by def, and its files are at their sizes.
- A link whose collapse you cannot finish is not filed as a row. Stop that link, and report exactly what blocks
  it, with the def and the line.
- Never land a narrowed version of it.

**Decided before dispatch.**
- Every fork your brief needs is decided in it. If you meet a fork the brief does not decide, stop that link and
  report.
- **A re-key is accepted:** name each digest and behaviour key old → new in the commit body.
- **A run-data wipe is accepted:** say RUN wipe in the commit body, and name what the landing drops.
- **Only a SURVIVOR reshape stops a link** (`store/data_root.py`'s SURVIVOR rows): a user, API keys, install
  config, bulletins or job files.

**`scripts/complexity_ledger.py::BASELINE`.**
- Set a row you move to its measured count.
- The reason goes in the commit body only. Add no comment line to the ledger: its history comments were deleted
  at `935d07f6f`, and git holds that history.

**Claims.** Every number, deleted def and row a commit message names must be true of its own tree. Print the
digests with `scripts/offline_run.py --digests` on that tree. Never copy them from an earlier commit.
