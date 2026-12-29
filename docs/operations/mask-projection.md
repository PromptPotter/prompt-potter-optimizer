# The mask — how far a change reaches before you have to fork

You changed a scoring formula, a PoBB setting or the engine after the measurements were paid for. The mask answers, against the record on disk with no LLM call: would anything have gone differently, and how much of what you paid for carries over? Code: `promptpotter/application/mask/`; the composite-fitness chain is [`../architecture.md`](../architecture.md) §0.5. The *mask* is the alternative criterion projected over the record; the *lens* is the query parameter that picks one (`?lens=…`).

## The vocabulary

The **record** is the realized lineage — a tree. A mask splits it: **invariant** — every measured `(candidate, sample)` result, each node's own value, any subtree off the diverging path; **divergent** — the lineage *structure* downstream of a choice the change would have made differently; the node's value is real, only its *position* is counterfactual, rendered dimmed. Say "divergence point", never "decision point" or "fork point" ("fork" is `ForkSpec`'s). One fold asks a verdict at each step; the first flip on a branch is a divergence, past which nothing was measured. Nothing is persisted: the criterion rides the request, an applied one the fork's seed.

## Asking it

| Ask | How | Names an alternative? |
|---|---|---|
| **A different scoring formula** | `?lens=evaluator:<part>=<expression>` on `GET /hierarchy/{address}` (one part of the evaluator replaced; each candidate gets a `lens_value`, and the part's text is served as `lens_criterion`) | Yes — the arm the re-taken election stands on, where one does |
| **Early abort switched off** | `?lens=abort:all_off` (an `Eliminator`'s `abort_lenses`) | No — the continuation was never measured |
| **A changed engine or evaluator** | `python -m promptpotter ab [--campaign <id>]` | Where an election flips (`round_winner`, `ranked_winner`), yes |

**A lens is scored the way the run is.** `evaluator:name=F` is the cycle's own evaluator with part `name` set to `F` (the `config.evaluator` a fork applying it sends), run over each arm's rows — a `lens_value` is what a fresh run under `F` reports, never `F` over a round's means ([`persistence-and-state.md`](persistence-and-state.md) § Changing the composite formula); a parent carried across a fork edge is re-graded under the child's evaluator.

**An `evaluator:` lens, `ab` and a resume ask one check** (`application/mask/divergence.py::replay_mismatches`): each decision a round recorded, its race's cuts as its election, is re-taken off the round's rows under the evaluator asked, and the first that lands elsewhere is the departure, so the round a lens parts at is the round its launch can keep up to. **A sample pick re-takes no election**: a round's winner is the filed one, so the tree takes no pick, and the levels read on one are the dashboard's (`?samples=<id,…>` on `GET /cycles/{address}/dashboard`, served as `compared`).

**A pin's mask.** `GET /evidence` carries the same segments on a subject (`subject=<c>::<cy>;lens=evaluator:<part>=<F>;samples=3,7`), the mask part of the subject KEY. Its rounds are asked the same replay, of their decisions alone (an optimizer edited since the run parts the tree, never a pin), its `samples` restrict the levels alone, and the walk ends on the round the two part, on the candidate standing there where the decision names one, served as one line.

### Applying one — the preview IS the fork point

The round an `evaluator:` mask parts at is the round the fork is cut at: `open-fork-draft` with `keep_rounds` opens a draft whose `start-fork` mints an `OPERATOR_REWIND` (rounds `0..N-1` lifted) and its start's `config.evaluator` carries `{part: F}` over the parent's evaluator. A part that asks the scored node for another reply form, or a grader that has not graded the kept rows, keeps no round: the press is not served, and a fork measures from round 0. **Two settings preview; everything else forks blind**: a criterion and a sample subset re-project measured rows; a node parameter, a model or a prompt field has no measurement at the edited value, so the honest render is unknown. Budget and look-ahead alone move a RUNNING cycle in place.

## What it will not claim

- **A record is campaign-scoped; the tree is not.** An L4 inner run is its own campaign in its own `.inner/` tree; a `null` bar there is a read nobody made.
- **Abort is computable only one way.** Suppressing a contributor that fired is computable; adding one the run lacked is not (lock-in keys off a `p_best` trajectory the snapshot does not carry) — that needs a real sibling cycle.
- **No backfill.** Masked readings are graded from persisted rows at read time; a term a row lacks leaves that row unscored; a node lacking the masked input is *unknown*, never divergent.
- **One-step counterfactual, one active mask** — name the measured alternative at a divergence; claim nothing deeper until a real fork runs. `backprop.py` is a second fold over the same record.

## Invariants

- **Fed the realizing criterion, the fold reproduces the record** — each entity re-graded from its own rows under its cycle's own evaluator, the recorded eligibility filter reused verbatim.
- **A mask IS the composite read per cell** — a formula over means agrees only where linear, and the shipped length charge is not.
- **One scoring home** — no mask math in TypeScript, the fold a read-time `application/` service; each verdict lives beside the math it asks (`application/mask/divergence.py`). Divergent nodes stay clickable; dimming is opacity and a label.
