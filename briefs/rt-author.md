# rt-author: the finished series under its owner's name, three late commits folded in

Base: `origin/base/roots80`; the range is `25fa3438bc..origin/base/roots80` (45 commits, straight). Read `briefs/common.md`, `briefs/roots_common.md`. Work on `arc/rt-author`, begun at **25fa3438bc** (main), not at the base. History only: no line of code is improved on the way.

**What it is for.** The operator reads this series before it goes to `main`, and every commit there carries his name as author. 42 of these carry the cloud's.

**How.**
1. In this clone set `user.name` and `user.email` to the author of commit 25fa3438bc (`git log -1 --format=%an` / `%ae`), for author and committer alike. Write neither into the report.
2. Lay the 45 again in order, each with `git cherry-pick -n <sha>`, `git cherry-pick --quit`, and one `git commit -F` of its own message word for word. Never skip a hook.
3. Fold the late ones on the way, where they fit without inventing a middle state:
   - b1430f649b (what a steer may pick) into a5bff1499 (a steered fork is a draft);
   - d24e603bda (the upgrade check starts from v0.9.3) into 2a0945d0c (a run this release cannot read stays): its two calls into the released engine go with it, and `offline_run.py`'s `potter/upgraded` leg is green there;
   - 28c44b0704 (the page on your own machine) stays a commit of its own, the last.
   A fold adds at most one bullet to the row's message; a `Size:` line is mended to the count that holds at that commit. Where a fold needs more than ten lines settled by hand, leave the commit at the end and say so.
4. Generated files (`landing_key.json`, `behaviour_keys.json`, the generated types) are written by their own tools in a commit a fold changed, never merged.

**Done when**
- `git diff origin/base/roots80 HEAD` prints nothing.
- `git log --format='%an%n%cn' 25fa3438bc..HEAD | sort -u` prints one name.
- `gate.py --only landing-key,ts-types,ruff-check,ruff-format,layering,mypy,tsc` is green on each commit from the first fold to the last changed one; the whole gate once, on the tip.

**Report** (at most 40 lines): the number, sha and title of every commit in order, with its + and − lines; what was folded and what stayed; the tail of the gate.
