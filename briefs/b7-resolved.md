# b7-resolved: a reader takes the dataset in reach, never a name (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `17aa10e78`.

**Why.** This is N9's rest (BACKBONE § 4, "one resolved run"). A resolved value is carried, and a reader takes it;
it does not resolve it again from a name, a file or the environment. Read `briefs/recon7.md` § Q2 first: a read-only
recon at `af7b0a825` of every `resolve_dataset(` call line, each marked DOOR or RE-READ, with the carrier each
re-read should take. Re-count it at your BASE.

**Links.** Each link is one commit.
1. **The five re-reads take their carrier.** They are at `inner/spawn.py:271`, `origin_listing.py:130`,
   `preflight.py:405` and `measurement_log.py:416,418`. The 11 DOORs stay by name.
   - Done when `git grep -n "resolve_dataset(" -- promptpotter | wc -l` reads 11.
   - If a re-read's carrier is not in reach, stop the link and name the read.
2. **One selection, one layers read.**
   - `mint.py`'s two `select_optimizer(` calls (`:172`, `:244`) become one.
   - `dataset_campaign_layers(`' three callers read the definition's layers. This closes the row "A held
     definition's campaign layers are read off disk again". The selection rides the cycle config, which closes "A
     campaign's cycle config does not carry its selection".
   - `PipelineRead.dataset_overlay` has one builder, which closes its row.
3. **One host definition.** `HostDefinition`'s keyword set is spelled once (`embedded_run.py:80` against
   `teleprompter.py:112`). In the same commit:
   - fix the contradiction in `definition_chain`'s docstring;
   - a mistyped dataset-overlay key refuses as `PayloadInvalidError` under its path, at the ingress
     (`wiring.py:258`), not as a `PipelineRead` ValidationError.

**Sizes.** `mint.py` + `stages.py` ≤ 1,430 together. b6-launch moved arm planning into `mint.py`; a new module for it
would be relocation.

**Data.** None expected. If a digest moves, name it old → new with the bound name that moved it. Every leg must read
UNMOVED, derived files included.

**Not yours.**
- `optimizer_manifest.py` and `potter/*`: w-rest owns them.
- `views/readout.py`, `domain/cycle_state.py` and `read_model.py`: N7.
- `store/io.py`: b7-io.

**Done when:** each link's grep reads its target, the three rows are deleted, every leg is UNMOVED, and the full gate is
green.
