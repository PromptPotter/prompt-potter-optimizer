# infrastructure/store/ — stores and the reads over them

## Stores

- **A new content-addressed cache joins `config/paths.py::SHARED_CACHE_DIRS`** (an L4 inner tree isolates campaign state, never a content-keyed cache); a new file joins `data_root.py::KINDS` as one row, its shape its reader's own model; a reshape of a file a row names is a step in `application/maintenance/steps.py::STEPS`, never a reader of two shapes ([decisions](../../../docs/decisions.md) § 0011).
- **A new measurement field that is a FACT joins `MeasuredCell`, a STAMP joins `FiledAnswer`**; a `pipeline_data` key needs `_INFRA_KEYS`, an observation mapping or a birth stamp (`sample_measurement.py::_candidate_and_sample_facts`), or it is dropped at measure time in silence.
- **`optimizer_reuse` and `judge_reuse` are separate `LLMReuseCache` instances**: a grader reading the loop's cached answers would be a ruler fed by what it measures.
- **`store/__init__.py` re-exports nothing**, or a leaf import cycles back through `ledger`. <!-- probe: git grep -cE "^(from|import) " -- promptpotter/infrastructure/store/__init__.py == 0 -->
- **JSON for what code writes, YAML for the operator-authored tier; there is no tolerant YAML reader.** <!-- probe: git grep -cE "read_yaml_tolerant" -- promptpotter/*.py == 0 -->
- **A send's and a replay's price are the account book's alone**: a bill is filed on its call's ledger and on each spawned job hold's above it (`money_fold.py::MoneyFold._file`), so no delete reaches it, and its ledger line names the bill's part (`SentPart`), never a price; a replay's is the charge to its run's ceiling (`SpendBook.file_replay`, a `ReplayMetered`), filed like a bill, and its ledger line names it (`ReplayPart`). A coupon's face is the book's `Granted` line, so admission reads the book alone (`money_admit.py::admit`); it moves only through `ChargeBook.grant`, which keeps `grant.json` and files the line in one door; both are survivors, which a wipe keeps ([decisions](../../../docs/decisions.md) § 0011). <!-- probe: git grep -cE "GrantStore\(.*\)\.set\(|\.grant\.set\(" -- promptpotter/*.py == 1 -->
- **A cycle's own facts are ledger records; `index.json` is their fold**, read back off the ledger, never the file; so are the cycle start and the standing budget (patches folded in order of arrival, never inherited by a fork). What a cycle's loop was asked is the account's command log's (`CommandBook.controls`), which no ledger move or delete reaches. The δ ruler is the tenant's `ruler.jsonl`, never rewritten.
- **A fold's checkpoint is its own file** (`<ledger>.<fold>.pickle`, `read_model.py::_CheckpointedTail`): a cache a writer files and a cold process resumes only when that fold is asked. A read joins only the fold it asks (`LedgerIndex._slot`); this process's append holds every fold the roster declares, so the writer files them all (`_CheckpointedTail._hold_kept`).
- **Target:** a line's fold is stated once and read by one keyed read `(hop, scope, fold)`. The store holds no money rule and no served shape.

## The lineage tree

**The tree is a read model and decides nothing** (`application/hierarchy_subtree.py`). **A round fact lands on the record that OWNS it**: the crown, θ and matched-parent lift ride the close's `election` (a round closes at its election), never `ArmState`, which closes before the election stamps them.

## The archive is not scoped by campaign

**`measurements/` is ONE content-addressed tree per archive home, and it outlives the campaigns that filled it**: a deleted campaign's cells stay every optimizing run's memory; only the RUNNING campaign's own bought-but-untaken cells are kept out of its own (`archive_queries.py::OpenAt`). A row is filed under the dataset hash it measured, never a label or the paying campaign; the join is `CandidateFacts.reading.sp_hash` → `prompt_fields_id`. **`MeasurementArchive` is the archive's only gateway**; programmatic reads go through `archive_queries.py`. **Every archive path is built from `measurement_archive.py::ArchiveFile`** <!-- probe: git grep -cE "MEASUREMENTS_DIR\s*/" -- promptpotter == 0 -->; a dataset name in any other tenant path is one segment, `layout.py::dataset_id_prefix`.

**An answer carries what was MEASURED, never its run's vocabulary or address**: no stop reason, no floor sentence, no filer, no inner-campaign address (run data, read off the run). It is filed with each node's output keys as the pipeline that answered declared them (`FiledAnswer.output_keys`), which a read attributes it by, never today's declaration. **A cell line has ONE strict reader, its row's shape** (`measurement_archive.py::answer_of`): an undeclared key or a recursion report its connector does not declare refuses, and the landing drops that row, counted by why.

## Dataset content has three tiers, and only one is writable

**A dataset DEFINITION is authored; everything DERIVED from it is the operator's** and lands in the tenant tree, never under the definition's directory. A name resolves ONCE, to the first tier holding it: tenant, install, research (`dataset_access.py::resolve_dataset`); every chain read takes the `ResolvedDataset`, never a bare directory. `dataset_access.py::write_own_definition` refuses a NEW name another tier holds; no verb writes the install or research tier.

## Picking a JSON reader is a decision

`read_json_tolerant` collapses *absent* and *corrupt*; `read_json` lets both raise. Tolerant only for a cross-cycle survey; strict wherever the caller acts differently on the two (the identity readers, where collapsing would fail OPEN). Hand-rolled `json.loads(path.read_text())` in a `try` is the bug. A store that reads and rewrites one model's document whole keeps it through `doc.py::Doc` (strict, its edit under the file's write lock). <!-- probe: git grep -cE "json\.loads\(.*read_text\(" -- promptpotter/infrastructure/*.py == 0 -->
