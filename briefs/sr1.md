# sr1: a seat reads its own run, and a wait names its hold

You are chain **sr1**. Root **R16**. Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), `docs/specs/code-debt-cleanup.md` § R16 at your base, and
`git show origin/out/sg2-report:report.md`. This stub wins over all.

- **Model: Opus. BASE: `9ad6245bf`** (`origin/wip/ln10`): `git fetch origin wip/ln10 && git checkout -B arc/sr1 9ad6245bf`.
- **Why now:** L4 pilots run one after another. Today a second outer on one data home reads the first one's ruler lines, so every pilot needs a fresh home and buys everything again.
- **The end state:** what a seat reads is a function of its own run, whatever else the home holds; and a wait on money names the hold it waits for. Close these rows, one commit each:
  1. "A seat's own ruler lines are its id's, not its run's": the fold and `RulerOwn` name the seat by its path (the outer cycle, then the id).
  2. "The loop's saturation verify picks rows off the whole archive": its own walks' rows alone, under `ArmOf`.
  3. "A replayed answer's grade is its buyer's": a seat's ruler reads what its own run asked, whoever bought it. Keep the Optimize decision (`docs/decisions.md`) as it stands.
  4. "A wait closes on a sibling's answer", "`_ScoringPhase.wait`'s stall branch is entered by no leg" (count its entries over the whole offline run first), "One word, `waiting`, names two concepts",
     "A refused ask's exception is never retrieved".
  5. "A campaign's share leaves out holds the cap counts" and "A bench set-aside does not say what it left out": one count, the cap's. If a decision moves on `potter/capped-unmeasured`, say why it is the
     honest one; if it is not, stop and report.
- **Prove 1 to 3 by hand** as the rows' re-tests say: `pin` at 2, then 3 inner rounds on one home; each seat's round 1 opens on its own line alone, and a replayed seat still replays (nothing is bought twice).
- **Keys may move** (accepted by the operator); name each move and its author. No migration code: old files are reset.
- **Files:** `promptpotter/` where the rows point; not `optimizer_manifest.py`, `mask/`, potter's `pipeline.yaml` (chain `lv2`), not `scripts/offline_world.py` (chain `of1`; a judge change you need goes in its own
  commit, named).
- **Proof:** the full gate `--py --web --against 9ad6245bf` at the tip, `--changed` between; the package shrinks or the report says why not.
- **Push:** `wip/sr1` after every commit, then `arc/sr1`, `out/sr1-report`, under 90 lines. No paid call, no xdist, no WSL gate, never `--no-verify`.
