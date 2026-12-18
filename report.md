# r16j report: a hold is its own

BASE `906c28cbb09af9a2dafdd52112efaa02bf6130d6` (origin/release/next at claim; origin/main last commit Fri Dec 18 09:53 2026 +0100). Arc `arc/r16j` = `f43f51663` (link 1) + `16afbb75d` (link 2).

**Checklist:** waits-on TAKEN (`class _Stated` 1; `_release_pointer` none; no `wip/r16f`/`wip/r16i`; no veto named). Not-landed marks TAKEN (`def claim_id` 1; `.release(` none). BASE green TAKEN (offline-run ok; journeys 57 passed). Keys TAKEN: L `32e6e59479390a39` = STEPS tail, P `8a857057c18b0b79`, unmoved at both links (`build_specs.py`: link 1 nothing, link 2 only Hold's and Release's descriptions; `build_ts_types.py` nothing). Beside: `wip/r21c` touches `steps.py` tail and `data-root.generated.json` only (no def of mine); no `ev*`/`r16h` wip. Link 1 TAKEN, link 2 TAKEN.

**Census:** 1: holders as the brief's § File set, none added; five filing sites each read the book after the last filing on their subject under the gate. 2: closed-claim readers (`fork.py:188`, `served_dashboard.py:401`, `session.py:248`, `spend_book.py:254`) read through `of_subject`, which keeps a closed claim (a claim never leaves `holds`); `read_ceiling` readers serve no deleted live campaign; `campaign_share`/`change_budget` reach `_campaign_directory`, which now refuses a deleted manifest. 3: BASE books 100, 307 claim ids, 7 ceilings (capped legs), 10 group holds, 0 subjects with two ids; no leg deletes a campaign, none files an inner ceiling. 4: `--digests` equal at base and tip.

**Link 1** `f43f51663`: promptpotter +56/−40, tests +9/−7; package_lines 111021→111037, test_lines 18017→18019, test_facts 246→246, model_copy_updates 129→130 (BASELINE raised, named). Probes: `claim_id` 9→0; spelled `holds.get` 3→0; `uuid` in domain +2 (`records/money.py`); probe 3: base re-files a second claim and ceiling after the ledger moves, tip keeps both first ids and `of_subject` finds them; probe 5: 0 subjects with two ids at base and tip, ids fresh (base 375 `@` ids → 0).

**Link 2** `16afbb75d`: promptpotter +25/−14, tests 0; package_lines →111048 (raised), test_lines 18019, test_facts 246. Probes: steps.py 1 docstring hunk, no read; delete plain and `keep_results`: open ceilings 1→0 (base 1→1); `.release(` 0→1; set-limits on a torn keepsake: base files a second hold line, tip refuses `campaign not found`, no line.

**Facts added:** none. **Gate** `--against BASE`: 33 checks, all green but `equals-main`: every decision/request UNMOVED; derived UNMOVED but `capo/interrupted` and `capo/interrupted/new` (`cached` 3 vs 4), the filed r30k race ("A terminal leg's derived files race its interrupt"), not this chain. **Wipes:** none. **Decided in-run:** `test_campaign_ceiling.py` rewired through `ChargeBook.file_claim` (the door, one line) in place of `of_subject(...).restated`.

**CHANGELOG:** none.

## Ledger lines for the lander (verbatim)
- R16 § "A hold's id spells its ledger's place": ~~struck~~ r16j: `claim_id` gone; a claim's, group hold's and ceiling's id is minted (`uuid4`) and found by subject (`Money.of_subject`), filed through `Money.refiling`. Re-test: `git grep -c "claim_id" -- promptpotter` prints nothing.
- R16 § "A campaign's delete leaves its hold on the book, at both doors": ~~struck~~ r16j (not r16f): a delete releases its ceiling in the same act, a second append on the account's book after the tombstone (`CampaignStore._release_ceiling`); `reshare` restates its own campaign's ceiling alone. Re-test: after a delete the book holds no open ceiling naming the campaign. Open by design, inert: the step door (history behind `ceb9298d6c14fd05`), a reset (reads no ledger), and every ceiling filed before this landing (desk 4, box: lander's count).
- R16 header and sequence row: 20 → 18 rows; next r16h; landings name `r16j, <date>: a hold is its own`.
- R03 sequence "Needs": drop the "where a launch past its own limit waits" ask (decided and landed by `ded477040`); probe "2 rows" → 1. R03 first row "Blocked on the operator" → closed by `ded477040`. roadmap R03 "DECIDED 2026-12-17: it queues" → done.

## Rows closed
- **A hold's id spells its ledger's place**
- **A campaign's delete leaves its hold on the book, at both doors**

## Rows to file
- R16 · **An inner campaign with no cycle keeps its ceiling at its tree's delete** (r16j, 12-18): `campaign_store.py::delete_inner_tree` banks and releases by `groupby(inner.cycle_hops())`, so an inner campaign whose directory holds no cycle is neither banked nor released. Root: the inner tree's campaigns are listed off their cycles, not their directories. Owner: r16f. Re-test: an inner tree holding a cycleless campaign with a ceiling leaves no open ceiling after `delete_inner_tree`.

## Symptoms
- `campaign_store.py:450` (`delete_inner_tree`), above; R16, r16f.
- `scripts/offline_run.py:2317` (`interrupted`): derived `cached` races the SIGINT (already filed, r30k); R30.
- Owned files, fixed: `claim_id` spelling (link 1), `CampaignShare.ceiling`/`_ceiling` naming a directory a hold (link 1), delete leaving its ceiling (link 2).
