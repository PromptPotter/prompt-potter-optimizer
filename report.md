# h1c: the registry's capacity is a number

**Done, one link; nothing moves.** One gate fact is red, and it is red at the base too (below).

- **Base:** `c276e84c6a64319c8f572b11a01003c979e5bb1a` (`origin/release/next` at the claim). All six guards held, b2c's included. `origin/main` is dated Fri Dec 18 12:00:05 2026 +0100.
- **Tip:** `arc/h1c` = `6fb015cb1`.

| Link 1 | base | tip |
|---|---|---|
| `promptpotter/` lines | | +4 / -11 |
| test code lines | | +16 / -18 |
| `test_lines` | 17530 | 17528 |
| `test_facts` | 239 | 239 |
| `git grep -c "capacity=lambda" -- tests` (files) | 11 (16 sites) | nothing |
| `itertools` in `registry.py` | 1 | nothing |

**LEAN:** net -7 in `promptpotter/`, -2 in tests. No fact added or deleted.

**Arithmetic.** Old and new `has_room` and `_heads` free slots, live 0 to 5, capacity 0 to 3, count 1 to 3: 0 differences. No caller asks `has_room(0)`: its two callers with a count add at least one, and the third passes 1.

**Gate** (`gate.py --against <base>`, py + web + parity, 33 checks): 32 ok, `journeys` red.
- `equals-main` ok. No leg moved. `capo/gated` and capo's four `interrupted*` legs print `derived UNMOVED` alone; every other leg prints `UNMOVED; derived UNMOVED`.
- `journeys`: 56 passed, 1 failed, `test_served_leg.py::test_a_waiting_send_names_holds_that_were_open`: `potter/capped-graded` "held vacuously: no node's send waited on a cell's hold". Run alone in a worktree of the base, on the base's own leg, it fails with the same words. r16f's report carries the patch for it. Left untouched: it is the holdout's.
- `gate.py --changed`: 22 checks green.

**Digests:** the `--digests` output is byte-equal at base and tip. No key file, `SERVED_CONTRACT` or other JSON changed. Per optimizer (capo, capo-pobb, gepa, levi, potter): decisions, requests and digests unmoved.

**Wipes:** none. **Steps:** none.

**Decided in-run**
- `ruff format` joined one statement in `tests/edges/conftest.py` (`token_box`) onto one line, as the shorter argument now fits. That goes past the brief's "no other character of the line".
- The commit trailer names the model and session that ran this chain, not the one `common.md` spells.
- The chain ran on Opus, not the Sonnet the brief names.

## Rows closed

- § R24, **The registry's capacity is a callable of a count nothing varies by**: strike it whole (the lander's hunk; the ledger is not edited here).

## Rows to file

None.

## Symptoms

None in the files owned. The red journey fact above belongs to r16f.
