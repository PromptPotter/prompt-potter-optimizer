# wr3-subtree: a listing's subtree is its rows with a scope; one name per thing (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr3-shared.md`.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `domain/hierarchy.py::SubtreeCampaign`, `::SubtreeCycle` and `::SubtreeCampaignFacts`. They extend the listing's
  campaign, cycle and facts rows so a subtree can be served. wr2-fold left them standing because the merge
  reshapes the listing's OpenAPI schema, the generated TS and the webapp's readers. That is this brief's work:
  W moves no data for it.
- The module-name pairs of **Names collide across layers** (§ 01):
  - the two `hierarchy.py` files (`application/` and `domain/`);
  - the two `power.py` files;
  - `evidence/read.py::_CycleFacts` beside `cycle_state.py::CycleFacts`. Rename the `evidence/read.py` one, because
    `cycle_state.py` is wr3-chain's.
  In each pair, rename the one whose name stopped describing its contents, with its doc and `CLAUDE.md` rows.

**The collapse.** A served subtree is the listing's own rows under a scope: one row type per level. A subtree
field that only the subtree fills is a field of the listing row, with its absence stated. A subtree whose rows
need a field the listing cannot hold is a design to report: what the field is, and who reads it.

Close these rows:
- **A listing's subtree restates its rows as three twins**;
- **Names collide across layers**.

**Data.** None. `SERVED_CONTRACT` moves: regenerate it, the OpenAPI spec and `types.generated.ts`. Name each
served JSON change. The webapp's readers follow the one row type. Decisions and requests stay unmoved on every
leg, and derived files too, unless one carries a served row; name any that does.

**Owns:**
- `domain/hierarchy.py`, `application/hierarchy.py`, `application/hierarchy_subtree.py`;
- both `power.py` modules, `evidence/read.py`'s `_CycleFacts`;
- `mask/tree_lens.py`, `views/render/export.py`;
- the webapp's listing and subtree readers, and their tests;
- every import line of a renamed module. wr3-scope owns the `run_scope` import lines.

**Done when:**
- `git grep -cE "class Subtree(Campaign|Cycle|CampaignFacts)\b" -- promptpotter` is 0;
- the row's re-test, `git ls-files promptpotter | xargs -n1 basename | sort | uniq -d | grep -v __init__`, loses
  `hierarchy.py` and `power.py`;
- every leg is unmoved;
- package lines are measured;
- the full gate is green, `--web` included.
