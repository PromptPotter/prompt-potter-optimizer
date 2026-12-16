# r10c report — a banked reply is read once, typed

Base `184fae1f325d`; `arc/r10c` = `cbd848b`, `5f7a827`, `800af68`; all three links done. No paid call, wipe or new test.

| link | commit | promptpotter/ | webapp/ | scripts/ | landing key | SERVED_CONTRACT | potter behaviour key |
|---|---|---|---|---|---|---|---|
| 1 | `cbd848b` | +316 −74 | +212 −116 | +34 −8 | `4b04b9f5…`→`aa7f22c4…` | `fc7582c0`→`e926fa6d` | `4544ae90`→`91f8c998` |
| 2 | `5f7a827` | +114 −31 | +84 −22 | +1 −1 | →`51b9095d…` | →`a77b87dc` | →`b8b5d5f9` |
| 3 | `800af68` | +151 −33 | +163 −38 | +2 −1 | →`e1c020f8…` | →`8c759aa2` | →`513417ca` |

Test code: none changed (link 3 adds 4 lines to `examples/`). `test_lines` 17726→17726, `test_facts` 237→237, `p_served` 5→5, `p_unread_fields` 1→1. `package_lines` rose 108421→108858 and `piece_edges` 400→401; each commit body gives the reason.

**Steps on the committed homes:**
- `437e5045`: 3 L1 replies, 3 critiques.
- `88d7a519`: 8 L1, 1 L2, 8 critiques, 1 L3.
- `a0c717d2`: nothing to translate.
- `test_step_homes.py` passes; no line keeps `payload.response`.

**Digests:** `treatment:potter` `2f830b22`→`542a25bd` (link 1)→`df8ccae6`. A banked L4 outer cell of a potter seat will be asked again, and paid. Every other digest is unmoved.

**Gate:** the full gate is green except `doc-claims`, which is the lander's `variantsOf` doc line. `--against <BASE>`: every leg's trace, requests and round files are UNMOVED. Only derived `served.json`/`dashboard.json` moved, by `output.response`→`output.reply` + `output.content`, the intended reshape. `bill.json` differs only in random cycle ids.

**Decided in-run:**
- The check-in files under `CheckinReply`, which sets `offered = ()`: a base read would refuse a narrowed reply.
- The writer's refusal is a `TypeError`, raised before the send.
- The steps file each reply whole (defaults laid), so a filed read round-trips byte-equal: 40 critique, 39 L1, 11 L2, 4 L3.
- `CheckinTaskContext.data_characteristics` is now served, so it got a `_READ_UNSEEN` reader door for `FRAMING_FIELDS`.

**Measured:**
- The filed read validates and heals: at `VARIANT_PROSE_MAX=12`, 0/11 round-trip.
- A refused reply stays in the reuse cache. Only deleting `<reuse>/<key>.json` or changing the request clears it.
- No offline leg runs a check-in; it is proven on constructed lines.
- Plugin: its registration moves the key `e1c020f8…`→`fac44836…`, with no domain change.

**Offered states:** base legs witnessed L2 fork not offered / made / none (`rebased`), L2 recombinations made (`crossed-l2`) and L1 recombinations made (`crossed`); before equals after on each. No line witnessed any recombination offered with none made, terminate offered, or an L3 fork.

## Appendix "Lander's lines"
- `CHANGELOG.md`: "A round's generated candidates, critiques, steers and plans are filed in a typed record with what each call was offered; the candidate view lists the round's grounded arms instead of guessing a candidate's panel from its quote."
- `docs/specs/code-debt-cleanup.md` § R10:
  - Delete the row **A banked L1 variant reaches the browser untyped**.
  - The header's "row 2 is r10c's" goes.
  - The status line gains "r10c: a reply's kind is filed with its line and its member registers the shape".
  - The R10 index row drops r10c from its "next" cell.
- § R24: the line "`node-surface/L1Variants.tsx`'s quote join: r10c" goes. The header's `permitted_stated` survivor loses "r10c" and points at the row below.
- Re-chain the three steps at the landing. Each `from` must be the key before it.

## Appendix "Rows to file"
- Under R10: **An arm does not file the reply variant it was built from**: an arm's position is `held + idx` (`optimizer_contract.py::Proposals.arms`), a proposal held twice is one arm (`runner/round.py::_one_arm_each`), and no line joins a proposer's variant to its arm, so "which variant made this arm" is a state the run enters and cannot report (it was a guess before r10c, by quote text). Root: a proposal carries, and its arm files, the call and the index of the reply item it was built from. Chain **r10f** (WAITS-ON r10e and r10c landed; `optimizer_contract.py::Proposal`, `Proposals.arms`, potter's `l1.py::l1_generate`, `domain/arms.py`, `domain/dashboard_rows.py::ServedArm`, `L1Variants.tsx`; L moves, one step). No edit in a file r10c owns closes it. **Re-test:** an `arm` line of a potter round holds its source call and index, and `L1Variants.tsx` shows a variant's arm by it.
- Under R24: **`permitted_stated` is served and no surface reads it**: `domain/pipeline_schema.py::NodeConfigParam.permitted_stated` (`:800`, set at `:1310`, read by the engine's `narrowing_of` at `:1056`) rides every served param and is the `p_served` survivor. Root, one of two, the operator's choice (chain **r24h**, WAITS-ON r24g): the axis editor shows what the operator stated beside what the schema permits; or the field leaves the served and recorded shape and `narrowing_of` takes the stated set from where it is laid (`NodeConfigParam` nests in `domain/records/lineage.py`, so that moves the landing key, one step). No suppression mark. **Re-test:** `python scripts/complexity_ledger.py` lists no `permitted_stated` under `p_served`.
- Under R10: **A node calling once per candidate keeps its last call alone in a round's audit**: `domain/cycle_state.py:615` keys `_calls[rnd][record.node]`, so the base CAPO leg's 112 `capo_mutate` lines are served as one block per round. Root: a round's audit keys a call by its `call_id` (or row and candidate), never the row alone. **Re-test:** a CAPO round's served `audits` hold one block per `llm_call` line.

## Appendix "Symptoms"
- Confirmed and closed:
  - 1: `round_audit.py:24`, `NodeOutput.response`.
  - 2: `variantsOf`.
  - 3: `build_ts_types.py` hand-appended root. The row's "tsc green at base" is false: renaming `L1Variant.mechanism` turns tsc red at base too. The key not moving was the row.
  - 4, 5: `behavior_checks.py` dict readers.
  - 6: `payload.type`.
  - 7: the double filing.
  - 8: the label comment.
  - 9: the quote join.
  - 12: `kinds.py:14`. The key now hashes every table through `build_specs.py::kind_tables`.
- 10: closed by `offered`; `l1_wire_schema.py` itself is untouched.
- 11: confirmed, filed above.
- `scripts/offline_run.py::pausing_inside_l4_round` (`:1902`): `potter/l4-forked-in-walk` is racy. Two base runs of one tree gave 128 and 130 requests, and an inner run reached a round 2. Suspected root: the pause polls with `asyncio.sleep(0)` while inner runs progress off-thread, so where the pause lands is timing. This belongs to the judge.
- `reuse_cache.py:110`: a reply its kind refuses stays banked and replays its refusal. Suspected root: the cache keeps a reply before its reader accepts it.
