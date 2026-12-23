# rf2 report: link built and pushed; one red, `equals-main`, from the base's stale keys

`arc/rf2` at `77f2591c5` (one commit), base `cc3418ad0` (on `wip/ln6`, not in `release/next`; your brief names it). `origin/main` Fri Dec 18 12:00:05 2026 +0100. `wip/rf2` holds the same tree in two commits.

**Built.** `closed_label_set` returns the whole set at any size; `MAX_ENUMERATED_LABELS` is gone. One guard: distinct answers at most **a third** of the rows (was half). `reply_form` needed no edit.

**Lines:** `promptpotter/` code +2/-5; tests 0. `test_lines` 17524 and `test_facts` 239, unmoved; `package_lines` 116050 to 116047. No fact, step, wipe or revision; landing key unmoved.

**Gate** (`--py --web --against cc3418ad0`, on the pushed commit): 32 of 33 green. `equals-main` is red on one line: `potter/l4-renamed-rows`, a derived `config_key` in `round_0001.json`. Every leg's trace is UNMOVED: no request, no decision.

**Why it is red.** `behaviour_keys.json`, `estimator_corpus.json` and `served-values.generated.ts` were stale at the base. Regenerating them **at the untouched base writes byte-identical files**. An L4 cell key reads those fingerprints, so committing them moves it.

| Files in the tree | `equals-main` | `offline-run`, `served-values` |
|---|---|---|
| the base's | green | red (stale) |
| regenerated (pushed) | red, that one key | green |

**Digests** (committed at base, then tip; the base regenerates to the tip's): estimator `ddfe7e26a7c9e17f` to `e51e39f5409ce5e6`; treatment capo `61a489413e98e7b5` to `169b507900abe573`, capo-pobb `6ab9dc1a03576d0a` to `322b22aa17246ff7`, gepa `2a9c8b15301d0719` to `50697ba7c2dacae3`, levi `50b2ca489c53298e` to `1762d802fbaa2482`, potter `22dc700e4bb806c3` to `fbd22e384f9f18b8`.

**The 40 put back** (throwaway, base's files): `equals-main` green, asks equal base's. No offline leg has a bank above 40 labels, so the new asks are proven by direct calls, not by a leg.

**For the lead**
1. **The guard has a size limit.** Sums from the multistep generator read as closed at 3,000 rows (table below). No such bank is in the tree, and only `em_match`/`label_match` ask.
2. **A small bank can flip to open:** 40 labels or fewer, with a share between 1/3 and 1/2 (4 labels in 10 rows). None found in the tree.
3. **Hub banks were not read** (Hugging Face is blocked here).
4. **The list at 150 labels is about 3,000 characters.** I kept it whole: without it the prompt names no label.
5. **`wip/ln6` moved on** and was replaying its merges, rf1's not yet back when read. rf2 needs rf1's `reply_form`.

# Appendices

## The asks

Text, then JSON slot. Lists shortened here only. "Open" is "... as the exact span the source states — e.g. **Arthur's Magazine**." and, on a slot, "Put the final answer alone in the 'answer' field."

| Bank | Base | Tip |
|---|---|---|
| 6 labels / 1,083 rows | "Commit the final answer on its own last line wrapped in double asterisks. It is exactly one of these labels, as spelled: ABBR \| ... \| NUM"; slot: "Put the final answer alone in the 'answer' field. It is exactly one of these labels, as spelled: ..." | byte-equal |
| 40 / 1,200 (made) | the closed sentence, 40 labels | byte-equal |
| 50 / 1,695 (TREC fine's codes, made bank) | open, both | closed: "... as spelled: ABBR:abb \| ABBR:exp \| ... \| NUM:weight", both |
| 150 / 4,500 (made) | open, both | closed, 150 labels, both |
| open spans, 700 / 750 (made) | open, both | byte-equal |

As potter's optimizer reads them (`catalogues.py::_schema_toggle_block`, called at the tip with 50 and 150 made labels): the closed sentence, then the labels in a fenced item; an open bank reads the open sentence. It quotes the same `ReplyForm`, so at base it read the open sentence for both.

## Census

- `closed_label_set`: one caller, `pipeline_resolve.py::Resolution.labels`. `MAX_ENUMERATED_LABELS`: that def alone. No doc states the 40.
- `Resolution.labels` has two readers: `Resolution.declared` (the form), and `origin_resolve.py::build_origin_consultation`, whose check-in prompt now lists a larger set as `answer_space`. At 50, 77 and 150 labels both read `None` at base and the whole set at the tip.
- A `dataset.yaml` states no label set. The nearest is the side file `answer_terms.txt`, sent to the backend and never read by the form.
- The ask in text mode: 50 labels 749 characters (list 628), 77 labels 1,652 (1,531), 150 labels 3,097 (2,976). The 77 and 150 use made names of about 17 characters.

## Banks by kind

| Bank | Distinct / rows | Share | Base | Tip |
|---|---|---|---|---|
| `justlogic`, offline and step-home banks | 3 / 24, 40, 200 | 0.125 at most | closed | closed |
| `email-tagging` | 4 / 15 | 0.267 | closed | closed |
| `bigbench-multistep-arithmetic-two` | 531 / 1,200 | 0.443 | open (by the 40) | open (by the share) |
| made: 150 labels in 600 rows | 150 / 600 | 0.250 | open | closed |

Margin of the third: 0.067 above `email-tagging`, 0.110 below the sums. Unread hub banks: `bbh-multistep-arithmetic-8b`, `bbh-word-sorting-8b`, `hotpotqa-distractor`, `legalbench-fods`, `trec-coarse-8b` (6 labels in 1,083 rows by its docs) and `justlogic`'s full cuts.

The multistep generator at other sizes (BBH's own rows not excluded):

| Rows | 250 | 600 | 1,200 | 2,000 | 3,000 | 5,000 |
|---|---|---|---|---|---|---|
| Share | 0.748 | 0.553 | 0.443 | 0.357 | 0.308 | 0.246 |
| Tip | open | open | open | open | closed | closed |

## Lander's lines

- CHANGELOG: "A dataset with more than 40 fixed labels is now asked for a label too."
- No R32 row names this defect, so none is struck.
- Regenerate the three generated files at the landing.

## Rows closed

None.

## Rows to file

- **A closed set is guessed from a share of the rows** (rf2): `tabular_ingest.py::closed_label_set` reads a bank as closed where its distinct answers are at most a third of its rows, so a numeric bank reads as closed once it is large enough (the multistep generator's at 3,000 rows) and a small labelled bank as open. No bank in the tree does. Root: a dataset definition cannot state that its answers are a fixed set.

## Symptoms

- `cc3418ad0` carries fingerprints last written before rf1's merge, yet `gate.py --only offline-run` there answered green in 0.1s; running `offline_run.py` rewrote both files. Suspected root: that verdict was vouched from the shared leg store without comparing the keys. Not traced.
