# Wave 8: the release review's confirmed defects

These rules win over `common.md`; `wave-7.md` is not read any more. A chain's own stub wins over these.

- **BASE for every chain: `f8de4a29ab1dde0420ed7912b1418d96c87c1352`** (`origin/wip/ln21`: the six chains of wave 7 joined on the release candidate `64dd81841`).
  `git fetch origin wip/ln21`, `git cat-file -e f8de4a29a`, then `git checkout -B arc/<id> f8de4a29a`. `common.md`'s ancestor test against
  `release/next` does not hold for it and is waived. Its lander may still rewrite its history, so **your commits are replayed on
  its final tip**: keep each commit to one defect, and never merge or rebase onto anything.
- **Your spec is the findings in your stub.** A reviewer found each on `df632a6bb`, and a second one confirmed it by running or reading
  the code. For each, first re-run or re-read it at your base in a scratch script: a finding that no longer holds is named and skipped.
- **The root, not the patch.** The fix each finding proposes is one reader's opinion. Take the smallest shape that makes the wrong state
  impossible, name it, and say why where you differ. Two findings with one cause are one commit. Look for the same mistake at every
  other site of the same shape, and close those with it.
- **NO SHIPPED DEFAULT MOVES** (the owner, 2026-12-24: "we are not building anything based on an unproven hypothesis"). No number, prompt
  text, menu, model, race or schedule setting that a run starts from changes. A fix that would need one stops there and is reported.
- **Run data may be reset on the operator's word; accounts, logins, keys, terms, grants, uploads and money never.** Nothing is deleted
  without a command that named it. No migration code, no reader of two shapes, no old name kept beside a new one.
- **The files are split by owner:** some of these start later; each has files of its own.
  - `ra1` what an account shows and to whom, the sign-in, the trace sender · `pa1` launching, jobs, `bench/fork.py`, a run's inbox
  - `rm1` `bench/line.py`, `money_admit.py`, `head_to_head_price.py`, `l4/proxies.py` · `rl1` `application/maintenance/`, `data_root.py`, `deploy-linux/`
  - `rg1` `application/scoring/` but `paired.py`, `formula/functions.py` and `formula/matchers.py`, `domain/cell_bindings.py` · `rr1` the first two of those, `optimizers/race.py`, `evidence/`, `mask/`
  - `ro1` `optimizer_manifest.py`, `path_patch.py`, `optimizers/gepa/`, `optimizers/capo/` · `rt1` `formula/matchers.py`, `shared/answer_text.py`
  - `rs2` `infrastructure/store/`, `projections/` but the trace sender · `rw1` `webapp/` · `rd1` the docs, the README and the CHANGELOG's claims
  - `ln22` finishes the join you are based on, beside you: the ledger, the CHANGELOG, the generated files.
  In a file you share, touch only the defs your findings name, and list each one in the report.
- Generated files, `landing_key.json`, `behaviour_keys.json`, `BASELINE`, CHANGELOG and the ledger are the lander's to merge: remake each
  on your own branch. A CHANGELOG line goes in only where a user of v0.9.2 would notice the change (the defect itself, if v0.9.2 never had
  it, is no line).
- **No test by default.** Each fix is proven by its scratch script, red at the base and green at your tip, both outputs quoted in the report.
  One fact is admitted only for a silent loss nobody could undo (money, a deletion) that no leg reaches; name the loss in the commit body.
  Never add to `tests/journeys/`, the `Leg` rows of `offline_run.py` or the gate: name the scenario you would want in the report instead.
- **Package lines:** a fix may add lines; hunt the deletion that pays for it in the files you own, and name what stays as growth.
- **Proof:** `python scripts/gate.py --changed` per commit; at the tip the full gate `--py --web --against f8de4a29a` once, green or red by
  a named, intended move. No paid call, no xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by scripts.
- **This repository is public, its branches and reports too.** Name a defect by what goes wrong and what closes it. A weakness that the released v0.9.2 also has and
  that somebody could use against a running installation is not described anywhere you push: write "one row for the lander, told apart" and nothing more.
- **NO PULL REQUEST, ever.** Push only `wip/<id>` (after every commit), `arc/<id>`, `arc/<id>-2`, `out/<id>-report`.
- **Commit trailer:** `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>` (it replaces the one in `common.md`). Subjects are plain
  English: what changed for whoever reads the history, no chain id, no "review", no "wip" in what you push to `arc/<id>`.
- **Report** under 45 lines: one line a finding (fixed, how, commit; or skipped, why), what else of the same shape you found, digests moved,
  symptoms with file and line. Then "Rows to file" for anything true that you did not fix.
