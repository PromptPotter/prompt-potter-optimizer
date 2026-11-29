# bb-mint: move N10's collapse, one framed mint; a request's ask is data (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N10**, § 3's de-duplication lines for N10, and § 8's rows mapped to N10 (†). N10's moves have
landed: one `mint` in `initialization/mint.py`, INIT is one package, `jobs/launcher/` is
`admission.py`, `held.py` and `opening.py`, and resume and fork are `bench/{resume,fork}.py`. The
de-duplication § 3 counts on was not built.

**The root.** One launch is still minted through four wrappers and asked through one class with two
jobs:
- `mint_framed_cycle` → `mint_framed_arms` → `mint_arms`/`_mint_all` → `mint`. Make it one framed-arms
  mint that every door calls. The doors are CLI and `/potter-run` through `commands/launching.py`, REST
  and the webapp through `CommandDispatcher`, `embedded_run.py`, check-in Start
  (`CheckinStart.open`), a head-to-head (`group.py::AdmittedHeadToHead.minted`) and L4
  (`InnerSeat.open`).
- `initialization/mint.py::LaunchRequest` carries both the admission's reads and the INIT `open`, so
  `jobs/launcher/admission.py::admit_and_hold` type-imports INIT. The ask is data in `jobs/launcher/`.
  Its open belongs to `initialization/open_cycle.py`.
- Admission's probes and `run_init` plus the check-in's de-dup, as § 3 counts them.

**Carry these rows** (debt doc):
- "The mint is wrapped four deep". Re-test: `git grep -cE "^(async )?def mint" --
  promptpotter/application/initialization/mint.py` ≤ 2.
- "A request's ask and its opening are one class". Re-test: `git grep -c initialization --
  promptpotter/application/jobs` is 0.
- "A head-to-head's arms share one launch span": give each arm its own span. That re-times the
  head-to-head leg. Measure it: equals-main must keep decisions and requests unmoved, and clocks may
  move.
- `datasets/draft_build.py` imports both `jobs/quota.py` (`launch_bound`) and `jobs/holds.py`. If
  `launch_bound` belongs in `holds.py`, move it and say so in the report. `roadmap.md` cites it, and
  you never edit roadmap.md, so the landing re-points that citation.

`job` and `queued launch` are SURVIVOR rows (`data_root.py`): their bytes stay, or the move ships a
one-shot migration. No wipe, no re-key: equals-main shows decisions AND requests unmoved for every leg,
`--derived` is unmoved, and every digest is unmoved. If one moves, stop and report it with the leg.

Owns: `initialization/{mint,group,open_cycle}.py`, `jobs/launcher/*`, `jobs/{quota,holds,shares}.py`,
`commands/{launching,opening}.py`, `preflight.py`, `datasets/draft_build.py` (import lines), with tests
and docs. Running beside you:
- `bb-inner` (N11) moves `runner/inner/` to `application/inner/`. Its `spawn.py` builds `InnerSeat`: change only
  that one mint call there, and name it. `open_cycle.py` is yours. bb-inner may change only its import
  lines and the line that hands a session its spawn.
- `bb-cycle` and `bb-walk` touch none of your files.

Done when:
- every door reaches one framed mint, and the doors are listed with their path;
- the carried rows' re-tests pass;
- equals-main and `--derived` are unmoved for every leg;
- the package lines are given against N10's ≈ −650 (the moves landed −100), with `type_cycles` and
  `ladder_edges`;
- the full gate is green.
