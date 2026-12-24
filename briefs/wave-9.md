# Wave 9: the ledger's open rows, by root

These rules win over `common.md`; `wave-7.md` and `wave-8.md` are not read any more. A chain's own stub wins over these.

- **BASE for every chain: `17b139f02e2a503c3ec10a91edec21b0e09de8f0`** (`origin/arc/ln23`: checkpoint 12 with the nine chains of the release review joined).
  `git fetch origin arc/ln23`, `git cat-file -e 17b139f02`, then `git checkout -B arc/<id> 17b139f02`. `common.md`'s ancestor test against `release/next` does not hold for it and is waived.
  Three more landings come between you and the tip you will be replayed on (the graders' chain `rg1`, the store's `rs2`, a small join): **keep each commit to one row**, never merge, never rebase onto anything.
- **Your spec is your rows in `docs/specs/code-debt-cleanup.md`** (read its rules 1 to 8 and `docs/architecture.md` §0, §0.5 first). Run each row's **Re-test** at your base before you act: a row that no longer
  stands is deleted, with the reading that says so. A chain ends on the root's zero, or says which rows stand and why, under the same root.
- **The root, not the patch.** Take the smallest shape that makes the wrong state impossible, name it, and say why where you differ from the row. Look for the same mistake at every other site of the same shape and close
  those with it. A row whose remedy costs more than its defect is closed by ruling: say so in one line of the root's text and delete the row. "Stands by design" is a sentence in the root, never a row.
- **NO SHIPPED DEFAULT MOVES** (the owner, 2026-12-24: "we are not building anything based on an unproven hypothesis"). No number, prompt text, menu, model, race or schedule setting that a run starts from changes, and
  no text a model is sent. A fix that would need one stops there and is reported.
- **Run data may be reset on the operator's word; accounts, logins, keys, terms, grants, uploads and money never.** Nothing is deleted without a command that named it. No migration code, no reader of two shapes, no old
  name kept beside a new one.
- **The files are split by owner.** In a file you share, touch only the defs your rows name, and list each one in the report.
  - `cl1` `application/commands/`, `application/runner/entry.py`, `application/bench/fork.py`, `domain/records/box.py`, `application/embedded_run.py`, and `launcher/admission.py::change_budget` alone
  - `hp1` `application/evidence/head_to_head.py`, `application/head_to_head_price.py`, the start's and check-in's payload fields they need · `ld1` `domain/pipeline_params.py`, `shared/plugin_registry.py`, `deploy-linux/`, the ledger's § Nits
  - `ev4` `application/scoring/formula/functions.py`, `domain/evaluator.py`, `webapp/components/{files,searchpoint,candidates,criterion}`, `shared/composite.py`, `views/render/ansi.py`
  - `lg1` `scripts/offline_*.py`, `tests/world.py`, and `application/scoring/turns.py` where its one row asks
  - Closed to all of you: the rest of `application/scoring/` and `domain/cell_bindings.py` (`rg1`), `infrastructure/store/`, `infrastructure/projections/`, `domain/money_fold.py` and the rest of `admission.py` (`rs2`),
    `application/account.py`, `infrastructure/identity/` and `domain/money_admit.py` (another landing). A row that needs one of them: write the change as a diff in your report.
- Generated files, `landing_key.json`, `behaviour_keys.json`, `BASELINE`, CHANGELOG and the ledger are the lander's to merge: remake each on your own branch. A CHANGELOG line goes in only where a user of v0.9.2 would
  notice the change.
- **No test by default.** Each fix is proven by its scratch script, red at the base and green at your tip, both outputs quoted in the report. One fact is admitted only for a silent loss nobody could undo (money, a
  deletion) that no leg reaches; name the loss in the commit body. Only `lg1` adds or changes a `Leg`.
- **Lines:** this wave deletes. Net package lines over your branch at or below zero is the aim; name what stays as growth and what it buys. Hunt the deletion in the files you own.
- **Proof:** `python scripts/gate.py --changed` per commit; at the tip the full gate `--py --web --against 17b139f02` once, green or red by a named, intended move. No paid call, no xdist, no WSL gate, never `--no-verify`.
  Edit with the Edit tool, never by scripts.
- **This repository is public, its branches and reports too.** Name a defect by what goes wrong and what closes it. A weakness that the released v0.9.2 also has and that somebody could use against a running installation is
  not described anywhere you push: write "one row for the lander, told apart" and nothing more. No figure read from a live installation.
- **NO PULL REQUEST, ever.** Push only `wip/<id>` (after every commit), `arc/<id>`, `out/<id>-report`.
- **Commit trailer:** `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>` (it replaces the one in `common.md`). Subjects are plain English: what changed for whoever reads the history, no chain id, no root number, no
  "wip" in what you push to `arc/<id>`.
- **Report** under 45 lines: one line a row (closed, how, commit; or stands, why), what else of the same shape you closed, net lines by kind, digests moved, symptoms with file and line. Then "Rows to file" for anything true
  that you did not fix.
