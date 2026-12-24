# cg1: the changelog read against v0.9.2

Branch `arc/cg1`, one commit on `276af8ceb`, one file: `CHANGELOG.md`, its `[Unreleased]` section. Every other byte of the file is unchanged (compared).

| | before | after |
|---|---|---|
| lines | 265 | 110 |
| words | 8,944 | 2,702 |
| bytes | 52,164 | 17,096 |

That is a third of the old length, not the quarter asked: `### Upgrading` alone takes about 30 lines. Trimming further would start with the API block.

**Proof:** `python scripts/gate.py --changed`: 3 checks green, 2 left out in part (ruff, no Python moved).

## The claims (tables: `cg1-claims/`)

Two of the tables' columns are where the thing stands in v0.9.2 and here. Where both say `read`, it was read in both trees and only the verdict is filed.

- False here: 1 (line 96, a run-wide temperature above 2 is still refused).
- Cut because the fault came after v0.9.2: 7 (44, 52, 173, 184, 224, 227, 246: for 246 no v0.9.2 command could reach it).
- Cut because v0.9.2 already had it: 1 (84). Moot after the reset: 2 (85, 126). Internal, marginal or said twice: 12 (71, 72, 76, 81, 87, 89, 101, 103, 114, 127, 182, 243).
- Partly wrong, corrected or cut to the true half: 47 rows, among them 31, 34, 38, 59, 65, 98, 135, 166, 169, 198, 201, 216 and 217.
- The rest is true and stands, shortened or merged by subject. Small true repairs of single screens were left out for length.

## Added

- Upgrading: an own optimizer manifest of v0.9.2 refuses the landing, `--reset` too; a copy of a bill book beside the original refuses it; `land-data` takes no copy of its own; `judges:`; `fixed_answers`; own plugins; a wrong answer no longer keeps a fifth of its composite; the way back.
- A start refused where the prompt alone is too long, or no task is stated; a comparison's refused and waiting roots; Duplicate; `queue_expired`, `campaign_name_taken`; one unreadable campaign or dataset no longer hides the others; `update.sh` extras, backend check and exit 3; eight research datasets; the start and fork forms; `graded_by` order; connector and selector contracts; `### Removed`.

The upgrade was tried on a data root v0.9.2 wrote (an offline campaign, own, uploaded, dialled and `per_cell` datasets, own manifests, two bad bill-book lines). Each replacement formula compiles here.

## Not verified

- `sent_spend_bound` with four arguments failing at each launch: read from the code, so the file states only the new argument.
- A v0.9.2 `crown: paired_point` in an own dataset passed the treatment check; whether a launch refuses it was not run.
- The race figures (57 draws, 2.3% against 4.6%) are the old section's, not measured again; every other speed figure is out.
- `update.sh` was read, not run: no server here.

## For the lander

- The version and date of the heading, "this release" in the quote, and the count of 494 commits, are to be set at the release.
- `promptpotter/application/views/render/phase.py:173` still prints `evaluated: 0 candidates` where a round measured only the origin; its opening line is right.
- No sentence in README or `docs/` (specs and decisions aside) names a retired matcher, plugin group, command or knob; they were searched by name, not read whole.
