# r35 · A campaign is one root's tree; the set of roots is its `campaign_name`

Finished: `arc/r35` at `c3f0ac11`, seven commits on base `276af8cebe3b` (tip of `release/next`; `origin/main` is Fri Dec 18 12:00:05 2026 +0100). R35 stays **PARTLY**, one row left (Q2's fallback).

| Commit | `promptpotter/` | Red, then green |
|---|---|---|
| `56e9ac71` a comparison serves no field nobody reads | +7 -18 | `HeadToHead.verdict`, `rounds_basis`, both `serial_s` served; gone |
| `061bfc70` a start that joins names its root | +23 -37 | `StartCheckinPayload(draft_id, into)` with no root accepted at base; refused |
| `a6805209` an edit joins a campaign by `into` | +8 -8 | `edit-campaign --campaign`; `--into`, no `--campaign` |
| `ec64de05` the set is `campaign_name` | +174 -148 | root probe 27 lines; 0 |
| `4b93e118` words and ledger | +1 -1 | `doc-claims` green, three probes added in decisions § 0009. **Its own gate was red** (below) |
| `6939278f` the launch and its answer say each thing once | +46 -79 | not in the brief (below) |
| `c3f0ac11` a start again, once pressed, is not offered again | +52 -20 | below |

**Commit 6's script** (potter and gepa, no rows held out, joined as `unheld`; `next_acts[1]` posted, asked again).
- Red (before the commit): the start had no `into`, and the same start was in `next_acts` again after both roots ran.
- Green: offered with `into: unheld-unseen`; "both are starting again" while opening; then "both started again. Read them: evidence --subject … --subject …" and only the first start in `next_acts`. The second campaign itself reads a verdict, Controlled.
- All refused (refusal injected in the script at `_root_turn`): the start is offered again whole, and `_beside(...).unmarked` goes from `starting` to the refusing command's id, so the read's version moves.

**Checks at the tip.** `gate.py --py --web --against 276af8ce`: 32 green, exit 0. 118 legs: 111 `UNMOVED; derived UNMOVED`; 7 (`capo/gated`, four `capo/interrupted*`, `potter/joined-needs-rows`, `potter/joined-verdict`) print a derived comparison only, `UNMOVED`. `--digests`: no key moved. Root probe 27 → 0; the hits of the other greps are trees, config sections or `served.json`.

**Landing key** moved: `edit-campaign` and `command log`. The brief expected both starts to move too; they did not. `data-root.generated.json` is byte-equal, `charges` with it.

**Lines** (`git diff --shortstat`): `promptpotter/` +268 -268 (`package_lines` 112773 → 112773, its ceiling); `webapp/` +58 -54; `tests/` +3 -3. `test_lines` 16784 and `test_facts` 229 unchanged. No ledger row rose. The package did not shrink: longer names and commit 6 used what the deletions freed.

**`4b93e118` is red alone** on `surface-ledger`: `package_lines` 112774 of 112773, from commit 4's wraps. The next commit repairs it. `ec64de05` was gated only through `4b93e118`. The other commits' own gates were green; `c3f0ac11` ran the full one.

## Holdout hunks (names only)
- `scripts/offline_run.py`: `EditCampaignPayload(into=…)` in `joined`; `guard.campaign_name` in four texts.
- `tests/rules/test_paired_reading.py`: `GuardMember(campaign_name=None)`.
- `tests/journeys/served_leg.py::a_draw_is_numbered_once_per_minted_root`: `line["campaign_name"]` twice.

## Decided in-run
- `6939278f`: commit 6 would have broken the line ceiling, so real repetition went first, in files of the table: a snippet filter spelled twice in `mint.py`, three constructions of `CampaignAnswer`, a null config in `_mint_ask`, two asserts of one command in `_Acting`.
- `_beside` reads both campaigns' unminted roots in one `unminted_roots` call.

## Rows closed
- "A start that mints a campaign of its own is offered again by the answer that offered it"; "A draft's Start into a campaign that names no root files no label"; the `campaign_id` rename row (Q1). The unread-fields row is cut to `HeadToHeadRow.purpose`.

## Rows to file, and symptoms
- No row to file.
- As the brief's rule has it, "both started again" is also said where one root stands and the other was refused; the second campaign's own answer names the refused one.
- A campaign someone already named `<name>-unseen` that holds a root keeps the second start from being offered.
- `campaign_answer` on a name no root stands in raises `StopIteration` (`_standing_fold`). No caller can reach it: each passes the name a standing root is filed under. The probe script did.
