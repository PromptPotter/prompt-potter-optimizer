# rt-upload: an upload's file says what its start resolved, and a pick is the campaign's (R41's last rows)

Base: `f4c4626ff6` on `origin/base/roots12`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/specs/backbone-v2.md`, and R41 in `docs/specs/code-debt-cleanup.md` with its rows.

**The root.** A named dataset has a file that says which model answers it. An upload has none: its connector's template is laid under it at every read, so a release that moves the template's model moves every stored upload. What a person picks at the check-in is filed as the dataset's own value, and the account's tier may lay its first model over it afterwards. So the question "what will run, and who said so" has no single answer for an upload. In the end Start writes into the upload's file what it resolved, once; from then on an upload is a dataset like any other; and a person's pick is the campaign's `ConfigPatch`, like every other change (`campaign_config.py::ConfigPatch`, `MAY_SET`, landed just before this base).

**Rows it dissolves:**
1. a person's pick on an upload is filed as the dataset's own value;
2. an upload's file states no model;
3. a draft cannot name its optimizer's model;
4. a thinking level typed at a start is dropped where the account's tier swaps the model.
One rule covers 1 and 4: **a typed value runs, or the press refuses it by its path. It is never replaced in silence**, on any account. Where the tier does not offer the typed model or level, say what it offers. Where nothing was typed, the tier's choice stands as today.

**What should go:** `draft_campaign.py::UPLOAD_DEFINITION_KEYS` and the split of an upload's edit in `pipeline_resolve.py::DraftSource`; the upload's own branch at every reader that asks "is there a dataset" where the file now answers; whatever of `free_tier_overlay` only mended the silent swap. Look for the reader that still treats an upload as a special case, and end it. **Do not** split every read of `current_config` into "served" and "the dataset's": an earlier design reckoned that at 20 to 30 lines more, and no other row needs it.

**Smaller, or not built.** This part was reckoned about even. Law 3 of the backbone asks for fewer lines and fewer forms. If your census says it grows, land the part that shrinks, and say in the report what the rest would cost. No migration of stored uploads: the run data is reset once with this wave, so read ONE shape.

**Files:** `application/pipeline_resolve.py`, `application/datasets/draft_campaign.py`, `application/free_tier.py`, `application/initialization/mint.py`, `domain/campaign_config.py`, the check-in's page where it shows which model runs. **Other chains own** `infrastructure/backend.py`, `application/scoring/`, `domain/{spend,scoring}.py`, `connectors/{harbor,dbllmbench}.py`, `application/inner/spawn.py` (a cell's cost) and `application/evidence/`, `domain/evaluator.py` (the grade): there a renamed import and nothing else.

**Proof.** No shipped dataset moves a decision, a request or a key; an uploaded one keeps what it runs today unless a value was typed and replaced. Properties, not cases: over every account kind and every typed value, what is sent is what was typed, or the press refused it; and a second campaign on an upload starts on what its file says.

**The page.** This base's change of every settings body was never looked at by eye. Take pictures, light, dark and phone width, before and after: the check-in of an upload with a model picked, with a level picked, with a setting emptied; the fork panel with one value changed; the start form of a comparison. Nothing may look different but the words your rule asks for; list each such word.

At most three links. In the report: the words that changed, what a free account sees now that it did not, the pictures.
