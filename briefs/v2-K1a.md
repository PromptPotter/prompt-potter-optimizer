# v2-K1a: a refusal is a row of one table (cloud · Sonnet)

**Binding:** `briefs/common.md` and `briefs/v2-shared.md`. **BASE:** `origin/release/next` at `238b538e1`.

**Why.** "A new served refusal" is one of the change kinds that scatters widest: 119 codes are raised at 160
literal sites in 61 files, with no table, and the browser keeps a hand list. This link builds the table. The sweep
of the 160 sites (K1b) closes the wave on the merged tree. It is not yours.

**Read first:**
- `briefs/v2-sequence.md`: § 1 (the row "Control → all"), § 2 C17, and § 5 "Kt · K1a′";
- `briefs/v2-attack.md`, attack 4;
- `briefs/v2-design-control.md`, link K1.

**Goal (K1a′).**
- `shared/errors.py::REFUSALS` has one row per code: `(code, HTTP status, offered acts)`, 119 rows. The words stay
  at the raising site; a row holds no wording.
- Three codes are raised with two statuses today. Their row carries the decided status:
  - `host_bearer_refused` → 401;
  - `data_root_unlanded` → 503;
  - `campaign_roster_unreadable` → 409.

  The raising sites keep their current status until K1b, which moves them.
- `scripts/build_ts_types.py` generates `RefusalCode` into `webapp/lib/api/types.generated.ts`.
  `webapp/lib/api/errors.ts`'s hand list goes, and it reads the generated type.

**Files you own:** `shared/errors.py`, `scripts/build_ts_types.py`, `webapp/lib/api/errors.ts`, and the generated
files, regenerated and never hand-edited.

**Test first:** every code a door answers is a `REFUSALS` row. It holds once the table exists, so write it with the
table.

**Done when:**
- `RefusalCode` is generated;
- the test above is green;
- `errors.ts` holds no hand-written code list.
- `x-served-contract` moves once, named in the commit.

**Falsifier:** `v2-shared.md`'s; every `every_door` test; the webapp build (`npm run build` in `webapp/`, as the
gate's web checks run it).

**Wipes:** none.

**Stop** if:
- a fourth code is raised with two statuses;
- two sites raise one code with different offered acts (a user-visible choice);
- a file outside your list needs an edit.
