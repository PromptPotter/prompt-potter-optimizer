# evd report: a split holds a validation side no optimizer draws from (ships at 0)

**Checklist**
- BASE `7d4e113710c3` (origin/release/next at claim; origin/main dated Fri Dec 18 12:00:05 2026 +0100). TAKEN.
- WAITS-ON: 9/9 print 1 / apply. NOT LANDED: both print nothing. Base holds no r21d step (STEPS' tail to-key = key = `32e6e59479390a39`). Base green: offline-run, `pytest tests/journeys`.
- Census: 1) `DatasetSplit(` 4 lines (class + 3 test literals); dict splits `offline_run.py:588` (holdout), `identity_values.py:21`, `factories.py:344` (brief said :340), `test_draft_campaign.py:29` YAML, all laid over defaults; `BankPartition(` 2; `partition_bank(` 5; `.restored(` 3. 2) record-side readers as brief (`bench/line.py:396` moved from :387). 3) as brief. 4) typed fields sorted: filed whole = `PartitionRecord.split`, `DraftCampaignWire.config` (resolve-origin answer); in memory/served = `BenchSet.split`, `CycleConfig.config`, `InnerCell.campaign`, h2h `bench_set`, fork/launch/config_map params. 5) types.generated 8; webapp sources 0. 6) three docs, no fourth. New hits: none. Cuts: 0.
- Probes: P1 bench.py 8 / partition.py 4; P2 1; P3 0 → 0; P4 empty; P5 empty; step-homes green.
- Throwaway (9 lines): all TRUE — bench/demo at 6 = at 0; four sides disjoint, union = bank (6/36/12/6); admitted_keys has no validation/bench key; `of(...).restored(bank)` = partition (6 validation ids); base `bank_partition` line refused (`split.validation`, `validation_ids`), loads after, ids unchanged; branch (b) on a typed `commands.jsonl`: answer config refused before, validates after (validation 0), mint-campaign payload byte-equal, second walk `{}` and 0 bytes; v=0 partition byte-equal to base (base worktree); line 8 held by `--against` (root ids, cells UNMOVED); D5 refusal text names all three.
- Holdout patch applied in the tree, never staged; `git diff --stat BASE arc/evd -- scripts/offline_run.py` empty. **arc/evd alone is red on pytest and the legs; green with the patch.**
- Step `32e6e594 → bab7c413`: per older home 1,0,3,0,1,0,0,0,1,1,0 partition lines (437e,a0c7,88d7,4bfc,2a9d,fe2f,ceb9,6576,3249,b0e8,cdf5); second walk 0.
- Tip: `gate.py --against BASE` 33 checks; `equals-main` red once on `capo/interrupted` derived only (cached 3→4, bought 17→16, decisions UNMOVED), green on rebuilding the tip's capo legs: 105 rows UNMOVED. `--digests` base = tip line for line. Key parts moved: commands edit-draft-campaign, head-to-head, mint-campaign, resolve-origin; kinds cycle/draft/workspace ledger, draft (reaches `_DatasetSplitFields`); tables.record. Served `8a857057c18b0b79 → 56190b21bbe010b6` (openapi :2126, :2455, **:4555**, types.generated). Defaults pin `4659cca3dbe434a5 → 83ccce00877990fa`; drift on a base campaign: `[MovedDefault(path='dataset_split.validation', filed=None, now=0)]`, a warning.

**Commit** `60704b46a` feat(bench): promptpotter +82/−21; tests +6/−6. test_lines 18023→18023, test_facts 246→246. package_lines 111126→111186: BASELINE raised (the side and its step are the fix's substance). No fact added. No wipe. Decided in-run: the search side reads one precomputed `unsearched_keys` set.

## CHANGELOG lines
- `dataset_split` takes a fourth key, `validation`: that many distinct samples are held out of the search beside the bench set and the demo pool. Default 0, where nothing changes; a campaign stating some keys takes the rest from the defaults.
- Above 0 the rows come from the search side only; the bench set and demo pool of the same bank and seed do not move. Until a gate reads them, a campaign that sets it gives up those search rows; the partition record names them.
- A head-to-head opened before this release takes no new arm after it (the shipped defaults changed); its finished arms read as before.
- A campaign declared before this release notes a defaults drift for `dataset_split.validation` on its next launch; a note, never a refusal.

## Rows closed: none. Rows to file: none.

## Symptoms
- `scripts/offline_run.py` interrupted legs: `capo/interrupted` derived files (dashboard `samples.cached`, round `bought`) differ between two builds of identical code; the SIGINT's timing reaches what `equals-main` compares. Suspected root: the derived compare does not exclude a round's paid-vs-replayed split, which the docs (offline-run.md:84) say a resume may vary.
- `presentation/teleprompter.py:81` DSPy `valset` "for contract parity only": a second meaning of "validation" now sits nearby (link E).

## For link E
Read the rows through `BankPartition.validation` (restored from `PartitionRecord.validation_ids`). Pass, price and served count owed in `preflight.py`, `head_to_head_price.py`, `initialization/open_cycle.py`; `views/measurement_log.py:451` reads `bank_ids`, which now includes validation ids no pass measures (they list as unmeasured).
