# wr1: what the page shows is served; an untouched control states nothing

Base `df632a6bb`; `origin/main` is of Fri Dec 18 12:00:05 2026 +0100. Tip `arc/wr1` = `9cd1c90`. All nine rows and the nit are closed; none left.

| commit | what | `promptpotter/` | webapp |
|---|---|---|---|
| `55b417d` | rows 1-4: an untouched menu narrows nothing on a fork or a draft | +20/-21 | +8/-6 |
| `faa5fe9` | rows 5-6: the draft is one held object, a ray step names its host | +39/-40 | +60/-48 |
| `dc5ebaa` | rows 7-9 and the nit: leaf kind and headings are served | +87/-85 | +94/-82 |
| `9cd1c90` | the behaviour keys restated (generated file) | +1/-1 | 0 |

- **Size:** `promptpotter/` is net 0 (143/143), not the shrink asked for; webapp net +26, mostly generated types and the served shapes. `package_lines` 110992 → 110992, `p_reads` 286 → 285. No test touched or added; `test_lines` 16935 → 16933, `test_facts` 230 → 230.
- **Gate at the tip** (`--py --web --against`): 32 checks, 31 green. **`equals-main` is red by one intended move:** `current_round.candidates[n].resolved_params.steps[n]` is gone from `dashboard.json`, since `ServedArm.resolved_params` now holds node documents only. No other line differs; every trace is unmoved.
- **Correction:** `dc5ebaa`'s body says round files lose `steps`. They do not, only `dashboard.json` does. Drop that line when squashing.
- **Digests:** one moved, `treatment:potter` `ce7d01a33ef89198` → `29477e7129b28520` (behaviour key `3934b78a6790bc0e` → `89fcec018690f403`). No potter trace moved, so I read it as keyed source being renamed, but did not isolate the line. It re-keys what is banked under potter's treatment. `draft` and `resolve-origin` re-key too. Nothing wiped.
- **Re-tests, base → tip:** `arm {by.individual_id}` 1 → 0; `Input tokens` 1 → 0; `Line total` 1 → 0; `draft.slug`, `draft.headers` 1 → 0 each; `LeafKind` in webapp 0 → 2 lines.
- **Seen by eye** (`shots/`, offline world, numbers synthetic): an untouched steer fork posts `node_narrowing: {}`; prompt edits draw as prompt, not config. The draft page and node editor are one shot. The spend popover has no phone shot. **Not exercised:** starting the draft, launching a fork.
- **Decided in-run:** a draft's edit is stated over the layers below it, so it widens a list narrowed there. Root E and "a derivation the browser runs" are deleted: what stays (`withActs`, `refusalText`, `configRows`, `parseParam`) is presentation, and `cmd_resume` sends the served press.
- **Files outside my list:** `draft_patch.py`, `pipeline_responses.py`, `cycle_state.py`, `hierarchy.py`, `family_ray_queries.py`, `checkin_draft.py`, `cell_rows.py`, `money_text.py`, `dashboard_rows.py`, `inner/tasks.py`; type renames in `indexes/axis.py`, `optimizer_contract.py`.

## Rows closed
The steer fork sends the whole menu as untouched ticks · The model row serves the catalogue as `permitted` while the verdict permits nothing · An operator-added enum value is not marked `user_added` · A draft cannot widen past a narrowing laid below it · The draft wire restates the draft · An inner row names its outer arm by its id · Hand words with no served table · A leaf's kind is declared but never served · A derivation the browser runs holds a fact that serving it would delete · The served contract is generated and the browser derives nothing (root E) · nit `useNestedPipelines.ts`

## Symptoms (none fixed here, none filed)
- `promptpotter/domain/pipeline_schema.py:1048`: `param_keys` lays as SUBSET, so an axis a lower layer closed cannot reopen, yet `webapp/components/node-surface/NodeConfigEditor.tsx:475` says "Reopen it on a fork". Root: the lock's words and the fold's rule disagree. Worth a row.
- `promptpotter/domain/pipeline_schema.py:839`: a declared model filtered out by price or tier is marked `user_added`. Root: "offered" is the filtered menu.
- `webapp/components/measurements/OpenedCell.tsx:148`: a long model name overflows its chip onto the facts beside it (there at base).
- `webapp/components/pipeline/`: node labels overflow their boxes in a narrow chat column (there at base).
- `scripts/offline_run.py:4693`: it sets its own `PROMPTPOTTER_HOME`, so `common.md`'s `PROMPTPOTTER_HOME=/tmp/hb` has no effect.
