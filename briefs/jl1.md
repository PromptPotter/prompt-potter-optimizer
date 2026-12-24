# jl1: the copy taken before a landing says whose it is, and only a landing that changes the root takes one

You are chain **jl1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `76013c8b84384d296d099cf976ac823c452c900c`** (checkpoint 14): `git checkout -B arc/jl1 76013c8b84384d296d099cf976ac823c452c900c`.
- A last review read `deploy-linux/update.sh` and `application/maintenance/landing.py` as they stand since `068bfb6f1` (the data root is copied beside itself before a landing) and `b9c1edc7c` (a file no row names is set aside in
  `<data root>.unnamed/`). Both ideas stay. **One root is behind most of what it found: the copy does not say which release wrote it, and it is taken, replaced and offered whether or not the landing changes anything.** See each case red first with the real
  script and stand-ins for `sudo`, `systemctl`, `systemd-run`, `flock`, `curl`, `uv` and `npm` only (a folder of your own as the box), then green. One finding one commit.

1. **Only a landing that changes the root takes a copy.** Changes = the landing key moved, or the dry run drops, moves or resets something. Any other deploy copies nothing and leaves the standing copy, and the release recorded with it, alone. Today a second run of
   the same release deletes the only copy from before the landing and the release that can read it; and a copy under a live run on an unmoved key can fill the volume while the run is paying.
2. **The copy records the release that wrote it** (in its name or a file beside it), and everything that pairs a copy with a release reads that record, never `current`: the check at the start, `way_back`, `stuck`, `prune_releases`. Today a deploy cut off between
   the switch and the rename makes the next one say the landing "never finished" and print a way back that puts the old data under the new release.
3. **The standing copy is replaced only once the new release is healthy**, and never by a copy of a root whose own release never came up green: at the switch the former copy is moved aside by a rename, and deleted after the services have started.
4. **Room is measured before the stop.** Where the root cannot be cloned beside itself, compare its size with the free room of the volume the copy lands on, and refuse with nothing stopped, naming the standing copy as what can be removed.
5. **After a red health line the way back fits what happened:** a landing that changed nothing prints the switch of `current` alone (it loses nothing written since); the copy's command is printed only where the landing changed the root.
6. **`prune_releases` keeps by name**: `current`, the release being built, and the release recorded with the standing copy, instead of "the newest besides", which after a stuck landing keeps the build that never ran.
7. **After a stuck landing, a re-run whose dry run refuses** says "nothing changed" with the service down and prints no way back. It says what is stopped and prints the way back again.
8. **What an account left unnamed stays the account's.** Set such a file aside inside the account's own folder, under a data-root row, so a deletion of the account takes it too; only what belongs to no account goes beside the root. `.gitignore` gets
   `.promptpotter.*/` beside `.promptpotter/`: a source checkout's data root stands inside the repository. `deploy-linux/README.md` says an unnamed file is never deleted, but one inside a campaign's folder goes with its run: say so. **Do not touch
   `application/account.py` or the account page**; another change owns them.
9. **The landing that drops an account's banked answers drops their index lines with them**: today `archive-inventory` then reports index rows with no answer behind them.
10. **`TRACE_VIEWERS` and `DATASET_OFFER` are read once.** Written `export TRACE_VIEWERS=…` or with blanks around `=`, the app reads the setting and the build's own `grep` in `release-tree.sh` does not, so the package is missing. The build asks the app's reader.
11. **A refusal that sends the operator to the changelog names an address that exists there.** A box holds no `CHANGELOG.md` of the release that refuses: print the page of the release's own tag or commit on GitHub, and correct the link in `deploy-linux/README.md`.
12. `docs/specs/code-debt-cleanup.md` says "a reset lands every root v0.9.2 wrote"; a bill book with an old group's hold refuses, by ruling. Correct the sentence.

- **The rule to write down** (`docs/decisions.md` § 0011 and the README's "Updating later", each in the fewest words): a copy is taken when a landing changes the root, belongs to one release, and stands until the next healthy one.
- **Fewer lines and fewer states, not more:** the script should end no longer than it began. No new verb, no new setting. No migration code.
- **Proof:** `python scripts/gate.py --changed` a commit; at the tip `--py --web --against 76013c8b84384d296d099cf976ac823c452c900c` once: every offline leg unmoved. **Push** `wip/jl1` after every commit, `arc/jl1`, `out/jl1-report` (under 45 lines: a line a finding
  with red and green; what you could not run; rows to file). No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
