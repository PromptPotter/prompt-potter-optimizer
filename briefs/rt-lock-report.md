# rt-lock · stopped at link 3; links 1 and 2 are on `arc`

**Base** `5e5ff6e04`. **`arc/rt-lock`** `b2cdbc3cb` (links 0–2, green). **`wip/rt-lock`** `0d07bea41` (link 3, not to land as it is). Links 4 and 5 are not started.

## The stop
Link 3 should move "never a request". It does: decisions move in 92 legs, requests in 4 (`potter/crossed`, `crossed-l2`, `crossed-resumed`, `rebased`).

**Cause, proven.** An arm's id and a cell's address hash the settings, the host among them. The race draws its random numbers in the order of the sorted ids. Without the host the order changes, and cuts near the 5% line flip. With only the old id and address put back, link 3 still in place, **0 legs differ**. A second build cannot pass: the settings have to move.

**To decide:** accept link 3 with this proof, or first make the draws independent of the ids (own chain; it moves every leg once).

## Links
| | commit | hand-written | what |
|---|---|---|---|
| 0 | `a035bbe27` | 0 | keys rebuilt |
| 1 | `b2f036623` | +208 −403 | a lock is `open`, and `allowed` where wanted |
| 2 | `b2cdbc3cb` | +16 −2 | eight definitions offer `model` (seven also the level), closed; can be dropped |
| 3 | `0d07bea41`, wip | +23 −10 | `accepts` on `llm_only`; it grows |

Base → arc: `package_lines` 112291 → 112127, `test_lines` 16994 → 16963, `test_facts` 236 → 236. One web fact added (which locks the page sends), folded with another.
Link 1, gone: `NodeSearchNarrowing`, `ParamIntent`, `narrowing_of`, `CutRead.rows`, `Lay.UNION`, `permitted_narrowing`, `_gained`, `_narrows`. Come: `KeyLock`, `closing`, `permitted_models`, `refuse_unoffered`.

## Proof at the arc tip
`gate.py --against 5e5ff6e04`: 32 checks green; every leg `UNMOVED`, all five optimizers. Digests: only potter's treatment moves, `08878144c205aadd` → `21b9074f0e8a44ec`, by an import in `bundle.py`.

## What a user would notice
- A single allowed value no longer closes a key.
- A held prompt field can be reopened on a fork.
- A fork naming a candidate no longer pins the running model.
- A steer outside a list sent in the same press is no longer refused.
- A key that appears later is open.
- Opening a key the dataset does not offer is refused by name.

## Decided in-run
`allowed` alone on a key the node lacks stays legal: `promptpotter-self` states such lists. `--against` takes a revision here, not `/tmp/hb`.

## Owed
The decision above; links 4 and 5; the operator's yes on link 2.

---

## Rows closed
None. R42's probe reads 6 before and after.

## Proof of link 1 (critic, point 9)
- Opened `model` with a list: L1's reply schema holds exactly that list. Opened bare: the dataset's `available_models`. By default: no `model` in any reply schema.
- A fork steered to the 20b model keeps `model` open with both values.
- A comparison root and an L4 seat offer no setting (`[]`); the root's prompt fields stay open.
- Refused by name: "optimizer_narrowing locks or opens ['max_price'] on 'llm_only', which carries no such key"; "names ['nonode'], which its pipeline does not declare"; "opens ['model'] on 'llm_only', which its dataset does not offer (`optimizer.param_keys`)".
- A draft whose schema lost a locked field drops that lock and refuses nothing.

## Link 3 against dc3e0d60a
What `accepts` does not say, and that commit did: seed and thinking level reach no Anthropic call; `entity_profiling` drops the seed, `llm_ranking` the seed and the level; five other connectors state nothing. `price_capped_on` stays. A `route_order` written in a dataset's own file still counts as read. The wip commit rewrites R23's row to this.

## Rows to file
- **A race's draw depends on how its arms are named**: `application/intelligence/rasch.py::p_best_shares` draws in the order of the fit's sorted ids, and an id hashes every recorded setting, so a setting no request carries can flip a cut near ε. Calibration moves with the cell address the same way (`potter/rebased`). Root: draws keyed by the arm's place in the round. **Re-test:** on `wip/rt-lock`, `equals-main` against the base differs in hashes alone.
- **A fork does not run its candidate's "none"**: the campaign set 0.7, the dataset 0.0, and the adopted candidate cleared the key. Root: a cleared key is a value the lay keeps. **Re-test:** fork at such a candidate and read its temperature.

## Symptoms
- `promptpotter/application/intelligence/rasch.py:311`: draws taken in sorted-id order; root as in the first row to file.
- A served row's `permitted` includes the running value, the babysit check (`pipeline_resolve.py::permitted_models`) does not; suspected root: two readers of one lock.
