# r24h report

Base `aa01e669475b1fccadd2648f6c6bbc72309b25f2` (origin/release/next at claim); `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100.
Arc `arc/r24h`: `d64495bc8` (link 1), `74930db8d` (link 2). r24g NOT LANDED counts at base: `descend` in command_payloads.py = 3, `pathOfAddress` in ids.ts = 1.

**Checklist:** waits (r24f-2 landed: 1; r10e landed: no `_lever`) TAKEN · not-landed (3 / 1) TAKEN · census 1–7 TAKEN, all holders as the brief counted, no cut · link 1 parts 1–5 TAKEN · probe 1, 2, 4, 5 TAKEN · probe 3 fork door TAKEN · probe 3 draft door TAKEN steps 1–7; step 8 NOT RUN: growing the declaration needs a backend edit the throwaway could not make · link 2 parts 1–5 and probes TAKEN · digests TAKEN · `--against <BASE>` and full gate TAKEN.

## Link 1 `d64495bc8` refactor(schema): a narrowing states only what differs from its layer
- promptpotter +47/−28 (steps.py +34 is the step, the substance; pipeline_schema.py +3/−17, draft_patch.py +3/−4, generated key/contract 7/7); webapp +1/−3 (generated); tests +180 lines = the step home, 2 files, 97 903 bytes. test_lines 17842 → 17842, test_facts 239 → 239. No fact added.
- Keys: L `fe2f576b680ec132` → `e47710e25b2dbe86`; rows: cycle ledger `bffb734b8a904772`→`7e0fb9d0529c38ca`, draft ledger `49bd989f5b46b7a4`→`dc3fb238a6a8344c`, workspace ledger `80a7bcbeff2d489d`→`2fd97b2171b82ce8`, record `60970d2ece7b69ec`→`8dfe836b8c4cf49c`, resolve-origin `ad286c4d60e89beb`→`d9966febe7aa72ba`. P `127a734f975a85e4` → `2d8ff080208cad06`.
- Step on the home (`land-data`): `1 cycle_minted line(s) carried, 16 param row(s) no longer filed with permitted_stated`; `test_step_homes.py` 1 passed. The command_ack half bites on no home.
- Probe 1: nothing outside steps.py; steps.py lines 3435, 3441, 3442 only. Probe 2: `p_served` 8 → 7; the seven: BenchPass/NoiseFloorPass/VerifyPass.measured_datasets, SpendBucket.incurred_unpriced_parts/_tokens, SpendRollup.total_incurred_usd/total_tokens_used. `p_unread_fields` 1 → 1.

## Link 2 `74930db8d` refactor(words): the word heading a spend figure or a facet is served
- promptpotter +26/−8 (two served tables, the substance; `package_lines` ceiling 109484 → 109502 with that reason in the body); webapp +45/−21 (generated +25/−2); tests 0. No key moved (P stays `2d8ff080208cad06`). Re-tests: `RATE_PRICED_LABEL`, the Billed/Incurred regex and `const FACET_LABEL` print nothing (before: 13, 3 and 1 lines). `npm run build` green. CLI strings unchanged byte for byte.

## Proof
- `--digests`: line-equal base vs tip (potter `914f9529255acdbb`, gepa `045470ed6fd28203`, capo `7ea7909a2388c935`, capo-pobb `ce74c16be9bee767`, levi `b24bd7c82c9c56bd`, estimator `e0fa60466fbdbb3b`).
- `gate.py --against aa01e6694`: offline-run ok, equals-main ok, all 97 legs `UNMOVED; derived UNMOVED`: no optimizer's decisions, requests or digests moved.
- Full `gate.py`: 31 checks, 1 red: `doc-claims` on the ledger's `NodeConfigParam.permitted_stated` cite (house rule 3, expected; the lander's ledger hunk clears it).
- Wipes: none. Decided in-run: the wip branch was fast-forwarded with tree-equal commits (no force-push) after the link commits were rebuilt clean on the base.

# Appendices

## Probe 4 (potter forked-drifted, untrimmed; BASE unwalked, tip walked by land-data)
```
BASE
(a) {"llm_only": {"param_allowed_values": {"model": ["openai/gpt-oss-20b:nitro", "openai/gpt-oss-20b"]}, "param_keys": ["model", "output_schema_descriptions.answer", "output_schema_descriptions.reasoning", "provider", "reasoning_effort", "response_format", "temperature"], "prompt_fields_held": ["answer_format"]}}
(b) {"llm_only": {"param_allowed_values": {"model": ["openai/gpt-oss-20b:nitro", "openai/gpt-oss-20b"], "provider": ["openai", "groq", "openrouter"], "reasoning_effort": ["none", "default", "low", "medium", "high"], "response_format": ["text", "json"]}, "param_keys": null, "prompt_fields_held": []}}
(c) False
TIP
(a) {"llm_only": {"param_allowed_values": {}, "param_keys": ["model", "output_schema_descriptions.answer", "output_schema_descriptions.reasoning", "provider", "reasoning_effort", "response_format", "temperature"], "prompt_fields_held": ["answer_format"]}}
(b) {"llm_only": {"param_allowed_values": {"provider": ["openai", "groq", "openrouter"], "reasoning_effort": ["none", "default", "low", "medium", "high"], "response_format": ["text", "json"]}, "param_keys": null, "prompt_fields_held": []}}
(c) True
```
Only `llm_only`'s `model` list differs; (c) False → True: Move 2.

## Probe 3, fork door (throwaway: `narrowing_of` on the parent's served rows via `LaidSpan._narrowed`, folded key by key over the line, then `running_only(declared).narrow`; node `llm_only` of the forked-drifted origin, justlogic: no model list, catalogue in nitro-first order; the walked-candidate cell is approximated by a `model` steer to nitro)
```
BASE
catalogue ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'] declared model list None
untouched, menu in catalogue order menu=['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'] written={} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high']} narrowed=[]
untouched, sorted menu             menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} narrowed=['model']
untouched, filtered menu           menu=['openai/gpt-oss-20b'] written={'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} narrowed=['model']
effort ticks [low]                 menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'], 'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} narrowed=['model', 'reasoning_effort']
model ticks [plain]                menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b']} narrowed=['model']
model ticks [plain], catalogue menu menu=['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'] written={'model': ['openai/gpt-oss-20b']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b']} narrowed=['model']
runs nitro, ticks as served        menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} narrowed=['model']
line [low], restates, steers medium 400: payload.start steers llm_only.reasoning_effort='medium' outside its own node_narrowing ['low']
line [low], restates, no steer     menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'], 'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} narrowed=['model', 'reasoning_effort']
line [low], widens to [low, high]  menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'], 'reasoning_effort': ['low', 'high']} allowed={'reasoning_effort': ['low', 'high'], 'model': ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b']} narrowed=['model', 'reasoning_effort']
TIP
catalogue ['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'] declared model list None
untouched, menu in catalogue order menu=['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'] written={} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high']} narrowed=[]
untouched, sorted menu             menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high']} narrowed=[]
untouched, filtered menu           menu=['openai/gpt-oss-20b'] written={} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high']} narrowed=[]
effort ticks [low]                 menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low']} narrowed=['reasoning_effort']
model ticks [plain]                menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b']} narrowed=['model']
model ticks [plain], catalogue menu menu=['openai/gpt-oss-20b:nitro', 'openai/gpt-oss-20b'] written={'model': ['openai/gpt-oss-20b']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b']} narrowed=['model']
runs nitro, ticks as served        menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'model': ['openai/gpt-oss-20b:nitro']} allowed={'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'model': ['openai/gpt-oss-20b:nitro']} narrowed=['model']
line [low], restates, steers medium menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'reasoning_effort': ['medium', 'low']} allowed={'reasoning_effort': ['medium', 'low']} narrowed=['reasoning_effort']
line [low], restates, no steer     menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={} allowed={'reasoning_effort': ['low']} narrowed=['reasoning_effort']
line [low], widens to [low, high]  menu=['openai/gpt-oss-20b', 'openai/gpt-oss-20b:nitro'] written={'reasoning_effort': ['low', 'high']} allowed={'reasoning_effort': ['low', 'high']} narrowed=['reasoning_effort']
```
Differences: sorted/filtered menus and every cell restating the catalogue lose the written `model` (Move 2); the nitro cell reads BASE `[nitro, plain]`, tip `[nitro]` (Move 2); the restating enum steer reads BASE 400, tip a clean fork `[medium, low]` (Move 1); `line [low], restates` writes nothing at tip, same resolved set (Move 4). No other cell differs.

## Probe 3, draft door (throwaway edge test through the `edit-draft` command → `patched_draft`, on an uploaded CSV's draft: `llm_only` has no model list; its served effort row is narrowed to `[low]` below the draft, the declaration permits five)
```
BASE
declared rows lack: []
effort permitted ['low'] | model permitted ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'] options []
1 untouched                  block={'model': ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'], 'reasoning_effort': ['low'], 'response_format': ['text']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
declared effort ['none', 'default', 'low', 'medium', 'high'] declared model ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4']
2 effort to declared         block={'model': ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'], 'reasoning_effort': ['none', 'default', 'low', 'medium', 'high'], 'response_format': ['text']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
3 effort [low] again         block={'model': ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'], 'reasoning_effort': ['low'], 'response_format': ['text']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
4 untouched                  block={'model': ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'], 'reasoning_effort': ['low'], 'response_format': ['text']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
5 model [last]               block={'model': ['upstage/solar-pro4'], 'reasoning_effort': ['low'], 'response_format': ['text']} allowed={'reasoning_effort': ['low'], 'model': ['upstage/solar-pro4']} narrowed=['model', 'reasoning_effort']
6 model back to catalogue    block={'model': ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'], 'reasoning_effort': ['low'], 'response_format': ['text']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
7 untouched                  block={'model': ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'], 'reasoning_effort': ['low'], 'response_format': ['text']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
TIP
declared rows lack: []
effort permitted ['low'] | model permitted ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4'] options []
1 untouched                  block={'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
declared effort ['none', 'default', 'low', 'medium', 'high'] declared model ['openai/gpt-oss-20b', 'qwen/qwen3.7-flash:nitro', 'inclusionai/ling-3.0-flash', 'upstage/solar-pro4']
2 effort to declared         block={} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
3 effort [low] again         block={'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
4 untouched                  block={'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
5 model [last]               block={'model': ['upstage/solar-pro4'], 'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': ['upstage/solar-pro4']} narrowed=['model', 'reasoning_effort']
6 model back to catalogue    block={'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
7 untouched                  block={'reasoning_effort': ['low']} allowed={'reasoning_effort': ['low'], 'model': []} narrowed=['reasoning_effort']
```
The resolved `allowed`/`narrowed` columns are equal at every step. The block differs: BASE writes the catalogue on every untouched step (Move 2) and `response_format: [text]` (ticks equal to the declared row: a dropped redundant entry); step 2 (a restore to the declaration) clears at tip, BASE writes it (Move 3). Declared rows lack no param the draft's rows hold. Step 8 not run.

## CHANGELOG (for the lander, verbatim)
- `### Changed` A node's search-space edit records only the value lists that differ from what the dataset declares. Setting a list back to the declared one clears it.
- `### Changed` A fork that repeats a node's value lists exactly as its line has them changes none. If it also steers a model outside them, it is the babysit act instead of an error. If it steers another listed setting outside them, it runs with that value added.
- `### Changed` Editing a node that declares no model list (every uploaded dataset's, for example) no longer saves the whole model catalogue as its list. Steering that node to another model later is the babysit act: the fork is marked babysat and its answers are graded at most B. An account without the babysit permission is refused. That was already so on a node you never edited. Forks saved before this update are read the same way. A draft saved before keeps its list until you next edit that node; a campaign keeps it.
- `### Changed` The spend tables head their columns with the words the terminal prints ("billed", "priced at our rate", "incurred").
- `### Removed` The pipeline read's param rows no longer carry `permitted_stated`; no screen read it.

## Operator line (verbatim)
> "Editing a node that declares no model list, as every uploaded dataset's does, no longer saves the whole model catalogue as its list. It only ever did so because two lists were ordered differently, never because anyone chose it. Steering such a node's model now counts as babysat, as it already did on a node you never edited: the fork is marked and its answers are graded at most B, and an account without the babysit permission is refused. Forks saved before read the same way. A fork that only repeats a node's value lists counts as changing nothing. Setting a draft's list back to the declared one clears it."

## Rows closed
- **`permitted_stated` is served and no surface reads it**
- **A figure is headed by a browser word beside a served label**
- **Candidates keep words for served sets**

## Ledger lines for the lander (verbatim from the brief)
- R24: delete the three rows above.
- R24's header: `p_served` 8 → 7; drop `NodeConfigParam.permitted_stated` r24h from its survivors; re-point `SpendRollup.total_incurred_usd` to r16f; mark `BenchPass`/`NoiseFloorPass`/`VerifyPass.measured_datasets` "no owner; a decision reads it".
- r24g's brief lists `narration.py`'s arm id, `LeafKind`, the draft wire and the pair's config diff under "r24h (served shapes)": none is this chain's; re-point them.

## Rows to file (under R24, chain r24i)
- **`pipeline_schema.py::_axis` `user_added`.** `AxisValue.user_added` is false for an enum value only the operator stated, because the enum `options` folds the laid set into the declaration's menu (`node_config_schema`, `options = [*menu, *permitted]`). `_axis` reads only the served row; unfolding `options` would drop the added value from values mode (`webapp/lib/derivations/node-config.ts:94`). Root: the row serves the declaration's menu apart from the laid set.
- **The steer fork sends the whole menu as untouched ticks.** Values mode ticks the menu (`node-config.ts::configRows`); under the new test that is a stated difference wherever the menu differs from what the row permits, so a fork changing one row narrows the node's model to a price-filtered menu and widens a line-narrowed enum to its declared menu. `launching.py::_narrows`' `own` cuts only an all-untouched node. Root: an editor's untouched axis states nothing; values mode ticks `permitted`, the press's `own` reads `allowed=row.permitted`; `LaidSpan.narrowing`'s self-check re-read. Never edit `_narrows`' `own=row.options` until then.
- **The model row serves the catalogue as `permitted` while the verdict permits nothing.** On a node with no model list the row's `permitted` is the catalogue (`model_options` fallback), offered as clean picks to a steer-bound reader (`NodeConfigEditor.tsx`); `permitted_models_from_narrowing` permits none there, so the preview babysits or refuses the pick. Root: one served reading of what a steer may pick; the search's draw stays `model_options`. Open operator decision: a steer may pick nothing until a list is stated (lead's recommendation), or the whole catalogue.
- **Hand words with no served table:** `OpenedCell.tsx`'s `Input tokens`, `Output tokens`, `Provider cache`; `SpendBuckets.tsx`'s `By bucket`, `Line total`.
- **`answers.py::install_spend`'s hand "billed +"** (`:202`, `:221`; now beside `METERED_FIGURE_WORDS['rate_priced']`).

## Symptoms
- `promptpotter/domain/pipeline_schema.py::node_config_schema` (draft door probe): an uploaded draft's served `model` row has `options == []` while `permitted` holds four models: the admitted menu is empty for the offline world's account (no price / free tier), so values mode would offer no model. Suspected root: `_admitted_menu` on an unpriced or free-tier read; not this chain's.
- Draft door: a restore of `reasoning_effort` to the declaration clears the draft's block, yet the node stays `[low]` because a layer below the draft (the upload's defaults) narrows it: the editor cannot widen past a lower layer's narrowing from the draft. Same on BASE (it wrote the five values and still resolved `[low]`). Suspected root: the draft's `optimizer_narrowing` folds under a lower layer's set instead of over it; owner to be named.
