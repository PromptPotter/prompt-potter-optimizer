# nm1: no data is ever migrated

You are chain **nm1**. Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all, `CLAUDE.md` and `docs/decisions.md` § 0011 included.

- **The operator's ruling, 2026-12-23, which replaces the one of 2026-12-04:** "Migration, we don't need to have any migration code … We can just now delete everything."
  "There's absolutely zero data we need to migrate. Zero. Never." Every campaign ever run may go.
- **Root:** the package carries translators for data nobody needs. **Model: Opus. BASE: `58541eb64`** (`origin/arc/ln6`): `git checkout -B arc/nm1 58541eb64`.
- **The end state:** the code reads one shape. A data root another landing key wrote is refused by one sentence that names `land-data --reset`; that command drops the run data and
  stamps the root. Nothing translates, and no data is ever dropped without that explicit command: a paid run on a root of another key must not vanish at a server's start.
- **Delete, whole:** `application/maintenance/steps.py`; `application/maintenance/migration.py`; in `landing.py` everything that walks, clones, proves or lists a step (`pending_steps`,
  `walked_and_read`, the clone proof if only steps needed it); `tests/edges/step_homes/`, `test_step_homes.py`, `test_landing_steps.py`, `test_fork_mint_step.py`, and the parts
  of `test_landing.py` that prove a step; the gate's `step-homes` check and its reads in `scripts/gatehouse/`; every helper, error, notice, CLI flag, `update.sh` branch and served
  field left without a caller. Then read what stands of `landing.py`, `reset.py` and `landed.py` as one thing: where two of them now do one job, one goes. Follow every orphan to its end.
- **Keep:** the landing key and its stamp (they tell an old root from a new one, and jobs in flight read them); the refusal to land beside a live job; and a reset's survivors:
  the user list, API keys, accepted terms, grants, the install's configuration, who the host is, a user's own datasets.
- **Survivors across this release:** print, for each survivor kind of `data_root.py::KINDS`, whether its shape moved between tag `v0.9.2` and your base. One that moved and holds no person's
  access (the charges book, for one) is dropped by the reset, and `KINDS` says so. One that moved and does hold access (user, key, terms, grant) is a **stop for that kind alone**: name it
  in the report with the smallest hand edit, build no translator, and finish the rest.
- **Docs in the same commit, shorter than they were:** `CLAUDE.md`'s two non-negotiables that name a migration step, `docs/decisions.md` § 0011, `tests/CLAUDE.md` § Step homes,
  `deploy-linux/README.md`, `persistence-and-state.md`, the `potter-release` skill, and CHANGELOG ("Upgrading resets run data; accounts are kept"). Ledger and roadmap rows that
  only a step or a home gives life to are struck. No new doc, no breadcrumb of what stood here.
- **Second commit, the other generated bulk:** `docs/specs/function-verdicts.generated.json` is 2,134 lines. Find its reader. No reader but its own check: delete it with its script. Otherwise
  write it one line per function. Same question for `docs/specs/data-root.generated.json`.
- **Proof:** `scripts/gate.py --py --web --against 58541eb64`, all green, `equals-main` included: no behaviour key, treatment, request or decision may move; one that does is a stop. By hand: a
  root stamped with another key is refused, `land-data --reset` clears it, a user signs in after it, and a campaign starts.
- **Facts:** none added unless a silent loss is reachable that no other fact reaches. LEAN: this chain only deletes; report `package_lines`, `test_lines` and `git diff --shortstat`.
- **ln8 runs beside you** and re-keys steps onto the same tail; a lander joins you later, and there your deletion wins. Do not wait for it.
- **Push:** `wip/nm1` after every commit, then `arc/nm1`, `out/nm1-report`, under 60 lines. No paid call, never `--no-verify`.
