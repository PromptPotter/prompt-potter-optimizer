# bb-splits: move N14, a domain file names one concept (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N14**, § 3's tree rows marked [N14], and § 8's N14 rows ("`domain/sample.py`'s name", and
`cells.py` in "Names collide across layers").

**Pure splits.** Each split moves code and its import lines and changes no behaviour:
- `domain/sample.py` → `bank.py` + `archive_row.py` (sample.py goes);
- `domain/scoring.py` → `scoring.py` + `scoring_spec.py`;
- `domain/cells.py` → `cells.py` + `cell_rows.py`, if § 3 still holds at BASE (re-find by symbol);
- `domain/spend.py` → `spend.py` + `money_text.py` (the served words).

Re-check each split at BASE: if a file no longer holds two concepts, leave it and say so. A name that
stops describing its contents is renamed with its doc and `CLAUDE.md` row in the same commit.

N2 has landed, so a member's key reads the names it binds: re-pointing an import moves no key (bb-fence2's
`fork.py` rename probe). Prove it: every `behaviour_keys.json` digest is unmoved, and equals-main shows
decisions and requests unmoved for every leg. **If a digest moves,** name the file and line that moved
it, cut that split, and report it. Never regenerate `behaviour_keys.json` to absorb it.

Owns: the nine `domain` files above and every import line that names them. Neighbours whose files you
touch by import lines only (name each in the commit body; the orchestrator resolves conflicts at
landing):
- `bb-session` (N4), in the runner, bench and scoring files that import these modules;
- `s2-creates`, in `store/measurement_archive.py`;
- `s2-derived`, in `scripts/offline_run.py` (`domain.sample`, `domain.spend`) and `scripts/gate.py:606`
  (a `domain/scoring.py::anchored_criterion_dials` citation; re-point it if that function moves);
- `s2-guards`, in `tests/test_security.py` (`domain.spend`) and `tests/test_identity.py`
  (`domain.{cells,sample,scoring,spend}`).

One commit per split, or one for all if they are small.

Done when:
- § 3's N14 rows stand (or are named as no longer needed);
- `git grep -n "domain.sample\b\|domain/sample.py"` is empty;
- every key is unmoved;
- the full gate is green.
