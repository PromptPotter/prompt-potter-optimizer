# wv-judge: the offline judge judges every leg it runs (cloud · Sonnet)

**Binding.** `briefs/wv-shared.md` binds you (BASE `3c3fde9bb`).

**Root.** The offline judge leaves `potter/rebased` unjudged and reads two known derived-file noises as moves, so
every chain hand-checks them.

**Closes:** **The rebased leg is unjudged and shows no unlock** (the judge reads the fork count and its unlocks),
**The judge reads two derived-file noises as moves** (the clock-hashed fork id in `index.json`, `at_offset` after
a reshape: mask both at the source), **An L4 transcript fact opens its own outer**.

**Owns:** `scripts/offline_run.py`, the offline world under `scripts/`, `tests/`. Touch nothing in `promptpotter/`;
if a row's root is there, stop and report.

**Done when** three self-runs read every leg `UNMOVED; derived UNMOVED` including `potter/rebased`, a seeded
second fork reads MOVED on it, the three rows are gone, and the full gate is green.
