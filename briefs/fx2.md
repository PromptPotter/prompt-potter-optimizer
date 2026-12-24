# fx2: a deploy knows whose data root it stands on, and never deletes what a way back needs

You are chain **fx2**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This page wins over both. **Trailer of every commit: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.**

- **Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`release/next`): `git fetch -q origin release/next && git checkout -B arc/fx2 276af8ceb`.
- **Files that are yours:** `deploy-linux/update.sh`, `brand-env.sh`, `verb.sh`, `release-tree.sh`, `health.sh` and what the shape below needs of `land-data`, `deploy-wait` and `domain/data_root` rows; `deploy-linux/README.md` § Updating, `docs/decisions.md` § 0011, the CHANGELOG lines about the copy. Nobody else has them open.
- **The findings:** `briefs/fx2-findings.md`, ten of them, each run on a scratch box by one reader and run again by a skeptic. Three would cost somebody their data or their run. All were brought or left open by the change that made `update.sh` keep one copy.
- **The scratch box:** `briefs/fx2-lab/` (`git archive origin/brief/wave-5 briefs/fx2-lab | tar x`; never commit it). Stand-ins for `sudo`, `systemctl`, `systemd-run`, `flock`, `curl`, `df`, `npm` and a release's Python, over the real `update.sh`; `lib.sh` makes a box (`mkbox`), deploys (`dep M --reset`), shows it, and runs the way back a deploy printed;
  `s2a` to `s13` are the findings as scripts, `kill1.sh` with `killer.sh` kills a deploy before any line you name. Set `LAB_TREE` (your checkout) and `LAB_BASE` (one at the base). It was written on Windows: try it on the base first, and see each finding red there.

## The root

`update.sh` answers "what do I keep, and what does a way back lead to?" from three guesses: the link `current`, the name of a copy, and whether a copy is called pending. One word, pending, means both "a landing that never finished" and "a release that landed and is not healthy yet". Every finding but the last few follows from that.

**One fact is missing: which release the data root belongs to.** A landing that changed the root makes it the landing release's; a release that comes up healthy on a root nothing changed takes it over; a red release that landed nothing does not. With it on disk, the rest is read off it:

- **every** landing that changes the root takes its own copy, of the root as it stands, belonging to the release that fact names; it has its final name at the switch, whatever health says;
- **pending** means one thing: a landing that never reached its switch;
- an older copy goes once a release is healthy and the newer copy's own release had been healthy;
- a way back leads to the newest copy where the root's release landed it and is not healthy yet, else to the root's release alone, and it leaves the fact true;
- the releases on disk are deleted at ONE place, right after the deploy lock is taken, and what stays is: `current`'s, the one being built, those a copy belongs to, the one the root belongs to; and nothing at all is deleted while a job holds spend.

**Look for the shape in which this is least code.** The one I would try first: the fact lies IN the data root, a file beside `jobs/.landed-schema`, so a copy carries it, and putting a copy back restores it without a second step; the copies' names are then for people alone. If a link beside `current` or the copy's name turns out simpler, take that, and say why in the report.
Weigh also what counts as healthy for this fact: a provider that refuses the server's key, a silent channel or a backend that is down can keep a row red for weeks, and says nothing about whether the release works. The rows decide the exit code as they do today; which of them decide what may be deleted is yours to settle, with one sentence in `docs/decisions.md` § 0011.

## What must hold afterwards, each shown on the scratch box

1. What a release wrote while it served accounts is, at every moment, whole in the root or in a copy that a printed way back leads to, until a later release has come up healthy on a root that holds it. With `--reset` too.
2. A way back, run as printed at any time before the next deploy ends, starts a release that is on disk, reads the root it puts in place, and is the last one that was healthy on it, or the one that landed it.
3. "nothing changed" is true: no release, copy or name differs, and no service was stopped or stands stopped.
4. No release a live run executes from is deleted. (A run is its own process and outlives the restart; it reads its tables and prompts from its release's folder to its last round.)
5. Of two deploys at once the second is refused in one line and changes nothing; it prints no way back, because the first owns the root.
6. A deploy killed before any line: the next one says what happened and leads to a whole state; no unnamed copy of anybody's data stays. Run `kill1.sh` over every line from the lock to the end, over a green release and over a red one.
7. The preflight speaks first: without `deploy.config`, with a wrong `INSTALL_DIR`, before `install-service.sh` has run, the person reads what to do and no command that leads nowhere.
8. Every refusal while the services are stopped, a fetch that fails and a mistyped tag among them, prints the way back; there is one def that ends a deploy that did not land.
9. `read_env_kv` reads `export NAME=value` as the app does.

A table of state × event (the box: healthy, red after a landing, red without one, a landing cut off, first deploy after install; the event: same key, moved key, `--reset`, a refusal at each step, a kill, a reboot, a second deploy, a way back) belongs in your report, one word a cell: what is kept and where the way back leads. A cell you cannot fill is a finding of your own.

**Lines:** `update.sh` has 330 today and ends at or under that; its header says the shape in fewer words than now. A box of v0.9.2 or of any earlier checkpoint has no such fact: the first deploy of this script takes it as `current`'s release, and nothing else is written for old boxes.

- **Commits:** the fact and the copies; the one place where releases go; the exits and the preflight; `read_env_kv`. Each `perf|fix|…(deploy)` subject reads as a person's gain, no bullet over 110 characters, three at most.
- **Proof:** `gate.py --changed` a commit, the full gate `--py --against 276af8ceb` once at the tip (`equals-main` unmoved), the lab's scripts red at the base and green at the tip, and the table. No test joins the suite unless the suite already runs this script.
- **Push** `wip/fx2` after every commit, `arc/fx2`, `out/fx2-report` (under 60 lines: the shape you took and why, the table, lines, what could not be tried without a real systemd box). No pull request, no paid call, nothing about a real server.
