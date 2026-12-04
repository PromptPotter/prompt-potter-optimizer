# x25-potter report

Base `93006d946` (release/next); origin/main last commit Thu Dec 3 16:18:56 2026 +0100. Arc tip `d15562b96` on `arc/x25-potter`.
(`wip/x25-potter` stops at link 9 before link 8 was refolded; `arc/` is the deliverable.)

## Links (promptpotter +/-)
1. `e5f6f2bc2` trusted() everywhere: +34/-55
2. `738c8b5d0` @signal rows on one line: +8/-28
3. `0ea4bb2a3` `_r_plan`, `_r_l3_to_l2_note`: +12/-18
4. `76bf8d6f2` `ValidationFailure.allowed` defaults to []: +10/-19 (types, specs, served_contract, landing_key regenerated)
5. `ee783fcc5` one counter shape: +58/-81
6. `683c6ca0d` knob descriptions: +30/-62
7. `0812395d8` one render per view, row facts once per view: +48/-27 (the cache is the fix's own substance)
8. `eceb66425` one window rule (`rotated_by_round`): +20/-14 (+13/-7 code; the rest is regenerated assets)
9. `d15562b96` `render`/`render_items` go: +3/-11

LEAN: promptpotter +220/-312 (code alone +211/-303).

## Red at base
- **Link 6:** I fixed the contract by stating the offer rule plainly, not with a test. A test that reads description text breaks when a string moves, which the tests charter forbids.
- **Link 7:** `test_one_prompt_renders_each_panel_once`. Red at base: one L1 prompt rendered 18 panels twice. Green at the tip.

## Link 8 ruling: a slip
The transcript rotation `round_num * cap` came in with 2b3edf7ef (08-20) and has no stated reason. `demo_pool` (c9b295661) and `block_window` subtract 1 explicitly. Now: round 1 reads the head.
- **What moved:** potter, every leg (20 of 20). On each, only the rows SAMPLE TRANSCRIPTS shows and which FAILING SAMPLES rows carry a last step.
- **Unchanged:** all other optimizers' legs.

## Keys and digests
- **Behaviour keys:**
  - capo `8c048f3b->861088b7`, capo-pobb `b7720896->48606ba7`, gepa `bd1d1dd9->7351c8eb`, levi `c3ce7076->af5b0397`: link 4 touched shared `domain/failures.py` and `bench/children.py`.
  - potter `fdea4d6f->b5b92b1f`.
- **Digests:** every one moves.
  - The treatment digests fold in the behaviour key.
  - The estimator (`20c9fc7c->fbf5c799`) follows potter's moved corpus.

## Gate
Full gate green at the tip. The first full run was red on two checks:
- `offline-run`: `served-values.generated.ts` was stale. That is link 8's transcript order, now folded into link 8.
- `playwright`: it refused a stale `webapp/out`. Green after `npm run build`.

Equals-main: links 1–7 and 9 are UNMOVED on every leg.

## Wipes
None. The landing key re-keys, but no row becomes unloadable.

## Appendix: Rows to file
- **Panel words wipe on rename**: the four words for a panel are persisted in `l1_layout_*` ids, so renaming them wipes run data; not in this chain.
- **Factory arms sit off the world's pipeline**: `tests/factories.py::round_result`'s default arms carry `solve` prompts, so `DispatchHub.fill` cannot compose over them; `test_a_layer_forking_on_an_arm_its_round_left_unelected_re_elects_it` reads `PotterView.rendered`, not fill.

## Appendix: Symptoms
- `scripts/gate.py --changed`: never regenerated `served-values.generated.ts`, so a prompt move passed per-link and went red only in the full gate. Suspected root: the changed-set map omits the served-values build.
- `promptpotter/application/optimizers/potter/members.py:469`: `L3Plan.record(_ladder, fire)`. The `record(ladder, fire)` protocol carries an argument only L2 needs.
- `tests/test_identity.py::test_one_prompt_renders_each_panel_once`: guards CPU, not the charter's "unrecoverable"; the brief asked for it.
