# wd1: R19 (link 1), R29 (links 2 to 4)

Base `afd737e9d`; `origin/main` is at Fri Dec 18 12:00:05 2026 +0100. Tip `arc/wd1` = `f134e279e`.
Links 1, 3 and 4 are built. Link 2 needed no code: its row was already closed at base.

| link | commit | `promptpotter/` | tests | `test_lines` | `test_facts` |
|---|---|---|---|---|---|
| 1 | `027b48984` | +5/-5 (keys only) | 0 | 16,911 → 16,911 | 231 → 231 |
| 2 | ledger hunk, in `052ab9f2c` | 0 | 0 | same | same |
| 3 | `052ab9f2c` | 0 | +3/-3 | same | same |
| 4 | `f134e279e` | 0 | +3/-3 | same | same |

LEAN: package and suite are net 0. `scripts/` grew (+90/-19), most of it link 1. No fact added: two asserts joined a standing one.

## Re-tests, before → after
1. Rewording each of `PipelineSchema`'s 31 methods moved capo's key 31 times → 15. Methods capo names still move it. capo-pobb and gepa: 31 → 15; potter: 31 → 18; levi: 0 → 0.
2. At base, knobs unread by the crossed leg (`l3_plan.temperature`, `max_tokens`) move 0 decisions and 0 of 9 requests. `Cycle.rng` seeds on run seed, draw, round and tag, no treatment digest.
3. L1 requests of `potter/rebased` holding "(off the line)": 0 → 4.
4. Its critique requests holding `MODEL REPLY`: 0 → 15.

## Cost
`potter/rebased` runs 6 rounds: 18.6 → 27.3 s on one worker, one reading each. Six is the first count that keeps its declined fork. Link 4 adds no time.

## Gate
`--py --web --against afd737e9d`: 32 checks, all green but `equals-main`. It is red on `potter/rebased` alone (decisions, requests, derived files), moved by links 3 and 4. Every other leg is UNMOVED.

## Keys and digests
- Link 1 re-keys all five built-ins once, so their five `treatment:` digests move. Their decisions and requests do not.
- `estimator` unmoved. `WORLD` stays 6: no straight or nested leg moved.
- Wipes: none.

## Decided in-run
- L3 proposes a fork too in that leg; without it the declined fork was lost.
- With no trace filed, the world's reply opens with its reasoning.
- `wip/wd1` holds link 4 before a fold (one test line, one ledger count). Land `arc/wd1`.

## Rows closed
- R19's last row (R19 reads DONE)
- **A crossed leg's decisions move on a treatment move of a knob it never reads**
- **No leg holds an L2 fork that drops a round**
- **No offline leg shows a solver without a trace**
- in **The legs nobody wrote**: the clause "a world LLM naming `stand_on`"

R29 keeps 3 rows.

## Rows to file
None.

## Symptoms
None.
