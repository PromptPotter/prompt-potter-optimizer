# rt-read: each file handed in says what it was read as

Base: `origin/base/roots79`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `promptpotter/application/CLAUDE.md` and what loads beside `application/datasets/`. Work on `arc/rt-read`. Beside you `rt-regroup` rewrites history and `rt-sheet` changes five sentences of the page (keys, consent, sign-in, the end of a run); you share nothing with either. It lands after them.

**The root.** A file somebody hands to a setup is read once, by one reader, and the setup says what it was read as. Four places still read past it in silence. Mend each where the fact is known, in one commit:

1. **A question the check-in's model has read never lands in the test set.** `draft_patch.py::drafted_split` says "the check-in's model reads it, so no held-out row may reach it", but before the columns are known the first turn shows the model the file's first rows (the preview made at the upload), and the split drawn later knows nothing of them. The same record that keeps a quoted row out (`given_away`, `quoted`) holds these too, or the split puts them on the training side: choose the smaller, and say in the report why. A person who opens the setup sees the count as they do for quoted rows.
2. **A second workbook says which sheet was read.** `tabular_ingest.py::file_text` drops the sheet's name that `parse_table` answers, so the other sheets vanish unsaid. The upload's own table already says it: one sentence, one place.
3. **An answer's shape is found where it stands.** `checkin_files.py::answer_shape` sees a JSON schema only at the top of its file; people paste it as a provider's console gives it, wrapped in a name and a flag. Find the ONE object schema at any depth; two are refused as two files are. No code that names a provider's format.
4. **A list's place counts a quoted label as the label.** `scoring/formula/matchers.py::_list_rr` reads `text_list_rank` (`shared/answer_text.py`), which misses `"label"` and `'label'`; every other matcher strips them. One reader for both.

**Not yours:** a new label of an added version (refused rightly, with `force`), braces in example rows, anything of the page beyond the sentence of 1 and 2.
**Must hold.** `offline_run.py --digests` identical to the base; no dataset in the tree uses `list_rr`. No new test function: extend a property that stands (`tests/rules/test_matchers.py` has a table).
**Size:** at most +40 package lines in all, prefer less.
**Report** (`out/rt-read-report`, at most 40 lines): per mend what happened before and happens now with a made-up file, lines + and −, checks, what is owed.
