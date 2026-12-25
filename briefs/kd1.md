# kd1: potter's critique reads every row and works in notes, made potter's own

You are chain **kd1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over both.

- **Model: Opus. BASE: `2f30c5239f74110230ab2e500c8385ba96b1d7c5`** (`origin/arc/ck18`): `git fetch origin arc/ck18 && git checkout -B arc/kd1 2f30c5239f74110230ab2e500c8385ba96b1d7c5`. It is the base and the `--against` wherever another page names one; `wave-9.md`'s split of files is over.
- **PREPARED, NOT ADOPTED.** `wave-9.md` says no shipped default moves. This chain is the exception: it writes the change of default the owner will be asked about once a test on public datasets has been read. Nothing merges `arc/kd1` before that yes. So build exactly what was tested, no more and no less.

## What was tested

`briefs/kd1.patch` (applies to the base with `git apply`) is the tree the tests run: two knobs switch it on, and four nodes name their model and host by hand. In a paired test on twelve unseen datasets it learned more than today's potter at a lower price. It says:

1. The critique reads **every row of the parent in one line each** (its misses first, then the rows it gets right), in place of `sample_transcripts` and `failing_samples`.
2. Its reply opens with **`notes`**, room to work in, at most 8,000 characters, read by nobody after.
3. It may name up to 8 clusters, and what `l1_generate` reads of them changes by a header and one field's description.
4. Its instruction and its answer format are new texts.
5. All four of potter's calls go to `deepseek/deepseek-v4.1-flash-1214` without thinking, at the hosts `primalabs/mxfp4`, then `relace/prime`.

## What you build: the same behaviour, in the shape the code already has

- **Which rows a node reads is its layout's to say, never a knob's.** One new panel holds "every row in one line"; `L1_CRITIQUE_LAYOUT`'s floor places it where the two old panels stood, and those two stay placeable. `rows_in_line` and `_rows_in_line` do not come into being. `research/datasets/promptpotter-self/family.yaml` lays the old two for its outer critique through the layout it already may edit: an outer row is a whole inner run, one line does not show it. Its rendered outer critique keeps today's rows.
- **The ids a cluster may name are the misses its own prompt shows.** Today `clustered_sample_ids` computes them a second time beside the panels. If the placed panels can say it (each `Item` already carries its `row`), that second computation goes, for the critique and for `l1_generate`'s `targets_rows` alike; if it cannot be done without a wider change, say why and keep the smallest form.
- **`notes` is a field of the reply model** with its `maxLength` in the model's own schema, first in order, always there. `distil_critique` builds no schema by hand; the readout drops the field in one place.
- **One place states the optimizer's model:** `assets/datasets/defaults.yaml`'s `optimization.call_target`, which moves all four optimizers together, as its comment says it must. The hosts go into `assets/model_catalogue.yaml` as that model's `default_route`, spelled as the price list's own tags (`primalabs/mxfp4`, `relace/prime`). The effort: today each potter node says `low` for itself. Say `none` once, where the model is said, if `CallTarget` can carry it without a second meaning; census first what CAPO, GEPA and LEVI then send, since their manifests name no effort (they must not begin to think, and must not send a setting a paper fixes otherwise). Else four lines in potter's manifest, and say what the other three send.
- **Everything that lists the model follows:** `assets/free_tier.yaml` (`optimizer_models`, at `none`), potter's `available_models`, the family's two lists, the comments that give the reason for the old choice (the reason now: a run gains more on unseen rows for less money, tested on twelve datasets against `minimax/minimax-m3.1-flash`), `docs/`, the `CLAUDE.md` files, the manual where it names a model or what a run costs. MiniMax stays in the menus. One sentence belongs beside the menu: this critique was tested with a model that answers without thinking; with MiniMax at `low`, 3 of 14 critiques looped in thought and half of the readable ones named no cluster.
- **What the new texts leave without a reader goes:** look at `behavior_checks.py::_check_targets_a_cluster` (the text no longer asks a variant to stay inside one cluster), `CRITIQUE_MAX_CHARS`'s comment, `failing_samples`' part that only the critique used, constants and docs that describe the old critique (`docs/concepts/dispatch-hub.md`, potter's `CLAUDE.md`).
- The texts are taken from the patch **word for word**. Do not improve them.

## Proof

- **Byte for byte:** in one offline world with one seed, lay the patch on the base in one worktree and your tip in another, run the same campaign, and compare what is sent for `l1_generate`, `l1_critique`, `l2_context` and `l3_plan` over all rounds: messages, reply schema, model, host order, effort, temperature, `max_tokens`. No difference, except one you name with its reason. The script and its output go into the report.
- CAPO, GEPA and LEVI: what each sends before and after, as one table of model, host, effort, temperature, `max_tokens`.
- L4: the family's outer critique and generate prompts before and after, as a diff.
- The full gate at the tip. `offline-run` and `equals-main` move here on purpose (keys, corpus, the recorded answers potter's requests are found by): restate what must be restated and name each move.
- Net package lines at or below +40; the patch itself adds 47.
- One commit, `feat(potter): the critique reads every row and works in notes before it names a cluster`, its body in at most five lines. CHANGELOG: one or two lines a user of v0.9.2 understands. Report under 60 lines.
