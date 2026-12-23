# sg2: a seat reads its own campaign's ruler, and nothing else

You are chain **sg2**. This file is your whole brief; read it beside `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), and lv1c's report whole
(`git show origin/out/lv1c-report:report.md`: its caveat on round 1 is this defect). This file wins over all.

- **ROOT: R16's rule applied to L4's instrument** (a cell is a function of what its key names). One link.
- **Model: Opus. BASE: `cc3418ad0`** (`origin/wip/ln6`: all seven of ln6's merges). Start with `git checkout -B arc/sg2 cc3418ad0`. Red allowed at base: `equals-main`, and
  the stale `behaviour_keys.json`, `estimator_corpus.json` and `served-values.generated.ts` that lv1c and sg1 report. Never rebase.
- **It lands before the L4 freeze.** sg1 (`tasks.py::InnerTasks._laid`, `family.yaml`), rf2 and lv1c stand beside you on the same base; a lander joins you.

**The defect, read in the code at `bb94316f5`**
1. `application/session.py::inner_spawn_of` freezes the ruler version every seat of an outer cycle reads, plus the seat's own lines since. Before the outer's round 0 closes it is
   the head at launch; after, `_round_zero_ruler` returns `standing_rounds(...).series.get(0).stamp.version`: the version round 0 **closed** on. The origin's seats fold their rows
   during round 0. So the origin's seats read a ruler without them, and every arm of a **resumed** outer reads one that holds all of them. The docstring says a resume pins "the first
   launch's"; it does not. An authored L4 campaign holds at its arm gate and is resumed before its first arm, so all its arms are warm where their origin was cold.
2. The same outer started on a home that already holds rulers' lines, and a second `new` whose member replays the first's seats by content, read two more versions.
3. `domain/l4/cells.py::cell_key` names no ruler, so two readings under two rulers share one key. A seat's race cuts and its critique's words read the ruler (lv1c saw the origin
   cut a variant at 30 cells that the arm measured to 32).

**Reproduce first, printed:** an offline L4 outer that holds at the arm gate, then resumes with an arm that lays nothing the seat's origin does not have but a byte in one unread field, or
the nearest you can lay: the frozen version of the origin's seats and of the arm's, and the first inner request, cut or decision where the two differ. Then a second `new` on the same home.
If the versions are equal, the diagnosis is wrong: stop and report what fixes them.

**Decided**
1. An inner cell's reach is its own campaign's lines alone: `RulerOwn(campaign=<its own>, since=0)`. It is then a function of its key. The paid pilots' first outer ran exactly so.
2. `InnerSpawnContext.ruler`, `_round_zero_ruler` and the choice in `inner_spawn_of` go. Do not add the ruler to `cell_key`, and do not repair the version instead: a seat that reads
   other seats' rows is no function of its own key whatever version is pinned.
3. A head-to-head arm keeps its record's version (`CampaignGroup.ruler_version`): not yours. A seat under a compared L4 outer reads as decision 1 says.
4. Check the other things a seat can read past its own campaign: its memory (`CampaignWalks`, own already), the archive (a cache of answers, not a memory), warm model or rate reads, the
   sample folds, the bank's order. Print each with "own", "content" or "shared". **A shared one that can move a seat's request or decision is a finding: report it by def; fix it only if the
   same deletion closes it.**
5. `docs/concepts/l4.md` ("θ is paired on one ruler ...") and `docs/methods/verdict-resolution.md` § One ruler, one clock ("an L4 inner cell reads its outer round's, so
   `variant − origin` cancels") say the new rule.

**Moves:** L4 legs whose seats read another seat's lines: their inner requests, cuts and decisions, by the ruler alone; the estimator with its corpus. If the estimator does not move, say so
first in your report: a seat banked under the old reading would replay under the new. **Not expected, so a stop:** a leg that is not L4; a treatment; a head-to-head leg; the landing key.

**Proof, printed**
- The reproduction again at the tip: both seats' reach, and no difference left but the arm's own.
- One seat run first and one run last of a panel, and the same panel in the other order: the inner requests byte-equal but for what the asker's tag moves (`offline_world.py::ByCallIdentity`, the
  judge world's own doing). A throwaway.
- `gate.py --py --web --against cc3418ad0`, `--digests` at base and tip, each moved leg named with its first moved read.

**No new fact** unless you find one in the tree that already walks a resumed authored outer and can hold it in a line; name it, and do not edit a judge file. LEAN: this chain deletes. **Lander's
lines, in your report:** the CHANGELOG line, a user's view; rows struck or filed.

**Push:** `wip/sg2` after every commit, then `arc/sg2`, `out/sg2-report`. No paid call, no xdist, no WSL gate, never `--no-verify`.
