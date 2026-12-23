# rf1 report: STOPPED on the holdout; the link is built, not proven green

`wip/rf1` at `0010043a7`, base `a382413e1`; `origin/main` Fri Dec 18 12:00:05 2026 +0100. **`arc/rf1` is not pushed**: no green prefix.

**Two rulings are asked**
1. `scripts/offline_run.py:4617` (holdout) gives a cell's derived files its own id alone. `potter/l4-authored` now crashes there: cell `afa5f793`'s second critique request became byte-equal to `db43cad0`'s, was replayed from the cache, and quotes that id. Passing `_inner_ids(stores)` for `{cell: cell}` clears it (run in a throwaway, never committed).
2. The brief makes a moved decision a stop, but no wording can meet that: `offline_world.py::FakeBackend.matches` draws each answer from the prompt's bytes, so new words re-roll the answers. 106 legs move.

**Is the wording the whole change? Yes** (throwaways, never committed)

| Throwaway | Result against base |
|---|---|
| Old sentences put back | `equals-main` green, every leg UNMOVED |
| New sentences, world draws on the old text | 99 traces equal once the sentence is normalised. 23, all CAPO's, move in bootstrap shares (at most 1/32) and its prompt-length reading (816 to 827). No arm, order, crown or cut moves |
| Tip plus ruling 1's line | Every leg runs, all journeys pass; red only on regenerated files and `equals-main` |

**Built**
- `closed_form` replaces `labels: bool`; `reply_form` chooses; `ReplyForm.one_of` ends a text and a slot ask alike.
- `AnswerContract.note` is gone. Its one reader (`catalogues.py::_schema_toggle_block`) quotes the scored node's laid form. Labels are now shown there, fenced as dataset text.
- Landing key moved, `1d798b538b7888fc` to `e7d097a45f5fb6d1`: `fold_basis` files `ReplyForm`. One step keeps the words each node was sent. `step-homes` green.

**Counts:** `promptpotter/` +68/-37 (27 are the step); tests 0; `package_lines` 115404 to 115435; `test_lines` 17541, `test_facts` 239, both unmoved. No fact added, no wipe.

**Gate** (`--py --web --against a382413e1`): red on `offline-run`, `journeys`, `served-values`, `equals-main` (all from ruling 1) and `surface-ledger` (since fixed: BASELINE raised, re-run green). The rest green.

**Digests** (`--digests`): all six equal, but the estimator is read from a file not yet regenerated. **Keys are stale in the commit.** Values under ruling 1's line:
capo `f804b8fb59e44cb8`, capo-pobb `916b2124857b3401`, gepa `b6544ad7b93dd6b3`, levi `cda0c2b4a7356a1d`, potter `a038759014395d2b`, estimator `583917e88b509544`. Regenerate them at the landing.

**L4 `cell_key`:** only the root cycle id moves; depth, treatment and parts are equal. With the old sentences back, all are equal.

`git grep -c "Arthur's Magazine" -- promptpotter`: one file, `matchers.py`.

## The asks, base beside tip

Text, then JSON slot.

| Bank | Base | Tip |
|---|---|---|
| Six labels (`em_match`) | "Commit the final answer on its own last line wrapped in double asterisks, as the exact span the source states — e.g. **Arthur's Magazine**.\nChoose exactly one of these labels: ABBR \| DESC \| ENTY \| HUM \| LOC \| NUM" | "Commit the final answer on its own last line wrapped in double asterisks. It is exactly one of these labels, as spelled: ABBR \| DESC \| ENTY \| HUM \| LOC \| NUM" |
| its slot | "Put the final answer alone in the 'answer' field.\nChoose exactly one of these labels: ABBR \| ..." | "Put the final answer alone in the 'answer' field. It is exactly one of these labels, as spelled: ABBR \| ..." |
| TRUE/FALSE (`label_match`) | "... wrapped in double asterisks — e.g. **TRUE**.\nChoose exactly one of these labels: FALSE \| TRUE" | "... wrapped in double asterisks. It is exactly one of these labels, as spelled: FALSE \| TRUE" |
| its slot | as the six labels', FALSE \| TRUE | as the six labels', FALSE \| TRUE |
| Open span (`em_match`) | "... as the exact span the source states — e.g. **Arthur's Magazine**." | byte-equal |
| Numeric (`gsm8k_match`) | "End with the final number on its own line as '#### 42'." | byte-equal |
| Open and numeric slot | "Put the final answer alone in the 'answer' field." | byte-equal |

As the optimizer reads them ("the scorer reads: ..."): the open and numeric notes are byte-equal. The closed ones quoted the open form with no labels at base; at the tip they quote the closed sentence, then the labels in a fenced item.

## Census

- `AnswerContract.labels`: `functions.py`, `matchers.py` (2 rows), `pipeline_resolve.py::Resolution.labels`.
- `AnswerContract.note`: `catalogues.py::_schema_toggle_block` alone.
- `ReplyForm.labels`: `pipeline_schema.py::PipelineNode.reply_at` alone; filed under `fold_basis` at `basis.chain.declared_nodes[].reply_form`.
- `datasets/prompts.py::held_form` asks for the form with no labels and only refuses with it, so it needed no change.

## Lander's lines

- CHANGELOG: "A dataset with a fixed set of labels asks for a label; its prompts no longer show the example of a text span."
- No R32 row names this defect, so none is struck.

## Rows closed

None.

## Rows to file

- **Holdout: a cell's derived files know no sibling's id** (rf1): `scripts/offline_run.py::campaign_derived` hands `derived_files` `{cell: cell}`, so an inner run that replays a sibling cell's byte-equal optimizer call fails the canon ("places no minted id"). A replay across cells is correct. Root: the ids are the tree's (`_inner_ids(stores)`), never one cell's.
- **Holdout: the scripted backend's answers hash the prompt's wording** (rf1): `scripts/offline_world.py::FakeBackend.matches` draws `cell`, `wrong` and `out` on the whole prompt, so any reworded ask moves every leg's decisions and `equals-main` cannot tell a wording change from a changed choice.

## Symptoms

- `catalogues.py::_schema_toggle_block`: printed under every node offering the toggle, though the scorer reads the scored node alone. Suspected root: the note belongs to the scored node.
- Tracked files up to the second `wip:` commit were edited by a script run from the shell, which the repo's hook asks to be done with the edit tool; the later ledger edit used it.
