# je1: nine findings

Base `17b139f02` (release/next). Tip `arc/je1` `f9f17d1e3`. origin/main: Fri Dec 18 12:00:05 2026 +0100. No paid call.

## Findings (red at base, green at tip, each by a scratch probe)
1. `e39604d` `p_best(fitness - degraded, over=entrants)` passed the start door and read nothing in the race. Now 1.0 against 0.0. A stop text the round left unread is said as a round fact.
2. `4845b19` CAPO under `arm_gate: author` took its shipped `rows=initial` text and never cut. Now refused at the start, naming the gate; a text without `initial` starts.
3. `b9f7bff` A cut's line, 14 arms, looks 1/5/9: 9743/41663/73583 bytes, now 2427/4721/7001. Replay holds. Arms each holed differently save nothing (73051, now 73189).
4. `f38f9fc` A root text with `,word=` was refused, and texts with quotes or outer spaces changed silently. 12 of 12 now round-trip, through a shell too; unquoted text reads as before.
5. `90ffcd3` POST to an unknown act (404) or a read's path (405): 0 trail lines, now 1. A GET still files 0.
6. `79336e6` A viewer's fault: log and terminal were empty, now give its words and its cause's, user part out. Ledger line and served answer identical. Probed with a stand-in viewer, no real client.
7. `d568e71` Folder held: the host was named with the tree unmoved. Now no host until the move; the second sign-in ends with one folder. A crash after the move heals at the next sign-in. Probed on Linux by a raised PermissionError, not on Windows.
8. `ed2dc47` The changelog's formula broke when pasted as its neighbours are; the pasted map now loads and names the missed field.
9. `095691d` Each name checked in both trees' OpenAPI or records. `machine-status`'s `refused` rows changed shape too: said.
   `search_split_holds_no_round` stays in the retired codes by rule; no code raises it.

## Proof
- `gate.py --py --web --against 17b139f02`: two red. `offline-run` had re-keyed capo, capo-pobb, gepa and potter (finding 3): committed, and `--py --web` is then green, 31 checks.
- `equals-main` stays red, only on `decisions.ledger` (and L4's `inner`), from finding 3's shape; requests and derived files UNMOVED on every leg. The raw cut records of the 66 legs that cut, 708, expand to the base's exactly: no decision moved, by finding 1 or 2 either.
- `--digests`: all six identical. Holdout files untouched.

## Size
`package_lines` 111706, now 111789 (+83): 1 +32, 2 +2, 3 +23, 4 +12, 5 +2, 6 +11, 7 +1. The aim of 0 is missed. `test_lines` 16841 and `test_facts` 230 unchanged; no fact added.

## Wipes
The ledger's shape and the landing key move (1: the filed evaluator facts; 3: the cut record): cycles, drafts and workspaces need `land-data --reset`. L4 results banked under the four old behaviour keys are bought again.

## Defs touched in shared files
`compiler.py`: `_filed_ranges`, `_field_folded`, `proven_text`, `compile_evaluator`. `scoring.py`: `EvaluatorFacts`, `NO_CELLS`. `race.py`: `LookCells`, `RaceRead`, `cells_of`, `_unvalued`, `_beaten_on_unread`, `PoBBStop`, `BoundStop`, `PoBBCheck.check`, both `round_facts`. `optimizer_manifest.py::initial_sources`, `pipeline_resolve.py::_refuse_knob_texts`, `path_patch.py::{_laid, spelled}`, `head_to_head.py::_typed`, `deps.py::asks_read`, `trace_sender.py::fault_line`, `accounts.py::claim_default`, `writes.py::cmd_send_traces`.

## Rows to file
- **The check-in offers `fitness` alone for an object gold**: the `fields` part that names a missed field is left to the reader of a page (`draft_build.py::row_proposals`).

## Symptoms
- `path_patch.py::_NEXT_KNOB` matches no hyphen, so a next knob on a hyphenated node would be read into the text before it. Not checked whether such a node can exist.
- `offline_run.py`'s trace sorts lists of hashes, so `equals-main` cannot see the order a look read its cells in.
