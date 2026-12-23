# lv2: a lever's menu is one read, served and enforced at one door

Base `9ad6245bf` (`origin/wip/ln10`), tip `arc/lv2` = `f4093c3e9`. `origin/main` last moved Fri Dec 18 12:00:05 2026 +0100.
All five links are built. **Lander: equals-main is red on seven named legs, and roots owe `land-data --reset`.**

| link | commit | `promptpotter/` | `tests/` |
|---|---|---|---|
| 1 menu read once, served, enforced | `0606de43f` | +76 −24 | 0 |
| 2 `crown` is a lever, three whole texts | `4b13b0dbd` | +14 −5 | 0 |
| 3 `overrun_split` asked of the armed plan | `f66064ae2` | +29 −12 | +3 −1 |
| 4 omittable knob refused; `checkin` narrowing out | `ebdc5d0e3` | +17 −1 | 0 |
| 5 one eligibility rule; dead vocabulary member out | `f4093c3e9` | +12 −17 | 0 |

`test_lines` 16641 → 16643 (link 3's setup rewire), `test_facts` 225 → 225. No fact added, no holdout file touched.
Net growth is the refusals of links 1, 3 and 4.

**Refusals**, from a throwaway offline outer (potter manifest shadowed so `sp_budget_round` is a lever). The press is
accepted at both doors (`submit-arms`; `POST /commands/submit-arms`, 202); the arm is then refused before a cell, and
both `dashboard --json` and `GET /cycles/{address}/rounds/{n}` serve the sentence. An on-menu crown beside them was measured.

- `paired_election: crown 'wins(fitness, over=adopted) > 3' is off the menu its row declares, ['lift(fitness, over=adopted) > 0 and wins(fitness, over=adopted) > losses(fitness, over=adopted)', 'sign_test(fitness, over=rivals)', 'e_process(fitness, over=rivals)']`
- `the arm on 'justlogic/d234-held' draws 8 + 2 x 60 = 128 rows past its 36-row search split: a round would read rows its line was selected on`

**Gate.** `--changed` green on links 1–4, each at its commit. Tip `--py --web --against 9ad6245bf`: 32 checks, one red,
equals-main. It moves requests on `nested/potter/l4` and `potter/l4-{authored,forked-in-walk,forked-resumed,pin,renamed-rows,seat-refused}`:
the outer's prompts now offer `paired_election.crown` (author: link 2). Every other leg is unmoved.

**Keys moved**
- Landing key, and potter's behaviour key `b31f54f4…` → `0ff9723b…`: link 5, by the deleted member. **Wipe:** `land-data --reset`.
- All five behaviour keys: the base's own `behaviour_keys.json` was stale; its offline run writes the values link 1 commits.
- All five treatment digests follow those keys: before link 5, putting the base's key file back gave the base's digests. Estimator unmoved.

**Re-tests.** Off-menu value: laid → refused. `crown` in a shipped `param_keys`: no → yes. `overrun_split(` at the arm's
door: no → yes. Potter stating `n_variants_steer_cap`: loads → refused. `checkin:` in `family.yaml`: 1 → 0.
`CITATION_NOT_IN_PANEL`: no producer → gone. The mask's stripped-node re-test was read in code, not run.

**Decided in-run**
- The `checkin` line also left `pin/` and `smoke/`, which repeated it.
- An operator's own manifest may state an omittable knob; only a shipped one is refused.
- `wip/lv2` ends at `b7f4118d6`, link 5 without its key; land `arc/lv2`.
- One probe ran the app's real startup, which tried groq, openrouter and openai. The proxy refused all three; nothing was billed.

Shared defs touched: `ManifestSelection.lever_schemas`, `resolved_overrides`, `overrun_split` (doc), `InnerSpawnContext`,
`ResolvedInnerPanel`, `is_electable` (doc), `ValidationReason`, `parse_manifest`.

## Rows closed
- **A row's menu does not narrow a knob: it is neither served nor enforced**
- **Nothing refuses a shipped manifest that states an `Omittable` knob**
- **`research/datasets/promptpotter-self/family.yaml`'s `checkin` narrowing names no node**
- **The mask drops an arm carrying any failure, fatal or not**
- **A vocabulary member with no producer** (§ R34 goes whole)
- Cut to the open half: **Structure with no lever** (NPO's point), **No spend knob is a lever** (not until L4 is read per dollar)

## Rows to file
- § R33 · **Nothing refuses an `optimizer_narrowing` on a node its graph does not declare**
  (`domain/campaign_config.py::CampaignConfig.optimizer_narrowing`): the `checkin` narrowing loaded inert for this reason.
  Root: a narrowing names a declared node, or its config is refused. **Re-test:** narrow a node `nope`; it loads.

## Symptoms
- `domain/pipeline_schema.py::PipelineSchema.node_config_schema`: a closed string lever (`crown`, `stops_on`) is served
  without its options, so the webapp shows free text; the door still refuses. Suspected root: R33, the menu's third reader.
- `inner/spawn.py::_overlay_refusals`: each key is judged alone first, so two edits valid only together are refused.
  No shipped lever can reach it. Suspected root: R33.
