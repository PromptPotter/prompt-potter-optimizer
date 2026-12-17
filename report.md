# r10f report

Base `e80a8ae5` (origin/scn/r10f); `origin/main` dated Sat Dec 12 01:54 2026 +0100. Arc `arc/r10f` = 4 commits on base,
tip `ac32cc2`. All four links TAKEN.

| link | commit | promptpotter/ | webapp/ | tests |
|---|---|---|---|---|
| 1 reply kept once its kind accepts it | `4bdd41e` | +79/−89 | 0 | +2/−6 |
| 2 audit holds every call | `f128562` | +56/−30 | +54/−11 | 0 |
| 3 arm files its reply items | `bca802b` | +245/−90 | +55/−27 | +2/−1 |
| 4 R10 residue | `ac32cc2` | +35/−44 | 0 | 0 |

(Generated files and `behaviour_keys`/json excluded.) `test_lines` 17943 → 17940, `test_facts` 243 → 243.
`package_lines` (measured) 110654 → 110815. LEAN: not met; link 3's growth is the fix's own substance (`ReplyItem`,
`Replied`, the step, the refused recombination child); links 1 and 4 net-negative.

**Facts added:** none (no new tests). One test rewired (`tests/edges/test_search_point.py`, link 1); two
`Proposal(..., built_from=[])` call sites re-pointed (`tests/factories.py`, `tests/rules/test_l1_edits.py`).

**Re-tests, base → tip:**
- refused reply: base keeps `<reuse>/<key>.json` and replays its refusal with 0 sends → tip raises, no file, 1 send.
- CAPO audit: base 1 block vs 2 `llm_call` lines per node per round → tip equal.
- arm source: base no `built_from` (grep 0) → potter leg 738/738 panel arms name an `l1_generate` call of their
  ledger (726 `variants.N`, 12 `recombinations.N`); gepa 38/38, levi 132/132, CAPO 48/48 own-round arms.
- one-wire rename: 2 refusals → 1.

**Gate:** `--changed` green at every link. `gate.py --against e80a8ae5`: offline-run ok; equals-main red, exactly the
named movers: traces MOVED on `potter/crossed`, `crossed-l2`, `crossed-resumed` only (a refused recombination
`C2.5+C1.1` arm shifts positions, readout `C3.4 → C3.5`; the L2 request reads its failure); 98 legs UNMOVED. Derived
moves: `built_from` on every arm, `audits[].nodes.<node>[i]`; readout on 36 CAPO/levi legs: `schema_repair_retries`
denominators count every call (`0/9 → 0/17`). No `call_id` in any request text.

**Digests** (base regenerated with h10f's committed keys → tip): estimator 98d8284da9375dce unmoved; capo
446408590d630f2d → 564d41fcad20b03c, capo-pobb ef4dda528e7a1ef2 → 3c9102a4a649c325, gepa d79be1891124f702 →
d875000c26ff05d7, levi a30ea2b1d7a9bd5f → a0b1bc65aeacaadd, potter 0884d3141e9993b0 → 3c043ed1dff47c71 — each
via its behaviour key (`optimizer_manifest.py::treatment`).

**Wipes:** none; link 3's step drops pending L2 recombinations (0 on any home) and files `built_from: null` as unknown.

**Decided in-run:** CAPO init draws by index (draw unchanged over 2000 seeds); a refused rewrite files its whole
reply item; the example plugin's item is `"prompt"`; NodePane shows "arms built this round"; `p_reads` ceiling 273 →
274 (`WalkedMembers` fields).

## For the operator

- Landing key twice: 44601f6c79bc0f49 → 4a400a450146b54e (link 2) → cde36efe5eeed511 (link 3).
- `SERVED_CONTRACT`: bdf923feb255dbb5 → 4e4d0a8ac3b8979d → 5edf84faadc2ca63.
- Behaviour keys: link 1 commits h10f's move (estimator 5e25d915b12090a7 → 5d6ef83953f2391a; capo d367ab88 →
  f80a29be; capo-pobb 3e0b4bca → cf453702; gepa 38474b0c → 0ec2e04e; levi be5a9e57 → 52346851; potter 44903bfc →
  74d1a017). Link 2 potter → dfe4efad20d2adfc. Link 3 capo → 307496d5eaecdf44, capo-pobb → d726f796374ad18a, gepa →
  4a9163cd68fbc188, levi → cd71fc889e8461b7, potter → 8e40a74c191f8fc4. Link 4 potter → 87463ba522a9ff5c.
- Paid re-asks: an L4 outer call whose inner round called a node twice (link 2, `node ×N`); every banked L4 outer cell
  whose treatment digest moved (all five optimizers).

## CHANGELOG lines

- A reply its kind refuses is no longer banked; the next ask sends again.
- A round's audit shows every call a node made, each by its call id; the webapp picks one of N.
- Every arm names the reply items it was built from; a recombination that cannot be built is a refused arm saying why.
- A rename naming one wire name for several fields is refused once.

## Rows closed

- **An arm does not file the reply variant it was built from**
- **A node calling once per candidate keeps its last call alone in a round's audit**
- **A reply its kind refuses stays banked and replays its refusal**
- **A rename naming one wire name for two fields repeats its refusal once per field**
- Nits: `walked\[[0-9]\]` 2 → 1 (the one left is `scoring/turns.py` `self.unwalked[0]`, a false match; `\bwalked\[`
  is 0) — close the row; `check_ids` 2 → 0 — close; `is NodeKind.LLM` (application) 4 → 3, row stays open at 3 → 1.

R10: no rows stand at base beyond the four. Heading probe `optimizer_contract\.Proposer\)` 7 / 4 → 7 / 4. R10 not DONE.

## Rows to file

- (R29) **The offline world's call ids are masked, not minted** — `scripts/offline_run.py`'s Canon masks 32-hex ids
  to `<id>`, so equals-main cannot tell a `built_from` naming the wrong call from one naming the right one. Root: the
  offline world mints its own deterministic call ids. Re-test: an equals-main diff of a `built_from[0].call_id` shows
  the id.

## Symptoms, not seen rendered

- `webapp/.../NodePane` `CallPick` and the "arms built this round" chip, and `L1Variants` `ArmsOf`: typed and gated,
  never rendered in a browser this run (lander's check 2).
