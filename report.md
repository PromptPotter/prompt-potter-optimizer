# of1: the offline world answers a request as a provider would (R29, two R33 rows)

**Product fault, reported and not patched.** An L4 seat that replays its sibling's inner call files `reasoning` as
unknown in its `step_tokens`; the seat that asked first files 0. Nodes `l1_generate`, `l2_context`; legs `potter/l4-authored` against
`potter/l4-levers-reversed`. Lines: `promptpotter/domain/spend_rollup.py:172` banks a replay's input and output only;
`promptpotter/domain/l4/proxies.py:230` (`inner_step_tokens`) reads it. The outer's prompt does not show it.

Base `9ad6245bf`, as the stub names it; it is not an ancestor of `release/next`. Tip `9677534` on `arc/of1`.

| link | commit | `promptpotter/` | test code |
|---|---|---|---|
| 1 a reply is keyed by the round its request names | `f1e4eff` | 0 | +20/-3 |
| 2 the backend draws on what the prompt decides | `82dd1fb` | 0 | 0 |
| 3 a submitted lever stands in its inner manifests | `b29097b` | 0 | +42/-1 |
| 4 refused arm, inner L2, two seat orders | `dd3b165` | 0 | +45/-25 |
| fix: capped-graded lowers its cap in time | `f9ddaaa` | 0 | +1/-1 |
| regenerated keys, corpus, served values | `9677534` | +8/-8 | 0 |

`test_lines` 16641 → 16719, `test_facts` 225 → 226. LEAN: no offsetting cut.

**Fact added:** `test_an_l4_seat_reads_alike_whether_it_asks_first_or_replays_its_sibling`. Loss: a seat's score or cost
depending on which sibling asked first. It compares input, output, cost and parts, not `reasoning` (the fault above).

**How the world knows what a prompt decides:** it recognizes only its own marked variant texts and its own
bank rows shown as shots, in order. Everything else is wording and draws nothing.

**Re-tests**
- Reworded reply form (throwaway, at link 2): at equal length, no leg's decisions moved. At a longer length CAPO's do,
  because its objective prices prompt length; every other leg holds.
- `paired_election` edit dropped at spawn: unread before; now 4 seats of `l4-authored` go red.
- Two seat orders: 12 cells each, equal readings, a different payer on 8.
- Straight potter files an arm refused `edit_anchor_not_one_span` with no cell; authored L4 requests offer `l2_context.layout`.

**Gate** `--py --web --against 9ad6245bf` at the tip: 32 checks, 1 failed. `equals-main` is red: the legs MOVED by the
script, as the brief allows once: decisions and requests, for all five optimizers.

**Digests**: all five treatments and the estimator move, through the regenerated fingerprints and corpus alone; no engine
code changed. They key L4 identities, so **landing re-keys every L4 outer and arm**. Wipes: none.

**Decided in-run:** the seat-order leg costs about 64 s CPU per build. The resumed-twin rule spares a look-ahead
cell the cut discarded.

## Digest moves

| digest | base | tip |
|---|---|---|
| estimator | 00484e8f5b619349 | 24d0d3f45d1eb173 |
| treatment capo | 169b507900abe573 | b5ad04ac80645d45 |
| treatment capo-pobb | 322b22aa17246ff7 | 4a8e2a170db24219 |
| treatment gepa | 50697ba7c2dacae3 | 479294ebe4bf3269 |
| treatment levi | 1762d802fbaa2482 | 8337cf9835acd5d2 |
| treatment potter | dda4b8b02080fa09 | fce5d3f7719ee3dc |

## Rows closed

R29: **The offline world's reply names its asker** · **A replayed send does not advance the offline world's turn** ·
**The scripted backend's answers hash the prompt's wording** · **No leg runs sibling seats in two orders** ·
**The world's comment on a retyped citation is stale** · **No offline leg walks an L1-refused arm** (10 → 4).
R33: **Holdout: no L4 leg's inner run fires L2** · **Holdout: no invariant judges a lever arm** (11 → 9).

## Rows to file

R16:
- **A replayed inner call loses its reasoning count** (of1, 12-23): `domain/spend_rollup.py::SpendBucket.bank` files a
  replay as input and output only, so `domain/l4/proxies.py::inner_step_tokens` reads `reasoning` as unknown for a seat
  that replays its sibling and as a figure for the one that asked first. The cache tokens' omission is argued there;
  `reasoning`'s is not. Root: a replay banks every count the answer itself has. **Re-test:** `potter/l4-authored` and
  `potter/l4-levers-reversed` file equal `step_tokens`, and the seat-order fact compares `reasoning` too.

## Symptoms

- `promptpotter/assets/behaviour_keys.json` was stale at the base: a clean base offline run rewrites it. Suspected root:
  a landing that moved the keys without committing the regenerated file.
- `scripts/offline_run.py::LEVER_ARMS`: the scripted world scores pobb, transcript and election arms like the origin, so
  these legs prove that a lever arrives, not that it helps. Suspected root: the world's answers depend on no lever.
