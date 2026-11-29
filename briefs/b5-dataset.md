# b5-dataset: a resolved dataset carries the definition it read, and a check-in plans off its draft (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/b5-shared.md`.

**BASE.** `origin/base/w-wave4` at `46e9c3f5b`. b5-round0 and b5-scope run beside you, and neither touches your
files.

Paths are under `promptpotter/application/` unless they start with `domain/` or `infrastructure/`.

**Why.** This chain closes two debt rows: "A resolved dataset is resolved again past the seam" and "A check-in's
cycle plan selects beside its landing's refusal". The definition is read twice past the seam:
- `infrastructure/store/dataset_access.py::ResolvedDataset` (11 lines, four fields) carries no definition;
- so `datasets/loaders.py::definition_source` re-reads it five times (:315, :324, :331, :346, :369), and
  `initialization/mint.py:1158` reads it a sixth time;
- `domain/checkin_draft.py::UploadBasis.connector` is a bare `str` (:21);
- a check-in lands its draft (`mint.py::_land_draft`, 46 lines, one caller `open_checkin`:1201) and only then
  selects its cycle plan again.

**Links.** Each link is one commit. Link 3 needs link 2, which needs link 1.
1. **The carrier.** `ResolvedDataset` holds the definition it read, a draft's included.
   - `definition_source`'s six re-reads go, and so does `loaders.py::resolve_bank` (one caller,
     `wiring.py:175`).
   - Edit these to read the carried definition: `fetch_bank` (`startability.py:153`), `held_bank`
     (`startability.py:132,148,180`, `views/measurement_log.py:222`) and `pipeline_resolve.py::basis_source`
     (:338).
   - `UploadBasis.connector` takes the definition's own connector type.
2. **A `Session` over a draft-held dataset.** The name lookups at `wiring.py:201,280` go: the session reads the
   resolved dataset it is handed.
3. **The check-in plans off the draft.**
   - `_land_draft` is no longer an ordering step, so it goes.
   - The `resolve_dataset(` calls in `initialization/` go (4 today).
   - One `select_optimizer` call runs between a draft's Start and its first plan. Show it with a trace or a test.
   - `mint.py::resolve_cycle_plan` keeps its other callers (`mint.py:592,956`, `inner/spawn.py:262,289`). Only
     the check-in's second selection goes.

**Old code. Each item reaches 0 by def:**
- `loaders.py::definition_source`, its calls in `loaders.py` and `mint.py`, and `resolve_bank`;
- `mint.py::_land_draft`;
- the `wiring.py` name lookups;
- the `connector: str` field.

**Data.**
- **Links 1 and 2:** none.
- **Link 3:** none if the minted config is byte-equal. If its bytes move, the campaign id re-keys: stop and
  report before you push.

**Owns:**
- `datasets/loaders.py` and `datasets/startability.py`;
- `infrastructure/store/dataset_access.py::ResolvedDataset`;
- `domain/checkin_draft.py`;
- `initialization/wiring.py::{init_services,session_bank}` and its name lookups;
- `initialization/mint.py::{open_checkin,_land_draft,CheckinStart.open}` and :1158;
- `initialization/stages.py::checkin_arms`;
- `pipeline_resolve.py::basis_source`;
- `views/measurement_log.py:222`.

**Not yours:**
- `mint.py`'s other launch classes, which a later chain collapses;
- `dataset_access.py`'s nine `stores: Stores` signatures, which belong to a later b5-scope link;
- `wiring.py::_session` beyond its dataset read, which belongs to a later b5-node.

**Done when** (each fails at BASE; today's count is in brackets):
- `git grep -c "definition_source(" -- promptpotter/application/datasets/loaders.py promptpotter/application/initialization/mint.py`
  is empty [6 and 1].
- `git grep -n "connector: str" -- promptpotter/domain/checkin_draft.py` is empty [1].
- `git grep -nw "_land_draft" -- promptpotter | wc -l` is 0 [2].
- `git grep -n "resolve_dataset(" -- promptpotter/application/initialization | wc -l` is 0 [4].
- `git grep -nw resolve_bank -- promptpotter | wc -l` is 0.
- **Sizes** [now]: `loaders.py` ≤ 380 [399], `wiring.py` ≤ 385 [392], `mint.py` ≤ 1,170 [1,205],
  `checkin_draft.py` ≤ 219 [219], `dataset_access.py` ≤ 444 [444] (the re-reads pay for the field).
- Every leg and the six digests are unmoved. The full gate is green.
