# ag1: links 2 and 3 landed-ready, link 1 STOPPED by the holdout

Base `a5e7c642b`. `arc/ag1` = links 2 and 3 (three commits). **Link 1 (the door refuses) is not built.** It needs a scenario of its own first.
Root: the ledger has no gate root and R27 ("potter's wire is declared") does not fit. Link 1 is **R01**, links 2 and 3 **R24**.

## The conflict
`scripts/offline_run.py::run_l4_renamed_rows` presses an INVALID authored arm (`crit.layout` = `TWICE_PLACED`), and
`served_leg.py::an_outer_reads_a_renamed_rows_lever` (1652-1667) fails unless that arm is FILED: a `proposed` line holding a
`crit.layout` failure. Link 1 refuses that press, so nothing is filed. No shape of link 1 passes both.
**Scenario to brief apart:** the press is refused naming `crit.layout`, no arm line and no submission is filed, the round still
holds, and a second, valid press runs. Catalogue and reply-schema halves of the invariant stand as they are.

## Link 1's design, for the next chain (not built, not proven)
- The round judges it, since only its process holds the drawn shots and schema: `round.py::operator_arms._take` builds the arms;
  any `validation_failures` on an authored one files a `rejected` ack with the refusal and keeps holding.
- `command_events.py`: `accepted` may move to `rejected`. The dispatcher awaits the round's word after its `accepted` ack and
  raises the refusal, so all five entry points answer alike.
- That wait also ends on the ledger's `RoundProposedRecord.command_id` (leg `banked-arms` kills the run between bank and ack).
- `CommandBook.keyed`: a `rejected` command holds no key, or a host's corrected answer under the same hold is refused.
- Sentence: arm index and title, axis, reason, allowed; where the value found is a mapping whose keys are allowed, the lifted
  spelling (`write paired_election: {next_parent: crowned}`).

## Links
| link | commit | promptpotter/ | tests | webapp |
|---|---|---|---|---|
| 2 an invalid arm is named as its round is proposed | `998c71d` | +15 -6 | 0 | 0 |
| 3 a hold shows each draft whole | `ffd2c7f` | +108 -88 | 0 | +4 -3 (generated) |
| 2, 3 fix-up: keys back at base | `32001bb` | +16 -14 | 0 | 0 |

`test_lines` 16797 → 16797, `test_facts` 229 → 229. Facts added: none. `package_lines` ceiling 110680 → 110688 → 110708 → 110710, reasons
in the commit bodies; every other ledger row holds.

**Before → after**, on offline legs with an arm gate:
- Link 2 (`authored-arm`, `crossed`): the round opened `MEASURE 1 candidates` and its invalid arm was named at its turn → `⚠ C1.1 is
  invalid and will not be measured — crit.layout: type_mismatch (got …)` and `MEASURE 0 candidates` as the round is proposed.
- Link 3 (`authored-arm`, `l4-seat-refused`): one line, titles cut at 120 characters, no edits → a row per draft with index, whole title
  and edited fields. The hold's served read and the host form carry the same rows; an empty `submit-arms` was `payload_invalid`
  and now answers with them (CLI, `--json`, dispatcher and host form probed).

## Proof
Full gate `--py --web --against a5e7c642b` at `32001bb`: 31 of 32 green. **`equals-main` is RED on its derived verdict only**, by design for
reworded output: all 106 traced legs read UNMOVED (decisions, requests), 97 of them with moved derived text; 7 untraced legs moved
`readout.log` alone. The moves: the arm header and refusal line in `readout.log`; in `served.json` an invalid arm's line (now a notice
that lives its round) and the hold's detail (now a count, its drafts being rows). Please confirm these at landing.
Behaviour keys: links 2 and 3 as first committed moved all five, no trace moving (a property on `ValidationFailure`, which members
read whole). `32001bb` makes it a function and all five are back at base; so land the three commits together.
Treatment digests and estimator: identical to base (8 of 8). Wipes: none. Holdout files: untouched (only `BASELINE` in `scripts/complexity_ledger.py` moved).

## Decided in-run
- Link 1 stopped rather than built red on `wip/ag1`: `common.md` says a link that breaks a scenario stops.
- An empty answer on the host form is refused before it is filed, or it would spend the hold's one-time key.
- `draft_rows` sits beside `Proposal`, `loci_text` beside `Locus`, `said_text` beside `Said`: no import against the piece order.

## Rows closed
None.

## Rows to file
- R01 · **An authored arm that cannot run is accepted at the door** (ag1, 12-24) · design above; blocked on its scenario.

## Symptoms
- `dispatch/schemas.py` `VARIANT_PROSE_MAX`: a model draft's own title is cut in the reply schema. That is treatment, so untouched. R24.
- `CommandBook.keyed`: a stray `keep` refused at the host door spends the hold's key, so the corrected answer is refused. R01.
- `MEASURE 0 candidates` is printed on origin rounds. Unchanged. R24.
