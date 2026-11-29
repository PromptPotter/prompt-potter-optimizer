# wr-config: a knob's provenance is a layer stamp, and the L2 steer is a layer of the node's config (cloud · Opus)

**Binding.** `briefs/common.md`, `briefs/bb-shared.md` (all but its BASE) and `briefs/wr-shared.md` bind you.
These are W's riders "the L2 steer as a layer" and "the knob-provenance mint field" (`docs/specs/code-debt-cleanup.md`
§ 07, the rows "A knob's provenance is diffed, not read off the fold" and the steer half of "The node document
is typed two ways and the L2 steer is a side memory"). w-status reported both unreached.

**The collapse (build it first).** The fold (`domain/layer_fold.py::fold_layers`, `Laid`) is the one place a
config value gets its provenance.
1. **Provenance.**
   - Today: `pipeline_responses.py::_knob_rows` calls a bench knob `default` when its value equals
     `defaults.yaml`'s, so a campaign that states the default reads as unstated.
   - The move: the definition chain lays `defaults.yaml` as a layer of its own
     (`datasets/authored.py::_campaign_block` lays every file as `dataset` today). The mint records a bench
     key's stamp as it does a node key's (`pipeline_resolve.py::LaidConfig`); that is the new mint field and
     the wipe. `_knob_rows` reads the stamp.
   - Re-test: `_knob_rows` reads no `campaign_defaults()` (2 now).
2. **The steer.**
   - Today: L2's steer is read through `L2Memory.steered` / `steered_layout` beside the fold.
   - The move: the steer becomes a named layer of `l1_generate`'s config, so `ctx.knobs` reads it as it reads
     every other value.
   - Re-test: `git grep -nE "L2Memory.steered|steered_layout" -- promptpotter` is empty.
   - Only the steer half of that row is yours. The node-config bag typing is not.

**Identity.**
- RUN wipe: the mint's new stamp field. potter's `optimizer_state` too, if the steer leaves its memory; name it.
- potter's key may move by the bound name.
- potter's L1 requests must be unmoved: the steer reaches `l1_generate` with the same values by a different
  door. A moved request is a stop.
- Other built-ins are unmoved.

**Owns:** `domain/layer_fold.py`, `datasets/authored.py` (`_campaign_block`), `pipeline_resolve.py` (`LaidConfig`),
`pipeline_responses.py` (`_knob_rows`), `initialization/mint.py` (the stamp's field), and potter's L2 memory and
steer files (wr-shared's region).

**Done when** both re-tests pass, a campaign that states a default reads as stated, potter's requests are
unmoved, package lines are measured, and the full gate is green.
